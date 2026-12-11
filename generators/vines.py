"""Parametric Tangela-inspired Procedural SVG Generator for Wild Vines & Vine Cultivars.

Matches `scripts/cactus_gen.py`'s clean, bold, simple comic/risograph visual language:
  - 500x470 coordinate frame, 8.5px `#161614` ink outlines, clean flat botanical fills
    (no cluttered inner textures), shared `POT_PALETTES`, `CACTUS_PALETTES`,
    `FLOWER_HUES`, and `_random_pot_base(...)`.
  - **Cutting-driven growth:** The pot stays a consistent table size while the vine
    canopy height, coil count, and trailing tendrils scale directly with `trail_count`
    (3 cuttings = compact young tangle → 5+ = medium → 7+ = tall overflowing tangle).
  - **Thorn-driven edginess:** Anchored briar hooks, spikes, and paired thorns scale
    with the work's Tangle Scale level (1..4).
  - **Domesticated Vine Cultivar:** Glossy white hanging pot with crimson satin ribbon
    and ONE polite flowering tendril coming down.
"""

from __future__ import annotations

import hashlib
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from cactus_gen import (
    CACTUS_PALETTES,
    FLOWER_HUES,
    POT_PALETTES,
    POT_SHAPES,
    _flower,
    _random_pot_base,
    _thorn_spike,
)

INK = "#161614"

# (latin_name, common_label, mechanism, line_geo, mass_mode, stake_kind, leaf_style, thorn_style, has_flowers, has_fruits)
VINE_SPECIES: list[tuple[str, str, str, str, str, str, str | None, str, bool, bool]] = [
    ("Convolvulus dispersus", "Tangela Bindweed", "Curvy Mound Twiner", "curvy", "mound", "none", None, "briar_hook", True, False),
    ("Pueraria reticens", "Bamboo Tangela", "Staked Canopy Bine", "curvy", "tower", "bamboo", "heart", "paired", True, False),
    ("Rubus obliquus", "Thorny Bramble", "Edgy Zigzag Climber", "edgy", "edgy", "crooked", None, "briar_hook", False, True),
    ("Vitis fragmentata", "Fruiting Tripod Vine", "Tendril-Bearer", "curvy", "tower", "tripod", "arrow", "spike", False, True),
    ("Passiflora velata", "Hoop Passionvine", "Axillary Tendril", "curvy", "mound", "hoop", None, "spike", True, False),
    ("Clematis subtexta", "Briar Subtext", "Edgy Petiole Climber", "edgy", "edgy", "bamboo", "jagged", "paired", True, False),
]


def _seed_rng(oai_id: str) -> random.Random:
    digest = hashlib.sha256(oai_id.encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _pick_species(oai_id: str, species_idx: int | None = None):
    if species_idx is not None:
        return VINE_SPECIES[species_idx % len(VINE_SPECIES)]
    rng = _seed_rng(oai_id)
    return VINE_SPECIES[rng.randrange(len(VINE_SPECIES))]


def _cubic_pt(p0, p1, p2, p3, t: float) -> tuple[float, float, float, float]:
    u = 1.0 - t
    x = u**3 * p0[0] + 3 * u**2 * t * p1[0] + 3 * u * t**2 * p2[0] + t**3 * p3[0]
    y = u**3 * p0[1] + 3 * u**2 * t * p1[1] + 3 * u * t**2 * p2[1] + t**3 * p3[1]
    dx = 3 * u**2 * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * t**2 * (p3[0] - p2[0])
    dy = 3 * u**2 * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * t**2 * (p3[1] - p2[1])
    mag = max(1e-3, math.hypot(dx, dy))
    return x, y, -dy / mag, dx / mag


def _poly_pt(pts: list[tuple[float, float]], seg_idx: int, t: float) -> tuple[float, float, float, float]:
    p0, p1 = pts[seg_idx], pts[seg_idx + 1]
    x = p0[0] + (p1[0] - p0[0]) * t
    y = p0[1] + (p1[1] - p0[1]) * t
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]
    mag = max(1e-3, math.hypot(dx, dy))
    return x, y, -dy / mag, dx / mag


def _vine_tube(path_d: str, fill: str, width: float = 24.0) -> str:
    """Clean, flat-filled comic vine tube matching cactus_gen.py's simple 8.5px ink border."""
    outer_w = width + 16.0
    return (
        f'<path d="{path_d}" fill="none" stroke="{INK}" stroke-width="{outer_w:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{path_d}" fill="none" stroke="{fill}" stroke-width="{width:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
    )


def _briar_thorn(x: float, y: float, nx: float, ny: float, length: float, style: str, level: int) -> str:
    ang = math.degrees(math.atan2(ny, nx))
    if style == "briar_hook":
        hw = 5.0 + level * 1.2
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">'
            f'<path d="M-2,{-hw:.1f} Q{length*0.55:.1f},{-hw*0.45:.1f} {length:.1f},{hw*0.6:.1f} '
            f'Q{length*0.42:.1f},{hw*0.25:.1f} -2,{hw:.1f} Z" fill="{INK}"/>'
            "</g>"
        )
    if style == "paired":
        out = []
        for sgn in (-1, 1):
            a = math.radians(ang + sgn * 24)
            out.append(_thorn_spike(x, y, x + math.cos(a) * length, y + math.sin(a) * length, INK, max(2, level)))
        return "".join(out)
    return _thorn_spike(x, y, x + nx * length, y + ny * length, INK, max(2, level))


def _simple_leaf(x: float, y: float, ang: float, size: float, style: str, fill: str) -> str:
    s = size
    if style == "jagged":
        d = f"M0,0 L{s*0.35:.1f},{-s*0.52:.1f} L{s*1.2:.1f},0 L{s*0.35:.1f},{s*0.52:.1f} Z"
    elif style == "arrow":
        d = f"M0,0 L{-s*0.15:.1f},{-s*0.45:.1f} L{s*1.22:.1f},0 L{-s*0.15:.1f},{s*0.45:.1f} Z"
    else:
        d = f"M0,0 C{s*0.25:.1f},{-s*0.65:.1f} {s*0.95:.1f},{-s*0.6:.1f} {s*1.25:.1f},0 C{s*0.95:.1f},{s*0.6:.1f} {s*0.25:.1f},{s*0.65:.1f} 0,0 Z"
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">'
        f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        "</g>"
    )


def _simple_berry_cluster(x: float, y: float, col: str) -> str:
    return "".join(
        f'<circle cx="{x+bx:.1f}" cy="{y+by:.1f}" r="11" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
        for bx, by in ((-10, 0), (10, 0), (0, 14))
    )


def _simple_stake(kind: str, growth: float) -> str:
    """Rustic stake whose height scales cleanly with `growth` (0.68..1.08) from pot rim y=150."""
    wood = "#C9955B"
    top_y = 148.0 - 335.0 * growth
    if kind == "none":
        return ""
    if kind == "crooked":
        mid_y = 148.0 - 165.0 * growth
        return (
            f'<path d="M-8,158 L-16,{mid_y:.1f} L18,{top_y+55:.1f} L4,{top_y:.1f}" fill="none" stroke="{INK}" stroke-width="32" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-8,158 L-16,{mid_y:.1f} L18,{top_y+55:.1f} L4,{top_y:.1f}" fill="none" stroke="{wood}" stroke-width="17" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if kind == "tripod":
        return (
            f'<line x1="-82" y1="154" x2="8" y2="{top_y:.1f}" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>'
            f'<line x1="-82" y1="154" x2="8" y2="{top_y:.1f}" stroke="{wood}" stroke-width="13" stroke-linecap="round"/>'
            f'<line x1="82" y1="154" x2="-8" y2="{top_y:.1f}" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>'
            f'<line x1="82" y1="154" x2="-8" y2="{top_y:.1f}" stroke="{wood}" stroke-width="13" stroke-linecap="round"/>'
        )
    if kind == "hoop":
        arch_y = 148.0 - 210.0 * growth
        rx = 94.0 * (0.86 + 0.16 * growth)
        ry = 102.0 * growth
        return (
            f'<path d="M{-rx:.1f},154 L{-rx:.1f},{arch_y:.1f} A{rx:.1f},{ry:.1f} 0 0 1 {rx:.1f},{arch_y:.1f} L{rx:.1f},154" fill="none" stroke="{INK}" stroke-width="28" stroke-linecap="round"/>'
            f'<path d="M{-rx:.1f},154 L{-rx:.1f},{arch_y:.1f} A{rx:.1f},{ry:.1f} 0 0 1 {rx:.1f},{arch_y:.1f} L{rx:.1f},154" fill="none" stroke="{wood}" stroke-width="14" stroke-linecap="round"/>'
        )
    h = 158.0 - top_y
    return (
        f'<rect x="-14" y="{top_y:.1f}" width="28" height="{h:.1f}" rx="9" fill="{wood}" stroke="{INK}" stroke-width="8"/>'
    )


def _scale_pt(pt: tuple[float, float], g: float) -> tuple[float, float]:
    """Scale vine geometry upward & outward around the pot rim (0, 140) based on cutting count."""
    x, y = pt
    gx = 0.78 + 0.28 * g
    return (x * gx, 140.0 + (y - 140.0) * g)


def _build_vine_curves(mass_mode: str, growth: float, n_cuttings: int, rng: random.Random):
    """Build clean, bold Tangela-style vine loops scaled by `growth` (cutting count)."""
    jx = rng.uniform(-8, 8)
    jy = rng.uniform(-6, 6)
    anchors: list[tuple[float, float, float, float]] = []

    def sp(p):
        return _scale_pt(p, growth)

    if mass_mode == "mound":
        c_back = [
            (sp((-118, 134)), sp((-172 + jx, 38)), sp((-142, -96 + jy)), sp((-42, -134))),
            (sp((-42, -134)), sp((42, -166 + jy)), sp((154 + jx, -112)), sp((148, 22))),
            (sp((148, 22)), sp((146, 86)), sp((124, 122)), sp((104, 138))),
        ]
        c_front = [
            (sp((-104, 62)), sp((-56 + jx, -98)), sp((74, -92 + jy)), sp((112, 46))),
            (sp((-54, 124)), sp((-118, 42)), sp((-48, -62)), sp((44, -52))),
        ]
        if n_cuttings >= 5:
            c_front.append((sp((44, -52)), sp((118, -42)), sp((102, 82)), sp((-12, 118))))
        c_trails = [
            ((-116, 126), (-162, 162), (-154, 224), (-128, 258)),
            ((96, 126), (154, 164), (158, 228), (126, 264)),
            ((-26, 134), (-38, 192), (-10, 236), (-28, 272)),
        ][: (1 if n_cuttings <= 3 else (2 if n_cuttings <= 5 else 3))]
        for seg in c_back + c_front + c_trails:
            anchors.append(_cubic_pt(*seg, 0.35))
            anchors.append(_cubic_pt(*seg, 0.72))
        return ("cubic", c_back, c_front, c_trails, anchors)

    if mass_mode == "edgy":
        p_back = [
            [sp((-106, 138)), sp((-148 + jx, 42)), sp((-38, -22 + jy)), sp((-126, -104)), sp((18, -156)), sp((118, -72)), sp((92, 134))],
        ]
        p_front = [
            [sp((-82, 126)), sp((48, 66)), sp((-108, 6 + jy)), sp((78, -64)), sp((-52, -134)), sp((58, -172))],
        ]
        if n_cuttings >= 5:
            p_back.append([sp((84, 132)), sp((142, 34)), sp((22, -46)), sp((116 + jx, -132))])
        p_trails = [
            [(-112, 128), (-156, 182), (-132, 246)],
            [(102, 126), (150, 186), (126, 252)],
            [(14, 136), (-12, 198), (18, 256)],
        ][: (1 if n_cuttings <= 3 else (2 if n_cuttings <= 5 else 3))]
        for poly in p_back + p_front + p_trails:
            for si in range(len(poly) - 1):
                anchors.append(_poly_pt(poly, si, 0.5))
        return ("poly", p_back, p_front, p_trails, anchors)

    # Staked Tangela tower
    c_back = [
        (sp((-74, 138)), sp((-144 + jx, 64)), sp((122, 18)), sp((-108, -54 + jy))),
        (sp((-108, -54 + jy)), sp((-136, -112)), sp((112, -134)), sp((-24, -182))),
    ]
    c_front = [
        (sp((78, 136)), sp((142, 52)), sp((-126, -14)), sp((106, -86))),
        (sp((-86, 118)), sp((-14, 62)), sp((122, 78)), sp((64, -8))),
    ]
    if n_cuttings >= 5:
        c_front.append((sp((64, -8)), sp((14, -78)), sp((-108, -42)), sp((44, -174))))
    c_trails = [
        ((-100, 124), (-154, 166), (-144, 232), (-118, 268)),
        ((88, 128), (144, 170), (148, 234), (118, 270)),
        ((-18, 136), (-30, 194), (8, 244), (-12, 278)),
    ][: (1 if n_cuttings <= 3 else (2 if n_cuttings <= 5 else 3))]
    for seg in c_back + c_front + c_trails:
        anchors.append(_cubic_pt(*seg, 0.35))
        anchors.append(_cubic_pt(*seg, 0.72))
    return ("cubic", c_back, c_front, c_trails, anchors)


def _seg_to_path(kind: str, item) -> str:
    if kind == "poly":
        return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in item)
    p0, p1, p2, p3 = item
    return f"M{p0[0]:.1f},{p0[1]:.1f} C{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}"


def generate_trellis_vine_group(
    oai_id: str,
    trail_count: int = 3,
    *,
    cx: float = 250.0,
    cy: float = 225.0,
    scale: float = 0.82,
    pot_shape: str | None = None,
    species_idx: int | None = None,
    thorn_level: int = 3,
) -> tuple[str, str]:
    """Return (svg_group_markup, species_latin_name) for a clean, Tangela-style thorny Wild Vine
    whose canopy size scales directly with `trail_count` (number of cuttings)."""
    rng = _seed_rng(oai_id)
    (
        species_name,
        _common,
        _mech,
        _line_geo,
        mass_mode,
        stake_kind,
        leaf_style,
        thorn_style,
        has_flowers,
        has_fruits,
    ) = _pick_species(oai_id, species_idx=species_idx)

    n_cut = max(3, int(trail_count or 3))
    # Growth factor scales vine size smoothly with cuttings: 3->0.66, 4->0.78, 5->0.88, 6->0.96, 8+->1.08
    growth = min(1.08, 0.66 + (n_cut - 3) * 0.10)
    lvl = max(1, min(4, int(thorn_level or 2)))

    pal_idx = rng.randrange(len(CACTUS_PALETTES))
    body, shade = CACTUS_PALETTES[pal_idx]
    pot_fill, pot_accent = POT_PALETTES[rng.randrange(len(POT_PALETTES))]
    pot_sh = pot_shape or POT_SHAPES[rng.randrange(len(POT_SHAPES))]
    fl_pair = FLOWER_HUES[rng.randrange(len(FLOWER_HUES))]

    kind, c_back, c_front, c_trails, anchors = _build_vine_curves(mass_mode, growth, n_cut, rng)
    back_svg = [_vine_tube(_seg_to_path(kind, s), body, 24) for s in c_back]
    front_svg = [_vine_tube(_seg_to_path(kind, s), shade if i % 2 else body, 22) for i, s in enumerate(c_front)]
    trails_svg = [_vine_tube(_seg_to_path(kind, s), body, 16) for s in c_trails]

    stake_svg = _simple_stake(stake_kind, growth)
    pot_svg = _random_pot_base(pot_sh, pot_fill, pot_accent, INK)

    # Keep detail clean & simple (closer to cactus_gen.py!): bold thorns + 1-2 flowers or berries + few leaves
    rng.shuffle(anchors)
    thorns_svg: list[str] = []
    ornaments_svg: list[str] = []

    thorn_count = min(len(anchors), {1: 4, 2: 6, 3: 9, 4: 12}[lvl])
    thorn_len = {1: 16.0, 2: 24.0, 3: 32.0, 4: 40.0}[lvl]
    for idx in range(thorn_count):
        ax, ay, nx, ny = anchors[idx]
        sgn = 1.0 if idx % 2 == 0 else -1.0
        ox, oy = ax + nx * sgn * 10.0, ay + ny * sgn * 10.0
        thorns_svg.append(_briar_thorn(ox, oy, nx * sgn, ny * sgn, thorn_len, thorn_style, lvl))

    if leaf_style:
        for idx in range(min(3, len(anchors))):
            ax, ay, nx, ny = anchors[(idx * 2) % len(anchors)]
            sgn = 1.0 if idx % 2 == 0 else -1.0
            ang = math.degrees(math.atan2(ny * sgn, nx * sgn))
            ornaments_svg.append(_simple_leaf(ax, ay, ang, 34.0, leaf_style, shade))

    if has_flowers:
        # 2 simple bold cactus-style flowers (matching barrel/pincushion simplicity!)
        for idx in range(min(2, len(anchors))):
            ax, ay, _nx, _ny = anchors[(idx * 3 + 1) % len(anchors)]
            ornaments_svg.append(_flower(ax, ay, 21.0, fl_pair[0], fl_pair[1], INK))
    elif has_fruits:
        bc = rng.choice(["#7209B7", "#C81D25"])
        for idx in range(min(2, len(anchors))):
            ax, ay, _nx, _ny = anchors[(idx * 3 + 1) % len(anchors)]
            ornaments_svg.append(_simple_berry_cluster(ax, ay, bc))

    grp = (
        f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.2f})">'
        f'{"".join(back_svg)}'
        f'{stake_svg}'
        f'{pot_svg}'
        f'{"".join(front_svg)}'
        f'{"".join(trails_svg)}'
        f'{"".join(thorns_svg)}'
        f'{"".join(ornaments_svg)}'
        "</g>"
    )
    return grp, species_name


def generate_hanging_cultivar_group(
    oai_id: str,
    *,
    cx: float = 250.0,
    cy: float = 225.0,
    scale: float = 0.84,
) -> tuple[str, str]:
    """Return (svg_group_markup, species_latin_name) for a DOMESTICATED Vine Cultivar:
    glossy white hanging pot with crimson satin ribbon & ONE polite flowering tendril coming down."""
    species_name = _pick_species(oai_id)[0]
    fl_pair = FLOWER_HUES[1]
    body, shade = "#40916C", "#74C69D"
    markup = (
        f'<circle cx="0" cy="-196" r="14" fill="#FFD23F" stroke="{INK}" stroke-width="7"/>'
        f'<line x1="0" y1="-182" x2="-112" y2="-44" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
        f'<line x1="0" y1="-182" x2="-112" y2="-44" stroke="#E9C46A" stroke-width="5.5" stroke-dasharray="10 6"/>'
        f'<line x1="0" y1="-182" x2="112" y2="-44" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
        f'<line x1="0" y1="-182" x2="112" y2="-44" stroke="#E9C46A" stroke-width="5.5" stroke-dasharray="10 6"/>'
        f'<line x1="0" y1="-182" x2="0" y2="-44" stroke="{INK}" stroke-width="9" stroke-linecap="round"/>'
        f'<line x1="0" y1="-182" x2="0" y2="-44" stroke="#E9C46A" stroke-width="4.5" stroke-dasharray="10 6"/>'
        f'<ellipse cx="-52" cy="-58" rx="52" ry="34" fill="{body}" stroke="{INK}" stroke-width="7.5"/>'
        f'<ellipse cx="52" cy="-58" rx="52" ry="34" fill="{body}" stroke="{INK}" stroke-width="7.5"/>'
        f'<ellipse cx="0" cy="-74" rx="64" ry="40" fill="{shade}" stroke="{INK}" stroke-width="7.5"/>'
        f'<path d="M-126,-44 Q-122,96 0,104 Q122,96 126,-44 Z" fill="#FAF9F5" stroke="{INK}" stroke-width="8.5" stroke-linejoin="round"/>'
        f'<rect x="-136" y="-60" width="272" height="24" rx="10" fill="#FFFFFF" stroke="{INK}" stroke-width="8"/>'
        # ONE polite flowering tendril coming down from the pot
        + _vine_tube("M36,-44 C94,-16 86,88 38,144 C-4,194 42,232 16,264", body, 15)
        + _simple_leaf(74, 24, 18, 34, "heart", shade)
        + _simple_leaf(46, 126, 152, 32, "heart", shade)
        + _flower(78, 72, 22, fl_pair[0], fl_pair[1], INK)
        + _flower(24, 174, 21, "#FFCA3A", "#C81D25", INK)
        + _flower(16, 260, 20, fl_pair[0], fl_pair[1], INK)
        # Crimson satin ribbon & bow
        + f'<path d="M-118,8 Q0,34 118,8 L114,34 Q0,60 -114,34 Z" fill="#C81D25" stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        + f'<polygon points="0,34 -52,6 -52,62" fill="#C81D25" stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        + f'<polygon points="0,34 52,6 52,62" fill="#C81D25" stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        + f'<circle cx="0" cy="34" r="14" fill="#FFD23F" stroke="{INK}" stroke-width="6"/>'
    )
    grp = f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.2f})">{markup}</g>'
    return grp, species_name


def render_vine_mechanism_svg(width: int = 232, height: int = 104) -> str:
    """Explanatory diagram: 3 scattered pruned papers weaving into one Tangela-style Wild Vine."""
    return (
        f'<svg viewBox="0 0 240 108" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        f'<g transform="translate(8,10)">'
        f'<rect x="0" y="0" width="56" height="24" rx="2" fill="#FFFDF7" stroke="{INK}" stroke-width="2"/>'
        f'<line x1="6" y1="8" x2="36" y2="8" stroke="{INK}" stroke-width="1.6"/>'
        f'<line x1="6" y1="14" x2="48" y2="14" stroke="#8C867A" stroke-width="1.4" stroke-dasharray="3 2"/>'
        f'<text x="28" y="21" text-anchor="middle" font-family="monospace" font-size="6.5" font-weight="700" fill="#C81D25">PRUNED</text>'
        f'</g>'
        f'<g transform="translate(14,42)">'
        f'<rect x="0" y="0" width="56" height="24" rx="2" fill="#FFFDF7" stroke="{INK}" stroke-width="2"/>'
        f'<line x1="6" y1="8" x2="40" y2="8" stroke="{INK}" stroke-width="1.6"/>'
        f'<line x1="6" y1="14" x2="46" y2="14" stroke="#8C867A" stroke-width="1.4" stroke-dasharray="3 2"/>'
        f'<text x="28" y="21" text-anchor="middle" font-family="monospace" font-size="6.5" font-weight="700" fill="#C81D25">TRIMMED</text>'
        f'</g>'
        f'<g transform="translate(8,74)">'
        f'<rect x="0" y="0" width="56" height="24" rx="2" fill="#FFFDF7" stroke="{INK}" stroke-width="2"/>'
        f'<line x1="6" y1="8" x2="34" y2="8" stroke="{INK}" stroke-width="1.6"/>'
        f'<line x1="6" y1="14" x2="48" y2="14" stroke="#8C867A" stroke-width="1.4" stroke-dasharray="3 2"/>'
        f'<text x="28" y="21" text-anchor="middle" font-family="monospace" font-size="6.5" font-weight="700" fill="#C81D25">SOFTENED</text>'
        f'</g>'
        f'<path d="M64,22 C96,22 102,48 134,48" fill="none" stroke="#2D6A4F" stroke-width="2.2" stroke-dasharray="4 3"/>'
        f'<path d="M70,54 L134,54" fill="none" stroke="#2D6A4F" stroke-width="2.2" stroke-dasharray="4 3"/>'
        f'<path d="M64,86 C96,86 102,60 134,60" fill="none" stroke="#2D6A4F" stroke-width="2.2" stroke-dasharray="4 3"/>'
        f'<polygon points="134,48 145,54 134,60" fill="#2D6A4F"/>'
        f'<text x="102" y="34" text-anchor="middle" font-family="monospace" font-size="7.5" font-weight="700" fill="#2D5A3D">SYNTHESIS</text>'
        f'<rect x="188" y="14" width="6" height="60" rx="2" fill="#C9955B" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M172,72 L210,72 L204,94 L178,94 Z" fill="#D4845A" stroke="{INK}" stroke-width="2.2"/>'
        f'<rect x="169" y="68" width="44" height="7" rx="2" fill="#E09468" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M174,68 C156,42 172,16 192,16 C214,16 226,44 206,68" fill="none" stroke="{INK}" stroke-width="7.5" stroke-linecap="round"/>'
        f'<path d="M174,68 C156,42 172,16 192,16 C214,16 226,44 206,68" fill="none" stroke="#2D6A4F" stroke-width="4.2" stroke-linecap="round"/>'
        f'<path d="M180,66 C196,48 168,36 202,28 C218,38 186,58 214,84" fill="none" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>'
        f'<path d="M180,66 C196,48 168,36 202,28 C218,38 186,58 214,84" fill="none" stroke="#52B788" stroke-width="3.2" stroke-linecap="round"/>'
        f'<path d="M174,68 C162,76 164,88 170,94" fill="none" stroke="#2D6A4F" stroke-width="2.8" stroke-linecap="round"/>'
        f'<circle cx="192" cy="18" r="4" fill="#FFD23F" stroke="{INK}" stroke-width="1.4"/>'
        f'<text x="191" y="105" text-anchor="middle" font-family="monospace" font-size="7" font-weight="700" fill="{INK}">WILD VINE</text>'
        "</svg>"
    )


def render_vine_cultivar_svg(width: int = 210, height: int = 80) -> str:
    """Explanatory diagram: Tangela Wild Vine pruned into a hanging pot with satin ribbon + 1 flowering tendril."""
    return (
        f'<svg viewBox="0 0 220 84" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        f'<polygon points="34,76 58,76 62,58 30,58" fill="#D4845A" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M32,58 C18,36 34,16 46,16 C62,16 70,38 58,58" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
        f'<path d="M32,58 C18,36 34,16 46,16 C62,16 70,38 58,58" fill="none" stroke="#2D6A4F" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M36,56 C52,42 28,30 56,28" fill="none" stroke="#52B788" stroke-width="3" stroke-linecap="round"/>'
        f'<path d="M32,58 C24,66 26,74 30,78" fill="none" stroke="#2D6A4F" stroke-width="2.5" stroke-linecap="round"/>'
        f'<path d="M76,46 L120,46" stroke="{INK}" stroke-width="2.4" stroke-dasharray="4 3"/>'
        f'<polygon points="120,40 132,46 120,52" fill="{INK}"/>'
        f'<text x="102" y="36" text-anchor="middle" font-family="monospace" font-size="8" font-weight="700" fill="#2D5A3D">PRUNED</text>'
        f'<circle cx="164" cy="9" r="3.5" fill="#FFD23F" stroke="{INK}" stroke-width="1.5"/>'
        f'<line x1="164" y1="12" x2="148" y2="34" stroke="#D4AF37" stroke-width="1.8"/>'
        f'<line x1="164" y1="12" x2="180" y2="34" stroke="#D4AF37" stroke-width="1.8"/>'
        f'<ellipse cx="164" cy="34" rx="17" ry="6" fill="#74C69D" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M146,34 Q148,60 164,62 Q180,60 182,34 Z" fill="#FAF9F5" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M170,36 C182,46 178,66 170,79" fill="none" stroke="#2D6A4F" stroke-width="2.6" stroke-linecap="round"/>'
        f'<circle cx="176" cy="56" r="3.5" fill="#FF595E" stroke="{INK}" stroke-width="1.2"/>'
        f'<circle cx="171" cy="76" r="3.5" fill="#FFCA3A" stroke="{INK}" stroke-width="1.2"/>'
        f'<path d="M148,45 Q164,51 180,45" fill="none" stroke="#C81D25" stroke-width="3.6"/>'
        f'<polygon points="164,48 156,43 156,53" fill="#C81D25" stroke="{INK}" stroke-width="1.4"/>'
        f'<polygon points="164,48 172,43 172,53" fill="#C81D25" stroke="{INK}" stroke-width="1.4"/>'
        f'<circle cx="164" cy="48" r="2.2" fill="#FFD23F" stroke="{INK}" stroke-width="1.2"/>'
        f'<rect x="188" y="20" width="28" height="16" rx="2" fill="#FFF3B0" stroke="{INK}" stroke-width="1.8"/>'
        f'<text x="202" y="31" text-anchor="middle" font-family="monospace" font-size="8.5" font-weight="700" fill="{INK}">$$$</text>'
        "</svg>"
    )
