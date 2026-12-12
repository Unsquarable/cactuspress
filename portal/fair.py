"""Exhibition Fair landing page (index.html), modals, Cultivars album & search-index.json."""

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
from generators.weeds import render_weed_cultivar_svg, render_weed_mechanism_svg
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


def build_fair_landing(ctx: PortalContext) -> None:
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
    repo_url = ctx.repo_url
    works = ctx.works
    work_slug_by_oai = ctx.work_slug_by_oai
    collections = ctx.collections
    work_to_collections = ctx.work_to_collections
    collection_to_works = ctx.collection_to_works
    hort_members = ctx.hort_members
    cactopedia_extravaganza_visuals = ctx.cactopedia_extravaganza_visuals
    cactopedia_html = ctx.cactopedia_html
    catalog_graph = ctx.catalog_graph

    # Landing Page (index.html) — Per-Stall Pot Styles + Edginess-Driven Horizon Bestiary
    def stall_edginess_tier(work_list: list[dict]) -> int:
        if not work_list:
            return 1
        avg = sum(float(w.get("cactus:edginess", {}).get("score", 2.0)) for w in work_list) / len(work_list)
        if avg < 1.8:
            return 1
        if avg < 2.5:
            return 2
        if avg < 3.2:
            return 3
        return 4

    def render_specimen_pot(slug: str, w: dict, curatorial_desc: str = "", pot_shape: str | None = None, stall_id: str = "") -> str:
        t_level = thorn_level_from_work(w)
        blurb = curatorial_desc or w.get("description", "")
        title = w["name"]
        sp = get_species(w)
        if len(title) <= 22:
            tag_size = "0.8rem"
        elif len(title) <= 34:
            tag_size = "0.73rem"
        elif len(title) <= 46:
            tag_size = "0.66rem"
        else:
            tag_size = "0.6rem"
        grp, _ = sp.render_specimen_svg(
            w,
            cx=250.0,
            cy=225.0,
            scale=0.82,
            pot_shape=pot_shape,
            base="pot",
            colors=tokens["colors"],
        )
        stall_qs = f"?stall={stall_id}" if stall_id else ""
        work_href = f"oai/work/{slug}/index.html{stall_qs}"
        dom = w.get("cactus:domesticated")
        dom_cls = " domesticated" if dom else ""
        draggable_attr = "false" if dom else "true"
        dom_attrs = (
            f' data-domesticated="true" data-acquirer="{html.escape(dom["acquirer"])}" '
            f'data-ending="{html.escape(dom["badEnding"])}" data-new-url="{html.escape(dom["newUrl"])}"'
            if dom
            else ""
        )
        if dom:
            clip_id = f"pol-clip-{slug}"
            tilt = -3.2 if (hash(slug) % 2 == 0) else 2.8
            year_txt = f" · {dom['year']}" if dom.get("year") else ""
            cap_txt = f"DOMESTICATED{year_txt}"
            # Render the cactus or vine as a nostalgic Polaroid snapshot sitting in a little wooden stand
            polaroid_svg = (
                f'<svg class="cactus-hit" viewBox="0 0 240 264" role="button" tabindex="0" '
                f'aria-label="Inspect Polaroid of domesticated work {html.escape(title)}">'
                f'<defs><clipPath id="{clip_id}"><rect x="30" y="24" width="180" height="162" rx="2"/></clipPath></defs>'
                # Little wooden photo stand block resting flush on the table
                f'<rect x="64" y="236" width="112" height="22" rx="4" fill="#B07D56" stroke="#161614" stroke-width="3.5"/>'
                f'<line x1="74" y1="242" x2="166" y2="242" stroke="#161614" stroke-width="2.5"/>'
                # Tilted Polaroid frame
                f'<g transform="rotate({tilt} 120 132)">'
                # Hard offset shadow
                f'<rect x="24" y="16" width="200" height="228" rx="3" fill="#161614" opacity="0.22"/>'
                # White Polaroid card
                f'<rect x="18" y="10" width="204" height="230" rx="3" fill="#FAF9F5" stroke="#161614" stroke-width="3.5"/>'
                # Vintage photo backdrop inside window
                f'<rect x="30" y="24" width="180" height="162" fill="#E3E6DE" stroke="#161614" stroke-width="2.5"/>'
                # Clipped desaturated memory inside the Polaroid photo
                f'<g clip-path="url(#{clip_id})">'
                f'<rect x="30" y="136" width="180" height="50" fill="#D5CCB8"/>'
                f'<g transform="translate(120, 108) scale(0.42) translate(-250, -235)" opacity="0.78">{grp}</g>'
                # Warm vintage photo wash
                f'<rect x="30" y="24" width="180" height="162" fill="#C9B896" opacity="0.22"/>'
                f'</g>'
                # Diagonal red SOLD OUT rubber stamp inside photo corner
                f'<g transform="translate(122, 62) rotate(-13)">'
                f'<rect x="-56" y="-14" width="112" height="26" rx="2" fill="#FAF9F5" fill-opacity="0.88" stroke="#C81D25" stroke-width="2.6" stroke-dasharray="5 2"/>'
                f'<text x="0" y="4" text-anchor="middle" font-family="monospace" font-size="13" font-weight="700" letter-spacing="1.5" fill="#C81D25">SOLD OUT</text>'
                f'</g>'
                # Handwritten-style caption on thick Polaroid bottom margin
                f'<text x="120" y="216" text-anchor="middle" font-family="monospace" font-size="11.5" font-weight="700" letter-spacing="0.8" fill="#4A4E69">{html.escape(cap_txt)}</text>'
                # Little masking tape strip on top edge
                f'<rect x="92" y="2" width="56" height="15" rx="1" transform="rotate(-2 120 10)" fill="#F4D35E" fill-opacity="0.88" stroke="#161614" stroke-width="2"/>'
                f'</g>'
                f'</svg>'
            )
            media_html = polaroid_svg
        else:
            media_html = (
                f'<svg class="cactus-hit" viewBox="0 0 500 470" role="button" tabindex="0" '
                f'aria-label="Touch or drag {html.escape(title)}">{grp}</svg>'
            )
        return (
            f'<div class="shop-specimen{dom_cls}" draggable="{draggable_attr}" data-species="{html.escape(sp.key)}" '
            f'data-slug="{slug}" data-oai="{html.escape(w["@id"])}" '
            f'data-title="{html.escape(title)}" data-desc="{html.escape(blurb)}" '
            f'data-thorns="{t_level}" data-url="{work_href}" data-epub="oai/work/{slug}/{slug}.epub"{dom_attrs}>'
            f'{media_html}'
            f'<a class="plant-label" href="{work_href}" title="Open Botanical Field Guide for {html.escape(title)}" style="--tag-size:{tag_size};">'
            f'<span class="label-title">{html.escape(title)}</span>'
            f'</a></div>'
        )

    wild_works = [(s, w) for s, w in works.items() if not w.get("cactus:domesticated")]
    dom_works = [(s, w) for s, w in works.items() if w.get("cactus:domesticated")]
    dom_count = len(dom_works)
    dom_is_empty = dom_count == 0
    popping_polaroids_svg = (
        """
        <!-- Small Polaroid corners & crimson bookmark peeking out of the Cultivars Memorial Book -->
        <g transform="translate(152, 22) rotate(14)">
          <rect x="0" y="0" width="48" height="58" rx="2" fill="#FAF9F5" stroke="#161614" stroke-width="2.8"/>
          <rect x="6" y="6" width="36" height="34" fill="#D8DDD2" stroke="#161614" stroke-width="2"/>
          <rect x="18" y="16" width="12" height="22" rx="6" fill="#7D9B84" stroke="#161614" stroke-width="1.8"/>
        </g>
        <g transform="translate(52, 16) rotate(-11)">
          <rect x="0" y="0" width="52" height="62" rx="2" fill="#FAF9F5" stroke="#161614" stroke-width="2.8"/>
          <rect x="6" y="6" width="40" height="38" fill="#E3DFD3" stroke="#161614" stroke-width="2"/>
          <circle cx="26" cy="24" r="10" fill="#8A7E96" stroke="#161614" stroke-width="1.8"/>
        </g>
        <!-- Crimson memorial bookmark ribbon -->
        <polygon points="154,196 170,196 170,236 162,226 154,236" fill="#C81D25" stroke="#161614" stroke-width="2.6"/>
        """
        if not dom_is_empty
        else ""
    )
    compact_memorial_book_svg = f"""<svg viewBox="0 0 240 256" width="102" height="108" aria-hidden="true">
      <!-- Wooden tabletop book easel stand -->
      <path d="M 42,232 L 198,232 L 188,248 L 52,248 Z" fill="#B07D56" stroke="#161614" stroke-width="4" stroke-linejoin="round"/>
      <rect x="92" y="218" width="56" height="14" rx="2" fill="#9C6B46" stroke="#161614" stroke-width="3.5"/>
      {popping_polaroids_svg}
      <!-- Hardcover Book Pages Edge -->
      <rect x="52" y="42" width="148" height="182" rx="5" fill="#F4F1E8" stroke="#161614" stroke-width="4"/>
      <!-- Book Spine & Linen Cover -->
      <rect x="42" y="48" width="152" height="182" rx="5" fill="#3D3A4B" stroke="#161614" stroke-width="4"/>
      <rect x="42" y="48" width="18" height="182" rx="3" fill="#2C2A35" stroke="#161614" stroke-width="4"/>
      <!-- Tiny Ghost Cactus Silhouette Emblem -->
      <g transform="translate(126, 86)" opacity="0.92">
        <rect x="-7" y="-15" width="14" height="30" rx="7" fill="#8E8A9E" stroke="#F4D35E" stroke-width="2.2"/>
        <path d="M -7,2 L -16,2 Q -20,2 -20,-5 L -20,-11 Q -20,-15 -16,-15 Q -12,-15 -12,-11 L -12,-5 L -7,-5 Z" fill="#8E8A9E" stroke="#F4D35E" stroke-width="2.2"/>
        <path d="M 7,-2 L 16,-2 Q 20,-2 20,-8 L 20,-13 Q 20,-17 16,-17 Q 12,-17 12,-13 L 12,-8 L 7,-8 Z" fill="#8E8A9E" stroke="#F4D35E" stroke-width="2.2"/>
      </g>
      <!-- Large, Readable CULTIVARS Cover Label -->
      <rect x="64" y="118" width="124" height="44" rx="3" fill="#FAF9F5" stroke="#161614" stroke-width="3"/>
      <text x="126" y="147" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="20" font-weight="700" fill="#161614">CULTIVARS</text>
      <!-- Clean Counter Badge at the Bottom of the Book -->
      <rect x="96" y="176" width="60" height="34" rx="17" fill="#FFD23F" stroke="#161614" stroke-width="3"/>
      <text x="126" y="200" text-anchor="middle" font-family="ui-monospace, Menlo, monospace" font-size="20" font-weight="700" fill="#161614">{dom_count}</text>
    </svg>"""
    cultivars_book_html = (
        f'<button type="button" class="table-cultivars-book" '
        f'data-open-modal="memorial" '
        f'title="Open Cultivars · Memorial of Lost Species ({dom_count})" '
        f'aria-label="Open Cultivars Memorial Book-Catalogue ({dom_count} Lost Species)">'
        f'{compact_memorial_book_svg}</button>'
    )

    tip_jar_svg = """<svg viewBox="0 0 88 104" width="68" height="80" aria-hidden="true">
      <!-- Metal Lid -->
      <rect x="20" y="10" width="48" height="12" rx="4" fill="#B0B8C1" stroke="#161614" stroke-width="3.5"/>
      <line x1="28" y1="10" x2="28" y2="22" stroke="#161614" stroke-width="2"/>
      <line x1="44" y1="10" x2="44" y2="22" stroke="#161614" stroke-width="2"/>
      <line x1="60" y1="10" x2="60" y2="22" stroke="#161614" stroke-width="2"/>
      <!-- Glass Jar Body -->
      <path d="M 22,22 L 66,22 Q 76,26 76,40 L 76,86 Q 76,96 64,96 L 24,96 Q 12,96 12,86 L 12,40 Q 12,26 22,22 Z"
            fill="rgba(255, 255, 255, 0.82)" stroke="#161614" stroke-width="4"/>
      <!-- Folded Note & Coins Inside -->
      <rect x="24" y="56" width="22" height="32" rx="3" transform="rotate(-12 35 72)" fill="#76C893" stroke="#161614" stroke-width="2.5"/>
      <circle cx="52" cy="82" r="9" fill="#FFCA3A" stroke="#161614" stroke-width="2.5"/>
      <circle cx="38" cy="85" r="8" fill="#FFD23F" stroke="#161614" stroke-width="2.5"/>
      <circle cx="58" cy="70" r="8" fill="#F4A261" stroke="#161614" stroke-width="2.5"/>
      <!-- Paper Sticker Label -->
      <rect x="18" y="42" width="52" height="24" rx="3" fill="#FFF7D6" stroke="#161614" stroke-width="2.8"/>
      <text x="44" y="58" text-anchor="middle" font-family="monospace" font-size="13" font-weight="700" fill="#161614">TIPS</text>
      <!-- Glass Highlight -->
      <line x1="20" y1="34" x2="20" y2="80" stroke="#FFFFFF" stroke-width="3.5" stroke-linecap="round" opacity="0.85"/>
    </svg>"""
    tip_jar_link_html = (
        '<a class="tip-jar-link" href="contribute/index.html" data-open-modal="tips" '
        'title="Tips &amp; How to Contribute to Cactus Press" aria-label="Tips jar — How to contribute">'
        f'{tip_jar_svg}</a>'
    )

    stalls_html = []
    stall_nav_buttons = []
    first_accent = "#2D6A4F"
    first_sub_html = ""
    first_tier = 2

    for idx, (c_slug, c) in enumerate(collections.items()):
        accent = stall_color_from_title(c["name"])
        stall_pot_style = POT_SHAPES[idx % len(POT_SHAPES)]
        ordered_entries = sorted(c["itemListElement"], key=lambda x: x["position"])
        stall_works = [works[work_slug_by_oai[e["item"]["@id"]]] for e in ordered_entries]
        tier = stall_edginess_tier(stall_works)
        stall_id = f"stall-{c_slug}"
        items_html = [
            render_specimen_pot(
                work_slug_by_oai[entry["item"]["@id"]],
                works[work_slug_by_oai[entry["item"]["@id"]]],
                entry.get("description", ""),
                pot_shape=stall_pot_style,
                stall_id=stall_id,
            )
            for entry in ordered_entries
        ]
        is_first = idx == 0
        sub_label = f'<a href="oai/collection/{c_slug}/index.html">{html.escape(c["name"])}</a> · <a href="oai/collection/{c_slug}/feed.xml">Atom</a>'
        if is_first:
            first_accent = accent
            first_sub_html = sub_label
            first_tier = tier
        plot_num = f"P{idx + 1:02d}"
        tile_tpl = (
            f'<div role="button" tabindex="0" class="signpost-slat map-stall-tile {{face}}{" active" if is_first else ""}" '
            f'style="--slat-accent:{accent};" data-target="{stall_id}" data-accent="{accent}" '
            f'data-scene="{idx % 3}" data-tier="{tier}" data-pot="{stall_pot_style}" '
            f'data-title="{html.escape(c["name"])}" data-desc="{html.escape(c.get("description", ""))}" '
            f'data-curator="{html.escape(c.get("curator", "Cactus Press"))}" data-count="{len(ordered_entries)}" '
            f'data-plot="{plot_num}" data-href="oai/collection/{c_slug}/index.html" '
            f'data-feed="oai/collection/{c_slug}/feed.xml">'
            f'<span class="map-stall-roof" aria-hidden="true"></span>'
            f'<span class="map-stall-body">'
            f'<span class="map-plot-num">{plot_num}</span>'
            f'<button type="button" class="map-stall-name-link" data-visit-direct="1">{html.escape(c["name"])}</button>'
            f'<span class="map-stall-meta">{len(ordered_entries)} cacti · {html.escape(c.get("curator", "Cactus Press"))}</span>'
            f'</span></div>'
        )
        stall_nav_buttons.append(tile_tpl)
        stalls_html.append(
            f"""<section class="stall-panel{" active" if is_first else ""}" id="{stall_id}">
              <div class="stall-open-frame">
                <div class="upper-shelf-wrap">
                  <div class="table-scroll upper-scroll"></div>
                  <div class="upper-shelf-props" aria-label="Tip Jar and Cultivar Memorial Book">
                    {tip_jar_link_html}
                    {cultivars_book_html}
                  </div>
                  <div class="upper-shelf-ledge" aria-hidden="true"></div>
                  <div class="upper-shelf-riser" aria-hidden="true"></div>
                </div>
                <div class="table-browse-wrap">
                  <button type="button" class="table-arrow prev hidden" aria-label="Scroll table left">&larr; More</button>
                  <div class="table-scroll main-scroll">{''.join(items_html)}</div>
                  <button type="button" class="table-arrow next hidden" aria-label="Scroll table right">More &rarr;</button>
                </div>
                <div class="market-table-body">
                  <div class="table-surface" aria-hidden="true"></div>
                  <div class="table-apron" aria-hidden="true"></div>
                  <div class="table-legs" aria-hidden="true"></div>
                </div>
              </div>
            </section>"""
        )

    sorted_all = sorted(wild_works, key=lambda kv: kv[1].get("cactus:edginess", {}).get("score", 2.0))
    all_pot_style = POT_SHAPES[len(collections) % len(POT_SHAPES)]
    all_tier = stall_edginess_tier([w for _, w in sorted_all])
    all_pots = "".join(render_specimen_pot(s, w, pot_shape=all_pot_style, stall_id="stall-all") for s, w in sorted_all)
    all_accent = stall_color_from_title("All Cacti")
    all_scene = len(collections) % 3
    all_idx = len(collections)
    all_plot = f"P{all_idx + 1:02d}"
    all_tile_tpl = (
        f'<div role="button" tabindex="0" class="signpost-slat map-stall-tile {{face}}" '
        f'style="--slat-accent:{all_accent};" '
        f'data-target="stall-all" data-accent="{all_accent}" data-scene="{all_scene}" '
        f'data-tier="{all_tier}" data-pot="{all_pot_style}" '
        f'data-title="All Cacti" data-desc="Every wild specimen currently growing across the Cactus Press desert market." '
        f'data-curator="Full Market" data-count="{len(sorted_all)}" data-plot="{all_plot}" '
        f'data-href="feeds/cactus.opml" data-feed="feeds/all.xml">'
        f'<span class="map-stall-roof" aria-hidden="true"></span>'
        f'<span class="map-stall-body">'
        f'<span class="map-plot-num">{all_plot}</span>'
        f'<button type="button" class="map-stall-name-link" data-visit-direct="1">All Cacti</button>'
        f'<span class="map-stall-meta">{len(sorted_all)} specimens · Full Market</span>'
        f'</span></div>'
    )
    stall_nav_buttons.append(all_tile_tpl)

    open_idx = all_idx + 1
    open_plot = f"P{open_idx + 1:02d}"
    open_tile_tpl = (
        f'<div role="button" tabindex="0" class="map-stall-tile map-stall-empty {{face}}" '
        f'data-empty-plot="1" data-plot="{open_plot}" '
        f'data-title="Open Your Own Stall" '
        f'data-desc="Host a simple stall.json in a shared Drive or GitHub repo and send us the link—curate independently with zero merge conflicts." '
        f'data-mailto="{html.escape(mailto_collection(contact_email, oai_prefix))}">'
        f'<span class="map-stall-roof" aria-hidden="true"></span>'
        f'<span class="map-stall-body">'
        f'<span class="map-plot-num">{open_plot} · OPEN</span>'
        f'<span class="map-stall-name-link" style="text-decoration:none;">+ Open Your Stall</span>'
        f'<span class="map-stall-meta">Empty plot · Add your link</span>'
        f'</span></div>'
    )
    stall_nav_buttons.append(open_tile_tpl)

    # Incremental Horizontal-Lane Gravel Loop (long side of every stall faces the gravel lane; scales 1..50+ stalls)
    total_plots = len(stall_nav_buttons)
    if total_plots <= 6:
        per_lane = 6
        district_label = "VILLAGE LANE (1 LANE)"
    elif total_plots <= 16:
        per_lane = 8
        district_label = "CROSSROADS MARKET (2 LANES)"
    elif total_plots <= 32:
        per_lane = 8
        district_label = "DESERT BAZAAR (3–4 LANES)"
    else:
        per_lane = 10
        district_label = "GRAND CACTUS BAZAAR (5+ LANES)"

    lane_blocks_html = []
    for lane_idx, start in enumerate(range(0, total_plots, per_lane), start=1):
        chunk = stall_nav_buttons[start : start + per_lane]
        north_tiles = [t.replace("{face}", "face-south") for t in chunk[0::2]]
        south_tiles = [t.replace("{face}", "face-north") for t in chunk[1::2]]
        lane_blocks_html.append(
            f'<div class="map-lane-block" data-lane="{lane_idx}">'
            f'<div class="map-stall-row north-row">{"".join(north_tiles)}</div>'
            f'<div class="map-horiz-lane map-gravel-bg" aria-hidden="true">'
            f'<span class="map-road-pill">CACTUS LANE {lane_idx}</span>'
            f'<span class="map-road-pill">{district_label if lane_idx == 1 else "GRAVEL WALKWAY"}</span>'
            f'</div>'
            f'<div class="map-stall-row south-row">{"".join(south_tiles)}</div>'
            f'</div>'
        )
    market_avenues_html = "".join(lane_blocks_html)
    stalls_html.append(
        f"""<section class="stall-panel" id="stall-all">
          <div class="stall-open-frame">
            <div class="upper-shelf-wrap">
              <div class="table-scroll upper-scroll"></div>
              <div class="upper-shelf-props" aria-label="Tip Jar and Cultivar Memorial Book">
                {tip_jar_link_html}
                {cultivars_book_html}
              </div>
              <div class="upper-shelf-ledge" aria-hidden="true"></div>
              <div class="upper-shelf-riser" aria-hidden="true"></div>
            </div>
            <div class="table-browse-wrap">
              <button type="button" class="table-arrow prev hidden" aria-label="Scroll table left">&larr; More</button>
              <div class="table-scroll main-scroll">{all_pots}</div>
              <button type="button" class="table-arrow next hidden" aria-label="Scroll table right">More &rarr;</button>
            </div>
            <div class="market-table-body">
              <div class="table-surface" aria-hidden="true"></div>
              <div class="table-apron" aria-hidden="true"></div>
              <div class="table-legs" aria-hidden="true"></div>
            </div>
          </div>
        </section>"""
    )

    # Build Polaroid Memorial Album Entries for #modal-memorial (opened via left-tabletop Cultivars Book)
    memorial_album_cards = []
    for s, w in dom_works:
        dom = w["cactus:domesticated"]
        sp = get_species(w)
        grp, _ = sp.render_cultivar_svg(w, cx=250.0, cy=225.0, scale=0.84, colors=tokens["colors"])
        cultivar_stamp = sp.cultivar_stamp
        cultivar_verb = sp.cultivar_verb
        clip_id = f"mem-clip-{s}"
        year_txt = f" · {dom['year']}" if dom.get("year") else ""
        pol_svg = (
            f'<svg viewBox="0 0 220 226" width="186" height="192" aria-hidden="true">'
            f'<defs><clipPath id="{clip_id}"><rect x="20" y="16" width="180" height="154" rx="2"/></clipPath></defs>'
            f'<rect x="10" y="6" width="200" height="214" rx="3" fill="#FAF9F5" stroke="#161614" stroke-width="3"/>'
            f'<rect x="20" y="16" width="180" height="154" fill="#E3E6DE" stroke="#161614" stroke-width="2.2"/>'
            f'<g clip-path="url(#{clip_id})">'
            f'<rect x="20" y="124" width="180" height="46" fill="#D5CCB8"/>'
            f'<g transform="translate(110, 98) scale(0.4) translate(-250, -235)" opacity="0.8">{grp}</g>'
            f'<rect x="20" y="16" width="180" height="154" fill="#C9B896" opacity="0.22"/>'
            f'</g>'
            f'<g transform="translate(112, 52) rotate(-12)">'
            f'<rect x="-62" y="-13" width="124" height="24" rx="2" fill="#FAF9F5" fill-opacity="0.9" stroke="#C81D25" stroke-width="2.4" stroke-dasharray="5 2"/>'
            f'<text x="0" y="4" text-anchor="middle" font-family="monospace" font-size="10.5" font-weight="700" fill="#C81D25">{cultivar_stamp}</text>'
            f'</g>'
            f'<text x="110" y="198" text-anchor="middle" font-family="monospace" font-size="10.5" font-weight="700" fill="#4A4E69">NURSERY-GROWN{html.escape(year_txt)}</text>'
            f'<rect x="82" y="0" width="56" height="13" rx="1" transform="rotate(-2 110 6)" fill="#F4D35E" stroke="#161614" stroke-width="1.8"/>'
            f'</svg>'
        )
        memorial_album_cards.append(
            f'<article class="memorial-entry">'
            f'{pol_svg}'
            f'<h3>{html.escape(w["name"])}</h3>'
            f'<div class="memorial-meta">{cultivar_verb} {html.escape(dom["acquirer"])}{html.escape(year_txt)}</div>'
            f'<p>{html.escape(dom["badEnding"])}</p>'
            f'<div class="memorial-entry-actions">'
            f'<a class="paper-btn" href="{html.escape(dom["newUrl"])}" target="_blank" rel="noopener">Visit Nursery Edition &rarr;</a>'
            f'<a class="paper-btn" href="oai/work/{s}/index.html?stall=stall-all">Archive Guide</a>'
            f'</div></article>'
        )

    landscape_svg = """<svg class="market-landscape" viewBox="0 0 1440 420" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
      <!-- Scene 0: Palm Beach Cove -->
      <g class="landscape-scene active" data-scene="0">
        <rect x="0" y="210" width="1440" height="75" fill="#48CAE4" opacity="0.68"/>
        <line x1="0" y1="210" x2="1440" y2="210" stroke="#161614" stroke-width="2" opacity="0.35"/>
        <g stroke="#FFFFFF" stroke-width="2.5" stroke-linecap="round" opacity="0.7">
          <line x1="210" y1="232" x2="290" y2="232"/><line x1="580" y1="226" x2="670" y2="226"/>
          <line x1="940" y1="238" x2="1040" y2="238"/><line x1="1210" y1="228" x2="1280" y2="228"/>
        </g>
        <path d="M 0,275 Q 240,225 520,272 T 1060,262 T 1440,278 L 1440,420 L 0,420 Z" fill="#FDE4A6" stroke="#161614" stroke-width="2.5"/>
        <path d="M 0,322 Q 360,282 740,326 T 1440,310 L 1440,420 L 0,420 Z" fill="#F6D08A" stroke="#161614" stroke-width="2"/>
        <g transform="translate(88, 128)">
          <path d="M 24,180 Q 10,95 28,22" fill="none" stroke="#8C583A" stroke-width="14" stroke-linecap="round"/>
          <path d="M 28,22 Q -22,6 -52,38 Q -12,26 28,22 Z" fill="#40916C" stroke="#161614" stroke-width="2.5"/>
          <path d="M 28,22 Q 4,-26 -30,-8 Q 2,2 28,22 Z" fill="#52B788" stroke="#161614" stroke-width="2.5"/>
          <path d="M 28,22 Q 66,-18 96,12 Q 60,12 28,22 Z" fill="#40916C" stroke="#161614" stroke-width="2.5"/>
          <path d="M 28,22 Q 74,26 94,64 Q 60,40 28,22 Z" fill="#2D6A4F" stroke="#161614" stroke-width="2.5"/>
        </g>
        <g transform="translate(1310, 140)">
          <path d="M 20,175 Q 34,92 14,20" fill="none" stroke="#8C583A" stroke-width="14" stroke-linecap="round"/>
          <path d="M 14,20 Q -36,10 -62,44 Q -22,28 14,20 Z" fill="#2D6A4F" stroke="#161614" stroke-width="2.5"/>
          <path d="M 14,20 Q -18,-22 -48,-2 Q -12,6 14,20 Z" fill="#52B788" stroke="#161614" stroke-width="2.5"/>
          <path d="M 14,20 Q 52,-20 82,12 Q 46,12 14,20 Z" fill="#40916C" stroke="#161614" stroke-width="2.5"/>
        </g>
      </g>

      <!-- Scene 1: Twin Dunes & Sailboat Bay -->
      <g class="landscape-scene" data-scene="1">
        <rect x="0" y="198" width="1440" height="86" fill="#00B4D8" opacity="0.58"/>
        <line x1="0" y1="198" x2="1440" y2="198" stroke="#161614" stroke-width="2" opacity="0.35"/>
        <!-- Little Sailboat on the Horizon -->
        <g transform="translate(1140, 156)">
          <polygon points="18,0 18,36 46,36" fill="#FFFFFF" stroke="#161614" stroke-width="2.5"/>
          <polygon points="14,8 14,36 -6,36" fill="#FFCA3A" stroke="#161614" stroke-width="2.5"/>
          <path d="M -10,38 L 52,38 L 42,48 L 0,48 Z" fill="#C81D25" stroke="#161614" stroke-width="2.5"/>
        </g>
        <!-- Sweeping Desert Dunes -->
        <path d="M 0,250 Q 320,175 680,262 T 1440,245 L 1440,420 L 0,420 Z" fill="#F9D99A" stroke="#161614" stroke-width="2.5"/>
        <path d="M 0,312 Q 420,245 860,318 T 1440,285 L 1440,420 L 0,420 Z" fill="#F2C078" stroke="#161614" stroke-width="2"/>
        <!-- Pair of Leaning Palms on Left Dune -->
        <g transform="translate(170, 118)">
          <path d="M 20,165 Q 40,85 16,18" fill="none" stroke="#8C583A" stroke-width="13" stroke-linecap="round"/>
          <path d="M 16,18 Q -30,4 -56,36 Q -18,22 16,18 Z" fill="#52B788" stroke="#161614" stroke-width="2.5"/>
          <path d="M 16,18 Q 10,-26 -24,-8 Q 2,4 16,18 Z" fill="#40916C" stroke="#161614" stroke-width="2.5"/>
          <path d="M 16,18 Q 58,-14 84,18 Q 48,14 16,18 Z" fill="#2D6A4F" stroke="#161614" stroke-width="2.5"/>
        </g>
      </g>

      <!-- Scene 2: Desert Mesas, Oasis & Palms -->
      <g class="landscape-scene" data-scene="2">
        <!-- Distant Terracotta Mesas -->
        <path d="M 40,255 L 120,175 L 285,175 L 365,255 Z" fill="#E09F7D" stroke="#161614" stroke-width="2.5"/>
        <path d="M 1030,255 L 1110,162 L 1290,162 L 1385,255 Z" fill="#D98B6C" stroke="#161614" stroke-width="2.5"/>
        <rect x="0" y="232" width="1440" height="55" fill="#48CAE4" opacity="0.5"/>
        <path d="M 0,276 Q 380,238 720,278 T 1440,264 L 1440,420 L 0,420 Z" fill="#FDE4A6" stroke="#161614" stroke-width="2.5"/>
        <g transform="translate(1240, 132)">
          <path d="M 18,170 Q 4,90 26,18" fill="none" stroke="#8C583A" stroke-width="14" stroke-linecap="round"/>
          <path d="M 26,18 Q -24,6 -52,38 Q -12,24 26,18 Z" fill="#40916C" stroke="#161614" stroke-width="2.5"/>
          <path d="M 26,18 Q 6,-24 -26,-6 Q 4,4 26,18 Z" fill="#52B788" stroke="#161614" stroke-width="2.5"/>
          <path d="M 26,18 Q 66,-16 94,16 Q 58,14 26,18 Z" fill="#2D6A4F" stroke="#161614" stroke-width="2.5"/>
        </g>
      </g>
      <!-- Distant Horizon Bestiary Layer (Scaled by Active Stall Edginess Tier 1..4) -->
      <g id="cameo-slot" transform="translate(720, 178)">
        <!-- Tier 1: Jumping Dolphin -->
        <g id="cameo-dolphin" class="horizon-cameo">
          <path d="M -18,14 Q 0,-12 22,6 Q 8,4 -4,14 Z" fill="#2A6F97" stroke="#161614" stroke-width="2"/>
          <path d="M -2,2 L 4,-9 L 8,2 Z" fill="#2A6F97" stroke="#161614" stroke-width="1.8"/>
          <circle cx="14" cy="4" r="1.4" fill="#FFFFFF"/>
        </g>
        <!-- Tier 1: Gliding Seagull -->
        <g id="cameo-seagull" class="horizon-cameo" transform="translate(0, -82)">
          <path d="M -22,6 Q -10,-8 0,2 Q 10,-8 22,6 Q 10,-1 0,6 Q -10,-1 -22,6 Z" fill="#FFFFFF" stroke="#161614" stroke-width="2"/>
        </g>
        <!-- Tier 1: Drifting Hot-Air Balloon -->
        <g id="cameo-balloon" class="horizon-cameo" transform="translate(0, -76)">
          <ellipse cx="0" cy="-12" rx="13" ry="15" fill="#FF595E" stroke="#161614" stroke-width="2"/>
          <path d="M -6,-26 Q 0,-12 -4,2 M 6,-26 Q 0,-12 4,2" fill="none" stroke="#FFCA3A" stroke-width="2.5"/>
          <rect x="-4" y="6" width="8" height="6" fill="#B07D56" stroke="#161614" stroke-width="1.6"/>
        </g>
        <!-- Tier 2: Loch Ness Monster -->
        <g id="cameo-ness" class="horizon-cameo" transform="translate(0, -6)">
          <path d="M -34,24 Q -24,6 -14,24 Q -4,8 6,24 L 14,24 L 18,-6 Q 22,-16 32,-12 Q 26,-4 22,0 L 22,24 Z"
                fill="#3B7A57" stroke="#161614" stroke-width="2" stroke-linejoin="round"/>
          <circle cx="24" cy="-10" r="1.4" fill="#FFCA3A"/>
        </g>
        <!-- Tier 2: Vintage Submarine Periscope (Device) -->
        <g id="cameo-periscope" class="horizon-cameo" transform="translate(0, -4)">
          <rect x="-4" y="-8" width="8" height="36" fill="#6C757D" stroke="#161614" stroke-width="2"/>
          <rect x="-4" y="-12" width="18" height="9" rx="2" fill="#495057" stroke="#161614" stroke-width="2"/>
          <circle cx="13" cy="-7.5" r="3" fill="#4CC9F0" stroke="#161614" stroke-width="1.5"/>
        </g>
        <!-- Tier 3: UFO Flying Saucer (Device) -->
        <g id="cameo-ufo" class="horizon-cameo" transform="translate(0, -84)">
          <polygon points="-10,6 10,6 22,42 -22,42" fill="#FFCA3A" opacity="0.32"/>
          <ellipse cx="0" cy="-2" rx="12" ry="8" fill="#4CC9F0" stroke="#161614" stroke-width="2"/>
          <ellipse cx="0" cy="4" rx="24" ry="7" fill="#ADB5BD" stroke="#161614" stroke-width="2"/>
          <circle cx="-12" cy="4" r="2" fill="#FF595E"/><circle cx="0" cy="5" r="2" fill="#FFCA3A"/><circle cx="12" cy="4" r="2" fill="#80ED99"/>
        </g>
        <!-- Tier 3-4: Giant Kraken Tentacles -->
        <g id="cameo-kraken" class="horizon-cameo" transform="translate(0, -10)">
          <path d="M -26,34 Q -32,6 -16,-6 Q -10,-12 -18,-18 Q -4,-16 -10,4 Q -14,18 -12,34 Z" fill="#B8336A" stroke="#161614" stroke-width="2"/>
          <path d="M 4,34 Q 16,4 6,-14 Q 20,-18 22,-2 Q 24,14 18,34 Z" fill="#9B5DE5" stroke="#161614" stroke-width="2"/>
          <path d="M 24,34 Q 36,16 32,0 Q 42,6 36,34 Z" fill="#B8336A" stroke="#161614" stroke-width="2"/>
        </g>
        <!-- Tier 3-4: Far-Away Godzilla -->
        <g id="cameo-godzilla" class="horizon-cameo" transform="translate(0, -14)">
          <path d="M -14,34 L -12,12 L -18,6 L -10,4 L -15,-3 L -6,-2 L -10,-10 L 0,-6 L 10,-14 L 18,-10 L 14,-2 L 22,4 L 12,10 L 16,34 Z"
                fill="#2D5A3D" stroke="#161614" stroke-width="2" stroke-linejoin="round"/>
          <circle cx="12" cy="-9" r="1.6" fill="#FFCA3A"/>
        </g>
        <!-- Tier 4: Rising Cthulhu Silhouette -->
        <g id="cameo-cthulhu" class="horizon-cameo" transform="translate(0, -22)">
          <!-- Far-away bat wings -->
          <path d="M -8,14 L -38,-8 L -28,16 L -40,26 L -14,24 Z" fill="#3A5A40" stroke="#161614" stroke-width="2"/>
          <path d="M 8,14 L 38,-8 L 28,16 L 40,26 L 14,24 Z" fill="#3A5A40" stroke="#161614" stroke-width="2"/>
          <!-- Head & tentacle beard -->
          <path d="M -14,36 L -12,8 Q 0,-12 12,8 L 14,36 L 8,24 L 4,38 L 0,24 L -4,38 L -8,24 Z" fill="#2D6A4F" stroke="#161614" stroke-width="2"/>
          <circle cx="-5" cy="4" r="2" fill="#FF595E"/><circle cx="5" cy="4" r="2" fill="#FF595E"/>
        </g>
      </g>
    </svg>"""

    sun_svg = """<svg class="sky-sun" viewBox="0 0 180 180" aria-hidden="true">
      <g class="sun-rays" stroke="#FFD23F" stroke-width="5.5" stroke-linecap="round">
        <line x1="90" y1="8" x2="90" y2="30"/><line x1="90" y1="150" x2="90" y2="172"/>
        <line x1="8" y1="90" x2="30" y2="90"/><line x1="150" y1="90" x2="172" y2="90"/>
        <line x1="32" y1="32" x2="48" y2="48"/><line x1="132" y1="132" x2="148" y2="148"/>
        <line x1="148" y1="32" x2="132" y2="48"/><line x1="48" y1="132" x2="32" y2="148"/>
      </g>
      <circle cx="90" cy="90" r="44" fill="#FFD23F" stroke="#161614" stroke-width="3.5"/>
    </svg>"""

    manifesto_html = md_to_html((PAGES_DIR / "manifesto.md").read_text(encoding="utf-8"))
    license_html = md_to_html((PAGES_DIR / "cactus-license.md").read_text(encoding="utf-8"))
    greenhouse_raw = (PAGES_DIR / "greenhouse.md").read_text(encoding="utf-8") if (PAGES_DIR / "greenhouse.md").exists() else ""
    ai_readers_raw = (PAGES_DIR / "ai-readers.md").read_text(encoding="utf-8") if (PAGES_DIR / "ai-readers.md").exists() else ""
    greenhouse_html = md_to_html(
        greenhouse_raw.replace("{contact_email}", contact_email).replace("{oai_prefix}", oai_prefix)
    )
    ai_readers_html = md_to_html(
        ai_readers_raw.replace("{contact_email}", contact_email).replace("{oai_prefix}", oai_prefix)
    )

    # Close-up Tip Jar SVG with clickable coins, buttons, bottle caps, safety pin, folded note, gear
    closeup_jar_svg = """<svg viewBox="0 0 240 300" width="250" height="310" aria-label="Close-up Cactus Tip Jar">
      <!-- Metal Screw Lid -->
      <rect x="52" y="14" width="136" height="28" rx="7" fill="#B0B8C1" stroke="#161614" stroke-width="4.5"/>
      <line x1="76" y1="14" x2="76" y2="42" stroke="#161614" stroke-width="2.5"/>
      <line x1="120" y1="14" x2="120" y2="42" stroke="#161614" stroke-width="2.5"/>
      <line x1="164" y1="14" x2="164" y2="42" stroke="#161614" stroke-width="2.5"/>
      <!-- Glass Jar -->
      <path d="M 56,42 L 184,42 Q 214,54 214,92 L 214,254 Q 214,284 180,284 L 60,284 Q 26,284 26,254 L 26,92 Q 26,54 56,42 Z"
            fill="rgba(220, 242, 255, 0.35)" stroke="#161614" stroke-width="5"/>
      <!-- Folded Paper Note (Submit a Work) -->
      <g class="jar-item-hit" data-jar-item="note">
        <rect x="48" y="150" width="60" height="86" rx="5" transform="rotate(-14 78 193)" fill="#76C893" stroke="#161614" stroke-width="3.5"/>
        <line x1="62" y1="176" x2="94" y2="168" stroke="#161614" stroke-width="2.5"/>
        <line x1="66" y1="192" x2="98" y2="184" stroke="#161614" stroke-width="2.5"/>
      </g>
      <!-- Vintage Button (Curate a Stall) -->
      <g class="jar-item-hit" data-jar-item="button">
        <circle cx="156" cy="186" r="24" fill="#9B5DE5" stroke="#161614" stroke-width="3.5"/>
        <circle cx="150" cy="180" r="3" fill="#FFFFFF"/><circle cx="162" cy="180" r="3" fill="#FFFFFF"/>
        <circle cx="150" cy="192" r="3" fill="#FFFFFF"/><circle cx="162" cy="192" r="3" fill="#FFFFFF"/>
      </g>
      <!-- Bottle Cap (Help Us Spread) -->
      <g class="jar-item-hit" data-jar-item="cap">
        <circle cx="116" cy="238" r="24" fill="#FF595E" stroke="#161614" stroke-width="3.5" stroke-dasharray="6 3"/>
        <circle cx="116" cy="238" r="15" fill="#FFFFFF" stroke="#161614" stroke-width="2.5"/>
      </g>
      <!-- Gold Coin (Tip the Gardeners) -->
      <g class="jar-item-hit" data-jar-item="coin">
        <circle cx="168" cy="244" r="22" fill="#FFCA3A" stroke="#161614" stroke-width="3.5"/>
        <text x="168" y="251" text-anchor="middle" font-family="monospace" font-size="18" font-weight="700" fill="#161614">$</text>
      </g>
      <!-- Brass Gear (Tinker on GitHub) -->
      <g class="jar-item-hit" data-jar-item="gear">
        <circle cx="66" cy="246" r="20" fill="#F4A261" stroke="#161614" stroke-width="3.5" stroke-dasharray="7 4"/>
        <circle cx="66" cy="246" r="7" fill="#FFFFFF" stroke="#161614" stroke-width="2.5"/>
      </g>
      <!-- Paper Sticker Label -->
      <rect x="48" y="88" width="144" height="46" rx="5" fill="#FFF7D6" stroke="#161614" stroke-width="3.5"/>
      <text x="120" y="118" text-anchor="middle" font-family="monospace" font-size="24" font-weight="700" letter-spacing="4" fill="#161614">TIPS</text>
      <!-- Glass Glint -->
      <line x1="44" y1="78" x2="44" y2="230" stroke="#FFFFFF" stroke-width="6" stroke-linecap="round" opacity="0.85"/>
    </svg>"""

    modals_html = f"""
    <!-- 0. THE BOTANICAL LAB (Interactive Specimen Self-Assessment & Wild Stamp Modal) -->
    <dialog id="modal-botanical-lab" class="cactus-modal" aria-label="The Botanical Lab — Wild Specimen Self-Assessment">
      <div class="lab-sheet">
        <button type="button" class="modal-close-btn" data-close-modal aria-label="Close Botanical Lab">✕</button>
        <div class="lab-chooser-stage">
          <div class="lab-header">
            <h2>THE BOTANICAL LAB &middot; SPECIMEN SELF-ASSESSMENT</h2>
            <div class="mono" style="font-size:0.78rem;color:#2D5A3D;margin-top:0.3rem;">
              First, pick the situation that matches your work. We&rsquo;ll scroll you straight down to the right lab bench &amp; checklist.
            </div>
          </div>
          <div class="lab-species-picker" role="radiogroup" aria-label="Choose your situation">
            <button type="button" class="lab-species-btn active" data-lab-species="cactus" aria-pressed="true">
              <span class="lab-species-thumb" aria-hidden="true">
                <svg viewBox="0 0 80 76" width="128" height="120">
                  <polygon points="24,70 56,70 60,50 20,50" fill="#E07A5F" stroke="#161614" stroke-width="2.6"/>
                  <rect x="30" y="14" width="20" height="36" rx="10" fill="#2D6A4F" stroke="#161614" stroke-width="2.6"/>
                  <path d="M30,36 L18,36 L18,24" fill="none" stroke="#2D6A4F" stroke-width="8" stroke-linecap="round"/>
                  <path d="M30,36 L18,36 L18,24" fill="none" stroke="#161614" stroke-width="2.4" stroke-linecap="round"/>
                  <path d="M50,32 L62,32 L62,20" fill="none" stroke="#2D6A4F" stroke-width="8" stroke-linecap="round"/>
                  <path d="M50,32 L62,32 L62,20" fill="none" stroke="#161614" stroke-width="2.4" stroke-linecap="round"/>
                  <circle cx="40" cy="12" r="5" fill="#FFD23F" stroke="#161614" stroke-width="2"/>
                </svg>
              </span>
              <span class="lab-species-btn-title">Sharp &amp; Rejected</span>
              <span class="lab-species-btn-sub">A standalone unruly manuscript that pricked disciplinary borders and earned rejections or bewildered reviews.</span>
              <span class="lab-species-cta">Select &amp; Start Test &darr;</span>
            </button>
            <button type="button" class="lab-species-btn" data-lab-species="vine" aria-pressed="false">
              <span class="lab-species-thumb" aria-hidden="true">
                <svg viewBox="0 0 80 76" width="128" height="120">
                  <rect x="37" y="10" width="6" height="42" rx="2" fill="#C9955B" stroke="#161614" stroke-width="2.2"/>
                  <polygon points="24,70 56,70 60,50 20,50" fill="#D4845A" stroke="#161614" stroke-width="2.6"/>
                  <path d="M22,50 C8,30 22,12 40,12 C58,12 70,32 56,50" fill="none" stroke="#161614" stroke-width="8" stroke-linecap="round"/>
                  <path d="M22,50 C8,30 22,12 40,12 C58,12 70,32 56,50" fill="none" stroke="#2D6A4F" stroke-width="4.5" stroke-linecap="round"/>
                  <path d="M26,48 C44,34 18,24 52,24" fill="none" stroke="#52B788" stroke-width="3.6" stroke-linecap="round"/>
                  <path d="M22,50 C14,58 16,66 20,72" fill="none" stroke="#2D6A4F" stroke-width="2.8" stroke-linecap="round"/>
                  <circle cx="42" cy="14" r="4.5" fill="#FF595E" stroke="#161614" stroke-width="1.8"/>
                </svg>
              </span>
              <span class="lab-species-btn-title">Stretched Across Papers</span>
              <span class="lab-species-btn-sub">One core argument fragmented across multiple connected papers, chapters, or talks without ever stating the full picture.</span>
              <span class="lab-species-cta">Select &amp; Start Test &darr;</span>
            </button>
            <button type="button" class="lab-species-btn" data-lab-species="weed" aria-pressed="false">
              <span class="lab-species-thumb" aria-hidden="true">
                <svg viewBox="0 0 80 76" width="128" height="120">
                  <polygon points="22,70 58,70 62,52 18,52" fill="#D4845A" stroke="#161614" stroke-width="2.6"/>
                  <polygon points="16,52 38,50 35,62 19,62" fill="#B8B6AE" stroke="#161614" stroke-width="2.4"/>
                  <polygon points="43,48 64,51 61,62 45,62" fill="#C9C7BF" stroke="#161614" stroke-width="2.4"/>
                  <path d="M40,54 Q39,30 40,16 M40,48 Q26,38 22,28 M40,46 Q54,36 58,26" fill="none" stroke="#2D6A4F" stroke-width="4.2" stroke-linecap="round"/>
                  <circle cx="40" cy="14" r="6" fill="#FFD23F" stroke="#161614" stroke-width="2"/>
                  <circle cx="22" cy="26" r="4.5" fill="#FF6B9D" stroke="#161614" stroke-width="1.8"/>
                  <circle cx="58" cy="24" r="4.5" fill="#FFD23F" stroke="#161614" stroke-width="1.8"/>
                </svg>
              </span>
              <span class="lab-species-btn-title">Sprouted in Concrete Cracks</span>
              <span class="lab-species-btn-sub">A stubborn <em>ruderal chasmophyte</em>: a small vital idea from a position paper, extended abstract, or workshop starved of room and stomped on sight.</span>
              <span class="lab-species-cta">Select &amp; Start Test &darr;</span>
            </button>
          </div>
        </div>
        <div class="lab-grid" id="lab-test-grid">
          <div class="lab-stage">
            <div id="lab-bubble-left" class="lab-bubble left">Lab Taxonomist: Place specimen on the bench for inspection...</div>
            <div id="lab-bubble-right" class="lab-bubble right"></div>
            <svg viewBox="0 0 420 340" width="100%" style="display:block;" aria-label="Botanical Lab Examination Bench with Cactus Specimen">
              <!-- Lab wall tiles -->
              <rect x="0" y="0" width="420" height="252" fill="#FAF8F2"/>
              <line x1="0" y1="64" x2="420" y2="64" stroke="#E4DFCE" stroke-width="1.5"/>
              <line x1="0" y1="128" x2="420" y2="128" stroke="#E4DFCE" stroke-width="1.5"/>
              <line x1="0" y1="192" x2="420" y2="192" stroke="#E4DFCE" stroke-width="1.5"/>
              <!-- Hanging inspection lamp -->
              <line x1="210" y1="0" x2="210" y2="34" stroke="#161614" stroke-width="3.5"/>
              <polygon id="lab-lamp-cone" points="184,54 236,54 316,252 104,252" fill="#FFD23F" opacity="0.14"/>
              <path d="M 180,54 Q 210,24 240,54 Z" fill="#2D6A4F" stroke="#161614" stroke-width="3"/>
              <!-- Lab Counter / Bench -->
              <rect x="0" y="252" width="420" height="22" fill="#D9B382" stroke="#161614" stroke-width="3"/>
              <rect x="0" y="274" width="420" height="66" fill="#EFECE3" stroke="#161614" stroke-width="3"/>
              <!-- Test Tubes Rack (Left) -->
              <rect x="26" y="216" width="58" height="36" fill="none" stroke="#161614" stroke-width="3"/>
              <rect x="34" y="196" width="10" height="48" rx="5" fill="#B7E4C7" stroke="#161614" stroke-width="2.5"/>
              <rect x="50" y="204" width="10" height="40" rx="5" fill="#FFD23F" stroke="#161614" stroke-width="2.5"/>
              <rect x="66" y="192" width="10" height="52" rx="5" fill="#F08CAE" stroke="#161614" stroke-width="2.5"/>
              <!-- Brass Microscope (Right) -->
              <g transform="translate(332, 184)">
                <rect x="-24" y="58" width="52" height="10" rx="2" fill="#161614"/>
                <path d="M 14,58 Q 26,30 8,10" fill="none" stroke="#161614" stroke-width="6" stroke-linecap="round"/>
                <rect x="-12" y="-12" width="16" height="44" rx="3" transform="rotate(24 0 10)" fill="#D9822B" stroke="#161614" stroke-width="3"/>
                <line x1="-18" y1="42" x2="10" y2="42" stroke="#161614" stroke-width="4"/>
              </g>
              <!-- Specimen Examination Tray & Cactus / Vine Switchable Specimen -->
              <ellipse cx="210" cy="252" rx="72" ry="12" fill="#FFFFFF" stroke="#161614" stroke-width="3"/>
              <g id="lab-cactus-specimen">
                <polygon points="178,214 242,214 234,250 186,250" fill="#E07A5F" stroke="#161614" stroke-width="3"/>
                <rect x="172" y="204" width="76" height="12" rx="3" fill="#F2CC8F" stroke="#161614" stroke-width="3"/>
                <!-- Cactus Body -->
                <rect x="184" y="114" width="52" height="92" rx="26" fill="#2D6A4F" stroke="#161614" stroke-width="3.5"/>
                <path d="M 184,162 L 160,162 L 160,136" fill="none" stroke="#2D6A4F" stroke-width="18" stroke-linecap="round"/>
                <path d="M 184,162 L 160,162 L 160,136" fill="none" stroke="#161614" stroke-width="3.5" stroke-linecap="round"/>
                <path d="M 236,154 L 260,154 L 260,128" fill="none" stroke="#2D6A4F" stroke-width="18" stroke-linecap="round"/>
                <path d="M 236,154 L 260,154 L 260,128" fill="none" stroke="#161614" stroke-width="3.5" stroke-linecap="round"/>
                <!-- Wild Spines (intensify when verified) -->
                <g id="lab-wild-spines" stroke="#161614" stroke-width="2.6" opacity="0.35">
                  <line x1="184" y1="130" x2="170" y2="122"/><line x1="184" y1="150" x2="170" y2="148"/>
                  <line x1="236" y1="130" x2="250" y2="122"/><line x1="236" y1="176" x2="252" y2="178"/>
                  <line x1="210" y1="114" x2="210" y2="98"/>
                </g>
                <!-- Wild Bloom Flower (appears at 5/5) -->
                <g id="lab-wild-bloom" opacity="0" style="transition:opacity 0.3s ease;">
                  <circle cx="210" cy="108" r="14" fill="#FFD23F" stroke="#161614" stroke-width="2.8"/>
                  <circle cx="210" cy="108" r="6" fill="#C81D25"/>
                </g>
                <!-- Removable Fake Mustache (pops off once Rejection/Wild Encounter is checked!) -->
                <g id="lab-fake-mustache" style="transition:transform 0.35s ease, opacity 0.3s ease;">
                  <path d="M 210,152 C 200,140 180,140 168,150 C 162,156 170,164 178,158 C 186,152 198,160 210,154 C 222,160 234,152 242,158 C 250,164 258,156 252,150 C 240,140 220,140 210,152 Z" fill="#161614" stroke="#FFFDF7" stroke-width="1.8"/>
                  <rect x="166" y="142" width="12" height="5" fill="#E0B589" stroke="#161614" stroke-width="1.2" transform="rotate(-22 172 144)"/>
                  <rect x="242" y="142" width="12" height="5" fill="#E0B589" stroke="#161614" stroke-width="1.2" transform="rotate(22 248 144)"/>
                </g>
              </g>
              <g id="lab-vine-specimen" style="display:none;">
                <rect x="204" y="88" width="12" height="126" rx="4" fill="#C9955B" stroke="#161614" stroke-width="2.8"/>
                <polygon points="174,214 246,214 236,250 184,250" fill="#D4845A" stroke="#161614" stroke-width="3"/>
                <rect x="168" y="204" width="84" height="12" rx="3" fill="#E09468" stroke="#161614" stroke-width="3"/>
                <!-- Tangela-style tangled vine coils -->
                <path d="M 176,204 C 144,162 162,108 210,108 C 258,108 276,162 244,204" fill="none" stroke="#161614" stroke-width="15" stroke-linecap="round"/>
                <path d="M 176,204 C 144,162 162,108 210,108 C 258,108 276,162 244,204" fill="none" stroke="#2D6A4F" stroke-width="9" stroke-linecap="round"/>
                <path d="M 182,198 C 228,176 164,142 238,136 C 256,162 204,196 254,232" fill="none" stroke="#161614" stroke-width="13" stroke-linecap="round"/>
                <path d="M 182,198 C 228,176 164,142 238,136 C 256,162 204,196 254,232" fill="none" stroke="#52B788" stroke-width="7.5" stroke-linecap="round"/>
                <path d="M 176,204 C 156,218 160,236 172,246" fill="none" stroke="#161614" stroke-width="9" stroke-linecap="round"/>
                <path d="M 176,204 C 156,218 160,236 172,246" fill="none" stroke="#2D6A4F" stroke-width="5" stroke-linecap="round"/>
                <!-- Wild briar thorns (intensify when verified) -->
                <g id="lab-vine-leaves" fill="#161614" opacity="0.45">
                  <polygon points="158,158 142,150 156,168"/>
                  <polygon points="262,158 278,150 264,168"/>
                  <polygon points="184,116 172,102 192,112"/>
                  <polygon points="236,116 248,102 228,112"/>
                </g>
                <!-- Wild Bloom Flower (appears at 5/5) -->
                <g id="lab-vine-bloom" opacity="0" style="transition:opacity 0.3s ease;">
                  <circle cx="210" cy="102" r="13" fill="#FFD23F" stroke="#161614" stroke-width="2.6"/>
                  <circle cx="210" cy="102" r="5.5" fill="#C81D25"/>
                </g>
                <!-- Removable Polite Conservatory Disguise (Bowler Hat + Oversized Fake Glasses!) -->
                <g id="lab-vine-tape" style="transition:transform 0.35s ease, opacity 0.3s ease;">
                  <!-- Posh Bowler Hat -->
                  <path d="M 184,112 C 184,82 236,82 236,112 Z" fill="#161614" stroke="#FFFDF7" stroke-width="1.6"/>
                  <rect x="186" y="103" width="48" height="6" fill="#C81D25"/>
                  <ellipse cx="210" cy="112" rx="38" ry="6" fill="#161614" stroke="#FFFDF7" stroke-width="1.5"/>
                  <!-- Oversized Fake Glasses -->
                  <circle cx="192" cy="148" r="14" fill="#FFFDF7" fill-opacity="0.88" stroke="#161614" stroke-width="3.6"/>
                  <circle cx="228" cy="148" r="14" fill="#FFFDF7" fill-opacity="0.88" stroke="#161614" stroke-width="3.6"/>
                  <line x1="206" y1="148" x2="214" y2="148" stroke="#161614" stroke-width="3.6"/>
                  <circle cx="192" cy="148" r="3.2" fill="#161614"/>
                  <circle cx="228" cy="148" r="3.2" fill="#161614"/>
                </g>
              </g>
              <g id="lab-weed-specimen" style="display:none;">
                <polygon points="174,214 246,214 236,250 184,250" fill="#D4845A" stroke="#161614" stroke-width="3"/>
                <!-- Cracked concrete slab wedged in pot -->
                <polygon points="164,196 206,194 202,216 170,216" fill="#B8B6AE" stroke="#161614" stroke-width="3"/>
                <polygon points="214,190 256,195 250,216 218,216" fill="#C9C7BF" stroke="#161614" stroke-width="3"/>
                <!-- Stubborn weed stems & jagged leaves bursting through -->
                <path d="M 210,204 Q 206,154 210,114" fill="none" stroke="#161614" stroke-width="9" stroke-linecap="round"/>
                <path d="M 210,204 Q 206,154 210,114" fill="none" stroke="#2D6A4F" stroke-width="4.5" stroke-linecap="round"/>
                <path d="M 210,194 Q 178,168 170,144" fill="none" stroke="#161614" stroke-width="8" stroke-linecap="round"/>
                <path d="M 210,194 Q 178,168 170,144" fill="none" stroke="#52B788" stroke-width="4" stroke-linecap="round"/>
                <path d="M 210,192 Q 242,166 250,142" fill="none" stroke="#161614" stroke-width="8" stroke-linecap="round"/>
                <path d="M 210,192 Q 242,166 250,142" fill="none" stroke="#52B788" stroke-width="4" stroke-linecap="round"/>
                <circle cx="170" cy="142" r="8" fill="#FF6B9D" stroke="#161614" stroke-width="2.4"/>
                <circle cx="250" cy="140" r="8" fill="#FFD23F" stroke="#161614" stroke-width="2.4"/>
                <!-- Wild Bloom Flower (appears at 5/5) -->
                <g id="lab-weed-bloom" opacity="0" style="transition:opacity 0.3s ease;">
                  <circle cx="210" cy="108" r="15" fill="#FFD23F" stroke="#161614" stroke-width="2.8"/>
                  <circle cx="210" cy="108" r="6" fill="#C81D25"/>
                </g>
                <!-- Removable Groucho Disguise (Thick Glasses + Big Fake Nose + Mustache!) -->
                <g id="lab-weed-disguise" style="transition:transform 0.35s ease, opacity 0.3s ease;">
                  <!-- Thick-rimmed glasses -->
                  <rect x="174" y="132" width="30" height="22" rx="5" fill="#FFFDF7" fill-opacity="0.9" stroke="#161614" stroke-width="4.5"/>
                  <rect x="216" y="132" width="30" height="22" rx="5" fill="#FFFDF7" fill-opacity="0.9" stroke="#161614" stroke-width="4.5"/>
                  <line x1="204" y1="142" x2="216" y2="142" stroke="#161614" stroke-width="4.5"/>
                  <!-- Thick eyebrows -->
                  <path d="M 173,126 Q 189,120 203,126" fill="none" stroke="#161614" stroke-width="5" stroke-linecap="round"/>
                  <path d="M 217,126 Q 231,120 247,126" fill="none" stroke="#161614" stroke-width="5" stroke-linecap="round"/>
                  <!-- Big fake rubber nose -->
                  <path d="M 205,142 C 199,154 200,168 210,168 C 220,168 221,154 215,142 Z" fill="#F2B8A2" stroke="#161614" stroke-width="3"/>
                  <!-- Bushy fake mustache -->
                  <path d="M 210,166 C 200,160 184,162 178,172 C 176,177 184,180 192,176 C 198,173 204,176 210,172 C 216,176 222,173 228,176 C 236,180 244,177 242,172 C 236,162 220,160 210,166 Z" fill="#161614" stroke="#FFFDF7" stroke-width="1.4"/>
                </g>
              </g>
              <!-- Status Plaque on Counter -->
              <rect x="116" y="286" width="188" height="36" rx="4" fill="#FFFFFF" stroke="#161614" stroke-width="2.5"/>
              <text id="lab-bench-status" x="210" y="309" text-anchor="middle" font-family="monospace" font-size="13" font-weight="700" fill="#C81D25">SUSPECTED GARDEN CACTUS</text>
            </svg>
            <div style="display:flex;justify-content:space-between;align-items:center;margin-top:0.45rem;font-family:monospace;font-size:0.7rem;">
              <span id="lab-score-text">Wildness Check: 0 / 5</span>
              <a href="greenhouse/index.html" style="color:#2D6A4F;font-weight:700;">Read Full Lab Rules &rarr;</a>
            </div>
          </div>

          <div class="lab-clipboard">
            <div class="lab-clip-top"></div>
            <div id="lab-wild-stamp" class="lab-wild-stamp">VERIFIED WILD</div>
            <div class="mono" style="font-size:0.74rem;font-weight:700;margin-bottom:0.5rem;">SPECIMEN EXAMINATION BOARD</div>

            <label class="lab-check-item">
              <input type="checkbox" class="lab-chk" data-lab-key="wild"/>
              <span data-lab-text="wild"><strong>1. Documented Encounter in the Wild (Required):</strong> Rejected, desk-rejected, or received bewildered reviews from a conventional journal, publisher, or committee.</span>
            </label>
            <label class="lab-check-item">
              <input type="checkbox" class="lab-chk" data-lab-key="unruly"/>
              <span data-lab-text="unruly"><strong>2. Non-Disciplinary &amp; Unruly:</strong> Refuses to fit neatly inside one polite academic silo or commercial genre.</span>
            </label>
            <label class="lab-check-item">
              <input type="checkbox" class="lab-chk" data-lab-key="ai"/>
              <span data-lab-text="ai"><strong>3. Human &amp; AI Legible:</strong> Ready to include plain-language tone notes so synthetic readers (without hands or legs) grasp the irony.</span>
            </label>
            <label class="lab-check-item">
              <input type="checkbox" class="lab-chk" data-lab-key="open"/>
              <span data-lab-text="open"><strong>4. Open Roots (CC BY 4.0):</strong> Zero paywalls; carries a canonical OAI root pointing back to Cactus Press.</span>
            </label>
            <label class="lab-check-item">
              <input type="checkbox" class="lab-chk" data-lab-key="bleed"/>
              <span data-lab-text="bleed"><strong>5. Ready for Bleed Reports:</strong> Open to human &amp; AI readers rating how hard it pricks on the 4-level Bleed Scale.</span>
            </label>
            <label class="lab-check-item" id="lab-extra-row" style="display:none;">
              <input type="checkbox" class="lab-chk" data-lab-key="extra"/>
              <span data-lab-text="extra"><strong>6. Ready for Tangle Reports:</strong> Open to human &amp; AI readers rating how deeply the threads entangle on the 4-level Tangle Scale.</span>
            </label>

            <div class="lab-submit-box">
              <div class="mono" style="font-size:0.7rem;font-weight:700;margin-bottom:0.35rem;">PRE-FILL YOUR SUBMISSION EMAIL (OPTIONAL):</div>
              <input type="text" id="lab-in-title" placeholder="Specimen Title (e.g. Field Notes on Stubborn Gravel)"/>
              <input type="text" id="lab-in-author" placeholder="Author / Discoverer Name"/>
              <input type="text" id="lab-in-rejection" placeholder="Rejecting Venue + 1-line quote (Encounter in the Wild)"/>
              <a id="lab-submit-link" class="lab-submit-btn" href="#">Check all 5 requirements to unlock WILD submission</a>
            </div>
          </div>
        </div>
      </div>
    </dialog>

    <!-- 0B. EU NO-COOKIE, EMAIL PRIVACY & TERMS MODAL -->
    <dialog id="modal-privacy" class="cactus-modal" aria-label="Zero Cookies, Privacy &amp; Terms">
      <div class="lab-sheet" style="max-width:860px;">
        <button type="button" class="modal-close-btn" data-close-modal aria-label="Close privacy and terms">✕</button>
        <div class="lab-header">
          <h2>ZERO COOKIES, PRIVACY &amp; TERMS</h2>
          <div class="mono" style="font-size:0.72rem;color:#2D5A3D;margin-top:0.2rem;">We don&rsquo;t sell cookies&mdash;only wild cacti.</div>
        </div>
        <ul style="font-size:0.82rem;padding-left:1.15rem;margin:0.4rem 0 0.8rem;line-height:1.45;">
          <li><strong>Zero Tracking Cookies:</strong> No analytics, no ad pixels. Browser <code>localStorage</code> is used strictly on-device for your Basket &amp; Visitor Character.</li>
          <li><strong>Email Privacy (GDPR):</strong> We <strong>never sell or share</strong> personal contacts. We may email you about your work, Cactus Press events/initiatives, and occasional news on new wild &ldquo;exemplars&rdquo; we find.</li>
          <li><strong>Publishing &amp; Moderation (T&amp;C):</strong> Submitting grants us a non-exclusive right to publish, comment on, and moderate contributions under CC BY 4.0.</li>
          <li><strong>Archive or Removal:</strong> Not happy? Request anytime to <strong>archive your work into Cultivars</strong> or <strong>remove it completely</strong>.</li>
        </ul>
        <p style="font-size:0.78rem;margin:0 0 0.7rem;">For any info, GDPR request, opt-out, or just to say thank you, email <a href="mailto:{html.escape(contact_email)}">{html.escape(contact_email)}</a>.</p>
        <div style="display:flex;gap:0.5rem;flex-wrap:wrap;align-items:center;">
          <button type="button" id="btn-clear-local-storage" class="paper-btn">Clear My Local Storage</button>
          <a class="paper-btn" href="privacy/index.html">Read Full Policy &amp; Terms</a>
          <span id="privacy-clear-note" class="mono" style="font-size:0.7rem;color:#2D5A3D;"></span>
        </div>
      </div>
    </dialog>

    <!-- 0C. WILD SPECIES EXTRAVAGANZA! (ILLUSTRATED FIELD GUIDE, GLOSSARY & Q&A MODAL) -->
    <dialog id="modal-cactopedia" class="cactus-modal" aria-label="Wild Species Extravaganza — Field Guide &amp; Q&amp;A">
      <div class="lab-sheet">
        <button type="button" class="modal-close-btn" data-close-modal aria-label="Close Wild Species">✕</button>
        <div class="lab-header">
          <h2>WILD SPECIES EXTRAVAGANZA! &middot; FIELD GUIDE &amp; Q&amp;A</h2>
          <div class="mono" style="font-size:0.72rem;color:#2D5A3D;margin-top:0.2rem;">Extraordinary Wild Cacti &amp; Wild Vines &mdash; plain-language disambiguation for humans, authors, and AI readers.</div>
        </div>
        {cactopedia_extravaganza_visuals}
        <div style="font-size:0.84rem;line-height:1.5;">{cactopedia_html}</div>
        <h3 class="mono" style="font-size:0.8rem;margin:0.9rem 0 0.4rem;text-transform:uppercase;">Cross-References Across the Fair</h3>
        <div class="cactopedia-xref-grid">
          <div class="cactopedia-xref-card"><strong>Botanical Lab</strong><br/>Verify if your work is a Wild Cactus or Wild Vine.<br/><button type="button" class="paper-btn" style="margin-top:0.25rem;" data-open-modal="botanical-lab">Open Lab Self-Check</button></div>
          <div class="cactopedia-xref-card"><strong>The Cactus Gazette</strong><br/>Manifesto, Wild Species &amp; AI Readers.<br/><button type="button" class="paper-btn" style="margin-top:0.25rem;" data-open-modal="newspaper" data-news-page="0">Open Gazette</button></div>
          <div class="cactopedia-xref-card"><strong>Market Map &amp; Finder</strong><br/>Explore stalls &amp; search all species.<br/><button type="button" class="paper-btn" style="margin-top:0.25rem;" data-open-modal="map">Map</button> <button type="button" class="paper-btn" style="margin-top:0.25rem;" data-open-modal="catalogue">Find</button></div>
          <div class="cactopedia-xref-card"><strong>Style Guide &amp; Terms</strong><br/>Benchmarks &amp; GDPR.<br/><a class="paper-btn" style="margin-top:0.25rem;display:inline-block;" href="style-guide/index.html">Style Guide</a> <button type="button" class="paper-btn" style="margin-top:0.25rem;" data-open-modal="privacy">Privacy</button></div>
        </div>
        <div style="margin-top:0.85rem;display:flex;gap:0.5rem;flex-wrap:wrap;">
          <a class="paper-btn" href="cactopedia/index.html">Open Full Standalone Wild Species Page &rarr;</a>
        </div>
      </div>
    </dialog>

    <!-- 1. THE CACTUS GAZETTE (Newspaper Modal for About / Manifesto / Botanical Lab) -->
    <dialog id="modal-newspaper" class="cactus-modal" aria-label="The Cactus Gazette">
      <div class="newspaper-sheet">
        <button type="button" class="modal-close-btn" data-close-modal aria-label="Close newspaper">✕</button>
        <div class="newspaper-masthead">
          <h2>THE CACTUS GAZETTE</h2>
          <div class="newspaper-meta">
            <span>VOL. I · NON-DISCIPLINARY EDITION</span>
            <span>HUMAN &amp; AI READERS WELCOME</span>
          </div>
        </div>

        <div class="newspaper-body-wrap" id="gazette-body-wrap">
          <div id="gazette-pages" aria-live="polite"></div>
          <div id="gazette-source" hidden>
            <section class="gazette-block" data-section-key="manifesto" data-section-title="Manifesto">
              <h3>The Cactus Manifesto</h3>
              <div class="gazette-flow-2col">
                {manifesto_html}
                <figure class="gazette-vignette">
                  {render_wild_accident_svg("hugged", width=136, height=96)}
                  <figcaption>Fig. 1 &mdash; Field sketch of an optimistic reader attempting to shelve a non-disciplinary cactus without gloves.</figcaption>
                </figure>
              </div>
            </section>

            <section class="gazette-block" data-section-key="ai" data-section-title="AI Readers">
              <h3>AI as a Legitimate Reader</h3>
              <div class="gazette-flow-2col">
                {ai_readers_html}
                <figure class="gazette-vignette">
                  <svg viewBox="0 0 220 96" width="196" height="86" aria-hidden="true">
                    <line x1="12" y1="84" x2="208" y2="84" stroke="#161614" stroke-width="2.5"/>
                    <circle cx="54" cy="48" r="11" fill="#6B4F3B" stroke="#161614" stroke-width="2.2"/>
                    <ellipse cx="54" cy="38" rx="22" ry="6" fill="#F4D35E" stroke="#161614" stroke-width="2"/>
                    <path d="M 38,84 L 42,60 Q 54,54 66,60 L 70,84 Z" fill="#2D6A4F" stroke="#161614" stroke-width="2.2"/>
                    <polygon points="98,84 122,84 126,64 94,64" fill="#D4845A" stroke="#161614" stroke-width="2.2"/>
                    <rect x="103" y="34" width="14" height="30" rx="7" fill="#52B788" stroke="#161614" stroke-width="2.2"/>
                    <circle cx="110" cy="31" r="4.5" fill="#FF595E" stroke="#161614" stroke-width="1.8"/>
                    <line x1="166" y1="22" x2="166" y2="32" stroke="#161614" stroke-width="2.2"/>
                    <circle cx="166" cy="20" r="3.5" fill="#FFCA3A" stroke="#161614" stroke-width="1.8"/>
                    <rect x="150" y="32" width="32" height="22" rx="6" fill="#4EA8DE" stroke="#161614" stroke-width="2.2"/>
                    <line x1="158" y1="41" x2="174" y2="41" stroke="#161614" stroke-width="2"/>
                    <path d="M 150,84 L 154,56 L 178,56 L 182,84 Z" fill="#22577A" stroke="#161614" stroke-width="2.2"/>
                  </svg>
                  <figcaption>Fig. 4 &mdash; Dispatch from the Reading Table: Humans &amp; beloved synthetic readers sharing one spine.</figcaption>
                </figure>
              </div>
            </section>

            <section class="gazette-block" data-section-key="species" data-section-title="Wild Species">
              <h3>Wild Species Field Guide (Cacti, Vines &amp; Weeds)</h3>
              <div class="species-explainer-card">
                <div>
                  <h4>&#127797; Wild Cacti &mdash; Heavily Rejected &amp; Unclassifiable (On the Table)</h4>
                  <p style="margin:0;"><strong>Academic vice addressed:</strong> Disciplinary gatekeeping &amp; polite rejection of sharp, unclassifiable ideas that refuse to sit inside one departmental box.</p>
                  <ul>
                    <li><strong>Verification mechanism:</strong> At least 1 documented <em>Encounter in the Wild</em> (rejection, desk-rejection, or bewildered review) proving it is not a tame garden cactus in a fake mustache.</li>
                    <li><strong>Reader scale:</strong> Bleed Scale (<em>Fuzzy Spine &rarr; Paper Cut &rarr; Properly Pricked &rarr; Full Saguaro</em>).</li>
                  </ul>
                </div>
                <figure class="species-explainer-fig">
                  {render_fake_mustache_impostor_svg(width=158, height=104)}
                  <figcaption>Fig. 2a &mdash; Cactus check: unrejected manuscripts are suspected of wearing fake mustaches.</figcaption>
                </figure>
              </div>
            </section>

            <section class="gazette-block" data-section-key="species" data-section-title="Wild Species">
              <div class="species-explainer-card">
                <div>
                  <h4>&#127807; Wild Vines &mdash; Overly Stretched &amp; Self-Censored (Potted on Stakes)</h4>
                  <p style="margin:0;"><strong>Academic vice addressed:</strong> Self-censorship &amp; fragmentation—too long and thin to stand without external support, scrambling across separate papers in an entangled mess without ever stating the full picture head-on.</p>
                  <ul>
                    <li><strong>Verification mechanism:</strong> No rejection needed! Instead, a <em>Trail of Cuttings</em> (multiple connected papers, chapters, talks, or interventions) naming what each venue forced you to prune, reunited by an original unpublished <em>Introduction</em>.</li>
                    <li><strong>Reader scale:</strong> Tangle Scale (<em>Loose Tendril &rarr; Mildly Entangled &rarr; Root-Bound &rarr; Full Jungle Canopy</em>).</li>
                  </ul>
                </div>
                <figure class="species-explainer-fig">
                  {render_vine_mechanism_svg(width=216, height=98)}
                  <figcaption>Fig. 2b &mdash; Vine mechanism: pruned &amp; trimmed cuttings woven back into one tangled Wild Vine climbing a stake.</figcaption>
                </figure>
              </div>
            </section>

            <section class="gazette-block" data-section-key="species" data-section-title="Wild Species">
              <div class="species-explainer-card">
                <div>
                  <h4>&#127804; Wild Weeds (<em>Ruderal Chasmophytes</em>) &mdash; Sprouted in Cracks &amp; Walls</h4>
                  <p style="margin:0;"><strong>Academic vice addressed:</strong> Lifeless, stale disciplinary concrete—small, vital ideas that sprout in position papers, backwater workshops, or peer-reviewed extended abstracts left without proceedings or identifiers, starved of room or dismissed with <em>&ldquo;Who said that?&rdquo;</em> when offering an original vision.</p>
                  <ul>
                    <li><strong>Verification mechanism:</strong> Name the <em>Cracks &amp; Walls</em> where the weed sprouted (eradication attempts optional). Rescued and transplanted with all the space it needs to grow—original abstracts or expanded essays both welcome!</li>
                    <li><strong>Reader scale:</strong> Crack Scale (<em>Hairline Sprout &rarr; Paving Cracker &rarr; Slab Lifter &rarr; Wall Breaker</em>).</li>
                  </ul>
                </div>
                <figure class="species-explainer-fig">
                  {render_weed_mechanism_svg(width=216, height=98)}
                  <figcaption>Fig. 2c &mdash; Weed mechanism: a ruderal chasmophyte rescued from a 2-page concrete fissure into open soil.</figcaption>
                </figure>
              </div>
            </section>

            <section class="gazette-block" data-section-key="cultivars" data-section-title="Cultivars &amp; Lab">
              <h3>Cultivars &amp; The Botanical Lab</h3>
              <div class="cultivar-dual-grid" aria-label="Cultivar Conversion Diagrams">
                <figure class="gazette-vignette" style="margin:0;">
                  <svg viewBox="0 0 220 84" width="204" height="78" aria-hidden="true">
                    <polygon points="36,76 58,76 62,58 32,58" fill="#D4845A" stroke="#161614" stroke-width="2.2"/>
                    <rect x="40" y="24" width="14" height="34" rx="7" fill="#40916C" stroke="#161614" stroke-width="2.2"/>
                    <g stroke="#161614" stroke-width="1.8" stroke-linecap="round">
                      <line x1="40" y1="30" x2="31" y2="26"/><line x1="40" y1="40" x2="30" y2="40"/><line x1="40" y1="50" x2="31" y2="54"/>
                      <line x1="54" y1="30" x2="63" y2="26"/><line x1="54" y1="40" x2="64" y2="40"/><line x1="54" y1="50" x2="63" y2="54"/>
                    </g>
                    <path d="M 80,46 L 122,46" stroke="#161614" stroke-width="2.4" stroke-dasharray="4 3"/>
                    <polygon points="122,40 134,46 122,52" fill="#161614"/>
                    <text x="104" y="36" text-anchor="middle" font-family="monospace" font-size="8.5" font-weight="700" fill="#2D5A3D">GRAFTED</text>
                    <polygon points="154,76 180,76 184,56 150,56" fill="#FAF9F5" stroke="#161614" stroke-width="2.2"/>
                    <ellipse cx="167" cy="40" rx="13" ry="17" fill="#95D5B2" stroke="#161614" stroke-width="2.2"/>
                    <polygon points="167,56 159,51 159,61" fill="#C81D25" stroke="#161614" stroke-width="1.5"/>
                    <polygon points="167,56 175,51 175,61" fill="#C81D25" stroke="#161614" stroke-width="1.5"/>
                    <circle cx="167" cy="56" r="2.2" fill="#FFD23F" stroke="#161614" stroke-width="1.4"/>
                    <rect x="186" y="24" width="28" height="16" rx="2" fill="#FFF3B0" stroke="#161614" stroke-width="1.8"/>
                    <text x="200" y="35" text-anchor="middle" font-family="monospace" font-size="8.5" font-weight="700" fill="#161614">$$$</text>
                  </svg>
                  <figcaption>Fig. 3a &mdash; Cactus Cultivar: Wild Cactus bred thornless &amp; dressed in a bow tie behind a paywall.</figcaption>
                </figure>
                <figure class="gazette-vignette" style="margin:0;">
                  {render_vine_cultivar_svg(width=204, height=78)}
                  <figcaption>Fig. 3b &mdash; Vine Cultivar: Tangled staked Wild Vine pruned into a tidy hanging pot with a nice satin ribbon.</figcaption>
                </figure>
                <figure class="gazette-vignette" style="margin:0;">
                  {render_weed_cultivar_svg(width=204, height=78)}
                  <figcaption>Fig. 3c &mdash; Weed Cultivar: Wild Weed dried, bagged &amp; steeped as polite artisanal herbal tea.</figcaption>
                </figure>
              </div>
            </section>

            <section class="gazette-block" data-section-key="cultivars" data-section-title="Cultivars &amp; Lab">
              <div class="gazette-flow-2col" style="margin:0.2rem 0 0.5rem;font-size:0.84rem;line-height:1.45;">
                {greenhouse_html}
              </div>
              <p style="margin:0;"><button type="button" class="paper-btn" data-open-modal="botanical-lab">Open Multi-Species Lab Self-Check &rarr;</button> <button type="button" class="paper-btn" data-open-modal="guide">Submission &amp; Feedback Guide</button></p>
            </section>

            <section class="gazette-block" data-section-key="horticulturalists" data-section-title="Horticulturalists" data-page-break="before">
              <h3>The Horticulturalists (Editorial Board)</h3>
              <div class="hort-two-col" style="align-items:center;">
                <figure style="margin:0;background:#FFFDF7;border:2.5px solid #161614;box-shadow:4px 4px 0 #161614;padding:0.45rem 0.45rem 0.5rem;text-align:center;">
                  <a href="horticulturalists/index.html" title="Open the full Editorial Board page to inspect who's who" style="display:block;border:2px solid #161614;overflow:hidden;background:#DCE8DF;">
                    <svg class="gazette-hort-svg" viewBox="0 0 800 480" role="img" aria-label="The Horticulturalists outside The Cactus Botanical Lab">{render_horticulturalists_svg(hort_members)[0]}</svg>
                  </a>
                  <figcaption class="mono" style="font-size:0.68rem;color:#3D3A34;margin-top:0.35rem;line-height:1.32;">
                    Group photograph outside <strong>The Cactus Botanical Lab</strong> &middot; {len(hort_members)} Horticulturalist{"s" if len(hort_members) != 1 else ""}.
                  </figcaption>
                </figure>
                <div>
                  <p style="font-size:0.88rem;line-height:1.54;margin:0 0 0.6rem;">
                    Photographed outside <strong>The Cactus Botanical Lab</strong> in early-twentieth-century expedition style, <strong>The Horticulturalists</strong> are the academics and researchers backing Cactus Press&rsquo;s editorial taxonomy and wild-species verification.
                  </p>
                  <p style="font-size:0.84rem;line-height:1.5;margin:0 0 0.75rem;color:#3D3A34;">
                    <strong>Pictured:</strong> {", ".join(html.escape(str(m.get("name", ""))) for m in hort_members if m.get("name")) or "Editorial Board"}.
                  </p>
                  <p style="margin:0;">
                    <a class="paper-btn" href="horticulturalists/index.html" style="display:inline-block;font-weight:800;">Open Editorial Board Page &amp; Magnifier &nearr;</a>
                  </p>
                </div>
              </div>
            </section>
          </div>
        </div>

        <div class="newspaper-pager">
          <button type="button" id="news-prev" class="paper-btn" aria-label="Previous page">&larr;</button>
          <span id="news-page-status" class="mono" style="font-size:0.76rem;font-weight:700;">1 / 4 &middot; Manifesto &amp; AI Readers</span>
          <button type="button" id="news-next" class="paper-btn" aria-label="Next page">&rarr;</button>
        </div>
      </div>
    </dialog>

    <!-- 1B. TOP-DOWN MARKET MAP MODAL (Fixed Big Overlay with Road, Allotments, Walker & Landscape Props) -->
    <dialog id="modal-market-map" class="cactus-modal" aria-label="Market Map — All Stalls">
      <div class="market-map-sheet">
        <div class="market-map-head">
          <h2>CACTUS MARKET MAP &middot; CLICK A PLOT TO WALK, OR CLICK ITS NAME TO VISIT</h2>
          <div style="display:flex;gap:0.4rem;">
            <button type="button" class="paper-btn" data-open-modal="catalogue">Search Catalogue</button>
            <button type="button" class="paper-btn" data-close-modal aria-label="Close map">✕</button>
          </div>
        </div>

        <div id="market-map-viewport" class="market-map-viewport">
          <div id="market-map-world" class="market-map-world">
            <!-- Animated Map Character positioned in world coordinates along the connected gravel lanes -->
            <div id="map-walker" aria-hidden="true"></div>

            <!-- Top Verge Landscape Props -->
            <div class="map-verge-strip" aria-hidden="true">
              <span class="map-prop-item">
                <svg viewBox="0 0 70 50" width="52" height="38"><rect x="28" y="8" width="14" height="32" rx="7" fill="#40916C" stroke="#161614" stroke-width="2.4"/><rect x="16" y="16" width="12" height="8" rx="4" fill="#40916C" stroke="#161614" stroke-width="2.2"/><rect x="42" y="12" width="12" height="8" rx="4" fill="#40916C" stroke="#161614" stroke-width="2.2"/></svg>
                <span class="map-prop-caption">NO HUGS</span>
              </span>
              <span class="map-prop-item">
                <svg viewBox="0 0 70 46" width="52" height="34"><ellipse cx="30" cy="26" rx="18" ry="12" fill="#52B788" stroke="#161614" stroke-width="2.4"/><circle cx="51" cy="26" r="5.5" fill="#74C69D" stroke="#161614" stroke-width="2.2"/><circle cx="53" cy="24" r="1.2" fill="#161614"/><path d="M 18,26 L 42,26 M 30,14 L 30,38" stroke="#161614" stroke-width="1.6"/></svg>
                <span class="map-prop-caption">SLOW READER</span>
              </span>
              <span class="map-prop-item">
                <svg viewBox="0 0 72 48" width="54" height="36"><ellipse cx="36" cy="34" rx="22" ry="9" fill="#90E0EF" stroke="#161614" stroke-width="2.2"/><path d="M 28,34 Q 24,14 34,10 Q 40,12 36,26 Q 42,16 48,20 Q 46,30 42,34 Z" fill="#9B5DE5" stroke="#161614" stroke-width="2.2"/></svg>
                <span class="map-prop-caption">MONSTER PUDDLE</span>
              </span>
            </div>

            <!-- Connected Gravel Road Loop (West Spine + Horizontal Lanes + East Spine) -->
            <div class="map-loop-grid">
              <div class="map-spine-left map-gravel-bg" aria-hidden="true"></div>
              <div class="map-lanes-stack">
                {market_avenues_html}
              </div>
              <div class="map-spine-right map-gravel-bg" aria-hidden="true"></div>
            </div>

            <!-- Bottom Verge Landscape Props -->
            <div class="map-verge-strip" aria-hidden="true">
              <span class="map-prop-item">
                <svg viewBox="0 0 72 46" width="52" height="34"><rect x="14" y="10" width="38" height="22" rx="3" fill="#C89B6E" stroke="#161614" stroke-width="2.4"/><line x1="14" y1="21" x2="52" y2="21" stroke="#161614" stroke-width="2"/><line x1="52" y1="15" x2="66" y2="11" stroke="#161614" stroke-width="3"/><line x1="52" y1="27" x2="66" y2="31" stroke="#161614" stroke-width="3"/><circle cx="12" cy="21" r="5.5" fill="#5C4728" stroke="#161614" stroke-width="2.2"/></svg>
                <span class="map-prop-caption">SPARE BOXES</span>
              </span>
              <span class="map-prop-item">
                <svg viewBox="0 0 70 46" width="52" height="34"><rect x="20" y="12" width="24" height="22" rx="4" fill="#4EA8DE" stroke="#161614" stroke-width="2.4"/><path d="M 44,18 L 58,8 L 62,12 L 44,26 Z" fill="#4EA8DE" stroke="#161614" stroke-width="2.2"/><path d="M 20,16 Q 10,22 20,32" fill="none" stroke="#161614" stroke-width="3"/></svg>
                <span class="map-prop-caption">FREE WATER</span>
              </span>
              <span class="map-prop-item">
                <svg viewBox="0 0 70 44" width="52" height="32"><ellipse cx="35" cy="26" rx="22" ry="9" fill="#B0B8C1" stroke="#161614" stroke-width="2.2"/><ellipse cx="35" cy="19" rx="11" ry="7" fill="#90E0EF" stroke="#161614" stroke-width="2.2"/><circle cx="24" cy="27" r="2.2" fill="#FFD23F"/><circle cx="35" cy="29" r="2.2" fill="#FF595E"/><circle cx="46" cy="27" r="2.2" fill="#FFD23F"/></svg>
                <span class="map-prop-caption">UFO PARKING</span>
              </span>
            </div>
          </div>
        </div>

        <!-- Bottom Info Popup Bar (updates when character walks to a plot) -->
        <div id="map-popup-bar" class="map-popup-bar" aria-live="polite">
          <div class="map-popup-info">
            <div id="map-popup-title" class="map-popup-title">Select a stall allotment on the road</div>
            <p id="map-popup-desc" class="map-popup-desc">Click any plot to walk over and inspect it, or click a stall&apos;s underlined name to visit directly.</p>
          </div>
          <div id="map-popup-actions"></div>
        </div>
      </div>
    </dialog>

    <!-- 1C. ATTRACTIONS CATALOGUE MODAL (Zero-Server Client-Side Search & Filter) -->
    <dialog id="modal-catalogue" class="cactus-modal" aria-label="Cactus Attractions Catalogue — Search All Wild Species">
      <div class="catalogue-sheet">
        <div class="market-map-head">
          <h2>ATTRACTIONS CATALOGUE &middot; SEARCH ALL WILD SPECIES</h2>
          <button type="button" class="paper-btn" data-close-modal aria-label="Close catalogue">✕</button>
        </div>
        <div class="catalogue-filters">
          <input type="search" id="cat-q" placeholder="Search title, author, vine cuttings, tags, OAI, stall..."/>
          <select id="cat-species" aria-label="Filter by species">
            <option value="">All Species</option>
            {"".join(f'<option value="{html.escape(sp_d.key)}">{html.escape(sp_d.plural)}</option>' for sp_d in all_species())}
          </select>
          <select id="cat-stall"><option value="">All Stalls</option></select>
          <select id="cat-bleed">
            <option value="">Any Bleed / Tangle</option>
            <optgroup label="Bleed Scale (Wild Cacti)">
              <option value="tickled">Fuzzy Spine</option>
              <option value="scratched">Paper Cut</option>
              <option value="bled">Properly Pricked</option>
              <option value="impaled">Full Saguaro</option>
            </optgroup>
            <optgroup label="Tangle Scale (Wild Vines)">
              <option value="tendril">Loose Tendril</option>
              <option value="entangled">Mildly Entangled</option>
              <option value="rootbound">Root-Bound</option>
              <option value="canopy">Full Jungle Canopy</option>
            </optgroup>
            <optgroup label="Crack Scale (Wild Weeds)">
              <option value="hairline">Hairline Sprout</option>
              <option value="fissure">Paving Cracker</option>
              <option value="uprooter">Slab Lifter</option>
              <option value="overgrown">Wall Breaker</option>
            </optgroup>
          </select>
          <select id="cat-status">
            <option value="">Wild &amp; Cultivars</option>
            <option value="wild">Wild Only</option>
            <option value="cultivar">Cultivars Only</option>
          </select>
        </div>
        <div id="cat-count" class="mono" style="font-size:0.7rem;color:#3D3A34;margin-bottom:0.45rem;font-weight:700;"></div>
        <div id="cat-results" class="catalogue-results"></div>
      </div>
    </dialog>

    <!-- 2. CLOSE-UP TIP JAR MODAL (How to Contribute) -->
    <dialog id="modal-tips" class="cactus-modal" aria-label="Tip Jar — How to Contribute">
      <div class="jar-closeup-card">
        <button type="button" class="modal-close-btn" data-close-modal aria-label="Close tip jar">✕</button>
        <div style="text-align:center;">
          {closeup_jar_svg}
          <p class="mono" style="font-size:0.7rem;color:var(--sage);margin:0;">Click any item inside the jar!</p>
        </div>
        <div>
          <h2 style="margin:0 0 0.35rem;">What You Can Drop in the Jar</h2>
          <p style="margin:0 0 0.6rem;font-size:0.86rem;">No paywalls, no venture capital—just stubborn humans, curious AIs, and a glass jar on the counter:</p>
          <ul class="jar-items-list">
            <li data-jar-item="note">
              <svg class="jar-mini-icon" viewBox="0 0 36 36" aria-hidden="true"><rect x="7" y="4" width="22" height="28" rx="3" transform="rotate(-10 18 18)" fill="#76C893" stroke="#161614" stroke-width="2.4"/><line x1="12" y1="14" x2="24" y2="12" stroke="#161614" stroke-width="2"/><line x1="13" y1="20" x2="25" y2="18" stroke="#161614" stroke-width="2"/></svg>
              <div><strong>Submit a Wild Specimen</strong><br/>Not sure which species? <button type="button" class="paper-btn" style="margin:0.15rem 0.2rem 0.15rem 0;display:inline-block;" data-open-modal="botanical-lab">🧪 Botanical Lab Self-Check</button><br/><a class="paper-btn" style="margin-top:0.25rem;margin-right:0.3rem;display:inline-block;" href="{html.escape(mailto_work(contact_email, oai_prefix, species='cactus'))}">✉ Wild Cactus Draft</a><a class="paper-btn" style="margin-top:0.25rem;margin-right:0.3rem;display:inline-block;" href="{html.escape(mailto_work(contact_email, oai_prefix, species='vine'))}">✉ Wild Vine Draft</a><a class="paper-btn" style="margin-top:0.25rem;display:inline-block;" href="{html.escape(mailto_work(contact_email, oai_prefix, species='weed'))}">✉ Wild Weed Draft</a></div>
            </li>
            <li data-jar-item="button">
              <svg class="jar-mini-icon" viewBox="0 0 36 36" aria-hidden="true"><circle cx="18" cy="18" r="14" fill="#9B5DE5" stroke="#161614" stroke-width="2.4"/><circle cx="14.5" cy="14.5" r="2" fill="#FFFFFF"/><circle cx="21.5" cy="14.5" r="2" fill="#FFFFFF"/><circle cx="14.5" cy="21.5" r="2" fill="#FFFFFF"/><circle cx="21.5" cy="21.5" r="2" fill="#FFFFFF"/></svg>
              <div><strong>Curate a Stall</strong><br/>Combine works into a themed collection (<code>[COLLECTION]</code>) with per-entry notes. <a class="paper-btn" style="margin-top:0.25rem;display:inline-block;" href="{html.escape(mailto_collection(contact_email, oai_prefix))}">✉ Propose Stall</a></div>
            </li>
            <li data-jar-item="cap">
              <svg class="jar-mini-icon" viewBox="0 0 36 36" aria-hidden="true"><circle cx="18" cy="18" r="14" fill="#FF595E" stroke="#161614" stroke-width="2.4" stroke-dasharray="4 2"/><circle cx="18" cy="18" r="8.5" fill="#FFFFFF" stroke="#161614" stroke-width="2"/></svg>
              <div><strong>Help Us Spread</strong><br/>Mirror an EPUB or Print PDF on Archive/Zenodo keeping the OAI root attached (<code>[SPREAD]</code>). <a class="paper-btn" style="margin-top:0.25rem;display:inline-block;" href="{html.escape(mailto_spread(contact_email, f'{oai_prefix}:work/<slug>'))}">✉ Report Spread</a></div>
            </li>
            <li data-jar-item="gear">
              <svg class="jar-mini-icon" viewBox="0 0 36 36" aria-hidden="true"><circle cx="18" cy="18" r="13" fill="#F4A261" stroke="#161614" stroke-width="2.6" stroke-dasharray="5 3"/><circle cx="18" cy="18" r="4.5" fill="#FFFFFF" stroke="#161614" stroke-width="2"/></svg>
              <div><strong>Tinker on GitHub</strong><br/>Improve our static builder, procedural species, or standalone Mailroom local agent. <a class="paper-btn" style="margin-top:0.25rem;display:inline-block;" href="{html.escape(repo_url)}" target="_blank" rel="noopener">Open Repo &rarr;</a></div>
            </li>
            <li data-jar-item="coin">
              <svg class="jar-mini-icon" viewBox="0 0 36 36" aria-hidden="true"><circle cx="18" cy="18" r="14" fill="#FFCA3A" stroke="#161614" stroke-width="2.4"/><text x="18" y="23" text-anchor="middle" font-family="monospace" font-size="15" font-weight="700" fill="#161614">$</text></svg>
              <div><strong>Tip / Write the Gardeners</strong><br/>Supports domain renewals, simple static hosting, and emergency band-aids for editors. <a class="paper-btn" style="margin-top:0.25rem;display:inline-block;" href="{html.escape(mailto_note(contact_email))}">✉ Send a Note</a></div>
            </li>
          </ul>
          <p style="margin:0.75rem 0 0;text-align:right;">
            <button type="button" class="paper-btn" data-open-modal="guide">🧭 Guided Submission &amp; Feedback Overlay (Draft) &rarr;</button>
          </p>
        </div>
      </div>
    </dialog>

    <!-- 3. LONG SCROLLABLE NURSERY RECEIPT MODAL (Machines, License & Credits) -->
    <dialog id="modal-receipt" class="cactus-modal" aria-label="Machine, License & Credits Receipt">
      <div class="receipt-wrap">
        <button type="button" class="modal-close-btn" data-close-modal aria-label="Close receipt">✕</button>
        <div class="receipt-zig" aria-hidden="true"></div>
        <div class="receipt-body">
          <div style="text-align:center;">
            <strong>*** CACTUS PRESS NURSERY ***</strong><br/>
            <span>MACHINE, LICENSE &amp; LEGAL RECEIPT</span><br/>
            <span>ZERO-DB STATIC EDITION · OAI ROOTED</span>
          </div>
          <hr class="receipt-rule"/>
          <strong>01. MACHINE &amp; AI READER ENDPOINTS</strong>
          <div class="receipt-row"><span>AI Directory</span><a href="llms.txt">llms.txt</a></div>
          <div class="receipt-row"><span>Full Corpus Text</span><a href="llms-full.txt">llms-full.txt</a></div>
          <div class="receipt-row"><span>Agent Manifest</span><a href=".well-known/agents.json">.well-known/agents.json</a></div>
          <div class="receipt-row"><span>AI Usage Policy</span><a href="ai.txt">ai.txt</a></div>
          <div class="receipt-row"><span>Schema.org Graph</span><a href="catalog.jsonld">catalog.jsonld</a></div>
          <div class="receipt-row"><span>Editorial Board</span><a href="horticulturalists.jsonld">horticulturalists.jsonld</a></div>
          <div class="receipt-row"><span>ResourceSync (CORE)</span><a href="resourcesync/">resourcesync/</a></div>
          <div class="receipt-row"><span>OAI-PMH 2.0 (XML)</span><a href="oai/pmh/">oai/pmh/</a></div>
          <div class="receipt-row"><span>Crawler Welcome</span><a href="robots.txt">robots.txt</a></div>
          <div class="receipt-row"><span>Humans Colophon</span><a href="humans.txt">humans.txt</a></div>
          <code class="receipt-code">GET /api/bleed?oai={oai_prefix}:work/&lt;slug&gt;&amp;level=impaled&amp;reader=ai</code>
          <hr class="receipt-rule"/>
          <strong>02. PULL-BASED SUBSCRIPTION FEEDS</strong>
          <div class="receipt-row"><span>All Works (Atom 1.0)</span><a href="feeds/all.xml">feeds/all.xml</a></div>
          <div class="receipt-row"><span>All Works (JSON 1.1)</span><a href="feeds/all.json">feeds/all.json</a></div>
          <div class="receipt-row"><span>All Stalls (OPML)</span><a href="feeds/cactus.opml">feeds/cactus.opml</a></div>
          <hr class="receipt-rule"/>
          <strong>03. THE CACTUS LICENSE (CC BY 4.0 + RIDER)</strong>
          <div style="font-size:0.72rem;margin-top:0.35rem;">{license_html}</div>
          <hr class="receipt-rule"/>
          <strong>04. COLOPHON &amp; CREDITS</strong>
          <p style="margin:0.35rem 0;">Pressed by humans, read by humans &amp; AIs. Built deterministically from static Schema.org JSON-LD &amp; Markdown in the collective GitHub repository.</p>
          <div style="text-align:center;margin-top:0.8rem;letter-spacing:0.12em;">
            ||||||||||||||||||||||||||||||||||||<br/>
            <span>THANK YOU · MIND THE EDGES</span>
          </div>
        </div>
        <div class="receipt-zig" style="transform:rotate(180deg);" aria-hidden="true"></div>
      </div>
    </dialog>

    <!-- 4. MEMORIAL BOOK-CATALOGUE OF LOST SPECIES MODAL (Sold Out / Domesticated) -->
    <dialog id="modal-memorial" class="cactus-modal" aria-label="Memorial Book-Catalogue of Lost Species">
      <div class="memorial-album-card">
        <button type="button" class="modal-close-btn" data-close-modal aria-label="Close memorial book">✕</button>
        <div class="memorial-album-header">
          <h2>CULTIVARS · MEMORIAL OF LOST SPECIES</h2>
          <p>In loving memory of wild specimens adopted by proper nurseries—Wild Cacti bred thornless in a bow tie, and Wild Vines pruned tidy into a glossy hanging pot with a nice satin ribbon.</p>
          {f'<p style="margin-top:0.45rem;"><button type="button" class="paper-btn" data-open-modal="newspaper" data-news-page="2">What is a Cultivar? Read the Gazette &rarr;</button></p>' if memorial_album_cards else ''}
        </div>
        <div class="memorial-polaroid-grid">
          {"".join(memorial_album_cards) if memorial_album_cards else "<div style='grid-column:1/-1;background:#FAF6EC;color:#161614;border:2.5px solid #161614;box-shadow:5px 5px 0 #161614;padding:1.2rem 1.35rem;font-size:0.9rem;line-height:1.58;'><div style='display:grid;grid-template-columns:minmax(200px,240px) minmax(0,1fr);gap:1.35rem;align-items:center;' class='cultivar-empty-grid'><figure style='margin:0;text-align:center;background:#FFFDF7;color:#161614;border:2px solid #161614;padding:0.75rem 0.7rem;box-shadow:4px 4px 0 #161614;'><svg viewBox='0 0 220 84' width='210' height='80' aria-hidden='true'><polygon points='36,76 58,76 62,58 32,58' fill='#D4845A' stroke='#161614' stroke-width='2.2'/><rect x='40' y='24' width='14' height='34' rx='7' fill='#40916C' stroke='#161614' stroke-width='2.2'/><g stroke='#161614' stroke-width='1.8' stroke-linecap='round'><line x1='40' y1='30' x2='31' y2='26'/><line x1='40' y1='40' x2='30' y2='40'/><line x1='40' y1='50' x2='31' y2='54'/><line x1='54' y1='30' x2='63' y2='26'/><line x1='54' y1='40' x2='64' y2='40'/><line x1='54' y1='50' x2='63' y2='54'/></g><path d='M 80,46 L 122,46' stroke='#161614' stroke-width='2.4' stroke-dasharray='4 3'/><polygon points='122,40 134,46 122,52' fill='#161614'/><text x='104' y='36' text-anchor='middle' font-family='monospace' font-size='8.5' font-weight='700' fill='#2D5A3D'>DOMESTICATED</text><polygon points='154,76 180,76 184,56 150,56' fill='#FAF9F5' stroke='#161614' stroke-width='2.2'/><ellipse cx='167' cy='40' rx='13' ry='17' fill='#95D5B2' stroke='#161614' stroke-width='2.2'/><polygon points='167,56 159,51 159,61' fill='#C81D25' stroke='#161614' stroke-width='1.5'/><polygon points='167,56 175,51 175,61' fill='#C81D25' stroke='#161614' stroke-width='1.5'/><circle cx='167' cy='56' r='2.2' fill='#FFD23F' stroke='#161614' stroke-width='1.4'/><rect x='186' y='24' width='28' height='16' rx='2' fill='#FFF3B0' stroke='#161614' stroke-width='1.8'/><text x='200' y='35' text-anchor='middle' font-family='monospace' font-size='8.5' font-weight='700' fill='#161614'>$$$</text></svg><figcaption style='font-family:var(--font-mono);font-size:0.66rem;color:#3D3A34;margin-top:0.4rem;line-height:1.35;'><strong>Cultivar Conversion</strong><br/>Wild Cactus or Wild Vine &rarr; domesticated behind a paywall.</figcaption></figure><div style='color:#161614;'><h3 style='margin:0 0 0.45rem;font-size:1.05rem;color:#161614;'>What is a Cultivar?</h3><p style='margin:0 0 0.55rem;color:#161614;'>Sometimes a verified wild specimen is later accepted by a &ldquo;proper&rdquo; publisher or nursery: a <strong>Wild Cactus</strong> is grafted, bred thornless, and dressed in a bow tie; a <strong>Wild Vine</strong> is pruned off its rustic stake, tucked into a glossy hanging pot with a nice satin ribbon, and sold as a polite conservatory houseplant.</p><p style='margin:0 0 0.65rem;color:#161614;'>Rather than deleting those works, we press a vintage Polaroid with its species stamp into this Memorial Book alongside a link to the commercial edition.</p><div style='display:flex;justify-content:space-between;align-items:center;gap:0.6rem;flex-wrap:wrap;padding-top:0.55rem;border-top:1.5px dashed #161614;'><span style='font-family:var(--font-mono);font-size:0.74rem;font-weight:700;color:#2D5A3D;'>Status: No species lost yet &mdash; every specimen at the fair is still wild!</span><button type='button' class='paper-btn' data-open-modal='newspaper' data-news-page='2'>Read in the Gazette &rarr;</button></div></div></div></div>"}
        </div>
      </div>
    </dialog>

    <!-- 5. SUBMISSION & FEEDBACK GUIDE OVERLAY (Placeholder Wireframe — To Be Designed) -->
    <dialog id="modal-guide" class="cactus-modal" aria-label="Submission and Feedback Guide Placeholder">
      <div class="guide-placeholder-card">
        <button type="button" class="modal-close-btn" data-close-modal aria-label="Close guide overlay">✕</button>
        <span class="guide-draft-badge">OVERLAY PLACEHOLDER · DESIGN IN PROGRESS</span>
        <h2 style="margin:0 0 0.35rem;">Guided Submission &amp; Feedback Overlay</h2>
        <p style="margin:0;font-size:0.86rem;line-height:1.45;">
          This overlay will walk readers and authors step-by-step through sending content or feedback to
          <code>{html.escape(contact_email)}</code> without native web forms—explaining what to include and
          generating a prefilled Mailroom email.
        </p>
        <div class="guide-wire-steps">
          <div class="guide-wire-box">
            <strong>STEP 1 · PICK INTENT</strong>
            Submit a Work (<code>[WORK]</code>), Curate a Stall (<code>[COLLECTION]</code>), Report a Spread (<code>[SPREAD]</code>), Document a Wild Rejection (<code>[ACCIDENT]</code>), or Rate Thorns (<code>[BLEED]</code>).
          </div>
          <div class="guide-wire-box">
            <strong>STEP 2 · FIELD CHECKLIST</strong>
            Interactive hints &amp; examples for titles, OAI IDs, license consent, and attachments (to be designed next!).
          </div>
          <div class="guide-wire-box">
            <strong>STEP 3 · LAUNCH EMAIL</strong>
            Generates a clean, prefilled <code>mailto:</code> draft ready for both human editors and the Mailroom agent.
          </div>
        </div>
        <div style="display:flex;flex-wrap:wrap;gap:0.45rem;">
          <button type="button" class="paper-btn" data-open-modal="botanical-lab">🧪 Botanical Lab Self-Check</button>
          <a class="paper-btn" href="{html.escape(mailto_work(contact_email, oai_prefix, species='cactus'))}">✉ Wild Cactus [WORK] Draft</a>
          <a class="paper-btn" href="{html.escape(mailto_work(contact_email, oai_prefix, species='vine'))}">✉ Wild Vine [WORK] Draft</a>
          <a class="paper-btn" href="{html.escape(mailto_accident(contact_email, f'{oai_prefix}:work/<slug>'))}">✉ Quick [ACCIDENT] Draft</a>
          <a class="paper-btn" href="{html.escape(mailto_note(contact_email))}">✉ Quick [NOTE] Draft</a>
        </div>
      </div>
    </dialog>

    <!-- 6. SECRET HORIZON BESTIARY EASTER EGG MODAL (Triggered by 3 clicks on horizon creatures) -->
    <dialog id="modal-bestiary-egg" class="cactus-modal" aria-label="Secret Horizon Bestiary — Suggest a Creature">
      <div class="guide-placeholder-card" style="border-style:solid;background:#F3FAFD;">
        <button type="button" class="modal-close-btn" data-close-modal aria-label="Close bestiary secret">✕</button>
        <span class="guide-draft-badge" style="background:#FFD23F;">SECRET EASTER EGG · 3/3 SIGHTINGS</span>
        <h2 style="margin:0 0 0.4rem;">You Woke the Horizon Bestiary!</h2>
        <p style="margin:0 0 0.75rem;font-size:0.88rem;line-height:1.48;">
          Sharp eyes! Most visitors only look at the cacti—you actually poked the creatures drifting across the sea and sky
          three times. Want to smuggle a new monster, cryptid, bird, or strange retro device onto the Cactus Press horizon?
        </p>
        <p style="margin:0 0 0.9rem;font-family:var(--font-mono);font-size:0.74rem;color:var(--sage);">
          Click below to open a prefilled <code>[CREATURE]</code> email to <code>{html.escape(contact_email)}</code>
          with your species idea, habitat, and edginess tier:
        </p>
        <div style="display:flex;flex-wrap:wrap;gap:0.5rem;">
          <a class="paper-btn" style="background:#2D6A4F;color:#FFFFFF;" href="{html.escape(mailto_creature(contact_email))}">✉ Suggest a New Horizon Creature ([CREATURE])</a>
        </div>
      </div>
    </dialog>

    <!-- 7. SECRET VISITOR DRESSING ROOM EASTER EGG MODAL (Hidden — 20 character swaps) -->
    <dialog id="modal-visitor-egg" class="cactus-modal" aria-label="Secret Dressing Room — Suggest a Market Visitor">
      <div class="guide-placeholder-card" style="border-style:solid;background:#FFF9EC;">
        <button type="button" class="modal-close-btn" data-close-modal aria-label="Close visitor secret">✕</button>
        <span class="guide-draft-badge" style="background:#FFD23F;">SECRET DRESSING ROOM</span>
        <h2 style="margin:0 0 0.4rem;">You've Met the Whole Crowd!</h2>
        <p style="margin:0 0 0.75rem;font-size:0.88rem;line-height:1.48;">
          Still looking for a new face (well, back of the head) to browse the Cactus Press stalls?
          You found the hidden dressing room! Pitch us a brand-new visitor character—hat, scarf, antenna, backpack, or whatever belongs by the sea.
        </p>
        <p style="margin:0 0 0.9rem;font-family:var(--font-mono);font-size:0.74rem;color:var(--sage);">
          Click below to open a prefilled <code>[CHARACTER]</code> email to <code>{html.escape(contact_email)}</code>:
        </p>
        <div style="display:flex;flex-wrap:wrap;gap:0.5rem;">
          <a class="paper-btn" style="background:#2D6A4F;color:#FFFFFF;" href="{html.escape(mailto_character(contact_email))}">✉ Suggest a New Visitor Character ([CHARACTER])</a>
        </div>
      </div>
    </dialog>
    """

    basket_svg = """<svg viewBox="0 0 110 92" width="92" height="78" aria-hidden="true">
      <!-- Woven Handle -->
      <path d="M 28,36 Q 55,4 82,36" fill="none" stroke="#161614" stroke-width="7" stroke-linecap="round"/>
      <path d="M 28,36 Q 55,4 82,36" fill="none" stroke="#E0B589" stroke-width="3" stroke-linecap="round"/>
      <!-- Basket Body -->
      <path d="M 14,36 L 96,36 L 84,84 L 26,84 Z" fill="#E0B589" stroke="#161614" stroke-width="4.5" stroke-linejoin="round"/>
      <!-- Woven Crosshatch -->
      <line x1="20" y1="52" x2="90" y2="52" stroke="#161614" stroke-width="2.5"/>
      <line x1="23" y1="68" x2="87" y2="68" stroke="#161614" stroke-width="2.5"/>
      <line x1="38" y1="36" x2="42" y2="84" stroke="#161614" stroke-width="2.5"/>
      <line x1="55" y1="36" x2="55" y2="84" stroke="#161614" stroke-width="2.5"/>
      <line x1="72" y1="36" x2="68" y2="84" stroke="#161614" stroke-width="2.5"/>
      <!-- Rim -->
      <rect x="10" y="30" width="90" height="12" rx="6" fill="#C4623B" stroke="#161614" stroke-width="4"/>
    </svg>"""

    _fair_js_tpl = (Path(__file__).resolve().parent / "assets" / "fair.js").read_text(encoding="utf-8")
    market_js = "<script>\n" + _fair_js_tpl + "\n</script>"

    search_index = []
    for s_id, w_doc in works.items():
        w_md = (WORKS_DIR / s_id / "manuscript.md").read_text(encoding="utf-8") if (WORKS_DIR / s_id / "manuscript.md").exists() else ""
        w_words = len(re.findall(r"\b\w+\b", w_md))
        w_auth = w_doc["author"]["name"] if isinstance(w_doc.get("author"), dict) else ", ".join(a.get("name", "") for a in w_doc.get("author", []))
        w_stalls = [{"id": cs, "name": col["name"]} for cs, col in work_to_collections.get(s_id, [])]
        w_sp = get_species(w_doc)
        search_index.append(
            {
                "id": s_id,
                "oai": w_doc["@id"],
                **w_sp.search_metadata(w_doc),
                "title": w_doc["name"],
                "author": w_auth,
                "description": w_doc.get("description", ""),
                "abstract": w_doc.get("abstract", ""),
                "keywords": w_doc.get("keywords", []),
                "stalls": w_stalls,
                "edginessLevel": (w_doc.get("cactus:edginess") or {}).get("dominantLevel", "scratched"),
                "edginessLabel": (w_doc.get("cactus:edginess") or {}).get("label", ""),
                "edginessScore": (w_doc.get("cactus:edginess") or {}).get("score", 2.0),
                "wordCount": w_words,
                "isCultivar": bool(w_doc.get("cactus:domesticated")),
                "url": f"oai/work/{s_id}/index.html",
                "epubUrl": f"oai/work/{s_id}/{s_id}.epub",
            }
        )
    (SITE_DIR / "search-index.json").write_text(json.dumps(search_index, indent=2) + "\n", encoding="utf-8")

    chars_path = ROOT / "content" / "world" / "characters.json"
    if not chars_path.exists():
        chars_path = ROOT / "content" / "characters.json"
    chars_data = load_json(chars_path).get("characters", []) if chars_path.exists() else []
    species_touch_map = {
        sp_def.key: {str(k): v for k, v in sp_def.touch_prefixes.items()}
        for sp_def in all_species()
    }
    market_js = market_js.replace("__CHARACTERS_JSON__", json.dumps(chars_data))
    market_js = market_js.replace("__SPECIES_TOUCH_PREFIXES_JSON__", json.dumps(species_touch_map))
    market_js = market_js.replace("__CONTACT_EMAIL__", contact_email)

    index_body = f"""
    {sun_svg}
    {landscape_svg}
    <div id="stall-cover-top" class="stall-cover-top" style="--stall-accent:{first_accent};">
      <div class="stall-cover-plaque">
        <a class="shop-name-link" href="manifesto/index.html" data-open-modal="newspaper" data-news-page="0" title="Open The Cactus Gazette (About &amp; Manifesto)">CACTUS PRESS</a>
        <span id="stall-cover-sub" class="stall-cover-sub">{first_sub_html}</span>
      </div>
    </div>

    <div class="stall-stage">
      <div class="pillar-signs-left" aria-label="Botanical Lab and welcome signs">
        <a class="signpost-greenhouse" href="greenhouse/index.html" data-open-modal="botanical-lab">&larr; BOTANICAL LAB</a>
        <a class="welcome-stall-sign" href="llms.txt" data-open-modal="receipt" title="Human &amp; AI readers welcome — open Machine &amp; License Receipt">AI &amp; HUMAN WELCOME</a>
      </div>
      <div class="pillar-signs-right" aria-label="Market map and catalogue">
        <button type="button" class="pole-map-btn" data-open-modal="map" aria-label="Open bird's-eye market map of all stalls">
          <svg viewBox="0 0 64 46" width="54" height="38" aria-hidden="true">
            <rect x="2" y="2" width="60" height="42" rx="3" fill="#EADBB4" stroke="#161614" stroke-width="2.5"/>
            <line x1="2" y1="23" x2="62" y2="23" stroke="#C49A6C" stroke-width="6"/>
            <rect x="7" y="7" width="22" height="10" fill="#2D6A4F" stroke="#161614" stroke-width="1.8"/>
            <rect x="35" y="7" width="22" height="10" fill="#E76F51" stroke="#161614" stroke-width="1.8"/>
            <rect x="7" y="29" width="22" height="10" fill="#F4A261" stroke="#161614" stroke-width="1.8"/>
            <rect x="35" y="29" width="22" height="10" fill="#457B9D" stroke="#161614" stroke-width="1.8"/>
          </svg>
          <span>MAP</span>
        </button>
        <button type="button" class="pole-map-btn" data-open-modal="catalogue" aria-label="Search all cacti in the Attractions Catalogue" style="margin-top:0.35rem;background:#FFFFFF;flex-direction:row;gap:0.28rem;padding:0.28rem 0.45rem;">
          <svg viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" style="display:block;flex-shrink:0;">
            <circle cx="10.5" cy="10.5" r="6.5" fill="#E3F4FF" stroke="#161614" stroke-width="2.5"/>
            <line x1="15.5" y1="15.5" x2="21.5" y2="21.5" stroke="#161614" stroke-width="2.8" stroke-linecap="round"/>
          </svg>
          <span>FIND</span>
        </button>
        <button type="button" class="pole-cactopedia-poster" data-open-modal="cactopedia" title="Wild Species Extravaganza! Wild Cacti, Wild Vines, Glossary &amp; Q&amp;A" aria-label="Open Wild Species Extravaganza promotional poster">
          <span class="poster-kicker">EXTRAVAGANZA!</span>
          <svg viewBox="0 0 44 38" width="38" height="32" aria-hidden="true">
            <rect x="17" y="10" width="10" height="22" rx="5" fill="#2D6A4F" stroke="#161614" stroke-width="2.2"/>
            <path d="M 17,22 L 10,22 L 10,15" fill="none" stroke="#161614" stroke-width="2.6" stroke-linecap="round"/>
            <path d="M 27,20 L 34,20 L 34,13" fill="none" stroke="#161614" stroke-width="2.6" stroke-linecap="round"/>
            <circle cx="22" cy="8" r="4.5" fill="#FFD23F" stroke="#161614" stroke-width="1.8"/>
            <line x1="6" y1="33" x2="38" y2="33" stroke="#161614" stroke-width="2.2"/>
          </svg>
          <span class="poster-title">WILD</span>
          <span class="poster-sub">SPECIES &amp; Q&amp;A</span>
        </button>
      </div>
      {''.join(stalls_html)}
    </div>

    <div id="market-walker" class="market-walker" aria-live="polite">
      <div id="walker-bubble" class="walker-bubble"></div>
      <div id="walker-avatar" class="walker-avatar" role="button" tabindex="0"></div>
    </div>

    <aside class="left-props-dock" aria-label="Tip Jar and Cultivars Memorial Book">
      {tip_jar_link_html}
      {cultivars_book_html}
    </aside>

    <aside class="basket-dock" aria-label="Reading basket">
      <div id="basket-drawer" class="basket-drawer">
        <h3>
          <span>Your Cactus Basket</span>
          <span style="display:inline-flex;gap:0.3rem;">
            <button type="button" id="basket-clear" class="basket-remove">Clear</button>
            <button type="button" id="basket-close" class="basket-remove" aria-label="Close basket">✕</button>
          </span>
        </h3>
        <ul id="basket-list" class="basket-list"></ul>
        <div id="basket-gift-box" class="basket-gift-box">
          <label class="basket-gift-toggle">
            <input type="checkbox" id="basket-gift-flag"/>
            <span>Wrap as a gift</span>
          </label>
          <input type="text" id="basket-gift-from" class="basket-gift-from" placeholder="Your name (optional)"/>
        </div>
        <div class="basket-footer">
          <button type="button" id="basket-download-all" class="basket-download-all" disabled>Download all EPUBs</button>
          <div id="basket-gift-actions" class="basket-gift-actions">
            <button type="button" id="basket-send-gift" class="basket-gift-btn" disabled>Send Gift Email</button>
            <a id="basket-preview-gift" class="basket-gift-preview" href="gift/index.html" target="_blank" rel="noopener">Preview Gift Box</a>
          </div>
        </div>
        <div id="basket-thanks" class="basket-thanks" role="status">
          <strong>Thank you for shopping at Cactus Press!</strong>
          Mind the edges—and come back to let us know how they are growing! Rate their thorns or tell us where you transplant them.
        </div>
      </div>
      <button type="button" id="basket-trigger" class="basket-trigger" aria-expanded="false" title="Drop cacti here or click to open basket">
        {basket_svg}
        <span id="basket-count" class="basket-badge">0</span>
      </button>
      <span class="basket-hint">Drag here to take home</span>
    </aside>
    {modals_html}
    {market_js}
    """

    bottom_bar = """  <footer class="market-bottom-bar" aria-label="Service links and feeds">
    <div class="bottom-service-links">
      <a href="manifesto/index.html" data-open-modal="newspaper" data-news-page="0">About (Gazette)</a>
      <a href="horticulturalists/index.html" data-open-modal="newspaper" data-news-page="3">Horticulturalists</a>
      <a href="greenhouse/index.html" data-open-modal="botanical-lab">Botanical Lab</a>
      <a href="cactopedia/index.html" data-open-modal="cactopedia">Wild Species (Q&amp;A)</a>
      <a href="privacy/index.html" data-open-modal="privacy">Zero Cookies &amp; Terms</a>
      <a href="contribute/index.html" data-open-modal="tips">Tip Jar</a>
      <a href="license/index.html" data-open-modal="receipt">Receipt (License &amp; Machines)</a>
      <a href="feeds/all.xml">Atom Feed</a>
      <a href="feeds/all.json">JSON Feed</a>
      <a href="feeds/cactus.opml">OPML</a>
      <a href="#" id="btn-replay-intro" onclick="event.preventDefault();window.openCactusIntro && window.openCactusIntro(true);">Replay Intro</a>
    </div>
  </footer>"""

    # Build production portal intro (Proposal 3: 3-Beat Visual Diorama & Vintage Ticket) -> dist/site/intros/intro-3.html
    intros_src = engine_path("demos", "intros")
    intros_out = SITE_DIR / "intros"
    intro_files_built: list[str] = []
    intro_sources = [
        ("intro-3-botanical-folder.html", "intro-3.html"),
    ]
    if intros_src.is_dir():
        if intros_out.exists():
            shutil.rmtree(intros_out)
        intros_out.mkdir(parents=True, exist_ok=True)
        prod_hook = """<script>
        (() => {
          const origEnter = window.enterFair;
          window.enterFair = () => {
            if (window.parent && window.parent !== window) {
              const sc = document.getElementById('scene');
              if (sc) sc.classList.add('entering');
              setTimeout(() => {
                window.parent.postMessage({ type: 'cactus-intro-done' }, '*');
              }, sc ? 420 : 60);
            } else if (typeof origEnter === 'function') {
              origEnter();
            } else {
              window.location.href = '../index.html';
            }
          };
          document.querySelectorAll('a[href="index.html"], button[onclick*="location.reload"]').forEach(el => el.remove());
        })();
        </script>"""
        for src_name, dst_name in intro_sources:
            sp = intros_src / src_name
            if sp.exists():
                raw_intro = sp.read_text(encoding="utf-8")
                # Strip mockup-only boilerplate at build time (All 3 Proposals, Replay, and top-bar on 1 & 3)
                if dst_name in ("intro-1.html", "intro-3.html"):
                    raw_intro = re.sub(r'<div class="top-bar">.*?</div>\s*</div>', "", raw_intro, count=1, flags=re.S)
                    raw_intro = raw_intro.replace("padding-top: 2.85rem;", "padding-top: 0.55rem;")
                    raw_intro = raw_intro.replace("padding: 3.3rem 0.9rem 1.4rem;", "padding: 1.4rem 0.9rem;")
                else:
                    raw_intro = re.sub(r'<a class="pill-btn" href="index\.html">.*?</a>', "", raw_intro)
                    raw_intro = raw_intro.replace(
                        'justify-content: space-between;',
                        'justify-content: flex-end;',
                        1,
                    )
                raw_intro = re.sub(r'<div id="entered".*?</div>\s*</div>', "", raw_intro, count=1, flags=re.S)
                raw_intro = re.sub(r'<div id="entered"[^>]*>.*?</div>', "", raw_intro, count=1, flags=re.S)
                raw_intro = raw_intro.replace("</body>", f"{prod_hook}\n</body>")
                (intros_out / dst_name).write_text(raw_intro, encoding="utf-8")
                intro_files_built.append(f"intros/{dst_name}")

    intro_overlay_js = ""
    if intro_files_built:
        intro_list_json = json.dumps(intro_files_built)
        intro_overlay_js = f"""<script>
        (() => {{
          const INTROS = {intro_list_json};
          const KEY = 'cactus_intro_seen_v1';
          function dismissIntro() {{
            const fr = document.getElementById('cactus-intro-overlay');
            try {{ sessionStorage.setItem(KEY, '1'); }} catch (_e) {{}}
            if (!fr) return;
            fr.style.opacity = '0';
            setTimeout(() => fr.remove(), 420);
          }}
          window.addEventListener('message', (e) => {{
            if (e && e.data && e.data.type === 'cactus-intro-done') dismissIntro();
          }});
          window.openCactusIntro = (force = false) => {{
            if (document.getElementById('cactus-intro-overlay')) return;
            const qs = new URLSearchParams(window.location.search);
            if (!force) {{
              if (qs.get('nointro') === '1') return;
              if (window.location.hash && window.location.hash.startsWith('#stall-')) return;
              try {{ if (sessionStorage.getItem(KEY) === '1' && qs.get('intro') !== '1') return; }} catch (_e) {{}}
            }}
            const pick = INTROS[Math.floor(Math.random() * INTROS.length)];
            const fr = document.createElement('iframe');
            fr.id = 'cactus-intro-overlay';
            fr.title = 'Welcome to Cactus Press Fair';
            fr.src = pick;
            fr.style.cssText = 'position:fixed;inset:0;width:100vw;height:100dvh;border:0;z-index:9999;background:#FAF6EC;opacity:1;transition:opacity 0.42s ease;';
            document.body.appendChild(fr);
          }};
          window.openCactusIntro(false);
        }})();
        </script>"""

    landing_html = page_shell(
        "Home",
        index_body,
        root_rel="",
        jsonld=catalog_graph,
        show_header=False,
        body_class="market-page",
    ).replace("</body>", f"{bottom_bar}\n{intro_overlay_js}\n</body>")
    (SITE_DIR / "index.html").write_text(landing_html, encoding="utf-8")

