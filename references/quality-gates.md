# Quality Gates

Do not deliver until every applicable gate passes.

## Automated gate

Run first — it mechanically catches the defects humans miss on a 2400px canvas:

```bash
python3 scripts/visual_qa.py poster.html --png executive.png --audit savings-audit.json
```

It fails the build on clipped text, type below 19px, broken or missing art,
placeholder copy and a hero without its concept tag; and warns on contrast
shortfalls, canvas overflow or underfill, ASCII arrows typed as glyphs, anchor
counts that do not match the automation cards, more than five wedges, a missing
formula block, a missing concept-proposal disclosure, and audited figures that no
longer appear on the page.

Fix every FAIL and consciously resolve every WARN. A clean run is necessary but
not sufficient — the human gates below still apply.

## Intake and brand

- The supplied input (URL, PDF, text, image, name) is recorded with provenance.
- The exact entity is resolved and confirmed — not a parent, chapter, franchise or namesake.
- Scope is fixed, and the savings denominator follows from it.
- Client narrative supplied by the user is classified `CLIENT VERIFIED`.
- `brand-tokens.json` exists and every field in `review_required` has been checked.
- The logo is the official asset, current variant, undistorted, and loads at full size.
- No logo, wordmark or brand mark was drawn by an image model.
- Text colors clear their contrast threshold against the actual page ground.
- The page ground derives from the brand's own dark neutral where one exists.
- Brand tokens that could not be verified are labeled `UNVERIFIED` in delivery notes.

## Research

- Exact legal/public entity, parent relationship, location and operating scope are resolved.
- Target company, location and operating scope are correct.
- Current public numbers use the newest applicable source.
- Every material public number has a direct source.
- Public facts, derived metrics, model assumptions and client data are distinct.
- Named systems have an evidence classification.
- Unknown internal volume is modeled transparently, not invented.
- Sources support the exact nearby claims.
- Enterprise/public-sector work completes every required research-coverage domain.
- Public financial availability is classified; private-company estimates are not presented as facts.
- Website, form, portal and social observations include an access date or observation window.
- Procurement readiness is evidence-based or marked unknown.
- Pain hypotheses trace to evidence or a labeled assumption.
- The organization-intelligence validator passes.

## Economics

- Every workflow has volume, before time, managed time and formula.
- Managed time includes review and exceptions.
- Workflow rows reconcile to bundle totals and headline totals.
- Loaded labor rate is sourced or labeled an assumption.
- Recovered capacity is not mislabeled cash savings.
- Revenue opportunity uses contribution margin and attribution, or remains unquantified.
- Role-level hours reconcile to total hours, roles and operating weeks.
- Low/base/high sensitivity exists where inputs are unverified.
- The savings calculator passes without errors.

## Solution design

- Trigger, record, action, owner, SLA, exception and evidence are visible.
- Integration lane is technically feasible or explicitly a discovery question.
- The proposal overlays the existing stack unless replacement is justified.
- High-impact decisions remain with named authorized humans.
- Sensitive data follows minimization, access and retention controls.
- AI supervises, summarizes or recommends; it does not fabricate evidence or silently decide.
- The top opportunities are selected by evidence-adjusted value, feasibility, control safety and buying fit.
- Proposed Microsoft, Google or other platform components match the exact evidenced capability or remain options.

## Visual

- 3D hero is company-specific and contains no generated tiny text.
- Client logo is official and undistorted.
- All statistics and labels are deterministic.
- Executive page has one primary focal point.
- No more than five headline metrics and three primary bundles appear on the executive view.
- Type remains crisp and legible at normal browser fit.
- Tables and formulas are on the evidence sheet when dense.
- Colors, materials and motifs are recognizably client-specific.
- Charts use exact audited values.
- No placeholder/demo copy or pseudo-data remains.
- Benefits are grouped by executive outcome rather than by vendor feature.
- Material figures carry visible provenance or assumption language.
- Enterprise/public-sector packages include a readable organization-intelligence appendix.

## Production

- PNG, PDF and editable source open successfully.
- Page dimensions and resolution are intentional.
- No clipping, overflow, missing fonts, broken image links or transparent artifacts.
- Spelling, capitalization, dates, currency, units and separators are consistent.
- Every delivered file has a stable descriptive name.
- Final files are inspected after export, not only in the source editor.

## Commercial

- Operating thesis is understandable in five seconds.
- The first three opportunities are implementable and valuable.
- Pilot has scope, duration, owners, success gates and scale decision.
- The ask/next step is explicit.
- ZEN AI Co. and Arsenal roles are clear.
- Artifact does not imply client endorsement or current deployment.
- Three discovery questions needed for a firm quote are identified.
- Likely sponsor, operator, IT/security reviewer and purchasing route are identified or marked unresolved.
- “Federal-grade,” “government-grade” or similar language is not used as a compliance claim.
