"""Procedural Cactus Botanical Lab Group Portrait & 2x Draggable Magnifier Widget.

Renders `content/horticulturalists.jsonld` into:
  - A scalable early-20th-century archival group portrait outside The Cactus Botanical Lab
    (thorny cactus-ribbed dome, realistic thorny saguaro/opuntia/barrel cacti framing the scene,
    zero numbers, zero dotted lines, zero bench slab, guaranteed non-overlapping staggered rows
    from 3 up to 20+ Horticulturalists).
  - An interactive postcard widget with a true 2x optical zoom magnifying glass (hover/click
    on desktop, press-and-drag on mobile/touch) and conversational photo commentary + Website,
    ORCID, and Google Scholar credentials underneath.
"""

from __future__ import annotations

import html
import json
import math
import re
from typing import Any


def _slugify(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "member"


def _thorny_arch_spikes(cx: float, cy: float, rx: float, ry: float, count: int, length: float, color: str) -> str:
    parts: list[str] = []
    for i in range(count + 1):
        a = math.pi + (math.pi * i) / count
        x1 = cx + math.cos(a) * rx
        y1 = cy + math.sin(a) * ry
        nx, ny = math.cos(a), math.sin(a)
        tx, ty = -ny * 3.4, nx * 3.4
        tip_x = x1 + nx * length
        tip_y = y1 + ny * length
        parts.append(
            f'<polygon points="{x1 - tx:.1f},{y1 - ty:.1f} {tip_x:.1f},{tip_y:.1f} {x1 + tx:.1f},{y1 + ty:.1f}" fill="{color}"/>'
        )
    return "".join(parts)


def _thorns_along_column(x: float, y_top: float, y_bot: float, half_w: float, step: float, spine_len: float, color: str) -> str:
    """Crisp outward thorn pairs along both sides of a cactus column or arm."""
    out: list[str] = []
    y = y_top + 7
    while y < y_bot - 5:
        lx, rx = x - half_w, x + half_w
        out.append(f'<line x1="{lx:.1f}" y1="{y:.1f}" x2="{lx - spine_len:.1f}" y2="{y - 2.5:.1f}" stroke="{color}" stroke-width="1.6" stroke-linecap="round"/>')
        out.append(f'<line x1="{lx:.1f}" y1="{y:.1f}" x2="{lx - spine_len * 0.85:.1f}" y2="{y + 2.2:.1f}" stroke="{color}" stroke-width="1.3" stroke-linecap="round"/>')
        out.append(f'<line x1="{rx:.1f}" y1="{y:.1f}" x2="{rx + spine_len:.1f}" y2="{y - 2.5:.1f}" stroke="{color}" stroke-width="1.6" stroke-linecap="round"/>')
        out.append(f'<line x1="{rx:.1f}" y1="{y:.1f}" x2="{rx + spine_len * 0.85:.1f}" y2="{y + 2.2:.1f}" stroke="{color}" stroke-width="1.3" stroke-linecap="round"/>')
        y += step
    return "".join(out)


def _thorns_around_ellipse(cx: float, cy: float, rx: float, ry: float, count: int, spine_len: float, color: str, start_deg: float = -200, end_deg: float = 20) -> str:
    """Radiating thorn pairs around a prickly-pear pad or barrel cactus."""
    out: list[str] = []
    for i in range(count):
        ang = math.radians(start_deg + (end_deg - start_deg) * (i / max(1, count - 1)))
        px = cx + math.cos(ang) * rx
        py = cy + math.sin(ang) * ry
        nx, ny = math.cos(ang), math.sin(ang)
        out.append(
            f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + nx * spine_len:.1f}" y2="{py + ny * spine_len:.1f}" '
            f'stroke="{color}" stroke-width="1.6" stroke-linecap="round"/>'
        )
        # Secondary fine V-thorn
        ang2 = ang + 0.22
        out.append(
            f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + math.cos(ang2) * spine_len * 0.78:.1f}" y2="{py + math.sin(ang2) * spine_len * 0.78:.1f}" '
            f'stroke="{color}" stroke-width="1.2" stroke-linecap="round"/>'
        )
    return "".join(out)


def _compute_staggered_rows(count: int) -> list[dict[str, Any]]:
    """Compute guaranteed non-overlapping staggered rows for 1..24+ Horticulturalists."""
    if count <= 0:
        return []
    if count == 1:
        return [{"row": "Front Row", "y": 382, "sc": 1.06, "xs": [400.0]}]
    if count == 2:
        return [{"row": "Front Row", "y": 382, "sc": 1.06, "xs": [330.0, 470.0]}]
    if count == 3:
        return [{"row": "Front Row", "y": 382, "sc": 1.04, "xs": [275.0, 400.0, 525.0]}]
    if count <= 6:
        front_n = (count + 1) // 2
        back_n = count - front_n
        span_f = min(380.0, (front_n - 1) * 118.0)
        xs_f = [400.0 - span_f / 2 + i * (span_f / max(1, front_n - 1)) for i in range(front_n)]
        span_b = min(310.0, max(100.0, (back_n - 1) * 112.0))
        xs_b = [400.0] if back_n == 1 else [400.0 - span_b / 2 + i * (span_b / (back_n - 1)) for i in range(back_n)]
        return [
            {"row": "Back Row", "y": 310, "sc": 0.88, "xs": xs_b},
            {"row": "Front Row", "y": 392, "sc": 0.98, "xs": xs_f},
        ]

    # 7..24+ people -> 3 or 4 cleanly staggered rows with safe shoulder spacing
    num_rows = 3 if count <= 14 else 4
    base_per = count // num_rows
    rem = count % num_rows
    # Put slightly more people in wider front/middle rows
    counts = [base_per + (1 if i >= num_rows - rem else 0) for i in range(num_rows)]
    if num_rows == 3:
        specs = [
            ("Upper Steps", 254.0, 0.66, 200.0, 600.0),
            ("Middle Row", 322.0, 0.74, 175.0, 625.0),
            ("Front Row", 398.0, 0.82, 195.0, 605.0),
        ]
    else:
        specs = [
            ("Top Steps", 232.0, 0.56, 210.0, 590.0),
            ("Upper Row", 286.0, 0.62, 180.0, 620.0),
            ("Middle Row", 342.0, 0.68, 170.0, 630.0),
            ("Front Row", 402.0, 0.75, 190.0, 610.0),
        ]
    rows: list[dict[str, Any]] = []
    for idx, n in enumerate(counts):
        label, y, sc, x0, x1 = specs[idx]
        if n <= 1:
            xs = [400.0]
        else:
            # Ensure minimum center-to-center spacing >= 62 * sc (shoulders are ~54 * sc)
            max_span = x1 - x0
            ideal_span = min(max_span, (n - 1) * max(64.0 * sc, max_span / max(1, n - 1)))
            start_x = 400.0 - ideal_span / 2.0
            step = ideal_span / (n - 1)
            xs = [start_x + i * step for i in range(n)]
        rows.append({"row": label, "y": y, "sc": sc, "xs": xs})
    return rows


def _draw_person_svg(person: dict[str, Any], x: float, y: float, sc: float, idx: int) -> str:
    portrait = person.get("cactus:portrait") or {}
    default_coats = ["#2F4F3E", "#4A3C2E", "#6B3830", "#2C4251", "#544834"]
    default_garments = ["academic-toga", "expedition-coat", "poncho"]
    default_hats = ["sombrero", "pith-helmet", "wide-sunhat", "boater", "beret"]
    default_scarves = ["academic-hood", "desert-wrap", "bandana"]

    coat = html.escape(str(portrait.get("coat") or default_coats[idx % len(default_coats)]))
    garment = str(portrait.get("garment") or default_garments[idx % len(default_garments)]).lower()
    hat = str(portrait.get("hat") or default_hats[idx % len(default_hats)]).lower()
    scarf = str(portrait.get("scarf") or default_scarves[idx % len(default_scarves)]).lower()
    glasses = bool(portrait.get("glasses", False))
    beard = str(portrait.get("beard") or "none").lower()
    beard_color = html.escape(str(portrait.get("beardColor") or "#463728"))
    hair = str(portrait.get("hair") or "short").lower()
    hair_color = html.escape(str(portrait.get("hairColor") or "#2A221B"))
    eye_color = html.escape(str(portrait.get("eyeColor") or "#1B241E"))
    height_scale = float(portrait.get("heightScale") or 1.0)
    iron = "#1B241E"
    skin = "#EBD1B0"

    # Garments: Academic Toga/Gown, Andean/Mexican Desert Poncho, or Botanical Expedition Coat
    if garment == "academic-toga":
        body_svg = (
            # Flowing academic gown/toga with draped shoulder fold
            f'<path d="M-29,46 L-25,-22 C-24,-37 -13,-43 0,-43 C13,-43 24,-37 25,-22 L29,46 Z" fill="{coat}" stroke="{iron}" stroke-width="2.1"/>'
            # Pleated gown folds
            f'<path d="M-12,-20 L-16,45 M12,-20 L16,45" stroke="rgba(255,248,230,0.22)" stroke-width="1.4"/>'
            # Diagonal desert-woven ceremonial stole/toga drape (terracotta + gold stripe)
            f'<path d="M-20,-39 L17,45 L26,45 L-8,-42 Z" fill="#C96A3F" stroke="{iron}" stroke-width="1.6"/>'
            f'<path d="M-15,-39 L20,45" stroke="#FFD23F" stroke-width="2" stroke-dasharray="4 3"/>'
            # Crisp white collar underneath
            f'<polygon points="-8,-42 0,-22 8,-42" fill="#FAF6EC" stroke="{iron}" stroke-width="1.3"/>'
        )
    elif garment == "poncho":
        body_svg = (
            # Draped Andean / Mexican woven desert poncho
            f'<path d="M-32,38 L-24,-25 C-22,-38 -11,-43 0,-43 C11,-43 22,-38 24,-25 L32,38 L0,47 Z" fill="{coat}" stroke="{iron}" stroke-width="2.1"/>'
            # Geometric desert serape bands (ochre, sage, cream)
            '<path d="M-27,8 L27,8" stroke="#E8B84B" stroke-width="4.5"/>'
            '<path d="M-29,17 L29,17" stroke="#40916C" stroke-width="4"/>'
            '<path d="M-25,-2 L-17,4 L-9,-2 L-1,4 L7,-2 L15,4 L23,-2" fill="none" stroke="#FAF6EC" stroke-width="1.8"/>'
            # Fringed hem
            f'<g stroke="{iron}" stroke-width="1.2">'
            '<line x1="-26" y1="40" x2="-27" y2="47"/><line x1="-18" y1="42" x2="-19" y2="49"/>'
            '<line x1="-9" y1="44" x2="-9" y2="50"/><line x1="0" y1="47" x2="0" y2="52"/>'
            '<line x1="9" y1="44" x2="9" y2="50"/><line x1="18" y1="42" x2="19" y2="49"/>'
            '<line x1="26" y1="40" x2="27" y2="47"/></g>'
        )
    else:
        # Botanical field-expedition coat with satchel strap & pockets
        body_svg = (
            f'<path d="M-27,46 L-23,-22 C-22,-36 -12,-42 0,-42 C12,-42 22,-36 23,-22 L27,46 Z" fill="{coat}" stroke="{iron}" stroke-width="2.1"/>'
            f'<polygon points="-9,-41 0,-18 9,-41" fill="#FAF6EC" stroke="{iron}" stroke-width="1.4"/>'
            # Leather field-satchel strap across chest
            f'<path d="M-19,-37 L18,45 L24,45 L-13,-39 Z" fill="#8C5328" stroke="{iron}" stroke-width="1.4"/>'
            # Patch pockets
            f'<rect x="-20" y="10" width="12" height="14" rx="1.5" fill="rgba(255,250,235,0.12)" stroke="{iron}" stroke-width="1.3"/>'
            f'<rect x="8" y="10" width="12" height="14" rx="1.5" fill="rgba(255,250,235,0.12)" stroke="{iron}" stroke-width="1.3"/>'
        )

    # Scarves & Academic Hoods
    scarf_svg = ""
    if scarf == "desert-wrap":
        scarf_svg = (
            f'<path d="M-16,-43 Q0,-34 16,-43 L18,-33 Q0,-24 -18,-33 Z" fill="#E8B84B" stroke="{iron}" stroke-width="1.5"/>'
            f'<path d="M-15,-38 Q0,-30 15,-38" stroke="#C81D25" stroke-width="1.8" fill="none"/>'
            f'<path d="M8,-34 L14,4 L4,6 L2,-32 Z" fill="#E8B84B" stroke="{iron}" stroke-width="1.4"/>'
            f'<line x1="6" y1="-2" x2="12" y2="-3" stroke="#C81D25" stroke-width="2"/>'
        )
    elif scarf == "academic-hood":
        scarf_svg = (
            f'<path d="M-19,-42 Q0,-26 19,-42 L15,-31 Q0,-17 -15,-31 Z" fill="#2D5A3D" stroke="{iron}" stroke-width="1.5"/>'
            f'<path d="M-16,-39 Q0,-24 16,-39" stroke="#C81D25" stroke-width="2.4" fill="none"/>'
        )
    elif scarf == "bandana":
        scarf_svg = (
            f'<polygon points="-15,-42 15,-42 0,-21" fill="#C81D25" stroke="{iron}" stroke-width="1.5"/>'
            '<circle cx="-5" cy="-36" r="1.1" fill="#FAF6EC"/><circle cx="5" cy="-36" r="1.1" fill="#FAF6EC"/><circle cx="0" cy="-30" r="1.1" fill="#FAF6EC"/>'
        )

    # Tiny cactus lapel pin on every Horticulturalist
    cactus_pin_svg = (
        '<g transform="translate(-14,-14)">'
        f'<rect x="-2.2" y="-5" width="4.4" height="9" rx="2" fill="#52B788" stroke="{iron}" stroke-width="1"/>'
        f'<path d="M-2.2,-1 L-4.8,-1 L-4.8,-3.5 M2.2,-2 L4.8,-2 L4.8,-4.5" stroke="#52B788" stroke-width="1.6" fill="none" stroke-linecap="round"/>'
        '<circle cx="0" cy="-6" r="1.6" fill="#FFD23F"/>'
        '</g>'
    )

    # Travel & Cactus-Inspired Hats
    hat_svg = ""
    if hat == "sombrero":
        hat_svg = (
            # Wide woven desert sombrero with crimson/sage band & tiny cactus bloom
            f'<ellipse cx="0" cy="-82" rx="33" ry="6.5" fill="#E6CFA0" stroke="{iron}" stroke-width="1.9"/>'
            f'<path d="M-15,-83 C-14,-103 14,-103 15,-83 Z" fill="#EED9AD" stroke="{iron}" stroke-width="1.9"/>'
            f'<path d="M-15,-86 Q0,-82 15,-86" stroke="#C81D25" stroke-width="3.5" fill="none"/>'
            f'<path d="M-15,-89 Q0,-86 15,-89" stroke="#2D5A3D" stroke-width="2" fill="none"/>'
            f'<circle cx="13" cy="-88" r="3.6" fill="#C81D25" stroke="{iron}" stroke-width="1.2"/>'
            '<circle cx="13" cy="-88" r="1.3" fill="#FFD23F"/>'
        )
    elif hat == "pith-helmet":
        hat_svg = (
            # 1910s Botanical Explorer Pith Helmet with sage wrap & cactus crest
            f'<path d="M-25,-81 Q0,-77 25,-81 Q20,-85 16,-85 L-16,-85 Q-20,-85 -25,-81 Z" fill="#EAE0C5" stroke="{iron}" stroke-width="1.7"/>'
            f'<path d="M-18,-83 C-18,-104 18,-104 18,-83 Z" fill="#F2E9D2" stroke="{iron}" stroke-width="1.8"/>'
            f'<rect x="-17.5" y="-88" width="35" height="4.5" fill="#2D5A3D" stroke="{iron}" stroke-width="1.1"/>'
            f'<circle cx="0" cy="-103" r="2.6" fill="#C97A50" stroke="{iron}" stroke-width="1.2"/>'
        )
    elif hat == "wide-sunhat":
        hat_svg = (
            # Dramatic Mediterranean / Andean botanical sunhat with cactus flower & ribbon
            f'<ellipse cx="0" cy="-81" rx="31" ry="7" fill="#DEC491" stroke="{iron}" stroke-width="1.8"/>'
            f'<path d="M-15,-82 C-15,-98 15,-98 15,-82 Z" fill="#E8D2A4" stroke="{iron}" stroke-width="1.8"/>'
            f'<path d="M-15,-84 Q0,-80 15,-84" stroke="#C96A3F" stroke-width="3.4" fill="none"/>'
            f'<circle cx="-13" cy="-86" r="4" fill="#FFD23F" stroke="{iron}" stroke-width="1.2"/>'
            '<circle cx="-13" cy="-86" r="1.5" fill="#C81D25"/>'
            f'<path d="M14,-82 Q22,-70 18,-56" stroke="#C96A3F" stroke-width="2.4" fill="none"/>'
        )
    elif hat == "boater":
        hat_svg = (
            f'<rect x="-23" y="-85" width="46" height="5.5" rx="2" fill="#EFE4C8" stroke="{iron}" stroke-width="1.8"/>'
            f'<rect x="-14" y="-96" width="28" height="12" fill="#EFE4C8" stroke="{iron}" stroke-width="1.8"/>'
            f'<rect x="-14" y="-89" width="28" height="3.5" fill="#2D5A3D"/>'
        )
    elif hat == "bowler":
        hat_svg = (
            f'<ellipse cx="0" cy="-83" rx="22" ry="4.2" fill="#2A241E" stroke="{iron}" stroke-width="1.6"/>'
            f'<path d="M-15,-83 C-15,-102 15,-102 15,-83 Z" fill="#3B332A" stroke="{iron}" stroke-width="1.6"/>'
        )
    elif hat == "cloche":
        hat_svg = (
            f'<path d="M-19,-74 C-19,-98 19,-98 19,-74 Z" fill="#5D3A30" stroke="{iron}" stroke-width="1.6"/>'
            f'<line x1="-18" y1="-77" x2="18" y2="-77" stroke="#E8D7B4" stroke-width="2.5"/>'
        )
    elif hat == "beret":
        hat_svg = f'<ellipse cx="-3" cy="-85" rx="21" ry="8.5" fill="#2D5A3D" stroke="{iron}" stroke-width="1.6"/>'
    elif hat == "flatcap":
        hat_svg = (
            f'<path d="M-18,-81 C-17,-94 17,-94 21,-81 Z" fill="#584938" stroke="{iron}" stroke-width="1.6"/>'
            f'<line x1="-18" y1="-81" x2="24" y2="-79" stroke="{iron}" stroke-width="2"/>'
        )

    # Hair (behind head for long hair, on crown for short/scruffy, smooth highlight for bald)
    hair_back_svg = ""
    hair_front_svg = ""
    if hair in ("long-blonde", "long", "wavy"):
        # Two separate flowing side locks framing the face & resting on shoulders (center neck stays completely clear!)
        hair_back_svg = (
            f'<path d="M-15,-74 C-23,-66 -25,-46 -20,-30 C-17,-24 -12,-27 -13,-34 C-15,-44 -14,-58 -12,-68 Z" '
            f'fill="{hair_color}" stroke="{iron}" stroke-width="1.5"/>'
            f'<path d="M15,-74 C23,-66 25,-46 20,-30 C17,-24 12,-27 13,-34 C15,-44 14,-58 12,-68 Z" '
            f'fill="{hair_color}" stroke="{iron}" stroke-width="1.5"/>'
        )
        hair_front_svg = (
            f'<path d="M-16,-70 C-14,-86 14,-86 16,-70 C10,-77 3,-75 -2,-73 C-8,-75 -13,-75 -16,-70 Z" '
            f'fill="{hair_color}" stroke="{iron}" stroke-width="1.3"/>'
        )
    elif hair == "scruffy":
        hair_front_svg = (
            f'<path d="M-17,-68 L-19,-77 L-13,-75 L-11,-85 L-4,-79 L1,-87 L6,-79 L13,-84 L14,-74 L19,-76 L16,-67 '
            f'C11,-74 -11,-74 -17,-68 Z" fill="{hair_color}" stroke="{iron}" stroke-width="1.3"/>'
        )
    elif hair == "bald":
        hair_front_svg = '<path d="M-7,-77 Q0,-81 7,-77" stroke="rgba(255,252,240,0.65)" stroke-width="2" fill="none" stroke-linecap="round"/>'
    else:
        hair_front_svg = f'<path d="M-15,-72 C-13,-87 13,-87 15,-72 Z" fill="{hair_color}"/>'

    # Eyes (supports clear/blue-grey eyes with crisp pupil + catchlight)
    if eye_color != iron:
        eyes_svg = (
            f'<circle cx="-6" cy="-64" r="2.4" fill="#FAF8F2" stroke="{iron}" stroke-width="0.6"/>'
            f'<circle cx="6" cy="-64" r="2.4" fill="#FAF8F2" stroke="{iron}" stroke-width="0.6"/>'
            f'<circle cx="-6" cy="-64" r="1.5" fill="{eye_color}"/>'
            f'<circle cx="6" cy="-64" r="1.5" fill="{eye_color}"/>'
            f'<circle cx="-6" cy="-64" r="0.65" fill="{iron}"/>'
            f'<circle cx="6" cy="-64" r="0.65" fill="{iron}"/>'
            '<circle cx="-6.6" cy="-64.7" r="0.45" fill="#FFFFFF"/>'
            '<circle cx="5.4" cy="-64.7" r="0.45" fill="#FFFFFF"/>'
        )
    else:
        eyes_svg = f'<circle cx="-6" cy="-64" r="1.7" fill="{iron}"/><circle cx="6" cy="-64" r="1.7" fill="{iron}"/>'

    glasses_svg = (
        f'<g stroke="{iron}" stroke-width="1.6" fill="rgba(255,253,245,0.34)">'
        '<circle cx="-6.5" cy="-64" r="5"/><circle cx="6.5" cy="-64" r="5"/>'
        '<line x1="-1.5" y1="-64" x2="1.5" y2="-64"/></g>'
        if glasses
        else ""
    )
    if beard == "full":
        beard_svg = (
            f'<path d="M-14,-60 C-15,-45 -7,-41 0,-41 C7,-41 15,-45 14,-60 '
            f'C10,-54 6,-52 0,-52 C-6,-52 -10,-54 -14,-60 Z" fill="{beard_color}" stroke="{iron}" stroke-width="1.2"/>'
            f'<path d="M-7,-56 Q0,-59 7,-56" stroke="{beard_color}" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
        )
    elif beard in ("light", "stubble"):
        beard_svg = (
            f'<path d="M-12,-59 C-12,-48 -6,-44 0,-44 C6,-44 12,-48 12,-59 '
            f'C9,-54 5,-52 0,-52 C-5,-52 -9,-54 -12,-59 Z" fill="{beard_color}" opacity="0.62"/>'
            f'<path d="M-6,-56 Q0,-58 6,-56" stroke="{beard_color}" stroke-width="1.6" opacity="0.72" fill="none" stroke-linecap="round"/>'
        )
    else:
        beard_svg = ""

    slug = html.escape(_slugify(person.get("name", f"member-{idx}")))
    # Apply subtle individual height offset (taller people stand higher from the same ground baseline y)
    eff_sc = sc * height_scale
    y_adj = y - (height_scale - 1.0) * 46.0 * sc
    return (
        f'<g class="hort-person" data-slug="{slug}" transform="translate({x:.1f},{y_adj:.1f}) scale({eff_sc:.2f})">'
        '<ellipse cx="0" cy="48" rx="25" ry="5.5" fill="rgba(22,22,20,0.16)"/>'
        f"{body_svg}{scarf_svg}{cactus_pin_svg}{hair_back_svg}"
        f'<ellipse cx="0" cy="-64" rx="16" ry="19.5" fill="{skin}" stroke="{iron}" stroke-width="1.9"/>'
        f"{hair_front_svg}{eyes_svg}"
        f'<path d="M-4,-54.5 Q0,-52 4,-54.5" stroke="{iron}" stroke-width="1.35" fill="none"/>'
        f"{beard_svg}{glasses_svg}{hat_svg}"
        "</g>"
    )


def render_horticulturalists_svg(members: list[dict[str, Any]]) -> tuple[str, list[dict[str, Any]]]:
    """Return (inner_svg_markup, positions_metadata) for the Cactus Botanical Lab group portrait."""
    iron = "#1B241E"
    dome_rib = "#2B4A38"
    c1 = "#3A7D56"
    c2 = "#529A6E"
    pot = "#C97A50"
    pot_rim = "#B4673F"

    dome_spikes = _thorny_arch_spikes(400, 178, 224, 126, 16, 16, iron)
    crown_spikes = _thorny_arch_spikes(400, 64, 34, 24, 7, 11, iron)

    # Proper botanical Saguaro (left) with smooth elbow arms, vertical ribs & crisp thorns
    left_saguaro = (
        '<g transform="translate(86,336)">'
        # Thorns on main trunk & arms
        + _thorns_along_column(0, -52, 34, 12.5, 11, 7.5, iron)
        + _thorns_along_column(-27, -28, -2, 6.5, 10, 6.0, iron)
        + _thorns_along_column(26, -38, -10, 6.5, 10, 6.0, iron)
        # Left & right curved saguaro arms
        + f'<path d="M-10,6 C-28,6 -33,-2 -33,-14 L-33,-26 C-33,-34 -21,-34 -21,-26 L-21,-12 C-21,-6 -16,-5 -10,-5 Z" fill="{c1}" stroke="{iron}" stroke-width="2.1"/>'
        + f'<path d="M10,-4 C27,-4 32,-12 32,-24 L32,-36 C32,-44 20,-44 20,-36 L20,-22 C20,-16 15,-15 10,-15 Z" fill="{c1}" stroke="{iron}" stroke-width="2.1"/>'
        # Main ribbed trunk
        + f'<rect x="-12.5" y="-54" width="25" height="90" rx="12.5" fill="{c1}" stroke="{iron}" stroke-width="2.2"/>'
        + f'<line x1="-4.5" y1="-50" x2="-4.5" y2="34" stroke="{dome_rib}" stroke-width="1.3"/>'
        + f'<line x1="4.5" y1="-50" x2="4.5" y2="34" stroke="{dome_rib}" stroke-width="1.3"/>'
        # Blossom crown
        + f'<circle cx="0" cy="-56" r="5.5" fill="#C81D25" stroke="{iron}" stroke-width="1.5"/>'
        + '<circle cx="0" cy="-56" r="2" fill="#FFD23F"/>'
        # Terracotta pot with rim
        + f'<polygon points="-22,36 22,36 17,68 -17,68" fill="{pot}" stroke="{iron}" stroke-width="2.1"/>'
        + f'<rect x="-25" y="31" width="50" height="8" rx="2" fill="{pot_rim}" stroke="{iron}" stroke-width="2"/>'
        # Companion thorny barrel cactus beside pot
        + '<g transform="translate(50,46)">'
        + _thorns_around_ellipse(0, 0, 16, 14, 11, 6.5, iron, -200, 20)
        + f'<ellipse cx="0" cy="0" rx="16" ry="14" fill="{c2}" stroke="{iron}" stroke-width="1.9"/>'
        + f'<path d="M0,-14 L0,14 M-7,-12 Q-10,0 -7,12 M7,-12 Q10,0 7,12" stroke="{dome_rib}" stroke-width="1.1" fill="none"/>'
        + f'<circle cx="0" cy="-14" r="3.8" fill="#FFD23F" stroke="{iron}" stroke-width="1.3"/>'
        + f'<polygon points="-14,12 14,12 10,27 -10,27" fill="{pot}" stroke="{iron}" stroke-width="1.8"/>'
        + f'<rect x="-16" y="9" width="32" height="5" rx="1.5" fill="{pot_rim}" stroke="{iron}" stroke-width="1.6"/>'
        + "</g></g>"
    )

    # Proper botanical Prickly Pear (Opuntia) on right flank with obovate pads, areoles & sharp thorns
    right_opuntia = (
        '<g transform="translate(714,336)">'
        # Thorns on base & upper paddles
        + _thorns_around_ellipse(0, 8, 19, 25, 10, 6.5, iron, -210, 30)
        + _thorns_around_ellipse(-18, -20, 13, 18, 9, 6.0, iron, -225, 10)
        + _thorns_around_ellipse(18, -18, 12, 17, 9, 6.0, iron, -190, 45)
        # Upper left & right obovate pads
        + f'<ellipse cx="-18" cy="-20" rx="13" ry="18" transform="rotate(-18 -18 -20)" fill="{c2}" stroke="{iron}" stroke-width="2.1"/>'
        + f'<ellipse cx="18" cy="-18" rx="12" ry="17" transform="rotate(18 18 -18)" fill="{c2}" stroke="{iron}" stroke-width="2.1"/>'
        # Main lower pad
        + f'<ellipse cx="0" cy="8" rx="19" ry="25" fill="{c1}" stroke="{iron}" stroke-width="2.2"/>'
        # Botanical areole dots
        + f'<g fill="{iron}">'
        + '<circle cx="-6" cy="2" r="1.2"/><circle cx="6" cy="6" r="1.2"/><circle cx="0" cy="15" r="1.2"/>'
        + '<circle cx="-18" cy="-20" r="1.1"/><circle cx="18" cy="-18" r="1.1"/>'
        + "</g>"
        # Blooms
        + f'<circle cx="-22" cy="-38" r="5" fill="#C81D25" stroke="{iron}" stroke-width="1.5"/>'
        + f'<circle cx="22" cy="-35" r="4.5" fill="#FFD23F" stroke="{iron}" stroke-width="1.5"/>'
        # Terracotta pot with rim
        + f'<polygon points="-22,36 22,36 17,68 -17,68" fill="{pot}" stroke="{iron}" stroke-width="2.1"/>'
        + f'<rect x="-25" y="31" width="50" height="8" rx="2" fill="{pot_rim}" stroke="{iron}" stroke-width="2"/>'
        # Companion thorny column cactus beside pot
        + '<g transform="translate(-50,46)">'
        + _thorns_along_column(0, -18, 12, 8, 9, 5.5, iron)
        + f'<rect x="-8" y="-18" width="16" height="30" rx="8" fill="{c1}" stroke="{iron}" stroke-width="1.9"/>'
        + f'<line x1="0" y1="-16" x2="0" y2="10" stroke="{dome_rib}" stroke-width="1.1"/>'
        + f'<polygon points="-13,12 13,12 9,27 -9,27" fill="{pot}" stroke="{iron}" stroke-width="1.8"/>'
        + f'<rect x="-15" y="9" width="30" height="5" rx="1.5" fill="{pot_rim}" stroke="{iron}" stroke-width="1.6"/>'
        + "</g></g>"
    )

    bg = f"""
      <defs>
        <radialGradient id="hort-vig" cx="50%" cy="48%" r="68%">
          <stop offset="58%" stop-color="rgba(0,0,0,0)"/>
          <stop offset="100%" stop-color="rgba(38,28,16,0.22)"/>
        </radialGradient>
      </defs>
      <rect width="800" height="480" fill="#DCE8DF"/>
      <!-- Cactus Crown Cupola with Iron Thorns -->
      {crown_spikes}
      <ellipse cx="400" cy="64" rx="32" ry="22" fill="#F3EFE2" stroke="{iron}" stroke-width="2.2"/>
      <line x1="400" y1="28" x2="400" y2="86" stroke="{iron}" stroke-width="2.4"/>
      <circle cx="400" cy="25" r="4.8" fill="#C81D25" stroke="{iron}" stroke-width="1.6"/>
      <!-- Main Thorny Cactus-Ribbed Conservatory Dome -->
      {dome_spikes}
      <path d="M176,178 A224,126 0 0,1 624,178 Z" fill="#F3EFE2" stroke="{iron}" stroke-width="2.6"/>
      <g fill="none" stroke="{dome_rib}" stroke-width="1.6">
        <path d="M400,52 L400,178"/>
        <path d="M400,52 C340,78 310,126 306,178"/>
        <path d="M400,52 C460,78 490,126 494,178"/>
        <path d="M400,52 C285,84 242,130 236,178"/>
        <path d="M400,52 C515,84 558,130 564,178"/>
        <path d="M214,132 Q400,112 586,132"/>
        <path d="M268,94 Q400,78 532,94"/>
      </g>
      <!-- Greenhouse Wings + Thorny Roof Cresting -->
      <rect x="64" y="176" width="672" height="178" fill="#FAF5E8" stroke="{iron}" stroke-width="2.6"/>
      <g fill="{iron}">
        {"".join(f'<polygon points="{tx-4},176 {tx},164 {tx+4},176"/>' for tx in (82,106,130,154,646,670,694,718))}
      </g>
      <g stroke="{dome_rib}" stroke-width="1.4" opacity="0.68">
        {"".join(f'<line x1="{100 + i*50}" y1="176" x2="{100 + i*50}" y2="354"/>' for i in range(13))}
        <line x1="64" y1="238" x2="736" y2="238"/>
        <line x1="64" y1="296" x2="736" y2="296"/>
      </g>
      <!-- Botanical Lab Fascia Sign -->
      <rect x="216" y="160" width="368" height="36" fill="#2D5A3D" stroke="{iron}" stroke-width="2.4"/>
      <text x="400" y="183" text-anchor="middle" font-family="Georgia,serif" font-size="13.5" font-weight="700" letter-spacing="2.2" fill="#FAF6EC">THE CACTUS BOTANICAL LAB</text>
      <!-- Stone Steps & Desert Forecourt -->
      <rect x="0" y="352" width="800" height="128" fill="#DED3BA"/>
      <rect x="115" y="334" width="570" height="20" fill="#EAE0CA" stroke="{iron}" stroke-width="1.8"/>
      <rect x="85" y="354" width="630" height="22" fill="#EAE0CA" stroke="{iron}" stroke-width="1.8"/>
      {left_saguaro}
      {right_opuntia}
    """

    rows = _compute_staggered_rows(len(members))
    idx = 0
    people_svg: list[str] = []
    positions: list[dict[str, Any]] = []
    for r in rows:
        for x in r["xs"]:
            if idx >= len(members):
                break
            p = members[idx]
            slug = _slugify(p.get("name", f"member-{idx}"))
            positions.append({
                "slug": slug,
                "x": round(x, 1),
                "y": round(r["y"] - 36 * r["sc"], 1),
                "row": r["row"],
            })
            people_svg.append(_draw_person_svg(p, x, r["y"], r["sc"], idx))
            idx += 1

    fg_cacti = (
        '<g transform="translate(34,452)">'
        + _thorns_around_ellipse(0, 0, 19, 15, 10, 6.5, iron, -200, 15)
        + f'<ellipse cx="0" cy="0" rx="19" ry="15" fill="{c2}" stroke="{iron}" stroke-width="2"/>'
        + f'<path d="M0,-15 L0,15 M-8,-12 Q-11,0 -8,12 M8,-12 Q11,0 8,12" stroke="{dome_rib}" stroke-width="1.1" fill="none"/>'
        + "</g>"
        + '<g transform="translate(766,452)">'
        + _thorns_around_ellipse(0, 0, 19, 15, 10, 6.5, iron, -195, 20)
        + f'<ellipse cx="0" cy="0" rx="19" ry="15" fill="{c2}" stroke="{iron}" stroke-width="2"/>'
        + f'<path d="M0,-15 L0,15 M-8,-12 Q-11,0 -8,12 M8,-12 Q11,0 8,12" stroke="{dome_rib}" stroke-width="1.1" fill="none"/>'
        + "</g>"
        + '<rect width="800" height="480" fill="url(#hort-vig)" pointer-events="none"/>'
    )

    return bg + "".join(people_svg) + fg_cacti, positions


def _member_client_payload(members: list[dict[str, Any]], positions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    pos_by_slug = {pt["slug"]: pt for pt in positions}
    out: list[dict[str, Any]] = []
    for i, m in enumerate(members):
        name = str(m.get("name") or f"Horticulturalist {i + 1}")
        slug = _slugify(name)
        aff_raw = m.get("affiliation")
        affil = aff_raw.get("name", "") if isinstance(aff_raw, dict) else str(aff_raw or "")
        same_as = m.get("sameAs") or []
        if isinstance(same_as, str):
            same_as = [same_as]
        orcid = next((u for u in same_as if "orcid.org/" in str(u).lower()), "")
        scholar = next((u for u in same_as if "scholar.google" in str(u).lower()), "")
        website = str(m.get("url") or "").strip()
        if not website:
            website = next((u for u in same_as if u not in (orcid, scholar)), "")
        pt = pos_by_slug.get(slug, {"x": 400, "y": 340, "row": "Front Row"})
        out.append({
            "slug": slug,
            "name": name,
            "role": str(m.get("jobTitle") or "Horticulturalist"),
            "affiliation": affil,
            "comment": str(m.get("cactus:photoComment") or m.get("description") or f"{name} is a Horticulturalist of the Cactus Press Botanical Lab."),
            "areas": [str(a) for a in (m.get("knowsAbout") or [])],
            "website": website,
            "orcid": orcid,
            "scholar": scholar,
            "x": pt["x"],
            "y": pt["y"],
            "row": pt["row"],
        })
    return out


def render_horticulturalists_widget(
    members: list[dict[str, Any]],
    widget_id: str = "hort",
    standalone_href: str = "",
    two_column: bool = False,
    intro_html: str = "",
) -> str:
    """Render the complete self-contained Horticulturalists Postcard + Draggable 2x Loupe + Commentary HTML."""
    svg_markup, positions = render_horticulturalists_svg(members)
    payload = _member_client_payload(members, positions)
    payload_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    first = payload[0] if payload else None

    first_html = ""
    if first:
        tags_html = "".join(f'<span class="hort-tag">{html.escape(a)}</span>' for a in first["areas"])
        links: list[str] = []
        if first["website"]:
            links.append(f'<a class="hort-cred-btn" href="{html.escape(first["website"])}" target="_blank" rel="noopener">Website &nearr;</a>')
        if first["orcid"]:
            links.append(f'<a class="hort-cred-btn" href="{html.escape(first["orcid"])}" target="_blank" rel="noopener"><span class="hort-orcid">iD</span>ORCID &nearr;</a>')
        if first["scholar"]:
            links.append(f'<a class="hort-cred-btn" href="{html.escape(first["scholar"])}" target="_blank" rel="noopener">Google Scholar &nearr;</a>')
        first_html = f"""
        <div class="hort-quote">
          <p class="hort-lead">&ldquo;{html.escape(first['comment'])}&rdquo;</p>
          <div class="hort-who-row">
            <div>
              <strong class="hort-name">{html.escape(first['name'])}</strong>
              <div class="hort-affil">{html.escape(first['affiliation'])}</div>
            </div>
            <span class="hort-role">{html.escape(first['role'])}</span>
          </div>
        </div>
        <div class="hort-meta-row">
          <div class="hort-tags">{tags_html}</div>
          <div class="hort-links">{"".join(links)}</div>
        </div>"""

    pills_html = "".join(
        f'<button type="button" class="hort-pill{" active" if i == 0 else ""}" data-hort-slug="{html.escape(p["slug"])}">{html.escape(p["name"])}</button>'
        for i, p in enumerate(payload)
    )
    standalone_link = (
        f'<a class="paper-btn" href="{html.escape(standalone_href)}" style="font-size:0.7rem;">Permanent Board Page &nearr;</a>'
        if standalone_href
        else ""
    )

    layout_cls = " hort-two-col" if two_column else ""
    return f"""<div class="hort-widget{layout_cls}" id="{widget_id}-root">
  <div class="hort-col-photo">
    <div class="hort-postcard">
      <div class="hort-lens-stage" id="{widget_id}-stage" aria-label="Group portrait of the Cactus Press Horticulturalists outside the Botanical Lab">
        <svg id="{widget_id}-main-svg" viewBox="0 0 800 480" xmlns="http://www.w3.org/2000/svg">{svg_markup}</svg>
        <div class="hort-zoom-lens" id="{widget_id}-lens" aria-hidden="true">
          <svg id="{widget_id}-lens-svg" viewBox="0 0 800 480" xmlns="http://www.w3.org/2000/svg">{svg_markup}</svg>
        </div>
      </div>
      <div class="hort-postcard-foot">
        <span>Move magnifying glass &amp; click (drag on mobile) to inspect who&rsquo;s who</span>
        <span id="{widget_id}-row-tag">{html.escape(first['row'] if first else 'Front Row')} &middot; {len(payload)} Horticulturalists</span>
      </div>
    </div>
    <div class="hort-pills-bar">
      <div class="hort-pills" id="{widget_id}-pills">{pills_html}</div>
      {standalone_link}
    </div>
  </div>
  <div class="hort-col-info">
    {intro_html}
    <div class="hort-commentary" id="{widget_id}-commentary" aria-live="polite">{first_html}</div>
  </div>
  <script>
  (() => {{
    const DATA = {payload_json};
    const stage = document.getElementById('{widget_id}-stage');
    const lens = document.getElementById('{widget_id}-lens');
    const lensSvg = document.getElementById('{widget_id}-lens-svg');
    const mount = document.getElementById('{widget_id}-commentary');
    const rowTag = document.getElementById('{widget_id}-row-tag');
    const pillsWrap = document.getElementById('{widget_id}-pills');
    if (!stage || !lens || !lensSvg || !mount || !DATA.length) return;

    const ZOOM = 2.0;
    let activeSlug = DATA[0].slug;
    let dragging = false;
    let isTouch = window.matchMedia && window.matchMedia('(pointer: coarse)').matches;

    function esc(s) {{
      return String(s || '').replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
    }}

    function renderPerson(slug) {{
      const p = DATA.find(d => d.slug === slug) || DATA[0];
      activeSlug = p.slug;
      if (rowTag) rowTag.textContent = p.row + ' · ' + DATA.length + ' Horticulturalists';
      const tags = (p.areas || []).map(a => '<span class="hort-tag">' + esc(a) + '</span>').join('');
      const links = [];
      if (p.website) links.push('<a class="hort-cred-btn" href="' + esc(p.website) + '" target="_blank" rel="noopener">Website &nearr;</a>');
      if (p.orcid) links.push('<a class="hort-cred-btn" href="' + esc(p.orcid) + '" target="_blank" rel="noopener"><span class="hort-orcid">iD</span>ORCID &nearr;</a>');
      if (p.scholar) links.push('<a class="hort-cred-btn" href="' + esc(p.scholar) + '" target="_blank" rel="noopener">Google Scholar &nearr;</a>');
      mount.innerHTML =
        '<div class="hort-quote">' +
          '<p class="hort-lead">&ldquo;' + esc(p.comment) + '&rdquo;</p>' +
          '<div class="hort-who-row">' +
            '<div><strong class="hort-name">' + esc(p.name) + '</strong><div class="hort-affil">' + esc(p.affiliation) + '</div></div>' +
            '<span class="hort-role">' + esc(p.role) + '</span>' +
          '</div>' +
        '</div>' +
        '<div class="hort-meta-row">' +
          '<div class="hort-tags">' + tags + '</div>' +
          '<div class="hort-links">' + links.join('') + '</div>' +
        '</div>';
      if (pillsWrap) {{
        pillsWrap.querySelectorAll('.hort-pill').forEach(b => b.classList.toggle('active', b.dataset.hortSlug === p.slug));
      }}
    }}

    function placeLens(clientX, clientY, autoPick) {{
      const r = stage.getBoundingClientRect();
      if (!r.width) return;
      const x = Math.max(20, Math.min(r.width - 20, clientX - r.left));
      const y = Math.max(20, Math.min(r.height - 20, clientY - r.top));
      const lr = lens.offsetWidth / 2;
      lens.style.left = x + 'px';
      lens.style.top = y + 'px';
      lensSvg.style.width = (r.width * ZOOM) + 'px';
      lensSvg.style.height = (r.height * ZOOM) + 'px';
      lensSvg.style.left = (lr - x * ZOOM) + 'px';
      lensSvg.style.top = (lr - y * ZOOM) + 'px';
      lens.classList.add('visible');
      if (autoPick) {{
        const sx = (x / r.width) * 800;
        const sy = (y / r.height) * 480;
        let best = null, bestD = 78;
        for (const d of DATA) {{
          const dist = Math.hypot(d.x - sx, d.y - sy);
          if (dist < bestD) {{ bestD = dist; best = d; }}
        }}
        if (best && best.slug !== activeSlug) renderPerson(best.slug);
      }}
    }}

    function snapTo(slug) {{
      const p = DATA.find(d => d.slug === slug) || DATA[0];
      const r = stage.getBoundingClientRect();
      if (!r.width) return;
      placeLens(r.left + (p.x / 800) * r.width, r.top + (p.y / 480) * r.height, false);
    }}

    // Stop Gazette swipe gestures when dragging the magnifying glass on touch screens
    stage.addEventListener('touchstart', (e) => e.stopPropagation(), {{ passive: true }});
    stage.addEventListener('touchend', (e) => e.stopPropagation(), {{ passive: true }});

    stage.addEventListener('mousemove', (e) => {{
      if (isTouch) return;
      placeLens(e.clientX, e.clientY, dragging);
    }});
    stage.addEventListener('mouseleave', () => {{
      if (!isTouch && !dragging) lens.classList.remove('visible');
    }});
    stage.addEventListener('pointerdown', (e) => {{
      if (e.pointerType === 'touch') isTouch = true;
      dragging = true;
      stage.setPointerCapture && stage.setPointerCapture(e.pointerId);
      placeLens(e.clientX, e.clientY, true);
    }});
    stage.addEventListener('pointermove', (e) => {{
      if (!dragging) return;
      placeLens(e.clientX, e.clientY, true);
    }});
    stage.addEventListener('pointerup', () => {{ dragging = false; }});
    stage.addEventListener('pointercancel', () => {{ dragging = false; }});

    if (pillsWrap) {{
      pillsWrap.querySelectorAll('.hort-pill').forEach(btn => {{
        btn.addEventListener('click', () => {{
          renderPerson(btn.dataset.hortSlug);
          snapTo(btn.dataset.hortSlug);
        }});
      }});
    }}
    if (isTouch) setTimeout(() => snapTo(activeSlug), 120);
  }})();
  </script>
</div>"""


HORTICULTURALISTS_CSS = """
.newspaper-page.newspaper-page-hort { column-count: 1 !important; }
.hort-widget { margin-top: 0.45rem; }
.hort-widget.hort-two-col {
  display: grid;
  grid-template-columns: minmax(0, 1.32fr) minmax(0, 1fr);
  gap: 1.25rem;
  align-items: start;
}
.hort-widget.hort-two-col .hort-col-info {
  border-left: 1px solid rgba(22, 22, 20, 0.25);
  padding-left: 1.15rem;
}
.hort-widget.hort-two-col .hort-commentary { margin-top: 0; }
@media (max-width: 780px) {
  .hort-widget.hort-two-col { grid-template-columns: 1fr; gap: 0.8rem; }
  .hort-widget.hort-two-col .hort-col-info { border-left: none; padding-left: 0; }
}
.hort-postcard {
  background: #FFFDF8;
  border: 2px solid #161614;
  padding: 0.45rem;
  box-shadow: 4px 4px 0 rgba(22, 22, 20, 0.22);
}
.hort-lens-stage {
  position: relative;
  overflow: hidden;
  border: 1.5px solid #161614;
  background: #DCE8DF;
  touch-action: none;
  cursor: none;
  user-select: none;
}
.hort-lens-stage > svg { display: block; width: 100%; height: auto; }
.hort-zoom-lens {
  position: absolute;
  width: 132px;
  height: 132px;
  border-radius: 50%;
  border: 5px solid #8C6A2E;
  box-shadow: 0 0 0 2px #161614, 0 8px 22px rgba(0, 0, 0, 0.38);
  overflow: hidden;
  pointer-events: none;
  transform: translate(-50%, -50%);
  background: #DCE8DF;
  opacity: 0;
  transition: opacity 0.14s ease;
  z-index: 12;
}
.hort-zoom-lens.visible { opacity: 1; }
.hort-zoom-lens svg { position: absolute; top: 0; left: 0; transform-origin: 0 0; pointer-events: none; }
.hort-zoom-lens::after {
  content: "";
  position: absolute;
  inset: 0;
  border-radius: 50%;
  box-shadow: inset 0 0 18px rgba(255, 250, 225, 0.46), inset 0 0 3px rgba(0, 0, 0, 0.35);
}
@media (max-width: 640px) { .hort-zoom-lens { width: 106px; height: 106px; } }
.hort-postcard-foot {
  margin-top: 0.4rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.35rem;
  font-family: var(--font-mono, monospace);
  font-size: 0.66rem;
  color: #4E493E;
}
.hort-commentary { margin-top: 0.65rem; }
.hort-quote {
  background: #FFFDF8;
  border: 1.5px solid #C8BFA8;
  border-left: 4px solid #C81D25;
  padding: 0.7rem 0.85rem;
  margin-bottom: 0.6rem;
}
.hort-lead {
  font-style: italic;
  font-size: 0.9rem;
  line-height: 1.54;
  color: #26231D;
  margin: 0 0 0.45rem;
}
.hort-who-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 0.35rem;
  padding-top: 0.4rem;
  border-top: 1px dashed #C8BFA8;
}
.hort-name { font-size: 1.02rem; color: #161614; }
.hort-role { font-family: var(--font-mono, monospace); font-size: 0.7rem; color: #2D5A3D; font-weight: 700; }
.hort-affil { font-size: 0.8rem; color: #4A463D; margin-top: 0.12rem; }
.hort-meta-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.5rem;
}
.hort-tags { display: flex; flex-wrap: wrap; gap: 0.25rem; }
.hort-tag {
  font-family: var(--font-mono, monospace);
  font-size: 0.64rem;
  padding: 0.12rem 0.38rem;
  background: #EFE9D8;
  border: 1px solid #B5AA92;
  color: #26231D;
}
.hort-links { display: flex; flex-wrap: wrap; gap: 0.35rem; }
.hort-cred-btn {
  display: inline-flex;
  align-items: center;
  gap: 0.25rem;
  padding: 0.32rem 0.55rem;
  border: 1.8px solid #161614;
  background: #FFFDF8;
  color: #161614 !important;
  text-decoration: none;
  font-family: var(--font-mono, monospace);
  font-size: 0.7rem;
  font-weight: 700;
  box-shadow: 2px 2px 0 #161614;
}
.hort-cred-btn:hover { background: #2D5A3D; color: #FAF6EC !important; }
.hort-orcid {
  background: #A6CE39; color: #161614; border: 1px solid #161614;
  border-radius: 3px; padding: 0.02rem 0.24rem; font-size: 0.62rem;
}
.hort-pills-bar {
  margin-top: 0.6rem;
  padding-top: 0.5rem;
  border-top: 1px solid #DDD4BF;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.45rem;
}
.hort-pills { display: flex; flex-wrap: wrap; gap: 0.28rem; }
.hort-pill {
  font-family: var(--font-mono, monospace);
  font-size: 0.66rem;
  padding: 0.18rem 0.46rem;
  border: 1.2px solid #8B7D65;
  background: #FFFDF8;
  color: #26231D;
  cursor: pointer;
}
.hort-pill.active { background: #2D5A3D; color: #FAF6EC; border-color: #161614; font-weight: 700; }
"""
