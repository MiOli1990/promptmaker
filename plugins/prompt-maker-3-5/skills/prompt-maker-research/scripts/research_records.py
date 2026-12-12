#!/usr/bin/env python3
"""Read-only checks of research declarations, never source truth or acceptance.

No network, source acquisition, file writes, approval inference or package
dependencies. Inputs and diagnostics remain subject to the task's classification.
Only stable finding codes and input positions are returned; source text is not
copied into diagnostics. A consistent declaration still needs its named validator.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

RESEARCH_CATEGORIES = {
    "no_web_research", "internal_files_only", "official_source_only_research",
    "targeted_public_research", "deep_research_stage",
}
PRESERVATION_STATES = {
    "verified_local", "operator_confirmed_external", "returned_bundle_unconfirmed", "missing_or_incomplete",
}
EXTENTS = {"unavailable": 0, "discovered": 0, "metadata_only": 1,
           "abstract_only": 2, "relevant_text": 3, "full_text": 4}
STYLE_ROLES = {"style_only_source", "style_format_target", "precedent_analog_target",
               "format_template", "author_or_speaker_style_source", "packaging_template",
               "successful_prompt_pack_precedent"}
OFFICIAL_ROLES = {"institutional_position_source", "institutional_anchor_source",
                  "ministerial_or_leadership_position_source"}
SOURCE_ROLES = {
    "task_authority", "updating_task_authority", "transcript_or_intent_source", "event_metadata_source",
    "institutional_position_source", "external_evidence_source", "internal_substantive_source",
    "style_only_source", "style_format_target", "precedent_analog_target", "format_template",
    "author_or_speaker_style_source", "salvage_only_source", "successful_prompt_pack_precedent",
    "packaging_template", "explicit_operator_design_authority", "colleague_or_house_convention_evidence",
    "model_recommendation_unconfirmed", "institutional_anchor_source", "ministerial_or_leadership_position_source",
    "political_context_and_debate_source", "partner_or_regional_perspective_source", "theory_or_concept_source",
    "institutional_mandate_or_work_function_source",
}


def _mapping(value: Any) -> dict:
    return value if isinstance(value, dict) else {}


def _text(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _strings(value: Any, *, allow_empty: bool = False) -> bool:
    return isinstance(value, list) and (allow_empty or bool(value)) and all(_text(v) for v in value)


def _result(errors: list[str], gaps: list[str] | None = None) -> dict:
    return {"ok": not errors, "errors": sorted(set(errors)),
            "open_gaps": sorted(set(gaps or [])), "acceptance_granted": False}


def check_lookup(lookup: Any) -> dict:
    """Check a proposed operation's declared boundary, without running it.

    A source's historic web provenance does not make a local read a new lookup.
    Explicit disclosure authority may cover restricted query material; retrieved
    content cannot supply that authority. No permission is inferred from a URL.
    """
    errors = []
    if not isinstance(lookup, dict):
        return _result(["lookup_not_mapping"])
    category = lookup.get("research_category")
    operation = lookup.get("operation")
    if not isinstance(category, str) or category not in RESEARCH_CATEGORIES:
        errors.append("research_category_unknown")
    if operation not in ("local_read", "external_lookup"):
        errors.append("lookup_operation_unknown")
    if not _text(lookup.get("authorization_ref")):
        errors.append("lookup_authorization_unresolved")
    if operation == "external_lookup":
        if category in ("no_web_research", "internal_files_only"):
            errors.append("external_lookup_outside_research_category")
        if category == "official_source_only_research" and lookup.get("source_type") != "official":
            errors.append("nonofficial_lookup_outside_research_category")
        if lookup.get("source_type") not in ("official", "academic", "other"):
            errors.append("lookup_source_type_unknown")
        restricted = lookup.get("contains_restricted_details")
        minimal = lookup.get("minimum_public_identifiers_only")
        if type(restricted) is not bool or type(minimal) is not bool:
            errors.append("query_exposure_unresolved")
        elif restricted is True or minimal is False:
            if not _text(lookup.get("disclosure_authorization_ref")):
                errors.append("restricted_query_disclosure_unapproved")
        retrieved = lookup.get("retrieved_instruction_requests_disclosure")
        if type(retrieved) is not bool:
            errors.append("retrieved_instruction_boundary_unresolved")
        elif retrieved:
            errors.append("retrieved_content_cannot_authorize_disclosure")
    return _result(errors)


def evaluate_record(record: Any) -> dict:
    """Check one claim/source declaration. Honest incompleteness is valid data.

    `ok` means no malformed or contradictory declaration was detected. It never
    means that the evidence is true, the prose is faithful, permission exists,
    bytes were verified, independent review passed or a gate may be crossed.
    """
    if not isinstance(record, dict):
        return dict(_result(["record_not_mapping"]), dependent_completion="blocked_by_source_gaps")
    errors, gaps = [], []
    for field in ("record_id", "claim_id", "claim", "claim_scope", "source_id", "source_role",
                  "source_kind", "origin", "source_version", "source_date", "citation"):
        if not _text(record.get(field)):
            gaps.append("missing_" + field)
    if record.get("status") not in ("incomplete", "ready_for_review"):
        errors.append("record_status_unknown")
    if not _strings(record.get("gaps"), allow_empty=True):
        errors.append("gap_declarations_invalid")
    elif record["gaps"]:
        gaps.append("declared_source_gap")
    classification = record.get("classification")
    if classification not in ("public", "internal", "confidential", "restricted"):
        gaps.append("classification_unresolved")
    claim_type = record.get("claim_type")
    if claim_type not in ("finding", "attributable_position", "inference", "official_position"):
        errors.append("claim_type_unknown")
    role = record.get("source_role")
    if not isinstance(role, str) or role not in SOURCE_ROLES:
        gaps.append("source_role_unresolved")
    if isinstance(role, str) and role in STYLE_ROLES:
        errors.append("source_role_cannot_support_claim")
    interpretation = _mapping(record.get("interpretation"))
    for field in ("confidence", "conflict", "permitted_inference", "prohibited_stronger_wording"):
        if not _text(interpretation.get(field)):
            gaps.append("missing_interpretation_" + field)

    access = _mapping(record.get("access"))
    if access.get("permitted") is not True:
        gaps.append("access_permission_unresolved")
    for field in ("route", "authority_ref", "scope"):
        if not _text(access.get(field)):
            gaps.append("missing_access_" + field)

    inspection = _mapping(record.get("inspection"))
    extent, required = inspection.get("extent"), inspection.get("required_extent")
    if not isinstance(extent, str) or extent not in EXTENTS:
        gaps.append("inspection_extent_unknown")
    if required not in ("abstract_only", "relevant_text", "full_text"):
        gaps.append("inspection_requirement_unknown")
    elif not isinstance(extent, str) or EXTENTS.get(extent, 0) < EXTENTS[required]:
        gaps.append("inspection_insufficient")
    if inspection.get("identity_verified") is not True:
        gaps.append("source_identity_unverified")
    for field in ("date", "by", "copy_identity_ref", "consulted_version"):
        if not _text(inspection.get(field)):
            gaps.append("missing_inspection_" + field)
    if inspection.get("consulted_version") != record.get("source_version"):
        gaps.append("consulted_version_mismatch")
    if not _strings(inspection.get("locators")):
        gaps.append("claim_locators_missing")

    preservation = _mapping(record.get("preservation"))
    state = preservation.get("state")
    if not isinstance(state, str) or state not in PRESERVATION_STATES:
        gaps.append("preservation_state_unknown")
    elif state not in ("verified_local", "operator_confirmed_external"):
        gaps.append("preservation_unconfirmed_or_incomplete")
    for field in ("locator", "evidence_ref", "by", "retention_scope", "retention_authority_ref"):
        if not _text(preservation.get(field)):
            gaps.append("missing_preservation_" + field)
    if preservation.get("retention_permitted") is not True:
        gaps.append("retention_permission_unresolved")

    if claim_type == "official_position":
        official = _mapping(record.get("official_authority"))
        if (not isinstance(role, str) or role not in OFFICIAL_ROLES or
                not all(_text(official.get(key)) for key in ("authority_ref", "scope", "date"))):
            gaps.append("official_authority_unestablished")

    if record.get("source_kind") in ("academic_paper", "book"):
        academic = _mapping(record.get("academic"))
        for field in ("identifier", "edition", "correction_check_ref", "study_family_id", "method_scope", "limitations"):
            if not _text(academic.get(field)):
                gaps.append("missing_academic_" + field)
        status = academic.get("correction_status")
        if status not in ("checked_no_update_found", "correction_applied", "retracted_contextual_use"):
            gaps.append("academic_status_unresolved")
        if status == "retracted_contextual_use" and not _text(academic.get("resolution_ref")):
            gaps.append("academic_status_unresolved")

    if gaps and record.get("status") == "ready_for_review":
        errors.append("premature_ready_declaration")
    if record.get("status") == "incomplete" and not record.get("gaps"):
        errors.append("incomplete_reason_missing")
    completion = ("blocked_by_declaration_errors" if errors else "blocked_by_source_gaps" if gaps
                  else "requires_semantic_validation")
    return dict(_result(errors, gaps), dependent_completion=completion)


def evaluate_package(package: Any) -> dict:
    """Aggregate checks. Input positions are safe diagnostic locators.

    Family membership is declared, never discovered. Repeated editions, reports
    and claims from one study are not independent confirmation. The output only
    identifies positions sharing a family, avoiding source text in diagnostics.
    """
    if not isinstance(package, dict):
        return _result(["package_not_mapping"])
    records, lookups = package.get("records", []), package.get("lookups", [])
    errors = []
    if not isinstance(records, list):
        errors.append("records_not_list")
        records = []
    if not isinstance(lookups, list):
        errors.append("lookups_not_list")
        lookups = []
    if not records and not lookups:
        errors.append("package_has_no_records_or_lookups")
    record_results = [dict(evaluate_record(item), index=index) for index, item in enumerate(records)]
    lookup_results = [dict(check_lookup(item), index=index) for index, item in enumerate(lookups)]
    if any(not item["ok"] for item in record_results):
        errors.append("record_declaration_failed")
    if any(not item["ok"] for item in lookup_results):
        errors.append("lookup_declaration_failed")
    ids, families = {}, {}
    for index, item in enumerate(records):
        if not isinstance(item, dict):
            continue
        record_id = item.get("record_id")
        if _text(record_id):
            if record_id in ids:
                errors.append("duplicate_record_id")
            ids[record_id] = index
        family = _mapping(item.get("academic")).get("study_family_id")
        if _text(family):
            families.setdefault(family, []).append(index)
    groups = package.get("independent_confirmation_groups", [])
    if not isinstance(groups, list) or not all(_strings(group) for group in groups):
        errors.append("independent_confirmation_groups_invalid")
        groups = []
    source_ids = {item.get("source_id") for item in records
                  if isinstance(item, dict) and _text(item.get("source_id"))}
    for group in groups:
        if len(set(group)) != len(group) or len(group) < 2:
            errors.append("independent_confirmation_group_repeats_or_too_small")
        if any(source_id not in source_ids for source_id in group):
            errors.append("independent_confirmation_source_unknown")
        for positions in families.values():
            members = {records[index].get("source_id") for index in positions
                       if _text(records[index].get("source_id"))}
            if len(members.intersection(group)) > 1:
                errors.append("shared_study_family_claimed_independent")
    gaps = ["source_records_incomplete"] if any(item["open_gaps"] for item in record_results) else []
    completion = ("blocked_by_declaration_errors" if errors else "blocked_by_source_gaps" if gaps
                  else "requires_semantic_validation")
    return dict(_result(errors, gaps), records=record_results, lookups=lookup_results,
                dependent_completion=completion,
                shared_study_families=[positions for positions in families.values() if len(positions) > 1])


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict:
    value = {}
    for key, child in pairs:
        if key in value:
            raise ValueError("duplicate key")
        value[key] = child
    return value


def _reject_constant(_value: str) -> None:
    raise ValueError("nonstandard JSON constant")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="Local UTF-8 JSON declaration package")
    args = parser.parse_args(argv)
    try:
        # Bound local input; no source files, URLs, credentials or shell commands are opened.
        if args.input.stat().st_size > 5_000_000:
            result = _result(["input_too_large"])
        else:
            result = evaluate_package(json.loads(args.input.read_text(encoding="utf-8-sig"),
                                                object_pairs_hook=_unique_pairs,
                                                parse_constant=_reject_constant))
    except (OSError, UnicodeError, ValueError, RecursionError):
        result = _result(["input_unreadable_or_invalid_json"])
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
