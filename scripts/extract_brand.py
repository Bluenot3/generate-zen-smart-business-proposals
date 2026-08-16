#!/usr/bin/env python3
"""Extract an organization's brand system and technology fingerprint from its web presence.

Produces a `brand-tokens.json` design-token sheet: official name, logo candidates
(ranked), color palette (ranked and role-assigned), typography, social channels,
public form/portal surfaces, and platform signals (Microsoft 365, Google Workspace,
Salesforce, Shopify, ...).

Standard library only. Works in three input modes so it never depends on the
sandbox having outbound network access:

    # 1. live fetch (when egress is permitted)
    python3 extract_brand.py --url https://example.org --out brand-tokens.json

    # 2. from HTML already retrieved by the agent (WebFetch, browser, curl)
    python3 extract_brand.py --html home.html --base-url https://example.org \
        --out brand-tokens.json

    # 3. from several saved pages at once (home + about + careers + contact)
    python3 extract_brand.py --dir ./fetched --base-url https://example.org \
        --out brand-tokens.json

Extra pages materially improve the result: CSS files carry the real palette and
type scale, careers/contact pages carry locations and platform signals.

Nothing here is authoritative on its own. Every field is emitted with a
`confidence` and a `source`, and `review_required` lists what a human must
confirm before the value reaches a client-facing artifact.
"""

from __future__ import annotations

import argparse
import html as html_lib
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter

UA = "Mozilla/5.0 (compatible; ZEN-BrandExtract/1.0)"
CA_BUNDLE = "/root/.ccr/ca-bundle.crt"

# Colors that carry no brand meaning: pure neutrals and near-neutrals.
NEUTRAL_TOLERANCE = 12
MIN_SATURATION = 0.18


# --------------------------------------------------------------------------
# fetching
# --------------------------------------------------------------------------

def _ssl_context() -> ssl.SSLContext | None:
    if os.path.exists(CA_BUNDLE):
        try:
            return ssl.create_default_context(cafile=CA_BUNDLE)
        except Exception:
            return None
    return None


def fetch(url: str, timeout: int = 25, limit: int = 3_000_000) -> str:
    """Fetch a URL as text. Raises on failure; callers decide how to degrade."""
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout, context=_ssl_context()) as resp:
        raw = resp.read(limit)
    charset = "utf-8"
    return raw.decode(charset, "replace")


# --------------------------------------------------------------------------
# color handling
# --------------------------------------------------------------------------

def _norm_hex(value: str) -> str | None:
    v = value.strip().lstrip("#").lower()
    if len(v) == 3 and all(c in "0123456789abcdef" for c in v):
        v = "".join(c * 2 for c in v)
    if len(v) == 8:  # #rrggbbaa
        v = v[:6]
    if len(v) == 6 and all(c in "0123456789abcdef" for c in v):
        return "#" + v
    return None


def _rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _saturation(hex_color: str) -> float:
    r, g, b = (c / 255 for c in _rgb(hex_color))
    mx, mn = max(r, g, b), min(r, g, b)
    if mx == 0:
        return 0.0
    return (mx - mn) / mx


def _luminance(hex_color: str) -> float:
    """WCAG relative luminance."""
    def channel(c: float) -> float:
        c /= 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = _rgb(hex_color)
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(a: str, b: str) -> float:
    la, lb = _luminance(a), _luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return round((hi + 0.05) / (lo + 0.05), 2)


def _is_neutral(hex_color: str) -> bool:
    r, g, b = _rgb(hex_color)
    return (max(r, g, b) - min(r, g, b)) <= NEUTRAL_TOLERANCE


def _harvest_colors(text: str) -> Counter:
    """Count every color literal in HTML/CSS, weighting declared brand tokens."""
    counts: Counter = Counter()

    for match in re.findall(r"#[0-9a-fA-F]{3,8}\b", text):
        norm = _norm_hex(match)
        if norm:
            counts[norm] += 1

    for r, g, b in re.findall(
        r"rgba?\(\s*(\d{1,3})[\s,]+(\d{1,3})[\s,]+(\d{1,3})", text
    ):
        try:
            norm = "#%02x%02x%02x" % (int(r), int(g), int(b))
        except ValueError:
            continue
        counts[norm] += 1

    # CSS custom properties that look like brand tokens are worth far more than
    # an arbitrary hex buried in a utility class.
    for name, value in re.findall(
        r"(--[a-zA-Z0-9_-]*(?:brand|primary|secondary|accent|theme|main)"
        r"[a-zA-Z0-9_-]*)\s*:\s*([^;}\n]+)",
        text,
        re.I,
    ):
        norm = _norm_hex(value.strip())
        if norm:
            counts[norm] += 40

    for value in re.findall(
        r'<meta[^>]+name=["\'](?:theme-color|msapplication-TileColor)["\']'
        r'[^>]+content=["\']([^"\']+)',
        text,
        re.I,
    ):
        norm = _norm_hex(value)
        if norm:
            counts[norm] += 60

    return counts


def build_palette(counts: Counter) -> dict:
    """Split harvested colors into brand hues and neutrals, then assign roles."""
    brand, neutral = [], []
    for color, weight in counts.most_common():
        entry = {
            "hex": color,
            "weight": weight,
            "saturation": round(_saturation(color), 3),
            "luminance": round(_luminance(color), 4),
        }
        if _is_neutral(color) or _saturation(color) < MIN_SATURATION:
            neutral.append(entry)
        else:
            brand.append(entry)

    palette = {
        "brand_candidates": brand[:12],
        "neutral_candidates": neutral[:12],
    }

    if brand:
        palette["primary"] = brand[0]["hex"]
    if len(brand) > 1:
        palette["secondary"] = brand[1]["hex"]
    if len(brand) > 2:
        palette["accent"] = brand[2]["hex"]

    darks = [c for c in neutral if c["luminance"] < 0.08]
    lights = [c for c in neutral if c["luminance"] > 0.80]
    palette["dark_ground"] = darks[0]["hex"] if darks else "#0b1020"
    palette["light_ground"] = lights[0]["hex"] if lights else "#ffffff"

    # Contrast guidance against the dark canvas the poster system defaults to.
    ground = palette["dark_ground"]
    checks = []
    for role in ("primary", "secondary", "accent"):
        if role in palette:
            ratio = contrast_ratio(palette[role], ground)
            checks.append({
                "role": role,
                "hex": palette[role],
                "against": ground,
                "contrast": ratio,
                "safe_for_text": ratio >= 4.5,
                "note": "" if ratio >= 4.5
                        else "Use as fill/rule only, or lighten for text on dark ground.",
            })
    palette["contrast_on_dark_ground"] = checks
    return palette


# --------------------------------------------------------------------------
# logo, type, channels, platform signals
# --------------------------------------------------------------------------

def _absolute(base: str, ref: str) -> str:
    if not base:
        return ref
    try:
        return urllib.parse.urljoin(base, ref)
    except Exception:
        return ref


def find_logos(html: str, base_url: str) -> list[dict]:
    """Rank logo candidates. SVG beats raster; declared marks beat guessed ones."""
    found: list[dict] = []

    def add(url: str, source: str, score: int) -> None:
        if not url or url.startswith("data:"):
            return
        absolute = _absolute(base_url, url.strip())
        for existing in found:
            if existing["url"] == absolute:
                existing["score"] = max(existing["score"], score)
                return
        fmt = "svg" if ".svg" in absolute.lower() else (
            absolute.rsplit(".", 1)[-1].split("?")[0].lower()[:4] or "unknown")
        found.append({
            "url": absolute,
            "source": source,
            "format": fmt,
            "score": score + (25 if fmt == "svg" else 0),
        })

    for m in re.findall(r'"logo"\s*:\s*"([^"]+)"', html):
        add(m, "schema.org/logo", 100)
    for m in re.findall(r'"logo"\s*:\s*\{[^}]*"url"\s*:\s*"([^"]+)"', html):
        add(m, "schema.org/logo.url", 100)
    for m in re.findall(
            r'<link[^>]+rel=["\'][^"\']*apple-touch-icon[^"\']*["\'][^>]+href=["\']([^"\']+)',
            html, re.I):
        add(m, "apple-touch-icon", 55)
    for m in re.findall(
            r'<link[^>]+rel=["\'][^"\']*icon[^"\']*["\'][^>]+href=["\']([^"\']+)',
            html, re.I):
        add(m, "favicon", 35)
    for m in re.findall(
            r'<meta[^>]+property=["\']og:image["\'][^>]+content=["\']([^"\']+)',
            html, re.I):
        add(m, "og:image", 45)

    # <img> tags whose src/alt/class mention a logo.
    for tag in re.findall(r"<img[^>]+>", html, re.I):
        if not re.search(r"logo|brand|wordmark", tag, re.I):
            continue
        src = re.search(r'\bsrc=["\']([^"\']+)', tag, re.I)
        if src:
            add(src.group(1), "img[logo]", 80)
        srcset = re.search(r'\bsrcset=["\']([^"\']+)', tag, re.I)
        if srcset:
            add(srcset.group(1).split(",")[0].strip().split(" ")[0], "img[srcset]", 70)

    # Inline SVG marks are the highest-fidelity asset available.
    inline = len(re.findall(r'<svg[^>]*(?:class|id)=["\'][^"\']*logo', html, re.I))

    found.sort(key=lambda item: item["score"], reverse=True)
    for item in found:
        item.pop("score", None)
    if inline:
        found.insert(0, {
            "url": None,
            "source": "inline <svg> logo",
            "format": "svg-inline",
            "note": f"{inline} inline SVG logo node(s) in page markup — copy the "
                    "vector directly from source for exact fidelity.",
        })
    return found[:10]


def find_fonts(text: str) -> dict:
    families: Counter = Counter()
    for value in re.findall(r"font-family\s*:\s*([^;}\n]+)", text, re.I):
        first = value.split(",")[0].strip().strip("'\"")
        if first and not first.startswith("var(") and len(first) < 50:
            families[first] += 1
    faces = sorted(set(re.findall(
        r"@font-face[^}]*?font-family\s*:\s*['\"]?([^;'\"}]+)", text, re.I | re.S)))
    google = sorted(set(re.findall(
        r"fonts\.googleapis\.com/css2?\?family=([^&\"'>]+)", text, re.I)))
    google = [urllib.parse.unquote(g).replace("+", " ") for g in google]
    return {
        "declared_families": [f for f, _ in families.most_common(10)],
        "self_hosted_faces": faces[:10],
        "google_fonts": google[:10],
    }


SOCIAL_HOSTS = {
    "facebook.com": "facebook", "instagram.com": "instagram",
    "twitter.com": "x", "x.com": "x", "linkedin.com": "linkedin",
    "youtube.com": "youtube", "tiktok.com": "tiktok",
    "pinterest.com": "pinterest", "threads.net": "threads",
}

# Fingerprints for the platform stack. Presence proves a *capability in use on a
# public surface* — never an organization-wide standard. See systems-and-channels.md.
PLATFORM_SIGNALS = {
    "Microsoft 365": [
        r"forms\.office\.com", r"\.sharepoint\.com", r"outlook\.office",
        r"login\.microsoftonline\.com", r"powerapps\.com", r"powerbi\.com",
        r"teams\.microsoft\.com", r"office365", r"dynamics\.com",
    ],
    "Google Workspace": [
        r"docs\.google\.com/forms", r"accounts\.google\.com",
        r"drive\.google\.com", r"sites\.google\.com",
    ],
    "Salesforce": [r"force\.com", r"salesforce\.com", r"pardot"],
    "HubSpot": [r"hs-scripts\.com", r"hubspot"],
    "Shopify": [r"cdn\.shopify\.com", r"myshopify\.com"],
    "Workday": [r"myworkdayjobs\.com", r"workday\.com"],
    "ADP": [r"adp\.com", r"workforcenow"],
    "Zendesk": [r"zendesk\.com"],
    "ServiceNow": [r"service-now\.com"],
    "Jotform": [r"jotform\.com"],
    "Typeform": [r"typeform\.com"],
    "Wufoo/SurveyMonkey": [r"wufoo\.com", r"surveymonkey\.com"],
    "Blackbaud": [r"blackbaud", r"bbnc"],
    "Daxko": [r"daxko"],
    "iClassPro/Jackrabbit": [r"iclasspro", r"jackrabbit"],
    "Mindbody": [r"mindbodyonline"],
    "Eventbrite": [r"eventbrite"],
    "DocuSign": [r"docusign"],
    "Stripe": [r"js\.stripe\.com"],
    "Square": [r"squareup\.com"],
    "WordPress": [r"wp-content", r"wp-includes"],
    "Wix": [r"wix\.com", r"wixstatic"],
    "Squarespace": [r"squarespace"],
    "Webflow": [r"webflow"],
}


def find_channels(html: str, base_url: str) -> dict:
    social: dict[str, str] = {}
    for href in re.findall(r'href=["\']([^"\']+)', html, re.I):
        low = href.lower()
        for host, name in SOCIAL_HOSTS.items():
            if host in low and name not in social:
                if re.search(r"(sharer|share\?|intent/)", low):
                    continue  # share widget, not the org's own channel
                social[name] = _absolute(base_url, href)
    return social


def find_public_forms(html: str, base_url: str) -> dict:
    """Public intake surfaces — the raw material for automation opportunities."""
    hosted, native, documents = [], [], []
    for href in re.findall(r'href=["\']([^"\']+)', html, re.I):
        low = href.lower()
        if re.search(r"(forms\.office\.com|docs\.google\.com/forms|jotform|"
                     r"typeform|wufoo|formstack|surveymonkey|cognitoforms)", low):
            url = _absolute(base_url, href)
            if url not in hosted:
                hosted.append(url)
        if low.split("?")[0].endswith((".pdf", ".doc", ".docx")):
            url = _absolute(base_url, href)
            if url not in documents and re.search(
                    r"(form|applic|registr|waiver|volunteer|intake|enroll|"
                    r"request|packet|consent|member)", low):
                documents.append(url)
    for action in re.findall(r"<form[^>]+action=[\"']([^\"']+)", html, re.I):
        url = _absolute(base_url, action)
        if url not in native:
            native.append(url)
    return {
        "hosted_form_links": hosted[:25],
        "native_form_actions": native[:25],
        # Downloadable document intake is the strongest automation tell there is:
        # a PDF a human must print, sign, scan and email back.
        "downloadable_document_intake": documents[:25],
    }


def find_platform_signals(text: str) -> list[dict]:
    signals = []
    for platform, patterns in PLATFORM_SIGNALS.items():
        hits = [p for p in patterns if re.search(p, text, re.I)]
        if hits:
            signals.append({
                "platform": platform,
                "matched_patterns": hits,
                "evidence_class": "STRONG SIGNAL",
                "scope": "public web surface only",
                "caution": "Confirms a public-surface capability, not an "
                           "organization-wide standard or licensing tier.",
            })
    return signals


def find_identity(html: str) -> dict:
    def meta(prop: str) -> str | None:
        m = re.search(
            rf'<meta[^>]+(?:property|name)=["\']{prop}["\'][^>]+content=["\']([^"\']+)',
            html, re.I)
        return html_lib.unescape(m.group(1).strip()) if m else None

    title = re.search(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)
    schema_names = re.findall(
        r'"@type"\s*:\s*"(?:Organization|LocalBusiness|Corporation|NGO|'
        r'SportsClub|Store|GovernmentOrganization)"[^}]*?"name"\s*:\s*"([^"]+)"',
        html, re.I | re.S)

    addresses = []
    for block in re.findall(r'"address"\s*:\s*\{(.*?)\}', html, re.S)[:10]:
        parts = {}
        for key in ("streetAddress", "addressLocality", "addressRegion",
                    "postalCode", "addressCountry"):
            m = re.search(rf'"{key}"\s*:\s*"([^"]+)"', block)
            if m:
                parts[key] = m.group(1)
        if parts:
            addresses.append(parts)

    return {
        "og_site_name": meta("og:site_name"),
        "og_title": meta("og:title"),
        "meta_description": meta("description") or meta("og:description"),
        "page_title": html_lib.unescape(
            re.sub(r"\s+", " ", title.group(1)).strip()) if title else None,
        "schema_org_names": sorted({html_lib.unescape(n) for n in schema_names})[:5],
        "schema_org_addresses": addresses,
    }


def find_stylesheets(html: str, base_url: str) -> list[str]:
    out = []
    for href in re.findall(
            r'<link[^>]+rel=["\']stylesheet["\'][^>]*href=["\']([^"\']+)',
            html, re.I):
        out.append(_absolute(base_url, href))
    for href in re.findall(
            r'<link[^>]+href=["\']([^"\']+\.css[^"\']*)["\']', html, re.I):
        url = _absolute(base_url, href)
        if url not in out:
            out.append(url)
    return out[:12]


# --------------------------------------------------------------------------
# assembly
# --------------------------------------------------------------------------

def build(sources: list[tuple[str, str]], base_url: str,
          follow_css: bool) -> dict:
    """sources: list of (label, text). First HTML source is treated as primary."""
    combined = "\n".join(text for _, text in sources)
    primary = sources[0][1] if sources else ""

    css_text = ""
    if follow_css and base_url:
        for sheet in find_stylesheets(primary, base_url)[:6]:
            try:
                css_text += "\n" + fetch(sheet, timeout=20, limit=1_200_000)
            except Exception as exc:  # a blocked or missing sheet is not fatal
                print(f"  ! stylesheet skipped {sheet}: "
                      f"{type(exc).__name__}", file=sys.stderr)
    everything = combined + "\n" + css_text

    identity = find_identity(primary)
    name = (identity["og_site_name"]
            or (identity["schema_org_names"] or [None])[0]
            or identity["og_title"]
            or identity["page_title"])

    tokens = {
        "$schema": "zen-brand-tokens/1",
        "generated_by": "scripts/extract_brand.py",
        "base_url": base_url or None,
        "sources_analyzed": [label for label, _ in sources],
        "stylesheets_inlined": bool(css_text),
        "identity": {
            "resolved_name_candidate": name,
            "confidence": "STRONG SIGNAL" if identity["schema_org_names"] else "HYPOTHESIS",
            **identity,
        },
        "logo_candidates": find_logos(primary, base_url),
        "palette": build_palette(_harvest_colors(everything)),
        "typography": find_fonts(everything),
        "social_channels": find_channels(primary, base_url),
        "public_forms": find_public_forms(primary, base_url),
        "platform_signals": find_platform_signals(everything),
        "review_required": [
            "Confirm the legal/public entity name and that this domain belongs "
            "to the exact target (not a parent, franchise or similarly named body).",
            "Download the top logo candidate and verify it is the current "
            "official mark in an approved variant. Never redraw or AI-approximate it.",
            "Verify palette roles against an official brand page or style guide; "
            "extracted frequency is a proxy for brand intent, not proof of it.",
            "Re-check any color whose contrast flag is false before using it for text.",
            "Treat every platform signal as a public-surface capability requiring "
            "confirmation before it appears as a named system in the proposal.",
        ],
    }
    return tokens


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--url", help="Fetch this URL directly (needs egress).")
    src.add_argument("--html", nargs="+",
                     help="One or more already-fetched HTML/CSS files.")
    src.add_argument("--dir", help="Directory of saved .html/.css files.")
    ap.add_argument("--base-url", default="",
                    help="Site root, for resolving relative asset paths. "
                         "Required with --html/--dir to get absolute logo URLs.")
    ap.add_argument("--also", nargs="*", default=[],
                    help="Extra URLs to fetch and fold in (about, careers, contact).")
    ap.add_argument("--no-css", action="store_true",
                    help="Do not follow <link rel=stylesheet> for palette/type.")
    ap.add_argument("--out", default="brand-tokens.json")
    args = ap.parse_args()

    sources: list[tuple[str, str]] = []
    base_url = args.base_url

    if args.url:
        base_url = base_url or args.url
        try:
            sources.append((args.url, fetch(args.url)))
        except urllib.error.URLError as exc:
            print(f"ERROR fetching {args.url}: {exc}\n\n"
                  "If egress is blocked, retrieve the page with the agent's own "
                  "web tooling, save it, and rerun with:\n"
                  f"  --html saved.html --base-url {args.url}", file=sys.stderr)
            return 2
        for extra in args.also:
            try:
                sources.append((extra, fetch(extra)))
            except Exception as exc:
                print(f"  ! skipped {extra}: {type(exc).__name__}", file=sys.stderr)

    elif args.html:
        for path in args.html:
            with open(path, encoding="utf-8", errors="replace") as fh:
                sources.append((path, fh.read()))

    else:
        entries = []
        for root, _, files in os.walk(args.dir):
            for fn in sorted(files):
                if fn.lower().endswith((".html", ".htm", ".css")):
                    entries.append(os.path.join(root, fn))
        if not entries:
            print(f"ERROR: no .html/.css files under {args.dir}", file=sys.stderr)
            return 2
        # HTML first: the primary source drives identity and logo extraction.
        entries.sort(key=lambda p: (p.lower().endswith(".css"), p))
        for path in entries:
            with open(path, encoding="utf-8", errors="replace") as fh:
                sources.append((path, fh.read()))

    tokens = build(sources, base_url, follow_css=not args.no_css and bool(args.url))

    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(tokens, fh, indent=2, ensure_ascii=False)
        fh.write("\n")

    pal = tokens["palette"]
    ident = tokens["identity"]
    print(f"Wrote {args.out}")
    print(f"  name      : {ident['resolved_name_candidate']} "
          f"({ident['confidence']})")
    print(f"  logos     : {len(tokens['logo_candidates'])} candidate(s)")
    if tokens["logo_candidates"]:
        top = tokens["logo_candidates"][0]
        print(f"              top -> {top.get('url') or top.get('note')}")
    print(f"  primary   : {pal.get('primary', 'none found')}")
    print(f"  secondary : {pal.get('secondary', 'none found')}")
    print(f"  accent    : {pal.get('accent', 'none found')}")
    print(f"  fonts     : {', '.join(tokens['typography']['declared_families'][:4]) or 'none'}")
    print(f"  social    : {', '.join(tokens['social_channels']) or 'none'}")
    print(f"  platforms : {', '.join(s['platform'] for s in tokens['platform_signals']) or 'none'}")
    forms = tokens["public_forms"]
    print(f"  forms     : {len(forms['hosted_form_links'])} hosted, "
          f"{len(forms['downloadable_document_intake'])} downloadable doc intake")
    for flag in pal.get("contrast_on_dark_ground", []):
        if not flag["safe_for_text"]:
            print(f"  ! {flag['role']} {flag['hex']} contrast "
                  f"{flag['contrast']}:1 on {flag['against']} — {flag['note']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
