---
name: generate-zen-smart-business-proposals
description: Research, model, design, validate, and deliver custom-branded ZEN AI Co. Smart Business Solutions — one-page isometric infographic proposals, executive one-pagers, evidence sheets, PDFs, web proposals, presentations, and organization-intelligence dossiers. Starts from any input: a URL, a PDF, pasted text, a screenshot, or just a company name. Use for company-, institution-, government-, nonprofit-, sports-, retail-, healthcare-, education-, or location-specific automation proposals; brand and logo extraction; 3D isometric operating overviews of stores, warehouses, clubs, campuses, or purely operational workflows; Microsoft 365 and Power Platform automation design; enterprise or public-sector prospect research; quantified workflow savings; client value blueprints; or redesigning dense proposals to the refined Ulta/YMCA standard.
---

# Generate ZEN Smart Business Proposals

Create visually exceptional proposals whose organization identity, public facts,
operating assumptions, savings arithmetic, system claims, buyer fit, and
human-control boundaries are auditable. Combine cinematic generated art with
deterministic typography and data visualization. **Never let an image model
render the final small text or financial figures.**

Resolve all bundled paths relative to this `SKILL.md`, regardless of the current
working directory.

## Load the right references

Always read, before producing a proposal:

- `references/intake-and-resolution.md` — turning any input into a resolved entity
- `references/brand-extraction.md` — acquiring exact brand, logo and palette
- `references/research-protocol.md`, `references/organization-intelligence.md`,
  `references/systems-and-channels.md` — evidence
- `references/savings-model.md` — auditable economics
- `references/isometric-generation.md` — the 3D operating world
- `references/composition-system.md` — the deterministic layout engine
- `references/quality-gates.md` — what must pass before delivery

Read as needed:

- `references/microsoft-automation-patterns.md` — when designing the automations
  (almost always; most targets already own Microsoft 365)
- `references/benchmarks.md` — before setting art direction
- `references/workflow-discovery.md` — when selecting opportunities
- `references/proposal-manifest.md` — when building the evidence ledger
- `references/commercial-structure.md` — when pricing or scoping is included

Treat `assets/benchmarks/` as the minimum quality bar. Analyze them; do not clone
their layouts. `assets/exemplars/volunteer-screening.poster.html` is a complete
worked composition — read it to see the block system in use.

## Toolchain

| Script | Purpose |
|---|---|
| `scripts/ingest_context.py` | Normalize URL/PDF/text/folder input; detect automation signals |
| `scripts/extract_brand.py` | Extract logo, palette, type, platform signals → `brand-tokens.json` |
| `scripts/validate_research_profile.py` | Gate the organization dossier |
| `scripts/score_opportunities.py` | Rank candidate workflows deterministically |
| `scripts/calculate_savings.py` | Audit the economics |
| `scripts/build_isometric.py` | Block out — or deterministically render — the isometric world |
| `scripts/render_html.py` | Render the composed page to PNG/PDF via headless Chromium |
| `scripts/visual_qa.py` | Automated gate: overflow, legibility, contrast, placeholders, reconciliation |
| `scripts/validate_proposal.py` | Gate the final manifest |

## Core standard

Produce a client-specific operating thesis, not a generic list of AI ideas. Every
recommended automation must identify:

1. trigger; 2. source data; 3. current manual steps and actors; 4. target system
of record; 5. automated actions and integrations; 6. exception path and human
approver; 7. audit evidence; 8. implementation dependency; 9. measurable
before/after metric; 10. financial classification and confidence.

Separate four data classes visually and analytically:

- `PUBLIC FACT` — sourced, current external information
- `DERIVED` — arithmetic derived from sourced facts
- `MODEL ASSUMPTION` — transparent scenario input awaiting client validation
- `CLIENT VERIFIED` — supplied or measured by the client

Never present a model assumption as a known internal company fact.

## Assurance mode

Use `enterprise` by default. Use `public-sector` for government bodies, public
authorities, public universities and federal contractor opportunities. Use
`standard` only for an explicitly rapid brief or when public information is too
limited for the enterprise dossier.

“Public-sector” describes research and governance rigor. Never imply a proposal,
product or deployment is FedRAMP, FISMA, NIST, FAR, state or agency compliant
without verified requirements and an authorized review.

## Default delivery architecture

Three layers for enterprise and public-sector work:

- **Executive impact sheet** — one cinematic hero, at most five headline metrics,
  three to five automations, one flagship before/after flow, pilot and ask.
- **Economics and controls sheet** — exact workflow table, formulas, confidence,
  integration lanes, data model, controls, dependencies, discovery gates.
- **Organization-intelligence appendix** — verified operating profile, financial
  availability, systems confidence map, digital-channel audit, procurement
  readiness, source ledger, unresolved questions.

For standard work the two-layer YMCA pattern remains valid. Use the tall
single-sheet Ulta pattern only when type stays legible.

If the user asks for one page, keep the sales page clear and deliver the evidence
sheet as a companion rather than shrinking everything into one image.

---

## End-to-end workflow

### 1. Ingest and resolve

Accept a URL, PDF, pasted text, screenshot, document folder, or a bare company
name. Read `references/intake-and-resolution.md`.

```bash
python3 scripts/ingest_context.py client-deck.pdf notes.txt --out context-bundle.json
python3 scripts/ingest_context.py --text "they email a PDF we print and sign..."
```

The scanner flags the automation tells — paper intake, generic inboxes, manual
triage, re-keying, wait states, polling, sensitive identifiers, stack signals.
A user's own narrative of their process is `CLIENT VERIFIED` evidence and
outranks any industry benchmark.

**Resolve the exact entity before any research.** Federated nonprofits,
franchises and chapters collide constantly by name; a beautiful proposal for the
wrong organization is the most expensive failure in this work. Resolve scope too
— it sets the savings denominator.

### 2. Acquire the brand

```bash
python3 scripts/extract_brand.py --url https://client.org --out brand-tokens.json
# egress blocked? retrieve pages with your own web tooling, then:
python3 scripts/extract_brand.py --html home.html site.css --base-url https://client.org
```

Yields ranked logo candidates, a role-assigned palette with contrast checks,
typography, social channels, public form surfaces and platform signals. Read
`review_required` and confirm every field. Use the official logo file — never an
AI approximation, never a redraw. Derive the page ground from the brand's own
dark neutral so the artifact feels like *their* world.

### 3. Research current operations

Browse current primary sources and build `research-profile.json` from
`assets/templates/research-profile.enterprise.example.json`. Build an evidence
ledger with exact URLs, dates, claim type, source class, scope and confidence.

Research identity and ownership; scale, locations, workforce and transaction
denominators; strategy and public pain signals; confirmed and signaled platforms;
websites, public forms and document-heavy journeys; official social channels;
procurement history and buying routes; careers pages, filings and case studies;
applicable regulation and integration constraints.

Classify named systems `CONFIRMED`, `STRONG SIGNAL`, `HYPOTHESIS` or
`DISCOVERY QUESTION`. Never state a platform is used merely because it is common
in the industry.

```bash
python3 scripts/validate_research_profile.py research-profile.json
```

If the profile cannot meet enterprise coverage, keep the gaps visible and
downgrade affected claims; never fill them with plausible prose.

### 4. Discover value pools

Map at least 12 candidate processes across people, operations, finance,
facilities, compliance, service, reporting and revenue support. Link every pain
hypothesis to evidence or a labeled assumption.

```bash
python3 scripts/score_opportunities.py research-profile.json --out opportunity-ranking.json
```

Select the three to five highest evidence-adjusted, commercially relevant and
technically feasible processes. Prefer repeated report pulling, re-keying,
attachment chains, status chasing, approvals, reconciliations, exception routing,
document generation, onboarding and scheduled summaries. Keep autonomous
decisions away from employment, safety, eligibility, discipline, healthcare,
credit and fraud.

### 5. Design the automations

Read `references/microsoft-automation-patterns.md`. Compose from the eight
reusable patterns rather than inventing a new architecture per client. For each
automation, classify the **integration lane** — native connector, documented API,
file exchange, webhook, screen automation, or none found. Never write "integrates
with" until the lane is confirmed.

Sensitive identifiers (SSN, DOB, ID documents) go directly to the specialist
vendor — never through a general-purpose form or email.

### 6. Build auditable economics

```bash
python3 scripts/calculate_savings.py savings-model.json --out savings-audit.json --markdown savings-audit.md
```

Use bottom-up workflow math. Report recovered capacity separately from cash
savings, cost avoidance and revenue opportunity. Show low/base/high sensitivity
where inputs are not client-verified.

The audited JSON is the single source of truth for every chart, card, formula and
table. `visual_qa.py --audit` mechanically checks that the page still matches it.

### 7. Establish the operating thesis

One decisive sentence explaining where leverage resides — *put AI behind the
work, not only in front of the customer*; *replace attachment chains with one
live operational record*; *overlay the existing stack, do not rip and replace it*.

Group benefits by executive outcome: capacity returned; spend avoided; service or
revenue supported; risk and decision quality. Do not blend these into one
inflated number.

### 8. Create the 3D operating world

Read `references/isometric-generation.md`. Choose the mode: **premises** for
organizations whose physical locations matter, **operations** for distributed or
process-focused subjects.

Block the scene out first so the art and the story agree:

```bash
python3 scripts/build_isometric.py scene.json --out blocking.svg --anchors anchors.json
```

Then generate the cinematic hero from that geometry — or ship the schematic
directly when no image model is available or the subject is abstract.

Generate the environment **without any words, labels, statistics, logos or
pseudo-text**. Add every glyph later in the layout layer. Use three to five
numbered anchors that map 1:1 to the automation cards. Label the scene
`CONCEPT VISUALIZATION` unless it came from a published floor plan.

### 9. Compose with real typography

Read `references/composition-system.md`. Build against
`assets/templates/zen-poster.css`, overriding only the client brand block and
canvas geometry. Compose from the documented blocks; respect the density budget.

Visually encode current vs target state; public facts vs assumptions;
volume × time × rate formulas; recovered-capacity waterfall; system and data
flow; human approval and exception paths; pilot gates and validation questions.

Put short provenance badges — `PUBLIC`, `DERIVED`, `MODELED`, `CLIENT-VERIFIED` —
beside every material figure. Keep the executive sheet readable to a nontechnical
buyer in under 30 seconds. Include ZEN AI Co. and Arsenal branding in the footer,
and mark the artifact a concept proposal.

```bash
python3 scripts/render_html.py poster.html --png executive.png --pdf executive.pdf \
    --width 2400 --height 3400
```

### 10. Validate before delivery

```bash
python3 scripts/visual_qa.py poster.html --png executive.png --audit savings-audit.json
python3 scripts/validate_proposal.py proposal-manifest.json --base-dir .
```

`visual_qa.py` catches clipped text, undersized type, contrast failures, broken
art, placeholder copy, ASCII arrows, a missing concept tag, anchor/card
mismatches and figures that drifted from the audited model. **Fix every FAIL.**

Then inspect by eye at full resolution, normal browser fit, 50% zoom, mobile
width and print preview. Check all visible arithmetic against the savings audit;
confirm spelling, logo fidelity, dates, sources, units, formatting and contrast.
If anything is illegible at normal view, reduce content or split the page —
never simply shrink the type.

Automated checks do not replace the human gates in `references/quality-gates.md`.

### 11. Deliver the complete package

Executive PNG; evidence PNG; combined PDF; editable HTML/SVG source; research and
evidence ledger; savings model and audit; validated research profile and
opportunity ranking; organization-intelligence appendix; implementation roadmap
or pilot scope.

State which figures are public, derived, modeled or client-verified. Identify the
three most important discovery inputs that would convert the model into a quote.

---

## Non-negotiable rules

- Never fabricate company facts, internal volumes, systems, labor rates, savings,
  sources, APIs or integration access.
- Never merge similarly named entities, parent companies, franchises,
  associations or locations without resolving scope.
- Never infer an organization-wide Microsoft, Google or other stack from one weak
  signal; state the capability and scope actually evidenced.
- Never treat the absence of public information as proof that a system, channel,
  process or vendor does not exist.
- Never state private-company financials as known unless officially disclosed.
- Never label a contractor opportunity “likely” without a documented buying route.
- Never use placeholder or demo text in a client-facing output.
- Never claim exact cash savings from recovered time unless a corresponding spend
  reduction is defined.
- Never use unsupported revenue uplift as the primary ROI.
- Never let AI adjudicate a high-impact decision; show the authorized human role.
- Never collect sensitive identifiers in a general-purpose form or by email.
- Never imply Power Automate, an API, RPA or Arsenal can connect to a portal
  before verifying the integration lane.
- Never place dense final copy inside generated raster art.
- Never render the client logo with an image model, or distort an official mark.
- Never carry one client's marks or assets into another client's proposal.
- Never sacrifice readability to keep all details on one page.
- Never scale a pilot before measured ROI, exception behavior, controls and user
  adoption are verified.
