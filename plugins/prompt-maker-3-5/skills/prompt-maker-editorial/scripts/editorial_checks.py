"""Optional read-only mechanical editorial checks. Python standard library only.

CLI: --surface name=file may repeat. --transfer supplies optional JSON keys
accepted (surface:text), expected_surfaces, exact_spans, forbidden and allowed.
exact_spans rows: id, surface, start, end, optional candidate_start (zero-based
Unicode character offsets, end exclusive). forbidden rows: id, text. allowed
rows: item (forbidden id), surface, start, end. Reuse an existing handoff; this
is not a universal form. Results contain IDs/locations, never source excerpts.
Changed text requires review; no result establishes semantic or visual acceptance.
"""
from __future__ import annotations

import argparse
from difflib import SequenceMatcher
from hashlib import sha256
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unicodedata


def _bounds(text, start, end):
    if type(start) is not int or type(end) is not int or not 0 <= start < end <= len(text):
        raise ValueError("Invalid protected/allowed character range.")
    return start, end


def _pattern(phrase):
    if not isinstance(phrase, str) or not phrase.strip():
        raise ValueError("A diagnostic phrase must be nonempty text.")
    return re.compile(r"(?<!\w)" + r"\s+".join(re.escape(p) for p in phrase.split()) + r"(?!\w)", re.I)


def _common_protected(text, names):
    # These conventions are aids. Unmarked commands/complex markup need explicit ranges.
    patterns = (r'"[^"\n]*"', r'“[^”]*”', r'„[^“]*“', r'«[^»]*»',
                r"(?<!\w)‘[^’]*’", r"(`+)(?!`)[^\n]*?\1(?!`)", r"https?://[^\s<>]+")
    ranges = [(m.start(), m.end()) for p in patterns for m in re.finditer(p, text)]
    opening = None
    offset = 0
    for line in text.splitlines(keepends=True):
        fence = re.match(r" {0,3}(`{3,}|~{3,})(.*)", line.rstrip("\r\n"))
        if fence:
            run, tail = fence.groups()
            if opening is None:
                opening = (run[0], len(run), offset)
            elif run[0] == opening[0] and len(run) >= opening[1] and not tail.strip():
                ranges.append((opening[2], offset + len(line)))
                opening = None
        offset += len(line)
    if opening:
        ranges.append((opening[2], len(text)))
    for name in names:
        ranges.extend((m.start(), m.end()) for m in _pattern(name).finditer(text))
    return ranges


def contextual_warnings(text, phrases, *, protected=(), names=()):
    """Original offsets, only unprotected whole words/phrases; no replacements."""
    ranges = [_bounds(text, *span) for span in protected] + _common_protected(text, names)
    return [dict(phrase=index, start=m.start(), end=m.end())
            for index, phrase in enumerate(phrases) for m in _pattern(phrase).finditer(text)
            if not any(m.start() < end and start < m.end() for start, end in ranges)]


def select_style_samples(draft, samples, *, draft_origin, language, genre):
    """Filter declarations and exact normalised duplicates, not rights or authorship.

    Each sample supplies text, origin (shared work lineage), role, authorised,
    language and genre. The lead must establish these declarations independently.
    """
    def identity(value):
        return sha256(" ".join(unicodedata.normalize("NFC", value).casefold().split()).encode()).digest()

    roles = {"style_only_source", "style_format_target", "precedent_analog_target", "author_or_speaker_style_source"}
    seen, origins, selected, excluded = {identity(draft)}, {draft_origin}, [], []
    for index, sample in enumerate(samples):
        if (sample.get("authorised") is not True or sample.get("role") not in roles
                or sample.get("language") != language or sample.get("genre") != genre
                or not sample.get("origin") or not sample.get("text", "").strip()):
            reason = "ineligible_or_unresolved"
        elif sample["origin"] in origins or identity(sample["text"]) in seen:
            reason = "duplicate_or_draft_lineage"
        else:
            selected.append(index)
            origins.add(sample["origin"])
            seen.add(identity(sample["text"]))
            continue
        excluded.append(dict(sample=index, reason=reason))
    return dict(status="selected" if selected else "no_comparable_examples", selected=selected, excluded=excluded)


class _TextNodes(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def _views(text):
    yield "source", text
    decoded = unescape(text)
    if decoded != text:
        yield "decoded_source", decoded
    if re.search(r"<[A-Za-z!/]", text):
        parser = _TextNodes()
        parser.feed(text)
        parser.close()
        yield "joined_text_nodes", "".join(parser.parts)


def check_editorial_surfaces(accepted, candidate, *, exact_spans=(), forbidden=(),
                             allowed=(), expected_surfaces=()):
    """Check only supplied text surfaces and declared constraints, without editing.

    Missing/ambiguous evidence stays a finding. Raw HTML includes attributes and
    comments; joined nodes aid split-run detection. No scripts, Office archives,
    rendered states, undisclosed material or semantic equivalence are inspected.
    """
    findings = []

    def add(code, surface, item=None, line=None, view=None):
        findings.append(dict(code=code, surface=surface, item=item, line=line, view=view))

    for surface in sorted(set(expected_surfaces) | set(accepted)):
        if surface not in candidate:
            add("surface_missing", surface)
    changed = [s for s, value in candidate.items() if accepted.get(s) != value]
    for surface in changed:
        add("text_changed_review_required", surface)
    for span in exact_spans:
        surface, item = span["surface"], span["id"]
        if surface not in accepted or surface not in candidate:
            add("exact_source_unknown", surface, item)
            continue
        before, after = accepted[surface], candidate[surface]
        start, end = _bounds(before, span["start"], span["end"])
        value = before[start:end]
        if "candidate_start" in span:
            pos = span["candidate_start"]
            if type(pos) is not int or not 0 <= pos <= len(after):
                raise ValueError("Invalid candidate character offset.")
            preserved = after[pos:pos + len(value)] == value
        elif before == after:
            preserved = True
        elif before.count(value) > 1 or after.count(value) > 1:
            add("exact_match_unknown", surface, item)
            continue
        else:
            preserved = any(a <= start and end <= a + size
                            for a, _b, size in SequenceMatcher(None, before, after, autojunk=False).get_matching_blocks())
        if not preserved:
            add("exact_text_changed", surface, item)
    # Only an explicit, correctly bounded allowance for this item suppresses a hit.
    # Exactness protection alone never grants disclosure permission.
    for allowance in allowed:
        if allowance["surface"] not in candidate:
            add("allowance_surface_unknown", allowance["surface"], allowance["item"])
        else:
            _bounds(candidate[allowance["surface"]], allowance["start"], allowance["end"])
    for residue in forbidden:
        pattern = _pattern(residue["text"])
        for surface, value in candidate.items():
            masked = list(value)
            for permit in allowed:
                if permit["surface"] == surface and permit["item"] == residue["id"]:
                    for i in range(permit["start"], permit["end"]):
                        if masked[i] not in "\r\n":
                            masked[i] = " "
            for view, content in _views("".join(masked)):
                hit = pattern.search(content)
                if hit:
                    line = content.count("\n", 0, hit.start()) + 1 if view == "source" else None
                    add("declared_residue", surface, residue["id"], line, view)
                    break
    return dict(status="findings" if findings else "no_declared_failure", acceptance="not_assessed",
                findings=findings, checked_surfaces=list(candidate), changed_surfaces=changed,
                limits="Declared text constraints only; meaning, sources, visual states and acceptance not assessed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--transfer", type=Path, help="Optional existing handoff values as UTF-8 JSON.")
    parser.add_argument("--surface", action="append", default=[], metavar="NAME=FILE")
    args = parser.parse_args()
    try:
        transfer = json.loads(args.transfer.read_text(encoding="utf-8-sig")) if args.transfer else {}
        candidate = {}
        for item in args.surface:
            name, path = item.split("=", 1)
            if not name or name in candidate:
                raise ValueError("Surface names must be distinct and nonempty.")
            source = Path(path)
            if source.suffix.lower() not in {".txt", ".md", ".html", ".htm", ".xhtml", ".xml"}:
                raise ValueError("Supply an authorised UTF-8 text/HTML/XML extract, not a binary file.")
            candidate[name] = source.read_text(encoding="utf-8-sig")
            if "\x00" in candidate[name]:
                raise ValueError("Supply UTF-8 plain text.")
        if not candidate:
            raise ValueError("Supply at least one named surface.")
        report = check_editorial_surfaces(transfer.pop("accepted", {}), candidate, **transfer)
    except (OSError, UnicodeError, ValueError, TypeError, KeyError):
        parser.error("Invalid or unreadable local inputs; check text encoding, declared fields and ranges.")
    print(json.dumps(report, ensure_ascii=True, indent=2))
    return 1 if report["findings"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
