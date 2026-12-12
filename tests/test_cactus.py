"""Regression test suite for Cactus Press validators, generators, and AI content manifest."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import build_cache
from generators import (
    generate_character_pair,
    load_characters,
    load_creatures,
    load_landscape_props,
    word_count_scale,
)
from portal.css import build_css
from species import SPECIES_REGISTRY, SpeciesDefinition, all_species, get_species, register_species
import validate as cactus_validate


class TestCactusArchitecture(unittest.TestCase):
    def test_validate_passes_cleanly(self) -> None:
        errors = cactus_validate.validate()
        self.assertEqual(errors, [], f"Validation errors: {errors}")

    def test_procedural_generators(self) -> None:
        self.assertLess(word_count_scale(300), word_count_scale(3000))
        self.assertGreaterEqual(word_count_scale(50), 0.72)
        self.assertLessEqual(word_count_scale(50000), 1.18)

        ch = generate_character_pair("desert-cyclist", "Desert Cyclist")
        self.assertIn("viewBox=\"0 0 120 120\"", ch["backViewSvg"])
        self.assertIn("viewBox=\"0 0 48 48\"", ch["topDownSvg"])

        world = ROOT / "content" / "world"
        self.assertGreaterEqual(len(load_characters(world)), 4)
        self.assertGreaterEqual(len(load_creatures(world)), 4)
        self.assertGreaterEqual(len(load_landscape_props(world)), 4)

    def test_content_manifest_present(self) -> None:
        m_path = ROOT / "docs" / "CACTUS_CONTENT_MANIFEST.json"
        self.assertTrue(m_path.exists())
        m = json.loads(m_path.read_text(encoding="utf-8"))
        self.assertIn("copywriting", m)
        self.assertIn("illustrations", m)
        self.assertTrue(m["marketMapRules"]["roadNetworkMustBeConnected"])

    def test_species_registry_polymorphism(self) -> None:
        keys = {sp.key for sp in all_species()}
        self.assertIn("cactus", keys)
        self.assertIn("vine", keys)
        self.assertIn("weed", keys)

        weed_work = {
            "@id": "oai:cactuspress.eu:work/test-weed",
            "cactus:speciesType": "weed",
            "cactus:edginess": {"dominantLevel": "uprooter"},
            "cactus:crackProvenance": {
                "concreteWall": "Lifeless benchmark orthodoxy.",
                "originCrack": "2-page position paper at a backwater workshop.",
                "originVenue": "Margin Workshop",
                "originYear": 2025,
                "eradicationAttempt": "Stomped on sight as too small.",
                "stamp": "2-PAGE CRACK",
            },
        }
        sp_w = get_species(weed_work)
        self.assertEqual(sp_w.key, "weed")
        svg_w, name_w = sp_w.render_specimen_svg(weed_work)
        self.assertIn("wild-weed-specimen", svg_w)
        self.assertTrue(bool(name_w))
        self.assertIn("Cracks &amp; Walls", sp_w.render_evidence_html(weed_work))
        self.assertIn("Cracks &amp; Walls", sp_w.render_evidence_xhtml(weed_work))
        self.assertIsNotNone(sp_w.evidence_toc_entry(weed_work))
        self.assertIn("Species-Type%3A%20weed", sp_w.mail_template("test@example.org"))

        cactus_work = {"@id": "oai:cactuspress.eu:work/test-cactus", "cactus:speciesType": "cactus"}
        vine_work = {
            "@id": "oai:cactuspress.eu:work/test-vine",
            "cactus:speciesType": "vine",
            "cactus:vineTrail": [
                {"title": "Cutting 1", "year": 2023, "venue": "Venue A", "whatWasPruned": "Thesis A"},
                {"title": "Cutting 2", "year": 2024, "venue": "Venue B", "whatWasPruned": "Thesis B"},
                {"title": "Cutting 3", "year": 2025, "venue": "Venue C", "whatWasPruned": "Thesis C"},
            ],
        }

        sp_c = get_species(cactus_work)
        sp_v = get_species(vine_work)
        self.assertEqual(sp_c.key, "cactus")
        self.assertEqual(sp_v.key, "vine")

        svg_c, name_c = sp_c.render_specimen_svg(cactus_work)
        svg_v, name_v = sp_v.render_specimen_svg(vine_work)
        self.assertIn("<g", svg_c)
        self.assertIn("<g", svg_v)
        self.assertTrue(bool(name_c) and bool(name_v))

        self.assertEqual(sp_c.render_evidence_html(cactus_work), "")
        self.assertIn("Trail of Cuttings", sp_v.render_evidence_html(vine_work))
        self.assertIn("Trail of Cuttings", sp_v.render_evidence_xhtml(vine_work))
        self.assertIsNotNone(sp_v.evidence_toc_entry(vine_work))
        self.assertIn("Species-Type%3A%20vine", sp_v.mail_template("test@example.org"))
        self.assertEqual(sp_v.search_metadata(vine_work)["trailCount"], 3)

    def test_custom_species_registration(self) -> None:
        class LichenSpecies(SpeciesDefinition):
            def render_specimen_svg(self, work: dict, **kwargs) -> tuple[str, str]:
                return ("<g id='lichen'/>", "Lichenus testus")

            def mail_template(self, contact: str, oai_prefix: str = "oai:cactuspress.eu") -> str:
                return f"mailto:{contact}?subject=LICHEN"

        lichen = LichenSpecies(
            key="lichen_test",
            label="Wild Lichen",
            plural="Wild Lichens",
            scale_key="bleedScale",
            scale_noun="Crust",
            badge_label="Wild Lichen · Symbiotic Note",
            sheet_kicker="Wild Lichen Sheet",
            reading_kicker="Wild Lichen Reading Room",
            cover_edition_subtitle="WILD LICHEN EDITION",
            report_heading="File a Crust Report",
            report_prompt="Tap to report.",
            handling_heading="How to Handle This Lichen",
            cultivar_stamp="LICHEN CULTIVAR",
            cultivar_verb="Scraped by",
            touch_prefixes={1: "Crusty!"},
        )
        register_species(lichen)
        try:
            resolved = get_species({"@id": "oai:cactuspress.eu:work/l1", "cactus:speciesType": "lichen_test"})
            self.assertEqual(resolved.key, "lichen_test")
            self.assertEqual(resolved.render_specimen_svg({"@id": "oai:cactuspress.eu:work/l1"})[0], "<g id='lichen'/>")
        finally:
            SPECIES_REGISTRY.pop("lichen_test", None)

    def test_incremental_build_cache(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            work_dir = tmp_path / "work-1"
            work_dir.mkdir()
            (work_dir / "work.jsonld").write_text('{"@id":"oai:cactuspress.eu:work/w1"}\n', encoding="utf-8")
            (work_dir / "manuscript.md").write_text("# Hello\n\nBody text.\n", encoding="utf-8")
            out_file = tmp_path / "out.svg"
            out_file.write_text("<svg/>", encoding="utf-8")
            cache_dir = tmp_path / ".cache"

            self.assertFalse(build_cache.is_fresh("cover", "w1", work_dir, [out_file], cache_dir=cache_dir))
            build_cache.mark_built("cover", "w1", work_dir, cache_dir=cache_dir)
            self.assertTrue(build_cache.is_fresh("cover", "w1", work_dir, [out_file], cache_dir=cache_dir))
            self.assertFalse(build_cache.is_fresh("cover", "w1", work_dir, [out_file], force=True, cache_dir=cache_dir))

            # Modifying manuscript invalidates the cache
            (work_dir / "manuscript.md").write_text("# Hello\n\nUpdated body text.\n", encoding="utf-8")
            self.assertFalse(build_cache.is_fresh("cover", "w1", work_dir, [out_file], cache_dir=cache_dir))

    def test_portal_css_module(self) -> None:
        tokens = json.loads((ROOT / "design" / "brand-tokens.json").read_text(encoding="utf-8"))
        css = build_css(tokens)
        self.assertIn("--cream:", css)
        self.assertIn(".shop-specimen", css)

    def test_portal_markdown_and_fair_js_asset(self) -> None:
        import shutil
        import subprocess
        from portal.markdown import extract_toc, md_to_html, parse_csl_yaml_references

        md = "## Section One {#sec-1}\n\nHello **world** [@k1].\n\n---\nreferences:\n  - id: k1\n    author:\n      - family: Doe\n        given: Jane\n    issued:\n      year: 2026\n    title: Test Ref\n---\n"
        toc = extract_toc(md)
        self.assertEqual(toc[0][1], "sec-1")
        html_out = md_to_html(md)
        self.assertIn("Doe, 2026", html_out)
        self.assertEqual(len(parse_csl_yaml_references("references:\n  - id: k1\n    title: T\n")), 1)

        fair_js = ROOT / "portal" / "assets" / "fair.js"
        self.assertTrue(fair_js.is_file())
        if shutil.which("node"):
            chk = subprocess.run(["node", "--check", str(fair_js)], capture_output=True, text=True)
            self.assertEqual(chk.returncode, 0, f"node --check failed on fair.js:\n{chk.stderr}")


if __name__ == "__main__":
    unittest.main()
