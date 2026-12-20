"""Zero-dependency Markdown, CSL-YAML references, and Pandoc citation renderer (`portal/markdown.py`).

Shared by `portal/` site builders and `scripts/build_books.py`.
"""

from __future__ import annotations

import html
import re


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
            # Left author block
            if cur_author:
                cur["author"].append(cur_author)
                cur_author = None
            in_author = False
        if in_issued:
            m_yr = re.match(r"^year:\s*([0-9]{4})", s)
            if m_yr:
                cur["year"] = m_yr.group(1)
                continue
            m_dp = re.match(r"^date-parts:\s*\[\[\s*([0-9]{4})", s)
            if m_dp:
                cur["year"] = m_dp.group(1)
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


def format_csl_entry_html(ref: dict, has_backlink: bool = False) -> str:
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
        parts.append(f'<a href="{html.escape(doi_url)}" target="_blank" rel="noopener">{html.escape(doi_url)}</a>')
    elif ref.get("URL"):
        url = str(ref["URL"]).strip()
        parts.append(f'<a href="{html.escape(url)}" target="_blank" rel="noopener">{html.escape(url)}</a>')
    rid = html.escape(ref["id"])
    anchor_id = rid if rid.startswith("ref-") else f"ref-{rid}"
    back = f' <a href="#citeref-{rid}" class="rr-fnback" title="Back to citation in text">&uarr;</a>' if has_backlink else ""
    return f'<li id="{anchor_id}">{" ".join(parts)}{back}</li>'


def inline_md(text: str, refs_by_id: dict | None = None, cited_ids: set[str] | None = None) -> str:
    escaped = html.escape(text)
    escaped = re.sub(
        r"&lt;a\s+id=&quot;([A-Za-z0-9_.:-]+)&quot;&gt;&lt;/a&gt;",
        r'<a id="\1"></a>',
        escaped,
    )
    escaped = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img src="\2" alt="\1" class="rr-inline-img" loading="lazy"/>', escaped)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\$([^$\n]+?)\$", r'<span class="rr-math">\1</span>', escaped)
    escaped = re.sub(r"\*\*\*([^*]+)\*\*\*", r"<strong><em>\1</em></strong>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    escaped = re.sub(r"\[\^([a-zA-Z0-9_-]+)\]", r'<sup class="rr-fnref"><a href="#fn-\1" id="fnref-\1">\1</a></sup>', escaped)

    # Pandoc / Zettlr bracketed citations: [@gregor2002], [@jones2007; @simon1996], [see @gregor2002, p. 42]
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
            title_attr = f' title="{html.escape(ref.get("title", key))}"' if ref else ""
            id_attr = ""
            if cited_ids is not None and key not in cited_ids:
                cited_ids.add(key)
                id_attr = f' id="citeref-{html.escape(key)}"'
            href_id = html.escape(key) if key.startswith("ref-") else f"ref-{html.escape(key)}"
            rendered.append(
                f'{prefix}<a class="rr-cite-link" href="#{href_id}"{id_attr}{title_attr}>{label}</a>{suffix}'
            )
        return "(" + "; ".join(rendered) + ")"

    escaped = re.sub(r"\[([^\[\]]*@[A-Za-z0-9_.:-][^\[\]]*)\]", _replace_pandoc_cite, escaped)
    escaped = re.sub(r"\[([^\[\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', escaped)
    return escaped


def extract_toc(md_text: str) -> list[tuple[int, str, str]]:
    """Return [(level, anchor_id, plain_title)] for h2..h4 headings in manuscript."""
    body = strip_frontmatter(md_text)
    toc: list[tuple[int, str, str]] = []
    in_code = False
    auto_n = 0
    for raw_line in body.splitlines():
        line = raw_line.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m_h = re.match(r"^(#{2,4})\s+(.+?)(?:\s+\{#([a-z0-9-]+)\})?$", line)
        if m_h:
            auto_n += 1
            lvl = len(m_h.group(1))
            title = m_h.group(2).strip()
            anchor = m_h.group(3) or f"sec-{auto_n}"
            toc.append((lvl, anchor, title))
    return toc


def md_to_html(md_text: str) -> str:
    body = strip_frontmatter(md_text)
    # Extract Pandoc/Zettlr CSL-YAML `references:` block(s) before line parsing
    csl_refs: list[dict] = []
    def _extract_refs_block(m: re.Match) -> str:
        parsed = parse_csl_yaml_references(m.group(1))
        csl_refs.extend(parsed)
        return "\n<!--CACTUS_REFS_BLOCK-->\n"
    body = re.sub(
        r"(?ms)^---\s*\n(references:\s*\n.*?)(?:\n---\s*$|\Z)",
        _extract_refs_block,
        body,
    )
    explicit_ids = set(re.findall(r'<a\s+id="([A-Za-z0-9_.:-]+)"></a>', body))
    refs_by_id = {r["id"]: r for r in csl_refs if r.get("id")}
    cited_ids: set[str] = set()
    _inl = lambda t: inline_md(t, refs_by_id, cited_ids)

    out: list[str] = []
    para: list[str] = []
    list_tag: str = ""
    in_code = False
    code_lines: list[str] = []
    in_math = False
    math_lines: list[str] = []
    table_lines: list[str] = []
    footnotes: list[tuple[str, str]] = []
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
        rows = [
            [c.strip() for c in ln.strip().strip("|").split("|")]
            for ln in table_lines
        ]
        table_lines.clear()
        if len(rows) < 2:
            for r in rows:
                out.append(f"<p>{_inl(' | '.join(r))}</p>")
            return
        header = rows[0]
        body_rows = rows[2:] if all(re.match(r"^:?-{2,}:?$", c.replace(" ", "")) for c in rows[1]) else rows[1:]
        ths = "".join(f"<th>{_inl(c)}</th>" for c in header)
        trs = "".join(
            "<tr>" + "".join(f"<td>{_inl(c)}</td>" for c in r) + "</tr>"
            for r in body_rows
        )
        out.append(f'<div class="rr-table-wrap"><table class="rr-table"><thead><tr>{ths}</tr></thead><tbody>{trs}</tbody></table></div>')

    for raw_line in body.splitlines():
        line = raw_line.strip()
        if line == "<!--CACTUS_REFS_BLOCK-->":
            flush_para(); close_list(); flush_table()
            out.append("<!--CACTUS_REFS_BLOCK-->")
            continue
        if line.startswith("```"):
            flush_para(); close_list(); flush_table()
            if in_code:
                out.append(f'<pre class="rr-code"><code>{html.escape(chr(10).join(code_lines))}</code></pre>')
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
                out.append(f'<div class="rr-math-block">{html.escape(chr(10).join(math_lines))}</div>')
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

        # Footnote definition [^1]: ...
        m_fn = re.match(r"^\[\^([a-zA-Z0-9_-]+)\]:\s*(.+)$", line)
        if m_fn:
            flush_para(); close_list(); flush_table()
            footnotes.append((m_fn.group(1), m_fn.group(2)))
            continue

        # Table row
        if line.startswith("|") and line.endswith("|") and line.count("|") >= 2:
            flush_para(); close_list()
            table_lines.append(line)
            continue
        if table_lines:
            flush_table()

        if line in ("---", "***", "___"):
            flush_para(); close_list()
            out.append('<hr class="rr-rule"/>')
            continue

        # Standalone figure ![caption](url)
        m_fig = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)$", line)
        if m_fig:
            flush_para(); close_list()
            alt = html.escape(m_fig.group(1))
            src = html.escape(m_fig.group(2))
            cap = f"<figcaption>{alt}</figcaption>" if alt else ""
            out.append(f'<figure class="rr-figure"><img src="{src}" alt="{alt}" loading="lazy"/>{cap}</figure>')
            continue

        m_h = re.match(r"^(#{1,6})\s+(.+?)(?:\s+\{#([a-z0-9-]+)\})?$", line)
        if m_h:
            flush_para(); close_list()
            lvl = len(m_h.group(1))
            anchor = m_h.group(3)
            if not anchor and lvl >= 2:
                auto_sec += 1
                anchor = f"sec-{auto_sec}"
            id_attr = f' id="{anchor}"' if anchor else ""
            sec_link = (
                f' <a class="rr-anchor" href="#{anchor}" title="Link to section #{anchor}">&sect;</a>'
                if anchor
                else ""
            )
            out.append(f"<h{lvl}{id_attr}>{_inl(m_h.group(2))}{sec_link}</h{lvl}>")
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
            item_text = m_ol.group(1) if m_ol else m_ul.group(1)
            out.append(f"<li>{_inl(item_text)}</li>")
            continue

        para.append(line)

    flush_para(); close_list(); flush_table()
    if csl_refs:
        unrendered_refs = [
            r for r in csl_refs
            if (r["id"] if r["id"].startswith("ref-") else f"ref-{r['id']}") not in explicit_ids
        ]
        if unrendered_refs:
            refs_html = (
                '<ol class="rr-refs-list">'
                + "".join(format_csl_entry_html(r, has_backlink=(r["id"] in cited_ids)) for r in unrendered_refs)
                + "</ol>"
            )
            out = [refs_html if chunk == "<!--CACTUS_REFS_BLOCK-->" else chunk for chunk in out]
        else:
            out = [chunk for chunk in out if chunk != "<!--CACTUS_REFS_BLOCK-->"]
    if footnotes:
        fn_items = "".join(
            f'<li id="fn-{html.escape(fid)}">{_inl(ftxt)} <a href="#fnref-{html.escape(fid)}" class="rr-fnback" title="Back to text">&uarr;</a></li>'
            for fid, ftxt in footnotes
        )
        out.append(f'<section class="rr-footnotes"><h3>Notes &amp; Footnotes</h3><ol>{fn_items}</ol></section>')
    return "\n".join(out)
