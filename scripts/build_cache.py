#!/usr/bin/env python3
"""Zero-dependency SHA-256 content-hash incremental build cache for Cactus Press.

Hashes each work's source inputs (`work.jsonld`, `manuscript.md`, `cover-raw.*`,
`assets/*`), optional shared inputs (`cactus.config.json`, `brand-tokens.json`),
and `ENGINE_VERSION` so unchanged works skip expensive cover, vignette, EPUB 3,
and WeasyPrint PDF rebuilds. Pass `--force` to bypass the cache.
"""

from __future__ import annotations

import hashlib
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
ROOT_DIR = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from cactus_paths import CONTENT_ROOT as ROOT  # noqa: E402
from species import ENGINE_VERSION  # noqa: E402

CACHE_DIR = ROOT / "dist" / ".cache"


def _hash_file(h: "hashlib._Hash", label: str, path: Path) -> None:
    h.update(f"\nFILE:{label}\n".encode("utf-8"))
    if path.exists() and path.is_file():
        h.update(path.read_bytes())
    else:
        h.update(b"<MISSING>")


def compute_work_hash(
    stage: str,
    work_dir: Path,
    extra_files: list[Path] | None = None,
    extra_salt: str = "",
) -> str:
    """Compute a deterministic SHA-256 digest over a work's inputs and engine version."""
    h = hashlib.sha256()
    h.update(f"CACTUS_CACHE_V1|engine={ENGINE_VERSION}|stage={stage}|salt={extra_salt}\n".encode("utf-8"))

    # Core work files
    for fname in ("work.jsonld", "manuscript.md"):
        _hash_file(h, fname, work_dir / fname)

    # Optional cover-raw.* or image files directly in work_dir
    if work_dir.exists():
        for p in sorted(work_dir.iterdir()):
            if p.is_file() and p.name not in ("work.jsonld", "manuscript.md") and not p.name.startswith("."):
                _hash_file(h, p.name, p)

    # Optional assets/ directory
    assets_dir = work_dir / "assets"
    if assets_dir.exists() and assets_dir.is_dir():
        for p in sorted(assets_dir.rglob("*")):
            if p.is_file() and not p.name.startswith("."):
                rel = p.relative_to(work_dir).as_posix()
                _hash_file(h, rel, p)

    # Optional shared config/token/upstream files
    for ef in extra_files or []:
        _hash_file(h, f"extra:{ef.name}", ef)

    return h.hexdigest()


def cache_path(stage: str, slug: str, cache_dir: Path | None = None) -> Path:
    base = cache_dir or (ROOT / "dist" / ".cache")
    return base / f"{stage}-{slug}.sha256"


def is_fresh(
    stage: str,
    slug: str,
    work_dir: Path,
    outputs: list[Path],
    *,
    extra_files: list[Path] | None = None,
    extra_salt: str = "",
    force: bool = False,
    cache_dir: Path | None = None,
) -> bool:
    """Return True if all expected outputs exist and the content hash matches the cached digest."""
    if force or not outputs:
        return False
    for out in outputs:
        if not out.exists() or not out.is_file() or out.stat().st_size == 0:
            return False
    cpath = cache_path(stage, slug, cache_dir=cache_dir)
    if not cpath.exists():
        return False
    stored = cpath.read_text(encoding="utf-8").strip()
    current = compute_work_hash(stage, work_dir, extra_files=extra_files, extra_salt=extra_salt)
    return stored == current


def mark_built(
    stage: str,
    slug: str,
    work_dir: Path,
    *,
    extra_files: list[Path] | None = None,
    extra_salt: str = "",
    cache_dir: Path | None = None,
) -> str:
    """Record the current content hash for `(stage, slug)` after a successful build."""
    digest = compute_work_hash(stage, work_dir, extra_files=extra_files, extra_salt=extra_salt)
    cpath = cache_path(stage, slug, cache_dir=cache_dir)
    cpath.parent.mkdir(parents=True, exist_ok=True)
    cpath.write_text(digest + "\n", encoding="utf-8")
    return digest
