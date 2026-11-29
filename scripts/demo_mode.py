#!/usr/bin/env python3
"""Load or clean the boxed Cactus Press demo dataset (`demo/`).

Usage:
  python3 scripts/demo_mode.py --status   # Show whether demo content is active
  python3 scripts/demo_mode.py --load     # Copy demo works, stalls & collections into content/
  python3 scripts/demo_mode.py --clean    # Remove only demo IDs from content/ and restore clean stalls.json
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO_DIR = ROOT / "demo"
DEMO_CONTENT = DEMO_DIR / "content"
LIVE_CONTENT = ROOT / "content"
SECTIONS = ("works", "collections", "stalls")


def _demo_ids(section: str) -> list[str]:
    src = DEMO_CONTENT / section
    if not src.exists():
        return []
    return sorted(p.name for p in src.iterdir() if p.is_dir())


def status() -> int:
    print("Cactus Press Demo Mode Status:")
    any_loaded = False
    for sec in SECTIONS:
        d_ids = _demo_ids(sec)
        present = [i for i in d_ids if (LIVE_CONTENT / sec / i).exists()]
        if present:
            any_loaded = True
        print(f"  - content/{sec}: {len(present)}/{len(d_ids)} demo item(s) loaded")
    reg = json.loads((ROOT / "stalls.json").read_text(encoding="utf-8"))
    print(f"  - stalls.json: {len(reg.get('stalls', []))} active stall(s)")
    print("Mode:", "DEMO LOADED" if any_loaded else "CLEAN PRODUCTION SLATE")
    return 0


def load_demo(overwrite: bool = False) -> int:
    if not DEMO_CONTENT.exists():
        raise SystemExit(f"Demo dataset not found at {DEMO_CONTENT}")
    copied = 0
    for sec in SECTIONS:
        src_sec = DEMO_CONTENT / sec
        dst_sec = LIVE_CONTENT / sec
        dst_sec.mkdir(parents=True, exist_ok=True)
        for item in sorted(src_sec.iterdir()):
            if not item.is_dir():
                continue
            target = dst_sec / item.name
            if target.exists():
                if not overwrite:
                    continue
                shutil.rmtree(target)
            shutil.copytree(item, target)
            copied += 1

    demo_stalls = json.loads((DEMO_DIR / "stalls.json").read_text(encoding="utf-8"))
    live_stalls_path = ROOT / "stalls.json"
    live_stalls = json.loads(live_stalls_path.read_text(encoding="utf-8"))
    existing_ids = {s.get("id") for s in live_stalls.get("stalls", [])}
    for s in demo_stalls.get("stalls", []):
        if s.get("id") not in existing_ids:
            live_stalls.setdefault("stalls", []).append(s)
    live_stalls_path.write_text(json.dumps(live_stalls, indent=2) + "\n", encoding="utf-8")
    print(f"Loaded demo dataset into content/ ({copied} folder(s) copied). Run `python3 scripts/build.py` to build the demo site.")
    return 0


def clean_demo() -> int:
    removed = 0
    for sec in SECTIONS:
        for item_id in _demo_ids(sec):
            target = LIVE_CONTENT / sec / item_id
            if target.exists():
                shutil.rmtree(target)
                removed += 1

    demo_stalls = json.loads((DEMO_DIR / "stalls.json").read_text(encoding="utf-8"))
    demo_stall_ids = {s.get("id") for s in demo_stalls.get("stalls", [])}
    live_stalls_path = ROOT / "stalls.json"
    live_stalls = json.loads(live_stalls_path.read_text(encoding="utf-8"))
    live_stalls["stalls"] = [s for s in live_stalls.get("stalls", []) if s.get("id") not in demo_stall_ids]
    live_stalls_path.write_text(json.dumps(live_stalls, indent=2) + "\n", encoding="utf-8")
    print(f"Cleaned demo items from content/ ({removed} folder(s) removed). Production works/stalls preserved.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Load or clean the boxed Cactus Press demo dataset.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--status", action="store_true", help="Show whether demo content is currently loaded")
    group.add_argument("--load", action="store_true", help="Load demo works, stalls, and collections into content/")
    group.add_argument("--clean", action="store_true", help="Remove demo items from content/ without touching real works")
    parser.add_argument("--force", action="store_true", help="Overwrite existing demo folders when using --load")
    args = parser.parse_args()

    if args.status:
        return status()
    if args.load:
        return load_demo(overwrite=args.force)
    return clean_demo()


if __name__ == "__main__":
    raise SystemExit(main())
