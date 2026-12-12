"""Exhaustive validation tests for `scripts/validate.py` and species rules."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import validate as cactus_validate


def _base_config() -> dict:
    return json.loads((ROOT / "cactus.config.json").read_text(encoding="utf-8"))


def _make_valid_work(slug: str, species: str = "cactus") -> dict:
    oai = f"oai:cactuspress.eu:work/{slug}"
    doc: dict = {
        "@context": ["https://schema.org", {"cactus": "https://cactuspress.eu/ns#"}],
        "@id": oai,
        "@type": "Article",
        "identifier": oai,
        "name": f"Test Specimen {slug}",
        "description": "A prickly test specimen.",
        "author": {"@type": "Person", "name": "Test Author", "sameAs": "https://orcid.org/0000-0001-8849-0494"},
        "datePublished": "2026-06-01",
        "inLanguage": "en",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "cactus:speciesType": species,
        "cactus:publicationStatus": "published",
        "cactus:aiReadiness": {
            "aiWelcome": True,
            "rawMarkdownUrl": f"/oai/work/{slug}/raw.md",
            "toneNotes": "Figurative botanical metaphors.",
        },
        "cactus:edginess": {
            "score": 2.0,
            "label": "Mildly Entangled" if species == "vine" else "Paper Cut",
            "dominantLevel": "entangled" if species == "vine" else "scratched",
        },
    }
    if species == "vine":
        doc["cactus:vineTrail"] = [
            {
                "title": "Cutting One",
                "year": 2023,
                "venue": "Journal Alpha",
                "kind": "paper",
                "whatWasPruned": "Core thesis softened to a footnote.",
                "illustration": {"tool": "shears", "vessel": "journal_jar", "state": "fresh_snip", "stamp": "CUT"},
            },
            {
                "title": "Cutting Two",
                "year": 2024,
                "venue": "Symposium Beta",
                "kind": "talk",
                "whatWasPruned": "Cut to 10 minutes.",
                "illustration": {"tool": "red_pen", "vessel": "podium_clip", "state": "bleeding_sap", "stamp": "TRIM"},
            },
            {
                "title": "Cutting Three",
                "year": 2025,
                "venue": "Handbook Gamma",
                "kind": "chapter",
                "whatWasPruned": "Hidden in appendix.",
                "illustration": {"tool": "topiary_box", "vessel": "footnote_box", "state": "softened_bud", "stamp": "PRUNED"},
            },
        ]
    return doc


def _setup_sandbox(tmp: Path, works: dict[str, tuple[dict, str]], collections: dict[str, dict] | None = None) -> None:
    (tmp / "cactus.config.json").write_text(json.dumps(_base_config(), indent=2), encoding="utf-8")
    (tmp / "content" / "works").mkdir(parents=True, exist_ok=True)
    (tmp / "content" / "collections").mkdir(parents=True, exist_ok=True)
    for slug, (wdoc, md) in works.items():
        wdir = tmp / "content" / "works" / slug
        wdir.mkdir(parents=True, exist_ok=True)
        (wdir / "work.jsonld").write_text(json.dumps(wdoc, indent=2), encoding="utf-8")
        if md is not None:
            (wdir / "manuscript.md").write_text(md, encoding="utf-8")
    for cslug, cdoc in (collections or {}).items():
        cdir = tmp / "content" / "collections" / cslug
        cdir.mkdir(parents=True, exist_ok=True)
        (cdir / "collection.jsonld").write_text(json.dumps(cdoc, indent=2), encoding="utf-8")


def _run_validate_in(tmp: Path) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["CACTUS_CONTENT_ROOT"] = str(tmp)
    return subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "validate.py")],
        env=env,
        capture_output=True,
        text=True,
    )


GOOD_INTRO_MD = (
    "---\noai: oai:cactuspress.eu:work/2026-vine\n---\n\n"
    "# Original Unpublished Introduction {#sec-1}\n\n"
    "This bespoke introduction unites three scattered scholarly cuttings into a single coherent argument "
    "that no individual journal or edited volume would allow to be stated plainly in one place.\n"
)


class TestValidationSuite(unittest.TestCase):
    def test_orcid_iso7064_checksum(self) -> None:
        self.assertTrue(cactus_validate.is_valid_orcid("https://orcid.org/0000-0001-8849-0494"))
        self.assertTrue(cactus_validate.is_valid_orcid("0000-0002-1825-0097"))
        self.assertTrue(cactus_validate.is_valid_orcid("0000-0001-5109-3700"))
        self.assertTrue(cactus_validate.is_valid_orcid("0000-0002-1694-233X"))
        # Wrong check digit
        self.assertFalse(cactus_validate.is_valid_orcid("https://orcid.org/0000-0001-8849-0495"))
        self.assertFalse(cactus_validate.is_valid_orcid("0000-0002-1825-0098"))
        # Malformed
        self.assertFalse(cactus_validate.is_valid_orcid("1234-5678"))
        self.assertFalse(cactus_validate.is_valid_orcid("not-an-orcid"))

    def test_valid_cactus_and_vine_pass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            w_c = _make_valid_work("2026-cactus", "cactus")
            w_v = _make_valid_work("2026-vine", "vine")
            col = {
                "@context": ["https://schema.org", {"cactus": "https://cactuspress.eu/ns#"}],
                "@id": "oai:cactuspress.eu:collection/test-stall",
                "@type": ["Collection", "ItemList"],
                "identifier": "oai:cactuspress.eu:collection/test-stall",
                "name": "Test Stall",
                "about": "Testing multi-species.",
                "description": "A stall for tests.",
                "keywords": ["test"],
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "item": {"@id": w_c["@id"]}, "description": "Cactus note."},
                    {"@type": "ListItem", "position": 2, "item": {"@id": w_v["@id"]}, "description": "Vine note."},
                ],
            }
            _setup_sandbox(tmp, {"2026-cactus": (w_c, "# Hi\n\nBody.\n"), "2026-vine": (w_v, GOOD_INTRO_MD)}, {"test-stall": col})
            res = _run_validate_in(tmp)
            self.assertEqual(res.returncode, 0, f"Unexpected failure:\n{res.stderr}\n{res.stdout}")

    def test_rejects_bad_oai_slug_and_invalid_orcid(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            w = _make_valid_work("2026-bad", "cactus")
            w["@id"] = "oai:cactuspress.eu:work/wrong-slug"
            w["identifier"] = "oai:cactuspress.eu:work/mismatch"
            w["author"]["sameAs"] = "https://orcid.org/0000-0001-8849-0499"
            _setup_sandbox(tmp, {"2026-bad": (w, "# Bad\n")})
            res = _run_validate_in(tmp)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("does not match directory name", res.stderr)
            self.assertIn("'identifier' must match '@id'", res.stderr)
            self.assertIn("invalid ORCID", res.stderr)

    def test_rejects_unknown_species_and_bad_edginess(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            w = _make_valid_work("2026-alien", "cactus")
            w["cactus:speciesType"] = "mushroom"
            w["cactus:edginess"]["dominantLevel"] = "nuclear"
            _setup_sandbox(tmp, {"2026-alien": (w, "# Alien\n")})
            res = _run_validate_in(tmp)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("unknown cactus:speciesType", res.stderr)
            self.assertIn("invalid edginess dominantLevel", res.stderr)

    def test_vine_published_requires_3_cuttings_venues_and_intro(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            w = _make_valid_work("2026-short-vine", "vine")
            w["cactus:vineTrail"] = [
                {"title": "Only One", "year": 2024, "venue": "Same Venue", "whatWasPruned": "Cut."},
                {"title": "Only Two", "year": 2024, "venue": "Same Venue", "whatWasPruned": "Cut."},
            ]
            w["cactus:vineTrail"][0]["illustration"] = {"tool": "chainsaw", "vessel": "bucket", "state": "wilted"}
            _setup_sandbox(tmp, {"2026-short-vine": (w, "# Too short\n\nJust five words here.\n")})
            res = _run_validate_in(tmp)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("at least 3 cuttings", res.stderr)
            self.assertIn("at least 2 distinct venues or years", res.stderr)
            self.assertIn("original unpublished Introduction", res.stderr)
            self.assertIn("illustration.tool invalid", res.stderr)
            self.assertIn("illustration.vessel invalid", res.stderr)
            self.assertIn("illustration.state invalid", res.stderr)

    def test_vine_draft_and_domesticated_exemptions(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            w_draft = _make_valid_work("2026-draft-vine", "vine")
            w_draft["cactus:publicationStatus"] = "draft"
            w_draft["cactus:vineTrail"] = [w_draft["cactus:vineTrail"][0]]

            w_dom = _make_valid_work("2026-dom-vine", "vine")
            w_dom["cactus:domesticated"] = {
                "acquirer": "Polite Nursery Press",
                "year": 2026,
                "badEnding": "Pruned and hung in a glossy ceramic pot.",
                "newUrl": "https://example.org/cultivar",
            }
            _setup_sandbox(tmp, {"2026-draft-vine": (w_draft, "# Draft\n"), "2026-dom-vine": (w_dom, "# Short stub\n")})
            res = _run_validate_in(tmp)
            self.assertEqual(res.returncode, 0, f"Unexpected failure:\n{res.stderr}")

    def test_weed_ruderal_chasmophyte_validation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            w_bad = _make_valid_work("2026-bad-weed", "weed")
            w_bad["cactus:edginess"] = {"score": 2.0, "label": "Paving Cracker", "dominantLevel": "fissure"}
            _setup_sandbox(tmp, {"2026-bad-weed": (w_bad, "# Short\n")})
            res_bad = _run_validate_in(tmp)
            self.assertNotEqual(res_bad.returncode, 0)
            self.assertIn("cactus:crackProvenance", res_bad.stderr)

            w_ok = _make_valid_work("2026-good-weed", "weed")
            w_ok["cactus:edginess"] = {"score": 3.0, "label": "Slab Lifter", "dominantLevel": "uprooter"}
            w_ok["cactus:crackProvenance"] = {
                "concreteWall": "Rigid disciplinary method orthodoxy.",
                "originCrack": "2-page extended abstract at a small workshop.",
                "eradicationAttempt": "Dismissed on sight as too small.",
            }
            _setup_sandbox(
                tmp,
                {
                    "2026-good-weed": (
                        w_ok,
                        "# Breaking Concrete {#sec-1}\n\nA small vital ruderal chasmophyte idea rescued from a two-page workshop crack into open soil.\n",
                    )
                },
            )
            # Remove the bad work so only good weed is validated
            shutil.rmtree(tmp / "content" / "works" / "2026-bad-weed")
            res_ok = _run_validate_in(tmp)
            self.assertEqual(res_ok.returncode, 0, f"Unexpected weed validation failure:\n{res_ok.stderr}")

    def test_rejects_bad_spread_vignette_observation_and_bleed_report(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            w = _make_valid_work("2026-messy", "cactus")
            w["cactus:spread"] = [
                {"growthStage": "unknown_stage", "animation": "sway-soft"},
                {"growthStage": "seedling", "animation": "wrong-anim"},
            ]
            w["cactus:vignettes"] = [{"id": "BAD ID!", "sceneSentence": "x" * 170}]
            w["cactus:wildObservations"] = [{"incidentType": "laser_beam", "venue": "", "year": 2026, "quote": ""}]
            w["cactus:bleedingReports"] = [
                {"level": "bad", "readerType": "martian", "reader": "", "comment": "y" * 300}
            ]
            _setup_sandbox(tmp, {"2026-messy": (w, "# Messy\n")})
            res = _run_validate_in(tmp)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("unknown growthStage", res.stderr)
            self.assertIn("does not match", res.stderr)
            self.assertIn("invalid id", res.stderr)
            self.assertIn("1..160 chars", res.stderr)
            self.assertIn("invalid incidentType", res.stderr)
            self.assertIn("exceeds 280 chars", res.stderr)

    def test_rejects_broken_collection_ref_and_script_in_character_svg(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            w = _make_valid_work("2026-ok", "cactus")
            col = {
                "@context": ["https://schema.org", {"cactus": "https://cactuspress.eu/ns#"}],
                "@id": "oai:cactuspress.eu:collection/bad-stall",
                "@type": ["Collection", "ItemList"],
                "identifier": "oai:cactuspress.eu:collection/bad-stall",
                "name": "Bad Stall",
                "about": "Broken ref.",
                "description": "Missing work.",
                "keywords": ["bad"],
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "item": {"@id": "oai:cactuspress.eu:work/does-not-exist"}}
                ],
            }
            _setup_sandbox(tmp, {"2026-ok": (w, "# Ok\n")}, {"bad-stall": col})
            world_dir = tmp / "content" / "world"
            world_dir.mkdir(parents=True, exist_ok=True)
            (world_dir / "characters.json").write_text(
                json.dumps(
                    {
                        "characters": [
                            {
                                "id": "evil-bot",
                                "name": "Evil Bot",
                                "backViewSvg": '<svg viewBox="0 0 120 120"><script>alert(1)</script></svg>',
                                "topDownSvg": '<svg viewBox="0 0 48 48"></svg>',
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            res = _run_validate_in(tmp)
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("references unknown work OAI", res.stderr)
            self.assertIn("missing dedicated per-entry 'description'", res.stderr)
            self.assertIn("must not contain <script>", res.stderr)


if __name__ == "__main__":
    unittest.main()
