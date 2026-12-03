#!/usr/bin/env python3
"""Zero-dependency Word (.docx) -> Cactus Markdown + assets/ converter.

Uses only Python 3 stdlib (`zipfile`, `xml.etree.ElementTree`, `re`, `json`).
Extracts:
  - Headings (Title, Heading 1..6) -> Markdown `#` .. `######`
  - Inline formatting (bold, italic, monospace/code, hyperlinks)
  - Bullet & numbered lists
  - Native Word tables -> GFM Markdown pipe tables
  - Native Word footnotes -> `[^1]` references + footnote block
  - Embedded images (`word/media/*`) -> copied into `assets/` and linked as `![Figure N](assets/<file>)`
  - Word math (`m:oMath`) -> extracted text wrapped in `$...$` for verification

Usage:
  python3 scripts/docx_to_cactus.py path/to/paper.docx --slug 2026-0001
  python3 scripts/docx_to_cactus.py path/to/paper.docx --scaffold
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from cactus_paths import CONTENT_ROOT as ROOT
CONFIG_PATH = ROOT / "cactus.config.json"

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}

W = f"{{{NS['w']}}}"
R = f"{{{NS['r']}}}"
A = f"{{{NS['a']}}}"
M = f"{{{NS['m']}}}"


def _read_rels(zf: zipfile.ZipFile) -> dict[str, tuple[str, str]]:
    """Return {rId: (target, type_suffix)} from word/_rels/document.xml.rels."""
    rels: dict[str, tuple[str, str]] = {}
    if "word/_rels/document.xml.rels" not in zf.namelist():
        return rels
    root = ET.fromstring(zf.read("word/_rels/document.xml.rels"))
    for el in root:
        rid = el.attrib.get("Id", "")
        target = el.attrib.get("Target", "")
        rtype = el.attrib.get("Type", "").rsplit("/", 1)[-1]
        if rid:
            rels[rid] = (target, rtype)
    return rels


def _read_style_map(zf: zipfile.ZipFile) -> dict[str, str]:
    """Read word/styles.xml and map styleId -> semantic role ('h1'..'h6', 'title', 'subtitle', 'quote').

    Handles localized Word templates (e.g. Italian Titolo1, French Titre1, German Überschrift1),
    custom named styles using `<w:outlineLvl>`, and `<w:basedOn>` inheritance.
    """
    if "word/styles.xml" not in zf.namelist():
        return {}
    root = ET.fromstring(zf.read("word/styles.xml"))
    raw_info: dict[str, dict[str, str]] = {}
    for st in root.findall(f"{W}style"):
        sid = st.attrib.get(f"{W}styleId", "")
        if not sid:
            continue
        name_el = st.find(f"{W}name")
        name_val = (name_el.attrib.get(f"{W}val", "") if name_el is not None else "").strip().lower()
        based_el = st.find(f"{W}basedOn")
        based_val = based_el.attrib.get(f"{W}val", "") if based_el is not None else ""
        outline_val = ""
        ppr = st.find(f"{W}pPr")
        if ppr is not None:
            ol = ppr.find(f"{W}outlineLvl")
            if ol is not None:
                outline_val = ol.attrib.get(f"{W}val", "")
        raw_info[sid] = {"name": name_val, "basedOn": based_val, "outline": outline_val}

    def _classify_label(lbl: str) -> str:
        low = lbl.strip().lower()
        if not low:
            return ""
        if low in ("title", "titolo", "titre", "titel", "título"):
            return "title"
        if low in ("subtitle", "sottotitolo", "sous-titre", "untertitel", "subtítulo"):
            return "subtitle"
        m = re.match(
            r"^(?:heading|titolo|titre|überschrift|uberschrift|encabezado|título|kop|rubrik|h)[\s_-]*([1-6])$",
            low,
        )
        if m:
            return f"h{m.group(1)}"
        if "quote" in low or "citazione" in low or "citation" in low:
            return "quote"
        return ""

    resolved: dict[str, str] = {}

    def _resolve(sid: str, depth: int = 0) -> str:
        if sid in resolved:
            return resolved[sid]
        if depth > 8 or sid not in raw_info:
            return _classify_label(sid)
        info = raw_info[sid]
        # 1. Explicit outlineLvl (0..5 -> h1..h6) is language-independent
        if info["outline"].isdigit():
            lvl = int(info["outline"])
            if 0 <= lvl <= 5:
                resolved[sid] = f"h{lvl + 1}"
                return resolved[sid]
        # 2. Canonical English <w:name> or styleId
        role = _classify_label(info["name"]) or _classify_label(sid)
        if role:
            resolved[sid] = role
            return role
        # 3. Inherited <w:basedOn>
        if info["basedOn"]:
            role = _resolve(info["basedOn"], depth + 1)
            resolved[sid] = role
            return role
        resolved[sid] = ""
        return ""

    for sid in raw_info:
        _resolve(sid)
    return resolved


def _read_footnotes(zf: zipfile.ZipFile) -> dict[str, str]:
    """Return {'fn:<id>' / 'en:<id>': plain_text} from word/footnotes.xml and word/endnotes.xml."""
    notes: dict[str, str] = {}
    for member, tag_name, prefix in (
        ("word/footnotes.xml", "footnote", "fn"),
        ("word/endnotes.xml", "endnote", "en"),
    ):
        if member not in zf.namelist():
            continue
        root = ET.fromstring(zf.read(member))
        for fn in root.findall(f"{W}{tag_name}"):
            fid = fn.attrib.get(f"{W}id", "")
            ftype = fn.attrib.get(f"{W}type", "")
            if not fid or ftype in ("separator", "continuationSeparator"):
                continue
            texts = [t.text for t in fn.iter(f"{W}t") if t.text]
            joined = re.sub(r"\s+", " ", "".join(texts)).strip()
            if joined:
                notes[f"{prefix}:{fid}"] = joined
    return notes


def _extract_math_text(omath_el: ET.Element) -> str:
    parts = [t.text for t in omath_el.iter(f"{M}t") if t.text]
    return re.sub(r"\s+", " ", "".join(parts)).strip()


def _extract_run_md(
    run: ET.Element,
    rels: dict[str, tuple[str, str]],
    zf: zipfile.ZipFile,
    assets_dir: Path | None,
    extracted_images: list[str],
    used_footnotes: list[str],
    footnotes_map: dict[str, str],
) -> str:
    # Check for embedded images inside drawing/blip
    img_parts: list[str] = []
    for blip in run.iter(f"{A}blip"):
        rid = blip.attrib.get(f"{R}embed", "")
        if rid and rid in rels:
            target, _ = rels[rid]
            zip_member = target if target.startswith("word/") else f"word/{target.lstrip('/')}"
            if zip_member in zf.namelist():
                base_name = Path(zip_member).name
                safe_name = re.sub(r"[^a-zA-Z0-9._-]+", "-", base_name)
                if assets_dir is not None:
                    assets_dir.mkdir(parents=True, exist_ok=True)
                    (assets_dir / safe_name).write_bytes(zf.read(zip_member))
                if safe_name not in extracted_images:
                    extracted_images.append(safe_name)
                img_parts.append(f"\n\n![Figure {len(extracted_images)}](assets/{safe_name})\n\n")

    # Check for footnote & endnote references
    fn_parts: list[str] = []
    for ref_tag, prefix in (("footnoteReference", "fn"), ("endnoteReference", "en")):
        for fn_ref in run.findall(f"{W}{ref_tag}"):
            fid = fn_ref.attrib.get(f"{W}id", "")
            key = f"{prefix}:{fid}"
            if fid and key in footnotes_map:
                if key not in used_footnotes:
                    used_footnotes.append(key)
                idx = used_footnotes.index(key) + 1
                fn_parts.append(f"[^{idx}]")

    # Collect text & tabs/breaks
    chunks: list[str] = []
    for child in run:
        if child.tag == f"{W}t" and child.text:
            chunks.append(child.text)
        elif child.tag == f"{W}tab":
            chunks.append(" ")
        elif child.tag == f"{W}br":
            chunks.append("  \n")
    txt = "".join(chunks)

    if txt:
        rpr = run.find(f"{W}rPr")
        is_bold = False
        is_italic = False
        is_code = False
        if rpr is not None:
            b_el = rpr.find(f"{W}b")
            if b_el is not None and b_el.attrib.get(f"{W}val", "true").lower() not in ("0", "false"):
                is_bold = True
            i_el = rpr.find(f"{W}i")
            if i_el is not None and i_el.attrib.get(f"{W}val", "true").lower() not in ("0", "false"):
                is_italic = True
            rf = rpr.find(f"{W}rFonts")
            if rf is not None:
                font_name = (rf.attrib.get(f"{W}ascii") or rf.attrib.get(f"{W}hAnsi") or "").lower()
                if any(k in font_name for k in ("courier", "consolas", "menlo", "monaco", "mono")):
                    is_code = True

        # Preserve leading/trailing whitespace outside emphasis markers
        lead = re.match(r"^\s*", txt).group(0)
        trail = re.search(r"\s*$", txt).group(0)
        core = txt.strip()
        if core:
            if is_code:
                core = f"`{core}`"
            elif is_bold and is_italic:
                core = f"***{core}***"
            elif is_bold:
                core = f"**{core}**"
            elif is_italic:
                core = f"*{core}*"
            txt = f"{lead}{core}{trail}"

    return "".join(img_parts) + txt + "".join(fn_parts)


def _extract_paragraph_md(
    p: ET.Element,
    rels: dict[str, tuple[str, str]],
    zf: zipfile.ZipFile,
    assets_dir: Path | None,
    extracted_images: list[str],
    used_footnotes: list[str],
    footnotes_map: dict[str, str],
    style_map: dict[str, str] | None = None,
) -> tuple[str, str]:
    """Return `(style_id, markdown_text)` for a `<w:p>` element."""
    style_id = ""
    direct_outline: int | None = None
    is_list = False
    list_ilvl = 0
    ppr = p.find(f"{W}pPr")
    if ppr is not None:
        ps = ppr.find(f"{W}pStyle")
        if ps is not None:
            style_id = ps.attrib.get(f"{W}val", "")
        ol = ppr.find(f"{W}outlineLvl")
        if ol is not None and ol.attrib.get(f"{W}val", "").isdigit():
            lvl = int(ol.attrib["{http://schemas.openxmlformats.org/wordprocessingml/2006/main}val"])
            if 0 <= lvl <= 5:
                direct_outline = lvl + 1
        numpr = ppr.find(f"{W}numPr")
        if numpr is not None:
            is_list = True
            ilvl = numpr.find(f"{W}ilvl")
            if ilvl is not None:
                try:
                    list_ilvl = int(ilvl.attrib.get(f"{W}val", "0"))
                except ValueError:
                    list_ilvl = 0

    parts: list[str] = []
    for child in p:
        if child.tag == f"{W}r":
            parts.append(
                _extract_run_md(child, rels, zf, assets_dir, extracted_images, used_footnotes, footnotes_map)
            )
        elif child.tag == f"{W}hyperlink":
            rid = child.attrib.get(f"{R}id", "")
            anchor = child.attrib.get(f"{W}anchor", "")
            url = rels.get(rid, ("", ""))[0] if rid else (f"#{anchor}" if anchor else "")
            inner = "".join(
                _extract_run_md(r, rels, zf, assets_dir, extracted_images, used_footnotes, footnotes_map)
                for r in child.findall(f"{W}r")
            ).strip()
            if inner and url:
                parts.append(f"[{inner}]({url})")
            elif inner:
                parts.append(inner)
        elif child.tag in (f"{W}fldSimple", f"{W}sdt", f"{W}ins", f"{W}smartTag"):
            # Preserve Word cross-references, Zotero/Mendeley/Word citation fields, and tracked insertions
            for r in child.iter(f"{W}r"):
                parts.append(
                    _extract_run_md(r, rels, zf, assets_dir, extracted_images, used_footnotes, footnotes_map)
                )
        elif child.tag in (f"{M}oMath", f"{M}oMathPara"):
            mtxt = _extract_math_text(child)
            if mtxt:
                if child.tag == f"{M}oMathPara":
                    parts.append(f"\n$$\n{mtxt}\n$$\n")
                else:
                    parts.append(f"${mtxt}$")

    text = "".join(parts).strip()
    if not text:
        return style_id, ""

    role = (style_map or {}).get(style_id, "")
    s_low = style_id.lower()
    if role == "title" or s_low in ("title", "titolo", "titre", "titel"):
        return "title", f"# {text.strip('*')}"
    if role == "subtitle" or s_low in ("subtitle", "sottotitolo", "sous-titre"):
        return "subtitle", f"*{text.strip('*')}*"
    # Word Heading 1 -> ## (section), Heading 2 -> ### (subsection), etc. so `#` stays reserved for paper Title
    if direct_outline is not None:
        md_lvl = min(6, direct_outline + 1)
        return f"h{direct_outline}", f"{'#' * md_lvl} {text.strip('*')}"
    if role.startswith("h") and len(role) == 2 and role[1].isdigit():
        md_lvl = min(6, int(role[1]) + 1)
        return role, f"{'#' * md_lvl} {text.strip('*')}"
    m_head = re.match(
        r"^(?:heading|titolo|titre|überschrift|uberschrift|encabezado|título|kop|rubrik|h)[\s_-]*([1-6])$",
        s_low,
    )
    if m_head:
        lvl = int(m_head.group(1))
        md_lvl = min(6, lvl + 1)
        return f"h{lvl}", f"{'#' * md_lvl} {text.strip('*')}"
    if role == "quote" or "quote" in s_low or "citazione" in s_low:
        return style_id, f"> {text}"
    if is_list or "list" in s_low:
        indent = "  " * min(list_ilvl, 4)
        return style_id, f"{indent}- {text}"
    return style_id, text


def _extract_table_md(
    tbl: ET.Element,
    rels: dict[str, tuple[str, str]],
    zf: zipfile.ZipFile,
    assets_dir: Path | None,
    extracted_images: list[str],
    used_footnotes: list[str],
    footnotes_map: dict[str, str],
) -> str:
    rows: list[list[str]] = []
    for tr in tbl.findall(f"{W}tr"):
        cells: list[str] = []
        for tc in tr.findall(f"{W}tc"):
            cell_parts: list[str] = []
            for p in tc.findall(f"{W}p"):
                _, txt = _extract_paragraph_md(
                    p, rels, zf, assets_dir, extracted_images, used_footnotes, footnotes_map
                )
                if txt:
                    cell_parts.append(txt.replace("\n", " "))
            cell_txt = " ".join(cell_parts).replace("|", "\\|").strip()
            cells.append(cell_txt)
        if cells:
            rows.append(cells)
    if not rows:
        return ""
    col_count = max(len(r) for r in rows)
    norm_rows = [r + [""] * (col_count - len(r)) for r in rows]
    lines = [
        "| " + " | ".join(norm_rows[0]) + " |",
        "| " + " | ".join(["---"] * col_count) + " |",
    ]
    for r in norm_rows[1:]:
        lines.append("| " + " | ".join(r) + " |")
    return "\n".join(lines)


def docx_to_markdown(docx_path: Path, assets_dir: Path | None = None) -> tuple[dict[str, str], str, list[str]]:
    """Convert a `.docx` file to `(metadata, markdown_body, extracted_image_filenames)`."""
    extracted_images: list[str] = []
    used_footnotes: list[str] = []
    title = ""
    author = ""

    with zipfile.ZipFile(docx_path, "r") as zf:
        # Read core.xml for title/author metadata if present
        if "docProps/core.xml" in zf.namelist():
            core = ET.fromstring(zf.read("docProps/core.xml"))
            for el in core.iter():
                tag = el.tag.rsplit("}", 1)[-1]
                if tag == "title" and el.text and not title:
                    title = el.text.strip()
                elif tag == "creator" and el.text and not author:
                    author = el.text.strip()

        rels = _read_rels(zf)
        style_map = _read_style_map(zf)
        footnotes_map = _read_footnotes(zf)
        doc_root = ET.fromstring(zf.read("word/document.xml"))
        body = doc_root.find(f"{W}body")
        if body is None:
            return {"title": title or docx_path.stem, "author": author or "Anonymous Gardener"}, "", []

        blocks: list[str] = []
        in_list = False
        explicit_title = ""
        first_para_candidate = ""
        sec_counter = 0
        for child in body:
            if child.tag == f"{W}p":
                p_role, txt = _extract_paragraph_md(
                    child, rels, zf, assets_dir, extracted_images, used_footnotes, footnotes_map, style_map=style_map
                )
                if not txt:
                    continue
                if p_role == "title" and not explicit_title:
                    explicit_title = txt.lstrip("# ").strip()
                elif not blocks and not first_para_candidate and not txt.startswith("##") and len(txt) <= 180:
                    first_para_candidate = txt.strip("*_ ")
                # Auto-append stable {#sec-N} citation anchors to section headings (##..######)
                if re.match(r"^#{2,6}\s+", txt) and not re.search(r"\{#[a-z0-9-]+\}\s*$", txt):
                    sec_counter += 1
                    txt = f"{txt} {{#sec-{sec_counter}}}"
                is_li = txt.lstrip().startswith("- ")
                if is_li and in_list and blocks:
                    blocks[-1] = blocks[-1] + "\n" + txt
                else:
                    blocks.append(txt)
                in_list = is_li
            elif child.tag == f"{W}tbl":
                in_list = False
                tbl_md = _extract_table_md(
                    child, rels, zf, assets_dir, extracted_images, used_footnotes, footnotes_map
                )
                if tbl_md:
                    blocks.append(tbl_md)

        if explicit_title:
            title = explicit_title
        elif not title and first_para_candidate:
            title = first_para_candidate

        if used_footnotes:
            fn_lines = ["---", "", "## Footnotes", ""]
            for i, fid in enumerate(used_footnotes, 1):
                fn_lines.append(f"[^{i}]: {footnotes_map.get(fid, '')}")
            blocks.append("\n".join(fn_lines))

    meta = {
        "title": title or docx_path.stem.replace("-", " ").replace("_", " ").title(),
        "author": author or "Anonymous Gardener",
    }
    return meta, "\n\n".join(blocks).strip() + "\n", extracted_images


def _next_work_slug() -> str:
    works_dir = ROOT / "content" / "works"
    year = datetime.now(timezone.utc).strftime("%Y")
    used: list[int] = []
    if works_dir.exists():
        for p in works_dir.iterdir():
            m = re.match(rf"^{year}-(\d+)$", p.name)
            if m:
                used.append(int(m.group(1)))
    return f"{year}-{(max(used) + 1) if used else 1:04d}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert a Word (.docx) file into Cactus Markdown + assets/.")
    parser.add_argument("source", type=Path, help="Path to .docx file")
    parser.add_argument("--slug", default="", help="Target work slug (e.g. 2026-0001). Auto-assigned if --scaffold is set.")
    parser.add_argument("--scaffold", action="store_true", help="Create a new work via cactus_cli.py and write manuscript.md + assets/")
    args = parser.parse_args()

    src = args.source.expanduser().resolve()
    if not src.is_file() or src.suffix.lower() != ".docx":
        print(f"Error: expected an existing .docx file, got: {src}", file=sys.stderr)
        return 1

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8")) if CONFIG_PATH.exists() else {}
    oai_prefix = (cfg.get("oai") or {}).get("prefix", "oai:cactuspress.eu")

    slug = args.slug.strip()
    if args.scaffold or slug:
        if not slug:
            slug = _next_work_slug()
        work_dir = ROOT / "content" / "works" / slug
        assets_dir = work_dir / "assets"
        meta, md_body, imgs = docx_to_markdown(src, assets_dir=assets_dir)

        jp = work_dir / "work.jsonld"
        existing_w: dict = {}
        if jp.exists():
            try:
                existing_w = json.loads(jp.read_text(encoding="utf-8"))
                if existing_w.get("name"):
                    meta["title"] = existing_w["name"]
            except Exception:
                existing_w = {}
        else:
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "cactus_cli.py"),
                    "new-work",
                    "--slug",
                    slug,
                    "--title",
                    meta["title"],
                    "--author",
                    meta["author"],
                ],
                cwd=str(ROOT),
                check=True,
            )
            if jp.exists():
                try:
                    existing_w = json.loads(jp.read_text(encoding="utf-8"))
                except Exception:
                    existing_w = {}

        oai_id = existing_w.get("@id") or f"{oai_prefix}:work/{slug}"
        raw_auth = existing_w.get("author")
        a_items = raw_auth if isinstance(raw_auth, list) else ([raw_auth] if isinstance(raw_auth, dict) else [])
        a_names = [a.get("name", "") for a in a_items if isinstance(a, dict) and a.get("name")] or [meta["author"]]
        authors_yaml = "\n".join(f"  - {json.dumps(a)}" for a in a_names)
        kw_list = existing_w.get("keywords") or []
        kw_yaml = ", ".join(json.dumps(k) for k in kw_list)
        lang_val = existing_w.get("inLanguage") or "en"
        date_val = existing_w.get("datePublished") or datetime.now(timezone.utc).strftime("%Y-%m-%d")
        frontmatter = (
            f"---\n"
            f"oai: {oai_id}\n"
            f"title: {json.dumps(meta['title'])}\n"
            f"authors:\n{authors_yaml}\n"
            f"keywords: [{kw_yaml}]\n"
            f"lang: {json.dumps(lang_val)}\n"
            f"date: {json.dumps(date_val)}\n"
            f"ai_welcome: true\n"
            f"---\n\n"
        )
        (work_dir / "manuscript.md").write_text(frontmatter + md_body, encoding="utf-8")
        print(
            f"Converted '{src.name}' -> content/works/{slug}/manuscript.md "
            f"({len(md_body.split())} words, {len(imgs)} image(s) extracted to assets/; work.jsonld preserved)."
        )
        return 0

    # Preview-only mode (writes to dist/docx-imports/<stem>/)
    out_dir = ROOT / "dist" / "docx-imports" / src.stem
    out_dir.mkdir(parents=True, exist_ok=True)
    meta, md_body, imgs = docx_to_markdown(src, assets_dir=out_dir / "assets")
    (out_dir / "manuscript.md").write_text(md_body, encoding="utf-8")
    print(
        f"Converted '{src.name}' -> {out_dir / 'manuscript.md'} "
        f"({len(md_body.split())} words, {len(imgs)} image(s) extracted to assets/)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
