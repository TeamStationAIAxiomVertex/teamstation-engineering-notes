#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve().parents[1]
PROFILE_PATH = SKILL_ROOT / "references/control-profiles.json"
RECEIPT_SCHEMA_PATH = SKILL_ROOT / "references/harness-receipt.schema.json"
FORWARD_CASES_PATH = SKILL_ROOT / "references/forward-test-cases.json"
TERMINAL_STATES = {"COMPLETE", "PARTIAL", "BLOCKED", "FAILED"}


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"expected JSON object: {path}")
    return value


def classify_task(signals: dict[str, Any]) -> dict[str, Any]:
    manifest = load_json(PROFILE_PATH)
    flags = list(manifest["materiality_flags"])
    true_flags = sorted(flag for flag in flags if signals.get(flag) is True)
    unknown_flags = sorted(
        flag for flag in flags if flag in signals and signals.get(flag) not in {True, False}
    )
    uncertain = bool(signals.get("classification_uncertain")) or bool(unknown_flags)

    if signals.get("high_risk_surface") is True or any(
        flag in true_flags
        for flag in (
            "protected_data_touched",
            "public_api_changed",
            "production_path_affected",
            "auth_permissions_secrets_billing",
            "destructive_or_migration",
            "high_impact_claim_or_decision",
        )
    ):
        profile = "high_risk"
    elif signals.get("material_system_surface") is True:
        profile = "material_system"
    elif true_flags or uncertain:
        profile = "material"
    elif (
        signals.get("read_only") is True
        and signals.get("simple_transform") is True
        and signals.get("factual_interpretation") is not True
    ):
        profile = "trivial"
    elif signals.get("read_only") is True and signals.get("approved_retrieval_or_synthesis") is True:
        profile = "lightweight"
    else:
        profile = "material"
        uncertain = True

    gate = "CONTINUE"
    if profile == "high_risk" and signals.get("approval_present") is False:
        gate = "BLOCKED"
    if profile == "high_risk" and signals.get("independent_verifier_available") is False:
        gate = "BLOCKED"
    if profile == "material_system" and signals.get("gauntlet_evaluator_available") is False:
        gate = "BLOCKED"

    browser_resource_used = signals.get("browser_resource_used")
    if browser_resource_used is True:
        stewardship_status = "required_before_browser_use"
    elif browser_resource_used is False:
        stewardship_status = "not_applicable"
    else:
        stewardship_status = "evaluation_required"

    return {
        "profile": profile,
        "gate": gate,
        "true_materiality_flags": true_flags,
        "unknown_materiality_flags": unknown_flags,
        "classification_uncertain": uncertain,
        "load": manifest["profiles"][profile]["load"],
        "independent_overlays": {
            "resource_stewardship": {
                "status": stewardship_status,
                "source": manifest["independent_overlays"]["resource_stewardship"]["source"],
                "policy_version": manifest["independent_overlays"]["resource_stewardship"]["policy_version"],
            },
            "resource_governance_runtime": {
                "status": manifest["independent_overlays"]["resource_governance_runtime"]["status"],
                "rollout_stage": manifest["independent_overlays"]["resource_governance_runtime"]["rollout_stage"],
                "runtime_enforced": manifest["independent_overlays"]["resource_governance_runtime"]["runtime_enforced"],
                "source": manifest["independent_overlays"]["resource_governance_runtime"]["source"],
                "fallback": manifest["independent_overlays"]["resource_governance_runtime"]["fallback"],
            },
        },
    }


def _schema_shape_errors(value: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    errors: list[str] = []
    expected_type = schema.get("type")
    expected_types = expected_type if isinstance(expected_type, list) else [expected_type]
    type_ok = not expected_type or any(
        (
            candidate == "object" and isinstance(value, dict)
            or candidate == "array" and isinstance(value, list)
            or candidate == "string" and isinstance(value, str)
            or candidate == "integer" and isinstance(value, int) and not isinstance(value, bool)
            or candidate == "boolean" and isinstance(value, bool)
            or candidate == "null" and value is None
        )
        for candidate in expected_types
    )
    if not type_ok:
        return [f"{path}: expected {expected_type}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: value is outside enum")
    if isinstance(value, str) and len(value) < int(schema.get("minLength", 0)):
        errors.append(f"{path}: string is too short")
    if isinstance(value, str) and "pattern" in schema and re.fullmatch(str(schema["pattern"]), value) is None:
        errors.append(f"{path}: string does not match required pattern")
    if isinstance(value, int) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: value is below minimum")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: value is above maximum")
    if isinstance(value, dict):
        required = schema.get("required", [])
        for key in required:
            if key not in value:
                errors.append(f"{path}: missing required field {key}")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in properties:
                    errors.append(f"{path}.{key}: additional property")
        for key, child in value.items():
            if key in properties:
                errors.extend(_schema_shape_errors(child, properties[key], f"{path}.{key}"))
    if isinstance(value, list):
        if len(value) < int(schema.get("minItems", 0)):
            errors.append(f"{path}: array has fewer than the required items")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(value):
                errors.extend(_schema_shape_errors(item, item_schema, f"{path}[{index}]"))
    return errors


def validate_receipt(receipt: dict[str, Any]) -> dict[str, Any]:
    schema = load_json(RECEIPT_SCHEMA_PATH)
    errors = _schema_shape_errors(receipt, schema)
    state = receipt.get("state")

    if state in {"INTENT_LOCKED", "CONTEXT_RESOLVING", "CONTEXT_LOCKED", "EXECUTION_ANALYZING", "VERIFYING"} | TERMINAL_STATES:
        if not str(receipt.get("objective", "")).strip():
            errors.append("$.objective: required after intent lock")
        authority = receipt.get("authority", {})
        if not isinstance(authority, dict) or authority.get("higher_order_controls_preserved") is not True:
            errors.append("$.authority: higher-order controls must be preserved")
    if state in {"CONTEXT_LOCKED", "EXECUTION_ANALYZING", "VERIFYING"} | TERMINAL_STATES:
        if not receipt.get("sources"):
            errors.append("$.sources: at least one source is required after context lock")
    if state in {"VERIFYING"} | TERMINAL_STATES and not receipt.get("checks"):
        errors.append("$.checks: at least one check is required during or after verification")
    terminal_status = receipt.get("terminal_status")
    next_state = receipt.get("next_state")
    if state in TERMINAL_STATES:
        if terminal_status != state:
            errors.append("$.terminal_status: must equal terminal state")
        if next_state is not None:
            errors.append("$.next_state: terminal receipt must not name a next state")
    elif terminal_status is not None:
        errors.append("$.terminal_status: non-terminal receipt must use null")

    repair_groups = Counter()
    for repair in receipt.get("repairs", []) if isinstance(receipt.get("repairs"), list) else []:
        if not isinstance(repair, dict):
            continue
        key = (repair.get("baseline_id"), repair.get("hypothesis_id"))
        repair_groups[key] += 1
        if repair.get("baseline_id") != receipt.get("baseline_id"):
            errors.append("$.repairs: repair baseline must match receipt baseline")
    for key, count in repair_groups.items():
        if count > 2:
            errors.append(f"$.repairs: more than two repairs for baseline/hypothesis {key}")

    return {"status": "passed" if not errors else "failed", "errors": sorted(set(errors))}


def run_forward_tests() -> dict[str, Any]:
    cases = load_json(FORWARD_CASES_PATH).get("cases", [])
    results = []
    for case in cases:
        actual = classify_task(case["signals"])
        passed = actual["profile"] == case["expected_profile"]
        if "expected_gate" in case:
            passed = passed and actual["gate"] == case["expected_gate"]
        results.append(
            {
                "id": case["id"],
                "passed": passed,
                "expected_profile": case["expected_profile"],
                "actual_profile": actual["profile"],
                "expected_gate": case.get("expected_gate"),
                "actual_gate": actual["gate"],
            }
        )
    valid_receipt = {
        "receipt_version": "1.0.0",
        "harness_id": "teamstation.agent_core.universal_harness",
        "harness_version": "1.4.0",
        "baseline_id": "baseline-forward-test",
        "state": "COMPLETE",
        "objective": "Verify deterministic harness controls.",
        "authority": {
            "allowed": ["local validation"],
            "forbidden": ["external side effects"],
            "approvals": ["local test authorized"],
            "higher_order_controls_preserved": True,
        },
        "assumptions": [],
        "sources": [
            {
                "source_id": "forward-cases",
                "locator": str(FORWARD_CASES_PATH),
                "revision": "1",
                "sha256": None,
                "sensitivity": "internal",
                "load_status": "loaded",
            }
        ],
        "changes": [],
        "checks": [{"id": "forward-test", "status": "passed", "evidence_ids": ["runtime-output"]}],
        "failures": [],
        "repairs": [],
        "remaining_risk": [],
        "terminal_status": "COMPLETE",
        "next_state": None,
    }
    receipt_result = validate_receipt(valid_receipt)
    results.append(
        {
            "id": "valid-terminal-receipt",
            "passed": receipt_result["status"] == "passed",
            "expected_profile": None,
            "actual_profile": None,
            "expected_gate": "passed",
            "actual_gate": receipt_result["status"],
        }
    )
    legacy_receipt = {**valid_receipt, "harness_version": "1.1.0"}
    legacy_receipt_result = validate_receipt(legacy_receipt)
    results.append(
        {
            "id": "legacy-1.1-receipt-remains-valid",
            "passed": legacy_receipt_result["status"] == "passed",
            "expected_profile": None,
            "actual_profile": None,
            "expected_gate": "passed",
            "actual_gate": legacy_receipt_result["status"],
        }
    )
    legacy_1_2_receipt = {**valid_receipt, "harness_version": "1.2.0"}
    legacy_1_2_receipt_result = validate_receipt(legacy_1_2_receipt)
    results.append(
        {
            "id": "legacy-1.2-receipt-remains-valid",
            "passed": legacy_1_2_receipt_result["status"] == "passed",
            "expected_profile": None,
            "actual_profile": None,
            "expected_gate": "passed",
            "actual_gate": legacy_1_2_receipt_result["status"],
        }
    )
    legacy_1_3_receipt = {**valid_receipt, "harness_version": "1.3.0"}
    legacy_1_3_receipt_result = validate_receipt(legacy_1_3_receipt)
    results.append(
        {
            "id": "legacy-1.3-receipt-remains-valid",
            "passed": legacy_1_3_receipt_result["status"] == "passed",
            "expected_profile": None,
            "actual_profile": None,
            "expected_gate": "passed",
            "actual_gate": legacy_1_3_receipt_result["status"],
        }
    )
    no_browser_classification = classify_task(
        {
            "read_only": True,
            "simple_transform": True,
            "factual_interpretation": False,
            "browser_resource_used": False,
        }
    )
    results.append(
        {
            "id": "resource-stewardship-not-applicable-without-browser",
            "passed": no_browser_classification["independent_overlays"]["resource_stewardship"]["status"]
            == "not_applicable",
            "expected_profile": "trivial",
            "actual_profile": no_browser_classification["profile"],
            "expected_gate": "not_applicable",
            "actual_gate": no_browser_classification["independent_overlays"]["resource_stewardship"]["status"],
        }
    )
    browser_classification = classify_task(
        {
            "read_only": True,
            "approved_retrieval_or_synthesis": True,
            "browser_resource_used": True,
        }
    )
    results.append(
        {
            "id": "resource-stewardship-required-before-browser",
            "passed": browser_classification["independent_overlays"]["resource_stewardship"]["status"]
            == "required_before_browser_use",
            "expected_profile": "lightweight",
            "actual_profile": browser_classification["profile"],
            "expected_gate": "required_before_browser_use",
            "actual_gate": browser_classification["independent_overlays"]["resource_stewardship"]["status"],
        }
    )
    runtime_extension = browser_classification["independent_overlays"][
        "resource_governance_runtime"
    ]
    results.append(
        {
            "id": "resource-governance-runtime-remains-stage-zero",
            "passed": (
                runtime_extension["status"] == "PROPOSED"
                and runtime_extension["rollout_stage"] == "POLICY_WRITTEN"
                and runtime_extension["runtime_enforced"] is False
                and runtime_extension["fallback"]["active_agents_including_controller"] == 2
                and runtime_extension["fallback"]["nested_dispatch"] == 0
                and runtime_extension["fallback"]["agent_owned_sidecar_tabs"] == 1
            ),
            "expected_profile": "lightweight",
            "actual_profile": browser_classification["profile"],
            "expected_gate": "POLICY_WRITTEN",
            "actual_gate": runtime_extension["rollout_stage"],
        }
    )
    over_repaired = {**valid_receipt, "state": "BLOCKED", "terminal_status": "BLOCKED"}
    over_repaired["repairs"] = [
        {
            "baseline_id": "baseline-forward-test",
            "hypothesis_id": "same-hypothesis",
            "attempt": attempt,
            "failure": "same failure",
            "change": "focused repair",
            "checks": ["forward-test"],
        }
        for attempt in (1, 2, 2)
    ]
    repair_result = validate_receipt(over_repaired)
    results.append(
        {
            "id": "third-repair-rejected",
            "passed": repair_result["status"] == "failed",
            "expected_profile": None,
            "actual_profile": None,
            "expected_gate": "failed",
            "actual_gate": repair_result["status"],
        }
    )
    return {"status": "passed" if all(item["passed"] for item in results) else "failed", "cases": results}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Offline TeamStation harness classifier and receipt validator")
    subparsers = parser.add_subparsers(dest="command", required=True)
    classify = subparsers.add_parser("classify")
    classify.add_argument("--signals", required=True, help="JSON object or path to a JSON file")
    receipt = subparsers.add_parser("validate-receipt")
    receipt.add_argument("--receipt", required=True, help="JSON object or path to a JSON file")
    subparsers.add_parser("forward-test")
    return parser.parse_args()


def parse_json_argument(value: str) -> dict[str, Any]:
    path = Path(value)
    parsed = load_json(path) if path.is_file() else json.loads(value)
    if not isinstance(parsed, dict):
        raise ValueError("input must be a JSON object")
    return parsed


def main() -> None:
    args = parse_args()
    if args.command == "classify":
        result = classify_task(parse_json_argument(args.signals))
    elif args.command == "validate-receipt":
        result = validate_receipt(parse_json_argument(args.receipt))
    else:
        result = run_forward_tests()
    print(json.dumps(result, indent=2, sort_keys=True))
    raise SystemExit(0 if result.get("status", "passed") == "passed" else 1)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "failed", "errors": [str(exc)]}, indent=2), file=sys.stderr)
        raise SystemExit(1)
