# Source preservation and traceability

Preserve every source actually used by a Prompt Maker task, including tasking
material, source documents, webpages, data, supplied text, and audiovisual
evidence. A wiki summary, remembered claim, citation URL, or current chat upload
alone is not a preservation record. This requirement applies in every Adapter,
including Lean without a wiki.

## What counts as preserved

- Keep an intact retrievable copy of a source file or the exact source version
  in an already durable, accessible archive. Verify its identity; do not create
  another copy when the existing preserved version is sufficient.
- For web material, retain the captured source content actually consulted, its
  original URL, and retrieval date. Keep the source content distinct from a
  generated summary. Record any missing pages, attachments, or dynamic content.
- A **preserved transcript counts for audio or video**. Keep its original media
  link or supplied-file identity, transcript origin/method, coverage, and
  timestamps or other passage locators where available. Identify automatic
  transcription, corrections, omissions, and uncertainty. Do not require a
  separate original media copy merely because a transcript was used.
- A transcript supports the content it records. If a conclusion depends on a
  visual, nonverbal, or inaudible feature the transcript does not preserve,
  retain the relevant source evidence or leave that conclusion unsupported.
  Partial coverage must never be reported as a complete-source review.
- Preserve supplied source text in its supplied form, with its origin and scope.
  A corrected transcript or extraction is a new version linked to its predecessor;
  do not silently overwrite the earlier capture.

Preservation establishes retrievability and version identity. It does not prove
the truth of a source, the accuracy of a transcript, completeness of a review,
or current institutional authority. Those checks remain with their existing
owners.

## Scoped access, inspection and retention

Record access permission and retention permission separately for the identified
work, exact copy and intended use. An open catalogue entry, working subscription,
saved login or successful download establishes neither the permitted use nor
authority for copying, uploading or redistribution. Existing task authorisation
continues within its scope; do not ask for it again merely because another
permitted retrieval route is needed. A task may expressly authorise access to
identified works through Anna's Archive. Preserve that specific authority and
verify the work and edition; never turn it into a presumption of rights for
other users or other works, automatic circumvention, or onward-sharing rights.

Preserve the actual consulted representation. Record whether it was metadata,
an abstract, specified relevant passages, or the full text, together with the
reader, date and copy identity. An empty response, paywall page or different
edition must not receive the status of an inspected required text. A saved
abstract preserves the abstract only. Verify pagination against the consulted
edition, including translator and chapter where relevant. Check corrections,
withdrawals and retractions, with the source and date of that check. No status
flag alone proves that no update exists.

Preservation applies only to material whose retention is permitted. The narrow
local-copy authority below is bounded by these access and retention terms. If
viewing is permitted but keeping a copy is uncertain or forbidden, do not
silently copy, upload, substitute an edition or claim complete preservation.
Use an already authorised durable accessible version or a permitted manual
handover if it meets the exact-version requirement. Otherwise record the
precise gap as `missing_or_incomplete`, withhold dependent acceptance and
continue independent authorised work. Ask only for a consequential missing
permission, source or scope decision. Keep this within the existing source/QA
gate.

## Store and record

Use the explicitly designated permitted source archive, an established durable
task archive, or the known task workspace at `.prompt-maker/sources`. Retain
raw material separately from derivative wiki notes. Keep originals and source
transcripts intact; de-identification applies to derivative notes and public
outputs, not destructive edits to preserved evidence. Restrict access where the
source requires it. Do not put live evidence in generated packages, plugin
installations, caches, or public publishing/sync destinations.

At source acquisition, preserve the material needed for use and record its
traceability. The source-preservation requirement authorizes this narrow local
copy and preservation receipt for supplied or otherwise authorized material;
it authorizes neither new research scope nor semantic wiki changes. This may
occur during Understand before freeze: it is an evidence copy, not synthesis,
task authority, a learned note, or a new workflow stage. Never modify the
original or replace an existing preserved version. Copying bytes and recording
provenance creates no substantive wiki-write approval.

Carry the following information in the existing source map or handoff, or link
to the preservation receipt that supplies it:

- stable source identity and original file name, URL, or supplied-text origin;
- exact preserved locator and source version, with SHA-256 and byte length when
  tools can measure them;
- representation: original file, web snapshot, transcript, supplied text, or data
  export; preserve the relationship to the original source;
- capture/retrieval date and publication or observation period where relevant;
- coverage and page, section, table, row, or timestamp locators used by claims;
- transcript/extraction method, corrections, and unresolved gaps when applicable;
- confidentiality, retention location, and who or what verified preservation;
- task-scoped access route, authority reference and permitted uses, separate
  from retention authority, retention scope/term and disclosure restrictions;
- exact consulted edition/copy, inspection extent, reader and inspection date;
- for academic work, bibliographic identifier, edition/translator where relevant,
  correction or retraction check and its evidence, and related study/sample
  identities needed to avoid counting the same finding twice;
- preservation state: `verified_local`, `operator_confirmed_external`,
  `returned_bundle_unconfirmed`, or `missing_or_incomplete`.

Source facts and inferences in wiki notes must remain traceable through their
source records to this preserved evidence. A changing live URL is not a
substitute for the captured version. When using an older wiki note, check its
preserved sources and repair missing provenance through the existing owner
before claiming complete, source-grounded reuse.

## Tools and manual operation

When Python is available in Plugin, the knowledge skill's
`scripts/knowledge_tools.py` provides immutable local source preservation,
receipt verification, exact reads, and bounded text search. Read its operations
reference before using it. It does not fetch sources, validate their truth,
write semantic wiki notes, install services, or commit/push anything.
Its byte receipt leaves traceability review pending. The source owner checks
origin, acquisition date, coverage, claim locators, transcript method and gaps,
and retention against the actual material, then records who checked them.
Mark `verified_local` only after both the byte check and this provenance review;
a representation label or checksum alone cannot establish complete preservation.

Otherwise use available file tools or the user's source bundle with the same
preservation and traceability requirements. In ordinary ChatGPT/Lean, keep
source files or transcripts with the handoff and identify the user's retained
copies. An explicit operator confirmation may establish external preservation;
label it as operator-confirmed, not mechanically verified. A returned download
bundle stays unconfirmed until saved. Ask only for consequential missing
preservation information, without starting wiki setup or a new interview.

If preservation is unavailable or incomplete, identify the affected source and
coverage. Continue independent authorized work, but do not mark dependent
source-grounded work, reusable capture, or final delivery complete until the
required source is preserved and traceable. Use the existing source/QA gate;
do not create a second approval system or claim that a summary meets it.
