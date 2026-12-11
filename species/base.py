"""Declarative base contract for Cactus Press wild botanical species.

Adding a new wild species (beyond Wild Cacti and Wild Vines) means subclassing
`SpeciesDefinition` and registering one instance in `species/__init__.py`—instead
of scattering `if species == ...` flags across validators, cover/book/site builders,
email templates, and search indexers.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SpeciesDefinition:
    """Base declarative specification + polymorphic renderer for a Wild Species."""

    key: str
    label: str
    plural: str
    scale_key: str  # key in cactus.config.json (e.g. 'bleedScale', 'tangleScale')
    scale_noun: str  # e.g. 'Bleed', 'Tangle'
    badge_label: str  # e.g. 'Wild Cactus · Rejected Exemplar'
    sheet_kicker: str
    reading_kicker: str
    cover_edition_subtitle: str
    report_heading: str
    report_prompt: str
    handling_heading: str
    cultivar_stamp: str
    cultivar_verb: str
    touch_prefixes: dict[int, str]
    show_wild_encounters_by_default: bool = True

    def scale_entries(self, config: dict) -> list[dict]:
        return list(config.get(self.scale_key) or config.get("bleedScale") or [])

    def validate(
        self,
        work: dict,
        manuscript_path: Path,
        config: dict,
        jsonld_path: Path,
    ) -> list[str]:
        """Return a list of validation error strings for this species."""
        return []

    def scaffold_fields(self) -> dict:
        """Extra JSON-LD fields merged when `cactus_cli.py new-work --species <key>` runs."""
        return {"cactus:speciesType": self.key}

    def render_specimen_svg(
        self,
        work: dict,
        *,
        cx: float = 250.0,
        cy: float = 225.0,
        scale: float = 0.82,
        pot_shape: str | None = None,
        base: str = "pot",
        colors: dict | None = None,
        show_bleed: bool = False,
        show_bandaid: bool = False,
    ) -> tuple[str, str]:
        raise NotImplementedError

    def render_cultivar_svg(
        self,
        work: dict,
        *,
        cx: float = 250.0,
        cy: float = 225.0,
        scale: float = 0.84,
        colors: dict | None = None,
    ) -> tuple[str, str]:
        return self.render_specimen_svg(
            work,
            cx=cx,
            cy=cy,
            scale=scale,
            pot_shape="scalloped",
            base="pot",
            colors=colors,
        )

    def render_evidence_html(self, work: dict) -> str:
        """Dedicated HTML evidence view rendered on Specimen Sheet & Reading Room."""
        return ""

    def render_evidence_xhtml(self, work: dict) -> str:
        """Dedicated XHTML evidence view rendered in EPUB 3 & Single-Column A5 PDF."""
        return ""

    def evidence_toc_entry(self, work: dict) -> tuple[str, str] | None:
        """Optional (anchor_id, label) TOC entry for A5 Print/PDF when evidence exists."""
        return None

    def render_evidence_md(self, work: dict) -> str:
        """Dedicated Markdown evidence section for `llms-full.txt`."""
        return ""

    def search_metadata(self, work: dict) -> dict:
        """Species-specific fields merged into `search-index.json`."""
        return {
            "speciesType": self.key,
            "speciesLabel": self.label,
            "trailCount": 0,
            "trailText": "",
        }

    def mail_template(self, contact: str, oai_prefix: str = "oai:cactuspress.eu") -> str:
        """Build the prefilled `mailto:` submission URI for this species."""
        raise NotImplementedError
