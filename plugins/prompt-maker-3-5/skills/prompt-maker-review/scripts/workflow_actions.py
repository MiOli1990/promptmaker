"""Read-only checks of one declared next action; no execution or approval system.

``check_action(record, action)`` compares explicit, version-bound declarations.
``affected_work(record, change)`` reports dependency-scoped revalidation.
Both return JSON-compatible dictionaries and leave their arguments unchanged.
They neither open receipt locators nor prove that declarations are true. The
lead checks the original sources/receipts and supplies semantic judgments.

The portable record uses ``format_version: prompt-maker-actions-1``, task_id,
execution_shape, design {id, version}, control {state, evidence_locator}, and
execution_scope {stage_ids, action_kinds, authority_locator, remaining_actions}.
The finite action budget is a declared task limit, never a default entitlement.

Each node has stage_id, depends_on (data/accepted-result parent stage IDs), inputs (artifact references),
output (artifact reference), producer, semantic_owner_stage_id, validator
{owner, kind: deterministic|expert_review, independent: bool}, required_gates,
and conditions [{id, action_kinds, result: pass|fail|unknown, owner,
evidence_locator}]. Conditions apply to precisely the listed action kinds;
status labels and prose do not decide whether a repair can proceed.
Approval dependencies use required_gates; data parents occur in inputs. A gate
declared on its own output's producing node is output acceptance by default:
direct and transitive consumers require its current exact approval. An explicit
scope: stage_action makes a gate local to the node's listed action requirements,
so historical permission to perform an earlier action is not inherited.

Artifact references are {id, version, hash?}; measured hashes use sha256:HEX.
Gates are {id, subject: reference, owner, scope?: output_acceptance|stage_action}.
Only gates declared on their own producer propagate as output acceptance;
other required_gates remain explicit requirements of the declaring node.
Receipts are {id, kind:
validation|human_approval, subject, decision: pass|fail|approved|rejected,
owner, origin: validator_record|operator_message, evidence_locator, validity:
current|expired|revoked|unknown, input_versions/check_kind (validation), gate_id
(approval)}. Validation binds both output and the exact inspected inputs.
The reserved APPROVE_PROMPT_00 gate binds the current Prompt_00 output and
remains a prerequisite for later substantive stages regardless of gate scope.

An action is {kind, target_stage_id, actor, subject: reference, inputs: [refs]}.
request_approval adds gate_id. Repairs add defect_id and method; substantive
repairs also add new_output and supersedes references. ``defects`` contains
unresolved defects; retain resolved history in the existing repair record,
outside this pending-action projection. A defect is {id,
stage_id, owner_stage_id, classification: local_output|deficient_parent|
missing_presentation|external_outcome_unknown, expected_result, observation,
location, next_check, attempt_limits: {local_repair, reopen_owner}, attempts:
[{kind, method, outcome: failed|passed|unknown}]}. Retry counts belong to the
material defect across chats/files; the caller must carry the complete history.
Presentation repair binds the exact recorded subject and node inputs, with no
additions, omissions or substitutions. It does not execute the substantive stage
or require its unrelated approval or current-parent acceptance conditions.

Optional changes are versioned records {id, stage_id, prior_output,
new_output, impact: known|uncertain, unaffected: [{stage_id, reason,
scope_unchanged: true, dependency_basis_unchanged: true}]}. Every descendant
is affected unless a known-impact record supports an unchanged branch. A node
can never remain unaffected if it uses an affected parent. Revalidation
receipts for affected nodes name revalidates_changes: [change IDs]. New
versions still need their own receipts; no approval is inherited. Changes can
represent criteria/authority/wording/layout differences even with equal bytes.

This is a consistency check of the supplied records, not independent review,
human approval, a workflow server, a scheduler, a prose parser or a state store.
"""

from __future__ import annotations

import re
from typing import Any


FORMAT_VERSION = "prompt-maker-actions-1"
ACTION_KINDS = frozenset({"run_stage", "local_repair", "reopen_owner", "validate",
                          "request_approval", "wait", "repair_presentation",
                          "inspect_external_outcome"})
REPAIR_KINDS = frozenset({"local_repair", "reopen_owner", "repair_presentation"})
PASSIVE_KINDS = frozenset({"wait"})


class WorkflowError(ValueError):
    """The declarations cannot support an unambiguous action check."""


def _object(value, path):
    if not isinstance(value, dict):
        raise WorkflowError(f"{path} must be an object")
    return value


def _text(value, path):
    if not isinstance(value, str) or not value.strip():
        raise WorkflowError(f"{path} must be a non-empty string")
    return value


def _list(value, path):
    if not isinstance(value, list):
        raise WorkflowError(f"{path} must be a list")
    return value


def _choice(value, choices, path):
    if not isinstance(value, str) or value not in choices:
        raise WorkflowError(f"{path} must be one of {sorted(choices)}")
    return value


def _count(value, path):
    if type(value) is not int or value < 0:
        raise WorkflowError(f"{path} must be a non-negative integer")
    return value


def _strings(value, path, choices=None):
    values = _list(value, path)
    for item in values:
        _text(item, path)
        if choices is not None:
            _choice(item, choices, path)
    if len(set(values)) != len(values):
        raise WorkflowError(f"{path} must not repeat values")
    return values


def _ref(value, path):
    item = _object(value, path)
    for key in ("id", "version"):
        _text(item.get(key), f"{path}.{key}")
    if "hash" in item and (not isinstance(item["hash"], str) or not re.fullmatch(r"sha256:[0-9a-fA-F]{64}", item["hash"])):
        raise WorkflowError(f"{path}.hash must be a measured SHA-256 value")
    return item


def _same(left, right):
    return all(left.get(key) == right.get(key) for key in ("id", "version", "hash"))


def _refs(value, path):
    refs = [_ref(item, path) for item in _list(value, path)]
    if len({item["id"] for item in refs}) != len(refs):
        raise WorkflowError(f"{path} must not repeat artifact identities")
    return refs


def _index(value, key, path):
    result = {}
    for item in _list(value, path):
        _object(item, path)
        identity = _text(item.get(key), f"{path}.{key}")
        if identity in result:
            raise WorkflowError(f"{path} repeats {identity}")
        result[identity] = item
    return result


def _record(record):
    _object(record, "record")
    if record.get("format_version") != FORMAT_VERSION:
        raise WorkflowError(f"record.format_version must be {FORMAT_VERSION}")
    _text(record.get("task_id"), "record.task_id")
    shape = _choice(record.get("execution_shape"), {"compact_workflow", "full_chain", "governed_one_prompt"}, "record.execution_shape")
    _ref(record.get("design"), "record.design")
    control = _object(record.get("control"), "record.control")
    _choice(control.get("state"), {"active", "paused", "cancelled"}, "record.control.state")
    _text(control.get("evidence_locator"), "record.control.evidence_locator")
    scope = _object(record.get("execution_scope"), "record.execution_scope")
    _strings(scope.get("stage_ids"), "record.execution_scope.stage_ids")
    _strings(scope.get("action_kinds"), "record.execution_scope.action_kinds", ACTION_KINDS)
    _text(scope.get("authority_locator"), "record.execution_scope.authority_locator")
    _count(scope.get("remaining_actions"), "record.execution_scope.remaining_actions")
    nodes = _index(record.get("nodes"), "stage_id", "record.nodes")
    if not nodes or (shape == "governed_one_prompt" and (len(nodes) != 1 or "Prompt_00" in nodes)):
        raise WorkflowError("record.nodes must match the declared execution shape")
    if shape != "governed_one_prompt" and "Prompt_00" not in nodes:
        raise WorkflowError("compact/full records require Prompt_00")
    if not set(scope["stage_ids"]).issubset(nodes):
        raise WorkflowError("execution scope names an unknown stage")
    outputs = {}
    for sid, node in nodes.items():
        deps = _strings(node.get("depends_on"), f"{sid}.depends_on")
        if not set(deps).issubset(nodes):
            raise WorkflowError(f"{sid} has a missing dependency producer")
        _refs(node.get("inputs"), f"{sid}.inputs")
        out = _ref(node.get("output"), f"{sid}.output")
        if out["id"] in outputs:
            raise WorkflowError("node output artifact identities must be unique")
        outputs[out["id"]] = sid
        _text(node.get("producer"), f"{sid}.producer")
        if node.get("semantic_owner_stage_id") not in nodes:
            raise WorkflowError(f"{sid}.semantic_owner_stage_id must name an existing owner")
        validator = _object(node.get("validator"), f"{sid}.validator")
        _text(validator.get("owner"), f"{sid}.validator.owner")
        _choice(validator.get("kind"), {"deterministic", "expert_review"}, f"{sid}.validator.kind")
        if type(validator.get("independent")) is not bool:
            raise WorkflowError(f"{sid}.validator.independent must be a boolean")
        _strings(node.get("required_gates"), f"{sid}.required_gates")
        for condition in _index(node.get("conditions"), "id", f"{sid}.conditions").values():
            _strings(condition.get("action_kinds"), f"{sid}.condition.action_kinds", ACTION_KINDS)
            _choice(condition.get("result"), {"pass", "fail", "unknown"}, f"{sid}.condition.result")
            _text(condition.get("owner"), f"{sid}.condition.owner")
            _text(condition.get("evidence_locator"), f"{sid}.condition.evidence_locator")
    visiting, visited = set(), set()

    def visit(sid):
        if sid in visiting:
            raise WorkflowError("dependency graph contains a cycle; repairs are versions, not edges")
        if sid in visited:
            return
        visiting.add(sid)
        for dep in nodes[sid]["depends_on"]:
            visit(dep)
        visiting.remove(sid)
        visited.add(sid)

    for sid in nodes:
        visit(sid)
    # A declared node output used as an input must have a real dependency edge.
    for sid, node in nodes.items():
        for item in node["inputs"]:
            if item["id"] in outputs and outputs[item["id"]] not in node["depends_on"]:
                raise WorkflowError(f"{sid} uses a node output without declaring its dependency")
    gates = _index(record.get("gates"), "id", "record.gates")
    for gate in gates.values():
        _ref(gate.get("subject"), "gate.subject")
        _text(gate.get("owner"), "gate.owner")
        _choice(gate.get("scope", "output_acceptance"), {"output_acceptance", "stage_action"}, "gate.scope")
    for sid, node in nodes.items():
        if not set(node["required_gates"]).issubset(gates):
            raise WorkflowError(f"{sid} names a missing gate")
    if shape != "governed_one_prompt":
        gate = gates.get("APPROVE_PROMPT_00")
        if gate is None or not _same(gate["subject"], nodes["Prompt_00"]["output"]):
            raise WorkflowError("APPROVE_PROMPT_00 must bind the current Prompt_00 output")
    receipts = _index(record.get("receipts"), "id", "record.receipts")
    for receipt in receipts.values():
        _ref(receipt.get("subject"), "receipt.subject")
        kind = _choice(receipt.get("kind"), {"validation", "human_approval"}, "receipt.kind")
        _choice(receipt.get("decision"), {"pass", "fail"} if kind == "validation" else {"approved", "rejected"}, "receipt.decision")
        _choice(receipt.get("origin"), {"validator_record"} if kind == "validation" else {"operator_message"}, "receipt.origin")
        _choice(receipt.get("validity"), {"current", "expired", "revoked", "unknown"}, "receipt.validity")
        if kind == "validation":
            _choice(receipt.get("check_kind"), {"deterministic", "expert_review"}, "receipt.check_kind")
            _refs(receipt.get("input_versions"), "receipt.input_versions")
        for key in ("owner", "evidence_locator"):
            _text(receipt.get(key), f"receipt.{key}")
        if kind == "human_approval" and receipt.get("gate_id") not in gates:
            raise WorkflowError("human approval receipt must identify an existing gate")
        _strings(receipt.get("revalidates_changes", []), "receipt.revalidates_changes")
    defects = _index(record.get("defects", []), "id", "record.defects")
    for defect in defects.values():
        if defect.get("stage_id") not in nodes or defect.get("owner_stage_id") not in nodes:
            raise WorkflowError("defect must name existing failed and semantic-owner stages")
        _choice(defect.get("classification"), {"local_output", "deficient_parent", "missing_presentation", "external_outcome_unknown"}, "defect.classification")
        failed = defect["stage_id"]
        if defect["classification"] == "local_output" and defect["owner_stage_id"] != nodes[failed]["semantic_owner_stage_id"]:
            raise WorkflowError("local defect must reopen its existing semantic owner")
        if defect["classification"] == "deficient_parent":
            ancestors, pending = set(), list(nodes[failed]["depends_on"])
            while pending:
                parent = pending.pop()
                if parent not in ancestors:
                    ancestors.add(parent)
                    pending.extend(nodes[parent]["depends_on"])
            if defect["owner_stage_id"] not in {nodes[parent]["semantic_owner_stage_id"] for parent in ancestors}:
                raise WorkflowError("deficient-parent defect must name an existing upstream semantic owner")
        for key in ("expected_result", "observation", "location", "next_check"):
            _text(defect.get(key), f"defect.{key}")
        limits = _object(defect.get("attempt_limits"), "defect.attempt_limits")
        for kind in ("local_repair", "reopen_owner"):
            _count(limits.get(kind), f"defect.attempt_limits.{kind}")
        for attempt in _list(defect.get("attempts"), "defect.attempts"):
            _object(attempt, "attempt")
            _choice(attempt.get("kind"), REPAIR_KINDS, "attempt.kind")
            _text(attempt.get("method"), "attempt.method")
            _choice(attempt.get("outcome"), {"failed", "passed", "unknown"}, "attempt.outcome")
    changes = _index(record.get("changes", []), "id", "record.changes")
    for change in changes.values():
        _affected(nodes, change)
    return nodes, gates, list(receipts.values()), defects, changes


def _affected(nodes, change):
    sid = change.get("stage_id")
    if sid not in nodes:
        raise WorkflowError("change.stage_id must name an existing stage")
    _text(change.get("id"), "change.id")
    prior = _ref(change.get("prior_output"), "change.prior_output")
    new = _ref(change.get("new_output"), "change.new_output")
    if prior["id"] != new["id"] or not _same(new, nodes[sid]["output"]):
        raise WorkflowError("change must preserve artifact identity and bind its current output")
    impact = _choice(change.get("impact"), {"known", "uncertain"}, "change.impact")
    unaffected = _index(change.get("unaffected", []), "stage_id", "change.unaffected")
    for stage, item in unaffected.items():
        if stage not in nodes or stage == sid:
            raise WorkflowError("unaffected reuse must identify a different existing stage")
        _text(item.get("reason"), "change.unaffected.reason")
        if item.get("scope_unchanged") is not True or item.get("dependency_basis_unchanged") is not True:
            raise WorkflowError("unaffected reuse needs unchanged scope and dependency basis")
    affected = {sid}
    pending = set(nodes) - {sid}
    # Iterate in dependency order, preserving an unaffected branch only after
    # every changed parent has itself been safely retained.
    resolved = set()
    while pending:
        ready = [stage for stage in pending if not (set(nodes[stage]["depends_on"]) & pending)]
        for stage in ready:
            deps = set(nodes[stage]["depends_on"])
            if deps & affected:
                if impact == "known" and stage in unaffected and deps & affected == {sid}:
                    resolved.add(stage)
                else:
                    affected.add(stage)
            else:
                resolved.add(stage)
            pending.remove(stage)
        if not ready:
            raise WorkflowError("dependency graph contains a cycle")
    return affected


def affected_work(record: dict, change: dict) -> dict:
    """Report affected stages; this does not rewrite versions or clear receipts."""
    nodes, _, _, _, _ = _record(record)
    affected = _affected(nodes, _object(change, "change"))
    return {"revalidate": sorted(affected), "retain": sorted(set(nodes) - affected),
            "assembled_product_check_required": len(affected) > 1,
            "evidence_scope": "declared_records_only"}


def check_action(record: dict, action: dict) -> dict:
    """Check one proposed action, returning specific blockers without mutations."""
    nodes, gates, receipts, defects, changes = _record(record)
    _object(action, "action")
    kind = _choice(action.get("kind"), ACTION_KINDS, "action.kind")
    sid = action.get("target_stage_id")
    if sid not in nodes:
        raise WorkflowError("action.target_stage_id must name an existing stage")
    node = nodes[sid]
    actor = _text(action.get("actor"), "action.actor")
    subject = _ref(action.get("subject"), "action.subject")
    inputs = _refs(action.get("inputs"), "action.inputs")
    blockers = []
    validations_checked = set()
    gates_checked = set()

    def block(code, detail, owner=None, stage=sid):
        item = {"code": code, "stage_id": stage, "owner": owner or node["producer"], "detail": detail}
        if item not in blockers:
            blockers.append(item)

    def validation(stage, require_acceptance=False):
        target = nodes[stage]
        if require_acceptance:
            for gate_id in target["required_gates"]:
                gate = gates[gate_id]
                # Match identity first so a superseded own-output gate cannot
                # disappear from the consuming action's acceptance checks.
                if gate.get("scope", "output_acceptance") == "output_acceptance" and gate["subject"]["id"] == target["output"]["id"]:
                    gate_check(gate_id)
        if stage in validations_checked:
            return
        validations_checked.add(stage)
        validator = target["validator"]
        for defect in defects.values():
            controlling_stage = defect["owner_stage_id"] if defect["classification"] == "deficient_parent" else defect["stage_id"]
            if defect["classification"] in {"local_output", "deficient_parent"} and stage == controlling_stage:
                block("unresolved_material_defect", f"{defect['id']} still identifies a material defect in this accepted-result basis.", nodes[defect["owner_stage_id"]]["producer"], stage)
        for dep in target["depends_on"]:
            parent = nodes[dep]
            current = next((item for item in target["inputs"] if item["id"] == parent["output"]["id"]), None)
            if current is None or not _same(current, parent["output"]):
                block("parent_version_stale_or_missing", f"Accepted {stage} still relies on an absent or superseded {dep} input.", parent["producer"], stage)
            validation(dep, require_acceptance=True)

        def basis_matches(receipt):
            inspected = [dict(item) for item in receipt["input_versions"]]
            # Keep original receipts intact. A declared unchanged branch may
            # explain why an old inspected parent remains a sufficient basis
            # after an unrelated change; uncertainty cannot do so.
            for change in changes.values():
                if change["impact"] == "known" and stage not in _affected(nodes, change):
                    inspected = [dict(change["new_output"]) if _same(item, change["prior_output"]) else item for item in inspected]
            return len(inspected) == len(target["inputs"]) and all(any(_same(item, required) for item in inspected) for required in target["inputs"])

        candidates = [r for r in receipts if r["kind"] == "validation" and r["validity"] == "current" and r["check_kind"] == validator["kind"] and _same(r["subject"], target["output"]) and r["owner"] == validator["owner"] and basis_matches(r)]
        if not candidates or any(r["decision"] == "fail" for r in candidates):
            block("validation_missing_or_failed", "Current exact-version validation is missing, disputed or failed.", validator["owner"], stage)
            return
        if validator["independent"] and validator["owner"] == target["producer"]:
            block("independent_reviewer_is_producer", "The designated independent reviewer also produced this work.", validator["owner"], stage)
        for r in candidates:
            if validator["independent"] and (r.get("independence_verified") is not True or r.get("producer_answer_key_excluded") is not True or r.get("reviewer_role") != "fresh_independent_reviewer"):
                block("independence_evidence_missing", "The independent role, separate producer and excluded answer key must be declared.", validator["owner"], stage)
        for change in changes.values():
            if stage in _affected(nodes, change) and not any(change["id"] in r.get("revalidates_changes", []) for r in candidates if r["decision"] == "pass"):
                block("affected_validation_stale", f"Revalidate the dependency affected by {change['id']}.", validator["owner"], stage)

    def gate_check(gate_id):
        if gate_id in gates_checked:
            return
        gates_checked.add(gate_id)
        gate = gates[gate_id]
        candidates = [r for r in receipts if r["kind"] == "human_approval" and r["validity"] == "current" and r["gate_id"] == gate_id and r["owner"] == gate["owner"] and _same(r["subject"], gate["subject"])]
        if not candidates or any(r["decision"] != "approved" for r in candidates):
            block("approval_missing_or_stale", f"The exact decision for {gate_id} is missing, disputed or stale.", gate["owner"])
        owner_stage = next((stage for stage, n in nodes.items() if n["output"]["id"] == gate["subject"]["id"]), None)
        if owner_stage:
            if not _same(nodes[owner_stage]["output"], gate["subject"]):
                block("gate_subject_stale", f"{gate_id} still refers to a superseded candidate.", gate["owner"], owner_stage)
            validation(owner_stage)
            for change in changes.values():
                if owner_stage in _affected(nodes, change) and not any(change["id"] in r.get("revalidates_changes", []) for r in candidates):
                    block("affected_approval_stale", f"Approval must be reconsidered after {change['id']}.", gate["owner"], owner_stage)

    if not _same(subject, node["output"]):
        block("target_version_stale", "The proposed action targets a different output version or hash.")
    if kind not in PASSIVE_KINDS:
        control, scope = record["control"], record["execution_scope"]
        if control["state"] != "active":
            block("global_stop", f"The current instruction is {control['state']}; preserve the last valid result.", "operator")
        if sid not in scope["stage_ids"] or kind not in scope["action_kinds"]:
            block("outside_execution_scope", "The exact target/action is outside the current execution instruction.", "operator")
        if scope["remaining_actions"] == 0:
            block("budget_exhausted", "The declared action budget is exhausted.", "task orchestrator")
        for condition in node["conditions"]:
            if kind in condition["action_kinds"] and condition["result"] != "pass":
                block("condition_not_passed", f"{condition['id']} is {condition['result']}.", condition["owner"])
        if kind != "inspect_external_outcome":
            if len(inputs) != len(node["inputs"]) or any(not any(_same(ref, actual) for actual in inputs) for ref in node["inputs"]):
                block("input_versions_mismatch", "The action must use the exact declared input versions and no excluded additions.")
        # Presentation recovery and inspection of a possibly completed external
        # write do not pretend to execute a later substantive stage.
        if kind not in {"repair_presentation", "inspect_external_outcome"}:
            if record["execution_shape"] != "governed_one_prompt" and sid != "Prompt_00":
                gate_check("APPROVE_PROMPT_00")
            for gate_id in node["required_gates"]:
                requesting_this_gate = kind == "request_approval" and gate_id == action.get("gate_id")
                correcting_this_candidate = kind in {"local_repair", "reopen_owner", "validate"} and _same(gates[gate_id]["subject"], subject)
                if not requesting_this_gate and not correcting_this_candidate:
                    gate_check(gate_id)
            for dep in node["depends_on"]:
                parent = nodes[dep]
                current = next((item for item in node["inputs"] if item["id"] == parent["output"]["id"]), None)
                if current is None or not _same(current, parent["output"]):
                    block("parent_version_stale_or_missing", f"Current parent {dep} is absent or supersedes the declared input.", parent["producer"], dep)
                validation(dep, require_acceptance=True)
    if kind in {"run_stage", "local_repair", "reopen_owner", "repair_presentation"} and actor != node["producer"]:
        block("wrong_producer", "The proposed actor is not this stage's declared producer.")
    if kind == "validate":
        validator = node["validator"]
        if actor != validator["owner"]:
            block("wrong_validator", "Return the work to the designated validator.", validator["owner"])
        if validator["independent"] and (actor == node["producer"] or action.get("reviewer_role") != "fresh_independent_reviewer" or action.get("independence_verified") is not True or action.get("producer_answer_key_excluded") is not True):
            block("independence_not_satisfied", "A distinct independent reviewer and uncontaminated review packet are required.", validator["owner"])
    if kind == "request_approval":
        gate_id = action.get("gate_id")
        if gate_id not in gates or not _same(gates[gate_id]["subject"], subject):
            block("approval_subject_mismatch", "Request only the existing gate for this exact candidate.")
        else:
            validation(sid)
    if kind == "run_stage":
        for defect in defects.values():
            if defect["classification"] not in {"local_output", "deficient_parent"}:
                continue
            if sid not in {defect["stage_id"], defect["owner_stage_id"]}:
                continue
            # A fresh-looking run cannot evade the same defect's history,
            # version rules or correction limit. Unrelated branches still use
            # only their own accepted parent/condition checks above.
            local_failed = any(a["kind"] == "local_repair" and a["outcome"] != "passed" for a in defect["attempts"])
            owner_attempts = sum(a["kind"] == "reopen_owner" for a in defect["attempts"])
            if owner_attempts >= defect["attempt_limits"]["reopen_owner"] and (local_failed or defect["classification"] == "deficient_parent"):
                block("repair_budget_exhausted", "The unresolved material defect requires reassessment; run_stage cannot reset its repair history.", "task orchestrator")
            else:
                route = "reopen_semantic_owner" if local_failed or defect["classification"] == "deficient_parent" else "local_repair_required"
                block(route, "Use the recorded correction route and a new version before resuming this material result.", nodes[defect["owner_stage_id"]]["producer"])
    if kind in REPAIR_KINDS or kind == "inspect_external_outcome":
        defect = defects.get(action.get("defect_id"))
        if defect is None:
            block("defect_record_missing", "Return the observed defect, location, attempted methods and next check.")
        else:
            classification = defect["classification"]
            if kind == "inspect_external_outcome":
                if classification != "external_outcome_unknown" or sid != defect["stage_id"]:
                    block("wrong_inspection_route", "Inspect the actual destination of the uncertain external action.")
            elif kind == "repair_presentation":
                if classification != "missing_presentation" or sid != defect["stage_id"]:
                    block("wrong_presentation_route", "Presentation repair applies only to the recorded companion defect.")
            else:
                required_owner_stage = defect["owner_stage_id"]
                local_failed = any(a["kind"] == "local_repair" and a["outcome"] != "passed" for a in defect["attempts"])
                if classification == "external_outcome_unknown":
                    block("external_outcome_unknown", "Check the destination before retrying a possibly completed action.")
                elif kind == "local_repair" and (classification != "local_output" or local_failed or sid != defect["stage_id"]):
                    block("reopen_semantic_owner", "The input is deficient or local repair failed; return to its existing semantic owner.", nodes[required_owner_stage]["producer"], required_owner_stage)
                elif kind == "reopen_owner" and (sid != required_owner_stage or classification == "missing_presentation"):
                    block("wrong_semantic_owner", "Reopen the existing owner named by the defect.", nodes[required_owner_stage]["producer"], required_owner_stage)
                new_output = _ref(action.get("new_output"), "action.new_output")
                supersedes = _ref(action.get("supersedes"), "action.supersedes")
                if new_output["id"] != subject["id"] or new_output["version"] == subject["version"] or not _same(supersedes, subject):
                    block("repair_needs_new_version", "Preserve the accepted version and bind a new version to its exact predecessor.")
                if action.get("prior_approval_inherited") is not False:
                    block("approval_inheritance_forbidden", "Explicitly record that the repair inherits no prior approval.")
            if kind in REPAIR_KINDS:
                method = _text(action.get("method"), "action.method")
                if any(a["method"] == method and a["outcome"] != "passed" for a in defect["attempts"]):
                    block("identical_retry", "Change the diagnosis or method; renaming an output or chat cannot reset attempts.")
                limit = defect["attempt_limits"]["local_repair" if kind == "repair_presentation" else kind]
                if sum(a["kind"] == kind for a in defect["attempts"]) >= limit:
                    block("repair_budget_exhausted", "This defect's declared repair limit requires reassessment.", "task orchestrator")
    # An unresolved external result cannot be hidden by choosing run_stage.
    if kind != "wait":
        for defect in defects.values():
            if defect["stage_id"] == sid and defect["classification"] == "external_outcome_unknown" and kind != "inspect_external_outcome":
                block("external_outcome_unknown", "Inspect the destination before any repetition of the uncertain action.")
    return {"allowed": not blockers, "code": blockers[0]["code"] if blockers else "consistent",
            "blockers": blockers, "evidence_scope": "declared_records_only",
            "approval": "not_established", "executed": False}
