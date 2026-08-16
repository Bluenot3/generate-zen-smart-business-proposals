# Research and Evidence Protocol

## Contents

1. Source priority
2. Recency and observation windows
3. Evidence ledger
4. Systems evidence
5. Company metrics
6. Location-specific proposals
7. Public-data limitations
8. Citation presentation

## Source priority

Use the newest applicable source in this order:

1. company filings, annual reports, investor relations, official newsroom and official website;
2. official government, regulator, standards body or nonprofit federation;
3. official technology-provider documentation and named customer case studies;
4. official careers pages and recent job postings;
5. credible industry datasets or trade associations;
6. reputable third-party reporting when primary sources are unavailable.

Search results, snippets, AI summaries and unsourced aggregators are discovery aids, not final evidence.

If an official or vendor page contains contradictory timing, counts or labels, use the most directly supported body text, corroborate it elsewhere or omit the disputed detail. Record the contradiction in the evidence notes.

Resolve the exact entity, parent/affiliate relationship, location and operating scope before merging sources. A source about a parent company, federation, franchise system or national association does not automatically describe one subsidiary, franchise, chapter or location.

## Recency and observation windows

Use the newest applicable information and state the period:

- filings, budgets and audits: latest completed reporting period plus newer interim material when available;
- official strategy and transformation initiatives: current plan or newest authoritative update;
- job postings: prefer current or recent postings and record the posting date;
- vendor case studies: treat historical use as historical until corroborated;
- websites and forms: record the access date;
- social-channel activity: use a stated 30-, 60- or 90-day observation window;
- solicitations and awards: distinguish active, forecast, closed, expired and completed;
- technology traces: record the observation date and the exact capability signaled.

Do not use a stale source merely because it contains a more convenient number.

## Evidence ledger

Record each material claim with:

| Field | Requirement |
|---|---|
| `id` | Stable short identifier |
| `claim` | Exact fact being supported |
| `value` | Number or concise value when applicable |
| `kind` | `public_fact`, `derived_metric`, `model_assumption`, `client_verified` |
| `source_title` | Human-readable primary-source title |
| `source_url` | Direct page/PDF URL |
| `source_class` | `primary`, `government`, `official_vendor`, `credible_secondary`, or `client_material` |
| `source_date` | Publication, filing or event date |
| `accessed` | Current research date |
| `confidence` | `high`, `moderate`, `low`, `unknown` |
| `notes` | Scope, exclusions, calculation or caveat |

If an official web page has no publication date, record `date_status: undated` and the access date rather than inventing a date.

For current facts, verify that a newer annual or quarterly source has not superseded the value. Distinguish the date published from the period the fact covers.

## Systems evidence

Classify every named platform:

- `CONFIRMED`: explicit current statement from the company or provider.
- `STRONG SIGNAL`: recent company job posting, technical documentation or multiple corroborating current sources.
- `HYPOTHESIS`: plausible architecture used only as a design option.
- `DISCOVERY QUESTION`: must be resolved before scoping or pricing.

Never promote a hypothesis into prose such as “the company uses X.” Write “if the existing X environment is confirmed” or keep the design platform-agnostic.

A vendor announcement that a platform was selected proves selection or rollout intent, not completed deployment, current scope, API availability or write access. State each of those separately.

## Company metrics

Prefer operational denominators that connect to a workflow:

- locations, facilities or branches;
- employees, associates, volunteers or FTEs;
- transactions, visits, members, applications, cases or shipments;
- inventory, assets, vendors, programs or campaigns;
- public administrative workload or reporting cadence.

Do not convert a national network figure into an internal client volume without an explicit model assumption. Do not infer labor time from headcount alone.

For private entities with no official financial disclosure, state `not_public`. Do not elevate third-party revenue or employee estimates beyond low-confidence discovery signals.

## Location-specific proposals

Research the named location and its operational role. Use:

- official branch/store/facility pages;
- maps and publicly visible floor/site information;
- local services, departments and hours;
- applicable local/state rules;
- location-specific job postings.

When exact geometry is unavailable, label the 3D scene a concept visualization rather than a literal floor plan.

## Public-data limitations

If exact workflow volume or labor time is unavailable:

1. use a transparent scenario range;
2. show the formula;
3. label it `MODEL ASSUMPTION`;
4. include the discovery question needed to replace it;
5. avoid wording such as “will save” until measured.

Use “modeled recovered capacity,” “illustrative opportunity,” or “validation target.”

Absence of evidence is not evidence of absence. Use `not observed`, `not public` or `unresolved`; do not write that a channel, system, vendor or process does not exist unless a reliable source establishes it.

## Citation presentation

Place concise source markers near material numbers and a readable source strip or evidence page in the final artifact. Include direct links in the digital/PDF version. Keep source text smaller than body copy but legible at normal view.
