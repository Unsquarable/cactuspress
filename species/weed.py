"""Wild Weed (Ruderal Chasmophyte) species definition.

Represents small, vital ideas that sprout in the hairline cracks of stale,
lifeless concrete disciplines (position papers, extended abstracts, backwater
workshops) and are starved of room, light, or resources and stomped on sight.
"""

from __future__ import annotations

import html
import re
import sys
from pathlib import Path
from urllib.parse import quote

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
if str(ROOT_DIR / "scripts") not in sys.path:
    sys.path.insert(0, str(ROOT_DIR / "scripts"))

from cactus_gen import thorn_level_from_work  # noqa: E402
from generators.weeds import (  # noqa: E402
    generate_crack_weed_group,
    generate_weed_cultivar_group,
    render_crack_provenance_svg,
)

from .base import SpeciesDefinition


def _build_mailto(to_email: str, subject: str, body: str) -> str:
    crlf_body = body.replace("\r\n", "\n").replace("\n", "\r\n")
    return f"mailto:{to_email}?subject={quote(subject, safe='')}&body={quote(crlf_body, safe='')}"


class WeedSpecies(SpeciesDefinition):
    """Wild Weed (Ruderal Chasmophyte): crack-born ideas rescued into open soil."""

    def validate(
        self,
        work: dict,
        manuscript_path: Path,
        config: dict,
        jsonld_path: Path,
    ) -> list[str]:
        errors: list[str] = []
        prov = work.get("cactus:crackProvenance")
        pub_status = str(work.get("cactus:publicationStatus") or "published").strip().lower()

        if prov is not None and not isinstance(prov, dict):
            errors.append(f"{jsonld_path}: 'cactus:crackProvenance' must be an object")
            return errors

        if pub_status == "published" and not work.get("cactus:domesticated"):
            if not isinstance(prov, dict):
                errors.append(
                    f"{jsonld_path}: published Wild Weed must include a 'cactus:crackProvenance' object"
                )
            else:
                for req_k in ("concreteWall", "originCrack"):
                    if not str(prov.get(req_k) or "").strip():
                        errors.append(
                            f"{jsonld_path}: cactus:crackProvenance missing required field {req_k!r}"
                        )
            if manuscript_path.exists():
                ms_body = re.sub(r"^---\n.*?\n---\n", "", manuscript_path.read_text(encoding="utf-8"), flags=re.S)
                ms_words = len(re.findall(r"\b\w+\b", ms_body))
                if ms_words < 10:
                    errors.append(
                        f"{jsonld_path}: published Wild Weed manuscript.md is too empty (found only {ms_words} words)"
                    )
        return errors

    def scaffold_fields(self) -> dict:
        return {
            "cactus:speciesType": "weed",
            "cactus:edginess": {
                "dominantLevel": "fissure",
                "label": "Paving Cracker",
                "score": 2.0,
            },
            "cactus:crackProvenance": {
                "concreteWall": "Name the stale disciplinary assumption or lifeless wall where the weed sprouted.",
                "originCrack": "The crack where it sprouted (e.g., accepted conference extended abstract without proceedings/DOI, position paper, backwater workshop).",
                "originVenue": "Workshop or Conference Name",
                "originYear": 2025,
                "eradicationAttempt": "(Optional) e.g., reviewers demanding a citation for an original idea ('Who said that?'), or stomped on sight.",
                "stamp": "CRACK SPROUT",
            },
        }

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
        return generate_crack_weed_group(
            work["@id"],
            crack_level=thorn_level_from_work(work),
            cx=cx,
            cy=cy,
            scale=scale,
            pot_shape=pot_shape,
        )

    def render_cultivar_svg(
        self,
        work: dict,
        *,
        cx: float = 250.0,
        cy: float = 225.0,
        scale: float = 0.84,
        colors: dict | None = None,
    ) -> tuple[str, str]:
        return generate_weed_cultivar_group(work["@id"], cx=cx, cy=cy, scale=scale)

    def render_evidence_html(self, work: dict) -> str:
        prov = work.get("cactus:crackProvenance")
        if not isinstance(prov, dict) or not any(prov.get(k) for k in ("concreteWall", "originCrack", "eradicationAttempt")):
            return ""
        wall = html.escape(str(prov.get("concreteWall") or "").strip())
        crack = html.escape(str(prov.get("originCrack") or "").strip())
        venue = html.escape(str(prov.get("originVenue") or "").strip())
        year = html.escape(str(prov.get("originYear") or "").strip())
        erad = html.escape(str(prov.get("eradicationAttempt") or "").strip())
        svg = render_crack_provenance_svg(prov, width=106, height=106)
        venue_line = " &middot; ".join(x for x in (year, venue) if x)
        rows = []
        if wall:
            rows.append(f'<p class="vine-cutting-pruned"><strong>Wall (Stale Assumption):</strong> {wall}</p>')
        if crack:
            rows.append(f'<p class="vine-cutting-pruned"><strong>Crack (Where It Sprouted):</strong> {crack}</p>')
        if erad:
            rows.append(f'<p class="vine-cutting-pruned"><strong>Eradication Attempt:</strong> {erad}</p>')
        return (
            '<div class="rr-desk-card" id="crack-provenance-dossier">'
            '<h3>Cracks &amp; Walls (Ruderal Chasmophyte)</h3>'
            '<p class="mono" style="font-size:0.74rem;color:var(--sage);margin:0 0 0.5rem;">'
            'Rescued from a hairline crack (such as an extended abstract left without proceedings or identifiers) and transplanted into open soil with all the space it needs to grow.'
            '</p>'
            f'<div class="vine-cutting-card">{svg}<div>'
            + (f'<div class="vine-cutting-head"><span class="vine-cutting-pill">Ruderal Chasmophyte</span><span>{venue_line}</span></div>' if venue_line else "")
            + "".join(rows)
            + "</div></div></div>"
        )

    def render_evidence_xhtml(self, work: dict) -> str:
        prov = work.get("cactus:crackProvenance")
        if not isinstance(prov, dict) or not any(prov.get(k) for k in ("concreteWall", "originCrack", "eradicationAttempt")):
            return ""
        wall = html.escape(str(prov.get("concreteWall") or "").strip())
        crack = html.escape(str(prov.get("originCrack") or "").strip())
        venue = html.escape(str(prov.get("originVenue") or "").strip())
        year = html.escape(str(prov.get("originYear") or "").strip())
        erad = html.escape(str(prov.get("eradicationAttempt") or "").strip())
        svg = render_crack_provenance_svg(prov, width=72, height=72)
        meta = " &#183; ".join(x for x in ("RUDERAL CHASMOPHYTE", year, venue) if x)
        parts = [f'<p style="margin:0 0 0.3em;"><strong>{meta}</strong></p>']
        if wall:
            parts.append(f'<p style="margin:0 0 0.25em;"><em>Wall (Stale Assumption):</em> {wall}</p>')
        if crack:
            parts.append(f'<p style="margin:0 0 0.25em;"><em>Crack (Where It Sprouted):</em> {crack}</p>')
        if erad:
            parts.append(f'<p style="margin:0;"><em>Eradication Attempt:</em> {erad}</p>')
        return (
            '<section id="sec-crack-provenance" class="abstract vine-trail-box">'
            "<h2>Cracks &amp; Walls (Ruderal Chasmophyte)</h2>"
            '<div style="display:flex;gap:0.75em;align-items:flex-start;">'
            f'<div style="flex:0 0 72px;">{svg}</div>'
            f'<div>{"".join(parts)}</div>'
            "</div></section>"
        )

    def evidence_toc_entry(self, work: dict) -> tuple[str, str] | None:
        prov = work.get("cactus:crackProvenance")
        if isinstance(prov, dict) and any(prov.get(k) for k in ("concreteWall", "originCrack", "eradicationAttempt")):
            return ("sec-crack-provenance", "Crack Provenance")
        return None

    def render_evidence_md(self, work: dict) -> str:
        prov = work.get("cactus:crackProvenance")
        if not isinstance(prov, dict):
            return ""
        lines = ["\n### Crack Provenance (Ruderal Chasmophyte)"]
        if prov.get("concreteWall"):
            lines.append(f"- **Concrete Wall (Stale Assumption):** {prov['concreteWall']}")
        if prov.get("originCrack"):
            lines.append(f"- **Original Crack:** {prov['originCrack']} ({prov.get('originYear', '?')}, {prov.get('originVenue', 'unknown venue')})")
        if prov.get("eradicationAttempt"):
            lines.append(f"- **Eradication Attempt:** {prov['eradicationAttempt']}")
        return "\n".join(lines) + "\n\n" if len(lines) > 1 else ""

    def search_metadata(self, work: dict) -> dict:
        prov = work.get("cactus:crackProvenance") if isinstance(work.get("cactus:crackProvenance"), dict) else {}
        crack_text = " ".join(
            str(prov.get(k) or "")
            for k in ("concreteWall", "originCrack", "originVenue", "originYear", "eradicationAttempt")
        ).strip()
        return {
            "speciesType": self.key,
            "speciesLabel": self.label,
            "trailCount": 0,
            "trailText": crack_text,
        }

    def mail_template(self, contact: str, oai_prefix: str = "oai:cactuspress.eu") -> str:
        subject = "[WORK] [WEED] <Your Crack-Sprout Title>"
        body = (
            "--- CACTUS PRESS WILD WEED SUBMISSION (keep Key: Value lines for the Mailroom) ---\n"
            "Species-Type: weed\n"
            "Title: <Your working title>\n"
            "Author: <Your name or pseudonym>\n"
            "Tagline: <One sharp sentence describing the idea breaking through concrete>\n"
            "Keywords: <comma-separated tags>\n"
            "Preferred-Stall: <stall-slug | new>\n"
            "Crack-Guess: <hairline | fissure | uprooter | overgrown>\n"
            "Concrete-Wall: <What stale disciplinary assumption or lifeless wall did it sprout in?>\n"
            "Crack-Origin: <Where it sprouted — e.g. conference extended abstract without proceedings/DOI, position paper, backwater workshop>\n"
            "Eradication-Attempt: <(Optional) e.g. reviewer asking 'Who said that?' for an original opinion, or stomped on sight>\n"
            "License-Agreed: CC-BY-4.0 + Cactus Handle With Caution Rider (yes)\n"
            f"OAI-Prefix: {oai_prefix}\n"
            "\n"
            "Notes-For-Editors:\n"
            "<Attach your rescued crack-sprout or expanded .md/.tex/.docx manuscript (plus tone notes for human & AI readers), or paste below>\n"
        )
        return _build_mailto(contact, subject, body)


WEED_SPECIES_DEF = WeedSpecies(
    key="weed",
    label="Wild Weed",
    plural="Wild Weeds",
    scale_key="crackScale",
    scale_noun="Crack",
    badge_label="Wild Weed · Ruderal Chasmophyte",
    sheet_kicker="Wild Weed · Ruderal Chasmophyte",
    reading_kicker="Rescued Ruderal Chasmophyte (Wild Weed)",
    cover_edition_subtitle="WILD WEED · RUDERAL CHASMOPHYTE EDITION",
    report_heading="File a Crack Report (Email to Stall)",
    report_prompt='Tap a fissure to send a prefilled <code>[BLEED]</code> crack note to the stall curator.',
    handling_heading="How to Handle This Weed",
    cultivar_stamp="WEED CULTIVAR",
    cultivar_verb="Bleached &amp; boxed in minimalist concrete by",
    touch_prefixes={
        1: "Whoa—something green is peeking out of the concrete! This weed is about…",
        2: "Hey, the paving slab just cracked under my boot! This weed breaks…",
        3: "Careful! Roots are buckling the whole sidewalk! This weed uproots…",
        4: "THE WALL JUST SPLIT OPEN!! Life found a way! This weed shatters…",
    },
    show_wild_encounters_by_default=False,
)
