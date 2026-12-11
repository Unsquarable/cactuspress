#!/usr/bin/env python3
"""Zero-dependency Cactus Adv Vignette Generator (1080x1080 square + share packs).

Generates easy-to-spread square vignettes for LinkedIn, social media, and email
from `cactus:vignettes` defined in each work's `work.jsonld`.

Outputs per vignette:
  - dist/vignettes/<slug>/<vignette-id>.svg       (1080x1080 square visual)
  - dist/vignettes/<slug>/<vignette-id>-share.md  (LinkedIn, short social, & email copy + link)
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
from cactus_gen import generate_cactus_group, thorn_level_from_work
from generators.vignettes import compose_vignette_scene

from cactus_paths import CONTENT_ROOT as ROOT, engine_path

CONFIG_PATH = ROOT / "cactus.config.json"
TOKENS_PATH = engine_path("design", "brand-tokens.json")
WORKS_DIR = ROOT / "content" / "works"
DIST_VIGNETTES_DIR = ROOT / "dist" / "vignettes"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def resolve_vignette_image(work_dir: Path, vig: dict) -> Path | None:
    if vig.get("rawImage"):
        candidate = work_dir / vig["rawImage"]
        if candidate.exists():
            return candidate
    for ext in ("png", "jpg", "jpeg", "webp"):
        candidate = work_dir / f"cover-raw.{ext}"
        if candidate.exists():
            return candidate
    return None


def thorn_frame_svg(x: int, y: int, w: int, h: int, color: str, step: int = 90) -> str:
    parts = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{color}" stroke-width="5"/>'
    ]
    for tx in range(x + step, x + w, step):
        parts.append(f'<polygon points="{tx-6},{y} {tx},{y-14} {tx+6},{y}" fill="{color}"/>')
        parts.append(f'<polygon points="{tx-6},{y+h} {tx},{y+h+14} {tx+6},{y+h}" fill="{color}"/>')
    for ty in range(y + step, y + h, step):
        parts.append(f'<polygon points="{x},{ty-6} {x-14},{ty} {x},{ty+6}" fill="{color}"/>')
        parts.append(f'<polygon points="{x+w},{ty-6} {x+w+14},{ty} {x+w},{ty+6}" fill="{color}"/>')
    return "\n    ".join(parts)


def procedural_vignette_scene(seed: str, thorn_level: int, colors: dict, box: dict) -> str:
    """Multi-species procedural books-cactus scene for square vignettes."""
    cx = box["x"] + box["width"] / 2
    cy = box["y"] + box["height"] / 2 + 12
    scale = min(box["width"], box["height"]) / 560.0
    group, _ = generate_cactus_group(
        seed,
        thorn_level=thorn_level,
        colors=colors,
        cx=cx,
        cy=cy,
        scale=scale,
        base="book",
        show_flower=True,
        show_bleed=True,
        show_bandaid=True,
    )
    return group


def embedded_image_svg(img_path: Path, box: dict) -> str:
    mime, _ = mimetypes.guess_type(img_path.name)
    mime = mime or "image/png"
    b64 = base64.b64encode(img_path.read_bytes()).decode("ascii")
    return f"""
    <g clip-path="url(#vig-art-clip)">
      <image href="data:{mime};base64,{b64}"
             x="{box['x']}" y="{box['y']}" width="{box['width']}" height="{box['height']}"
             preserveAspectRatio="xMidYMid meet"
             filter="url(#cactus-riso-grade)"/>
    </g>"""


def render_vignette_svg(
    work: dict,
    vig: dict,
    tokens: dict,
    entry_url: str,
    img_path: Path | None,
) -> str:
    colors = tokens["colors"]
    typo = tokens["typography"]
    size = tokens["vignette"]["size"]
    box = tokens["vignette"]["safeArtBox"]

    oai = work["@id"]
    dom_edginess = work.get("cactus:edginess", {}).get("dominantLevel", "scratched")
    caution_text = tokens["edginessBadges"].get(dom_edginess, "HANDLE WITH GLOVES")
    sentence_lines = textwrap.wrap(vig["sceneSentence"], width=38)[:3]
    sentence_svg = "\n      ".join(
        f'<tspan x="{size // 2}" dy="{0 if i == 0 else 44}">{html.escape(line)}</tspan>'
        for i, line in enumerate(sentence_lines)
    )
    cta = vig.get("ctaLabel", "READ AT CACTUS")

    sc_data = dict(vig.get("scene") or {})
    sc_data.setdefault("speciesType", str(work.get("cactus:speciesType") or "cactus").strip().lower())
    sc_data.setdefault("trailCount", len(work.get("cactus:vineTrail") or []))
    art_layer = (
        embedded_image_svg(img_path, box)
        if img_path
        else compose_vignette_scene(oai, thorn_level_from_work(work), colors, box, scene=sc_data)
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  <defs>
    <clipPath id="vig-art-clip">
      <rect x="{box['x']}" y="{box['y']}" width="{box['width']}" height="{box['height']}" rx="8"/>
    </clipPath>
    <filter id="cactus-riso-grade">
      <feColorMatrix type="saturate" values="0.82"/>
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

  <rect width="{size}" height="{size}" fill="{colors['newsprintCream']}"/>

  <g id="thorn-frame">
    {thorn_frame_svg(48, 48, size - 96, size - 96, colors['inkBlack'], step=98)}
  </g>

  <!-- Top Bar -->
  <text x="86" y="122" font-family="{typo['mono']}" font-size="28" font-weight="700"
        letter-spacing="4" fill="{colors['pricklySage']}">CACTUS PRESS</text>
  <g transform="translate(808, 114) rotate(3)">
    <rect x="-175" y="-26" width="350" height="50" rx="5"
          fill="none" stroke="{colors['bloodCrimson']}" stroke-width="4" stroke-dasharray="10 5"/>
    <text x="0" y="7" text-anchor="middle" font-family="{typo['mono']}" font-size="19"
          font-weight="700" fill="{colors['bloodCrimson']}">{html.escape(caution_text)}</text>
  </g>
  <line x1="86" y1="158" x2="{size-86}" y2="158" stroke="{colors['inkBlack']}" stroke-width="3"/>

  <!-- Square Scene Art Box -->
  <rect x="{box['x']}" y="{box['y']}" width="{box['width']}" height="{box['height']}" rx="8"
        fill="{colors['paperShadow']}" fill-opacity="0.35" stroke="{colors['inkBlack']}" stroke-width="2.5" stroke-dasharray="7 7"/>
  {art_layer}

  <!-- One-Sentence Scene Caption -->
  <text x="{size // 2}" y="772" text-anchor="middle" font-family="{typo['display']}"
        font-size="36" font-weight="700" fill="{colors['inkBlack']}">
      {sentence_svg}
  </text>

  <!-- Footer CTA & Link -->
  <line x1="86" y1="908" x2="{size-86}" y2="908" stroke="{colors['inkBlack']}" stroke-width="3"/>
  <g transform="translate(86, 932)">
    <rect x="0" y="0" width="330" height="48" rx="24" fill="{colors['inkBlack']}"/>
    <text x="165" y="31" text-anchor="middle" font-family="{typo['mono']}" font-size="18"
          font-weight="700" fill="{colors['newsprintCream']}">{html.escape(cta)}</text>
  </g>
  <text x="{size-86}" y="956" text-anchor="end" font-family="{typo['mono']}" font-size="18"
        font-weight="700" fill="{colors['pricklySage']}">{html.escape(entry_url)}</text>
  <text x="{size-86}" y="986" text-anchor="end" font-family="{typo['mono']}" font-size="16"
        fill="{colors['inkBlack']}">{html.escape(oai)}</text>

  <rect width="{size}" height="{size}" fill="transparent" filter="url(#paper-grain)" pointer-events="none"/>
</svg>
"""


def render_share_pack(work: dict, vig: dict, entry_url: str, svg_filename: str) -> str:
    tags = " ".join(f"#{k.replace('-', '')}" for k in work.get("keywords", []))
    oai = work["@id"]
    title = work["name"]
    sentence = vig["sceneSentence"]
    post_text = vig["postText"]
    cta = vig.get("ctaLabel", "Read at Cactus")

    return f"""# Share Pack — {title} (`{vig['id']}`)

- **Square Vignette Asset:** `{svg_filename}` (`1080×1080`)
- **Entry URL:** {entry_url}
- **Canonical OAI:** `{oai}`

---

## LinkedIn Post

{sentence}

{post_text}

👉 {cta}: {entry_url}
OAI: {oai}

#CactusPress {tags}

---

## Short Social (Mastodon / Bluesky / X)

{sentence} {cta}: {entry_url} ({oai}) #CactusPress

---

## Email Newsletter Snippet (Plain Text)

[Image: {svg_filename} — "{sentence}"]

{post_text}

Read it here: {entry_url}
(Canonical OAI: {oai} — Human & AI readers welcome.)

---

## Email Newsletter Snippet (HTML)

```html
<figure style="max-width:540px;margin:0 auto;font-family:Georgia,serif;color:#161614;">
  <a href="{html.escape(entry_url)}">
    <img src="{html.escape(svg_filename)}" alt="{html.escape(sentence)}" style="width:100%;height:auto;display:block;border:2px solid #161614;" />
  </a>
  <figcaption style="margin-top:12px;font-size:16px;line-height:1.5;">
    <strong>{html.escape(sentence)}</strong><br/>
    {html.escape(post_text)}<br/>
    <a href="{html.escape(entry_url)}" style="color:#C81D25;font-weight:bold;">{html.escape(cta)} &rarr;</a>
  </figcaption>
</figure>
```
"""


def build_vignettes_for_work(slug: str, *, force: bool = False) -> int:
    config = load_json(CONFIG_PATH)
    tokens = load_json(TOKENS_PATH)
    work_dir = WORKS_DIR / slug
    work_path = work_dir / "work.jsonld"
    if not work_path.exists():
        raise FileNotFoundError(f"Work not found: {work_path}")

    work = load_json(work_path)
    vignettes = work.get("cactus:vignettes", [])
    if not vignettes:
        print(f"No cactus:vignettes defined for '{slug}'.")
        return 0

    base_url = config["publisher"]["baseUrl"].rstrip("/")
    out_dir = DIST_VIGNETTES_DIR / slug
    expected_outputs = [
        out_dir / f"{vig['id']}{ext}"
        for vig in vignettes
        for ext in (".svg", "-share.md")
    ]
    extra = [CONFIG_PATH, TOKENS_PATH]
    if is_fresh("vignettes", slug, work_dir, expected_outputs, extra_files=extra, force=force):
        print(f"Cached {len(vignettes)} vignette(s) for '{slug}' (unchanged)")
        return 0

    out_dir.mkdir(parents=True, exist_ok=True)

    for vig in vignettes:
        vid = vig["id"]
        anchor = vig.get("targetAnchor", "")
        entry_url = f"{base_url}/oai/work/{slug}/{anchor}"
        img_path = resolve_vignette_image(work_dir, vig)

        svg_name = f"{vid}.svg"
        svg_content = render_vignette_svg(work, vig, tokens, entry_url, img_path)
        share_md = render_share_pack(work, vig, entry_url, svg_name)

        (out_dir / svg_name).write_text(svg_content, encoding="utf-8")
        (out_dir / f"{vid}-share.md").write_text(share_md, encoding="utf-8")

    mark_built("vignettes", slug, work_dir, extra_files=extra)
    print(f"Generated {len(vignettes)} square vignette(s) + share pack(s) for '{slug}' -> {out_dir}")
    return len(vignettes)


def main() -> int:
    parser = argparse.ArgumentParser(description="Cactus Square Adv Vignette Generator")
    parser.add_argument("slug", nargs="?", help="Work slug under content/works/")
    parser.add_argument("--all", action="store_true", help="Generate vignettes for all works")
    parser.add_argument("--force", action="store_true", help="Rebuild even if content hash is unchanged")
    args = parser.parse_args()

    if args.all:
        for p in sorted(WORKS_DIR.iterdir()):
            if p.is_dir() and not p.name.startswith("."):
                build_vignettes_for_work(p.name, force=args.force)
        return 0

    if not args.slug:
        parser.error("Provide a work slug or pass --all")

    build_vignettes_for_work(args.slug, force=args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
