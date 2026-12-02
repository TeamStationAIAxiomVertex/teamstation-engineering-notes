#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[1]
ROOT = SKILL_DIR.parents[2]
SKILL_PATH = SKILL_DIR / "SKILL.md"
OPENAI_PATH = SKILL_DIR / "agents/openai.yaml"
CONFIG_PATH = ROOT / "docs/teamstation-agent-core/meta-harness/harness.config.yaml"
SCHEMA_PATH = ROOT / "docs/teamstation-agent-core/meta-harness/schemas/gauntlet-evaluation.schema.json"
CALIBRATION_PATH = ROOT / "docs/teamstation-agent-core/meta-harness/calibration/gauntlet-contract-cases.json"
SERVER_PATH = ROOT / "teamstation-brain-mcp/server.py"
SOURCE_MANIFEST = ROOT / "teamstation-agent-core.manifest.json"
INSTALLED_MANIFEST = ROOT / ".agents/teamstation-agent-core.manifest.json"
VOICE_SKILL_PATH = ROOT / ".agents/skills/teamstation-voice-prosthetic/SKILL.md"
VOICE_CONTRACT_PATH = (
    ROOT
    / ".agents/skills/teamstation-voice-prosthetic/references/voice-prosthetic-contract.json"
)
VOICE_VALIDATOR_PATH = (
    ROOT
    / ".agents/skills/teamstation-voice-prosthetic/scripts/validate_voice_prosthetic.py"
)
VOICE_RESOURCE_SHA256 = (
    "fed86bd6feb17a074be64709b147c15ad0449b2b7449a0f9bcdac7d7c747e7c8"
)
PORTABLE_PROTECTED_BUNDLE = {
    ".agents/skills/teamstation-universal-agent-harness": "directory",
    ".agents/skills/mco-meta-harness": "directory",
    ".agents/skills/gauntlet-loop": "directory",
    ".agents/skills/teamstation-web-experience-harness": "directory",
    ".agents/skills/teamstation-voice-prosthetic": "directory",
    "docs/teamstation-agent-core/meta-harness": "directory",
}
INTEGRATED_SKILLS = (
    ROOT / ".agents/skills/mco-meta-harness/SKILL.md",
    ROOT / ".agents/skills/meta-control-loop/SKILL.md",
    ROOT / ".agents/skills/teamstation-agent-core/SKILL.md",
    ROOT / ".agents/skills/teamstation-build-verify-deploy-loop/SKILL.md",
    ROOT / ".agents/skills/teamstation-memory-governance-loop/SKILL.md",
    ROOT / ".agents/skills/teamstation-product-evolution-loop/SKILL.md",
    ROOT / ".agents/skills/teamstation-rd-learning-loop/SKILL.md",
    ROOT / ".agents/skills/teamstation-market-intelligence-loop/SKILL.md",
)
PROMPT_AND_RUNBOOK_PATHS = (
    ROOT / "AGENTS.md",
    ROOT / "llms.txt",
    ROOT / "README_FOR_DAN.md",
    ROOT / "README_FOR_DAN_ATLAS_GPT.md",
    ROOT / "README_FOR_DAN_LINKEDIN_SALES.md",
    ROOT / "README_FOR_DAN_TEAMSTATION_AI_CONTEXT.md",
    ROOT / "docs/teamstation-agent-core/dan-atlas-gpt-nontechnical-instructions-2026-06-25.md",
    ROOT / "docs/teamstation-agent-core/dan-linkedin-sales-connection-guidelines-2026-06-25.md",
    ROOT / "docs/teamstation-agent-core/business-development/stan-codex-complete-project-instructions.md",
    ROOT / "docs/teamstation-agent-core/business-development/daren-stan-daily-learning-protocol.md",
    ROOT / "docs/teamstation-agent-core/google-drive-ingestion-runbook.md",
    ROOT / "docs/teamstation-agent-core/self-learning-governance-protocol-v1.md",
    ROOT / "docs/teamstation-agent-core/master-self-learning-brain-architecture.md",
    ROOT / "docs/teamstation-agent-core/mcp-schema.md",
)
REQUIRED_SKILL_MARKERS = (
    "teamstation_brain.evaluate_gauntlet_run",
    "teamstation://ontology/contract",
    "teamstation_observability.record_self_learning_event",
    "two focused repair attempts",
    "teamstation.mco.gauntlet",
    "teamstation.gauntlet.contract-cases",
)


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_generated_python_cache(path: Path, root: Path) -> bool:
    relative = path.relative_to(root)
    return (
        "__pycache__" in relative.parts
        and path.suffix in {".pyc", ".pyo"}
    )


def tree_sha256(path: Path) -> str:
    if path.is_symlink():
        raise RuntimeError(f"protected bundle root may not be a symlink: {path}")
    digest = hashlib.sha256()
    candidates = sorted(path.rglob("*"))
    symlinks = [item for item in candidates if item.is_symlink()]
    if symlinks:
        raise RuntimeError(
            f"protected bundle entry may not be a symlink: {symlinks[0]}"
        )
    for item in (
        candidate
        for candidate in candidates
        if candidate.is_file() and not is_generated_python_cache(candidate, path)
    ):
        digest.update(item.relative_to(path).as_posix().encode("utf-8"))
        digest.update(file_sha256(item).encode("ascii"))
    return digest.hexdigest()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Validate the governed Gauntlet skill")
    parser.add_argument(
        "--mode",
        choices=("auto", "source", "portable-installed"),
        default="auto",
        help="Validate the full source integration or an installed portable bundle",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    errors: list[str] = []
    source_available = SOURCE_MANIFEST.is_file()
    portable_available = INSTALLED_MANIFEST.is_file()
    if args.mode == "source":
        mode = "source"
        if not source_available:
            errors.append("explicit source mode requires the source manifest")
    elif args.mode == "portable-installed":
        mode = "portable_installed"
        if not portable_available:
            errors.append("explicit portable installed mode requires .agents/teamstation-agent-core.manifest.json")
    else:
        mode = "source" if source_available else "portable_installed"
        if mode == "portable_installed" and not portable_available:
            errors.append("unable to identify a source or portable installed Gauntlet bundle")

    manifest_path = SOURCE_MANIFEST if mode == "source" else INSTALLED_MANIFEST
    required_files = [
        SKILL_PATH,
        OPENAI_PATH,
        CONFIG_PATH,
        SCHEMA_PATH,
        CALIBRATION_PATH,
        VOICE_SKILL_PATH,
        VOICE_CONTRACT_PATH,
        VOICE_VALIDATOR_PATH,
        manifest_path,
    ]
    if mode == "source":
        required_files.append(SERVER_PATH)
    for path in required_files:
        if not path.is_file():
            errors.append(f"missing required file: {path.relative_to(ROOT)}")

    if errors:
        print(json.dumps({"status": "failed", "mode": mode, "errors": errors}, indent=2))
        return 1

    skill = SKILL_PATH.read_text(encoding="utf-8")
    for marker in REQUIRED_SKILL_MARKERS:
        if marker not in skill:
            errors.append(f"gauntlet skill missing marker: {marker}")

    openai = OPENAI_PATH.read_text(encoding="utf-8")
    if "$gauntlet-loop" not in openai:
        errors.append("agents/openai.yaml default prompt must mention $gauntlet-loop")

    config = CONFIG_PATH.read_text(encoding="utf-8")
    for marker in (
        "gauntlet:",
        "max_repair_attempts: 2",
        "min_aggregate_soft_score: 0.85",
        "min_ontology_grounding_ratio: 1.0",
        "max_protected_regressions: 0",
        "id: teamstation.mco.gauntlet",
        "calibration_set_id: teamstation.gauntlet.contract-cases",
    ):
        if marker not in config:
            errors.append(f"harness config missing marker: {marker}")

    try:
        json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        errors.append(f"gauntlet evaluation schema is invalid JSON: {exc}")
    try:
        calibration = json.loads(CALIBRATION_PATH.read_text(encoding="utf-8"))
        if calibration.get("calibration_set_id") != "teamstation.gauntlet.contract-cases":
            errors.append("gauntlet calibration set ID is not pinned")
    except json.JSONDecodeError as exc:
        errors.append(f"gauntlet calibration set is invalid JSON: {exc}")

    try:
        voice_contract = json.loads(VOICE_CONTRACT_PATH.read_text(encoding="utf-8"))
        voice_resource = voice_contract["resource"]
        voice_quality = voice_contract["quality_profile"]
        if (
            voice_contract.get("contract_id")
            != "teamstation.voice_prosthetic.delivery.v1"
            or voice_resource.get("uri")
            != "voice://prosthetic/agent-instructions"
            or voice_resource.get("version") != "1.1"
            or voice_resource.get("sha256") != VOICE_RESOURCE_SHA256
            or voice_resource.get("always_apply") is not True
            or voice_resource.get("truncation_allowed") is not False
            or voice_contract.get("max_repair_attempts") != 2
            or voice_contract.get("max_request_chars") != 20_000
            or voice_quality.get("id")
            != "teamstation.ncla_v19.bounded_behavior.v1"
            or voice_quality.get("mode") != "bounded_deterministic"
            or voice_quality.get("meaning_and_facts_outrank_style") is not True
            or voice_quality.get("public_proof_report") is not False
            or voice_quality.get("unbounded_regeneration") is not False
            or voice_quality.get("fabricated_metrics") is not False
            or "notification" not in voice_contract.get("apply_route_kinds", [])
            or "translate" not in voice_contract.get("operation_kinds", [])
            or voice_contract.get("receipt_authority")
            != {
                "source": "caller_authored",
                "validation_scope": "caller_receipt_structure_and_content_binding_only",
                "authoritative_execution_evidence": False,
                "authoritative_delivery_gate": "CLOSED",
            }
            or len(voice_contract.get("section_classes", {})) != 23
        ):
            errors.append("Voice Prosthetic v1.1 contract is not pinned")
    except (KeyError, OSError, TypeError, json.JSONDecodeError) as exc:
        errors.append(f"Voice Prosthetic v1.1 contract is invalid: {exc}")

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        integrity = manifest["portable_integrity"]
        entries = integrity["protected_bundle"]
        actual_contract = {
            str(item["path"]): str(item["kind"])
            for item in entries
            if isinstance(item, dict) and "path" in item and "kind" in item
        }
        if (
            integrity.get("schema_version") != 1
            or integrity.get("algorithm") != "sha256"
            or actual_contract != PORTABLE_PROTECTED_BUNDLE
            or len(entries) != len(PORTABLE_PROTECTED_BUNDLE)
        ):
            errors.append("portable integrity protected bundle contract is invalid")
        else:
            for item in entries:
                path = ROOT / str(item["path"])
                if (
                    item["kind"] != "directory"
                    or path.is_symlink()
                    or not path.is_dir()
                    or tree_sha256(path) != str(item.get("expected_sha256") or "")
                ):
                    errors.append(
                        "portable integrity hash mismatch: " + str(item["path"])
                    )
    except (KeyError, OSError, RuntimeError, TypeError, json.JSONDecodeError) as exc:
        errors.append(f"portable integrity manifest error: {exc}")

    if mode == "source":
        server = SERVER_PATH.read_text(encoding="utf-8")
        for marker in (
            "def _get_gauntlet_loop_context_impl",
            "def _evaluate_gauntlet_run_impl",
        ):
            if marker not in server:
                errors.append(f"Brain MCP missing gauntlet implementation: {marker}")

        relation_marker = ".agents/skills/gauntlet-loop/SKILL.md"
        for path in INTEGRATED_SKILLS:
            if not path.is_file():
                errors.append(f"integrated skill missing: {path.relative_to(ROOT)}")
                continue
            if relation_marker not in path.read_text(encoding="utf-8"):
                errors.append(
                    f"integrated skill does not reference gauntlet: {path.relative_to(ROOT)}"
                )

        for path in PROMPT_AND_RUNBOOK_PATHS:
            if not path.is_file():
                errors.append(f"prompt or runbook missing: {path.relative_to(ROOT)}")
                continue
            if relation_marker not in path.read_text(encoding="utf-8"):
                errors.append(
                    f"prompt or runbook does not reference gauntlet: {path.relative_to(ROOT)}"
                )

    report = {
        "status": "failed" if errors else "passed",
        "mode": mode,
        "validated_skill": str(SKILL_PATH.relative_to(ROOT)),
        "integrated_skills": len(INTEGRATED_SKILLS) if mode == "source" else 0,
        "integrated_prompts_and_runbooks": (
            len(PROMPT_AND_RUNBOOK_PATHS) if mode == "source" else 0
        ),
        "voice_prosthetic_version": "1.1",
        "errors": errors,
    }
    print(json.dumps(report, indent=2))
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
