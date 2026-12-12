# Local knowledge and source tools

Use these tools only for the current authorized source archive or wiki root.
The full source-preservation owner is `../../../runtime/source-preservation.md`;
the semantic knowledge owner remains `okf-contract.md`. These tools do not
replace source reading, truth checks, OKF validation, or proposal approval.

Plugin includes `../scripts/knowledge_tools.py`. It uses Python 3.11+
and the standard library. First check available tools; do not install a runtime
as an implicit task action. Use available file tools when Python is absent.
Lean retains the manual source-bundle route and does not require this script,
Python, or wiki setup. Paths below are illustrative, not literal destinations.

## Preserve a source

Before the mutating command, resolve the archive from an explicit permitted
location, an established durable task archive, or the known task workspace's
`.prompt-maker/sources`. Verify its resolved location and access restrictions
against the current task. Do not select a live wiki, release, plugin tree,
cache, or public/sync destination. The helper rejects recognizable package,
plugin, cache, and distribution trees; that check cannot detect every public
folder or establish user authorization. This preflight is the calling agent's
responsibility and reuses existing authorization without a new approval prompt.

Use an already durable exact source version when sufficient. Otherwise acquire
the authorized source through available tools, then preserve it in the permitted
task archive. The helper does not download webpages or transcribe media.

Prepare a JSON metadata file outside the live wiki. For a video transcript:

```json
{
  "source_id": "youth-hearing-01",
  "origin": "https://example.org/original-hearing",
  "representation": "transcript",
  "coverage": "Full supplied transcript; verify any omissions against its origin",
  "method": "Official supplied transcript; no agent corrections",
  "language": "en",
  "claim_locators": ["00:12:10-00:13:25"],
  "gaps": ["Visual evidence is not retained by the transcript"],
  "confidentiality": "public"
}
```

Replace every example value with observed information. Do not fabricate timecodes,
full coverage, transcript accuracy, or an official origin. Timestamp locators
are preferred when available; headings, paragraphs, or transcript line numbers
also work. A preserved transcript counts without a separate media copy. A
summary alone does not. State partial coverage explicitly.

```text
python knowledge_tools.py preserve /task/transcript.txt --archive-root /task/.prompt-maker/sources --metadata /task/source-metadata.json
python knowledge_tools.py verify --archive-root /task/.prompt-maker/sources
```

`preserve` accepts `original_file`, `web_snapshot`, `transcript`, `supplied_text`,
or `data_export`. It requires identity, origin, representation, coverage, method,
and confidentiality. Add acquisition date when different from capture time,
publication period, locators, gaps, and transcript provenance as needed. Optional
`expected_sha256` checks the acquired file against a known exact version.

It copies bytes to `objects/<sha256>` and writes a separate
content-addressed JSON receipt in `records/`. Existing identical objects are
reused. New source versions receive new objects; old versions are never
overwritten. Source and destination hashes are checked after copying. Receipts
include the input locator, retained locator, bytes, hash, supplied metadata,
and capture time. Original filename/format stays in the receipt's input locator
and metadata. Checked temporary files are published without overwriting prior
objects; a filesystem supporting hard links is required for this helper. On
an unsupported filesystem, use available file tools with equivalent checks.
Receipt verification detects changed or missing objects and edited receipts.
It does not enforce filesystem write protection or prove that
the agent registered every source used; compare the task's source inventory too.
The helper reports `byte_verification: passed` with traceability review still
required. The source owner must verify metadata against the actual source and
complete any missing original identity, acquisition date, passage locators,
coverage, method, gaps, confidentiality, and verifier record. For transcripts,
check whether it is official/supplied/automatic, language, completeness or
partial scope, corrections and omissions. Only that combined review may mark
the source `verified_local` in the task record. Metadata labels and checksums
cannot prove that a file is a transcript rather than a mislabeled summary.

If capture fails, report the error and any partial file shown by inspection;
do not claim a valid receipt or overwrite retained content to hide the failure.
Run against a trusted local archive without concurrent filesystem changes. The
helper rejects existing symlinks and Windows junction/reparse components; it is
not a sandbox for hostile concurrent processes. No remote replication or backup
is created. Do not put confidential evidence in a public/synced destination.

## Retrieve without writing

Read the accessible root/category index first. Use bounded search when the
index is absent or does not locate the relevant notes, then read the few useful
results in full:

```text
python knowledge_tools.py search --root /task/.prompt-maker/knowledge "youth participation"
python knowledge_tools.py read --root /task/.prompt-maker/knowledge lenses/youth.md
python knowledge_tools.py search --wiki policy --registry /task/.prompt-maker/wikis.json "youth participation"
```

Search tokenizes Unicode text and ranks lexical matches using BM25, a standard
word-frequency scoring method. It searches paths and complete Markdown,
including nested YAML metadata without rewriting or restricting its format.
It reports note paths, exact file hashes, and the match type. Body matches have
one-based line locators and short snippets. Filename-only matches have
`match_type: path_only`, with `line` and `snippet` set to `null`; a matching
filename does not establish a matching passage.
This is discovery, not semantic search, proof of relevance, or source validation.
Read the selected note and follow its Markdown source links before adoption.

Default bounds are 500 Markdown files, 1 MB per file, and five returned hits.
Application metadata, dependencies, and generated directories (`.obsidian`,
`.git`, `node_modules`, `__pycache__`, `.cache`, `cache`, `caches`, `dist`,
`build`, and `out`, including case variants) are excluded from wiki content.
The same exclusion applies to direct wiki reads, note-opening paths, and source
archive destinations. These excluded directories are outside the search scope;
they are not missing-note gaps. Metadata inputs are limited to 256 KB; registry
and receipt reads to 1 MB each. Linked or oversized JSON inputs are rejected.
`--max-files`, `--max-bytes`, and `--limit` may be set deliberately. Narrow the
root or query when useful. Unreadable, oversized, linked, and omitted content
is reported as a search gap; absence of hits with gaps does not establish that
no relevant note exists. `read` returns the complete UTF-8 text or an error,
never an unlabeled truncation. Sources or artifacts outside the wiki must be
read through their separately authorized root or available file tools.

Neither command creates an index, query log, timestamp update, or other file.
Use either an exact `--root` or `--wiki <id>` with the explicit `--registry`
from `wiki-selection.md`. The helper resolves the alias read-only and never
grants source-use or write permission from the registry's contents.
No command installs packages, starts a server, runs Git, or contacts a network.

## Open the exact wiki in Obsidian

For an explicit `wiki show` request, first read `obsidian-view.md`. Obsidian is
the preferred optional human viewer of the same Markdown folder. It is not a
generated reader or a second wiki.

The helper validates the selected root and returns JSON containing only a
percent-encoded, non-writing URI and a truthful state. Every path, wiki ID, note
name, and hexadecimal vault ID below is an example, not configured user state:

```text
python knowledge_tools.py obsidian --root /task/.prompt-maker/knowledge
python knowledge_tools.py obsidian --root /task/.prompt-maker/knowledge --note lenses/youth.md
python knowledge_tools.py obsidian --root /task/.prompt-maker/knowledge --vault-id 0123456789abcdef
python knowledge_tools.py obsidian --root /task/.prompt-maker/knowledge --vault-id 0123456789abcdef --note lenses/youth.md
python knowledge_tools.py obsidian --wiki policy --registry /task/.prompt-maker/wikis.json
```

Without `--note` or an exact registered `--vault-id`, it returns
`obsidian://choose-vault` with `open_existing_folder_as_vault_required`. The
operator then chooses **Open folder as vault** and selects the exact resolved
root. This does not convert or copy the notes. With `--note`, the helper confines
and verifies the relative note path before preparing `obsidian://open?path=...`.
With `--vault-id`, it accepts only the exact 16-character hexadecimal ID and
prepares `obsidian://open?vault=...`. With both `--vault-id` and `--note`, the
URI retains the exact vault ID and validated relative note as `vault=...&file=...`.
A note-only `path=` request lets Obsidian choose the containing registered vault;
use both arguments when exact vault selection matters. Resolve `--wiki` through
the explicit registry as described in `wiki-selection.md`.

The helper never invokes Obsidian and never uses `new`, `append`, `prepend`,
`content`, or `overwrite`. `open_link_prepared_registration_and_UI_not_verified`
means exactly that: the URI was prepared after local checks, but registered-vault
identity, application launch, visible note, and visual completion were not
verified. Any caller that opens the returned URI must preserve that distinction.

Prompt Maker's `wiki ...` labels are agent requests, not Obsidian CLI commands.
They do not require the Obsidian CLI to read or search Markdown files. Obsidian's
own CLI is optional and separate; official documentation currently requires the
1.12.7 or later installer and explicit enablement under **Settings → General →
Command line interface**. Do not install or enable it implicitly.

Obsidian may create `.obsidian` application metadata in the selected folder.
Do not treat it as a learned note, source, index, log, approval, or proposal
mutation. Do not install community plugins, enable Sync, publish, or change app
configuration as part of `wiki show`. A native Obsidian edit is an external
filesystem change. Recheck the affected file before later Prompt Maker work and
invalidate any pending proposal whose baseline named that file.

## Compile and maintain under the existing workflow

Use preserved material to prepare source-grounded notes. Read long sources
sequentially with a coverage record; identify overlap before creating a duplicate.
Keep contradictory findings linked to both sources, with scope and uncertainty.
For a maintenance request, inspect selected stale or conflicting notes, broken
source paths, and changed source versions; propose only justified repairs.
Do not mine private reasoning, unrelated conversations, or persistent memory.

Any substantive note, index, backlink, or log change still requires the exact
hash-bound proposal in `okf-contract.md`. The helper intentionally has no wiki
write/apply command: use the existing reviewed transaction and available file
tools, with baseline checks and post-write validation. A query needs no log
entry. Capturing source evidence is not permission to synthesize or persist a
wiki note, run a saved workflow, create agents, or synchronize a repository.

For design provenance and excluded Tome behaviors, see `tome-attribution.md`.
