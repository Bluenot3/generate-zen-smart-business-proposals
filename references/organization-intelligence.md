# Organization Intelligence and Assurance Standard

## Contents

1. Assurance tiers
2. Entity and scope resolution
3. Required coverage matrix
4. Source routes by organization type
5. Financial and operating profile
6. Journey and friction analysis
7. Procurement and contractor readiness
8. Evidence-to-hypothesis discipline
9. Completion standard

## Assurance tiers

### Standard

Use for a rapid brief or a target with unusually limited public information. Preserve source, assumption, economics and control discipline, but allow a smaller research profile. State which coverage domains were not researched.

### Enterprise

Use by default. Create a machine-readable research profile, complete every coverage domain, inventory current system and channel evidence, map at least 12 candidate workflows, rank opportunities, validate the research profile, and attach an intelligence appendix.

### Public-sector

Use for government agencies, public authorities, public universities, federally funded entities and federal-contractor pursuits. Apply the enterprise standard and add:

- authorizing mission, jurisdiction and organizational hierarchy;
- current budget, budget justification, audit or financial report;
- acquisition forecast, solicitations, awards and incumbent/vendor signals;
- applicable vendor registration and socioeconomic requirements;
- security, accessibility, privacy, records, data-residency and audit requirements;
- named program office, contracting path and likely decision roles;
- explicit separation between a concept design and a compliant production deployment.

This tier is a research-assurance standard, not a compliance certification.

## Entity and scope resolution

Resolve identity before drawing conclusions:

1. legal name and public-facing name;
2. official domain and official social accounts;
3. parent, subsidiary, franchise, chapter, association or agency relationship;
4. headquarters and named location;
5. geographic and business-unit scope;
6. operating period covered by the proposal;
7. entity identifiers when relevant, such as CIK, EIN, UEI, state registration or institution code;
8. source records proving the match.

Do not merge evidence from similarly named entities. Do not apply a parent-company system, financial metric or initiative to a subsidiary or location unless the source establishes that scope.

Record `resolved`, `partial` or `unresolved`. A partial or unresolved match blocks a firm quote and must appear as a discovery gate.

## Required coverage matrix

Complete each domain with `verified`, `partial`, `not_public`, `not_applicable` or `unresolved`. A blank domain is not acceptable for enterprise or public-sector work.

| Domain | Required question |
|---|---|
| `identity` | Is the exact legal/public entity and scope resolved? |
| `operating_footprint` | What locations, facilities, service areas, programs or units create workflow volume? |
| `offerings` | What products, services, programs or statutory functions are delivered? |
| `customer_member_journey` | How do customers, members, donors, recruits, applicants or residents enter and move through service? |
| `workforce` | What roles, staffing scale, volunteers, contractors or distributed teams are publicly evidenced? |
| `financials` | What revenue, expense, budget, labor, grant, procurement or segment metrics are public? |
| `strategy` | What current priorities, transformations, constraints or growth initiatives are official? |
| `technology` | Which platforms and capabilities are confirmed, signaled or unresolved? |
| `digital_channels` | Which official websites, social accounts, messaging channels and listings are active? |
| `forms_portals` | Which intake, booking, payment, ticketing, donation, application or support paths are observable? |
| `procurement_vendor_behavior` | How does the entity buy, and where is third-party willingness evidenced? |
| `compliance_risk` | Which privacy, safety, accessibility, records, financial or sector controls shape the design? |
| `brand_visual` | Which official assets, palette, terminology, environments and motifs should drive the artifact? |
| `public_reputation` | What recurring public service themes are visible without treating reviews as internal truth? |

For `verified` or `partial`, cite evidence IDs. For `not_public`, `not_applicable` or `unresolved`, record the reason and the discovery question.

## Source routes by organization type

### Public company

Prioritize SEC filings, annual and quarterly reports, investor presentations, earnings materials, official operational reports, current careers pages, official vendor case studies and the company website. Use segment and period labels exactly.

### Private company or small business

Prioritize the official website, state or local licensing records, location pages, official social accounts, public forms and portals, current job postings, official partner pages, procurement notices and direct client-provided records. Treat estimated revenue and employee counts from aggregators as low-confidence discovery aids, not facts.

### Nonprofit or membership organization

Prioritize the official site, annual reports, audited statements, IRS Form 990, grant reports, federation or chapter records, program calendars, membership or donation journeys and public vendor/board materials. Keep national, association and local-branch denominators separate.

### Government or public authority

Prioritize official budgets, ACFRs, performance plans, inspector-general or audit reports, legislative materials, procurement portals, acquisition forecasts, RFPs, award databases, public meeting records, data inventories and official technology documentation.

For United States federal work, check official agency sources, SAM.gov, USAspending.gov and applicable acquisition records. Do not infer an active requirement from an expired solicitation.

### Education and athletics

Prioritize official budgets and reports, institutional research, staff directories, athletics and advancement pages, recruiting and donor journeys, ticketing and merchandising portals, current job postings, conference/NCAA materials when applicable and official technology partnerships.

### Healthcare

Prioritize official patient/member journeys, locations, payer/provider materials, careers pages, portals, notices of privacy practices, quality reports, vendor case studies and applicable federal/state requirements. Never infer access to protected health information or recommend a data flow that bypasses the approved clinical or security environment.

## Financial and operating profile

Build a profile from public or client-verified data. Prefer denominators that connect to workflow economics:

- locations, departments, facilities, operating days and service regions;
- workforce, volunteers, contractors and role mix;
- customers, members, visits, applications, transactions, cases or shipments;
- revenue, operating expense, labor expense, budget, grants, procurement and capital spending;
- vendor counts, inventory units, programs, events, campaigns and reporting cadence;
- public growth, margin, service, staffing or compliance priorities.

For every metric record:

- exact value and unit;
- period and scope;
- source and evidence ID;
- kind: public fact, derived, model assumption or client verified;
- confidence;
- intended use in the model.

Do not:

- convert company revenue into workflow savings without a causal model;
- infer labor cost from headcount alone;
- use a national denominator for one location;
- present estimated private-company financials as known;
- mix fiscal-year and calendar-year values without labeling them.

If public financials are unavailable, mark `not_public`, use scenario ranges only where necessary, and identify the minimum client inputs needed for a quote.

## Journey and friction analysis

Map observable journeys before proposing technology:

1. entry point;
2. form, call, email, document or portal;
3. actor and handoff;
4. system or file created;
5. approval or decision;
6. follow-up, exception and status communication;
7. evidence retained;
8. outcome.

Separate:

- `OBSERVED`: visible in an official public path or client material;
- `INFERRED`: a defensible hypothesis linked to evidence;
- `UNKNOWN`: a discovery question.

Use public reviews or social comments only to identify themes worth validating. Never treat an individual complaint as proof of a systemic internal failure.

## Procurement and contractor readiness

Assess whether ZEN can realistically be bought, not only whether automation is useful.

Evidence of willingness includes:

- active or recent RFPs, RFIs, bids, grants or modernization programs;
- published vendor registration and purchasing routes;
- current managed-service, consulting, integration or technology partners;
- recurring contractor roles or outsourced operating functions;
- official ecosystem marketplaces or approved connectors;
- budget language for professional services, technology or process improvement;
- executive priorities that require implementation capacity beyond current staffing.

Record:

- likely executive sponsor, operational owner, IT/security reviewer, finance/procurement approver and end users;
- probable buying route and contract vehicle;
- budget timing and decision window;
- incumbent, partner or channel strategy;
- registration, insurance, security, data, accessibility and legal prerequisites;
- barriers, switching costs and change resistance;
- readiness as `high`, `moderate`, `low` or `unknown`.

Silence is not unwillingness. If no buying route is public, use `unknown`.

## Evidence-to-hypothesis discipline

Build every pain hypothesis as:

```text
Evidence -> observed operating pattern -> bounded friction hypothesis
-> feasible solution lane -> measurable validation question
```

Example:

```text
Official site exposes six downloadable application PDFs
-> intake begins as unstructured documents
-> re-keying and status chasing are plausible but unverified
-> structured form + case record + exception queue
-> count submissions, handoffs and minutes during a two-week baseline
```

Do not jump from “uses PDFs” to a savings figure without volume, time and exception assumptions.

## Completion standard

Enterprise research is complete enough to design when:

- entity and scope are resolved;
- all coverage domains have a status and evidence or gap note;
- material current facts use direct sources;
- system and channel claims have evidence states and dates;
- public financial availability is explicitly classified;
- procurement readiness and buying roles are addressed;
- at least 12 evidence-linked opportunity candidates exist;
- the top three to five candidates have integration, control and measurement paths;
- unresolved items are converted into discovery questions;
- `validate_research_profile.py` passes.
