"""Deterministic procedural SVG generator for Wild Vines (Hanging & Potted Trellis)
plus explanatory botanical diagrams for the Gazette.

Every Vine on Cactus Press is deterministically grown from its OAI identifier across
6 distinct botanical species (varying leaf morphology, hanging vessel shape, strand
silhouette, tendrils, and blossoms):
  - `generate_hanging_vine_svg(...)`: Hanging planter suspended by braided ropes from
    the Market Stall's overhead rope, with cascading stems and foliage scaling with
    `cactus:vineTrail`.
  - `generate_trellis_vine_group(...)`: Potted climbing vine spiraling up a wooden
    trellis stake (used on Vine Specimen Sheets, Covers, and A5 PDFs).
  - `render_vine_mechanism_svg(...)`: Explanatory diagram showing scattered pruned
    cuttings weaving together into one full-picture Wild Vine.
  - `render_vine_cultivar_svg(...)`: Explanatory diagram showing a Wild Vine pruned
    & trellised into a polite commercial monograph behind a paywall.
"""

from __future__ import annotations

import hashlib
import math
import random

# (latin_name, common_label, leaf_style, pot_style, stem_col, leaf_col, accent_col, bloom_col)
VINE_SPECIES: list[tuple[str, str, str, str, str, str, str, str]] = [
    ("Hedera fragmentata", "Fragmented Ivy", "ivy", "terracotta", "#2D6A4F", "#40916C", "#74C69D", "#FFD23F"),
    ("Senecio dispersus", "String of Pearls", "pearls", "ceramic_bowl", "#3A7D56", "#74C69D", "#B7E4C7", "#F4A261"),
    ("Philodendron reticens", "Heartleaf Vine", "heart", "woven_basket", "#1B4332", "#52B788", "#95D5B2", "#E76F51"),
    ("Passiflora obliqua", "Oblique Passionvine", "lance", "brass_pot", "#264653", "#2A9D8F", "#80ED99", "#C81D25"),
    ("Epipremnum velatum", "Variegated Pothos", "variegated", "striped_pot", "#386641", "#6A994E", "#F4E8C1", "#F4D35E"),
    ("Clematis subtexta", "Subtext Climber", "bell", "scalloped_pot", "#2F5233", "#4F772D", "#90A955", "#9B5DE5"),
]


def _seed_rng(oai_id: str) -> random.Random:
    digest = hashlib.sha256(oai_id.encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _pick_species(oai_id: str, species_idx: int | None = None) -> tuple[str, str, str, str, str, str, str, str]:
    if species_idx is not None:
        return VINE_SPECIES[species_idx % len(VINE_SPECIES)]
    rng = _seed_rng(oai_id)
    return VINE_SPECIES[rng.randrange(len(VINE_SPECIES))]


def _foliage_svg(
    x: float,
    y: float,
    angle_deg: float,
    size: float,
    style: str,
    fill: str,
    accent: str,
    stroke: str,
) -> str:
    if style == "pearls":
        r = max(3.6, size * 0.42)
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle cx="0" cy="0" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<circle cx="{-r*0.28:.1f}" cy="{-r*0.28:.1f}" r="{r*0.28:.1f}" fill="{accent}" opacity="0.85"/>'
            "</g>"
        )
    if style == "heart":
        s = size * 0.95
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
            f'<path d="M0,0 C{s*0.35:.1f},{-s*0.65:.1f} {s*1.15:.1f},{-s*0.55:.1f} {s*1.35:.1f},0 '
            f'C{s*1.15:.1f},{s*0.55:.1f} {s*0.35:.1f},{s*0.65:.1f} 0,0 Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
            f'<line x1="2" y1="0" x2="{s*1.0:.1f}" y2="0" stroke="{accent}" stroke-width="1.2"/>'
            "</g>"
        )
    if style == "ivy":
        s = size * 0.92
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
            f'<path d="M0,0 L{s*0.45:.1f},{-s*0.55:.1f} L{s*0.75:.1f},{-s*0.22:.1f} L{s*1.35:.1f},0 '
            f'L{s*0.75:.1f},{s*0.22:.1f} L{s*0.45:.1f},{s*0.55:.1f} Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.5" stroke-linejoin="round"/>'
            f'<line x1="1" y1="0" x2="{s*1.05:.1f}" y2="0" stroke="{stroke}" stroke-width="0.9" opacity="0.55"/>'
            "</g>"
        )
    if style == "variegated":
        s = size * 1.05
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
            f'<path d="M0,0 C{s*0.45:.1f},{-s*0.52:.1f} {s*1.1:.1f},{-s*0.38:.1f} {s*1.45:.1f},0 '
            f'C{s*1.1:.1f},{s*0.38:.1f} {s*0.45:.1f},{s*0.52:.1f} 0,0 Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>'
            f'<path d="M{s*0.28:.1f},{-s*0.18:.1f} Q{s*0.72:.1f},{-s*0.22:.1f} {s*1.08:.1f},-1" '
            f'fill="none" stroke="{accent}" stroke-width="2.1" stroke-linecap="round"/>'
            "</g>"
        )
    if style == "bell":
        s = size * 0.88
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
            f'<ellipse cx="{s*0.68:.1f}" cy="0" rx="{s*0.68:.1f}" ry="{s*0.36:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
            f'<line x1="2" y1="0" x2="{s*1.15:.1f}" y2="0" stroke="{accent}" stroke-width="1"/>'
            "</g>"
        )
    # Default lance leaf
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
        f'<path d="M0,0 C{size*0.5:.1f},{-size*0.42:.1f} {size*1.18:.1f},{-size*0.3:.1f} {size*1.5:.1f},0 '
        f'C{size*1.18:.1f},{size*0.3:.1f} {size*0.5:.1f},{size*0.42:.1f} 0,0 Z" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
        f'<line x1="2" y1="0" x2="{size*1.15:.1f}" y2="0" stroke="{stroke}" stroke-width="1" opacity="0.6"/>'
        "</g>"
    )


def _hanging_pot_svg(pot_style: str, stem_col: str, ink: str) -> str:
    if pot_style == "woven_basket":
        return (
            f'<path d="M54,56 L126,56 Q122,94 90,98 Q58,94 54,56 Z" fill="#C99A63" stroke="{ink}" stroke-width="2.3"/>'
            f'<g stroke="{ink}" stroke-width="1.2" opacity="0.45">'
            f'<line x1="60" y1="67" x2="120" y2="67"/><line x1="62" y1="78" x2="118" y2="78"/>'
            f'<line x1="68" y1="88" x2="112" y2="88"/>'
            f'<line x1="74" y1="57" x2="77" y2="95"/><line x1="90" y1="57" x2="90" y2="97"/>'
            f'<line x1="106" y1="57" x2="103" y2="95"/>'
            f'</g>'
            f'<rect x="52" y="52" width="76" height="8" rx="4" fill="#B58046" stroke="{ink}" stroke-width="2.2"/>'
            f'<ellipse cx="90" cy="52" rx="30" ry="6" fill="{stem_col}" stroke="{ink}" stroke-width="1.8"/>'
        )
    if pot_style == "ceramic_bowl":
        return (
            f'<path d="M52,58 Q54,98 90,98 Q126,98 128,58 Z" fill="#FAF6EC" stroke="{ink}" stroke-width="2.3"/>'
            f'<path d="M56,74 Q90,82 124,74" fill="none" stroke="#1F6F8B" stroke-width="5.5"/>'
            f'<path d="M56,74 Q90,82 124,74" fill="none" stroke="{ink}" stroke-width="1.4"/>'
            f'<rect x="50" y="53" width="80" height="8" rx="4" fill="#FAF6EC" stroke="{ink}" stroke-width="2.2"/>'
            f'<ellipse cx="90" cy="53" rx="32" ry="6" fill="{stem_col}" stroke="{ink}" stroke-width="1.8"/>'
        )
    if pot_style == "brass_pot":
        return (
            f'<path d="M60,58 L120,58 L114,96 Q90,101 66,96 Z" fill="#D4845A" stroke="{ink}" stroke-width="2.3"/>'
            f'<rect x="56" y="53" width="68" height="9" rx="3" fill="#E9C46A" stroke="{ink}" stroke-width="2.2"/>'
            f'<line x1="63" y1="74" x2="117" y2="74" stroke="#E9C46A" stroke-width="3.2"/>'
            f'<ellipse cx="90" cy="53" rx="28" ry="5.5" fill="{stem_col}" stroke="{ink}" stroke-width="1.8"/>'
        )
    if pot_style == "striped_pot":
        return (
            f'<path d="M57,58 L123,58 L115,96 Q90,102 65,96 Z" fill="#EAE2D0" stroke="{ink}" stroke-width="2.3"/>'
            f'<line x1="60" y1="70" x2="120" y2="70" stroke="#C81D25" stroke-width="3.2"/>'
            f'<line x1="62" y1="81" x2="118" y2="81" stroke="#2D6A4F" stroke-width="3.2"/>'
            f'<rect x="54" y="53" width="72" height="8" rx="3" fill="#FAF6EC" stroke="{ink}" stroke-width="2.2"/>'
            f'<ellipse cx="90" cy="53" rx="28" ry="5.5" fill="{stem_col}" stroke="{ink}" stroke-width="1.8"/>'
        )
    if pot_style == "scalloped_pot":
        return (
            f'<path d="M56,58 L124,58 L114,96 Q90,102 66,96 Z" fill="#B56B45" stroke="{ink}" stroke-width="2.3"/>'
            f'<path d="M54,58 Q63,65 72,58 Q81,65 90,58 Q99,65 108,58 Q117,65 126,58" '
            f'fill="#D4845A" stroke="{ink}" stroke-width="2"/>'
            f'<ellipse cx="90" cy="54" rx="29" ry="5.5" fill="{stem_col}" stroke="{ink}" stroke-width="1.8"/>'
        )
    # Default fluted terracotta
    return (
        f'<path d="M58,58 L122,58 L113,94 Q90,102 67,94 Z" fill="#C97A50" stroke="{ink}" stroke-width="2.3"/>'
        f'<line x1="76" y1="63" x2="79" y2="95" stroke="{ink}" stroke-width="1.2" opacity="0.35"/>'
        f'<line x1="90" y1="63" x2="90" y2="97" stroke="{ink}" stroke-width="1.2" opacity="0.35"/>'
        f'<line x1="104" y1="63" x2="101" y2="95" stroke="{ink}" stroke-width="1.2" opacity="0.35"/>'
        f'<rect x="54" y="54" width="72" height="9" rx="3" fill="#D4845A" stroke="{ink}" stroke-width="2.3"/>'
        f'<ellipse cx="90" cy="54" rx="28" ry="6" fill="{stem_col}" stroke="{ink}" stroke-width="1.8"/>'
    )


def generate_hanging_vine_svg(
    oai_id: str,
    trail_count: int = 3,
    *,
    width: int = 180,
    height: int = 210,
    species_idx: int | None = None,
) -> tuple[str, str]:
    """Return (complete_svg_string, species_latin_name) for a hanging vine suspended from a stall rope."""
    rng = _seed_rng(oai_id)
    species_name, _common, leaf_style, pot_style, stem_col, leaf_col, accent_col, bloom_col = _pick_species(
        oai_id, species_idx=species_idx
    )
    ink = "#161614"
    rope_col = "#A68A5B"

    # Braided suspension ring & macrame cords from y=7 (overhead rope) down to pot rim at y=58
    cords = (
        f'<circle cx="90" cy="7" r="5" fill="#E8D7B4" stroke="{ink}" stroke-width="2"/>'
        f'<line x1="90" y1="12" x2="60" y2="56" stroke="{rope_col}" stroke-width="2.6"/>'
        f'<line x1="90" y1="12" x2="60" y2="56" stroke="{ink}" stroke-width="1.1" stroke-dasharray="4 3"/>'
        f'<line x1="90" y1="12" x2="120" y2="56" stroke="{rope_col}" stroke-width="2.6"/>'
        f'<line x1="90" y1="12" x2="120" y2="56" stroke="{ink}" stroke-width="1.1" stroke-dasharray="4 3"/>'
        f'<line x1="90" y1="12" x2="90" y2="56" stroke="{rope_col}" stroke-width="2"/>'
    )

    pot = _hanging_pot_svg(pot_style, stem_col, ink)

    # 3 to 5 cascading vine strands depending on species & trail count
    n_nodes = max(3, min(14, int(trail_count or 3)))
    strands_svg: list[str] = []
    if leaf_style == "pearls":
        strand_configs = [
            (62.0, 152.0 + min(34, n_nodes * 3), -8.0),
            (76.0, 174.0 + min(26, n_nodes * 3), 5.0),
            (92.0, 162.0 + min(30, n_nodes * 3), -4.0),
            (108.0, 178.0 + min(22, n_nodes * 3), 7.0),
            (120.0, 146.0 + min(34, n_nodes * 3), 10.0),
        ]
    elif leaf_style in ("heart", "variegated"):
        strand_configs = [
            (64.0, 160.0 + min(34, n_nodes * 3), -16.0),
            (84.0, 178.0 + min(24, n_nodes * 3), 10.0),
            (104.0, 168.0 + min(28, n_nodes * 3), -8.0),
            (118.0, 148.0 + min(34, n_nodes * 3), 15.0),
        ]
    else:
        strand_configs = [
            (66.0, 154.0 + min(40, n_nodes * 4), -13.0),
            (90.0, 172.0 + min(32, n_nodes * 4), 8.0),
            (114.0, 150.0 + min(40, n_nodes * 4), 14.0),
        ]

    node_idx = 0
    for s_i, (sx, y_end, sway) in enumerate(strand_configs):
        wiggle = rng.uniform(-7, 7)
        cx1 = sx + sway + wiggle
        cx2 = sx - sway * 0.7 + rng.uniform(-6, 6)
        ex = sx + rng.uniform(-11, 11)
        y_mid = (58.0 + y_end) / 2.0
        strands_svg.append(
            f'<path d="M{sx:.1f},56 C{cx1:.1f},{y_mid - 18:.1f} {cx2:.1f},{y_mid + 18:.1f} {ex:.1f},{y_end:.1f}" '
            f'fill="none" stroke="{ink}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<path d="M{sx:.1f},56 C{cx1:.1f},{y_mid - 18:.1f} {cx2:.1f},{y_mid + 18:.1f} {ex:.1f},{y_end:.1f}" '
            f'fill="none" stroke="{stem_col}" stroke-width="2.0" stroke-linecap="round"/>'
        )
        per_strand = 5 if leaf_style == "pearls" else max(3, math.ceil(n_nodes / 2) + 1)
        for k in range(per_strand):
            t = 0.22 + 0.72 * (k / max(1, per_strand - 1))
            u = 1.0 - t
            px = u**3 * sx + 3 * u**2 * t * cx1 + 3 * u * t**2 * cx2 + t**3 * ex
            py = u**3 * 56.0 + 3 * u**2 * t * (y_mid - 18.0) + 3 * u * t**2 * (y_mid + 18.0) + t**3 * y_end
            side = -1 if (k + s_i) % 2 == 0 else 1
            ang = (152.0 if side < 0 else 28.0) + rng.uniform(-16, 16)
            lsize = rng.uniform(9.5, 13.5)
            strands_svg.append(_foliage_svg(px, py, ang, lsize, leaf_style, leaf_col, accent_col, ink))
            if node_idx % 3 == 1 and k > 0:
                if leaf_style == "bell":
                    strands_svg.append(
                        f'<path d="M{px:.1f},{py:.1f} Q{px + side*7:.1f},{py + 8:.1f} {px + side*4:.1f},{py + 12:.1f} '
                        f'L{px + side*12:.1f},{py + 12:.1f} Q{px + side*9:.1f},{py + 5:.1f} {px:.1f},{py:.1f} Z" '
                        f'fill="{bloom_col}" stroke="{ink}" stroke-width="1.4"/>'
                    )
                else:
                    strands_svg.append(
                        f'<circle cx="{px + side*6:.1f}" cy="{py - 4:.1f}" r="4.0" fill="{bloom_col}" stroke="{ink}" stroke-width="1.5"/>'
                        f'<circle cx="{px + side*6:.1f}" cy="{py - 4:.1f}" r="1.4" fill="#FAF6EC"/>'
                    )
            node_idx += 1
        # Curly tendril tip at strand end
        strands_svg.append(
            f'<path d="M{ex:.1f},{y_end:.1f} c6,5 -5,11 2,13 c5,1 7,-5 3,-7" '
            f'fill="none" stroke="{stem_col}" stroke-width="1.8" stroke-linecap="round"/>'
        )

    svg = (
        f'<svg viewBox="0 0 180 210" width="{width}" height="{height}" '
        f'xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Wild Vine specimen: {species_name}">'
        f"{cords}{pot}{''.join(strands_svg)}"
        "</svg>"
    )
    return svg, species_name


def generate_trellis_vine_group(
    oai_id: str,
    trail_count: int = 3,
    *,
    cx: float = 250.0,
    cy: float = 225.0,
    scale: float = 0.85,
    species_idx: int | None = None,
) -> tuple[str, str]:
    """Return (svg_group_markup, species_latin_name) for a potted Vine climbing a wooden trellis stake
    (for Specimen Sheets, Share Cards, and A5 PDF Covers)."""
    rng = _seed_rng(oai_id)
    species_name, _common, leaf_style, _pot_style, stem_col, leaf_col, accent_col, bloom_col = _pick_species(
        oai_id, species_idx=species_idx
    )
    ink = "#161614"
    wood = "#B58454"
    pot_col = "#C97A50"

    # Wooden trellis ladder behind the vine
    trellis = (
        f'<g stroke="{ink}" stroke-width="2.4">'
        f'<rect x="-26" y="-128" width="8" height="196" rx="2" fill="{wood}"/>'
        f'<rect x="18" y="-128" width="8" height="196" rx="2" fill="{wood}"/>'
        f'<rect x="-34" y="-102" width="68" height="7" rx="2" fill="{wood}"/>'
        f'<rect x="-34" y="-58" width="68" height="7" rx="2" fill="{wood}"/>'
        f'<rect x="-34" y="-14" width="68" height="7" rx="2" fill="{wood}"/>'
        "</g>"
    )

    # Terracotta base pot
    pot = (
        f'<path d="M-46,66 L46,66 L36,118 L-36,118 Z" fill="{pot_col}" stroke="{ink}" stroke-width="3"/>'
        f'<rect x="-52" y="56" width="104" height="14" rx="4" fill="{pot_col}" stroke="{ink}" stroke-width="3"/>'
        f'<ellipse cx="0" cy="56" rx="40" ry="7" fill="{stem_col}" stroke="{ink}" stroke-width="2"/>'
    )

    # Spiral climbing main stem weaving around the trellis
    vine_path = "M0,56 C-42,26 42,-8 -36,-44 C-58,-66 44,-82 -14,-116 C-6,-126 14,-136 28,-126"
    leaves: list[str] = [
        f'<path d="{vine_path}" fill="none" stroke="{ink}" stroke-width="7.5" stroke-linecap="round"/>',
        f'<path d="{vine_path}" fill="none" stroke="{stem_col}" stroke-width="4.2" stroke-linecap="round"/>',
    ]

    anchor_pts = [
        (-28, 30, 155),
        (24, 8, 20),
        (-26, -24, 165),
        (28, -48, 12),
        (-34, -74, 155),
        (26, -94, 22),
        (-16, -112, 160),
        (24, -124, 18),
    ]
    n_leaves = max(4, min(len(anchor_pts), int(trail_count or 3) + 2))
    for idx in range(n_leaves):
        lx, ly, ang = anchor_pts[idx]
        leaves.append(_foliage_svg(lx, ly, ang + rng.uniform(-10, 10), 16.5, leaf_style, leaf_col, accent_col, ink))
        if idx % 2 == 1:
            leaves.append(
                f'<circle cx="{lx + (10 if ang < 90 else -10):.1f}" cy="{ly - 8:.1f}" r="6" fill="{bloom_col}" stroke="{ink}" stroke-width="2"/>'
                f'<circle cx="{lx + (10 if ang < 90 else -10):.1f}" cy="{ly - 8:.1f}" r="2.2" fill="#FAF6EC"/>'
            )

    grp = f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.2f})">{trellis}{pot}{"".join(leaves)}</g>'
    return grp, species_name


def render_vine_mechanism_svg(width: int = 232, height: int = 104) -> str:
    """Explanatory diagram: 3 scattered pruned papers weaving into one recognisable Wild Vine."""
    ink = "#161614"
    return (
        f'<svg viewBox="0 0 240 108" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        # Three scattered clipped paper slips (left)
        f'<g transform="translate(8,10)">'
        f'<rect x="0" y="0" width="56" height="24" rx="2" fill="#FFFDF7" stroke="{ink}" stroke-width="2"/>'
        f'<line x1="6" y1="8" x2="36" y2="8" stroke="{ink}" stroke-width="1.6"/>'
        f'<line x1="6" y1="14" x2="48" y2="14" stroke="#8C867A" stroke-width="1.4" stroke-dasharray="3 2"/>'
        f'<text x="28" y="21" text-anchor="middle" font-family="monospace" font-size="6.5" font-weight="700" fill="#C81D25">PRUNED</text>'
        f'</g>'
        f'<g transform="translate(14,42)">'
        f'<rect x="0" y="0" width="56" height="24" rx="2" fill="#FFFDF7" stroke="{ink}" stroke-width="2"/>'
        f'<line x1="6" y1="8" x2="40" y2="8" stroke="{ink}" stroke-width="1.6"/>'
        f'<line x1="6" y1="14" x2="46" y2="14" stroke="#8C867A" stroke-width="1.4" stroke-dasharray="3 2"/>'
        f'<text x="28" y="21" text-anchor="middle" font-family="monospace" font-size="6.5" font-weight="700" fill="#C81D25">TRIMMED</text>'
        f'</g>'
        f'<g transform="translate(8,74)">'
        f'<rect x="0" y="0" width="56" height="24" rx="2" fill="#FFFDF7" stroke="{ink}" stroke-width="2"/>'
        f'<line x1="6" y1="8" x2="34" y2="8" stroke="{ink}" stroke-width="1.6"/>'
        f'<line x1="6" y1="14" x2="48" y2="14" stroke="#8C867A" stroke-width="1.4" stroke-dasharray="3 2"/>'
        f'<text x="28" y="21" text-anchor="middle" font-family="monospace" font-size="6.5" font-weight="700" fill="#C81D25">SOFTENED</text>'
        f'</g>'
        # Dotted tendrils weaving together toward the hanging Wild Vine (center)
        f'<path d="M64,22 C96,22 102,48 134,48" fill="none" stroke="#2D6A4F" stroke-width="2.2" stroke-dasharray="4 3"/>'
        f'<path d="M70,54 L134,54" fill="none" stroke="#2D6A4F" stroke-width="2.2" stroke-dasharray="4 3"/>'
        f'<path d="M64,86 C96,86 102,60 134,60" fill="none" stroke="#2D6A4F" stroke-width="2.2" stroke-dasharray="4 3"/>'
        f'<polygon points="134,48 145,54 134,60" fill="#2D6A4F"/>'
        f'<text x="102" y="34" text-anchor="middle" font-family="monospace" font-size="7.5" font-weight="700" fill="#2D5A3D">SYNTHESIS</text>'
        # Overhead rope + hanging Full-Picture Wild Vine (right)
        f'<line x1="150" y1="10" x2="232" y2="10" stroke="#8C6A3E" stroke-width="4" stroke-linecap="round"/>'
        f'<line x1="191" y1="10" x2="177" y2="30" stroke="#A68A5B" stroke-width="2"/>'
        f'<line x1="191" y1="10" x2="205" y2="30" stroke="#A68A5B" stroke-width="2"/>'
        f'<path d="M174,30 L208,30 L203,48 L179,48 Z" fill="#C97A50" stroke="{ink}" stroke-width="2"/>'
        f'<path d="M180,44 C170,64 184,78 174,94" fill="none" stroke="#2D6A4F" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M191,44 C198,64 186,80 194,98" fill="none" stroke="#2D6A4F" stroke-width="2.6" stroke-linecap="round"/>'
        f'<path d="M202,44 C212,62 198,76 208,92" fill="none" stroke="#2D6A4F" stroke-width="2.6" stroke-linecap="round"/>'
        f'<circle cx="174" cy="66" r="4" fill="#52B788" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="195" cy="70" r="4" fill="#74C69D" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="206" cy="64" r="4" fill="#52B788" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="188" cy="84" r="3.5" fill="#FFD23F" stroke="{ink}" stroke-width="1.3"/>'
        f'<text x="191" y="105" text-anchor="middle" font-family="monospace" font-size="7" font-weight="700" fill="{ink}">FULL PICTURE</text>'
        "</svg>"
    )


def render_vine_cultivar_svg(width: int = 210, height: int = 80) -> str:
    """Explanatory diagram: Wild Vine pruned & trellised into a commercial hardcover monograph."""
    ink = "#161614"
    return (
        f'<svg viewBox="0 0 220 84" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        # Wild cascading vine (left)
        f'<line x1="18" y1="10" x2="72" y2="10" stroke="#8C6A3E" stroke-width="3.2" stroke-linecap="round"/>'
        f'<line x1="45" y1="10" x2="35" y2="26" stroke="#A68A5B" stroke-width="1.8"/>'
        f'<line x1="45" y1="10" x2="55" y2="26" stroke="#A68A5B" stroke-width="1.8"/>'
        f'<path d="M32,26 L58,26 L54,42 L36,42 Z" fill="#C97A50" stroke="{ink}" stroke-width="2"/>'
        f'<path d="M38,40 C30,56 42,64 34,76" fill="none" stroke="#2D6A4F" stroke-width="2.4" stroke-linecap="round"/>'
        f'<path d="M46,40 C54,54 44,66 52,78" fill="none" stroke="#2D6A4F" stroke-width="2.4" stroke-linecap="round"/>'
        f'<circle cx="34" cy="56" r="3.5" fill="#52B788" stroke="{ink}" stroke-width="1.3"/>'
        f'<circle cx="51" cy="60" r="3.5" fill="#74C69D" stroke="{ink}" stroke-width="1.3"/>'
        # Arrow (center)
        f'<path d="M78,46 L122,46" stroke="{ink}" stroke-width="2.4" stroke-dasharray="4 3"/>'
        f'<polygon points="122,40 134,46 122,52" fill="{ink}"/>'
        f'<text x="103" y="36" text-anchor="middle" font-family="monospace" font-size="8" font-weight="700" fill="#2D5A3D">TRELLISED</text>'
        # Polite hardcover monograph with ribbon & price tag (right)
        f'<rect x="148" y="18" width="38" height="54" rx="3" fill="#3D3A4B" stroke="{ink}" stroke-width="2.2"/>'
        f'<rect x="148" y="18" width="8" height="54" rx="2" fill="#2C2A35" stroke="{ink}" stroke-width="2"/>'
        f'<rect x="160" y="28" width="20" height="10" rx="1" fill="#FAF9F5" stroke="{ink}" stroke-width="1.4"/>'
        f'<line x1="163" y1="33" x2="177" y2="33" stroke="{ink}" stroke-width="1.4"/>'
        f'<polygon points="172,72 178,72 178,81 175,78 172,81" fill="#C81D25" stroke="{ink}" stroke-width="1.2"/>'
        f'<rect x="188" y="24" width="28" height="16" rx="2" fill="#FFF3B0" stroke="{ink}" stroke-width="1.8"/>'
        f'<text x="202" y="35" text-anchor="middle" font-family="monospace" font-size="8.5" font-weight="700" fill="{ink}">$$$</text>'
        "</svg>"
    )
