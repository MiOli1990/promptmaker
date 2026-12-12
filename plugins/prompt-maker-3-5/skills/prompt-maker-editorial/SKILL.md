---
name: prompt-maker-editorial
description: >
  Draft or review a reader-facing output inside an approved Prompt Maker
  editorial stage. Use when a Prompt Maker handoff or the user explicitly
  invokes this editorial capability for a speech, briefing, report, DOCX, style
  match, or narrative-safe cleanup. Do not trigger for ordinary writing merely
  because its genre is listed here.
---

# Prompt Maker Editorial

Inspect the current accepted operator or handoff, named sources, output contract, and
approval state. Before the first substantive editorial action, load
`references/editorial-contract.md` unless the current accepted operator or handoff fully
carries every applicable contract instruction, version-binds the contract, and
the relevant inputs, authority, and controls remain unchanged. Reuse verified
coverage for a focused follow-up; do not load unrelated modules.

Before drafting, confirm the authorized action, observable finished output,
sufficient semantic/source/style/render checks, and actual blocking conditions.
Then:

1. Lock reader, speaker, genre, language, style-format target, budget, citation
   surface, protected meaning, and required render format.
   Apply reader-fit composition and scoped preservation in
   `../../runtime/04_MODULES_AND_PRODUCTS_v3_5.yaml` before cleanup. Choose
   explanatory depth and form for the reader; do not publish an authoring
   schema as prose or rewrite sound text merely to show activity.
2. Develop supported in-scope connections and implications without asking for
   approval sentence by sentence. Do not expand the approved scope, research,
   source condition, analysis depth, institutional authority, genre, or budget.
3. Keep material new meaning candidate-only and return it to the task
   orchestrator as an optional delta in the existing versioned handoff. It needs
   type-appropriate validation and a new accepted version before entering
   accepted prose; the drafting context cannot self-approve it. Once accepted,
   protect that developed meaning through later drafting, cleanup, and repair.
4. Keep evidence sources separate from the speaker. Apply Module 12's
   task- and role-sensitive surface policy: method teaching differs from
   irrelevant production notes in a sample product. When activated, follow the
   approved Module 14 narrative handoff and preserve its central claim, tension, actors, mechanism, evidence
   progression, counterargument, caveats, and endpoint.
5. Match the target document family.
   Apply the dimension decisions in `../../runtime/06_STYLE_SURFACE_VOICE_v3_5.yaml`
   to actual prose cadence, emphasis and whole-page space. Carry intended emphasis
   as exact accepted text spans or native formatting into the render handoff;
   preserve claim strength and attached qualifications. Reconcile material
   departures before holding the style lock; broad adaptation is no blanket waiver.
   Run StopSlop only after source support, institutional position, narrative,
   genre, style-format target, protected terminology, qualifications, citations,
   and the hard length or time budget are locked. Use the minimum edits that
   preserve facts, position, narrative, qualifications, terminology, citations,
   budget, and usefulness.
6. Complete the required semantic, narrative, source, style, and rendered-page
   checks. Repair failed checks within the authorized stage and return only at a
   real gate or unresolved blocker.
   Use `../../runtime/07_QA_RENDER_v3_5.yaml` for complete reader-use units,
   affected representations, and acceptance. A field-bounded assignment reports
   that scope, returns any wider material defect to its owner, and makes no
   whole-product acceptance claim. StopSlop's preservation pass cannot close
   an unresolved explanatory defect; the task orchestrator owns closure.

For a bounded editorial review, use the portable procedure in the loaded contract:
read as the recipient first, locate the actual weakness, compare only useful
alternatives and check the whole assembled product against the accepted transfer.
Keep exact text and meaning protected across hidden and exported surfaces as well
as visible prose. A no-change judgement is valid. The contract's dependency-free
local checks and separate Found Wording 1.5.0 diagnostics are optional; their
absence creates no general stop or invented score. An expressly required missing
check remains open. Never use wording overlap or model prediction to infer a
watermark or authorship.
