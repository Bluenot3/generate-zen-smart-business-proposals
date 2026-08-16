# Systems, Digital Channels and Integration Intelligence

## Contents

1. Systems evidence rules
2. Technology category inventory
3. Microsoft, Google and collaboration-suite detection
4. Website, forms and portal audit
5. Social and public-channel audit
6. Paper-heavy and fragmented-workflow signals
7. Integration feasibility
8. Client-facing presentation

## Systems evidence rules

Record capabilities and scope, not only vendor names.

| State | Standard |
|---|---|
| `confirmed` | Current explicit statement from the target, current configuration evidence supplied by the client, or an official vendor record that proves the named capability and scope |
| `strong_signal` | Recent job posting, current public form/portal, DNS or technical trace, or multiple corroborating sources that strongly indicate a capability but not full deployment |
| `hypothesis` | Plausible option used only for architecture planning |
| `discovery_question` | Unknown that must be resolved before scoping, pricing or integration claims |

For every record capture:

- platform or capability category;
- evidence state and evidence IDs;
- date of the newest signal;
- organization, business-unit and location scope;
- capabilities actually supported by the evidence;
- capabilities not established by the evidence;
- plausible integration lanes;
- licensing, access, security and ownership questions.

An old vendor case study proves historical use, not current deployment. A hiring requirement proves role demand or experience preference, not production access. A public portal proves an external journey, not its internal system of record.

## Technology category inventory

Research the categories that affect proposed workflows:

- collaboration and productivity;
- identity and access;
- email, calendar and messaging;
- documents, forms, e-signature and records;
- workflow, integration and RPA;
- CRM, donor, member or constituent management;
- ERP, accounting, procurement and expense;
- HRIS, ATS, learning and credentialing;
- POS, payments, ecommerce and ticketing;
- customer/member service and contact center;
- scheduling, booking, workforce and facilities;
- BI, reporting, data warehouse and analytics;
- CMS, marketing automation and social publishing;
- cloud, security, data-loss prevention and audit;
- industry-specific core platforms.

Do not force every category into the proposal. Inventory what matters to the selected workflows.

## Microsoft, Google and collaboration-suite detection

Use the narrowest supported statement.

### Microsoft evidence

Examples include:

- official documents or job postings naming Microsoft 365, Teams, SharePoint, Power Platform, Dynamics, Azure or Entra;
- public Forms or Bookings URLs;
- an official vendor case study naming the target and capability;
- Microsoft email-protection MX records.

Microsoft MX records support “Microsoft-hosted email is a strong signal.” They do not prove Teams, SharePoint, Power Automate, Power BI, premium connectors, write access, tenant policy or available licenses.

### Google evidence

Examples include:

- official documents or job postings naming Google Workspace, Drive, Docs, Sheets, Forms, Apps Script, Looker or Google Cloud;
- public Google Forms, Drive or Calendar journeys;
- Google-hosted mail MX records;
- official Google customer evidence.

Google MX records support “Google-hosted email is a strong signal.” They do not prove Apps Script permissions, Drive structure, Workspace edition, Looker access or organization-wide use.

### Mixed environments

Treat mixed evidence as normal. Record capability by unit and use case. Do not force a false Microsoft-versus-Google binary when the entity may use Microsoft for identity and email, Google for public forms, Salesforce for CRM, and a vertical platform for core operations.

### Required discovery questions

Before final architecture or pricing, confirm:

- tenant and environment ownership;
- editions and licenses;
- connector/API availability;
- identity, MFA, conditional-access and guest policies;
- data-loss prevention, retention and records policy;
- service accounts, application registration and approval route;
- sandbox/test environment;
- data residency and prohibited data classes;
- support owner and change-management process.

## Website, forms and portal audit

Audit the public service surface from a real user’s perspective:

- official domain, mobile behavior and current branding;
- page freshness, broken paths and duplicate information;
- navigation to membership, application, booking, donation, ticketing, payment or support;
- structured form versus PDF, email, phone or image-upload intake;
- confirmation, status, next-step and reminder behavior;
- authentication and accessibility cues;
- embedded vendor, CMS, analytics or marketing technology signals;
- privacy notice, consent language and sensitive-data handling;
- public knowledge quality and repeated FAQ opportunities.

Do not submit forms, create accounts, trigger messages or alter records unless the user explicitly authorizes it. Passive inspection is sufficient for prospect research.

Record each journey as observable steps, artifacts, probable handoffs, unknowns and a measurement plan. A downloadable PDF can remain valid evidence or disclosure; the problem is using an attachment as the operational database.

## Social and public-channel audit

Inventory official:

- website/news;
- LinkedIn;
- Facebook;
- Instagram;
- YouTube;
- TikTok;
- X;
- event calendars;
- Google Business or relevant listings;
- email newsletter and SMS opt-in;
- community, member or donor portals.

Use a stated 30-, 60- or 90-day observation window. For each channel record:

- official URL and verification basis;
- active, inactive, not found, unverified or not applicable;
- posts observed and approximate cadence;
- content mix;
- brand and information consistency;
- calls to action and destination quality;
- responsiveness signal when publicly visible;
- audience/engagement metric only when directly observable;
- operational opportunity;
- evidence IDs and observation dates.

Do not compare raw follower counts across platforms as an operational KPI. Do not infer lead quality, conversion or staff responsiveness from unavailable metrics.

Score professionalism from 0–5 only as a transparent rubric:

1. incomplete, stale or inconsistent;
2. basic presence with limited cadence or weak paths;
3. current and coherent but mostly broadcast-only;
4. active, branded, useful calls to action and consistent information;
5. coordinated channels with clear conversion/service paths and measurable owned-data capture.

Keep the score subordinate to the actual evidence.

## Paper-heavy and fragmented-workflow signals

Potential signals include:

- downloadable forms that require print, scan, photograph or email;
- instructions to call or email for routine status;
- repeated event or policy details copied across channels;
- generic inboxes with no case or reference number;
- manual renewal, credential or document reminders;
- spreadsheet templates exchanged as attachments;
- meeting packets or reports manually compiled from multiple files;
- staff roles emphasizing report compilation, re-keying or status coordination.

Call these `signals`, not confirmed internal process facts. If the user explicitly asks to assume a paper-heavy environment, label the assumption and show how discovery will test it.

## Integration feasibility

Use the safest feasible lane:

1. native platform workflow;
2. documented API, OAuth application or certified connector;
3. secure vendor-hosted invitation or deep link;
4. controlled file exchange or scheduled import/export;
5. governed RPA only when permitted and supportable;
6. AI classification, extraction or summarization with human review;
7. human exception queue for unsupported or high-risk cases.

For each lane state:

- read/write direction;
- system of record;
- required license and owner;
- data classes;
- approval and exception boundary;
- audit evidence;
- failure and rollback behavior;
- what remains unverified.

Never imply universal portal submission. Never design automation to bypass MFA, CAPTCHA, access controls, vendor terms or records requirements.

## Client-facing presentation

Show a concise system-confidence map:

- `CONFIRMED`: safe to name as current;
- `SIGNAL`: present as evidence to validate;
- `OPTION`: proposed platform-agnostic lane;
- `QUESTION`: blocks scope or price.

On the executive sheet, name only systems that materially improve buyer understanding. Put evidence, licensing, connector and security detail in the organization-intelligence appendix.
