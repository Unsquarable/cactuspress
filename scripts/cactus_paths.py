"""Shared path resolution for Cactus Press scripts.

Supports running the Cactus Press engine (`scripts/`, `generators/`, `design/`,
`demos/`) either in-place inside a full `cactuspress` repository OR bundled
inside Cactus Mailroom while targeting a separate content-only folder via
`CACTUS_CONTENT_ROOT`.
"""

from __future__ import annotations

import os
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parent.parent
_env_root = os.environ.get("CACTUS_CONTENT_ROOT", "").strip()
CONTENT_ROOT = Path(_env_root).expanduser().resolve() if _env_root else ENGINE_ROOT


def engine_path(*parts: str) -> Path:
    """Resolve an engine asset (e.g. `design/brand-tokens.json` or `demos/intros`),
    preferring a local override inside `CONTENT_ROOT` and falling back to `ENGINE_ROOT`."""
    local = CONTENT_ROOT.joinpath(*parts)
    if local.exists():
        return local
    return ENGINE_ROOT.joinpath(*parts)
