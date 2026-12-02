#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import tempfile
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve().parents[1]
REFERENCE_ROOT = SKILL_ROOT / "references"
PLAN_SCHEMA_PATH = REFERENCE_ROOT / "website-experience-plan.schema.json"
RESULT_SCHEMA_PATH = REFERENCE_ROOT / "website-experience-result.schema.json"
PLAN_EXAMPLE_PATH = REFERENCE_ROOT / "examples/website-experience-plan.example.json"
RESULT_EXAMPLE_PATH = REFERENCE_ROOT / "examples/website-experience-result.example.json"
MAX_ERRORS = 100
MAX_NODES = 50_000
MAX_DEPTH = 32
MAX_STRING_CHARS = 1_000_000
REQUIRED_VIEWPORT_WIDTHS = {390, 768, 1024, 1280, 1440}
REQUIRED_CHECK_CATEGORIES = {
    "targeted_test",
    "typecheck",
    "lint",
    "build",
    "route_smoke",
    "accessibility",
    "visual",
    "responsive",
    "motion",
    "reduced_motion",
    "performance",
    "regression",
    "security_privacy",
}
REQUIRED_GAUNTLET_GATES = {
    "requested_behavior",
    "existing_regressions",
    "build_and_types",
    "security_and_privacy",
    "compatibility",
    "scope_integrity",
    "artifact_integrity",
}
SENSITIVE_PATTERNS = (
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", re.I),
    re.compile(r"\b(?:api[_ -]?key|access[_ -]?token|password|secret)\s*[:=]\s*[^\s,;]{8,}", re.I),
    re.compile(r"\b(?:customer|client)[-_ ]?private\s+(?:record|data|document)", re.I),
    re.compile(r"\b(?:candidate|applicant)\b.{0,80}\b(?:resume|cv|email|phone|record)\b", re.I),
    re.compile(r"\bpatient\b.{0,100}\b(?:diagnos|diabet|insulin|medication|treatment|prescription)\w*\b", re.I),
    re.compile(r"\b(?:diagnos|diabet|insulin|medication|treatment|prescription)\w*\b.{0,100}\bpatient\b", re.I),
    re.compile(r"\b(?:payroll|banking|tax|health|legal|financial)\s+(?:record|statement|file)\b", re.I),
    re.compile(r"[?&](?:x-amz-signature|signature|sig|token)=[A-Za-z0-9%._~-]{12,}", re.I),
)


def _error(path: str, code: str) -> str:
    safe_path = path if re.fullmatch(r"\$(?:\.[A-Za-z0-9_-]+|\[[0-9]+\])*", path) else "$"
    return f"{safe_path}: {code}"


def _dedupe(errors: list[str]) -> list[str]:
    return list(dict.fromkeys(errors))[:MAX_ERRORS]


def _scan_input(value: Any) -> list[str]:
    nodes = 0
    total_chars = 0
    stack: list[tuple[Any, int]] = [(value, 0)]
    while stack:
        current, depth = stack.pop()
        nodes += 1
        if nodes > MAX_NODES:
            return [_error("$", "contract_node_limit")]
        if depth > MAX_DEPTH:
            return [_error("$", "contract_depth_limit")]
        if isinstance(current, str):
            total_chars += len(current)
            if total_chars > MAX_STRING_CHARS:
                return [_error("$", "contract_string_limit")]
            if any(pattern.search(current) for pattern in SENSITIVE_PATTERNS):
                return [_error("$", "sensitive_content")]
        elif isinstance(current, dict):
            stack.extend((item, depth + 1) for item in current.values())
        elif isinstance(current, (list, tuple)):
            stack.extend((item, depth + 1) for item in current)
    return []


def _json_type_matches(value: Any, expected: str) -> bool:
    if expected == "object":
        return isinstance(value, dict)
    if expected == "array":
        return isinstance(value, list)
    if expected == "string":
        return isinstance(value, str)
    if expected == "boolean":
        return isinstance(value, bool)
    if expected == "null":
        return value is None
    if expected == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if expected == "number":
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and (not isinstance(value, float) or math.isfinite(value))
        )
    return False


def _resolve_ref(root: dict[str, Any], reference: str) -> dict[str, Any] | None:
    if not reference.startswith("#/"):
        return None
    current: Any = root
    for raw_part in reference[2:].split("/"):
        part = raw_part.replace("~1", "/").replace("~0", "~")
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current if isinstance(current, dict) else None


def _validate_schema(
    value: Any,
    schema: dict[str, Any],
    root: dict[str, Any],
    path: str = "$",
) -> list[str]:
    errors: list[str] = []
    if "$ref" in schema:
        resolved = _resolve_ref(root, str(schema["$ref"]))
        if resolved is None:
            return [_error(path, "schema_reference_unavailable")]
        return _validate_schema(value, resolved, root, path)

    expected_type = schema.get("type")
    if expected_type is not None:
        candidates = expected_type if isinstance(expected_type, list) else [expected_type]
        if not any(_json_type_matches(value, str(candidate)) for candidate in candidates):
            return [_error(path, "type")]

    if "const" in schema and value != schema["const"]:
        errors.append(_error(path, "const"))
    if "enum" in schema and value not in schema["enum"]:
        errors.append(_error(path, "enum"))

    if isinstance(value, dict):
        required = schema.get("required", [])
        if isinstance(required, list):
            for name in required:
                if name not in value:
                    errors.append(_error(f"{path}.{name}", "required"))
        properties = schema.get("properties", {})
        properties = properties if isinstance(properties, dict) else {}
        if schema.get("additionalProperties") is False:
            for name in value:
                if name not in properties:
                    errors.append(_error(f"{path}.{name}", "additional_property"))
        for name, child_schema in properties.items():
            if name in value and isinstance(child_schema, dict):
                errors.extend(_validate_schema(value[name], child_schema, root, f"{path}.{name}"))

    if isinstance(value, list):
        minimum = schema.get("minItems")
        maximum = schema.get("maxItems")
        if isinstance(minimum, int) and len(value) < minimum:
            errors.append(_error(path, "min_items"))
        if isinstance(maximum, int) and len(value) > maximum:
            errors.append(_error(path, "max_items"))
        if schema.get("uniqueItems") is True:
            serialized = [json.dumps(item, sort_keys=True, separators=(",", ":")) for item in value]
            if len(serialized) != len(set(serialized)):
                errors.append(_error(path, "unique_items"))
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(value):
                errors.extend(_validate_schema(item, item_schema, root, f"{path}[{index}]"))

    if isinstance(value, str):
        minimum = schema.get("minLength")
        maximum = schema.get("maxLength")
        if isinstance(minimum, int) and len(value) < minimum:
            errors.append(_error(path, "min_length"))
        if isinstance(maximum, int) and len(value) > maximum:
            errors.append(_error(path, "max_length"))
        pattern = schema.get("pattern")
        if isinstance(pattern, str):
            try:
                matched = re.search(pattern, value) is not None
            except re.error:
                errors.append(_error(path, "schema_pattern_invalid"))
            else:
                if not matched:
                    errors.append(_error(path, "pattern"))

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if isinstance(value, float) and not math.isfinite(value):
            errors.append(_error(path, "finite_number"))
        minimum = schema.get("minimum")
        maximum = schema.get("maximum")
        if isinstance(minimum, (int, float)) and value < minimum:
            errors.append(_error(path, "minimum"))
        if isinstance(maximum, (int, float)) and value > maximum:
            errors.append(_error(path, "maximum"))

    for child_schema in schema.get("allOf", []) if isinstance(schema.get("allOf"), list) else []:
        if isinstance(child_schema, dict):
            errors.extend(_validate_schema(value, child_schema, root, path))
    conditional = schema.get("if")
    if isinstance(conditional, dict):
        condition_matches = not _validate_schema(value, conditional, root, path)
        selected = schema.get("then") if condition_matches else schema.get("else")
        if isinstance(selected, dict):
            errors.extend(_validate_schema(value, selected, root, path))
    return _dedupe(errors)


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _ids(items: Any) -> list[str]:
    if not isinstance(items, list):
        return []
    return [str(item.get("id")) for item in items if isinstance(item, dict) and isinstance(item.get("id"), str)]


def _duplicate_id_errors(items: Any, path: str) -> list[str]:
    ids = _ids(items)
    return [_error(path, "duplicate_id")] if len(ids) != len(set(ids)) else []


def _plan_semantic_errors(plan: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    scope = plan.get("scope", {})
    routes = scope.get("routes", []) if isinstance(scope, dict) else []
    sources = plan.get("sources", [])
    viewports = plan.get("viewports", [])
    elements = plan.get("elements", [])
    motions = plan.get("motion", [])
    verification = plan.get("verification", {})
    checks = verification.get("checks", []) if isinstance(verification, dict) else []
    for items, path in (
        (routes, "$.scope.routes"),
        (sources, "$.sources"),
        (viewports, "$.viewports"),
        (elements, "$.elements"),
        (motions, "$.motion"),
        (checks, "$.verification.checks"),
    ):
        errors.extend(_duplicate_id_errors(items, path))

    route_ids = set(_ids(routes))
    source_ids = set(_ids(sources))
    viewport_ids = set(_ids(viewports))
    element_ids = set(_ids(elements))
    check_ids = set(_ids(checks))
    widths = {
        item.get("width") for item in viewports
        if isinstance(item, dict) and isinstance(item.get("width"), int)
    }
    if not REQUIRED_VIEWPORT_WIDTHS.issubset(widths):
        errors.append(_error("$.viewports", "required_viewport_matrix"))

    required_categories = set(verification.get("required_categories", [])) if isinstance(verification, dict) else set()
    check_categories = {
        item.get("category") for item in checks
        if isinstance(item, dict) and item.get("required") is True
    }
    if not REQUIRED_CHECK_CATEGORIES.issubset(required_categories):
        errors.append(_error("$.verification.required_categories", "required_check_categories"))
    if not REQUIRED_CHECK_CATEGORIES.issubset(check_categories):
        errors.append(_error("$.verification.checks", "required_check_coverage"))

    for index, route in enumerate(routes if isinstance(routes, list) else []):
        if isinstance(route, dict) and not set(route.get("element_ids", [])).issubset(element_ids):
            errors.append(_error(f"$.scope.routes[{index}].element_ids", "unknown_element_id"))
    for index, element in enumerate(elements if isinstance(elements, list) else []):
        if not isinstance(element, dict):
            continue
        if element.get("route_id") not in route_ids:
            errors.append(_error(f"$.elements[{index}].route_id", "unknown_route_id"))
        if not set(element.get("source_ids", [])).issubset(source_ids):
            errors.append(_error(f"$.elements[{index}].source_ids", "unknown_source_id"))
        if not set(element.get("acceptance_check_ids", [])).issubset(check_ids):
            errors.append(_error(f"$.elements[{index}].acceptance_check_ids", "unknown_check_id"))
    for index, motion in enumerate(motions if isinstance(motions, list) else []):
        if not isinstance(motion, dict):
            continue
        if motion.get("element_id") not in element_ids:
            errors.append(_error(f"$.motion[{index}].element_id", "unknown_element_id"))
        if motion.get("verification_check_id") not in check_ids:
            errors.append(_error(f"$.motion[{index}].verification_check_id", "unknown_check_id"))
    for index, check in enumerate(checks if isinstance(checks, list) else []):
        if not isinstance(check, dict):
            continue
        if not set(check.get("route_ids", [])).issubset(route_ids):
            errors.append(_error(f"$.verification.checks[{index}].route_ids", "unknown_route_id"))
        if not set(check.get("viewport_ids", [])).issubset(viewport_ids):
            errors.append(_error(f"$.verification.checks[{index}].viewport_ids", "unknown_viewport_id"))

    design = plan.get("design_source", {})
    if isinstance(design, dict) and plan.get("status") == "ready":
        copy_lock = design.get("copy_lock", {})
        inventory = design.get("inventory_complete", {})
        if not isinstance(copy_lock, dict) or copy_lock.get("locked") is not True:
            errors.append(_error("$.design_source.copy_lock.locked", "copy_lock_required"))
        if not isinstance(inventory, dict) or not all(inventory.get(key) is True for key in ("tokens", "components", "motion")):
            errors.append(_error("$.design_source.inventory_complete", "design_inventory_required"))
        if design.get("mode") == "existing_baseline" and not design.get("source_ids"):
            errors.append(_error("$.design_source.source_ids", "baseline_source_required"))

    authority = plan.get("authority", {})
    if isinstance(authority, dict):
        gated = (
            "production_deploy_authorized",
            "public_publish_authorized",
            "material_brand_change_authorized",
            "analytics_change_authorized",
        )
        if any(authority.get(key) is True for key in gated) and not authority.get("approval_refs"):
            errors.append(_error("$.authority.approval_refs", "separate_approval_reference_required"))
    return _dedupe(errors)


def _result_semantic_errors(result: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    checks = result.get("checks", [])
    evidence = result.get("evidence", [])
    rendered = result.get("rendered_routes", [])
    for items, path in (
        (checks, "$.checks"),
        (evidence, "$.evidence"),
        (rendered, "$.rendered_routes"),
    ):
        errors.extend(_duplicate_id_errors(items, path))
    evidence_ids = set(_ids(evidence))

    def evidence_refs(values: Any, path: str) -> None:
        if isinstance(values, list) and not set(values).issubset(evidence_ids):
            errors.append(_error(path, "unknown_evidence_id"))

    for index, item in enumerate(checks if isinstance(checks, list) else []):
        if isinstance(item, dict):
            evidence_refs(item.get("evidence_ids"), f"$.checks[{index}].evidence_ids")
    for index, item in enumerate(rendered if isinstance(rendered, list) else []):
        if isinstance(item, dict):
            evidence_refs(item.get("artifact_ids"), f"$.rendered_routes[{index}].artifact_ids")
    for section in ("performance", "accessibility", "motion"):
        item = result.get(section, {})
        if isinstance(item, dict):
            evidence_refs(item.get("evidence_ids"), f"$.{section}.evidence_ids")
    visual = result.get("visual_fidelity", {})
    if isinstance(visual, dict):
        for name in (
            "desktop_screenshot_evidence_ids",
            "mobile_screenshot_evidence_ids",
            "normal_motion_evidence_ids",
            "reduced_motion_evidence_ids",
        ):
            evidence_refs(visual.get(name), f"$.visual_fidelity.{name}")
        copy_evidence = visual.get("above_fold_copy_diff_evidence_id")
        if copy_evidence not in evidence_ids:
            errors.append(_error("$.visual_fidelity.above_fold_copy_diff_evidence_id", "unknown_evidence_id"))
        for index, point in enumerate(visual.get("comparison_points", []) if isinstance(visual.get("comparison_points"), list) else []):
            if isinstance(point, dict):
                evidence_refs(point.get("evidence_ids"), f"$.visual_fidelity.comparison_points[{index}].evidence_ids")
    gauntlet = result.get("gauntlet", {})
    if isinstance(gauntlet, dict):
        for index, gate in enumerate(gauntlet.get("hard_gates", []) if isinstance(gauntlet.get("hard_gates"), list) else []):
            if isinstance(gate, dict):
                evidence_refs(gate.get("evidence_ids"), f"$.gauntlet.hard_gates[{index}].evidence_ids")

    if result.get("terminal_status") == "COMPLETE":
        categories = {item.get("category") for item in checks if isinstance(item, dict) and item.get("status") == "passed"}
        if not REQUIRED_CHECK_CATEGORIES.issubset(categories):
            errors.append(_error("$.checks", "complete_check_coverage"))
        if any(item.get("status") != "passed" for item in checks if isinstance(item, dict)):
            errors.append(_error("$.checks", "complete_requires_passed_checks"))
        if not rendered or any(item.get("live_interactions_observed") is not True for item in rendered if isinstance(item, dict)):
            errors.append(_error("$.rendered_routes", "complete_requires_live_rendered_evidence"))
        performance = result.get("performance", {})
        if not isinstance(performance, dict) or performance.get("status") != "passed" or performance.get("sample_count", 0) < 1:
            errors.append(_error("$.performance", "complete_performance_gate"))
        elif any(metric.get("status") != "passed" for metric in performance.get("metrics", {}).values() if isinstance(metric, dict)):
            errors.append(_error("$.performance.metrics", "complete_metric_gate"))
        accessibility = result.get("accessibility", {})
        if (
            not isinstance(accessibility, dict)
            or accessibility.get("status") != "passed"
            or accessibility.get("automated_violations") != 0
            or accessibility.get("keyboard_passed") is not True
            or accessibility.get("focus_passed") is not True
            or accessibility.get("zoom_200_passed") is not True
        ):
            errors.append(_error("$.accessibility", "complete_accessibility_gate"))
        motion = result.get("motion", {})
        if (
            not isinstance(motion, dict)
            or motion.get("status") != "passed"
            or motion.get("live_motion_observed") is not True
            or motion.get("reduced_motion_passed") is not True
            or motion.get("interruption_passed") is not True
            or motion.get("global_kill_switch_detected") is not False
            or motion.get("noop_primitive_count") != 0
            or motion.get("ungated_infinite_motion_count") != 0
            or motion.get("invalid_state_count") != 0
        ):
            errors.append(_error("$.motion", "complete_motion_gate"))
        if (
            not isinstance(visual, dict)
            or visual.get("status") != "passed"
            or visual.get("latest_rendered_artifacts_inspected") is not True
            or visual.get("build_only_evidence") is not False
            or not visual.get("desktop_screenshot_evidence_ids")
            or not visual.get("mobile_screenshot_evidence_ids")
            or not visual.get("normal_motion_evidence_ids")
            or not visual.get("reduced_motion_evidence_ids")
            or len(visual.get("comparison_points", [])) < 5
            or any(point.get("status") != "passed" for point in visual.get("comparison_points", []) if isinstance(point, dict))
        ):
            errors.append(_error("$.visual_fidelity", "complete_visual_fidelity_gate"))
        if isinstance(visual, dict):
            acceptance = visual.get("human_acceptance", {})
            if isinstance(acceptance, dict) and acceptance.get("required") is True and acceptance.get("status") != "approved":
                errors.append(_error("$.visual_fidelity.human_acceptance", "complete_human_acceptance_gate"))
        if result.get("failures"):
            errors.append(_error("$.failures", "complete_has_failures"))
        if not isinstance(gauntlet, dict) or (
            gauntlet.get("weighted_score", 0) < 0.85
            or gauntlet.get("grounding_ratio") != 1.0
            or gauntlet.get("provenance_complete") is not True
            or gauntlet.get("protected_regressions") != 0
            or gauntlet.get("outcome") != "pass"
            or {gate.get("id") for gate in gauntlet.get("hard_gates", []) if isinstance(gate, dict) and gate.get("status") == "passed"} != REQUIRED_GAUNTLET_GATES
        ):
            errors.append(_error("$.gauntlet", "complete_gauntlet_gate"))
    return _dedupe(errors)


def validate_plan_document(document: Any) -> list[str]:
    scan_errors = _scan_input(document)
    if scan_errors:
        return scan_errors
    if not isinstance(document, dict):
        return [_error("$", "type")]
    try:
        schema = _load_json(PLAN_SCHEMA_PATH)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return [_error("$", "plan_schema_unavailable")]
    return _dedupe(_validate_schema(document, schema, schema) + _plan_semantic_errors(document))


def validate_result_document(document: Any) -> list[str]:
    scan_errors = _scan_input(document)
    if scan_errors:
        return scan_errors
    if not isinstance(document, dict):
        return [_error("$", "type")]
    try:
        schema = _load_json(RESULT_SCHEMA_PATH)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return [_error("$", "result_schema_unavailable")]
    return _dedupe(_validate_schema(document, schema, schema) + _result_semantic_errors(document))


def validate_pair_documents(plan: Any, result: Any) -> list[str]:
    errors = validate_plan_document(plan) + validate_result_document(result)
    if errors or not isinstance(plan, dict) or not isinstance(result, dict):
        return _dedupe(errors)
    if result.get("plan_id") != plan.get("plan_id"):
        errors.append(_error("$.plan_id", "plan_result_id_mismatch"))
    if result.get("baseline_id") != plan.get("baseline_id"):
        errors.append(_error("$.baseline_id", "plan_result_baseline_mismatch"))
    plan_routes = {item.get("id") for item in plan.get("scope", {}).get("routes", []) if isinstance(item, dict)}
    plan_viewports = {item.get("id") for item in plan.get("viewports", []) if isinstance(item, dict)}
    for index, item in enumerate(result.get("rendered_routes", [])):
        if not isinstance(item, dict):
            continue
        if item.get("route_id") not in plan_routes:
            errors.append(_error(f"$.rendered_routes[{index}].route_id", "route_outside_plan"))
        if not set(item.get("viewport_ids", [])).issubset(plan_viewports):
            errors.append(_error(f"$.rendered_routes[{index}].viewport_ids", "viewport_outside_plan"))
    allowed = plan.get("scope", {}).get("allowed_write_paths", [])
    for index, changed in enumerate(result.get("changed_files", [])):
        if not any(changed == prefix.rstrip("/") or changed.startswith(prefix.rstrip("/") + "/") for prefix in allowed):
            errors.append(_error(f"$.changed_files[{index}]", "write_path_outside_plan"))
    plan_checks = {item.get("id"): item for item in plan.get("verification", {}).get("checks", []) if isinstance(item, dict)}
    result_checks = {item.get("id"): item for item in result.get("checks", []) if isinstance(item, dict)}
    if result.get("terminal_status") == "COMPLETE":
        for check_id, planned in plan_checks.items():
            if planned.get("required") is True and result_checks.get(check_id, {}).get("status") != "passed":
                errors.append(_error("$.checks", "required_plan_check_not_passed"))
        visual = result.get("visual_fidelity", {})
        if visual.get("design_source_mode") != plan.get("design_source", {}).get("mode"):
            errors.append(_error("$.visual_fidelity.design_source_mode", "design_source_mismatch"))
    gated_claim = re.compile(r"\b(?:deployed|published|production release completed|public release completed)\b", re.I)
    side_effect_text = "\n".join(str(item) for item in result.get("side_effects", []))
    authority = plan.get("authority", {})
    if gated_claim.search(side_effect_text) and not (
        authority.get("production_deploy_authorized") is True
        or authority.get("public_publish_authorized") is True
    ):
        errors.append(_error("$.side_effects", "side_effect_outside_plan_authority"))
    return _dedupe(errors)


def _read_text(path: Path, max_bytes: int = 2_000_000) -> str:
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > max_bytes:
            return ""
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _mask_css_comments_and_strings(source: str) -> str:
    """Preserve CSS structure while hiding braces inside comments and strings."""
    masked = list(source)
    index = 0
    quote = ""
    escaped = False
    in_comment = False
    while index < len(masked):
        current = source[index]
        following = source[index + 1] if index + 1 < len(source) else ""
        if in_comment:
            if current == "*" and following == "/":
                masked[index] = masked[index + 1] = " "
                in_comment = False
                index += 2
                continue
            if current != "\n":
                masked[index] = " "
            index += 1
            continue
        if quote:
            if current != "\n":
                masked[index] = " "
            if escaped:
                escaped = False
            elif current == "\\":
                escaped = True
            elif current == quote:
                quote = ""
            index += 1
            continue
        if current == "/" and following == "*":
            masked[index] = masked[index + 1] = " "
            in_comment = True
            index += 2
            continue
        if current in ("'", '"'):
            quote = current
            masked[index] = " "
        index += 1
    return "".join(masked)


def _css_rule_blocks(source: str) -> list[tuple[str, str, tuple[str, ...]]]:
    """Return flat CSS rules with their enclosing at-rule headers."""
    masked = _mask_css_comments_and_strings(source)
    stack: list[tuple[str, int]] = []
    rules: list[tuple[str, str, tuple[str, ...]]] = []
    segment_start = 0
    for index, character in enumerate(masked):
        if character == "{":
            header = masked[segment_start:index].strip()
            stack.append((header, index + 1))
            segment_start = index + 1
        elif character == "}" and stack:
            header, body_start = stack.pop()
            if header and not header.lstrip().startswith("@"):
                contexts = tuple(
                    parent_header
                    for parent_header, _ in stack
                    if parent_header.lstrip().startswith("@")
                )
                rules.append((header, masked[body_start:index], contexts))
            segment_start = index + 1
    return rules


def _has_normal_mode_global_motion_kill_switch(source: str) -> bool:
    reduced_motion = re.compile(
        r"@media\b[^{}]*\(\s*prefers-reduced-motion\s*:\s*reduce\s*\)",
        re.I,
    )
    universal_selector = re.compile(
        r"^(?:\.ts-visual-lock\s+)?\*(?:::(?:before|after))?$",
        re.I,
    )
    disables_animation = re.compile(
        r"\banimation(?:-duration)?\s*:\s*(?:none|0(?:\.0+)?(?:ms|s)?)\s*!important\b",
        re.I,
    )
    disables_transition = re.compile(
        r"\btransition(?:-duration)?\s*:\s*(?:none|0(?:\.0+)?(?:ms|s)?)\s*!important\b",
        re.I,
    )
    for selector_group, declarations, contexts in _css_rule_blocks(source):
        if any(reduced_motion.search(context) for context in contexts):
            continue
        selectors = [re.sub(r"\s+", " ", item).strip() for item in selector_group.split(",")]
        if not any(universal_selector.fullmatch(selector) for selector in selectors):
            continue
        if disables_animation.search(declarations) or disables_transition.search(declarations):
            return True
    return False


def _source_audit_enforces_motion_threshold(source: str) -> bool:
    hard_checks_match = re.search(
        r"\b(?:const|let|var)\s+hardChecks\s*=\s*\[([\s\S]*?)\n\s*\];",
        source,
    )
    if hard_checks_match is None:
        return False
    hard_checks = hard_checks_match.group(1)
    scanner_names = re.findall(
        r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*findUnboundedMotionSignals\s*\(",
        source,
    )
    scanner_is_gated = any(
        re.search(rf"\b{re.escape(name)}\.length\s*===?\s*0\b", hard_checks)
        for name in scanner_names
    )
    legacy_count_is_gated = bool(re.search(
        r"\[\s*['\"][^'\"]*(?:infinite|unbounded)[^'\"]*['\"]\s*,"
        r"[^\]]*(?:count\s*\([^\]]+\)\s*===?\s*0|!\s*[A-Za-z_$][\w$]*)",
        hard_checks,
        re.I,
    ))
    failed_checks_match = re.search(
        r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*"
        r"(?:report\.)?hardChecks\.filter\s*\([\s\S]*?\);",
        source,
    )
    if failed_checks_match is None:
        return False
    failed_name = re.escape(failed_checks_match.group(1))
    failure_is_enforced = bool(re.search(
        rf"\bif\s*\(\s*{failed_name}\.length\s*\)[\s\S]*?process\.exit\s*\(\s*1\s*\)",
        source,
    ))
    return (scanner_is_gated or legacy_count_is_gated) and failure_is_enforced


def audit_target(target: Path) -> dict[str, Any]:
    target = target.expanduser().resolve()
    checks: list[dict[str, Any]] = []

    def record(check_id: str, passed: bool, detail: str, severity: str = "error") -> None:
        checks.append({
            "id": check_id,
            "status": "passed" if passed else "failed",
            "severity": "none" if passed else severity,
            "detail": detail,
        })

    if not target.is_dir():
        return {
            "status": "blocked",
            "target": str(target),
            "profile": "unknown",
            "checks": [],
            "errors": ["target_directory_unavailable"],
            "side_effects": False,
        }
    package_text = _read_text(target / "package.json")
    app_text = _read_text(target / "App.tsx")
    css_text = "\n".join((
        _read_text(target / "index.css"),
        _read_text(target / "components/styles/route-pages.css"),
        _read_text(target / "styles/route-pages.css"),
    ))
    animator_text = _read_text(target / "components/ui/Animators.tsx")
    visual_audit = _read_text(target / "scripts/audit-rendered-layout.mjs")
    ui_audit = _read_text(target / "scripts/ui-governance-audit.mjs")
    component_text = "\n".join(
        _read_text(path, max_bytes=750_000)
        for path in sorted((target / "components").rglob("*.tsx"))[:300]
    ) if (target / "components").is_dir() else ""
    profile = "teamstation_ai" if "TeamStation" in package_text or (target / "docs/TEAMSTATION_BRAND_SYSTEM.md").is_file() else "generic"

    required_paths = ["package.json", "AGENTS.md"]
    if profile == "teamstation_ai":
        required_paths.extend([
            "docs/TEAMSTATION_BRAND_SYSTEM.md",
            "docs/TEAMSTATION_PAGE_ARCHITECTURE.md",
            "App.tsx",
            "index.css",
            "scripts/ui-governance-audit.mjs",
            "scripts/audit-rendered-layout.mjs",
        ])
    missing = [path for path in required_paths if not (target / path).is_file()]
    record("authoritative_sources", not missing, "all required sources present" if not missing else "required sources missing")

    scripts_ok = all(token in package_text for token in ("audit:ui", "audit:visual-layout", "audit:performance")) if profile == "teamstation_ai" else bool(package_text)
    record("validation_commands", scripts_ok, "focused UI, visual, and performance commands found" if scripts_ok else "required validation commands unavailable")

    kill_switch = _has_normal_mode_global_motion_kill_switch(css_text)
    record("motion_not_globally_disabled", not kill_switch, "no global motion kill switch" if not kill_switch else "global important animation kill switch detected")

    named_motion_bodies = {
        name: body
        for name, body in re.findall(
            r"export\s+const\s+(PulsingIcon|CountUp|NeuralBeam|DecryptionReveal)\b[\s\S]*?=>\s*\{([\s\S]*?)\n\};",
            animator_text,
            re.I,
        )
    }
    live_motion_signal = re.compile(
        r"useEffect|useState|requestAnimationFrame|setInterval|\bmotion\.|\banimate\s*=|"
        r"\btransition\s*[:=]|animation(?:-name)?\s*:|@keyframes",
        re.I,
    )
    noop_count = sum(
        bool(re.search(r"return\s+null", body, re.I)) or not live_motion_signal.search(body)
        for body in named_motion_bodies.values()
    )
    record("motion_primitives_live", noop_count == 0, "no likely no-op named motion primitives" if noop_count == 0 else "likely no-op named motion primitives detected")

    infinite_count = len(re.findall(r"repeat\s*:\s*Infinity|animation-iteration-count\s*:\s*infinite|\binfinite\b", component_text + "\n" + css_text, re.I))
    record("infinite_motion_governed", infinite_count == 0, "no ungated infinite motion found" if infinite_count == 0 else "infinite motion requires explicit per-unit governance")

    animations_disabled = bool(re.search(r"animations\s*:\s*['\"]disabled['\"]", visual_audit))
    record("visual_audit_observes_motion", not animations_disabled, "visual audit preserves live motion" if not animations_disabled else "visual audit disables animation and cannot prove motion")
    full_page_false = bool(re.search(r"fullPage\s*:\s*false", visual_audit))
    record("visual_audit_full_page", not full_page_false, "full-page visual coverage available" if not full_page_false else "visual audit captures only a partial page")
    stateful_tokens = (".click(", ".hover(", ".focus(", "keyboard.press", "emulateMedia")
    missing_stateful = [token for token in stateful_tokens if token not in visual_audit]
    record("stateful_browser_matrix", not missing_stateful, "stateful browser interactions present" if not missing_stateful else "hover, focus, keyboard, activation, or reduced-motion coverage missing")

    framer_reduced = bool(re.search(r"MotionConfig[\s\S]{0,200}reducedMotion|useReducedMotion", component_text))
    record("framer_reduced_motion", framer_reduced or "framer-motion" not in component_text, "central reduced-motion behavior found" if framer_reduced else "Framer motion lacks a central user reduced-motion policy")

    route_fallback = bool(re.search(r"default\s*:[\s\S]{0,500}(?:<Hero|sectionId\s*=\s*['\"]status)", app_text))
    record("route_identity_fails_closed", not route_fallback, "route mapping has no generic success fallback" if not route_fallback else "generic route fallback can hide wrong component wiring")

    reports_motion = bool(re.search(
        r"\binfiniteMotion\b|\bunboundedMotionSignals\b|findUnboundedMotionSignals",
        ui_audit,
    ))
    threshold_enforced = _source_audit_enforces_motion_threshold(ui_audit)
    threshold_required = profile == "teamstation_ai" or reports_motion
    source_audit_ok = threshold_enforced if threshold_required else True
    record(
        "source_audit_motion_threshold",
        source_audit_ok,
        "motion findings have an enforced failing threshold"
        if source_audit_ok
        else "source audit reports motion findings without an enforced failing threshold",
    )

    failures = [check for check in checks if check["status"] == "failed" and check["severity"] == "error"]
    return {
        "status": "failed" if failures else "passed",
        "target": str(target),
        "profile": profile,
        "checks": checks,
        "summary": {
            "checks": len(checks),
            "passed": sum(check["status"] == "passed" for check in checks),
            "failed": len(failures),
            "noop_motion_primitives": noop_count,
            "infinite_motion_signals": infinite_count,
        },
        "required_next_step": (
            "Create a validated Website Experience Plan and repair one causal failure at a time."
            if failures
            else "Proceed only with a validated plan and rendered evidence."
        ),
        "side_effects": False,
    }


def validate_bundle() -> dict[str, Any]:
    required = [
        SKILL_ROOT / "SKILL.md",
        SKILL_ROOT / "agents/openai.yaml",
        PLAN_SCHEMA_PATH,
        RESULT_SCHEMA_PATH,
        PLAN_EXAMPLE_PATH,
        RESULT_EXAMPLE_PATH,
        REFERENCE_ROOT / "experience-workflow-and-element-inventory.md",
        REFERENCE_ROOT / "motion-and-state-contract.md",
        REFERENCE_ROOT / "visual-qa-performance-accessibility-matrix.md",
        REFERENCE_ROOT / "teamstation-ai-project-profile.md",
        Path(__file__).resolve(),
    ]
    errors: list[str] = []
    for path in required:
        if path.is_symlink() or not path.is_file():
            errors.append(_error("$", "required_bundle_artifact_missing"))
    for path in (PLAN_SCHEMA_PATH, RESULT_SCHEMA_PATH, PLAN_EXAMPLE_PATH, RESULT_EXAMPLE_PATH):
        try:
            _load_json(path)
        except (OSError, UnicodeError, json.JSONDecodeError):
            errors.append(_error("$", "bundle_json_invalid"))
    for path in (
        REFERENCE_ROOT / "experience-workflow-and-element-inventory.md",
        REFERENCE_ROOT / "motion-and-state-contract.md",
        REFERENCE_ROOT / "visual-qa-performance-accessibility-matrix.md",
        REFERENCE_ROOT / "teamstation-ai-project-profile.md",
    ):
        if path.is_file() and len(path.read_text(encoding="utf-8").splitlines()) > 100 and "## Contents" not in path.read_text(encoding="utf-8")[:2000]:
            errors.append(_error("$", "long_reference_missing_contents"))
    try:
        plan = _load_json(PLAN_EXAMPLE_PATH)
        result = _load_json(RESULT_EXAMPLE_PATH)
        errors.extend(validate_pair_documents(plan, result))
    except (OSError, UnicodeError, json.JSONDecodeError):
        errors.append(_error("$", "example_pair_unavailable"))
    return {
        "status": "passed" if not errors else "failed",
        "errors": _dedupe(errors),
        "bundle_sha256": _tree_sha256(SKILL_ROOT) if not errors else None,
        "side_effects": False,
    }


def _tree_sha256(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise RuntimeError("symlinked skill artifact")
        relative = path.relative_to(root)
        generated_python_cache = (
            "__pycache__" in relative.parts
            and path.suffix in {".pyc", ".pyo"}
        )
        if path.is_file() and not generated_python_cache:
            digest.update(path.relative_to(root).as_posix().encode("utf-8"))
            digest.update(hashlib.sha256(path.read_bytes()).hexdigest().encode("ascii"))
    return digest.hexdigest()


def run_self_test() -> dict[str, Any]:
    cases: list[dict[str, Any]] = []

    def case(name: str, passed: bool) -> None:
        cases.append({"name": name, "passed": passed})

    try:
        plan = _load_json(PLAN_EXAMPLE_PATH)
        result = _load_json(RESULT_EXAMPLE_PATH)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return {"status": "failed", "cases": [{"name": "examples_load", "passed": False}], "side_effects": False}
    case("valid_plan", not validate_plan_document(plan))
    case("valid_result", not validate_result_document(result))
    case("valid_pair", not validate_pair_documents(plan, result))

    protected = json.loads(json.dumps(plan))
    protected["objective"] = "Inspect -----BEGIN PRIVATE KEY----- synthetic"
    protected_errors = validate_plan_document(protected)
    case("protected_plan_rejected_without_echo", bool(protected_errors) and "PRIVATE KEY" not in json.dumps(protected_errors))

    oversized_number = json.loads(json.dumps(plan))
    oversized_number["viewports"][0]["width"] = 10**10_000
    case("oversized_integer_rejected_without_crash", bool(validate_plan_document(oversized_number)))

    incomplete = json.loads(json.dumps(result))
    incomplete["visual_fidelity"]["desktop_screenshot_evidence_ids"] = []
    case("complete_without_desktop_evidence_rejected", bool(validate_result_document(incomplete)))

    third_repair = json.loads(json.dumps(result))
    third_repair["repairs"] = [
        {"attempt": index, "failed_gate": "visual", "mechanism": "bounded cause", "change": "bounded repair", "rerun_check_ids": ["check.visual"]}
        for index in (1, 2, 3)
    ]
    case("third_repair_rejected", bool(validate_result_document(third_repair)))

    mismatched = json.loads(json.dumps(result))
    mismatched["plan_id"] = "different.plan"
    case("pair_identity_mismatch_rejected", bool(validate_pair_documents(plan, mismatched)))

    reduced_motion_css = """
@media (prefers-reduced-motion: reduce) {
  .ts-visual-lock *,
  .ts-visual-lock *::before,
  .ts-visual-lock *::after {
    animation: none !important;
    transition-duration: 0ms !important;
  }
}
"""
    normal_mode_kill_css = """
.ts-visual-lock *,
.ts-visual-lock *::before,
.ts-visual-lock *::after {
  animation: none !important;
}
"""
    selector_proximity_css = """
.ts-visual-lock .route-title { color: white; }
.mobile-preview * { animation: none !important; }
"""
    case(
        "reduced_motion_global_override_allowed",
        not _has_normal_mode_global_motion_kill_switch(reduced_motion_css),
    )
    case(
        "normal_mode_global_kill_switch_rejected",
        _has_normal_mode_global_motion_kill_switch(normal_mode_kill_css),
    )
    case(
        "selector_proximity_is_not_global_kill_switch",
        not _has_normal_mode_global_motion_kill_switch(selector_proximity_css),
    )

    scanner_gated_audit = """
const unboundedMotionSignals = findUnboundedMotionSignals(sources);
const hardChecks = [
  ['unbounded motion literals removed', unboundedMotionSignals.length === 0]
];
const report = { hardChecks };
const failed = report.hardChecks.filter((check) => !check.pass);
if (failed.length) {
  process.exit(1);
}
"""
    reporting_only_audit = """
const unboundedMotionSignals = findUnboundedMotionSignals(sources);
const report = { motionGovernance: { unboundedMotionSignals } };
console.log(JSON.stringify(report));
"""
    label_only_audit = """
const hardChecks = [
  ['infinite motion removed', true]
];
const report = { hardChecks };
const failed = report.hardChecks.filter((check) => !check.pass);
if (failed.length) {
  process.exit(1);
}
"""
    case(
        "scanner_backed_motion_threshold_accepted",
        _source_audit_enforces_motion_threshold(scanner_gated_audit),
    )
    case(
        "reporting_only_motion_audit_rejected",
        not _source_audit_enforces_motion_threshold(reporting_only_audit),
    )
    case(
        "motion_label_without_predicate_rejected",
        not _source_audit_enforces_motion_threshold(label_only_audit),
    )

    with tempfile.TemporaryDirectory() as temporary_directory:
        target = Path(temporary_directory)
        (target / "package.json").write_text('{"scripts":{"audit:ui":"x","audit:visual-layout":"x","audit:performance":"x"}}', encoding="utf-8")
        (target / "AGENTS.md").write_text("test", encoding="utf-8")
        generic_audit = audit_target(target)
        case("audit_is_read_only_and_structured", generic_audit.get("side_effects") is False and isinstance(generic_audit.get("checks"), list))

    failed = [item for item in cases if not item["passed"]]
    return {"status": "failed" if failed else "passed", "cases": cases, "side_effects": False}


def _read_contract(path_text: str) -> Any:
    path = Path(path_text).expanduser()
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 2_000_000:
        raise RuntimeError("contract file unavailable or exceeds limit")
    return _load_json(path)


def _contract_report(kind: str, errors: list[str]) -> dict[str, Any]:
    return {
        "status": "valid" if not errors else "invalid",
        "contract": kind,
        "valid": not errors,
        "errors": _dedupe(errors),
        "contract_echoed": False,
        "side_effects": False,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate or audit the TeamStation Website Experience Harness")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("bundle")
    subparsers.add_parser("self-test")
    for name in ("plan", "result"):
        command = subparsers.add_parser(name)
        command.add_argument("--input", required=True)
    pair = subparsers.add_parser("pair")
    pair.add_argument("--plan", required=True)
    pair.add_argument("--result", required=True)
    audit = subparsers.add_parser("audit")
    audit.add_argument("--target", required=True)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    try:
        if args.command == "bundle":
            report = validate_bundle()
        elif args.command == "self-test":
            report = run_self_test()
        elif args.command == "plan":
            report = _contract_report("plan", validate_plan_document(_read_contract(args.input)))
        elif args.command == "result":
            report = _contract_report("result", validate_result_document(_read_contract(args.input)))
        elif args.command == "pair":
            report = _contract_report(
                "pair",
                validate_pair_documents(_read_contract(args.plan), _read_contract(args.result)),
            )
        else:
            report = audit_target(Path(args.target))
    except (OSError, UnicodeError, ValueError, RuntimeError, json.JSONDecodeError):
        report = {
            "status": "blocked",
            "errors": ["input_unavailable_or_invalid"],
            "contract_echoed": False,
            "side_effects": False,
        }
    print(json.dumps(report, indent=2, sort_keys=True))
    raise SystemExit(0 if report.get("status") in {"passed", "valid"} else 1)


if __name__ == "__main__":
    main()
