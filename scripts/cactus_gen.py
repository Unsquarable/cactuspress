#!/usr/bin/env python3
"""Procedural Multi-Species Botanical Cactus SVG Generator.

Generates deterministic, bold woodcut/risograph-styled SVG cacti across 4 species:
  - barrel             (round ribbed globe cactus)
  - prickly_pear       (stacked organic opuntia paddles)
  - pincushion_cluster (cluster of 5 round baby globes)
  - saguaro            (ribbed column with asymmetric arms)

Each cactus is deterministically seeded by its canonical OAI ID (via SHA-256),
selecting its species, vibrant non-realistic color + shade pair, flower hue,
and randomized pot shape & color—while scaling thorn density & length by `thorn_level` (1..4).
"""

from __future__ import annotations

import argparse
import hashlib
import math
import random
from pathlib import Path

SPECIES = ("barrel", "prickly_pear", "pincushion_cluster", "saguaro")

EDGINESS_TO_THORN_LEVEL = {
    "tickled": 1,
    "scratched": 2,
    "bled": 3,
    "impaled": 4,
}

# Playful, vibrant non-realistic cactus color pairs: (base_fill, highlight_shade)
CACTUS_PALETTES = (
    ("#2D6A4F", "#52B788"),  # Deep Sage + Mint
    ("#1B9AAA", "#6ED3CF"),  # Desert Turquoise + Seafoam
    ("#70A9A1", "#9EC1A3"),  # Dusty Agave + Pale Jade
    ("#6A994E", "#A7C957"),  # Sunlit Lime + Chartreuse
    ("#5A4E8C", "#9B89D9"),  # Twilight Lavender Cactus
    ("#2A6F97", "#61A5C2"),  # Cobalt Blue Agave
    ("#C85A7C", "#F08CAE"),  # Prickly Rose + Flamingo
    ("#3D7A5A", "#76C893"),  # Emerald + Spring Leaf
    ("#D97736", "#F4A261"),  # Sunset Terracotta Cactus
    ("#3A5A40", "#A3B18A"),  # Forest Olive + Lichen
)

FLOWER_HUES = (
    ("#FFCA3A", "#C81D25"),  # Sunny Marigold + Crimson
    ("#FF595E", "#FFCA3A"),  # Bright Coral + Pollen Gold
    ("#FF70A6", "#FFFFFF"),  # Hot Pink + Cream
    ("#FF9F1C", "#7209B7"),  # Tangerine + Violet
    ("#F72585", "#4CC9F0"),  # Electric Magenta + Sky
)

# Varied ceramic & painted pot colors + accent stripe
POT_PALETTES = (
    ("#FFFFFF", "#1F6F8B"),  # Crisp White + Blue Stripe
    ("#E07A5F", "#F2CC8F"),  # Terracotta + Gold Band
    ("#F4D35E", "#161614"),  # Mustard Yellow + Ink
    ("#EE6C4D", "#FFFFFF"),  # Coral Clay + White Rim
    ("#9B5DE5", "#FDE4CF"),  # Lilac Glaze + Cream
    ("#4EA8DE", "#FFFFFF"),  # Sky Ceramic + White
    ("#F7B267", "#C81D25"),  # Apricot + Crimson Stripe
    ("#80ED99", "#22577A"),  # Mint Pot + Navy Band
)

POT_SHAPES = ("tapered", "bowl", "cylinder", "scalloped")

DEFAULT_COLORS = {
    "newsprintCream": "#F5F0E1",
    "inkBlack": "#161614",
    "pricklySage": "#2D5A3D",
    "bloodCrimson": "#C81D25",
    "bandAidTan": "#E0B589",
    "desertOchre": "#D9822B",
}


def thorn_level_from_work(work: dict) -> int:
    edg = work.get("cactus:edginess", {})
    dom = edg.get("dominantLevel")
    if dom in EDGINESS_TO_THORN_LEVEL:
        return EDGINESS_TO_THORN_LEVEL[dom]
    score = edg.get("score")
    if isinstance(score, (int, float)):
        return max(1, min(4, round(score)))
    return 2


def _rng_from_seed(seed: str | int | None) -> random.Random:
    if seed is None:
        return random.Random()
    if isinstance(seed, int):
        return random.Random(seed)
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _spine_star(x: float, y: float, size: float, ink: str, rng: random.Random, level: int) -> str:
    rays = 2 if level == 1 else (3 if level <= 3 else 4)
    stroke_w = 2.4 if level == 1 else (3.2 if level <= 3 else 4.2)
    base_angle = rng.uniform(0, math.pi * 2)
    lines = []
    for k in range(rays):
        ang = base_angle + k * (2 * math.pi / rays) + rng.uniform(-0.22, 0.22)
        x2 = x + math.cos(ang) * size
        y2 = y + math.sin(ang) * size
        lines.append(
            f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{ink}" stroke-width="{stroke_w:.1f}" stroke-linecap="round"/>'
        )
    return "".join(lines)


def _thorn_spike(x1: float, y1: float, x2: float, y2: float, ink: str, level: int) -> str:
    if level <= 2:
        w = 3.0 if level == 1 else 4.4
        return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{ink}" stroke-width="{w}" stroke-linecap="round"/>'
    dx, dy = x2 - x1, y2 - y1
    length = max(1.0, math.hypot(dx, dy))
    nx, ny = -dy / length, dx / length
    half_base = 5.5 if level == 3 else 7.5
    return (
        f'<polygon points="{x1 + nx*half_base:.1f},{y1 + ny*half_base:.1f} '
        f'{x2:.1f},{y2:.1f} '
        f'{x1 - nx*half_base:.1f},{y1 - ny*half_base:.1f}" fill="{ink}"/>'
    )


def _flower(x: float, y: float, r: float, petal_color: str, center_color: str, ink: str) -> str:
    petals = []
    for i in range(5):
        ang = i * (2 * math.pi / 5) - math.pi / 2
        px = x + math.cos(ang) * (r * 0.72)
        py = y + math.sin(ang) * (r * 0.72)
        petals.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r*0.52:.1f}" '
            f'fill="{petal_color}" stroke="{ink}" stroke-width="3.5"/>'
        )
    petals.append(
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*0.42:.1f}" fill="{center_color}" stroke="{ink}" stroke-width="3"/>'
    )
    return "".join(petals)


def _open_book_base(cream: str, ink: str) -> str:
    return f"""
      <path d="M -210,145 L 0,180 L 210,145 L 180,245 L 0,275 L -180,245 Z"
            fill="{cream}" stroke="{ink}" stroke-width="9" stroke-linejoin="round"/>
      <line x1="0" y1="180" x2="0" y2="275" stroke="{ink}" stroke-width="7"/>
      <line x1="-170" y1="180" x2="-22" y2="202" stroke="{ink}" stroke-width="3.5" stroke-dasharray="10 8"/>
      <line x1="170" y1="180" x2="22" y2="202" stroke="{ink}" stroke-width="3.5" stroke-dasharray="10 8"/>"""


def _random_pot_base(pot_shape: str, pot_fill: str, pot_accent: str, ink: str) -> str:
    """Renders 1 of 4 pot shapes, all sitting flush on y=282 so every pot aligns on the table."""
    if pot_shape == "bowl":
        return f"""
      <ellipse cx="0" cy="156" rx="164" ry="20" fill="{ink}"/>
      <path d="M -160,156 Q -162,272 -88,282 L 88,282 Q 162,272 160,156 Z"
            fill="{pot_fill}" stroke="{ink}" stroke-width="8.5" stroke-linejoin="round"/>
      <path d="M -146,204 Q 0,224 146,204" fill="none" stroke="{pot_accent}" stroke-width="14" stroke-linecap="round"/>
      <rect x="-172" y="142" width="344" height="28" rx="12" fill="{pot_fill}" stroke="{ink}" stroke-width="8"/>"""

    if pot_shape == "cylinder":
        return f"""
      <ellipse cx="0" cy="148" rx="146" ry="18" fill="{ink}"/>
      <rect x="-142" y="148" width="284" height="134" rx="10" fill="{pot_fill}" stroke="{ink}" stroke-width="8.5"/>
      <rect x="-138" y="196" width="276" height="24" fill="{pot_accent}"/>
      <line x1="-142" y1="196" x2="142" y2="196" stroke="{ink}" stroke-width="4"/>
      <line x1="-142" y1="220" x2="142" y2="220" stroke="{ink}" stroke-width="4"/>"""

    if pot_shape == "scalloped":
        return f"""
      <ellipse cx="0" cy="152" rx="156" ry="20" fill="{ink}"/>
      <path d="M -148,156 L 148,156 L 122,282 L -122,282 Z"
            fill="{pot_fill}" stroke="{ink}" stroke-width="8.5" stroke-linejoin="round"/>
      <circle cx="-86" cy="218" r="14" fill="{pot_accent}" stroke="{ink}" stroke-width="4"/>
      <circle cx="0" cy="218" r="14" fill="{pot_accent}" stroke="{ink}" stroke-width="4"/>
      <circle cx="86" cy="218" r="14" fill="{pot_accent}" stroke="{ink}" stroke-width="4"/>
      <path d="M -166,140 Q -124,162 -82,140 Q -41,162 0,140 Q 41,162 82,140 Q 124,162 166,140 L 166,166 L -166,166 Z"
            fill="{pot_fill}" stroke="{ink}" stroke-width="7.5" stroke-linejoin="round"/>"""

    # Default: classic tapered nursery pot with painted rim accent
    return f"""
      <ellipse cx="0" cy="148" rx="158" ry="22" fill="{ink}"/>
      <path d="M -144,158 L 144,158 L 112,282 L -112,282 Z"
            fill="{pot_fill}" stroke="{ink}" stroke-width="8.5" stroke-linejoin="round"/>
      <path d="M -129,214 L 129,214 L 124,234 L -124,234 Z" fill="{pot_accent}"/>
      <rect x="-166" y="132" width="332" height="36" rx="8"
            fill="{pot_fill}" stroke="{ink}" stroke-width="8.5"/>"""


def _draw_barrel(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    rx = rng.uniform(140, 168)
    ry = rng.uniform(130, 158)
    cy = 18.0
    parts: list[str] = [
        f'<ellipse cx="0" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{body}" stroke="{ink}" stroke-width="9"/>',
        f'<ellipse cx="{-rx*0.24:.1f}" cy="{cy-ry*0.1:.1f}" rx="{rx*0.42:.1f}" ry="{ry*0.72:.1f}" fill="{shade}" opacity="0.45"/>',
    ]
    for frac in (-0.65, -0.35, 0.0, 0.35, 0.65):
        ctrl_x = rx * frac * 1.15
        parts.append(
            f'<path d="M 0,{cy-ry+6:.1f} Q {ctrl_x:.1f},{cy:.1f} 0,{cy+ry-6:.1f}" '
            f'fill="none" stroke="{ink}" stroke-width="4" stroke-dasharray="12 10"/>'
        )
    spine_count = {1: 8, 2: 14, 3: 20, 4: 28}[level]
    spine_len = {1: (10, 15), 2: (20, 30), 3: (30, 44), 4: (42, 62)}[level]
    for i in range(spine_count):
        ang = -math.pi * 0.94 + i * (math.pi * 0.88 / max(1, spine_count - 1))
        sx, sy = math.cos(ang) * rx, cy + math.sin(ang) * ry
        ext = rng.uniform(*spine_len)
        ex, ey = math.cos(ang) * (rx + ext), cy + math.sin(ang) * (ry + ext)
        parts.append(_thorn_spike(sx, sy, ex, ey, ink, level))

    areole_count = {1: 4, 2: 8, 3: 13, 4: 18}[level]
    areole_size = {1: 7, 2: 12, 3: 16, 4: 21}[level]
    for _ in range(areole_count):
        a = rng.uniform(-math.pi * 0.85, math.pi * 0.85)
        rad = rng.uniform(0.18, 0.72)
        parts.append(_spine_star(math.cos(a) * rx * rad, cy + math.sin(a) * ry * rad, areole_size, ink, rng, level))

    if show_flower:
        count = rng.choice([2, 3])
        for i in range(count):
            fx = (i - (count - 1) / 2) * 52
            parts.append(_flower(fx, cy - ry - 6, rng.uniform(20, 26), flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def _draw_prickly_pear(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    parts: list[str] = []
    pads = [
        (0.0, 72.0, rng.uniform(74, 88), rng.uniform(92, 108), rng.uniform(-8, 8)),
        (rng.uniform(-112, -88), rng.uniform(-45, -20), rng.uniform(60, 74), rng.uniform(80, 94), rng.uniform(-32, -18)),
        (rng.uniform(82, 110), rng.uniform(-58, -28), rng.uniform(58, 72), rng.uniform(78, 92), rng.uniform(16, 30)),
        (rng.uniform(-22, 22), rng.uniform(-122, -98), rng.uniform(54, 68), rng.uniform(72, 86), rng.uniform(-12, 12)),
    ]
    perim_spines = {1: 3, 2: 6, 3: 10, 4: 14}[level]
    spine_len = {1: 10, 2: 20, 3: 32, 4: 44}[level]
    stars_per_pad = {1: 2, 2: 4, 3: 6, 4: 8}[level]

    for idx, (px, py, rx, ry, rot) in enumerate(pads):
        fill = body if idx % 2 == 0 else shade
        pad_bits = [f'<ellipse cx="0" cy="0" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill}" stroke="{ink}" stroke-width="8.5"/>']
        for k in range(perim_spines):
            ang = -math.pi * 0.9 + k * (math.pi * 1.8 / max(1, perim_spines))
            sx, sy = math.cos(ang) * rx, math.sin(ang) * ry
            ex, ey = math.cos(ang) * (rx + spine_len), math.sin(ang) * (ry + spine_len)
            pad_bits.append(_thorn_spike(sx, sy, ex, ey, ink, level))
        for _ in range(stars_per_pad):
            pad_bits.append(
                _spine_star(rng.uniform(-rx * 0.55, rx * 0.55), rng.uniform(-ry * 0.55, ry * 0.55), 8 + level * 3, ink, rng, level)
            )
        parts.append(f'<g transform="translate({px:.1f},{py:.1f}) rotate({rot:.1f})">{"".join(pad_bits)}</g>')

    top_x, top_y, _, top_ry, _ = pads[3]
    if show_flower:
        parts.append(_flower(top_x, top_y - top_ry - 4, 24, flower_pair[0], flower_pair[1], ink))
        parts.append(
            f'<ellipse cx="{pads[1][0]-26:.1f}" cy="{pads[1][1]-pads[1][3]+4:.1f}" '
            f'rx="17" ry="22" fill="{flower_pair[0]}" stroke="{ink}" stroke-width="5"/>'
        )
    return "\n      ".join(parts)


def _draw_pincushion_cluster(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    parts: list[str] = []
    globes = [
        (-105.0, 94.0, rng.uniform(60, 72)),
        (104.0, 90.0, rng.uniform(62, 74)),
        (-50.0, -8.0, rng.uniform(74, 86)),
        (66.0, -16.0, rng.uniform(68, 82)),
        (6.0, 78.0, rng.uniform(84, 96)),
    ]
    spikes_per_globe = {1: 3, 2: 5, 3: 8, 4: 12}[level]
    spike_len = {1: 10, 2: 18, 3: 28, 4: 40}[level]

    for idx, (gx, gy, r) in enumerate(globes):
        fill = body if idx % 2 == 0 else shade
        parts.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{r:.1f}" fill="{fill}" stroke="{ink}" stroke-width="8"/>')
        for k in range(spikes_per_globe):
            ang = -math.pi * 0.9 + k * (math.pi * 0.8 / max(1, spikes_per_globe - 1))
            sx, sy = gx + math.cos(ang) * r, gy + math.sin(ang) * r
            ex, ey = gx + math.cos(ang) * (r + spike_len), gy + math.sin(ang) * (r + spike_len)
            parts.append(_thorn_spike(sx, sy, ex, ey, ink, level))
        for _ in range(level):
            parts.append(_spine_star(gx + rng.uniform(-r * 0.4, r * 0.4), gy + rng.uniform(-r * 0.4, r * 0.4), 7 + level * 3, ink, rng, level))

    if show_flower:
        parts.append(_flower(globes[2][0], globes[2][1] - globes[2][2] - 4, 23, flower_pair[0], flower_pair[1], ink))
        parts.append(_flower(globes[3][0], globes[3][1] - globes[3][2] - 4, 19, flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def _draw_saguaro(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    left_y = rng.uniform(-62, 12)
    right_y = rng.uniform(-86, -12)
    parts: list[str] = [
        f'<rect x="-56" y="-205" width="112" height="380" rx="56" fill="{body}" stroke="{ink}" stroke-width="9"/>',
        f'<rect x="-34" y="-185" width="28" height="340" rx="14" fill="{shade}" opacity="0.5"/>',
        f'<line x1="-20" y1="-180" x2="-20" y2="160" stroke="{ink}" stroke-width="3.5" stroke-dasharray="14 12"/>',
        f'<line x1="20" y1="-180" x2="20" y2="160" stroke="{ink}" stroke-width="3.5" stroke-dasharray="14 12"/>',
        f'<path d="M -56,{left_y+55:.1f} L -132,{left_y+55:.1f} Q -176,{left_y+55:.1f} -176,{left_y+12:.1f} '
        f'L -176,{left_y-92:.1f} Q -176,{left_y-134:.1f} -134,{left_y-134:.1f} Q -92,{left_y-134:.1f} -92,{left_y-92:.1f} '
        f'L -92,{left_y-8:.1f} L -56,{left_y-8:.1f} Z" fill="{body}" stroke="{ink}" stroke-width="9" stroke-linejoin="round"/>',
        f'<path d="M 56,{right_y+55:.1f} L 132,{right_y+55:.1f} Q 176,{right_y+55:.1f} 176,{right_y+12:.1f} '
        f'L 176,{right_y-85:.1f} Q 176,{right_y-127:.1f} 134,{right_y-127:.1f} Q 92,{right_y-127:.1f} 92,{right_y-85:.1f} '
        f'L 92,{right_y-8:.1f} L 56,{right_y-8:.1f} Z" fill="{shade}" stroke="{ink}" stroke-width="9" stroke-linejoin="round"/>',
    ]

    spine_len = {1: 12, 2: 24, 3: 36, 4: 50}[level]
    step_y = {1: 95, 2: 65, 3: 44, 4: 30}[level]
    for ny in range(-165, 130, step_y):
        parts.append(_thorn_spike(-56, ny, -56 - spine_len, ny - 10, ink, level))
        parts.append(_thorn_spike(56, ny + 8, 56 + spine_len, ny - 2, ink, level))
    for ay in range(int(left_y - 95), int(left_y + 20), step_y):
        parts.append(_thorn_spike(-176, ay, -176 - spine_len, ay - 8, ink, level))
    for ay in range(int(right_y - 90), int(right_y + 20), step_y):
        parts.append(_thorn_spike(176, ay, 176 + spine_len, ay - 8, ink, level))

    if show_flower:
        parts.append(_flower(0, -218, 25, flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def generate_cactus_group(
    seed: str | int | None = None,
    *,
    species: str | None = None,
    pot_shape: str | None = None,
    thorn_level: int = 2,
    colors: dict | None = None,
    cx: float = 0.0,
    cy: float = 0.0,
    scale: float = 1.0,
    base: str = "book",
    with_book: bool | None = None,
    show_flower: bool = True,
    show_bleed: bool = False,
    show_bandaid: bool = False,
) -> tuple[str, str]:
    """Returns `(svg_group_markup, chosen_species)` centered at `(cx, cy)`."""
    del show_bleed, show_bandaid
    level = max(1, min(4, int(thorn_level)))
    if with_book is False:
        base = "none"

    rng = _rng_from_seed(seed)
    pal = colors or DEFAULT_COLORS
    ink = pal.get("inkBlack", "#161614")
    cream = pal.get("newsprintCream", "#F5F0E1")

    chosen = species if species in SPECIES else rng.choice(SPECIES)
    body_color, shade_color = rng.choice(CACTUS_PALETTES)
    flower_pair = rng.choice(FLOWER_HUES)
    chosen_pot = pot_shape if pot_shape in POT_SHAPES else rng.choice(POT_SHAPES)
    pot_fill, pot_accent = rng.choice(POT_PALETTES)

    drawers = {
        "barrel": _draw_barrel,
        "prickly_pear": _draw_prickly_pear,
        "pincushion_cluster": _draw_pincushion_cluster,
        "saguaro": _draw_saguaro,
    }
    cactus_body = drawers[chosen](rng, body_color, shade_color, flower_pair, ink, level, show_flower)

    base_layer = ""
    if base == "book":
        base_layer = _open_book_base(cream, ink)
    elif base == "pot":
        base_layer = _random_pot_base(chosen_pot, pot_fill, pot_accent, ink)

    layers = f"{cactus_body}\n      {base_layer}" if base == "pot" else f"{base_layer}\n      {cactus_body}"

    svg = f"""<g class="procedural-cactus" data-species="{chosen}" data-thorns="{level}" data-pot="{chosen_pot}" transform="translate({cx:.1f},{cy:.1f}) scale({scale:.3f})">
      {layers}
    </g>"""
    return svg, chosen


def generate_standalone_svg(
    seed: str | int | None = None,
    *,
    species: str | None = None,
    thorn_level: int = 2,
    base: str = "pot",
    size: int = 600,
) -> tuple[str, str]:
    group, chosen = generate_cactus_group(
        seed,
        species=species,
        thorn_level=thorn_level,
        cx=size / 2,
        cy=size / 2 + 10,
        scale=size / 640.0,
        base=base,
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">
  <rect width="{size}" height="{size}" fill="#FFFFFF"/>
  {group}
</svg>
"""
    return svg, chosen


def main() -> int:
    parser = argparse.ArgumentParser(description="Procedural Multi-Species Cactus SVG Generator")
    parser.add_argument("--count", type=int, default=6, help="Number of cactus SVGs to generate")
    parser.add_argument("--species", choices=SPECIES, default=None, help="Force a specific species")
    parser.add_argument("--thorns", type=int, choices=(1, 2, 3, 4), default=2, help="Thorn edginess level (1-4)")
    parser.add_argument("--base", choices=("book", "pot", "none"), default="pot", help="Base style")
    parser.add_argument("--seed", default=None, help="Optional deterministic seed prefix")
    parser.add_argument("--out", type=Path, default=Path("dist/cacti"), help="Output directory")
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    for i in range(1, args.count + 1):
        item_seed = f"{args.seed}-{i}" if args.seed else None
        svg, chosen = generate_standalone_svg(
            item_seed,
            species=args.species,
            thorn_level=args.thorns,
            base=args.base,
        )
        out_file = args.out / f"cactus-{i:02d}-{chosen}-t{args.thorns}.svg"
        out_file.write_text(svg, encoding="utf-8")
        print(f"Generated {out_file.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
