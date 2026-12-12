# Wiki commands and Obsidian view

These are short requests to the Prompt Maker agent, not native slash commands,
installed shell commands, or buttons that can approve their own writes. Plain
language equivalents work too. Recognize the requested action without restarting
Understand or making the user configure the architecture of a known wiki.
For `--wiki <id>`, multiple roots, alias registration, or a wiki already approved
as a task source, also read `wiki-selection.md`. Autonomous workflow searches
use the same commands and approved source scope as direct Codex requests.

| Request | Agent action | Completion |
| --- | --- | --- |
| `wiki show` | Resolve the existing wiki and show it using the optional Obsidian route or the plain-file fallback below. | The exact wiki index or bounded note listing is available through file/Markdown tools, or its Obsidian view is verified or accurately reported as pending registration; notes unchanged. |
| `wiki search <question or words>` | Search selectively, then identify relevant notes and their limits. | Useful matches with exact note locators and versions, or truthful gaps. |
| `wiki read <note or topic>` | Read the full selected note, expose its source trail and explain relevance, freshness, and gaps. | Source-grounded explanation; no implicit rewrite. |
| `wiki index <file, URL, transcript, or accepted asset>` | Preserve the source, read its stated scope, identify overlap, and prepare useful source-linked additions or merges. | Reviewable exact proposal; insertion completes only after proposal-specific approval and validation. |
| `wiki update <note> <requested change>` | Read the exact existing version and source evidence, then prepare the smallest justified update and affected links/index/log. | Reviewable exact proposal; the approved update is applied and checked before claiming completion. |
| `wiki check` | Inspect wiki/source health within the named scope: missing links or evidence, stale notes, contradictory findings, and duplicates. | Findings and useful repair recommendations; no automatic repair. |
| `wiki register <id> at <root>` | Record an explicitly designated alias outside the wiki under `wiki-selection.md`. | Checked root mapping; no wiki creation or source-use approval implied. |

For indexing, infer useful note types from the user's purpose and the source:
for example a Gen Z participation lens, research package, workflow, or accepted
output catalogue. Give source-by-source summaries, preserve disagreements and
limits, and retain original evidence or a transcript separately. A source summary
is a derivative note, never the preserved source itself. Preserve supplied
evidence immediately within the source owner; do not invent a full review of
unread portions. Add one source page or link to an existing record when useful,
not a mandatory extra note for every file regardless of reuse value.

Index and update follow `okf-contract.md` for the canonical payload, exact
baseline hashes, all affected files, source/retention checks, and the instruction
`APPROVE WIKI UPDATE <proposal_id> <hash_prefix>`. A bare request to index or update
prepares the result for that gate; it does not claim a completed write. If an
approved knowledge stage already supplies the request, reuse its scope and
accepted evidence. Never insert or reorder a stage in an approved chain.

## View without Obsidian

When Obsidian is unavailable or declined, show the exact resolved wiki folder
and its existing readable index with usable file links through available tools.
If no index exists, show a bounded listing of relevant Markdown notes and offer
`wiki read` for a selected note. Report missing access or incomplete coverage;
never imply that an inaccessible folder was inspected. In a manual environment,
use only the supplied files and explain which folder or file the user can open.
This is read-only presentation: no installation, generated viewer, duplicate
wiki, new index, or Lean lifecycle opt-in. It counts as `wiki show` completion
when the selected content or truthful file-opening instructions are supplied.

## Obsidian view

Obsidian is the preferred optional human viewer. Open the exact existing OKF
Markdown folder as a vault; do not convert, import, copy, or generate a second
wiki. Read `obsidian-view.md` before preparing or opening the view and use the
read-only URI helper in `operations.md` when it is available. The helper may
prepare an encoded `open` URI for an already registered vault or note, or the
vault chooser when the folder needs to be registered. It never uses URI actions
or parameters that create, append, prepend, or overwrite notes.

Use Obsidian's native File explorer, Search, Backlinks, Graph, and Local Graph.
Graph edges represent actual internal Markdown links, not inferred causal or
evidential relationships. Sources remain identified references; their content
is not silently included or fetched. Use Source mode to inspect the complete OKF
frontmatter because Obsidian's visual property editor does not support nested
properties. Never flatten Prompt Maker metadata for the viewer.

An `obsidian://` URI is an open request to a local application. Preparing or
launching it does not prove that the intended vault was registered, the note was
displayed, or visual review completed. Report the exact root and helper state,
and verify the visible result when completion of that UI action matters. The
view does not provide live synchronization, source validation, institutional
authority, or wiki-write approval.

Obsidian may store `.obsidian` application metadata in the vault. Keep it
separate from learned notes, indexes, sources, logs, and proposal payloads. Do
not automatically install community plugins, enable Sync, publish the vault, or
change application settings. A human edit in Obsidian is an external filesystem
change. It invalidates any pending proposal baseline for an affected file;
Prompt Maker must re-read and issue a new proposal instead of claiming or
governing the native GUI write.

`--viewer quartz` remains an explicit optional route described in
`quartz-view.md`. It is researched but is not an installed or functioning
adapter in this release. Never substitute it for Obsidian or describe its
reviewed checkout as a working integration.

Lean keeps its no-wiki default: `wiki show` does not silently enable full
lifecycle integration. For an explicit one-off request with supplied wiki
files, operate only on those files and preserve the source and approval
controls. Explicit one-off index/update requests targeting a live wiki need the
exact named destination and normal proposal-bound approval; they do not
authorize future automatic retrieval or capture prompts. Ask about full
lifecycle opt-in only when that persistent integration is itself requested or
needed for the outcome.

## Examples

```text
wiki show
wiki search youth participation and representation
wiki read lenses/gen-z-participation.md
wiki index this hearing transcript into a reusable participation lens
wiki update lenses/gen-z-participation.md using this newer evaluation
wiki check the sources behind our youth participation notes
```

Natural equivalents include "Show my wiki", "Save this lens for future work",
"What do we already know about participation?", and "Update this note with the
new evidence". Resolve ambiguous note identity from the index and known context;
ask only if multiple materially different targets remain.
