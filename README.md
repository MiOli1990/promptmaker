# Prompt Maker

Prompt Maker helps you prepare speeches, briefings and other documents from source material. It keeps the evidence, the writer’s interpretation and the speaker’s authority distinct as you work.

## Start with the portfolio edition

[Download the ChatGPT and Codex packages for 3.9.4-portfolio.1](https://github.com/MiOli1990/promptmaker/releases/tag/v3.9.4-portfolio.1).

| Where you work | What to open |
| --- | --- |
| ChatGPT | Extract the Lean ZIP and follow `README.md` inside it. |
| Codex | Extract the Plugin ZIP and open `ADAPTER.md`. Keep the hidden `.codex-plugin` directory with `runtime` and `skills`. |

For a first task, tell the assistant what you need to write, who will use it and which sources it may use. For example, “Help me prepare a one-page briefing for tomorrow’s meeting. Use the attached papers. Show where the evidence is uncertain and what still needs a decision.”

In a full chain, you can read the working files as HTML pages and request corrections in the conversation. Approval stays in the conversation. The original working file remains the record of what is being reviewed.

## What changed in 3.9.4

When two readings of a request would lead to different documents, Prompt Maker explains the choice and recommends a reading. You decide. Once you answer, it drops questions your answer settled and carries the important questions and criteria into the task understanding.

The author usually reviews the draft. If a concern remains, the author can check it again. A fresh reader can help when familiarity might hide a consequential gap and the handoff is permitted and worthwhile. Ask the reader to point to the passage, give the evidence and explain what someone could misunderstand. The author checks the objection against the brief and sources, makes justified corrections and rereads the passage in context.

Required independent reviews still apply. The workflow adds no new stage, file or approval.

The [3.9.3 field manual](https://github.com/MiOli1990/promptmaker/releases/download/v3.9.3-portfolio.1/PROMPT_MAKER_FIELD_MANUAL_3_9_3_FINAL.html) covers the existing workflow. Its GitHub buttons download 3.9.3. For 3.9.4, use the release link above or the guide’s Google Drive links.

## What changed in 3.9.3

An analytical summary now starts by identifying the source’s main explanation. A vivid example can help illustrate it. The reader should still be able to explain why it matters.

When you request a measure of success or the draft proposes one, the reviewer checks whether it could improve while the outcome gets worse or miss a real gain. If that same brief also draws on an analysis, the reviewer checks that the finished text keeps the qualifications that could change a decision. Both checks use the existing workflow.

This release also brings the changes from 3.9.2 to the portfolio edition. They cover competing explanations, evidence that challenges a conclusion, the usefulness of a whole document package, long reading pages in print and links in exported documents.

## What changed in 3.9.1

- When a later draft uses an argument that needs approval, the check follows that argument through intermediate steps. An earlier permission to perform an action stays with that action.
- Repairing a reading page keeps the exact working file and its recorded inputs.
- The reading checker flags hidden material and missing section targets in local HTML links. You still need to check whether the passage supports the claim.

The [portfolio plugin files](plugins/prompt-maker-3-5/ADAPTER.md) match the Plugin download. Each download includes a file inventory and checksums. The [older field manual](prompt-maker-field-manual.html) documents 3.6.7 and remains available for historical reference.

## Run the regression tests

With Python 3.11 or later, run `python -B -m unittest discover -s tests -v` from the repository root. The tests use synthetic documents and decisions. They cover the wording and scope of the editorial instructions, workflow actions, reading pages, the operator console and PDF link checks. The optional export tests use PyMuPDF and skip when it is unavailable.
