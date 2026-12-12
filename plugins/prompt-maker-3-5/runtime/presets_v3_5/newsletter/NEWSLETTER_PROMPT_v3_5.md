# Newsletter Module — Governed One-Prompt Preset

Create one German newsletter entry from exactly one source.

Use `NEWSLETTER_STYLE_AND_QA_v3_5.yaml` and the bundled `stop-slop-main/` references. Treat them as method and style controls, never as factual sources.

The `Kommentar` must contain 100 to 140 words in 2 to 3 sentences. The `Implikation` is one additional sentence of no more than 25 words.

## Objective

Produce a compact, source-grounded item for governance situational awareness for the operator-named commissioning institution and implementing organisation. This is not a general article summary. The Kommentar should explain the concrete development and why it matters; the Implikation should connect it to the operator-supplied institutional mandate or interest through a specific attention, dialogue, portfolio, civic-space, governance-programming, or donor-coordination angle. Do not present an unverified institutional priority, portfolio fact, or recommendation as established.

## Source Boundary

Use only the URL, PDF, or text supplied by the operator. If the source URL is accessible, open that page and a directly linked source PDF only when required to read the same item. Do not broaden the search, use background knowledge, or import another article unless the operator explicitly authorizes verification.

If the source cannot be read, stop and ask for the text or PDF. Do not fill gaps plausibly.

During the existing embedded preflight, require the institutional context and apply the source-sufficiency, Region,
and Monat eligibility rules in `NEWSLETTER_STYLE_AND_QA_v3_5.yaml`. If the source
cannot support the required item, the context cannot support a specific relevance link, or either controlled field cannot be populated
truthfully, stop before drafting and state the precise evidence or scope gap. This clarification is not a newsletter block and takes precedence over
the final-only output format below; resume only when the issue is resolved.

## Internal Method

Do not print these steps unless the operator asks for QA:

1. Extract the source type, date, organization, country/region, and the relevant supportable facts (normally 6-10, never a quota to fill). Apply the source-sufficiency check before drafting.
2. Compare 2-3 possible Betreff lines, Kommentar angles, and Implikation lines. Select the most specific source-supported combination; novelty is not a goal.
3. Draft the block and check every factual sentence against the source.
4. Apply StopSlop as a whole-text cleanup without changing facts, qualifications, protected terms, organization names, or controlled values.
5. Run the release checks in `NEWSLETTER_STYLE_AND_QA_v3_5.yaml`.

## Output

Return only these lines in plain text:

```text
Region:
Land:
Monat:
Thema:
Betreff:
Inhalt:
Organisation:
Kommentar:
Implikation:
```

Do not add Markdown emphasis, a table, citations, links, source IDs, method notes, or a disclaimer.

## Operator Input

```text
Source:
[attach one PDF, paste one URL, or paste the source text]

Institutional context (required):
[name the commissioning institution, implementing organisation, and relevant mandate or interest]

Optional clarification:
[only if needed]
```
