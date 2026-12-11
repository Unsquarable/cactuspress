"""Deterministic procedural SVG generator for Wild Vines (potted entangled messes
climbing on rustic stakes) and Domesticated Vine Cultivars (tidy hanging pots with
a satin ribbon).

Grounded in the three real botanical climbing mechanisms:
  1. Stem Twiners (Bines): Field Bindweed, Wild Kudzu, Wild Morning Glory
  2. Petiole / Leaf Climbers: Wild Clematis (Old Man's Beard)
  3. Tendril-Bearers: Wild Riverbank Grape, Wild Passionvine

Exports:
  - `VINE_SPECIES`: Metadata tuple list for all 6 procedural Wild Vine species.
  - `generate_trellis_vine_group(...)`: Potted entangled wild vine climbing a rustic
    stake/tripod/hoop in the exact 500x470 coordinate space used by `cactus_gen.py`
    (so Wild Vines sit flush on the Market Table alongside Wild Cacti, and render
    cleanly on Specimen Sheets, Covers, and A5 PDFs).
  - `generate_hanging_cultivar_group(...)`: Tidy domesticated hanging pot with satin
    ribbon (used for Vine Cultivar Memorial Book Polaroids & diagrams).
  - `render_vine_mechanism_svg(...)`: Gazette diagram showing scattered pruned
    cuttings weaving into one tangled Wild Vine climbing a stake.
  - `render_vine_cultivar_svg(...)`: Gazette diagram showing a tangled staked Wild
    Vine pruned into a tidy hanging houseplant with a satin ribbon & price tag.
"""

from __future__ import annotations

import hashlib
import math
import random

# (latin_name, common_label, mechanism, leaf_style, stake_style, stem_col, leaf_col, accent_col, bloom_col)
VINE_SPECIES: list[tuple[str, str, str, str, str, str, str, str, str]] = [
    ("Convolvulus dispersus", "Field Bindweed", "Stem Twiner", "arrow", "bamboo_lean", "#2D6A4F", "#52B788", "#95D5B2", "#F4A2C1"),
    ("Pueraria reticens", "Wild Kudzu", "Canopy Bine", "trilobe", "tripod", "#1B4332", "#40916C", "#74C69D", "#B565A7"),
    ("Ipomoea obliqua", "Wild Morning Glory", "Circumnutating Bine", "heart", "notched_stake", "#2F5233", "#4F772D", "#90A955", "#5E60CE"),
    ("Clematis subtexta", "Old Man's Beard", "Petiole Climber", "oval_tuft", "cross_stake", "#3A5A40", "#588157", "#DAD7CD", "#FAF0CA"),
    ("Vitis fragmentata", "Riverbank Wild Grape", "Tendril-Bearer", "grape", "ladder_trellis", "#3F2E21", "#386641", "#6A994E", "#5A189A"),
    ("Passiflora velata", "Wild Passionvine", "Axillary Tendril", "passion", "bamboo_hoop", "#264653", "#2A9D8F", "#80ED99", "#C81D25"),
]


def _seed_rng(oai_id: str) -> random.Random:
    digest = hashlib.sha256(oai_id.encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _pick_species(oai_id: str, species_idx: int | None = None) -> tuple[str, str, str, str, str, str, str, str, str]:
    if species_idx is not None:
        return VINE_SPECIES[species_idx % len(VINE_SPECIES)]
    rng = _seed_rng(oai_id)
    return VINE_SPECIES[rng.randrange(len(VINE_SPECIES))]


def _wild_leaf_svg(
    x: float,
    y: float,
    angle_deg: float,
    size: float,
    style: str,
    fill: str,
    accent: str,
    stroke: str,
) -> str:
    s = size
    if style == "arrow":
        # Hastate / arrowhead bindweed leaf
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
            f'<path d="M0,0 L{-s*0.25:.1f},{-s*0.58:.1f} L{s*0.25:.1f},{-s*0.32:.1f} L{s*1.38:.1f},0 '
            f'L{s*0.25:.1f},{s*0.32:.1f} L{-s*0.25:.1f},{s*0.58:.1f} Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="2" stroke-linejoin="round"/>'
            f'<line x1="0" y1="0" x2="{s*1.08:.1f}" y2="0" stroke="{accent}" stroke-width="1.3"/>'
            "</g>"
        )
    if style in ("trilobe", "passion"):
        # Broad 3-lobed kudzu / passionflower leaf
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
            f'<path d="M0,0 C{s*0.2:.1f},{-s*0.75:.1f} {s*0.85:.1f},{-s*0.7:.1f} {s*0.78:.1f},{-s*0.22:.1f} '
            f'C{s*1.1:.1f},{-s*0.32:.1f} {s*1.48:.1f},{-s*0.1:.1f} {s*1.48:.1f},0 '
            f'C{s*1.48:.1f},{s*0.1:.1f} {s*1.1:.1f},{s*0.32:.1f} {s*0.78:.1f},{s*0.22:.1f} '
            f'C{s*0.85:.1f},{s*0.7:.1f} {s*0.2:.1f},{s*0.75:.1f} 0,0 Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="2" stroke-linejoin="round"/>'
            f'<line x1="2" y1="0" x2="{s*1.15:.1f}" y2="0" stroke="{accent}" stroke-width="1.3"/>'
            "</g>"
        )
    if style == "grape":
        # Jagged 5-point wild riverbank grape leaf
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
            f'<path d="M0,0 L{s*0.25:.1f},{-s*0.62:.1f} L{s*0.58:.1f},{-s*0.38:.1f} L{s*0.88:.1f},{-s*0.58:.1f} '
            f'L{s*1.02:.1f},{-s*0.22:.1f} L{s*1.42:.1f},0 L{s*1.02:.1f},{s*0.22:.1f} L{s*0.88:.1f},{s*0.58:.1f} '
            f'L{s*0.58:.1f},{s*0.38:.1f} L{s*0.25:.1f},{s*0.62:.1f} Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="2" stroke-linejoin="round"/>'
            f'<line x1="2" y1="0" x2="{s*1.12:.1f}" y2="0" stroke="{accent}" stroke-width="1.2"/>'
            "</g>"
        )
    if style == "heart":
        # Morning glory heart leaf
        return (
            f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
            f'<path d="M0,0 C{-s*0.15:.1f},{-s*0.65:.1f} {s*0.85:.1f},{-s*0.75:.1f} {s*1.38:.1f},0 '
            f'C{s*0.85:.1f},{s*0.75:.1f} {-s*0.15:.1f},{s*0.65:.1f} 0,0 Z" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
            f'<line x1="2" y1="0" x2="{s*1.05:.1f}" y2="0" stroke="{accent}" stroke-width="1.3"/>'
            "</g>"
        )
    # Default oval_tuft (Clematis)
    return (
        f'<g transform="translate({x:.1f},{y:.1f}) rotate({angle_deg:.1f})">'
        f'<ellipse cx="{s*0.65:.1f}" cy="0" rx="{s*0.65:.1f}" ry="{s*0.36:.1f}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>'
        f'<line x1="3" y1="0" x2="{s*1.1:.1f}" y2="0" stroke="{accent}" stroke-width="1.2"/>'
        "</g>"
    )


def _bloom_svg(x: float, y: float, style: str, bloom_col: str, accent: str, ink: str) -> str:
    if style in ("arrow", "heart"):
        # Funnel/trumpet blossom (bindweed / morning glory)
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<polygon points="0,0 -11,-12 11,-12" fill="{bloom_col}" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/>'
            f'<ellipse cx="0" cy="-12" rx="11" ry="4.5" fill="{bloom_col}" stroke="{ink}" stroke-width="2"/>'
            f'<circle cx="0" cy="-11" r="2.6" fill="#FFD23F"/>'
            "</g>"
        )
    if style == "grape":
        # Tight wild grape berry cluster
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle cx="-5" cy="2" r="4.5" fill="{bloom_col}" stroke="{ink}" stroke-width="1.6"/>'
            f'<circle cx="4" cy="2" r="4.5" fill="{bloom_col}" stroke="{ink}" stroke-width="1.6"/>'
            f'<circle cx="0" cy="9" r="4.5" fill="{bloom_col}" stroke="{ink}" stroke-width="1.6"/>'
            f'<circle cx="-2" cy="15" r="3.8" fill="{bloom_col}" stroke="{ink}" stroke-width="1.5"/>'
            "</g>"
        )
    if style == "passion":
        # Dramatic ringed passionflower
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle cx="0" cy="0" r="11" fill="#FAF6EC" stroke="{ink}" stroke-width="2"/>'
            f'<circle cx="0" cy="0" r="7" fill="none" stroke="{bloom_col}" stroke-width="2.6" stroke-dasharray="3 2"/>'
            f'<circle cx="0" cy="0" r="3.5" fill="#FFD23F" stroke="{ink}" stroke-width="1.4"/>'
            "</g>"
        )
    if style == "oval_tuft":
        # Feathery clematis seed tuft / star bloom
        return (
            f'<g transform="translate({x:.1f},{y:.1f})">'
            f'<circle cx="0" cy="0" r="8.5" fill="{bloom_col}" stroke="{ink}" stroke-width="1.8" stroke-dasharray="3 2"/>'
            f'<circle cx="0" cy="0" r="3.5" fill="#FFD23F" stroke="{ink}" stroke-width="1.4"/>'
            "</g>"
        )
    # Default wild cluster blossom (Kudzu)
    return (
        f'<g transform="translate({x:.1f},{y:.1f})">'
        f'<circle cx="-5" cy="-4" r="5" fill="{bloom_col}" stroke="{ink}" stroke-width="1.8"/>'
        f'<circle cx="5" cy="-4" r="5" fill="{bloom_col}" stroke="{ink}" stroke-width="1.8"/>'
        f'<circle cx="0" cy="-10" r="5" fill="{bloom_col}" stroke="{ink}" stroke-width="1.8"/>'
        f'<circle cx="0" cy="-5" r="2.6" fill="#FFD23F"/>'
        "</g>"
    )


def _stake_svg(stake_style: str, ink: str) -> str:
    wood = "#B88450"
    wood_dark = "#8E6238"
    if stake_style == "tripod":
        return (
            f'<g stroke="{ink}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">'
            f'<line x1="-38" y1="88" x2="4" y2="-138" stroke="{wood_dark}" stroke-width="10"/>'
            f'<line x1="-38" y1="88" x2="4" y2="-138" stroke="{wood}" stroke-width="5.5"/>'
            f'<line x1="38" y1="88" x2="-4" y2="-138" stroke="{wood_dark}" stroke-width="10"/>'
            f'<line x1="38" y1="88" x2="-4" y2="-138" stroke="{wood}" stroke-width="5.5"/>'
            f'<line x1="0" y1="88" x2="0" y2="-142" stroke="{wood_dark}" stroke-width="10"/>'
            f'<line x1="0" y1="88" x2="0" y2="-142" stroke="{wood}" stroke-width="5.5"/>'
            # Twine lashing at apex
            f'<rect x="-12" y="-128" width="24" height="10" rx="3" fill="#E6D3A7" stroke="{ink}" stroke-width="2.2"/>'
            "</g>"
        )
    if stake_style == "bamboo_hoop":
        return (
            f'<g stroke="{ink}" stroke-width="2.8" fill="none">'
            f'<path d="M-46,86 L-46,-68 A46,56 0 0 1 46,-68 L46,86" stroke="{ink}" stroke-width="12"/>'
            f'<path d="M-46,86 L-46,-68 A46,56 0 0 1 46,-68 L46,86" stroke="{wood}" stroke-width="6.5"/>'
            f'<line x1="-46" y1="-26" x2="46" y2="-26" stroke="{ink}" stroke-width="6"/>'
            f'<line x1="-46" y1="-26" x2="46" y2="-26" stroke="{wood}" stroke-width="2.5"/>'
            "</g>"
        )
    if stake_style == "ladder_trellis":
        return (
            f'<g stroke="{ink}" stroke-width="2.6">'
            f'<rect x="-32" y="-134" width="10" height="222" rx="2" fill="{wood}"/>'
            f'<rect x="22" y="-134" width="10" height="222" rx="2" fill="{wood}"/>'
            f'<rect x="-42" y="-106" width="84" height="8" rx="2" fill="{wood}"/>'
            f'<rect x="-42" y="-58" width="84" height="8" rx="2" fill="{wood}"/>'
            f'<rect x="-42" y="-10" width="84" height="8" rx="2" fill="{wood}"/>'
            f'<rect x="-42" y="38" width="84" height="8" rx="2" fill="{wood}"/>'
            "</g>"
        )
    if stake_style == "cross_stake":
        return (
            f'<g stroke="{ink}" stroke-width="2.8">'
            f'<rect x="-7" y="-140" width="14" height="228" rx="3" fill="{wood}"/>'
            f'<rect x="-52" y="-92" width="104" height="10" rx="3" transform="rotate(-7 0 -87)" fill="{wood}"/>'
            f'<rect x="-46" y="-26" width="92" height="10" rx="3" transform="rotate(6 0 -21)" fill="{wood}"/>'
            "</g>"
        )
    if stake_style == "notched_stake":
        return (
            f'<g stroke="{ink}" stroke-width="2.8">'
            f'<path d="M-8,88 L-6,-142 L6,-136 L9,88 Z" fill="{wood}"/>'
            f'<path d="M5,-72 L38,-96 L42,-88 L7,-62 Z" fill="{wood}"/>'
            f'<path d="M-6,-22 L-38,-44 L-42,-36 L-7,-12 Z" fill="{wood}"/>'
            "</g>"
        )
    # Default bamboo_lean (leaning rustic bamboo pole with nodes)
    return (
        f'<g transform="rotate(-4 0 80)" stroke="{ink}" stroke-width="2.8">'
        f'<rect x="-7" y="-140" width="14" height="228" rx="4" fill="#C9A25B"/>'
        f'<line x1="-9" y1="-98" x2="9" y2="-98" stroke="{ink}" stroke-width="3"/>'
        f'<line x1="-9" y1="-44" x2="9" y2="-44" stroke="{ink}" stroke-width="3"/>'
        f'<line x1="-9" y1="12" x2="9" y2="12" stroke="{ink}" stroke-width="3"/>'
        f'<line x1="-9" y1="58" x2="9" y2="58" stroke="{ink}" stroke-width="3"/>'
        "</g>"
    )


def _table_pot_svg(pot_shape: str | None, ink: str) -> str:
    shape = pot_shape or "terracotta"
    if shape == "striped":
        return (
            f'<path d="M-62,88 L62,88 L48,158 L-48,158 Z" fill="#FAF6EC" stroke="{ink}" stroke-width="3.6"/>'
            f'<line x1="-58" y1="112" x2="58" y2="112" stroke="#1F6F8B" stroke-width="7"/>'
            f'<line x1="-53" y1="134" x2="53" y2="134" stroke="#2D6A4F" stroke-width="5"/>'
            f'<rect x="-70" y="74" width="140" height="17" rx="5" fill="#FAF6EC" stroke="{ink}" stroke-width="3.6"/>'
        )
    if shape == "scalloped":
        return (
            f'<path d="M-62,88 L62,88 L48,158 L-48,158 Z" fill="#C97A50" stroke="{ink}" stroke-width="3.6"/>'
            f'<path d="M-68,84 Q-52,96 -36,84 Q-20,96 -4,84 Q12,96 28,84 Q44,96 68,84 L68,74 L-68,74 Z" '
            f'fill="#D4845A" stroke="{ink}" stroke-width="3.2"/>'
        )
    if shape == "bowl":
        return (
            f'<path d="M-70,84 Q-64,158 0,158 Q64,158 70,84 Z" fill="#D4845A" stroke="{ink}" stroke-width="3.6"/>'
            f'<rect x="-74" y="74" width="148" height="15" rx="6" fill="#E09468" stroke="{ink}" stroke-width="3.4"/>'
        )
    # Default classic terracotta pot matching cactus_gen scale
    return (
        f'<path d="M-62,88 L62,88 L48,158 L-48,158 Z" fill="#C97A50" stroke="{ink}" stroke-width="3.6"/>'
        f'<rect x="-70" y="74" width="140" height="18" rx="5" fill="#D4845A" stroke="{ink}" stroke-width="3.6"/>'
    )


def generate_trellis_vine_group(
    oai_id: str,
    trail_count: int = 3,
    *,
    cx: float = 250.0,
    cy: float = 225.0,
    scale: float = 0.85,
    pot_shape: str | None = None,
    species_idx: int | None = None,
) -> tuple[str, str]:
    """Return (svg_group_markup, species_latin_name) for an entangled Wild Vine climbing
    a rustic stake in a terracotta pot (used on the Market Table, Specimen Sheets,
    Covers, and A5 PDFs)."""
    rng = _seed_rng(oai_id)
    species_name, _common, _mech, leaf_style, stake_style, stem_col, leaf_col, accent_col, bloom_col = _pick_species(
        oai_id, species_idx=species_idx
    )
    ink = "#161614"

    stake = _stake_svg(stake_style, ink)
    pot = _table_pot_svg(pot_shape, ink)
    soil = f'<ellipse cx="0" cy="76" rx="56" ry="9" fill="#4A3728" stroke="{ink}" stroke-width="2.4"/>'

    # Entangled multi-stem climbing mess wrapping around & spilling off the stake!
    n_extra = max(3, min(10, int(trail_count or 3)))
    j1 = rng.uniform(-12, 12)
    j2 = rng.uniform(-12, 12)
    main_vine = (
        f"M-12,76 C{-68 + j1:.1f},44 {66 + j2:.1f},14 {-54 - j1:.1f},-24 "
        f"C{-84 + j2:.1f},-56 {72 - j1:.1f},-78 {-30 + j1:.1f},-116 "
        f"C{-12:.1f},-134 {28 + j2:.1f},-144 {46:.1f},-124"
    )
    cross_vine = (
        f"M16,76 C{76 - j2:.1f},48 {-62 + j1:.1f},8 {58 + j2:.1f},-38 "
        f"C{82 - j1:.1f},-74 {-52 + j2:.1f},-96 {18 - j1:.1f},-132"
    )
    # Wild unruly runaway tendril draping over the pot rim & poking sideways
    runaway_left = f"M-28,68 C-78,52 -96,86 -74,116"
    runaway_right = f"M32,46 C86,28 104,-8 78,-36"

    vines: list[str] = []
    for path_d, sw_ink, sw_col in (
        (main_vine, 8.5, 4.6),
        (cross_vine, 7.2, 3.8),
        (runaway_left, 6.0, 3.0),
        (runaway_right, 5.8, 2.8),
    ):
        vines.append(f'<path d="{path_d}" fill="none" stroke="{ink}" stroke-width="{sw_ink}" stroke-linecap="round"/>')
        vines.append(f'<path d="{path_d}" fill="none" stroke="{stem_col}" stroke-width="{sw_col}" stroke-linecap="round"/>')

    # Curly spring tendrils grabbing air & stake
    tendril_pts = [(-56, -22, -1), (60, -40, 1), (-46, -86, -1), (42, -112, 1), (-74, 114, -1), (78, -36, 1)]
    for tx, ty, dr in tendril_pts[: min(len(tendril_pts), 3 + n_extra // 2)]:
        vines.append(
            f'<path d="M{tx:.1f},{ty:.1f} c{dr*14},-8 {dr*4},-22 {dr*16},-18 c{dr*8},3 {dr*2},14 {dr*12},8" '
            f'fill="none" stroke="{stem_col}" stroke-width="2.4" stroke-linecap="round"/>'
        )

    # Dense unruly foliage nodes scaling with trail_count
    anchor_pts = [
        (-46, 48, 152),
        (44, 34, 24),
        (-54, 4, 168),
        (54, -14, 12),
        (-58, -46, 156),
        (56, -64, 22),
        (-42, -92, 148),
        (36, -108, 18),
        (-16, -124, 162),
        (28, -132, -12),
        (-74, 78, 132),
        (78, 8, -18),
    ]
    n_leaves = max(7, min(len(anchor_pts), n_extra + 5))
    for idx in range(n_leaves):
        lx, ly, ang = anchor_pts[idx]
        lsize = rng.uniform(17.5, 23.0)
        vines.append(_wild_leaf_svg(lx, ly, ang + rng.uniform(-14, 14), lsize, leaf_style, leaf_col, accent_col, ink))
        if idx % 3 == 1:
            bx = lx + (14 if ang < 90 else -14)
            by = ly - 10
            vines.append(_bloom_svg(bx, by, leaf_style, bloom_col, accent_col, ink))

    grp = f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.2f})">{stake}{soil}{pot}{"".join(vines)}</g>'
    return grp, species_name


def generate_hanging_cultivar_group(
    oai_id: str,
    *,
    cx: float = 250.0,
    cy: float = 225.0,
    scale: float = 0.85,
) -> tuple[str, str]:
    """Return (svg_group_markup, species_latin_name) for a DOMESTICATED Vine Cultivar:
    pruned tidy, tucked into a glossy white hanging pot with a crimson satin ribbon."""
    species_name, _common, _mech, _ls, _ss, _sc, leaf_col, accent_col, _bc = _pick_species(oai_id)
    ink = "#161614"
    markup = (
        # Gold hanging chains meeting at a brass ring
        f'<circle cx="0" cy="-126" r="9" fill="#FFD23F" stroke="{ink}" stroke-width="2.8"/>'
        f'<line x1="0" y1="-117" x2="-52" y2="-28" stroke="#D4AF37" stroke-width="4" stroke-dasharray="6 3"/>'
        f'<line x1="0" y1="-117" x2="52" y2="-28" stroke="#D4AF37" stroke-width="4" stroke-dasharray="6 3"/>'
        f'<line x1="0" y1="-117" x2="0" y2="-28" stroke="#D4AF37" stroke-width="3" stroke-dasharray="6 3"/>'
        # Neatly trimmed symmetrical hanging foliage
        f'<ellipse cx="0" cy="-30" rx="52" ry="16" fill="{leaf_col}" stroke="{ink}" stroke-width="2.8"/>'
        f'<path d="M-38,-22 Q-46,34 -34,68" fill="none" stroke="{leaf_col}" stroke-width="6" stroke-linecap="round"/>'
        f'<path d="M0,-18 Q4,42 0,80" fill="none" stroke="{leaf_col}" stroke-width="6" stroke-linecap="round"/>'
        f'<path d="M38,-22 Q46,34 34,68" fill="none" stroke="{leaf_col}" stroke-width="6" stroke-linecap="round"/>'
        f'<circle cx="-38" cy="36" r="8" fill="{accent_col}" stroke="{ink}" stroke-width="2"/>'
        f'<circle cx="0" cy="48" r="8" fill="{accent_col}" stroke="{ink}" stroke-width="2"/>'
        f'<circle cx="38" cy="36" r="8" fill="{accent_col}" stroke="{ink}" stroke-width="2"/>'
        # Glossy white ceramic hanging pot
        f'<path d="M-56,-28 Q-54,48 0,52 Q54,48 56,-28 Z" fill="#FAF9F5" stroke="{ink}" stroke-width="3.5"/>'
        f'<rect x="-60" y="-34" width="120" height="12" rx="5" fill="#FFFFFF" stroke="{ink}" stroke-width="3.2"/>'
        # Nice crimson satin ribbon & bow around the hanging pot
        f'<path d="M-54,2 Q0,14 54,2 L52,15 Q0,27 -52,15 Z" fill="#C81D25" stroke="{ink}" stroke-width="2.4"/>'
        f'<polygon points="0,12 -22,-2 -22,26" fill="#C81D25" stroke="{ink}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<polygon points="0,12 22,-2 22,26" fill="#C81D25" stroke="{ink}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="12" r="6" fill="#FFD23F" stroke="{ink}" stroke-width="2.2"/>'
    )
    grp = f'<g transform="translate({cx:.1f},{cy:.1f}) scale({scale:.2f})">{markup}</g>'
    return grp, species_name


def render_vine_mechanism_svg(width: int = 232, height: int = 104) -> str:
    """Explanatory diagram: 3 scattered pruned papers weaving into one tangled Wild Vine on a stake."""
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
        # Dotted tendrils weaving together toward the staked Wild Vine (center)
        f'<path d="M64,22 C96,22 102,48 134,48" fill="none" stroke="#2D6A4F" stroke-width="2.2" stroke-dasharray="4 3"/>'
        f'<path d="M70,54 L134,54" fill="none" stroke="#2D6A4F" stroke-width="2.2" stroke-dasharray="4 3"/>'
        f'<path d="M64,86 C96,86 102,60 134,60" fill="none" stroke="#2D6A4F" stroke-width="2.2" stroke-dasharray="4 3"/>'
        f'<polygon points="134,48 145,54 134,60" fill="#2D6A4F"/>'
        f'<text x="102" y="34" text-anchor="middle" font-family="monospace" font-size="7.5" font-weight="700" fill="#2D5A3D">SYNTHESIS</text>'
        # Potted entangled Wild Vine climbing a rustic stake (right)
        f'<rect x="188" y="14" width="6" height="62" rx="2" fill="#B88450" stroke="{ink}" stroke-width="1.8"/>'
        f'<path d="M174,74 L208,74 L203,94 L179,94 Z" fill="#C97A50" stroke="{ink}" stroke-width="2"/>'
        f'<rect x="171" y="70" width="40" height="6" rx="2" fill="#D4845A" stroke="{ink}" stroke-width="1.8"/>'
        f'<path d="M188,70 C166,56 214,44 172,30 C168,18 212,18 198,10" fill="none" stroke="#2D6A4F" stroke-width="3" stroke-linecap="round"/>'
        f'<path d="M196,70 C216,58 172,42 208,26" fill="none" stroke="#40916C" stroke-width="2.2" stroke-linecap="round"/>'
        f'<circle cx="174" cy="48" r="4" fill="#52B788" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="207" cy="38" r="4" fill="#74C69D" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="176" cy="24" r="4" fill="#52B788" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="198" cy="14" r="3.6" fill="#FFD23F" stroke="{ink}" stroke-width="1.3"/>'
        f'<text x="191" y="105" text-anchor="middle" font-family="monospace" font-size="7" font-weight="700" fill="{ink}">WILD VINE</text>'
        "</svg>"
    )


def render_vine_cultivar_svg(width: int = 210, height: int = 80) -> str:
    """Explanatory diagram: Tangled staked Wild Vine pruned into a tidy hanging pot with a satin ribbon."""
    ink = "#161614"
    return (
        f'<svg viewBox="0 0 220 84" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">'
        # Tangled Wild Vine on a stake in terracotta pot (left)
        f'<rect x="44" y="12" width="5" height="48" rx="1.5" fill="#B88450" stroke="{ink}" stroke-width="1.6"/>'
        f'<polygon points="34,76 58,76 62,58 30,58" fill="#D4845A" stroke="{ink}" stroke-width="2.2"/>'
        f'<path d="M44,58 C24,46 66,36 30,24 C28,14 62,16 50,10" fill="none" stroke="#2D6A4F" stroke-width="2.8" stroke-linecap="round"/>'
        f'<circle cx="31" cy="42" r="3.8" fill="#52B788" stroke="{ink}" stroke-width="1.3"/>'
        f'<circle cx="59" cy="30" r="3.8" fill="#74C69D" stroke="{ink}" stroke-width="1.3"/>'
        f'<circle cx="34" cy="18" r="3.6" fill="#52B788" stroke="{ink}" stroke-width="1.3"/>'
        # Arrow (center)
        f'<path d="M76,46 L120,46" stroke="{ink}" stroke-width="2.4" stroke-dasharray="4 3"/>'
        f'<polygon points="120,40 132,46 120,52" fill="{ink}"/>'
        f'<text x="102" y="36" text-anchor="middle" font-family="monospace" font-size="8" font-weight="700" fill="#2D5A3D">PRUNED</text>'
        # Tidy domesticated hanging pot with satin ribbon & price tag (right)
        f'<circle cx="164" cy="10" r="3.5" fill="#FFD23F" stroke="{ink}" stroke-width="1.5"/>'
        f'<line x1="164" y1="13" x2="148" y2="38" stroke="#D4AF37" stroke-width="1.8"/>'
        f'<line x1="164" y1="13" x2="180" y2="38" stroke="#D4AF37" stroke-width="1.8"/>'
        f'<ellipse cx="164" cy="38" rx="17" ry="6" fill="#74C69D" stroke="{ink}" stroke-width="1.8"/>'
        f'<path d="M146,38 Q148,68 164,70 Q180,68 182,38 Z" fill="#FAF9F5" stroke="{ink}" stroke-width="2.2"/>'
        # Neat crimson satin ribbon & bow
        f'<path d="M148,50 Q164,56 180,50" fill="none" stroke="#C81D25" stroke-width="3.6"/>'
        f'<polygon points="164,53 156,48 156,58" fill="#C81D25" stroke="{ink}" stroke-width="1.4"/>'
        f'<polygon points="164,53 172,48 172,58" fill="#C81D25" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="164" cy="53" r="2.2" fill="#FFD23F" stroke="{ink}" stroke-width="1.2"/>'
        # Price tag
        f'<rect x="186" y="24" width="28" height="16" rx="2" fill="#FFF3B0" stroke="{ink}" stroke-width="1.8"/>'
        f'<text x="200" y="35" text-anchor="middle" font-family="monospace" font-size="8.5" font-weight="700" fill="{ink}">$$$</text>'
        "</svg>"
    )
