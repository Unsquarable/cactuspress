"""Parametric Procedural Vignette Scene Composer for Cactus Press.

Composes 100% consistent woodcut/risograph SVG scenes around the work's exact
procedural cactus (`scripts/cactus_gen.py`) without altering a single pixel of
the core cactus morphology.

Parameters (all optional, stored under `cactus:vignettes[].scene`):
  - backdrop:  paper | desert_sun | greenhouse_grid | nursery_shelf | night_stars
  - base:      book | pot | nursery_box | gravel_verge | envelope
  - accessory: none | gardening_gloves | name_tag | bandaid | glasses | pool_noodles | price_tag
  - companion: none | robot_reader | magnifying_glass | rejected_stamp | watering_can | coffee_mug
  - callout:   optional short woodcut speech bubble (max 28 chars)
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from cactus_gen import generate_cactus_group  # noqa: E402
from generators.vines import generate_trellis_vine_group  # noqa: E402

BACKDROPS = ("paper", "desert_sun", "greenhouse_grid", "nursery_shelf", "night_stars")
BASES = ("book", "pot", "nursery_box", "gravel_verge", "envelope")
ACCESSORIES = ("none", "gardening_gloves", "name_tag", "bandaid", "glasses", "pool_noodles", "price_tag", "fake_mustache")
COMPANIONS = ("none", "robot_reader", "magnifying_glass", "rejected_stamp", "watering_can", "coffee_mug")

SCENE_OPTIONS = {
    "backdrop": list(BACKDROPS),
    "base": list(BASES),
    "accessory": list(ACCESSORIES),
    "companion": list(COMPANIONS),
}


def _render_backdrop(backdrop: str, box: dict, colors: dict) -> str:
    x, y, w, h = box["x"], box["y"], box["width"], box["height"]
    ink = colors.get("inkBlack", "#161614")
    sage = colors.get("pricklySage", "#2D5A3D")
    ochre = colors.get("desertOchre", "#D9822B")
    cream = colors.get("newsprintCream", "#F5F0E1")

    if backdrop == "desert_sun":
        hz = y + int(h * 0.72)
        return f"""
        <g id="vig-backdrop-desert" clip-path="url(#vig-art-clip)">
          <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#FFF8E2"/>
          <circle cx="{x + int(w * 0.78)}" cy="{y + int(h * 0.24)}" r="62" fill="#FFD23F" stroke="{ink}" stroke-width="4"/>
          <path d="M {x},{hz} L {x + 120},{hz - 55} L {x + 250},{hz - 55} L {x + 320},{hz} Z" fill="#E9D8B4" stroke="{ink}" stroke-width="3"/>
          <path d="M {x + w - 280},{hz} L {x + w - 210},{hz - 42} L {x + w - 80},{hz - 42} L {x + w},{hz} Z" fill="#E9D8B4" stroke="{ink}" stroke-width="3"/>
          <rect x="{x}" y="{hz}" width="{w}" height="{h - (hz - y)}" fill="#F0E3C4"/>
          <line x1="{x}" y1="{hz}" x2="{x + w}" y2="{hz}" stroke="{ink}" stroke-width="3.5"/>
          <circle cx="{x + 110}" cy="{hz + 42}" r="5" fill="{ink}"/>
          <circle cx="{x + 165}" cy="{hz + 68}" r="3.5" fill="{ink}"/>
          <circle cx="{x + w - 130}" cy="{hz + 50}" r="4.5" fill="{ink}"/>
        </g>"""

    if backdrop == "greenhouse_grid":
        lines = []
        for gx in range(x + 90, x + w, 90):
            lines.append(f'<line x1="{gx}" y1="{y}" x2="{gx}" y2="{y + h}" stroke="{sage}" stroke-opacity="0.28" stroke-width="2.5"/>')
        for gy in range(y + 85, y + h, 85):
            lines.append(f'<line x1="{x}" y1="{gy}" x2="{x + w}" y2="{gy}" stroke="{sage}" stroke-opacity="0.28" stroke-width="2.5"/>')
        return f"""
        <g id="vig-backdrop-greenhouse" clip-path="url(#vig-art-clip)">
          <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#EFF7F2"/>
          {"".join(lines)}
          <path d="M {x},{y + 72} Q {x + w // 2},{y + 10} {x + w},{y + 72}" fill="none" stroke="{ink}" stroke-width="3.5"/>
          <line x1="{x}" y1="{y + h - 78}" x2="{x + w}" y2="{y + h - 78}" stroke="{ink}" stroke-width="4"/>
          <rect x="{x}" y="{y + h - 78}" width="{w}" height="78" fill="#E7DEC8"/>
        </g>"""

    if backdrop == "nursery_shelf":
        sy = y + int(h * 0.78)
        return f"""
        <g id="vig-backdrop-nursery" clip-path="url(#vig-art-clip)">
          <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#F6F5F0"/>
          <rect x="{x + 40}" y="{y + 40}" width="{w - 80}" height="18" fill="#D7D2C3" stroke="{ink}" stroke-width="3"/>
          <rect x="{x + 40}" y="{sy}" width="{w - 80}" height="24" fill="{ochre}" stroke="{ink}" stroke-width="3.5"/>
          <text x="{x + 70}" y="{y + 30}" font-family="monospace" font-size="16" font-weight="700" fill="{sage}" opacity="0.7">AISLE 4 · ORNAMENTAL CULTIVARS (THORNLESS)</text>
        </g>"""

    if backdrop == "night_stars":
        hz = y + int(h * 0.76)
        stars = [
            (x + 95, y + 62), (x + 185, y + 110), (x + 310, y + 54),
            (x + 560, y + 86), (x + 690, y + 52), (x + 770, y + 128),
        ]
        star_svg = "".join(
            f'<path d="M {sx},{sy-10} L {sx+3},{sy-3} L {sx+10},{sy} L {sx+3},{sy+3} L {sx},{sy+10} L {sx-3},{sy+3} L {sx-10},{sy} L {sx-3},{sy-3} Z" fill="#FFD23F"/>'
            for sx, sy in stars
        )
        return f"""
        <g id="vig-backdrop-night" clip-path="url(#vig-art-clip)">
          <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#233042"/>
          {star_svg}
          <path d="M {x + w - 120},{y + 52} A 34,34 0 1,0 {x + w - 82},{y + 106} A 26,26 0 1,1 {x + w - 120},{y + 52} Z" fill="#FFD23F" stroke="{ink}" stroke-width="2.5"/>
          <rect x="{x}" y="{hz}" width="{w}" height="{h - (hz - y)}" fill="#3B4856"/>
          <line x1="{x}" y1="{hz}" x2="{x + w}" y2="{hz}" stroke="{cream}" stroke-width="3"/>
        </g>"""

    return ""


def _render_custom_base(base: str, cx: float, cy: float, colors: dict) -> str:
    ink = colors.get("inkBlack", "#161614")
    cream = colors.get("newsprintCream", "#F5F0E1")
    crimson = colors.get("bloodCrimson", "#C81D25")
    ochre = colors.get("desertOchre", "#D9822B")

    by = cy + 68
    if base == "nursery_box":
        return f"""
        <g id="vig-base-box" transform="translate({cx:.1f},{by:.1f})">
          <rect x="-126" y="-8" width="252" height="92" rx="4" fill="#E3C193" stroke="{ink}" stroke-width="4.5"/>
          <line x1="-126" y1="20" x2="126" y2="20" stroke="{ink}" stroke-width="3.5"/>
          <rect x="-84" y="34" width="168" height="34" fill="{cream}" stroke="{ink}" stroke-width="3"/>
          <text x="0" y="56" text-anchor="middle" font-family="monospace" font-size="16" font-weight="700" fill="{crimson}">HANDLE WITH GLOVES</text>
        </g>"""

    if base == "gravel_verge":
        return f"""
        <g id="vig-base-gravel" transform="translate({cx:.1f},{by:.1f})">
          <ellipse cx="0" cy="24" rx="158" ry="38" fill="#DFD5BF" stroke="{ink}" stroke-width="4"/>
          <ellipse cx="-68" cy="34" rx="14" ry="7" fill="#C4B9A2" stroke="{ink}" stroke-width="2.5"/>
          <ellipse cx="78" cy="30" rx="18" ry="8" fill="#C4B9A2" stroke="{ink}" stroke-width="2.5"/>
          <circle cx="-18" cy="46" r="5" fill="{ink}"/>
          <circle cx="34" cy="44" r="4" fill="{ink}"/>
        </g>"""

    if base == "envelope":
        return f"""
        <g id="vig-base-envelope" transform="translate({cx:.1f},{by:.1f})">
          <rect x="-140" y="-4" width="280" height="86" rx="4" fill="{cream}" stroke="{ink}" stroke-width="4.5"/>
          <polyline points="-140,-4 0,46 140,-4" fill="none" stroke="{ink}" stroke-width="4"/>
          <rect x="74" y="10" width="48" height="34" fill="#FFD23F" stroke="{ink}" stroke-width="2.5"/>
          <text x="98" y="32" text-anchor="middle" font-family="monospace" font-size="13" font-weight="700" fill="{ink}">OAI</text>
          <text x="-118" y="66" font-family="monospace" font-size="15" font-weight="700" fill="{crimson}">AIR MAIL · PRICKLY</text>
        </g>"""

    return ""


def _render_accessory(accessory: str, cx: float, cy: float, colors: dict) -> str:
    ink = colors.get("inkBlack", "#161614")
    cream = colors.get("newsprintCream", "#F5F0E1")
    crimson = colors.get("bloodCrimson", "#C81D25")
    tan = colors.get("bandAidTan", "#E0B589")
    ochre = colors.get("desertOchre", "#D9822B")

    if accessory == "gardening_gloves":
        return f"""
        <g id="vig-acc-gloves">
          <g transform="translate({cx - 148:.1f},{cy + 16:.1f}) rotate(-18)">
            <path d="M -26,28 L -26,-16 Q -26,-32 -14,-32 Q -6,-32 -6,-18 L -6,-38 Q -6,-50 4,-50 Q 14,-50 14,-36 L 14,-30 Q 24,-30 24,-18 L 24,28 Z" fill="{ochre}" stroke="{ink}" stroke-width="4"/>
            <rect x="-30" y="24" width="58" height="22" rx="4" fill="#C96F1F" stroke="{ink}" stroke-width="4"/>
          </g>
          <g transform="translate({cx + 148:.1f},{cy + 16:.1f}) rotate(18) scale(-1,1)">
            <path d="M -26,28 L -26,-16 Q -26,-32 -14,-32 Q -6,-32 -6,-18 L -6,-38 Q -6,-50 4,-50 Q 14,-50 14,-36 L 14,-30 Q 24,-30 24,-18 L 24,28 Z" fill="{ochre}" stroke="{ink}" stroke-width="4"/>
            <rect x="-30" y="24" width="58" height="22" rx="4" fill="#C96F1F" stroke="{ink}" stroke-width="4"/>
          </g>
        </g>"""

    if accessory == "name_tag":
        return f"""
        <g id="vig-acc-nametag" transform="translate({cx + 76:.1f},{cy + 42:.1f}) rotate(-7)">
          <rect x="-66" y="-32" width="132" height="66" rx="6" fill="#FFFFFF" stroke="{ink}" stroke-width="4"/>
          <rect x="-66" y="-32" width="132" height="24" rx="4" fill="{crimson}" stroke="{ink}" stroke-width="3.5"/>
          <text x="0" y="-15" text-anchor="middle" font-family="monospace" font-size="13" font-weight="700" fill="#FFFFFF">HELLO I AM</text>
          <text x="0" y="18" text-anchor="middle" font-family="Georgia,serif" font-size="18" font-weight="700" fill="{ink}">PRICKLY</text>
        </g>"""

    if accessory == "bandaid":
        return f"""
        <g id="vig-acc-bandaid" transform="translate({cx + 42:.1f},{cy - 18:.1f}) rotate(-28)">
          <rect x="-44" y="-15" width="88" height="30" rx="14" fill="{tan}" stroke="{ink}" stroke-width="3.5"/>
          <rect x="-14" y="-13" width="28" height="26" fill="{cream}" stroke="{ink}" stroke-width="2"/>
          <circle cx="-28" cy="-5" r="2.2" fill="{ink}"/><circle cx="-28" cy="5" r="2.2" fill="{ink}"/>
          <circle cx="28" cy="-5" r="2.2" fill="{ink}"/><circle cx="28" cy="5" r="2.2" fill="{ink}"/>
          <path d="M 52,10 Q 60,26 52,32 Q 44,26 52,10 Z" fill="{crimson}" stroke="{ink}" stroke-width="2.5"/>
        </g>"""

    if accessory == "glasses":
        return f"""
        <g id="vig-acc-glasses" transform="translate({cx:.1f},{cy - 54:.1f})">
          <circle cx="-34" cy="0" r="24" fill="#FFFFFF" fill-opacity="0.55" stroke="{ink}" stroke-width="5"/>
          <circle cx="34" cy="0" r="24" fill="#FFFFFF" fill-opacity="0.55" stroke="{ink}" stroke-width="5"/>
          <line x1="-10" y1="0" x2="10" y2="0" stroke="{ink}" stroke-width="5"/>
          <line x1="-58" y1="-4" x2="-74" y2="-10" stroke="{ink}" stroke-width="4.5"/>
          <line x1="58" y1="-4" x2="74" y2="-10" stroke="{ink}" stroke-width="4.5"/>
        </g>"""

    if accessory == "pool_noodles":
        return f"""
        <g id="vig-acc-noodles">
          <g transform="translate({cx - 88:.1f},{cy - 56:.1f}) rotate(-32)">
            <rect x="-14" y="-34" width="28" height="68" rx="14" fill="#FF595E" stroke="{ink}" stroke-width="4"/>
            <ellipse cx="0" cy="-26" rx="8" ry="4" fill="#FFD23F" stroke="{ink}" stroke-width="2"/>
          </g>
          <g transform="translate({cx + 90:.1f},{cy - 48:.1f}) rotate(28)">
            <rect x="-14" y="-34" width="28" height="68" rx="14" fill="#FFD23F" stroke="{ink}" stroke-width="4"/>
            <ellipse cx="0" cy="-26" rx="8" ry="4" fill="#FF595E" stroke="{ink}" stroke-width="2"/>
          </g>
        </g>"""

    if accessory == "price_tag":
        return f"""
        <g id="vig-acc-pricetag" transform="translate({cx + 112:.1f},{cy - 64:.1f}) rotate(14)">
          <path d="M -32,-12 Q -10,-28 6,-10" fill="none" stroke="{ink}" stroke-width="3"/>
          <polygon points="0,-16 74,-16 92,8 74,32 0,32" fill="#FFD23F" stroke="{ink}" stroke-width="4"/>
          <circle cx="14" cy="8" r="5" fill="{cream}" stroke="{ink}" stroke-width="2.5"/>
          <text x="48" y="14" text-anchor="middle" font-family="monospace" font-size="17" font-weight="700" fill="{ink}">$0.00</text>
        </g>"""

    if accessory == "fake_mustache":
        return f"""
        <g id="vig-acc-mustache" transform="translate({cx:.1f},{cy - 22:.1f})">
          <path d="M 0,4 C -12,-14 -38,-14 -54,0 C -62,8 -54,18 -44,12 C -36,6 -22,16 0,8 C 22,16 36,6 44,12 C 54,18 62,8 54,0 C 38,-14 12,-14 0,4 Z"
                fill="{ink}" stroke="{cream}" stroke-width="2.5"/>
          <rect x="-56" y="-8" width="14" height="6" rx="1" fill="{tan}" stroke="{ink}" stroke-width="1.5" transform="rotate(-24 -49 -5)"/>
          <rect x="42" y="-8" width="14" height="6" rx="1" fill="{tan}" stroke="{ink}" stroke-width="1.5" transform="rotate(24 49 -5)"/>
        </g>"""

    return ""


def render_fake_mustache_impostor_svg(width: int = 160, height: int = 112) -> str:
    """Woodcut Botanical Lab warning sketch: a polite garden cactus wearing a fake mustache."""
    ink = "#161614"
    sage = "#2D6A4F"
    crimson = "#C81D25"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 126" width="{width}" height="{height}" style="border:2.5px solid {ink};background:#FAF8F2;flex:0 0 auto;">
      <rect x="6" y="6" width="168" height="114" fill="#FAF8F2"/>
      <line x1="14" y1="108" x2="166" y2="108" stroke="{ink}" stroke-width="2.5"/>
      <!-- Polite thornless garden pot & smooth cactus -->
      <polygon points="52,78 96,78 90,108 58,108" fill="#E07A5F" stroke="{ink}" stroke-width="2.5"/>
      <rect x="48" y="70" width="52" height="9" rx="2" fill="#F2CC8F" stroke="{ink}" stroke-width="2.5"/>
      <ellipse cx="74" cy="48" rx="18" ry="24" fill="{sage}" stroke="{ink}" stroke-width="2.5"/>
      <!-- Googly polite eyes -->
      <circle cx="67" cy="40" r="2.6" fill="#FFFFFF" stroke="{ink}" stroke-width="1.4"/>
      <circle cx="81" cy="40" r="2.6" fill="#FFFFFF" stroke="{ink}" stroke-width="1.4"/>
      <!-- Glued-on fake handlebar mustache -->
      <path d="M 74,52 C 68,46 56,46 48,52 C 44,56 49,61 54,57 C 60,53 66,58 74,54 C 82,58 88,53 94,57 C 99,61 104,56 100,52 C 92,46 80,46 74,52 Z" fill="{ink}"/>
      <!-- Lab Stamp -->
      <g transform="translate(132, 46) rotate(-10)">
        <rect x="-36" y="-20" width="72" height="40" rx="4" fill="none" stroke="{crimson}" stroke-width="3" stroke-dasharray="5 3"/>
        <text x="0" y="-3" text-anchor="middle" font-family="monospace" font-size="9.5" font-weight="700" fill="{crimson}">FAKE WILD</text>
        <text x="0" y="10" text-anchor="middle" font-family="monospace" font-size="8" font-weight="700" fill="{crimson}">0 REJECTIONS</text>
      </g>
    </svg>"""


def _render_companion(companion: str, box: dict, colors: dict) -> str:
    ink = colors.get("inkBlack", "#161614")
    cream = colors.get("newsprintCream", "#F5F0E1")
    sage = colors.get("pricklySage", "#2D5A3D")
    crimson = colors.get("bloodCrimson", "#C81D25")

    rx = box["x"] + box["width"] - 132
    ry = box["y"] + box["height"] - 145

    if companion == "robot_reader":
        return f"""
        <g id="vig-comp-robot" transform="translate({rx:.1f},{ry:.1f})">
          <line x1="0" y1="-58" x2="0" y2="-36" stroke="{ink}" stroke-width="4"/>
          <circle cx="0" cy="-64" r="8" fill="#FFD23F" stroke="{ink}" stroke-width="3.5"/>
          <rect x="-38" y="-36" width="76" height="58" rx="12" fill="#D9E8E0" stroke="{ink}" stroke-width="4.5"/>
          <circle cx="-15" cy="-12" r="7" fill="{ink}"/>
          <circle cx="15" cy="-12" r="7" fill="{ink}"/>
          <path d="M -14,8 Q 0,18 14,8" fill="none" stroke="{ink}" stroke-width="3.5" stroke-linecap="round"/>
          <rect x="-32" y="28" width="64" height="58" rx="8" fill="#FFFFFF" stroke="{ink}" stroke-width="4.5"/>
          <rect x="-46" y="42" width="52" height="36" rx="4" fill="#FFD23F" stroke="{ink}" stroke-width="3.5"/>
          <text x="-20" y="65" text-anchor="middle" font-family="monospace" font-size="14" font-weight="700" fill="{ink}">.MD</text>
        </g>"""

    if companion == "magnifying_glass":
        return f"""
        <g id="vig-comp-lens" transform="translate({rx:.1f},{ry - 24:.1f}) rotate(-18)">
          <circle cx="0" cy="0" r="46" fill="#FFFFFF" fill-opacity="0.65" stroke="{ink}" stroke-width="6"/>
          <circle cx="0" cy="0" r="36" fill="none" stroke="{sage}" stroke-width="2.5" stroke-dasharray="6 4"/>
          <line x1="32" y1="34" x2="76" y2="86" stroke="#8C583A" stroke-width="14" stroke-linecap="round"/>
          <line x1="32" y1="34" x2="76" y2="86" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>
        </g>"""

    if companion == "rejected_stamp":
        return f"""
        <g id="vig-comp-stamp" transform="translate({rx - 10:.1f},{ry + 10:.1f}) rotate(-12)">
          <rect x="-68" y="-26" width="136" height="52" rx="6" fill="none" stroke="{crimson}" stroke-width="5" stroke-dasharray="8 4"/>
          <text x="0" y="-4" text-anchor="middle" font-family="monospace" font-size="18" font-weight="700" fill="{crimson}">REJECTED</text>
          <text x="0" y="16" text-anchor="middle" font-family="monospace" font-size="13" font-weight="700" fill="{crimson}">TOO SHARP</text>
        </g>"""

    if companion == "watering_can":
        return f"""
        <g id="vig-comp-can" transform="translate({rx:.1f},{ry + 12:.1f})">
          <rect x="-34" y="-12" width="66" height="62" rx="6" fill="#61A5C2" stroke="{ink}" stroke-width="4.5"/>
          <path d="M 32,-4 Q 62,-4 62,24 Q 62,48 32,44" fill="none" stroke="{ink}" stroke-width="5"/>
          <path d="M -34,12 L -74,-16 L -66,-28 L -34,-2 Z" fill="#61A5C2" stroke="{ink}" stroke-width="4"/>
          <circle cx="-82" cy="-6" r="4" fill="#4EA8DE" stroke="{ink}" stroke-width="2"/>
          <circle cx="-88" cy="10" r="4" fill="#4EA8DE" stroke="{ink}" stroke-width="2"/>
        </g>"""

    if companion == "coffee_mug":
        return f"""
        <g id="vig-comp-mug" transform="translate({rx:.1f},{ry + 24:.1f})">
          <path d="M -14,-44 Q -20,-58 -10,-68 M 8,-44 Q 2,-58 12,-68" fill="none" stroke="{ink}" stroke-width="3.5" stroke-linecap="round"/>
          <rect x="-34" y="-30" width="64" height="66" rx="8" fill="{cream}" stroke="{ink}" stroke-width="4.5"/>
          <path d="M 30,-18 Q 54,-18 54,4 Q 54,26 30,26" fill="none" stroke="{ink}" stroke-width="5"/>
          <text x="-2" y="8" text-anchor="middle" font-family="monospace" font-size="15" font-weight="700" fill="{ink}">DRAFT</text>
        </g>"""

    return ""


def _render_callout(callout: str, box: dict, colors: dict) -> str:
    txt = callout.strip()[:28]
    if not txt:
        return ""
    ink = colors.get("inkBlack", "#161614")
    bx = box["x"] + 38
    by = box["y"] + 34
    bw = max(160, min(330, len(txt) * 12 + 44))
    return f"""
    <g id="vig-callout" transform="translate({bx},{by})">
      <rect x="0" y="0" width="{bw}" height="52" rx="12" fill="#FFFFFF" stroke="{ink}" stroke-width="4"/>
      <polygon points="{bw - 44},52 {bw - 24},52 {bw - 18},72" fill="#FFFFFF" stroke="{ink}" stroke-width="4" stroke-linejoin="round"/>
      <line x1="{bw - 42}" y1="52" x2="{bw - 25}" y2="52" stroke="#FFFFFF" stroke-width="5"/>
      <text x="{bw // 2}" y="33" text-anchor="middle" font-family="monospace" font-size="18" font-weight="700" fill="{ink}">{html.escape(txt)}</text>
    </g>"""


def compose_vignette_scene(
    oai: str,
    thorn_level: int,
    colors: dict,
    box: dict,
    scene: dict | None = None,
) -> str:
    """Composes a complete parametric SVG scene layer around the work's exact OAI cactus."""
    sc = scene or {}
    backdrop = str(sc.get("backdrop") or "paper").strip().lower()
    base = str(sc.get("base") or "book").strip().lower()
    accessory = str(sc.get("accessory") or "none").strip().lower()
    companion = str(sc.get("companion") or "none").strip().lower()
    callout = str(sc.get("callout") or "").strip()

    # Shift hero slightly left when a side companion is present so composition stays balanced
    cx = box["x"] + box["width"] * (0.42 if companion != "none" else 0.50)
    cy = box["y"] + box["height"] / 2 + 10
    scale = min(box["width"], box["height"]) / 565.0

    # Built-in cactus_gen bases ('book' / 'pot') vs custom Vignette bases
    if str(sc.get("speciesType") or "cactus").strip().lower() == "vine":
        cactus_group, _ = generate_trellis_vine_group(
            oai,
            trail_count=max(3, int(sc.get("trailCount") or 3)),
            cx=cx,
            cy=cy,
            scale=scale,
            thorn_level=thorn_level,
        )
    else:
        cactus_base = base if base in ("book", "pot") else "none"
        cactus_group, _ = generate_cactus_group(
            oai,
            thorn_level=thorn_level,
            colors=colors,
            cx=cx,
            cy=cy,
            scale=scale,
            base=cactus_base,
            show_flower=True,
            show_bleed=True,
            show_bandaid=(accessory == "none"),
        )

    parts = [
        _render_backdrop(backdrop, box, colors),
        _render_custom_base(base, cx, cy, colors) if cactus_base == "none" else "",
        cactus_group,
        _render_accessory(accessory, cx, cy, colors),
        _render_companion(companion, box, colors),
        _render_callout(callout, box, colors),
    ]
    return "\n".join(p for p in parts if p)
