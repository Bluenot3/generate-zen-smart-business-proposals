# Workflow Discovery and Prioritization

## Contents

1. Universal value pools
2. Candidate specification
3. Prioritization
4. Evidence-to-opportunity chain
5. Outcome grouping
6. Solution lanes
7. Minimum workflow card

## Universal value pools

Search for repeated work in:

- intake, forms and document handling;
- onboarding, credentials and access provisioning;
- report pulling, compilation, commentary and distribution;
- approvals, reimbursements and purchasing;
- exceptions, escalations and status chasing;
- schedule, staffing and resource coordination;
- facilities, maintenance and SLA routing;
- inventory, fulfillment and discrepancy review;
- member/customer requests and service recovery;
- vendor documents, renewals and compliance;
- donor, recruit, applicant or prospect outreach;
- meeting notes, action items and evidence capture;
- audit preparation and retention;
- knowledge lookup and policy guidance.

## Candidate specification

For every candidate record:

- evidence IDs and bounded pain hypothesis;
- business outcome;
- trigger and cadence;
- annual volume;
- current actors and handoffs;
- current minutes per case;
- current tools and file types;
- structured data available;
- target record;
- target managed minutes;
- integration lane;
- exception rate;
- human decision owner;
- evidence retained;
- control or privacy risk;
- implementation complexity;
- measurable success metric.

## Prioritization

Map at least 12 candidates for enterprise and public-sector work. Score each dimension 1–5:

- frequency;
- labor burden;
- number of people and handoffs;
- data readiness;
- integration feasibility;
- exception predictability;
- strategic visibility;
- buyer priority;
- procurement fit;
- time to value;
- control risk, reverse-scored;
- implementation effort, reverse-scored;
- change resistance, reverse-scored.

Run `scripts/score_opportunities.py` so ranking is reproducible. It returns a raw opportunity score and a confidence-adjusted score. Rank quick wins by high recurring effort, structured inputs, stable rules, safe reversibility, known ownership, low integration friction and a plausible buying route.

Do not automatically select the largest modeled savings row. Prefer the strongest intersection of evidence, value, feasibility, control safety, executive relevance and implementation fit.

## Evidence-to-opportunity chain

Every selected opportunity must show:

```text
evidence or labeled assumption
-> operating pattern
-> bounded pain hypothesis
-> solution lane
-> before/after measurement
-> commercial and technical discovery gate
```

An opportunity may use a model assumption, but low-confidence assumptions must reduce its ranking and remain visible in the client evidence layer.

## Outcome grouping

Group selected opportunities under:

1. time and labor capacity;
2. direct spend or future cost avoidance;
3. service, throughput or revenue support;
4. risk, evidence and decision quality.

Keep financial classes separate. Do not add risk reduction, recovered capacity and revenue opportunity into one total.

## Solution lanes

Select among:

1. native workflow automation;
2. API or approved connector;
3. secure vendor-hosted invitation;
4. governed RPA when permitted;
5. AI classification/summarization with human review;
6. system-generated document/evidence;
7. dashboard, alerts and exception queue;
8. human exception path.

Never force a process into AI when a deterministic rule or native workflow is safer and cheaper.

## Minimum workflow card

A client-facing workflow card must state:

- evidence class and confidence;
- what is automated;
- what remains human;
- before/after time;
- annual volume or scenario;
- recovered hours/value;
- required systems/integration;
- pilot metric.
