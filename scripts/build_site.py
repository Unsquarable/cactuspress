#!/usr/bin/env python3
"""Zero-dependency Cactus Static Site Generator (Modular Orchestrator).

Delegates page, feed, harvesting, CSS, and Exhibition Fair rendering to the
`portal/` package:
  - `portal/css.py`        — Books-Cactus & Fair stylesheet
  - `portal/markdown.py`   — Markdown, CSL-YAML references & Pandoc citations
  - `portal/common.py`     — `PortalContext`, page shell, share cards & feeds
  - `portal/standalone.py` — Manifesto, License, Privacy, Cactopedia, Intro, 404, Gift
  - `portal/work_pages.py` — Botanical Specimen Sheet, Reading Room, OAI-DC, share card
  - `portal/harvesting.py` — Collections, Atom/JSON/OPML, Horticulturalists, AI manifests, OAI-PMH, ResourceSync
  - `portal/fair.py`       — Exhibition Fair (`index.html`), modals, Cultivars & `search-index.json`
  - `portal/assets/fair.js`— Standalone client-side Fair interactivity script
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from cactus_paths import CONTENT_ROOT as ROOT, engine_path  # noqa: E402
from portal import (  # noqa: E402
    PortalContext,
    build_auxiliary_pages,
    build_collections_and_harvesting,
    build_css,
    build_editorial_pages,
    build_fair_landing,
    build_work_pages,
)
from portal.common import load_json  # noqa: E402

CONFIG_PATH = ROOT / "cactus.config.json"
TOKENS_PATH = engine_path("design", "brand-tokens.json")
WORKS_DIR = ROOT / "content" / "works"
COLLECTIONS_DIR = ROOT / "content" / "collections"
PAGES_DIR = ROOT / "content" / "pages"
DIST_COVERS_DIR = ROOT / "dist" / "covers"
DIST_BOOKS_DIR = ROOT / "dist" / "books"
DIST_VIGNETTES_DIR = ROOT / "dist" / "vignettes"
SITE_DIR = ROOT / "dist" / "site"


def main() -> int:
    config = load_json(CONFIG_PATH)
    tokens = load_json(TOKENS_PATH)
    pub = config["publisher"]
    base_url = pub["baseUrl"].rstrip("/")
    oai_prefix = pub["oaiPrefix"]
    repo_url = pub.get("repo", "https://github.com/Unsquarable/cactuspress")
    contact_email = pub.get("contact", f"editors@{pub['domain']}")

    if SITE_DIR.exists():
        shutil.rmtree(SITE_DIR)
    (SITE_DIR / "assets").mkdir(parents=True, exist_ok=True)
    (SITE_DIR / "feeds").mkdir(parents=True, exist_ok=True)
    (SITE_DIR / "assets" / "cactus.css").write_text(build_css(tokens), encoding="utf-8")

    include_drafts = "--include-drafts" in sys.argv

    # Load published works (skipping 'draft' / 'in-review' unless --include-drafts is passed)
    works: dict[str, dict] = {}
    work_slug_by_oai: dict[str, str] = {}
    skipped_drafts = 0
    for p in sorted(WORKS_DIR.iterdir()):
        if p.is_dir() and not p.name.startswith(".") and (p / "work.jsonld").exists():
            w = load_json(p / "work.jsonld")
            pub_status = str(w.get("cactus:publicationStatus", "published")).lower()
            if not include_drafts and pub_status != "published":
                skipped_drafts += 1
                continue
            works[p.name] = w
            work_slug_by_oai[w["@id"]] = p.name
    if skipped_drafts:
        print(
            f"[build_site] Skipped {skipped_drafts} unpublished work(s) (draft/in-review). "
            "Pass --include-drafts to preview them."
        )

    # Load all collections (enriched with federated curator metadata from stalls.json)
    stalls_reg_by_id: dict[str, dict] = {}
    reg_path = ROOT / "stalls.json"
    if reg_path.exists():
        try:
            for st in json.loads(reg_path.read_text(encoding="utf-8")).get("stalls", []):
                stalls_reg_by_id[st.get("id", "")] = st
        except Exception:
            pass

    collections: dict[str, dict] = {}
    work_to_collections: dict[str, list[tuple[str, dict]]] = {slug: [] for slug in works}
    for p in sorted(COLLECTIONS_DIR.iterdir()):
        if p.is_dir() and not p.name.startswith("."):
            c = load_json(p / "collection.jsonld")
            reg_meta = stalls_reg_by_id.get(p.name) or {}
            if reg_meta.get("curator") and not c.get("curator"):
                c["curator"] = reg_meta["curator"]
            if reg_meta.get("sourceUrl") and not c.get("sourceUrl"):
                c["sourceUrl"] = reg_meta["sourceUrl"]
            collections[p.name] = c
            for entry in c.get("itemListElement", []):
                ref_oai = entry.get("item", {}).get("@id", "")
                if ref_oai in work_slug_by_oai:
                    work_to_collections[work_slug_by_oai[ref_oai]].append((p.name, c))

    ctx = PortalContext(
        root=ROOT,
        site_dir=SITE_DIR,
        works_dir=WORKS_DIR,
        collections_dir=COLLECTIONS_DIR,
        pages_dir=PAGES_DIR,
        dist_covers_dir=DIST_COVERS_DIR,
        dist_books_dir=DIST_BOOKS_DIR,
        dist_vignettes_dir=DIST_VIGNETTES_DIR,
        config=config,
        tokens=tokens,
        pub=pub,
        base_url=base_url,
        contact_email=contact_email,
        oai_prefix=oai_prefix,
        repo_url=repo_url,
        works=works,
        work_slug_by_oai=work_slug_by_oai,
        collections=collections,
        work_to_collections=work_to_collections,
    )

    build_editorial_pages(ctx)
    build_work_pages(ctx)
    build_collections_and_harvesting(ctx)
    build_fair_landing(ctx)
    build_auxiliary_pages(ctx)

    # GitHub Pages custom domain & bypass Jekyll
    if pub.get("domain"):
        (SITE_DIR / "CNAME").write_text(f"{pub['domain'].strip()}\n", encoding="utf-8")
    (SITE_DIR / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built static Cactus portal -> {SITE_DIR} ({len(works)} work(s), {len(collections)} collection(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
