#!/usr/bin/env python3
"""Normalize any supplied context — PDF, text, HTML, a folder — into one bundle.

A Smart Business Solution starts from whatever the user has: a capability deck, a
pasted email thread describing a broken process, an annual report, a website. This
script turns all of it into a single `context-bundle.json` with per-source
provenance, and scans the text for the automation tells described in
`references/microsoft-automation-patterns.md`.

    python3 ingest_context.py deck.pdf report.pdf --out context-bundle.json
    python3 ingest_context.py --text "they email a PDF, we print and sign it..."
    python3 ingest_context.py --dir ./client-materials --out context-bundle.json

PDF text extraction uses PyMuPDF when installed, else `pdftotext`. If neither is
available the script says so rather than silently producing an empty bundle.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys

# --------------------------------------------------------------------------
# signal detection — the tells that the attachment-chain archetype applies
# --------------------------------------------------------------------------

SIGNALS = {
    "downloadable_form_intake": (
        r"(print (it |them )?(off|out)|printed form|download the (form|applic)"
        r"|non-?fillable|not fillable|scan (it |them )?back|sign (it )?by hand"
        r"|hand-?sign|photograph (it|the form)|fax)",
        "Paper or flat-PDF intake — the strongest single automation signal.",
    ),
    "generic_inbox_front_door": (
        r"(generic (email|inbox|address)|shared (inbox|mailbox)|info@|"
        r"a random (number|email)|general (email|inbox)|catch-?all)",
        "An unowned channel is the front door; nothing has an owner or a clock.",
    ),
    "manual_triage": (
        r"(triage|triaged|triaging|sorts? through|manually (routes?|assigns?|"
        r"forwards?)|figures? out (who|where|which)|decipher)",
        "A human is acting as the router.",
    ),
    "side_duty_bottleneck": (
        r"(not (their|his|her) (full[- ]time )?job|one person (who|that)|"
        r"among (many|other) (other )?(duties|jobs|tasks)|wears many hats|"
        r"side (duty|task)|many other jobs)",
        "The process depends on someone for whom it is not the job.",
    ),
    "rekeying": (
        r"(re-?enter|re-?key|retype|type (it|the .{0,20}) (in )?again|"
        r"same information (in|into)|duplicate (entry|data entry)|"
        r"enter .{0,30} (twice|again))",
        "The same facts are entered more than once — countable, provable waste.",
    ),
    "wait_state": (
        r"(\d+\s*(?:-|–|to)\s*\d+\+?\s*(?:hours|hrs|days|business days|weeks)|"
        r"sitting there|sits (there )?for|allow \d+|takes? (about |roughly )?"
        r"(a )?(week|days?)|backlog|waiting (on|for))",
        "Explicit delay — convert directly into cycle-time before/after.",
    ),
    "manual_status_check": (
        r"(refresh(es|ing)? (it|the portal|daily)|check(s|ing)? (the portal|"
        r"back|in on)|keep (a )?(steady )?eye|follow(s|ing)? up (on|with)|"
        r"chas(e|es|ing)|status (check|update) request)",
        "Someone polls a system because nothing notifies them.",
    ),
    "results_not_routed": (
        r"(not sent to anyone|just updated in the portal|only (in|updated in) "
        r"the (portal|system)|no(body| one) is notified|have to log in to see)",
        "Results land somewhere nobody is watching.",
    ),
    "email_volume": (
        r"(\d+\+?\s*emails?|email (chain|thread)|back and forth|reply[- ]all|"
        r"forward(ed|ing)? (it|the))",
        "Email is the transport layer.",
    ),
    "spreadsheet_of_record": (
        r"(spreadsheet|excel|google sheet)s?\b.{0,40}(track|record|list|log|"
        r"master|source of truth)",
        "A spreadsheet is doing a database's job.",
    ),
    "external_portal": (
        r"(third[- ]party|separate (platform|portal|system)|vendor portal|"
        r"different (platform|site|system)|external (provider|service))",
        "An external party is in the loop — classify the integration lane.",
    ),
    "approval_by_email": (
        r"(approv\w+ (by|via) email|email(s|ed)? (back )?to (confirm|approve)|"
        r"confirms? (by|via) email|sign[- ]?off (by|via) email)",
        "Approvals have no audit trail.",
    ),
    "manual_reporting": (
        r"(pull(s|ing)? (the )?report|compile(s|d)? (a |the )?report|"
        r"weekly (report|summary|packet)|assembl\w+ (the )?(report|packet)|"
        r"manually (build|create|update)s? (the )?(report|dashboard))",
        "Recurring manual reporting — pattern 6.",
    ),
    "scheduling_thread": (
        r"(find(ing)? (a )?time|availability|schedul\w+ (a |the )?(call|meeting|"
        r"shift)|calendar|back and forth to schedule)",
        "Scheduling by correspondence — pattern 8.",
    ),
    "sensitive_identifiers": (
        r"(ssn|social security|date of birth|dob|driver'?s licen[cs]e|"
        r"passport|background check|screening|fingerprint)",
        "SENSITIVE: identifiers must go direct to the vendor, never via a form "
        "or email. See microsoft-automation-patterns.md §7.",
    ),
    "microsoft_stack": (
        r"(microsoft|office 365|m365|sharepoint|power automate|power bi|"
        r"powerapps|power apps|teams\b|outlook|entra|azure|dynamics)",
        "Microsoft signal — candidate for the Power Platform spine.",
    ),
    "google_stack": (
        r"(google (workspace|forms|sheets|drive|calendar)|gmail|apps script|"
        r"looker studio)",
        "Google signal — propose the Google equivalents, not Microsoft.",
    ),
}

ACTOR_HINTS = r"""(?ix)
\b(volunteer|member|guest|customer|client|patient|student|parent|donor|
   staff|employee|associate|manager|supervisor|director|coordinator|
   administrator|receptionist|technician|trustee|board|president|
   vendor|provider|applicant|candidate|resident)s?\b
"""


def extract_pdf(path: str) -> tuple[str, dict]:
    """Return (text, metadata). Prefers PyMuPDF, falls back to pdftotext."""
    try:
        import pymupdf  # type: ignore
    except ImportError:
        try:
            import fitz as pymupdf  # type: ignore
        except ImportError:
            pymupdf = None  # type: ignore

    if pymupdf is not None:
        doc = pymupdf.open(path)
        pages = [page.get_text() for page in doc]
        meta = {
            "pages": len(doc),
            "title": (doc.metadata or {}).get("title") or "",
            "author": (doc.metadata or {}).get("author") or "",
            "images": sum(len(p.get_images()) for p in doc),
            "extractor": "pymupdf",
        }
        doc.close()
        return "\n".join(pages), meta

    if shutil.which("pdftotext"):
        proc = subprocess.run(["pdftotext", "-layout", path, "-"],
                              capture_output=True, text=True)
        if proc.returncode == 0:
            return proc.stdout, {"extractor": "pdftotext"}

    print(f"  ! cannot extract {path}: install PyMuPDF (pip install pymupdf) "
          "or poppler-utils (pdftotext).", file=sys.stderr)
    return "", {"extractor": "none", "error": "no PDF text extractor available"}


def strip_html(raw: str) -> str:
    raw = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw, flags=re.S | re.I)
    raw = re.sub(r"<[^>]+>", " ", raw)
    import html as html_lib
    return re.sub(r"\s+", " ", html_lib.unescape(raw)).strip()


def read_source(path: str) -> tuple[str, dict]:
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return extract_pdf(path)
    with open(path, encoding="utf-8", errors="replace") as fh:
        raw = fh.read()
    if ext in (".html", ".htm"):
        return strip_html(raw), {"extractor": "html-strip"}
    return raw, {"extractor": "plain"}


def scan_signals(text: str) -> list[dict]:
    found = []
    for name, (pattern, meaning) in SIGNALS.items():
        hits = re.findall(pattern, text, re.I)
        if not hits:
            continue
        samples = []
        for match in re.finditer(pattern, text, re.I):
            start = max(0, match.start() - 90)
            end = min(len(text), match.end() + 90)
            samples.append("…" + re.sub(r"\s+", " ", text[start:end]).strip() + "…")
            if len(samples) >= 3:
                break
        found.append({
            "signal": name,
            "occurrences": len(hits),
            "meaning": meaning,
            "excerpts": samples,
        })
    found.sort(key=lambda item: item["occurrences"], reverse=True)
    return found


def scan_quantities(text: str) -> list[str]:
    """Numbers a savings model can actually use."""
    out = []
    for pattern in (
        r"\b\d[\d,]*\s*(?:volunteers?|members?|customers?|guests?|patients?|"
        r"students?|employees?|staff|associates?|locations?|sites?|branches?|"
        r"clubs?|stores?|cases?|applications?|requests?|tickets?|forms?)\b",
        r"\b\d+\s*(?:-|–|to)?\s*\d*\+?\s*(?:minutes?|mins?|hours?|hrs?|days?|"
        r"weeks?|months?)\b",
        r"\$\s?\d[\d,]*(?:\.\d+)?\s*(?:[KMB]|million|billion|thousand)?",
        r"\b\d+\s*(?:emails?|calls?|handoffs?|steps?|touchpoints?)\b",
        r"\b\d+(?:\.\d+)?\s*%",
    ):
        for match in re.findall(pattern, text, re.I):
            value = match if isinstance(match, str) else match[0]
            value = re.sub(r"\s+", " ", value).strip()
            if value and value not in out:
                out.append(value)
    return out[:60]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="*", help="PDF / text / HTML files.")
    ap.add_argument("--text", help="Pasted narrative supplied directly.")
    ap.add_argument("--dir", help="Directory of client materials.")
    ap.add_argument("--out", default="context-bundle.json")
    ap.add_argument("--max-chars", type=int, default=400_000,
                    help="Per-source text cap. Default 400000.")
    args = ap.parse_args()

    paths = list(args.files)
    if args.dir:
        for root, _, names in os.walk(args.dir):
            for name in sorted(names):
                if name.lower().endswith((".pdf", ".txt", ".md", ".html", ".htm")):
                    paths.append(os.path.join(root, name))

    if not paths and not args.text:
        ap.error("supply files, --dir, or --text")

    sources = []
    combined = []

    if args.text:
        sources.append({
            "ref": "(pasted text)",
            "type": "text",
            # A user's own account of their process is client-supplied evidence.
            "provenance": "CLIENT VERIFIED",
            "chars": len(args.text),
            "metadata": {"extractor": "inline"},
        })
        combined.append(args.text)

    for path in paths:
        if not os.path.exists(path):
            print(f"  ! missing: {path}", file=sys.stderr)
            continue
        text, meta = read_source(path)
        text = text[:args.max_chars]
        sources.append({
            "ref": path,
            "type": os.path.splitext(path)[1].lstrip(".") or "unknown",
            "provenance": "CLIENT VERIFIED" if args.dir else "SUPPLIED",
            "chars": len(text),
            "metadata": meta,
        })
        combined.append(text)

    if not combined:
        sys.exit("ERROR: nothing could be read.")

    everything = "\n\n".join(combined)
    signals = scan_signals(everything)
    actors = sorted({a.lower() for a in re.findall(ACTOR_HINTS, everything)})

    bundle = {
        "$schema": "zen-context-bundle/1",
        "generated_by": "scripts/ingest_context.py",
        "sources": sources,
        "total_chars": len(everything),
        "automation_signals": signals,
        "actors_mentioned": actors,
        "quantities_mentioned": scan_quantities(everything),
        "next_steps": [
            "Resolve the entity and scope per references/intake-and-resolution.md.",
            "Run scripts/extract_brand.py for brand tokens and platform signals.",
            "Convert each signal into a candidate workflow in research-profile.json.",
            "Treat pasted client narrative as CLIENT VERIFIED; everything else "
            "needs a source before it reaches the artifact.",
        ],
        "text": everything,
    }

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(bundle, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    print(f"Wrote {args.out}")
    print(f"  sources    : {len(sources)}  ({len(everything):,} chars)")
    print(f"  actors     : {', '.join(actors[:10]) or 'none detected'}")
    print(f"\n  automation signals ({len(signals)}):")
    for item in signals:
        flag = "  <-- SENSITIVE" if item["signal"] == "sensitive_identifiers" else ""
        print(f"    [{item['occurrences']:>2}x] {item['signal']}{flag}")
        print(f"          {item['meaning']}")
    quantities = bundle["quantities_mentioned"]
    if quantities:
        print(f"\n  quantities : {', '.join(quantities[:12])}"
              + (" …" if len(quantities) > 12 else ""))
    if not signals:
        print("    (none detected — read the material manually before proceeding)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
