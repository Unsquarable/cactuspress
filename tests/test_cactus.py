"""Regression test suite for Cactus Press validators, generators, and AI content manifest."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from generators import (
    generate_character_pair,
    load_characters,
    load_creatures,
    load_landscape_props,
    word_count_scale,
)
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


if __name__ == "__main__":
    unittest.main()
