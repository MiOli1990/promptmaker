# Decision-Diversity Lens

This is a process-choice control adapted from the Verbalized Sampling paper. It is not a source of facts, a content/theory lens, a style guide, or a request for hidden chain-of-thought.

## Trigger

Use only when two or more materially different choices exist for:

- chain architecture or stage boundary;
- source role or weighting;
- whether and how to build a theory or institutional lens;
- research depth;
- style target, citation surface, or final-reader contract;
- drafting structure or message arc;
- patch strategy or QA strategy.

Do not trigger for factual extraction, quote/page verification, deterministic metadata, confidentiality decisions, or final rendering from an approved draft.

## Compact Check

```yaml
decision_diversity_gate:
  trigger: yes | no | uncertain
  reason: null
  default_likely_path: null
  candidates:
    - id: A
      process_path: null
      estimated_typicality: high | medium | low
      expected_strength: null
      main_risk: null
      authority_or_evidence_needed: null
      product_fit_condition: null
  selected_path: null
  why_selected: null
  risks_carried_to_QA: []
```

Use two candidates for a narrow tactical decision, three by default, and four only for high-stakes architecture or source weighting. Select one controlled path because it fits the task, not because it is unusual.

## Selection Order

1. explicit operator instruction;
2. final format and hard budget;
3. source authority and evidence quality;
4. final-reader contract;
5. style-format target fit;
6. confidentiality and tool boundaries;
7. module and model-execution rules;
8. efficiency;
9. originality.

## Boundaries

- Candidate typicality is a model self-assessment, not evidence.
- Do not average competing candidates or carry them into final prose unless an options product is requested.
- If the decision concerns a content lens, select whether and how to build it; do not create the lens inside this gate.
- If research depth is at issue, choose the research category; do not perform research inside the gate.
- This lens does not replace the model/effort floor in `08_MODEL_EXECUTION_v3_5.yaml`.
- Real subagents may perform bounded work, but they do not create authority by consensus or replace the visible selection and QA risks.

When embedded in `/chain`, record the result only under `decision_diversity_gate` and each affected stage. When invoked separately, show this compact block before the selected plan.


## Substantive political frames

This file remains a process-choice control. Module 14 may reuse its small candidate-set method after evidence mapping to compare substantive political frames. That separate output is `political_frame_diversity_check`. Candidate political frames are hypotheses, not evidence, and require premise-level source and inference QA.
## Current editorial choices

Use candidate comparison for editorial genre, narrative arc, partner-country placement, artifact layers, and a new named framework when those choices are genuinely open. Copy-and-reuse remains optional. Do not treat candidate arcs as evidence.

At a genuine wording weakness, read the passage in its paragraph and compare the
original with one or two plausible repairs. State the reader's likely difficulty;
retain the original when it is clearer, more accurate or more characteristic.
This local comparison needs no separate gate or candidate form and does not
trigger three versions of every sentence. Unfamiliar precision and supported
connections can be useful. Typicality, phrase overlap and novelty cannot settle
meaning, speaker authority or writing quality. Keep source support, attribution,
negation, certainty, conditions, timing and the option/commitment distinction
intact; send a substantive weakness to its existing semantic owner.
