#!/usr/bin/env python3
"""Automated visual quality gate for a composed Smart Business Solution page.

Most proposal defects are mechanical: text clipped out of a card, a number that
no longer matches the audited model, a 14px footnote nobody can read, an arrow
typed as `->`, a hero missing its CONCEPT VISUALIZATION disclosure. This script
catches those before a human ever opens the file.

It loads the page in headless Chromium, injects a measurement probe, and reports
real computed geometry and color — not guesses from parsing CSS.

    python3 visual_qa.py poster.html
    python3 visual_qa.py poster.html --audit savings-audit.json
    python3 visual_qa.py poster.html --png executive.png --json qa-report.json

Exit code is 1 if any FAIL-level check trips, so it can gate a build.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_html import find_chrome, file_url  # noqa: E402

# Minimum computed font size, in CSS px, on a 2400px-wide canvas. Anything
# smaller fails the 50%-zoom legibility test in references/quality-gates.md.
MIN_FONT_PX = 19.0
MIN_CONTRAST_BODY = 4.5
MIN_CONTRAST_LARGE = 3.0
LARGE_TEXT_PX = 37.0

PLACEHOLDER_PATTERNS = [
    (r"\blorem ipsum\b", "Lorem ipsum placeholder text"),
    (r"\bTODO\b", "TODO marker"),
    (r"\bFIXME\b", "FIXME marker"),
    (r"\bXXX+\b", "XXX placeholder"),
    (r"\bPLACEHOLDER\b", "PLACEHOLDER marker"),
    (r"\bYOUR[ _-]?(COMPANY|CLIENT|LOGO|BRAND)\b", "Unreplaced template slot"),
    (r"\bExample (Corp|Inc|Company)\b", "Template example entity"),
    (r"\bClient Name\b", "Unreplaced client slot"),
    (r"\{\{[^}]+\}\}", "Unrendered template expression"),
    (r"\blvalue\b|\bfoo\b|\bbar\b|\bbaz\b", "Developer scratch text"),
]

# The SMGC failure mode: ASCII arrows typed as body text instead of real glyphs.
ASCII_ARROW = re.compile(r"(?<![<!-])(->|=>|-->)(?!>)")

PROBE = r"""
(function () {
  function toRGB(s) {
    var m = /rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:[,\s/]+([\d.]+))?/.exec(s || '');
    if (!m) return null;
    return { r:+m[1], g:+m[2], b:+m[3], a: m[4] === undefined ? 1 : parseFloat(m[4]) };
  }
  function lum(c) {
    var f = function (v) { v /= 255; return v <= 0.04045 ? v/12.92 : Math.pow((v+0.055)/1.055, 2.4); };
    return 0.2126*f(c.r) + 0.7152*f(c.g) + 0.0722*f(c.b);
  }
  function blend(fg, bg) {
    var a = fg.a;
    return { r: fg.r*a + bg.r*(1-a), g: fg.g*a + bg.g*(1-a), b: fg.b*a + bg.b*(1-a), a: 1 };
  }
  // Effective background: walk ancestors until something opaque is found.
  function effBg(el) {
    var acc = null;
    var node = el;
    while (node && node.nodeType === 1) {
      var bg = toRGB(getComputedStyle(node).backgroundColor);
      if (bg && bg.a > 0) {
        acc = acc ? blend(acc, bg) : bg;
        if (acc.a >= 0.999) return acc;
      }
      node = node.parentElement;
    }
    var body = toRGB(getComputedStyle(document.body).backgroundColor);
    return acc || body || { r:0, g:0, b:0, a:1 };
  }
  function contrast(a, b) {
    var la = lum(a), lb = lum(b);
    var hi = Math.max(la, lb), lo = Math.min(la, lb);
    return (hi + 0.05) / (lo + 0.05);
  }
  function path(el) {
    var parts = [], n = el, depth = 0;
    while (n && n.nodeType === 1 && depth < 4) {
      var s = n.tagName.toLowerCase();
      if (n.className && typeof n.className === 'string' && n.className.trim())
        s += '.' + n.className.trim().split(/\s+/).slice(0, 2).join('.');
      parts.unshift(s); n = n.parentElement; depth++;
    }
    return parts.join(' > ');
  }

  var tiny = [], clipped = [], lowContrast = [], overflowing = [];
  var all = document.querySelectorAll('*');

  for (var i = 0; i < all.length; i++) {
    var el = all[i];
    var cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || cs.opacity === '0') continue;

    var direct = '';
    for (var j = 0; j < el.childNodes.length; j++)
      if (el.childNodes[j].nodeType === 3) direct += el.childNodes[j].textContent;
    direct = direct.trim();

    var fs = parseFloat(cs.fontSize);

    if (direct.length > 1) {
      if (fs < %MIN_FONT%) {
        tiny.push({ px: Math.round(fs*10)/10, sel: path(el), text: direct.slice(0, 60) });
      }
      var fg = toRGB(cs.color);
      // Gradient text (transparent color + background-clip:text) has no
      // measurable foreground; its contrast must be judged by eye.
      var isGradientText = (cs.webkitBackgroundClip === 'text' ||
                            cs.backgroundClip === 'text');
      if (fg && fg.a > 0.05 && !isGradientText) {
        var bg = effBg(el);
        var ratio = contrast(fg.a < 1 ? blend(fg, bg) : fg, bg);
        var bold = (parseInt(cs.fontWeight, 10) || 400) >= 700;
        var needed = (fs >= %LARGE% || (bold && fs >= 29)) ? %C_LARGE% : %C_BODY%;
        if (ratio < needed) {
          lowContrast.push({
            ratio: Math.round(ratio*100)/100, needed: needed,
            px: Math.round(fs), sel: path(el), text: direct.slice(0, 60)
          });
        }
      }
    }

    // Text clipped inside its own box.
    if (el.scrollWidth > el.clientWidth + 2 && el.clientWidth > 0 &&
        cs.overflowX !== 'visible' && cs.overflowX !== 'auto' && cs.overflowX !== 'scroll') {
      clipped.push({ sel: path(el), scroll: el.scrollWidth, client: el.clientWidth,
                     text: (el.textContent || '').trim().slice(0, 60) });
    }
    if (el.scrollHeight > el.clientHeight + 3 && el.clientHeight > 0 &&
        cs.overflowY === 'hidden') {
      overflowing.push({ sel: path(el), scroll: el.scrollHeight, client: el.clientHeight,
                         text: (el.textContent || '').trim().slice(0, 60) });
    }
  }

  var imgs = [];
  var nodes = document.querySelectorAll('img');
  for (var k = 0; k < nodes.length; k++) {
    imgs.push({ src: nodes[k].getAttribute('src') || '',
                loaded: nodes[k].complete && nodes[k].naturalWidth > 0,
                w: nodes[k].naturalWidth, h: nodes[k].naturalHeight });
  }

  var out = {
    docWidth: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth),
    docHeight: Math.max(document.documentElement.scrollHeight, document.body.scrollHeight),
    viewportW: window.innerWidth,
    viewportH: window.innerHeight,
    canvasW: getComputedStyle(document.documentElement).getPropertyValue('--canvas-w').trim(),
    canvasH: getComputedStyle(document.documentElement).getPropertyValue('--canvas-h').trim(),
    tiny: tiny.slice(0, 40),
    clipped: clipped.slice(0, 40),
    overflowing: overflowing.slice(0, 40),
    lowContrast: lowContrast.slice(0, 40),
    images: imgs,
    text: (document.body.innerText || '').replace(/\s+/g, ' ').slice(0, 200000),
    hasConceptTag: !!document.querySelector('.concept-tag'),
    pillCount: document.querySelectorAll('.pill').length,
    heroImgCount: document.querySelectorAll('.hero img').length,
    anchorCount: document.querySelectorAll('.anchor').length,
    wedgeCount: document.querySelectorAll('.wedge').length,
    formulaCount: document.querySelectorAll('.formula').length
  };
  var sink = document.createElement('script');
  sink.id = '__zen_qa__';
  sink.type = 'application/json';
  sink.textContent = JSON.stringify(out);
  document.body.appendChild(sink);
})();
"""


def probe_page(html_path: str, width: int, height: int, chrome: str) -> dict:
    """Load the page, run the probe, recover its JSON from the dumped DOM."""
    with open(html_path, encoding="utf-8") as fh:
        source = fh.read()

    script = (PROBE
              .replace("%MIN_FONT%", str(MIN_FONT_PX))
              .replace("%LARGE%", str(LARGE_TEXT_PX))
              .replace("%C_LARGE%", str(MIN_CONTRAST_LARGE))
              .replace("%C_BODY%", str(MIN_CONTRAST_BODY)))
    injected = f"<script>window.addEventListener('load',function(){{{script}}});</script>"

    if "</body>" in source:
        source = source.replace("</body>", injected + "</body>")
    else:
        source += injected

    directory = os.path.dirname(os.path.abspath(html_path)) or "."
    tmp = tempfile.NamedTemporaryFile("w", suffix=".qa.html", dir=directory,
                                      delete=False, encoding="utf-8")
    try:
        tmp.write(source)
        tmp.close()
        with tempfile.TemporaryDirectory(prefix="zen-qa-") as profile:
            proc = subprocess.run([
                chrome, "--headless", "--disable-gpu", "--no-sandbox",
                "--hide-scrollbars", "--disable-dev-shm-usage",
                "--virtual-time-budget=12000",
                f"--user-data-dir={profile}",
                "--allow-file-access-from-files",
                f"--window-size={width},{height}",
                "--dump-dom", file_url(tmp.name),
            ], capture_output=True, text=True)
        dom = proc.stdout
        match = re.search(
            r'<script id="__zen_qa__" type="application/json">(.*?)</script>',
            dom, re.S)
        if not match:
            sys.stderr.write(proc.stderr[-2000:])
            sys.exit("ERROR: QA probe did not run. Is the page valid HTML with a <body>?")
        return json.loads(match.group(1))
    finally:
        if os.path.exists(tmp.name):
            os.unlink(tmp.name)


def audit_numbers(audit_path: str) -> list[str]:
    """Pull headline figures out of a savings audit for reconciliation."""
    with open(audit_path, encoding="utf-8") as fh:
        data = json.load(fh)
    found: list[str] = []

    def walk(node) -> None:
        if isinstance(node, dict):
            for key, value in node.items():
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    if abs(value) >= 100 and any(
                            k in key.lower() for k in
                            ("hour", "total", "value", "saving", "annual",
                             "capacity", "recovered", "cash", "gross")):
                        found.append(f"{key}={value}")
                else:
                    walk(value)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html")
    ap.add_argument("--width", type=int, default=2400)
    ap.add_argument("--height", type=int, default=3400)
    ap.add_argument("--audit", help="savings-audit.json to reconcile figures against.")
    ap.add_argument("--png", help="Rendered PNG to sanity-check on disk.")
    ap.add_argument("--json", help="Write the full machine-readable report here.")
    ap.add_argument("--chrome")
    ap.add_argument("--strict-contrast", action="store_true",
                    help="Treat contrast shortfalls as FAIL rather than WARN.")
    args = ap.parse_args()

    if not os.path.exists(args.html):
        sys.exit(f"ERROR: no such file: {args.html}")

    chrome = find_chrome(args.chrome)
    data = probe_page(args.html, args.width, args.height, chrome)

    fails: list[str] = []
    warns: list[str] = []
    notes: list[str] = []
    text = data["text"]

    # --- geometry -------------------------------------------------------
    if data["docWidth"] > args.width + 2:
        fails.append(
            f"Horizontal overflow: content is {data['docWidth']}px wide on a "
            f"{args.width}px canvas. Something is too wide to fit.")
    else:
        notes.append(f"Width {data['docWidth']}px within {args.width}px canvas.")

    doc_h = data["docHeight"]
    if doc_h > args.height + 2:
        warns.append(
            f"Page is {doc_h}px tall but the render height is {args.height}px — "
            f"{doc_h - args.height}px will be cut off the PNG. Either raise "
            f"--height/--canvas-h to {doc_h} or cut content.")
    elif doc_h < args.height * 0.72:
        warns.append(
            f"Page fills only {doc_h}px of {args.height}px ({doc_h/args.height:.0%}). "
            "Large dead space at the bottom — tighten the canvas or add substance.")
    else:
        notes.append(f"Height {doc_h}px fills {doc_h/args.height:.0%} of the canvas.")

    # --- legibility -----------------------------------------------------
    if data["tiny"]:
        for item in data["tiny"][:6]:
            fails.append(
                f"Type too small: {item['px']}px (min {MIN_FONT_PX}px) in "
                f"{item['sel']} — \"{item['text']}\"")
        if len(data["tiny"]) > 6:
            fails.append(f"...and {len(data['tiny']) - 6} more undersized text nodes.")
    else:
        notes.append(f"All text ≥ {MIN_FONT_PX}px.")

    if data["clipped"]:
        for item in data["clipped"][:6]:
            fails.append(
                f"Text clipped: {item['sel']} needs {item['scroll']}px but has "
                f"{item['client']}px — \"{item['text']}\"")
    if data["overflowing"]:
        for item in data["overflowing"][:6]:
            fails.append(
                f"Content overflows its box vertically: {item['sel']} "
                f"({item['scroll']}px in {item['client']}px) — \"{item['text']}\"")
    if not data["clipped"] and not data["overflowing"]:
        notes.append("No clipped or overflowing content boxes.")

    # --- contrast -------------------------------------------------------
    if data["lowContrast"]:
        bucket = fails if args.strict_contrast else warns
        for item in data["lowContrast"][:8]:
            bucket.append(
                f"Contrast {item['ratio']}:1 (need {item['needed']}:1) at "
                f"{item['px']}px in {item['sel']} — \"{item['text']}\"")
        if len(data["lowContrast"]) > 8:
            bucket.append(f"...and {len(data['lowContrast']) - 8} more low-contrast nodes.")
    else:
        notes.append("All text meets WCAG AA contrast against its effective background.")

    # --- assets ---------------------------------------------------------
    for img in data["images"]:
        if not img["loaded"]:
            fails.append(f"Image failed to load: {img['src'] or '(no src)'}")
    loaded = [i for i in data["images"] if i["loaded"]]
    if loaded:
        notes.append(f"{len(loaded)}/{len(data['images'])} images loaded.")
        for img in loaded:
            if img["w"] < 900 and "hero" not in img["src"].lower():
                warns.append(
                    f"Low-resolution asset {img['src']} ({img['w']}x{img['h']}) — "
                    "will look soft on a 2400px canvas.")

    # --- content integrity ----------------------------------------------
    for pattern, label in PLACEHOLDER_PATTERNS:
        hit = re.search(pattern, text, re.I)
        if hit:
            fails.append(f"{label} left in client-facing copy: \"{hit.group(0)}\"")

    arrow = ASCII_ARROW.search(text)
    if arrow:
        warns.append(
            f"ASCII arrow \"{arrow.group(0)}\" rendered as body text. Use a real "
            "glyph (→) or the .flow-arrow block — typed arrows read as unfinished.")

    # --- house rules ----------------------------------------------------
    if data["heroImgCount"] and not data["hasConceptTag"]:
        fails.append(
            "Hero art present but no .concept-tag. Any scene not built from a real "
            "floor plan must be labeled CONCEPT VISUALIZATION.")
    if data["pillCount"] == 0:
        warns.append(
            "No provenance pills found. Material figures need PUBLIC / DERIVED / "
            "MODELED / CLIENT-VERIFIED labels.")
    else:
        notes.append(f"{data['pillCount']} provenance pills present.")

    if data["anchorCount"] and data["wedgeCount"] and data["anchorCount"] != data["wedgeCount"]:
        warns.append(
            f"{data['anchorCount']} hero anchors vs {data['wedgeCount']} wedge cards — "
            "numbered anchors should map 1:1 to the automations below.")

    if data["wedgeCount"] > 5:
        warns.append(
            f"{data['wedgeCount']} wedge cards on one sheet. The executive layer "
            "carries at most five; move the rest to the evidence sheet.")

    if data["formulaCount"] == 0:
        warns.append(
            "No visible .formula block. The arithmetic behind the anchor metric "
            "must be shown, not asserted.")

    concept_disclosed = re.search(r"concept proposal|concept visualization", text, re.I)
    if not concept_disclosed:
        warns.append(
            "No concept-proposal disclosure found. State that this is a concept "
            "and not a claim of current deployment or client endorsement.")

    # --- reconciliation --------------------------------------------------
    if args.audit:
        if not os.path.exists(args.audit):
            fails.append(f"Audit file not found: {args.audit}")
        else:
            digits = set(re.findall(r"\d[\d,]*\.?\d*", text.replace(",", "")))
            normalized = {d.replace(",", "").rstrip(".0") or "0" for d in digits}
            missing = []
            for entry in audit_numbers(args.audit):
                key, _, raw = entry.partition("=")
                value = float(raw)
                candidates = {
                    f"{value:.0f}", f"{value/1000:.1f}", f"{value/1000:.0f}",
                    f"{value/1_000_000:.2f}", f"{value/1_000_000:.1f}",
                    f"{round(value):,}".replace(",", ""),
                }
                if not (candidates & normalized):
                    missing.append(f"{key}={raw}")
            if missing:
                warns.append(
                    "Audited figures not found anywhere on the page (check for a "
                    "stale hand-typed number): " + ", ".join(missing[:8]))
            else:
                notes.append("All audited headline figures appear on the page.")

    if args.png:
        if not os.path.exists(args.png):
            fails.append(f"Expected PNG missing: {args.png}")
        else:
            size = os.path.getsize(args.png)
            if size < 40_000:
                fails.append(
                    f"PNG {args.png} is only {size} bytes — the page likely "
                    "rendered blank or the art failed to load.")
            else:
                notes.append(f"PNG present ({size/1_000_000:.2f} MB).")

    # --- report ----------------------------------------------------------
    print("=" * 74)
    print(f"VISUAL QA — {os.path.basename(args.html)}")
    print(f"canvas {args.width}x{args.height} | content {data['docWidth']}x{doc_h}")
    print("=" * 74)

    if fails:
        print(f"\nFAIL ({len(fails)})")
        for item in fails:
            print(f"  ✗ {item}")
    if warns:
        print(f"\nWARN ({len(warns)})")
        for item in warns:
            print(f"  ! {item}")
    if notes:
        print(f"\nPASS ({len(notes)})")
        for item in notes:
            print(f"  ✓ {item}")

    print()
    if fails:
        print(f"RESULT: FAIL — {len(fails)} blocking issue(s), {len(warns)} warning(s).")
    elif warns:
        print(f"RESULT: PASS WITH WARNINGS — {len(warns)} warning(s) to review.")
    else:
        print("RESULT: PASS — no automated defects found.")
    print("\nAutomated checks do not replace the human gates in "
          "references/quality-gates.md:\nverify sourcing, brand fidelity, "
          "entity resolution and the operating thesis by eye.")

    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            json.dump({"fails": fails, "warns": warns, "notes": notes,
                       "metrics": {k: v for k, v in data.items() if k != "text"}},
                      fh, indent=2)
        print(f"\nReport written to {args.json}")

    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
