"""Wild Vine species definition (original unpublished Introduction + Trail of Cuttings)."""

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
from generators.cuttings import STATES, TOOLS, VESSELS, render_cutting_svg  # noqa: E402
from generators.vines import generate_hanging_cultivar_group, generate_trellis_vine_group  # noqa: E402

from .base import SpeciesDefinition


def _build_mailto(to_email: str, subject: str, body: str) -> str:
    crlf_body = body.replace("\r\n", "\n").replace("\n", "\r\n")
    return f"mailto:{to_email}?subject={quote(subject, safe='')}&body={quote(crlf_body, safe='')}"


class VineSpecies(SpeciesDefinition):
    """Wild Vine: original unpublished Introduction uniting a Trail of Cuttings."""

    def validate(
        self,
        work: dict,
        manuscript_path: Path,
        config: dict,
        jsonld_path: Path,
    ) -> list[str]:
        errors: list[str] = []
        trail = work.get("cactus:vineTrail")
        pub_status = str(work.get("cactus:publicationStatus") or "published").strip().lower()
        valid_tools = set(TOOLS)
        valid_vessels = set(VESSELS)
        valid_states = set(STATES)

        if not isinstance(trail, list):
            errors.append(f"{jsonld_path}: Vine work must include a 'cactus:vineTrail' list of cuttings")
            return errors

        venues: set[str] = set()
        years: set[str] = set()
        for c_idx, cut in enumerate(trail):
            if not isinstance(cut, dict):
                errors.append(f"{jsonld_path}: cactus:vineTrail[{c_idx}] must be an object")
                continue
            for req_k in ("title", "year", "venue", "whatWasPruned"):
                if not str(cut.get(req_k) or "").strip():
                    errors.append(f"{jsonld_path}: cactus:vineTrail[{c_idx}] missing required field {req_k!r}")
            if cut.get("venue"):
                venues.add(str(cut["venue"]).strip().lower())
            if cut.get("year"):
                years.add(str(cut["year"]).strip())
            ill = cut.get("illustration")
            if isinstance(ill, dict):
                if ill.get("tool") and str(ill["tool"]).strip().lower() not in valid_tools:
                    errors.append(f"{jsonld_path}: cactus:vineTrail[{c_idx}].illustration.tool invalid {ill['tool']!r}")
                if ill.get("vessel") and str(ill["vessel"]).strip().lower() not in valid_vessels:
                    errors.append(f"{jsonld_path}: cactus:vineTrail[{c_idx}].illustration.vessel invalid {ill['vessel']!r}")
                if ill.get("state") and str(ill["state"]).strip().lower() not in valid_states:
                    errors.append(f"{jsonld_path}: cactus:vineTrail[{c_idx}].illustration.state invalid {ill['state']!r}")

        if pub_status == "published":
            if len(trail) < 3:
                errors.append(
                    f"{jsonld_path}: published Vine requires at least 3 cuttings in 'cactus:vineTrail' (found {len(trail)})"
                )
            if len(venues) < 2 and len(years) < 2:
                errors.append(
                    f"{jsonld_path}: published Vine trail must span at least 2 distinct venues or years"
                )
            if not work.get("cactus:domesticated") and manuscript_path.exists():
                ms_body = re.sub(r"^---\n.*?\n---\n", "", manuscript_path.read_text(encoding="utf-8"), flags=re.S)
                ms_words = len(re.findall(r"\b\w+\b", ms_body))
                if ms_words < 20:
                    errors.append(
                        f"{jsonld_path}: published Vine must include an original unpublished Introduction in manuscript.md (found only {ms_words} words)"
                    )
        return errors

    def scaffold_fields(self) -> dict:
        return {
            "cactus:speciesType": "vine",
            "cactus:edginess": {
                "dominantLevel": "entangled",
                "label": "Mildly Entangled",
                "score": 2.0,
            },
            "cactus:vineTrail": [
                {
                    "title": "First Scattered Paper or Intervention",
                    "year": 2023,
                    "venue": "Journal or Conference A",
                    "kind": "paper",
                    "url": "https://example.org/cutting-1",
                    "access": "open",
                    "whatWasPruned": "Describe what had to be trimmed or softened for this venue.",
                    "illustration": {"tool": "shears", "vessel": "journal_jar", "state": "fresh_snip", "stamp": "CUT FOR SCOPE"},
                },
                {
                    "title": "Second Connected Chapter or Talk",
                    "year": 2024,
                    "venue": "Symposium or Edited Volume B",
                    "kind": "talk",
                    "url": "https://example.org/cutting-2",
                    "access": "open",
                    "whatWasPruned": "Describe what had to be compressed or left unstated here.",
                    "illustration": {"tool": "red_pen", "vessel": "podium_clip", "state": "bleeding_sap", "stamp": "10 MIN ONLY"},
                },
                {
                    "title": "Third Fragment or Field Note",
                    "year": 2025,
                    "venue": "Venue C",
                    "kind": "chapter",
                    "url": "https://example.org/cutting-3",
                    "access": "external",
                    "whatWasPruned": "Describe how the core thesis was hidden or split.",
                    "illustration": {"tool": "topiary_box", "vessel": "footnote_box", "state": "softened_bud", "stamp": "SOFTENED"},
                },
            ],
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
        trail = work.get("cactus:vineTrail") if isinstance(work.get("cactus:vineTrail"), list) else []
        return generate_trellis_vine_group(
            work["@id"],
            trail_count=max(3, len(trail)),
            cx=cx,
            cy=cy,
            scale=scale,
            pot_shape=pot_shape,
            thorn_level=thorn_level_from_work(work),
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
        return generate_hanging_cultivar_group(work["@id"], cx=cx, cy=cy, scale=scale)

    def render_evidence_html(self, work: dict) -> str:
        trail = work.get("cactus:vineTrail") if isinstance(work.get("cactus:vineTrail"), list) else []
        if not trail:
            return ""
        cards: list[str] = []
        for idx, cut in enumerate(trail, start=1):
            if not isinstance(cut, dict):
                continue
            c_title = html.escape(str(cut.get("title") or f"Cutting #{idx}"))
            c_year = html.escape(str(cut.get("year") or ""))
            c_venue = html.escape(str(cut.get("venue") or ""))
            c_kind = html.escape(str(cut.get("kind") or "paper"))
            c_access = html.escape(str(cut.get("access") or "external"))
            c_url = str(cut.get("url") or "").strip()
            c_doi = str(cut.get("doi") or "").strip()
            href = c_url or (f"https://doi.org/{c_doi}" if c_doi else "")
            title_el = (
                f'<a href="{html.escape(href)}" target="_blank" rel="noopener noreferrer"><strong>{c_title} &nearr;</strong></a>'
                if href
                else f"<strong>{c_title}</strong>"
            )
            pruned = str(cut.get("whatWasPruned") or "").strip()
            pruned_el = (
                f'<p class="vine-cutting-pruned"><strong>What was pruned / hidden:</strong> {html.escape(pruned)}</p>'
                if pruned
                else ""
            )
            cut_svg = render_cutting_svg(cut, width=106, height=106)
            cards.append(
                f'<div class="vine-cutting-card">'
                f'{cut_svg}'
                f'<div>'
                f'<div class="vine-cutting-head">'
                f'<span class="vine-cutting-pill">Cutting #{idx} &middot; {c_kind}</span>'
                f'{f"<span><strong>{c_year}</strong></span>" if c_year else ""}'
                f'{f"<span>&middot; {c_venue}</span>" if c_venue else ""}'
                f'<span style="color:var(--sage);">&middot; {c_access}</span>'
                f'</div>'
                f'<div>{title_el}</div>'
                f'{pruned_el}'
                f'</div></div>'
            )
        if not cards:
            return ""
        return (
            '<div class="rr-desk-card" id="vine-trail-dossier">'
            f'<h3>Trail of Cuttings ({len(cards)} Connected Works)</h3>'
            '<p class="mono" style="font-size:0.74rem;color:var(--sage);margin:0 0 0.5rem;">'
            'The previously published papers, chapters, talks, and interventions across which this argument was stretched—and what each venue required the author to prune. The manuscript below is the <strong>original, unpublished Introduction</strong> this trail never had.'
            '</p>'
            f'<div class="vine-trail-list">{"".join(cards)}</div>'
            '</div>'
        )

    def render_evidence_xhtml(self, work: dict) -> str:
        trail = work.get("cactus:vineTrail") if isinstance(work.get("cactus:vineTrail"), list) else []
        if not trail:
            return ""
        items: list[str] = []
        for idx, cut in enumerate(trail, start=1):
            if not isinstance(cut, dict):
                continue
            c_title = html.escape(str(cut.get("title") or f"Cutting #{idx}"))
            c_year = html.escape(str(cut.get("year") or ""))
            c_venue = html.escape(str(cut.get("venue") or ""))
            c_kind = html.escape(str(cut.get("kind") or "paper"))
            c_url = str(cut.get("url") or "").strip()
            c_doi = str(cut.get("doi") or "").strip()
            href = c_url or (f"https://doi.org/{c_doi}" if c_doi else "")
            t_el = f'<a href="{html.escape(href)}"><strong>{c_title}</strong></a>' if href else f"<strong>{c_title}</strong>"
            pruned = html.escape(str(cut.get("whatWasPruned") or "").strip())
            meta = " &middot; ".join(x for x in (c_kind.upper(), c_year, c_venue) if x)
            cut_svg = render_cutting_svg(cut, width=68, height=68)
            items.append(
                f'<li style="list-style:none;display:flex;gap:0.75em;align-items:flex-start;margin-bottom:0.8em;">'
                f'<div style="flex:0 0 68px;">{cut_svg}</div>'
                f'<div><p style="margin:0 0 0.25em;">{t_el} <span class="cutting-meta">({meta})</span></p>'
                + (f'<p style="margin:0;"><em>What was pruned / hidden:</em> {pruned}</p>' if pruned else "")
                + "</div></li>"
            )
        if not items:
            return ""
        return (
            '<section id="sec-vine-trail" class="abstract vine-trail-box">'
            "<h2>Trail of Cuttings (Connected Works)</h2>"
            "<p><em>The previously scattered papers, chapters, talks, and interventions across which this core argument was stretched. The text that follows is the <strong>original, unpublished Introduction</strong> this trail never had:</em></p>"
            f'<ol class="refs-list" style="padding-left:0;">{"".join(items)}</ol>'
            "</section>"
        )

    def evidence_toc_entry(self, work: dict) -> tuple[str, str] | None:
        trail = work.get("cactus:vineTrail")
        if isinstance(trail, list) and trail:
            return ("sec-vine-trail", "Trail of Cuttings")
        return None

    def render_evidence_md(self, work: dict) -> str:
        trail = work.get("cactus:vineTrail")
        if not isinstance(trail, list) or not trail:
            return ""
        lines = ["\n### Trail of Cuttings (What Was Pruned & Stretched)"]
        for cut in trail:
            if isinstance(cut, dict):
                lines.append(
                    f"- ({cut.get('year', '?')}, {cut.get('venue', 'unknown venue')}) **{cut.get('title', '')}** "
                    f"[{cut.get('kind', 'paper')}]: Pruned — {cut.get('whatWasPruned', '')}"
                )
        return "\n".join(lines) + "\n\n"

    def search_metadata(self, work: dict) -> dict:
        trail = work.get("cactus:vineTrail") if isinstance(work.get("cactus:vineTrail"), list) else []
        trail_text = " ".join(
            f"{c.get('title', '')} {c.get('venue', '')} {c.get('year', '')} {c.get('whatWasPruned', '')}"
            for c in trail
            if isinstance(c, dict)
        )
        return {
            "speciesType": self.key,
            "speciesLabel": self.label,
            "trailCount": len(trail),
            "trailText": trail_text,
        }

    def mail_template(self, contact: str, oai_prefix: str = "oai:cactuspress.eu") -> str:
        subject = "[WORK] [VINE] <Your Full-Picture Synthesis Title>"
        body = (
            "--- CACTUS PRESS WILD VINE SUBMISSION (keep Key: Value lines for the Mailroom) ---\n"
            "Species-Type: vine\n"
            "Title: <Your Full-Picture Synthesis Title>\n"
            "Author: <Your name or pseudonym>\n"
            "Tagline: <One sharp sentence describing the hidden core argument>\n"
            "Keywords: <comma-separated tags>\n"
            "Preferred-Stall: <stall-slug | new>\n"
            "Tangle-Guess: <tendril | entangled | rootbound | canopy>\n"
            "License-Agreed: CC-BY-4.0 + Cactus Handle With Caution Rider (yes)\n"
            f"OAI-Prefix: {oai_prefix}\n"
            "\n"
            "Trail-Of-Cuttings (list your connected papers, chapters, talks, or interventions):\n"
            "- (Year, Venue, paper|chapter|talk|intervention) <Title 1> | <URL or DOI> | Pruned: <What had to be cut or softened>\n"
            "- (Year, Venue, paper|chapter|talk|intervention) <Title 2> | <URL or DOI> | Pruned: <What had to be cut or softened>\n"
            "- (Year, Venue, paper|chapter|talk|intervention) <Title 3> | <URL or DOI> | Pruned: <What had to be cut or softened>\n"
            "\n"
            "Full-Picture-Synthesis & Notes-For-Editors:\n"
            "<Attach your bespoke Full-Picture Synthesis .md/.tex/.docx (plus tone notes for human & AI readers), or paste below>\n"
        )
        return _build_mailto(contact, subject, body)


VINE_SPECIES_DEF = VineSpecies(
    key="vine",
    label="Wild Vine",
    plural="Wild Vines",
    scale_key="tangleScale",
    scale_noun="Tangle",
    badge_label="Wild Vine · Stretched Argument",
    sheet_kicker="Wild Vine · Original Unpublished Introduction",
    reading_kicker="Original Unpublished Introduction (Wild Vine)",
    cover_edition_subtitle="WILD VINE · ORIGINAL UNPUBLISHED INTRODUCTION",
    report_heading="File a Tangle Report (Email to Stall)",
    report_prompt='Tap a tendril to send a prefilled <code>[BLEED]</code> tangle note to the stall curator.',
    handling_heading="How to Handle This Vine",
    cultivar_stamp="VINE CULTIVAR",
    cultivar_verb="Pruned &amp; hung with a satin ribbon by",
    touch_prefixes={
        1: "Whoa—a loose tendril grabbed my sleeve! This vine connects…",
        2: "Hey, I'm mildly entangled here! Follow the cuttings…",
        3: "Help! Totally root-bound across venues! This vine reveals…",
        4: "SWALLOWED BY THE CANOPY!! Bring shears! This vine exposes…",
    },
    show_wild_encounters_by_default=False,
)
