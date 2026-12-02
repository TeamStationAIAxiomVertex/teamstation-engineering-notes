#!/usr/bin/env python3
from __future__ import annotations

import ast
import hashlib
import json
import re
import sys
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = Path(__file__).resolve().parents[4]
SOURCE_MANIFEST = REPO_ROOT / "teamstation-agent-core.manifest.json"
INSTALLED_MANIFEST = REPO_ROOT / ".agents/teamstation-agent-core.manifest.json"
PORTABLE_PROTECTED_BUNDLE = {
    ".agents/skills/teamstation-universal-agent-harness": "directory",
    ".agents/skills/mco-meta-harness": "directory",
    ".agents/skills/gauntlet-loop": "directory",
    ".agents/skills/teamstation-web-experience-harness": "directory",
    ".agents/skills/teamstation-voice-prosthetic": "directory",
    "docs/teamstation-agent-core/meta-harness": "directory",
}
VOICE_RESOURCE_SHA256 = (
    "fed86bd6feb17a074be64709b147c15ad0449b2b7449a0f9bcdac7d7c747e7c8"
)
RESOURCE_GOVERNANCE_V2_HASHES = {
    "docs/teamstation-agent-core/resource-governance-runtime-addendum.md": "c1d6dccbe8baf0aaa5e51b1cc3d21f3f6219d06d70ba8c2878cc477f62691e20",
    ".agents/skills/teamstation-universal-agent-harness/references/resource-governance-runtime-contract.json": "d288d7b0bdea103cae20f145abc39b1ac59b4f7e09d7f5c1147e73c8eba2b576",
    ".agents/skills/teamstation-universal-agent-harness/references/resource-reconciliation-receipt.schema.json": "1bb6c4040771ab76cc382c9dc30772c8a5935b761086f318ff964336cabdffae",
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def is_generated_python_cache(path: Path, root: Path) -> bool:
    relative = path.relative_to(root)
    return (
        "__pycache__" in relative.parts
        and path.suffix in {".pyc", ".pyo"}
    )


def tree_sha256(path: Path) -> str:
    if path.is_symlink():
        raise RuntimeError(f"refusing symlinked protected bundle root: {path}")
    digest = hashlib.sha256()
    candidates = sorted(path.rglob("*"))
    symlinks = [item for item in candidates if item.is_symlink()]
    if symlinks:
        raise RuntimeError(
            f"refusing symlinked protected bundle entry: {symlinks[0]}"
        )
    for item in (
        candidate
        for candidate in candidates
        if candidate.is_file() and not is_generated_python_cache(candidate, path)
    ):
        digest.update(item.relative_to(path).as_posix().encode("utf-8"))
        digest.update(sha256(item).encode("ascii"))
    return digest.hexdigest()


def main() -> None:
    checks: list[dict[str, object]] = []

    def record(check_id: str, passed: bool, detail: str) -> None:
        checks.append({"id": check_id, "passed": passed, "detail": detail})

    source_mode = (
        SOURCE_MANIFEST.is_file()
        and (REPO_ROOT / "scripts/install_teamstation_agent_harness.py").is_file()
        and (REPO_ROOT / "llms.txt").is_file()
    )
    manifest_path = SOURCE_MANIFEST if source_mode else INSTALLED_MANIFEST
    required_files = [
        SKILL_ROOT / "SKILL.md",
        SKILL_ROOT / "agents/openai.yaml",
        SKILL_ROOT / "references/harness-contract.md",
        SKILL_ROOT / "references/control-profiles.json",
        SKILL_ROOT / "references/harness-receipt.schema.json",
        SKILL_ROOT / "references/resource-stewardship-receipt.schema.json",
        SKILL_ROOT / "references/resource-governance-runtime-contract.json",
        SKILL_ROOT / "references/resource-reconciliation-receipt.schema.json",
        SKILL_ROOT / "references/forward-test-cases.json",
        SKILL_ROOT / "scripts/harness_runtime.py",
        REPO_ROOT / "TEAMSTATION_AGENT_HARNESS.md",
        REPO_ROOT / ".agents/skills/mco-meta-harness/SKILL.md",
        REPO_ROOT / ".agents/skills/gauntlet-loop/SKILL.md",
        REPO_ROOT / ".agents/skills/gauntlet-loop/agents/openai.yaml",
        REPO_ROOT / ".agents/skills/gauntlet-loop/scripts/validate_gauntlet_skill.py",
        REPO_ROOT / ".agents/skills/teamstation-web-experience-harness/SKILL.md",
        REPO_ROOT / ".agents/skills/teamstation-web-experience-harness/agents/openai.yaml",
        REPO_ROOT / ".agents/skills/teamstation-web-experience-harness/references/website-experience-plan.schema.json",
        REPO_ROOT / ".agents/skills/teamstation-web-experience-harness/references/website-experience-result.schema.json",
        REPO_ROOT / ".agents/skills/teamstation-web-experience-harness/scripts/validate_web_experience_harness.py",
        REPO_ROOT / ".agents/skills/teamstation-voice-prosthetic/SKILL.md",
        REPO_ROOT
        / ".agents/skills/teamstation-voice-prosthetic/references/voice-prosthetic-contract.json",
        REPO_ROOT
        / ".agents/skills/teamstation-voice-prosthetic/scripts/validate_voice_prosthetic.py",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/MCO_META_HARNESS.md",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/README.md",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/harness.config.yaml",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/domain-adapters.yaml",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/calibration/gauntlet-contract-cases.json",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/examples/marketing-campaign.yaml",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/examples/software-bugfix.yaml",
        REPO_ROOT / "docs/teamstation-agent-core/agentic-squad-policy.md",
        REPO_ROOT / "docs/teamstation-agent-core/website-experience-policy.md",
        REPO_ROOT / "docs/teamstation-agent-core/resource-stewardship-harness-policy.md",
        REPO_ROOT / "docs/teamstation-agent-core/resource-governance-runtime-addendum.md",
        REPO_ROOT / "docs/teamstation-agent-core/agent-swarm-routing-policy.md",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/schemas/agentic-squad-plan.schema.json",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/schemas/agentic-squad-result.schema.json",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/schemas/gauntlet-evaluation.schema.json",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/schemas/insight.schema.json",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/schemas/proposal.schema.json",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/schemas/run.schema.json",
        REPO_ROOT / "docs/teamstation-agent-core/meta-harness/schemas/task.schema.json",
        manifest_path,
    ]
    if source_mode:
        required_files.extend(
            [
                REPO_ROOT / "scripts/install_teamstation_agent_harness.py",
                REPO_ROOT / "scripts/test_install_teamstation_agent_harness.py",
                REPO_ROOT / "scripts/rollout_teamstation_agent_harness.py",
                REPO_ROOT / "scripts/test_rollout_teamstation_agent_harness.py",
                REPO_ROOT / "llms.txt",
                REPO_ROOT
                / "docs/teamstation-agent-core/resource-governance-ontology-candidates.md",
            ]
        )
    missing = [str(path.relative_to(REPO_ROOT)) for path in required_files if not path.is_file()]
    record("required_files", not missing, "missing=" + ",".join(missing) if missing else "all present")

    if missing:
        finish(checks)

    skill_text = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    contract_text = (SKILL_ROOT / "references/harness-contract.md").read_text(encoding="utf-8")
    resource_stewardship_text = (
        REPO_ROOT / "docs/teamstation-agent-core/resource-stewardship-harness-policy.md"
    ).read_text(encoding="utf-8")
    resource_governance_text = (
        REPO_ROOT / "docs/teamstation-agent-core/resource-governance-runtime-addendum.md"
    ).read_text(encoding="utf-8")
    resource_governance_ontology_text = (
        (
            REPO_ROOT
            / "docs/teamstation-agent-core/resource-governance-ontology-candidates.md"
        ).read_text(encoding="utf-8")
        if source_mode
        else ""
    )
    quickstart_text = (REPO_ROOT / "TEAMSTATION_AGENT_HARNESS.md").read_text(encoding="utf-8")
    llms_text = (
        (REPO_ROOT / "llms.txt").read_text(encoding="utf-8") if source_mode else ""
    )
    installer_text = (
        (REPO_ROOT / "scripts/install_teamstation_agent_harness.py").read_text(encoding="utf-8")
        if source_mode
        else ""
    )
    rollout_text = (
        (REPO_ROOT / "scripts/rollout_teamstation_agent_harness.py").read_text(encoding="utf-8")
        if source_mode
        else ""
    )
    runtime_text = (SKILL_ROOT / "scripts/harness_runtime.py").read_text(encoding="utf-8")
    voice_skill_text = (
        REPO_ROOT / ".agents/skills/teamstation-voice-prosthetic/SKILL.md"
    ).read_text(encoding="utf-8")

    frontmatter = re.match(r"^---\nname: ([a-z0-9-]+)\ndescription: (.+?)\n---\n", skill_text, re.DOTALL)
    record(
        "skill_frontmatter",
        bool(frontmatter and frontmatter.group(1) == "teamstation-universal-agent-harness"),
        "valid name and description" if frontmatter else "invalid frontmatter",
    )
    record("no_placeholders", "TODO" not in skill_text, "no TODO placeholders")

    required_tokens = {
        "ice": ["AC-ICE-1.1.0", "Intent", "Context", "Execution"],
        "mco": ["MCO Meta Harness", "1.1.0"],
        "gauntlet": ["0.85", "two focused repairs", "protected regressions", "teamstation.mco.gauntlet"],
        "ontology": ["teamstation://ontology/contract", "1.3.0"],
        "agentic_squad": ["teamstation://agent-core/agentic-squad", "explicitly authorize", "at most two active agents including the controller", "no nested dispatch", "1.0.0", "expected_sha256"],
        "website_experience": ["teamstation://agent-core/website-experience", "Website Experience Plan", "rendered behavior", "reduced-motion", "two focused repairs"],
        "resource_stewardship": [
            "teamstation://agent-core/resource-stewardship",
            "exact stable handle",
            "TASK_TERMINAL",
            "missing",
            "raw URLs",
            "measured RAM",
            "host",
        ],
        "resource_governance_runtime": [
            "teamstation://resource-governance/runtime-lifecycle/v2",
            "PROPOSED",
            "POLICY_WRITTEN",
            "runtime_enforced=false",
            "get_resource_governance_runtime_context",
            "validate_resource_reconciliation_receipt",
            "no v2 execution prompt",
            "at most two active agents including the controller",
            "no nested dispatch",
            "manual reconciliation",
        ],
        "swarm_compatibility": ["teamstation://agent-core/swarm-routing", "compatibility", "1.2.0"],
        "privacy": ["raw candidate", "credentials", "customer-private", "private chain-of-thought"],
        "terminal": ["COMPLETE", "PARTIAL", "BLOCKED", "FAILED"],
        "activation": ["trivial", "lightweight", "material_system", "classification is uncertain"],
        "receipt": ["harness-receipt.schema.json", "baseline_id", "hypothesis_id", "terminal_status"],
        "offline": ["degraded", "non-release", "harness_runtime.py"],
        "verifier": ["second_pass_verification", "separate agent, model, or isolated context"],
        "voice_prosthetic": [
            ".agents/skills/teamstation-voice-prosthetic/SKILL.md",
            "voice://prosthetic/agent-instructions",
            "independently of materiality",
            "separate exact approval",
            VOICE_RESOURCE_SHA256,
        ],
    }
    combined = (
        skill_text
        + "\n"
        + contract_text
        + "\n"
        + resource_stewardship_text
        + "\n"
        + resource_governance_text
    )
    for check_id, tokens in required_tokens.items():
        absent = [token for token in tokens if token not in combined]
        record(check_id, not absent, "missing=" + ",".join(absent) if absent else "required tokens present")
    ontology_candidate_count = len(
        re.findall(r"(?m)^\d+\. `", resource_governance_ontology_text)
    )
    ontology_candidate_ok = not source_mode or (
        ontology_candidate_count == 14
        and "ontology_integration: not_applied" in resource_governance_ontology_text
        and "okf_promotion: not_applied" in resource_governance_ontology_text
        and "github_main_provenance: false" in resource_governance_ontology_text
        and "ResourceReceipt PROVES ResourceReconciliation"
        in resource_governance_ontology_text
        and "cannot prove resource ownership" in resource_governance_ontology_text
    )
    record(
        "resource_governance_ontology_candidates",
        ontology_candidate_ok,
        (
            (
                "14 candidate statements preserve the host-proof and non-promotion boundary"
                if source_mode
                else "source-only ontology candidates are not part of the portable bundle"
            )
            if ontology_candidate_ok
            else f"candidate_count={ontology_candidate_count} or proof boundary missing"
        ),
    )

    start_marker = "<!-- TEAMSTATION_GOVERNED_AGENT_EXECUTION_START -->"
    end_marker = "<!-- TEAMSTATION_GOVERNED_AGENT_EXECUTION_END -->"
    record(
        "execution_phrase",
        quickstart_text.count(start_marker) == 1 and quickstart_text.count(end_marker) == 1,
        "one bounded universal execution phrase",
    )
    portable_manifest_locator = ".agents/teamstation-agent-core.manifest.json"
    record(
        "portable_manifest_locator",
        portable_manifest_locator in quickstart_text
        and (not source_mode or portable_manifest_locator in installer_text),
        (
            f"using {manifest_path.relative_to(REPO_ROOT)}; portable fallback is documented"
        ),
    )

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        skill_entry = next(
            (item for item in manifest.get("mandatory_skills", []) if item.get("name") == "teamstation-universal-agent-harness"),
            None,
        )
        voice_entry = next(
            (
                item
                for item in manifest.get("mandatory_skills", [])
                if item.get("name") == "teamstation-voice-prosthetic"
            ),
            None,
        )
        manifest_ok = bool(
            skill_entry
            and skill_entry.get("path") == ".agents/skills/teamstation-universal-agent-harness/SKILL.md"
            and skill_entry.get("version") == "1.4.0"
            and skill_entry.get("validator")
            == ".agents/skills/teamstation-universal-agent-harness/scripts/validate_harness.py"
            and voice_entry
            and voice_entry.get("path")
            == ".agents/skills/teamstation-voice-prosthetic/SKILL.md"
            and voice_entry.get("validator")
            == ".agents/skills/teamstation-voice-prosthetic/scripts/validate_voice_prosthetic.py"
        )
        record(
            "manifest_registration",
            manifest_ok,
            "Universal and Voice Prosthetic skills registered"
            if manifest_ok
            else "Universal or Voice Prosthetic registration missing",
        )
        website_entry = next(
            (item for item in manifest.get("mandatory_skills", []) if item.get("name") == "teamstation-web-experience-harness"),
            None,
        )
        website_manifest_ok = bool(
            website_entry
            and website_entry.get("path")
            == ".agents/skills/teamstation-web-experience-harness/SKILL.md"
            and website_entry.get("validator")
            == ".agents/skills/teamstation-web-experience-harness/scripts/validate_web_experience_harness.py"
        )
        record(
            "website_experience_manifest_registration",
            website_manifest_ok,
            "website experience skill registered" if website_manifest_ok else "registration missing",
        )
        resource_entry = manifest.get("resource_stewardship", {})
        resource_manifest_ok = bool(
            resource_entry.get("source_doc")
            == "docs/teamstation-agent-core/resource-stewardship-harness-policy.md"
            and resource_entry.get("resource_uri")
            == "teamstation://agent-core/resource-stewardship"
            and resource_entry.get("policy_id")
            == "teamstation.agent_core.resource_stewardship"
            and resource_entry.get("version") == "1.0.0"
            and resource_entry.get("activation") == "always_on_for_browser_use"
            and resource_entry.get("schemas", {}).get("receipt", {}).get("path")
            == ".agents/skills/teamstation-universal-agent-harness/references/resource-stewardship-receipt.schema.json"
            and resource_entry.get("schemas", {}).get("receipt", {}).get("resource_uri")
            == "teamstation://agent-core/resource-stewardship/schema"
        )
        record(
            "resource_stewardship_manifest_registration",
            resource_manifest_ok,
            "Resource Stewardship policy and receipt contract registered"
            if resource_manifest_ok
            else "Resource Stewardship manifest registration missing or invalid",
        )
        runtime_entry = manifest.get("resource_governance_runtime", {})
        runtime_artifacts = runtime_entry.get("artifacts", {})
        runtime_surfaces = runtime_entry.get("mcp_surfaces", {})
        resource_governance_manifest_ok = bool(
            runtime_entry.get("source_doc")
            == "docs/teamstation-agent-core/resource-governance-runtime-addendum.md"
            and runtime_entry.get("resource_uri")
            == "teamstation://resource-governance/runtime-lifecycle/v2"
            and runtime_entry.get("policy_id")
            == "teamstation.agent_core.resource_governance_runtime"
            and runtime_entry.get("version") == "2.0.0"
            and runtime_entry.get("status") == "PROPOSED"
            and runtime_entry.get("rollout_stage") == "POLICY_WRITTEN"
            and runtime_entry.get("runtime_enforced") is False
            and runtime_entry.get("extends", {}).get("policy_id")
            == "teamstation.agent_core.resource_stewardship"
            and runtime_entry.get("extends", {}).get("policy_version") == "1.0.0"
            and runtime_entry.get("extends", {}).get("competing_installed_policy") is False
            and runtime_entry.get("context_tool")
            == "get_resource_governance_runtime_context"
            and runtime_entry.get("receipt_validator_tool")
            == "validate_resource_reconciliation_receipt"
            and set(runtime_surfaces.get("resources", []))
            == {
                "teamstation://resource-governance/runtime-lifecycle/v2",
                "teamstation://resource-governance/runtime-lifecycle/v2/contract",
                "teamstation://resource-governance/runtime-lifecycle/v2/schema",
            }
            and set(runtime_surfaces.get("tools", []))
            == {
                "get_resource_governance_runtime_context",
                "validate_resource_reconciliation_receipt",
            }
            and runtime_surfaces.get("prompts") == []
            and runtime_artifacts.get("contract", {}).get("path")
            == ".agents/skills/teamstation-universal-agent-harness/references/resource-governance-runtime-contract.json"
            and runtime_artifacts.get("receipt_schema", {}).get("path")
            == ".agents/skills/teamstation-universal-agent-harness/references/resource-reconciliation-receipt.schema.json"
        )
        record(
            "resource_governance_runtime_manifest_registration",
            resource_governance_manifest_ok,
            "proposed v2 static extension registered without runtime authority"
            if resource_governance_manifest_ok
            else "Resource Governance Runtime v2 manifest registration missing or invalid",
        )
    except (json.JSONDecodeError, OSError) as exc:
        record("manifest_registration", False, f"manifest error: {exc}")

    record(
        "llms_registration",
        not source_mode
        or all(
            path in llms_text
            for path in (
                ".agents/skills/teamstation-universal-agent-harness/SKILL.md",
                ".agents/skills/teamstation-voice-prosthetic/SKILL.md",
                "docs/teamstation-agent-core/resource-stewardship-harness-policy.md",
                "teamstation://agent-core/resource-stewardship",
                "docs/teamstation-agent-core/resource-governance-runtime-addendum.md",
                "teamstation://resource-governance/runtime-lifecycle/v2",
            )
        ),
        "source registration valid" if source_mode else "not applicable in portable install",
    )

    try:
        if source_mode:
            ast.parse(installer_text)
        record("installer_syntax", True, "valid Python syntax")
    except SyntaxError as exc:
        record("installer_syntax", False, str(exc))

    try:
        if source_mode:
            ast.parse(rollout_text)
        record("rollout_syntax", True, "valid Python syntax")
    except SyntaxError as exc:
        record("rollout_syntax", False, str(exc))

    try:
        ast.parse(runtime_text)
        record("runtime_syntax", True, "valid Python syntax")
    except SyntaxError as exc:
        record("runtime_syntax", False, str(exc))

    for name in (
        "control-profiles.json",
        "harness-receipt.schema.json",
        "resource-stewardship-receipt.schema.json",
        "resource-governance-runtime-contract.json",
        "resource-reconciliation-receipt.schema.json",
        "forward-test-cases.json",
    ):
        try:
            json.loads((SKILL_ROOT / "references" / name).read_text(encoding="utf-8"))
            record(f"json_{name}", True, "valid JSON")
        except (json.JSONDecodeError, OSError) as exc:
            record(f"json_{name}", False, str(exc))

    try:
        voice_contract = json.loads(
            (
                REPO_ROOT
                / ".agents/skills/teamstation-voice-prosthetic/references/voice-prosthetic-contract.json"
            ).read_text(encoding="utf-8")
        )
        voice_resource = voice_contract["resource"]
        voice_quality = voice_contract["quality_profile"]
        voice_contract_valid = (
            voice_contract.get("contract_id")
            == "teamstation.voice_prosthetic.delivery.v1"
            and voice_resource.get("uri")
            == "voice://prosthetic/agent-instructions"
            and voice_resource.get("version") == "1.1"
            and voice_resource.get("sha256") == VOICE_RESOURCE_SHA256
            and voice_resource.get("always_apply") is True
            and voice_resource.get("truncation_allowed") is False
            and voice_contract.get("max_repair_attempts") == 2
            and voice_contract.get("max_request_chars") == 20_000
            and voice_quality.get("id")
            == "teamstation.ncla_v19.bounded_behavior.v1"
            and voice_quality.get("mode") == "bounded_deterministic"
            and voice_quality.get("meaning_and_facts_outrank_style") is True
            and voice_quality.get("public_proof_report") is False
            and voice_quality.get("unbounded_regeneration") is False
            and voice_quality.get("fabricated_metrics") is False
            and "notification" in voice_contract.get("apply_route_kinds", [])
            and "translate" in voice_contract.get("operation_kinds", [])
            and voice_contract.get("receipt_authority")
            == {
                "source": "caller_authored",
                "validation_scope": "caller_receipt_structure_and_content_binding_only",
                "authoritative_execution_evidence": False,
                "authoritative_delivery_gate": "CLOSED",
            }
            and len(voice_contract.get("section_classes", {})) == 23
            and "This is the only active TeamStation authorship harness."
            in voice_skill_text
        )
        record(
            "voice_prosthetic_contract",
            voice_contract_valid,
            "Voice Prosthetic v1.1 identity, bounded NCLA v19 quality profile, route gate, and 23-section contract pinned"
            if voice_contract_valid
            else "Voice Prosthetic v1.1 contract mismatch",
        )
    except (KeyError, OSError, TypeError, json.JSONDecodeError) as exc:
        record("voice_prosthetic_contract", False, f"voice contract error: {exc}")

    try:
        voice_validator_text = (
            REPO_ROOT
            / ".agents/skills/teamstation-voice-prosthetic/scripts/validate_voice_prosthetic.py"
        ).read_text(encoding="utf-8")
        ast.parse(voice_validator_text)
        record(
            "voice_prosthetic_validator_syntax",
            True,
            "Voice Prosthetic validator has valid Python syntax; execution follows integrity verification",
        )
    except (OSError, UnicodeError, SyntaxError) as exc:
        record(
            "voice_prosthetic_validator_syntax",
            False,
            f"voice validator syntax error: {exc}",
        )

    record(
        "installer_preflight",
        not source_mode
        or all(
            token in installer_text
            for token in (
                "--dry-run",
                "build_plan",
                "git_inventory",
                "agents_proposed_diff",
                "resource-stewardship-harness-policy.md",
                "resource-governance-runtime-addendum.md",
                "resource-governance-runtime-contract.json",
                "resource-reconciliation-receipt.schema.json",
            )
        ),
        (
            "preflight, inventory, dry-run, and proposed diff present"
            if source_mode
            else "not applicable in portable install"
        ),
    )
    record(
        "agentic_squad_rollout",
        not source_mode
        or all(
            token in installer_text + "\n" + rollout_text
            for token in (
                "agentic-squad-policy.md",
                "--apply",
                "--allow-dirty",
                "skipped_dirty",
                "source.github.registry.json",
            )
        ),
        (
            "governed Agentic Squad artifact and registry rollout controls present"
            if source_mode
            else "portable managed bundle present"
        ),
    )

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        squad = manifest["agentic_squad"]
        website = manifest["website_experience"]
        resource_stewardship = manifest["resource_stewardship"]
        resource_governance = manifest["resource_governance_runtime"]
        swarm = manifest["agent_swarm_routing"]
        pin_checks = [
            (
                REPO_ROOT / squad["source_doc"],
                squad["expected_sha256"],
            ),
            (
                REPO_ROOT / squad["schemas"]["plan"]["path"],
                squad["schemas"]["plan"]["expected_sha256"],
            ),
            (
                REPO_ROOT / squad["schemas"]["result"]["path"],
                squad["schemas"]["result"]["expected_sha256"],
            ),
            (
                REPO_ROOT / swarm["source_doc"],
                swarm["expected_sha256"],
            ),
            (
                REPO_ROOT / website["source_doc"],
                website["expected_sha256"],
            ),
            (
                REPO_ROOT / website["schemas"]["plan"]["path"],
                website["schemas"]["plan"]["expected_sha256"],
            ),
            (
                REPO_ROOT / website["schemas"]["result"]["path"],
                website["schemas"]["result"]["expected_sha256"],
            ),
            (
                REPO_ROOT / resource_stewardship["source_doc"],
                resource_stewardship["expected_sha256"],
            ),
            (
                REPO_ROOT / resource_stewardship["schemas"]["receipt"]["path"],
                resource_stewardship["schemas"]["receipt"]["expected_sha256"],
            ),
            (
                REPO_ROOT / resource_governance["source_doc"],
                resource_governance["expected_sha256"],
            ),
            (
                REPO_ROOT / resource_governance["artifacts"]["contract"]["path"],
                resource_governance["artifacts"]["contract"]["expected_sha256"],
            ),
            (
                REPO_ROOT
                / resource_governance["artifacts"]["receipt_schema"]["path"],
                resource_governance["artifacts"]["receipt_schema"]["expected_sha256"],
            ),
        ]
        pins_valid = all(path.is_file() and sha256(path) == expected for path, expected in pin_checks)
        pins_valid = pins_valid and all(
            sha256(REPO_ROOT / path) == expected
            for path, expected in RESOURCE_GOVERNANCE_V2_HASHES.items()
        )
        record(
            "portable_hash_pins",
            pins_valid,
            "policy and schema hashes match installed manifest" if pins_valid else "hash mismatch",
        )
    except (KeyError, OSError, json.JSONDecodeError) as exc:
        record("portable_hash_pins", False, f"manifest pin error: {exc}")

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        integrity = manifest["portable_integrity"]
        entries = integrity["protected_bundle"]
        actual_contract = {
            str(item["path"]): str(item["kind"])
            for item in entries
            if isinstance(item, dict) and "path" in item and "kind" in item
        }
        contract_valid = (
            integrity.get("schema_version") == 1
            and integrity.get("algorithm") == "sha256"
            and actual_contract == PORTABLE_PROTECTED_BUNDLE
            and len(entries) == len(PORTABLE_PROTECTED_BUNDLE)
        )
        mismatches: list[str] = []
        if contract_valid:
            for item in entries:
                path = REPO_ROOT / str(item["path"])
                expected = str(item.get("expected_sha256") or "")
                if (
                    item["kind"] != "directory"
                    or path.is_symlink()
                    or not path.is_dir()
                    or tree_sha256(path) != expected
                ):
                    mismatches.append(str(item["path"]))
        record(
            "portable_managed_bundle_integrity",
            contract_valid and not mismatches,
            (
                "Universal, MCO, Gauntlet, Website Experience, Voice Prosthetic, config, schemas, and calibration match the installed integrity lock"
                if contract_valid and not mismatches
                else "invalid contract or hash mismatch=" + ",".join(mismatches)
            ),
        )
    except (KeyError, OSError, RuntimeError, TypeError, json.JSONDecodeError) as exc:
        record(
            "portable_managed_bundle_integrity",
            False,
            f"portable integrity error: {exc}",
        )

    finish(checks)


def finish(checks: list[dict[str, object]]) -> None:
    failed = [check for check in checks if not check["passed"]]
    print(json.dumps({"status": "failed" if failed else "passed", "checks": checks}, indent=2))
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
