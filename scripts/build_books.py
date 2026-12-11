#!/usr/bin/env python3
"""Zero-dependency Cactus Book Builder (EPUB 3 + Single-Column Linked A5 Print/PDF).

Generates:
  - dist/books/<slug>/<slug>.epub        (Valid EPUB 3 with OAI dc:identifier, TOC, citations, assets & cover)
  - dist/books/<slug>/<slug>-print.html  (Single-column linked A5 CSS Paged Media edition optimized for
                                          small screens & crisp A5 printing, with bespoke cover & TOC)
  - dist/books/<slug>/<slug>-print.pdf   (Automatically built via WeasyPrint when installed, e.g. in CI)
"""

from __future__ import annotations

import argparse
import html
import json
import mimetypes
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from cactus_gen import generate_cactus_group, thorn_level_from_work
from cactus_paths import CONTENT_ROOT as ROOT, engine_path
from generators.cuttings import render_cutting_svg
from generators.vines import generate_trellis_vine_group

CONFIG_PATH = ROOT / "cactus.config.json"
TOKENS_PATH = engine_path("design", "brand-tokens.json")
WORKS_DIR = ROOT / "content" / "works"
COLLECTIONS_DIR = ROOT / "content" / "collections"
DIST_COVERS_DIR = ROOT / "dist" / "covers"
DIST_BOOKS_DIR = ROOT / "dist" / "books"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def strip_frontmatter(md_text: str) -> str:
    if md_text.startswith("---\n"):
        end = md_text.find("\n---\n", 4)
        if end != -1:
            return md_text[end + 5 :].lstrip()
    return md_text


def _unquote_yaml(val: str) -> str:
    s = val.strip()
    if len(s) >= 2 and ((s[0] == '"' and s[-1] == '"') or (s[0] == "'" and s[-1] == "'")):
        return s[1:-1]
    return s


def parse_csl_yaml_references(yaml_block: str) -> list[dict]:
    """Zero-dependency parser for Pandoc/Zettlr CSL-YAML `references:` blocks."""
    refs: list[dict] = []
    cur: dict | None = None
    in_author = False
    in_issued = False
    cur_author: dict | None = None

    for raw in yaml_block.splitlines():
        s = raw.strip()
        if not s or s.startswith("#") or s == "references:":
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        m_id = re.match(r"^-\s+id:\s*(.+)$", s)
        if m_id and indent <= 2:
            if cur_author and cur is not None:
                cur.setdefault("author", []).append(cur_author)
                cur_author = None
            if cur is not None:
                refs.append(cur)
            cur = {"id": _unquote_yaml(m_id.group(1)), "author": []}
            in_author = False
            in_issued = False
            continue
        if cur is None:
            continue
        if re.match(r"^author:\s*$", s):
            in_author = True
            in_issued = False
            continue
        if re.match(r"^(issued|accessed):\s*$", s):
            if cur_author:
                cur["author"].append(cur_author)
                cur_author = None
            in_author = False
            in_issued = s.startswith("issued")
            continue
        if in_author:
            m_a_item = re.match(r"^-\s+(family|given|literal):\s*(.+)$", s)
            if m_a_item:
                if cur_author:
                    cur["author"].append(cur_author)
                cur_author = {m_a_item.group(1): _unquote_yaml(m_a_item.group(2))}
                continue
            m_a_kv = re.match(r"^(family|given|literal):\s*(.+)$", s)
            if m_a_kv and cur_author is not None:
                cur_author[m_a_kv.group(1)] = _unquote_yaml(m_a_kv.group(2))
                continue
            if cur_author:
                cur["author"].append(cur_author)
                cur_author = None
            in_author = False
        if in_issued:
            m_yr = re.match(r"^year:\s*([0-9]{4})", s)
            if m_yr:
                cur["year"] = m_yr.group(1)
                continue
            if re.match(r"^(month|day):\s*", s):
                continue
            in_issued = False
        m_kv = re.match(r"^([A-Za-z0-9_-]+):\s*(.+)$", s)
        if m_kv:
            k, v = m_kv.group(1), _unquote_yaml(m_kv.group(2))
            cur[k] = v

    if cur_author and cur is not None:
        cur.setdefault("author", []).append(cur_author)
    if cur is not None:
        refs.append(cur)
    return refs


def format_csl_short_label(ref: dict) -> str:
    authors = ref.get("author") or []
    names = []
    for a in authors:
        if a.get("family"):
            names.append(a["family"])
        elif a.get("literal"):
            lit = a["literal"]
            names.append(lit if len(lit) <= 28 else lit.split()[0] + " et al.")
    if not names:
        who = ref.get("id", "Ref")
    elif len(names) == 1:
        who = names[0]
    elif len(names) == 2:
        who = f"{names[0]} &amp; {names[1]}"
    else:
        who = f"{names[0]} et al."
    yr = ref.get("year") or ""
    return f"{html.escape(who) if '&amp;' not in who else who}{', ' + html.escape(yr) if yr else ''}"


def format_csl_entry_xhtml(ref: dict, has_backlink: bool = False) -> str:
    authors = ref.get("author") or []
    a_parts = []
    for a in authors:
        if a.get("family"):
            fam = html.escape(a["family"])
            giv = html.escape(a.get("given", ""))
            a_parts.append(f"{fam}, {giv}" if giv else fam)
        elif a.get("literal"):
            a_parts.append(html.escape(a["literal"]))
    if len(a_parts) > 1:
        a_str = ", ".join(a_parts[:-1]) + ", &amp; " + a_parts[-1]
    elif a_parts:
        a_str = a_parts[0]
    else:
        a_str = ""
    yr = f" ({html.escape(ref['year'])})." if ref.get("year") else ""
    title = html.escape(ref.get("title", ""))
    container = html.escape(ref.get("container-title") or ref.get("collection-title") or "")
    vol = html.escape(str(ref.get("volume", "")))
    iss = html.escape(str(ref.get("issue", "")))
    page = html.escape(str(ref.get("page", "")))
    pub = html.escape(ref.get("publisher", ""))
    place = html.escape(ref.get("publisher-place", ""))
    parts = []
    if a_str or yr:
        parts.append(f"{a_str}{yr}".strip())
    if title:
        parts.append(f"<em>{title}</em>." if not container else f"{title}.")
    if container:
        c_str = f"<em>{container}</em>"
        if vol:
            c_str += f", {vol}" + (f"({iss})" if iss else "")
        if page:
            c_str += f", {page}"
        parts.append(c_str + ".")
    elif pub:
        parts.append((f"{place}: " if place else "") + f"{pub}.")
    if ref.get("DOI"):
        doi = str(ref["DOI"]).strip()
        doi_url = doi if doi.startswith("http") else f"https://doi.org/{doi}"
        parts.append(f'<a href="{html.escape(doi_url)}">{html.escape(doi_url)}</a>')
    elif ref.get("URL"):
        url = str(ref["URL"]).strip()
        parts.append(f'<a href="{html.escape(url)}">{html.escape(url)}</a>')
    rid = html.escape(ref["id"])
    back = f' <a href="#citeref-{rid}" class="backlink" title="Back to citation">&#8593;</a>' if has_backlink else ""
    return f'<li id="ref-{rid}">{" ".join(parts)}{back}</li>'


def inline_md(text: str, refs_by_id: dict | None = None, cited_ids: set[str] | None = None) -> str:
    escaped = html.escape(text)
    escaped = re.sub(
        r"!\[([^\]]*)\]\(([^)]+)\)",
        r'<img src="\2" alt="\1" class="inline-img"/>',
        escaped,
    )
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\$([^$\n]+?)\$", r'<span class="math-inline">\1</span>', escaped)
    escaped = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    escaped = re.sub(
        r"\[\^([a-zA-Z0-9_-]+)\]",
        r'<sup class="fn-ref"><a href="#fn-\1" id="fnref-\1">\1</a></sup>',
        escaped,
    )

    def _replace_pandoc_cite(m: re.Match) -> str:
        inner = m.group(1)
        chunks = [c.strip() for c in inner.split(";") if c.strip()]
        rendered: list[str] = []
        for ch in chunks:
            mc = re.match(r"^(.*?)@([A-Za-z0-9_.:-]+)(.*)$", ch)
            if not mc:
                rendered.append(ch)
                continue
            prefix, key, suffix = mc.group(1), mc.group(2), mc.group(3)
            ref = (refs_by_id or {}).get(key)
            label = format_csl_short_label(ref) if ref else html.escape(key)
            id_attr = ""
            if cited_ids is not None and key not in cited_ids:
                cited_ids.add(key)
                id_attr = f' id="citeref-{html.escape(key)}"'
            rendered.append(
                f'{prefix}<a class="cite-link" href="#ref-{html.escape(key)}"{id_attr}>{label}</a>{suffix}'
            )
        return "(" + "; ".join(rendered) + ")"

    escaped = re.sub(r"\[([^\[\]]*@[A-Za-z0-9_.:-][^\[\]]*)\]", _replace_pandoc_cite, escaped)
    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', escaped)
    return escaped


def _plain_heading_text(raw: str) -> str:
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", raw)
    txt = re.sub(r"[*_`]", "", txt)
    return txt.strip()


def parse_manuscript_xhtml(md_text: str) -> tuple[str, list[tuple[int, str, str]], bool, bool]:
    """Convert manuscript Markdown (with CSL-YAML references, Pandoc citations, math, tables,
    code blocks, figures, and footnotes) into well-formed XHTML plus TOC metadata.

    Returns: (body_xhtml, toc_items[(level, anchor, plain_title)], has_refs, has_footnotes)
    """
    body = strip_frontmatter(md_text)
    csl_refs: list[dict] = []

    def _extract_refs_block(m: re.Match) -> str:
        csl_refs.extend(parse_csl_yaml_references(m.group(1)))
        return "\n<!--CACTUS_REFS_BLOCK-->\n"

    body = re.sub(r"(?ms)^---\s*\n(references:\s*\n.*?)\n---\s*$", _extract_refs_block, body)
    refs_by_id = {r["id"]: r for r in csl_refs if r.get("id")}
    cited_ids: set[str] = set()
    _inl = lambda t: inline_md(t, refs_by_id, cited_ids)

    out: list[str] = []
    para: list[str] = []
    list_tag = ""
    in_code = False
    code_lines: list[str] = []
    in_math = False
    math_lines: list[str] = []
    table_lines: list[str] = []
    footnotes: list[tuple[str, str]] = []
    toc_items: list[tuple[int, str, str]] = []
    auto_sec = 0

    def flush_para() -> None:
        if para:
            out.append(f"<p>{_inl(' '.join(para))}</p>")
            para.clear()

    def close_list() -> None:
        nonlocal list_tag
        if list_tag:
            out.append(f"</{list_tag}>")
            list_tag = ""

    def flush_table() -> None:
        if not table_lines:
            return
        rows = [[c.strip() for c in ln.strip().strip("|").split("|")] for ln in table_lines]
        table_lines.clear()
        if len(rows) < 2:
            for r in rows:
                out.append(f"<p>{_inl(' | '.join(r))}</p>")
            return
        ths = "".join(f"<th>{_inl(c)}</th>" for c in rows[0])
        brows = rows[2:] if all(re.match(r"^:?-{2,}:?$", c.replace(" ", "")) for c in rows[1]) else rows[1:]
        trs = "".join("<tr>" + "".join(f"<td>{_inl(c)}</td>" for c in r) + "</tr>" for r in brows)
        out.append(f'<table class="data-table"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>')

    for raw_line in body.splitlines():
        line = raw_line.strip()
        if line == "<!--CACTUS_REFS_BLOCK-->":
            flush_para(); close_list(); flush_table()
            out.append("<!--CACTUS_REFS_BLOCK-->")
            continue
        if line.startswith("```"):
            flush_para(); close_list(); flush_table()
            if in_code:
                out.append(f'<pre class="code-block"><code>{html.escape(chr(10).join(code_lines))}</code></pre>')
                code_lines.clear()
                in_code = False
            else:
                in_code = True
            continue
        if in_code:
            code_lines.append(raw_line)
            continue

        if line == "$$":
            flush_para(); close_list(); flush_table()
            if in_math:
                out.append(f'<div class="math-block">{html.escape(chr(10).join(math_lines))}</div>')
                math_lines.clear()
                in_math = False
            else:
                in_math = True
            continue
        if in_math:
            math_lines.append(raw_line)
            continue

        if not line:
            flush_para(); close_list(); flush_table()
            continue

        m_fn = re.match(r"^\[\^([a-zA-Z0-9_-]+)\]:\s*(.+)$", line)
        if m_fn:
            flush_para(); close_list(); flush_table()
            footnotes.append((m_fn.group(1), m_fn.group(2)))
            continue

        if line.startswith("|") and line.endswith("|") and line.count("|") >= 2:
            flush_para(); close_list()
            table_lines.append(line)
            continue
        if table_lines:
            flush_table()

        if line in ("---", "***", "___"):
            flush_para(); close_list()
            out.append('<hr class="section-rule"/>')
            continue

        m_fig = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", line)
        if m_fig:
            flush_para(); close_list()
            alt = html.escape(m_fig.group(1))
            src = html.escape(m_fig.group(2))
            cap = f"<figcaption>{alt}</figcaption>" if alt else ""
            out.append(f'<figure class="manuscript-figure"><img src="{src}" alt="{alt}"/>{cap}</figure>')
            continue

        m_heading = re.match(r"^(#{1,6})\s+(.+?)(?:\s+\{#([a-z0-9-]+)\})?$", line)
        if m_heading:
            flush_para(); close_list()
            level = len(m_heading.group(1))
            raw_title = m_heading.group(2).strip()
            anchor = m_heading.group(3)
            if not anchor and level >= 2:
                auto_sec += 1
                anchor = f"sec-{auto_sec}"
            id_attr = f' id="{anchor}"' if anchor else ""
            if anchor and 2 <= level <= 3:
                toc_items.append((level, anchor, _plain_heading_text(raw_title)))
            out.append(f"<h{level}{id_attr}>{_inl(raw_title)}</h{level}>")
            continue

        if line.startswith("> "):
            flush_para(); close_list()
            out.append(f"<blockquote><p>{_inl(line[2:])}</p></blockquote>")
            continue

        m_ol = re.match(r"^\d+\.\s+(.+)$", line)
        m_ul = re.match(r"^[-*]\s+(.+)$", line)
        if m_ol or m_ul:
            flush_para()
            want = "ol" if m_ol else "ul"
            if list_tag != want:
                close_list()
                out.append(f"<{want}>")
                list_tag = want
            out.append(f"<li>{_inl(m_ol.group(1) if m_ol else m_ul.group(1))}</li>")
            continue

        para.append(line)

    flush_para(); close_list(); flush_table()

    has_refs = bool(csl_refs)
    if csl_refs:
        refs_html = (
            '<section id="sec-references" class="references-section">'
            '<ol class="refs-list">'
            + "".join(format_csl_entry_xhtml(r, has_backlink=(r["id"] in cited_ids)) for r in csl_refs)
            + "</ol></section>"
        )
        if "<!--CACTUS_REFS_BLOCK-->" in out:
            out = [refs_html if chunk == "<!--CACTUS_REFS_BLOCK-->" else chunk for chunk in out]
        else:
            out.append('<h2 id="sec-references-h">References</h2>' + refs_html)
            toc_items.append((2, "sec-references-h", "References"))

    has_footnotes = bool(footnotes)
    if footnotes:
        fn_li = "".join(
            f'<li id="fn-{html.escape(fid)}">{_inl(ftxt)} '
            f'<a href="#fnref-{html.escape(fid)}" class="backlink" title="Back to text">&#8593;</a></li>'
            for fid, ftxt in footnotes
        )
        out.append(
            '<section id="sec-footnotes" class="footnotes-section">'
            '<h2 id="sec-footnotes-h">Notes &amp; Footnotes</h2>'
            f'<ol class="footnotes-list">{fn_li}</ol></section>'
        )
        toc_items.append((2, "sec-footnotes-h", "Notes & Footnotes"))

    return "\n    ".join(out), toc_items, has_refs, has_footnotes


def markdown_to_xhtml(md_text: str) -> str:
    """Backward-compatible helper returning only the XHTML body."""
    body_xhtml, _, _, _ = parse_manuscript_xhtml(md_text)
    return body_xhtml


def author_items_of(work: dict) -> list[dict]:
    raw = work.get("author")
    if isinstance(raw, list):
        return [a for a in raw if isinstance(a, dict) and a.get("name")]
    if isinstance(raw, dict) and raw.get("name"):
        return [raw]
    return [{"name": "Cactus Collective"}]


def author_str(work: dict) -> str:
    return ", ".join(a["name"] for a in author_items_of(work))


def author_html_linked(work: dict) -> str:
    parts: list[str] = []
    for a in author_items_of(work):
        nm = html.escape(a["name"])
        sa = a.get("sameAs") or a.get("@id") or ""
        if isinstance(sa, list):
            sa = sa[0] if sa else ""
        sa = str(sa).strip()
        if "orcid.org/" in sa.lower():
            parts.append(
                f'{nm} <a class="orcid-pill" href="{html.escape(sa)}">iD</a>'
            )
        elif sa.startswith("http://") or sa.startswith("https://"):
            parts.append(f'<a class="author-link" href="{html.escape(sa)}">{nm}</a>')
        else:
            parts.append(nm)
    return ", ".join(parts)


def find_work_stalls(slug: str, oai: str) -> list[tuple[str, str]]:
    """Return [(collection_slug, collection_name)] for stalls containing this work."""
    stalls: list[tuple[str, str]] = []
    if not COLLECTIONS_DIR.exists():
        return stalls
    for p in sorted(COLLECTIONS_DIR.glob("*.jsonld")):
        try:
            col = load_json(p)
        except Exception:
            continue
        has_parts = col.get("hasPart") or []
        matched = False
        for part in has_parts:
            pid = part.get("@id") if isinstance(part, dict) else str(part)
            if pid == oai or pid.endswith(f"/{slug}") or pid == slug:
                matched = True
                break
        if matched:
            stalls.append((p.stem, col.get("name", p.stem)))
    return stalls


def render_vine_trail_xhtml(work: dict) -> str:
    """Render a clean XHTML Trail of Cuttings section for Wild Vine editions (EPUB 3 & A5 PDF)."""
    if str(work.get("cactus:speciesType") or "cactus").strip().lower() != "vine":
        return ""
    trail = work.get("cactus:vineTrail")
    if not isinstance(trail, list) or not trail:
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


def build_epub(
    slug: str,
    work: dict,
    body_xhtml: str,
    toc_items: list[tuple[int, str, str]],
    work_dir: Path,
    out_dir: Path,
    config: dict,
) -> Path:
    oai = work["@id"]
    title = html.escape(work["name"])
    author = html.escape(author_str(work))
    lang = html.escape(work.get("inLanguage", "en"))
    pub_date = html.escape(work.get("datePublished", "2026-01-01"))
    base_url = config["publisher"]["baseUrl"].rstrip("/")
    resolver_url = f"{base_url}/oai/work/{slug}/"
    rider = html.escape(work.get("cactus:licenseRider", config["license"]["rider"]))

    cover_src = DIST_COVERS_DIR / slug / "cover-web.svg"
    has_cover = cover_src.exists()

    cover_manifest = (
        '<item id="cover-img" href="cover.svg" media-type="image/svg+xml" properties="cover-image"/>'
        if has_cover
        else ""
    )

    # Collect manuscript assets (figures) so EPUB readers display them cleanly
    asset_files: list[tuple[str, Path, str]] = []
    assets_dir = work_dir / "assets"
    if assets_dir.exists():
        for idx, af in enumerate(sorted(assets_dir.iterdir()), start=1):
            if af.is_file() and not af.name.startswith("."):
                mtype = mimetypes.guess_type(af.name)[0] or "application/octet-stream"
                asset_files.append((f"asset-{idx}", af, mtype))
    assets_manifest = "\n    ".join(
        f'<item id="{aid}" href="assets/{html.escape(af.name)}" media-type="{html.escape(mtype)}"/>'
        for aid, af, mtype in asset_files
    )

    content_opf = f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="oai-id">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="oai-id">{html.escape(oai)}</dc:identifier>
    <dc:title>{title}</dc:title>
    <dc:creator>{author}</dc:creator>
    <dc:language>{lang}</dc:language>
    <dc:publisher>Cactus Press</dc:publisher>
    <dc:date>{pub_date}</dc:date>
    <dc:description>{html.escape(work.get('abstract') or work.get('description', ''))}</dc:description>
    <dc:rights>{html.escape(work.get('license', config['license']['url']))} — {rider}</dc:rights>
    <dc:source>{html.escape(resolver_url)}</dc:source>
    <meta property="dcterms:modified">{pub_date}T00:00:00Z</meta>
  </metadata>
  <manifest>
    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
    <item id="style" href="style.css" media-type="text/css"/>
    <item id="text" href="content.xhtml" media-type="application/xhtml+xml"/>
    {cover_manifest}
    {assets_manifest}
  </manifest>
  <spine>
    <itemref idref="text"/>
  </spine>
</package>
"""

    nav_links = "".join(
        f'<li><a href="content.xhtml#{html.escape(anc)}">{html.escape(txt)}</a></li>'
        for _lvl, anc, txt in toc_items
    )
    nav_list = nav_links or f'<li><a href="content.xhtml">{title}</a></li>'

    nav_xhtml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{lang}">
<head><title>Navigation</title></head>
<body>
  <nav epub:type="toc" id="toc">
    <h1>Contents</h1>
    <ol>{nav_list}</ol>
  </nav>
</body>
</html>
"""

    epub_css = """body { font-family: Georgia, serif; line-height: 1.62; color: #161614; margin: 1.4em; }
h1, h2, h3, h4 { font-family: Georgia, serif; color: #161614; margin-top: 1.4em; }
a { color: #23533A; text-decoration: underline; }
code { font-family: monospace; background: #F0ECE0; padding: 0.1em 0.3em; font-size: 0.9em; }
pre.code-block { background: #F5F1E6; padding: 0.8em; overflow-x: auto; font-size: 0.85em; border-left: 3px solid #161614; }
blockquote { border-left: 3px solid #C81D25; padding-left: 1em; font-style: italic; margin: 1.1em 0; }
figure.manuscript-figure { margin: 1.3em 0; text-align: center; }
figure.manuscript-figure img { max-width: 100%; height: auto; }
figcaption { font-size: 0.85em; color: #4A4842; margin-top: 0.4em; }
table.data-table { width: 100%; border-collapse: collapse; font-size: 0.88em; margin: 1.2em 0; }
table.data-table th, table.data-table td { border: 1px solid #C8C1B0; padding: 0.35em 0.5em; text-align: left; }
table.data-table th { background: #F5F1E6; }
.abstract { margin: 1em 0 1.6em; padding: 0.75em 1em; border-left: 3px solid #2D5A3D; background: #F5F1E6; font-size: 0.92em; }
.refs-list { padding-left: 1.4em; font-size: 0.9em; }
.refs-list li { margin-bottom: 0.5em; }
.backlink { text-decoration: none; font-family: monospace; }
.colophon { margin-top: 3em; padding-top: 1em; border-top: 2px solid #161614; font-size: 0.85em; }
"""

    raw_abstract = str(work.get("abstract") or "").strip()
    if raw_abstract:
        abs_paras = [p.strip() for p in re.split(r"\n\s*\n", raw_abstract) if p.strip()]
        abstract_xhtml = (
            '<section class="abstract"><h2>Abstract</h2>'
            + "".join(f"<p>{html.escape(p)}</p>" for p in abs_paras)
            + "</section>"
        )
    else:
        abstract_xhtml = ""

    vine_trail_xhtml = render_vine_trail_xhtml(work)

    content_xhtml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="{lang}">
<head>
  <title>{title}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
  <article>
    {abstract_xhtml}
    {vine_trail_xhtml}
    {body_xhtml}
  </article>
  <footer class="colophon">
    <p><strong>Cactus Press</strong> · Human &amp; AI Readers Welcome</p>
    <p>Canonical OAI: <code>{html.escape(oai)}</code><br/>
    Resolve at: <a href="{html.escape(resolver_url)}">{html.escape(resolver_url)}</a></p>
    <p>{rider}</p>
  </footer>
</body>
</html>
"""

    container_xml = """<?xml version="1.0" encoding="UTF-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles>
    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/>
  </rootfiles>
</container>
"""

    epub_path = out_dir / f"{slug}.epub"
    with zipfile.ZipFile(epub_path, "w") as zf:
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", container_xml, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/content.opf", content_opf, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/nav.xhtml", nav_xhtml, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/style.css", epub_css, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/content.xhtml", content_xhtml, compress_type=zipfile.ZIP_DEFLATED)
        if has_cover:
            zf.writestr("OEBPS/cover.svg", cover_src.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
        for _aid, af, _mtype in asset_files:
            zf.writestr(f"OEBPS/assets/{af.name}", af.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)

    return epub_path


def build_print_edition(
    slug: str,
    work: dict,
    body_xhtml: str,
    toc_items: list[tuple[int, str, str]],
    work_dir: Path,
    out_dir: Path,
    config: dict,
    tokens: dict,
) -> Path:
    """Build a single-column, richly hyperlinked A5 print/PDF edition designed for
    both crisp A5 printing and high readability on small screens (phones & tablets)."""
    oai = work["@id"]
    raw_title = work["name"]
    title = html.escape(raw_title)
    short_running_title = html.escape(raw_title if len(raw_title) <= 44 else raw_title[:41].rstrip() + "…")
    desc = str(work.get("description") or "").strip()
    author_plain = html.escape(author_str(work))
    author_rich = author_html_linked(work)
    pub_date = html.escape(work.get("datePublished", "2026-01-01"))
    pub_year = pub_date[:4]
    lang = html.escape(work.get("inLanguage", "en"))
    base_url = config["publisher"]["baseUrl"].rstrip("/")
    resolver_url = f"{base_url}/oai/work/{slug}/"
    read_url = f"{base_url}/oai/work/{slug}/read.html"
    raw_url = f"{base_url}/oai/work/{slug}/raw.md"
    epub_url = f"{base_url}/oai/work/{slug}/{slug}.epub"
    lic_name = html.escape(config["license"]["name"])
    lic_url = html.escape(work.get("license", config["license"]["url"]))
    rider = html.escape(work.get("cactus:licenseRider", config["license"]["rider"]))

    # Copy manuscript assets alongside the print HTML so WeasyPrint & browsers resolve relative paths
    assets_src = work_dir / "assets"
    if assets_src.exists():
        assets_dst = out_dir / "assets"
        assets_dst.mkdir(parents=True, exist_ok=True)
        for af in assets_src.iterdir():
            if af.is_file() and not af.name.startswith("."):
                shutil.copy2(af, assets_dst / af.name)

    # Procedural botanical emblem (Wild Cactus or Wild Vine trellis — razor-sharp inline vector for WeasyPrint)
    species_type = str(work.get("cactus:speciesType") or "cactus").strip().lower()
    is_vine = species_type == "vine"
    vine_trail_list = work.get("cactus:vineTrail") if isinstance(work.get("cactus:vineTrail"), list) else []
    vine_trail_xhtml = render_vine_trail_xhtml(work)
    edg = work.get("cactus:edginess", {})
    dom = edg.get("dominantLevel", "scratched")
    caution = html.escape(tokens.get("edginessBadges", {}).get(dom, "HANDLE WITH CAUTION"))
    bleed_score = html.escape(str(edg.get("score", "2.0")))
    bleed_label = html.escape(str(edg.get("label", "Prickly")))
    t_level = thorn_level_from_work(work)
    if is_vine:
        cactus_grp, species_name = generate_trellis_vine_group(
            oai,
            trail_count=max(3, len(vine_trail_list)),
            cx=250.0,
            cy=172.0,
            scale=0.62,
            thorn_level=t_level,
        )
        cover_edition_sub = "WILD VINE · ORIGINAL UNPUBLISHED INTRODUCTION"
        cover_scale_name = "Tangle"
    else:
        cactus_grp, species_name = generate_cactus_group(
            oai,
            thorn_level=t_level,
            colors=tokens["colors"],
            cx=250,
            cy=175,
            scale=0.62,
            base="book",
            show_flower=True,
            show_bleed=True,
            show_bandaid=True,
        )
        cover_edition_sub = "WILD NON-DISCIPLINARY EDITION"
        cover_scale_name = "Bleed"

    stalls = find_work_stalls(slug, oai)
    stall_links = ", ".join(
        f'<a href="{html.escape(base_url)}/oai/collection/{html.escape(cs)}/">{html.escape(cn)}</a>'
        for cs, cn in stalls
    ) or "Cactus Press Wild Catalog"
    stall_cover_badge = html.escape(stalls[0][1]) if stalls else "Wild Edition"

    # Abstract section
    raw_abstract = str(work.get("abstract") or "").strip()
    if raw_abstract:
        abs_paras = [p.strip() for p in re.split(r"\n\s*\n", raw_abstract) if p.strip()]
        abstract_html = (
            '<section id="sec-abstract" class="abstract-box">'
            '<div class="kicker">ABSTRACT</div>'
            + "".join(f"<p>{html.escape(p)}</p>" for p in abs_paras)
            + "</section>"
        )
    else:
        abstract_html = ""

    # Keywords
    keywords = [str(k).strip() for k in work.get("keywords", []) if str(k).strip()]
    kw_html = (
        '<div class="meta-row"><span class="meta-label">Keywords</span> '
        + " ".join(f'<span class="kw-pill">{html.escape(k)}</span>' for k in keywords)
        + "</div>"
        if keywords
        else ""
    )

    # Clickable Table of Contents (with CSS Paged Media target-counter page numbers)
    toc_rows: list[str] = []
    if raw_abstract:
        toc_rows.append('<li class="toc-l2"><a href="#sec-abstract">Abstract</a></li>')
    if vine_trail_xhtml:
        toc_rows.append('<li class="toc-l2"><a href="#sec-vine-trail">Trail of Cuttings</a></li>')
    for lvl, anc, txt in toc_items:
        cls = "toc-l2" if lvl <= 2 else "toc-l3"
        toc_rows.append(f'<li class="{cls}"><a href="#{html.escape(anc)}">{html.escape(txt)}</a></li>')
    toc_rows.append('<li class="toc-l2"><a href="#sec-colophon">Colophon &amp; Citation</a></li>')
    toc_html = (
        '<nav id="sec-contents" class="pdf-toc" aria-label="Table of Contents">'
        '<h2 class="toc-heading">Contents</h2>'
        '<ol class="toc-list">'
        + "\n      ".join(toc_rows)
        + "</ol></nav>"
    )

    desc_cover_html = f'<p class="cover-subtitle">{html.escape(desc)}</p>' if desc else ""

    print_html = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <meta name="author" content="{author_plain}"/>
  <meta name="description" content="{html.escape(desc or raw_title)}"/>
  <title>{title} — Cactus Press Edition</title>
  <style>
    /* ========================================================================
       CACTUS PRESS — SINGLE-COLUMN LINKED A5 PDF (SMALL-SCREEN & PRINT READY)
       Trim: A5 (148mm x 210mm) · Generous 11pt serif · Compact side margins
       ======================================================================== */
    @page {{
      size: 148mm 210mm;
      margin: 14.5mm 12.5mm 16mm 12.5mm;
      @top-left {{
        content: "{short_running_title}";
        font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
        font-size: 6.5pt;
        color: #6B675E;
        vertical-align: bottom;
        padding-bottom: 3mm;
      }}
      @top-right {{
        content: "CACTUS PRESS";
        font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
        font-size: 6.5pt;
        font-weight: 700;
        letter-spacing: 0.06em;
        color: #2D5A3D;
        vertical-align: bottom;
        padding-bottom: 3mm;
      }}
      @bottom-left {{
        content: "{html.escape(oai)}";
        font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
        font-size: 6.5pt;
        color: #6B675E;
        vertical-align: top;
        padding-top: 2.5mm;
      }}
      @bottom-right {{
        content: counter(page) " / " counter(pages);
        font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
        font-size: 7pt;
        font-weight: 700;
        color: #161614;
        vertical-align: top;
        padding-top: 2.5mm;
      }}
    }}

    @page cover {{
      size: 148mm 210mm;
      margin: 0;
      background: #FAF6EC;
      @top-left {{ content: none; }}
      @top-right {{ content: none; }}
      @bottom-left {{ content: none; }}
      @bottom-right {{ content: none; }}
    }}

    @page frontmatter {{
      size: 148mm 210mm;
      margin: 14mm 12.5mm 15mm 12.5mm;
      @top-left {{ content: none; }}
      @top-right {{
        content: "SPECIMEN DOSSIER";
        font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
        font-size: 6.5pt;
        letter-spacing: 0.08em;
        color: #2D5A3D;
      }}
      @bottom-left {{
        content: "{html.escape(oai)}";
        font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
        font-size: 6.5pt;
        color: #6B675E;
      }}
      @bottom-right {{
        content: counter(page);
        font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
        font-size: 7pt;
        color: #6B675E;
      }}
    }}

    @page colophon {{
      size: 148mm 210mm;
      margin: 16mm 13mm 16mm 13mm;
      background: #FAF6EC;
      @top-left {{ content: none; }}
      @top-right {{ content: none; }}
      @bottom-left {{ content: none; }}
      @bottom-right {{ content: none; }}
    }}

    * {{ box-sizing: border-box; }}

    html, body {{
      margin: 0;
      padding: 0;
      background: #FFFFFF;
      color: #181815;
      font-family: "Liberation Serif", "DejaVu Serif", Georgia, "Times New Roman", serif;
      font-size: 11pt;
      line-height: 1.56;
    }}

    /* Browser screen preview wrapper (ignored in paged PDF output) */
    @media screen {{
      body {{
        background: #E8E3D5;
        padding: 1.25rem 0.75rem 3rem;
      }}
      .cover-page, .frontmatter-page, main.manuscript-body, .colophon-page {{
        max-width: 148mm;
        margin: 0 auto 1.25rem;
        background: #FFFFFF;
        box-shadow: 0 6px 24px rgba(22, 22, 20, 0.14);
      }}
      .cover-page {{
        min-height: 210mm;
        background: #FAF6EC;
      }}
      .frontmatter-page, main.manuscript-body {{
        padding: 14mm 12.5mm 16mm;
      }}
      .colophon-page {{
        background: #FAF6EC;
        padding: 16mm 13mm;
      }}
    }}

    /* ==================== PAGE 1: BESPOKE COVER ==================== */
    .cover-page {{
      page: cover;
      page-break-after: always;
      width: 148mm;
      height: 210mm;
      background: #FAF6EC;
      padding: 7.5mm;
      position: relative;
      display: flex;
      flex-direction: column;
    }}

    .cover-frame {{
      flex: 1;
      border: 2.2pt solid #161614;
      padding: 2.2mm;
      display: flex;
      flex-direction: column;
    }}

    .cover-inner {{
      flex: 1;
      border: 0.75pt solid #2D5A3D;
      padding: 6.5mm 7mm 6mm;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}

    .cover-top {{
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 4mm;
      border-bottom: 1pt solid #161614;
      padding-bottom: 3.5mm;
    }}

    .cover-brand {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 8.5pt;
      font-weight: 700;
      letter-spacing: 0.12em;
      color: #161614;
      line-height: 1.3;
    }}

    .cover-brand span {{
      display: block;
      font-size: 6.2pt;
      font-weight: 400;
      letter-spacing: 0.08em;
      color: #2D5A3D;
      margin-top: 0.8mm;
    }}

    .cover-stamp {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 6.4pt;
      font-weight: 700;
      letter-spacing: 0.08em;
      color: #C81D25;
      border: 1.3pt solid #C81D25;
      padding: 1.2mm 2.4mm;
      text-transform: uppercase;
      white-space: nowrap;
    }}

    .cover-emblem-box {{
      margin: 4mm auto 3mm;
      width: 100%;
      background: #FFFDF8;
      border: 1.2pt solid #161614;
      padding: 3mm 4mm 2.5mm;
      text-align: center;
    }}

    .cover-emblem-box svg {{
      width: 72mm;
      height: 46mm;
      display: block;
      margin: 0 auto;
    }}

    .cover-species {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 6.6pt;
      color: #3D3A34;
      border-top: 0.6pt dashed #B8B09C;
      margin-top: 2mm;
      padding-top: 1.8mm;
      letter-spacing: 0.04em;
    }}

    .cover-title-block {{
      margin: 2mm 0 auto;
    }}

    .cover-stall {{
      display: inline-block;
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 6.8pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      background: #2D5A3D;
      color: #FAF6EC;
      padding: 1mm 2.4mm;
      margin-bottom: 3mm;
    }}

    .cover-title {{
      font-size: 18.5pt;
      line-height: 1.16;
      font-weight: 700;
      color: #161614;
      margin: 0 0 3mm;
      bookmark-level: none;
    }}

    .cover-subtitle {{
      font-size: 9.6pt;
      line-height: 1.42;
      font-style: italic;
      color: #3D3A34;
      margin: 0 0 4mm;
    }}

    .cover-author {{
      font-size: 10.5pt;
      font-weight: 700;
      color: #2D5A3D;
      margin: 0;
    }}

    .cover-date {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 7.2pt;
      color: #5C584F;
      margin: 1.8mm 0 0;
    }}

    .cover-footer {{
      border-top: 1.2pt solid #161614;
      padding-top: 3mm;
      margin-top: 4mm;
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 6.6pt;
      color: #3D3A34;
      line-height: 1.45;
    }}

    .cover-footer a {{
      color: #161614;
      text-decoration: underline;
    }}

    /* ==================== PAGE 2: FRONTMATTER & TOC ==================== */
    .frontmatter-page {{
      page: frontmatter;
      page-break-after: always;
    }}

    .kicker {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 7pt;
      font-weight: 700;
      letter-spacing: 0.1em;
      color: #2D5A3D;
      text-transform: uppercase;
      margin-bottom: 2mm;
    }}

    .abstract-box {{
      background: #F5F1E6;
      border-left: 2.5pt solid #2D5A3D;
      padding: 4mm 5mm;
      margin: 0 0 5.5mm;
      font-size: 9.6pt;
      line-height: 1.5;
    }}

    .abstract-box p {{
      margin: 0 0 2.5mm;
    }}
    .abstract-box p:last-child {{
      margin-bottom: 0;
    }}

    .meta-panel {{
      border: 0.8pt solid #C8C1B0;
      background: #FFFDF8;
      padding: 3.5mm 4.5mm;
      margin-bottom: 6mm;
      font-size: 8.4pt;
      line-height: 1.48;
    }}

    .meta-row {{
      margin-bottom: 1.8mm;
    }}
    .meta-row:last-child {{
      margin-bottom: 0;
    }}

    .meta-label {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 7pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: #2D5A3D;
      margin-right: 1.5mm;
    }}

    .kw-pill {{
      display: inline-block;
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 6.8pt;
      background: #EFEAD8;
      border: 0.5pt solid #B8B09C;
      padding: 0.4mm 1.8mm;
      margin: 0.5mm 1mm 0.5mm 0;
    }}

    .pdf-toc {{
      margin-top: 2mm;
    }}

    .toc-heading {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 8.5pt;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.1em;
      color: #161614;
      border-bottom: 1.2pt solid #161614;
      padding-bottom: 1.5mm;
      margin: 0 0 3mm;
      bookmark-level: 1;
    }}

    .toc-list {{
      list-style: none;
      margin: 0;
      padding: 0;
    }}

    .toc-list li {{
      margin: 0 0 1.8mm;
      font-size: 9.4pt;
      line-height: 1.36;
    }}

    .toc-list li.toc-l3 {{
      padding-left: 5mm;
      font-size: 8.6pt;
      color: #4A4842;
    }}

    .toc-list a {{
      display: block;
      color: #181815;
      text-decoration: none;
      border-bottom: 0.4pt dotted #C8C1B0;
      padding-bottom: 0.6mm;
    }}

    .toc-list a::after {{
      content: target-counter(attr(href), page);
      float: right;
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 8pt;
      font-weight: 700;
      color: #2D5A3D;
      padding-left: 3mm;
    }}

    /* ==================== BODY: SINGLE-COLUMN SMALL-SCREEN READABLE ==================== */
    main.manuscript-body {{
      counter-reset: none;
    }}

    main.manuscript-body h1 {{
      font-size: 16pt;
      line-height: 1.22;
      margin: 0 0 4.5mm;
      color: #161614;
      border-bottom: 1.2pt solid #161614;
      padding-bottom: 2mm;
      break-after: avoid;
      bookmark-level: 1;
    }}

    main.manuscript-body h2 {{
      font-size: 13pt;
      line-height: 1.26;
      margin: 7.5mm 0 2.8mm;
      color: #161614;
      border-bottom: 0.6pt solid #D2CBB8;
      padding-bottom: 1.2mm;
      break-after: avoid;
      bookmark-level: 2;
    }}

    main.manuscript-body h3 {{
      font-size: 11.4pt;
      line-height: 1.3;
      margin: 5.5mm 0 2mm;
      color: #2D5A3D;
      break-after: avoid;
      bookmark-level: 3;
    }}

    main.manuscript-body h4 {{
      font-size: 10.5pt;
      line-height: 1.32;
      font-style: italic;
      margin: 4mm 0 1.5mm;
      color: #3D3A34;
      break-after: avoid;
      bookmark-level: 4;
    }}

    main.manuscript-body p {{
      margin: 0 0 3.6mm;
      text-align: left;
      orphans: 3;
      widows: 3;
    }}

    main.manuscript-body ul,
    main.manuscript-body ol {{
      margin: 0 0 4mm;
      padding-left: 6mm;
    }}

    main.manuscript-body li {{
      margin-bottom: 1.5mm;
    }}

    a {{
      color: #23533A;
      text-decoration: underline;
      text-underline-offset: 1.5pt;
    }}

    a.cite-link {{
      color: #23533A;
      text-decoration: none;
      border-bottom: 0.6pt dotted #23533A;
    }}

    sup.fn-ref a {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 7.2pt;
      font-weight: 700;
      color: #C81D25;
      text-decoration: none;
      padding: 0 0.6pt;
    }}

    a.backlink {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 8pt;
      color: #2D5A3D;
      text-decoration: none;
      margin-left: 1mm;
    }}

    .orcid-pill {{
      display: inline-block;
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 6.5pt;
      font-weight: 700;
      background: #A6CE39;
      color: #161614;
      border: 0.6pt solid #161614;
      padding: 0.2mm 1.2mm;
      text-decoration: none;
      vertical-align: middle;
    }}

    blockquote {{
      margin: 4.5mm 0;
      padding: 2.8mm 4.5mm;
      border-left: 2.5pt solid #C81D25;
      background: #FAF8F2;
      font-style: italic;
      color: #2C2A25;
      break-inside: avoid;
    }}

    blockquote p:last-child {{
      margin-bottom: 0;
    }}

    code {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 8.6pt;
      background: #F2EEE2;
      padding: 0.3mm 1.2mm;
      word-break: break-word;
    }}

    pre.code-block {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 8pt;
      line-height: 1.45;
      background: #F5F1E6;
      border-left: 2pt solid #161614;
      padding: 3mm 4mm;
      margin: 4mm 0;
      white-space: pre-wrap;
      word-break: break-word;
      break-inside: avoid;
    }}

    pre.code-block code {{
      background: transparent;
      padding: 0;
      font-size: inherit;
    }}

    .math-inline {{
      font-style: italic;
    }}

    .math-block {{
      font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif;
      font-style: italic;
      text-align: center;
      background: #FAF8F2;
      padding: 3mm 4mm;
      margin: 4mm 0;
      break-inside: avoid;
    }}

    figure.manuscript-figure {{
      margin: 5mm 0;
      padding: 3mm;
      border: 0.8pt solid #D2CBB8;
      background: #FFFDF8;
      text-align: center;
      break-inside: avoid;
    }}

    figure.manuscript-figure img,
    img.inline-img {{
      max-width: 100%;
      max-height: 112mm;
      height: auto;
      display: block;
      margin: 0 auto;
    }}

    figure.manuscript-figure figcaption {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 7.4pt;
      line-height: 1.42;
      color: #4A4842;
      margin-top: 2.5mm;
      text-align: left;
    }}

    table.data-table {{
      width: 100%;
      border-collapse: collapse;
      margin: 4.5mm 0;
      font-size: 8.4pt;
      line-height: 1.38;
      break-inside: avoid;
    }}

    table.data-table th,
    table.data-table td {{
      border: 0.6pt solid #B8B09C;
      padding: 1.8mm 2.2mm;
      text-align: left;
      vertical-align: top;
      word-break: break-word;
    }}

    table.data-table th {{
      background: #F5F1E6;
      font-weight: 700;
      color: #161614;
    }}

    table.data-table tbody tr:nth-child(even) {{
      background: #FAF8F3;
    }}

    hr.section-rule {{
      border: none;
      border-top: 0.8pt dashed #B8B09C;
      margin: 6mm 0;
    }}

    /* References & Footnotes */
    .references-section {{
      margin-top: 3mm;
    }}

    ol.refs-list {{
      list-style: none;
      padding-left: 0;
      font-size: 8.8pt;
      line-height: 1.46;
    }}

    ol.refs-list li {{
      padding-left: 5.5mm;
      text-indent: -5.5mm;
      margin-bottom: 2.4mm;
      word-break: break-word;
    }}

    .footnotes-section {{
      margin-top: 6mm;
      padding-top: 2mm;
      border-top: 1pt solid #161614;
    }}

    ol.footnotes-list {{
      font-size: 8.8pt;
      line-height: 1.46;
      padding-left: 5.5mm;
    }}

    ol.footnotes-list li {{
      margin-bottom: 2mm;
    }}

    /* ==================== BACK PAGE: COLOPHON ==================== */
    .colophon-page {{
      page: colophon;
      page-break-before: always;
      font-size: 8.8pt;
      line-height: 1.52;
      color: #2A2823;
    }}

    .colophon-box {{
      border: 1.6pt solid #161614;
      background: #FFFDF8;
      padding: 6mm;
    }}

    .colophon-box h2 {{
      font-family: "Liberation Mono", "DejaVu Sans Mono", monospace;
      font-size: 9pt;
      letter-spacing: 0.1em;
      text-transform: uppercase;
      color: #2D5A3D;
      border-bottom: 1pt solid #161614;
      padding-bottom: 2mm;
      margin: 0 0 4mm;
      bookmark-level: 1;
    }}

    .colophon-box p {{
      margin: 0 0 3mm;
      word-break: break-word;
    }}

    .citation-card {{
      background: #F5F1E6;
      border-left: 2pt solid #2D5A3D;
      padding: 3mm 4mm;
      margin: 3.5mm 0;
      font-size: 8.4pt;
    }}
  </style>
</head>
<body>

  <!-- PAGE 1: BESPOKE CACTUS PRESS COVER -->
  <section class="cover-page" aria-label="Cover">
    <div class="cover-frame">
      <div class="cover-inner">
        <div class="cover-top">
          <div class="cover-brand">
            CACTUS PRESS
            <span>{cover_edition_sub}</span>
          </div>
          <div class="cover-stamp">{caution}</div>
        </div>

        <div class="cover-emblem-box">
          <svg viewBox="0 0 500 320" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Botanical specimen illustration">
            {cactus_grp}
          </svg>
          <div class="cover-species">
            <em>{html.escape(species_name)}</em> &middot; {cover_scale_name} {bleed_score}/4 ({bleed_label})
          </div>
        </div>

        <div class="cover-title-block">
          <div class="cover-stall">{stall_cover_badge}</div>
          <h1 class="cover-title">{title}</h1>
          {desc_cover_html}
          <p class="cover-author">{author_rich}</p>
          <p class="cover-date">Published {pub_date} &middot; Single-Column Linked A5 Edition</p>
        </div>

        <div class="cover-footer">
          <div>Canonical OAI: <a href="{html.escape(resolver_url)}">{html.escape(oai)}</a></div>
          <div>Resolve &amp; Read Online: <a href="{html.escape(resolver_url)}">{html.escape(resolver_url)}</a></div>
          <div>{lic_name} &middot; Human &amp; AI Readers Welcome</div>
        </div>
      </div>
    </div>
  </section>

  <!-- PAGE 2: SPECIMEN DOSSIER, ABSTRACT & CLICKABLE TOC -->
  <section class="frontmatter-page" aria-label="Frontmatter and Table of Contents">
    {abstract_html}
    {vine_trail_xhtml}
    <div class="meta-panel">
      <div class="meta-row"><span class="meta-label">Author(s)</span> {author_rich}</div>
      <div class="meta-row"><span class="meta-label">Stall</span> {stall_links}</div>
      <div class="meta-row"><span class="meta-label">Canonical OAI</span> <code>{html.escape(oai)}</code></div>
      <div class="meta-row"><span class="meta-label">Web Editions</span> <a href="{html.escape(read_url)}">Reading Room</a> &middot; <a href="{html.escape(resolver_url)}">Specimen Sheet</a> &middot; <a href="{html.escape(epub_url)}">EPUB 3</a> &middot; <a href="{html.escape(raw_url)}">raw.md</a></div>
      {kw_html}
    </div>
    {toc_html}
  </section>

  <!-- MAIN SINGLE-COLUMN MANUSCRIPT BODY -->
  <main class="manuscript-body">
    {body_xhtml}
  </main>

  <!-- BACK PAGE: COLOPHON & CITATION -->
  <footer id="sec-colophon" class="colophon-page">
    <div class="colophon-box">
      <h2>Colophon &amp; Citation</h2>
      <p><strong>Cactus Press</strong> &mdash; Single-Column Linked A5 Edition (optimized for mobile screens &amp; A5 print).</p>
      <div class="citation-card">
        <strong>Suggested Citation:</strong><br/>
        {author_plain} ({pub_year}). <em>{title}</em>. Cactus Press. <code>{html.escape(oai)}</code> &middot; <a href="{html.escape(resolver_url)}">{html.escape(resolver_url)}</a>
      </div>
      <p><strong>Canonical OAI:</strong> <code>{html.escape(oai)}</code><br/>
      <strong>Permanent URL:</strong> <a href="{html.escape(resolver_url)}">{html.escape(resolver_url)}</a><br/>
      <strong>Interactive Reading Room:</strong> <a href="{html.escape(read_url)}">{html.escape(read_url)}</a><br/>
      <strong>Machine / AI Markdown Edition:</strong> <a href="{html.escape(raw_url)}">{html.escape(raw_url)}</a></p>
      <p><strong>License:</strong> <a href="{lic_url}">{lic_name}</a><br/>
      {rider}</p>
      <p style="font-family:monospace;font-size:7.4pt;color:#5C584F;margin-top:5mm;">
        Pressed by humans, read by humans &amp; AIs. Zero paywalls. Mind the edges.
      </p>
    </div>
  </footer>

</body>
</html>
"""
    html_path = out_dir / f"{slug}-print.html"
    html_path.write_text(print_html, encoding="utf-8")

    if shutil.which("weasyprint"):
        pdf_path = out_dir / f"{slug}-print.pdf"
        subprocess.run(["weasyprint", str(html_path), str(pdf_path)], check=True)

    return html_path


def build_books_for_work(slug: str) -> None:
    config = load_json(CONFIG_PATH)
    tokens = load_json(TOKENS_PATH)
    work_dir = WORKS_DIR / slug
    work = load_json(work_dir / "work.jsonld")
    md_text = (work_dir / "manuscript.md").read_text(encoding="utf-8")
    body_xhtml, toc_items, _, _ = parse_manuscript_xhtml(md_text)

    out_dir = DIST_BOOKS_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    epub_path = build_epub(slug, work, body_xhtml, toc_items, work_dir, out_dir, config)
    print_path = build_print_edition(slug, work, body_xhtml, toc_items, work_dir, out_dir, config, tokens)
    pdf_path = out_dir / f"{slug}-print.pdf"
    built = [epub_path.name, print_path.name] + ([pdf_path.name] if pdf_path.exists() else [])
    print(f"Built books for '{slug}' -> {', '.join(built)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Cactus EPUB 3 & Single-Column Linked Print/PDF Builder")
    parser.add_argument("slug", nargs="?", help="Work slug")
    parser.add_argument("--all", action="store_true", help="Build books for all works")
    args = parser.parse_args()

    if args.all:
        for p in sorted(WORKS_DIR.iterdir()):
            if p.is_dir() and not p.name.startswith("."):
                build_books_for_work(p.name)
        return 0

    if not args.slug:
        parser.error("Provide a work slug or --all")
    build_books_for_work(args.slug)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
