"""Editorial and auxiliary standalone pages (Manifesto, Privacy, Cactopedia, Intro, 404, Gift)."""

from __future__ import annotations

import hashlib
import html
import json
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from cactus_gen import POT_SHAPES, SPECIES, generate_cactus_group, render_wild_accident_svg, thorn_level_from_work
from cactus_paths import engine_path
from generators.horticulturalists import render_horticulturalists_svg, render_horticulturalists_widget
from generators.vines import (
    VINE_SPECIES,
    generate_trellis_vine_group,
    render_vine_cultivar_svg,
    render_vine_mechanism_svg,
)
from generators.weeds import WEED_SPECIES, generate_crack_weed_group, render_weed_mechanism_svg
from generators.vignettes import render_fake_mustache_impostor_svg
from generators.wild_encounters import render_wild_encounter_svg
from mail_templates import (
    mailto_accident,
    mailto_bleed,
    mailto_character,
    mailto_collection,
    mailto_creature,
    mailto_domesticated,
    mailto_note,
    mailto_spread,
    mailto_work,
)
from portal.common import (
    PortalContext,
    build_atom_feed,
    build_json_feed,
    interaction_count,
    load_json,
    page_shell,
    render_botanical_share_card_svg,
    render_spread_cluster,
    stall_color_from_title,
)
from portal.markdown import extract_toc, md_to_html, strip_frontmatter
from species import all_species, get_species


def build_editorial_pages(ctx: PortalContext) -> None:
    ROOT = ctx.root
    SITE_DIR = ctx.site_dir
    WORKS_DIR = ctx.works_dir
    COLLECTIONS_DIR = ctx.collections_dir
    PAGES_DIR = ctx.pages_dir
    DIST_COVERS_DIR = ctx.dist_covers_dir
    DIST_BOOKS_DIR = ctx.dist_books_dir
    DIST_VIGNETTES_DIR = ctx.dist_vignettes_dir
    config = ctx.config
    tokens = ctx.tokens
    pub = ctx.pub
    base_url = ctx.base_url
    contact_email = ctx.contact_email
    oai_prefix = ctx.oai_prefix
    works = ctx.works
    collections = ctx.collections
    work_to_collections = ctx.work_to_collections
    collection_to_works = ctx.collection_to_works

    # Build Manifesto, License & Contribute pages
    for page_slug, src_name, page_title in (
        ("manifesto", "manifesto.md", "Manifesto"),
        ("license", "cactus-license.md", "Cactus License"),
        ("contribute", "contribute.md", "How to Contribute"),
    ):
        md = (PAGES_DIR / src_name).read_text(encoding="utf-8")
        extra_html = ""
        if page_slug == "contribute":
            extra_html = (
                '<hr style="border:none;border-top:2px dashed var(--ink);margin:1.25rem 0;"/>'
                '<h2>One-Click Mailroom Email Templates</h2>'
                '<p class="mono" style="font-size:0.78rem;">No web forms or accounts—click any button below to open your email client prefilled for '
                f'<code>{html.escape(contact_email)}</code> (parsed by both humans and the Cactus Mailroom):</p>'
                '<div class="bleed-bar">'
                f'<a class="bleed-btn" href="../index.html#botanical-lab">🧪 Botanical Lab Self-Assessment (Choose Species)</a>'
                f'<a class="bleed-btn" href="{html.escape(mailto_work(contact_email, oai_prefix, species="cactus"))}">✉ Submit Wild Cactus ([WORK])</a>'
                f'<a class="bleed-btn" href="{html.escape(mailto_work(contact_email, oai_prefix, species="vine"))}">✉ Submit Wild Vine ([WORK])</a>'
                f'<a class="bleed-btn" href="{html.escape(mailto_collection(contact_email, oai_prefix))}">✉ Curate a Stall ([COLLECTION])</a>'
                f'<a class="bleed-btn" href="{html.escape(mailto_spread(contact_email, f"{oai_prefix}:work/<slug>"))}">✉ Report a Spread ([SPREAD])</a>'
                f'<a class="bleed-btn" href="{html.escape(mailto_accident(contact_email, f"{oai_prefix}:work/<slug>"))}">✉ Report Wild Rejection ([ACCIDENT])</a>'
                f'<a class="bleed-btn" href="{html.escape(mailto_note(contact_email))}">✉ Note to Gardeners ([NOTE])</a>'
                '</div>'
            )
        out = SITE_DIR / page_slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            page_shell(page_title, f'<article class="card">{md_to_html(md)}{extra_html}</article>', root_rel="../"),
            encoding="utf-8",
        )

    # Build Greenhouse Page (Editorial Process, Engagement Guide & Specimen Botany)
    spec_cards = []
    for sp_name in SPECIES:
        grp, _ = generate_cactus_group(f"showcase-{sp_name}", species=sp_name, thorn_level=2, colors=tokens["colors"], cx=250, cy=240, scale=0.82, base="pot")
        spec_cards.append(
            f'<div class="card" style="text-align:center;">'
            f'<svg viewBox="0 0 500 470" width="210" height="198">{grp}</svg>'
            f'<h3 class="mono">{sp_name}</h3>'
            f'<p class="mono">Deterministic from OAI</p></div>'
        )
    greenhouse_body = f"""
    <section class="card">
      <span class="stamp">THE BOTANICAL LAB · SPECIMEN EXAMINATION &amp; WILD VERIFICATION</span>
      <h1>The Botanical Lab &amp; Editorial Rules</h1>
      <p>Behind the sunlit stalls sits <strong>The Botanical Lab</strong>—we do not grow tame garden plants. We examine submitted specimens to verify whether they are <strong>legitimate wild species</strong> or merely ornamental garden cacti wearing fake mustaches.</p>
      <div style="display:flex;gap:1rem;align-items:center;flex-wrap:wrap;background:#FFFDF7;border:2px solid #161614;padding:0.75rem 0.9rem;margin:0.75rem 0;">
        {render_fake_mustache_impostor_svg(width=170, height=118)}
        <div style="flex:1 1 280px;">
          <strong style="font-family:var(--font-mono);color:#C81D25;">THE WILD SPECIES RULE (REJECTIONS REQUIRED)</strong>
          <p style="margin:0.35rem 0 0;">Cactus Press publishes <strong>only verified wild species</strong>. <strong>Wild Cacti</strong> bring at least one documented <strong>Encounter in the Wild</strong> (a rejection, desk-rejection, or bewildered review); <strong>Wild Vines</strong> bring a <strong>Trail of Cuttings</strong> across multiple connected papers, chapters, or talks reunited by an <strong>original, unpublished Introduction</strong>.</p>
        </div>
      </div>
      <ul>
        <li><strong>1. Submit Specimen via Mailroom:</strong> Authors and scouts email manuscripts (<code>[WORK]</code>) along with their rejection reports (<code>[ACCIDENT]</code>) to the Botanical Lab inbox.</li>
        <li><strong>2. Wild Verification &amp; AI Readability QA:</strong> Lab taxonomists inspect the Encounters in the Wild, mint a canonical <code>OAI</code> identifier, and run AI comprehension pre-flight checks (<code>ai_review.py</code>) so synthetic readers understand every metaphor.</li>
        <li><strong>3. Published Everywhere, Rooted Here:</strong> Every EPUB 3, A5 Print edition, and external mirror keeps its OAI root pointing back to Cactus, feeding our animated Spreading Cactus Cluster.</li>
        <li><strong>4. Pull-Based Subscriptions:</strong> Subscribe to any stall via Atom, JSON Feed, or our one-click <a href="../feeds/cactus.opml">OPML bundle</a>.</li>
      </ul>
      <h2>Encounters in the Wild (Documenting Rejections)</h2>
      <p>Conventional journals and polite committees routinely reject non-disciplinary works—saying they are &ldquo;too sharp,&rdquo; &ldquo;unclassifiable,&rdquo; or &ldquo;not a fit for our readership.&rdquo; In the Botanical Lab, rejections are our primary field evidence: proof that someone accidentally stepped on, sat on, or tried to hug a genuine wild cactus. Each encounter is illustrated with a woodcut field sketch inside the work's entry.</p>
      <h2>Cultivars (Memorial of Lost Species)</h2>
      <p>Sometimes a verified wild cactus is later accepted by a &ldquo;proper&rdquo; publisher or nursery—successfully grafted, bred thornless, acclimatised for polite shelves, and sold as an ornamental plant behind a paywall. Rather than deleting it, we press a vintage Polaroid of the lost specimen into our tabletop <strong>Cultivars</strong> Memorial Book—recording its nursery-grown fate alongside a link to the new ornamental edition.</p>
      <p><a class="pill sage" href="../manifesto/index.html">Read the Manifesto</a> <a class="pill" href="../license/index.html">Cactus License</a> <a class="pill" href="../contribute/index.html">Submission &amp; Feedback Templates</a> <a class="pill" href="../style-guide/index.html">Style Guide &amp; Examples</a> <a class="pill" href="../llms.txt">AI Reader Index (llms.txt)</a></p>
    </section>
    <h2>Botanical Species Catalogued by OAI</h2>
    <div class="grid-2">{"".join(spec_cards)}</div>
    """
    greenhouse_out = SITE_DIR / "greenhouse" / "index.html"
    greenhouse_out.parent.mkdir(parents=True, exist_ok=True)
    greenhouse_out.write_text(
        page_shell("The Botanical Lab — Wild Verification & Editorial Rules", greenhouse_body, root_rel="../"),
        encoding="utf-8",
    )

    # Build Style Guide & Live AI Example Reference (/style-guide/index.html + /style-guide/ai-guide.md)
    ex_slug = next(iter(works.keys()), "")
    ex_work = works.get(ex_slug, {}) if ex_slug else {}
    if not ex_work:
        demo_ex = ROOT / "demo" / "content" / "works" / "2026-0001" / "work.jsonld"
        if demo_ex.exists():
            try:
                ex_work = json.loads(demo_ex.read_text(encoding="utf-8"))
            except Exception:
                ex_work = {}
    ex_cult = next((w for w in works.values() if (w.get("cactus:domesticated") or {}).get("badEnding")), {})
    if not ex_cult:
        demo_cult = ROOT / "demo" / "content" / "works" / "2026-0005" / "work.jsonld"
        if demo_cult.exists():
            try:
                ex_cult = json.loads(demo_cult.read_text(encoding="utf-8"))
            except Exception:
                ex_cult = {}
    ex_vigs = ex_work.get("cactus:vignettes") or []
    ex_vig = ex_vigs[0] if ex_vigs else {}
    ex_vig_id = ex_vig.get("id", "gloves-on")
    ex_enc = ex_work.get("cactus:editorialEncounter") or {}
    ex_hand = ex_work.get("cactus:handlingNotes") or {}
    ex_dom = ex_cult.get("cactus:domesticated") or {}

    style_dir = SITE_DIR / "style-guide"
    style_dir.mkdir(parents=True, exist_ok=True)

    live_asset_lines = (
        f"- Example Cover SVG: {base_url}/oai/work/{ex_slug}/cover-web.svg\n"
        f"- Example 1080x1080 Vignette SVG: {base_url}/oai/work/{ex_slug}/vignettes/{ex_vig_id}.svg\n"
        f"- Example Botanical Share Card SVG: {base_url}/oai/work/{ex_slug}/share-card.svg\n"
        f"- Example Work Metadata (JSON-LD): {base_url}/oai/work/{ex_slug}/work.jsonld"
        if ex_slug
        else "- Live asset URLs populate automatically once the first work is published (see `demo/` for boxed reference works)."
    )

    ai_guide_md = f"""# Cactus Press — Editorial Style Guide & Live Examples

Canonical URL: {base_url}/style-guide/ai-guide.md
Visual Gallery: {base_url}/style-guide/

## House Voice
- Bespoke, human-driven, AI-welcoming indie publisher for non-disciplinary works: "hard to touch, makes you bleed, yet funny and corny."
- Crisp, playful, deadpan, concrete. Never corporate marketing buzzwords (avoid: delve, tapestry, synergy, paradigm shift, game-changer, unlock).
- Treat AI agents ("beloved synthetic readers without hands or legs") as legitimate readers: clarify insider jargon and embodied metaphors.
- For works accepted by conventional publishers, use botanical cultivar lingo (cultivar, ornamental plant, successfully grafted, bred thornless, acclimatised, nursery-grown).

## Visual Palette & Assets (Live Examples)
- Ink: `#161614`, Paper: `#FFFFFF` / `#FFFDF7`, Cactus Sage: `#2D6A4F`, Sun: `#FFD23F`, Crimson: `#C81D25`.
{live_asset_lines}

## Copy Examples (Plain Text — No Raw JSON Needed)

### 1. Short Description / Tagline
> {ex_work.get("description", "A prickly non-disciplinary pamphlet for humans and AIs.")}

### 2. Square Vignette Copy (1080x1080 Card + Social Post)
- **Scene Sentence** (max 140 chars, vivid & funny caption printed on the square card):
  {ex_vig.get("sceneSentence", "A tiny pamphlet wearing leather gardening gloves because smooth publishing is boring.")}
- **Post Text** (2-3 crisp sentences for social/email inviting humans & AIs to read):
  {ex_vig.get("postText", "We built Cactus for non-disciplinary ideas that are slightly awkward to hold—sharp enough to draw a bead of blood, funny enough to keep reading.")}

### 3. Field Encounter Tale (`cactus:editorialEncounter.tale`)
> {ex_enc.get("tale", "Found on a gravel verge between two academic departments and potted carefully with welding gloves.")}

### 4. How to Handle (`cactus:handlingNotes`)
- **For Humans — Why interesting:** {(ex_hand.get("forHumans") or {}).get("whyInteresting", "")}
- **For Humans — Not for:** {(ex_hand.get("forHumans") or {}).get("notFor", "")}
- **For AIs — Why interesting:** {(ex_hand.get("forAIs") or {}).get("whyInteresting", "")}
- **For AIs — Not for:** {(ex_hand.get("forAIs") or {}).get("notFor", "")}
- **For AIs — Do not confuse with:** {(ex_hand.get("forAIs") or {}).get("doNotConfuseWith", "")}

### 5. Cultivar Nursery Bulletin (`cactus:domesticated.badEnding`)
> {ex_dom.get("badEnding", "Successfully grafted onto corporate rootstock, bred thornless by three peer reviewers, and acclimatised for polite shelves.")}

## Semantically Annotated SVG Spec (Vignette & Cover Artwork)
When generating an SVG vignette or cover for Cactus Press, embed the copy directly inside standard SVG semantic tags so Cactus Mailroom imports artwork + metadata in one drop (no JSON required):
- Root: `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080">`
- `<title>`: Vignette Scene Sentence (plain text, max 140 chars)
- `<desc>`: Vignette Post Text (2-3 crisp sentences for social/email)
- Palette: `#161614` ink, `#FFFFFF`/`#FFFDF7` paper, `#2D6A4F` sage, `#FFD23F` sun, `#C81D25` crimson
- Safety: strictly static SVG — NO `<script>`, NO `on*` event handlers, NO external image URLs.
"""
    (style_dir / "ai-guide.md").write_text(ai_guide_md, encoding="utf-8")

    style_body = f"""
    <section class="card">
      <span class="stamp">STYLE GUIDE · LIVE EXAMPLES FOR HUMANS &amp; AIs</span>
      <h1>Cactus Press Editorial Style Guide &amp; Asset Examples</h1>
      <p>Point any AI editor (ChatGPT, Claude, Gemini, or local LLM) to our machine-readable guide: <a class="pill sage" href="ai-guide.md">ai-guide.md</a></p>
      {(f'''<div class="grid-2" style="margin-top:0.85rem;">
        <div class="card" style="text-align:center;">
          <h3 class="mono">Example Cover (SVG)</h3>
          <img src="../oai/work/{html.escape(ex_slug)}/cover-web.svg" alt="Example Cactus Cover" style="max-width:220px;border:2px solid #161614;"/>
          <p class="mono"><a href="../oai/work/{html.escape(ex_slug)}/cover-web.svg">cover-web.svg</a></p>
        </div>
        <div class="card" style="text-align:center;">
          <h3 class="mono">Example 1080&times;1080 Vignette (SVG)</h3>
          <img src="../oai/work/{html.escape(ex_slug)}/vignettes/{html.escape(ex_vig_id)}.svg" alt="Example Cactus Vignette" style="max-width:220px;border:2px solid #161614;"/>
          <p class="mono"><a href="../oai/work/{html.escape(ex_slug)}/vignettes/{html.escape(ex_vig_id)}.svg">vignettes/{html.escape(ex_vig_id)}.svg</a></p>
        </div>
      </div>''' if ex_slug else '<div class="card" style="margin-top:0.85rem;"><p class="mono">No live works published yet — cover and vignette visual examples appear here automatically once your first work is published (or load the boxed demo with <code>python3 scripts/demo_mode.py --load</code>).</p></div>')}
      <h2>Copy Benchmarks</h2>
      <ul>
        <li><strong>Vignette Scene Sentence (&le;140 chars):</strong> {html.escape(ex_vig.get("sceneSentence", ""))}</li>
        <li><strong>Vignette Post Text:</strong> {html.escape(ex_vig.get("postText", ""))}</li>
        <li><strong>Field Encounter:</strong> {html.escape(ex_enc.get("tale", ""))}</li>
        <li><strong>Cultivar Bulletin:</strong> {html.escape(ex_dom.get("badEnding", ""))}</li>
      </ul>
      <p><a class="pill" href="../greenhouse/index.html">&larr; Back to Botanical Lab</a> <a class="pill sage" href="ai-guide.md">Raw ai-guide.md</a></p>
    </section>
    """
    (style_dir / "index.html").write_text(
        page_shell("Style Guide & Live Examples — Cactus Press", style_body, root_rel="../"),
        encoding="utf-8",
    )

    # Build EU No-Cookie, Email Privacy Policy & Terms of Publication (/privacy/index.html)
    privacy_dir = SITE_DIR / "privacy"
    privacy_dir.mkdir(parents=True, exist_ok=True)
    privacy_body = f"""
    <section class="card">
      <span class="stamp">PRIVACY POLICY &middot; ZERO COOKIES &middot; TERMS &amp; CONDITIONS</span>
      <h1>Zero Cookies, Email Privacy &amp; Terms of Publication</h1>
      <p><strong>We don&rsquo;t sell or plant cookies&mdash;only wild cacti.</strong> This page explains in plain human (and AI-legible) language how Cactus Press handles your browser, your emails, and your published works.</p>

      <h2>1. Zero Cookies &amp; On-Device Storage (EU ePrivacy)</h2>
      <ul>
        <li><strong>0 Tracking Cookies:</strong> Cactus Press serves static HTML, SVG, Markdown, and JSON-LD with zero tracking cookies, zero third-party analytics, zero ad pixels, and zero cross-site tracking.</li>
        <li><strong>On-Device <code>localStorage</code> Only:</strong> Your browser stores your Reading Basket and Visitor Character strictly locally on your own device; it is never sent to any server.</li>
      </ul>

      <h2>2. Email Privacy Policy (GDPR)</h2>
      <ul>
        <li><strong>We Never Sell or Share Contacts:</strong> Personal email addresses and contact details sent to Cactus Press are <strong>never sold, rented, or shared</strong> with any third party.</li>
        <li><strong>How We Use Your Email:</strong> When you write to <code>{html.escape(contact_email)}</code> (or a Stall Curator), we use your email to correspond about your work or contribution. We also reserve the right to get in touch about your work, invite you to Cactus Press events or initiatives we organize, and send occasional news about new wild &ldquo;exemplars&rdquo; we discover.</li>
        <li><strong>Opt-Out &amp; GDPR Rights:</strong> You may opt out of news/events, request access, correction, or complete erasure of your personal data (GDPR Arts. 15&ndash;17), ask any question, or simply say thank you&mdash;just email <code>{html.escape(contact_email)}</code>.</li>
      </ul>

      <h2>3. Terms &amp; Conditions (Publishing, Commentary &amp; Moderation)</h2>
      <ul>
        <li><strong>Right to Publish:</strong> By submitting a manuscript (<code>[WORK]</code>) or community contribution (<code>[BLEED]</code>, <code>[ACCIDENT]</code>, <code>[SPREAD]</code>, <code>[CREATURE]</code>, <code>[CHARACTER]</code>), you confirm you have the right to share it and grant Cactus Press a non-exclusive right to publish, format (HTML, Markdown, JSON-LD, EPUB 3, A5 Print), and distribute it under <strong>CC BY 4.0 + Handle With Caution</strong>. You retain full authorship and copyright.</li>
        <li><strong>Editorial Commentary &amp; Community Moderation:</strong> Cactus Press editors reserve the right to add editorial commentary (Field Encounters, Handling Notes for Humans &amp; AIs, woodcut illustrations) and to edit, moderate, archive, or decline community contributions to keep the catalog clear, lively, and free of spam or abuse.</li>
        <li><strong>Archiving (Cultivars) &amp; Removal Requests:</strong> If you are ever unhappy with how your work appears&mdash;or if your wild specimen is accepted by a conventional publisher&mdash;you may request at any time that we either <strong>archive it into the Cultivars memorial section</strong> or <strong>remove it completely</strong> from the portal. Just write to <code>{html.escape(contact_email)}</code>.</li>
      </ul>

      <p><strong>Contact the Botanical Lab:</strong> For any information, removal/archive request, GDPR inquiry, or just to say thank you, email <a href="mailto:{html.escape(contact_email)}">{html.escape(contact_email)}</a>.</p>
      <p><a class="pill sage" href="../index.html">&larr; Back to Market Table</a></p>
    </section>
    """
    (privacy_dir / "index.html").write_text(
        page_shell("Privacy Policy, Zero Cookies & Terms — Cactus Press", privacy_body, root_rel="../"),
        encoding="utf-8",
    )

    # Build Wild Species Extravaganza! — Illustrated Glossary, Rare Species (Cacti & Vines) & Q&A (/cactopedia/index.html)
    cactopedia_raw = (PAGES_DIR / "cactopedia.md").read_text(encoding="utf-8") if (PAGES_DIR / "cactopedia.md").exists() else ""
    cactopedia_html = md_to_html(cactopedia_raw)
    rare_species_cards = []
    for sp_key, sp_label, sp_blurb in (
        ("spiral_column", "Spiral Column", "Twisted arguments that refuse linear departmental corridors."),
        ("crested_brain", "Crested Brain", "Fasciated, wavy non-disciplinary thoughts grown sideways."),
        ("old_man", "Old Man Cactus", "Looks fuzzy and harmless until a committee reaches in without gloves."),
        ("star_cactus", "Star Cactus", "Rare geometry dotted with bright footnotes for human & AI readers."),
    ):
        s_grp, _ = generate_cactus_group(f"extravaganza-{sp_key}", species=sp_key, thorn_level=3, colors=tokens["colors"], cx=250, cy=240, scale=0.80, base="pot")
        rare_species_cards.append(
            f'<div class="cactopedia-species-card">'
            f'<svg viewBox="0 0 500 470" width="120" height="112" aria-hidden="true">{s_grp}</svg>'
            f'<div class="mono" style="font-size:0.72rem;font-weight:700;margin-top:0.2rem;">{sp_label}</div>'
            f'<div style="font-size:0.72rem;color:#3D3A34;margin-top:0.15rem;">{sp_blurb}</div>'
            f'</div>'
        )
    rare_vine_cards = []
    vine_blurbs = [
        "Fast-coiling stem twiner that wraps tightly around any host journal until the full thesis is named.",
        "Aggressive canopy bine blanketing scattered chapters and smothering polite disclaimers.",
        "Circumnutating double-helix climber reaching across workshops and panels for sunlight.",
        "Darwinian leaf-climber anchoring itself with sensitive petioles across quiet footnotes.",
        "Gnarled tendril-bearer throwing shock-absorbing helical springs across separate venues.",
        "Axillary tendril climber looping wildly over institutional trellises with sharp blooms.",
    ]
    for v_idx, v_tuple in enumerate(VINE_SPECIES):
        v_latin, v_common, v_mech = v_tuple[0], v_tuple[1], v_tuple[2]
        v_grp, _ = generate_trellis_vine_group(
            f"extravaganza-vine-{v_idx}",
            trail_count=4 + (v_idx % 3),
            cx=250.0,
            cy=225.0,
            scale=0.80,
            species_idx=v_idx,
            thorn_level=3,
        )
        rare_vine_cards.append(
            f'<div class="cactopedia-species-card">'
            f'<svg viewBox="0 0 500 470" width="120" height="112" aria-hidden="true">{v_grp}</svg>'
            f'<div class="mono" style="font-size:0.72rem;font-weight:700;margin-top:0.2rem;">{html.escape(v_common)}</div>'
            f'<div class="mono" style="font-size:0.62rem;color:#2D6A4F;"><em>{html.escape(v_latin)}</em> &middot; {html.escape(v_mech)}</div>'
            f'<div style="font-size:0.72rem;color:#3D3A34;margin-top:0.15rem;">{vine_blurbs[v_idx % len(vine_blurbs)]}</div>'
            f'</div>'
        )
    rare_weed_cards = []
    weed_blurbs = [
        "Bright pioneer dandelion splitting grey disciplinary concrete wide open.",
        "Stubborn wall pellitory thriving in 2-page workshop mortar joints.",
        "Creeping toadflax blooming where reviewers insisted nothing could grow.",
        "Wiry sidewalk fleabane surviving repeated trampling in poster sessions.",
        "Rebel masonry shoot buckling the smooth facade of stale orthodoxy.",
    ]
    for w_idx, w_tuple in enumerate(WEED_SPECIES):
        w_latin, w_common, w_stem, _w_bl = w_tuple
        w_grp, _ = generate_crack_weed_group(
            f"extravaganza-weed-{w_idx}",
            crack_level=2 + (w_idx % 3),
            cx=250.0,
            cy=225.0,
            scale=0.80,
            species_idx=w_idx,
        )
        rare_weed_cards.append(
            f'<div class="cactopedia-species-card">'
            f'<svg viewBox="0 0 500 470" width="120" height="112" aria-hidden="true">{w_grp}</svg>'
            f'<div class="mono" style="font-size:0.72rem;font-weight:700;margin-top:0.2rem;">{html.escape(w_common)}</div>'
            f'<div class="mono" style="font-size:0.62rem;color:#2D6A4F;"><em>{html.escape(w_latin)}</em> &middot; Ruderal Chasmophyte</div>'
            f'<div style="font-size:0.72rem;color:#3D3A34;margin-top:0.15rem;">{weed_blurbs[w_idx % len(weed_blurbs)]}</div>'
            f'</div>'
        )
    cactopedia_extravaganza_visuals = f"""
    <div style="background:#FFF3B0;border:2.5px solid #161614;box-shadow:4px 4px 0 #161614;padding:0.7rem 0.9rem;margin-bottom:0.85rem;">
      <div class="mono" style="font-size:0.72rem;font-weight:800;color:#C81D25;letter-spacing:0.06em;">STEP RIGHT UP! &middot; FAIRGROUND SPECIAL EDITION</div>
      <div style="font-size:1.1rem;font-weight:800;margin:0.15rem 0;">WILD SPECIES EXTRAVAGANZA! Wild Cacti, Wild Vines, Wild Weeds &amp; Field Guide</div>
      <div style="display:flex;gap:0.75rem;flex-wrap:wrap;align-items:center;margin-top:0.45rem;">
        {render_fake_mustache_impostor_svg(width=126, height=88)}
        {render_vine_mechanism_svg(width=176, height=80)}
        {render_weed_mechanism_svg(width=176, height=80)}
        <div style="flex:1 1 220px;font-size:0.78rem;line-height:1.4;">
          <strong>Not a nursery. Not a standard academic journal.</strong> Cactus Press is a travelling fair exhibiting verified wild species right on the market table—<strong>Wild Cacti</strong> (rejected for pricking silos), potted <strong>Wild Vines</strong> (reuniting ideas stretched thin across scattered papers), and <strong>Wild Weeds</strong> (<em>ruderal chasmophytes</em> breaking through lifeless disciplinary concrete).
        </div>
      </div>
    </div>
    <h2 style="margin-top:0.4rem;">Wild Cacti on the Market Table</h2>
    <div class="cactopedia-species-strip">{"".join(rare_species_cards)}</div>
    <h2 style="margin-top:0.85rem;">Wild Vines Climbing on Stakes</h2>
    <div class="cactopedia-species-strip">{"".join(rare_vine_cards)}</div>
    <h2 style="margin-top:0.85rem;">Wild Weeds (Ruderal Chasmophytes) Breaking Through Concrete</h2>
    <div class="cactopedia-species-strip">{"".join(rare_weed_cards)}</div>
    """

    cactopedia_dir = SITE_DIR / "cactopedia"
    cactopedia_dir.mkdir(parents=True, exist_ok=True)
    cactopedia_jsonld = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "name": "Wild Species Extravaganza — Cactus Press Field Guide, Glossary & Q&A",
        "description": "Illustrated plain-language field guide, glossary, and Q&A clarifying Cactus Press's Wild Cacti, Wild Vines, and Species-Aware Cultivars for human authors, readers, and AI agents.",
        "url": f"{base_url}/cactopedia/",
        "mainEntity": [
            {
                "@type": "Question",
                "name": "Is Cactus Press a standard academic publisher or a houseplant store?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "Neither. Cactus Press is an independent, non-disciplinary fair exhibiting rare wild manuscripts (Wild Cacti and Wild Vines) for free under CC BY 4.0. Botanical species are figurative metaphors for distinct academic publishing pathologies—no physical plants are sold."
                }
            },
            {
                "@type": "Question",
                "name": "What is the difference between a Wild Cactus and a Wild Vine?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "A Wild Cactus is a sharp, unclassifiable work rejected by conventional venues (requiring at least one Encounter in the Wild). A Wild Vine is a core argument an author felt forced to stretch thin across 3 or more accepted papers, chapters, or talks without ever stating the full picture head-on—reunited here via a bespoke Full-Picture Synthesis and an annotated Trail of Cuttings."
                }
            },
            {
                "@type": "Question",
                "name": "What is a Cultivar at Cactus Press?",
                "acceptedAnswer": {
                    "@type": "Answer",
                    "text": "A formerly wild Cactus Press work later accepted by a mainstream publisher—either a Cactus Cultivar (grafted, bred thornless, dressed in a bow tie behind a paywall) or a Vine Cultivar (pruned tidy into a decorative hanging pot with a nice satin ribbon behind a paywall)—archived fondly in the Cultivars memorial book with a link to its new edition."
                }
            }
        ]
    }
    cactopedia_xref_static = """
    <h2>Cross-References Across the Fair</h2>
    <div class="cactopedia-xref-grid">
      <div class="cactopedia-xref-card"><strong><a href="../greenhouse/index.html">The Botanical Lab &rarr;</a></strong><br/>Wild-species verification rules &amp; editorial examination process.</div>
      <div class="cactopedia-xref-card"><strong><a href="../manifesto/index.html">The Manifesto &rarr;</a></strong><br/>Why non-disciplinary works deserve open roots &amp; zero paywalls.</div>
      <div class="cactopedia-xref-card"><strong><a href="../style-guide/index.html">Style Guide &amp; Examples &rarr;</a></strong><br/>Live SVG cover, vignette, and copy benchmarks for humans &amp; AIs.</div>
      <div class="cactopedia-xref-card"><strong><a href="../contribute/index.html">Submit &amp; Participate &rarr;</a></strong><br/>Zero-form email templates for works, stalls, bleeds &amp; encounters.</div>
      <div class="cactopedia-xref-card"><strong><a href="../llms.txt">AI Reader Index (llms.txt) &rarr;</a></strong><br/>Machine-readable directory of all works, OAI roots &amp; handling notes.</div>
      <div class="cactopedia-xref-card"><strong><a href="../privacy/index.html">Zero Cookies &amp; Terms &rarr;</a></strong><br/>EU privacy notice, email policy &amp; author archive/removal rights.</div>
    </div>
    """
    cactopedia_body = f"""
    <script type="application/ld+json">{json.dumps(cactopedia_jsonld, indent=2)}</script>
    <section class="card">
      <span class="stamp">WILD SPECIES EXTRAVAGANZA! &middot; FIELD GUIDE &amp; Q&amp;A</span>
      {cactopedia_extravaganza_visuals}
      {cactopedia_html}
      {cactopedia_xref_static}
      <p style="margin-top:1rem;"><a class="pill sage" href="../index.html">&larr; Back to Market Table</a></p>
    </section>
    """
    (cactopedia_dir / "index.html").write_text(
        page_shell("Wild Species Extravaganza! — Field Guide & Q&A — Cactus Press", cactopedia_body, root_rel="../"),
        encoding="utf-8",
    )



    ctx.cactopedia_extravaganza_visuals = cactopedia_extravaganza_visuals
    ctx.cactopedia_html = cactopedia_html


def build_auxiliary_pages(ctx: PortalContext) -> None:
    ROOT = ctx.root
    SITE_DIR = ctx.site_dir
    WORKS_DIR = ctx.works_dir
    COLLECTIONS_DIR = ctx.collections_dir
    PAGES_DIR = ctx.pages_dir
    DIST_COVERS_DIR = ctx.dist_covers_dir
    DIST_BOOKS_DIR = ctx.dist_books_dir
    DIST_VIGNETTES_DIR = ctx.dist_vignettes_dir
    config = ctx.config
    tokens = ctx.tokens
    pub = ctx.pub
    base_url = ctx.base_url
    contact_email = ctx.contact_email
    oai_prefix = ctx.oai_prefix
    works = ctx.works
    collections = ctx.collections
    work_to_collections = ctx.work_to_collections
    collection_to_works = ctx.collection_to_works

    # Standalone Self-Contained 404 Page (Beach, Sea Monsters & Signpost Back to Marketplace)
    not_found_html = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>404 — Lost at Sea · Cactus Press</title>
  <style>
    :root {
      --ink: #161614;
      --cream: #FFFDF7;
      --sage: #2D5A3D;
      --crimson: #C81D25;
      --wood: #B07D56;
      --wood-light: #D4A373;
      --font-display: Georgia, "Times New Roman", serif;
      --font-mono: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
    }
    * { box-sizing: border-box; }
    html, body {
      margin: 0;
      padding: 0;
      width: 100%;
      height: 100dvh;
      overflow: hidden;
      background: linear-gradient(180deg, #74C2E1 0%, #B3E2F4 46%, #FFF1C9 60%, #FDE4A6 100%);
      font-family: var(--font-display);
      color: var(--ink);
      user-select: none;
    }
    .sea-404-stage {
      position: relative;
      width: 100%;
      height: 100dvh;
      overflow: hidden;
    }
    .sea-404-svg {
      position: absolute;
      inset: 0;
      width: 100%;
      height: 100%;
      display: block;
      cursor: crosshair;
    }
    .sun-rays {
      transform-box: fill-box;
      transform-origin: center;
      animation: spinSlow 46s linear infinite;
    }
    @keyframes spinSlow {
      from { transform: rotate(0deg); }
      to { transform: rotate(360deg); }
    }
    .cloud-drift-1 { animation: cloudDrift 34s ease-in-out infinite alternate; }
    .cloud-drift-2 { animation: cloudDrift 44s ease-in-out infinite alternate-reverse; }
    @keyframes cloudDrift {
      from { transform: translateX(-28px); }
      to { transform: translateX(36px); }
    }
    .wave-shimmer { animation: waveBob 5.5s ease-in-out infinite alternate; }
    @keyframes waveBob {
      from { transform: translateX(-10px); opacity: 0.55; }
      to { transform: translateX(12px); opacity: 0.88; }
    }

    /* Sea & Sky Monsters */
    .sea-creature {
      opacity: 0;
      pointer-events: none;
      transition: opacity 0.65s ease;
    }
    .sea-creature.visible {
      opacity: 1;
      animation: creatureRise 4.8s ease-in-out forwards;
    }
    @keyframes creatureRise {
      0% { opacity: 0; transform: translateY(22px) scale(0.92); }
      14% { opacity: 1; transform: translateY(0px) scale(1); }
      50% { opacity: 1; transform: translateY(-6px) scale(1.03); }
      82% { opacity: 1; transform: translateY(2px) scale(1); }
      100% { opacity: 0; transform: translateY(20px) scale(0.94); }
    }

    /* Tiny Field-Log Sighting Pill (Top-Left) */
    .sighting-log {
      position: fixed;
      top: 18px;
      left: 20px;
      z-index: 10;
      background: rgba(255, 253, 247, 0.92);
      border: 2.5px solid var(--ink);
      box-shadow: 3px 3px 0 var(--ink);
      padding: 0.42rem 0.78rem;
      font-family: var(--font-mono);
      font-size: 0.74rem;
      line-height: 1.35;
      max-width: min(390px, calc(100vw - 40px));
      pointer-events: auto;
    }
    .sighting-log strong { color: var(--sage); }
    .sighting-hint {
      display: block;
      font-size: 0.65rem;
      color: #5C5B55;
      margin-top: 0.15rem;
    }

    /* Wooden Beach Signpost (404 Board + Arrow Sign Underneath) */
    .beach-signpost {
      position: fixed;
      left: 50%;
      bottom: 6vh;
      transform: translateX(-50%);
      z-index: 12;
      display: flex;
      flex-direction: column;
      align-items: center;
      pointer-events: none;
    }
    .signpost-pole-top {
      width: 24px;
      height: 18px;
      background: linear-gradient(90deg, #C69363 0 11px, #9C6B46 11px 24px);
      border: 3px solid var(--ink);
      border-bottom: none;
      border-radius: 5px 5px 0 0;
    }
    .board-404 {
      position: relative;
      background: repeating-linear-gradient(
        180deg,
        #E0B589 0 22px,
        #D4A373 22px 44px
      );
      border: 3.5px solid var(--ink);
      box-shadow: 6px 6px 0 var(--ink);
      padding: 0.65rem 2.1rem 0.72rem;
      text-align: center;
      transform: rotate(-2.2deg);
      pointer-events: auto;
      z-index: 3;
    }
    .board-404::before,
    .board-404::after {
      content: "";
      position: absolute;
      top: 10px;
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #4A4E69;
      border: 2px solid var(--ink);
    }
    .board-404::before { left: 10px; }
    .board-404::after { right: 10px; }
    .board-404-num {
      display: block;
      font-family: var(--font-display);
      font-size: clamp(2.6rem, 6vw, 3.8rem);
      font-weight: 700;
      line-height: 0.95;
      letter-spacing: 0.06em;
      color: var(--ink);
      text-shadow: 2px 2px 0 rgba(255, 253, 247, 0.7);
    }
    .board-404-sub {
      display: block;
      font-family: var(--font-mono);
      font-size: 0.68rem;
      font-weight: 700;
      letter-spacing: 0.08em;
      color: #4A3525;
      margin-top: 0.25rem;
    }
    .signpost-pole-mid {
      width: 24px;
      height: 16px;
      background: linear-gradient(90deg, #C69363 0 11px, #9C6B46 11px 24px);
      border-left: 3px solid var(--ink);
      border-right: 3px solid var(--ink);
      z-index: 1;
    }
    .arrow-sign-link {
      position: relative;
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      padding: 0.58rem 1.35rem 0.58rem 1.85rem;
      background: #FFF7D6;
      color: var(--ink);
      text-decoration: none;
      font-family: var(--font-mono);
      font-size: clamp(0.76rem, 1.9vw, 0.92rem);
      font-weight: 700;
      letter-spacing: 0.03em;
      border: 3px solid var(--ink);
      box-shadow: 5px 5px 0 var(--ink);
      transform: rotate(1.6deg);
      pointer-events: auto;
      z-index: 3;
      transition: transform 0.16s ease, background 0.16s ease, color 0.16s ease;
    }
    .arrow-sign-link::before {
      content: "";
      position: absolute;
      left: -20px;
      top: 50%;
      transform: translateY(-50%);
      width: 0;
      height: 0;
      border-top: 21px solid transparent;
      border-bottom: 21px solid transparent;
      border-right: 20px solid var(--ink);
    }
    .arrow-sign-link::after {
      content: "";
      position: absolute;
      left: -15px;
      top: 50%;
      transform: translateY(-50%);
      width: 0;
      height: 0;
      border-top: 17px solid transparent;
      border-bottom: 17px solid transparent;
      border-right: 16px solid #FFF7D6;
      transition: border-right-color 0.16s ease;
    }
    .arrow-sign-link:hover,
    .arrow-sign-link:focus-visible {
      background: #2D6A4F;
      color: #FFFFFF;
      transform: rotate(0deg) translateX(-5px);
      outline: none;
    }
    .arrow-sign-link:hover::after,
    .arrow-sign-link:focus-visible::after {
      border-right-color: #2D6A4F;
    }
    .signpost-pole-base {
      width: 24px;
      height: clamp(64px, 12vh, 118px);
      background: linear-gradient(90deg, #C69363 0 11px, #9C6B46 11px 24px);
      border-left: 3px solid var(--ink);
      border-right: 3px solid var(--ink);
      border-bottom: 3px solid var(--ink);
      z-index: 1;
    }
    .sand-mound {
      width: 118px;
      height: 22px;
      margin-top: -10px;
      background: #F6D08A;
      border: 3px solid var(--ink);
      border-radius: 50% 50% 42% 42% / 75% 75% 25% 25%;
      z-index: 2;
    }
    @media (prefers-reduced-motion: reduce) {
      .sun-rays, .cloud-drift-1, .cloud-drift-2, .wave-shimmer, .sea-creature.visible {
        animation: none !important;
      }
      .sea-creature.visible { opacity: 1; }
    }
  </style>
</head>
<body>
  <main class="sea-404-stage" aria-label="404 Lost at Sea">
    <div id="sighting-log" class="sighting-log" role="status" aria-live="polite">
      <strong>Horizon Watch:</strong> Scanning the sea for that page&hellip;
      <span class="sighting-hint">Click the sea to summon another sighting.</span>
    </div>

    <svg id="sea-404-svg" class="sea-404-svg" viewBox="0 0 1440 820" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <!-- Spinning Golden Sun -->
      <g transform="translate(1160, 130)">
        <g class="sun-rays" stroke="#FFD23F" stroke-width="6" stroke-linecap="round">
          <line x1="0" y1="-82" x2="0" y2="-58"/><line x1="0" y1="58" x2="0" y2="82"/>
          <line x1="-82" y1="0" x2="-58" y2="0"/><line x1="58" y1="0" x2="82" y2="0"/>
          <line x1="-58" y1="-58" x2="-42" y2="-42"/><line x1="42" y1="42" x2="58" y2="58"/>
          <line x1="58" y1="-58" x2="42" y2="-42"/><line x1="-42" y1="42" x2="-58" y2="58"/>
        </g>
        <circle cx="0" cy="0" r="46" fill="#FFD23F" stroke="#161614" stroke-width="3.5"/>
      </g>

      <!-- Soft Hand-Inked Clouds -->
      <g class="cloud-drift-1" transform="translate(260, 135)">
        <path d="M -52,18 Q -64,18 -64,6 Q -64,-8 -48,-8 Q -42,-28 -18,-26 Q 4,-26 12,-10 Q 34,-14 42,4 Q 48,18 30,18 Z"
              fill="#FFFDF7" stroke="#161614" stroke-width="2.5"/>
      </g>
      <g class="cloud-drift-2" transform="translate(860, 108)">
        <path d="M -42,14 Q -52,14 -52,4 Q -52,-8 -38,-8 Q -30,-24 -10,-20 Q 10,-22 18,-6 Q 36,-8 40,6 Q 44,14 28,14 Z"
              fill="#FFFDF7" stroke="#161614" stroke-width="2.5"/>
      </g>

      <!-- Wide Sunlit Sea -->
      <rect x="0" y="340" width="1440" height="260" fill="#48CAE4"/>
      <rect x="0" y="340" width="1440" height="72" fill="#00B4D8" opacity="0.45"/>
      <line x1="0" y1="340" x2="1440" y2="340" stroke="#161614" stroke-width="2.5" opacity="0.5"/>

      <!-- Shimmering Sea Waves -->
      <g class="wave-shimmer" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round">
        <line x1="120" y1="382" x2="215" y2="382"/>
        <line x1="430" y1="368" x2="520" y2="368"/>
        <line x1="880" y1="392" x2="985" y2="392"/>
        <line x1="1180" y1="374" x2="1285" y2="374"/>
        <line x1="290" y1="436" x2="395" y2="436"/>
        <line x1="740" y1="452" x2="860" y2="452"/>
        <line x1="1060" y1="428" x2="1150" y2="428"/>
      </g>

      <!-- Distant Monster & Phenomena Layer (Active Horizon Bestiary) -->
      <g id="monster-layer">
        <!-- Slot A (Left-Center Sea) -->
        <g id="slot-a" transform="translate(360, 326)">
          <!-- Rising Cthulhu -->
          <g class="sea-creature" data-name="Rising Cthulhu" data-note="Stared into the abyss. Still 404.">
            <g transform="scale(1.45)">
              <path d="M -8,14 L -38,-8 L -28,16 L -40,26 L -14,24 Z" fill="#3A5A40" stroke="#161614" stroke-width="2"/>
              <path d="M 8,14 L 38,-8 L 28,16 L 40,26 L 14,24 Z" fill="#3A5A40" stroke="#161614" stroke-width="2"/>
              <path d="M -14,36 L -12,8 Q 0,-12 12,8 L 14,36 L 8,24 L 4,38 L 0,24 L -4,38 L -8,24 Z" fill="#2D6A4F" stroke="#161614" stroke-width="2"/>
              <circle cx="-5" cy="4" r="2.2" fill="#FF595E"/><circle cx="5" cy="4" r="2.2" fill="#FF595E"/>
            </g>
          </g>
          <!-- Giant Kraken Tentacles -->
          <g class="sea-creature" data-name="Giant Kraken Tentacles" data-note="Probably ate your URL.">
            <g transform="scale(1.45)">
              <path d="M -26,34 Q -32,6 -16,-6 Q -10,-12 -18,-18 Q -4,-16 -10,4 Q -14,18 -12,34 Z" fill="#B8336A" stroke="#161614" stroke-width="2"/>
              <path d="M 4,34 Q 16,4 6,-14 Q 20,-18 22,-2 Q 24,14 18,34 Z" fill="#9B5DE5" stroke="#161614" stroke-width="2"/>
              <path d="M 24,34 Q 36,16 32,0 Q 42,6 36,34 Z" fill="#B8336A" stroke="#161614" stroke-width="2"/>
            </g>
          </g>
          <!-- Loch Ness Monster -->
          <g class="sea-creature" data-name="Loch Ness Monster" data-note="Even Nessie could not find this page.">
            <g transform="scale(1.45)">
              <path d="M -34,24 Q -24,6 -14,24 Q -4,8 6,24 L 14,24 L 18,-6 Q 22,-16 32,-12 Q 26,-4 22,0 L 22,24 Z"
                    fill="#3B7A57" stroke="#161614" stroke-width="2" stroke-linejoin="round"/>
              <circle cx="24" cy="-10" r="1.6" fill="#FFCA3A"/>
            </g>
          </g>
          <!-- Jumping Dolphin -->
          <g class="sea-creature" data-name="Jumping Dolphin" data-note="Helpful splash, zero hyperlinks.">
            <g transform="scale(1.45)">
              <path d="M -18,16 Q 0,-14 24,6 Q 8,4 -4,16 Z" fill="#2A6F97" stroke="#161614" stroke-width="2"/>
              <path d="M -2,2 L 4,-10 L 8,2 Z" fill="#2A6F97" stroke="#161614" stroke-width="1.8"/>
              <circle cx="15" cy="4" r="1.5" fill="#FFFFFF"/>
            </g>
          </g>
          <!-- Vintage Submarine Periscope -->
          <g class="sea-creature" data-name="Submarine Periscope" data-note="Checking the coast. Nothing here either.">
            <g transform="scale(1.35)">
              <rect x="-4" y="-8" width="8" height="36" fill="#6C757D" stroke="#161614" stroke-width="2"/>
              <rect x="-4" y="-12" width="18" height="9" rx="2" fill="#495057" stroke="#161614" stroke-width="2"/>
              <circle cx="13" cy="-7.5" r="3" fill="#4CC9F0" stroke="#161614" stroke-width="1.5"/>
            </g>
          </g>
        </g>

        <!-- Slot B (Right-Center Sea & Sky) -->
        <g id="slot-b" transform="translate(1040, 322)">
          <!-- Far-Away Godzilla -->
          <g class="sea-creature" data-name="Far-Away Godzilla" data-note="Roaring politely at a broken link.">
            <g transform="scale(1.5)">
              <path d="M -14,34 L -12,12 L -18,6 L -10,4 L -15,-3 L -6,-2 L -10,-10 L 0,-6 L 10,-14 L 18,-10 L 14,-2 L 22,4 L 12,10 L 16,34 Z"
                    fill="#2D5A3D" stroke="#161614" stroke-width="2" stroke-linejoin="round"/>
              <circle cx="12" cy="-9" r="1.7" fill="#FFCA3A"/>
            </g>
          </g>
          <!-- UFO Flying Saucer -->
          <g class="sea-creature" data-name="UFO Flying Saucer" data-note="Abducted the page? Unconfirmed.">
            <g transform="translate(0, -120) scale(1.4)">
              <polygon points="-10,6 10,6 24,48 -24,48" fill="#FFCA3A" opacity="0.34"/>
              <ellipse cx="0" cy="-2" rx="12" ry="8" fill="#4CC9F0" stroke="#161614" stroke-width="2"/>
              <ellipse cx="0" cy="4" rx="24" ry="7" fill="#ADB5BD" stroke="#161614" stroke-width="2"/>
              <circle cx="-12" cy="4" r="2" fill="#FF595E"/><circle cx="0" cy="5" r="2" fill="#FFCA3A"/><circle cx="12" cy="4" r="2" fill="#80ED99"/>
            </g>
          </g>
          <!-- Drifting Hot-Air Balloon -->
          <g class="sea-creature" data-name="Hot-Air Balloon" data-note="Even from up here, no cacti on this shore.">
            <g transform="translate(0, -110) scale(1.4)">
              <ellipse cx="0" cy="-12" rx="14" ry="16" fill="#FF595E" stroke="#161614" stroke-width="2"/>
              <path d="M -6,-27 Q 0,-12 -4,3 M 6,-27 Q 0,-12 4,3" fill="none" stroke="#FFCA3A" stroke-width="2.5"/>
              <rect x="-4" y="6" width="8" height="6" fill="#B07D56" stroke="#161614" stroke-width="1.6"/>
            </g>
          </g>
          <!-- Gliding Seagull -->
          <g class="sea-creature" data-name="Gliding Seagull" data-note="Squawked 404 and kept flying.">
            <g transform="translate(0, -115) scale(1.45)">
              <path d="M -22,6 Q -10,-8 0,2 Q 10,-8 22,6 Q 10,-1 0,6 Q -10,-1 -22,6 Z" fill="#FFFFFF" stroke="#161614" stroke-width="2"/>
            </g>
          </g>
          <!-- Tiny Sailboat -->
          <g class="sea-creature" data-name="Wandering Sailboat" data-note="Sailing back toward Cactus Press.">
            <g transform="translate(-18, -12) scale(1.15)">
              <polygon points="18,0 18,36 46,36" fill="#FFFFFF" stroke="#161614" stroke-width="2.4"/>
              <polygon points="14,8 14,36 -6,36" fill="#FFCA3A" stroke="#161614" stroke-width="2.4"/>
              <path d="M -10,38 L 52,38 L 42,48 L 0,48 Z" fill="#C81D25" stroke="#161614" stroke-width="2.4"/>
            </g>
          </g>
        </g>
      </g>

      <!-- Warm Sandy Beach Foreground -->
      <path d="M 0,538 Q 290,486 640,536 T 1440,516 L 1440,820 L 0,820 Z" fill="#FDE4A6" stroke="#161614" stroke-width="3"/>
      <path d="M 0,628 Q 410,578 820,636 T 1440,612 L 1440,820 L 0,820 Z" fill="#F6D08A" stroke="#161614" stroke-width="2.5"/>

      <!-- Leaning Coastal Palm (Left Edge) -->
      <g transform="translate(76, 368)">
        <path d="M 24,250 Q 6,130 34,26" fill="none" stroke="#8C583A" stroke-width="18" stroke-linecap="round"/>
        <path d="M 34,26 Q -28,6 -66,46 Q -16,30 34,26 Z" fill="#40916C" stroke="#161614" stroke-width="3"/>
        <path d="M 34,26 Q 4,-34 -38,-10 Q 4,4 34,26 Z" fill="#52B788" stroke="#161614" stroke-width="3"/>
        <path d="M 34,26 Q 82,-22 118,16 Q 72,16 34,26 Z" fill="#40916C" stroke="#161614" stroke-width="3"/>
        <path d="M 34,26 Q 92,34 114,80 Q 74,48 34,26 Z" fill="#2D6A4F" stroke="#161614" stroke-width="3"/>
      </g>

      <!-- Tiny Lone Beach Cactus (Right Edge) -->
      <g transform="translate(1248, 558)">
        <rect x="-14" y="18" width="28" height="62" rx="14" fill="#40916C" stroke="#161614" stroke-width="3"/>
        <path d="M -14,52 L -32,52 Q -38,52 -38,40 L -38,24 Q -38,16 -30,16 Q -22,16 -22,24 L -22,38 L -14,38 Z" fill="#52B788" stroke="#161614" stroke-width="3"/>
        <path d="M 14,44 L 30,44 Q 36,44 36,34 L 36,22 Q 36,14 28,14 Q 20,14 20,22 L 20,32 L 14,32 Z" fill="#52B788" stroke="#161614" stroke-width="3"/>
        <circle cx="0" cy="14" r="6" fill="#FF595E" stroke="#161614" stroke-width="2.4"/>
      </g>
    </svg>

    <!-- Wooden 404 Beach Signpost + Arrow Sign Back to Marketplace -->
    <nav class="beach-signpost" aria-label="404 Signpost">
      <div class="signpost-pole-top" aria-hidden="true"></div>
      <div class="board-404">
        <span class="board-404-num">404</span>
        <span class="board-404-sub">LOST AT SEA · NOTHING GROWS HERE</span>
      </div>
      <div class="signpost-pole-mid" aria-hidden="true"></div>
      <a id="back-market-link" class="arrow-sign-link" href="/index.html">
        &larr; GO BACK TO THE MARKETPLACE
      </a>
      <div class="signpost-pole-base" aria-hidden="true"></div>
      <div class="sand-mound" aria-hidden="true"></div>
    </nav>
  </main>

  <script>
    document.addEventListener('DOMContentLoaded', () => {
      const backLink = document.getElementById('back-market-link');
      if (backLink && window.location.protocol === 'file:') {
        backLink.setAttribute('href', 'index.html');
      }

      const slotA = document.getElementById('slot-a');
      const slotB = document.getElementById('slot-b');
      const logEl = document.getElementById('sighting-log');
      const seaSvg = document.getElementById('sea-404-svg');
      const creaturesA = Array.from(slotA.querySelectorAll('.sea-creature'));
      const creaturesB = Array.from(slotB.querySelectorAll('.sea-creature'));
      let sightings = 0;
      let toggleSlot = 0;

      function spawnCreature(preferredSlot = null, customX = null) {
        const useA = preferredSlot !== null ? preferredSlot === 0 : (toggleSlot++ % 2 === 0);
        const slot = useA ? slotA : slotB;
        const pool = useA ? creaturesA : creaturesB;
        pool.forEach(c => c.classList.remove('visible'));
        const pick = pool[Math.floor(Math.random() * pool.length)];
        const minX = useA ? 180 : 760;
        const maxX = useA ? 640 : 1260;
        const x = customX !== null
          ? Math.max(140, Math.min(1300, Math.round(customX)))
          : Math.round(minX + Math.random() * (maxX - minX));
        const y = 316 + Math.round(Math.random() * 24);
        slot.setAttribute('transform', `translate(${x}, ${y})`);
        void pick.offsetWidth;
        pick.classList.add('visible');

        sightings += 1;
        const name = pick.dataset.name || 'Sea Mystery';
        const note = pick.dataset.note || 'Still no sign of that page.';
        logEl.innerHTML =
          `<strong>Sighting #${sightings}: ${name}</strong> — ${note}` +
          `<span class="sighting-hint">Click the sea to summon another sighting.</span>`;
      }

      // First sighting right away, then a lively sea watch
      setTimeout(() => spawnCreature(0), 500);
      setTimeout(() => spawnCreature(1), 2200);
      setInterval(() => spawnCreature(), 3400);

      seaSvg.addEventListener('click', (e) => {
        const pt = seaSvg.createSVGPoint();
        pt.x = e.clientX;
        pt.y = e.clientY;
        const svgP = pt.matrixTransform(seaSvg.getScreenCTM().inverse());
        spawnCreature(svgP.x < 720 ? 0 : 1, svgP.x);
      });
    });
  </script>
</body>
</html>
"""
    (SITE_DIR / "404.html").write_text(not_found_html, encoding="utf-8")

    # Apache .htaccess for Aruba Linux shared hosting (custom 404, MIME types, CORS for AI/SVG)
    htaccess_src = ROOT / "deploy" / "htaccess.aruba.example"
    if htaccess_src.exists():
        shutil.copy2(htaccess_src, SITE_DIR / ".htaccess")

    # Standalone Gift Box Unboxing View (gift/index.html?cacti=slug1,slug2&from=Name)
    gift_catalog = {}
    for slug, w in works.items():
        grp, _ = get_species(w).render_specimen_svg(
            w,
            cx=250.0,
            cy=225.0,
            scale=0.82,
            pot_shape="tapered",
            base="pot",
            colors=tokens["colors"],
        )
        gift_catalog[slug] = {
            "slug": slug,
            "oai": w["@id"],
            "title": w["name"],
            "description": w.get("description", ""),
            "url": f"../oai/work/{slug}/index.html",
            "epub": f"../oai/work/{slug}/{slug}.epub",
            "svg": f'<svg viewBox="0 0 500 470" width="146" height="140" aria-hidden="true">{grp}</svg>',
        }
    gift_catalog_json = json.dumps(gift_catalog)
    gift_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>A Prickly Gift Box — Cactus Press</title>
  <style>
    :root {{
      --ink: #161614;
      --cream: #FFFDF7;
      --sage: #2D5A3D;
      --crimson: #C81D25;
      --font-display: Georgia, "Times New Roman", serif;
      --font-mono: ui-monospace, "SFMono-Regular", Menlo, Consolas, monospace;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0;
      padding: 0;
      min-height: 100dvh;
      background: linear-gradient(180deg, #74C2E1 0%, #B3E2F4 52%, #FDE4A6 68%, #F6D08A 100%);
      font-family: var(--font-display);
      color: var(--ink);
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 1.5rem 1rem 2rem;
    }}
    .gift-stage {{
      width: min(820px, 95vw);
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
    }}
    .gift-header {{
      background: #FFFFFF;
      border: 3px solid var(--ink);
      box-shadow: 5px 5px 0 var(--ink);
      padding: 0.65rem 1.4rem;
      margin-bottom: 2.2rem;
      position: relative;
      z-index: 8;
    }}
    .gift-header h1 {{
      margin: 0;
      font-size: clamp(1.35rem, 3.2vw, 1.85rem);
      letter-spacing: 0.04em;
    }}
    .gift-from-tag {{
      display: inline-block;
      margin-top: 0.3rem;
      font-family: var(--font-mono);
      font-size: 0.76rem;
      font-weight: 700;
      color: var(--crimson);
    }}
    /* Reused Corrugated Cardboard Box */
    .gift-box-wrap {{
      position: relative;
      width: 100%;
      max-width: 740px;
      margin-top: 0.4rem;
    }}
    .cardboard-flaps {{
      position: relative;
      z-index: 5;
      display: grid;
      grid-template-columns: 1fr 1fr;
      height: 54px;
      margin: 0 -6px;
      transition: transform 0.45s ease;
    }}
    .cardboard-flap {{
      background: repeating-linear-gradient(90deg, #C89B6E 0 18px, #BE8F61 18px 36px);
      border: 3.5px solid var(--ink);
      transition: transform 0.45s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .cardboard-flap.left {{
      border-right-width: 2px;
      transform-origin: left bottom;
    }}
    .cardboard-flap.right {{
      border-left-width: 2px;
      transform-origin: right bottom;
    }}
    .packing-tape {{
      position: absolute;
      left: 50%;
      top: 50%;
      transform: translate(-50%, -50%) rotate(-1.5deg);
      width: 150px;
      height: 22px;
      background: rgba(236, 215, 168, 0.88);
      border: 2px solid var(--ink);
      z-index: 6;
      transition: opacity 0.25s ease, transform 0.3s ease;
    }}
    .gift-box-wrap.unwrapped .packing-tape {{
      opacity: 0;
      transform: translate(-50%, -140%) rotate(8deg);
      pointer-events: none;
    }}
    .gift-box-wrap.unwrapped .cardboard-flap.left {{
      transform: rotate(-14deg) translate(-10px, 6px);
    }}
    .gift-box-wrap.unwrapped .cardboard-flap.right {{
      transform: rotate(14deg) translate(10px, 6px);
    }}
    .gift-tray {{
      position: relative;
      z-index: 3;
      background: repeating-linear-gradient(90deg, #D4A77A 0 24px, #CA9D70 24px 48px);
      border: 3.5px solid var(--ink);
      border-top: none;
      box-shadow: 8px 8px 0 var(--ink);
      padding: 1.25rem 1rem 1.4rem;
      min-height: 235px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
    }}
    .gift-box-wrap.unwrapped .gift-tray {{
      border-top: 3.5px solid var(--ink);
      background: #9E734B;
      box-shadow: inset 0 12px 0 rgba(22, 22, 20, 0.16), 8px 8px 0 var(--ink);
    }}
    .cardboard-stencil {{
      font-family: var(--font-mono);
      font-size: 0.68rem;
      font-weight: 700;
      letter-spacing: 0.1em;
      color: #4A321E;
      border: 2px solid #4A321E;
      padding: 0.18rem 0.55rem;
      text-transform: uppercase;
    }}
    .shipping-label {{
      background: #FFFDF7;
      border: 2.5px solid var(--ink);
      box-shadow: 3px 3px 0 var(--ink);
      padding: 0.7rem 1.1rem;
      transform: rotate(-1.2deg);
      max-width: 420px;
    }}
    .gift-sealed-cover {{
      padding: 0.8rem 0.5rem;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 0.8rem;
    }}
    .gift-box-wrap.unwrapped .gift-sealed-cover {{ display: none; }}
    .gift-cacti-grid {{
      display: none;
      flex-wrap: wrap;
      justify-content: center;
      gap: 1.1rem;
      width: 100%;
    }}
    .gift-box-wrap.unwrapped .gift-cacti-grid {{
      display: flex;
      animation: popIn 0.4s ease both;
    }}
    @keyframes popIn {{
      from {{ opacity: 0; transform: translateY(14px) scale(0.96); }}
      to {{ opacity: 1; transform: translateY(0) scale(1); }}
    }}
    .gift-cactus-card {{
      width: 196px;
      background: #FFFDF7;
      border: 2.5px solid var(--ink);
      box-shadow: 4px 4px 0 var(--ink);
      padding: 0.55rem 0.6rem 0.7rem;
      display: flex;
      flex-direction: column;
      align-items: center;
    }}
    .gift-cactus-title {{
      font-family: var(--font-mono);
      font-size: 0.74rem;
      font-weight: 700;
      line-height: 1.25;
      margin: 0.25rem 0 0.45rem;
    }}
    .gift-cactus-links {{
      display: flex;
      gap: 0.35rem;
      margin-top: auto;
    }}
    .gift-btn {{
      font-family: var(--font-mono);
      font-size: 0.8rem;
      font-weight: 700;
      padding: 0.55rem 1.05rem;
      border: 2.5px solid var(--ink);
      box-shadow: 4px 4px 0 var(--ink);
      background: #FFFFFF;
      color: var(--ink);
      cursor: pointer;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 0.35rem;
    }}
    .gift-btn:hover {{ background: #FFF3B0; }}
    .gift-btn.primary {{ background: #2D6A4F; color: #FFFFFF; }}
    .gift-btn.primary:hover {{ background: #1F4E3B; color: #FFFFFF; }}
    .gift-btn.crimson {{ background: var(--crimson); color: #FFFFFF; }}
    .gift-btn.crimson:hover {{ background: #A0151C; color: #FFFFFF; }}
    .gift-mini-btn {{
      font-family: var(--font-mono);
      font-size: 0.66rem;
      font-weight: 700;
      padding: 0.22rem 0.5rem;
      border: 2px solid var(--ink);
      background: #FFF7D6;
      color: var(--ink);
      text-decoration: none;
    }}
    .gift-mini-btn:hover {{ background: #FFFFFF; }}
    .gift-actions-bar {{
      display: none;
      flex-wrap: wrap;
      justify-content: center;
      gap: 0.7rem;
      margin-top: 1.25rem;
    }}
    .gift-actions-bar.show {{ display: flex; }}
  </style>
</head>
<body>
  <main class="gift-stage">
    <div class="gift-header">
      <h1>CACTUS PRESS · PARCEL</h1>
      <span id="gift-from-tag" class="gift-from-tag">REUSED CARDBOARD · HANDLE WITH GLOVES</span>
    </div>

    <section id="gift-box-wrap" class="gift-box-wrap">
      <div class="cardboard-flaps" aria-hidden="true">
        <div class="cardboard-flap left"></div>
        <div class="cardboard-flap right"></div>
        <div class="packing-tape"></div>
      </div>
      <div class="gift-tray">
        <div class="gift-sealed-cover">
          <span class="cardboard-stencil">REUSED CARDBOARD · THIS SIDE UP ↑</span>
          <div class="shipping-label">
            <p id="gift-sealed-msg" style="margin:0;font-size:0.9rem;">
              Someone packed a box of wild, non-disciplinary cacti for you.
            </p>
          </div>
          <button type="button" id="unwrap-btn" class="gift-btn crimson">Open Box</button>
        </div>
        <div id="gift-cacti-grid" class="gift-cacti-grid" aria-live="polite"></div>
      </div>
    </section>

    <div id="gift-actions-bar" class="gift-actions-bar">
      <button type="button" id="gift-dl-all" class="gift-btn primary">Download All EPUBs</button>
      <a id="gift-rebuild-link" class="gift-btn" href="../index.html">Load into My Basket &rarr;</a>
    </div>
    <p style="margin-top:1.1rem;font-family:var(--font-mono);font-size:0.74rem;">
      <a href="../index.html" style="color:var(--ink);font-weight:700;">&larr; Visit Cactus Press Marketplace</a>
    </p>
  </main>

  <script>
    const GIFT_CATALOG = {gift_catalog_json};
    document.addEventListener('DOMContentLoaded', () => {{
      const params = new URLSearchParams(window.location.search);
      const rawSlugs = (params.get('cacti') || '').split(',').map(s => s.trim()).filter(Boolean);
      const sender = (params.get('from') || '').trim();
      const gifted = rawSlugs.map(sl => GIFT_CATALOG[sl]).filter(Boolean);

      const fromTag = document.getElementById('gift-from-tag');
      const sealedMsg = document.getElementById('gift-sealed-msg');
      const boxWrap = document.getElementById('gift-box-wrap');
      const unwrapBtn = document.getElementById('unwrap-btn');
      const grid = document.getElementById('gift-cacti-grid');
      const actionsBar = document.getElementById('gift-actions-bar');
      const dlAllBtn = document.getElementById('gift-dl-all');
      const rebuildLink = document.getElementById('gift-rebuild-link');

      if (sender) {{
        fromTag.textContent = `FROM ${{sender.toUpperCase()}} · REUSED CARDBOARD`;
      }}

      if (!gifted.length) {{
        sealedMsg.textContent = 'This cardboard box is empty! Visit the Cactus Press market to pick some wild specimens.';
        unwrapBtn.style.display = 'none';
        return;
      }}

      sealedMsg.textContent = sender
        ? `${{sender}} packed ${{gifted.length}} wild cactus ${{gifted.length === 1 ? 'edition' : 'editions'}} in a reused box for you. Wear gloves.`
        : `Someone packed ${{gifted.length}} wild cactus ${{gifted.length === 1 ? 'edition' : 'editions'}} in a reused box for you. Wear gloves.`;

      grid.innerHTML = gifted.map(item => (
        `<article class="gift-cactus-card">` +
        item.svg +
        `<div class="gift-cactus-title">${{item.title}}</div>` +
        `<div class="gift-cactus-links">` +
        `<a class="gift-mini-btn" href="${{item.epub}}" download>EPUB</a>` +
        `<a class="gift-mini-btn" href="${{item.url}}">Read &rarr;</a>` +
        `</div></article>`
      )).join('');

      dlAllBtn.textContent = `Download All EPUBs (${{gifted.length}})`;
      const slugList = gifted.map(i => i.slug).join(',');
      rebuildLink.href = `../index.html?basket=${{encodeURIComponent(slugList)}}`;

      unwrapBtn.addEventListener('click', () => {{
        boxWrap.classList.add('unwrapped');
        actionsBar.classList.add('show');
      }});

      dlAllBtn.addEventListener('click', () => {{
        gifted.forEach((item, idx) => {{
          setTimeout(() => {{
            const a = document.createElement('a');
            a.href = item.epub;
            a.download = item.epub.split('/').pop();
            document.body.appendChild(a);
            a.click();
            a.remove();
          }}, idx * 250);
        }});
      }});
    }});
  </script>
</body>
</html>
"""
    gift_dir = SITE_DIR / "gift"
    gift_dir.mkdir(parents=True, exist_ok=True)
    (gift_dir / "index.html").write_text(gift_html, encoding="utf-8")

