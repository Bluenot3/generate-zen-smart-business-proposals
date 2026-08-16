# 3D Isometric Operating World

The hero image is the reason a Smart Business Solution stops someone. It must
show *this organization's actual operations* — not a stock office, not a generic
"AI network" abstraction, and never a world with invented signage.

## Contents

1. The two modes
2. Non-negotiables
3. Grounding the scene in evidence
4. Blocking plan before prompting
5. Camera, lighting, materials
6. The prompt architecture
7. Negative prompt
8. Mode A — premises worlds
9. Mode B — operations worlds
10. Industry scene vocabulary
11. Anchor labels
12. Inspection and repair
13. Failure modes

---

## 1. The two modes

| | Mode A — **Premises** | Mode B — **Operations** |
|---|---|---|
| When | The organization has physical locations that matter to the proposal: stores, clubs, gyms, branches, clinics, warehouses, plants, campuses | Fully distributed, online-only, professional services, associations, or the proposal targets a process rather than a place |
| Subject | A cutaway of the real building with its true operating zones | A constructed world where each platform is a department, system or function |
| Truth standard | Recognizable scale, entries and zones; correct function even where exact geometry is unknown | Honest depiction of the actual departments and handoffs in the workflow |
| Label | `CONCEPT VISUALIZATION` unless built from a published floor plan | `CONCEPT VISUALIZATION` always |

Both modes are the same visual language. The difference is whether the platforms
are *rooms* or *functions*. Never mix a fake storefront into a Mode B scene to
make it look more concrete.

---

## 2. Non-negotiables

- **No text of any kind in the generated image.** No signage, no screen UI text,
  no logos, no numbers, no pseudo-lettering, no wayfinding. Every word on the
  final artifact comes from the HTML layer. This is the single most common way
  these images fail — image models produce garbled glyphs that destroy the
  credibility of an otherwise flawless page.
- **No client logo rendered by the model.** Place the official asset in HTML.
- **No invented compliance or safety apparatus** (no fake fire systems, medical
  equipment or security infrastructure the organization does not have).
- **No recognizable real people.** Figures are anonymous, mid-action, generic.
- **Negative space is a requirement, not a leftover.** Reserve the lower third or
  one clear side for the thesis and anchor labels.

---

## 3. Grounding the scene in evidence

Before writing a prompt, collect and write down:

| Input | Where it comes from | What it fixes in the scene |
|---|---|---|
| Exterior photographs | Official site, maps street view, press kit | Roofline, materials, entrance, storey count |
| Interior photographs | Site galleries, social channels, reviews, news | Fixture style, lighting temperature, floor material |
| Department/zone list | Site navigation, "our facilities", service menus | Which platforms exist and their adjacency |
| Site or floor plan | Facility pages, leasing documents, public filings | Real geometry — the only way to drop the concept label |
| Equipment and assets | Program pages, equipment lists, service descriptions | Props that make the world specific |
| Staff roles | Careers pages, org descriptions | Who is standing where, doing what |
| Volume and scale | Public counts of locations, members, visits | Crowd density and building size |
| Brand materials | `brand-tokens.json`, brand guidelines | Palette, materials, cultural motifs |

If you cannot evidence a zone, leave it out. An honest four-zone world beats an
invented eight-zone one.

---

## 4. Blocking plan before prompting

Never prompt straight from prose. Lay the world out first — this is what makes
the anchors, the wedge cards and the art tell the same story.

1. List the three to five workflows the proposal actually recommends.
2. Give each one a physical or functional home in the scene.
3. Write a scene spec and render it:

```bash
python3 scripts/build_isometric.py scene.json --out blocking.svg --anchors anchors.json
```

4. Read the blocking plan. Does the eye travel along the value story? Is the
   flagship workflow the most prominent platform?
5. Feed that geometry into the image prompt as an explicit layout instruction.

`build_isometric.py` is also the **deliverable** hero whenever image generation
is unavailable, the subject is purely abstract, or a schematic reads better than
a render. It never hallucinates, and it emits exact anchor coordinates.

---

## 5. Camera, lighting, materials

Hold these constant across a proposal set so the work reads as one system.

**Camera**
- True isometric or 2:1 dimetric projection; no vanishing-point perspective.
- Elevation ~35°, rotation ~45°. Consistent across every scene in the package.
- Cutaway/dollhouse: exterior walls removed or half-height so interior operations
  are fully visible. Never a sealed exterior — the point is the work inside.
- The whole world sits on a floating slab against a dark ground, with soft
  contact shadow. No horizon line, no sky, no ground plane texture.

**Lighting**
- Key: cool, high, slightly off-axis.
- Fill: warm practical light from inside the building (the lived-in signal).
- Accent: brand-colored rim light and luminous orchestration ribbons.
- Deep shadows in the dark ground so the poster's background merges with the art.

**Materials**
- Physically credible: brushed metal, matte laminate, real flooring, fabric,
  glass with genuine refraction.
- Miniature-diorama realism — like an architectural model photographed with a
  tilt-shift macro lens. Precise, tactile, expensive.
- Orchestration paths are thin luminous ribbons of light in the brand hue,
  travelling between zones. Restrained: they mean data movement, so only draw
  them where data actually moves.

---

## 6. The prompt architecture

Assemble in this order. Order matters — image models weight early tokens more.

```
[1 PROJECTION]  Isometric 3D cutaway render, 2:1 dimetric projection, 35° elevation,
                45° rotation, architectural dollhouse model, tilt-shift macro realism.

[2 SUBJECT]     A <organization type> <premises or operating world> containing
                <zone 1>, <zone 2>, <zone 3>, <zone 4>, <zone 5>.

[3 LAYOUT]      <zone A> front-left, <zone B> center, <zone C> back-right,
                <zone D> lower-right. Matches the blocking plan.

[4 DETAIL]      <specific equipment, fixtures, materials and props per zone,
                drawn from the evidence table>.

[5 PEOPLE]      Small anonymous figures mid-task: <role> at <zone>, <role> at <zone>.
                No faces in focus, no recognizable individuals.

[6 ORCHESTRATION] Thin luminous <brand hue> light ribbons flowing between
                <zone> and <zone>, converging at a subtle core above <center zone>.

[7 LIGHT]       Cool key light, warm interior practicals, <brand hue> rim light,
                deep shadow falloff into a near-black ground.

[8 PALETTE]     Dominant <primary hex>, secondary <secondary hex>,
                accent <accent hex>, ground <ground hex>.

[9 COMPOSITION] Model floats on a dark ground. Generous empty space in the
                <lower third / left third> for typography. Sharp focus throughout.

[10 EXCLUSIONS] Absolutely no text, letters, numbers, signage, logos, screen
                interfaces, watermarks or labels anywhere in the image.
```

Repeat the no-text instruction in both `[10]` and the negative prompt. One
mention is reliably not enough.

---

## 7. Negative prompt

```
text, letters, words, numbers, typography, signage, labels, captions, watermark,
logo, brand mark, UI, screen text, menus, posters, banners, street signs,
gibberish writing, pseudo-text, blurry, low detail, flat vector, cartoon,
isometric video-game tileset, perspective distortion, fisheye, cluttered,
oversaturated, plastic toy look, stock-photo office, generic server room,
floating disconnected objects, humans in sharp facial focus
```

---

## 8. Mode A — premises worlds

Build the cutaway from the outside in:

1. **Envelope** — footprint, storey count, roof form, façade material, entrance.
2. **Circulation** — where members/customers/staff enter and how they move.
3. **Operating zones** — the real named areas, at credible relative size.
4. **Back of house** — the zones the proposal actually touches: offices, stock
   rooms, staff areas, loading, plant. These are usually where the automation
   value sits, and they are usually missing from stock imagery.
5. **Population** — figures at realistic density for the organization's scale.

Retail: sales floor, fixtures, fitting rooms, POS, stockroom, BOPIS staging,
receiving dock, back office.
Fitness/community: entry desk, floor, studios, pool, courts, locker rooms,
childcare, offices.
Clinical: reception, waiting, exam rooms, lab, records, billing office.
Warehouse: receiving, racking, pick paths, packing, dispatch, returns, office
mezzanine.

Only include the zones the proposal touches, plus enough context to make the
building recognizable.

---

## 9. Mode B — operations worlds

Each platform is a **function**, not a room. Build it as a connected archipelago
of slabs on a dark ground.

Design rules:

- One platform per department, system or process stage — matching the wedge cards.
- Platform height encodes load or importance; the flagship workflow is tallest.
- Props are the tools of that function: workstations, document trays, racks,
  meeting tables, delivery vehicles, equipment.
- Adjacency encodes handoffs. Platforms that exchange work sit next to each other.
- The current-state world may be shown as a *separate*, deliberately fragmented
  archipelago — scattered platforms, tangled crossing lines — beside a clean,
  consolidated future-state world. This before/after pair is the most persuasive
  single image the system produces.

The BGCGW volunteer-screening exemplar in
`references/microsoft-automation-patterns.md` is the canonical Mode B story:
twelve handoffs across disconnected islands, collapsed into one governed spine.

---

## 10. Industry scene vocabulary

Use these as starting points, then replace with evidenced specifics.

| Sector | Zones that carry the story |
|---|---|
| Retail / beauty | Sales floor, fixtures, testers, POS, fitting, stockroom, BOPIS staging, receiving, back office |
| Fitness / rec | Front desk, floor, studios, pool, courts, childcare, locker rooms, staff office |
| Youth / community nonprofit | Entry, program rooms, gym, kitchen, tutoring, volunteer desk, admin office |
| Healthcare | Reception, waiting, exam rooms, lab, imaging, records, billing |
| Education | Admissions, classrooms, labs, library, advising, registrar, facilities |
| Government / public | Public counter, intake queue, case-work floor, records, council chamber, field depot |
| Manufacturing | Receiving, line, QA station, tooling, warehouse, dispatch, plant office |
| Logistics | Dock, sortation, racking, pick paths, packing, fleet yard, control room |
| Professional services | Client-facing rooms, project floor, research, billing, partner offices |
| Hospitality | Front desk, lobby, rooms floor, kitchen, banquet, housekeeping, back office |
| Clubs / associations | Entry, lounge, activity areas, event space, committee room, office |

---

## 11. Anchor labels

The art carries no words; the HTML carries all of them.

- Use three to five numbered anchors. They must map **1:1** to the wedge cards.
  `visual_qa.py` flags a mismatch.
- Position with `.anchor` and percentage offsets. `build_isometric.py --anchors`
  emits exact coordinates; for a generated render, place them by eye over the
  zone centroid, then verify at 100% and 50% zoom.
- Keep labels to two or three words in caps. They name the zone, not the benefit.
- Anchors must not cover faces, key equipment or the orchestration core.
- The `CONCEPT VISUALIZATION` tag is mandatory unless the scene came from a
  published floor plan.

---

## 12. Inspection and repair

Zoom to 100% and inspect for:

1. **Any glyph anywhere.** The most common defect. Regenerate, or cleanly
   retouch. Never ship garbled lettering.
2. Warped geometry, melted furniture, impossible structures.
3. Figures with disturbing anatomy — reduce their size or count.
4. Zones that contradict the evidence.
5. Orchestration lines connecting things that do not exchange data.
6. Insufficient negative space for the labels.

If two or three regenerations do not clear the defects, switch to
`build_isometric.py`. A clean schematic always beats a flawed render.

---

## 13. Failure modes

| Symptom | Cause | Fix |
|---|---|---|
| Looks like a generic tech office | Prompt lacked evidenced zones and props | Rebuild `[4 DETAIL]` from the evidence table |
| Garbled text on walls and screens | No-text instruction too weak | Repeat it in `[2]`, `[10]` and negative prompt; remove screens from the prompt |
| Flat, toy-like, video-game look | Missing material and lens language | Add tilt-shift macro, architectural model, physically-based materials |
| Nothing to label | No negative space reserved | Re-prompt with explicit empty region in `[9]` |
| Reads as decoration, not analysis | Orchestration lines are arbitrary | Draw lines only along real handoffs from the workflow table |
| Client cannot recognize their own building | Envelope not grounded in photos | Return to §3; get exterior imagery before regenerating |
| Beautiful but off-message | Scene built before the workflows were chosen | Always block out §4 after opportunity selection, never before |
