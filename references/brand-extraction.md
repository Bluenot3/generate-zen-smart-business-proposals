# Brand Acquisition

The proposal must look like it came from inside the client's own brand system.
Identical logo, correct palette, right typographic feel, recognizable materials.
A generic ZEN template with a swapped logo is a failed deliverable.

## Contents

1. What "identically accurate" means
2. Running the extractor
3. Logo fidelity
4. Palette translation for a dark canvas
5. Typography
6. Beyond color: the material world
7. Verification checklist
8. When brand cannot be verified
9. Trademark boundaries

---

## 1. What "identically accurate" means

| Element | Standard |
|---|---|
| Logo | The official file, correct variant, correct clear space, undistorted, never redrawn or AI-generated |
| Color | Official values from a brand page, style guide or the site's own tokens — not eyedropped from a compressed screenshot |
| Type | The brand's actual typeface where licensing permits, otherwise a deliberate, close system-safe match |
| Materials | The textures, products, fixtures and environments the organization actually has |
| Tone | Their vocabulary for their own operations — "members" vs "guests" vs "clients" vs "residents" |

---

## 2. Running the extractor

```bash
# live fetch
python3 scripts/extract_brand.py --url https://example.org --out brand-tokens.json

# from pages the agent already retrieved (works with blocked egress)
python3 scripts/extract_brand.py --html home.html about.html site.css \
    --base-url https://example.org --out brand-tokens.json

# a saved directory of pages
python3 scripts/extract_brand.py --dir ./fetched --base-url https://example.org
```

Retrieve more than the homepage. Highest-value additional pages:

- **the stylesheet** — where the real design tokens live;
- **about / our story** — self-description and scale claims;
- **locations / facilities** — premises grounding for the isometric scene;
- **careers** — org structure, named systems, HR platform signals;
- **contact / get involved / volunteer** — the public intake surfaces that
  become automation opportunities;
- **press kit / brand / media** — official logo files and exact color values.

The extractor emits identity, ranked logo candidates, a role-assigned palette
with contrast checks, typography, social channels, public form surfaces and
platform signals. Every field needs human confirmation — read `review_required`.

---

## 3. Logo fidelity

Ranking, best first:

1. **Inline SVG in the page source.** Copy the vector directly. Perfect fidelity.
2. **Linked SVG file.** Download and embed.
3. **Press-kit / brand-page asset.** Usually the approved variant with guidance.
4. **High-resolution PNG** with transparency.
5. **`og:image` or apple-touch-icon.** Often a padded square lockup — usable but
   inspect for baked-in background.
6. **Favicon.** Last resort. Too small for a 2400px canvas.

Rules:

- Never stretch, recolor, rotate, add effects to, or place the mark on a busy
  background without its required clear space.
- Prefer the variant built for dark backgrounds when one exists. Do not invent
  one by inverting a color logo — that frequently breaks the brand.
- Never let an image model draw the mark. `visual_qa.py` cannot detect this;
  you must.
- If only a low-resolution raster exists, place it small in the masthead rather
  than large and soft.

Verify the downloaded file actually loads — `visual_qa.py` fails the build on any
image that does not render.

---

## 4. Palette translation for a dark canvas

Extracted brand colors are usually designed for white backgrounds. The poster
system is dark. Translate rather than paste.

The extractor computes `contrast_on_dark_ground` for each role. Read it.

- A brand color at **≥ 4.5:1** on the ground may be used for body text.
- **3.0–4.5:1**: large or bold text only.
- **Below 3.0:1**: fills, rules, glows, chart marks and the isometric world —
  never text.

`zen-poster.css` handles this for you: `--brand-primary` stays the true brand
value for fills, and `--brand-primary-text` is the automatically lightened form
for type. Use the `-text` variants for all typography and never hand-pick a
substitute hue.

Choosing the ground: derive it from the brand's own dark neutral when it has one
(the Ulta benchmark's near-black plum, City Fitness's navy, the gun club's
forest green). A brand-tinted ground is what makes the page feel like *their*
world rather than a ZEN template.

Keep the semantic provenance colors (`--public`, `--derived`, `--modeled`,
`--verified`, `--risk`) intact even when they clash with the brand palette. They
carry meaning, not decoration, and consistency across proposals matters more
than local harmony. Provenance is always reinforced by a text label, never
encoded by color alone.

---

## 5. Typography

- Use the brand typeface when it is licensed for this use and embeddable.
- Otherwise pick a deliberate match on axis: grotesk vs humanist vs geometric,
  and comparable weight and width. `Inter`/`Inter Tight` covers most modern
  grotesk brands; `Liberation Sans` is the guaranteed fallback everywhere.
- Set the stack in `--font-display`, `--font-body`, `--font-mono` only. Never
  override individual element fonts.
- Embed any webfont as a local file. A network font that fails to load silently
  changes every metric on the page.
- Keep `--font-mono` for formulas regardless of brand. Monospace is what makes
  arithmetic read as arithmetic.

---

## 6. Beyond color: the material world

The strongest brand signal is not the palette — it is the world. Capture:

- **Signature products, equipment and fixtures** the organization actually has.
- **Architecture and materials** — their buildings, floors, lighting, finishes.
- **Cultural motifs** — how they photograph their own people and spaces.
- **Their vocabulary** — the exact nouns they use for their operations.
- **Prohibited treatments** — anything the brand guidelines forbid.

Record these in a compact design-token sheet alongside `brand-tokens.json`, and
feed them into `[4 DETAIL]` of the isometric prompt.

---

## 7. Verification checklist

Before composition:

- [ ] The domain belongs to the exact resolved entity, not a parent or namesake.
- [ ] The logo is official, current, correctly variant, and loads at full size.
- [ ] Palette roles were confirmed against an official source, not only frequency.
- [ ] Every text color clears its contrast threshold on the actual ground.
- [ ] The ground is derived from the brand's own dark neutral where one exists.
- [ ] Typography is licensed, or a deliberate documented substitute.
- [ ] Terminology matches how the organization describes itself.
- [ ] Provenance colors are unchanged and labeled with text.
- [ ] Platform signals are classified, not stated as fact.

---

## 8. When brand cannot be verified

State it. Then:

- Use a restrained neutral treatment built on the ZEN system defaults.
- Mark brand tokens `UNVERIFIED` in the delivery notes.
- Leave the client lockup empty rather than inserting an approximated mark.
- Put "confirm official brand assets" at the top of the discovery list.

An honest neutral page is recoverable. A confidently wrong brand is not.

---

## 9. Trademark boundaries

- Use client marks only within the proposal produced for that client.
- Never carry one client's marks, palette or assets into another's proposal, and
  never into ZEN marketing material.
- Never imply endorsement, partnership or current deployment. The
  concept-proposal disclosure in the footer is mandatory —
  `visual_qa.py` warns when it is missing.
- The benchmark assets in `assets/benchmarks/` are internal calibration
  references only. Analyze their craft; never reuse their marks.
