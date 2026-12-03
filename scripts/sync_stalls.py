#!/usr/bin/env python3
"""Federated Stall Sync for Cactus Press (zero-dependency Python 3 stdlib).

Reads `stalls.json` at the repo root and synchronizes any remote HTTPS stalls
(GitHub raw, Google Drive public links, Nextcloud, static web hosts) into
`content/stalls-cache/<id>/` and mirrors validated works & collections into
`content/works/` and `content/collections/`.

Fault-isolated by design: if a remote stall URL is unreachable or fails
validation, `sync_stalls.py` logs a warning and keeps the last known-good
cached snapshot so one editor can never break the portal build.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from cactus_paths import CONTENT_ROOT as ROOT
REGISTRY_PATH = ROOT / "stalls.json"
CACHE_DIR = ROOT / "content" / "stalls-cache"
WORKS_DIR = ROOT / "content" / "works"
COLLECTIONS_DIR = ROOT / "content" / "collections"

GDRIVE_FILE_RE = re.compile(r"drive\.google\.com/file/d/([A-Za-z0-9_-]+)")


def normalize_remote_url(url: str) -> str:
    """Converts common Google Drive share links into direct download URLs."""
    m = GDRIVE_FILE_RE.search(url)
    if m:
        return f"https://drive.google.com/uc?export=download&id={m.group(1)}"
    return url


def fetch_text(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(
        normalize_remote_url(url),
        headers={"User-Agent": "CactusPress-StallSync/1.0"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


def sync_remote_stall(entry: dict) -> str:
    sid = entry["id"]
    src_url = entry["sourceUrl"]
    cache_stall_dir = CACHE_DIR / sid
    cache_stall_dir.mkdir(parents=True, exist_ok=True)
    cache_manifest = cache_stall_dir / "stall.json"

    try:
        raw = fetch_text(src_url)
        manifest = json.loads(raw)
        if not manifest.get("name") or not isinstance(manifest.get("works"), list):
            raise ValueError("Invalid stall.json: missing 'name' or 'works' list.")
        cache_manifest.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    except Exception as exc:
        if cache_manifest.exists():
            manifest = json.loads(cache_manifest.read_text(encoding="utf-8"))
            print(f"[sync_stalls] WARN: remote '{sid}' unreachable ({exc}); using cached snapshot.", file=sys.stderr)
        else:
            print(f"[sync_stalls] WARN: remote '{sid}' unreachable ({exc}) and no cache exists; skipping.", file=sys.stderr)
            return "skipped"

    # Mirror remote works referenced by stall.json (published works only by default)
    item_list = []
    for pos, wref in enumerate(manifest.get("works", []), start=1):
        if str(wref.get("status", "published")).lower() != "published":
            continue
        wid = wref["id"]
        oai = wref["oai"]
        work_dir = WORKS_DIR / wid
        work_dir.mkdir(parents=True, exist_ok=True)
        if wref.get("workUrl"):
            w_url = urljoin(src_url, wref["workUrl"])
            try:
                w_raw = fetch_text(w_url)
                w_parsed = json.loads(w_raw)  # verify valid JSON
                if str(w_parsed.get("cactus:publicationStatus", "published")).lower() != "published":
                    continue
                (work_dir / "work.jsonld").write_text(w_raw, encoding="utf-8")
            except Exception as exc:
                print(f"[sync_stalls] WARN: failed to fetch work '{wid}' ({exc}); keeping existing.", file=sys.stderr)
        if wref.get("manuscriptUrl"):
            m_url = urljoin(src_url, wref["manuscriptUrl"])
            try:
                m_raw = fetch_text(m_url)
                (work_dir / "manuscript.md").write_text(m_raw, encoding="utf-8")
            except Exception as exc:
                print(f"[sync_stalls] WARN: failed to fetch manuscript '{wid}' ({exc}); keeping existing.", file=sys.stderr)
        item_list.append(
            {
                "@type": "ListItem",
                "position": pos,
                "item": {"@id": oai},
                "description": wref.get("curatorialNote", ""),
            }
        )

    # Mirror collection.jsonld for build_site.py
    col_dir = COLLECTIONS_DIR / sid
    col_dir.mkdir(parents=True, exist_ok=True)
    col_doc = {
        "@context": manifest.get("@context", ["https://schema.org", {"cactus": "https://cactuspress.eu/ns#"}]),
        "@id": manifest["@id"],
        "@type": ["Collection", "ItemList"],
        "identifier": manifest["@id"],
        "name": manifest["name"],
        "about": manifest.get("about", "Curated Cactus Stall"),
        "description": manifest.get("description", ""),
        "curator": manifest.get("curator", entry.get("curator", "Cactus Press")),
        "contact": manifest.get("contact", entry.get("contact", "")),
        "sourceUrl": src_url,
        "keywords": manifest.get("keywords", ["federated-stall"]),
        "itemListElement": item_list,
    }
    (col_dir / "collection.jsonld").write_text(json.dumps(col_doc, indent=2) + "\n", encoding="utf-8")
    return "synced-remote"


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync federated Cactus Press stalls from stalls.json")
    parser.add_argument("--offline", action="store_true", help="Skip remote HTTPS fetches (local stalls only)")
    args = parser.parse_args()

    if not REGISTRY_PATH.exists():
        print("[sync_stalls] No stalls.json registry found; using local content/collections/ directly.")
        return 0

    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    stalls = [s for s in reg.get("stalls", []) if s.get("active", True)]
    local_n = 0
    remote_n = 0
    for s in stalls:
        src = str(s.get("sourceUrl", "")).strip()
        if src.startswith(("http://", "https://")):
            if args.offline:
                print(f"[sync_stalls] Offline mode: skipping remote stall '{s['id']}' ({src})")
            else:
                sync_remote_stall(s)
                remote_n += 1
        else:
            local_manifest = (ROOT / src).resolve()
            if local_manifest.exists() and local_manifest.name == "stall.json":
                manifest = json.loads(local_manifest.read_text(encoding="utf-8"))
                stall_dir = local_manifest.parent
                item_list = []
                for pos, wref in enumerate(manifest.get("works", []), start=1):
                    wid = wref["id"]
                    oai = wref["oai"]
                    dst_w = WORKS_DIR / wid
                    dst_w.mkdir(parents=True, exist_ok=True)
                    if wref.get("workUrl"):
                        src_wf = (stall_dir / wref["workUrl"]).resolve()
                        dst_wf = dst_w / "work.jsonld"
                        if dst_wf.exists() and src_wf.exists():
                            # Keep the newer canonical copy (never clobber Mailroom edits with a stale stall copy)
                            if dst_wf.stat().st_mtime >= src_wf.stat().st_mtime:
                                src_wf.write_text(dst_wf.read_text(encoding="utf-8"), encoding="utf-8")
                            else:
                                dst_wf.write_text(src_wf.read_text(encoding="utf-8"), encoding="utf-8")
                        elif src_wf.exists():
                            dst_wf.write_text(src_wf.read_text(encoding="utf-8"), encoding="utf-8")
                    if wref.get("manuscriptUrl"):
                        src_mf = (stall_dir / wref["manuscriptUrl"]).resolve()
                        dst_mf = dst_w / "manuscript.md"
                        if dst_mf.exists() and src_mf.exists():
                            if dst_mf.stat().st_mtime >= src_mf.stat().st_mtime:
                                src_mf.write_text(dst_mf.read_text(encoding="utf-8"), encoding="utf-8")
                            else:
                                dst_mf.write_text(src_mf.read_text(encoding="utf-8"), encoding="utf-8")
                        elif src_mf.exists():
                            dst_mf.write_text(src_mf.read_text(encoding="utf-8"), encoding="utf-8")
                    item_list.append(
                        {
                            "@type": "ListItem",
                            "position": pos,
                            "item": {"@id": oai},
                            "description": wref.get("curatorialNote", ""),
                        }
                    )
                col_dir = COLLECTIONS_DIR / s["id"]
                col_dir.mkdir(parents=True, exist_ok=True)
                col_doc = {
                    "@context": manifest.get("@context", ["https://schema.org", {"cactus": "https://cactuspress.eu/ns#"}]),
                    "@id": manifest["@id"],
                    "@type": ["Collection", "ItemList"],
                    "identifier": manifest["@id"],
                    "name": manifest["name"],
                    "about": manifest.get("about", "Curated Cactus Stall"),
                    "description": manifest.get("description", ""),
                    "curator": manifest.get("curator", s.get("curator", "Cactus Press")),
                    "contact": manifest.get("contact", s.get("contact", "")),
                    "sourceUrl": src,
                    "keywords": manifest.get("keywords", ["cactus-stall"]),
                    "itemListElement": item_list,
                }
                (col_dir / "collection.jsonld").write_text(json.dumps(col_doc, indent=2) + "\n", encoding="utf-8")
            local_n += 1
    print(f"Federated stall sync complete ({local_n} local, {remote_n} remote stall(s) in stalls.json).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
