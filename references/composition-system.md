# Composition System

`assets/templates/zen-poster.css` is the deterministic layout engine. This file
is its grammar: the block vocabulary, the density budget, and the build loop.

Compose by assembling documented blocks. Do not hand-tune font sizes, and do not
invent parallel styling — the type scale and spacing are already tuned to pass
the 100% and 50% zoom legibility tests.

## Contents

1. Build loop
2. Page skeleton
3. Density budget
4. Block vocabulary
5. Canvas geometry
6. Reading-speed test
7. Composition failures

---

## 1. Build loop

```bash
# 1. compose poster.html against the stylesheet
# 2. render
python3 scripts/render_html.py poster.html --png executive.png --pdf executive.pdf \
    --width 2400 --height 3400

# 3. gate it
python3 scripts/visual_qa.py poster.html --png executive.png \
    --audit savings-audit.json --json qa-report.json

# 4. fix every FAIL, review every WARN, re-render
```

Never deliver a page that has not passed `visual_qa.py`. It mechanically catches
clipped text, undersized type, contrast failures, broken art, placeholder copy,
ASCII arrows, a missing concept tag and figures that drifted from the audited
model.

A clean automated run is necessary, not sufficient. The human gates in
`quality-gates.md` still apply.

---

## 2. Page skeleton

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <title>ZEN × Client — Smart Business Solution</title>
  <link rel="stylesheet" href="zen-poster.css">
  <style>
    :root {
      --brand-primary: #1b4f9c;   /* from brand-tokens.json */
      --brand-secondary: #e8112d;
      --brand-accent: #f2a900;
      --ground: #060c18;          /* brand's own dark neutral */
      --canvas-w: 2400px;
      --canvas-h: 3400px;
    }
  </style>
</head>
<body>
<div class="page">           <!-- add class="page grid" for a blueprint world -->
  <header class="masthead">…</header>
  <section class="headline">…</section>
  <div class="strip">…</div>          <!-- verified scale metrics -->
  <div class="hero-row">…</div>       <!-- isometric world + anchor metric -->
  <div class="section-head">…</div>
  <div class="wedges">…</div>         <!-- the automations -->
  <div class="flow-row">…</div>       <!-- current path → governed path -->
  <div class="split">…</div>          <!-- pilot gates + guardrails -->
  <div class="ask">…</div>
  <footer class="footer">…</footer>
</div>
</body>
</html>
```

Order is deliberate: identity → claim → scale → world → mechanism → change →
proof → ask → evidence. Reorder only with a reason.

---

## 3. Density budget

Hard limits for the executive layer. Exceeding them is the single most common
cause of an unreadable page.

| Element | Limit |
|---|---|
| Display headline | 2 lines, ≤ 9 words |
| Operating thesis | 1 sentence, ≤ 24 words |
| Scale metrics in the strip | 4 |
| Anchor metric | 1, with its formula visible |
| Wedge cards | 3–5 (`visual_qa.py` warns above 5) |
| Hero anchors | 3–5, matching the wedge count exactly |
| Words per wedge before/after cell | ≤ 26 |
| Flow chain steps | ≤ 6 per side |
| Pilot gates | 4–6 |
| Guardrails | 5 |
| Source line | ≤ 3 lines |

**When content exceeds the budget, cut it or move it to the evidence sheet.
Never shrink the type.** That rule is the difference between the Ulta benchmark
and a dense page nobody reads.

---

## 4. Block vocabulary

### Masthead

```html
<header class="masthead">
  <div class="masthead-left">
    <div class="zen-mark">Z</div>
    <div>
      <div class="zen-name">ZEN AI Co.</div>
      <div class="zen-sub">Arsenal · Smart Business Solutions</div>
    </div>
  </div>
  <div class="client-lockup">
    <img src="assets/client-logo.svg" alt="Client">   <!-- official asset only -->
  </div>
</header>
```

### Headline

```html
<section class="headline">
  <div class="eyebrow">Concept proposal for Client Name</div>
  <h1 class="display">Turn every intake signal
    <span class="turn">into owned, measured action.</span></h1>
  <p class="thesis">One structured intake, one live record, one named owner —
    <em>without replacing the systems already working.</em></p>
</section>
```

The second headline line carries the brand gradient. It is the strongest brand
moment on the page; make it the words that matter.

### Scale strip

```html
<div class="strip">
  <div class="stat">
    <span class="pill public">Public</span>
    <div class="stat-value">8</div>
    <div class="stat-label">Locations</div>
  </div>
  …
</div>
```

Every metric carries a provenance pill. No exceptions.

### Hero + anchor metric

```html
<div class="hero-row">
  <div class="hero">
    <img src="assets/hero-isometric.png" alt="">
    <div class="anchor" style="left:31%;top:44%"><span class="n">1</span>Intake</div>
    <div class="anchor" style="left:62%;top:31%"><span class="n">2</span>Routing</div>
    <div class="anchor" style="left:74%;top:63%"><span class="n">3</span>Records</div>
    <div class="hero-caption">
      <div class="hero-thesis">One governed record across every location.</div>
      <span class="concept-tag">Concept visualization</span>
    </div>
  </div>

  <div class="anchor-card">
    <span class="pill modeled">Modeled</span>
    <div>
      <div class="anchor-value">3,233</div>
      <div class="anchor-unit">hours / year</div>
    </div>
    <pre class="formula">500 cases × 125 min ÷ 60
  = 1,042 h/year
<span class="out">1,042 h × $30–$45 = $31.3K–$46.9K</span></pre>
    <p class="caveat">Recovered capacity, not cash savings. Volumes and rates
      are model assumptions pending a client time study.</p>
  </div>
</div>
```

Anchors are numbered and map 1:1 to the wedge cards. `visual_qa.py` warns on a
mismatch. Anchor coordinates for a generated scene come from
`build_isometric.py --anchors`.

### Wedge cards

```html
<div class="wedges">
  <article class="wedge" data-n="01">
    <div class="wedge-head">
      <span class="wedge-n">01</span>
      <h3 class="wedge-title">Volunteer intake</h3>
    </div>
    <div class="ba">
      <div class="now"><h4>Current path</h4>
        <p>Generic inbox, printed PDF, handwritten signature, re-keying.</p></div>
      <div class="next"><h4>Governed path</h4>
        <p>Structured form creates the case, assigns an owner, starts the clock.</p></div>
    </div>
    <div class="wedge-foot">
      <span class="human"><b>Human:</b> site manager accepts the volunteer</span>
      <span class="kpi">KPI: time-to-owner · cycle time</span>
    </div>
  </article>
</div>
```

Add `class="wedges three"` for a three-across row. Every wedge names the human
who still decides and the KPI that proves the change.

### Flow chains

```html
<div class="flow-row">
  <div class="flow now">
    <div class="flow-head"><span class="flow-title">Current path</span>
      <span class="pill risk">Hypothesis</span></div>
    <div class="chain">
      <span class="step">Generic inbox</span><span class="sep">›</span>
      <span class="step">Manual triage</span><span class="sep">›</span>
      <span class="step">PDF + signature</span>
    </div>
    <p class="flow-note">Where do ownership and status live today?</p>
  </div>

  <div class="flow-arrow">→</div>

  <div class="flow next">…</div>
</div>
```

Use the real `→` glyph or `.flow-arrow`. Typed `->` is flagged by
`visual_qa.py` — it is what makes a page look unfinished.

### Pilot gates and guardrails

```html
<div class="split">
  <div class="panel">
    <h3 class="panel-title">12-week proof</h3>
    <div class="gates">
      <div class="gate"><div class="gate-value">≥20%</div>
        <div class="gate-label">cycle-time reduction</div></div>
      …
    </div>
  </div>
  <div class="panel">
    <h3 class="panel-title">Operating guardrails</h3>
    <ul class="checks">
      <li>Human approval for every eligibility decision.</li>
      …
    </ul>
  </div>
</div>
```

### Ask and footer

```html
<div class="ask">
  <div>
    <div class="ask-label">Decision requested</div>
    <div class="ask-text">Authorize a 45-minute workflow baseline session.</div>
  </div>
  <div class="legend">
    <span class="pill public">Public</span>
    <span class="pill derived">Derived</span>
    <span class="pill modeled">Modeled</span>
    <span class="pill verified">Client-verified</span>
  </div>
</div>

<footer class="footer">
  <p class="sources">Primary sources accessed <!-- date -->: …
    Concept proposal — not a claim of current deployment or client endorsement.</p>
  <div class="zen-footer">ZEN AI Co.<br>arsenal.world</div>
</footer>
```

The concept-proposal disclosure is mandatory.

---

## 5. Canvas geometry

| Deliverable | `--canvas-w` × `--canvas-h` | Notes |
|---|---|---|
| Tall executive poster | 2400 × 3400 | Default. Ulta-style single sheet |
| Letter portrait | 2550 × 3300 | 300 PPI print |
| Tabloid portrait | 3300 × 5100 | Dense two-layer work |
| Evidence sheet | 2400 × 3400 | Companion to the executive sheet |
| Presentation | 2560 × 1440 | Use `.strip`/`.wedges three`; drop the tall stack |

Always pass matching `--width/--height` to `render_html.py` and `visual_qa.py`.
`visual_qa.py` reports the real content height, so if the page overflows, it
tells you the exact height to set — or that you need to cut.

---

## 6. Reading-speed test

Inspect the rendered PNG at each speed:

- **2 seconds** — client identity, ZEN, and one decisive thesis.
- **10 seconds** — the anchor metric, the automations, the flagship change.
- **30 seconds** — what changes, what stays human, how value is measured.
- **2 minutes** — formulas, systems, controls, sources, discovery gates.

Then view at 50% zoom and at phone width. If the thesis and headline metrics are
not legible without zooming, the page is over-dense — return to §3.

---

## 7. Composition failures

| Symptom | Cause | Fix |
|---|---|---|
| Everything competes; no focal point | Too many equally weighted panels | Enforce §3; one dominant hero and one anchor metric |
| Reads as a ZEN template with a logo | Ground and palette left at defaults | Derive `--ground` from the brand's dark neutral; build the client's material world |
| Looks flat and cheap | Only flat fills, no depth | Keep the page's radial brand glow; use raised surfaces and hairlines |
| Numbers feel unsupported | Formula hidden or absent | Every anchor metric shows `.formula` |
| Dense and unreadable | Content pushed in rather than cut | Move to the evidence sheet; never shrink type |
| Big empty gap at the bottom | Canvas taller than the content | `visual_qa.py` reports fill %; reduce `--canvas-h` |
| Looks unfinished | Typed `->`, inconsistent caps, stray placeholder | Run `visual_qa.py`; fix every FAIL |
| Art and text tell different stories | Scene blocked before workflows chosen | Select opportunities first, then block the scene |
