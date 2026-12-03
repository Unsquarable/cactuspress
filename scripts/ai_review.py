#!/usr/bin/env python3
"""Cactus AI Readability Pre-Flight QA (`ai_review.py`).

Checks whether a work is cleanly structured for AI readers (stable OAI section anchors,
frontmatter, tone/irony notes, image alt-text coverage) and writes a ready-to-run
AI Comprehension Check prompt for human-in-the-loop editorial review.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from cactus_paths import CONTENT_ROOT as ROOT
WORKS_DIR = ROOT / "content" / "works"
DIST_QA_DIR = ROOT / "dist" / "ai-review"


def load_json(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def review_work(slug: str) -> int:
    work_dir = WORKS_DIR / slug
    work = load_json(work_dir / "work.jsonld")
    md_text = (work_dir / "manuscript.md").read_text(encoding="utf-8")

    issues: list[str] = []
    checks_passed: list[str] = []

    ai_meta = work.get("cactus:aiReadiness", {})
    if ai_meta.get("aiWelcome") is True:
        checks_passed.append("aiWelcome flag is explicitly enabled")
    else:
        issues.append("cactus:aiReadiness.aiWelcome is not true")

    if len(ai_meta.get("toneNotes", "").strip()) >= 20:
        checks_passed.append("toneNotes provides irony/context guidance for AI readers")
    else:
        issues.append("cactus:aiReadiness.toneNotes is missing or too short (< 20 chars)")

    headings = re.findall(r"^(#{1,4})\s+(.+)$", md_text, flags=re.MULTILINE)
    anchored = [h for h in headings if re.search(r"\{#[a-z0-9-]+\}$", h[1])]
    if headings and len(anchored) == len(headings):
        checks_passed.append(f"All {len(headings)} headings carry stable {{#sec-N}} OAI anchors")
    else:
        issues.append(
            f"Only {len(anchored)}/{len(headings)} headings have stable {{#sec-N}} citation anchors"
        )

    images = re.findall(r"!\[([^\]]*)\]\([^)]+\)", md_text)
    missing_alt = [img for img in images if not img.strip()]
    if not missing_alt:
        checks_passed.append(f"All {len(images)} embedded image(s) have alt-text descriptions")
    else:
        issues.append(f"{len(missing_alt)} image(s) missing alt-text for text-only AI readers")

    if f"oai: {work['@id']}" in md_text:
        checks_passed.append("Manuscript frontmatter declares canonical OAI identifier")
    else:
        issues.append("Manuscript frontmatter missing matching 'oai:' declaration")

    DIST_QA_DIR.mkdir(parents=True, exist_ok=True)
    report_path = DIST_QA_DIR / f"{slug}-qa.md"
    status = "PASS" if not issues else "NEEDS ATTENTION"

    report = f"""# AI Readability QA Report — `{slug}` ({status})

- **Canonical OAI:** `{work['@id']}`
- **Tone Notes:** {ai_meta.get('toneNotes', '(none)')}

## Automated Structural Checks
### Passed
{chr(10).join(f'- [x] {c}' for c in checks_passed) or '- (none)'}

### Issues
{chr(10).join(f'- [ ] {i}' for i in issues) or '- None! Ready for AI readers.'}

---

## Editorial LLM Comprehension Prompt (Human-in-the-Loop)

Feed `content/works/{slug}/work.jsonld` and `content/works/{slug}/manuscript.md` to an AI reader with this prompt before approving the PR:

> You are a legitimate AI reader reviewing a Cactus Press work (`{work['@id']}`).
> 1. Summarize the core thesis in 3 sentences, citing exact `#sec-N` anchors.
> 2. Identify the tone (note any irony, deadpan humour, or metaphor) and rate its edginess on the Cactus Bleed Scale (`tickled`, `scratched`, `bled`, `impaled`).
> 3. Flag any ambiguous passages, undefined non-disciplinary terms, or visual references that were hard to parse.
"""
    report_path.write_text(report, encoding="utf-8")
    print(f"AI Readability QA for '{slug}': {status} -> {report_path}")
    for iss in issues:
        print(f"  [!] {iss}")
    return 0 if not issues else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Cactus AI Readability QA")
    parser.add_argument("slug", nargs="?", help="Work slug")
    parser.add_argument("--all", action="store_true", help="Review all works")
    args = parser.parse_args()

    exit_code = 0
    if args.all:
        for p in sorted(WORKS_DIR.iterdir()):
            if p.is_dir() and not p.name.startswith("."):
                exit_code |= review_work(p.name)
        return exit_code

    if not args.slug:
        parser.error("Provide a work slug or --all")
    return review_work(args.slug)


if __name__ == "__main__":
    raise SystemExit(main())
