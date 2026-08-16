# Intake and Entity Resolution

A Smart Business Solution starts from whatever the user happens to have: a URL, a
PDF, a pasted paragraph, a screenshot, a company name, or nothing but a logo.
This file turns any of those into a resolved entity and a research starting point.

## Contents

1. Accepted inputs
2. The intake sequence
3. Entity resolution
4. Scope resolution
5. Extracting the brief from unstructured input
6. What to ask the user
7. Working with restricted network access
8. Intake record

---

## 1. Accepted inputs

| Input | First move | Yields |
|---|---|---|
| **Website URL** | `extract_brand.py --url` (or fetch, save, `--html`) | Brand tokens, logo, palette, platform signals, public forms |
| **PDF** (capability deck, annual report, RFP, brochure) | `ingest_context.py` to extract text, metadata, embedded images and colors | Self-description, scale figures, named systems, brand assets |
| **Pasted text** (email thread, meeting notes, process description) | `ingest_context.py --text` | The workflow narrative — often the highest-value input of all |
| **Screenshot / photo** | Read the image directly; describe premises, fixtures, signage | Scene grounding for Mode A isometric work |
| **Company name only** | Entity resolution first (§3), then research protocol | Everything downstream |
| **Existing proposal or deck** | Read it, then treat as a baseline to beat | Prior positioning, pricing posture, known pain |
| **Document set / folder** | `ingest_context.py --dir` | Combined corpus with provenance per file |

Multiple inputs are better than one. A URL gives brand and platform signal; a
pasted process description gives the workflow that actually earns the money.

---

## 2. The intake sequence

1. **Inventory** what the user supplied, and name what is missing.
2. **Resolve the entity** (§3) before any research. Never skip this.
3. **Resolve the scope** (§4) — which locations, business units, processes.
4. **Extract the brief** (§5) — offer, audience, format, deadline.
5. **Acquire brand** — `extract_brand.py` → `brand-tokens.json`.
6. **Hand off to research** — `references/research-protocol.md`.

Do not begin design until steps 1–5 are complete. Every hour of rework on these
proposals traces back to a skipped resolution step.

---

## 3. Entity resolution

The single most damaging failure in this work is producing a beautiful proposal
for the wrong organization. Names collide constantly.

Resolve and record:

- **Exact legal or public name.** "YMCA of Greater Seattle" is a different buyer
  from "YMCA of the USA."
- **Entity type.** Corporation, franchise, independent association, chapter,
  agency, nonprofit, cooperative, sole proprietor.
- **Parent and affiliate structure.** Who actually signs, and who sets policy.
  Federated nonprofits and franchise systems buy very differently from
  corporate-owned chains.
- **Which entity holds the pain.** The national body may set the process while a
  local association lives with it.
- **Domain ownership.** Confirm the website belongs to this exact entity and not
  a parent, a chapter or a similarly named organization.

Red flags that demand explicit confirmation before proceeding:

- The name contains "of Greater / of Metro / of the / National / Association."
- Multiple independent organizations share the brand (YMCA, Boys & Girls Clubs,
  Goodwill, United Way, Rotary, most franchises).
- The user gave a location but the site is national.
- Search returns several plausible organizations in different states.

If ambiguity survives, ask. One question costs a minute; a misdirected proposal
costs the account.

---

## 4. Scope resolution

Record before research:

- **Locations in scope.** One site, a region, or the whole network?
- **Business units.** Which departments does the proposal touch?
- **Process focus.** Did the user name a specific pain, or is discovery open?
- **Audience.** Operator, executive sponsor, CFO, IT/security, board.
- **Commercial posture.** Concept piece, active pursuit, or response to an RFP?

Scope drives the savings denominator. "3.27 hours per club per week" and
"$2.74M across 1,521 stores" are the same arithmetic at different scopes — and
getting the scope wrong invalidates every number on the page.

---

## 5. Extracting the brief from unstructured input

When the user pastes a process narrative — as in the volunteer-screening
exemplar — mine it systematically. Pull out:

- **Every actor.** Who touches the work, and is it their actual job?
- **Every handoff.** Each transfer between people or systems is a countable step.
- **Every channel switch.** Phone → email → PDF → portal. Switches are where
  time and data integrity are lost.
- **Every wait state.** "Sits for a week", "48–120 hours", "refreshes daily."
- **Every re-key.** The same facts entered more than once is the strongest
  automation signal there is.
- **Every artifact.** Forms, PDFs, spreadsheets, portals, inboxes.
- **Every decision.** And whether a human must keep making it.
- **Every stated volume or frequency.** "About ten emails a week per person."

That inventory maps directly onto the workflow rows in `savings-model.md` and
the before/after chain in the composition. A user-supplied narrative outranks any
industry benchmark — it is `CLIENT VERIFIED` input, so label it as such.

---

## 6. What to ask the user

Ask only what you cannot determine and what changes the work:

- Entity ambiguity that research cannot settle.
- Scope, when the savings denominator depends on it.
- Whether a named process is the target, or discovery is open.
- Whether internal figures they have quoted may be used on the artifact.

Do not ask about aesthetics that official brand assets already answer. Do not
block on details you can proceed under a stated assumption for — state the
assumption on the artifact and put it on the discovery list.

---

## 7. Working with restricted network access

Egress is often blocked or partial. Design for that:

- Use the agent's own web tooling to retrieve pages, save the HTML, and run
  `extract_brand.py --html saved.html --base-url https://…`. Identical output.
- If nothing can be retrieved, say so plainly. Build from user-supplied material
  and mark every brand token `UNVERIFIED — confirm against official assets`.
- Never invent a hex value, a logo or a font to fill a gap. A restrained neutral
  treatment labeled as unverified is honest; a confidently wrong brand is not.
- Never present an AI-approximated logo. Leave the lockup empty with a note
  before shipping a redrawn mark.

---

## 8. Intake record

Record the resolved intake before research begins, so downstream artifacts
inherit it:

```json
{
  "resolved_entity": {
    "legal_name": "",
    "common_name": "",
    "entity_type": "",
    "parent_or_affiliation": "",
    "signing_entity": "",
    "confidence": "CONFIRMED | STRONG SIGNAL | HYPOTHESIS",
    "resolution_evidence": ["url + access date"]
  },
  "scope": {
    "locations_in_scope": "",
    "business_units": "",
    "process_focus": "",
    "savings_denominator": ""
  },
  "brief": {
    "audience": [],
    "format": "",
    "assurance_tier": "standard | enterprise | public-sector",
    "commercial_posture": "",
    "deadline": ""
  },
  "inputs_supplied": [
    {"type": "url | pdf | text | image", "ref": "", "provenance": "CLIENT VERIFIED | PUBLIC"}
  ],
  "open_questions": []
}
```

Carry `resolved_entity` and `scope` into `research-profile.json` unchanged.
