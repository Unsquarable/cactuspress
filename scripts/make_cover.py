#!/usr/bin/env python3
"""Zero-dependency Cactus Cover Compositor.

Generates consistent Books-Cactus covers from either:
  1. An AI-generated raw sketch (`content/works/<slug>/cover-raw.{png,jpg,webp}`)
     normalized into the Cactus palette via SVG filters + paper grain, OR
  2. A deterministic procedural books-cactus SVG emblem seeded by the work's OAI ID.

Outputs:
  - dist/covers/<slug>/cover-web.svg         (1600x2400 front cover for web & EPUB)
  - dist/covers/<slug>/cover-print-wrap.svg  (A5 print wrap with dynamic spine + bleed + crop marks)
"""

from __future__ import annotations

import argparse
import base64
import html
import json
import mimetypes
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from build_cache import is_fresh, mark_built
from cactus_paths import CONTENT_ROOT as ROOT, engine_path
from species import get_species

TOKENS_PATH = engine_path("design", "brand-tokens.json")
WORKS_DIR = ROOT / "content" / "works"
DIST_COVERS_DIR = ROOT / "dist" / "covers"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def author_names(work: dict) -> str:
    author = work.get("author", {})
    if isinstance(author, list):
        return ", ".join(a.get("name", "") for a in author if a.get("name"))
    return author.get("name", "Anonymous Cactus")


def find_raw_cover(work_dir: Path) -> Path | None:
    for ext in ("png", "jpg", "jpeg", "webp"):
        candidate = work_dir / f"cover-raw.{ext}"
        if candidate.exists():
            return candidate
    return None


def thorn_border_svg(x: int, y: int, w: int, h: int, color: str, step: int = 80) -> str:
    """Draws a crisp perimeter frame with small outward cactus thorns."""
    thorns: list[str] = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{color}" stroke-width="6"/>'
    ]
    # Top & bottom thorns
    for tx in range(x + step, x + w, step):
        thorns.append(f'<polygon points="{tx-8},{y} {tx},{y-18} {tx+8},{y}" fill="{color}"/>')
        thorns.append(f'<polygon points="{tx-8},{y+h} {tx},{y+h+18} {tx+8},{y+h}" fill="{color}"/>')
    # Left & right thorns
    for ty in range(y + step, y + h, step):
        thorns.append(f'<polygon points="{x},{ty-8} {x-18},{ty} {x},{ty+8}" fill="{color}"/>')
        thorns.append(f'<polygon points="{x+w},{ty-8} {x+w+18},{ty} {x+w},{ty+8}" fill="{color}"/>')
    return "\n    ".join(thorns)


def procedural_cactus_emblem(work: dict, colors: dict, box: dict) -> str:
    """Multi-species procedural botanical emblem seeded by OAI via the Species Registry."""
    cx = box["x"] + box["width"] / 2
    cy = box["y"] + box["height"] / 2 + 20
    scale = min(box["width"], box["height"]) / 640.0
    group, _ = get_species(work).render_specimen_svg(
        work,
        cx=cx,
        cy=cy,
        scale=scale,
        base="book",
        colors=colors,
        show_bleed=True,
        show_bandaid=True,
    )
    return group


def embedded_ai_sketch_svg(raw_path: Path, box: dict) -> str:
    """Embeds a raw AI cover sketch with Cactus risograph contrast normalization."""
    mime, _ = mimetypes.guess_type(raw_path.name)
    mime = mime or "image/png"
    b64 = base64.b64encode(raw_path.read_bytes()).decode("ascii")
    return f"""
    <!-- Embedded AI Sketch (normalized via Cactus risograph filter) -->
    <g clip-path="url(#art-box-clip)">
      <image href="data:{mime};base64,{b64}"
             x="{box['x']}" y="{box['y']}" width="{box['width']}" height="{box['height']}"
             preserveAspectRatio="xMidYMid meet"
             filter="url(#cactus-riso-grade)"/>
    </g>"""


def render_web_cover(work: dict, tokens: dict, raw_cover: Path | None) -> str:
    colors = tokens["colors"]
    typo = tokens["typography"]
    w = tokens["cover"]["webWidth"]
    h = tokens["cover"]["webHeight"]
    box = tokens["cover"]["safeArtBox"]

    oai = work["@id"]
    title = work["name"]
    author = author_names(work)
    dom_edginess = work.get("cactus:edginess", {}).get("dominantLevel", "scratched")
    caution_text = tokens["edginessBadges"].get(dom_edginess, "HANDLE WITH GLOVES")

    title_lines = textwrap.wrap(title, width=24)[:3]
    title_tspans = "\n      ".join(
        f'<tspan x="120" dy="{0 if i == 0 else 104}">{html.escape(line)}</tspan>'
        for i, line in enumerate(title_lines)
    )

    art_layer = (
        embedded_ai_sketch_svg(raw_cover, box)
        if raw_cover
        else procedural_cactus_emblem(work, colors, box)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">
  <defs>
    <clipPath id="art-box-clip">
      <rect x="{box['x']}" y="{box['y']}" width="{box['width']}" height="{box['height']}" rx="8"/>
    </clipPath>
    <filter id="cactus-riso-grade">
      <feColorMatrix type="saturate" values="0.82"/>
      <feComponentTransfer>
        <feFuncR type="linear" slope="1.08" intercept="-0.03"/>
        <feFuncG type="linear" slope="1.05" intercept="-0.02"/>
        <feFuncB type="linear" slope="0.96" intercept="0.01"/>
      </feComponentTransfer>
    </filter>
    <filter id="paper-grain" x="0%" y="0%" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" stitchTiles="stitch" result="noise"/>
      <feColorMatrix type="saturate" values="0" in="noise" result="grayNoise"/>
      <feComponentTransfer in="grayNoise" result="softNoise">
        <feFuncA type="linear" slope="0.045"/>
      </feComponentTransfer>
      <feComposite in="softNoise" in2="SourceGraphic" operator="over"/>
    </filter>
  </defs>

  <!-- Paper Base -->
  <rect width="{w}" height="{h}" fill="{colors['newsprintCream']}"/>

  <!-- Cactus Thorn Border -->
  <g id="thorn-frame">
    {thorn_border_svg(72, 72, w - 144, h - 144, colors['inkBlack'], step=110)}
  </g>

  <!-- Header Colophon Bar -->
  <text x="120" y="168" font-family="{typo['mono']}" font-size="38" font-weight="700"
        letter-spacing="6" fill="{colors['pricklySage']}">CACTUS PRESS</text>

  <!-- Tilted Caution / Edginess Stamp -->
  <g transform="translate(1240, 160) rotate(5)">
    <rect x="-245" y="-38" width="490" height="72" rx="6"
          fill="none" stroke="{colors['bloodCrimson']}" stroke-width="6" stroke-dasharray="14 6"/>
    <text x="0" y="10" text-anchor="middle" font-family="{typo['mono']}" font-size="28"
          font-weight="700" letter-spacing="2" fill="{colors['bloodCrimson']}">{html.escape(caution_text)}</text>
  </g>

  <line x1="120" y1="220" x2="{w-120}" y2="220" stroke="{colors['inkBlack']}" stroke-width="4"/>

  <!-- Title & Author Block -->
  <text x="120" y="328" font-family="{typo['display']}" font-size="86" font-weight="700" fill="{colors['inkBlack']}">
      {title_tspans}
  </text>
  <text x="120" y="{328 + len(title_lines) * 104 + 10}" font-family="{typo['body']}" font-size="44"
        font-style="italic" fill="{colors['pricklySage']}">{html.escape(author)}</text>

  <!-- Safe Art Box Frame & Illustration -->
  <rect x="{box['x']}" y="{box['y']}" width="{box['width']}" height="{box['height']}" rx="8"
        fill="{colors['paperShadow']}" fill-opacity="0.35" stroke="{colors['inkBlack']}" stroke-width="3" stroke-dasharray="8 8"/>
  {art_layer}

  <!-- Footer Metadata & OAI Stamp -->
  <line x1="120" y1="1990" x2="{w-120}" y2="1990" stroke="{colors['inkBlack']}" stroke-width="4"/>
  <text x="120" y="2065" font-family="{typo['mono']}" font-size="30" font-weight="700" fill="{colors['inkBlack']}">
    {html.escape(oai)}
  </text>
  <text x="120" y="2125" font-family="{typo['mono']}" font-size="24" fill="{colors['pricklySage']}">
    CACTUS LICENSE (CC BY 4.0 + HANDLE WITH CAUTION)
  </text>

  <!-- AI Readers Welcome Pill -->
  <g transform="translate(120, 2170)">
    <rect x="0" y="0" width="440" height="58" rx="29" fill="{colors['inkBlack']}"/>
    <text x="220" y="38" text-anchor="middle" font-family="{typo['mono']}" font-size="24"
          font-weight="700" fill="{colors['newsprintCream']}">HUMAN &amp; AI READERS WELCOME</text>
  </g>

  <!-- Subtle Risograph Paper Grain -->
  <rect width="{w}" height="{h}" fill="transparent" filter="url(#paper-grain)" pointer-events="none"/>
</svg>
"""


def render_print_wrap(work: dict, tokens: dict, pages: int) -> str:
    """Generates a print-ready wrap SVG (Back + Dynamic Spine + Front) in millimetres."""
    colors = tokens["colors"]
    typo = tokens["typography"]
    trim = tokens["cover"]["printTrimMm"]
    trim_w = trim["width"]
    trim_h = trim["height"]
    bleed = trim["bleed"]
    spine_w = max(5.0, round(pages * trim["paperThicknessMmPerPage"], 2))

    total_w = round(bleed + trim_w + spine_w + trim_w + bleed, 2)
    total_h = round(bleed + trim_h + bleed, 2)

    back_x = bleed
    spine_x = bleed + trim_w
    front_x = bleed + trim_w + spine_w

    oai = work["@id"]
    title = work["name"]
    author = author_names(work)
    blurb_lines = textwrap.wrap(work.get("description", ""), width=42)[:7]
    rider_lines = textwrap.wrap(work.get("cactus:licenseRider", ""), width=46)[:4]

    blurb_svg = "\n    ".join(
        f'<tspan x="{back_x + 14}" dy="{0 if i == 0 else 5.8}">{html.escape(line)}</tspan>'
        for i, line in enumerate(blurb_lines)
    )
    rider_svg = "\n    ".join(
        f'<tspan x="{back_x + 14}" dy="{0 if i == 0 else 4.2}">{html.escape(line)}</tspan>'
        for i, line in enumerate(rider_lines)
    )
    front_title_lines = textwrap.wrap(title, width=20)[:3]
    front_title_svg = "\n    ".join(
        f'<tspan x="{front_x + 14}" dy="{0 if i == 0 else 10.5}">{html.escape(line)}</tspan>'
        for i, line in enumerate(front_title_lines)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{total_w}mm" height="{total_h}mm" viewBox="0 0 {total_w} {total_h}">
  <!-- Full Bleed Background -->
  <rect width="{total_w}" height="{total_h}" fill="{colors['newsprintCream']}"/>

  <!-- Spine Band -->
  <rect x="{spine_x}" y="0" width="{spine_w}" height="{total_h}" fill="{colors['pricklySage']}"/>
  <text x="{spine_x + spine_w/2}" y="{total_h/2}" text-anchor="middle" dominant-baseline="middle"
        transform="rotate(90 {spine_x + spine_w/2} {total_h/2})"
        font-family="{typo['mono']}" font-size="3.4" font-weight="700" fill="{colors['newsprintCream']}">
    CACTUS · {html.escape(title[:38])}
  </text>

  <!-- Back Cover -->
  <text x="{back_x + 14}" y="{bleed + 20}" font-family="{typo['mono']}" font-size="3.5" font-weight="700"
        fill="{colors['bloodCrimson']}">HANDLE WITH CAUTION</text>
  <text x="{back_x + 14}" y="{bleed + 32}" font-family="{typo['body']}" font-size="4.4" fill="{colors['inkBlack']}">
    {blurb_svg}
  </text>
  <rect x="{back_x + 12}" y="{bleed + trim_h - 46}" width="{trim_w - 24}" height="32" rx="2"
        fill="{colors['bandAidTan']}" fill-opacity="0.35" stroke="{colors['inkBlack']}" stroke-width="0.4"/>
  <text x="{back_x + 14}" y="{bleed + trim_h - 38}" font-family="{typo['mono']}" font-size="2.8" fill="{colors['inkBlack']}">
    {rider_svg}
  </text>
  <text x="{back_x + 14}" y="{bleed + trim_h - 8}" font-family="{typo['mono']}" font-size="2.9" font-weight="700"
        fill="{colors['inkBlack']}">{html.escape(oai)}</text>

  <!-- Front Cover -->
  <rect x="{front_x + 8}" y="{bleed + 8}" width="{trim_w - 16}" height="{trim_h - 16}"
        fill="none" stroke="{colors['inkBlack']}" stroke-width="0.7"/>
  <text x="{front_x + 14}" y="{bleed + 20}" font-family="{typo['mono']}" font-size="3.8" font-weight="700"
        letter-spacing="0.8" fill="{colors['pricklySage']}">CACTUS PRESS</text>
  <text x="{front_x + 14}" y="{bleed + 40}" font-family="{typo['display']}" font-size="9" font-weight="700"
        fill="{colors['inkBlack']}">
    {front_title_svg}
  </text>
  <text x="{front_x + 14}" y="{bleed + 40 + len(front_title_lines)*10.5 + 4}" font-family="{typo['body']}"
        font-size="4.8" font-style="italic" fill="{colors['pricklySage']}">{html.escape(author)}</text>
  <text x="{front_x + 14}" y="{bleed + trim_h - 14}" font-family="{typo['mono']}" font-size="2.8"
        fill="{colors['inkBlack']}">{html.escape(oai)} · HUMAN &amp; AI READERS WELCOME</text>

  <!-- Trim & Fold Guides -->
  <g stroke="{colors['bloodCrimson']}" stroke-width="0.2" stroke-dasharray="2 2" opacity="0.7">
    <rect x="{bleed}" y="{bleed}" width="{trim_w * 2 + spine_w}" height="{trim_h}" fill="none"/>
    <line x1="{spine_x}" y1="0" x2="{spine_x}" y2="{total_h}"/>
    <line x1="{front_x}" y1="0" x2="{front_x}" y2="{total_h}"/>
  </g>
</svg>
"""


def build_cover(slug: str, pages: int, *, force: bool = False) -> bool:
    tokens = load_json(TOKENS_PATH)
    work_dir = WORKS_DIR / slug
    work_path = work_dir / "work.jsonld"
    if not work_path.exists():
        raise FileNotFoundError(f"Work not found: {work_path}")

    out_dir = DIST_COVERS_DIR / slug
    outputs = [out_dir / "cover-web.svg", out_dir / "cover-print-wrap.svg"]
    extra = [TOKENS_PATH]
    salt = f"pages={pages}"
    if is_fresh("cover", slug, work_dir, outputs, extra_files=extra, extra_salt=salt, force=force):
        print(f"Cached covers for '{slug}' (unchanged)")
        return False

    work = load_json(work_path)
    raw_cover = find_raw_cover(work_dir)

    out_dir.mkdir(parents=True, exist_ok=True)

    web_svg = render_web_cover(work, tokens, raw_cover)
    wrap_svg = render_print_wrap(work, tokens, pages=pages)

    (out_dir / "cover-web.svg").write_text(web_svg, encoding="utf-8")
    (out_dir / "cover-print-wrap.svg").write_text(wrap_svg, encoding="utf-8")
    mark_built("cover", slug, work_dir, extra_files=extra, extra_salt=salt)

    source_mode = f"AI sketch ({raw_cover.name})" if raw_cover else "procedural OAI emblem"
    print(f"Generated covers for '{slug}' using {source_mode} -> {out_dir}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Cactus Cover Compositor")
    parser.add_argument("slug", nargs="?", help="Work slug under content/works/")
    parser.add_argument("--all", action="store_true", help="Generate covers for all works")
    parser.add_argument("--pages", type=int, default=80, help="Page count for print spine calculation")
    parser.add_argument("--force", action="store_true", help="Rebuild even if content hash is unchanged")
    args = parser.parse_args()

    if args.all:
        for p in sorted(WORKS_DIR.iterdir()):
            if p.is_dir() and not p.name.startswith("."):
                build_cover(p.name, args.pages, force=args.force)
        return 0

    if not args.slug:
        parser.error("Provide a work slug or pass --all")

    build_cover(args.slug, args.pages, force=args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
