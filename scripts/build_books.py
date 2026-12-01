#!/usr/bin/env python3
"""Zero-dependency Cactus Book Builder (EPUB 3 + Print-Ready A5 Paged HTML/PDF).

Generates:
  - dist/books/<slug>/<slug>.epub        (Valid EPUB 3 with OAI dc:identifier + cover + colophon)
  - dist/books/<slug>/<slug>-print.html  (A5 CSS Paged Media print edition with OAI colophon)
  - dist/books/<slug>/<slug>-print.pdf   (Automatically built if weasyprint is installed)
"""

from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import subprocess
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = ROOT / "cactus.config.json"
WORKS_DIR = ROOT / "content" / "works"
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


def inline_md(text: str) -> str:
    escaped = html.escape(text)
    escaped = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1" style="max-width:100%;height:auto;"/>', escaped)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\$([^$\n]+?)\$", r"<em>\1</em>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    escaped = re.sub(r"\[\^([a-zA-Z0-9_-]+)\]", r'<sup><a href="#fn-\1" id="fnref-\1">\1</a></sup>', escaped)
    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', escaped)
    return escaped


def markdown_to_xhtml(md_text: str) -> str:
    body = strip_frontmatter(md_text)
    out: list[str] = []
    para: list[str] = []
    list_tag = ""
    table_lines: list[str] = []
    footnotes: list[tuple[str, str]] = []

    def flush_para() -> None:
        if para:
            out.append(f"<p>{inline_md(' '.join(para))}</p>")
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
            return
        ths = "".join(f"<th>{inline_md(c)}</th>" for c in rows[0])
        brows = rows[2:] if all(re.match(r"^:?-{2,}:?$", c.replace(" ", "")) for c in rows[1]) else rows[1:]
        trs = "".join("<tr>" + "".join(f"<td>{inline_md(c)}</td>" for c in r) + "</tr>" for r in brows)
        out.append(f'<table border="1" cellspacing="0" cellpadding="4"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table>')

    for raw_line in body.splitlines():
        line = raw_line.strip()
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
        m_fig = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", line)
        if m_fig:
            flush_para(); close_list()
            alt = html.escape(m_fig.group(1))
            src = html.escape(m_fig.group(2))
            cap = f"<figcaption>{alt}</figcaption>" if alt else ""
            out.append(f'<figure><img src="{src}" alt="{alt}" style="max-width:100%;height:auto;"/>{cap}</figure>')
            continue
        m_heading = re.match(r"^(#{1,6})\s+(.+?)(?:\s+\{#([a-z0-9-]+)\})?$", line)
        if m_heading:
            flush_para(); close_list()
            level = len(m_heading.group(1))
            title = inline_md(m_heading.group(2))
            anchor = m_heading.group(3)
            id_attr = f' id="{anchor}"' if anchor else ""
            out.append(f"<h{level}{id_attr}>{title}</h{level}>")
            continue
        if line.startswith("> "):
            flush_para(); close_list()
            out.append(f"<blockquote><p>{inline_md(line[2:])}</p></blockquote>")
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
            out.append(f"<li>{inline_md(m_ol.group(1) if m_ol else m_ul.group(1))}</li>")
            continue
        para.append(line)

    flush_para(); close_list(); flush_table()
    if footnotes:
        fn_li = "".join(f'<li id="fn-{html.escape(fid)}">{inline_md(ftxt)}</li>' for fid, ftxt in footnotes)
        out.append(f"<hr/><h3>Notes &amp; References</h3><ol>{fn_li}</ol>")
    return "\n    ".join(out)


def author_str(work: dict) -> str:
    author = work.get("author", {})
    if isinstance(author, list):
        return ", ".join(a.get("name", "") for a in author if a.get("name"))
    return author.get("name", "Cactus Collective")


def build_epub(slug: str, work: dict, body_xhtml: str, out_dir: Path, config: dict) -> Path:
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
  </manifest>
  <spine>
    <itemref idref="text"/>
  </spine>
</package>
"""

    nav_xhtml = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="{lang}">
<head><title>Navigation</title></head>
<body>
  <nav epub:type="toc" id="toc">
    <h1>Contents</h1>
    <ol><li><a href="content.xhtml">{title}</a></li></ol>
  </nav>
</body>
</html>
"""

    epub_css = """body { font-family: Georgia, serif; line-height: 1.6; color: #161614; margin: 1.5em; }
h1, h2, h3 { font-family: Georgia, serif; color: #161614; margin-top: 1.4em; }
code { font-family: monospace; background: #E5DEC9; padding: 0.1em 0.3em; }
blockquote { border-left: 3px solid #C81D25; padding-left: 1em; font-style: italic; }
.abstract { margin: 1em 0 1.6em; padding: 0.7em 1em; border-left: 3px solid #2D5A3D; background: #F5F1E6; font-size: 0.92em; }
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

    return epub_path


def build_print_edition(slug: str, work: dict, body_xhtml: str, out_dir: Path, config: dict) -> Path:
    oai = work["@id"]
    title = html.escape(work["name"])
    author = html.escape(author_str(work))
    base_url = config["publisher"]["baseUrl"].rstrip("/")
    resolver_url = f"{base_url}/oai/work/{slug}/"
    rider = html.escape(work.get("cactus:licenseRider", config["license"]["rider"]))
    raw_abstract = str(work.get("abstract") or "").strip()
    if raw_abstract:
        abs_paras = [p.strip() for p in re.split(r"\n\s*\n", raw_abstract) if p.strip()]
        abstract_html = (
            '<section class="abstract"><h2>Abstract</h2>'
            + "".join(f"<p>{html.escape(p)}</p>" for p in abs_paras)
            + "</section>"
        )
    else:
        abstract_html = ""

    print_html = f"""<!DOCTYPE html>
<html lang="{html.escape(work.get('inLanguage', 'en'))}">
<head>
  <meta charset="utf-8"/>
  <title>{title} — Cactus Print Edition</title>
  <style>
    @page {{
      size: 148mm 210mm;
      margin: 18mm 16mm 22mm 20mm;
      @top-left {{ content: "CACTUS PRESS"; font-family: monospace; font-size: 7pt; color: #2D5A3D; }}
      @top-right {{ content: "{html.escape(oai)}"; font-family: monospace; font-size: 7pt; }}
      @bottom-center {{ content: counter(page); font-family: monospace; font-size: 8pt; }}
    }}
    body {{ font-family: Georgia, serif; font-size: 10.5pt; line-height: 1.55; color: #161614; }}
    .title-page {{ page-break-after: always; padding-top: 35mm; }}
    .title-page h1 {{ font-size: 22pt; margin-bottom: 6mm; }}
    .title-page .author {{ font-style: italic; color: #2D5A3D; font-size: 12pt; }}
    .abstract {{ margin: 0 0 8mm; padding: 4mm 5mm; border-left: 2pt solid #2D5A3D; background: #F5F1E6; font-size: 9.5pt; }}
    .abstract h2 {{ font-family: monospace; font-size: 8pt; text-transform: uppercase; letter-spacing: 0.08em; margin: 0 0 2mm; color: #2D5A3D; }}
    .colophon {{ page-break-before: always; border-top: 1.5pt solid #161614; padding-top: 6mm; font-size: 8.5pt; }}
    code {{ font-family: monospace; font-size: 8.5pt; }}
  </style>
</head>
<body>
  <section class="title-page">
    <p style="font-family:monospace;color:#C81D25;font-size:8pt;">HANDLE WITH CAUTION</p>
    <h1>{title}</h1>
    <p class="author">{author}</p>
    <p style="margin-top:40mm;font-family:monospace;font-size:8pt;">CACTUS PRESS · {html.escape(oai)}</p>
  </section>
  <main>
    {abstract_html}
    {body_xhtml}
  </main>
  <footer class="colophon">
    <p><strong>Cactus Press Print Edition (A5 Trim)</strong></p>
    <p>Canonical OAI: <code>{html.escape(oai)}</code><br/>
    Always resolves to: {html.escape(resolver_url)}</p>
    <p>{rider}</p>
    <p>Human &amp; AI readers welcome. Clean machine edition available at {base_url}/oai/work/{slug}/raw.md</p>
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
    work_dir = WORKS_DIR / slug
    work = load_json(work_dir / "work.jsonld")
    md_text = (work_dir / "manuscript.md").read_text(encoding="utf-8")
    body_xhtml = markdown_to_xhtml(md_text)

    out_dir = DIST_BOOKS_DIR / slug
    out_dir.mkdir(parents=True, exist_ok=True)

    epub_path = build_epub(slug, work, body_xhtml, out_dir, config)
    print_path = build_print_edition(slug, work, body_xhtml, out_dir, config)
    print(f"Built books for '{slug}' -> {epub_path.name}, {print_path.name}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Cactus EPUB 3 & Print Edition Builder")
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
