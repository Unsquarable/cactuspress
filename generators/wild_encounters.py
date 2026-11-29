"""Parametric 'Encounters in the Wild' (Rejection Field-Sketch) SVG Generator.

Preserves the beloved Cactus Press woodcut stickman aesthetic from
`scripts/cactus_gen.py:render_wild_accident_svg` while letting editors compose
richer scenes parametrically around the work's exact OAI cactus species:
  - incidentType: stepped_on | sat_on | hugged | dropped_in_lap | tripped_into
  - victim:       barefoot_editor | reviewer | committee_chair | publisher | ai_auditor
  - setting:      hallway | boardroom | desert_trail | committee_desk
  - reaction:     ouch_burst | sparks | bandaid_fly | speech
  - exclamation:  optional short comic yell (e.g. 'OUCH!', 'TOO SHARP!')
"""

from __future__ import annotations

import html
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from cactus_gen import generate_cactus_group  # noqa: E402

INCIDENT_TYPES = ("stepped_on", "sat_on", "hugged", "dropped_in_lap", "tripped_into")
VICTIMS = ("barefoot_editor", "reviewer", "committee_chair", "publisher", "ai_auditor")
SETTINGS = ("hallway", "boardroom", "desert_trail", "committee_desk")
REACTIONS = ("ouch_burst", "sparks", "bandaid_fly", "speech")

VICTIM_COLORS = {
    "barefoot_editor": "#EE6C4D",
    "reviewer": "#4EA8DE",
    "committee_chair": "#5A4E8C",
    "publisher": "#2A6F97",
    "ai_auditor": "#D9E8E0",
}


def _draw_head(cx: float, cy: float, victim: str, ink: str) -> str:
    if victim == "ai_auditor":
        return (
            f'<line x1="{cx}" y1="{cy - 14}" x2="{cx}" y2="{cy - 8}" stroke="{ink}" stroke-width="2.2"/>'
            f'<circle cx="{cx}" cy="{cy - 15}" r="2.5" fill="#FFD23F" stroke="{ink}" stroke-width="1.5"/>'
            f'<rect x="{cx - 9}" y="{cy - 8}" width="18" height="15" rx="3" fill="#D9E8E0" stroke="{ink}" stroke-width="2.2"/>'
            f'<circle cx="{cx - 3.5}" cy="{cy - 1}" r="1.6" fill="{ink}"/>'
            f'<circle cx="{cx + 3.5}" cy="{cy - 1}" r="1.6" fill="{ink}"/>'
        )
    parts = [f'<circle cx="{cx}" cy="{cy}" r="8" fill="#F5D0A9" stroke="{ink}" stroke-width="2.2"/>']
    if victim == "reviewer":
        parts.append(
            f'<circle cx="{cx - 3}" cy="{cy}" r="2.8" fill="none" stroke="{ink}" stroke-width="1.6"/>'
            f'<circle cx="{cx + 3}" cy="{cy}" r="2.8" fill="none" stroke="{ink}" stroke-width="1.6"/>'
        )
    elif victim == "publisher":
        parts.append(
            f'<rect x="{cx - 8}" y="{cy - 15}" width="16" height="8" fill="{ink}"/>'
            f'<line x1="{cx - 11}" y1="{cy - 7}" x2="{cx + 11}" y2="{cy - 7}" stroke="{ink}" stroke-width="2.4"/>'
        )
    elif victim == "committee_chair":
        parts.append(
            f'<path d="M {cx - 7},{cy - 5} Q {cx},{cy - 11} {cx + 7},{cy - 5}" fill="none" stroke="{ink}" stroke-width="2.4"/>'
        )
    return "".join(parts)


def _draw_setting(setting: str, ink: str) -> str:
    if setting == "boardroom":
        return (
            f'<rect x="6" y="6" width="228" height="164" fill="#FAF8F2"/>'
            f'<rect x="148" y="102" width="76" height="10" fill="#D9B382" stroke="{ink}" stroke-width="2.5"/>'
            f'<line x1="158" y1="112" x2="158" y2="148" stroke="{ink}" stroke-width="3"/>'
            f'<line x1="214" y1="112" x2="214" y2="148" stroke="{ink}" stroke-width="3"/>'
            f'<rect x="168" y="88" width="34" height="14" fill="#FFFFFF" stroke="{ink}" stroke-width="2"/>'
            f'<line x1="14" y1="148" x2="226" y2="148" stroke="{ink}" stroke-width="3"/>'
        )
    if setting == "desert_trail":
        return (
            f'<rect x="6" y="6" width="228" height="164" fill="#FFF8E2"/>'
            f'<circle cx="196" cy="34" r="18" fill="#FFD23F" stroke="{ink}" stroke-width="2.5"/>'
            f'<path d="M 10,148 L 44,126 L 86,126 L 110,148 Z" fill="#E9D8B4" stroke="{ink}" stroke-width="2"/>'
            f'<line x1="14" y1="148" x2="226" y2="148" stroke="{ink}" stroke-width="3"/>'
            f'<circle cx="48" cy="158" r="2.5" fill="{ink}"/><circle cx="176" cy="160" r="2" fill="{ink}"/>'
        )
    if setting == "committee_desk":
        return (
            f'<rect x="6" y="6" width="228" height="164" fill="#F6F5F0"/>'
            f'<rect x="172" y="106" width="44" height="10" fill="#FFFFFF" stroke="{ink}" stroke-width="2"/>'
            f'<rect x="174" y="96" width="40" height="10" fill="#FFF3B0" stroke="{ink}" stroke-width="2"/>'
            f'<rect x="170" y="116" width="48" height="32" fill="#C9A276" stroke="{ink}" stroke-width="2.5"/>'
            f'<line x1="14" y1="148" x2="226" y2="148" stroke="{ink}" stroke-width="3"/>'
        )
    # Default: classic crisp woodcut hallway ground line
    return (
        f'<rect x="6" y="6" width="228" height="164" fill="#FAF8F2"/>'
        f'<line x1="14" y1="148" x2="226" y2="148" stroke="{ink}" stroke-width="3"/>'
    )


def _draw_reaction(reaction: str, rx: float, ry: float, exclamation: str, ink: str, crimson: str) -> str:
    if reaction == "sparks":
        return (
            f'<text x="{rx - 14}" y="{ry}" font-family="monospace" font-size="20" font-weight="700" fill="{crimson}">!</text>'
            f'<text x="{rx + 6}" y="{ry - 10}" font-family="monospace" font-size="22" font-weight="700" fill="{crimson}">*</text>'
            f'<text x="{rx + 22}" y="{ry + 4}" font-family="monospace" font-size="18" font-weight="700" fill="{crimson}">!</text>'
        )
    if reaction == "bandaid_fly":
        return (
            f'<g transform="translate({rx},{ry - 8}) rotate(-24)">'
            f'<rect x="-18" y="-6" width="36" height="12" rx="5" fill="#E0B589" stroke="{ink}" stroke-width="2"/>'
            f'<rect x="-6" y="-5" width="12" height="10" fill="#FAF8F2" stroke="{ink}" stroke-width="1.4"/>'
            f'</g>'
            f'<text x="{rx}" y="{ry + 18}" text-anchor="middle" font-family="monospace" font-size="14" font-weight="700" fill="{crimson}">OUCH!</text>'
        )
    if reaction == "speech":
        txt = html.escape((exclamation or "TOO SHARP!").strip()[:16])
        bw = max(72, len(txt) * 8 + 18)
        bx = max(12, min(228 - bw, rx - bw / 2))
        by = max(12, ry - 26)
        return (
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw}" height="24" rx="6" fill="#FFFFFF" stroke="{ink}" stroke-width="2.2"/>'
            f'<text x="{bx + bw / 2:.1f}" y="{by + 16:.1f}" text-anchor="middle" font-family="monospace" font-size="11" font-weight="700" fill="{crimson}">{txt}</text>'
        )
    # Default: classic crimson ouch starburst
    return (
        f'<polygon points="{rx},{ry - 12} {rx + 5},{ry - 4} {rx + 14},{ry - 6} {rx + 8},{ry + 2} '
        f'{rx + 12},{ry + 10} {rx + 3},{ry + 5} {rx - 5},{ry + 11} {rx - 4},{ry + 2} '
        f'{rx - 13},{ry - 3} {rx - 4},{ry - 4}" fill="{crimson}" stroke="{ink}" stroke-width="1.5"/>'
    )


def render_wild_encounter_svg(
    oai: str,
    incident_type: str = "stepped_on",
    *,
    victim: str = "barefoot_editor",
    setting: str = "hallway",
    reaction: str = "ouch_burst",
    exclamation: str = "",
    thorn_level: int = 2,
    width: int = 240,
    height: int = 176,
) -> str:
    """Renders a parametric woodcut 'Observation in the Wild' field sketch using the work's exact OAI cactus."""
    ink = "#161614"
    crimson = "#C81D25"
    tunic = VICTIM_COLORS.get(victim, "#EE6C4D")

    # Place the work's actual procedural cactus according to the incident pose
    if incident_type == "sat_on":
        c_cx, c_cy, c_scale = 122.0, 126.0, 0.24
        head = _draw_head(118, 34, victim, ink)
        actor = f"""
          {head}
          <path d="M 106,44 L 130,44 L 138,76 L 100,76 Z" fill="{tunic}" stroke="{ink}" stroke-width="2.6"/>
          <path d="M 108,76 L 84,98 M 128,76 L 154,96" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>
          <path d="M 106,50 L 78,32 M 130,50 L 158,30" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>
        """
        rx, ry = 122.0, 88.0
    elif incident_type == "hugged":
        c_cx, c_cy, c_scale = 148.0, 114.0, 0.30
        head = _draw_head(86, 56, victim, ink)
        actor = f"""
          {head}
          <rect x="74" y="66" width="24" height="38" rx="6" fill="{tunic}" stroke="{ink}" stroke-width="2.6"/>
          <line x1="80" y1="104" x2="76" y2="148" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>
          <line x1="92" y1="104" x2="98" y2="148" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>
          <path d="M 96,78 Q 120,82 138,74" fill="none" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>
          <path d="M 96,88 Q 118,92 136,88" fill="none" stroke="{ink}" stroke-width="3.5" stroke-linecap="round"/>
        """
        rx, ry = 122.0, 44.0
    elif incident_type == "dropped_in_lap":
        c_cx, c_cy, c_scale = 124.0, 96.0, 0.22
        head = _draw_head(80, 46, victim, ink)
        actor = f"""
          <path d="M 52,82 L 52,148 M 52,112 L 102,112 L 102,148" fill="none" stroke="#8C583A" stroke-width="5" stroke-linecap="round"/>
          {head}
          <path d="M 68,56 L 92,56 L 100,104 L 68,104 Z" fill="{tunic}" stroke="{ink}" stroke-width="2.6"/>
          <path d="M 98,104 L 136,104 L 140,148" fill="none" stroke="{ink}" stroke-width="4.2" stroke-linecap="round"/>
          <line x1="124" y1="22" x2="124" y2="54" stroke="{ink}" stroke-width="2.4" stroke-dasharray="4 4"/>
        """
        rx, ry = 156.0, 62.0
    elif incident_type == "tripped_into":
        c_cx, c_cy, c_scale = 166.0, 122.0, 0.28
        head = _draw_head(96, 52, victim, ink)
        actor = f"""
          <g transform="rotate(32 96 102)">
            {head}
            <rect x="84" y="62" width="24" height="38" rx="6" fill="{tunic}" stroke="{ink}" stroke-width="2.6"/>
            <line x1="88" y1="100" x2="72" y2="136" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>
            <line x1="102" y1="100" x2="116" y2="132" stroke="{ink}" stroke-width="4" stroke-linecap="round"/>
            <path d="M 106,72 L 134,64" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>
          </g>
        """
        rx, ry = 148.0, 56.0
    else:
        # Default: stepped_on — barefoot hopping after stepping on the work's cactus
        c_cx, c_cy, c_scale = 142.0, 128.0, 0.24
        head = _draw_head(82, 36, victim, ink)
        actor = f"""
          {head}
          <rect x="70" y="46" width="24" height="40" rx="6" fill="{tunic}" stroke="{ink}" stroke-width="2.6"/>
          <line x1="78" y1="86" x2="74" y2="148" stroke="{ink}" stroke-width="4.2" stroke-linecap="round"/>
          <path d="M 90,86 L 118,98 L 102,114" fill="none" stroke="{ink}" stroke-width="4.2" stroke-linecap="round"/>
          <path d="M 70,56 L 52,72 M 94,56 L 116,76" stroke="{ink}" stroke-width="3.6" stroke-linecap="round"/>
        """
        rx, ry = 136.0, 74.0

    cactus_grp, _ = generate_cactus_group(
        oai,
        thorn_level=thorn_level,
        cx=c_cx,
        cy=c_cy,
        scale=c_scale,
        base="none",
        show_flower=True,
    )

    bg = _draw_setting(setting, ink)
    react = _draw_reaction(reaction, rx, ry, exclamation, ink, crimson)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 176" width="{width}" height="{height}" style="border:2.5px solid {ink};background:#FAF8F2;flex:0 0 auto;">
      {bg}
      {cactus_grp}
      {actor}
      {react}
    </svg>"""
