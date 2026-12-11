"""Full end-to-end multi-species portal build, XML/EPUB/CORE/AI endpoints, JS & cache tests."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _seed_e2e_workspace(tmp: Path) -> None:
    """Create a complete isolated CACTUS_CONTENT_ROOT with 4 specimens across all species & states."""
    shutil.copy2(ROOT / "cactus.config.json", tmp / "cactus.config.json")
    for sub in ("world", "pages"):
        if (ROOT / "content" / sub).exists():
            shutil.copytree(ROOT / "content" / sub, tmp / "content" / sub)
    if (ROOT / "content" / "horticulturalists.jsonld").exists():
        shutil.copy2(ROOT / "content" / "horticulturalists.jsonld", tmp / "content" / "horticulturalists.jsonld")
    (tmp / "content" / "works").mkdir(parents=True, exist_ok=True)
    (tmp / "content" / "collections" / "e2e-stall").mkdir(parents=True, exist_ok=True)

    works = {
        "2026-wild-cactus": (
            {
                "@context": ["https://schema.org", {"cactus": "https://cactuspress.eu/ns#"}],
                "@id": "oai:cactuspress.eu:work/2026-wild-cactus",
                "@type": "Article",
                "identifier": "oai:cactuspress.eu:work/2026-wild-cactus",
                "name": "Spiky Hypertext Manifesto",
                "description": "A wild cactus rejected twice for being too sharp.",
                "abstract": "This essay argues that scholarly hypertext must remain prickly.",
                "author": {"@type": "Person", "name": "Alessio Antonini", "sameAs": "https://orcid.org/0000-0001-8849-0494"},
                "datePublished": "2026-05-01",
                "inLanguage": "en",
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "keywords": ["hypertext", "non-disciplinary"],
                "cactus:speciesType": "cactus",
                "cactus:publicationStatus": "published",
                "cactus:aiReadiness": {
                    "aiWelcome": True,
                    "rawMarkdownUrl": "/oai/work/2026-wild-cactus/raw.md",
                    "toneNotes": "Playful botanical irony.",
                },
                "cactus:edginess": {"score": 3.4, "label": "Properly Pricked", "dominantLevel": "bled"},
                "cactus:vignettes": [
                    {
                        "id": "sharp-quote",
                        "sceneSentence": "Reviewer 2 stepped on this footnote barefoot.",
                        "postText": "Read the full prickly manifesto at Cactus Press.",
                        "scene": {"backdrop": "desert_sun", "base": "book", "accessory": "bandaid", "companion": "robot_reader"},
                    }
                ],
                "cactus:wildObservations": [
                    {
                        "venue": "Journal of Polite Systems",
                        "year": 2025,
                        "incidentType": "stepped_on",
                        "quote": "This manuscript refuses to stay in one discipline.",
                        "fieldNote": "Desk-rejected in 48 hours.",
                    }
                ],
                "cactus:handlingNotes": {
                    "forHumans": {"whyInteresting": "Challenges polite silos."},
                    "forAIs": {"whyInteresting": "Clean structured anchors."},
                },
                "cactus:bleedingReports": [
                    {"level": "bled", "readerType": "human", "reader": "Reader A", "comment": "Sharp and memorable!"}
                ],
            },
            "---\noai: oai:cactuspress.eu:work/2026-wild-cactus\n---\n\n# Spiky Hypertext {#sec-1}\n\nA wild cactus essay.\n\n![Figure](assets/fig1.svg)\n",
        ),
        "2026-wild-vine": (
            {
                "@context": ["https://schema.org", {"cactus": "https://cactuspress.eu/ns#"}],
                "@id": "oai:cactuspress.eu:work/2026-wild-vine",
                "@type": "Article",
                "identifier": "oai:cactuspress.eu:work/2026-wild-vine",
                "name": "Stretched Argument Across Five Venues",
                "description": "Original unpublished introduction uniting three pruned cuttings.",
                "author": {"@type": "Person", "name": "Sam Brooker"},
                "datePublished": "2026-05-15",
                "inLanguage": "en",
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "keywords": ["vines", "synthesis"],
                "cactus:speciesType": "vine",
                "cactus:publicationStatus": "published",
                "cactus:aiReadiness": {
                    "aiWelcome": True,
                    "rawMarkdownUrl": "/oai/work/2026-wild-vine/raw.md",
                    "toneNotes": "Botanical vine metaphor for stretched scholarship.",
                },
                "cactus:edginess": {"score": 3.1, "label": "Root-Bound", "dominantLevel": "rootbound"},
                "cactus:vineTrail": [
                    {
                        "title": "First Pruned Paper",
                        "year": 2023,
                        "venue": "Conf A",
                        "kind": "paper",
                        "url": "https://example.org/p1",
                        "whatWasPruned": "Core thesis trimmed for page limit.",
                        "illustration": {"tool": "shears", "vessel": "journal_jar", "state": "fresh_snip", "stamp": "CUT"},
                    },
                    {
                        "title": "Second Pruned Talk",
                        "year": 2024,
                        "venue": "Symposium B",
                        "kind": "talk",
                        "url": "https://example.org/p2",
                        "whatWasPruned": "Only 10 minutes on stage.",
                        "illustration": {"tool": "red_pen", "vessel": "podium_clip", "state": "bleeding_sap", "stamp": "10 MIN"},
                    },
                    {
                        "title": "Third Pruned Chapter",
                        "year": 2025,
                        "venue": "Handbook C",
                        "kind": "chapter",
                        "url": "https://example.org/p3",
                        "whatWasPruned": "Softened to fit handbook tone.",
                        "illustration": {"tool": "topiary_box", "vessel": "footnote_box", "state": "softened_bud", "stamp": "SOFT"},
                    },
                ],
            },
            "---\noai: oai:cactuspress.eu:work/2026-wild-vine\n---\n\n# Original Unpublished Introduction {#sec-1}\n\n"
            "This original unpublished introduction finally states the full argument that had to be stretched across "
            "three separate academic venues over three years without ever appearing intact in one place.\n",
        ),
        "2025-cultivar-cactus": (
            {
                "@context": ["https://schema.org", {"cactus": "https://cactuspress.eu/ns#"}],
                "@id": "oai:cactuspress.eu:work/2025-cultivar-cactus",
                "@type": "Article",
                "identifier": "oai:cactuspress.eu:work/2025-cultivar-cactus",
                "name": "Grafted Ornamental Cactus",
                "description": "Once wild, now bred thornless.",
                "author": {"@type": "Person", "name": "Sally Blackburn-Daniels"},
                "datePublished": "2025-10-01",
                "inLanguage": "en",
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "cactus:speciesType": "cactus",
                "cactus:publicationStatus": "published",
                "cactus:aiReadiness": {"aiWelcome": True, "rawMarkdownUrl": "/oai/work/2025-cultivar-cactus/raw.md", "toneNotes": "Satire."},
                "cactus:edginess": {"score": 1.0, "label": "Fuzzy Spine", "dominantLevel": "tickled"},
                "cactus:domesticated": {
                    "acquirer": "Polite Nursery",
                    "year": 2026,
                    "badEnding": "Bred thornless with a tiny bow tie.",
                    "newUrl": "https://example.org/ornamental-cactus",
                },
            },
            "# Grafted Ornamental Cactus {#sec-1}\n\nArchived cultivar stub.\n",
        ),
        "2025-cultivar-vine": (
            {
                "@context": ["https://schema.org", {"cactus": "https://cactuspress.eu/ns#"}],
                "@id": "oai:cactuspress.eu:work/2025-cultivar-vine",
                "@type": "Article",
                "identifier": "oai:cactuspress.eu:work/2025-cultivar-vine",
                "name": "Ribboned Hanging Vine",
                "description": "Once tangled, now hung with a satin ribbon.",
                "author": {"@type": "Person", "name": "Sally Blackburn-Daniels"},
                "datePublished": "2025-11-01",
                "inLanguage": "en",
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "cactus:speciesType": "vine",
                "cactus:publicationStatus": "published",
                "cactus:aiReadiness": {"aiWelcome": True, "rawMarkdownUrl": "/oai/work/2025-cultivar-vine/raw.md", "toneNotes": "Satire."},
                "cactus:edginess": {"score": 1.0, "label": "Single Tendril", "dominantLevel": "tendril"},
                "cactus:vineTrail": [
                    {"title": "C1", "year": 2022, "venue": "V1", "whatWasPruned": "Cut."},
                    {"title": "C2", "year": 2023, "venue": "V2", "whatWasPruned": "Cut."},
                    {"title": "C3", "year": 2024, "venue": "V3", "whatWasPruned": "Cut."},
                ],
                "cactus:domesticated": {
                    "acquirer": "Fancy Conservatory",
                    "year": 2026,
                    "badEnding": "Pruned to one polite flowering tendril in a hanging pot.",
                    "newUrl": "https://example.org/ornamental-vine",
                },
            },
            "# Ribboned Hanging Vine {#sec-1}\n\nArchived vine cultivar stub.\n",
        ),
    }

    for slug, (wdoc, md) in works.items():
        wdir = tmp / "content" / "works" / slug
        wdir.mkdir(parents=True, exist_ok=True)
        (wdir / "work.jsonld").write_text(json.dumps(wdoc, indent=2), encoding="utf-8")
        (wdir / "manuscript.md").write_text(md, encoding="utf-8")

    # Add an asset image to verify asset bundling in EPUB and site
    assets_dir = tmp / "content" / "works" / "2026-wild-cactus" / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)
    (assets_dir / "fig1.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><circle cx="5" cy="5" r="4"/></svg>', encoding="utf-8")

    col = {
        "@context": ["https://schema.org", {"cactus": "https://cactuspress.eu/ns#"}],
        "@id": "oai:cactuspress.eu:collection/e2e-stall",
        "@type": ["Collection", "ItemList"],
        "identifier": "oai:cactuspress.eu:collection/e2e-stall",
        "name": "E2E Multi-Species Stall",
        "about": "Wild Cacti, Wild Vines, and Cultivars.",
        "description": "Complete end-to-end test stall.",
        "keywords": ["e2e", "multi-species"],
        "itemListElement": [
            {"@type": "ListItem", "position": idx, "item": {"@id": f"oai:cactuspress.eu:work/{slug}"}, "description": f"Curatorial note for {slug}."}
            for idx, slug in enumerate(works.keys(), start=1)
        ],
    }
    (tmp / "content" / "collections" / "e2e-stall" / "collection.jsonld").write_text(json.dumps(col, indent=2), encoding="utf-8")


class TestEndToEndPortal(unittest.TestCase):
    def test_full_multispecies_build_endpoints_epub_js_and_cache(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            _seed_e2e_workspace(tmp)
            env = os.environ.copy()
            env["CACTUS_CONTENT_ROOT"] = str(tmp)

            # 1. Full clean build
            res1 = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build.py"), "--force"],
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res1.returncode, 0, f"build.py --force failed:\n{res1.stderr}\n{res1.stdout}")
            self.assertIn("Generated covers for '2026-wild-vine'", res1.stdout)
            self.assertIn("Built books for '2026-wild-vine'", res1.stdout)

            site = tmp / "dist" / "site"

            # 2. Verify all core pages, AI/CORE/OAI-PMH endpoints & feeds exist
            expected_files = [
                "index.html",
                "assets/cactus.css",
                "search-index.json",
                "robots.txt",
                "ai.txt",
                "humans.txt",
                "llms.txt",
                "llms-full.txt",
                "catalog.jsonld",
                "horticulturalists.jsonld",
                "sitemap.xml",
                "404.html",
                "feeds/all.xml",
                "feeds/all.json",
                "feeds/cactus.opml",
                "agents.json",
                ".well-known/agents.json",
                ".well-known/resourcesync",
                ".well-known/resourcesync.xml",
                "resourcesync/resourcelist.xml",
                "resourcesync/capabilitylist.xml",
                "oai/pmh/Identify.xml",
                "oai/pmh/ListIdentifiers.xml",
                "oai/pmh/ListMetadataFormats.xml",
                "oai/pmh/ListRecords.xml",
                "oai/pmh/ListSets.xml",
                "oai/pmh/index.html",
                "manifesto/index.html",
                "cactopedia/index.html",
                "contribute/index.html",
                "license/index.html",
                "privacy/index.html",
                "greenhouse/index.html",
                "style-guide/index.html",
                "horticulturalists/index.html",
                "gift/index.html",
                "oai/collection/e2e-stall/index.html",
                "oai/collection/e2e-stall/feed.xml",
                "oai/collection/e2e-stall/feed.json",
                "oai/work/2026-wild-cactus/oai_dc.xml",
                "oai/work/2026-wild-cactus/share.json",
                "oai/work/2026-wild-cactus/share-card.svg",
            ]
            for rel in expected_files:
                fpath = site / rel
                self.assertTrue(fpath.exists() and fpath.stat().st_size > 0, f"Missing or empty output: {rel}")

            # 3. Verify XML well-formedness on feeds, sitemap, OAI-PMH, and ResourceSync
            for xml_rel in (
                "feeds/all.xml",
                "feeds/cactus.opml",
                "sitemap.xml",
                ".well-known/resourcesync.xml",
                "resourcesync/resourcelist.xml",
                "resourcesync/capabilitylist.xml",
                "oai/pmh/Identify.xml",
                "oai/pmh/ListIdentifiers.xml",
                "oai/pmh/ListMetadataFormats.xml",
                "oai/pmh/ListRecords.xml",
                "oai/pmh/ListSets.xml",
                "oai/collection/e2e-stall/feed.xml",
                "oai/work/2026-wild-cactus/oai_dc.xml",
            ):
                ET.fromstring((site / xml_rel).read_text(encoding="utf-8"))

            # 4. Verify lazy-loaded search-index.json (NOT inlined in index.html)
            index_html = (site / "index.html").read_text(encoding="utf-8")
            self.assertIn("fetch('search-index.json'", index_html)
            self.assertNotIn("__SEARCH_INDEX_JSON__", index_html)
            self.assertNotIn("__SPECIES_TOUCH_PREFIXES_JSON__", index_html)
            search_idx = json.loads((site / "search-index.json").read_text(encoding="utf-8"))
            self.assertEqual(len(search_idx), 4)
            vine_entry = next(x for x in search_idx if x["id"] == "2026-wild-vine")
            self.assertEqual(vine_entry["speciesType"], "vine")
            self.assertEqual(vine_entry["trailCount"], 3)
            self.assertIn("First Pruned Paper", vine_entry["trailText"])

            # 5. Verify Wild Vine Specimen Sheet, Reading Room, llms-full.txt & EPUB 3 structure
            vine_sheet = (site / "oai" / "work" / "2026-wild-vine" / "index.html").read_text(encoding="utf-8")
            self.assertIn("Trail of Cuttings (3 Connected Works)", vine_sheet)
            self.assertIn("Original Unpublished Introduction", vine_sheet)
            self.assertIn("First Pruned Paper", vine_sheet)

            llms_full = (site / "llms-full.txt").read_text(encoding="utf-8")
            self.assertIn("Trail of Cuttings", llms_full)
            self.assertIn("First Pruned Paper", llms_full)

            # EPUB 3 validation for Wild Cactus (with asset) and Wild Vine (with Trail of Cuttings)
            for slug, expected_asset in [("2026-wild-cactus", "OEBPS/assets/fig1.svg"), ("2026-wild-vine", None)]:
                epub_path = site / "oai" / "work" / slug / f"{slug}.epub"
                self.assertTrue(epub_path.exists())
                with zipfile.ZipFile(epub_path, "r") as zf:
                    names = zf.namelist()
                    self.assertEqual(names[0], "mimetype")
                    self.assertEqual(zf.getinfo("mimetype").compress_type, zipfile.ZIP_STORED)
                    self.assertEqual(zf.read("mimetype"), b"application/epub+zip")
                    for req in ("META-INF/container.xml", "OEBPS/content.opf", "OEBPS/nav.xhtml", "OEBPS/content.xhtml", "OEBPS/cover.svg"):
                        self.assertIn(req, names)
                        ET.fromstring(zf.read(req))
                    if expected_asset:
                        self.assertIn(expected_asset, names)
                    if slug == "2026-wild-vine":
                        self.assertIn(b"Trail of Cuttings", zf.read("OEBPS/content.xhtml"))

            # 6. Verify all inline <script> blocks across built HTML pages pass `node --check`
            if shutil.which("node"):
                for html_rel in (
                    "index.html",
                    "oai/work/2026-wild-cactus/index.html",
                    "oai/work/2026-wild-cactus/read.html",
                    "oai/work/2026-wild-vine/index.html",
                    "horticulturalists/index.html",
                    "gift/index.html",
                ):
                    text = (site / html_rel).read_text(encoding="utf-8")
                    scripts = [m.group(1) for m in re.finditer(r"<script>(.*?)</script>", text, re.S)]
                    if not scripts:
                        continue
                    js_file = tmp / f"check-{html_rel.replace('/', '_')}.js"
                    js_file.write_text("\n;\n".join(scripts), encoding="utf-8")
                    chk = subprocess.run(["node", "--check", str(js_file)], capture_output=True, text=True)
                    self.assertEqual(chk.returncode, 0, f"node --check failed on {html_rel}:\n{chk.stderr}")

            # 7. Second build run must hit incremental cache for all 4 works
            res2 = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "build.py")],
                env=env,
                capture_output=True,
                text=True,
            )
            self.assertEqual(res2.returncode, 0, f"Incremental build.py failed:\n{res2.stderr}")
            for slug in ("2026-wild-cactus", "2026-wild-vine", "2025-cultivar-cactus", "2025-cultivar-vine"):
                self.assertIn(f"Cached covers for '{slug}' (unchanged)", res2.stdout)
                self.assertIn(f"Cached books for '{slug}' (unchanged)", res2.stdout)
            self.assertIn("Cached 1 vignette(s) for '2026-wild-cactus' (unchanged)", res2.stdout)


if __name__ == "__main__":
    unittest.main()
