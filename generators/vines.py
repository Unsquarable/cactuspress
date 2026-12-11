"""Parametric Tangela-inspired Procedural SVG Generator for Wild Vines & Vine Cultivars.

Matches `scripts/cactus_gen.py`'s exact bold comic/risograph visual language:
  - 500x470 coordinate frame, 8.5px `#161614` ink outlines, shared `POT_PALETTES`,
    `CACTUS_PALETTES`, `FLOWER_HUES`, and `_random_pot_base(...)`.
  - Combinatorial Vine Model seeded deterministically from the work's OAI ID:
      * Line Geometry: `curvy` (Tangela overlapping loops) | `edgy` (angular zigzag bramble)
      * Tangle Mass:   `tangela_mound` | `staked_tower` | `cascading_snarl`
      * Support/Stake: `none` | `bamboo` | `crooked_branch` | `tripod` | `arched_hoop`
      * Foliage:       `none` | `heart` | `jagged` | `arrow`
      * Thorn Style:   `briar_hook` (curved rose/blackberry) | `spike` (sharp triangle) | `paired` (double stipular)
      * Ornaments:     thorns (scaling with Tangle level 1..4), chunky 5-petal flowers, wild berry clusters
      * Trailing tendrils spilling over the pot rim!
  - Domesticated Vine Cultivar (`generate_hanging_cultivar_group` & `render_vine_cultivar_svg`):
      Glossy white hanging pot on gold chains with a crimson satin ribbon bow and
      ONE polite flowering tendril coming down from the pot.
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

# 6 named Wild Vine archetypes for the Extravaganza showcase & OAI-seeded species assignment:
# (latin_name, common_label, mechanism, line_geo, mass_mode, stake_kind, leaf_style, thorn_style, has_flowers, has_fruits)
VINE_SPECIES: list[tuple[str, str, str, str, str, str, str | None, str, bool, bool]] = [
    ("Convolvulus dispersus", "Tangela Bindweed", "Curvy Mound Twiner", "curvy", "mound", "none", None, "briar_hook", True, False),
    ("Pueraria reticens", "Bamboo Tangela", "Staked Canopy Bine", "curvy", "tower", "bamboo", "heart", "paired", True, False),
    ("Rubus obliquus", "Thorny Bramble", "Edgy Zigzag Climber", "edgy", "edgy", "crooked", "jagged", "briar_hook", False, True),
    ("Vitis fragmentata", "Fruiting Tripod Vine", "Tendril-Bearer", "curvy", "tower", "tripod", "arrow", "spike", False, True),
    ("Passiflora velata", "Hoop Passionvine", "Axillary Tendril", "curvy", "mound", "hoop", "heart", "spike", True, False),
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


# --- Bezier & Polyline point+normal samplers so EVERY thorn, leaf, flower & berry attaches directly to a stem ---

def _cubic_pt(p0, p1, p2, p3, t: float) -> tuple[float, float, float, float]:
    """Return (x, y, nx, ny) point and unit outward normal on a cubic Bezier."""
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


def _vine_tube(path_d: str, fill: str, shade: str, width: float = 22.0) -> str:
    outer_w = width + 15.0
    return (
        f'<path d="{path_d}" fill="none" stroke="{INK}" stroke-width="{outer_w:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{path_d}" fill="none" stroke="{fill}" stroke-width="{width:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
        f'<path d="{path_d}" fill="none" stroke="{shade}" stroke-width="{width * 0.36:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="0.55" '
        f'stroke-dasharray="28 18"/>'
    )


def _briar_thorn(x: float, y: float, nx: float, ny: float, length: float, style: str, level: int) -> str:
    """Render chunky vine thorns anchored right on the stem edge."""
    ang = math.degrees(math.atan2(ny, nx))
    if style == "briar_hook":
        # Curved rose/blackberry hooked prickle
        l = length
        hw = 5.5 + level * 1.4
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">'
            f'<path d="M-2,{-hw:.1f} Q{l*0.55:.1f},{-hw*0.5:.1f} {l:.1f},{hw*0.65:.1f} '
            f'Q{l*0.42:.1f},{hw*0.3:.1f} -2,{hw:.1f} Z" fill="{INK}"/>'
            "</g>"
        )
    if style == "paired":
        # Paired double stipular thorns fanning out at +-26 deg
        out = []
        for sgn in (-1, 1):
            a = math.radians(ang + sgn * 26)
            x2, y2 = x + math.cos(a) * length, y + math.sin(a) * length
            out.append(_thorn_spike(x, y, x2, y2, INK, max(2, level)))
        return "".join(out)
    # Default bold straight thorn spike
    return _thorn_spike(x, y, x + nx * length, y + ny * length, INK, max(2, level))


def _chunky_leaf(x: float, y: float, ang: float, size: float, style: str, fill: str, shade: str) -> str:
    s = size
    if style == "jagged":
        d = (
            f"M0,0 L{s*0.3:.1f},{-s*0.58:.1f} L{s*0.65:.1f},{-s*0.32:.1f} "
            f"L{s*1.25:.1f},0 L{s*0.65:.1f},{s*0.32:.1f} L{s*0.3:.1f},{s*0.58:.1f} Z"
        )
    elif style == "arrow":
        d = (
            f"M0,0 L{-s*0.2:.1f},{-s*0.5:.1f} L{s*0.35:.1f},{-s*0.26:.1f} "
            f"L{s*1.3:.1f},0 L{s*0.35:.1f},{s*0.26:.1f} L{-s*0.2:.1f},{s*0.5:.1f} Z"
        )
    else:
        d = (
            f"M0,0 C{s*0.2:.1f},{-s*0.72:.1f} {s*0.95:.1f},{-s*0.68:.1f} {s*1.32:.1f},0 "
            f"C{s*0.95:.1f},{s*0.68:.1f} {s*0.2:.1f},{s*0.72:.1f} 0,0 Z"
        )
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f})">'
        f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="6.5" stroke-linejoin="round"/>'
        f'<line x1="6" y1="0" x2="{s*0.92:.1f}" y2="0" stroke="{shade}" stroke-width="3.5" stroke-linecap="round"/>'
        "</g>"
    )


def _chunky_berry_cluster(x: float, y: float, col: str, hi: str) -> str:
    pts = [(-13, 0, 12), (11, 2, 12), (-1, 14, 13), (-11, 22, 10), (10, 20, 10)]
    out = []
    for bx, by, r in pts:
        out.append(
            f'<circle cx="{x+bx:.1f}" cy="{y+by:.1f}" r="{r}" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
            f'<circle cx="{x+bx-3:.1f}" cy="{y+by-3:.1f}" r="{r*0.28:.1f}" fill="{hi}" opacity="0.85"/>'
        )
    return "".join(out)


def _chunky_stake(kind: str) -> str:
    wood = "#C9955B"
    wood_hi = "#E3B882"
    if kind == "none":
        return ""
    if kind == "crooked":
        return (
            f'<path d="M-10,165 L-18,-25 L24,-105 L6,-195" fill="none" stroke="{INK}" stroke-width="34" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-10,165 L-18,-25 L24,-105 L6,-195" fill="none" stroke="{wood}" stroke-width="19" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-16,-25 L-92,-76" fill="none" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>'
            f'<path d="M-16,-25 L-92,-76" fill="none" stroke="{wood}" stroke-width="13" stroke-linecap="round"/>'
            f'<path d="M20,-95 L92,-135" fill="none" stroke="{INK}" stroke-width="24" stroke-linecap="round"/>'
            f'<path d="M20,-95 L92,-135" fill="none" stroke="{wood}" stroke-width="12" stroke-linecap="round"/>'
        )
    if kind == "tripod":
        return (
            f'<line x1="-88" y1="158" x2="10" y2="-200" stroke="{INK}" stroke-width="28" stroke-linecap="round"/>'
            f'<line x1="-88" y1="158" x2="10" y2="-200" stroke="{wood}" stroke-width="14" stroke-linecap="round"/>'
            f'<line x1="88" y1="158" x2="-10" y2="-200" stroke="{INK}" stroke-width="28" stroke-linecap="round"/>'
            f'<line x1="88" y1="158" x2="-10" y2="-200" stroke="{wood}" stroke-width="14" stroke-linecap="round"/>'
            f'<rect x="-28" y="-176" width="56" height="20" rx="6" fill="#F2CC8F" stroke="{INK}" stroke-width="6"/>'
        )
    if kind == "hoop":
        return (
            f'<path d="M-104,158 L-104,-68 A104,112 0 0 1 104,-68 L104,158" fill="none" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="M-104,158 L-104,-68 A104,112 0 0 1 104,-68 L104,158" fill="none" stroke="{wood}" stroke-width="16" stroke-linecap="round"/>'
        )
    return (
        f'<g transform="rotate(-3 0 140)">'
        f'<rect x="-15" y="-204" width="30" height="368" rx="10" fill="{wood}" stroke="{INK}" stroke-width="8"/>'
        f'<rect x="-6" y="-194" width="8" height="340" rx="4" fill="{wood_hi}" opacity="0.6"/>'
        f'<line x1="-18" y1="-126" x2="18" y2="-126" stroke="{INK}" stroke-width="7"/>'
        f'<line x1="-18" y1="-34" x2="18" y2="-34" stroke="{INK}" stroke-width="7"/>'
        f'<line x1="-18" y1="58" x2="18" y2="58" stroke="{INK}" stroke-width="7"/>'
        "</g>"
    )


def _build_vine_curves(mass_mode: str, rng: random.Random):
    """Return (back_curves, front_curves, trail_curves, sample_anchors) where every
    anchor (x, y, nx, ny) is computed directly on a vine curve so zero leaves/thorns float."""
    jx = rng.uniform(-10, 10)
    jy = rng.uniform(-8, 8)
    anchors: list[tuple[float, float, float, float]] = []

    if mass_mode == "mound":
        c_back = [
            ((-124, 132), (-178 + jx, 42), (-156, -88 + jy), (-62, -132)),
            ((-62, -132), (22, -172 + jy), (146 + jx, -132), (162, -28)),
            ((162, -28), (174, 56), (138, 118), (112, 138)),
            ((-96, 126), (-166, -12), (-64, -176 + jy), (48, -154)),
            ((48, -154), (146, -134), (176 + jx, -12), (94, 104)),
        ]
        c_front = [
            ((-112, 48), (-62 + jx, -112), (72, -104 + jy), (118, 32)),
            ((118, 32), (142, 102), (-8, 144), (-102, 92)),
            ((-64, -78), (18, -148 + jy), (128, -56), (54, 48)),
            ((-14, 122), (-94, 68), (-68, -64), (26, -62)),
        ]
        c_trails = [
            ((-126, 112), (-176, 144), (-168, 218), (-134, 258)),
            ((-46, 126), (-62, 188), (-26, 238), (-48, 282)),
            ((94, 120), (158, 158), (172, 228), (134, 266)),
            ((142, 84), (194, 122), (188, 196), (164, 228)),
        ]
        for seg in c_back[:4] + c_front[:3] + c_trails[:3]:
            for t in (0.3, 0.7):
                anchors.append(_cubic_pt(*seg, t))
        return ("cubic", c_back, c_front, c_trails, anchors)

    if mass_mode == "edgy":
        p_back = [
            [(-112, 140), (-156 + jx, 44), (-42, -16 + jy), (-138, -102), (14, -158), (98, -92), (152, 22), (88, 136)],
            [(96, 136), (146, 38), (24, -48), (124 + jx, -138), (-34, -186), (-112, -112)],
        ]
        p_front = [
            [(-86, 128), (42, 68), (-118, 8 + jy), (78, -58), (-86, -126), (56, -178)],
            [(-136, 84), (-44, 118), (128, 54), (34, -12), (134, -68)],
        ]
        p_trails = [
            [(-118, 124), (-168, 176), (-136, 232), (-162, 276)],
            [(108, 122), (162, 182), (132, 244), (156, 280)],
            [(16, 136), (-14, 198), (24, 254)],
        ]
        for poly in p_back + p_front + p_trails[:2]:
            for si in range(len(poly) - 1):
                anchors.append(_poly_pt(poly, si, 0.5))
        return ("poly", p_back, p_front, p_trails, anchors)

    # Default staked Tangela tower
    c_back = [
        ((-74, 142), (-152 + jx, 72), (126, 22), (-118, -48 + jy)),
        ((-118, -48 + jy), (-148, -108), (118, -132), (-28, -182)),
        ((82, 138), (148, 54), (-134, -12), (114, -82)),
        ((114, -82), (136, -132), (-96, -156), (36, -194)),
    ]
    c_front = [
        ((-98, 118), (-18, 64), (134, 88), (76, 2)),
        ((76, 2), (26, -74), (-128, -22), (-74, -108)),
        ((-74, -108), (-28, -178), (96, -142), (66, -198)),
        ((42, 136), (-88, 96), (-116, 24), (54, -24)),
    ]
    c_trails = [
        ((-104, 116), (-164, 158), (-154, 234), (-124, 272)),
        ((88, 124), (148, 166), (156, 238), (122, 276)),
        ((-18, 136), (-34, 196), (12, 248), (-14, 288)),
    ]
    for seg in c_back + c_front[:3] + c_trails[:2]:
        for t in (0.35, 0.72):
            anchors.append(_cubic_pt(*seg, t))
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
    """Return (svg_group_markup, species_latin_name) for a Tangela-style entangled Wild Vine
    climbing a stake in a pot, matching `cactus_gen.py`'s exact bold comic/risograph style."""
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

    lvl = max(1, min(4, int(thorn_level or 2)))
    pal_idx = rng.randrange(len(CACTUS_PALETTES))
    body, shade = CACTUS_PALETTES[pal_idx]
    dark = "#1B4332" if pal_idx % 2 == 0 else "#1D3557"
    pot_fill, pot_accent = POT_PALETTES[rng.randrange(len(POT_PALETTES))]
    pot_sh = pot_shape or POT_SHAPES[rng.randrange(len(POT_SHAPES))]
    fl_pair = FLOWER_HUES[rng.randrange(len(FLOWER_HUES))]

    kind, c_back, c_front, c_trails, anchors = _build_vine_curves(mass_mode, rng)
    back_svg = [_vine_tube(_seg_to_path(kind, s), dark if i % 2 == 0 else body, shade, 23) for i, s in enumerate(c_back)]
    front_svg = [_vine_tube(_seg_to_path(kind, s), body if i % 2 == 0 else shade, shade, 21) for i, s in enumerate(c_front)]
    trails_svg = [_vine_tube(_seg_to_path(kind, s), body if i % 2 == 0 else dark, shade, 15) for i, s in enumerate(c_trails)]

    stake_svg = _chunky_stake(stake_kind)
    pot_svg = _random_pot_base(pot_sh, pot_fill, pot_accent, INK)

    # Place thorns, leaves, flowers & wild berries DIRECTLY on sampled vine anchors!
    rng.shuffle(anchors)
    thorns_svg: list[str] = []
    ornaments_svg: list[str] = []

    thorn_count = min(len(anchors), {1: 5, 2: 8, 3: 12, 4: 16}[lvl])
    thorn_len = {1: 18.0, 2: 26.0, 3: 34.0, 4: 44.0}[lvl]
    for idx in range(thorn_count):
        ax, ay, nx, ny = anchors[idx]
        sgn = 1.0 if idx % 2 == 0 else -1.0
        # Anchor at outer edge of the 21px vine tube
        ox, oy = ax + nx * sgn * 10.0, ay + ny * sgn * 10.0
        thorns_svg.append(_briar_thorn(ox, oy, nx * sgn, ny * sgn, thorn_len, thorn_style, lvl))

    if leaf_style:
        n_leaves = min(len(anchors), max(5, int(trail_count or 3) + 3))
        for idx in range(n_leaves):
            ax, ay, nx, ny = anchors[(idx * 2) % len(anchors)]
            sgn = 1.0 if idx % 2 == 0 else -1.0
            ang = math.degrees(math.atan2(ny * sgn, nx * sgn))
            ornaments_svg.append(_chunky_leaf(ax, ay, ang, rng.uniform(34, 44), leaf_style, shade, body))

    if has_flowers:
        for idx in range(min(5, len(anchors))):
            ax, ay, _nx, _ny = anchors[(idx * 3 + 1) % len(anchors)]
            ornaments_svg.append(_flower(ax, ay, rng.uniform(18, 24), fl_pair[0], fl_pair[1], INK))

    if has_fruits:
        berry_cols = [("#7209B7", "#E0AAFF"), ("#C81D25", "#FFCCD5"), ("#1D3557", "#A8DADC")]
        bc, bhi = berry_cols[rng.randrange(len(berry_cols))]
        for idx in range(min(3, len(anchors))):
            ax, ay, _nx, _ny = anchors[(idx * 4 + 2) % len(anchors)]
            ornaments_svg.append(_chunky_berry_cluster(ax, ay, bc, bhi))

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
    glossy white hanging pot with a crimson satin ribbon & ONE polite flowering tendril coming down."""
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
        # Manicured tidy dome
        f'<ellipse cx="-52" cy="-58" rx="52" ry="34" fill="{body}" stroke="{INK}" stroke-width="7.5"/>'
        f'<ellipse cx="52" cy="-58" rx="52" ry="34" fill="{body}" stroke="{INK}" stroke-width="7.5"/>'
        f'<ellipse cx="0" cy="-74" rx="64" ry="40" fill="{shade}" stroke="{INK}" stroke-width="7.5"/>'
        # Glossy white ceramic hanging pot
        f'<path d="M-126,-44 Q-122,96 0,104 Q122,96 126,-44 Z" fill="#FAF9F5" stroke="{INK}" stroke-width="8.5" stroke-linejoin="round"/>'
        f'<rect x="-136" y="-60" width="272" height="24" rx="10" fill="#FFFFFF" stroke="{INK}" stroke-width="8"/>'
        # ONE polite flowering tendril coming down from the pot
        + _vine_tube("M36,-44 C94,-16 86,88 38,144 C-4,194 42,232 16,264", body, shade, 15)
        + _chunky_leaf(74, 24, 18, 36, "heart", shade, body)
        + _chunky_leaf(46, 126, 152, 34, "heart", shade, body)
        + _chunky_leaf(28, 212, 22, 32, "heart", shade, body)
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
        # Chunky Tangela tangled vine in a terracotta pot (right)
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
        # Tangled Wild Vine in terracotta pot (left)
        f'<polygon points="34,76 58,76 62,58 30,58" fill="#D4845A" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M32,58 C18,36 34,16 46,16 C62,16 70,38 58,58" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
        f'<path d="M32,58 C18,36 34,16 46,16 C62,16 70,38 58,58" fill="none" stroke="#2D6A4F" stroke-width="4" stroke-linecap="round"/>'
        f'<path d="M36,56 C52,42 28,30 56,28" fill="none" stroke="#52B788" stroke-width="3" stroke-linecap="round"/>'
        f'<path d="M32,58 C24,66 26,74 30,78" fill="none" stroke="#2D6A4F" stroke-width="2.5" stroke-linecap="round"/>'
        # Arrow (center)
        f'<path d="M76,46 L120,46" stroke="{INK}" stroke-width="2.4" stroke-dasharray="4 3"/>'
        f'<polygon points="120,40 132,46 120,52" fill="{INK}"/>'
        f'<text x="102" y="36" text-anchor="middle" font-family="monospace" font-size="8" font-weight="700" fill="#2D5A3D">PRUNED</text>'
        # Tidy hanging pot with satin ribbon + ONE flowering tendril coming down (right)
        f'<circle cx="164" cy="9" r="3.5" fill="#FFD23F" stroke="{INK}" stroke-width="1.5"/>'
        f'<line x1="164" y1="12" x2="148" y2="34" stroke="#D4AF37" stroke-width="1.8"/>'
        f'<line x1="164" y1="12" x2="180" y2="34" stroke="#D4AF37" stroke-width="1.8"/>'
        f'<ellipse cx="164" cy="34" rx="17" ry="6" fill="#74C69D" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M146,34 Q148,60 164,62 Q180,60 182,34 Z" fill="#FAF9F5" stroke="{INK}" stroke-width="2.2"/>'
        # One flowering tendril coming down from pot
        f'<path d="M170,36 C182,46 178,66 170,79" fill="none" stroke="#2D6A4F" stroke-width="2.6" stroke-linecap="round"/>'
        f'<circle cx="176" cy="56" r="3.5" fill="#FF595E" stroke="{INK}" stroke-width="1.2"/>'
        f'<circle cx="171" cy="76" r="3.5" fill="#FFCA3A" stroke="{INK}" stroke-width="1.2"/>'
        # Crimson satin ribbon & bow
        f'<path d="M148,45 Q164,51 180,45" fill="none" stroke="#C81D25" stroke-width="3.6"/>'
        f'<polygon points="164,48 156,43 156,53" fill="#C81D25" stroke="{INK}" stroke-width="1.4"/>'
        f'<polygon points="164,48 172,43 172,53" fill="#C81D25" stroke="{INK}" stroke-width="1.4"/>'
        f'<circle cx="164" cy="48" r="2.2" fill="#FFD23F" stroke="{INK}" stroke-width="1.2"/>'
        # Price tag
        f'<rect x="188" y="20" width="28" height="16" rx="2" fill="#FFF3B0" stroke="{INK}" stroke-width="1.8"/>'
        f'<text x="202" y="31" text-anchor="middle" font-family="monospace" font-size="8.5" font-weight="700" fill="{INK}">$$$</text>'
        "</svg>"
    )
