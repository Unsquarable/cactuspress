"""Procedural Cacti generator extensions (wraps scripts/cactus_gen.py + word-count sizing)."""

from __future__ import annotations

import math


def word_count_scale(word_count: int) -> float:
    """Computes a smooth clamped scale factor (0.72..1.18) from manuscript word count."""
    words = max(100, int(word_count or 0))
    # Logarithmic curve: 300 words -> ~0.78, 1500 words -> ~0.94, 8000+ words -> ~1.12
    raw = 0.72 + 0.115 * math.log10(words / 100.0)
    return round(max(0.72, min(1.18, raw)), 3)
