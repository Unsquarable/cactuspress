"""Wild Cactus species definition (default Cactus Press species)."""

from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import quote

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "scripts"))

from cactus_gen import generate_cactus_group, thorn_level_from_work  # noqa: E402

from .base import SpeciesDefinition


def _build_mailto(to_email: str, subject: str, body: str) -> str:
    crlf_body = body.replace("\r\n", "\n").replace("\n", "\r\n")
    return f"mailto:{to_email}?subject={quote(subject, safe='')}&body={quote(crlf_body, safe='')}"


class CactusSpecies(SpeciesDefinition):
    """Wild Cactus: sharp, unclassifiable standalone works rejected by polite venues."""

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
        return generate_cactus_group(
            work["@id"],
            pot_shape=pot_shape,
            thorn_level=thorn_level_from_work(work),
            colors=colors,
            cx=cx,
            cy=cy,
            scale=scale,
            base=base,
            show_flower=True,
            show_bleed=show_bleed,
            show_bandaid=show_bandaid,
        )

    def mail_template(self, contact: str, oai_prefix: str = "oai:cactuspress.eu") -> str:
        subject = "[WORK] [CACTUS] <Your Working Title>"
        body = (
            "--- CACTUS PRESS WILD CACTUS SUBMISSION (keep Key: Value lines for the Mailroom) ---\n"
            "Species-Type: cactus\n"
            "Title: <Your working title>\n"
            "Author: <Your name or pseudonym>\n"
            "Tagline: <One sharp sentence describing the piece>\n"
            "Keywords: <comma-separated tags>\n"
            "Preferred-Stall: <stall-slug | new>\n"
            "Edginess-Guess: <tickled | scratched | bled | impaled>\n"
            "Encounter-In-The-Wild: <Rejecting venue, year & 1-line quote>\n"
            "License-Agreed: CC-BY-4.0 + Cactus Handle With Caution Rider (yes)\n"
            f"OAI-Prefix: {oai_prefix}\n"
            "\n"
            "Notes-For-Editors:\n"
            "<Attach your .md, .txt, or .docx manuscript (plus tone notes for human & AI readers), or paste it below this line>\n"
        )
        return _build_mailto(contact, subject, body)


CACTUS_SPECIES = CactusSpecies(
    key="cactus",
    label="Wild Cactus",
    plural="Wild Cacti",
    scale_key="bleedScale",
    scale_noun="Bleed",
    badge_label="Wild Cactus · Rejected Exemplar",
    sheet_kicker="Botanical Specimen Sheet",
    reading_kicker="Reading Room",
    cover_edition_subtitle="WILD NON-DISCIPLINARY EDITION",
    report_heading="File a Bleeding Report (Email to Stall)",
    report_prompt='Tap a spine to send a prefilled <code>[BLEED]</code> addendum to the stall curator.',
    handling_heading="How to Handle This Cactus",
    cultivar_stamp="CACTUS CULTIVAR",
    cultivar_verb="Grafted &amp; bred by",
    touch_prefixes={
        1: "Hehe, tickles! This one is about…",
        2: "Ouch! Paper cut! This one is about…",
        3: "Yowch! Properly pricked! This one is about…",
        4: "IMPALED!! Welding gloves! This one is about…",
    },
    show_wild_encounters_by_default=True,
)
