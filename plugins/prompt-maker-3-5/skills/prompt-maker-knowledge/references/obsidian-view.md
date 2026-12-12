# View a Prompt Maker wiki in Obsidian

Obsidian is the preferred optional human viewer for a Prompt Maker wiki. Open
the exact existing wiki folder as an Obsidian vault. The UTF-8 Markdown notes
and their OKF YAML frontmatter remain the wiki; there is no conversion, import,
mirror, generated reader, or second authoritative copy.

This viewer supports the work. Prompt Maker's purpose remains ministry-ready
documents produced through the applicable source, analysis, editorial,
approval, and QA stages.

If Obsidian is unavailable or the user prefers ordinary files, use the plain-file
fallback in `wiki-commands.md`. Do not send the user through vault setup merely
to view Markdown, and do not claim that the fallback provides an Obsidian graph.

## Open the existing folder

In Obsidian's vault chooser, select **Open folder as vault**, choose the exact
resolved wiki root, and open it. Do not choose **Create new vault** for an
existing Prompt Maker wiki and do not copy its notes into a new vault. Obsidian
defines a vault as a local folder and explicitly supports opening an existing
folder: [Create a vault](https://obsidian.md/help/vault).

Prompt Maker may prepare a read-only, percent-encoded `obsidian://open` URI for
an already registered vault or note, or `obsidian://choose-vault` when the
folder still needs to be registered. URI creation never uses Obsidian's `new`,
`append`, `prepend`, `content`, or `overwrite` parameters. See
[Obsidian URI](https://obsidian.md/help/uri).

Opening a URI is an attempt to ask the local application to show a vault or
note. A prepared URI, process launch, or successful return code does not prove
that Obsidian registered the intended vault, displayed the intended note, or
completed visual review. Verify the selected folder and visible note when that
claim matters.

## Use native views

Use Obsidian's core File explorer, Search, Backlinks, Graph view, and Local Graph
to browse the same notes. Graph lines represent internal Markdown links. They
do not prove causation, evidential support, truth, approval, or current source
validity. Global Graph shows the vault; Local Graph focuses on notes connected
to the active note and supports a configurable depth. See
[Graph view](https://obsidian.md/help/plugins/graph).

Obsidian Search and Prompt Maker's `wiki search` serve different interactions.
The first is a human interface inside the open vault. The second is an agent
request that returns bounded matches, versions, locators, and gaps under the
knowledge contract. Neither makes a note authoritative or current by itself.

## Preserve OKF metadata

Prompt Maker notes may contain nested YAML mappings for `generated`, `sources`,
source preservation, reuse, confidentiality, and approval. Obsidian does not
currently support nested properties in its visual property editor and
recommends Source mode for viewing them. Use Source mode, or set **Properties in
document** to **Source**, whenever the complete metadata matters. See
[Properties](https://obsidian.md/help/properties).

Do not flatten, rename, coerce, reorder, or discard nested OKF metadata to make
it fit the visual property editor. Unknown OKF keys and types remain valid.
Reading view can be useful for prose and links; Source mode is the reliable view
of the complete frontmatter.

## Obsidian application metadata

Obsidian may create a `.obsidian` directory for local application settings.
Treat it as viewer configuration, not as a learned note, source, wiki index,
task record, or proposal payload. Do not add it to knowledge indexes or update
logs. Do not copy it into Prompt Maker releases or use its contents as task,
source, approval, or execution authority.

Do not automatically install community plugins, enable Sync, publish the vault,
or change application settings. Those are separate user choices with separate
privacy and execution consequences. Core Obsidian browsing does not require
them.

## Writes and approval boundaries

Obsidian is capable of editing the Markdown files. A human edit made through
Obsidian is an external filesystem change from Prompt Maker's perspective.
Prompt Maker cannot govern, approve, validate, or claim completion of a native
GUI write. Re-read the affected note and recompute its baseline before later
Prompt Maker work.

Any external change to a file named in a pending `knowledge_capture_proposal.md`
invalidates that proposal's baseline. Stop and prepare a new exact proposal and
approval instruction; do not merge or replay the stale payload. Prompt Maker's
own `wiki index` and `wiki update` requests still require the proposal-specific
`APPROVE WIKI UPDATE <proposal_id> <hash_prefix>` gate before any semantic wiki
write.

## Prompt Maker helper and Obsidian CLI

When Python is available, `knowledge_tools.py obsidian` can validate the selected
root and prepare only a non-writing Obsidian URI. Its exact usage and truthful
result states are documented in `operations.md`. Prompt Maker's `wiki show`,
`wiki search`, `wiki read`, `wiki index`, `wiki update`, and `wiki check` labels
are agent requests. They are not Obsidian CLI commands and do not require the
Obsidian CLI to read the Markdown files.

Obsidian's native CLI is an optional, separate interface. Official instructions
currently require the Obsidian 1.12.7 or later installer and enabling
**Settings → General → Command line interface**. Do not install, enable, or use
it implicitly for Prompt Maker work. See [Obsidian CLI](https://obsidian.md/help/cli).

## Quartz remains separate

`quartz-view.md` records a researched optional static-site route. It is not an
installed or functioning adapter in this release, and Obsidian does not depend
on it. Never substitute Quartz silently, publish a private wiki, or describe a
reviewed checkout as a working integration.
