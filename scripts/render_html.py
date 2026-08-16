#!/usr/bin/env python3
"""Render a composed proposal page to PNG and/or PDF with headless Chromium.

The poster is authored as HTML/CSS so that every glyph is real text. This script
is the only supported way to turn it into a deliverable — it pins the device
scale factor and window geometry so output is byte-stable across runs.

    python3 render_html.py poster.html --png executive.png --pdf executive.pdf
    python3 render_html.py poster.html --png hero.png --width 2400 --height 3400
    python3 render_html.py poster.html --png retina.png --scale 2

Chromium is discovered from (in order) --chrome, $CHROME_BIN, the Playwright
browser cache, then the usual system locations.
"""

from __future__ import annotations

import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile

CANDIDATE_GLOBS = [
    "/opt/pw-browsers/chromium-*/chrome-linux/chrome",
    "/opt/pw-browsers/chromium_headless_shell-*/chrome-linux/headless_shell",
    os.path.expanduser("~/.cache/ms-playwright/chromium-*/chrome-linux/chrome"),
]
CANDIDATE_NAMES = [
    "chromium", "chromium-browser", "google-chrome", "google-chrome-stable",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]


def find_chrome(explicit: str | None = None) -> str:
    if explicit:
        if os.path.exists(explicit):
            return explicit
        sys.exit(f"ERROR: --chrome path not found: {explicit}")

    env = os.environ.get("CHROME_BIN")
    if env and os.path.exists(env):
        return env

    for pattern in CANDIDATE_GLOBS:
        hits = sorted(glob.glob(pattern))
        if hits:
            return hits[-1]

    for name in CANDIDATE_NAMES:
        found = shutil.which(name) if not name.startswith("/") else (
            name if os.path.exists(name) else None)
        if found:
            return found

    sys.exit(
        "ERROR: no Chromium/Chrome found.\n"
        "Set CHROME_BIN, pass --chrome /path/to/chrome, or install Chromium.\n"
        "In Claude Code web sessions Chromium is preinstalled under /opt/pw-browsers."
    )


def run_chrome(chrome: str, args: list[str], quiet: bool = True) -> None:
    base = [
        chrome,
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--disable-dev-shm-usage",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=12000",  # let webfonts + layout settle
    ]
    proc = subprocess.run(base + args, capture_output=True, text=True)
    if proc.returncode != 0:
        sys.stderr.write(proc.stdout + proc.stderr)
        sys.exit(f"ERROR: chromium exited {proc.returncode}")
    if not quiet:
        # dbus/gpu chatter on headless Linux is expected and harmless.
        noise = ("dbus", "GPU", "gbm", "Failed to connect", "sandbox")
        for line in (proc.stderr or "").splitlines():
            if not any(n in line for n in noise):
                sys.stderr.write(line + "\n")


def file_url(path: str) -> str:
    return "file://" + os.path.abspath(path)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("html", help="Path to the composed poster HTML.")
    ap.add_argument("--png", help="Write a PNG here.")
    ap.add_argument("--pdf", help="Write a PDF here.")
    ap.add_argument("--width", type=int, default=2400,
                    help="Canvas width in CSS px (match --canvas-w). Default 2400.")
    ap.add_argument("--height", type=int, default=3400,
                    help="Canvas height in CSS px (match --canvas-h). Default 3400.")
    ap.add_argument("--scale", type=float, default=1.0,
                    help="Device scale factor. Use 2 for a retina/print master.")
    ap.add_argument("--chrome", help="Explicit Chromium binary path.")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    if not os.path.exists(args.html):
        sys.exit(f"ERROR: no such file: {args.html}")
    if not args.png and not args.pdf:
        sys.exit("ERROR: pass --png and/or --pdf.")

    chrome = find_chrome(args.chrome)
    url = file_url(args.html)
    if args.verbose:
        print(f"chromium: {chrome}")

    # A fresh profile per run keeps rendering deterministic.
    with tempfile.TemporaryDirectory(prefix="zen-render-") as profile:
        common = [f"--user-data-dir={profile}", "--allow-file-access-from-files"]

        if args.png:
            os.makedirs(os.path.dirname(os.path.abspath(args.png)), exist_ok=True)
            run_chrome(chrome, common + [
                f"--screenshot={os.path.abspath(args.png)}",
                f"--window-size={args.width},{args.height}",
                f"--force-device-scale-factor={args.scale}",
                url,
            ], quiet=not args.verbose)
            w = int(args.width * args.scale)
            h = int(args.height * args.scale)
            print(f"PNG  {args.png}  ({w}x{h}px @ {args.scale}x)")

        if args.pdf:
            os.makedirs(os.path.dirname(os.path.abspath(args.pdf)), exist_ok=True)
            run_chrome(chrome, common + [
                f"--print-to-pdf={os.path.abspath(args.pdf)}",
                "--no-pdf-header-footer",
                f"--window-size={args.width},{args.height}",
                url,
            ], quiet=not args.verbose)
            print(f"PDF  {args.pdf}")

    print("\nNow run the automated gate:")
    print(f"  python3 scripts/visual_qa.py {args.html}"
          + (f" --png {args.png}" if args.png else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
