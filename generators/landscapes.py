"""Data-driven Landscape & Market Map Verge Props loader."""

from __future__ import annotations

import json
from pathlib import Path


def load_landscape_props(world_dir: Path) -> list[dict]:
    p = Path(world_dir) / "landscapes.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8")).get("props", [])
