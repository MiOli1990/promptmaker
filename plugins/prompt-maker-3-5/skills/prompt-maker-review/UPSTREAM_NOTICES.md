# Visual Explainer adaptation

This Prompt Maker capability adapts the human-review mode of Nico Bailon's
[Visual Explainer](https://github.com/nicobailon/visual-explainer/tree/7163c3e10660912e0b89e1af465db9f387282b88),
version 0.11.0 at commit `7163c3e10660912e0b89e1af465db9f387282b88`.
The local prepared adaptation is `miguel-human-review-1`, received and installed
on 29 September 2026. The upstream MIT notice is retained in `LICENSE`.

Prompt Maker packages the applicable human-review guidance and its own portable
renderer/assets. The general upstream slide, theme, viewer and diagram-library
workflows are not dependencies. Source artifacts remain authoritative, unlike
the general Visual Explainer mode that can treat its HTML as the primary output.

The local adaptation was informed by a saved Alex Prompter post
(`https://x.com/alex_prompter/status/2053089358018941272`) describing HTML review
and copying feedback, and the Anthropic HTML effectiveness examples. The saved
post quoted a Thariq article whose complete text was not independently retrieved
in that setup; no claim here relies on unseen wording. These are provenance for
the transferred design idea, not factual or institutional evidence for user work.

The console's action-first teaching patterns and appearance derive from the
Prompt Maker Beginner Guide R8 planning snapshot, SHA-256
`b3c4cb874e9a680539c06d5bd860f2b44d69cb377af744064c4d7c8588e49418`.
That candidate's teaching was bound to 3.7.1; reused instructions were reconciled
with the current Prompt Maker method. The guide is a presentation/teaching source,
not method authority, and it is not bundled as a dependency. No exercises or
guide-reader engine are included. Review timing and authority controls come from
the operator's instructions and Prompt Maker's canonical lifecycle owners.

The 3.8.1 correction implements Miguel's clarified purpose: complete same-name
HTML reading views of full-chain intermediate working files. It carries the
upstream source-aware representation, semantic HTML, typography, responsive and
accessible reading guidance in references/reading-views.md and assets/reading.css.
The earlier stage-summary/feedback route is retired. All human feedback and
decisions remain in the conversation; the earlier copied-feedback idea above is
historical design provenance, not a current requirement. This adaptation keeps
working MD/YAML and accepted handoffs authoritative, uses static offline HTML,
and requires no global Visual Explainer installation or remote libraries.
