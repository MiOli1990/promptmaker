"""Synthetic reference checks. Real PDF cases run only with local PyMuPDF."""
import importlib.util
import json
from pathlib import Path
import unittest

try:
    import pymupdf as pdf
except ImportError:
    pdf = None

SCRIPT = (Path(__file__).resolve().parents[1] /
          "plugins/prompt-maker-3-5/skills/prompt-maker-editorial/scripts/reference_targets.py")
spec = importlib.util.spec_from_file_location("reference_targets", SCRIPT)
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)

A, B = "https://library.invalid/issue#2", "https://library.invalid/issue#3"


class GeometryTests(unittest.TestCase):
    def test_competing_sliver_misses_centre_in_both_orders(self):
        glyph = (0, 0, 10, 10)
        areas = [(glyph, A), ((9, 0, 20, 10), B)]
        for order in (areas, areas[::-1]):
            self.assertEqual(checks._probe(glyph, order, A), "overlapping_targets")

    def test_touching_edges_and_same_destination_do_not_compete(self):
        glyph = (0, 0, 10, 10)
        self.assertIsNone(checks._probe(glyph, [(glyph, A), (glyph, A), ((10, 0, 20, 10), B)], A))
        self.assertEqual(checks._probe(glyph, [((4, 4, 6, 6), A)], A), "partial_link")

    def test_visible_edge_loss_is_reported_but_minor_rounding_is_allowed(self):
        glyph = (0, 0, 10, 10)
        self.assertEqual(checks._probe(glyph, [((0, 2, 10, 10), A)], A), "partial_link")
        self.assertIsNone(checks._probe(glyph, [((0, .1, 10, 10), A)], A))

    def test_unavailable_page_has_no_invented_result_or_parser_disclosure(self):
        class Closed:
            @property
            def parent(self):
                raise ValueError(A)

        report = checks.check_reference_targets(Closed(), [("Weather", A)])
        self.assertEqual(report["acceptance"], "not_assessed")
        self.assertEqual(report["findings"], [{"code": "page_unverified"}])
        self.assertNotIn(A, json.dumps(report))


@unittest.skipIf(pdf is None, "optional PyMuPDF unavailable")
class ExportTests(unittest.TestCase):
    lines = ("History of", "glass making", "Kiln register", "Closed Mondays")
    expected = [("History of glass making", A), ("Kiln register", B), ("Closed Mondays", None)]
    ordinary = [(0, 0, A), (1, 1, A), (2, 2, B)]

    def export(self, links, *, lines=None, rotation=0, hidden=False):
        with pdf.open() as source:
            page = source.new_page()
            for i, line in enumerate(lines or self.lines):
                page.insert_text((36, 48 + i * 22), line, render_mode=3 if hidden else 0)
            boxes = [pdf.Rect(line["bbox"]) for block in page.get_text("dict")["blocks"]
                     for line in block["lines"]]
            for first, last, url in links:
                page.insert_link({"kind": pdf.LINK_URI, "uri": url, "from": boxes[first] | boxes[last]})
            page.set_rotation(rotation)
            reopened = pdf.open(stream=source.tobytes(), filetype="pdf")
        self.addCleanup(reopened.close)
        return reopened[0]

    def findings(self, page, expected=None):
        report = checks.check_reference_targets(page, self.expected if expected is None else expected)
        self.assertEqual(report["acceptance"], "not_assessed")
        self.assertEqual(report["status"], "findings" if report["findings"] else "no_declared_failure")
        for value in (A, B, *self.lines):
            self.assertNotIn(value, json.dumps(report))
        return report["findings"]

    def test_wrapped_title_and_repeated_destinations(self):
        page = self.export(self.ordinary)
        self.assertEqual(self.findings(page), [])
        self.assertFalse(page.parent.is_dirty)
        shared = self.export([(0, 0, A), (1, 1, A), (2, 2, A), (2, 2, A)])
        self.assertEqual(self.findings(shared, [self.expected[0], ("Kiln register", A)]), [])

    def test_identical_inventory_overlaps_and_swaps(self):
        overlap = [(0, 0, A), (1, 1, A), (1, 2, B)]
        for order in (overlap, overlap[::-1]):
            page = self.export(order)
            self.assertCountEqual([link["uri"] for link in page.get_links()], [A, A, B])
            self.assertEqual(self.findings(page), [dict(item=0, code="overlapping_targets")])
        swapped = self.export([(0, 0, A), (1, 1, B), (2, 2, A)])
        self.assertEqual(self.findings(swapped), [dict(item=i, code="wrong_target") for i in (0, 1)])

    def test_missing_line_and_intercepted_plain_text(self):
        page = self.export([(0, 0, A), (2, 3, B)])
        self.assertEqual(self.findings(page), [dict(item=0, code="missing_link"),
                                               dict(item=2, code="unexpected_link")])

    def test_match_exact_words_and_do_not_pick_a_repeated_label(self):
        page = self.export([(0, 0, A)], lines=("Net work", "Net work", "Internet"))
        self.assertEqual(self.findings(page, [("Net work", A), ("net", A)]),
                         [dict(item=0, code="ambiguous_label"), dict(item=1, code="label_not_found")])

    def test_punctuation_can_touch_text_on_either_side(self):
        for label, line in (("[2]", "May[2]"), ("[2]", "[2]June"),
                            ("(one)", "May(one)June")):
            with self.subTest(line=line):
                page = self.export([(0, 0, A)], lines=(line,))
                self.assertEqual(self.findings(page, [(label, A)]), [])
                self.assertEqual(self.findings(page, [(label, B)]), [dict(item=0, code="wrong_target")])
        both = self.export([(0, 0, A), (1, 1, B)], lines=("May[2]", "[2]"))
        self.assertEqual(self.findings(both, [("[2]", B)]), [dict(item=0, code="ambiguous_label")])

    def test_coordinate_dependent_action_is_not_an_exact_destination(self):
        page = self.export(self.ordinary)
        ref = page.get_links()[0]["xref"]
        page.parent.xref_set_key(ref, "A/IsMap", "true")
        self.assertEqual(self.findings(page), [dict(item=0, code="unsupported_link")])

    def test_no_declarations_or_unsupported_target_are_findings(self):
        page = self.export(self.ordinary)
        self.assertEqual(self.findings(page, []), [dict(code="no_references")])
        self.assertEqual(checks.check_reference_targets(page, None)["findings"], [dict(code="invalid_reference")])
        for bad in ("", "file:///local", "https://", A + " ", "\x00" + B, "https://library.invalid:bad"):
            self.assertEqual(self.findings(page, [("Kiln register", bad)]),
                             [dict(item=0, code="invalid_reference")])

    def test_one_visible_occurrence_cannot_satisfy_two_declared_references(self):
        page = self.export(self.ordinary)
        self.assertEqual(self.findings(page, [self.expected[0], ("glass making", A)]),
                         [dict(item=1, code="ambiguous_label")])

    def test_rotation_hidden_text_and_complex_link_geometry_stay_unverified(self):
        self.assertEqual(self.findings(self.export(self.ordinary, rotation=90)), [dict(code="page_unverified")])
        hidden = self.export([(0, 0, A)], lines=("Night crossings",), hidden=True)
        self.assertEqual(self.findings(hidden, [("Night crossings", A)]), [dict(item=0, code="unsupported_text")])
        page = self.export(self.ordinary)
        ref = page.get_links()[0]["xref"]
        page.parent.xref_set_key(ref, "QuadPoints", "[36 790 52 790 36 804 52 804]")
        self.assertEqual(self.findings(page), [dict(item=0, code="unsupported_link")])


if __name__ == "__main__":
    unittest.main()
