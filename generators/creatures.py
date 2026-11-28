"""Data-driven Horizon & Map Mini-Creatures loader."""

from __future__ import annotations

import json
from pathlib import Path


def load_creatures(world_dir: Path) -> list[dict]:
    p = Path(world_dir) / "creatures.json"
    if not p.exists():
        return []
    return json.loads(p.read_text(encoding="utf-8")).get("creatures", [])
