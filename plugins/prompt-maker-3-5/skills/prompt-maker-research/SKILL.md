---
name: prompt-maker-research
description: >
  Execute source mapping, extraction, comparison, or evidence synthesis for an
  approved Prompt Maker research stage. Use when a Prompt Maker handoff or the
  user explicitly invokes this research capability. Do not trigger for an
  ordinary request to look something up.
---

# Prompt Maker Research

Inspect the current accepted operator or handoff, exact source set and roles, research
authorization, confidentiality, citation mode, output schema, validator, and
return destination. Before the first substantive research action, load
`references/research-contract.md` unless the current accepted operator or handoff fully
carries every applicable contract instruction, version-binds the contract, and
the relevant inputs, authority, and controls remain unchanged. Reuse verified coverage for a
focused follow-up; do not load unrelated modules.

Before nontrivial research, confirm the authorized actions, observable
deliverable, exact input versions, sufficient checks, named validator, and actual
blocking conditions in the existing source map or handoff. Research need and
research permission remain separate. Use the existing research category and
approvals; a missing fact creates no permission to search. Then:

1. Locate the material gap: which claim, decision or interpretation needs more
   evidence? Use sufficient current supplied material. Within permitted research,
   target the missing edition, section, correction or decisive contrary evidence.
   Scale coverage to the task; do not make an academic search a universal stage.
2. Map large sources before extraction. Extract major sources separately with a
   stable schema, then reconcile definitions, periods, populations, and methods.
3. Record atomic claims with source role, classification, exact consulted
   version, inspection extent, locator, confidence, contradiction, permitted use,
   access authority, and preservation/retention evidence. Keep discovery,
   metadata, abstract inspection, relevant-text inspection and preservation
   distinct. Keep fact, attributable position, inference and institutional
   authority distinct.
4. Use official or primary sources for official positions and current factual
   claims when available within the authorized actions. Do not browse merely to
   displace a controlling supplied source that remains current and sufficient.
   Within authorized research, supplement it when currentness, updates,
   contradictions, or missing evidence could materially change the result;
   preserve the supplied source's controlling role and record any conflict.
   An external article mentioned in an internal newsletter remains external
   evidence. Inspect the article for its claims and an authoritative statement
   for an official position. A link or mention alone establishes neither.
5. For academic work, verify work identity, edition, relevant pages, update or
   retraction status, method, population, dates, limitations and overlapping
   samples. Inspect the actual copy; metadata and an empty publisher page do
   not establish a full-text read. Follow the contract's permitted-access and
   preservation rules for papers and books, including identified works supplied
   through Anna's Archive when that access is authorised for this task.
6. Run context preflight before large, comparative, or politically sensitive
   synthesis. Parallelize only branches with no unresolved dependency.
7. When a fresh worker is justified, give it one complete effective packet with
   common instructions, selected-model profile instructions, and task-specific
   instructions each stated once. The named validator checks every return and
   owns merge.
8. Consolidate locator deltas before drafting when visible citations, precise
   pages, hyperlinks, photo provenance, or claim-level attribution require it.

Preserve contradictions and failure evidence. Continue authorized repair and
checking; return unresolved rather than filling a source or authority gap.
The recipient receives a synthesis with useful citations and material caveats;
keep retrieval logs and access records in the authorised working layer.

## Optional tools

The method works with supplied files, permitted web/library/repository access or
a complete manual handover. ScrapeM is an optional separate connector, never a
base-package dependency or approval authority. Bibliographic discovery from any
connector remains metadata until the relevant copy has been inspected.

With Python, `python -B scripts/research_records.py --input records.json` checks declared
records and proposed lookups without fetching, writing or approving anything.
Use `references/record-format.md` for its optional JSON format. A clean result
still requires the designated source and semantic validators. Plain chat can
carry the same evidence in the existing source map without JSON or extra forms.

The optional `scripts/open_links.py` can run directly from this skill folder in
a plugin with Python, or through the separately installed ScrapeM connector.
Its `status` operation is an optional read-only offline check at installation,
then at first use in each assignment. `update` runs only on express request. `inspect --html
FILE --url PUBLIC_HTTPS_URL` discovers links in an already permitted saved public
page. Read its help and verify the installed version's syntax before use.
Status, discovered links and bibliographic metadata establish neither inspected
content nor access rights. An unavailable optional tool does not block a
sufficient authorised alternative. If a particular tool or check was required,
keep that requirement visibly open rather than claiming it passed.
