# Prompt Maker

Prompt Maker helps you prepare speeches, briefings and other documents from source material. It keeps the evidence, the writer’s interpretation and the speaker’s authority distinct as you work.

## Start with the portfolio edition

[Download the ChatGPT and Codex packages for 3.9.1-portfolio.1](https://github.com/MiOli1990/promptmaker/releases/tag/v3.9.1-portfolio.1).

| Where you work | What to open |
| --- | --- |
| ChatGPT | Extract the Lean ZIP and follow `README.md` inside it. |
| Codex | Extract the Plugin ZIP and open `ADAPTER.md`. Keep the hidden `.codex-plugin` directory with `runtime` and `skills`. |

For a first task, tell the assistant what you need to write, who will use it and which sources it may use. For example, “Help me prepare a one-page briefing for tomorrow’s meeting. Use the attached papers. Show where the evidence is uncertain and what still needs a decision.”

In a full chain, you can read the working files as HTML pages and request corrections in the conversation. Approval stays in the conversation. The original working file remains the record of what is being reviewed.

## What changed in 3.9.1

- When a later draft uses an argument that needs approval, the check follows that argument through intermediate steps. An earlier permission to perform an action stays with that action.
- Repairing a reading page keeps the exact working file and its recorded inputs.
- The reading checker flags hidden material and missing section targets in local HTML links. You still need to check whether the passage supports the claim.

The [portfolio plugin files](plugins/prompt-maker-3-5/ADAPTER.md) match the Plugin download. Each download includes a file inventory and checksums. The [older field manual](prompt-maker-field-manual.html) documents 3.6.7 and remains available for historical reference.

## Run the regression tests

With Python 3.11 or later, run `python -B -m unittest discover -s tests -v` from the repository root. The tests use synthetic documents and decisions. They cover workflow actions, reading pages and the operator console.
