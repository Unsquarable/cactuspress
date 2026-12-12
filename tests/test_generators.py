"""Comprehensive tests for all procedural SVG generators & mail templates."""

from __future__ import annotations

import json
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import cactus_gen
import mail_templates
from generators.cuttings import STATES, TOOLS, VESSELS, render_cutting_svg
from generators.horticulturalists import render_horticulturalists_svg, render_horticulturalists_widget
from generators.vignettes import (
    ACCESSORIES,
    BACKDROPS,
    BASES,
    COMPANIONS,
    compose_vignette_scene,
    render_fake_mustache_impostor_svg,
)
from generators.vines import (
    generate_hanging_cultivar_group,
    generate_trellis_vine_group,
    render_vine_cultivar_svg,
    render_vine_mechanism_svg,
)
from generators.weeds import (
    WEED_SPECIES,
    generate_crack_weed_group,
    generate_weed_cultivar_group,
    render_crack_provenance_svg,
    render_weed_cultivar_svg,
    render_weed_mechanism_svg,
)
from generators.wild_encounters import render_wild_encounter_svg


def _assert_valid_svg(test_case: unittest.TestCase, svg_text: str, label: str = "SVG") -> None:
    try:
        root = ET.fromstring(svg_text)
    except ET.ParseError as exc:
        test_case.fail(f"{label} is not well-formed XML: {exc}\nSnippet: {svg_text[:300]}")
    test_case.assertTrue(root.tag.endswith("svg"), f"{label} root tag is not <svg>: {root.tag}")


class TestGeneratorsAndTemplates(unittest.TestCase):
    def setUp(self) -> None:
        self.tokens = json.loads((ROOT / "design" / "brand-tokens.json").read_text(encoding="utf-8"))
        self.colors = self.tokens["colors"]

    def test_cactus_gen_determinism_and_variants(self) -> None:
        oai = "oai:cactuspress.eu:work/2026-test-cactus"
        g1, sp1 = cactus_gen.generate_cactus_group(oai, thorn_level=3, colors=self.colors, base="pot")
        g2, sp2 = cactus_gen.generate_cactus_group(oai, thorn_level=3, colors=self.colors, base="pot")
        self.assertEqual(g1, g2)
        self.assertEqual(sp1, sp2)

        for base in ("pot", "book", "none"):
            for level in (1, 2, 3, 4):
                grp, _ = cactus_gen.generate_cactus_group(
                    f"{oai}-{base}-{level}", thorn_level=level, colors=self.colors, base=base
                )
                _assert_valid_svg(self, f'<svg xmlns="http://www.w3.org/2000/svg">{grp}</svg>', f"cactus-{base}-{level}")

        for code, expected in [
            ("tickled", 1),
            ("scratched", 2),
            ("bled", 3),
            ("impaled", 4),
            ("tendril", 1),
            ("entangled", 2),
            ("rootbound", 3),
            ("canopy", 4),
        ]:
            self.assertEqual(
                cactus_gen.thorn_level_from_work({"cactus:edginess": {"dominantLevel": code}}),
                expected,
            )

    def test_vines_generator_scaling_thorns_and_cultivar(self) -> None:
        oai = "oai:cactuspress.eu:work/2026-test-vine"
        small_grp, sp_name = generate_trellis_vine_group(oai, trail_count=3, thorn_level=1)
        large_grp, sp_name2 = generate_trellis_vine_group(oai, trail_count=7, thorn_level=4)
        self.assertEqual(sp_name, sp_name2)
        self.assertGreater(len(large_grp), len(small_grp), "Higher cutting count & thorn level should yield richer geometry")
        _assert_valid_svg(self, f'<svg xmlns="http://www.w3.org/2000/svg">{small_grp}</svg>', "vine-small")
        _assert_valid_svg(self, f'<svg xmlns="http://www.w3.org/2000/svg">{large_grp}</svg>', "vine-large")

        cult_grp, _ = generate_hanging_cultivar_group(oai)
        _assert_valid_svg(self, f'<svg xmlns="http://www.w3.org/2000/svg">{cult_grp}</svg>', "vine-cultivar-group")
        _assert_valid_svg(self, render_vine_mechanism_svg(), "vine-mechanism-svg")
        _assert_valid_svg(self, render_vine_cultivar_svg(), "vine-cultivar-svg")

    def test_weeds_ruderal_chasmophyte_generator_and_cultivar(self) -> None:
        for idx in range(len(WEED_SPECIES)):
            for lvl in (1, 2, 3, 4):
                grp, sp_name = generate_crack_weed_group(
                    f"oai:cactuspress.eu:work/weed-{idx}-{lvl}",
                    crack_level=lvl,
                    species_idx=idx,
                )
                self.assertTrue(bool(sp_name))
                _assert_valid_svg(self, f'<svg xmlns="http://www.w3.org/2000/svg">{grp}</svg>', f"weed-{idx}-{lvl}")
        cult_grp, _ = generate_weed_cultivar_group("oai:cactuspress.eu:work/weed-cult")
        _assert_valid_svg(self, f'<svg xmlns="http://www.w3.org/2000/svg">{cult_grp}</svg>', "weed-cultivar-group")
        _assert_valid_svg(self, render_crack_provenance_svg({"stamp": "CRACK & GROW"}), "weed-provenance-svg")
        _assert_valid_svg(self, render_weed_mechanism_svg(), "weed-mechanism-svg")
        _assert_valid_svg(self, render_weed_cultivar_svg(), "weed-cultivar-svg")

    def test_cuttings_woodcut_all_axes(self) -> None:
        for tool in TOOLS:
            for vessel in VESSELS:
                for state in STATES:
                    svg = render_cutting_svg(
                        {
                            "title": f"Cutting {tool} & <special>",
                            "year": 2025,
                            "venue": "Journal of Tests",
                            "illustration": {"tool": tool, "vessel": vessel, "state": state, "stamp": "CUT & TRIM"},
                        }
                    )
                    _assert_valid_svg(self, svg, f"cutting-{tool}-{vessel}-{state}")
                    self.assertIn("CUT &amp; TRIM", svg)

    def test_vignettes_composer_cactus_and_vine(self) -> None:
        box = self.tokens["vignette"]["safeArtBox"]
        for sp_type in ("cactus", "vine"):
            for backdrop in BACKDROPS:
                layer = compose_vignette_scene(
                    f"oai:cactuspress.eu:work/v-{sp_type}-{backdrop}",
                    thorn_level=3,
                    colors=self.colors,
                    box=box,
                    scene={
                        "speciesType": sp_type,
                        "trailCount": 4,
                        "backdrop": backdrop,
                        "base": BASES[0],
                        "accessory": ACCESSORIES[1],
                        "companion": COMPANIONS[1],
                        "callout": "Too sharp!",
                    },
                )
                _assert_valid_svg(self, f'<svg xmlns="http://www.w3.org/2000/svg">{layer}</svg>', f"vig-{sp_type}-{backdrop}")

        _assert_valid_svg(self, render_fake_mustache_impostor_svg(), "fake-mustache-impostor")

    def test_wild_encounters_svg(self) -> None:
        for inc in ("stepped_on", "sat_on", "hugged", "dropped_in_lap", "tripped_into"):
            svg = render_wild_encounter_svg(
                f"oai:cactuspress.eu:work/enc-{inc}",
                inc,
                victim="reviewer_two",
                setting="journal_desk",
                reaction="ouch_burst",
                exclamation="TOO WILD!",
                thorn_level=3,
            )
            _assert_valid_svg(self, svg, f"encounter-{inc}")

    def test_horticulturalists_scaling_3_5_12_members(self) -> None:
        base_members = [
            {
                "id": f"member-{i}",
                "name": f"Dr. Botanist {i}",
                "affiliation": "Institute of Thorny Studies",
                "role": "Horticulturalist",
                "bio": "Studies non-disciplinary cacti.",
                "orcid": "https://orcid.org/0000-0001-8849-0494",
                "scholar": "https://scholar.google.com/",
                "website": "https://example.org/",
                "avatar": ["alessio", "sam", "sally"][i % 3],
            }
            for i in range(12)
        ]
        for count in (3, 5, 12):
            subset = base_members[:count]
            svg, positions = render_horticulturalists_svg(subset)
            self.assertEqual(len(positions), count)
            _assert_valid_svg(self, f'<svg xmlns="http://www.w3.org/2000/svg">{svg}</svg>', f"horticulturalists-{count}")
            widget = render_horticulturalists_widget(subset, widget_id=f"hort-{count}")
            self.assertIn(f"hort-{count}", widget)
            self.assertIn("Dr. Botanist 0", widget)

    def test_mail_templates_rfc6068(self) -> None:
        contact = "cactuspress.eu@gmail.com"
        uris = [
            (mail_templates.mailto_work(contact, species="cactus"), "[WORK] [CACTUS]", "Species-Type: cactus"),
            (mail_templates.mailto_work(contact, species="vine"), "[WORK] [VINE]", "Species-Type: vine"),
            (mail_templates.mailto_collection(contact), "[COLLECTION]", "Stall-Name:"),
            (mail_templates.mailto_spread(contact, "oai:cactuspress.eu:work/1", "Title"), "[SPREAD]", "OAI:"),
            (mail_templates.mailto_bleed(contact, "oai:cactuspress.eu:work/1", "bled", "Properly Pricked"), "[BLEED]", "Level: bled"),
            (mail_templates.mailto_accident(contact, "oai:cactuspress.eu:work/1"), "[ACCIDENT]", "Incident-Type:"),
            (mail_templates.mailto_domesticated(contact, "oai:cactuspress.eu:work/1"), "[CULTIVAR]", "Nursery-Acquirer:"),
            (mail_templates.mailto_note(contact), "[NOTE]", "Message:"),
            (mail_templates.mailto_creature(contact), "[CREATURE]", "Creature-Name:"),
            (mail_templates.mailto_character(contact), "[CHARACTER]", "Back-View-Look:"),
        ]
        for uri, subj_token, body_token in uris:
            self.assertTrue(uri.startswith(f"mailto:{contact}?"))
            parsed = parse_qs(urlparse(uri).query)
            self.assertIn(subj_token, parsed["subject"][0])
            self.assertIn(body_token, parsed["body"][0])
            self.assertIn("\r\n", parsed["body"][0])


if __name__ == "__main__":
    unittest.main()
