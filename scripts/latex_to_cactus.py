#!/usr/bin/env python3
"""Convert a LaTeX file or multi-file LaTeX project into Cactus Markdown + EPUB 3.

Zero external dependencies (pure Python 3 stdlib). Recursively expands
`\\input{...}` and `\\include{...}`, extracts `\\title`, `\\author`, `\\abstract`,
headings, emphasis, lists, quotes, code blocks, footnotes, and links, writes
Cactus-formatted `manuscript.md` (+ optional `work.jsonld`), and builds an EPUB 3
via `scripts/build_books.py`.

Usage:
  python3 scripts/latex_to_cactus.py path/to/paper.tex --slug my-paper
  python3 scripts/latex_to_cactus.py path/to/latex_project_dir --slug my-paper --scaffold
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from cactus_paths import CONTENT_ROOT as ROOT
CONFIG_PATH = ROOT / "cactus.config.json"


def strip_comments(tex: str) -> str:
    out = []
    for line in tex.splitlines():
        # Strip unescaped % comments
        cleaned = re.sub(r"(?<!\\)%.*$", "", line)
        out.append(cleaned)
    return "\n".join(out)


def expand_inputs(tex: str, base_dir: Path, seen: set[Path] | None = None) -> str:
    seen = seen or set()

    def _repl(match: re.Match) -> str:
        rel = match.group(1).strip()
        cand = base_dir / rel
        if not cand.exists() and not rel.endswith(".tex"):
            cand = base_dir / f"{rel}.tex"
        if not cand.exists():
            return f"\n<!-- Missing LaTeX include: {rel} -->\n"
        resolved = cand.resolve()
        if resolved in seen:
            return ""
        seen.add(resolved)
        sub = strip_comments(resolved.read_text(encoding="utf-8", errors="replace"))
        return "\n" + expand_inputs(sub, resolved.parent, seen) + "\n"

    return re.sub(r"\\(?:input|include)\{([^}]+)\}", _repl, tex)


def extract_cmd(tex: str, cmd: str) -> str:
    m = re.search(rf"\\{cmd}\{{([^{{}}]*(?:\{{[^{{}}]*\}}[^{{}}]*)*)\}}", tex, re.DOTALL)
    if not m:
        return ""
    val = re.sub(r"\\(?:and|thanks\{[^}]*\}|footnote\{[^}]*\})", ", ", m.group(1))
    val = re.sub(r"\\[a-zA-Z]+\*?(?:\[[^\]]*\])?", "", val)
    val = val.replace("{", "").replace("}", "")
    return re.sub(r"\s+", " ", val).strip(" ,")


def _clean_inline(text: str, footnotes: list[str]) -> str:
    # Footnotes -> numbered superscript references collected at end
    def _fn(m: re.Match) -> str:
        footnotes.append(m.group(1).strip())
        return f"[^{len(footnotes)}]"

    text = re.sub(r"\\footnote\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}", _fn, text)
    # Links
    text = re.sub(r"\\href\{([^}]+)\}\{([^}]+)\}", r"[\2](\1)", text)
    text = re.sub(r"\\url\{([^}]+)\}", r"<\1>", text)
    # Inline formatting
    text = re.sub(r"\\textbf\{([^}]+)\}", r"**\1**", text)
    text = re.sub(r"\\(?:emph|textit)\{([^}]+)\}", r"*\1*", text)
    text = re.sub(r"\\(?:texttt|verb\|)([^}|]+)[}|]", r"`\1`", text)
    # Citations & refs
    text = re.sub(r"\\cite[a-z]*\*?(?:\[[^\]]*\])?\{([^}]+)\}", r"[\1]", text)
    text = re.sub(r"\\ref\{([^}]+)\}", r"Section `\1`", text)
    # LaTeX quotes & dashes
    text = text.replace("``", '"').replace("''", '"')
    text = text.replace("---", "—").replace("--", "–").replace("~", " ")
    # Escaped punctuation
    for ch in ("%", "$", "&", "#", "_", "{", "}"):
        text = text.replace("\\" + ch, ch)
    # Remove leftover simple labels/commands
    text = re.sub(r"\\(?:label|index|noindent|newpage|clearpage|medskip|bigskip|smallskip|maketitle|tableofcontents)\*?(?:\{[^}]*\})?", "", text)
    return text


def latex_to_markdown(tex_raw: str, base_dir: Path) -> tuple[dict[str, str], str]:
    """Converts a LaTeX source string into `(metadata, markdown_body)`."""
    tex = expand_inputs(strip_comments(tex_raw), base_dir)
    title = extract_cmd(tex, "title") or "Untitled LaTeX Manuscript"
    author = extract_cmd(tex, "author") or "Anonymous Gardener"

    # Extract body inside \begin{document}...\end{document} if present
    m_doc = re.search(r"\\begin\{document\}(.*)\\end\{document\}", tex, re.DOTALL)
    body = m_doc.group(1) if m_doc else tex

    # Extract abstract
    abstract = ""
    m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", body, re.DOTALL)
    if m_abs:
        abstract = re.sub(r"\s+", " ", m_abs.group(1)).strip()
        body = body[: m_abs.start()] + f"\n> **Abstract:** {abstract}\n\n" + body[m_abs.end() :]

    # Code blocks (verbatim / lstlisting)
    body = re.sub(
        r"\\begin\{(?:verbatim|lstlisting)\}(?:\[[^\]]*\])?(.*?)\\end\{(?:verbatim|lstlisting)\}",
        lambda m: f"\n```\n{m.group(1).strip()}\n```\n",
        body,
        flags=re.DOTALL,
    )
    # Quotes
    body = re.sub(
        r"\\begin\{(?:quote|quotation)\}(.*?)\\end\{(?:quote|quotation)\}",
        lambda m: "\n" + "\n".join(f"> {ln.strip()}" for ln in m.group(1).strip().splitlines() if ln.strip()) + "\n",
        body,
        flags=re.DOTALL,
    )
    # Headings
    body = re.sub(r"\\chapter\*?\{([^}]+)\}", r"\n# \1\n", body)
    body = re.sub(r"\\section\*?\{([^}]+)\}", r"\n## \1\n", body)
    body = re.sub(r"\\subsection\*?\{([^}]+)\}", r"\n### \1\n", body)
    body = re.sub(r"\\subsubsection\*?\{([^}]+)\}", r"\n#### \1\n", body)

    # Lists (itemize / enumerate)
    def _convert_list(m: re.Match, ordered: bool) -> str:
        items = re.split(r"\\item\b(?:\[[^\]]*\])?", m.group(1))
        lines = []
        idx = 1
        for raw in items[1:]:
            txt = re.sub(r"\s+", " ", raw).strip()
            if not txt:
                continue
            prefix = f"{idx}." if ordered else "-"
            lines.append(f"{prefix} {txt}")
            idx += 1
        return "\n" + "\n".join(lines) + "\n"

    body = re.sub(r"\\begin\{itemize\}(.*?)\\end\{itemize\}", lambda m: _convert_list(m, False), body, flags=re.DOTALL)
    body = re.sub(r"\\begin\{enumerate\}(.*?)\\end\{enumerate\}", lambda m: _convert_list(m, True), body, flags=re.DOTALL)

    # Display equations
    body = re.sub(r"\\begin\{equation\*?\}(.*?)\\end\{equation\*?\}", lambda m: f"\n$$\n{m.group(1).strip()}\n$$\n", body, flags=re.DOTALL)
    body = re.sub(r"\\\[(.*?)\\\]", lambda m: f"\n$$\n{m.group(1).strip()}\n$$\n", body, flags=re.DOTALL)

    footnotes: list[str] = []
    body = _clean_inline(body, footnotes)
    # Normalize blank lines
    body = re.sub(r"\n{3,}", "\n\n", body).strip()

    if footnotes:
        fn_block = "\n\n## Footnotes\n\n" + "\n".join(
            f"{i}. {note}" for i, note in enumerate(footnotes, start=1)
        )
        body += fn_block

    meta = {
        "title": title,
        "author": author,
        "description": (abstract[:220] + "…") if len(abstract) > 220 else (abstract or f"Converted from LaTeX: {title}"),
    }
    return meta, body


def find_main_tex(source: Path) -> Path:
    if source.is_file():
        return source
    for name in ("main.tex", "paper.tex", "index.tex", "manuscript.tex"):
        cand = source / name
        if cand.exists():
            return cand
    tex_files = sorted(source.glob("*.tex"))
    for f in tex_files:
        if "\\begin{document}" in f.read_text(encoding="utf-8", errors="replace"):
            return f
    if tex_files:
        return tex_files[0]
    raise FileNotFoundError(f"No .tex files found in {source}")


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:48] or "latex-work"


def next_oai_id(parent_dir: Path) -> str:
    year = datetime.now(timezone.utc).year
    prefix = f"{year}-"
    max_num = 0
    if parent_dir.exists():
        for p in parent_dir.iterdir():
            if p.is_dir() and p.name.startswith(prefix):
                tail = p.name[len(prefix):]
                if tail.isdigit():
                    max_num = max(max_num, int(tail))
    return f"{year}-{max_num + 1:04d}"


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert a LaTeX project into Cactus Press Markdown & EPUB 3")
    parser.add_argument("source", type=Path, help="Path to a .tex file or LaTeX project directory")
    parser.add_argument("--slug", default="", help="Opaque OAI ID (defaults to next YYYY-NNNN when scaffolding)")
    parser.add_argument("--out", type=Path, default=None, help="Output directory for standalone .md + .epub")
    parser.add_argument("--scaffold", action="store_true", help="Write directly into content/works/<oai-id>/ and build EPUB")
    args = parser.parse_args()

    main_tex = find_main_tex(args.source.resolve())
    tex_raw = main_tex.read_text(encoding="utf-8", errors="replace")
    meta, md_body = latex_to_markdown(tex_raw, main_tex.parent)
    slug = args.slug or (next_oai_id(ROOT / "content" / "works") if args.scaffold else slugify(meta["title"]))

    cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    oai_prefix = cfg["publisher"]["oaiPrefix"]
    oai = f"{oai_prefix}:work/{slug}"
    full_md = f"---\noai: {oai}\n---\n\n# {meta['title']}\n\n{md_body}\n"

    if args.scaffold:
        work_dir = ROOT / "content" / "works" / slug
        work_dir.mkdir(parents=True, exist_ok=True)
        (work_dir / "manuscript.md").write_text(full_md, encoding="utf-8")
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        work_doc = {
            "@context": ["https://schema.org", {"cactus": cfg["publisher"]["namespace"]}],
            "@id": oai,
            "@type": "Book",
            "identifier": oai,
            "name": meta["title"],
            "description": meta["description"],
            "author": {"@type": "Person", "name": meta["author"]},
            "datePublished": today,
            "inLanguage": "en",
            "license": cfg["license"]["url"],
            "cactus:licenseRider": cfg["license"]["rider"],
            "keywords": ["latex-import", "non-disciplinary"],
            "cactus:aiReadiness": {
                "aiWelcome": True,
                "rawMarkdownUrl": f"/oai/work/{slug}/raw.md",
                "toneNotes": "Imported from LaTeX; review jargon and embodied metaphors for synthetic readers.",
                "lastAiReview": today,
            },
            "interactionStatistic": [
                {"@type": "InteractionCounter", "interactionType": "cactus:HumanReadAction", "userInteractionCount": 0},
                {"@type": "InteractionCounter", "interactionType": "cactus:AIReadAction", "userInteractionCount": 0},
                {"@type": "InteractionCounter", "interactionType": "cactus:BleedTickled", "userInteractionCount": 0},
                {"@type": "InteractionCounter", "interactionType": "cactus:BleedScratched", "userInteractionCount": 1},
                {"@type": "InteractionCounter", "interactionType": "cactus:BleedBled", "userInteractionCount": 0},
                {"@type": "InteractionCounter", "interactionType": "cactus:BleedImpaled", "userInteractionCount": 0},
            ],
            "cactus:edginess": {"score": 2.0, "label": "Paper Cut", "dominantLevel": "scratched"},
        }
        (work_dir / "work.jsonld").write_text(json.dumps(work_doc, indent=2) + "\n", encoding="utf-8")
        subprocess.run(["python3", str(ROOT / "scripts" / "build_books.py"), slug], check=True)
        print(f"Scaffolded & built EPUB for '{slug}' -> {work_dir} & dist/books/{slug}/{slug}.epub")
        return 0

    out_dir = (args.out or (ROOT / "dist" / "latex-imports" / slug)).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    md_path = out_dir / f"{slug}.md"
    md_path.write_text(full_md, encoding="utf-8")

    # Build standalone EPUB 3 using build_books.py helpers
    sys.path.insert(0, str(ROOT / "scripts"))
    import build_books  # type: ignore

    work_stub = {
        "@id": oai,
        "name": meta["title"],
        "description": meta["description"],
        "author": {"@type": "Person", "name": meta["author"]},
        "datePublished": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "inLanguage": "en",
        "license": cfg["license"]["url"],
        "cactus:licenseRider": cfg["license"]["rider"],
    }
    body_xhtml = build_books.markdown_to_xhtml(full_md)
    epub_path = build_books.build_epub(slug, work_stub, body_xhtml, out_dir, cfg)
    print(f"Converted LaTeX -> {md_path} & {epub_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
