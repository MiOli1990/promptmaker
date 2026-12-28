---
name: prompt-maker-review
description: >
  Check the next action on a Prompt Maker console or create a faithful HTML reading view of an exact intermediate
  working file, or generate the approved workflow's operator console. Automatic
  reading companions apply to full chains only. A reading view presents the
  complete file for human oversight; it adds no approval, task authority or gate.
---

# Prompt Maker reading views and console

Read `../../runtime/schemas_v3_5/operator_artifact_contract_schema.yaml`, the
complete applicable source files and accepted handoffs, and
[interface guidance](references/interface-guidance.md). The schema owns
applicability, coverage, timing, same-name pairing and authority. The current
lifecycle and approved chain own permissions and actual gates. Reuse only fully
carried, current instructions; load missing source, confidentiality and quality
controls before using them. Displaying a file does not restart its lifecycle.

## Choose the surface

- **Reading view:** the complete substantive intermediate working file in a
  clearer visual form. Follow [reading composition](references/reading-views.md).
  Automatic companions apply only to `full_chain`, in both Plugin and Lean.
  Before shape selection, defer unless the user explicitly requested a full
  chain. Once full chain is selected, pair the exact available earlier versions.
  Compact and governed one-prompt receive no automatic reading/status pages.
  An explicit request to visualize one file remains a bounded request.
- **Console:** preserve the approved shape's complete versioned execution record
  and manual guidance, prompts, actual gates and recovery controls. It supports
  prompt transfer. It does not replace intermediate-file reading views.

Each eligible substantive file receives its own same-basename HTML, including
several files returned in one stage. Classify by content, including substantive
logs or JSON; utility-only files do not automatically need a companion. Do not
manufacture a working file or recipient deliverable to support this feature.

Generate companions after the exact source version exists, at its normal
delivery point, including completed files shared during a long stage. Preserve
source/version/revision and immutable delivered paths. Link HTML first and its
source alongside it in the existing chat update. Missing or incomplete HTML is
reported and repaired as a presentation obligation; it does not add a dependency,
invalidate the accepted source, or stop otherwise authorized work. Do not claim
the requested presentation complete while any required view remains unresolved.
Existing substantive and human-approval gates keep their actual scope.

## Produce and check the reading view

Read the full artifact, make a small source-to-page content inventory in the
existing QA record, and have the model compose the complete explanation directly
from that source. Lead with what the file establishes or proposes, why it matters
for the requested document, and how it guides the work. Explain every substantive
section in ordinary language, preserving its full meaning, nested relationships,
tables, qualifications, sources and open decisions. Keep exact quotations,
numbers, dates, source identities and operative commands where exactness matters.

Make the shortest useful reading visible on opening and in the default print.
Keep the actual passages, support, material contrary evidence, qualifications,
permissions, required actions and open points in view. Only substantial
technical or repetitive records belong in the optional disclosure described
in the reading guidance. Open it for full print on the same page. Short files
need no extra controls.
A stage summary, blind Markdown/YAML-to-HTML conversion, renamed keys alone,
hidden data or source link is insufficient, even if a mechanical check passes.

Record a bounded comprehension review separately from coverage and fidelity in
the existing QA record. Can a reviewer reading the page with details closed
explain the meaning, reasoning, application, evidence and limits, and identify
a passage to challenge? Distinguish presentation defects from source gaps and
deliberately deferred decisions. Retain each question and its actual owner
without inventing substance. Then compare the expanded page with the exact
source for omissions, invented connections and changed status. Inspect both
print states where applicable. This existing reader-fit check adds no gate
or approval claim.

Human feedback and decisions stay in the existing conversation. Reading pages
contain no feedback form, comment collector, copy-feedback packet, approval
widget, submission path, bookmark or execution controls. Native links and
disclosures support reading. An HTML page never creates or records approval.

The optional standard-library [helper](scripts/render.py) generates **consoles**
from UTF-8 JSON and offers `check_reading_html` for directly composed files. Its
module documentation describes the interfaces. The checker is read-only: it
checks source binding, paths, basic HTML safety and scoped table headers. It does
not establish source truth, completeness, semantic fidelity, print readability,
independent acceptance or human approval. Compare the complete page with its
source and inspect the actual rendering separately. Do not treat PASS as those
judgments. The legacy `mode: review` summary/feedback route is retired and rejects
new calls with migration guidance.

## Check what may happen next

Name the action, target version and person who may take it. Check the original decisions and evidence.
Before presenting an action as available, use the operator schema's `action_consistency` rule.
The example shows the structured declarations used by the optional `scripts/workflow_actions.py` helper.
Its result checks the record for contradictions. It cannot authenticate a receipt. A saved bookmark
or older console can help recover the place where work stopped. Recheck the underlying authority.
For example, while approval of Prompt 00 is outstanding, an authorised correction to its source map
can proceed. Prompt 01 must wait. A pause of the whole assignment stops work on both.

## Preserve console operation

Start from [the complete console example](examples/console.json) and replace its
illustrative records with the exact approved task. Supply the operative procedure
in each stage's `prompt`; the helper assembles the full copyable packet from the
effective instructions, inputs, controls, output, checks, repair route and handoff.
Keep complete prompts and accepted transfer artifacts separate from reading views.

For a full-chain console, optional stage `reading_views` lists can link several
actual companions using ordinary label/path/availability records. Omit or use an
empty list when none exists or HTML remains pending; record the specific outstanding
obligation in the existing chat/record. This never blocks console generation.
Shorter workflows omit this list or use an empty list. The old `review_page`
field is rejected explicitly rather than silently dropping it.

Console bookmark import/export remains an unverified recovery aid and cannot
change current prompts, readiness, gates or authority. Keep visible manual-copy
paths when JavaScript or downloads are unavailable. A fresh-chat transfer always
carries complete applicable instructions and accepted inputs; HTML is insufficient.

## Portable delivery

Use the requested document's language unless the user names another interface
language. Localize human labels and explanatory content, declare HTML language
and direction, and preserve exact filenames, quotations, numbers, dates, source
identities and operative commands. Translate internal labels into their recorded
meaning without promoting proposed, unknown or unverified material into verified
evidence, accepted work or official position.
The console helper's fixed copy supports English (`en` and English regional tags)
only. Compose an equivalent localized console directly when needed.

In Lean, resolve this skill and its complete references/assets through their
canonical-source headings in `05_SKILLS_AND_CONTRACTS.md`; resolve the schema in
`04_MODULES_SCHEMAS_AND_PRESETS.md`. Python, global Visual Explainer, wiki and
skill discovery are optional. Directly compose complete self-contained HTML
using the packaged guidance and embedded styles. If attachments are unavailable,
return the complete save-as-HTML source and mark saving/opening unconfirmed.

Check source fidelity, confinement and links, then desktop/narrow/zoom/keyboard,
offline/no-script reading and print where tools permit. Inspect table header
associations, substantive table bodies and long contents lists, not only the
opening viewport. Inspect actual assistive-technology behavior; report unavailable checks
precisely. For consoles also check bookmarks and manual copying. Separate
mechanical results, expert comprehension and fidelity review, browser observation
and human approval.

See [UPSTREAM_NOTICES.md](UPSTREAM_NOTICES.md) and [LICENSE](LICENSE) for the
portable Visual Explainer adaptation and retained MIT notice.
