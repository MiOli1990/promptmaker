"""Optional, local PDF link diagnostics. Supply an open PyMuPDF page.

Scope is rectangular links and unique horizontal labels in extraction order
on one unrotated page. Inspect visual order, occlusion, other controls, viewer
behaviour, destination availability and evidence separately. Inspect actual
ink (especially overhangs), spaces and neighbours even with no finding.
No links open.
"""
import math
import re
from urllib.parse import urlsplit


def _box(bounds):
    x, y, r, b = bounds
    if not (x < r and y < b and all(map(math.isfinite, bounds))):
        raise ValueError
    return x, y, r, b


def _page_data(page):
    import pymupdf as pdf

    doc = page.parent
    if not doc.is_pdf or page.rotation:
        raise ValueError
    # Compare against link annotations too. A reader can omit unsupported actions.
    links = page.get_links()
    refs = [a[0] for a in page.annot_xrefs() if a[1] == pdf.PDF_ANNOT_LINK]
    if sorted(refs) != sorted(k["xref"] for k in links):
        raise ValueError
    hidden = pdf.PDF_ANNOT_IS_INVISIBLE | pdf.PDF_ANNOT_IS_HIDDEN | pdf.PDF_ANNOT_IS_NO_VIEW
    areas = []
    for link in links:
        ref, uri = link["xref"], link.get("uri")
        flags = doc.xref_get_key(ref, "F")
        if (not uri or doc.xref_get_key(ref, "A/S") != ("name", "/URI")
                or doc.xref_get_key(ref, "A/URI") != ("string", uri)
                or (flags[0] != "null" and int(flags[1]) & hidden)
                or doc.xref_get_key(ref, "A/IsMap") not in (("null", "null"), ("bool", "false"))
                or any(doc.xref_get_key(ref, key)[0] != "null"
                       for key in ("QuadPoints", "AA", "A/Next", "OC"))):
            uri = None  # Unknown action or geometry, still a potential hit.
        areas.append((_box(link["from"]), uri))

    text, boxes = [], []
    # Extracted character boxes avoid overlapping line heights but may miss ink overhangs.
    options = pdf.TEXT_MEDIABOX_CLIP | pdf.TEXT_ACCURATE_BBOXES
    painted = pdf.mupdf.FZ_STEXT_FILLED | pdf.mupdf.FZ_STEXT_STROKED
    for block in page.get_text("rawdict", flags=options)["blocks"]:
        for line in block["lines"]:
            for span in line["spans"]:
                visible = (line["dir"] == (1, 0) and span.get("alpha", 0) > 0
                           and span.get("char_flags", 0) & painted)
                for char in span["chars"]:
                    text.append(char["c"])
                    boxes.append(char["bbox"] if visible else None)
            text.append("\n")
            boxes.append(None)
    content = "".join(text)
    if len(content) != len(boxes):
        raise ValueError
    return content, boxes, areas


def _probe(bounds, areas, target):
    if bounds is None:
        return "unsupported_text"
    x, y, r, b = _box(bounds)
    # Ignore rounding at shared edges. A competing hit anywhere on the
    # extracted box matters, even when its centre has the intended destination.
    hits = [(box, uri) for box, uri in areas
            if min(r, box[2]) - max(x, box[0]) > .001 and min(b, box[3]) - max(y, box[1]) > .001]
    if not hits:
        return "missing_link" if target else None
    destinations = {uri for _, uri in hits}
    if None in destinations:
        return "unsupported_link"
    if target is None:
        return "unexpected_link"
    if len(destinations) > 1:
        return "overlapping_targets"
    if target not in destinations:
        return "wrong_target"
    # A browser export can round to a fraction of a point. Never discount
    # a competing target or more than 5% of a small character at each edge.
    dx, dy = min(.25, (r - x) / 20), min(.25, (b - y) / 20)
    if not any(left <= x + dx and top <= y + dy and right >= r - dx and bottom >= b - dy
               for (left, top, right, bottom), _ in hits):
        return "partial_link"


def check_reference_targets(page, expected):
    """Compare (label, exact HTTP(S) URL) pairs. None marks expected plain text.

    Match whole labels case-sensitively across whitespace and ordinary wraps.
    Check each non-space extraction box, allowing up to 0.25 points of
    rounding. Findings use zero-based input indices and contain no source text.
    """
    def result(rows):
        return dict(status="findings" if rows else "no_declared_failure",
                    findings=rows, acceptance="not_assessed")

    try:
        text, boxes, areas = _page_data(page)
    except Exception:  # Fail closed without disclosing parser messages.
        return result([dict(code="page_unverified")])
    try:
        pairs = enumerate(expected)
    except TypeError:
        return result([dict(code="invalid_reference")])
    findings, claimed = [], set()
    for i, pair in pairs:
        try:
            label, target = pair
            if not isinstance(label, str) or not label.strip():
                raise ValueError
            if target is not None:
                if not isinstance(target, str) or re.search(r"[\s\x00-\x1f\x7f]", target):
                    raise ValueError
                url = urlsplit(target)
                if url.scheme not in ("http", "https") or not url.hostname or url.port == 0:
                    raise ValueError
        except (TypeError, ValueError):
            findings.append(dict(item=i, code="invalid_reference"))
            continue
        label = label.strip()
        pattern = r"\s+".join(map(re.escape, label.split()))
        # Block substrings of words while still matching inline citations like May[2].
        left = r"(?<!\w)" if re.match(r"\w", label[0]) else ""
        right = r"(?!\w)" if re.match(r"\w", label[-1]) else ""
        matches = list(re.finditer(r"(?=" + left + "(" + pattern + ")" + right + ")", text))
        if len(matches) != 1:
            findings.append(dict(item=i, code="ambiguous_label" if matches else "label_not_found"))
            continue
        start, end = matches[0].span(1)
        if claimed.intersection(range(start, end)):
            findings.append(dict(item=i, code="ambiguous_label"))
        claimed.update(range(start, end))
        try:
            codes = {_probe(boxes[j], areas, target) for j in range(start, end) if not text[j].isspace()}
        except ValueError:
            codes = {"unsupported_text"}
        findings.extend(dict(item=i, code=code) for code in sorted(codes - {None}))
    if not claimed and not findings:
        findings.append(dict(code="no_references"))
    return result(findings)
