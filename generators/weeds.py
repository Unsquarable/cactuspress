"""Procedural Wild Weeds (Ruderal Chasmophytes) SVG Generator for Cactus Press.

100% style parity with `scripts/cactus_gen.py` & `generators/vines.py`:
  - Shared `500x470` coordinate frame (`cx=250, cy=225`), bold `8.5px` `#161614` ink.
  - Clean flat botanical fills using `CACTUS_PALETTES`, `FLOWER_HUES`, `POT_PALETTES`,
    and `_random_pot_base(...)`.
  - Wild Weed form: a stubborn ruderal chasmophyte (dandelion, wall pellitory,
    toadflax, fleabane, or masonry buddleja) bursting out of a cracked grey
    concrete slab wedged into the market pot, with anchored leaves, stems,
    and wildflowers scaling with `crack_level` (1..4).
  - Cultivar form: a sterile minimalist designer concrete cube with neat white
    Zen pebbles, one politely trimmed sprig, and a `'CURATED'` boutique tag.
"""

from __future__ import annotations

import hashlib
import html
import math
import random
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from cactus_gen import (  # noqa: E402
    CACTUS_PALETTES,
    FLOWER_HUES,
    POT_PALETTES,
    POT_SHAPES,
    _random_pot_base,
)

INK = "#161614"

# (binomial, common_name, stem_style, bloom_style)
WEED_SPECIES = (
    ("Taraxacum fissura", "Concrete Dandelion", "rosette", "dandelion"),
    ("Parietaria muralis", "Wall Pellitory", "upright", "buds"),
    ("Cymbalaria ruptura", "Crack-Liner Toadflax", "sprawl", "snapdragon"),
    ("Erigeron pavimentum", "Sidewalk Fleabane", "forked", "daisy"),
    ("Buddleja cementi", "Masonry Rebel-Bush", "arching", "plume"),
)


def _seed_rng(oai_id: str) -> random.Random:
    digest = hashlib.sha256(f"weed::{oai_id}".encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _pick_weed_species(oai_id: str, species_idx: int | None = None) -> tuple[str, str, str, str]:
    if species_idx is not None:
        return WEED_SPECIES[species_idx % len(WEED_SPECIES)]
    rng = _seed_rng(oai_id)
    return rng.choice(WEED_SPECIES)


def _jagged_leaf(x: float, y: float, angle_deg: float, length: float, fill: str) -> str:
    """Bold, clean botanical dandelion/ruderal leaf anchored at (x, y)."""
    w = length * 0.34
    d = (
        f"M 0,0 "
        f"L {length * 0.28:.1f},{-w * 0.8:.1f} L {length * 0.38:.1f},{-w * 0.45:.1f} "
        f"L {length * 0.65:.1f},{-w:.1f} L {length * 0.72:.1f},{-w * 0.55:.1f} "
        f"L {length:.1f},0 "
        f"L {length * 0.72:.1f},{w * 0.55:.1f} L {length * 0.65:.1f},{w:.1f} "
        f"L {length * 0.38:.1f},{w * 0.45:.1f} L {length * 0.28:.1f},{w * 0.8:.1f} Z"
    )
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
        f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="7.5" stroke-linejoin="round"/>'
        f'<line x1="4" y1="0" x2="{length * 0.78:.1f}" y2="0" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
        f"</g>"
    )


def _weed_bloom(x: float, y: float, bloom_style: str, hue: str, rng: random.Random) -> str:
    """Simple flat-fill wildflower anchored directly to a stem tip."""
    if bloom_style == "dandelion":
        # Bright sunburst puffball / dandelion head
        petals = []
        for i in range(8):
            ang = math.radians(i * 45)
            px = x + math.cos(ang) * 14
            py = y + math.sin(ang) * 14
            petals.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="9.5" fill="{hue}" stroke="{INK}" stroke-width="6.5"/>')
        return "".join(petals) + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="11" fill="#FFD23F" stroke="{INK}" stroke-width="6.5"/>'

    if bloom_style == "daisy":
        petals = []
        for i in range(6):
            ang = math.radians(i * 60 + rng.uniform(-8, 8))
            px = x + math.cos(ang) * 14
            py = y + math.sin(ang) * 14
            petals.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="8.5" fill="#FFFDF7" stroke="{INK}" stroke-width="6"/>')
        return "".join(petals) + f'<circle cx="{x:.1f}" cy="{y:.1f}" r="9.5" fill="#FFD23F" stroke="{INK}" stroke-width="6"/>'

    if bloom_style == "plume":
        return (
            f'<ellipse cx="{x:.1f}" cy="{y - 10:.1f}" rx="14" ry="22" fill="{hue}" stroke="{INK}" stroke-width="7"/>'
            f'<circle cx="{x:.1f}" cy="{y - 24:.1f}" r="9" fill="#FFD23F" stroke="{INK}" stroke-width="6"/>'
        )

    # buds / snapdragon
    return (
        f'<circle cx="{x - 9:.1f}" cy="{y:.1f}" r="10" fill="{hue}" stroke="{INK}" stroke-width="6.5"/>'
        f'<circle cx="{x + 9:.1f}" cy="{y:.1f}" r="10" fill="{hue}" stroke="{INK}" stroke-width="6.5"/>'
        f'<circle cx="{x:.1f}" cy="{y - 10:.1f}" r="10" fill="{hue}" stroke="{INK}" stroke-width="6.5"/>'
        f'<circle cx="{x:.1f}" cy="{y - 1:.1f}" r="6.5" fill="#FFD23F" stroke="{INK}" stroke-width="5"/>'
    )


def _concrete_slab_with_crack(level: int) -> str:
    """Broken grey concrete slab wedged into the top of the pot, cracked open by roots."""
    crack_w = 5 + level * 2.5
    return f"""
    <g id="weed-concrete-slab">
      <!-- Left slab half (tilted slightly outward by roots) -->
      <polygon points="-112,56 -6,52 -16,96 -104,96" fill="#B8B6AE" stroke="{INK}" stroke-width="8.5" stroke-linejoin="round"/>
      <!-- Right slab half (lifted higher on higher crack levels) -->
      <polygon points="{4 + crack_w * 0.4:.1f},{50 - level * 2.5:.1f} 112,{54 - level * 1.5:.1f} 104,96 {12 + crack_w * 0.3:.1f},96"
               fill="#C9C7BF" stroke="{INK}" stroke-width="8.5" stroke-linejoin="round"/>
      <!-- Dark concrete fissure zigzag -->
      <polyline points="{-2:.1f},52 {-8:.1f},72 {4:.1f},82 {-2:.1f},98"
                fill="none" stroke="{INK}" stroke-width="{6 + level:.1f}" stroke-linecap="round" stroke-linejoin="round"/>
      <!-- Small concrete rubble crumbs -->
      <polygon points="-64,46 -46,42 -42,54 -62,56" fill="#9E9C94" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
      <polygon points="48,44 68,48 64,58 46,54" fill="#9E9C94" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>
    </g>"""


def generate_crack_weed_group(
    oai_id: str,
    *,
    crack_level: int = 2,
    cx: float = 250.0,
    cy: float = 225.0,
    scale: float = 0.82,
    pot_shape: str | None = None,
    species_idx: int | None = None,
) -> tuple[str, str]:
    """Generate a Wild Weed (Ruderal Chasmophyte) breaking out of a concrete slab in a pot."""
    rng = _seed_rng(oai_id)
    binomial, _common, stem_style, bloom_style = _pick_weed_species(oai_id, species_idx)
    lvl = max(1, min(4, int(crack_level)))

    base_fill, hi_fill = rng.choice(CACTUS_PALETTES)
    flower_hue = rng.choice(FLOWER_HUES)
    pot_fill, pot_rim = rng.choice(POT_PALETTES)

    # Pot resting at the uniform table baseline
    chosen_pot = pot_shape if pot_shape in POT_SHAPES else rng.choice(POT_SHAPES)
    pot_svg = _random_pot_base(chosen_pot, pot_fill, pot_rim, INK)

    # Scale height and stem count with crack_level (1..4)
    height_scale = 0.72 + lvl * 0.14
    stems_svg: list[str] = []
    leaves_svg: list[str] = []
    blooms_svg: list[str] = []

    # Basal rosette leaves bursting directly from the concrete crack at (0, 56)
    base_angles = (-158, -128, -52, -22) if lvl >= 2 else (-148, -32)
    for idx, ang in enumerate(base_angles):
        llen = (72 + (idx % 2) * 18) * (0.85 + lvl * 0.08)
        lfill = base_fill if idx % 2 == 0 else hi_fill
        leaves_svg.append(_jagged_leaf(rng.uniform(-6, 6), 54.0, ang + rng.uniform(-7, 7), llen, lfill))

    # Main rebel stems shooting upward from the fissure
    stem_specs = [
        (0.0, -148.0 * height_scale, rng.uniform(-22, 22)),
    ]
    if lvl >= 2:
        stem_specs.append((-56.0, -108.0 * height_scale, -38.0))
        stem_specs.append((58.0, -114.0 * height_scale, 36.0))
    if lvl >= 3:
        stem_specs.append((-94.0, -68.0 * height_scale, -62.0))
    if lvl >= 4:
        stem_specs.append((96.0, -76.0 * height_scale, 64.0))

    for sx, sy, bend in stem_specs:
        ctrl_x = sx * 0.45 + bend * 0.55
        ctrl_y = 54.0 + (sy - 54.0) * 0.52
        stems_svg.append(
            f'<path d="M 0,56 Q {ctrl_x:.1f},{ctrl_y:.1f} {sx:.1f},{sy:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="19" stroke-linecap="round"/>'
            f'<path d="M 0,56 Q {ctrl_x:.1f},{ctrl_y:.1f} {sx:.1f},{sy:.1f}" '
            f'fill="none" stroke="{base_fill}" stroke-width="8.5" stroke-linecap="round"/>'
        )
        # Mid-stem leaf anchored on curve midpoint
        mx = 0.25 * 0.0 + 0.5 * ctrl_x + 0.25 * sx
        my = 0.25 * 56.0 + 0.5 * ctrl_y + 0.25 * sy
        leaf_dir = -145 if sx <= 0 else -35
        leaves_svg.append(_jagged_leaf(mx, my, leaf_dir + rng.uniform(-12, 12), 46.0, hi_fill))
        blooms_svg.append(_weed_bloom(sx, sy, bloom_style, flower_hue, rng))

    # Optional tiny floating dandelion seed-tuft on level 3+
    seed_svg = ""
    if lvl >= 3 and bloom_style == "dandelion":
        seed_svg = (
            f'<g transform="translate(86, {-142 * height_scale:.1f}) rotate(18)">'
            f'<line x1="0" y1="0" x2="0" y2="20" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
            f'<path d="M -12,-8 L 0,0 L 12,-8 M -6,-12 L 0,0 L 6,-12" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
            f'<circle cx="0" cy="22" r="4" fill="{INK}"/>'
            f"</g>"
        )

    inner = (
        f'<g class="wild-weed-specimen" transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})">'
        + pot_svg
        + _concrete_slab_with_crack(lvl)
        + "".join(stems_svg)
        + "".join(leaves_svg)
        + "".join(blooms_svg)
        + seed_svg
        + "</g>"
    )
    return inner, binomial


def generate_weed_cultivar_group(
    oai_id: str,
    *,
    cx: float = 250.0,
    cy: float = 225.0,
    scale: float = 0.84,
) -> tuple[str, str]:
    """Domesticated Weed Cultivar: dried & bagged as polite artisanal herbal tea in a porcelain teacup."""
    binomial, _common, _st, _bl = _pick_weed_species(oai_id)
    inner = f"""
    <g class="weed-cultivar-specimen" transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})">
      <!-- Gentle Tea Steam Curls -->
      <path d="M -34,-28 Q -46,-62 -28,-92 M 0,-36 Q -12,-72 6,-104 M 34,-28 Q 22,-62 40,-92"
            fill="none" stroke="{INK}" stroke-width="6.5" stroke-linecap="round" opacity="0.55"/>
      <!-- Porcelain Saucer -->
      <ellipse cx="0" cy="142" rx="146" ry="26" fill="#FAF9F5" stroke="{INK}" stroke-width="8.5"/>
      <!-- Cup Handle (Right) -->
      <path d="M 96,26 C 148,26 148,108 88,108" fill="none" stroke="{INK}" stroke-width="24" stroke-linecap="round"/>
      <path d="M 96,26 C 148,26 148,108 88,108" fill="none" stroke="#FAF9F5" stroke-width="10" stroke-linecap="round"/>
      <!-- Porcelain Teacup Body -->
      <path d="M -104,6 L 104,6 C 100,118 68,142 0,142 C -68,142 -100,118 -104,6 Z"
            fill="#FFFFFF" stroke="{INK}" stroke-width="8.5" stroke-linejoin="round"/>
      <!-- Warm Steeped Herbal Tea Surface -->
      <ellipse cx="0" cy="6" rx="104" ry="22" fill="#E9C46A" stroke="{INK}" stroke-width="8"/>
      <!-- Dried Weed Leaf Floating Politely in Tea -->
      <ellipse cx="-24" cy="4" rx="22" ry="8" transform="rotate(-10 -24 4)" fill="#8FA876" stroke="{INK}" stroke-width="5"/>
      <!-- Dangling Tea-Bag String & Tag -->
      <path d="M 24,8 Q 52,-18 64,22 L 64,76" fill="none" stroke="{INK}" stroke-width="5.5" stroke-linecap="round"/>
      <g transform="translate(64, 96)">
        <rect x="-34" y="-22" width="68" height="44" rx="5" fill="#FFF3B0" stroke="{INK}" stroke-width="6.5"/>
        <text x="0" y="7" text-anchor="middle" font-family="monospace" font-size="20" font-weight="800" fill="#C81D25">TEA</text>
      </g>
    </g>"""
    return inner, binomial


def render_crack_provenance_svg(provenance: dict, *, width: int = 106, height: int = 106) -> str:
    """Crisp woodcut showing a stubborn wildflower cracking through a grey concrete slab."""
    stamp = html.escape(str(provenance.get("stamp") or "CRACK SPROUT").strip()[:16].upper())
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="{width}" height="{height}" '
        f'style="border:2.5px solid {INK};background:#FAF6EC;flex:0 0 auto;" role="img" aria-label="Concrete crack sprout woodcut">'
        f'<rect x="0" y="68" width="56" height="52" fill="#B8B6AE" stroke="{INK}" stroke-width="3.5"/>'
        f'<rect x="64" y="64" width="56" height="56" fill="#C9C7BF" stroke="{INK}" stroke-width="3.5"/>'
        f'<polyline points="56,68 58,86 63,98 59,120" fill="none" stroke="{INK}" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M 60,72 Q 58,44 60,26" fill="none" stroke="{INK}" stroke-width="6.5" stroke-linecap="round"/>'
        f'<path d="M 60,72 Q 58,44 60,26" fill="none" stroke="#2D6A4F" stroke-width="3" stroke-linecap="round"/>'
        f'<path d="M 60,64 L 36,52 L 46,66 Z" fill="#52B788" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
        f'<path d="M 60,62 L 84,48 L 74,64 Z" fill="#2D6A4F" stroke="{INK}" stroke-width="3" stroke-linejoin="round"/>'
        f'<circle cx="60" cy="24" r="10" fill="#FFD23F" stroke="{INK}" stroke-width="3"/>'
        f'<circle cx="60" cy="24" r="4" fill="#C81D25"/>'
        f'<g transform="translate(60, 102) rotate(-4)">'
        f'<rect x="-46" y="-11" width="92" height="20" rx="3" fill="#FFFDF7" stroke="#C81D25" stroke-width="2" stroke-dasharray="4 2"/>'
        f'<text x="0" y="3" text-anchor="middle" font-family="monospace" font-size="8.5" font-weight="700" fill="#C81D25">{stamp}</text>'
        f"</g></svg>"
    )


def render_weed_mechanism_svg(width: int = 232, height: int = 104) -> str:
    """Gazette Page 2 explainer diagram: lifeless concrete slab cracked by a stubborn wild weed."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 108" width="{width}" height="{height}" '
        f'style="border:2px solid {INK};background:#FAF6EC;">'
        # Left: Stale concrete wall with tiny crack
        f'<rect x="14" y="48" width="76" height="44" fill="#B8B6AE" stroke="{INK}" stroke-width="3"/>'
        f'<polyline points="52,48 48,66 54,78 50,92" fill="none" stroke="{INK}" stroke-width="3"/>'
        f'<path d="M 52,50 Q 52,32 52,22" fill="none" stroke="#2D6A4F" stroke-width="4" stroke-linecap="round"/>'
        f'<circle cx="52" cy="20" r="6" fill="#FFD23F" stroke="{INK}" stroke-width="2.2"/>'
        f'<text x="52" y="102" text-anchor="middle" font-family="monospace" font-size="8" font-weight="700" fill="{INK}">2-PAGE CRACK</text>'
        # Arrow
        f'<line x1="100" y1="54" x2="134" y2="54" stroke="{INK}" stroke-width="3" stroke-dasharray="5 3"/>'
        f'<polygon points="134,48 146,54 134,60" fill="{INK}"/>'
        f'<text x="122" y="44" text-anchor="middle" font-family="monospace" font-size="7.5" font-weight="700" fill="#2D6A4F">RESCUED</text>'
        # Right: Thriving chasmophyte splitting the concrete
        f'<rect x="158" y="66" width="28" height="26" fill="#B8B6AE" stroke="{INK}" stroke-width="2.5" transform="rotate(-8 172 79)"/>'
        f'<rect x="196" y="64" width="28" height="28" fill="#C9C7BF" stroke="{INK}" stroke-width="2.5" transform="rotate(9 210 78)"/>'
        f'<path d="M 190,82 Q 186,44 190,22 M 190,74 Q 168,54 164,38 M 190,74 Q 212,54 216,36" fill="none" stroke="#2D6A4F" stroke-width="4.5" stroke-linecap="round"/>'
        f'<circle cx="190" cy="20" r="8" fill="#FFD23F" stroke="{INK}" stroke-width="2.4"/>'
        f'<circle cx="164" cy="36" r="6.5" fill="#FF6B9D" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="216" cy="34" r="6.5" fill="#FFD23F" stroke="{INK}" stroke-width="2.2"/>'
        f'<text x="190" y="102" text-anchor="middle" font-family="monospace" font-size="8" font-weight="700" fill="#2D6A4F">OPEN SOIL</text>'
        f"</svg>"
    )


def render_weed_cultivar_svg(width: int = 210, height: int = 80) -> str:
    """Gazette Page 3 Cultivar explainer: Wild Weed -> dried & steeped as polite herbal tea."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 84" width="{width}" height="{height}" '
        f'style="border:2px solid {INK};background:#FAF6EC;">'
        # Left: wild crack weed
        f'<rect x="14" y="48" width="46" height="24" fill="#B8B6AE" stroke="{INK}" stroke-width="2.5"/>'
        f'<polyline points="37,48 34,59 39,65 36,72" fill="none" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M 37,50 L 37,20 M 37,44 L 20,30 M 37,44 L 54,28" stroke="#2D6A4F" stroke-width="4" stroke-linecap="round"/>'
        f'<circle cx="37" cy="18" r="6" fill="#FFD23F" stroke="{INK}" stroke-width="2"/>'
        # Arrow
        f'<line x1="72" y1="44" x2="108" y2="44" stroke="{INK}" stroke-width="2.5" stroke-dasharray="4 3"/>'
        f'<polygon points="108,39 118,44 108,49" fill="{INK}"/>'
        f'<text x="94" y="35" text-anchor="middle" font-family="monospace" font-size="7.5" font-weight="700" fill="#C81D25">DRIED</text>'
        # Right: posh porcelain teacup + saucer + steam + dangling tea-bag tag + $$$
        f'<path d="M 145,28 Q 141,20 146,13 M 156,26 Q 152,18 157,11" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round" opacity="0.6"/>'
        f'<ellipse cx="152" cy="70" rx="28" ry="5" fill="#FAF9F5" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M 172,42 C 184,42 184,60 170,60" fill="none" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M 132,36 L 172,36 C 171,62 164,68 152,68 C 140,68 133,62 132,36 Z" fill="#FFFFFF" stroke="{INK}" stroke-width="2.4"/>'
        f'<ellipse cx="152" cy="36" rx="20" ry="4.5" fill="#E9C46A" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M 157,37 Q 163,31 164,44 L 164,54" fill="none" stroke="{INK}" stroke-width="1.6"/>'
        f'<rect x="157" y="53" width="14" height="10" rx="1.5" fill="#FFF3B0" stroke="{INK}" stroke-width="1.6"/>'
        f'<rect x="184" y="14" width="28" height="17" rx="3" fill="#FFF3B0" stroke="{INK}" stroke-width="2"/>'
        f'<text x="198" y="26" text-anchor="middle" font-family="monospace" font-size="9" font-weight="800" fill="{INK}">$$$</text>'
        f"</svg>"
    )
