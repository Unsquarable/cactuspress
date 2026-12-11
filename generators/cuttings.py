"""Deterministic Procedural Woodcut Illustration Generator for Wild Vine Cuttings.

Mirrors `generators/wild_encounters.py` and `generators/vignettes.py` in Cactus Press's
bold comic/risograph style (`#161614` ink outlines, newsprint cream, crimson stamps).

Parameters (stored under `cactus:vineTrail[].illustration`, all optional — deterministically
chosen from the cutting's title/venue/year when omitted):
  - tool:   shears | red_pen | topiary_box | caliper | rubber_stamp
  - vessel: journal_jar | handbook_press | podium_clip | footnote_box | lab_notebook
  - state:  fresh_snip | softened_bud | hidden_root | bleeding_sap
  - stamp:  optional short uppercase woodcut stamp (max 18 chars, e.g. 'CUT FOR SCOPE')
"""

from __future__ import annotations

import hashlib
import html
import random

INK = "#161614"

TOOLS = ("shears", "red_pen", "topiary_box", "caliper", "rubber_stamp")
VESSELS = ("journal_jar", "handbook_press", "podium_clip", "footnote_box", "lab_notebook")
STATES = ("fresh_snip", "softened_bud", "hidden_root", "bleeding_sap")

CUTTING_OPTIONS = {
    "tool": list(TOOLS),
    "vessel": list(VESSELS),
    "state": list(STATES),
}

KIND_DEFAULT_VESSEL = {
    "paper": "journal_jar",
    "chapter": "handbook_press",
    "talk": "podium_clip",
    "intervention": "lab_notebook",
}

DEFAULT_STAMPS = ("CUT FOR SCOPE", "TRIMMED", "SOFTENED", "10 MIN ONLY", "FOOTNOTE 42", "HIDDEN ROOTS")


def _seed_rng(seed_text: str) -> random.Random:
    digest = hashlib.sha256(seed_text.encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def render_cutting_svg(
    cutting: dict,
    *,
    width: int = 128,
    height: int = 128,
) -> str:
    """Render a deterministic 320x320 woodcut Cutting SVG for a `cactus:vineTrail` entry."""
    title = str(cutting.get("title") or "Cutting")
    year = str(cutting.get("year") or "2025")[:4]
    venue = str(cutting.get("venue") or "External Venue")
    kind = str(cutting.get("kind") or "paper").strip().lower()
    ill = cutting.get("illustration") if isinstance(cutting.get("illustration"), dict) else {}

    rng = _seed_rng(f"{title}|{year}|{venue}|{kind}")
    tool = str(ill.get("tool") or "").strip().lower()
    if tool not in TOOLS:
        tool = TOOLS[rng.randrange(len(TOOLS))]
    vessel = str(ill.get("vessel") or "").strip().lower()
    if vessel not in VESSELS:
        vessel = KIND_DEFAULT_VESSEL.get(kind, VESSELS[rng.randrange(len(VESSELS))])
    state = str(ill.get("state") or "").strip().lower()
    if state not in STATES:
        state = STATES[rng.randrange(len(STATES))]
    stamp = str(ill.get("stamp") if "stamp" in ill else DEFAULT_STAMPS[rng.randrange(len(DEFAULT_STAMPS))]).strip()[:18]

    short_venue = html.escape(venue[:20].upper())
    yr_esc = html.escape(year)

    # 1. Vessel
    vessel_back = ""
    vessel_front = ""
    if vessel == "journal_jar":
        vessel_back = (
            f'<rect x="92" y="104" width="136" height="172" rx="22" fill="#E9F5EE" stroke="{INK}" stroke-width="6"/>'
            f'<rect x="108" y="84" width="104" height="24" rx="6" fill="#D9B382" stroke="{INK}" stroke-width="5.5"/>'
        )
        vessel_front = (
            f'<rect x="104" y="214" width="112" height="40" rx="3" fill="#FFFDF7" stroke="{INK}" stroke-width="4"/>'
            f'<text x="160" y="232" text-anchor="middle" font-family="monospace" font-size="11" font-weight="800" fill="{INK}">SPECIMEN · {yr_esc}</text>'
            f'<text x="160" y="246" text-anchor="middle" font-family="monospace" font-size="8.5" font-weight="700" fill="#2D5A3D">{html.escape(venue[:14].upper())}</text>'
        )
    elif vessel == "handbook_press":
        vessel_back = (
            f'<rect x="52" y="84" width="216" height="196" rx="6" fill="#FAF6EC" stroke="{INK}" stroke-width="6"/>'
            f'<line x1="160" y1="84" x2="160" y2="280" stroke="{INK}" stroke-width="4" stroke-dasharray="6 4"/>'
            f'<line x1="70" y1="114" x2="142" y2="114" stroke="#B8B0A0" stroke-width="3"/>'
            f'<line x1="70" y1="132" x2="136" y2="132" stroke="#B8B0A0" stroke-width="3"/>'
            f'<line x1="176" y1="114" x2="248" y2="114" stroke="#B8B0A0" stroke-width="3"/>'
        )
        vessel_front = (
            f'<rect x="182" y="246" width="72" height="22" rx="2" fill="#3D3A4B" stroke="{INK}" stroke-width="3.5"/>'
            f'<text x="218" y="261" text-anchor="middle" font-family="monospace" font-size="10" font-weight="700" fill="#FAF9F5">CH. {yr_esc}</text>'
        )
    elif vessel == "podium_clip":
        vessel_back = (
            f'<polygon points="84,186 236,186 220,278 100,278" fill="#C9955B" stroke="{INK}" stroke-width="6" stroke-linejoin="round"/>'
            f'<rect x="74" y="172" width="172" height="18" rx="4" fill="#E3B882" stroke="{INK}" stroke-width="5.5"/>'
            f'<line x1="114" y1="172" x2="114" y2="128" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'
            f'<circle cx="114" cy="124" r="9" fill="#3D3A4B" stroke="{INK}" stroke-width="4"/>'
        )
        vessel_front = (
            f'<rect x="116" y="212" width="88" height="28" rx="3" fill="#FFF3B0" stroke="{INK}" stroke-width="3.5"/>'
            f'<text x="160" y="230" text-anchor="middle" font-family="monospace" font-size="11" font-weight="800" fill="{INK}">10 MIN · {yr_esc}</text>'
        )
    elif vessel == "footnote_box":
        vessel_back = (
            f'<rect x="54" y="84" width="212" height="196" fill="#FFFFFF" stroke="{INK}" stroke-width="5.5"/>'
            f'<line x1="74" y1="108" x2="246" y2="108" stroke="#C8C1B0" stroke-width="4"/>'
            f'<line x1="74" y1="126" x2="232" y2="126" stroke="#C8C1B0" stroke-width="4"/>'
            f'<line x1="74" y1="144" x2="242" y2="144" stroke="#C8C1B0" stroke-width="4"/>'
            f'<line x1="54" y1="178" x2="266" y2="178" stroke="{INK}" stroke-width="4.5"/>'
            f'<rect x="58" y="182" width="204" height="94" fill="#FFF9E2"/>'
            f'<text x="72" y="202" font-family="monospace" font-size="12" font-weight="800" fill="#C81D25">fn. 42:</text>'
        )
    else:
        vessel_back = (
            f'<rect x="64" y="84" width="192" height="196" rx="4" fill="#FAF8F0" stroke="{INK}" stroke-width="5.5"/>'
            f'<line x1="94" y1="84" x2="94" y2="280" stroke="#E07A5F" stroke-width="2.5"/>'
            f'<rect x="122" y="74" width="76" height="20" rx="2" transform="rotate(-3 160 84)" fill="#F4D35E" fill-opacity="0.9" stroke="{INK}" stroke-width="3.5"/>'
        )

    # 2. Vine sprig / cutting state
    if state == "hidden_root":
        sprig = (
            f'<path d="M160,174 C156,148 168,128 160,110" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M160,174 C156,148 168,128 160,110" fill="none" stroke="#52B788" stroke-width="6" stroke-linecap="round"/>'
            f'<ellipse cx="144" cy="132" rx="16" ry="9" transform="rotate(-24 144 132)" fill="#74C69D" stroke="{INK}" stroke-width="4"/>'
            f'<ellipse cx="176" cy="124" rx="16" ry="9" transform="rotate(24 176 124)" fill="#74C69D" stroke="{INK}" stroke-width="4"/>'
            f'<line x1="76" y1="176" x2="244" y2="176" stroke="#C81D25" stroke-width="3.5" stroke-dasharray="7 5"/>'
            f'<path d="M160,176 C122,196 196,214 114,242 C102,254 156,262 198,248" fill="none" stroke="{INK}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M160,176 C122,196 196,214 114,242 C102,254 156,262 198,248" fill="none" stroke="#2D6A4F" stroke-width="5.5" stroke-linecap="round"/>'
            f'<path d="M160,176 C198,194 128,224 214,234" fill="none" stroke="{INK}" stroke-width="8.5" stroke-linecap="round"/>'
            f'<path d="M160,176 C198,194 128,224 214,234" fill="none" stroke="#40916C" stroke-width="4.5" stroke-linecap="round"/>'
        )
    elif state == "softened_bud":
        sprig = (
            f'<path d="M158,236 C128,196 196,164 148,120" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M158,236 C128,196 196,164 148,120" fill="none" stroke="#40916C" stroke-width="8" stroke-linecap="round"/>'
            f'<polygon points="142,190 124,182 140,198" fill="{INK}"/>'
            f'<circle cx="122" cy="182" r="10" fill="#FFFFFF" stroke="{INK}" stroke-width="3.5"/>'
            f'<polygon points="178,162 196,154 178,172" fill="{INK}"/>'
            f'<circle cx="198" cy="154" r="10" fill="#FFFFFF" stroke="{INK}" stroke-width="3.5"/>'
            f'<polygon points="150,130 132,122 148,138" fill="{INK}"/>'
            f'<circle cx="130" cy="122" r="10" fill="#FFFFFF" stroke="{INK}" stroke-width="3.5"/>'
        )
    elif state == "bleeding_sap":
        sprig = (
            f'<path d="M156,238 C126,198 192,166 154,126" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M156,238 C126,198 192,166 154,126" fill="none" stroke="#2D6A4F" stroke-width="8" stroke-linecap="round"/>'
            f'<ellipse cx="136" cy="176" rx="18" ry="10" transform="rotate(-28 136 176)" fill="#52B788" stroke="{INK}" stroke-width="4"/>'
            f'<ellipse cx="182" cy="156" rx="18" ry="10" transform="rotate(24 182 156)" fill="#52B788" stroke="{INK}" stroke-width="4"/>'
            f'<path d="M154,124 C162,138 166,144 158,150 C150,144 154,138 154,124 Z" fill="#C81D25" stroke="{INK}" stroke-width="3"/>'
            f'<circle cx="144" cy="148" r="5.5" fill="#FFD23F" stroke="{INK}" stroke-width="2.5"/>'
        )
    else:
        sprig = (
            f'<path d="M156,238 C124,196 196,168 150,122 C136,108 168,94 186,106" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M156,238 C124,196 196,168 150,122 C136,108 168,94 186,106" fill="none" stroke="#2D6A4F" stroke-width="8" stroke-linecap="round"/>'
            f'<polygon points="140,192 122,184 138,200" fill="{INK}"/>'
            f'<polygon points="178,162 196,154 178,172" fill="{INK}"/>'
            f'<ellipse cx="134" cy="166" rx="18" ry="10" transform="rotate(-24 134 166)" fill="#52B788" stroke="{INK}" stroke-width="4"/>'
            f'<ellipse cx="182" cy="146" rx="18" ry="10" transform="rotate(20 182 146)" fill="#74C69D" stroke="{INK}" stroke-width="4"/>'
            f'<circle cx="186" cy="106" r="10" fill="#FFD23F" stroke="{INK}" stroke-width="3.5"/>'
            f'<circle cx="186" cy="106" r="4" fill="#C81D25"/>'
        )

    # 3. Pruning Tool overlay
    if tool == "shears":
        tool_svg = (
            f'<g transform="translate(216,120) rotate(-18)">'
            f'<line x1="-42" y1="10" x2="24" y2="-16" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
            f'<line x1="-42" y1="10" x2="24" y2="-16" stroke="#D8DDE2" stroke-width="5" stroke-linecap="round"/>'
            f'<line x1="-42" y1="-10" x2="24" y2="16" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
            f'<line x1="-42" y1="-10" x2="24" y2="16" stroke="#D8DDE2" stroke-width="5" stroke-linecap="round"/>'
            f'<circle cx="34" cy="-20" r="14" fill="none" stroke="#C81D25" stroke-width="7"/>'
            f'<circle cx="34" cy="-20" r="14" fill="none" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="34" cy="20" r="14" fill="none" stroke="#C81D25" stroke-width="7"/>'
            f'<circle cx="34" cy="20" r="14" fill="none" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="-6" cy="0" r="5" fill="#FFD23F" stroke="{INK}" stroke-width="2.5"/>'
            "</g>"
        )
    elif tool == "red_pen":
        tool_svg = (
            f'<g transform="translate(226,118) rotate(32)">'
            f'<rect x="-12" y="-56" width="24" height="92" rx="5" fill="#C81D25" stroke="{INK}" stroke-width="5"/>'
            f'<polygon points="-12,36 12,36 0,62" fill="#FAF6EC" stroke="{INK}" stroke-width="4.5"/>'
            f'<polygon points="-4,52 4,52 0,62" fill="#C81D25"/>'
            "</g>"
            f'<path d="M120,148 L206,126" stroke="#C81D25" stroke-width="5" stroke-linecap="round" opacity="0.85"/>'
        )
    elif tool == "topiary_box":
        tool_svg = (
            f'<rect x="112" y="112" width="96" height="96" fill="none" stroke="#C81D25" stroke-width="4.5" stroke-dasharray="10 6"/>'
            f'<text x="160" y="104" text-anchor="middle" font-family="monospace" font-size="9.5" font-weight="800" fill="#C81D25">KEEP INSIDE BOX</text>'
        )
    elif tool == "caliper":
        tool_svg = (
            f'<path d="M84,124 L118,124 L118,196 L84,196" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M236,124 L202,124 L202,196 L236,196" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<line x1="84" y1="160" x2="112" y2="160" stroke="#C81D25" stroke-width="4"/>'
            f'<line x1="208" y1="160" x2="236" y2="160" stroke="#C81D25" stroke-width="4"/>'
        )
    else:
        tool_svg = (
            f'<g transform="translate(220,108) rotate(-14)">'
            f'<rect x="-26" y="-8" width="52" height="18" rx="4" fill="#B88450" stroke="{INK}" stroke-width="4.5"/>'
            f'<rect x="-10" y="-34" width="20" height="26" rx="6" fill="#C9955B" stroke="{INK}" stroke-width="4.5"/>'
            "</g>"
        )

    # 4. Stamp Callout
    stamp_svg = ""
    if stamp:
        stamp_svg = (
            f'<g transform="translate(160,44) rotate(-4)">'
            f'<rect x="-98" y="-18" width="196" height="34" rx="3" fill="#FFF3B0" stroke="#C81D25" stroke-width="3.5" stroke-dasharray="6 3"/>'
            f'<text x="0" y="4" text-anchor="middle" font-family="monospace" font-size="14" font-weight="800" letter-spacing="1.2" fill="#C81D25">{html.escape(stamp.upper())}</text>'
            "</g>"
        )

    return (
        f'<svg viewBox="0 0 320 320" width="{width}" height="{height}" xmlns="http://www.w3.org/2000/svg" '
        f'role="img" aria-label="Cutting illustration: {html.escape(title)}">'
        f'<rect x="0" y="0" width="320" height="320" fill="#FFFDF7"/>'
        f'<rect x="10" y="10" width="300" height="300" fill="none" stroke="{INK}" stroke-width="4"/>'
        f"{vessel_back}{sprig}{vessel_front}{tool_svg}{stamp_svg}"
        f'<text x="160" y="302" text-anchor="middle" font-family="monospace" font-size="10" font-weight="700" fill="#3D3A34">CUTTING · {yr_esc} · {short_venue}</text>'
        "</svg>"
    )
