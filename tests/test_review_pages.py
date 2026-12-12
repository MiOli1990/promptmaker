from __future__ import annotations

import importlib.util
import html as html_lib
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
RENDERER_PATH = (
    ROOT
    / "plugins"
    / "prompt-maker-3-5"
    / "skills"
    / "prompt-maker-review"
    / "scripts"
    / "render.py"
)
CONSOLE_EXAMPLE = RENDERER_PATH.parents[1] / "examples" / "console.json"


def load_renderer():
    spec = importlib.util.spec_from_file_location("prompt_maker_review_render", RENDERER_PATH)
    if spec is None or spec.loader is None:
        raise AssertionError(f"cannot load renderer at {RENDERER_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module




def console_payload() -> dict:
    stage = {
        "id": "Prompt_00",
        "title": "Check supplied sources",
        "purpose": "Confirm what the supplied illustrative files can and cannot support.",
        "status": {"code": "in_progress", "summary": "The synthetic source check is ready to run."},
        "continuation": {
            "state": "may_continue",
            "reason": "This illustrative stage has existing authority to run.",
            "next_action": "Run the complete prompt in the designated main chat.",
            "owner": "task orchestrator",
            "basis": "illustrative accepted design version 1.0, source-check route",
        },
        "action": "Stay in the main chat and run the source-check prompt.",
        "context": {"kind": "same_chat", "reason": "The main chat retains the illustrative task record."},
        "inputs": [{"name": "synthetic-notes.txt", "version": "1.0"}],
        "exclusions": [{"name": "real institutional sources", "reason": "This demonstrator must not imply real evidence."}],
        "prompt": "Check only synthetic-notes.txt. Return supported statements, unknowns, and exact locators. Do not infer approval.",
        "output": {
            "filename": "source-check.json",
            "type": "json",
            "version": "1.0",
            "supersedes": "None",
            "material_delta": "Not applicable to this first illustrative version.",
            "download_status": "Expected as a manual chat download; saving remains unverified.",
            "validation_receipt": {
                "id": "pending-source-check-validation",
                "version": "1.0",
                "locator": "To be returned in the designated main chat",
                "status": "pending; no accepted output yet",
            },
        },
        "reading_views": [],
        "blocking_condition": "None; the accepted illustrative design authorizes this stage.",
        "checks": {
            "pass": ["Every statement has a supplied synthetic locator."],
            "fail": ["A real-world fact or approval is implied."],
            "unperformed": ["No real institutional source verification is performed."],
        },
        "repair": {
            "action": "Remove unsupported statements and rerun this stage.",
            "route": "Return source-meaning defects to the source owner.",
            "affected_descendants": [],
            "unaffected_reuse_basis": "No descendant exists in this one-stage demonstrator.",
        },
        "execution": {
            "recommended_model": "Use the permitted sufficient primary.",
            "selected_model_or_capability": "Current sufficient primary; actual model setting not verified.",
            "effort": "high",
            "model_floor_reason": "Source-bound comparison requires careful reading.",
            "capability_role": "strongest_primary_context",
            "portable_effort_band": "intensive",
            "setting_status": "unverified",
            "observed_platform_effort_label": "Not observed",
            "route_binding": {
                "execution_route_id": "default-main-chat-route",
                "execution_route_version": "1.0",
                "route_kind": "default",
                "execution_envelope_ref": "synthetic-envelope 1.0",
                "route_assignment": "inherit_default_route",
                "default_execution_route_ref": "default-main-chat-route 1.0",
                "resolved_effective_route_ref": "default-main-chat-route 1.0",
                "inheritance_or_assignment_basis": "All compatibility dimensions remain unchanged for Prompt_00.",
            },
            "route_preflight": {
                "assessment": "ready",
                "canonical_context_boundary": "same_chat",
                "context_boundary_normalization": "already_canonical",
                "actual_control_or_operator_action_verified": "yes",
                "current_route_resolution": "applied_planned_route",
                "accepted_fallback_route_ref": "not_applicable",
                "control_limitation_and_sufficiency_basis": "Required source access is applied; the unverified effort selector is advisory.",
                "control_requirements": [
                    {
                        "control": "tools",
                        "value": "read access to synthetic-notes.txt 1.0",
                        "materiality": "required",
                        "required_authority_or_reason": "approved illustrative source boundary",
                        "availability_or_application_status": "applied",
                        "requirement_satisfied": "yes",
                        "sufficiency_basis": "The exact synthetic source is already available to the declared context.",
                        "operator_action": "No action required; retain access to the exact attached source.",
                    },
                    {
                        "control": "effort",
                        "value": "high when selectable",
                        "materiality": "advisory",
                        "required_authority_or_reason": "careful comparison preference; no hard authority",
                        "availability_or_application_status": "unverified",
                        "requirement_satisfied": "not_applicable",
                        "sufficiency_basis": "A sufficient current route may continue when the selector is unavailable.",
                        "operator_action": "No blocking action; record the actual setting if observed.",
                    },
                ],
                "hard_constraints": {
                    "capability_floor_satisfied": "yes",
                    "source_and_authority_scope_satisfied": "yes",
                    "budget_constraints_satisfied": "yes",
                    "required_independence_satisfied": "not_applicable",
                },
                "same_route_sufficiency_check": {
                    "required_when": "inherit_default_route_or_same_explicit_route_with_no_material_change",
                    "capability_effort_context_independence_source_authority_validator_fallback_budget_and_instructions_compatible": "yes",
                    "result": "pass",
                },
                "substitution_from_approved_route": "no",
                "material_substitution_check": {
                    "required": "no",
                    "all_execution_envelope_fields_hold": "not_applicable",
                    "envelope_violations": [],
                    "full_context_preflight_result": "not_applicable",
                },
                "independence_requirement_preserved": "not_applicable",
                "common_instruction_set_present_once": "yes",
                "complete_applicable_profile_instructions_present": "yes",
                "task_specific_instructions_present": "yes",
                "fallback_is_documented_permitted_sufficient_accepted_and_current": "not_used",
                "escalation_condition_and_return_owner_present": "yes",
            },
            "fallback": "Stop and return the missing source; do not reconstruct it.",
            "escalation_condition": "Return unresolved when a required input or authority cannot be satisfied.",
            "helper_role": "none",
            "validation_owner": "task orchestrator",
            "semantic_owner": "source owner",
            "return_destination": "designated main chat",
            "instructions": {
                "common": "Preserve stage order, source roles, and all existing gates.",
                "selected_model_profile": "Read the complete supplied synthetic source before comparison.",
                "task_specific": "Use only the supplied illustrative youth-participation notes.",
            },
        },
        "source_policies": [
            {
                "source": "synthetic-notes.txt version 1.0",
                "role": "illustrative factual input",
                "allowed_use": "Support only statements explicitly present in the synthetic file.",
                "exclusions": "No inference about a real institution, programme, or approval.",
                "visibility": "internal_working",
            }
        ],
        "handoff": {
            "accepted_parents": [{"id": "task-understanding", "version": "1.0"}],
            "references": [{"id": "handoff-source-check", "version": "1.0", "receipt_locator": "illustrative-only"}],
            "prohibited_context": ["No remembered facts about real youth programmes."],
        },
        "additional_details": [
            {"label": "Illustrative limit", "value": "This stage cannot establish a real institutional position."}
        ],
    }
    return {
        "format_version": "prompt-maker-page-1",
        "mode": "console",
        "task": {
            "id": "illustrative-youth-briefing",
            "title": "Illustrative youth participation briefing",
            "requested_artifact": "Synthetic briefing",
        },
        "page": {
            "id": "console-youth-briefing",
            "version": "1.0",
            "language": "en-GB",
            "visibility": "internal_working",
            "audience": "Illustrative task participants only",
        },
        "operator": {
            "id": "prompt-chain-operator-youth",
            "version": "1.0",
            "artifact_type": "prompt_chain_operator",
            "execution_shape": "compact_workflow",
            "environment_route": "manual main-chat route",
            "task_orchestrator": "designated main chat",
            "bookmark_format_version": "prompt-maker-bookmark-1",
            "current_stage_id": "Prompt_00",
            "final_requested_artifact": "Synthetic briefing",
            "main_chat": "designated main chat",
            "current_gate": "No existing gate controls this illustrative stage.",
            "actual_blocker": "None.",
            "slash_labels_notice": "Slash labels shown in prompts are labels, not native commands.",
            "accepted_handoff_versions": [{"id": "task-understanding", "version": "1.0"}],
            "dependency_frontier": ["source-check may run from task-understanding version 1.0"],
            "instruction_coverage": [
                {
                    "owner_path_or_id": "illustrative task record",
                    "exact_version_or_hash": "version 1.0; no hash measured",
                    "coverage": "fully_carried_in_accepted_operator_or_handoff",
                    "accepted_carrier_reference_if_reused": "prompt-chain-operator-youth 1.0",
                    "applicable_instructions_complete_and_current": "yes",
                }
            ],
            "completion": {
                "definition": "Create the labelled synthetic briefing and report its limits.",
                "sufficient_checks": "Literal source locators and explicit illustrative labels.",
                "authorized_actions": "Run only this synthetic stage and its listed repair.",
                "stop_conditions": "Stop on a missing synthetic input or unsupported real-world claim.",
                "conditions": [
                    {
                        "criterion_id": "C-synthetic-source",
                        "expected_result": "Every claim remains synthetic.",
                        "check_kind": "expert_review",
                        "exact_artifact_or_input_version": "synthetic-notes.txt 1.0",
                        "check_command_or_inspection": "Manual source-to-statement comparison",
                        "evidence_locator": "source-check.json 1.0",
                        "responsible_validator": "task orchestrator",
                        "validator_decision_or_approval_receipt": "not recorded",
                        "result": "not_run",
                    }
                ],
            },
            "additional_details": [
                {"label": "Package routes", "value": "Current distribution routes are Plugin and Lean."}
            ],
        },
        "stages": [stage],
    }


def governed_one_payload() -> dict:
    payload = console_payload()
    payload["operator"].update(
        {
            "artifact_type": "single_prompt_operator",
            "execution_shape": "governed_one_prompt",
            "current_stage_id": "governed-execution",
            "current_gate": "Existing mid-execution pre-render gate G-pre-render version 1.0.",
            "actual_blocker": "Required local source access failed context preflight.",
            "environment_route": "accepted local source-check route",
        }
    )
    stage = payload["stages"][0]
    stage.update(
        {
            "id": "governed-execution",
            "title": "Run one governed local procedure",
            "status": {"code": "blocked", "summary": "Context preflight found the required local source unavailable."},
            "continuation": {
                "state": "must_wait",
                "reason": "The accepted one-prompt route requires the exact local source before the pre-render gate can be reached.",
                "next_action": "Restore the exact source or return the failure to the source owner.",
                "owner": "source owner",
                "basis": "accepted pre-render gate G-pre-render version 1.0",
            },
            "action": "Stop at context preflight and return the missing-source record.",
            "context": {"kind": "local_execution", "reason": "The accepted route names an exact local file and local validation tools."},
            "prompt": "CONTEXT PREFLIGHT: verify the exact local source, authority, route, and return owner. Stop on the recorded source failure; do not enter rendering or cross G-pre-render.",
            "blocking_condition": "Existing gate G-pre-render remains closed because required local source access failed.",
        }
    )
    stage["execution"]["route_preflight"].update(
        {
            "assessment": "blocked",
            "canonical_context_boundary": "local_execution",
            "actual_control_or_operator_action_verified": "no",
            "current_route_resolution": "unresolved",
            "control_limitation_and_sufficiency_basis": "The exact local source is unavailable; the route is insufficient until restored.",
        }
    )
    stage["execution"]["route_binding"].update(
        {
            "execution_route_id": "default-local-source-check-route",
            "execution_route_version": "1.0",
            "execution_envelope_ref": "synthetic-local-envelope 1.0",
            "default_execution_route_ref": "default-local-source-check-route 1.0",
            "resolved_effective_route_ref": "default-local-source-check-route 1.0",
            "inheritance_or_assignment_basis": "The accepted governed-one route uses local deterministic source access and returns to the primary orchestrator.",
        }
    )
    stage["execution"].update(
        {
            "recommended_model": "Use the permitted primary with deterministic local file-reading tools.",
            "selected_model_or_capability": "Local deterministic source-check capability under primary control.",
            "capability_role": "deterministic_mechanical_support",
            "portable_effort_band": "routine",
        }
    )
    stage["execution"]["route_preflight"]["control_requirements"][0].update(
        {
            "value": "read access to C:/illustrative/synthetic-notes.txt 1.0",
            "availability_or_application_status": "unavailable",
            "requirement_satisfied": "no",
            "sufficiency_basis": "No source-bound work is sufficient without the exact accepted file.",
            "operator_action": "Restore the exact file or return the source failure to the named owner.",
        }
    )
    stage["execution"]["route_preflight"]["hard_constraints"]["source_and_authority_scope_satisfied"] = "no"
    stage["execution"]["route_preflight"]["same_route_sufficiency_check"].update(
        {
            "capability_effort_context_independence_source_authority_validator_fallback_budget_and_instructions_compatible": "no",
            "result": "blocked",
        }
    )
    stage["repair"].update(
        {
            "action": "Restore the exact local source or return the missing-source record without producing a source conclusion.",
            "route": "Return the unresolved source failure to the named source owner and task orchestrator.",
            "unaffected_reuse_basis": "No output or descendant is eligible for reuse while the required local source is missing.",
        }
    )
    return payload


def compact_workflow_payload() -> dict:
    payload = console_payload()
    first = payload["stages"][0]
    first["status"] = {"code": "waiting_for_approval", "summary": "Prompt_00 is at its existing exact-version approval gate."}
    first["continuation"] = {
        "state": "must_wait",
        "reason": "Existing gate APPROVE_PROMPT_00 controls Prompt_01.",
        "next_action": "The named owner may record a decision for source-check.json version 1.0.",
        "owner": "named illustrative approval owner",
        "basis": "accepted compact route gate APPROVE_PROMPT_00",
    }
    first["action"] = "Review source-check.json version 1.0 and leave any exact gate submission to the named owner."
    first["blocking_condition"] = "Prompt_01 remains locked until the existing APPROVE_PROMPT_00 gate records the exact version decision."
    first["repair"].update(
        {
            "action": "If source-check validation fails, return the exact defects to the Prompt_00 source-check owner; a healthy approval wait needs no repair.",
            "route": "Keep the existing gate closed and use the accepted Prompt_00 repair route only after an actual validation failure.",
            "unaffected_reuse_basis": "Independent Prompt_info remains reusable because it has no dependency on the gated draft.",
        }
    )
    payload["operator"]["current_gate"] = "APPROVE_PROMPT_00 for source-check.json version 1.0."
    payload["operator"]["actual_blocker"] = "The exact Prompt_00 approval decision is not recorded."
    later = json.loads(json.dumps(first))
    later.update(
        {
            "id": "Prompt_01",
            "title": "Draft after the existing gate",
            "status": {"code": "blocked", "summary": "Downstream drafting is locked by the existing Prompt_00 gate."},
            "continuation": {
                "state": "must_wait",
                "reason": "Prompt_00 has no exact-version approval receipt.",
                "next_action": "Wait for the existing gate owner; do not draft.",
                "owner": "task orchestrator",
                "basis": "accepted compact dependency Prompt_00 to Prompt_01",
            },
            "action": "Do not run Prompt_01 while the accepted upstream gate is closed.",
            "prompt": "Use only the accepted Prompt_00 output after its exact-version gate passes. Return a synthetic draft and do not infer approval.",
            "blocking_condition": "Existing APPROVE_PROMPT_00 gate is closed.",
        }
    )
    later["output"]["filename"] = "synthetic-draft.md"
    later["output"]["type"] = "markdown"
    later["output"]["validation_receipt"]["id"] = "pending-draft-validation"
    later["handoff"]["references"] = [{"id": "handoff-draft", "version": "1.0", "receipt_locator": "pending-Prompt_00-gate"}]
    later["repair"].update(
        {
            "action": "No repair is active while APPROVE_PROMPT_00 is merely pending; wait for the exact decision and route any later rejection to Prompt_00.",
            "route": "Return an actual rejected or defective parent to the existing Prompt_00 owner before drafting.",
            "unaffected_reuse_basis": "Prompt_info stays independent and does not unlock or alter Prompt_01.",
        }
    )
    informational = json.loads(json.dumps(first))
    informational.update(
        {
            "id": "Prompt_info",
            "title": "Read independent informational update",
            "status": {"code": "ready_for_review", "summary": "An independent informational update is available without changing the Prompt_00 gate."},
            "continuation": {"state": "may_continue", "reason": "The accepted compact design marks this work independent of the gated draft.", "next_action": "Continue only the already authorized independent reading.", "owner": "task orchestrator", "basis": "accepted compact independent informational route"},
            "action": "Read the informational update; do not treat it as approval of Prompt_00.",
            "prompt": "Summarize only the supplied independent informational note and return it without changing any stage or gate.",
            "blocking_condition": "None for this independent informational stage; it does not unlock Prompt_01.",
        }
    )
    informational["handoff"]["references"] = [{"id": "handoff-info", "version": "1.0", "receipt_locator": "independent-info-only"}]
    informational["repair"].update(
        {
            "action": "If this independent summary fails its own checks, revise only Prompt_info from its supplied informational input.",
            "route": "Return a local Prompt_info defect to its informational-stage owner without changing the approval gate.",
            "unaffected_reuse_basis": "Prompt_00 and Prompt_01 remain unchanged because this informational branch is independent.",
        }
    )
    informational["output"].update(
        {
            "filename": "independent-information.md",
            "type": "markdown",
            "validation_receipt": {
                "id": "pending-information-validation",
                "version": "1.0",
                "locator": "independent informational return",
                "status": "pending; no accepted output yet",
            },
        }
    )
    payload["operator"]["dependency_frontier"].append("Prompt_info is independent; it does not unlock gated Prompt_01.")
    payload["stages"].extend([later, informational])
    return payload


def full_chain_payload() -> dict:
    payload = console_payload()
    payload["operator"]["execution_shape"] = "full_chain"
    payload["operator"]["current_stage_id"] = "Prompt_01"
    payload["operator"]["current_gate"] = "No approval gate controls the accepted selective repair."
    payload["operator"]["actual_blocker"] = "None for Prompt_01; Prompt_03 remains locked for descendant revalidation."
    first = payload["stages"][0]
    first["status"] = {"code": "completed", "summary": "Prompt_00 returned its accepted synthetic source record."}
    first["continuation"].update(
        {
            "state": "may_continue",
            "reason": "The exact accepted synthetic source receipt is available to its declared dependency edges.",
            "next_action": "Use the accepted Prompt_00 receipt only along the recorded dependency frontier.",
            "basis": "measured synthetic fixture receipt and accepted full-chain dependency record",
        }
    )
    first["action"] = "Retain the accepted Prompt_00 result and do not rerun it without a changed input or failure."
    first["blocking_condition"] = "None for the accepted Prompt_00 result."
    first["output"]["validation_receipt"].update(
        {
            "id": "accepted-source-check-validation",
            "locator": "measured synthetic fixture receipt",
            "status": "accepted",
            "hash": "sha256:" + hashlib.sha256(b"accepted synthetic source record version 1.0").hexdigest(),
        }
    )
    repaired = json.loads(json.dumps(first))
    repaired.update(
        {
            "id": "Prompt_01",
            "title": "Repair the source-bound analysis",
            "status": {"code": "repaired", "summary": "Prompt_01 repair is authorized for return to the orchestrator."},
            "action": "Open a fresh helper context with the complete packet and return the repair.",
            "context": {"kind": "fresh_chat", "reason": "The accepted full-chain route isolates the bounded repair and requires an exact return."},
            "prompt": "Repair only the source-bound analysis, preserve unaffected meaning, and return the exact changed-meaning ledger.",
            "blocking_condition": "None for producing the repair; wider acceptance remains with the task orchestrator.",
            "continuation": {
                "state": "may_continue",
                "reason": "The accepted route authorizes the bounded fresh-context repair and exact return.",
                "next_action": "Return analysis-repair.md version 1.1 to the designated main chat task orchestrator.",
                "owner": "task orchestrator",
                "basis": "accepted selective repair route for Prompt_01",
            },
        }
    )
    repaired["execution"]["route_preflight"]["canonical_context_boundary"] = "fresh_chat"
    repaired["execution"]["route_binding"].update(
        {
            "execution_route_id": "fresh-analysis-repair-route",
            "execution_route_version": "1.0",
            "route_kind": "explicit_material_difference",
            "route_assignment": "explicit_route",
            "resolved_effective_route_ref": "fresh-analysis-repair-route 1.0",
            "inheritance_or_assignment_basis": "The accepted repair requires a fresh context and exact orchestrator return.",
        }
    )
    repaired["execution"]["route_preflight"].update(
        {
            "current_route_resolution": "applied_planned_route",
            "substitution_from_approved_route": "yes",
        }
    )
    repaired["execution"]["route_preflight"]["same_route_sufficiency_check"].update(
        {
            "capability_effort_context_independence_source_authority_validator_fallback_budget_and_instructions_compatible": "yes",
            "result": "not_applicable",
        }
    )
    repaired["execution"]["route_preflight"]["material_substitution_check"].update(
        {
            "required": "yes",
            "all_execution_envelope_fields_hold": "yes",
            "full_context_preflight_result": "pass",
        }
    )
    repaired["execution"]["return_destination"] = "designated main chat task orchestrator"
    repaired["output"].update(
        {
            "filename": "analysis-repair.md",
            "type": "markdown",
            "version": "1.1",
            "supersedes": "analysis-repair.md version 1.0",
            "material_delta": "Corrects only the source-bound analysis used by Prompt_03.",
            "validation_receipt": {
                "id": "pending-analysis-repair-validation",
                "version": "1.1",
                "locator": "To be returned to the designated main chat task orchestrator",
                "status": "pending; no accepted output yet",
            },
        }
    )
    repaired["repair"]["affected_descendants"] = ["Prompt_03"]
    repaired["repair"]["action"] = "Correct only the source-bound Prompt_01 analysis and return version 1.1 with its changed-meaning ledger."
    repaired["repair"]["route"] = "Return semantic defects to the Prompt_01 source owner; keep local formatting defects in this stage."
    repaired["repair"]["unaffected_reuse_basis"] = "Prompt_02 depends only on unchanged synthetic definitions and its accepted receipt remains exact."
    repaired["handoff"]["references"] = [{"id": "handoff-analysis-repair", "version": "1.1", "receipt_locator": "return-to-orchestrator"}]
    repaired["handoff"]["accepted_parents"] = [
        {"id": "source-check.json", "version": "1.0", "receipt_locator": "measured synthetic fixture receipt"}
    ]
    unaffected = json.loads(json.dumps(first))
    unaffected.update(
        {
            "id": "Prompt_02",
            "title": "Preserved unaffected branch",
            "purpose": "Retain only the branch whose scope and dependency basis did not change.",
            "status": {"code": "completed", "summary": "Prompt_02 remains valid under the recorded unchanged-dependency basis."},
            "action": "Retain the exact accepted Prompt_02 receipt without rerunning the unchanged branch.",
            "prompt": "Verify only that the accepted Prompt_02 scope and dependency basis remain unchanged; return any discrepancy to the task orchestrator.",
        }
    )
    unaffected["output"].update(
        {
            "filename": "preserved-branch.md",
            "type": "markdown",
            "validation_receipt": {
                "id": "accepted-unaffected-validation",
                "version": "1.0",
                "locator": "measured synthetic unaffected receipt",
                "status": "accepted",
                "hash": "sha256:" + hashlib.sha256(b"accepted unaffected branch version 1.0").hexdigest(),
            },
        }
    )
    unaffected["continuation"] = {
        "state": "may_continue",
        "reason": "Prompt_02 remains accepted because its exact scope and dependency basis did not change.",
        "next_action": "Retain the accepted Prompt_02 receipt without rerunning unchanged work.",
        "owner": "task orchestrator",
        "basis": "accepted-unaffected-validation version 1.0 and the recorded unchanged dependency basis",
    }
    unaffected["blocking_condition"] = "None for the accepted unchanged Prompt_02 branch."
    unaffected["repair"].update(
        {
            "action": "If the unchanged-dependency claim fails revalidation, reopen Prompt_02 only and return the discrepancy.",
            "route": "Return a Prompt_02 scope or dependency defect to its existing semantic owner.",
            "unaffected_reuse_basis": "No other branch is changed by a Prompt_02-only discrepancy.",
        }
    )
    unaffected["handoff"]["references"] = [{"id": "handoff-unaffected", "version": "1.0", "receipt_locator": "accepted-receipt-Prompt_02"}]
    affected = json.loads(json.dumps(first))
    affected.update(
        {
            "id": "Prompt_03",
            "title": "Revalidate affected descendant",
            "status": {"code": "blocked", "summary": "Prompt_03 is locked pending revalidation against repaired Prompt_01."},
            "continuation": {"state": "must_wait", "reason": "Prompt_01 changed meaning used by Prompt_03.", "next_action": "Revalidate Prompt_03 against Prompt_01 version 1.1.", "owner": "task orchestrator", "basis": "accepted selective repair edge Prompt_01 to Prompt_03"},
            "action": "Wait for the repaired parent return and explicit descendant revalidation.",
            "prompt": "After Prompt_01 version 1.1 is returned and validated, revalidate only the affected Prompt_03 meaning and return the result to the task orchestrator.",
            "blocking_condition": "Prompt_03 requires revalidation against repaired Prompt_01 version 1.1.",
        }
    )
    affected["output"].update(
        {
            "filename": "affected-descendant.md",
            "type": "markdown",
            "validation_receipt": {
                "id": "pending-affected-revalidation",
                "version": "1.1",
                "locator": "To be created only after Prompt_01 version 1.1 validation",
                "status": "pending; no accepted output yet",
            },
        }
    )
    affected["repair"].update(
        {
            "action": "After Prompt_01 version 1.1 is validated, revalidate Prompt_03 and return any remaining changed-meaning defect.",
            "route": "Return a parent-meaning defect to the Prompt_01 semantic owner; keep a local Prompt_03 output defect in Prompt_03.",
            "affected_descendants": [],
            "unaffected_reuse_basis": "Prompt_02 remains reusable under its separately recorded unchanged dependency basis.",
        }
    )
    affected["handoff"]["accepted_parents"] = []
    affected["handoff"]["references"] = [{"id": "handoff-affected", "version": "1.1", "receipt_locator": "pending-revalidation"}]
    payload["stages"] = [first, repaired, unaffected, affected]
    return payload


class ReviewPageTests(unittest.TestCase):
    def test_cli_renders_utf8_json_to_one_self_contained_html_file(self):
        payload = console_payload()
        payload["task"]["title"] = "Résumé — 漢字"
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "console.json"
            output = root / "prompt_chain_operator.html"
            source.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            run = subprocess.run(
                [sys.executable, "-B", str(RENDERER_PATH), str(source), str(output)],
                check=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )

            html = output.read_text(encoding="utf-8")

        self.assertIn("Résumé — 漢字", html)
        self.assertIn(str(output), run.stdout)
        self.assertNotIn('<link rel="stylesheet"', html)
        self.assertNotIn('<script src="', html)

    def test_packaged_console_example_is_complete_and_renders(self):
        renderer = load_renderer()
        payload = json.loads(CONSOLE_EXAMPLE.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as directory:
            html = renderer.render(payload, Path(directory) / "prompt_chain_operator.html")
        self.assertIn("Illustrative youth participation briefing", html)
        self.assertIn("COMMON INSTRUCTIONS", html)
        self.assertIn("UNVERIFIED recovery data", html)

    def test_renderer_rejects_missing_version_identity(self):
        renderer = load_renderer()
        payload = console_payload()
        del payload["stages"][0]["output"]["version"]
        with self.assertRaisesRegex(renderer.PayloadError, "output.version"):
            renderer.render(payload)

    def test_renderer_refuses_to_replace_different_bytes_at_a_versioned_path(self):
        renderer = load_renderer()
        payload = console_payload()
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "prompt_chain_operator.html"
            first = renderer.render(payload, output)
            same = renderer.render(payload, output)
            self.assertEqual(first, same)
            self.assertEqual(first, output.read_text(encoding="utf-8"))

            payload["task"]["title"] = "Changed bytes under the same version."
            with self.assertRaisesRegex(renderer.PayloadError, "refuse to overwrite"):
                renderer.render(payload, output)
            self.assertEqual(first, output.read_text(encoding="utf-8"))

    def test_console_preserves_effective_instructions_and_source_policies(self):
        renderer = load_renderer()
        payload = console_payload()
        payload["stages"][0]["output"]["validation_receipt"]["hash"] = (
            "sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef"
        )
        with tempfile.TemporaryDirectory() as directory:
            html = renderer.render(payload, Path(directory) / "prompt_chain_operator.html")

        self.assertIn("Preserve stage order, source roles, and all existing gates.", html)
        self.assertIn("Read the complete supplied synthetic source before comparison.", html)
        self.assertIn("Use only the supplied illustrative youth-participation notes.", html)
        self.assertIn("No inference about a real institution, programme, or approval.", html)
        self.assertIn("Manual source-to-statement comparison", html)
        self.assertIn("Current distribution routes are Plugin and Lean.", html)
        self.assertIn("pending; no accepted output yet", html)
        self.assertIn("sha256:0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef", html)
        self.assertNotIn("Reading views</h3>", html)

    def test_console_may_continue_uses_conditional_repair_language_and_visible_identity(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            html = renderer.render(console_payload(), Path(directory) / "prompt_chain_operator.html")

        self.assertIn("What to do next", html)
        self.assertNotIn("Repair route for this recorded condition", html)
        self.assertNotIn("Fix this before continuing", html)
        self.assertIn("Task illustrative-youth-briefing · Page console-youth-briefing version 1.0", html)
        self.assertIn("Visibility: internal_working · Audience: Illustrative task participants only", html)
        stage_visible = html.split('id="stage-Prompt_00"', 1)[1].split("<details>", 1)[0]
        self.assertIn("None; the accepted illustrative design authorizes this stage.", stage_visible)
        self.assertIn("No action required; retain access to the exact attached source.", stage_visible)
        self.assertIn("No blocking action; record the actual setting if observed.", stage_visible)
        self.assertIn("Advisory; no block is inferred from this control alone.", stage_visible)
        self.assertIn("designated main chat", stage_visible)
        self.assertIn("may_continue", stage_visible)

    def test_copyable_packet_carries_effective_instructions_output_and_handoff_once(self):
        renderer = load_renderer()
        payload = console_payload()
        payload["stages"][0]["execution"]["route_binding"]["accepted_extension"] = {
            "route_owner": "accepted synthetic operator"
        }
        payload["stages"][0]["execution"]["route_preflight"]["accepted_extension"] = {
            "budget_note": "No extra budget authority is implied."
        }
        with tempfile.TemporaryDirectory() as directory:
            rendered = renderer.render(payload, Path(directory) / "prompt_chain_operator.html")

        match = re.search(r'<textarea class="prompt"[^>]*>(.*?)</textarea>', rendered, re.DOTALL)
        self.assertIsNotNone(match)
        packet = html_lib.unescape(match.group(1))
        instructions = payload["stages"][0]["execution"]["instructions"]
        for value in instructions.values():
            self.assertEqual(1, packet.count(value))
        for required in (
            "Task ID: illustrative-youth-briefing",
            "Page: console-youth-briefing version 1.0",
            "Language: en-GB",
            "Operator: prompt-chain-operator-youth version 1.0",
            "Stage: Prompt_00",
            "Purpose: Confirm what the supplied illustrative files can and cannot support.",
            "Environment route: manual main-chat route",
            "Next physical action: Stay in the main chat and run the source-check prompt.",
            "Next action after this stage: Run the complete prompt in the designated main chat.",
            "Task orchestrator: designated main chat",
            "source-check may run from task-understanding version 1.0",
            "Owner: illustrative task record",
            "Exact version or hash: version 1.0; no hash measured",
            "Coverage: fully_carried_in_accepted_operator_or_handoff",
            "Complete and current: yes",
            "Execution route ID: default-main-chat-route",
            "Execution route version: 1.0",
            "Reason for model floor: Source-bound comparison requires careful reading.",
            "Observed platform effort label: Not observed",
            "Helper role: none",
            '"budget_constraints_satisfied": "yes"',
            "The stage context must not accept its own material change or advance the wider workflow.",
            "Return destination: designated main chat",
        ):
            self.assertIn(required, packet)
        self.assertIn('"route_owner": "accepted synthetic operator"', packet)
        self.assertIn('"budget_note": "No extra budget authority is implied."', packet)
        self.assertIn("Measured hash: unavailable; no hash is claimed by this packet.", packet)
        for control_field in (
            "value: read access to synthetic-notes.txt 1.0",
            "required authority or reason: approved illustrative source boundary",
            "availability or application status: applied",
            "requirement satisfied: yes",
            "sufficiency basis: The exact synthetic source is already available to the declared context.",
        ):
            self.assertIn(control_field, packet)
        self.assertIn("OPERATIVE PROCEDURE", packet)
        self.assertIn("Filename: source-check.json", packet)
        self.assertIn("HANDOFF", packet)
        self.assertIn("receipt locator: illustrative-only", packet)

        payload = console_payload()
        payload["stages"][0]["prompt"] += "\n" + payload["stages"][0]["execution"]["instructions"]["common"]
        with self.assertRaisesRegex(renderer.PayloadError, "operative procedure"):
            renderer.render(payload)

    def test_language_is_explicit_and_non_english_uses_the_localized_fallback(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            html = renderer.render(console_payload(), Path(directory) / "prompt_chain_operator.html")
        self.assertIn('<html lang="en-GB">', html)

        payload = console_payload()
        payload["page"]["language"] = "de-DE"
        with self.assertRaisesRegex(renderer.PayloadError, "direct localized self-contained HTML generation"):
            renderer.render(payload)

    def test_console_rejects_noncanonical_or_structurally_incoherent_execution_records(self):
        renderer = load_renderer()

        def set_path(payload, path, value):
            owner = payload
            for part in path[:-1]:
                owner = owner[part]
            owner[path[-1]] = value

        probes = (
            (("stages", 0, "execution", "portable_effort_band"), "definitely_invalid", "portable_effort_band"),
            (("stages", 0, "execution", "capability_role"), "task orchestrator", "capability_role"),
            (("stages", 0, "execution", "route_binding", "route_kind"), "made_up", "route_kind"),
            (("stages", 0, "execution", "route_binding", "route_assignment"), "explicit_stage_route", "route_assignment"),
            (("stages", 0, "execution", "route_preflight", "assessment"), "green", "assessment"),
            (("stages", 0, "execution", "route_preflight", "current_route_resolution"), "required_control_missing", "current_route_resolution"),
            (("stages", 0, "execution", "route_preflight", "control_requirements", 0, "requirement_satisfied"), "perhaps", "requirement_satisfied"),
            (("stages", 0, "execution", "route_preflight", "hard_constraints"), {}, "hard_constraints.capability_floor_satisfied"),
            (("stages", 0, "execution", "route_preflight", "same_route_sufficiency_check"), {}, "same_route_sufficiency_check.required_when"),
            (("stages", 0, "execution", "route_preflight", "independence_requirement_preserved"), "no", "ready.*independence"),
            (("stages", 0, "execution", "route_preflight", "escalation_condition_and_return_owner_present"), "no", "ready.*escalation"),
        )
        for path, value, message in probes:
            payload = console_payload()
            set_path(payload, path, value)
            with self.subTest(path=path, value=value):
                with self.assertRaisesRegex(renderer.PayloadError, message):
                    renderer.render(payload)

        accepted_without_hash = console_payload()
        accepted_without_hash["stages"][0]["output"]["validation_receipt"]["status"] = "accepted"
        with self.assertRaisesRegex(renderer.PayloadError, "accepted.*hash"):
            renderer.render(accepted_without_hash)

        inconsistent_route = console_payload()
        inconsistent_route["stages"][0]["execution"]["route_preflight"].update(
            {"substitution_from_approved_route": "yes"}
        )
        inconsistent_route["stages"][0]["execution"]["route_binding"]["route_assignment"] = "explicit_route"
        inconsistent_route["stages"][0]["execution"]["route_preflight"]["same_route_sufficiency_check"]["result"] = "not_applicable"
        inconsistent_route["stages"][0]["execution"]["route_preflight"]["material_substitution_check"].update(
            {"required": "yes", "all_execution_envelope_fields_hold": "yes", "full_context_preflight_result": "pass"}
        )
        with self.assertRaisesRegex(renderer.PayloadError, "material.*substitution"):
            renderer.render(inconsistent_route)

        unavailable_required = console_payload()
        unavailable_required["stages"][0]["execution"]["route_preflight"]["control_requirements"][0].update(
            {"availability_or_application_status": "unverified", "requirement_satisfied": "yes"}
        )
        with self.assertRaisesRegex(renderer.PayloadError, "required control"):
            renderer.render(unavailable_required)

    def test_console_allows_canonical_reused_explicit_blocked_selected_and_same_chat_na_routes(self):
        renderer = load_renderer()

        reused_explicit = console_payload()
        reused_explicit["stages"][0]["execution"]["route_binding"].update(
            {
                "execution_route_id": "accepted-explicit-analysis-route",
                "execution_route_version": "2.0",
                "route_kind": "explicit_material_difference",
                "route_assignment": "explicit_route",
                "resolved_effective_route_ref": "accepted-explicit-analysis-route 2.0",
                "inheritance_or_assignment_basis": "The already approved explicit route is reused without material change.",
            }
        )
        reused_explicit["stages"][0]["execution"]["route_preflight"].update(
            {"substitution_from_approved_route": "no"}
        )
        renderer.render(reused_explicit)

        blocked_selected = governed_one_payload()
        blocked_selected["stages"][0]["execution"]["route_preflight"]["current_route_resolution"] = "applied_planned_route"
        blocked_selected["stages"][0]["execution"]["route_preflight"]["same_route_sufficiency_check"].update(
            {
                "capability_effort_context_independence_source_authority_validator_fallback_budget_and_instructions_compatible": "yes",
                "result": "pass",
            }
        )
        renderer.render(blocked_selected)

        same_chat_na = console_payload()
        same_chat_na["stages"][0]["execution"]["route_preflight"].update(
            {
                "common_instruction_set_present_once": "not_applicable",
                "task_specific_instructions_present": "not_applicable",
            }
        )
        same_chat_na["stages"][0]["execution"]["route_preflight"]["hard_constraints"]["accepted_extension"] = {
            "note": "Preserve without interpreting this extension."
        }
        renderer.render(same_chat_na)

        blocked_substitution = console_payload()
        blocked_substitution["stages"][0]["execution"]["route_binding"].update(
            {
                "execution_route_id": "blocked-material-route",
                "execution_route_version": "1.0",
                "route_kind": "explicit_material_difference",
                "route_assignment": "explicit_route",
                "resolved_effective_route_ref": "blocked-material-route 1.0",
            }
        )
        blocked_substitution["stages"][0]["execution"]["route_preflight"].update(
            {
                "assessment": "blocked",
                "substitution_from_approved_route": "yes",
                "independence_requirement_preserved": "no",
            }
        )
        blocked_substitution["stages"][0]["execution"]["route_preflight"]["hard_constraints"]["required_independence_satisfied"] = "no"
        blocked_substitution["stages"][0]["execution"]["route_preflight"]["same_route_sufficiency_check"].update(
            {
                "capability_effort_context_independence_source_authority_validator_fallback_budget_and_instructions_compatible": "no",
                "result": "not_applicable",
            }
        )
        blocked_substitution["stages"][0]["execution"]["route_preflight"]["material_substitution_check"].update(
            {
                "required": "yes",
                "all_execution_envelope_fields_hold": "no",
                "envelope_violations": ["required independence is not preserved"],
                "full_context_preflight_result": "blocked",
            }
        )
        renderer.render(blocked_substitution)

    def test_console_supports_all_execution_shapes_and_canonical_contexts(self):
        renderer = load_renderer()
        compact = compact_workflow_payload()
        with tempfile.TemporaryDirectory() as directory:
            compact_html = renderer.render(compact, Path(directory) / "prompt_chain_operator.html")
        self.assertIn("APPROVE_PROMPT_00", compact_html)
        self.assertIn("Downstream drafting is locked", compact_html)
        self.assertIn("independent informational update is available", compact_html)
        self.assertIn("may_continue", compact_html)
        compact_prompt_01 = compact_html.split('id="stage-Prompt_01"', 1)[1].split(
            'id="stage-Prompt_info"', 1
        )[0]
        compact_prompt_info = compact_html.split('id="stage-Prompt_info"', 1)[1]
        self.assertIn("No repair is active while APPROVE_PROMPT_00 is merely pending", compact_prompt_01)
        self.assertNotIn("Remove unsupported statements", compact_prompt_01)
        self.assertIn("revise only Prompt_info", compact_prompt_info)

        full = full_chain_payload()
        with tempfile.TemporaryDirectory() as directory:
            full_html = renderer.render(full, Path(directory) / "prompt_chain_operator.html")
        self.assertLess(full_html.index('id="stage-Prompt_00"'), full_html.index('id="stage-Prompt_01"'))
        self.assertIn("Prompt_02 remains valid", full_html)
        self.assertIn("Prompt_03 is locked pending revalidation", full_html)
        self.assertIn("designated main chat task orchestrator", full_html)
        self.assertIn("Repair route for this recorded condition", full_html)
        self.assertNotIn("Fix this before continuing", full_html)
        full_prompt_02 = full_html.split('id="stage-Prompt_02"', 1)[1].split('id="stage-Prompt_03"', 1)[0]
        full_prompt_03 = full_html.split('id="stage-Prompt_03"', 1)[1]
        self.assertIn("accepted-unaffected-validation version 1.0", full_prompt_02)
        self.assertIn("None for the accepted unchanged Prompt_02 branch", full_prompt_02)
        self.assertNotIn("Use the accepted Prompt_00 receipt", full_prompt_02)
        self.assertIn("After Prompt_01 version 1.1 is validated, revalidate Prompt_03", full_prompt_03)
        self.assertNotIn("Remove unsupported statements", full_prompt_03)
        self.assertEqual([], full["stages"][3]["repair"]["affected_descendants"])

        governed = governed_one_payload()
        with tempfile.TemporaryDirectory() as directory:
            single_html = renderer.render(governed, Path(directory) / "single_prompt_operator.html")
        self.assertIn("CONTEXT PREFLIGHT", single_html)
        self.assertIn("Local Execution", single_html)
        self.assertIn("Existing mid-execution pre-render gate", single_html)
        self.assertIn("unresolved", single_html)
        self.assertIn("default-local-source-check-route", single_html)
        self.assertIn("Restore the exact local source or return the missing-source record", single_html)
        self.assertNotIn("Remove unsupported statements", single_html)

        prompt_01_section = full_html.split('id="stage-Prompt_01"', 1)[1].split("</section>", 1)[0]
        packet_match = re.search(r'<textarea class="prompt"[^>]*>(.*?)</textarea>', prompt_01_section, re.DOTALL)
        self.assertIsNotNone(packet_match)
        packet = html_lib.unescape(packet_match.group(1))
        for marker in full["stages"][1]["execution"]["instructions"].values():
            self.assertEqual(1, packet.count(marker))
        self.assertNotIn("UNSELECTED PROFILE", packet)

        for required_once in (
            full["operator"]["environment_route"],
            full["stages"][1]["action"],
            full["stages"][1]["continuation"]["next_action"],
            full["stages"][1]["execution"]["model_floor_reason"],
            full["stages"][1]["execution"]["observed_platform_effort_label"],
            full["stages"][1]["execution"]["helper_role"],
        ):
            self.assertEqual(1, packet.count(required_once))

        governed["operator"]["execution_shape"] = "compact_workflow"
        with self.assertRaisesRegex(renderer.PayloadError, "single_prompt_operator requires governed_one_prompt"):
            renderer.render(governed)

    def test_output_filename_is_bound_to_console_surface(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaisesRegex(renderer.PayloadError, "output filename must be"):
                renderer.render(console_payload(), root / "console.html")
            renderer.render(console_payload(), root / "prompt_chain_operator.html")
            with self.assertRaisesRegex(renderer.PayloadError, "output filename must be"):
                renderer.render(governed_one_payload(), root / "prompt_chain_operator.html")
            renderer.render(governed_one_payload(), root / "single_prompt_operator.html")

    def test_console_status_does_not_manufacture_a_stop_gate(self):
        renderer = load_renderer()
        payload = console_payload()
        payload["stages"][0]["status"] = {
            "code": "ready_for_review",
            "summary": "Qualification unique to status: only the supplied synthetic note was inspected.",
        }
        payload["stages"][0]["continuation"] = {
            "state": "may_continue",
            "reason": "The accepted design authorizes the independent next stage; this page adds no pause.",
            "next_action": "Continue the already authorized independent work.",
            "owner": "task orchestrator",
            "basis": "accepted design version 1.0, independent-stage route",
        }

        with tempfile.TemporaryDirectory() as directory:
            html = renderer.render(payload, Path(directory) / "prompt_chain_operator.html")

        self.assertIn("Ready For Review", html)
        self.assertIn("Qualification unique to status: only the supplied synthetic note was inspected.", html)
        self.assertIn("may_continue", html)
        self.assertIn("May continue", html)
        self.assertIn("Continue the already authorized independent work.", html)
        self.assertNotIn("Waiting for your approval", html)

    def test_multiline_effective_instructions_preserve_visible_layout(self):
        renderer = load_renderer()
        console = console_payload()
        console["stages"][0]["execution"]["instructions"]["task_specific"] = (
            "FIRST RULE\nSECOND RULE\n  INDENTED DETAIL"
        )
        with tempfile.TemporaryDirectory() as directory:
            console_html = renderer.render(console, Path(directory) / "prompt_chain_operator.html")
        self.assertIn(
            '<dd class="literal">FIRST RULE\nSECOND RULE\n  INDENTED DETAIL</dd>',
            console_html,
        )
        self.assertIn("white-space: pre-wrap", console_html)

    def test_source_blocked_console_does_not_invent_an_approval_gate(self):
        renderer = load_renderer()
        payload = governed_one_payload()
        payload["stages"][0]["status"] = {
            "code": "source_unavailable",
            "summary": "The illustrative source file is unavailable.",
        }
        payload["stages"][0]["continuation"] = {
            "state": "must_wait",
            "reason": "The source named by the accepted stage is unavailable.",
            "next_action": "Supply synthetic-notes.txt version 1.0 or return the source failure to its owner.",
            "owner": "source owner",
            "basis": "illustrative source requirement synthetic-notes.txt version 1.0",
        }
        with tempfile.TemporaryDirectory() as directory:
            html = renderer.render(payload, Path(directory) / "single_prompt_operator.html")

        self.assertIn("Source Unavailable", html)
        self.assertIn("Supply synthetic-notes.txt version 1.0", html)
        self.assertNotIn("Approve exact current gate", html)


    def test_no_javascript_fallback_keeps_manual_content_and_hides_dead_controls(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            console_html = renderer.render(console_payload(), Path(directory) / "prompt_chain_operator.html")
        self.assertIn("<noscript>", console_html)
        self.assertIn("Select and copy the bookmark JSON above", console_html)
        self.assertIn('id="bookmark-json" readonly', console_html)
        self.assertIn('<textarea class="prompt"', console_html)
        self.assertIn("[data-js-control] { display: none; }", console_html)
        for button in re.findall(r"<button\b[^>]*>", console_html):
            self.assertIn("data-js-control", button)

    def test_completion_rows_keep_expected_result_actual_result_kind_and_receipt_distinct(self):
        renderer = load_renderer()
        payload = console_payload()
        payload["operator"]["completion"]["conditions"].append(
            {
                "criterion_id": "C-human-gate",
                "expected_result": "The named owner records a decision for the exact briefing version.",
                "check_kind": "human_approval",
                "exact_artifact_or_input_version": "synthetic-briefing 1.0",
                "check_command_or_inspection": "Inspect the existing gate record for an exact version match.",
                "evidence_locator": "No approval record supplied",
                "responsible_validator": "named illustrative approval owner",
                "validator_decision_or_approval_receipt": "unknown; no decision recorded",
                "result": "not_run",
            }
        )
        with tempfile.TemporaryDirectory() as directory:
            html = renderer.render(payload, Path(directory) / "prompt_chain_operator.html")

        self.assertIn("Expected result", html)
        self.assertIn("Actual result", html)
        self.assertIn("human_approval", html)
        self.assertIn("unknown; no decision recorded", html)
        self.assertIn("not_run", html)



    def test_console_renders_untrusted_text_literally_without_network_resources(self):
        renderer = load_renderer()
        source_text = '<img src="https://example.invalid/tracker" onerror="alert(1)"> Café 漢字'

        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "prompt_chain_operator.html"
            payload = console_payload()
            payload["task"]["title"] = source_text
            html = renderer.render(payload, output)

        self.assertIn(
            '&lt;img src=&quot;https://example.invalid/tracker&quot; '
            'onerror=&quot;alert(1)&quot;&gt; Café 漢字',
            html,
        )
        self.assertNotIn(source_text, html)
        self.assertNotRegex(html, r'<(?:script|link|img)[^>]+(?:src|href)=["\']https?://')



    def test_versioned_bookmark_rejection_never_unlocks_or_replaces_console_state(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            html = renderer.render(console_payload(), Path(directory) / "prompt_chain_operator.html")

        self.assertIn("Download workflow-state bookmark", html)
        self.assertIn('id="bookmark-json"', html)
        self.assertIn("Import bookmark for recovery", html)
        self.assertIn("UNVERIFIED recovery data", html)
        self.assertNotRegex(html, r">\s*(?:Accept|Advance|Run all)\s*<")
        self.assertLess(html.index("Stay in the main chat"), html.index("Complete task prompt"))

        duplicate_payload = console_payload()
        duplicate_payload["stages"][0]["handoff"]["references"].append(
            {"id": "handoff-source-check", "version": "1.0", "receipt_locator": "illustrative-only"}
        )
        with self.assertRaisesRegex(renderer.PayloadError, "must not repeat"):
            renderer.render(duplicate_payload)

        script = RENDERER_PATH.parents[1] / "assets" / "interactions.js"
        program = f"""
const api = require({json.dumps(str(script))});
const contract = {{
  taskId: "illustrative-youth-briefing",
  operatorId: "prompt-chain-operator-youth",
  operatorVersion: "1.0",
  formatVersion: "prompt-maker-bookmark-1",
  allowedStageIds: ["Prompt_00"],
  allowedReferences: [{{ id: "handoff-source-check", version: "1.0" }}],
  currentReferences: [{{ id: "handoff-source-check", version: "1.0", receipt_locator: "illustrative-only" }}],
  referencesByStage: {{
    Prompt_00: [{{ id: "handoff-source-check", version: "1.0", receipt_locator: "illustrative-only" }}]
  }}
}};
const stale = api.validateBookmark({{
  task_id: contract.taskId,
  operator_id: contract.operatorId,
  operator_version: "0.9",
  format_version: contract.formatVersion,
  reported_current_stage: "Prompt_00",
  references: [{{ id: "handoff-source-check", version: "1.0", receipt_locator: "illustrative-only" }}]
}}, contract);
const matching = api.validateBookmark({{
  task_id: contract.taskId,
  operator_id: contract.operatorId,
  operator_version: contract.operatorVersion,
  format_version: contract.formatVersion,
  reported_current_stage: "Prompt_00",
  references: [{{ id: "handoff-source-check", version: "1.0", receipt_locator: "illustrative-only" }}]
}}, contract);
const missing = api.validateBookmark({{
  task_id: contract.taskId,
  operator_id: contract.operatorId,
  operator_version: contract.operatorVersion,
  format_version: contract.formatVersion,
  reported_current_stage: "Prompt_00",
  references: []
}}, contract);
const extra = api.validateBookmark({{
  task_id: contract.taskId,
  operator_id: contract.operatorId,
  operator_version: contract.operatorVersion,
  format_version: contract.formatVersion,
  reported_current_stage: "Prompt_00",
  references: [
    {{ id: "handoff-source-check", version: "1.0", receipt_locator: "illustrative-only" }},
    {{ id: "extra", version: "1.0", receipt_locator: "not-current" }}
  ]
}}, contract);
const duplicate = api.validateBookmark({{
  task_id: contract.taskId,
  operator_id: contract.operatorId,
  operator_version: contract.operatorVersion,
  format_version: contract.formatVersion,
  reported_current_stage: "Prompt_00",
  references: [
    {{ id: "handoff-source-check", version: "1.0", receipt_locator: "illustrative-only" }},
    {{ id: "handoff-source-check", version: "1.0", receipt_locator: "illustrative-only" }}
  ]
}}, {{
  ...contract,
  allowedReferences: [
    ...contract.allowedReferences,
    {{ id: "second-reference", version: "1.0" }}
  ],
  currentReferences: [
    ...contract.currentReferences,
    {{ id: "second-reference", version: "1.0", receipt_locator: "second-locator" }}
  ],
  referencesByStage: {{
    Prompt_00: [
      ...contract.currentReferences,
      {{ id: "second-reference", version: "1.0", receipt_locator: "second-locator" }}
    ]
  }}
}});
const wrongLocator = api.validateBookmark({{
  task_id: contract.taskId,
  operator_id: contract.operatorId,
  operator_version: contract.operatorVersion,
  format_version: contract.formatVersion,
  reported_current_stage: "Prompt_00",
  references: [{{ id: "handoff-source-check", version: "1.0", receipt_locator: "wrong" }}]
}}, contract);
const otherStage = api.validateBookmark({{
  task_id: contract.taskId,
  operator_id: contract.operatorId,
  operator_version: contract.operatorVersion,
  format_version: contract.formatVersion,
  reported_current_stage: "Prompt_01",
  references: [{{ id: "second-reference", version: "1.0", receipt_locator: "second-locator" }}]
}}, {{
  ...contract,
  allowedStageIds: ["Prompt_00", "Prompt_01"],
  allowedReferences: [...contract.allowedReferences, {{ id: "second-reference", version: "1.0" }}],
  referencesByStage: {{
    ...contract.referencesByStage,
    Prompt_01: [{{ id: "second-reference", version: "1.0", receipt_locator: "second-locator" }}]
  }}
}});
process.stdout.write(JSON.stringify({{ stale, matching, missing, extra, duplicate, wrongLocator, otherStage }}));
"""
        run = subprocess.run(
            ["node", "-e", program],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        observed = json.loads(run.stdout)
        self.assertFalse(observed["stale"]["ok"])
        self.assertFalse(observed["stale"]["unlock"])
        self.assertIn("operator version", observed["stale"]["message"])
        self.assertTrue(observed["matching"]["ok"])
        self.assertFalse(observed["matching"]["unlock"])
        self.assertIn("revalidate", observed["matching"]["message"])
        for key in ("missing", "extra", "duplicate", "wrongLocator"):
            self.assertFalse(observed[key]["ok"])
            self.assertFalse(observed[key]["unlock"])
        self.assertIn("repeats", observed["duplicate"]["message"])
        self.assertIn("receipt locator", observed["wrongLocator"]["message"])
        self.assertTrue(observed["otherStage"]["ok"])
        self.assertFalse(observed["otherStage"]["unlock"])

    def test_console_reading_links_are_safe_portable_and_truthful(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            supplied = root / "artifacts" / "synthetic-notes.txt"
            supplied.parent.mkdir()
            supplied.write_text("synthetic only\n", encoding="utf-8")
            payload = full_chain_payload()
            payload["stages"][0]["reading_views"] = [
                {"label": "Synthetic notes", "path": "artifacts/synthetic-notes.txt", "availability": "available"},
                {
                    "label": "Supplied external reference",
                    "path": "https://example.invalid/reference?version=1#claim",
                    "availability": "available",
                },
                {
                    "label": "Original local working file",
                    "path": r"C:\private\working-note.txt",
                    "availability": "unavailable",
                    "note": "Not included in this portable review bundle.",
                },
            ]
            html = renderer.render(payload, root / "prompt_chain_operator.html")

            self.assertIn('href="artifacts/synthetic-notes.txt"', html)
            self.assertIn('href="https://example.invalid/reference?version=1#claim"', html)
            self.assertNotIn("https%3A", html)
            self.assertIn(r"C:\private\working-note.txt", html)
            self.assertNotIn('href="C:', html)

            bad_paths = (
                ("javascript:alert(1)", "dangerous URL scheme"),
                ("java%73cript%3Aalert(1)", "encoded dangerous URL scheme"),
                ("https%3A%2F%2Fexample.invalid%2Fhidden", "encoded URL scheme"),
                ("https://example.invalid/a%0Aheader", "encoded control characters"),
                ("%2e%2e/outside.txt", "portable relative path"),
                ("%252e%252e%252foutside.txt", "portable relative path"),
                ("artifacts%5csynthetic-notes.txt", "portable relative path"),
                ("artifacts/\x01bad.txt", "control characters"),
            )
            for index, (bad_path, message) in enumerate(bad_paths):
                case_root = root / f"bad-{index}"
                case_root.mkdir()
                bad_payload = full_chain_payload()
                bad_payload["stages"][0]["reading_views"] = [
                    {"label": "Bad path", "path": bad_path, "availability": "available"}
                ]
                with self.subTest(path=bad_path):
                    with self.assertRaisesRegex(renderer.PayloadError, message):
                        renderer.render(bad_payload, case_root / "prompt_chain_operator.html")

            missing_payload = full_chain_payload()
            missing_payload["stages"][0]["reading_views"] = [
                {"label": "Missing companion", "path": "artifacts/missing.html", "availability": "available"}
            ]
            missing_root = root / "missing-case"
            missing_root.mkdir()
            missing_html = renderer.render(missing_payload, missing_root / "prompt_chain_operator.html")
            self.assertIn("unavailable", missing_html)
            self.assertIn("artifacts/missing.html", missing_html)
            self.assertIn("may_continue", missing_html)
            self.assertNotIn('href="artifacts/missing.html"', missing_html)

            symlink_root = root / "symlink-case"
            symlink_root.mkdir()
            outside = root / "outside.txt"
            outside.write_text("outside bundle\n", encoding="utf-8")
            escape = symlink_root / "escape.txt"
            try:
                escape.symlink_to(outside)
            except (OSError, NotImplementedError):
                pass
            else:
                bad_payload = full_chain_payload()
                bad_payload["stages"][0]["reading_views"] = [
                    {"label": "Escaping reparse target", "path": "escape.txt", "availability": "available"}
                ]
                with self.assertRaisesRegex(renderer.PayloadError, "outside the portable bundle"):
                    renderer.render(bad_payload, symlink_root / "prompt_chain_operator.html")


if __name__ == "__main__":
    unittest.main()
