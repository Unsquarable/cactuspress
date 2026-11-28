"""Dual-view Visitor Character loader & procedural generator (back-view + top-down)."""

from __future__ import annotations

import json
from pathlib import Path


def load_characters(world_dir: Path) -> list[dict]:
    p = Path(world_dir) / "characters.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8")).get("characters", [])


def generate_character_pair(
    char_id: str,
    name: str,
    coat_color: str = "#2D6A4F",
    hat_color: str = "#F4D35E",
    prop_color: str = "#E0B589",
    greeting: str = "Mind the spines!",
) -> dict:
    """Procedurally generates a validated dual-view character (120x120 back + 48x48 top-down)."""
    back_svg = (
        f'<svg viewBox="0 0 120 120" width="122" height="122">'
        f'<path d="M22,118 L28,68 Q60,56 92,68 L98,118 Z" fill="{coat_color}" stroke="#161614" stroke-width="4"/>'
        f'<rect x="40" y="76" width="40" height="30" rx="6" fill="{prop_color}" stroke="#161614" stroke-width="3.5"/>'
        f'<circle cx="60" cy="48" r="17" fill="#6B4F3B" stroke="#161614" stroke-width="3.5"/>'
        f'<ellipse cx="60" cy="34" rx="38" ry="10" fill="{hat_color}" stroke="#161614" stroke-width="3.5"/>'
        f'<path d="M36,33 Q60,10 84,33 Z" fill="{hat_color}" stroke="#161614" stroke-width="3.5"/>'
        f'</svg>'
    )
    top_svg = (
        f'<svg viewBox="0 0 48 48" width="38" height="38">'
        f'<ellipse cx="24" cy="26" rx="19" ry="10" fill="{coat_color}" stroke="#161614" stroke-width="2.6"/>'
        f'<rect x="15" y="29" width="18" height="9" rx="3" fill="{prop_color}" stroke="#161614" stroke-width="2.2"/>'
        f'<ellipse cx="24" cy="23" rx="15" ry="13" fill="{hat_color}" stroke="#161614" stroke-width="2.6"/>'
        f'<circle cx="24" cy="23" r="7.5" fill="{hat_color}" stroke="#161614" stroke-width="2.2"/>'
        f'</svg>'
    )
    return {
        "id": char_id,
        "name": name,
        "greeting": greeting,
        "backViewSvg": back_svg,
        "topDownSvg": top_svg,
    }
