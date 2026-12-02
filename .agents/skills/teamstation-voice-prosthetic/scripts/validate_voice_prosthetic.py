#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any


SKILL_ROOT = Path(__file__).resolve().parents[1]
CONTRACT_PATH = SKILL_ROOT / "references/voice-prosthetic-contract.json"
ALLOWED_SECTION_STATUSES = {"PASS", "N/A", "FAIL", "PENDING"}
CALLER_RECEIPT_VALIDATION_SCOPE = "caller_receipt_structure_and_content_binding_only"
QUALITY_VALIDATION_SCOPE = "bounded_ncla_v19_behavioral_quality"
CONTRACT_SHA256 = "300fef5345a76c4a07648ca4d639f98bdcd52a4731e7a7588dcd71ed045f72d2"
QUALITY_PROFILE_SHA256 = "d59007ff3bd131cf5fc64ab4a2369da898689782d661dfa8d90b684db5d014e5"
WORD_PATTERN = re.compile(r"[^\W_]+(?:['’][^\W_]+)?|\d+", re.UNICODE)
ALPHA_WORD_PATTERN = re.compile(r"[^\W\d_]+", re.UNICODE)
SERVER_OWNED_EVIDENCE_REQUIRED = (
    "A trusted server-owned execution ledger must independently attest every required "
    "section before an authoritative delivery gate can open."
)


def load_contract(path: Path = CONTRACT_PATH) -> dict[str, Any]:
    raw_contract = path.read_bytes()
    if hashlib.sha256(raw_contract).hexdigest() != CONTRACT_SHA256:
        raise ValueError("invalid_contract_sha256")
    payload = json.loads(raw_contract.decode("utf-8"))
    if payload.get("schema_version") != 1:
        raise ValueError("unsupported_contract_schema")
    resource = payload.get("resource")
    if not isinstance(resource, dict):
        raise ValueError("missing_resource_contract")
    if resource.get("uri") != "voice://prosthetic/agent-instructions":
        raise ValueError("invalid_resource_uri")
    if resource.get("version") != "1.1":
        raise ValueError("invalid_resource_version")
    expected_sha = resource.get("sha256")
    if not isinstance(expected_sha, str) or len(expected_sha) != 64:
        raise ValueError("invalid_resource_sha256")
    if resource.get("always_apply") is not True:
        raise ValueError("always_apply_required")
    quality_profile = payload.get("quality_profile")
    expected_quality_fields = {
        "id",
        "source_document_id",
        "source_title",
        "mode",
        "meaning_and_facts_outrank_style",
        "public_proof_report",
        "unbounded_regeneration",
        "fabricated_metrics",
        "forbidden_phrases",
        "generic_ai_phrases",
        "generic_ai_hype_terms",
        "generic_ai_hype_term_threshold",
        "generic_ai_announcement_emotion_terms",
        "generic_ai_announcement_action_terms",
        "generic_ai_impact_verbs",
        "generic_ai_outcome_terms",
        "generic_ai_corporate_frames",
        "generic_ai_pattern_score_threshold",
        "preferred_sentence_word_range",
        "short_sentence_max_words",
        "fragment_burst_min_sentences",
        "fragment_burst_ratio_milli",
        "fragment_burst_exempt_routes",
        "max_reported_sentence_lengths",
    }
    if not isinstance(quality_profile, dict) or set(quality_profile) != expected_quality_fields:
        raise ValueError("invalid_quality_profile_fields")
    if quality_profile.get("id") != "teamstation.ncla_v19.bounded_behavior.v1":
        raise ValueError("invalid_quality_profile_id")
    if quality_profile.get("mode") != "bounded_deterministic":
        raise ValueError("invalid_quality_profile_mode")
    if (
        quality_profile.get("source_document_id")
        != "1LfPpA4bNMm1VVjgZOPKCMM0-NgNlPU399GA6IQK_BZM"
    ):
        raise ValueError("invalid_quality_source_document_id")
    if quality_profile.get("source_title") != "NCLA 19 Humanizer  text Prompt instructions":
        raise ValueError("invalid_quality_source_title")
    expected_quality_switches = {
        "meaning_and_facts_outrank_style": True,
        "public_proof_report": False,
        "unbounded_regeneration": False,
        "fabricated_metrics": False,
    }
    if any(quality_profile.get(key) is not value for key, value in expected_quality_switches.items()):
        raise ValueError("unsafe_quality_profile_switch")
    profile_digest = hashlib.sha256(
        json.dumps(
            quality_profile,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        ).encode("utf-8")
    ).hexdigest()
    if profile_digest != QUALITY_PROFILE_SHA256:
        raise ValueError("invalid_quality_profile_sha256")
    for phrase_field in (
        "forbidden_phrases",
        "generic_ai_phrases",
        "generic_ai_hype_terms",
        "generic_ai_announcement_emotion_terms",
        "generic_ai_announcement_action_terms",
        "generic_ai_impact_verbs",
        "generic_ai_outcome_terms",
        "generic_ai_corporate_frames",
    ):
        phrases = quality_profile.get(phrase_field)
        if (
            not isinstance(phrases, list)
            or not phrases
            or len(set(phrases)) != len(phrases)
            or any(not isinstance(item, str) or not item.strip() or len(item) > 160 for item in phrases)
        ):
            raise ValueError(f"invalid_{phrase_field}")
    preferred_range = quality_profile.get("preferred_sentence_word_range")
    if (
        not isinstance(preferred_range, list)
        or len(preferred_range) != 2
        or any(_safe_integer(value) is None for value in preferred_range)
        or not 1 <= preferred_range[0] <= preferred_range[1] <= 100
    ):
        raise ValueError("invalid_preferred_sentence_word_range")
    bounded_integer_fields = {
        "generic_ai_hype_term_threshold": (1, 100),
        "generic_ai_pattern_score_threshold": (1, 100),
        "short_sentence_max_words": (1, 20),
        "fragment_burst_min_sentences": (2, 100),
        "fragment_burst_ratio_milli": (1, 1000),
        "max_reported_sentence_lengths": (1, 128),
    }
    for field, (minimum, maximum) in bounded_integer_fields.items():
        value = _safe_integer(quality_profile.get(field))
        if value is None or not minimum <= value <= maximum:
            raise ValueError(f"invalid_{field}")
    section_classes = payload.get("section_classes")
    if not isinstance(section_classes, dict) or not section_classes:
        raise ValueError("missing_section_classes")
    if any(value not in {"MANDATORY", "CONDITIONAL"} for value in section_classes.values()):
        raise ValueError("invalid_section_class")
    if not isinstance(payload.get("apply_route_kinds"), list) or not payload["apply_route_kinds"]:
        raise ValueError("missing_apply_routes")
    if not isinstance(payload.get("exempt_route_kinds"), list) or not payload["exempt_route_kinds"]:
        raise ValueError("missing_exempt_routes")
    route_aliases = payload.get("route_aliases")
    if (
        not isinstance(route_aliases, dict)
        or not route_aliases
        or any(
            not isinstance(alias, str)
            or not alias
            or _normalize_route_kind(alias) != alias
            or not isinstance(target, str)
            or target not in payload["apply_route_kinds"]
            for alias, target in route_aliases.items()
        )
        or set(route_aliases) & (set(payload["apply_route_kinds"]) | set(payload["exempt_route_kinds"]))
    ):
        raise ValueError("invalid_route_aliases")
    if not isinstance(payload.get("operation_kinds"), list) or not payload["operation_kinds"]:
        raise ValueError("missing_operation_kinds")
    if any(not isinstance(item, str) or not item for item in payload["operation_kinds"]):
        raise ValueError("invalid_operation_kinds")
    if not isinstance(payload.get("max_content_chars"), int) or not 1 <= payload["max_content_chars"] <= 200_000:
        raise ValueError("invalid_max_content_chars")
    if not isinstance(payload.get("max_request_chars"), int) or not 1 <= payload["max_request_chars"] <= 50_000:
        raise ValueError("invalid_max_request_chars")
    receipt_authority = payload.get("receipt_authority")
    if receipt_authority != {
        "source": "caller_authored",
        "validation_scope": CALLER_RECEIPT_VALIDATION_SCOPE,
        "authoritative_execution_evidence": False,
        "authoritative_delivery_gate": "CLOSED",
    }:
        raise ValueError("invalid_receipt_authority")
    overlap = set(payload["apply_route_kinds"]) & set(payload["exempt_route_kinds"])
    if overlap:
        raise ValueError("overlapping_route_classes")
    if not set(quality_profile["fragment_burst_exempt_routes"]).issubset(payload["apply_route_kinds"]):
        raise ValueError("invalid_fragment_burst_exempt_routes")
    return payload


def _normalize_route_kind(route_kind: str) -> str:
    return str(route_kind or "").strip().lower().replace("-", "_").replace(" ", "_")


def _canonical_route_kind(route_kind: str, contract: dict[str, Any]) -> str:
    normalized = _normalize_route_kind(route_kind)
    return str(contract["route_aliases"].get(normalized, normalized))


def classify_route(route_kind: str, contract: dict[str, Any] | None = None) -> dict[str, Any]:
    active_contract = contract or load_contract()
    normalized = _canonical_route_kind(route_kind, active_contract)
    if normalized in active_contract["apply_route_kinds"]:
        return {
            "status": "apply",
            "route_kind": normalized,
            "voice_transformation": True,
            "resource_required": True,
            "quality_profile_id": active_contract["quality_profile"]["id"],
            "delivery_gate": "CLOSED",
            "side_effects": False,
        }
    if normalized in active_contract["exempt_route_kinds"]:
        return {
            "status": "exempt",
            "route_kind": normalized,
            "voice_transformation": False,
            "resource_required": False,
            "quality_profile_id": None,
            "delivery_gate": "NOT_APPLICABLE",
            "side_effects": False,
        }
    return {
        "status": "blocked",
        "error": "unknown_route_kind",
        "route_kind": normalized,
        "voice_transformation": False,
        "resource_required": True,
        "quality_profile_id": active_contract["quality_profile"]["id"],
        "delivery_gate": "CLOSED",
        "side_effects": False,
    }


def _safe_integer(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _phrase_present(text: str, phrase: str) -> bool:
    normalized_text = text.casefold().replace("’", "'")
    normalized_phrase = phrase.casefold().replace("’", "'").strip()
    pattern = r"(?<!\w)" + r"\s+".join(re.escape(part) for part in normalized_phrase.split()) + r"(?!\w)"
    return re.search(pattern, normalized_text) is not None


def _blank_preserved_match(match: re.Match[str]) -> str:
    return "".join("\n" if character == "\n" else " " for character in match.group(0))


def _mask_preserved_spans(text: str) -> tuple[str, int]:
    """Exclude explicitly marked verbatim spans from voice-quality enforcement."""
    patterns = (
        re.compile(r"```[\s\S]*?```|~~~[\s\S]*?~~~"),
        re.compile(r"“[^”]*”", re.DOTALL),
        re.compile(r'"(?:\\.|[^"\\])*"', re.DOTALL),
        re.compile(r"`[^`\r\n]+`"),
        re.compile(r"(?m)^[ \t]*>[^\r\n]*(?:\r?\n|$)"),
    )
    masked = text
    count = 0
    for pattern in patterns:
        masked, replacements = pattern.subn(_blank_preserved_match, masked)
        count += replacements
    return masked, count


def _sentence_word_lengths(text: str) -> list[int]:
    sentences = [
        item.strip()
        for item in re.split(r"[.!?]+(?:[\"')\]]+)?(?:\s+|$)|[\r\n]+", text.strip())
        if item.strip()
    ]
    return [len(WORD_PATTERN.findall(sentence)) for sentence in sentences]


def _ratio_milli(numerator: int, denominator: int) -> int:
    return round((numerator / denominator) * 1000) if denominator else 0


def evaluate_content_quality(
    content: str,
    route_kind: str,
    contract: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Run bounded, reproducible NCLA v19 behavior checks without echoing prose."""
    active_contract = contract or load_contract()
    profile = active_contract["quality_profile"]
    text = content if isinstance(content, str) else ""
    normalized_route = _canonical_route_kind(route_kind, active_contract)
    quality_text, preserved_span_count = _mask_preserved_spans(text)
    words = WORD_PATTERN.findall(quality_text)
    sentence_lengths = _sentence_word_lengths(quality_text)
    sentence_count = len(sentence_lengths)
    short_count = sum(
        1 for length in sentence_lengths if length <= int(profile["short_sentence_max_words"])
    )
    preferred_min, preferred_max = profile["preferred_sentence_word_range"]
    preferred_count = sum(
        1 for length in sentence_lengths if preferred_min <= length <= preferred_max
    )
    fragment_ratio = _ratio_milli(short_count, sentence_count)
    fragment_burst = (
        normalized_route not in profile["fragment_burst_exempt_routes"]
        and sentence_count >= int(profile["fragment_burst_min_sentences"])
        and fragment_ratio >= int(profile["fragment_burst_ratio_milli"])
    )
    forbidden_count = sum(
        1 for phrase in profile["forbidden_phrases"] if _phrase_present(quality_text, phrase)
    )
    ai_residue_count = sum(
        1 for phrase in profile["generic_ai_phrases"] if _phrase_present(quality_text, phrase)
    )
    ai_hype_term_count = sum(
        1 for phrase in profile["generic_ai_hype_terms"] if _phrase_present(quality_text, phrase)
    )
    announcement_emotion_count = sum(
        1
        for phrase in profile["generic_ai_announcement_emotion_terms"]
        if _phrase_present(quality_text, phrase)
    )
    announcement_action_count = sum(
        1
        for phrase in profile["generic_ai_announcement_action_terms"]
        if _phrase_present(quality_text, phrase)
    )
    impact_verb_count = sum(
        1 for phrase in profile["generic_ai_impact_verbs"] if _phrase_present(quality_text, phrase)
    )
    outcome_term_count = sum(
        1 for phrase in profile["generic_ai_outcome_terms"] if _phrase_present(quality_text, phrase)
    )
    corporate_frame_count = sum(
        1 for phrase in profile["generic_ai_corporate_frames"] if _phrase_present(quality_text, phrase)
    )
    announcement_frame = announcement_emotion_count > 0 and announcement_action_count > 0
    generic_ai_pattern_score = (
        min(ai_hype_term_count, 3)
        + min(impact_verb_count, 3)
        + min(outcome_term_count, 3)
        + (2 * min(corporate_frame_count, 2))
        + (2 if announcement_frame else 0)
    )
    generic_ai_pattern = (
        generic_ai_pattern_score >= int(profile["generic_ai_pattern_score_threshold"])
        and (
            announcement_frame
            or corporate_frame_count > 0
            or (
                ai_hype_term_count >= 1
                and impact_verb_count >= 2
                and outcome_term_count >= 2
            )
        )
    )

    lowered_words = [word.casefold().replace("’", "'") for word in words]
    stop_words = {
        "about", "after", "again", "also", "because", "before", "being", "from",
        "have", "into", "just", "more", "only", "that", "their", "there", "these",
        "they", "this", "those", "through", "very", "what", "when", "where", "which",
        "while", "with", "would", "your",
    }
    content_words = [word for word in lowered_words if len(word) >= 4 and word not in stop_words]
    content_counts = Counter(content_words)
    repeated_content_tokens = sum(count for count in content_counts.values() if count > 1)
    conjunctions = {
        "and", "but", "because", "so", "while", "although", "when", "if", "which", "that",
        "y", "pero", "porque", "así", "mientras", "aunque", "cuando", "si", "que",
    }
    raw_sentences = [
        item.strip()
        for item in re.split(r"[.!?]+(?:[\"')\]]+)?(?:\s+|$)|[\r\n]+", quality_text.strip())
        if item.strip()
    ]
    layered_count = 0
    for sentence in raw_sentences:
        sentence_words = [word.casefold() for word in ALPHA_WORD_PATTERN.findall(sentence)]
        markers = sentence.count(",") + sentence.count(";") + sentence.count(":")
        markers += sum(1 for word in sentence_words if word in conjunctions)
        if markers >= 2:
            layered_count += 1

    failures: list[str] = []
    if not text.strip():
        failures.append("empty_content")
    if normalized_route not in active_contract["apply_route_kinds"]:
        failures.append("quality_route_not_applicable")
    if forbidden_count:
        failures.append("forbidden_filler_detected")
    if ai_residue_count:
        failures.append("generic_ai_residue_detected")
    if ai_hype_term_count >= int(profile["generic_ai_hype_term_threshold"]):
        failures.append("generic_ai_hype_density_detected")
    if generic_ai_pattern:
        failures.append("generic_ai_pattern_detected")
    if fragment_burst:
        failures.append("fragment_burst_detected")

    report_limit = int(profile["max_reported_sentence_lengths"])
    metrics = {
        "word_count": len(words),
        "sentence_count": sentence_count,
        "sentence_lengths": sentence_lengths[:report_limit],
        "sentence_lengths_truncated": len(sentence_lengths) > report_limit,
        "preferred_sentence_count": preferred_count,
        "preferred_sentence_ratio_milli": _ratio_milli(preferred_count, sentence_count),
        "short_sentence_count": short_count,
        "short_sentence_ratio_milli": fragment_ratio,
        "layered_sentence_count": layered_count,
        "layered_sentence_ratio_milli": _ratio_milli(layered_count, sentence_count),
        "repeated_content_token_ratio_milli": _ratio_milli(
            repeated_content_tokens, len(content_words)
        ),
        "comma_count": quality_text.count(","),
        "period_count": quality_text.count("."),
        "comma_dominant": quality_text.count(",") > quality_text.count("."),
        "preserved_span_count": preserved_span_count,
        "forbidden_phrase_count": forbidden_count,
        "generic_ai_phrase_count": ai_residue_count,
        "generic_ai_hype_term_count": ai_hype_term_count,
        "generic_ai_announcement_emotion_count": announcement_emotion_count,
        "generic_ai_announcement_action_count": announcement_action_count,
        "generic_ai_announcement_frame": announcement_frame,
        "generic_ai_impact_verb_count": impact_verb_count,
        "generic_ai_outcome_term_count": outcome_term_count,
        "generic_ai_corporate_frame_count": corporate_frame_count,
        "generic_ai_pattern_score": generic_ai_pattern_score,
        "generic_ai_pattern_detected": generic_ai_pattern,
        "fragment_burst": fragment_burst,
    }
    return {
        "content_quality_valid": not failures,
        "quality_validation_scope": QUALITY_VALIDATION_SCOPE,
        "quality_profile_id": profile["id"],
        "quality_failures": failures,
        "quality_metrics": metrics,
    }


def _summary_errors(receipt: dict[str, Any], expected_section_count: int) -> list[str]:
    errors: list[str] = []
    totals = receipt.get("totals")
    if not isinstance(totals, dict):
        return ["missing_totals"]
    expected_keys = {"registered", "evaluated", "passed", "conditional_na", "failed", "pending"}
    if set(totals) != expected_keys:
        errors.append("invalid_totals_fields")
        return errors
    values = {key: _safe_integer(totals.get(key)) for key in expected_keys}
    if any(value is None or value < 0 for value in values.values()):
        errors.append("invalid_totals_values")
        return errors
    if values["registered"] != expected_section_count:
        errors.append("registered_count_mismatch")
    if values["evaluated"] != expected_section_count:
        errors.append("evaluated_count_mismatch")
    if values["failed"] != 0:
        errors.append("failed_sections_present")
    if values["pending"] != 0:
        errors.append("pending_sections_present")
    if values["passed"] + values["conditional_na"] != expected_section_count:
        errors.append("resolved_count_mismatch")
    return errors


def validate_receipt(
    receipt: dict[str, Any],
    content: str,
    contract: dict[str, Any] | None = None,
    required_sections: list[str] | None = None,
) -> dict[str, Any]:
    active_contract = contract or load_contract()
    errors: list[str] = []
    text = content if isinstance(content, str) else ""
    if not isinstance(receipt, dict):
        quality = evaluate_content_quality(text, "", active_contract)
        return {
            "status": "invalid",
            "valid": False,
            "receipt_structurally_valid": False,
            "validation_scope": CALLER_RECEIPT_VALIDATION_SCOPE,
            "errors": ["receipt_must_be_object"],
            "route_kind": None,
            "content_sha256": hashlib.sha256(text.encode("utf-8")).hexdigest(),
            **quality,
            "delivery_gate": "CLOSED",
            "delivery_authorized": False,
            "authoritative_execution_evidence": False,
            "side_effects": False,
            "content_echoed": False,
            "contract_echoed": False,
            "required_action": SERVER_OWNED_EVIDENCE_REQUIRED,
        }
    route = classify_route(str(receipt.get("route_kind") or ""), active_contract)
    if route["status"] != "apply":
        errors.append("route_not_applicable_for_delivery_receipt")
    operation = _normalize_route_kind(str(receipt.get("operation", "write") or ""))
    if operation not in active_contract["operation_kinds"]:
        errors.append("invalid_operation_kind")
    resource = active_contract["resource"]
    if receipt.get("contract_id") != active_contract["contract_id"]:
        errors.append("contract_id_mismatch")
    if receipt.get("resource_uri") != resource["uri"]:
        errors.append("resource_uri_mismatch")
    if receipt.get("resource_version") != resource["version"]:
        errors.append("resource_version_mismatch")
    if receipt.get("resource_sha256") != resource["sha256"]:
        errors.append("resource_sha256_mismatch")
    if receipt.get("resource_verified") is not True:
        errors.append("resource_not_verified")
    if receipt.get("resource_truncated") is not False:
        errors.append("truncated_resource_forbidden")

    canonical_sections = list(active_contract["section_classes"])
    expected_sections = required_sections if required_sections is not None else canonical_sections
    if (
        not isinstance(expected_sections, list)
        or not expected_sections
        or any(not isinstance(item, str) or not item for item in expected_sections)
        or len(set(expected_sections)) != len(expected_sections)
    ):
        errors.append("invalid_required_sections")
        expected_sections = canonical_sections
    elif expected_sections != canonical_sections:
        errors.append("resource_section_registry_mismatch")

    registered_sections = receipt.get("registered_sections")
    if registered_sections != expected_sections:
        errors.append("registered_sections_mismatch")
    sections = receipt.get("sections")
    if not isinstance(sections, dict) or set(sections) != set(expected_sections):
        errors.append("section_entries_mismatch")
        sections = {}
    for section_id in expected_sections:
        entry = sections.get(section_id)
        if not isinstance(entry, dict):
            continue
        expected_class = active_contract["section_classes"].get(section_id)
        if entry.get("class") != expected_class:
            errors.append(f"section_class_mismatch:{section_id}")
        status = entry.get("status")
        if status not in ALLOWED_SECTION_STATUSES:
            errors.append(f"invalid_section_status:{section_id}")
            continue
        if expected_class == "MANDATORY" and status != "PASS":
            errors.append(f"mandatory_section_not_passed:{section_id}")
        if expected_class == "CONDITIONAL":
            if status not in {"PASS", "N/A"}:
                errors.append(f"conditional_section_unresolved:{section_id}")
            if status == "N/A" and not str(entry.get("reason") or "").strip():
                errors.append(f"conditional_na_missing_reason:{section_id}")

    errors.extend(_summary_errors(receipt, len(expected_sections)))
    sample_evidence = receipt.get("sample_evidence")
    if not isinstance(sample_evidence, dict):
        errors.append("missing_sample_evidence")
    else:
        mode = sample_evidence.get("mode")
        if mode not in active_contract["sample_modes"]:
            errors.append("invalid_sample_mode")
        count = _safe_integer(sample_evidence.get("authenticated_sample_count"))
        provenance_ids = sample_evidence.get("provenance_ids")
        if count is None or count < 0:
            errors.append("invalid_authenticated_sample_count")
        elif mode == "authenticated_samples":
            if count < 1:
                errors.append("authenticated_samples_not_proven")
            if (
                not isinstance(provenance_ids, list)
                or len(provenance_ids) < count
                or any(not isinstance(item, str) or not item.strip() for item in provenance_ids)
            ):
                errors.append("authenticated_sample_provenance_missing")
            errors.append("authenticated_sample_resolver_unavailable")
        else:
            if count != 0:
                errors.append("fallback_sample_count_must_be_zero")
            if provenance_ids != []:
                errors.append("fallback_provenance_must_be_empty")

    repairs = _safe_integer(receipt.get("repair_attempts"))
    if repairs is None or not 0 <= repairs <= int(active_contract["max_repair_attempts"]):
        errors.append("repair_attempt_limit_exceeded")
    if receipt.get("completion_condition") != "PASS":
        errors.append("completion_condition_not_passed")
    if receipt.get("delivery_gate") != "CLOSED":
        errors.append("caller_receipt_must_keep_delivery_gate_closed")
    if receipt.get("side_effects") is not False:
        errors.append("side_effects_must_be_false")
    if not text.strip():
        errors.append("empty_content")
    if len(text) > int(active_contract["max_content_chars"]):
        errors.append("content_too_large")
    actual_content_sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if receipt.get("content_sha256") != actual_content_sha:
        errors.append("content_sha256_mismatch")
    upper_text = text.upper()
    if any(marker.upper() in upper_text for marker in active_contract["forbidden_output_markers"]):
        errors.append("private_execution_data_in_content")

    quality = evaluate_content_quality(text, route.get("route_kind") or "", active_contract)
    structurally_valid = not errors
    status = "structurally_valid" if structurally_valid else "invalid"
    return {
        "status": status,
        "valid": False,
        "receipt_structurally_valid": structurally_valid,
        "validation_scope": CALLER_RECEIPT_VALIDATION_SCOPE,
        "errors": errors,
        "route_kind": route.get("route_kind"),
        "content_sha256": actual_content_sha,
        **quality,
        "delivery_gate": "CLOSED",
        "delivery_authorized": False,
        "authoritative_execution_evidence": False,
        "side_effects": False,
        "content_echoed": False,
        "contract_echoed": False,
        "required_action": SERVER_OWNED_EVIDENCE_REQUIRED,
    }


def _structurally_valid_receipt(content: str, contract: dict[str, Any]) -> dict[str, Any]:
    section_classes = contract["section_classes"]
    sections = {
        section_id: {
            "class": section_class,
            "status": "N/A" if section_class == "CONDITIONAL" else "PASS",
            **({"reason": "stable_profile_used"} if section_class == "CONDITIONAL" else {}),
        }
        for section_id, section_class in section_classes.items()
    }
    conditional_na = sum(1 for item in sections.values() if item["status"] == "N/A")
    return {
        "contract_id": contract["contract_id"],
        "resource_uri": contract["resource"]["uri"],
        "resource_version": contract["resource"]["version"],
        "resource_sha256": contract["resource"]["sha256"],
        "resource_verified": True,
        "resource_truncated": False,
        "route_kind": "email",
        "operation": "write",
        "registered_sections": list(section_classes),
        "sections": sections,
        "totals": {
            "registered": len(sections),
            "evaluated": len(sections),
            "passed": len(sections) - conditional_na,
            "conditional_na": conditional_na,
            "failed": 0,
            "pending": 0,
        },
        "sample_evidence": {
            "mode": "stable_profile",
            "authenticated_sample_count": 0,
            "provenance_ids": [],
        },
        "repair_attempts": 1,
        "completion_condition": "PASS",
        "content_sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
        "delivery_gate": "CLOSED",
        "side_effects": False,
    }


def self_test() -> dict[str, Any]:
    contract = load_contract()
    content = "We checked the source, kept the facts straight, and wrote the final TeamStation note in Lonnie's voice."
    baseline = _structurally_valid_receipt(content, contract)
    cases: list[tuple[str, bool]] = []
    structural = validate_receipt(baseline, content, contract)
    cases.append(("structural_receipt", structural["receipt_structurally_valid"] is True))
    cases.append(("caller_receipt_never_valid", structural["valid"] is False))
    cases.append(("caller_receipt_gate_closed", structural["delivery_gate"] == "CLOSED"))
    cases.append(("bounded_quality_pass", structural["content_quality_valid"] is True))
    legacy_receipt = json.loads(json.dumps(baseline))
    legacy_receipt.pop("operation")
    cases.append(("missing_operation_defaults_to_write", validate_receipt(legacy_receipt, content, contract)["receipt_structurally_valid"] is True))
    wrong_version = {**baseline, "resource_version": "1.0"}
    cases.append(("version_mismatch", validate_receipt(wrong_version, content, contract)["receipt_structurally_valid"] is False))
    pending = json.loads(json.dumps(baseline))
    pending["sections"]["H00_RESOURCE_LOAD"]["status"] = "PENDING"
    pending["totals"]["passed"] -= 1
    pending["totals"]["pending"] = 1
    cases.append(("pending_section", validate_receipt(pending, content, contract)["receipt_structurally_valid"] is False))
    missing = json.loads(json.dumps(baseline))
    missing["sections"].pop("H22_COMPLETION_CONDITION")
    cases.append(("missing_section", validate_receipt(missing, content, contract)["receipt_structurally_valid"] is False))
    mutated = content + " Changed."
    cases.append(("content_binding", validate_receipt(baseline, mutated, contract)["receipt_structurally_valid"] is False))
    leaked = content + " SECTION_EXECUTION_LEDGER"
    leaked_receipt = _structurally_valid_receipt(leaked, contract)
    cases.append(("private_ledger_leak", validate_receipt(leaked_receipt, leaked, contract)["receipt_structurally_valid"] is False))
    over_repaired = {**baseline, "repair_attempts": 3}
    cases.append(("repair_limit", validate_receipt(over_repaired, content, contract)["receipt_structurally_valid"] is False))
    oversized = "x" * (int(contract["max_content_chars"]) + 1)
    oversized_receipt = _structurally_valid_receipt(oversized, contract)
    cases.append(("content_bound", validate_receipt(oversized_receipt, oversized, contract)["receipt_structurally_valid"] is False))
    asserted_open = {**baseline, "delivery_gate": "OPEN"}
    cases.append(("caller_open_rejected", validate_receipt(asserted_open, content, contract)["receipt_structurally_valid"] is False))
    fake_samples = json.loads(json.dumps(baseline))
    fake_samples["sample_evidence"] = {
        "mode": "authenticated_samples",
        "authenticated_sample_count": 1,
        "provenance_ids": ["caller-invented-sample"],
    }
    cases.append(("fake_sample_provenance_rejected", validate_receipt(fake_samples, content, contract)["receipt_structurally_valid"] is False))
    filler = "Yeah, we checked the source, kept the facts straight, and wrote the TeamStation note for the right audience."
    filler_receipt = _structurally_valid_receipt(filler, contract)
    cases.append(("forbidden_filler", validate_receipt(filler_receipt, filler, contract)["content_quality_valid"] is False))
    ai_residue = "I hope this message finds you well, we checked the source and prepared the TeamStation note for review."
    ai_receipt = _structurally_valid_receipt(ai_residue, contract)
    cases.append(("generic_ai_residue", validate_receipt(ai_receipt, ai_residue, contract)["content_quality_valid"] is False))
    hype = (
        "Our innovative and transformative platform delivers unprecedented value, "
        "while the TeamStation source remains the authority."
    )
    hype_receipt = _structurally_valid_receipt(hype, contract)
    cases.append(("generic_ai_hype_density", validate_receipt(hype_receipt, hype, contract)["content_quality_valid"] is False))
    generic_pattern = (
        "We are delighted to introduce a robust solution designed to streamline operations, "
        "enhance productivity, and deliver exceptional value for your organization."
    )
    generic_pattern_receipt = _structurally_valid_receipt(generic_pattern, contract)
    cases.append(("generic_ai_pattern", validate_receipt(generic_pattern_receipt, generic_pattern, contract)["content_quality_valid"] is False))
    fragments = "Fast. Clean. Better. We win. Ship it now."
    fragment_receipt = _structurally_valid_receipt(fragments, contract)
    cases.append(("fragment_burst", validate_receipt(fragment_receipt, fragments, contract)["content_quality_valid"] is False))
    quoted = 'Dan said, "Honestly, this is ready," and we kept his exact words in the TeamStation note.'
    quoted_receipt = _structurally_valid_receipt(quoted, contract)
    cases.append(("quoted_filler_preserved", validate_receipt(quoted_receipt, quoted, contract)["content_quality_valid"] is True))
    short_message = "Thanks. Got it. I checked. We are set. I will send it tomorrow."
    cases.append(("short_message_allowed", evaluate_content_quality(short_message, "message", contract)["content_quality_valid"] is True))
    cases.append(("apply_route", classify_route("product-microcopy", contract)["status"] == "apply"))
    cases.append(("missing_route_fixed", classify_route("notification", contract)["status"] == "apply"))
    cases.append(("route_alias", classify_route("social-media-post", contract)["route_kind"] == "social"))
    cases.append(("exempt_route", classify_route("source-code", contract)["status"] == "exempt"))
    cases.append(("unknown_route", classify_route("mystery", contract)["status"] == "blocked"))
    failures = [name for name, passed in cases if not passed]
    return {
        "status": "pass" if not failures else "fail",
        "passed": len(cases) - len(failures),
        "total": len(cases),
        "failures": failures,
    }


def _read_json(path: str) -> dict[str, Any]:
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError("expected_json_object")
    return value


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Voice Prosthetic Agent v1.1 contracts.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("contract")
    classify_parser = subparsers.add_parser("classify")
    classify_parser.add_argument("--route-kind", required=True)
    receipt_parser = subparsers.add_parser("receipt")
    receipt_parser.add_argument("--receipt", required=True)
    receipt_parser.add_argument("--content", required=True)
    subparsers.add_parser("self-test")
    args = parser.parse_args()

    try:
        contract = load_contract()
        if args.command == "contract":
            result = {
                "status": "pass",
                "contract_id": contract["contract_id"],
                "resource": contract["resource"],
                "quality_profile": contract["quality_profile"],
                "receipt_authority": contract["receipt_authority"],
                "operation_kinds": contract["operation_kinds"],
                "section_count": len(contract["section_classes"]),
                "side_effects": False,
            }
        elif args.command == "classify":
            result = classify_route(args.route_kind, contract)
        elif args.command == "receipt":
            receipt = _read_json(args.receipt)
            content = Path(args.content).read_text(encoding="utf-8")
            result = validate_receipt(receipt, content, contract)
        else:
            result = self_test()
    except (OSError, UnicodeError, json.JSONDecodeError, ValueError) as exc:
        result = {
            "status": "invalid",
            "valid": False,
            "receipt_structurally_valid": False,
            "validation_scope": CALLER_RECEIPT_VALIDATION_SCOPE,
            "errors": [str(exc)],
            "delivery_gate": "CLOSED",
            "delivery_authorized": False,
            "authoritative_execution_evidence": False,
            "side_effects": False,
            "content_echoed": False,
            "contract_echoed": False,
        }
    print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
    if args.command == "receipt":
        return 0 if (
            result.get("status") == "structurally_valid"
            and result.get("content_quality_valid") is True
        ) else 1
    return 0 if result.get("status") in {"pass", "apply", "exempt", "structurally_valid"} else 1


if __name__ == "__main__":
    raise SystemExit(main())
