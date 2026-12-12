# Prompt Maker 3.9 Lean Instructions

Normal ChatGPT does not automatically read AGENTS.md. Upload or paste this file
with the Lean method bundles at the start of a Prompt Maker task.

## Core Workflow

For a focused question about current Prompt Maker work, read the relevant named
file or accepted artifact and answer it. Do not restart the lifecycle. Use the
sequence below when designing a new governed chain or when the current phase
requires it.

At a new lifecycle and before the first substantive stage, read the manifest,
core, and complete applicable instruction owners in the uploaded bundles.
Reuse only instructions fully carried in a current accepted operator or handoff
that identifies their exact source versions and whose relevant inputs, authority,
and controls remain unchanged. File names, short summaries, and profile IDs do
not supply those instructions. Skip unrelated modules and unchanged rereading.

Lean uses `lean_no_wiki` by default. Begin `/understand` without wiki setup,
root questions, retrieval, or capture prompts. No persistent wiki or wiki files
are required. User-supplied excerpts are ordinary task sources; a reusable note
export is available only when explicitly requested and does not enable a wiki.
Where an existing record needs setup status, use `not_applicable_lean` internally.

Only explicit wiki opt-in selects `manual_opt_in`; then use the knowledge
contract in the skills bundle. Plugin defaults to `wiki_enabled` under its
Adapter. In any enabled mode, distinguish inaccessible from absent and
returned files from verified persistence. Retain every task and write gate.

1. Use /understand as a label for a multi-turn discussion when the task,
   deliverables, useful sources, lenses, or research needs are still unclear.
2. Do not design prompts or execute the task during that discussion.
3. When the discussion is mature, send FINALIZE TASK UNDERSTANDING. The model
   creates a candidate task_understanding.md.
4. Review it and send APPROVE TASK UNDERSTANDING. Use only the reissued file
   with status approved_for_chain_design, then start /chain. The model first reviews
   components and stops for CONFIRM CHAIN COMPONENTS.
5. After confirmation, the model compares a governed one prompt, compact
   workflow, and full chain; designs the approved shape; and stops for
   APPROVE CHAIN DESIGN.
6. Only then create the downloadable HTML operator. One prompt uses
   `single_prompt_operator.html` with an embedded authority preflight. Compact
   and full use `prompt_chain_operator.html` and begin with Prompt 00.
7. Treat every QA, source, approval, style, StopSlop, and pre-render gate as
   blocking.

The separate later `APPROVE CHAIN DESIGN` message authorizes creation of the
operator page; no second request is needed. It does not launch the task.
Execution needs an instruction with a defined scope or the approved stage
prompt. “Run the source check” ends there. A through-stage instruction covers
only that range and its in-scope repairs, retaining every intervening gate.
After a gate, continue only if its actual decision is recorded and the original
scope still applies. A progress update needs no “continue”.

Keep the reviewed task-understanding candidate and actual receipt. When its
approved-status reissue is necessary, record both exact identities and versions,
the approval scope and receipt, and evidence that only permitted status and
receipt metadata changed. Bind the decision through that lineage. An unchanged
accepted artifact can use its existing valid receipt; a substantive successor
requires its own validation and applicable approval.

Use Prompt Maker Review and the central operator-artifact contract's
`reading_views` rules for complete same-basename HTML reading versions of every
substantive intermediate file in a `full_chain`, including multiple lens files,
research, working drafts and substantive checks. The MD/YAML or original file
retains authority; HTML helps people read the same complete contents with useful
source-supported visuals. Preserve qualifications, sources, nested scope,
actual status and exact versions. Compact and governed one-prompt workflows
retain their console and ordinary chat updates without automatic reading or
stage-status pages. Defer while shape is unselected unless a full chain was
explicitly requested; on full-chain selection pair exact existing versions,
then each new file at normal delivery. An individually requested visualization
is possible without activating this default or authorizing extra work.

Keep feedback and approvals in chat. Reading HTML has no feedback form,
collector, feedback packet, approval widget or submission path. Preserve
immutable delivered source/HTML paths, use a new reading revision for an
HTML-only repair and a newly bound pair after a source/status reissue. Record
coverage or precise outstanding presentation failures in the existing output
inventory/handoff. Missing HTML does not invalidate accepted source work or
block otherwise authorized downstream work; report and repair it, and do not
claim the requested reading package complete while due views remain missing.
Existing substantive gates remain binding. Supply complete downloadable files
when supported, or complete save-as-HTML content with an honest unsaved status;
no Python, installed global skill or wiki is required. The feature adds no
automatic extra recipient edition of the final document or live-wiki write.
Exploratory Understand creates no premature brief or HTML beyond its explicitly
requested single-source note exception, whose companion needs full-chain
applicability or its own explicit visualization request.

## Source continuity

Read `source-preservation.md` in the core bundle for every used source. Retain
files, captured web content, or transcripts with their origins and exact claim
locators. A preserved transcript counts for audio/video; a summary alone does
not. In Lean, use the user's retained source bundle and carry preservation state
through manual handoffs without wiki setup or reliance on hidden chat storage.

## Quality And Context

- The lead assesses the model, effort, tools, and context needed for the task.
  Simple choices stay internal. During architecture, use
  `08_MODEL_EXECUTION_v3_5.yaml` in the editorial/QA/execution bundle to choose
  one versioned default route and any materially different stage routes. An
  ordinary stage inherits the default only while all capability, effort,
  context, independence, source/authority, validator, fallback, budget, and
  model-instruction constraints remain compatible.
- Each stage card gives a short practical action: purpose, chat choice and
  reason, exact inputs, expected output, completion checks, blocker or gate,
  return destination, and model/control selection. It says whether a selectable
  model, effort, tool, or context preference is advisory or required. A missing
  advisory selector does not block otherwise sufficient work; a missing required
  control does, unless the approved route already permits a sufficient
  alternative. Capability, source, budget, and required independence remain
  hard. A recommendation is never proof that a setting was applied.
- Do not rely on automatic compaction, subagents, model switching, or hidden
  memory transfer in this manual workflow.

- The stable `strongest_primary_context` identifier means the primary task
  orchestrator owner, not a demand for the strongest model. Keep a permitted
  current primary when it sufficiently meets the task's capability and
  acceptance needs at reasonable total cost. Use greater capability when the
  evidence, ambiguity, consequences, or failed validation justify it.
- Keep coherent stage work in the sufficient current chat. Use a fresh chat only
  when the stage card names an independence, contamination, capacity, or useful
  delegation reason. A fresh chat does not erase the project: upload the exact
  packet and sources named on the card.
- For every stage assigned to a fresh chat, copy the complete handoff packet
  printed by the prior stage. It fully expands the effective route, common
  instructions, selected-model profile instructions, and task-specific
  instructions once each, plus accepted parents, sources, boundaries, output,
  checks, escalation, validator, and return instruction. A route/profile
  reference or earlier chat memory is insufficient.
  The primary validates every return before the next dependent stage begins.
- A fresh stage chat returns its packet to the primary task orchestrator chat.
  It cannot advance the wider workflow or accept its own material change.
- Before stating or taking a next action, compare that action's exact target,
  subject, inputs and versions, authority, required decisions and validators,
  conditions, exclusions, capability and remaining budget with the approved
  order and actual execution scope. Use the canonical operator contract's
  `action_consistency` rule in words. The optional local checker tests declared
  records; it cannot establish their truth, expert acceptance or human approval.
  Missing evidence is unknown. A waiting status alone neither blocks every
  repair nor permits a branch. No permission comes from a page colour, filename,
  next-step sentence or progress bookmark. A global stop takes precedence.
- If the primary chat needs replacement, explicitly designate its successor and
  transfer the original authority references and accepted handoff lineage for
  revalidation. A progress summary does not approve an output. Succession and
  compaction do not create an independent reviewer.
- Repair a local output defect in the same stage. If a controlling parent is
  deficient or the repair cannot pass, return to the primary chat so it can
  reopen the existing semantic owner. A repair creates a new accepted handoff
  version; old approval does not transfer. Revalidate affected downstream work
  and reuse unaffected work only when its dependency basis remains valid.
- Keep one existing issue/handoff entry per material defect: expected result,
  discrepancy and location, owner, prior attempts and outcomes, changed approach,
  next check, new version, evidence, remaining budget and exit. The trial limit
  is one local repair and one owner-led correction before reassessment; tighter
  task limits control. Do not repeat an identical failed approach or reset the
  history by changing files, models or chats. Reassess the request, available
  material, repeated work, tools and controls. A different permitted route needs
  remaining task budget. Otherwise stop affected work and identify the gap.
  Inspect a possible external write at its destination before any retry; if
  its outcome remains uncertain, stop that action.
- Trace changes of fact, source version, authority, approval, validation,
  wording, audience, product contract and layout to affected descendants.
  Recheck material interactions in the assembled product and preserve unrelated
  accepted work with its unchanged scope and dependency basis. A shorter speech
  slot with unchanged evidence and audience reopens timing and the opening;
  a corrected shared conclusion reopens both dependent documents.
- Batch only independent work. A later stage cannot start before its declared
  dependencies and validators pass.
- Run context preflight before complex stages: check grounding, instruction
  conflicts, contract coverage, tool/schema readiness, and context noise.
- Before nontrivial work, use the existing task or architecture record to state
  authorized actions, observable completion, sufficient checks, and actual stop
  conditions. Continue authorized repair and affected verification until done
  or a real gate. Do not repeat a passing complete check unless input, failure,
  or an unresolved concern changed. If an instruction blocks work, identify its
  exact source and wording and explain how it applies instead of inventing a new
  permission request.
- Treat `WORKFLOW_STATE.yaml` only as a progress bookmark. It cannot satisfy a
  gate, approve a handoff, override task authority, or replace the primary
  task orchestrator chat.

ScrapeM is an optional separate connector, not a Lean requirement. A local
installation may silently check readiness once on Prompt Maker installation
and at first Prompt Maker use in each assignment with the research helper's
`open_links.py status`, without a human prompt or unrelated delay; this reads local
status only, with no automatic download, installation, update, sign-in or remote
probe. Ordinary ChatGPT without execution cannot run it and records no invented
status. Use permitted uploads, public research or manual retrieval instead.
Only a missing required capability blocks its dependent action; connector
absence creates no general pause or setup interview. Its status cannot prove
that a source was read or authorize a later research stage.

## Writing And Learning

- Evidence and institutional position control meaning. A task-specific narrative
  spine controls how that meaning reaches the reader.
- Approved preparation is a starting argument and set of controls, not a script
  for every sentence. Drafting may develop supported distinctions,
  connections, and bounded interpretations within the approved scope, research
  permission, source condition, analysis depth, authority, genre, and budget.
  Ordinary elaboration needs no new question or file per sentence. A material
  change of meaning must be returned in the optional traceback-handoff delta,
  validated by its semantic owner, and bound to a new accepted version.
- StopSlop is the final minimum-edit diagnostic. It must preserve the approved
  narrative, genre, claims, qualifications, terminology, citations, and language
  conventions.
- Compose for the actual reader using `04_MODULES_AND_PRODUCTS_v3_5.yaml`:
  preserve exact material, supported meaning, and still-binding style decisions,
  but repair unprotected form when needed. Authoring fields need not become
  published labels; simple and difficult explanations need different space.
- Apply Module 12's surface policy to the text's role. A manual may teach the
  method without putting production notes into its example speech. Public
  examples do not authorize disclosure of confidential material.
- Under `07_QA_RENDER_v3_5.yaml`, assess complete passages and the actual
  assembled output against the brief. Sound unchanged prose is valid; a
  material defect that StopSlop cannot safely repair returns to the existing
  drafting/semantic owner and remains unresolved. A PASS or closed findings
  cannot substitute for meeting the brief. Describe actual manual checks and
  attachments, never unavailable hashes, locks, persistence, or independent review.
- Prompt Maker contains no personal English style module.
- Lean does not initiate wiki capture. On an explicit request, prepare a
  self-contained reusable note with sources, context, checks, and limitations
  for the user to save elsewhere, without claiming persistence. If the user
  explicitly opts into wiki integration, follow the knowledge contract for
  selective retrieval and useful capture proposals. A substantive wiki update
  requires the exact reviewed `APPROVE WIKI UPDATE <proposal_id> <hash_prefix>`
  instruction; the bare phrase is insufficient. A complete update bundle is
  not proof of a saved wiki.

Slash labels are not native ChatGPT commands. They work because the prompt names
the exact files and operating mode.
