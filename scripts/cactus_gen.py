#!/usr/bin/env python3
"""Procedural 10-Species Botanical Cactus & Wild-Accident SVG Generator.

Generates deterministic, bold woodcut/risograph-styled SVG cacti across 10 real
Cactaceae morphologies (see docs/CACTUS_MORPHOLOGY_RESEARCH.md):
  1. barrel             (Ferocactus — globose ribbed barrel)
  2. prickly_pear       (Opuntia — branching cladode paddles)
  3. pincushion_cluster (Mammillaria — cespitose cluster of 5 globes)
  4. saguaro            (Carnegiea — columnar trunk with curved arms)
  5. organ_pipe         (Stenocereus — basal multi-stem candelabra)
  6. star_cactus        (Astrophytum — star-ribbed with white trichome flecks)
  7. bunny_ears         (Opuntia microdasys — paired cladode ears with glochids)
  8. spiral_column      (Cereus spiralis — helical twisted ribbed column)
  9. old_man            (Cephalocereus senilis — woolly white-haired column)
 10. crested_brain      (Cristata — fasciated wavy fan/brain ridge)

Also renders woodcut field-sketch illustrations for "Observations in the Wild"
(rejections recorded as badges of honour):
  stepped_on, sat_on, hugged, dropped_in_lap, tripped_into
"""

from __future__ import annotations

import argparse
import hashlib
import math
import random
from pathlib import Path

SPECIES = (
    "barrel",
    "prickly_pear",
    "pincushion_cluster",
    "saguaro",
    "organ_pipe",
    "star_cactus",
    "bunny_ears",
    "spiral_column",
    "old_man",
    "crested_brain",
)

INCIDENT_TYPES = (
    "stepped_on",
    "sat_on",
    "hugged",
    "dropped_in_lap",
    "tripped_into",
)

EDGINESS_TO_THORN_LEVEL = {
    "tickled": 1,
    "scratched": 2,
    "bled": 3,
    "impaled": 4,
    "tendril": 1,
    "entangled": 2,
    "rootbound": 3,
    "canopy": 4,
    "hairline": 1,
    "fissure": 2,
    "uprooter": 3,
    "overgrown": 4,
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

POT_PALETTES = (
    ("#FFFFFF", "#1F6F8B"),
    ("#E07A5F", "#F2CC8F"),
    ("#F4D35E", "#161614"),
    ("#EE6C4D", "#FFFFFF"),
    ("#9B5DE5", "#FDE4CF"),
    ("#4EA8DE", "#FFFFFF"),
    ("#F7B267", "#C81D25"),
    ("#80ED99", "#22577A"),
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
    return f"""
      <ellipse cx="0" cy="148" rx="158" ry="22" fill="{ink}"/>
      <path d="M -144,158 L 144,158 L 112,282 L -112,282 Z"
            fill="{pot_fill}" stroke="{ink}" stroke-width="8.5" stroke-linejoin="round"/>
      <path d="M -129,214 L 129,214 L 124,234 L -124,234 Z" fill="{pot_accent}"/>
      <rect x="-166" y="132" width="332" height="36" rx="8"
            fill="{pot_fill}" stroke="{ink}" stroke-width="8.5"/>"""


# --- 10 Botanical Morphology Drawers ---

def _draw_barrel(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    rx, ry, cy = rng.uniform(140, 168), rng.uniform(130, 158), 18.0
    parts = [
        f'<ellipse cx="0" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{body}" stroke="{ink}" stroke-width="9"/>',
        f'<ellipse cx="{-rx*0.24:.1f}" cy="{cy-ry*0.1:.1f}" rx="{rx*0.42:.1f}" ry="{ry*0.72:.1f}" fill="{shade}" opacity="0.45"/>',
    ]
    for frac in (-0.65, -0.35, 0.0, 0.35, 0.65):
        parts.append(f'<path d="M 0,{cy-ry+6:.1f} Q {rx*frac*1.15:.1f},{cy:.1f} 0,{cy+ry-6:.1f}" fill="none" stroke="{ink}" stroke-width="4" stroke-dasharray="12 10"/>')
    spine_count = {1: 8, 2: 14, 3: 20, 4: 28}[level]
    spine_len = {1: (10, 15), 2: (20, 30), 3: (30, 44), 4: (42, 62)}[level]
    for i in range(spine_count):
        ang = -math.pi * 0.94 + i * (math.pi * 0.88 / max(1, spine_count - 1))
        ext = rng.uniform(*spine_len)
        parts.append(_thorn_spike(math.cos(ang)*rx, cy+math.sin(ang)*ry, math.cos(ang)*(rx+ext), cy+math.sin(ang)*(ry+ext), ink, level))
    for _ in range({1: 4, 2: 8, 3: 13, 4: 18}[level]):
        a, rad = rng.uniform(-math.pi*0.85, math.pi*0.85), rng.uniform(0.18, 0.72)
        parts.append(_spine_star(math.cos(a)*rx*rad, cy+math.sin(a)*ry*rad, 7+level*3.5, ink, rng, level))
    if show_flower:
        for fx in (-32, 32):
            parts.append(_flower(fx, cy-ry-6, 22, flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def _draw_prickly_pear(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    parts = []
    pads = [
        (0.0, 72.0, rng.uniform(74, 88), rng.uniform(92, 108), rng.uniform(-8, 8)),
        (rng.uniform(-112, -88), rng.uniform(-45, -20), rng.uniform(60, 74), rng.uniform(80, 94), rng.uniform(-32, -18)),
        (rng.uniform(82, 110), rng.uniform(-58, -28), rng.uniform(58, 72), rng.uniform(78, 92), rng.uniform(16, 30)),
        (rng.uniform(-22, 22), rng.uniform(-122, -98), rng.uniform(54, 68), rng.uniform(72, 86), rng.uniform(-12, 12)),
    ]
    perim_spines = {1: 3, 2: 6, 3: 10, 4: 14}[level]
    spine_len = {1: 10, 2: 20, 3: 32, 4: 44}[level]
    for idx, (px, py, rx, ry, rot) in enumerate(pads):
        bits = [f'<ellipse cx="0" cy="0" rx="{rx:.1f}" ry="{ry:.1f}" fill="{body if idx % 2 == 0 else shade}" stroke="{ink}" stroke-width="8.5"/>']
        for k in range(perim_spines):
            ang = -math.pi * 0.9 + k * (math.pi * 1.8 / max(1, perim_spines))
            bits.append(_thorn_spike(math.cos(ang)*rx, math.sin(ang)*ry, math.cos(ang)*(rx+spine_len), math.sin(ang)*(ry+spine_len), ink, level))
        for _ in range(level * 2):
            bits.append(_spine_star(rng.uniform(-rx*0.55, rx*0.55), rng.uniform(-ry*0.55, ry*0.55), 8+level*3, ink, rng, level))
        parts.append(f'<g transform="translate({px:.1f},{py:.1f}) rotate({rot:.1f})">{"".join(bits)}</g>')
    if show_flower:
        parts.append(_flower(pads[3][0], pads[3][1]-pads[3][3]-4, 24, flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def _draw_pincushion_cluster(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    parts = []
    globes = [(-105.0, 94.0, 66.0), (104.0, 90.0, 68.0), (-50.0, -8.0, 80.0), (66.0, -16.0, 75.0), (6.0, 78.0, 90.0)]
    spikes = {1: 3, 2: 5, 3: 8, 4: 12}[level]
    slen = {1: 10, 2: 18, 3: 28, 4: 40}[level]
    for idx, (gx, gy, r) in enumerate(globes):
        parts.append(f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="{r:.1f}" fill="{body if idx % 2 == 0 else shade}" stroke="{ink}" stroke-width="8"/>')
        for k in range(spikes):
            ang = -math.pi * 0.9 + k * (math.pi * 0.8 / max(1, spikes - 1))
            parts.append(_thorn_spike(gx+math.cos(ang)*r, gy+math.sin(ang)*r, gx+math.cos(ang)*(r+slen), gy+math.sin(ang)*(r+slen), ink, level))
        for _ in range(level):
            parts.append(_spine_star(gx+rng.uniform(-r*0.35, r*0.35), gy+rng.uniform(-r*0.35, r*0.35), 7+level*3, ink, rng, level))
    if show_flower:
        parts.append(_flower(-50, -92, 22, flower_pair[0], flower_pair[1], ink))
        parts.append(_flower(66, -94, 18, flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def _draw_saguaro(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    left_y, right_y = rng.uniform(-62, 12), rng.uniform(-86, -12)
    parts = [
        f'<rect x="-56" y="-205" width="112" height="380" rx="56" fill="{body}" stroke="{ink}" stroke-width="9"/>',
        f'<rect x="-34" y="-185" width="28" height="340" rx="14" fill="{shade}" opacity="0.5"/>',
        f'<line x1="-20" y1="-180" x2="-20" y2="160" stroke="{ink}" stroke-width="3.5" stroke-dasharray="14 12"/>',
        f'<line x1="20" y1="-180" x2="20" y2="160" stroke="{ink}" stroke-width="3.5" stroke-dasharray="14 12"/>',
        f'<path d="M -56,{left_y+55:.1f} L -132,{left_y+55:.1f} Q -176,{left_y+55:.1f} -176,{left_y+12:.1f} L -176,{left_y-92:.1f} Q -176,{left_y-134:.1f} -134,{left_y-134:.1f} Q -92,{left_y-134:.1f} -92,{left_y-92:.1f} L -92,{left_y-8:.1f} L -56,{left_y-8:.1f} Z" fill="{body}" stroke="{ink}" stroke-width="9" stroke-linejoin="round"/>',
        f'<path d="M 56,{right_y+55:.1f} L 132,{right_y+55:.1f} Q 176,{right_y+55:.1f} 176,{right_y+12:.1f} L 176,{right_y-85:.1f} Q 176,{right_y-127:.1f} 134,{right_y-127:.1f} Q 92,{right_y-127:.1f} 92,{right_y-85:.1f} L 92,{right_y-8:.1f} L 56,{right_y-8:.1f} Z" fill="{shade}" stroke="{ink}" stroke-width="9" stroke-linejoin="round"/>',
    ]
    slen = {1: 12, 2: 24, 3: 36, 4: 50}[level]
    step = {1: 95, 2: 65, 3: 44, 4: 30}[level]
    for ny in range(-165, 130, step):
        parts.append(_thorn_spike(-56, ny, -56-slen, ny-10, ink, level))
        parts.append(_thorn_spike(56, ny+8, 56+slen, ny-2, ink, level))
    if show_flower:
        parts.append(_flower(0, -218, 25, flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def _draw_organ_pipe(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    """Stenocereus thurberi — 5 slender upright columns fanning from the base."""
    stems = [
        (-112, -105, 268, -14),
        (-56, -172, 336, -6),
        (0, -206, 370, 0),
        (56, -162, 326, 6),
        (112, -96, 260, 14),
    ]
    parts = []
    slen = {1: 10, 2: 20, 3: 30, 4: 42}[level]
    step = {1: 95, 2: 65, 3: 46, 4: 32}[level]
    for idx, (x, top_y, h, rot) in enumerate(stems):
        fill = body if idx % 2 == 0 else shade
        bits = [
            f'<rect x="-26" y="{top_y}" width="52" height="{h}" rx="26" fill="{fill}" stroke="{ink}" stroke-width="7.5"/>',
            f'<line x1="0" y1="{top_y+22}" x2="0" y2="{top_y+h-14}" stroke="{ink}" stroke-width="3" stroke-dasharray="10 10"/>',
        ]
        for sy in range(top_y + 28, top_y + h - 30, step):
            bits.append(_thorn_spike(-26, sy, -26-slen, sy-6, ink, level))
            bits.append(_thorn_spike(26, sy+8, 26+slen, sy+2, ink, level))
        if show_flower and idx in (1, 2, 3):
            bits.append(_flower(0, top_y - 10, 17, flower_pair[0], flower_pair[1], ink))
        parts.append(f'<g transform="translate({x},0) rotate({rot} 0 155)">{"".join(bits)}</g>')
    return "\n      ".join(parts)


def _draw_star_cactus(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    """Astrophytum myriostigma — geometric fluted star-globose with white trichome flecks."""
    cy = 18.0
    pts_outer, pts_inner = 7, 7
    r_out, r_in = 162.0, 118.0
    coords = []
    for i in range(pts_outer * 2):
        ang = -math.pi / 2 + i * (math.pi / pts_outer)
        r = r_out if i % 2 == 0 else r_in
        coords.append(f"{math.cos(ang)*r:.1f},{cy + math.sin(ang)*r:.1f}")
    parts = [
        f'<polygon points="{" ".join(coords)}" fill="{body}" stroke="{ink}" stroke-width="9" stroke-linejoin="round"/>',
        f'<circle cx="0" cy="{cy:.1f}" r="96" fill="{shade}" opacity="0.45"/>',
    ]
    # Star rib lines + flocculose white trichome flecks
    for i in range(pts_outer):
        ang = -math.pi / 2 + i * (2 * math.pi / pts_outer)
        px, py = math.cos(ang) * r_out, cy + math.sin(ang) * r_out
        parts.append(f'<line x1="0" y1="{cy:.1f}" x2="{px:.1f}" y2="{py:.1f}" stroke="{ink}" stroke-width="4.5"/>')
        if level >= 2:
            ext = {2: 18, 3: 32, 4: 48}[level]
            parts.append(_thorn_spike(px, py, math.cos(ang)*(r_out+ext), cy+math.sin(ang)*(r_out+ext), ink, level))
    for _ in range(36):
        a, rad = rng.uniform(0, math.pi * 2), rng.uniform(18, 128)
        parts.append(f'<circle cx="{math.cos(a)*rad:.1f}" cy="{cy+math.sin(a)*rad:.1f}" r="3.4" fill="#FFFFFF" opacity="0.9"/>')
    if show_flower:
        parts.append(_flower(0, cy - 8, 28, flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def _draw_bunny_ears(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    """Opuntia microdasys — symmetrical paired rabbit-ear cladodes dotted with glochids."""
    parts = []
    # Central base pad + twin tall ears
    ears = [
        (0, 74, 68, 86, 0, body),
        (-74, -64, 52, 114, -22, shade),
        (74, -64, 52, 114, 22, body),
    ]
    slen = {1: 8, 2: 18, 3: 28, 4: 42}[level]
    for px, py, rx, ry, rot, fill in ears:
        bits = [f'<ellipse cx="0" cy="0" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{ink}" stroke-width="8.5"/>']
        # Neat glochid polka-dot rows
        for gy in range(-ry + 28, ry - 18, 34):
            for gx in (-rx * 0.45, 0, rx * 0.45):
                bits.append(f'<circle cx="{gx:.1f}" cy="{gy}" r="4.5" fill="#FFCA3A" stroke="{ink}" stroke-width="2"/>')
        for k in range({1: 4, 2: 7, 3: 11, 4: 15}[level]):
            ang = -math.pi * 0.88 + k * (math.pi * 1.76 / max(1, {1: 4, 2: 7, 3: 11, 4: 15}[level] - 1))
            bits.append(_thorn_spike(math.cos(ang)*rx, math.sin(ang)*ry, math.cos(ang)*(rx+slen), math.sin(ang)*(ry+slen), ink, level))
        parts.append(f'<g transform="translate({px},{py}) rotate({rot})">{"".join(bits)}</g>')
    if show_flower:
        parts.append(_flower(-112, -166, 20, flower_pair[0], flower_pair[1], ink))
        parts.append(_flower(112, -166, 20, flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def _draw_spiral_column(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    """Cereus forbesii 'Spiralis' — helical twisted ribbed column."""
    parts = [
        f'<rect x="-66" y="-200" width="132" height="370" rx="66" fill="{body}" stroke="{ink}" stroke-width="9"/>'
    ]
    # Helical diagonal twist bands
    for sy in range(-150, 140, 56):
        parts.append(
            f'<path d="M -64,{sy} C -22,{sy-28} 22,{sy+28} 64,{sy-6} L 64,{sy+22} C 22,{sy+56} -22,{sy} -64,{sy+28} Z" '
            f'fill="{shade}" stroke="{ink}" stroke-width="4.5"/>'
        )
    slen = {1: 12, 2: 24, 3: 36, 4: 50}[level]
    step = {1: 80, 2: 56, 3: 40, 4: 28}[level]
    for ny in range(-165, 130, step):
        parts.append(_thorn_spike(-66, ny, -66-slen, ny-14, ink, level))
        parts.append(_thorn_spike(66, ny+14, 66+slen, ny, ink, level))
    if show_flower:
        parts.append(_flower(0, -214, 26, flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def _draw_old_man(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    """Cephalocereus senilis — woolly white-haired column concealing fierce spines."""
    parts = [
        f'<rect x="-68" y="-195" width="136" height="365" rx="68" fill="{body}" stroke="{ink}" stroke-width="9"/>',
        f'<line x1="-24" y1="-170" x2="-24" y2="155" stroke="{ink}" stroke-width="3.5" stroke-dasharray="12 10"/>',
        f'<line x1="24" y1="-170" x2="24" y2="155" stroke="{ink}" stroke-width="3.5" stroke-dasharray="12 10"/>',
    ]
    # Wispy white fibrous cephalium hairs cascading down
    for hx in range(-62, 66, 16):
        ctrl = hx + rng.uniform(-22, 22)
        end_y = rng.uniform(10, 145)
        parts.append(
            f'<path d="M {hx},-175 Q {ctrl:.1f},{-60+rng.uniform(-20,20):.1f} {hx+rng.uniform(-14,14):.1f},{end_y:.1f}" '
            f'fill="none" stroke="#FFFFFF" stroke-width="5.5" stroke-linecap="round" opacity="0.88"/>'
        )
    # Hidden fierce spines poking out through the white wool
    slen = {1: 12, 2: 24, 3: 38, 4: 54}[level]
    step = {1: 90, 2: 60, 3: 42, 4: 28}[level]
    for ny in range(-155, 130, step):
        parts.append(_thorn_spike(-68, ny, -68-slen, ny-8, ink, level))
        parts.append(_thorn_spike(68, ny+10, 68+slen, ny+2, ink, level))
    if show_flower:
        parts.append(_flower(0, -206, 24, flower_pair[0], flower_pair[1], ink))
    return "\n      ".join(parts)


def _draw_crested_brain(rng: random.Random, body: str, shade: str, flower_pair: tuple[str, str], ink: str, level: int, show_flower: bool) -> str:
    """Cristata — surreal fasciated wavy fan / brain-like crested cactus."""
    parts = [
        # Wavy sculptural fan silhouette
        f'<path d="M -52,165 Q -72,80 -158,36 Q -194,-24 -138,-82 Q -98,-146 -32,-124 Q 4,-176 58,-132 Q 134,-154 166,-78 Q 198,-10 144,44 Q 78,86 52,165 Z" '
        f'fill="{body}" stroke="{ink}" stroke-width="9" stroke-linejoin="round"/>',
        # Convoluted crest folds
        f'<path d="M -126,-26 Q -78,-94 -24,-46 T 74,-66 T 134,-14" fill="none" stroke="{shade}" stroke-width="18" stroke-linecap="round"/>',
        f'<path d="M -126,-26 Q -78,-94 -24,-46 T 74,-66 T 134,-14" fill="none" stroke="{ink}" stroke-width="4.5" stroke-dasharray="10 8"/>',
        f'<path d="M -92,38 Q -34,-12 18,32 T 106,18" fill="none" stroke="{ink}" stroke-width="4" stroke-dasharray="10 8"/>',
    ]
    # Spines bristling along the wavy crest ridge
    crest_pts = [(-154, -46), (-124, -96), (-68, -128), (-4, -148), (62, -138), (124, -112), (164, -54)]
    slen = {1: 12, 2: 24, 3: 36, 4: 50}[level]
    for idx, (cx, cy) in enumerate(crest_pts):
        if level == 1 and idx % 2 == 1:
            continue
        ang = math.atan2(cy + 20, cx)
        parts.append(_thorn_spike(cx, cy, cx+math.cos(ang)*slen, cy+math.sin(ang)*slen, ink, level))
    if show_flower:
        parts.append(_flower(4, -158, 22, flower_pair[0], flower_pair[1], ink))
        parts.append(_flower(-98, -118, 18, flower_pair[0], flower_pair[1], ink))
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
        "organ_pipe": _draw_organ_pipe,
        "star_cactus": _draw_star_cactus,
        "bunny_ears": _draw_bunny_ears,
        "spiral_column": _draw_spiral_column,
        "old_man": _draw_old_man,
        "crested_brain": _draw_crested_brain,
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


# --- Observations in the Wild: Woodcut Field-Sketch Incident Illustrations ---

def render_wild_accident_svg(incident_type: str, width: int = 120, height: int = 92) -> str:
    """Renders a humorous woodcut-style field sketch of someone in the wild getting pricked."""
    ink = "#161614"
    sage = "#2D6A4F"
    crimson = "#C81D25"
    gold = "#FFCA3A"

    if incident_type == "sat_on":
        scene = f"""
          <!-- Ground & Spiky Cactus -->
          <line x1="10" y1="80" x2="110" y2="80" stroke="{ink}" stroke-width="2.5"/>
          <ellipse cx="62" cy="68" rx="14" ry="13" fill="{sage}" stroke="{ink}" stroke-width="2.5"/>
          <line x1="52" y1="58" x2="46" y2="50" stroke="{ink}" stroke-width="2"/>
          <line x1="62" y1="55" x2="62" y2="46" stroke="{ink}" stroke-width="2"/>
          <line x1="72" y1="58" x2="78" y2="50" stroke="{ink}" stroke-width="2"/>
          <!-- Person springing straight up in shock -->
          <circle cx="58" cy="16" r="8" fill="#F5D0A9" stroke="{ink}" stroke-width="2.2"/>
          <path d="M 50,24 L 66,24 L 72,42 L 48,42 Z" fill="#4EA8DE" stroke="{ink}" stroke-width="2.2"/>
          <path d="M 52,42 L 38,54 M 66,42 L 82,52" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>
          <path d="M 50,28 L 34,18 M 66,28 L 82,16" stroke="{ink}" stroke-width="2.8" stroke-linecap="round"/>
          <!-- Ouch Burst -->
          <polygon points="62,42 66,48 73,47 68,52 72,58 64,54 58,59 59,52 52,48 59,48" fill="{crimson}"/>"""
    elif incident_type == "hugged":
        scene = f"""
          <line x1="10" y1="80" x2="110" y2="80" stroke="{ink}" stroke-width="2.5"/>
          <!-- Tall Saguaro -->
          <rect x="66" y="28" width="18" height="52" rx="9" fill="{sage}" stroke="{ink}" stroke-width="2.5"/>
          <path d="M 84,52 L 96,52 L 96,36" fill="none" stroke="{sage}" stroke-width="8" stroke-linecap="round"/>
          <path d="M 84,52 L 96,52 L 96,36" fill="none" stroke="{ink}" stroke-width="2.2" stroke-linecap="round"/>
          <!-- Enthusiastic Person Hugging It -->
          <circle cx="44" cy="28" r="8" fill="#F5D0A9" stroke="{ink}" stroke-width="2.2"/>
          <rect x="36" y="36" width="18" height="24" rx="5" fill="#9B5DE5" stroke="{ink}" stroke-width="2.2"/>
          <line x1="40" y1="60" x2="38" y2="80" stroke="{ink}" stroke-width="3"/>
          <line x1="50" y1="60" x2="54" y2="80" stroke="{ink}" stroke-width="3"/>
          <path d="M 52,42 Q 66,44 74,40" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>
          <!-- Sparks -->
          <text x="58" y="22" font-family="monospace" font-size="13" font-weight="700" fill="{crimson}">!</text>
          <text x="86" y="24" font-family="monospace" font-size="13" font-weight="700" fill="{crimson}">*</text>"""
    elif incident_type == "dropped_in_lap":
        scene = f"""
          <line x1="10" y1="80" x2="110" y2="80" stroke="{ink}" stroke-width="2.5"/>
          <!-- Chair + Seated Reviewer -->
          <path d="M 28,44 L 28,80 M 28,62 L 58,62 L 58,80" fill="none" stroke="#8C583A" stroke-width="3.5"/>
          <circle cx="42" cy="24" r="8" fill="#F5D0A9" stroke="{ink}" stroke-width="2.2"/>
          <path d="M 34,32 L 50,32 L 56,58 L 34,58 Z" fill="#E07A5F" stroke="{ink}" stroke-width="2.2"/>
          <path d="M 54,58 L 76,58 L 78,80" fill="none" stroke="{ink}" stroke-width="3.2" stroke-linecap="round"/>
          <!-- Spiky Cactus Book Dropping in Lap -->
          <circle cx="64" cy="44" r="11" fill="{sage}" stroke="{ink}" stroke-width="2.2"/>
          <line x1="64" y1="14" x2="64" y2="28" stroke="{ink}" stroke-width="2" stroke-dasharray="3 3"/>
          <polygon points="78,30 82,36 89,35 83,40 86,46 80,42 74,46 76,39 71,35 77,35" fill="{crimson}"/>"""
    elif incident_type == "tripped_into":
        scene = f"""
          <line x1="10" y1="80" x2="110" y2="80" stroke="{ink}" stroke-width="2.5"/>
          <!-- Cactus Clump on Right -->
          <circle cx="84" cy="70" r="12" fill="{sage}" stroke="{ink}" stroke-width="2.2"/>
          <circle cx="98" cy="72" r="10" fill="{sage}" stroke="{ink}" stroke-width="2.2"/>
          <!-- Person Tumbling Forward -->
          <g transform="rotate(34 46 54)">
            <circle cx="52" cy="26" r="8" fill="#F5D0A9" stroke="{ink}" stroke-width="2.2"/>
            <rect x="44" y="34" width="16" height="24" rx="5" fill="{gold}" stroke="{ink}" stroke-width="2.2"/>
            <line x1="46" y1="58" x2="36" y2="76" stroke="{ink}" stroke-width="3"/>
            <line x1="56" y1="58" x2="64" y2="74" stroke="{ink}" stroke-width="3"/>
          </g>
          <text x="76" y="42" font-family="monospace" font-size="12" font-weight="700" fill="{crimson}">OUCH!</text>"""
    else:
        # Default: stepped_on — barefoot reviewer hopping after stepping on a cactus
        scene = f"""
          <line x1="10" y1="80" x2="110" y2="80" stroke="{ink}" stroke-width="2.5"/>
          <ellipse cx="68" cy="72" rx="12" ry="9" fill="{sage}" stroke="{ink}" stroke-width="2.2"/>
          <line x1="60" y1="64" x2="55" y2="57" stroke="{ink}" stroke-width="2"/>
          <line x1="68" y1="63" x2="68" y2="54" stroke="{ink}" stroke-width="2"/>
          <line x1="76" y1="64" x2="81" y2="57" stroke="{ink}" stroke-width="2"/>
          <!-- Hopping Person Holding Foot -->
          <circle cx="44" cy="18" r="8" fill="#F5D0A9" stroke="{ink}" stroke-width="2.2"/>
          <rect x="36" y="26" width="18" height="24" rx="5" fill="#EE6C4D" stroke="{ink}" stroke-width="2.2"/>
          <line x1="42" y1="50" x2="40" y2="80" stroke="{ink}" stroke-width="3"/>
          <path d="M 50,50 L 66,56 L 56,64" fill="none" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>
          <polygon points="68,48 72,53 79,52 74,57 77,63 70,59 64,63 66,57 60,53 66,53" fill="{crimson}"/>"""

    return f"""<svg viewBox="0 0 120 92" width="{width}" height="{height}" style="border:2px solid {ink};background:#FAF8F2;flex:0 0 auto;" aria-hidden="true">
      {scene}
    </svg>"""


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
    parser = argparse.ArgumentParser(description="Procedural 10-Species Cactus SVG Generator")
    parser.add_argument("--count", type=int, default=10, help="Number of cactus SVGs to generate")
    parser.add_argument("--species", choices=SPECIES, default=None, help="Force a specific species")
    parser.add_argument("--thorns", type=int, choices=(1, 2, 3, 4), default=2, help="Thorn edginess level (1-4)")
    parser.add_argument("--base", choices=("book", "pot", "none"), default="pot", help="Base style")
    parser.add_argument("--seed", default=None, help="Optional deterministic seed prefix")
    parser.add_argument("--out", type=Path, default=Path("dist/cacti"), help="Output directory")
    args = parser.parse_args()

    args.out.mkdir(parents=True, exist_ok=True)
    for i in range(1, args.count + 1):
        item_seed = f"{args.seed}-{i}" if args.seed else None
        sp = args.species or (SPECIES[(i - 1) % len(SPECIES)] if not args.seed else None)
        svg, chosen = generate_standalone_svg(item_seed, species=sp, thorn_level=args.thorns, base=args.base)
        out_file = args.out / f"cactus-{i:02d}-{chosen}-t{args.thorns}.svg"
        out_file.write_text(svg, encoding="utf-8")
        print(f"Generated {out_file.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
