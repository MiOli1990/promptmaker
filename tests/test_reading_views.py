from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

from test_review_pages import console_payload, full_chain_payload, load_renderer


class ReadingViewTests(unittest.TestCase):
    def reading_pair(self, root):
        source = root / "selected_theory_lens.yaml"
        source.write_text("qualified: false\ncount: 0\nunknown: null\n", encoding="utf-8")
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        page = root / "selected_theory_lens.html"
        page.write_text(f'''<!doctype html><html lang="de"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="pm-source-name" content="selected_theory_lens.yaml">
<meta name="pm-source-version" content="candidate-v1">
<meta name="pm-source-sha256" content="{digest}">
<meta name="pm-reading-revision" content="read-1">
<title>Ausgewählte Perspektive</title><style>body {{ color: #22211f; }}</style>
</head><body><main><h1>Ausgewählte Perspektive</h1>
<table><caption>Vollständige Werte</caption><thead><tr><th scope="col">Feld</th><th scope="col">Wert</th></tr></thead>
<tbody><tr><th scope="row">qualified</th><td>false</td></tr><tr><th scope="row">count</th><td>0</td></tr>
<tr><th scope="row">unknown</th><td>null</td></tr></tbody></table></main>
<footer data-source-provenance><a href="selected_theory_lens.yaml">selected_theory_lens.yaml</a>
candidate-v1 · read-1 · SHA256 {digest}</footer></body></html>''', encoding="utf-8")
        return source, page

    def test_direct_reading_checker_measures_binding_without_claiming_fidelity(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, page = self.reading_pair(root)
            before = (source.read_bytes(), page.read_bytes())
            result = renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")
            self.assertEqual(before, (source.read_bytes(), page.read_bytes()))
        self.assertEqual("passed", result["mechanical_check"])
        self.assertEqual("not_assessed", result["semantic_fidelity"])

    def test_reading_checker_rejects_active_resources_missing_binding_and_unscoped_headers(self):
        renderer = load_renderer()
        mutations = (
            ("<main>", '<main><script>alert(1)</script>', "active or feedback"),
            ("<main>", '<main><form><textarea></textarea></form>', "active or feedback"),
            ("<main>", '<main><div contenteditable="true">Send feedback</div>', "executable attributes"),
            ("<main>", '<main><img src="https://example.invalid/pixel">', "remotely loaded"),
            ("<main>", '<main><a href="java%73cript%3Aalert(1)">x</a>', "executable"),
            ("<main>", '<main><base href="https://example.invalid/">', "active or feedback"),
            ("<main>", '<main><meta http-equiv="refresh" content="0;https://example.invalid/">', "http-equiv"),
            ("<main>", '<main><svg><use href="https://example.invalid/shape.svg#x"></use></svg>', "remotely loaded"),
            ("<main>", '<main><svg><animateTransform attributeName="transform"></animateTransform></svg>', "active or feedback"),
            ("<body>", '<body background="https://example.invalid/pixel">', "executable attributes"),
            ('href="selected_theory_lens.yaml"', 'href="selected_theory_lens.yaml" ping="https://example.invalid/log"', "executable attributes"),
            ("body { color: #22211f; }", 'body { background: url(https://example.invalid/a); }', "reading CSS"),
            ("body { color: #22211f; }", 'body { background-image: image-set("https://example.invalid/pixel" 1x); }', "reading CSS"),
            ("body { color: #22211f; }", 'footer { display: none; }', "source provenance"),
            ('scope="col"', '', "explicit scope"),
            ('name="pm-source-version" content="candidate-v1"', 'name="pm-source-version" content="candidate-v2"', "exact source"),
            ('<footer data-source-provenance>', '<details><summary>More</summary><footer data-source-provenance>', "outside disclosures"),
        )
        for old, new, message in mutations:
            with self.subTest(mutation=new), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source, page = self.reading_pair(root)
                page.write_text(page.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
                with self.assertRaisesRegex(renderer.PayloadError, message):
                    renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")

    def test_changed_source_and_html_only_revision_bind_exact_versions_and_preserve_earlier_bytes(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            first = root / "v1" / "read-1"
            first.mkdir(parents=True)
            source, page = self.reading_pair(first)
            old_pair = (source.read_bytes(), page.read_bytes())
            second = root / "v1" / "read-2"
            second.mkdir()
            next_source, next_page = second / source.name, second / page.name
            next_source.write_bytes(source.read_bytes())
            next_page.write_text(page.read_text(encoding="utf-8").replace("read-1", "read-2"), encoding="utf-8")
            renderer.check_reading_html(next_page, next_source, bundle_root=second, source_version="candidate-v1", reading_revision="read-2")
            self.assertEqual(old_pair, (source.read_bytes(), page.read_bytes()))
            next_source.write_text("status: approved\n", encoding="utf-8")
            with self.assertRaisesRegex(renderer.PayloadError, "exact source"):
                renderer.check_reading_html(next_page, next_source, bundle_root=second, source_version="approved-v2", reading_revision="read-2")
            self.assertEqual(old_pair, (source.read_bytes(), page.read_bytes()))

    def test_distinct_same_stem_sources_each_check_in_their_separate_directory(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for extension in ("md", "yaml"):
                pair_root = root / extension
                pair_root.mkdir()
                source, page = self.reading_pair(pair_root)
                if extension == "md":
                    markdown = source.with_suffix(".md")
                    source.rename(markdown)
                    page.write_text(page.read_text(encoding="utf-8").replace("selected_theory_lens.yaml", "selected_theory_lens.md"), encoding="utf-8")
                    source = markdown
                renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")

    def test_console_has_no_automatic_reading_links_for_short_workflows(self):
        renderer = load_renderer()
        payload = console_payload()
        payload["stages"][0].pop("review_page", None)
        for shape in ("compact_workflow", "governed_one_prompt"):
            payload["operator"]["execution_shape"] = shape
            payload["operator"]["artifact_type"] = "single_prompt_operator" if shape == "governed_one_prompt" else "prompt_chain_operator"
            with self.subTest(shape=shape):
                document = renderer.render(payload)
                self.assertNotIn("Reading views</h3>", document)
                payload["stages"][0]["reading_views"] = [{"label": "Requested page", "path": "x.html", "availability": "available"}]
                with self.assertRaisesRegex(renderer.PayloadError, "only to full_chain"):
                    renderer.render(payload)
                payload["stages"][0].pop("reading_views")

    def test_reading_links_cannot_escape_the_explicit_root_or_use_the_wrong_basename(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            outer = Path(directory)
            root = outer / "bundle"
            root.mkdir()
            (outer / "outside.md").write_text("Outside authorized reading bundle", encoding="utf-8")
            source, page = self.reading_pair(root)
            original = page.read_text(encoding="utf-8")
            for href in ("../outside.md", "%252e%252e%252foutside.md"):
                page.write_text(original.replace('href="selected_theory_lens.yaml"', f'href="{href}"'), encoding="utf-8")
                with self.subTest(href=href), self.assertRaisesRegex(renderer.PayloadError, "outside the explicit"):
                    renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")
            page.write_text(original, encoding="utf-8")
            wrong = root / "summary.html"
            wrong.write_text(original, encoding="utf-8")
            with self.assertRaisesRegex(renderer.PayloadError, "same basename"):
                renderer.check_reading_html(wrong, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")
            escaped_source = root / "escape.yaml"
            try:
                escaped_source.symlink_to(outer / "outside.md")
            except OSError:
                pass
            else:
                with self.assertRaisesRegex(renderer.PayloadError, "within the explicit"):
                    renderer.check_reading_html(page, escaped_source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")

    def test_provenance_cannot_be_faked_by_text_after_the_footer_or_hidden_children(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, page = self.reading_pair(root)
            document = page.read_text(encoding="utf-8")
            for footer in ("<footer data-source-provenance>selected_theory_lens.yaml</footer>",
                           '<footer data-source-provenance hidden>selected_theory_lens.yaml candidate-v1 read-1</footer>',
                           '<footer data-source-provenance aria-hidden="true">selected_theory_lens.yaml candidate-v1 read-1</footer>'):
                digest = hashlib.sha256(source.read_bytes()).hexdigest()
                replaced = document[:document.index("<footer")] + footer + f"<p>candidate-v1 read-1 {digest}</p></body></html>"
                page.write_text(replaced, encoding="utf-8")
                with self.subTest(footer=footer), self.assertRaises(renderer.PayloadError):
                    renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")

    def test_provenance_in_templates_or_explicitly_hidden_css_is_rejected(self):
        renderer = load_renderer()
        replacements = (
            ('<footer data-source-provenance>', '<template><footer data-source-provenance>'),
            ('<footer data-source-provenance>', '<footer data-source-provenance style="display:none">'),
            ('<footer data-source-provenance>', '<footer data-source-provenance style="display:/* comment */none">'),
            ('<footer data-source-provenance>', '<footer data-source-provenance style="opacity:0!important">'),
        )
        for old, new in replacements:
            with self.subTest(new=new), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source, page = self.reading_pair(root)
                page.write_text(page.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
                with self.assertRaisesRegex(renderer.PayloadError, "provenance"):
                    renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")

    def test_nonvoid_self_closing_html_cannot_hide_provenance_in_the_browser(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, page = self.reading_pair(root)
            original = page.read_text(encoding="utf-8")
            page.write_text(original.replace("<footer data-source-provenance>", "<div hidden/><footer data-source-provenance>"), encoding="utf-8")
            with self.assertRaisesRegex(renderer.PayloadError, "self-closing"):
                renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")
            page.write_text(original.replace("</main>", '<svg role="img" aria-label="Test circle"><circle cx="5" cy="5" r="2"/></svg></main>'), encoding="utf-8")
            self.assertEqual("passed", renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")["mechanical_check"])

    def test_duplicate_attributes_cannot_hide_the_browser_effective_resource_or_visibility(self):
        renderer = load_renderer()
        changes = (
            ('href="selected_theory_lens.yaml"', 'href="javascript:alert(1)" href="selected_theory_lens.yaml"'),
            ("<main>", '<main><img src="https://example.invalid/pixel" src="data:image/png;base64,AAAA">'),
            ('<footer data-source-provenance>', '<footer data-source-provenance style="display:none" style="color:#22211f">'),
        )
        for old, new in changes:
            with self.subTest(new=new), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source, page = self.reading_pair(root)
                page.write_text(page.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
                with self.assertRaisesRegex(renderer.PayloadError, "duplicate attributes"):
                    renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")

    def test_substantive_limitations_cannot_be_hidden_by_attributes_or_inline_styles(self):
        renderer = load_renderer()
        attributes = (
            "hidden", 'hidden="false"', "inert", 'aria-hidden="true"',
            'aria-hidden=" TRUE "', 'style="display:/* comment */none"',
            'style="visibility:collapse"', 'style="content-visibility:hidden"',
            'style="opacity:0!important"',
        )
        for attribute in attributes:
            with self.subTest(attribute=attribute), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source, page = self.reading_pair(root)
                content = f'<section {attribute}><h2>Limits</h2><p>No funding is approved. Further research is not authorized.</p></section>'
                page.write_text(page.read_text(encoding="utf-8").replace("</main>", content + "</main>"), encoding="utf-8")
                with self.assertRaisesRegex(renderer.PayloadError, "must not hide.*substantive content"):
                    renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")

    def test_visible_limits_native_disclosures_and_print_contents_control_remain_allowed(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, page = self.reading_pair(root)
            document = page.read_text(encoding="utf-8").replace("</style>", "@media print { .toc { display:none; } }</style>")
            content = '<section aria-hidden="false"><h2>Limits</h2><p>No funding is approved.</p><details><summary>Evidence detail</summary><p>The policy effect was not measured.</p></details></section>'
            page.write_text(document.replace("</main>", content + "</main>"), encoding="utf-8")
            self.assertEqual("passed", renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")["mechanical_check"])

    def test_optional_print_record_keeps_native_state_and_cannot_bypass_safety(self):
        renderer = load_renderer()
        css = (renderer.ASSETS / "reading.css").read_text(encoding="utf-8")
        printing = css.split("@media print", 1)[1]
        self.assertIn("details:not([data-print-extra])::details-content", printing)
        self.assertIn("details:not([data-print-extra]) > :not(summary)", printing)
        self.assertNotIn("details::details-content", printing)
        self.assertNotIn("details > :not(summary)", printing)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, page = self.reading_pair(root)
            record = ('<details data-print-extra><summary>Daily counts (open for full print)</summary>'
                      '<p>Monday 0</p></details>')
            html = page.read_text(encoding="utf-8").replace("body { color: #22211f; }", css)
            html = html.replace("</main>", record + "</main>")

            def check(document):
                page.write_text(document, encoding="utf-8")
                return renderer.check_reading_html(page, source, bundle_root=root,
                                                   source_version="candidate-v1", reading_revision="read-1")

            self.assertEqual(check(html)["visual_readability"], "not_assessed")
            for bad, reason in (
                (html.replace("data-print-extra>", "data-print-extra hidden>"), "must not hide"),
                (html.replace("</style>", "@media print { [data-print-extra] { display:none } }</style>"), "must not hide"),
                (html.replace("Monday 0", "<button>Approve</button>"), "active or feedback"),
                (html.replace("Monday 0", '<a href="../outside.md">Outside</a>'), "outside the explicit"),
                (html.replace("</details></main>", "").replace("</footer>", "</footer></details></main>"), "outside disclosures"),
            ):
                with self.subTest(reason=reason), self.assertRaisesRegex(renderer.PayloadError, reason):
                    check(bad)

    def test_local_html_fragments_include_forward_named_and_encoded_targets(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, page = self.reading_pair(root)
            (root / "chapter ü#1.HTM").write_text('<!doctype html><html><body><h2 id="evidence ü">Evidence</h2><a name="legacy"></a></body></html>', encoding="utf-8")
            content = '''<nav><a href="#later">Later section</a><a href="#qualit%C3%A4t">Qualification</a>
<a href="selected_theory_lens.html#later">Explicit current page</a>
<a href="chapter%20%C3%BC%231.HTM#evidence%20%C3%BC">Chapter evidence</a>
<a href="chapter%20%C3%BC%231.HTM#legacy">Legacy anchor</a>
<a href="#literal%2520id">Literal percent in ID</a><a href="#">Start</a><a href="#TOP">Start</a></nav>
<h2 id="later">Later section</h2><h2 id="qualität">Qualification</h2><p id="literal%20id">Literal ID</p>
<svg role="img" aria-label="Relationship"><defs><circle id="node" cx="3" cy="3" r="2"/></defs><use href="#node"></use></svg>'''
            page.write_text(page.read_text(encoding="utf-8").replace("</main>", content + "</main>"), encoding="utf-8")
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            self.assertEqual("passed", renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")["mechanical_check"])
            self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})

    def test_missing_local_html_fragments_reject_even_when_destination_exists(self):
        renderer = load_renderer()
        links = ("#missing", "selected_theory_lens.html#missing", "chapter.html#missing", "chapter.html#Known", "chapter.html#%256bnown")
        for href in links:
            with self.subTest(href=href), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                source, page = self.reading_pair(root)
                (root / "chapter.html").write_text('<!doctype html><html><body><h2 id="known">Evidence</h2></body></html>', encoding="utf-8")
                page.write_text(page.read_text(encoding="utf-8").replace("</main>", f'<a href="{href}">Evidence</a></main>'), encoding="utf-8")
                with self.assertRaisesRegex(renderer.PayloadError, "HTML fragment target is unavailable"):
                    renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")

    def test_fragment_checks_keep_confinement_and_do_not_parse_other_formats_or_follow_links(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            outer = Path(directory)
            root = outer / "bundle"
            root.mkdir()
            source, page = self.reading_pair(root)
            (outer / "outside.html").write_text('<h2 id="known">Outside</h2>', encoding="utf-8")
            original = page.read_text(encoding="utf-8")
            for href in ("../outside.html#known", "%252e%252e%252foutside.html#known"):
                page.write_text(original.replace("</main>", f'<a href="{href}">Evidence</a></main>'), encoding="utf-8")
                with self.subTest(href=href), self.assertRaisesRegex(renderer.PayloadError, "outside the explicit"):
                    renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")
            (root / "retained.pdf").write_bytes(b"%PDF-1.7\xff\xfe\x00")
            (root / "chapter.html").write_text('<h2 id="known">Evidence</h2><a href="../outside.html#missing">Unfollowed</a>', encoding="utf-8")
            links = '<a href="retained.pdf#page=2">PDF locator</a><a href="selected_theory_lens.yaml#qualified">Source locator</a><a href="https://example.invalid/unread.html#missing">External locator</a><a href="chapter.html#known">Chapter</a>'
            page.write_text(original.replace("</main>", links + "</main>"), encoding="utf-8")
            self.assertEqual("passed", renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")["mechanical_check"])

    def test_fragment_uses_the_linked_file_and_only_live_section_targets(self):
        renderer = load_renderer()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source, page = self.reading_pair(root)
            original = page.read_text(encoding="utf-8")
            (root / "note 1.html").write_text('<p id="wrong-file">A</p>', encoding="utf-8")
            (root / "note%201.html").write_text(
                '<template><p id="unavailable">B</p></template><p id="actual">C</p>', encoding="utf-8")
            def check(content):
                page.write_text(original.replace("</main>", content + "</main>"), encoding="utf-8")
                return renderer.check_reading_html(page, source, bundle_root=root, source_version="candidate-v1", reading_revision="read-1")
            self.assertEqual(check('<a href="note%25201.html#actual:~:text=C">C</a>')["mechanical_check"], "passed")
            for target in ("wrong-file", "unavailable", "missing:~:text=C"):
                with self.subTest(target=target), self.assertRaisesRegex(renderer.PayloadError, "fragment target"):
                    check(f'<a href="note%25201.html#{target}">C</a>')
            for tag in ("template", "noscript"):
                with self.subTest(tag=tag), self.assertRaisesRegex(renderer.PayloadError, "substantive content"):
                    check(f'<{tag}>This sample is unrepresentative.</{tag}>')

    def test_old_stage_summary_route_is_retired_with_a_migration_message(self):
        renderer = load_renderer()
        with self.assertRaisesRegex(renderer.PayloadError, "retired.*same-basename"):
            renderer.render({"format_version": "prompt-maker-page-1", "mode": "review"})

    def test_full_chain_console_can_link_each_file_without_an_extra_gate(self):
        renderer = load_renderer()
        payload = full_chain_payload()
        for stage in payload["stages"]:
            stage.pop("review_page", None)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for name in ("selected_theory_lens.html", "lens_application_rules.html"):
                (root / name).write_text("<!doctype html><html></html>", encoding="utf-8")
            payload["stages"][0]["reading_views"] = [
                {"label": "Selected theory lens", "path": "selected_theory_lens.html", "availability": "available"},
                {"label": "How to apply it", "path": "lens_application_rules.html", "availability": "available"},
            ]
            document = renderer.render(payload, root / "prompt_chain_operator.html")
        self.assertIn('href="selected_theory_lens.html"', document)
        self.assertIn('href="lens_application_rules.html"', document)
        self.assertIn("may_continue", document)
        self.assertNotIn("generated-feedback", document)

    def test_pending_reading_views_do_not_block_console_or_change_actual_gates(self):
        renderer = load_renderer()
        payload = full_chain_payload()
        for stage in payload["stages"]:
            stage.pop("review_page", None)
            stage.pop("reading_views", None)
        document = renderer.render(payload)
        self.assertIn("None for the accepted Prompt_00 result.", document)
        self.assertIn("Prompt_03 requires revalidation against repaired Prompt_01 version 1.1.", document)
        self.assertIn("may_continue", document)
        self.assertIn("must_wait", document)
        self.assertNotIn("Reading views</h3>", document)
        with tempfile.TemporaryDirectory() as directory:
            payload["stages"][0]["reading_views"] = [{"label": "Lens view", "path": "selected_theory_lens.html", "availability": "available"}]
            document = renderer.render(payload, Path(directory) / "prompt_chain_operator.html")
            self.assertIn("unavailable", document)
            self.assertIn("presentation repair", document)
            self.assertIn("may_continue", document)


if __name__ == "__main__":
    unittest.main()
