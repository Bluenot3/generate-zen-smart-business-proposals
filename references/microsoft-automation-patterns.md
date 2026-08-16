# Microsoft Automation Patterns

Most American organizations already own Microsoft 365. That matters commercially:
the proposal is almost never "buy a new platform." It is "use the licences you
already pay for, with a governed layer on top." This file is the pattern library
behind that pitch.

## Contents

1. Why Microsoft-first
2. The core archetype: attachment chain → governed spine
3. Worked exemplar: volunteer background screening
4. Component map
5. The eight reusable patterns
6. Integration lanes — what you may and may not promise
7. Sensitive data rules
8. Non-Microsoft equivalents
9. Discovery questions

---

## 1. Why Microsoft-first

- The licences are usually already bought — Forms, Power Automate, SharePoint,
  Teams, Outlook and Power BI ship inside common M365 plans.
- It is an overlay, not a replacement. Nothing gets ripped out.
- Identity, permissions, audit and retention already exist in the tenant, so the
  security conversation starts from the client's own controls.
- It survives staff turnover: the process lives in the tenant, not in one
  person's inbox.

Never assume the stack. `extract_brand.py` surfaces public-surface signals
(`forms.office.com`, `*.sharepoint.com`, `login.microsoftonline.com`); classify
them per `systems-and-channels.md` as `CONFIRMED`, `STRONG SIGNAL`,
`HYPOTHESIS` or `DISCOVERY QUESTION`. A public form on `forms.office.com` proves
the tenant exists — not the licence tier, not Premium connector entitlement, and
not that any particular department uses it.

---

## 2. The core archetype: attachment chain → governed spine

Nearly every high-value automation in this catalogue is the same shape.

**Before — the attachment chain.** A request arrives through an unowned channel
(a generic inbox, a phone number, a downloadable PDF). One person triages it as a
side duty. Work moves as email attachments and re-keyed data. Status lives in
somebody's memory. Nobody can answer "where is this?" without asking. Delay is
invisible because no clock is running. The same facts get typed three or four
times into three or four systems.

**After — the governed spine.** One structured intake. One record that is the
single source of truth. Automatic routing to a named owner. An SLA clock that
starts on submission. Notifications where people already work. Exceptions routed
to an authorized human. Every state change captured as audit evidence.

**The tells that this archetype applies** — look for these in research:

- a downloadable PDF or Word form the public must print, sign, scan and email
  back (`extract_brand.py` reports these as `downloadable_document_intake`);
- a generic `info@` / `volunteer@` / `careers@` address as the front door;
- "allow 5–7 business days for a response";
- a third-party portal that emails results to a person rather than a system;
- a spreadsheet described as the system of record;
- one named individual who is the bottleneck for a process outside their job.

---

## 3. Worked exemplar: volunteer background screening

The reference implementation of the archetype. Use its structure — trigger,
record, routing, vendor handoff, evidence — as the template for new workflows.

### Before

1. A prospective volunteer finds a generic phone number or email address.
2. The message sits in a shared inbox. Triage is one person's side duty, so it
   waits a week or more.
3. The triager works out which site the volunteer wants and emails a **flat,
   non-fillable PDF**.
4. The volunteer downloads or prints it, completes it by hand, signs it,
   photographs or scans it, and emails it back.
5. The triager deciphers the handwriting and forwards it to the site manager.
6. The site manager confirms by email that the volunteer may proceed.
7. The triager re-keys the volunteer's details into the screening vendor's portal.
8. The vendor emails the volunteer a link to a **different** platform, where they
   re-enter everything they already wrote on the PDF — often the first they hear
   of this third party.
9. Results take roughly 48–120+ hours and are posted **only** in the vendor
   portal. Nobody is notified.
10. The triager refreshes the portal daily to spot completions.
11. On a pass, the triager emails the site manager, who then arranges next steps.
12. Handbook, orientation details and a first shift are coordinated by more email.

Roughly twelve handoffs and ten-plus emails per person involved, per week — to
place a volunteer for one day with a youth program.

### After

1. The volunteer reaches a "Volunteer" page that helps them pick a location, or
   locates the nearest sites for them from a general area.
2. They complete an **embedded Microsoft Form** — the same fields as the old PDF,
   now structured and validated. The PDF is retired as an intake device.
3. Submission triggers Power Automate, which:
   - creates the case record in a **SharePoint list** with an owner and a clock;
   - posts an **adaptive card in Teams** to the branch manager for that location;
   - sends the volunteer a confirmation that names the screening vendor and warns
     them an email from that third party is coming — so it is not a surprise.
4. The manager accepts or declines in Teams. Acceptance advances the case.
5. The screening request is submitted to the vendor **through the integration
   lane verified in discovery**. Sensitive identifiers go to the vendor directly,
   never through the intake form or email.
6. Results return to the SharePoint list. Item-level permissions mean each
   manager sees only their own location's volunteers.
7. On a clear result: a congratulatory email with the handbook and orientation
   material, a Teams notification to the manager, and a first shift proposed from
   the manager's Outlook calendar availability.
8. On an adverse or inconclusive result: no automated decision. The case routes
   to the authorized reviewer under the adverse-action procedure.
9. The original triager stays informed by exception and by digest — not by being
   the transport layer.

### What stays human

Eligibility and adverse-action decisions. Which volunteers a site accepts.
Anything touching a child's safety. AI and automation move information, start
clocks, and assemble evidence. People decide.

### Why it models cleanly

The before state is a countable chain of handoffs; the after state is a countable
chain of automated steps. That difference — per case, times annual cases — is the
recovered-capacity figure, and it is defensible because both endpoints are
observable. Model it with `scripts/calculate_savings.py` and keep the per-case
minute counts as `MODEL ASSUMPTION` until a client time study confirms them.

---

## 4. Component map

| Component | Role in the spine | Watch for |
|---|---|---|
| **Microsoft Forms** | Structured public or internal intake; replaces the PDF | Anonymous vs authenticated; no sensitive identifiers; attachment limits |
| **Power Automate** | The orchestration engine: trigger → route → notify → escalate | Standard vs Premium connectors; per-user vs per-flow licensing; API limits |
| **SharePoint list** | The case record and system of truth | Item-level permissions; 5,000-item view threshold; retention policy |
| **Dataverse** | Stronger relational record when SharePoint is outgrown | Premium licensing — never assume it is included |
| **Teams** | Where notifications and approvals meet people | Adaptive cards; channel vs chat; guest access limits |
| **Outlook / Exchange** | External correspondence, calendar coordination | Shared vs personal mailbox; send-as permissions |
| **Approvals** | First-class approve/reject with an audit trail | Reassignment and timeout behavior |
| **Power BI** | Volume, cycle time, SLA and exception reporting | Licensing for viewers, not just authors |
| **Power Apps** | Staff-facing interface when a list view is not enough | Premium licensing |
| **Bookings** | Self-service scheduling against real availability | Calendar permissions |
| **Entra ID** | Identity, groups, conditional access | Who is licensed, who is a guest |
| **Power Automate Desktop** | Last-resort RPA for portals with no API | Fragile; attended vs unattended licensing; flag as a risk |

---

## 5. The eight reusable patterns

Each names its trigger, record, actions, human control point and evidence.

**1. Structured intake and routing.** Form → record → owner assigned by rule →
notification → SLA clock. Replaces generic inboxes and downloadable PDFs.
*Human:* the owner accepts and can reassign.

**2. Approval with an audit trail.** Record reaches a threshold → Approvals card
in Teams → decision written to the record with actor and timestamp → downstream
action fires. Replaces "reply-all to approve."
*Human:* the approver, always named.

**3. Status and SLA visibility.** Clock starts on submission → reminders at
thresholds → escalation to a supervisor on breach → live dashboard. Replaces
"chasing" and daily portal refreshing.
*Human:* the supervisor decides on breach.

**4. External-party handoff.** Internal record → request to the vendor through
the verified lane → result returns to the record → parties notified. Removes the
human as a transport and re-keying layer.
*Human:* the reviewer handles adverse or inconclusive results.

**5. Document generation and distribution.** Approved record → document produced
from a template → routed for signature → filed to the record. PDFs become
*outputs* and evidence, never intake.
*Human:* signatory and content owner.

**6. Scheduled digest and reporting.** Recurrence → query the record store →
assemble the summary → deliver to Teams/email/dashboard. Replaces the weekly
manual report pull.
*Human:* the owner interprets and adds commentary.

**7. Exception triage.** Signal arrives → classified → severity suggested →
routed to the right queue → tracked to closure with evidence. Applies to
equipment faults, service issues, discrepancies, complaints.
*Human:* prioritization and any spend authorization.

**8. Availability and scheduling.** Approved record → read the owner's real
calendar availability → propose or book → confirm both sides → reminders.
Replaces multi-email scheduling threads.
*Human:* the calendar owner can decline or move.

Compose patterns; do not invent new ones for each client. The volunteer exemplar
is patterns 1 + 2 + 4 + 3 + 5 + 8 chained.

---

## 6. Integration lanes — what you may and may not promise

Before naming any integration in a proposal, classify the lane:

| Lane | Meaning | May you promise it? |
|---|---|---|
| **Native connector** | A supported Power Automate connector exists | Yes — state Standard or Premium |
| **Documented API** | Vendor publishes an API and the client can get credentials | Yes, conditional on credential access |
| **Structured file exchange** | SFTP/CSV/email-parse contract | Yes, with the schedule stated |
| **Inbound webhook** | Vendor can post results out | Yes, if the vendor confirms |
| **Screen automation** | No API; RPA against a UI | Only as an explicitly flagged risk |
| **No lane found** | Nothing verified | Discovery question — never a commitment |

Do not write "integrates with" until the lane is `CONFIRMED`. Write "integration
lane to be confirmed in discovery" and put it on the discovery list. An
undeliverable integration is the fastest way to lose the account after signature.

---

## 7. Sensitive data rules

Non-negotiable, and directly load-bearing in the volunteer exemplar:

- **Never collect SSN, date of birth, driver's licence or government ID in a
  Microsoft Form, an email or a general-purpose intake surface.** Those go
  directly to the screening vendor on their own secured platform. The
  orchestration layer carries the *case state*, not the identifiers.
- Collect the minimum necessary; justify every field that identifies a person.
- Use item-level permissions so a site manager sees only their own location.
- Set retention deliberately. Screening results usually have a defined lifespan.
- Adverse results follow the client's documented adverse-action procedure, with a
  human reviewer. No automated rejection.
- Where minors are involved, treat every design decision as safety-critical and
  keep authorized humans in the loop.

---

## 8. Non-Microsoft equivalents

The archetype is platform-independent. Map to whatever the evidence supports:

| Role | Microsoft | Google | Other common |
|---|---|---|---|
| Intake | Forms | Google Forms | Typeform, Jotform, Formstack |
| Orchestration | Power Automate | Apps Script, Workspace Flows | Zapier, Make, Workato, n8n |
| Record | SharePoint / Dataverse | Sheets / AppSheet | Airtable, Smartsheet, Notion |
| Notification | Teams | Chat | Slack |
| Mail / calendar | Outlook | Gmail / Calendar | — |
| Reporting | Power BI | Looker Studio | Tableau, Metabase |

If the evidence shows Google, propose Google. Proposing Microsoft to a
Google-native organization signals you did not do the research.

---

## 9. Discovery questions

Three that convert the model into a firm quote — carry these onto the artifact:

1. **Volume and time.** How many cases per year, and how many minutes does each
   handoff actually take today? (Converts `MODEL ASSUMPTION` to `CLIENT VERIFIED`.)
2. **Licensing and connectors.** Which M365 plan, and does it include the Premium
   connectors this design needs?
3. **The external lane.** Which vendors sit in this process, and what integration
   lane does each one actually support?

Then, as scope requires: who owns the record; what retention applies; who is the
authorized approver for each exception path; and which security review the
deployment must pass.
