"""Synthetic counterexamples for the portable action-declaration checker."""

from __future__ import annotations

import copy
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "plugins/prompt-maker-3-5/skills/prompt-maker-review/scripts"


def load(name):
    spec = importlib.util.spec_from_file_location("test_pm_" + name, SCRIPTS / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


ENGINE = load("workflow_actions")
RENDER = load("render")


def ref(identity, version="1.0"):
    return {"id": identity, "version": version}


def fixture():
    edges = {"Prompt_00": [], "Research": ["Prompt_00"], "Timing": ["Prompt_00"],
             "Note": ["Research"], "Opening": ["Research", "Timing"], "Pair": ["Note", "Opening"]}
    nodes = [{"stage_id": sid, "depends_on": parents, "inputs": [ref(p + ".json") for p in parents],
              "output": ref(sid + ".json"), "producer": sid + " producer", "semantic_owner_stage_id": sid,
              "validator": {"owner": sid + " validator", "kind": "expert_review", "independent": False},
              "required_gates": [], "conditions": []} for sid, parents in edges.items()]
    record = {"format_version": "prompt-maker-actions-1", "task_id": "synthetic-only", "execution_shape": "full_chain",
              "design": ref("synthetic-approved-design"), "control": {"state": "active", "evidence_locator": "synthetic instruction 4"},
              "execution_scope": {"stage_ids": list(edges), "action_kinds": sorted(ENGINE.ACTION_KINDS),
                                  "authority_locator": "synthetic execution instruction 4", "remaining_actions": 100},
              "nodes": nodes, "gates": [{"id": "APPROVE_PROMPT_00", "subject": ref("Prompt_00.json"), "owner": "operator"}],
              "receipts": [], "defects": [], "changes": []}
    for node in nodes:
        record["receipts"].append(validation(node))
    record["receipts"].append(approval(record["gates"][0]))
    return record


def node(record, sid):
    return next(item for item in record["nodes"] if item["stage_id"] == sid)


def validation(target):
    return {"id": "validation-" + target["stage_id"], "kind": "validation", "subject": copy.deepcopy(target["output"]),
            "input_versions": copy.deepcopy(target["inputs"]),
            "decision": "pass", "owner": target["validator"]["owner"], "origin": "validator_record",
            "check_kind": target["validator"]["kind"], "validity": "current", "evidence_locator": "synthetic checks, exact candidate"}


def approval(gate):
    return {"id": "approval-" + gate["id"], "kind": "human_approval", "subject": copy.deepcopy(gate["subject"]),
            "decision": "approved", "owner": gate["owner"], "origin": "operator_message", "gate_id": gate["id"],
            "validity": "current", "evidence_locator": "synthetic operator message: exact candidate"}


def action(record, sid="Opening", kind="run_stage"):
    target = node(record, sid)
    return {"kind": kind, "target_stage_id": sid, "actor": target["producer"],
            "subject": copy.deepcopy(target["output"]), "inputs": copy.deepcopy(target["inputs"])}


def defect(record, sid="Opening", classification="local_output", owner=None):
    item = {"id": "defect-1", "stage_id": sid, "owner_stage_id": owner or sid,
            "classification": classification, "expected_result": "Evidence retains may and the condition.",
            "observation": "Synthetic output claims an unconditional guarantee.", "location": "Opening paragraph 2",
            "next_check": "Compare exact synthetic evidence and time the revised opening.",
            "attempt_limits": {"local_repair": 1, "reopen_owner": 1}, "attempts": []}
    record["defects"].append(item)
    return item


def repair(record, sid="Opening", kind="local_repair"):
    result = action(record, sid, kind)
    result.update({"defect_id": "defect-1", "method": "restore source qualification", "new_output": ref(sid + ".json", "1.1"),
                   "supersedes": copy.deepcopy(result["subject"]), "prior_approval_inherited": False})
    return result


def change(record, sid="Research", impact="known"):
    previous = copy.deepcopy(node(record, sid)["output"])
    node(record, sid)["output"]["version"] = "1.1"
    result = {"id": "change-" + sid, "stage_id": sid, "prior_output": previous,
              "new_output": copy.deepcopy(node(record, sid)["output"]), "impact": impact, "unaffected": []}
    return result


class WorkflowActionsTests(unittest.TestCase):
    def assertBlocked(self, record, proposed, code):
        result = ENGINE.check_action(record, proposed)
        self.assertFalse(result["allowed"], result)
        self.assertIn(code, {item["code"] for item in result["blockers"]}, result)
        return result

    def test_allowed_action_is_read_only_and_establishes_no_approval(self):
        record = fixture()
        proposed = action(record)
        before = copy.deepcopy((record, proposed))
        result = ENGINE.check_action(record, proposed)
        self.assertTrue(result["allowed"], result)
        self.assertEqual("declared_records_only", result["evidence_scope"])
        self.assertEqual("not_established", result["approval"])
        self.assertFalse(result["executed"])
        self.assertEqual(before, (record, proposed))

    def test_prompt00_gate_precedes_every_later_branch(self):
        record = fixture()
        record["receipts"] = [r for r in record["receipts"] if r["kind"] != "human_approval"]
        for sid in ("Research", "Timing", "Opening"):
            with self.subTest(sid=sid):
                result = self.assertBlocked(record, action(record, sid), "approval_missing_or_stale")
                self.assertIn("operator", {b["owner"] for b in result["blockers"]})
        self.assertTrue(ENGINE.check_action(record, action(record, "Prompt_00"))["allowed"])
        self.assertTrue(ENGINE.check_action(record, action(record, "Opening", "wait"))["allowed"])

    def test_pending_prompt00_allows_authorised_map_repair(self):
        record = fixture()
        record["receipts"] = [r for r in record["receipts"] if r["kind"] != "human_approval"]
        defect(record, "Prompt_00")
        self.assertTrue(ENGINE.check_action(record, repair(record, "Prompt_00"))["allowed"])

    def test_local_output_stop_allows_repair_and_unrelated_approved_work(self):
        record = fixture()
        node(record, "Opening")["conditions"] = [{"id": "QA-wording", "action_kinds": ["run_stage"], "result": "fail",
                                                   "owner": "Opening validator", "evidence_locator": "synthetic paragraph 2"}]
        defect(record)
        self.assertBlocked(record, action(record), "condition_not_passed")
        self.assertTrue(ENGINE.check_action(record, repair(record))["allowed"])
        self.assertTrue(ENGINE.check_action(record, action(record, "Note"))["allowed"])

    def test_hard_source_or_budget_stop_blocks_repairs_when_it_applies(self):
        for label in ("source authority unknown", "hard word budget unresolved", "required reviewer unavailable"):
            with self.subTest(label=label):
                record = fixture()
                defect(record)
                node(record, "Opening")["conditions"] = [{"id": label, "action_kinds": ["run_stage", "local_repair"],
                                                           "result": "unknown", "owner": "existing owner", "evidence_locator": "synthetic failure"}]
                self.assertBlocked(record, repair(record), "condition_not_passed")

    def test_cancel_pause_and_exhaustion_cannot_be_bypassed_by_branch_or_retry(self):
        for state in ("cancelled", "paused"):
            record = fixture()
            record["control"]["state"] = state
            defect(record)
            for proposed in (action(record, "Note"), repair(record)):
                self.assertBlocked(record, proposed, "global_stop")
            self.assertTrue(ENGINE.check_action(record, action(record, "Opening", "wait"))["allowed"])
        record = fixture()
        record["execution_scope"]["remaining_actions"] = 0
        self.assertBlocked(record, action(record), "budget_exhausted")

    def test_one_stage_scope_does_not_authorise_longer_chain(self):
        record = fixture()
        record["execution_scope"]["stage_ids"] = ["Research"]
        self.assertTrue(ENGINE.check_action(record, action(record, "Research"))["allowed"])
        self.assertBlocked(record, action(record, "Note"), "outside_execution_scope")
        record["execution_scope"]["stage_ids"].append("Note")
        self.assertTrue(ENGINE.check_action(record, action(record, "Note"))["allowed"])
        record["execution_scope"]["action_kinds"] = ["validate"]
        self.assertBlocked(record, action(record, "Note"), "outside_execution_scope")

    def test_progress_note_cannot_supply_a_receipt(self):
        record = fixture()
        record["receipts"][-1]["origin"] = "progress_note"
        with self.assertRaisesRegex(ENGINE.WorkflowError, "operator_message"):
            ENGINE.check_action(record, action(record))

    def test_approval_is_bound_to_owner_version_hash_and_validity(self):
        for field, value in (("owner", "producer"), ("validity", "expired"), ("validity", "unknown"), ("decision", "rejected")):
            with self.subTest(field=field, value=value):
                record = fixture()
                record["receipts"][-1][field] = value
                self.assertBlocked(record, action(record), "approval_missing_or_stale")
        record = fixture()
        record["receipts"][-1]["subject"]["version"] = "0.9"
        self.assertBlocked(record, action(record), "approval_missing_or_stale")
        record = fixture()
        node(record, "Prompt_00")["output"]["hash"] = "sha256:" + "a" * 64
        record["gates"][0]["subject"]["hash"] = "sha256:" + "a" * 64
        self.assertBlocked(record, action(record), "approval_missing_or_stale")

    def test_required_qa_cannot_be_replaced_by_mechanical_receipt(self):
        record = fixture()
        record["receipts"][1]["check_kind"] = "deterministic"
        self.assertBlocked(record, action(record, "Note"), "validation_missing_or_failed")

    def test_expired_validation_and_failed_current_review_cannot_unlock_a_child(self):
        record = fixture()
        record["receipts"][1]["validity"] = "expired"
        self.assertBlocked(record, action(record, "Note"), "validation_missing_or_failed")
        record = fixture()
        disputed = copy.deepcopy(record["receipts"][1])
        disputed.update({"id": "disputed-research", "decision": "fail"})
        record["receipts"].append(disputed)
        self.assertBlocked(record, action(record, "Note"), "validation_missing_or_failed")

    def test_transitive_stale_input_cannot_hide_behind_unchanged_parent_output(self):
        record = fixture()
        # The research output itself is unchanged, but the reviewed map basis
        # was superseded. No declared change/reuse record accounts for it.
        node(record, "Prompt_00")["output"]["version"] = "1.1"
        record["gates"][0]["subject"]["version"] = "1.1"
        record["receipts"][0] = validation(node(record, "Prompt_00"))
        record["receipts"][-1] = approval(record["gates"][0])
        self.assertBlocked(record, action(record, "Note"), "parent_version_stale_or_missing")
        node(record, "Research")["inputs"][0]["version"] = "1.1"
        self.assertBlocked(record, action(record, "Note"), "validation_missing_or_failed")

    def test_new_parent_version_blocks_stale_child_and_receipts(self):
        record = fixture()
        changed = change(record)
        record["changes"].append(changed)
        result = self.assertBlocked(record, action(record), "parent_version_stale_or_missing")
        self.assertIn("validation_missing_or_failed", {b["code"] for b in result["blockers"]})
        record["receipts"][1] = validation(node(record, "Research"))
        self.assertBlocked(record, action(record), "affected_validation_stale")
        record["receipts"][1]["revalidates_changes"] = [changed["id"]]
        node(record, "Opening")["inputs"][0]["version"] = "1.1"
        self.assertTrue(ENGINE.check_action(record, action(record))["allowed"])

    def test_changed_proposal_cannot_reuse_old_exact_approval(self):
        record = fixture()
        proposal = node(record, "Note")["output"]
        record["gates"].append({"id": "APPROVE_WIKI_PROPOSAL", "subject": copy.deepcopy(proposal), "owner": "operator"})
        node(record, "Note")["required_gates"] = ["APPROVE_WIKI_PROPOSAL"]
        record["receipts"].append(approval(record["gates"][-1]))
        self.assertTrue(ENGINE.check_action(record, action(record, "Note"))["allowed"])
        node(record, "Note")["output"]["version"] = "1.1"
        record["gates"][-1]["subject"]["version"] = "1.1"
        self.assertBlocked(record, action(record, "Note"), "approval_missing_or_stale")

    def test_stale_generic_gate_subject_cannot_approve_a_changed_proposal(self):
        record = fixture()
        proposal = copy.deepcopy(node(record, "Note")["output"])
        record["gates"].append({"id": "APPROVE_PROPOSAL", "subject": proposal, "owner": "operator"})
        node(record, "Note")["required_gates"] = ["APPROVE_PROPOSAL"]
        record["receipts"].append(approval(record["gates"][-1]))
        node(record, "Note")["output"]["version"] = "1.1"
        self.assertBlocked(record, action(record, "Note"), "gate_subject_stale")

    def test_parent_output_acceptance_controls_direct_and_transitive_consumers(self):
        record = fixture()
        gate = {"id": "APPROVE_RESEARCH", "subject": copy.deepcopy(node(record, "Research")["output"]),
                "owner": "research decision owner"}
        record["gates"].append(gate)
        node(record, "Research")["required_gates"] = [gate["id"]]
        before = copy.deepcopy(record)
        for sid in ("Note", "Opening", "Pair"):
            with self.subTest(sid=sid):
                result = self.assertBlocked(record, action(record, sid), "approval_missing_or_stale")
                self.assertIn("research decision owner", {b["owner"] for b in result["blockers"]})
        self.assertTrue(ENGINE.check_action(record, action(record, "Timing"))["allowed"])
        self.assertEqual(before, record)
        record["receipts"].append(approval(gate))
        for sid in ("Note", "Opening", "Pair"):
            with self.subTest(approved=sid):
                self.assertTrue(ENGINE.check_action(record, action(record, sid))["allowed"])

    def test_parent_acceptance_cannot_be_supplied_by_stale_or_wrong_receipt(self):
        for field, value in (("owner", "other decision owner"), ("validity", "expired"),
                             ("validity", "revoked"), ("decision", "rejected")):
            record = fixture()
            gate = {"id": "APPROVE_RESEARCH", "subject": copy.deepcopy(node(record, "Research")["output"]),
                    "owner": "operator", "scope": "output_acceptance"}
            record["gates"].append(gate)
            node(record, "Research")["required_gates"] = [gate["id"]]
            receipt = approval(gate)
            receipt[field] = value
            record["receipts"].append(receipt)
            with self.subTest(field=field, value=value):
                self.assertBlocked(record, action(record, "Pair"), "approval_missing_or_stale")
        for mismatch in ("version", "hash"):
            record = fixture()
            gate = {"id": "APPROVE_RESEARCH", "subject": copy.deepcopy(node(record, "Research")["output"]),
                    "owner": "operator"}
            gate["subject"][mismatch] = "old-version" if mismatch == "version" else "sha256:" + "a" * 64
            record["gates"].append(gate)
            node(record, "Research")["required_gates"] = [gate["id"]]
            record["receipts"].append(approval(gate))
            with self.subTest(mismatch=mismatch):
                self.assertBlocked(record, action(record, "Pair"), "gate_subject_stale")

    def test_historical_action_gate_and_other_subject_are_not_output_acceptance(self):
        for gate in (
            {"id": "PERMIT_RESEARCH_ACTION", "subject": ref("Research.json"), "owner": "operator", "scope": "stage_action"},
            {"id": "PERMIT_RESEARCH_ACTION", "subject": ref("external-research-permission"), "owner": "operator"},
        ):
            record = fixture()
            record["gates"].append(gate)
            node(record, "Research")["required_gates"] = [gate["id"]]
            with self.subTest(gate=gate):
                self.assertBlocked(record, action(record, "Research"), "approval_missing_or_stale")
                self.assertTrue(ENGINE.check_action(record, action(record, "Opening"))["allowed"])
                self.assertTrue(ENGINE.check_action(record, action(record, "Pair"))["allowed"])
        gate["scope"] = "unknown"
        with self.assertRaisesRegex(ENGINE.WorkflowError, "gate.scope"):
            ENGINE.check_action(record, action(record, "Pair"))

    def test_parent_approval_request_and_correction_remain_available(self):
        record = fixture()
        gate = {"id": "APPROVE_RESEARCH", "subject": ref("Research.json"), "owner": "operator"}
        record["gates"].append(gate)
        node(record, "Research")["required_gates"] = [gate["id"]]
        proposed = action(record, "Research", "request_approval")
        proposed["gate_id"] = gate["id"]
        self.assertTrue(ENGINE.check_action(record, proposed)["allowed"])
        validate = action(record, "Research", "validate")
        validate["actor"] = node(record, "Research")["validator"]["owner"]
        self.assertTrue(ENGINE.check_action(record, validate)["allowed"])
        defect(record, "Research")
        self.assertTrue(ENGINE.check_action(record, repair(record, "Research"))["allowed"])
        self.assertBlocked(record, proposed, "unresolved_material_defect")
        self.assertBlocked(record, action(record, "Pair"), "approval_missing_or_stale")

    def test_independent_review_has_a_distinct_actor_and_role(self):
        record = fixture()
        target = node(record, "Opening")
        target["validator"]["independent"] = True
        proposed = action(record, "Opening", "validate")
        proposed.update({"actor": target["validator"]["owner"], "reviewer_role": "fresh_independent_reviewer",
                         "independence_verified": True, "producer_answer_key_excluded": True})
        self.assertTrue(ENGINE.check_action(record, proposed)["allowed"])
        for field, value in (("actor", target["producer"]), ("reviewer_role", "successor_primary"),
                             ("producer_answer_key_excluded", False), ("independence_verified", False)):
            case = copy.deepcopy(proposed)
            case[field] = value
            self.assertBlocked(record, case, "independence_not_satisfied")
        target["validator"]["owner"] = target["producer"]
        record["receipts"][4]["owner"] = target["producer"]
        self.assertBlocked(record, action(record, "Pair"), "independent_reviewer_is_producer")

    def test_independent_receipt_cannot_be_just_a_pass_label(self):
        record = fixture()
        node(record, "Opening")["validator"]["independent"] = True
        self.assertBlocked(record, action(record, "Pair"), "independence_evidence_missing")
        receipt = record["receipts"][4]
        receipt.update({"independence_verified": True, "producer_answer_key_excluded": True, "reviewer_role": "fresh_independent_reviewer"})
        self.assertTrue(ENGINE.check_action(record, action(record, "Pair"))["allowed"])

    def test_deficient_parent_and_failed_local_repair_reopen_the_existing_owner(self):
        record = fixture()
        defect(record, classification="deficient_parent", owner="Research")
        result = self.assertBlocked(record, repair(record), "reopen_semantic_owner")
        self.assertIn("Research producer", {b["owner"] for b in result["blockers"]})
        self.assertTrue(ENGINE.check_action(record, repair(record, "Research", "reopen_owner"))["allowed"])
        record = fixture()
        problem = defect(record)
        problem["attempts"].append({"kind": "local_repair", "method": "first correction", "outcome": "failed"})
        self.assertBlocked(record, repair(record), "reopen_semantic_owner")
        self.assertTrue(ENGINE.check_action(record, repair(record, "Opening", "reopen_owner"))["allowed"])

    def test_repair_cannot_route_a_parent_defect_to_an_unrelated_ready_branch(self):
        record = fixture()
        defect(record, classification="deficient_parent", owner="Note")
        with self.assertRaisesRegex(ENGINE.WorkflowError, "upstream semantic owner"):
            ENGINE.check_action(record, repair(record))

    def test_disguised_run_cannot_reset_open_defect_or_exhausted_repair_history(self):
        record = fixture()
        problem = defect(record)
        self.assertBlocked(record, action(record), "local_repair_required")
        problem["attempts"] = [{"kind": "local_repair", "method": "first", "outcome": "failed"},
                               {"kind": "reopen_owner", "method": "second", "outcome": "failed"}]
        self.assertBlocked(record, action(record), "repair_budget_exhausted")
        self.assertTrue(ENGINE.check_action(record, action(record, "Note"))["allowed"])
        self.assertBlocked(record, action(record, "Pair"), "unresolved_material_defect")
        record = fixture()
        defect(record, classification="deficient_parent", owner="Research")
        self.assertBlocked(record, action(record), "reopen_semantic_owner")
        self.assertBlocked(record, action(record, "Research"), "reopen_semantic_owner")
        self.assertBlocked(record, action(record, "Note"), "unresolved_material_defect")
        self.assertTrue(ENGINE.check_action(record, action(record, "Timing"))["allowed"])

    def test_repair_has_new_identity_binding_no_inherited_approval_and_bounded_attempts(self):
        record = fixture()
        problem = defect(record)
        for mutation, code in (({"new_output": ref("Opening.json")}, "repair_needs_new_version"),
                               ({"supersedes": ref("Opening.json", "0.9")}, "repair_needs_new_version"),
                               ({"prior_approval_inherited": True}, "approval_inheritance_forbidden")):
            proposed = repair(record)
            proposed.update(mutation)
            self.assertBlocked(record, proposed, code)
        problem["attempts"] = [{"kind": "local_repair", "method": "restore source qualification", "outcome": "failed"}]
        self.assertBlocked(record, repair(record), "identical_retry")
        problem["attempts"].append({"kind": "reopen_owner", "method": "owner correction", "outcome": "failed"})
        self.assertBlocked(record, repair(record, "Opening", "reopen_owner"), "repair_budget_exhausted")

    def test_missing_companion_is_repairable_without_invalidating_source_or_branches(self):
        record = fixture()
        defect(record, classification="missing_presentation")
        proposed = action(record, "Opening", "repair_presentation")
        proposed.update({"defect_id": "defect-1", "method": "compose exact companion"})
        before = copy.deepcopy(record["receipts"])
        self.assertTrue(ENGINE.check_action(record, proposed)["allowed"])
        self.assertTrue(ENGINE.check_action(record, action(record, "Note"))["allowed"])
        self.assertEqual(before, record["receipts"])
        record["defects"][0]["attempts"].append({"kind": "repair_presentation", "method": "first companion repair", "outcome": "failed"})
        self.assertBlocked(record, proposed, "repair_budget_exhausted")

    def test_presentation_repair_rejects_added_missing_and_substituted_inputs(self):
        record = fixture()
        defect(record, classification="missing_presentation")
        proposed = action(record, "Opening", "repair_presentation")
        proposed.update({"defect_id": "defect-1", "method": "compose exact companion"})
        variants = [proposed["inputs"] + [ref("excluded-source")], proposed["inputs"][:-1],
                    [ref("Research.json", "old"), ref("Timing.json")],
                    [dict(ref("Research.json"), hash="sha256:" + "b" * 64), ref("Timing.json")]]
        for inputs in variants:
            case = copy.deepcopy(proposed)
            case["inputs"] = inputs
            with self.subTest(inputs=inputs):
                self.assertBlocked(record, case, "input_versions_mismatch")
        self.assertTrue(ENGINE.check_action(record, proposed)["allowed"])

    def test_presentation_repair_uses_recorded_basis_without_unrelated_acceptance_gate(self):
        record = fixture()
        defect(record, classification="missing_presentation")
        gate = {"id": "APPROVE_RESEARCH", "subject": ref("Research.json"), "owner": "operator"}
        record["gates"].append(gate)
        node(record, "Research")["required_gates"] = [gate["id"]]
        node(record, "Opening")["conditions"] = [{"id": "substantive-review", "action_kinds": ["run_stage"],
                                                   "result": "unknown", "owner": "review owner", "evidence_locator": "synthetic scope"}]
        proposed = action(record, "Opening", "repair_presentation")
        proposed.update({"defect_id": "defect-1", "method": "compose exact historical companion"})
        before = copy.deepcopy(record)
        self.assertTrue(ENGINE.check_action(record, proposed)["allowed"])
        self.assertBlocked(record, action(record), "approval_missing_or_stale")
        self.assertEqual(before, record)
        # A newer parent does not rewrite the exact historical file being read.
        node(record, "Research")["output"]["version"] = "1.1"
        self.assertTrue(ENGINE.check_action(record, proposed)["allowed"])
        record["control"]["state"] = "paused"
        self.assertBlocked(record, proposed, "global_stop")

    def test_unknown_external_write_requires_destination_inspection_not_duplicate_retry(self):
        record = fixture()
        defect(record, classification="external_outcome_unknown")
        self.assertBlocked(record, action(record), "external_outcome_unknown")
        self.assertBlocked(record, repair(record), "external_outcome_unknown")
        proposed = action(record, "Opening", "inspect_external_outcome")
        proposed["defect_id"] = "defect-1"
        self.assertTrue(ENGINE.check_action(record, proposed)["allowed"])
        self.assertTrue(ENGINE.check_action(record, action(record, "Note"))["allowed"])

    def test_timing_change_preserves_research_and_note_rechecks_pair(self):
        record = fixture()
        result = ENGINE.affected_work(record, change(record, "Timing"))
        self.assertEqual(["Opening", "Pair", "Timing"], result["revalidate"])
        self.assertEqual(["Note", "Prompt_00", "Research"], result["retain"])
        self.assertTrue(result["assembled_product_check_required"])

    def test_changed_research_reopens_both_products_and_unknown_impact_broadens(self):
        record = fixture()
        changed = change(record)
        self.assertEqual(["Note", "Opening", "Pair", "Research"], ENGINE.affected_work(record, changed)["revalidate"])
        changed["unaffected"] = [{"stage_id": "Note", "reason": "Changed result was never used by the unchanged note.",
                                  "scope_unchanged": True, "dependency_basis_unchanged": True}]
        self.assertIn("Note", ENGINE.affected_work(record, changed)["retain"])
        changed["impact"] = "uncertain"
        self.assertIn("Note", ENGINE.affected_work(record, changed)["revalidate"])

    def test_unchanged_bytes_with_changed_criteria_do_not_reuse_acceptance_silently(self):
        record = fixture()
        same = copy.deepcopy(node(record, "Research")["output"])
        record["changes"] = [{"id": "new-criteria", "stage_id": "Research", "prior_output": same,
                              "new_output": copy.deepcopy(same), "impact": "known", "unaffected": []}]
        self.assertBlocked(record, action(record, "Note"), "affected_validation_stale")

    def test_explicit_known_unaffected_basis_reuses_original_receipt_without_reissuing_it(self):
        record = fixture()
        changed = change(record)
        changed["unaffected"] = [{"stage_id": "Note", "reason": "Only an unused result changed; the note's premise is identical.",
                                  "scope_unchanged": True, "dependency_basis_unchanged": True}]
        record["changes"].append(changed)
        record["receipts"][1] = validation(node(record, "Research"))
        record["receipts"][1]["revalidates_changes"] = [changed["id"]]
        node(record, "Note")["inputs"][0]["version"] = "1.1"
        old_receipt = copy.deepcopy(record["receipts"][3])
        # Isolate a child using the retained note, without the changed speech.
        node(record, "Pair")["depends_on"] = ["Note"]
        node(record, "Pair")["inputs"] = [ref("Note.json")]
        self.assertTrue(ENGINE.check_action(record, action(record, "Pair"))["allowed"])
        self.assertEqual(old_receipt, record["receipts"][3])
        changed["impact"] = "uncertain"
        self.assertBlocked(record, action(record, "Pair"), "validation_missing_or_failed")

    def test_approval_request_requires_actual_exact_candidate_qa_but_creates_no_decision(self):
        record = fixture()
        proposed = action(record, "Prompt_00", "request_approval")
        proposed["gate_id"] = "APPROVE_PROMPT_00"
        record["receipts"] = []
        self.assertBlocked(record, proposed, "validation_missing_or_failed")
        record["receipts"] = [validation(node(record, "Prompt_00"))]
        result = ENGINE.check_action(record, proposed)
        self.assertTrue(result["allowed"])
        self.assertEqual("not_established", result["approval"])

    def test_approval_request_and_candidate_repair_do_not_require_their_own_decision(self):
        record = fixture()
        gate = {"id": "APPROVE_FINAL", "subject": ref("Opening.json"), "owner": "operator"}
        record["gates"].append(gate)
        node(record, "Opening")["required_gates"] = ["APPROVE_FINAL"]
        proposed = action(record, "Opening", "request_approval")
        proposed["gate_id"] = "APPROVE_FINAL"
        self.assertTrue(ENGINE.check_action(record, proposed)["allowed"])
        defect(record)
        self.assertTrue(ENGINE.check_action(record, repair(record))["allowed"])
        # A known material defect still prevents presenting the candidate as
        # ready for final approval until the existing owner resolves it.
        self.assertBlocked(record, proposed, "unresolved_material_defect")
        record["defects"] = []
        other = {"id": "APPROVE_OTHER", "subject": ref("Note.json"), "owner": "other decision owner"}
        record["gates"].append(other)
        node(record, "Opening")["required_gates"].append("APPROVE_OTHER")
        self.assertBlocked(record, proposed, "approval_missing_or_stale")
        record["receipts"].append(approval(other))
        self.assertTrue(ENGINE.check_action(record, proposed)["allowed"])

    def test_missing_producer_cycle_hidden_dependency_and_non_numeric_budget_rejected(self):
        cases = []
        record = fixture(); node(record, "Note")["depends_on"] = ["Missing"]; cases.append(record)
        record = fixture(); node(record, "Research")["depends_on"] = ["Note"]; cases.append(record)
        record = fixture(); node(record, "Note")["depends_on"] = []; cases.append(record)
        record = fixture(); record["execution_scope"]["remaining_actions"] = True; cases.append(record)
        for record in cases:
            with self.subTest(record=record):
                with self.assertRaises(ENGINE.WorkflowError):
                    ENGINE.check_action(record, action(record))


class RendererActionTests(unittest.TestCase):
    def console(self):
        return json.loads((SCRIPTS.parent / "examples/console.json").read_text(encoding="utf-8"))

    def test_packaged_console_uses_the_portable_structured_check(self):
        payload = self.console()
        document = RENDER.render(payload)
        self.assertIn("declared prerequisites only", document)
        self.assertIn("no approval or execution is created", document)
        self.assertIn("DECLARED ACTION RECORD", document)

    def test_contradictory_prompt00_advance_fails_before_output_write(self):
        payload = self.console()
        source = payload["stages"][0]
        downstream = copy.deepcopy(source)
        downstream.update({"id": "Prompt_01", "title": "Synthetic drafting"})
        downstream["output"]["filename"] = "draft.json"
        downstream["inputs"] = [{"name": source["output"]["filename"], "version": "1.0"}]
        payload["stages"].append(downstream)
        record = payload["operator"]["workflow_record"]
        later = copy.deepcopy(record["nodes"][0])
        later.update({"stage_id": "Prompt_01", "depends_on": ["Prompt_00"], "inputs": [copy.deepcopy(later["output"])],
                      "output": ref("draft.json"), "semantic_owner_stage_id": "Prompt_01"})
        record["nodes"].append(later)
        record["execution_scope"]["stage_ids"].append("Prompt_01")
        downstream["proposed_action"] = {"kind": "wait", "target_stage_id": "Prompt_01", "actor": later["producer"],
                                          "subject": ref("draft.json"), "inputs": copy.deepcopy(later["inputs"])}
        source["status"]["code"] = "waiting_for_approval"
        source["continuation"]["state"] = "must_wait"
        source["continuation"]["next_action"] = "Run Prompt 01 now."
        source["continuation"]["proposed_action"] = copy.deepcopy(downstream["proposed_action"])
        source["continuation"]["proposed_action"]["kind"] = "run_stage"
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "prompt_chain_operator.html"
            with self.assertRaisesRegex(RENDER.PayloadError, "approval_missing_or_stale"):
                RENDER.render(payload, output)
            self.assertFalse(output.exists())
        source["continuation"]["proposed_action"]["kind"] = "wait"
        document = RENDER.render(payload)
        self.assertIn("Wait without advancing Prompt_01", document)
        # Contradictory prose survives only inside an explicitly unverified note.
        self.assertNotIn('<p class="summary">Run Prompt 01 now.', document)

    def test_legacy_prose_is_preserved_as_unverified_reference_never_the_action_lead(self):
        payload = self.console()
        payload["operator"].pop("workflow_record")
        stage = payload["stages"][0]
        stage.pop("proposed_action")
        stage["action"] = "Run Prompt 01 now."
        stage["continuation"]["next_action"] = "Run Prompt 01 now."
        document = RENDER.render(payload)
        self.assertIn("not performed; legacy action notes remain unverified", document)
        self.assertIn("Supplied action notes — unverified reference material", document)
        self.assertIn("Run Prompt 01 now.", document)
        self.assertNotIn('<p class="summary">Run Prompt 01 now.', document)
        self.assertNotIn('<strong>What to do:</strong> Run Prompt 01 now.', document)

    def test_task_stage_or_input_mismatch_cannot_bypass_binding(self):
        for mutation in ("task", "output", "input", "record"):
            payload = self.console()
            if mutation == "task":
                payload["task"]["id"] = "other"
            elif mutation == "output":
                payload["stages"][0]["output"]["version"] = "2.0"
            elif mutation == "input":
                payload["stages"][0]["inputs"][0]["version"] = "2.0"
            else:
                payload["operator"].pop("workflow_record")
            with self.subTest(mutation=mutation):
                with self.assertRaises(RENDER.PayloadError):
                    RENDER.render(payload)


if __name__ == "__main__":
    unittest.main()
