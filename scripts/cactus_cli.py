#!/usr/bin/env python3
"""Cactus Press Editor CLI (`cactus_cli.py`).

Zero-dependency helper for editors (and the standalone Mailroom agent) to manage
works, collections, and external republication links without hand-editing JSON-LD.

Commands:
  new-work    Scaffold a new work with canonical OAI ID + manuscript template
  curate      Add or update a work in a collection with a dedicated per-entry description
  add-spread  Add/update an external republication link & map audience to animation stage
  build       Run the full Cactus build & validation pipeline
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from cactus_paths import CONTENT_ROOT as ROOT
CONFIG_PATH = ROOT / "cactus.config.json"
WORKS_DIR = ROOT / "content" / "works"
COLLECTIONS_DIR = ROOT / "content" / "collections"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return re.sub(r"-{2,}", "-", slug) or "untitled-cactus"


def growth_stage_for_audience(audience: int | None, config: dict) -> tuple[str, str]:
    stages = sorted(config["spreadGrowthStages"], key=lambda s: int(s["minAudience"]))
    chosen = stages[0]
    count = audience if audience is not None else 0
    for st in stages:
        if count >= int(st["minAudience"]):
            chosen = st
    return chosen["stage"], chosen["animation"]


def next_oai_id(parent_dir: Path) -> str:
    year = date.today().year
    prefix = f"{year}-"
    max_num = 0
    if parent_dir.exists():
        for p in parent_dir.iterdir():
            if p.is_dir() and p.name.startswith(prefix):
                tail = p.name[len(prefix):]
                if tail.isdigit():
                    max_num = max(max_num, int(tail))
    return f"{year}-{max_num + 1:04d}"


def cmd_new_work(args: argparse.Namespace) -> int:
    config = load_json(CONFIG_PATH)
    slug = args.slug or next_oai_id(WORKS_DIR)
    work_dir = WORKS_DIR / slug
    if work_dir.exists() and not args.force:
        print(f"Error: work '{slug}' already exists at {work_dir}", file=sys.stderr)
        return 1

    oai_prefix = config["publisher"]["oaiPrefix"]
    oai = f"{oai_prefix}:work/{slug}"
    today = date.today().isoformat()
    tags = [t.strip() for t in (args.tags or "non-disciplinary").split(",") if t.strip()]
    raw_authors = [a.strip() for a in re.split(r"[,;]+", args.author or "") if a.strip()] or ["Anonymous Gardener"]
    author_objs: list[dict] = []
    author_names: list[str] = []
    for entry in raw_authors:
        m_id = re.match(r"^(.*?)\s*\(([^)]+)\)\s*$", entry)
        if m_id:
            nm = m_id.group(1).strip() or entry
            ident = m_id.group(2).strip()
            if re.match(r"^\d{4}-\d{4}-\d{4}-\d{3}[\dXx]$", ident):
                ident = f"https://orcid.org/{ident.upper()}"
            obj: dict = {"@type": "Person", "name": nm}
            if ident.startswith("http://") or ident.startswith("https://"):
                obj["sameAs"] = ident
            author_objs.append(obj)
            author_names.append(nm)
        else:
            author_objs.append({"@type": "Person", "name": entry})
            author_names.append(entry)
    author_obj = author_objs[0] if len(author_objs) == 1 else author_objs
    author_display = ", ".join(author_names)

    work_jsonld = {
        "@context": [
            "https://schema.org",
            {"cactus": config["publisher"]["namespace"]},
        ],
        "@id": oai,
        "@type": args.type,
        "identifier": oai,
        "name": args.title,
        "description": args.description or f"A non-disciplinary Cactus Press work by {author_display}.",
        **({"abstract": args.abstract} if getattr(args, "abstract", None) else {}),
        "author": author_obj,
        "datePublished": today,
        "inLanguage": args.lang,
        "license": config["license"]["url"],
        "cactus:licenseRider": config["license"]["rider"],
        "keywords": tags,
        "cactus:speciesType": getattr(args, "species", "cactus") or "cactus",
        "cactus:publicationStatus": "draft",
        **(
            {
                "cactus:vineTrail": [
                    {
                        "title": "First Scattered Fragment (Replace Me)",
                        "year": date.today().year - 2,
                        "venue": "Journal or Conference A",
                        "kind": "paper",
                        "url": "",
                        "access": "paywalled",
                        "whatWasPruned": "Describe what core claim was trimmed or softened here.",
                        "localAppendix": "",
                    },
                    {
                        "title": "Second Scattered Fragment (Replace Me)",
                        "year": date.today().year - 1,
                        "venue": "Edited Volume or Talk B",
                        "kind": "chapter",
                        "url": "",
                        "access": "open",
                        "whatWasPruned": "Describe how the argument had to be stretched across venues.",
                        "localAppendix": "",
                    },
                    {
                        "title": "Third Scattered Fragment (Replace Me)",
                        "year": date.today().year,
                        "venue": "Workshop or Intervention C",
                        "kind": "talk",
                        "url": "",
                        "access": "talk",
                        "whatWasPruned": "Describe what only becomes visible when read alongside the other cuttings.",
                        "localAppendix": "",
                    },
                ]
            }
            if (getattr(args, "species", "cactus") == "vine")
            else {}
        ),
        "cactus:aiReadiness": {
            "aiWelcome": True,
            "rawMarkdownUrl": f"/oai/work/{slug}/raw.md",
            "toneNotes": args.tone or "Playful, non-disciplinary Cactus Press voice; metaphors are figurative.",
            "lastAiReview": today,
        },
        "interactionStatistic": [
            {"@type": "InteractionCounter", "interactionType": "cactus:HumanReadAction", "userInteractionCount": 0},
            {"@type": "InteractionCounter", "interactionType": "cactus:AIReadAction", "userInteractionCount": 0},
            {"@type": "InteractionCounter", "interactionType": "cactus:BleedTickled", "userInteractionCount": 0},
            {"@type": "InteractionCounter", "interactionType": "cactus:BleedScratched", "userInteractionCount": 0},
            {"@type": "InteractionCounter", "interactionType": "cactus:BleedBled", "userInteractionCount": 0},
            {"@type": "InteractionCounter", "interactionType": "cactus:BleedImpaled", "userInteractionCount": 0},
        ],
        "cactus:edginess": {
            "score": 2.0,
            "label": "Paper Cut",
            "dominantLevel": "scratched",
        },
        "sameAs": [],
        "cactus:spread": [],
    }

    authors_yaml = "\n".join(f"  - {json.dumps(a)}" for a in author_names)
    tags_yaml = ", ".join(json.dumps(t) for t in tags)
    manuscript_md = f"""---
oai: {oai}
title: {json.dumps(args.title)}
authors:
{authors_yaml}
keywords: [{tags_yaml}]
lang: {json.dumps(args.lang)}
date: {json.dumps(today)}
license: "{config['license']['spdx']} + Handle With Caution"
ai_welcome: true
---

# {args.title} {{#sec-1}}

Write your opening section here. Keep headings anchored with `{{#sec-N}}` so both human and AI readers can cite exact passages.

## Second Section {{#sec-2}}

Add your next prickly thought here.
"""

    write_json(work_dir / "work.jsonld", work_jsonld)
    (work_dir / "manuscript.md").write_text(manuscript_md, encoding="utf-8")
    print(f"Created work '{slug}' ({oai}) -> {work_dir}")
    return 0


def cmd_curate(args: argparse.Namespace) -> int:
    config = load_json(CONFIG_PATH)
    oai_prefix = config["publisher"]["oaiPrefix"]
    work_oai = f"{oai_prefix}:work/{args.work}"
    if not (WORKS_DIR / args.work / "work.jsonld").exists():
        print(f"Error: work '{args.work}' not found.", file=sys.stderr)
        return 1

    col_path = COLLECTIONS_DIR / args.collection / "collection.jsonld"
    if col_path.exists():
        col = load_json(col_path)
    else:
        col_oai = f"{oai_prefix}:collection/{args.collection}"
        col = {
            "@context": ["https://schema.org", {"cactus": config["publisher"]["namespace"]}],
            "@id": col_oai,
            "@type": ["Collection", "ItemList"],
            "identifier": col_oai,
            "name": args.name or args.collection.replace("-", " ").title(),
            "about": args.theme or "Curated non-disciplinary Cactus stall.",
            "description": args.intro or "A curated Cactus Press collection.",
            "keywords": [t.strip() for t in (args.tags or "curated").split(",") if t.strip()],
            "itemListElement": [],
        }

    entries = col.setdefault("itemListElement", [])
    updated = False
    for entry in entries:
        if entry.get("item", {}).get("@id") == work_oai:
            entry["description"] = args.note
            updated = True
            break
    if not updated:
        entries.append(
            {
                "@type": "ListItem",
                "position": len(entries) + 1,
                "item": {"@id": work_oai},
                "description": args.note,
            }
        )

    write_json(col_path, col)
    action = "Updated" if updated else "Added"
    print(f"{action} '{args.work}' in collection '{args.collection}' -> {col_path}")
    return 0


def cmd_add_spread(args: argparse.Namespace) -> int:
    config = load_json(CONFIG_PATH)
    work_path = WORKS_DIR / args.work / "work.jsonld"
    if not work_path.exists():
        print(f"Error: work '{args.work}' not found.", file=sys.stderr)
        return 1

    work = load_json(work_path)
    stage, anim = growth_stage_for_audience(args.audience, config)
    today = date.today().isoformat()

    same_as = work.setdefault("sameAs", [])
    if args.url not in same_as:
        same_as.append(args.url)

    spreads = work.setdefault("cactus:spread", [])
    entry = {
        "platform": args.platform,
        "url": args.url,
        "audienceCount": args.audience if args.audience is not None else 0,
        "audienceMetric": args.metric,
        "counterSource": args.source,
        "lastChecked": today,
        "growthStage": stage,
        "animation": anim,
    }
    replaced = False
    for i, existing in enumerate(spreads):
        if existing.get("url") == args.url:
            spreads[i] = entry
            replaced = True
            break
    if not replaced:
        spreads.append(entry)

    write_json(work_path, work)
    print(f"Mapped '{args.platform}' ({args.url}) -> stage={stage}, animation={anim} in {work_path}")
    return 0


def cmd_add_observation(args: argparse.Namespace) -> int:
    work_path = WORKS_DIR / args.work / "work.jsonld"
    if not work_path.exists():
        print(f"Error: work '{args.work}' not found.", file=sys.stderr)
        return 1
    work = load_json(work_path)
    obs = work.setdefault("cactus:wildObservations", [])
    obs.append(
        {
            "venue": args.venue,
            "year": args.year,
            "incidentType": args.incident,
            "quote": args.quote,
            "fieldNote": args.note or "",
        }
    )
    write_json(work_path, work)
    print(f"Recorded Observation in the Wild ({args.incident}) for '{args.work}' -> {work_path}")
    return 0


def cmd_domesticate(args: argparse.Namespace) -> int:
    work_path = WORKS_DIR / args.work / "work.jsonld"
    if not work_path.exists():
        print(f"Error: work '{args.work}' not found.", file=sys.stderr)
        return 1
    work = load_json(work_path)
    work["cactus:domesticated"] = {
        "status": "sold-out",
        "acquirer": args.acquirer,
        "year": args.year,
        "badEnding": args.ending,
        "newUrl": args.url,
    }
    write_json(work_path, work)
    print(f"Marked '{args.work}' as SOLD OUT / DOMESTICATED by {args.acquirer} -> {work_path}")
    return 0


def cmd_build(_: argparse.Namespace) -> int:
    return subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")]).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Cactus Press Editor CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_new = sub.add_parser("new-work", help="Scaffold a new work")
    p_new.add_argument("--title", required=True)
    p_new.add_argument("--author", required=True)
    p_new.add_argument("--slug", default=None)
    p_new.add_argument("--description", default=None)
    p_new.add_argument("--abstract", default=None)
    p_new.add_argument("--tags", default="non-disciplinary")
    p_new.add_argument("--tone", default=None)
    p_new.add_argument("--type", default="Book", choices=("Book", "Article", "CreativeWork", "VisualArtwork"))
    p_new.add_argument("--species", default="cactus", choices=("cactus", "vine"), help="Wild botanical species (cactus or vine)")
    p_new.add_argument("--lang", default="en")
    p_new.add_argument("--force", action="store_true")
    p_new.set_defaults(func=cmd_new_work)

    p_cur = sub.add_parser("curate", help="Add or update a work inside a collection")
    p_cur.add_argument("--collection", required=True)
    p_cur.add_argument("--work", required=True)
    p_cur.add_argument("--note", required=True, help="Dedicated per-entry description for this collection")
    p_cur.add_argument("--name", default=None, help="Collection display name (if creating new)")
    p_cur.add_argument("--theme", default=None)
    p_cur.add_argument("--intro", default=None)
    p_cur.add_argument("--tags", default=None)
    p_cur.set_defaults(func=cmd_curate)

    p_sp = sub.add_parser("add-spread", help="Add/update external republication link & audience counter")
    p_sp.add_argument("--work", required=True)
    p_sp.add_argument("--platform", required=True)
    p_sp.add_argument("--url", required=True)
    p_sp.add_argument("--audience", type=int, default=0)
    p_sp.add_argument("--metric", default="reads")
    p_sp.add_argument("--source", default="manual", choices=("api", "manual", "none"))
    p_sp.set_defaults(func=cmd_add_spread)

    p_obs = sub.add_parser("add-observation", help="Record a rejection as an Observation in the Wild")
    p_obs.add_argument("--work", required=True)
    p_obs.add_argument("--venue", required=True, help="Journal, publisher, or committee name")
    p_obs.add_argument("--year", type=int, default=date.today().year)
    p_obs.add_argument(
        "--incident",
        default="stepped_on",
        choices=("stepped_on", "sat_on", "hugged", "dropped_in_lap", "tripped_into"),
    )
    p_obs.add_argument("--quote", required=True, help="Rejection quote or summary")
    p_obs.add_argument("--note", default="", help="Optional field note")
    p_obs.set_defaults(func=cmd_add_observation)

    p_dom = sub.add_parser("domesticate", help="Mark a work as Sold Out / Domesticated by a proper publisher")
    p_dom.add_argument("--work", required=True)
    p_dom.add_argument("--acquirer", required=True, help="Publisher, journal, or corporation name")
    p_dom.add_argument("--year", type=int, default=date.today().year)
    p_dom.add_argument("--ending", required=True, help="Tragic/corny bad ending description")
    p_dom.add_argument("--url", required=True, help="URL to the domesticated edition")
    p_dom.set_defaults(func=cmd_domesticate)

    p_b = sub.add_parser("build", help="Run full Cactus build pipeline")
    p_b.set_defaults(func=cmd_build)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
