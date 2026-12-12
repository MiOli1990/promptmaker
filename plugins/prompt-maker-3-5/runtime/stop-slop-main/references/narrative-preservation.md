# Narrative Preservation Check

Before cleanup, identify the features actually present and material to the
genre in the existing review record. These are diagnostic questions, not
required ingredients for every passage:

- central claim or purpose;
- tension or problem the reader must understand;
- institutional speaker and audience;
- principal actors;
- causal or political mechanism;
- evidence order and the job of each section;
- counterargument, caveat, and uncertainty;
- endpoint, recommendation, or intended reader action;
- deliberate rhythm or recurring language required by the style target.

After cleanup, compare each item. A StopSlop pass fails when it:

- weakens or changes the central claim;
- removes the political tension or causal mechanism;
- changes who is speaking or responsible;
- reorders evidence without a substantive reason;
- drops a material caveat or strengthens certainty;
- replaces precise terminology;
- makes the product look like a different document family;
- makes the final prose smoother but less useful.

If the cleanup caused a failure, restore the protected meaning and attempt a
safe local repair. Sound original prose may remain unchanged. If the original
passage itself has a material explanatory or structural defect that local
cleanup cannot safely repair, leaving it unchanged is not a pass: return its
location, reader consequence, and required repair to the task orchestrator and
existing drafting/semantic owner. Preserve the unresolved status until that
owner repairs it and the affected checks pass. Apply scoped preservation in
`../../04_MODULES_AND_PRODUCTS_v3_5.yaml`; do not invent missing narrative
features or expand the cleanup assignment.
