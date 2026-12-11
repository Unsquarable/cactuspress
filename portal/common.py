"""Shared context, page shell, SVG helpers, and feed builders for Cactus Press (`portal/common.py`)."""

from __future__ import annotations

import hashlib
import html
import json
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from cactus_gen import generate_cactus_group, thorn_level_from_work  # noqa: E402
from mail_templates import mailto_work  # noqa: E402


@dataclass
class PortalContext:
    root: Path
    site_dir: Path
    works_dir: Path
    collections_dir: Path
    pages_dir: Path
    dist_covers_dir: Path
    dist_books_dir: Path
    dist_vignettes_dir: Path
    config: dict
    tokens: dict
    pub: dict
    base_url: str
    contact_email: str
    oai_prefix: str
    repo_url: str
    works: dict[str, dict]
    work_slug_by_oai: dict[str, str]
    collections: dict[str, dict]
    work_to_collections: dict[str, list[tuple[str, dict]]]
    collection_to_works: dict[str, list[tuple[str, dict, str]]] = field(default_factory=dict)
    hort_members: list[dict] = field(default_factory=list)
    hort_title: str = "The Horticulturalists"
    hort_subtitle: str = ""
    hort_photo_caption: str = ""
    hort_data_present: bool = False
    all_entries: list[dict] = field(default_factory=list)
    cactopedia_extravaganza_visuals: str = ""
    cactopedia_html: str = ""
    catalog_graph: dict | None = None


STALL_STRIPE_PALETTE = (
    "#2D6A4F",  # Forest Green
    "#C81D25",  # Crimson Red
    "#1F6F8B",  # Coastal Blue
    "#D97736",  # Burnt Orange
    "#6D3B7D",  # Desert Plum
    "#2C6E63",  # Deep Teal
    "#B5651D",  # Warm Ochre
    "#B8336A",  # Prickly Magenta
)


def stall_color_from_title(title: str) -> str:
    """Deterministically maps any stall/collection title to a bold awning stripe color."""
    digest = hashlib.sha256(title.strip().lower().encode("utf-8")).digest()
    return STALL_STRIPE_PALETTE[digest[0] % len(STALL_STRIPE_PALETTE)]

from cactus_paths import CONTENT_ROOT as ROOT, engine_path

CONFIG_PATH = ROOT / "cactus.config.json"
TOKENS_PATH = engine_path("design", "brand-tokens.json")
CONTENT_DIR = ROOT / "content"
WORKS_DIR = CONTENT_DIR / "works"
COLLECTIONS_DIR = CONTENT_DIR / "collections"
PAGES_DIR = CONTENT_DIR / "pages"

DIST_DIR = ROOT / "dist"
SITE_DIR = DIST_DIR / "site"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)



def interaction_count(work: dict, interaction_type: str) -> int:
    for item in work.get("interactionStatistic", []):
        if item.get("interactionType") == interaction_type:
            return int(item.get("userInteractionCount", 0))
    return 0


def page_shell(
    title: str,
    body: str,
    root_rel: str = "",
    jsonld: dict | None = None,
    show_header: bool = True,
    body_class: str = "",
    extra_head: str = "",
) -> str:
    ld_block = (
        f'<script type="application/ld+json">\n{json.dumps(jsonld, indent=2)}\n</script>'
        if jsonld
        else ""
    )
    header_html = (
        f"""  <header class="site-header">
    <a class="brand" href="{root_rel}index.html">&larr; CACTUS PRESS</a>
  </header>"""
        if show_header
        else ""
    )
    cls_attr = f' class="{body_class}"' if body_class else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>{html.escape(title)} — Cactus Press</title>
  {extra_head}
  <link rel="stylesheet" href="{root_rel}assets/cactus.css"/>
  <link rel="alternate" type="application/atom+xml" title="Cactus Press (All Works)" href="{root_rel}feeds/all.xml"/>
  <link rel="alternate" type="application/feed+json" title="Cactus Press (JSON Feed)" href="{root_rel}feeds/all.json"/>
  {ld_block}
</head>
<body{cls_attr}>
{header_html}
  <main>
    {body}
  </main>
  <footer class="site-footer">
    <span>Cactus · Human &amp; AI Readers Welcome</span>
    <span class="service-links">
      <a href="{root_rel}manifesto/index.html">About</a>
      <a href="{root_rel}greenhouse/index.html">Botanical Lab</a>
      <a href="{root_rel}cactopedia/index.html">Wild Species</a>
      <a href="{root_rel}privacy/index.html">Zero Cookies</a>
      <a href="{root_rel}license/index.html">Cactus License</a>
      <a href="{root_rel}feeds/cactus.opml">OPML</a>
      <a href="{root_rel}feeds/all.xml">Atom</a>
      <a href="{root_rel}catalog.jsonld">JSON-LD</a>
      <a href="{root_rel}llms.txt">llms.txt</a>
    </span>
  </footer>
</body>
</html>
"""


def wrap_svg_lines(text: str, max_chars: int = 38, max_lines: int = 3) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        cand = f"{cur} {w}".strip()
        if len(cand) <= max_chars:
            cur = cand
        else:
            if cur:
                lines.append(cur)
            cur = w
            if len(lines) >= max_lines - 1:
                break
    if cur and len(lines) < max_lines:
        lines.append(cur)
    if len(words) > sum(len(l.split()) for l in lines) and lines:
        lines[-1] = lines[-1].rstrip(".,;:") + "…"
    return lines


def render_botanical_share_card_svg(
    work: dict,
    cactus_grp: str,
    species_name: str,
    base_url: str,
    slug: str,
) -> str:
    """Generates a self-contained 1080x1080 Botanical Specimen Share Card SVG."""
    title_lines = wrap_svg_lines(work["name"], max_chars=26, max_lines=2)
    desc_lines = wrap_svg_lines(work.get("description", ""), max_chars=48, max_lines=3)
    edg = work.get("cactus:edginess", {})
    badge = f"BLEED {edg.get('score', '-')}/4 · {str(edg.get('label', 'PRICKLY')).upper()}"
    work_url = f"{base_url}/oai/work/{slug}/"

    title_svg = "".join(
        f'<text x="540" y="{675 + i * 54}" text-anchor="middle" font-family="Georgia, serif" '
        f'font-size="44" font-weight="700" fill="#161614">{html.escape(ln)}</text>'
        for i, ln in enumerate(title_lines)
    )
    desc_start_y = 675 + len(title_lines) * 54 + 14
    desc_svg = "".join(
        f'<text x="540" y="{desc_start_y + i * 36}" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" '
        f'font-size="24" fill="#2D5A3D">{html.escape(ln)}</text>'
        for i, ln in enumerate(desc_lines)
    )
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080">
  <rect width="1080" height="1080" fill="#FAF8F2"/>
  <rect x="34" y="34" width="1012" height="1012" fill="none" stroke="#161614" stroke-width="8"/>
  <rect x="52" y="52" width="976" height="976" fill="none" stroke="#161614" stroke-width="3" stroke-dasharray="10 6"/>
  <!-- Top Botanical Header -->
  <rect x="86" y="84" width="908" height="72" fill="#2D6A4F" stroke="#161614" stroke-width="4"/>
  <text x="540" y="131" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="28" font-weight="700" letter-spacing="4" fill="#FFFDF7">CACTUS PRESS · BOTANICAL SPECIMEN</text>
  <!-- Specimen Plate Frame -->
  <rect x="240" y="190" width="600" height="410" fill="#FFFFFF" stroke="#161614" stroke-width="5"/>
  <g transform="translate(290, 178) scale(1.0)">{cactus_grp}</g>
  <!-- Species & Bleed Stamp -->
  <rect x="270" y="544" width="540" height="40" fill="#FFF3B0" stroke="#161614" stroke-width="3"/>
  <text x="540" y="572" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="20" font-weight="700" fill="#161614">{html.escape(species_name.upper())} · {html.escape(badge)}</text>
  <!-- Title & Botanical Description -->
  {title_svg}
  {desc_svg}
  <!-- Footer: OAI Root & Canonical Link -->
  <line x1="86" y1="932" x2="994" y2="932" stroke="#161614" stroke-width="3"/>
  <text x="540" y="974" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="22" font-weight="700" fill="#161614">{html.escape(work_url)}</text>
  <text x="540" y="1008" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="18" fill="#5C5B55">{html.escape(work['@id'])} · HUMAN &amp; AI READERS WELCOME</text>
</svg>
"""


def pad_svg(seed: str, stage: str, tokens: dict) -> str:
    group, _ = generate_cactus_group(
        seed,
        colors=tokens["colors"],
        cx=120,
        cy=128,
        scale=0.42,
        with_book=False,
        show_flower=stage in ("flowering", "bleeding-cluster"),
        show_bleed=stage == "bleeding-cluster",
        show_bandaid=stage in ("pad", "bleeding-cluster"),
    )
    return f'<svg viewBox="0 0 240 240" width="84" height="84" aria-hidden="true">{group}</svg>'


def render_spread_cluster(work: dict, tokens: dict) -> str:
    spreads = work.get("cactus:spread", [])
    if not spreads:
        return "<p class='mono'>Not yet transplanted outside Cactus. Be the first to spread it!</p>"
    pads = []
    for sp in spreads:
        stage = sp.get("growthStage", "seedling")
        anim = sp.get("animation", "sway-soft")
        count = sp.get("audienceCount")
        metric = sp.get("audienceMetric", "reads")
        count_txt = f"{count} {metric}" if count is not None else "rooted"
        pad_seed = f"{work['@id']}::{sp['url']}"
        pads.append(
            f'<a class="cactus-pad anim-{html.escape(anim)}" href="{html.escape(sp["url"])}" target="_blank" rel="noopener">'
            f'{pad_svg(pad_seed, stage, tokens)}'
            f'<span class="pad-label">{html.escape(sp["platform"])}</span>'
            f'<span class="pad-count">{html.escape(stage)} · {html.escape(count_txt)}</span>'
            f'</a>'
        )
    return f'<div class="cactus-cluster">{"".join(pads)}</div>'


def build_atom_feed(title: str, feed_url: str, site_url: str, entries: list[dict]) -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    items = []
    for e in entries:
        items.append(
            f"""  <entry>
    <id>{html.escape(e['oai'])}</id>
    <title>{html.escape(e['title'])}</title>
    <link href="{html.escape(e['url'])}"/>
    <updated>{html.escape(e['updated'])}</updated>
    <summary>{html.escape(e['summary'])}</summary>
  </entry>"""
        )
    return f"""<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>{html.escape(title)}</title>
  <id>{html.escape(feed_url)}</id>
  <link href="{html.escape(feed_url)}" rel="self"/>
  <link href="{html.escape(site_url)}"/>
  <updated>{now}</updated>
{chr(10).join(items)}
</feed>
"""


def build_json_feed(title: str, feed_url: str, site_url: str, entries: list[dict]) -> str:
    payload = {
        "version": "https://jsonfeed.org/version/1.1",
        "title": title,
        "home_page_url": site_url,
        "feed_url": feed_url,
        "items": [
            {
                "id": e["oai"],
                "url": e["url"],
                "title": e["title"],
                "summary": e["summary"],
                "date_published": e["updated"],
            }
            for e in entries
        ],
    }
    return json.dumps(payload, indent=2)
