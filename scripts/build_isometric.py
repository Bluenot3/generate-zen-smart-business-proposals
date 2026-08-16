#!/usr/bin/env python3
"""Build an isometric operating-world SVG from a declarative scene spec.

The primary path for the hero image is a generated 3D render (see
references/isometric-generation.md). This script serves three other jobs:

1. **Blocking plan.** Lay the zones out here first, then hand the geometry to the
   image model so the render matches the story instead of the other way round.
2. **Deterministic fallback.** When no image model is available, or when the
   subject is an abstract operating model with no physical premises, this
   produces a clean, on-brand isometric world with no hallucinated detail.
3. **Anchor coordinates.** Emits the screen-space position of every zone as
   percentages, so HTML `.anchor` labels land exactly on the right platform.

    python3 build_isometric.py scene.json --out hero.svg --anchors anchors.json

Scene spec:

    {
      "title": "Volunteer onboarding",
      "palette": {"primary": "#1b4f9c", "secondary": "#e8112d", "accent": "#f2a900",
                  "ground": "#070d1c"},
      "grid": [4, 3],
      "zones": [
        {"id": "intake", "label": "WEB INTAKE", "cell": [0, 0], "height": 34,
         "tone": "primary", "props": ["desk", "screen"]},
        {"id": "route",  "label": "ROUTING",    "cell": [2, 0], "height": 52,
         "tone": "accent", "props": ["server"]}
      ],
      "flows": [{"from": "intake", "to": "route", "tone": "accent", "label": "1"}]
    }

Zones sit on a `grid` of [cols, rows]; `cell` is [col, row]. `height` is the
slab extrusion in px. `props` draw simple furniture on the platform.
No text is drawn into the SVG — labels belong in the HTML layer.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys

# Isometric projection: 2:1 dimetric, the standard for readable operations art.
TILE_W = 300.0
TILE_H = 150.0


def project(x: float, y: float, z: float = 0.0) -> tuple[float, float]:
    """Grid coords -> screen coords."""
    return ((x - y) * TILE_W / 2.0, (x + y) * TILE_H / 2.0 - z)


def shade(hex_color: str, factor: float) -> str:
    """Lighten (>1) or darken (<1) a hex color."""
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if factor <= 1:
        r, g, b = (int(c * factor) for c in (r, g, b))
    else:
        t = min(factor - 1.0, 1.0)  # never overshoot past white
        r, g, b = (int(c + (255 - c) * t) for c in (r, g, b))
    clamp = lambda v: max(0, min(255, v))  # noqa: E731
    return "#%02x%02x%02x" % (clamp(r), clamp(g), clamp(b))


def mix(base: str, other: str, amount: float) -> str:
    """Blend `other` into `base` by `amount` (0..1). Keeps darks brand-tinted."""
    def parts(value: str) -> tuple[int, int, int]:
        h = value.lstrip("#")
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]
    a, b = parts(base), parts(other)
    return "#%02x%02x%02x" % tuple(
        max(0, min(255, int(a[i] + (b[i] - a[i]) * amount))) for i in range(3))


def slab(cx: float, cy: float, height: float, top: str, left: str,
         right: str, size: float = 0.86) -> str:
    """One extruded isometric platform centered at grid point (cx, cy)."""
    half_w, half_h = TILE_W * size / 2, TILE_H * size / 2
    ox, oy = project(cx, cy)

    top_pts = [(ox, oy - half_h), (ox + half_w, oy),
               (ox, oy + half_h), (ox - half_w, oy)]
    lifted = [(x, y - height) for x, y in top_pts]

    def poly(points, fill, extra=""):
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        return f'<polygon points="{pts}" fill="{fill}"{extra}/>'

    parts = [
        # left face
        poly([lifted[3], lifted[2], top_pts[2], top_pts[3]], left),
        # right face
        poly([lifted[2], lifted[1], top_pts[1], top_pts[2]], right),
        # top face
        poly(lifted, top, ' stroke="rgba(255,255,255,.22)" stroke-width="1.5"'),
    ]
    return "".join(parts)


def prop(kind: str, cx: float, cy: float, base_h: float, color: str) -> str:
    """Small furniture so a platform reads as a real operating area."""
    ox, oy = project(cx, cy)
    oy -= base_h
    light, dark = shade(color, 1.45), shade(color, 0.55)

    def box(dx, dy, w, d, h):
        x, y = ox + dx, oy + dy
        hw, hh = TILE_W * w / 2, TILE_H * d / 2
        top = [(x, y - hh - h), (x + hw, y - h), (x, y + hh - h), (x - hw, y - h)]
        pts = lambda p: " ".join(f"{a:.1f},{b:.1f}" for a, b in p)  # noqa: E731
        return (
            f'<polygon points="{pts([top[3], top[2], (x - hw, y), (x, y + hh)])}" fill="{dark}"/>'
            f'<polygon points="{pts([top[2], top[1], (x + hw, y), (x, y + hh)])}" fill="{shade(color, 0.78)}"/>'
            f'<polygon points="{pts(top)}" fill="{light}"/>'
        )

    if kind == "desk":
        return box(-28, 6, 0.30, 0.30, 18) + box(34, -10, 0.20, 0.20, 14)
    if kind == "screen":
        x, y = ox + 6, oy - 26
        return (f'<rect x="{x-26:.1f}" y="{y-34:.1f}" width="52" height="34" rx="4" '
                f'fill="{shade(color, 1.7)}" opacity=".92"/>'
                f'<rect x="{x-4:.1f}" y="{y:.1f}" width="8" height="12" fill="{dark}"/>')
    if kind == "server":
        return box(0, 0, 0.22, 0.22, 62)
    if kind == "shelf":
        return box(-34, 0, 0.18, 0.5, 46) + box(34, 0, 0.18, 0.5, 46)
    if kind == "table":
        return box(0, 0, 0.46, 0.46, 14)
    if kind == "people":
        out = []
        for dx, dy in ((-34, 10), (6, -8), (38, 16)):
            x, y = ox + dx, oy + dy
            out.append(
                f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="13" ry="6" '
                f'fill="#000" opacity=".28"/>'
                f'<rect x="{x-6:.1f}" y="{y-26:.1f}" width="12" height="24" rx="6" '
                f'fill="{shade(color, 1.3)}"/>'
                f'<circle cx="{x:.1f}" cy="{y-32:.1f}" r="7" fill="{light}"/>')
        return "".join(out)
    if kind == "vehicle":
        return box(0, 0, 0.55, 0.28, 26)
    return ""


def build(scene: dict) -> tuple[str, dict]:
    palette = scene.get("palette", {})
    primary = palette.get("primary", "#38bdf8")
    secondary = palette.get("secondary", "#a78bfa")
    accent = palette.get("accent", "#fbbf24")
    ground = palette.get("ground", "#070d1c")
    tones = {"primary": primary, "secondary": secondary, "accent": accent,
             "neutral": shade(ground, 3.2)}

    zones = scene.get("zones", [])
    if not zones:
        sys.exit("ERROR: scene has no zones.")

    # Compute bounds so the artboard fits the world exactly.
    xs, ys = [], []
    for zone in zones:
        col, row = zone.get("cell", [0, 0])
        height = float(zone.get("height", 36))
        for dx, dy in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)):
            px, py = project(col + dx, row + dy)
            xs += [px]
            ys += [py, py - height]

    pad = 150
    min_x, max_x = min(xs) - pad, max(xs) + pad
    min_y, max_y = min(ys) - pad, max(ys) + pad
    width, height_px = max_x - min_x, max_y - min_y

    body: list[str] = []
    anchors: dict[str, dict] = {}

    # Draw far-to-near so nearer platforms overlap correctly.
    ordered = sorted(zones, key=lambda z: (z.get("cell", [0, 0])[0]
                                           + z.get("cell", [0, 0])[1]))

    by_id = {z["id"]: z for z in zones}
    flows = []
    for flow in scene.get("flows", []):
        a, b = by_id.get(flow.get("from")), by_id.get(flow.get("to"))
        if not a or not b:
            continue
        ax, ay = project(*a.get("cell", [0, 0]))
        bx, by = project(*b.get("cell", [0, 0]))
        ay -= float(a.get("height", 36))
        by -= float(b.get("height", 36))
        tone = tones.get(flow.get("tone", "accent"), accent)
        mid_x, mid_y = (ax + bx) / 2, (ay + by) / 2 - 60
        flows.append(
            f'<path d="M {ax:.1f} {ay:.1f} Q {mid_x:.1f} {mid_y:.1f} {bx:.1f} {by:.1f}" '
            f'fill="none" stroke="{tone}" stroke-width="5" stroke-linecap="round" '
            f'opacity=".85" filter="url(#glow)"/>'
            f'<circle cx="{mid_x:.1f}" cy="{(mid_y + (ay + by) / 2) / 2:.1f}" r="7" '
            f'fill="{shade(tone, 1.5)}" filter="url(#glow)"/>'
        )

    for zone in ordered:
        col, row = zone.get("cell", [0, 0])
        z_h = float(zone.get("height", 36))
        tone = tones.get(zone.get("tone", "primary"), primary)
        body.append(slab(col, row, z_h,
                         top=shade(tone, 0.62),
                         left=shade(tone, 0.28),
                         right=shade(tone, 0.42)))
        for i, kind in enumerate(zone.get("props", [])):
            body.append(prop(kind, col, row, z_h, tone))

    # Orchestration lines read as light travelling over the world, so they are
    # painted last — the same read as the luminous routing in the benchmarks.
    body.extend(flows)

    for zone in ordered:
        col, row = zone.get("cell", [0, 0])
        z_h = float(zone.get("height", 36))
        cx, cy = project(col, row)
        cy -= z_h + TILE_H * 0.45
        anchors[zone["id"]] = {
            "label": zone.get("label", zone["id"]),
            "left_pct": round((cx - min_x) / width * 100, 2),
            "top_pct": round((cy - min_y) / height_px * 100, 2),
        }

    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" height="{height_px:.0f}" viewBox="{min_x:.0f} {min_y:.0f} {width:.0f} {height_px:.0f}">
  <defs>
    <filter id="glow" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="9" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <radialGradient id="sky" cx="50%" cy="30%" r="80%">
      <stop offset="0%" stop-color="{mix(ground, primary, 0.30)}"/>
      <stop offset="55%" stop-color="{mix(ground, primary, 0.11)}"/>
      <stop offset="100%" stop-color="{ground}"/>
    </radialGradient>
    <linearGradient id="floor" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{mix(ground, accent, 0.07)}"/>
      <stop offset="100%" stop-color="{ground}" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="{min_x:.0f}" y="{min_y:.0f}" width="{width:.0f}" height="{height_px:.0f}" fill="url(#sky)"/>
  {"".join(body)}
</svg>
'''
    return svg, anchors


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scene", help="Scene spec JSON.")
    ap.add_argument("--out", default="hero.svg")
    ap.add_argument("--anchors", help="Write anchor coordinates JSON here.")
    args = ap.parse_args()

    with open(args.scene, encoding="utf-8") as fh:
        scene = json.load(fh)

    svg, anchors = build(scene)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(f"Wrote {args.out} ({len(scene.get('zones', []))} zones, "
          f"{len(scene.get('flows', []))} flows)")

    if args.anchors:
        with open(args.anchors, "w", encoding="utf-8") as fh:
            json.dump(anchors, fh, indent=2)
        print(f"Wrote {args.anchors}")

    print("\nOverlay labels in HTML using the emitted percentages:")
    for zone_id, info in list(anchors.items())[:6]:
        print(f'  <div class="anchor" style="left:{info["left_pct"]}%;'
              f'top:{info["top_pct"]}%"><span class="n">1</span>{info["label"]}</div>')
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
