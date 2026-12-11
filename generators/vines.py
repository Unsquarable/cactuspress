"""Deterministic procedural SVG generator for Wild Vines (Hanging & Potted Trellis).

Every Vine on Cactus Press is deterministically grown from its OAI identifier:
  - `generate_hanging_vine_svg(...)`: Hanging planter suspended by braided ropes from
    the Market Stall's overhead rope, with cascading thin stems, curly tendrils, and
    one leaf/node cluster per cutting in `cactus:vineTrail`.
  - `generate_trellis_vine_svg(...)`: Potted climbing vine spiraling up a wooden
    trellis stake (used on Vine Specimen Sheets, Covers, and A5 PDFs).
"""

from __future__ import annotations

import hashlib
import math
import random
from typing import Any

VINE_SPECIES = [
    ("Hedera fragmentata", "#2D6A4F", "#52B788", "#FFD23F"),
    ("Liana reticens", "#3A7D56", "#74C69D", "#E76F51"),
    ("Passiflora obliqua", "#264653", "#40916C", "#C81D25"),
    ("Convolvulus dispersus", "#386641", "#6A994E", "#F4A261"),
]


def _seed_rng(oai_id: str) -> random.Random:
    digest = hashlib.sha256(oai_id.encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _leaf_svg(x: float, y: float, angle_deg: float, size: float, fill: str, stroke: str) -> str:
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
        f'<path d="M0,0 C{size*0.5:.1f},{-size*0.45:.1f} {size*1.15:.1f},{-size*0.35:.1f} {size*1.45:.1f},0 '
        f'C{size*1.15:.1f},{size*0.35:.1f} {size*0.5:.1f},{size*0.45:.1f} 0,0 Z" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
        f'<line x1="2" y1="0" x2="{size*1.1:.1f}" y2="0" stroke="{stroke}" stroke-width="1" opacity="0.6"/>'
        "</g>"
    )


def generate_hanging_vine_svg(
    oai_id: str,
    trail_count: int = 3,
    *,
    width: int = 180,
    height: int = 210,
) -> tuple[str, str]:
    """Return (complete_svg_string, species_latin_name) for a hanging vine suspended from a stall rope."""
    rng = _seed_rng(oai_id)
    species_name, stem_col, leaf_col, bloom_col = VINE_SPECIES[rng.randrange(len(VINE_SPECIES))]
    ink = "#161614"
    pot_col = rng.choice(["#C97A50", "#B56B45", "#D4845A", "#A86442"])
    rope_col = "#A68A5B"

    # Braided suspension hook & macrame cords from y=4 (overhead rope) down to pot rim at y=58
    cords = (
        f'<circle cx="90" cy="7" r="5" fill="#E8D7B4" stroke="{ink}" stroke-width="2"/>'
        f'<line x1="90" y1="12" x2="62" y2="58" stroke="{rope_col}" stroke-width="2.6"/>'
        f'<line x1="90" y1="12" x2="62" y2="58" stroke="{ink}" stroke-width="1.1" stroke-dasharray="4 3"/>'
        f'<line x1="90" y1="12" x2="118" y2="58" stroke="{rope_col}" stroke-width="2.6"/>'
        f'<line x1="90" y1="12" x2="118" y2="58" stroke="{ink}" stroke-width="1.1" stroke-dasharray="4 3"/>'
        f'<line x1="90" y1="12" x2="90" y2="58" stroke="{rope_col}" stroke-width="2"/>'
    )

    # Hanging terracotta pot
    pot = (
        f'<path d="M58,58 L122,58 L113,94 Q90,102 67,94 Z" fill="{pot_col}" stroke="{ink}" stroke-width="2.3"/>'
        f'<rect x="54" y="54" width="72" height="9" rx="3" fill="{pot_col}" stroke="{ink}" stroke-width="2.3"/>'
        # Soft soil / moss crown
        f'<ellipse cx="90" cy="54" rx="28" ry="6" fill="{stem_col}" stroke="{ink}" stroke-width="1.8"/>'
    )

    # 3 cascading vine strands draping below the pot (length & leaf nodes reflect trail_count)
    n_nodes = max(3, min(14, int(trail_count or 3)))
    strands_svg: list[str] = []
    strand_configs = [
        (68.0, 152.0 + min(42, n_nodes * 4), -10.0),
        (90.0, 166.0 + min(38, n_nodes * 4), 6.0),
        (112.0, 148.0 + min(42, n_nodes * 4), 12.0),
    ]
    node_idx = 0
    for sx, y_end, sway in strand_configs:
        wiggle = rng.uniform(-7, 7)
        cx1 = sx + sway + wiggle
        cx2 = sx - sway * 0.7 + rng.uniform(-6, 6)
        ex = sx + rng.uniform(-10, 10)
        y_mid = (58.0 + y_end) / 2.0
        strands_svg.append(
            f'<path d="M{sx:.1f},56 C{cx1:.1f},{y_mid - 18:.1f} {cx2:.1f},{y_mid + 18:.1f} {ex:.1f},{y_end:.1f}" '
            f'fill="none" stroke="{ink}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="M{sx:.1f},56 C{cx1:.1f},{y_mid - 18:.1f} {cx2:.1f},{y_mid + 18:.1f} {ex:.1f},{y_end:.1f}" '
            f'fill="none" stroke="{stem_col}" stroke-width="2.2" stroke-linecap="round"/>'
        )
        # Place leaves along strand
        per_strand = max(2, math.ceil(n_nodes / 2))
        for k in range(per_strand):
            t = 0.24 + 0.68 * (k / max(1, per_strand - 1))
            # Cubic bezier point
            u = 1.0 - t
            px = (u**3) * sx + 3 * (u**2) * t * cx1 + 3 * u * (t**2) * cx2 + (t**3) * ex
            py = (u**3) * 56.0 + 3 * (u**2) * t * (y_mid - 18) + 3 * u * (t**2) * (y_mid + 18) + (t**3) * y_end
            side = -1 if (k + node_idx) % 2 == 0 else 1
            ang = (150 if side < 0 else 30) + rng.uniform(-18, 18)
            sz = rng.uniform(9.5, 13.5)
            strands_svg.append(_leaf_svg(px, py, ang, sz, leaf_col if k % 2 == 0 else stem_col, ink))
            # Occasional tiny blossom bud
            if (k + node_idx) % 3 == 1:
                strands_svg.append(
                    f'<circle cx="{px + side * 6:.1f}" cy="{py + 3:.1f}" r="3.4" fill="{bloom_col}" stroke="{ink}" stroke-width="1.3"/>'
                )
        # Curly tendril at bottom tip
        strands_svg.append(
            f'<path d="M{ex:.1f},{y_end:.1f} c4,6 -5,10 -1,14 c3,3 8,-1 5,-5" fill="none" stroke="{stem_col}" stroke-width="1.6" stroke-linecap="round"/>'
        )
        node_idx += 1

    svg = (
        f'<svg viewBox="0 0 180 210" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Wild Vine specimen ({species_name})">'
        f"{cords}{pot}{''.join(strands_svg)}</svg>"
    )
    return svg, species_name


def generate_trellis_vine_group(
    oai_id: str,
    trail_count: int = 3,
    *,
    cx: float = 250.0,
    cy: float = 225.0,
    scale: float = 0.85,
) -> tuple[str, str]:
    """Return (svg_group_markup, species_latin_name) for a potted Vine climbing a wooden trellis stake
    (for Specimen Sheets, Share Cards, and A5 PDF Covers)."""
    rng = _seed_rng(oai_id)
    species_name, stem_col, leaf_col, bloom_col = VINE_SPECIES[rng.randrange(len(VINE_SPECIES))]
    ink = "#161614"
    wood = "#B58454"
    pot_col = "#C97A50"

    # Wooden trellis stake & crossbars anchored in terracotta pot
    trellis = (
        f'<rect x="-7" y="-178" width="14" height="236" rx="3" fill="{wood}" stroke="{ink}" stroke-width="2.6"/>'
        f'<rect x="-56" y="-138" width="112" height="10" rx="2.5" fill="{wood}" stroke="{ink}" stroke-width="2.4"/>'
        f'<rect x="-66" y="-82" width="132" height="10" rx="2.5" fill="{wood}" stroke="{ink}" stroke-width="2.4"/>'
        f'<rect x="-50" y="-26" width="100" height="10" rx="2.5" fill="{wood}" stroke="{ink}" stroke-width="2.4"/>'
    )

    # Terracotta pot
    pot = (
        f'<polygon points="-58,52 58,52 45,118 -45,118" fill="{pot_col}" stroke="{ink}" stroke-width="3"/>'
        f'<rect x="-65" y="42" width="130" height="16" rx="4" fill="#B4673F" stroke="{ink}" stroke-width="3"/>'
    )

    # Spiraling climbing vine winding up the trellis with leaves & blossoms
    n_nodes = max(3, min(16, int(trail_count or 3)))
    vine_path = (
        "M -8,46 C -48,18 -46,-18 0,-36 C 54,-56 54,-92 0,-112 "
        "C -46,-128 -44,-158 4,-176 C 28,-184 44,-172 36,-154"
    )
    leaves: list[str] = [
        f'<path d="{vine_path}" fill="none" stroke="{ink}" stroke-width="7" stroke-linecap="round"/>',
        f'<path d="{vine_path}" fill="none" stroke="{stem_col}" stroke-width="3.6" stroke-linecap="round"/>',
    ]
    pts = [
        (-34, 10, 200), (26, -18, -25), (42, -74, 15), (-32, -96, 175),
        (-36, -138, 195), (28, -162, -15), (-12, -52, 165), (14, -126, -30),
        (-48, -32, 190), (48, -108, -10),
    ]
    for i in range(min(len(pts), max(5, n_nodes + 2))):
        lx, ly, ang = pts[i]
        leaves.append(_leaf_svg(lx, ly, ang + rng.uniform(-12, 12), 18.0, leaf_col if i % 2 == 0 else stem_col, ink))
        if i % 3 == 0:
            leaves.append(
                f'<circle cx="{lx + (10 if ang < 90 else -10):.1f}" cy="{ly - 8:.1f}" r="6" fill="{bloom_col}" stroke="{ink}" stroke-width="2"/>'
                f'<circle cx="{lx + (10 if ang < 90 else -10):.1f}" cy="{ly - 8:.1f}" r="2.2" fill="#FAF6EC"/>'
            )

    grp = f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.2f})">{trellis}{pot}{"".join(leaves)}</g>'
    return grp, species_name
