#!/usr/bin/env python3
"""One-command build orchestrator for Cactus Press.

Runs: validate -> ai_review -> make_cover -> make_vignettes -> build_books -> build_site
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent

PIPELINE = [
    ["sync_stalls.py"],
    ["validate.py"],
    ["ai_review.py", "--all"],
    ["make_cover.py", "--all"],
    ["make_vignettes.py", "--all"],
    ["build_books.py", "--all"],
    ["build_site.py"],
]


def main() -> int:
    include_drafts = "--include-drafts" in sys.argv[1:]
    force_rebuild = "--force" in sys.argv[1:]
    frozen = bool(getattr(sys, "frozen", False))
    for step in PIPELINE:
        script_path = str(SCRIPTS_DIR / step[0])
        if frozen:
            cmd = [sys.executable, "--exec-script", script_path, *step[1:]]
        else:
            cmd = [sys.executable, script_path, *step[1:]]
        if include_drafts and step[0] == "build_site.py":
            cmd.append("--include-drafts")
        if force_rebuild and step[0] in ("make_cover.py", "make_vignettes.py", "build_books.py"):
            cmd.append("--force")
        print(f"==> Running {' '.join(step)}")
        result = subprocess.run(cmd)
        if result.returncode != 0:
            if step[0] == "ai_review.py":
                print("    (AI Readability QA reported advisory warnings; continuing portal build.)")
                continue
            return result.returncode
    print("\nCactus full build COMPLETE -> dist/site/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
