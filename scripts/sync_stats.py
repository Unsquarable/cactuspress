#!/usr/bin/env python3
"""Sync Human + AI reader counts and Bleed Scale feedback into static work.jsonld.

Usage:
  python3 scripts/sync_stats.py --bleed-log data/bleed-events.jsonl --access-log access.log [--dry-run]
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from cactus_paths import CONTENT_ROOT as ROOT
CONFIG_PATH = ROOT / "cactus.config.json"
WORKS_DIR = ROOT / "content" / "works"

AI_UA_RE = re.compile(
    r"(gptbot|chatgpt-user|oai-searchbot|claudebot|claude-web|anthropic-ai|"
    r"perplexitybot|google-extended|ccbot|applebot-extended|bytespider|mcp|agent)",
    re.IGNORECASE,
)
WORK_PATH_RE = re.compile(r'"GET\s+/oai/work/([a-z0-9-]+)/([^"\s]*)\s+HTTP')
UA_RE = re.compile(r'"([^"]*)"\s*$')


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def parse_access_log(log_path: Path) -> tuple[Counter, Counter]:
    human_reads: Counter = Counter()
    ai_reads: Counter = Counter()
    if not log_path or not log_path.exists():
        return human_reads, ai_reads

    for line in log_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m_path = WORK_PATH_RE.search(line)
        if not m_path:
            continue
        slug, sub = m_path.group(1), m_path.group(2)
        m_ua = UA_RE.search(line)
        ua = m_ua.group(1) if m_ua else ""

        if AI_UA_RE.search(ua) or sub in ("raw.md", "work.jsonld"):
            ai_reads[slug] += 1
        elif sub in ("", "index.html"):
            human_reads[slug] += 1
    return human_reads, ai_reads


def parse_bleed_log(log_path: Path) -> dict[str, Counter]:
    votes: dict[str, Counter] = {}
    if not log_path or not log_path.exists():
        return votes

    for line in log_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        ev = json.loads(line)
        oai = ev.get("oai", "")
        lvl = ev.get("level", "")
        if oai and lvl:
            votes.setdefault(oai, Counter())[lvl] += 1
    return votes


def set_counter(stats: list[dict], interaction_type: str, delta: int) -> int:
    for item in stats:
        if item.get("interactionType") == interaction_type:
            item["userInteractionCount"] = int(item.get("userInteractionCount", 0)) + delta
            return item["userInteractionCount"]
    stats.append(
        {
            "@type": "InteractionCounter",
            "interactionType": interaction_type,
            "userInteractionCount": delta,
        }
    )
    return delta


def recompute_edginess(stats: list[dict], bleed_scale: list[dict]) -> dict | None:
    total_votes = 0
    weighted_sum = 0
    best_count = -1
    best_item = None

    for b in bleed_scale:
        count = 0
        for s in stats:
            if s.get("interactionType") == b["interactionType"]:
                count = int(s.get("userInteractionCount", 0))
                break
        total_votes += count
        weighted_sum += count * int(b["level"])
        if count > best_count:
            best_count = count
            best_item = b

    if total_votes == 0 or best_item is None:
        return None
    return {
        "score": round(weighted_sum / total_votes, 2),
        "label": best_item["label"],
        "dominantLevel": best_item["code"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync Human+AI reader stats & Bleed feedback into work.jsonld")
    parser.add_argument("--access-log", type=Path, default=None, help="Nginx/Caddy combined access log")
    parser.add_argument("--bleed-log", type=Path, default=None, help="JSONL file from bleed_api.py")
    parser.add_argument("--dry-run", action="store_true", help="Print changes without modifying work.jsonld")
    args = parser.parse_args()

    config = load_json(CONFIG_PATH)
    bleed_scale = config["bleedScale"]
    code_to_type = {b["code"]: b["interactionType"] for b in bleed_scale}

    human_reads, ai_reads = parse_access_log(args.access_log)
    bleed_votes = parse_bleed_log(args.bleed_log)

    updated = 0
    for p in sorted(WORKS_DIR.iterdir()):
        jp = p / "work.jsonld"
        if not (p.is_dir() and jp.exists()):
            continue
        work = load_json(jp)
        oai = work["@id"]
        slug = p.name

        h_delta = human_reads.get(slug, 0)
        a_delta = ai_reads.get(slug, 0)
        b_counts = bleed_votes.get(oai, Counter())

        if not (h_delta or a_delta or b_counts):
            continue

        stats = work.setdefault("interactionStatistic", [])
        if h_delta:
            set_counter(stats, "cactus:HumanReadAction", h_delta)
        if a_delta:
            set_counter(stats, "cactus:AIReadAction", a_delta)
        for code, count in b_counts.items():
            if code in code_to_type:
                set_counter(stats, code_to_type[code], count)

        edg = recompute_edginess(stats, bleed_scale)
        if edg:
            work["cactus:edginess"] = edg

        updated += 1
        mode = "[DRY-RUN] " if args.dry_run else ""
        print(
            f"{mode}Updated '{slug}': +{h_delta} human, +{a_delta} AI, "
            f"bleed={dict(b_counts)} -> edginess={work.get('cactus:edginess')}"
        )
        if not args.dry_run:
            jp.write_text(json.dumps(work, indent=2) + "\n", encoding="utf-8")

    if updated == 0:
        print("No new stats or bleed events to sync.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
