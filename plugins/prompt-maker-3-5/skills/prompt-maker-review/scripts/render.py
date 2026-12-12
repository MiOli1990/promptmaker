"""Render the portable operating console, or check a directly composed reading view.

Public interfaces::

    render(payload: dict, output_path: Path | None = None) -> str
    python -B render.py INPUT.json OUTPUT.html
    check_reading_html(html_path, source_path, *, bundle_root, source_version, reading_revision) -> dict

Console input uses ``prompt-maker-page-1`` with ``mode: console``. The old
``mode: review`` stage-summary/feedback route is retired. Compose complete,
same-basename reading HTML directly under ../references/reading-views.md.

Console records carry the complete task, page, operator, stage procedures,
versioned inputs, outputs, receipts, route/preflight, effective instructions,
source policies, repair routes and handoffs. The complete example remains at
../examples/console.json. Each stage may have ``reading_views``: a list of
ordinary label/path/availability link records for a full chain. Missing HTML
does not block console generation or alter workflow permission. Compact and
one-prompt consoles omit this list or use an empty list. Legacy ``review_page``
requires explicit migration; no stage dashboard is generated or substituted.

Rendering validates structure and escaping. Structured proposed actions use
workflow_actions.py to check declared prerequisites before display. Legacy
prose action notes remain unverified reference material. Neither route proves
source truth, actual settings, approval, instruction coverage or semantic quality.
The optional read-only
reading checker validates safety, source binding, paths and table structure;
it never establishes content fidelity, usability, independent acceptance or
permission to continue. It writes no files and manages no workflow state.
"""

from __future__ import annotations

import argparse
import base64
import html
import hashlib
import importlib.util
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import quote, unquote, urlsplit


ASSETS = Path(__file__).resolve().parents[1] / "assets"
FORMAT_VERSION = "prompt-maker-page-1"
LANGUAGE_TAG = re.compile(r"^[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$")


class PayloadError(ValueError):
    """The input cannot be rendered without losing or misrepresenting data."""


def _workflow_helper():
    path = Path(__file__).with_name("workflow_actions.py")
    spec = importlib.util.spec_from_file_location("prompt_maker_workflow_actions", path)
    if spec is None or spec.loader is None:
        raise PayloadError("the declared-action checker is unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _check_proposed_actions(payload, operator, stages):
    record = operator.get("workflow_record")
    actions_present = any("proposed_action" in stage or "proposed_action" in stage["continuation"] for stage in stages)
    if record is None:
        if actions_present:
            raise PayloadError("structured proposed_action requires operator.workflow_record")
        return
    _mapping(record, "operator.workflow_record")
    if record.get("task_id") != payload["task"]["id"] or record.get("execution_shape") != operator["execution_shape"]:
        raise PayloadError("workflow_record must bind this exact task and execution shape")
    helper = _workflow_helper()
    try:
        nodes, _, _, _, _ = helper._record(record)
        if set(nodes) != {stage["id"] for stage in stages}:
            raise PayloadError("workflow_record nodes must identify the exact supplied stages")
        for stage in stages:
            node = nodes[stage["id"]]
            if node["output"]["id"] != stage["output"]["filename"] or node["output"]["version"] != stage["output"]["version"]:
                raise PayloadError("workflow_record output must bind the supplied stage filename/version")
            if node["validator"]["owner"] != stage["execution"]["validation_owner"]:
                raise PayloadError("workflow_record validator must match the stage's designated validator")
            expected_inputs = [{"id": item["name"], **{key: item[key] for key in ("version", "hash") if key in item}} for item in stage["inputs"]]
            if sorted(node["inputs"], key=lambda item: item["id"]) != sorted(expected_inputs, key=lambda item: item["id"]):
                raise PayloadError("workflow_record inputs must bind the exact supplied stage inputs")
            if "proposed_action" not in stage:
                raise PayloadError("every stage in a declared-action console needs proposed_action; use wait for a closed branch")
            for action in (stage["proposed_action"], stage["continuation"].get("proposed_action")):
                if action is None:
                    continue
                result = helper.check_action(record, action)
                if not result["allowed"]:
                    detail = "; ".join(f"{b['code']}: {b['detail']} Owner: {b['owner']}" for b in result["blockers"])
                    raise PayloadError(f"proposed_action cannot be displayed: {detail}")
                target = next(item for item in stages if item["id"] == action["target_stage_id"])
                if action["kind"] in {"run_stage", "local_repair", "reopen_owner", "validate"} and target["execution"]["route_preflight"]["assessment"] != "ready":
                    raise PayloadError("proposed_action target route preflight is not ready")
    except helper.WorkflowError as error:
        raise PayloadError(f"workflow_record: {error}") from error


def _action_label(operator, stage, *, continuation=False):
    action = stage["continuation"].get("proposed_action") if continuation else stage.get("proposed_action")
    if operator.get("workflow_record") is None or action is None:
        return "The task orchestrator must verify the proposed action against the current original records before anyone acts."
    labels = {
        "run_stage": "Run", "local_repair": "Repair the local output for",
        "reopen_owner": "Reopen the existing semantic owner for", "validate": "Check",
        "request_approval": "Present the exact candidate for the existing approval gate for",
        "wait": "Wait without advancing", "repair_presentation": "Repair the reading companion for",
        "inspect_external_outcome": "Inspect the actual destination of the uncertain action for",
    }
    subject = action["subject"]
    return f"{labels[action['kind']]} {action['target_stage_id']}: {subject['id']} version {subject['version']}. Owner: {action['actor']}. Consistent with the supplied declarations; actual authority and evidence require source verification."


class _HTMLFragmentTargets(HTMLParser):
    """Collect native HTML fragment targets without executing or following content."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.targets = set()
        self.template_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == "template":
            self.template_depth += 1
        if self.template_depth:
            return
        values = dict(attrs)
        if values.get("id"):
            self.targets.add(values["id"])
        if tag == "a" and values.get("name"):
            self.targets.add(values["name"])

    def handle_endtag(self, tag):
        if tag == "template" and self.template_depth:
            self.template_depth -= 1


class _ReadingHTMLCheck(HTMLParser):
    """Small structural/safety inspection; deliberately does not parse source meaning."""

    def __init__(self, page: Path, root: Path):
        super().__init__(convert_charrefs=True)
        self.page, self.root = page, root
        self.stack = []
        self.meta = {}
        self.provenance = []
        self.provenance_depth = None
        self.provenance_seen = False
        self.styles = []
        self.tables = []
        self.seen = set()
        self.language = None
        self.fragment_links = []

    def handle_starttag(self, tag, attrs):
        if len({name for name, _ in attrs}) != len(attrs):
            raise PayloadError("reading HTML prohibits duplicate attributes; browser and checker values must agree")
        values = dict(attrs)
        self.seen.add(tag)
        if tag in {"script", "form", "input", "textarea", "select", "button", "iframe", "object", "embed", "base", "foreignobject", "animate", "animatetransform", "animatemotion", "set", "audio", "video", "track", "applet", "frame", "frameset"}:
            raise PayloadError(f"reading HTML prohibits active or feedback element <{tag}>")
        if any(name.startswith("on") or name in {"srcdoc", "srcset", "background", "ping", "manifest", "contenteditable"} for name in values):
            raise PayloadError("reading HTML prohibits executable attributes and srcset")
        if tag in {"template", "noscript"} or self._hidden(values):
            raise PayloadError("reading HTML must not hide source provenance or substantive content")
        if tag == "html":
            self.language = values.get("lang")
        if tag == "meta":
            if "http-equiv" in values:
                raise PayloadError("reading HTML prohibits automatic http-equiv actions")
            name = values.get("name")
            if name in self.meta:
                raise PayloadError(f"reading HTML repeats metadata {name}")
            if name:
                self.meta[name] = values.get("content")
        if tag == "link" and values.get("rel") != "icon":
            raise PayloadError("reading HTML embeds styles and uses no external dependencies")
        for attr in ("href", "src", "xlink:href", "poster", "action", "data"):
            if values.get(attr):
                self._link(values[attr], passive=(tag == "a" and attr == "href"))
        if "style" in values:
            self.styles.append(values["style"])
        if tag == "table":
            self.tables.append({"headers": 0, "cells": 0})
        if tag in {"th", "td"} and self.tables:
            self.tables[-1]["cells"] += 1
            if tag == "th":
                if values.get("scope") not in {"col", "row", "colgroup", "rowgroup"}:
                    raise PayloadError("reading table headers need explicit scope")
                self.tables[-1]["headers"] += 1
        if "data-source-provenance" in values:
            if self.provenance_seen or tag != "footer":
                raise PayloadError("use one visible footer for source provenance")
            ancestors = self.stack + [(tag, values)]
            if any(parent in {"details", "template", "noscript"} or self._hidden(parent_values) or set((parent_values.get("class") or "").split()) & {"toc", "contents"} for parent, parent_values in ancestors):
                raise PayloadError("source provenance must remain outside disclosures, templates and hidden content")
            self.provenance_depth = len(self.stack) + 1
            self.provenance_seen = True
        if tag not in {"area", "br", "col", "hr", "img", "input", "link", "meta", "source", "wbr"}:
            self.stack.append((tag, values))

    def _link(self, value, *, passive):
        decoded = _decode_local_path(value, "reading link")
        if any(ord(char) < 32 or ord(char) == 127 for char in decoded):
            raise PayloadError("reading link contains control characters")
        decoded_url = urlsplit(decoded)
        parsed = urlsplit(value)
        if decoded_url.scheme in {"http", "https"} and passive:
            if parsed.scheme not in {"http", "https"}:
                raise PayloadError("reading link uses an encoded scheme")
            return
        if decoded_url.scheme == "data" and not passive and re.fullmatch(r"data:image/(?:png|jpeg|gif|webp);base64,[A-Za-z0-9+/=]+", value):
            return
        path = _decode_local_path(parsed.path, "reading link path")
        if decoded_url.scheme or decoded_url.netloc or parsed.scheme or parsed.netloc or "\\" in path or path.startswith("/"):
            raise PayloadError("reading HTML prohibits executable, absolute or remotely loaded links")
        if path and not passive:
            raise PayloadError("reading HTML embeds images and styles; no local resource loading")
        # Check the fully decoded path for traversal, but inspect the file
        # addressed by a single URL decode, including literal percent signs.
        target = (self.page.parent / unquote(parsed.path)).resolve() if path else self.page
        try:
            if path:
                (self.page.parent / path).resolve().relative_to(self.root)
            target.relative_to(self.root)
        except ValueError as error:
            raise PayloadError("reading link resolves outside the explicit bundle root") from error
        if not target.is_file():
            raise PayloadError(f"reading link target is unavailable: {value}")
        fragment = parsed.fragment.partition(":~:")[0]
        if fragment and (target == self.page or target.suffix.casefold() in {".html", ".htm"}):
            # Fragment decoding follows native URL semantics once. Repeated
            # decoding remains confined to the security check and path above.
            self.fragment_links.append((target, unquote(fragment), value))

    def check_fragments(self, document):
        targets = {}
        for target, fragment, value in self.fragment_links:
            if target not in targets:
                try:
                    text = document if target == self.page else target.read_text(encoding="utf-8")
                except (OSError, UnicodeError) as error:
                    raise PayloadError(f"local HTML fragment target is not readable UTF-8: {value}") from error
                collector = _HTMLFragmentTargets()
                collector.feed(text)
                collector.close()
                targets[target] = collector.targets
            if fragment not in targets[target] and fragment.casefold() != "top":
                raise PayloadError(f"reading link HTML fragment target is unavailable: {value}")

    @staticmethod
    def _hidden(attrs):
        style = re.sub(r"/\*.*?\*/", "", attrs.get("style") or "", flags=re.S)
        return "hidden" in attrs or "inert" in attrs or (attrs.get("aria-hidden") or "").strip().casefold() == "true" or bool(re.search(r"display\s*:\s*none|visibility\s*:\s*(?:hidden|collapse)|content-visibility\s*:\s*hidden|opacity\s*:\s*0(?:\.0+)?(?:[!;\s]|$)", style, re.I))

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1][0] != tag:
            raise PayloadError(f"reading HTML has an unbalanced closing tag </{tag}>")
        if tag == "table":
            table = self.tables.pop()
            if table["cells"] and not table["headers"]:
                raise PayloadError("reading table requires semantic scoped headers")
        if self.provenance_depth == len(self.stack):
            self.provenance_depth = None
        self.stack.pop()

    def handle_data(self, data):
        if self.provenance_depth is not None and len(self.stack) >= self.provenance_depth and not any(self._hidden(attrs) or tag in {"details", "style", "template"} for tag, attrs in self.stack[self.provenance_depth - 1:]):
            self.provenance.append(data)
        if self.stack and self.stack[-1][0] == "style":
            self.styles.append(data)

    def handle_startendtag(self, tag, attrs):
        void_html = {"area", "br", "col", "hr", "img", "input", "link", "meta", "source", "wbr"}
        static_svg = {"svg", "g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "use", "stop"}
        if tag not in void_html and not (tag in static_svg and (tag == "svg" or any(parent == "svg" for parent, _ in self.stack))):
            raise PayloadError("reading HTML prohibits self-closing nonvoid HTML tags; use explicit closing tags")
        depth = len(self.stack)
        self.handle_starttag(tag, attrs)
        if len(self.stack) > depth:
            self.handle_endtag(tag)


def check_reading_html(html_path, source_path, *, bundle_root, source_version, reading_revision) -> dict:
    """Read-only safety/path/source-binding checks; source meaning needs human/expert review."""
    page, source, root = Path(html_path), Path(source_path), Path(bundle_root).resolve()
    for path in (page, source):
        try:
            path.resolve().relative_to(root)
        except ValueError as error:
            raise PayloadError("source and reading page must resolve within the explicit bundle root") from error
        if not path.is_file():
            raise PayloadError(f"reading pair file is unavailable: {path}")
    if page.name != source.with_suffix(".html").name:
        raise PayloadError("reading page must use the source's same basename with .html")
    document = page.read_text(encoding="utf-8")
    if not re.match(r"\s*<!doctype\s+html\s*>", document, re.I):
        raise PayloadError("reading view needs a complete HTML document and doctype")
    check = _ReadingHTMLCheck(page.resolve(), root)
    check.feed(document)
    check.close()
    check.check_fragments(document)
    if check.stack or not {"html", "head", "body", "main", "h1", "title", "footer"}.issubset(check.seen):
        raise PayloadError("reading HTML must be complete with title, heading, main content and provenance")
    if not check.language or not LANGUAGE_TAG.fullmatch(check.language) or "viewport" not in check.meta:
        raise PayloadError("reading HTML needs its actual language and viewport metadata")
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    expected = {"pm-source-name": source.name, "pm-source-version": _text(source_version, "source_version"), "pm-source-sha256": digest, "pm-reading-revision": _text(reading_revision, "reading_revision")}
    if any(check.meta.get(name) != value for name, value in expected.items()):
        raise PayloadError("reading metadata does not bind the exact source name/version/hash and reading revision")
    visible_provenance = " ".join(check.provenance)
    if any(value not in visible_provenance for value in expected.values()):
        raise PayloadError("visible source provenance must include filename, version, hash and reading revision")
    css = re.sub(r"/\*.*?\*/", "", "\n".join(check.styles), flags=re.S)
    if re.search(r"@\s*import|url\s*\(|(?:-webkit-)?image-set\s*\(|expression\s*\(|-moz-binding|behavior\s*:", css, re.I) or "\\" in css:
        raise PayloadError("reading CSS must be embedded without remote, escaped or executable resources")
    for selectors, declarations in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        if check._hidden({"style": declarations}) and not all(selector.strip() in {".toc", ".contents"} for selector in selectors.split(",")):
            raise PayloadError("reading CSS must not hide source provenance or substantive content; only the contents navigation may be suppressed")
    return {"mechanical_check": "passed", "source_sha256": digest, "semantic_fidelity": "not_assessed", "visual_readability": "not_assessed", "approval": "not_assessed"}


def _text(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise PayloadError(f"{path} must be a non-empty string")
    return value


def _choice(value: Any, path: str, allowed: set[str]) -> str:
    selected = _text(value, path)
    if selected not in allowed:
        raise PayloadError(f"{path} must be one of {sorted(allowed)}")
    return selected


def _mapping(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise PayloadError(f"{path} must be an object")
    return value


def _list(value: Any, path: str) -> list[Any]:
    if not isinstance(value, list):
        raise PayloadError(f"{path} must be a list")
    return value


def _e(value: Any) -> str:
    return html.escape(str(value), quote=True)


def _decode_local_path(value: str, path: str) -> str:
    decoded = value
    for _ in range(8):
        next_value = unquote(decoded)
        if next_value == decoded:
            return decoded
        decoded = next_value
    raise PayloadError(f"{path} uses excessive nested URL encoding")


def _require_common(payload: dict[str, Any]) -> None:
    if payload.get("format_version") != FORMAT_VERSION:
        raise PayloadError(f"format_version must be {FORMAT_VERSION!r}")
    if payload.get("mode") == "review":
        raise PayloadError("mode review is retired; compose complete same-basename reading HTML directly under references/reading-views.md")
    if payload.get("mode") != "console":
        raise PayloadError("mode must be 'console'")
    for owner in ("task", "page"):
        _mapping(payload.get(owner), owner)
    for path, value in (
        ("task.id", payload["task"].get("id")),
        ("task.title", payload["task"].get("title")),
        ("task.requested_artifact", payload["task"].get("requested_artifact")),
        ("page.id", payload["page"].get("id")),
        ("page.version", payload["page"].get("version")),
        ("page.language", payload["page"].get("language")),
        ("page.visibility", payload["page"].get("visibility")),
        ("page.audience", payload["page"].get("audience")),
    ):
        _text(value, path)
    language = payload["page"]["language"]
    if not LANGUAGE_TAG.fullmatch(language):
        raise PayloadError("page.language must be a safe BCP 47-style language tag")
    if language.casefold() != "en" and not language.casefold().startswith("en-"):
        raise PayloadError(
            "this fixed-copy helper supports en and en-* only; use direct localized self-contained HTML generation "
            "under the Prompt Maker review skill fallback for this page.language"
        )


def _structured_json(value: Any, path: str) -> str:
    """Return stable JSON after rejecting values that JSON would silently coerce."""
    def validate(item: Any, item_path: str) -> None:
        if item is None or isinstance(item, (str, bool, int)):
            return
        if isinstance(item, float):
            if item != item or item in {float("inf"), float("-inf")}:
                raise PayloadError(f"{item_path} must not contain non-finite numbers")
            return
        if isinstance(item, list):
            for index, child in enumerate(item):
                validate(child, f"{item_path}[{index}]")
            return
        if isinstance(item, dict):
            for key, child in item.items():
                if not isinstance(key, str):
                    raise PayloadError(f"{item_path} must use string keys")
                validate(child, f"{item_path}.{key}")
            return
        raise PayloadError(f"{item_path} contains a non-JSON value")

    validate(value, path)
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)


def _validate_stage(stage: dict[str, Any], path: str) -> None:
    for key in ("id", "title", "purpose"):
        _text(stage.get(key), f"{path}.{key}")
    status = _mapping(stage.get("status"), f"{path}.status")
    continuation = _mapping(stage.get("continuation"), f"{path}.continuation")
    _text(status.get("code"), "stage.status.code")
    _text(status.get("summary"), "stage.status.summary")
    code = status["code"]
    allowed_codes = {"in_progress", "completed", "ready_for_review", "waiting_for_approval", "changes_needed", "source_unavailable", "repaired", "blocked"}
    if code not in allowed_codes:
        raise PayloadError(f"{path}.status.code must be one of {sorted(allowed_codes)}")
    state = _text(continuation.get("state"), "stage.continuation.state")
    if state not in {"may_continue", "must_wait"}:
        raise PayloadError(f"{path}.continuation.state must be 'may_continue' or 'must_wait'")
    _text(continuation.get("reason"), "stage.continuation.reason")
    _text(continuation.get("next_action"), "stage.continuation.next_action")
    _text(continuation.get("owner"), "stage.continuation.owner")
    _text(continuation.get("basis"), "stage.continuation.basis")


def _validate_reference(value: Any, path: str) -> dict[str, Any]:
    item = _mapping(value, path)
    _text(item.get("id"), f"{path}.id")
    _text(item.get("version"), f"{path}.version")
    if "receipt_locator" in item:
        _text(item["receipt_locator"], f"{path}.receipt_locator")
    return item


def _validate_console_stage(value: Any, path: str) -> dict[str, Any]:
    stage = _mapping(value, path)
    _validate_stage(stage, path)
    for key in ("action", "prompt", "blocking_condition"):
        _text(stage.get(key), f"{path}.{key}")
    context = _mapping(stage.get("context"), f"{path}.context")
    for key in ("kind", "reason"):
        _text(context.get(key), f"{path}.context.{key}")
    if context["kind"] not in {"same_chat", "fresh_chat", "governed_subagent", "local_execution"}:
        raise PayloadError(f"{path}.context.kind is not a supported context route")
    for key in ("inputs", "exclusions"):
        values = _list(stage.get(key), f"{path}.{key}")
        for index, item in enumerate(values):
            record = _mapping(item, f"{path}.{key}[{index}]")
            _text(record.get("name"), f"{path}.{key}[{index}].name")
    output = _mapping(stage.get("output"), f"{path}.output")
    for key in ("filename", "type", "version", "supersedes", "material_delta", "download_status"):
        _text(output.get(key), f"{path}.output.{key}")
    receipt = _mapping(output.get("validation_receipt"), f"{path}.output.validation_receipt")
    for key in ("id", "version", "locator", "status"):
        _text(receipt.get(key), f"{path}.output.validation_receipt.{key}")
    if "hash" in receipt:
        measured_hash = _text(receipt["hash"], f"{path}.output.validation_receipt.hash")
        if not re.fullmatch(r"sha256:[0-9a-fA-F]{64}", measured_hash):
            raise PayloadError(f"{path}.output.validation_receipt.hash must be a measured SHA-256 value")
    receipt_status_tokens = set(re.findall(r"[a-z0-9]+", receipt["status"].casefold()))
    receipt_is_accepted = "accepted" in receipt_status_tokens and not receipt_status_tokens.intersection(
        {"no", "not", "pending", "rejected", "unaccepted", "unverified"}
    )
    if receipt_is_accepted and "hash" not in receipt:
        raise PayloadError(f"{path}.output.validation_receipt accepted status requires a measured SHA-256 hash")
    if "review_page" in stage:
        raise PayloadError(f"{path}.review_page is retired; use full-chain reading_views links to actual same-basename companions, or omit for a shorter workflow")
    _list(stage.get("reading_views", []), f"{path}.reading_views")
    checks = _mapping(stage.get("checks"), f"{path}.checks")
    for key in ("pass", "fail", "unperformed"):
        for index, item in enumerate(_list(checks.get(key), f"{path}.checks.{key}")):
            _text(item, f"{path}.checks.{key}[{index}]")
    repair = _mapping(stage.get("repair"), f"{path}.repair")
    for key in ("action", "route", "unaffected_reuse_basis"):
        _text(repair.get(key), f"{path}.repair.{key}")
    _list(repair.get("affected_descendants"), f"{path}.repair.affected_descendants")
    execution = _mapping(stage.get("execution"), f"{path}.execution")
    for key in ("recommended_model", "selected_model_or_capability", "effort", "model_floor_reason", "capability_role", "portable_effort_band", "setting_status", "observed_platform_effort_label", "fallback", "escalation_condition", "helper_role", "validation_owner", "semantic_owner", "return_destination"):
        _text(execution.get(key), f"{path}.execution.{key}")
    _choice(execution["portable_effort_band"], f"{path}.execution.portable_effort_band", {"routine", "deliberate", "intensive"})
    _choice(
        execution["capability_role"],
        f"{path}.execution.capability_role",
        {"strongest_primary_context", "bounded_analytical_support", "deterministic_mechanical_support", "fresh_independent_reviewer"},
    )
    _choice(execution["setting_status"], f"{path}.execution.setting_status", {"applied", "operator_selection_required", "automatic_or_unavailable", "unverified"})
    route_binding = _mapping(execution.get("route_binding"), f"{path}.execution.route_binding")
    for key in ("execution_route_id", "execution_route_version", "route_kind", "execution_envelope_ref", "route_assignment", "default_execution_route_ref", "resolved_effective_route_ref", "inheritance_or_assignment_basis"):
        _text(route_binding.get(key), f"{path}.execution.route_binding.{key}")
    _choice(route_binding["route_kind"], f"{path}.execution.route_binding.route_kind", {"default", "explicit_material_difference"})
    _choice(route_binding["route_assignment"], f"{path}.execution.route_binding.route_assignment", {"inherit_default_route", "explicit_route"})
    route_preflight = _mapping(execution.get("route_preflight"), f"{path}.execution.route_preflight")
    for key in ("assessment", "canonical_context_boundary", "context_boundary_normalization", "actual_control_or_operator_action_verified", "current_route_resolution", "accepted_fallback_route_ref", "control_limitation_and_sufficiency_basis", "substitution_from_approved_route", "independence_requirement_preserved", "common_instruction_set_present_once", "complete_applicable_profile_instructions_present", "task_specific_instructions_present", "fallback_is_documented_permitted_sufficient_accepted_and_current", "escalation_condition_and_return_owner_present"):
        _text(route_preflight.get(key), f"{path}.execution.route_preflight.{key}")
    _choice(route_preflight["assessment"], f"{path}.execution.route_preflight.assessment", {"ready", "repair_required", "blocked"})
    _choice(route_preflight["canonical_context_boundary"], f"{path}.execution.route_preflight.canonical_context_boundary", {"same_chat", "fresh_chat", "governed_subagent", "local_execution"})
    _choice(route_preflight["context_boundary_normalization"], f"{path}.execution.route_preflight.context_boundary_normalization", {"already_canonical", "normalized_legacy", "invalid_or_unresolved"})
    _choice(route_preflight["actual_control_or_operator_action_verified"], f"{path}.execution.route_preflight.actual_control_or_operator_action_verified", {"yes", "no", "unavailable", "uncertain"})
    _choice(route_preflight["current_route_resolution"], f"{path}.execution.route_preflight.current_route_resolution", {"applied_planned_route", "operator_selection_applied", "accepted_sufficient_fallback_route", "unresolved"})
    _choice(route_preflight["substitution_from_approved_route"], f"{path}.execution.route_preflight.substitution_from_approved_route", {"yes", "no"})
    _choice(route_preflight["independence_requirement_preserved"], f"{path}.execution.route_preflight.independence_requirement_preserved", {"yes", "no", "not_applicable", "uncertain"})
    _choice(route_preflight["common_instruction_set_present_once"], f"{path}.execution.route_preflight.common_instruction_set_present_once", {"yes", "no", "not_applicable"})
    _choice(route_preflight["complete_applicable_profile_instructions_present"], f"{path}.execution.route_preflight.complete_applicable_profile_instructions_present", {"yes", "no"})
    _choice(route_preflight["task_specific_instructions_present"], f"{path}.execution.route_preflight.task_specific_instructions_present", {"yes", "no", "not_applicable"})
    _choice(route_preflight["fallback_is_documented_permitted_sufficient_accepted_and_current"], f"{path}.execution.route_preflight.fallback_is_documented_permitted_sufficient_accepted_and_current", {"yes", "no", "not_used", "uncertain"})
    _choice(route_preflight["escalation_condition_and_return_owner_present"], f"{path}.execution.route_preflight.escalation_condition_and_return_owner_present", {"yes", "no"})
    if route_preflight["canonical_context_boundary"] != context["kind"]:
        raise PayloadError(f"{path}.execution.route_preflight.canonical_context_boundary must match stage context")
    hard_constraints = _mapping(route_preflight.get("hard_constraints"), f"{path}.execution.route_preflight.hard_constraints")
    for key in ("capability_floor_satisfied", "source_and_authority_scope_satisfied", "budget_constraints_satisfied"):
        _choice(hard_constraints.get(key), f"{path}.execution.route_preflight.hard_constraints.{key}", {"yes", "no", "uncertain"})
    _choice(hard_constraints.get("required_independence_satisfied"), f"{path}.execution.route_preflight.hard_constraints.required_independence_satisfied", {"yes", "no", "not_applicable", "uncertain"})
    same_route = _mapping(route_preflight.get("same_route_sufficiency_check"), f"{path}.execution.route_preflight.same_route_sufficiency_check")
    if same_route.get("required_when") != "inherit_default_route_or_same_explicit_route_with_no_material_change":
        raise PayloadError(f"{path}.execution.route_preflight.same_route_sufficiency_check.required_when must use the canonical value")
    _choice(same_route.get("capability_effort_context_independence_source_authority_validator_fallback_budget_and_instructions_compatible"), f"{path}.execution.route_preflight.same_route_sufficiency_check.capability_effort_context_independence_source_authority_validator_fallback_budget_and_instructions_compatible", {"yes", "no", "uncertain"})
    _choice(same_route.get("result"), f"{path}.execution.route_preflight.same_route_sufficiency_check.result", {"pass", "repair_required", "blocked", "not_applicable"})
    material_check = _mapping(route_preflight.get("material_substitution_check"), f"{path}.execution.route_preflight.material_substitution_check")
    _choice(material_check.get("required"), f"{path}.execution.route_preflight.material_substitution_check.required", {"yes", "no"})
    _choice(material_check.get("all_execution_envelope_fields_hold"), f"{path}.execution.route_preflight.material_substitution_check.all_execution_envelope_fields_hold", {"yes", "no", "uncertain", "not_applicable"})
    for index, violation in enumerate(_list(material_check.get("envelope_violations"), f"{path}.execution.route_preflight.material_substitution_check.envelope_violations")):
        _text(violation, f"{path}.execution.route_preflight.material_substitution_check.envelope_violations[{index}]")
    _choice(material_check.get("full_context_preflight_result"), f"{path}.execution.route_preflight.material_substitution_check.full_context_preflight_result", {"pass", "repair_required", "blocked", "not_applicable"})
    _structured_json(route_binding, f"{path}.execution.route_binding")
    _structured_json(route_preflight, f"{path}.execution.route_preflight")
    controls = _list(route_preflight.get("control_requirements"), f"{path}.execution.route_preflight.control_requirements")
    for index, item in enumerate(controls):
        record = _mapping(item, f"{path}.execution.route_preflight.control_requirements[{index}]")
        for key in ("control", "value", "materiality", "required_authority_or_reason", "availability_or_application_status", "requirement_satisfied", "sufficiency_basis", "operator_action"):
            _text(record.get(key), f"{path}.execution.route_preflight.control_requirements[{index}].{key}")
        if record["materiality"] not in {"required", "advisory"}:
            raise PayloadError(f"{path}.execution.route_preflight.control_requirements[{index}].materiality must be required or advisory")
        _choice(record["control"], f"{path}.execution.route_preflight.control_requirements[{index}].control", {"model", "effort", "tools", "context"})
        _choice(record["availability_or_application_status"], f"{path}.execution.route_preflight.control_requirements[{index}].availability_or_application_status", {"applied", "available", "operator_selection_required", "automatic_or_unavailable", "unavailable", "unverified", "not_applicable"})
        _choice(record["requirement_satisfied"], f"{path}.execution.route_preflight.control_requirements[{index}].requirement_satisfied", {"yes", "no", "not_applicable", "uncertain"})
        if (
            record["materiality"] == "required"
            and record["requirement_satisfied"] == "yes"
            and record["availability_or_application_status"] in {"operator_selection_required", "automatic_or_unavailable", "unavailable", "unverified"}
            and route_preflight["current_route_resolution"] != "accepted_sufficient_fallback_route"
        ):
            raise PayloadError(f"{path}.execution.route_preflight.control_requirements[{index}] required control cannot be satisfied by a pending, unavailable, or unverified setting without an accepted sufficient fallback")
    if route_preflight["assessment"] == "ready":
        if route_preflight["current_route_resolution"] == "unresolved" or route_preflight["context_boundary_normalization"] == "invalid_or_unresolved":
            raise PayloadError(f"{path}.execution.route_preflight ready assessment contradicts an unresolved route or context")
        if any(
            hard_constraints[key] in {"no", "uncertain"}
            for key in (
                "capability_floor_satisfied",
                "source_and_authority_scope_satisfied",
                "budget_constraints_satisfied",
                "required_independence_satisfied",
            )
        ):
            raise PayloadError(f"{path}.execution.route_preflight ready assessment contradicts unsatisfied hard_constraints")
        if any(item["materiality"] == "required" and item["requirement_satisfied"] != "yes" for item in controls):
            raise PayloadError(f"{path}.execution.route_preflight ready assessment contradicts an unsatisfied required control")
        if route_preflight["independence_requirement_preserved"] not in {"yes", "not_applicable"}:
            raise PayloadError(f"{path}.execution.route_preflight ready assessment contradicts independence_requirement_preserved")
        if route_preflight["escalation_condition_and_return_owner_present"] != "yes":
            raise PayloadError(f"{path}.execution.route_preflight ready assessment contradicts escalation_condition_and_return_owner_present")
    if any(
        hard_constraints[key] == "no"
        for key in (
            "capability_floor_satisfied",
            "source_and_authority_scope_satisfied",
            "budget_constraints_satisfied",
            "required_independence_satisfied",
        )
    ) and route_preflight["assessment"] != "blocked":
        raise PayloadError(f"{path}.execution.route_preflight unsatisfied hard constraint requires blocked assessment")
    if any(item["materiality"] == "required" and item["requirement_satisfied"] == "no" for item in controls) and route_preflight["assessment"] != "blocked":
        raise PayloadError(f"{path}.execution.route_preflight unsatisfied required control requires blocked assessment")
    if execution["setting_status"] == "applied" and route_preflight["actual_control_or_operator_action_verified"] != "yes":
        raise PayloadError(f"{path}.execution.setting_status applied requires verified actual control")
    if route_binding["route_assignment"] == "inherit_default_route":
        if route_binding["route_kind"] != "default" or route_binding["resolved_effective_route_ref"] != route_binding["default_execution_route_ref"]:
            raise PayloadError(f"{path}.execution.route_binding inherited route must resolve to the default route")
        if route_preflight["assessment"] == "ready" and (same_route["result"] != "pass" or same_route["capability_effort_context_independence_source_authority_validator_fallback_budget_and_instructions_compatible"] != "yes"):
            raise PayloadError(f"{path}.execution.route_preflight inherited route requires a passing same_route_sufficiency_check")
    substitution = route_preflight["substitution_from_approved_route"]
    if route_binding["route_kind"] == "explicit_material_difference" and route_binding["route_assignment"] != "explicit_route":
        raise PayloadError(f"{path}.execution.route_binding explicit material route requires explicit assignment")
    if route_binding["route_assignment"] == "explicit_route" and substitution == "no":
        if route_preflight["assessment"] == "ready" and (same_route["result"] != "pass" or same_route["capability_effort_context_independence_source_authority_validator_fallback_budget_and_instructions_compatible"] != "yes"):
            raise PayloadError(f"{path}.execution.route_preflight unchanged explicit route requires a passing same_route_sufficiency_check")
    if substitution == "yes":
        if route_binding["route_kind"] != "explicit_material_difference" or route_binding["route_assignment"] != "explicit_route":
            raise PayloadError(f"{path}.execution.route_preflight material substitution requires an explicit material-difference route")
        if material_check["required"] != "yes":
            raise PayloadError(f"{path}.execution.route_preflight material substitution requires the canonical material check")
        if same_route["result"] != "not_applicable":
            raise PayloadError(f"{path}.execution.route_preflight material substitution requires same-route result not_applicable")
        if route_preflight["assessment"] == "ready" and (material_check["all_execution_envelope_fields_hold"] != "yes" or material_check["full_context_preflight_result"] != "pass" or material_check["envelope_violations"]):
            raise PayloadError(f"{path}.execution.route_preflight ready material substitution requires a passing material check")
    else:
        if material_check["required"] != "no" or material_check["all_execution_envelope_fields_hold"] != "not_applicable" or material_check["full_context_preflight_result"] != "not_applicable" or material_check["envelope_violations"]:
            raise PayloadError(f"{path}.execution.route_preflight no material substitution requires a not_applicable material check")
    if route_preflight["current_route_resolution"] == "accepted_sufficient_fallback_route":
        if route_preflight["accepted_fallback_route_ref"] == "not_applicable" or route_preflight["fallback_is_documented_permitted_sufficient_accepted_and_current"] != "yes":
            raise PayloadError(f"{path}.execution.route_preflight accepted fallback resolution requires its exact route and accepted-current basis")
    elif route_preflight["accepted_fallback_route_ref"] != "not_applicable":
        raise PayloadError(f"{path}.execution.route_preflight accepted_fallback_route_ref must be not_applicable when no fallback is used")
    if route_preflight["complete_applicable_profile_instructions_present"] != "yes":
        raise PayloadError(f"{path}.execution.route_preflight cannot describe this packet while applicable profile instructions are missing")
    if context["kind"] in {"fresh_chat", "governed_subagent"}:
        if route_preflight["common_instruction_set_present_once"] != "yes" or route_preflight["task_specific_instructions_present"] != "yes":
            raise PayloadError(f"{path}.execution.route_preflight fresh or delegated packet requires complete instruction carriage once")
    elif route_preflight["common_instruction_set_present_once"] == "no" or route_preflight["task_specific_instructions_present"] == "no":
        raise PayloadError(f"{path}.execution.route_preflight instruction carriage cannot be explicitly missing")
    instructions = _mapping(execution.get("instructions"), f"{path}.execution.instructions")
    for key in ("common", "selected_model_profile", "task_specific"):
        _text(instructions.get(key), f"{path}.execution.instructions.{key}")
    source_policies = _list(stage.get("source_policies"), f"{path}.source_policies")
    for index, item in enumerate(source_policies):
        record = _mapping(item, f"{path}.source_policies[{index}]")
        for key in ("source", "role", "allowed_use", "exclusions", "visibility"):
            _text(record.get(key), f"{path}.source_policies[{index}].{key}")
    handoff = _mapping(stage.get("handoff"), f"{path}.handoff")
    for key in ("accepted_parents", "references"):
        values = _list(handoff.get(key), f"{path}.handoff.{key}")
        for index, item in enumerate(values):
            reference = _validate_reference(item, f"{path}.handoff.{key}[{index}]")
            if key == "references":
                _text(reference.get("receipt_locator"), f"{path}.handoff.{key}[{index}].receipt_locator")
        if key == "references":
            identities = [(item["id"], item["version"]) for item in values]
            if len(identities) != len(set(identities)):
                raise PayloadError(f"{path}.handoff.references must not repeat an identity and version")
    for index, item in enumerate(_list(handoff.get("prohibited_context"), f"{path}.handoff.prohibited_context")):
        _text(item, f"{path}.handoff.prohibited_context[{index}]")
    _validate_details(stage.get("additional_details"), f"{path}.additional_details")
    return stage


def _validate_details(value: Any, path: str) -> list[dict[str, Any]]:
    details = _list(value, path)
    for index, item in enumerate(details):
        record = _mapping(item, f"{path}[{index}]")
        _text(record.get("label"), f"{path}[{index}].label")
        _text(record.get("value"), f"{path}[{index}].value")
    return details


def _items(items: list[Any], empty: str) -> str:
    if not items:
        return f'<p class="meta">{_e(empty)}</p>'
    return "<ul>" + "".join(f"<li>{_e(item)}</li>" for item in items) + "</ul>"


def _packet_records(records: list[dict[str, Any]], fields: tuple[str, ...], empty: str) -> str:
    if not records:
        return f"- {empty}"
    lines = []
    for record in records:
        parts = [f"{field.replace('_', ' ')}: {record[field]}" for field in fields if field in record]
        lines.append("- " + "; ".join(parts))
    return "\n".join(lines)


def _complete_stage_prompt(payload: dict[str, Any], operator: dict[str, Any], stage: dict[str, Any]) -> str:
    """Assemble the complete self-contained execution packet from accepted records."""
    execution = stage["execution"]
    instructions = execution["instructions"]
    procedure = stage["prompt"]
    carried = [instructions["common"], instructions["selected_model_profile"], instructions["task_specific"]]
    repeated = [name for name, value in zip(("common", "selected_model_profile", "task_specific"), carried) if value in procedure]
    if repeated:
        raise PayloadError(
            "stage.prompt is the operative procedure and must not repeat effective instruction fields: "
            + ", ".join(repeated)
        )
    output = stage["output"]
    receipt = output["validation_receipt"]
    checks = stage["checks"]
    repair = stage["repair"]
    handoff = stage["handoff"]
    route = execution["route_binding"]
    preflight = execution["route_preflight"]
    receipt_hash = f"Measured hash: {receipt['hash']}" if receipt.get("hash") else "Measured hash: unavailable; no hash is claimed by this packet."
    coverage = "\n".join(
        "\n".join((
            f"- Owner: {item['owner_path_or_id']}",
            f"  Exact version or hash: {item['exact_version_or_hash']}",
            f"  Coverage: {item['coverage']}",
            f"  Accepted carrier reference if reused: {item['accepted_carrier_reference_if_reused']}",
            f"  Complete and current: {item['applicable_instructions_complete_and_current']}",
        ))
        for item in operator["instruction_coverage"]
    ) or "- None"
    controls = _packet_records(
        preflight["control_requirements"],
        (
            "control", "value", "materiality", "required_authority_or_reason",
            "availability_or_application_status", "requirement_satisfied", "sufficiency_basis", "operator_action",
        ),
        "None",
    )
    return "\n\n".join(
        (
            "TASK, PAGE, OPERATOR AND STAGE IDENTITY\n"
            + "\n".join(
                (
                    f"Task ID: {payload['task']['id']}",
                    f"Task title: {payload['task']['title']}",
                    f"Requested artifact: {payload['task']['requested_artifact']}",
                    f"Page: {payload['page']['id']} version {payload['page']['version']}",
                    f"Language: {payload['page']['language']}",
                    f"Operator: {operator['id']} version {operator['version']}",
                    f"Operator type and shape: {operator['artifact_type']} / {operator['execution_shape']}",
                    f"Environment route: {operator['environment_route']}",
                    f"Stage: {stage['id']} — {stage['title']}",
                    f"Purpose: {stage['purpose']}",
                    f"Next physical action: {_action_label(operator, stage)}",
                    f"UNVERIFIED supplied note (not permission) — Next physical action: {stage['action']}",
                    f"Status: {stage['status']['code']} — {stage['status']['summary']}",
                    f"Continuation state: {stage['continuation']['state']}",
                    f"Continuation reason: {stage['continuation']['reason']}",
                    f"Continuation basis: {stage['continuation']['basis']}",
                    f"Next action after this stage: {_action_label(operator, stage, continuation=True)}",
                    f"UNVERIFIED supplied note (not permission) — Next action after this stage: {stage['continuation']['next_action']}",
                )
            ),
            "ORCHESTRATION AND CURRENT DEPENDENCY FRONTIER\n"
            + "\n".join(
                (
                    f"Task orchestrator: {operator['task_orchestrator']}",
                    f"Main chat: {operator['main_chat']}",
                    f"Current gate: {operator['current_gate']}",
                    f"Actual blocker: {operator['actual_blocker']}",
                    "Accepted handoff versions:\n" + _packet_records(operator["accepted_handoff_versions"], ("id", "version", "receipt_locator"), "None"),
                    "Dependency frontier:\n" + _packet_records([{"item": item} for item in operator["dependency_frontier"]], ("item",), "None"),
                )
            ),
            f"OPERATIVE PROCEDURE\n{procedure}",
            f"COMMON INSTRUCTIONS\n{instructions['common']}",
            f"SELECTED MODEL OR CAPABILITY PROFILE\n{instructions['selected_model_profile']}",
            f"TASK-SPECIFIC INSTRUCTIONS\n{instructions['task_specific']}",
            "APPLICABLE INSTRUCTION OWNERS\n" + coverage,
            "FILES TO USE\n" + _packet_records(stage["inputs"], ("name", "version"), "None"),
            "FILES TO LEAVE OUT\n" + _packet_records(stage["exclusions"], ("name", "reason"), "None"),
            "EXECUTION CONTEXT AND ROUTE\n"
            + "\n".join(
                (
                    f"Context: {stage['context']['kind']}",
                    f"Context reason: {stage['context']['reason']}",
                    f"Execution route ID: {route['execution_route_id']}",
                    f"Execution route version: {route['execution_route_version']}",
                    f"Execution envelope reference: {route['execution_envelope_ref']}",
                    f"Route assignment: {route['route_assignment']}",
                    f"Inheritance or assignment basis: {route['inheritance_or_assignment_basis']}",
                    f"Recommended model or capability: {execution['recommended_model']}",
                    f"Selected model or capability: {execution['selected_model_or_capability']}",
                    f"Effort: {execution['effort']}",
                    f"Portable effort band: {execution['portable_effort_band']}",
                    f"Reason for model floor: {execution['model_floor_reason']}",
                    f"Capability role: {execution['capability_role']}",
                    f"Setting status: {execution['setting_status']}",
                    f"Observed platform effort label: {execution['observed_platform_effort_label']}",
                    f"Fallback: {execution['fallback']}",
                    f"Escalation condition: {execution['escalation_condition']}",
                    f"Helper role: {execution['helper_role']}",
                    f"Validation owner: {execution['validation_owner']}",
                    f"Semantic owner: {execution['semantic_owner']}",
                    f"Return destination: {execution['return_destination']}",
                )
            ),
            "CANONICAL ROUTE BINDING RECORD\n" + _structured_json(route, "execution.route_binding"),
            "CANONICAL ROUTE PREFLIGHT RECORD\n" + _structured_json(preflight, "execution.route_preflight"),
            "CONTROL REQUIREMENTS\n" + controls,
            "SOURCE POLICIES\n"
            + _packet_records(stage["source_policies"], ("source", "role", "allowed_use", "exclusions", "visibility"), "None"),
            "OUTPUT CONTRACT\n"
            + "\n".join(
                (
                    f"Filename: {output['filename']}", f"Type: {output['type']}", f"Version: {output['version']}",
                    f"Supersedes: {output['supersedes']}", f"Material delta: {output['material_delta']}",
                    f"Download status: {output['download_status']}",
                )
            ),
            "VALIDATION RECEIPT TO RETURN\n"
            + "\n".join((f"ID: {receipt['id']}", f"Version: {receipt['version']}", f"Locator: {receipt['locator']}", f"Current status: {receipt['status']}", receipt_hash)),
            "CHECKS\n"
            + "\n".join(
                (
                    "Pass:\n" + _packet_records([{"check": item} for item in checks["pass"]], ("check",), "None"),
                    "Fail:\n" + _packet_records([{"check": item} for item in checks["fail"]], ("check",), "None"),
                    "Not performed:\n" + _packet_records([{"check": item} for item in checks["unperformed"]], ("check",), "None"),
                )
            ),
            "FAILURE OR REPAIR ROUTE\n"
            + "\n".join(
                (
                    f"Action: {repair['action']}", f"Route: {repair['route']}",
                    "Affected descendants:\n" + _packet_records([{"artifact": item} for item in repair["affected_descendants"]], ("artifact",), "None"),
                    f"Unaffected reuse basis: {repair['unaffected_reuse_basis']}",
                )
            ),
            "HANDOFF AND RETURN\n"
            + "\n".join(
                (
                    "Accepted parents:\n" + _packet_records(handoff["accepted_parents"], ("id", "version", "receipt_locator"), "None"),
                    "References:\n" + _packet_records(handoff["references"], ("id", "version", "receipt_locator"), "None"),
                    "Prohibited context:\n" + _packet_records([{"item": item} for item in handoff["prohibited_context"]], ("item",), "None"),
                    f"Return destination: {execution['return_destination']}",
                    "The stage context must not accept its own material change or advance the wider workflow.",
                )
            ),
            f"BLOCKING CONDITION\n{stage['blocking_condition']}",
            "DECLARED ACTION RECORD (consistency only; verify original authority and receipts)\n"
            + _structured_json({"workflow_record": operator.get("workflow_record"), "proposed_action": stage.get("proposed_action"), "continuation_proposed_action": stage["continuation"].get("proposed_action")}, "declared_action_record"),
            "ADDITIONAL ACCEPTED STAGE DETAIL\n" + _packet_records(stage["additional_details"], ("label", "value"), "None"),
        )
    )


def _render_links(links: list[Any], output_path: Path | None, *, missing_is_unavailable: bool = False) -> str:
    if not links:
        return '<p class="meta">No accompanying artifact links were supplied.</p>'
    rendered = []
    for index, value in enumerate(links):
        item = _mapping(value, f"result.links[{index}]")
        label = _text(item.get("label"), f"result.links[{index}].label")
        path = _text(item.get("path"), f"result.links[{index}].path")
        availability = _text(item.get("availability"), f"result.links[{index}].availability")
        if any(ord(character) < 32 or ord(character) == 127 for character in path):
            raise PayloadError(f"result.links[{index}] contains control characters")
        parsed = urlsplit(path)
        scheme = parsed.scheme.casefold()
        decoded_value = _decode_local_path(path, f"result.links[{index}]")
        if any(ord(character) < 32 or ord(character) == 127 for character in decoded_value):
            raise PayloadError(f"result.links[{index}] contains encoded control characters")
        decoded_scheme = urlsplit(decoded_value).scheme.casefold()
        if scheme in {"javascript", "vbscript", "data", "file"} or decoded_scheme in {"javascript", "vbscript", "data", "file"}:
            description = "an encoded dangerous URL scheme" if decoded_scheme and not scheme else "a dangerous URL scheme"
            raise PayloadError(f"result.links[{index}] uses {description}")
        if availability == "unavailable":
            note = _text(item.get("note"), f"result.links[{index}].note")
            rendered.append(f"<li><strong>{_e(label)}</strong>: {_e(path)} — unavailable: {_e(note)}</li>")
            continue
        if availability != "available":
            raise PayloadError(f"result.links[{index}].availability must be 'available' or 'unavailable'")
        if not scheme and decoded_scheme:
            raise PayloadError(f"result.links[{index}] uses an encoded URL scheme; supply a plain http/https URL or mark it unavailable")
        if scheme and scheme not in {"http", "https"}:
            raise PayloadError(f"result.links[{index}] uses an unsupported URL scheme; mark the path unavailable")
        if not scheme and not path.startswith("#"):
            if output_path is None:
                raise PayloadError(f"result.links[{index}] needs output_path so the local artifact can be checked")
            decoded_path = urlsplit(decoded_value).path
            if "\\" in decoded_path or re.match(r"^(?:/|[A-Za-z]:|//)", decoded_path) or ".." in Path(decoded_path).parts:
                raise PayloadError(f"result.links[{index}] must use a portable relative path or be marked unavailable")
            bundle_root = output_path.parent.resolve()
            target = (bundle_root / decoded_path).resolve()
            try:
                target.relative_to(bundle_root)
            except ValueError as error:
                raise PayloadError(f"result.links[{index}] resolves outside the portable bundle") from error
            if not target.is_file():
                if missing_is_unavailable:
                    rendered.append(f"<li><strong>{_e(label)}</strong>: {_e(path)} — unavailable: exact reading file is missing; presentation repair remains pending and does not change stage permission.</li>")
                    continue
                raise PayloadError(f"result.links[{index}] does not resolve beside the generated page: {path}")
        href = path if scheme in {"http", "https"} else quote(path, safe="/#?=&%")
        rendered.append(f'<li><a href="{_e(href)}">{_e(label)}</a></li>')
    return "<ul>" + "".join(rendered) + "</ul>"


def _record_list(items: list[dict[str, Any]], *, extra: str | None = None) -> str:
    if not items:
        return '<p class="meta">None.</p>'
    rows = []
    for item in items:
        suffix = f" — {item.get(extra)}" if extra and item.get(extra) else ""
        version = f" (version {item['version']})" if item.get("version") else ""
        rows.append(f"<li><strong>{_e(item['name'])}</strong>{_e(version + suffix)}</li>")
    return "<ul>" + "".join(rows) + "</ul>"


def _reference_list(items: list[dict[str, Any]]) -> str:
    return _items(
        [
            f"{item['id']} version {item['version']}"
            + (f"; receipt locator: {item['receipt_locator']}" if item.get("receipt_locator") else "")
            for item in items
        ],
        "None supplied.",
    )


def _detail_list(items: list[dict[str, Any]]) -> str:
    if not items:
        return '<p class="meta">None.</p>'
    return "<dl>" + "".join(f'<dt>{_e(item["label"])}</dt><dd>{_e(item["value"])}</dd>' for item in items) + "</dl>"


def _render_console_stage(payload: dict[str, Any], operator: dict[str, Any], stage: dict[str, Any], current: bool, output_path: Path | None) -> str:
    checks = stage["checks"]
    execution = stage["execution"]
    handoff = stage["handoff"]
    repair = stage["repair"]
    preflight = execution["route_preflight"]
    route = execution["route_binding"]
    controls = "".join(
        "<tr>"
        f'<td data-label="Control">{_e(item["control"])}</td>'
        f'<td data-label="Value">{_e(item["value"])}</td>'
        f'<td data-label="Materiality">{_e(item["materiality"])}</td>'
        f'<td data-label="Authority or reason">{_e(item["required_authority_or_reason"])}</td>'
        f'<td data-label="Availability or application">{_e(item["availability_or_application_status"])}</td>'
        f'<td data-label="Requirement satisfied">{_e(item["requirement_satisfied"])}</td>'
        f'<td data-label="Sufficiency basis">{_e(item["sufficiency_basis"])}</td>'
        f'<td data-label="Operator action">{_e(item["operator_action"])}</td>'
        "</tr>"
        for item in preflight["control_requirements"]
    )
    visible_actions = "".join(
        "<li>"
        f'<strong>{_e(item["control"])}:</strong> {_e(item["operator_action"])} '
        + ('<span class="meta">Advisory; no block is inferred from this control alone.</span>' if item["materiality"] == "advisory" else '')
        + "</li>"
        for item in preflight["control_requirements"]
        if item["materiality"] == "required" or item["availability_or_application_status"] == "operator_selection_required" or item["materiality"] == "advisory"
    ) or "<li>None.</li>"
    output = stage["output"]
    receipt = output["validation_receipt"]
    complete_prompt = _complete_stage_prompt(payload, operator, stage)
    repair_card = ""
    if stage["status"]["code"] in {"changes_needed", "source_unavailable", "blocked", "repaired"}:
        repair_card = f'<div><h3>Repair route for this recorded condition</h3><p>{_e(repair["action"])}</p><p class="meta">{_e(repair["route"])}</p></div>'
    return f"""
<section class="stage" id="stage-{_e(stage['id'])}">
  <h2>{_e(stage['title'])}</h2>
  <p class="status">{_e(stage['status']['code'].replace('_', ' ').title())}{' — current stage' if current else ''}</p>
  <p>{_e(stage['status']['summary'])}</p>
  <p>{_e(stage['purpose'])}</p>
  <p><strong>Recorded continuation (unverified status):</strong> {_e(stage['continuation']['state'])} — {_e('May continue' if stage['continuation']['state'] == 'may_continue' else 'Must wait')}. A status label grants no permission.</p>
  <p><strong>What to do:</strong> {_e(_action_label(operator, stage))}</p>
  <p class="meta"><strong>Where and why:</strong> {_e(stage['context']['kind'].replace('_', ' ').title())}. {_e(stage['context']['reason'])}</p>
  <p><strong>Blocking condition:</strong> {_e(stage['blocking_condition'])}</p>
  <h3>Required or operator-facing actions</h3><ul>{visible_actions}</ul>
  <p><strong>Return destination:</strong> {_e(execution['return_destination'])}</p>
  <div class="stage-grid">
    <div><h3>Files to use</h3>{_record_list(stage['inputs'])}</div>
    <div><h3>Files to leave out</h3>{_record_list(stage['exclusions'], extra='reason')}</div>
  </div>
  <details>
    <summary>Supplied action notes — unverified reference material</summary>
    <p>These notes have not been checked for meaning. They cannot establish permission or override the action prerequisites.</p>
    <p>{_e(stage['action'])}</p><p>{_e(stage['continuation']['next_action'])}</p>
  </details>
  <details>
    <summary>Complete task prompt</summary>
    <p class="meta">Copy this entire prompt. It is collapsed only for easier scanning.</p>
    <textarea class="prompt" readonly aria-label="Complete task prompt for {_e(stage['title'])}">{_e(complete_prompt)}</textarea>
  </details>
  <div class="stage-grid">
    <div><h3>What you should receive</h3><p><strong>{_e(output['filename'])}</strong> · {_e(output['type'])} · version {_e(output['version'])}</p><p class="meta">Download status: {_e(output['download_status'])}</p></div>
    <div><h3>What happens next</h3><p>{_e(_action_label(operator, stage, continuation=True))}</p><p class="meta">Recorded owner: {_e(stage['continuation']['owner'])}. {_e(stage['continuation']['reason'])} Basis: {_e(stage['continuation']['basis'])}.</p></div>
    <div><h3>Pass indicators</h3>{_items(checks['pass'], 'No pass indicators supplied.')}</div>
    <div><h3>Fail indicators</h3>{_items(checks['fail'], 'No fail indicators supplied.')}</div>
    <div><h3>Not performed</h3>{_items(checks['unperformed'], 'No unperformed checks supplied.')}</div>
    {repair_card}
  </div>
  {('<div><h3>Reading views</h3>' + _render_links(stage.get('reading_views', []), output_path, missing_is_unavailable=True) + '</div>') if operator['execution_shape'] == 'full_chain' and stage.get('reading_views') else ''}
  <details>
    <summary>Advanced execution controls and versioned handoff</summary>
    <dl>
      <dt>Recommended model or capability</dt><dd>{_e(execution['recommended_model'])}</dd>
      <dt>Selected model or capability and verification</dt><dd>{_e(execution['selected_model_or_capability'])}</dd>
      <dt>Effort</dt><dd>{_e(execution['effort'])} · portable band {_e(execution['portable_effort_band'])}</dd>
      <dt>Reason for floor</dt><dd>{_e(execution['model_floor_reason'])}</dd>
      <dt>Execution route and capability role</dt><dd>{_e(route['execution_route_id'])} version {_e(route['execution_route_version'])} · {_e(route['route_kind'])} · {_e(execution['capability_role'])}</dd>
      <dt>Execution envelope reference</dt><dd>{_e(route['execution_envelope_ref'])}</dd>
      <dt>Assignment and inheritance basis</dt><dd>{_e(route['route_assignment'])} · {_e(route['inheritance_or_assignment_basis'])}</dd>
      <dt>Observed platform effort label</dt><dd>{_e(execution['observed_platform_effort_label'])}</dd>
      <dt>Setting status</dt><dd>{_e(execution['setting_status'])}</dd>
      <dt>Fallback</dt><dd>{_e(execution['fallback'])}</dd>
      <dt>Escalation condition</dt><dd>{_e(execution['escalation_condition'])}</dd>
      <dt>Helper role</dt><dd>{_e(execution['helper_role'])}</dd>
      <dt>Validation owner</dt><dd>{_e(execution['validation_owner'])}</dd>
      <dt>Semantic owner</dt><dd>{_e(execution['semantic_owner'])}</dd>
      <dt>Return destination</dt><dd>{_e(execution['return_destination'])}</dd>
      <dt>Unaffected-work reuse basis</dt><dd>{_e(repair['unaffected_reuse_basis'])}</dd>
      <dt>Blocking approval or QA condition</dt><dd>{_e(stage['blocking_condition'])}</dd>
      <dt>Superseded output</dt><dd>{_e(output['supersedes'])}</dd>
      <dt>Material delta</dt><dd>{_e(output['material_delta'])}</dd>
    </dl>
    <h3>Validation receipt</h3>
    <dl>
      <dt>Identity and version</dt><dd>{_e(receipt['id'])} version {_e(receipt['version'])}</dd>
      <dt>Locator</dt><dd>{_e(receipt['locator'])}</dd>
      <dt>Status</dt><dd>{_e(receipt['status'])}</dd>
      <dt>Measured hash</dt><dd>{_e(receipt.get('hash', 'Unavailable; no measured hash is claimed by this packet.'))}</dd>
    </dl>
    <h3>Complete effective instructions</h3>
    <dl>
      <dt>Common instructions</dt><dd class="literal">{_e(execution['instructions']['common'])}</dd>
      <dt>Selected-model profile instructions</dt><dd class="literal">{_e(execution['instructions']['selected_model_profile'])}</dd>
      <dt>Task-specific instructions</dt><dd class="literal">{_e(execution['instructions']['task_specific'])}</dd>
    </dl>
    <h3>Source roles and policies</h3>
    <table><thead><tr><th>Source</th><th>Role</th><th>Allowed use</th><th>Exclusions</th><th>Visibility</th></tr></thead><tbody>{''.join('<tr>' + f'<td data-label="Source">{_e(item["source"])}</td>' + f'<td data-label="Role">{_e(item["role"])}</td>' + f'<td data-label="Allowed use">{_e(item["allowed_use"])}</td>' + f'<td data-label="Exclusions">{_e(item["exclusions"])}</td>' + f'<td data-label="Visibility">{_e(item["visibility"])}</td>' + '</tr>' for item in stage['source_policies'])}</tbody></table>
    <h3>Control requirements</h3>
    <table><thead><tr><th>Control</th><th>Value</th><th>Materiality</th><th>Authority or reason</th><th>Availability or application</th><th>Requirement satisfied</th><th>Sufficiency basis</th><th>Operator action</th></tr></thead><tbody>{controls}</tbody></table>
    <h3>Exact route binding record</h3><pre class="structured literal">{_e(_structured_json(route, 'execution.route_binding'))}</pre>
    <h3>Exact route preflight record</h3><pre class="structured literal">{_e(_structured_json(preflight, 'execution.route_preflight'))}</pre>
    <h3>Accepted parents</h3>{_reference_list(handoff['accepted_parents'])}
    <h3>Handoff references</h3>{_reference_list(handoff['references'])}
    <h3>Prohibited context</h3>{_items(handoff['prohibited_context'], 'None supplied.')}
    <h3>Affected descendants to revalidate</h3>{_items(repair['affected_descendants'], 'No affected descendant was supplied.')}
    <h3>Additional accepted design detail</h3>{_detail_list(stage['additional_details'])}
  </details>
</section>"""


def _render_console(payload: dict[str, Any], output_path: Path | None) -> str:
    operator = _mapping(payload.get("operator"), "operator")
    for key in ("id", "version", "artifact_type", "execution_shape", "environment_route", "task_orchestrator", "bookmark_format_version", "current_stage_id", "final_requested_artifact", "main_chat", "current_gate", "actual_blocker", "slash_labels_notice"):
        _text(operator.get(key), f"operator.{key}")
    if operator["artifact_type"] not in {"single_prompt_operator", "prompt_chain_operator"}:
        raise PayloadError("operator.artifact_type must be single_prompt_operator or prompt_chain_operator")
    allowed_shapes = {"governed_one_prompt", "compact_workflow", "full_chain"}
    if operator["execution_shape"] not in allowed_shapes:
        raise PayloadError(f"operator.execution_shape must be one of {sorted(allowed_shapes)}")
    if operator["artifact_type"] == "single_prompt_operator" and operator["execution_shape"] != "governed_one_prompt":
        raise PayloadError("single_prompt_operator requires governed_one_prompt")
    if operator["artifact_type"] == "prompt_chain_operator" and operator["execution_shape"] == "governed_one_prompt":
        raise PayloadError("governed_one_prompt requires single_prompt_operator")
    for key in ("accepted_handoff_versions",):
        for index, item in enumerate(_list(operator.get(key), f"operator.{key}")):
            _validate_reference(item, f"operator.{key}[{index}]")
    for index, item in enumerate(_list(operator.get("dependency_frontier"), "operator.dependency_frontier")):
        _text(item, f"operator.dependency_frontier[{index}]")
    coverage = _list(operator.get("instruction_coverage"), "operator.instruction_coverage")
    for index, item in enumerate(coverage):
        record = _mapping(item, f"operator.instruction_coverage[{index}]")
        for key in ("owner_path_or_id", "exact_version_or_hash", "coverage", "accepted_carrier_reference_if_reused", "applicable_instructions_complete_and_current"):
            _text(record.get(key), f"operator.instruction_coverage[{index}].{key}")
    completion = _mapping(operator.get("completion"), "operator.completion")
    for key in ("definition", "sufficient_checks", "authorized_actions", "stop_conditions"):
        _text(completion.get(key), f"operator.completion.{key}")
    conditions = _list(completion.get("conditions"), "operator.completion.conditions")
    criterion_kinds = {"deterministic", "expert_review", "human_approval"}
    criterion_results = {"not_run", "pass", "fail", "blocked"}
    for index, item in enumerate(conditions):
        record = _mapping(item, f"operator.completion.conditions[{index}]")
        for key in ("criterion_id", "expected_result", "check_kind", "exact_artifact_or_input_version", "check_command_or_inspection", "evidence_locator", "responsible_validator", "validator_decision_or_approval_receipt", "result"):
            _text(record.get(key), f"operator.completion.conditions[{index}].{key}")
        if record["check_kind"] not in criterion_kinds:
            raise PayloadError(f"operator.completion.conditions[{index}].check_kind must be one of {sorted(criterion_kinds)}")
        if record["result"] not in criterion_results:
            raise PayloadError(f"operator.completion.conditions[{index}].result must be one of {sorted(criterion_results)}")
    _validate_details(operator.get("additional_details"), "operator.additional_details")
    if operator["execution_shape"] != "full_chain" and any(item.get("reading_views") for item in payload.get("stages", []) if isinstance(item, dict)):
        raise PayloadError("reading_views console links apply only to full_chain; an individually requested visualization stays a separate chat delivery")
    stages = [_validate_console_stage(item, f"stages[{index}]") for index, item in enumerate(_list(payload.get("stages"), "stages"))]
    if not stages:
        raise PayloadError("stages must contain at least one complete stage")
    if operator["execution_shape"] == "governed_one_prompt" and len(stages) != 1:
        raise PayloadError("governed_one_prompt requires exactly one execution stage")
    if operator["execution_shape"] in {"compact_workflow", "full_chain"} and stages[0]["id"] != "Prompt_00":
        raise PayloadError("compact_workflow and full_chain must begin with Prompt_00")
    stage_ids = [stage["id"] for stage in stages]
    if len(stage_ids) != len(set(stage_ids)):
        raise PayloadError("stages must have unique ids")
    if operator["current_stage_id"] not in stage_ids:
        raise PayloadError("operator.current_stage_id must identify one supplied stage")
    _check_proposed_actions(payload, operator, stages)
    current = next(stage for stage in stages if stage["id"] == operator["current_stage_id"])
    references = [item for stage in stages for item in stage["handoff"]["references"]]
    allowed_references = [
        {"id": item["id"], "version": item["version"]}
        for item in {
            (item["id"], item["version"]): item for item in references
        }.values()
    ]
    current_references = [
        {key: item[key] for key in ("id", "version", "receipt_locator") if key in item}
        for item in current["handoff"]["references"]
    ]
    references_by_stage = {
        stage["id"]: [
            {key: item[key] for key in ("id", "version", "receipt_locator")}
            for item in stage["handoff"]["references"]
        ]
        for stage in stages
    }
    contract = {
        "taskId": payload["task"]["id"],
        "operatorId": operator["id"],
        "operatorVersion": operator["version"],
        "formatVersion": operator["bookmark_format_version"],
        "currentStageId": operator["current_stage_id"],
        "allowedStageIds": stage_ids,
        "allowedReferences": allowed_references,
        "currentReferences": current_references,
        "referencesByStage": references_by_stage,
    }
    bookmark_json = json.dumps(
        {
            "task_id": contract["taskId"],
            "operator_id": contract["operatorId"],
            "operator_version": contract["operatorVersion"],
            "format_version": contract["formatVersion"],
            "reported_current_stage": contract["currentStageId"],
            "references": contract["currentReferences"],
        },
        ensure_ascii=False,
        indent=2,
    ) + "\n"
    encoded_contract = base64.b64encode(json.dumps(contract, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).decode("ascii")
    stage_list = "".join(
        f'<li><a href="#stage-{_e(stage["id"])}">{_e(stage["title"])}</a> — {_e(stage["status"]["code"].replace("_", " "))}</li>'
        for stage in stages
    )
    stage_pages = "".join(_render_console_stage(payload, operator, stage, stage is current, output_path) for stage in stages)
    coverage_rows = "".join(
        "<tr>"
        f'<td data-label="Owner">{_e(item["owner_path_or_id"])}</td>'
        f'<td data-label="Version or hash">{_e(item["exact_version_or_hash"])}</td>'
        f'<td data-label="Coverage">{_e(item["coverage"])}</td>'
        f'<td data-label="Accepted carrier">{_e(item["accepted_carrier_reference_if_reused"])}</td>'
        f'<td data-label="Complete and current">{_e(item["applicable_instructions_complete_and_current"])}</td>'
        "</tr>"
        for item in coverage
    )
    completion_rows = "".join(
        "<tr>"
        f'<td data-label="Criterion">{_e(item["criterion_id"])}</td>'
        f'<td data-label="Expected result">{_e(item["expected_result"])}</td>'
        f'<td data-label="Check kind">{_e(item["check_kind"])}</td>'
        f'<td data-label="Actual result">{_e(item["result"])}</td>'
        f'<td data-label="Exact version">{_e(item["exact_artifact_or_input_version"])}</td>'
        f'<td data-label="Check or inspection">{_e(item["check_command_or_inspection"])}</td>'
        f'<td data-label="Evidence locator">{_e(item["evidence_locator"])}</td>'
        f'<td data-label="Validator">{_e(item["responsible_validator"])}</td>'
        f'<td data-label="Decision or receipt">{_e(item["validator_decision_or_approval_receipt"])}</td>'
        "</tr>"
        for item in conditions
    )
    return f"""<!doctype html>
<html lang="{_e(payload['page']['language'])}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_e(payload['task']['title'])} — Manual console</title>
<style>{(ASSETS / 'foundation.css').read_text(encoding='utf-8')}</style>
</head>
<body data-page-mode="console">
<header>
  <h1>{_e(payload['task']['title'])}</h1>
  <p class="meta">Task {_e(payload['task']['id'])} · Page {_e(payload['page']['id'])} version {_e(payload['page']['version'])}</p>
  <p class="meta">Visibility: {_e(payload['page']['visibility'])} · Audience: {_e(payload['page']['audience'])}</p>
  <p class="meta">{_e(operator['artifact_type'])} · operator {_e(operator['id'])} version {_e(operator['version'])}</p>
  <p class="meta">Shape: {_e(operator['execution_shape'])} · route: {_e(operator['environment_route'])} · task orchestrator: {_e(operator['task_orchestrator'])}</p>
  <p><strong>Requested artifact:</strong> {_e(operator['final_requested_artifact'])}</p>
  <p><strong>Main chat:</strong> {_e(operator['main_chat'])} · <strong>Current gate:</strong> {_e(operator['current_gate'])} · <strong>Actual blocker:</strong> {_e(operator['actual_blocker'])}</p>
</header>
<main>
  <section class="current-action">
    <h2>What to do next</h2>
    <p class="summary">{_e(_action_label(operator, current))}</p>
    <p class="meta">Action check: {'declared prerequisites only; no approval or execution is created' if operator.get('workflow_record') is not None else 'not performed; legacy action notes remain unverified'}.</p>
    <p>{_e(current['status']['summary'])}</p>
  </section>
  <details>
    <summary>Complete console record, coverage and completion conditions</summary>
    <p>{_e(operator['slash_labels_notice'])}</p>
    <h3>Accepted handoff versions</h3>{_reference_list(operator['accepted_handoff_versions'])}
    <h3>Current dependency frontier</h3>{_items(operator['dependency_frontier'], 'None supplied.')}
    <h3>Instruction owner coverage</h3>
    <table><thead><tr><th>Owner</th><th>Version or hash</th><th>Coverage</th><th>Accepted carrier</th><th>Complete and current</th></tr></thead><tbody>{coverage_rows}</tbody></table>
    <h3>Observable completion</h3>
    <dl>
      <dt>Definition</dt><dd>{_e(completion['definition'])}</dd>
      <dt>Sufficient checks</dt><dd>{_e(completion['sufficient_checks'])}</dd>
      <dt>Authorized actions</dt><dd>{_e(completion['authorized_actions'])}</dd>
      <dt>Stop conditions</dt><dd>{_e(completion['stop_conditions'])}</dd>
    </dl>
    <table><thead><tr><th>Criterion</th><th>Expected result</th><th>Check kind</th><th>Actual result</th><th>Exact version</th><th>Check or inspection</th><th>Evidence locator</th><th>Validator</th><th>Decision or receipt</th></tr></thead><tbody>{completion_rows}</tbody></table>
    <h3>Additional accepted record detail</h3>{_detail_list(operator['additional_details'])}
    <h3>Declared action prerequisites and decisions</h3><pre class="structured literal">{_e(_structured_json(operator.get('workflow_record'), 'operator.workflow_record'))}</pre>
  </details>
  <nav aria-label="Stages"><h2>Stages</h2><ol class="stage-list">{stage_list}</ol></nav>
  {stage_pages}
  <section class="bookmark" id="bookmark-root" data-bookmark-contract="{encoded_contract}">
    <h2>Workflow-state bookmark</h2>
    <p>This JSON bookmark is a local progress and recovery aid. It is not WORKFLOW_STATE.yaml, task authority, evidence, a receipt, approval, or permission to advance.</p>
    <label for="bookmark-json">Bookmark JSON for manual copy or save</label>
    <textarea id="bookmark-json" readonly>{_e(bookmark_json)}</textarea>
    <div class="feedback-actions"><button type="button" id="export-bookmark" data-js-control>Download workflow-state bookmark</button></div>
    <div data-js-control><label for="bookmark-file">Import bookmark for recovery</label>
    <input type="file" id="bookmark-file" accept="application/json,.json">
    <div class="feedback-actions"><button type="button" class="secondary" id="import-bookmark" data-js-control>Check imported bookmark</button></div></div>
    <p class="bookmark-output" id="bookmark-result" role="status" aria-live="polite">UNVERIFIED recovery data appears here only. Import never changes the current authoritative state, prompts, permissions, receipt status, approval status, or stage locks.</p>
    <noscript><p><strong>JavaScript is off.</strong> Select and copy the bookmark JSON above, save it as a local JSON file if needed, and carry it to the designated main chat for unverified recovery. Import and download controls are unavailable.</p></noscript>
  </section>
</main>
<script>{(ASSETS / 'interactions.js').read_text(encoding='utf-8')}</script>
</body>
</html>
"""


def render(payload: dict[str, Any], output_path: str | Path | None = None) -> str:
    """Validate and render one self-contained page; optionally write it."""
    if not isinstance(payload, dict):
        raise PayloadError("payload must be an object")
    _require_common(payload)
    target = Path(output_path) if output_path is not None else None
    if target is not None:
        expected_name = f"{payload['operator']['artifact_type']}.html"
        if target.name != expected_name:
            raise PayloadError(f"output filename must be {expected_name!r} for this exact payload")
    document = _render_console(payload, target)
    if output_path is not None:
        assert target is not None
        encoded = document.encode("utf-8")
        if target.exists():
            if target.read_bytes() == encoded:
                return document
            raise PayloadError(
                f"refuse to overwrite different bytes at versioned path {target}; use a new artifact/page version and filename"
            )
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(encoded)
    return document


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render one Prompt Maker portable HTML page.")
    parser.add_argument("input", type=Path, help="UTF-8 JSON payload")
    parser.add_argument("output", type=Path, help="HTML file to create")
    args = parser.parse_args(argv)
    payload = json.loads(args.input.read_text(encoding="utf-8"))
    render(payload, args.output)
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
