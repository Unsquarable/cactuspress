#!/usr/bin/env python3
"""Build a self-contained drop-in folder ready to upload to any simple online webserver.

Usage:
  python3 scripts/package_web.py                    # builds dist/www/
  python3 scripts/package_web.py --out ./public     # builds custom folder
  python3 scripts/package_web.py --zip              # also creates dist/cactus-www.zip
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parent))
from cactus_paths import CONTENT_ROOT as ROOT
DIST_DIR = ROOT / "dist"
SITE_DIR = DIST_DIR / "site"
DEFAULT_OUT = DIST_DIR / "www"

HTACCESS = """# Cactus Press — Apache / Shared Hosting Drop-in Config
AddDefaultCharset UTF-8
AddType application/ld+json .jsonld
AddType application/epub+zip .epub
AddType text/markdown .md
AddType text/x-opml .opml
AddType application/feed+json .json

<IfModule mod_headers.c>
  <FilesMatch "\\.(jsonld|md|opml|xml|json)$">
    Header set Access-Control-Allow-Origin "*"
  </FilesMatch>
  <Files "llms.txt">
    Header set Access-Control-Allow-Origin "*"
  </Files>
  <Files "llms-full.txt">
    Header set Access-Control-Allow-Origin "*"
  </Files>
</IfModule>

ErrorDocument 404 /404.html
"""

CLOUDFLARE_HEADERS = """# Cactus Press — Cloudflare Pages / Netlify Headers
/*.jsonld
  Content-Type: application/ld+json; charset=utf-8
  Access-Control-Allow-Origin: *

/llms.txt
  Content-Type: text/plain; charset=utf-8
  Access-Control-Allow-Origin: *

/llms-full.txt
  Content-Type: text/plain; charset=utf-8
  Access-Control-Allow-Origin: *

/oai/work/*/raw.md
  Content-Type: text/markdown; charset=utf-8
  Access-Control-Allow-Origin: *

/feeds/*.opml
  Content-Type: text/x-opml; charset=utf-8
"""

NOT_FOUND_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1"/>
  <title>404 — Lost in the Desert · Cactus Press</title>
  <style>
    body {
      margin: 0; min-height: 100dvh; display: flex; align-items: center; justify-content: center;
      background: linear-gradient(180deg, #4FB3F6 0%, #9ED8FB 55%, #DCF2FF 100%);
      font-family: Georgia, serif; color: #161614; padding: 1.5rem;
    }
    .card {
      background: #FFFFFF; border: 3px solid #161614; box-shadow: 7px 7px 0 #161614;
      padding: 2rem; max-width: 460px; text-align: center;
    }
    .btn {
      display: inline-block; margin-top: 1rem; padding: 0.55rem 1.1rem;
      font-family: monospace; font-weight: 700; text-decoration: none;
      background: #FFF3B0; color: #161614; border: 2.5px solid #161614; box-shadow: 3px 3px 0 #161614;
    }
  </style>
</head>
<body>
  <div class="card">
    <p style="font-family:monospace;color:#C81D25;font-weight:700;margin:0;">404 · PRICKLY DETOUR</p>
    <h1>Nothing Growing Here</h1>
    <p>This cactus must have been transplanted—or never existed in this desert.</p>
    <a class="btn" href="/index.html">&larr; Back to the Cactus Market</a>
  </div>
</body>
</html>
"""


def copy_clean_tree(src: Path, dst: Path) -> tuple[int, int]:
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True, exist_ok=True)
    file_count = 0
    total_bytes = 0
    for item in src.rglob("*"):
        if item.name == ".DS_Store" or item.name.startswith("._"):
            continue
        rel = item.relative_to(src)
        target = dst / rel
        if item.is_dir():
            target.mkdir(parents=True, exist_ok=True)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)
            file_count += 1
            total_bytes += item.stat().st_size
    return file_count, total_bytes


def zip_folder(folder: Path, zip_path: Path) -> int:
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in sorted(folder.rglob("*")):
            if item.is_file():
                zf.write(item, item.relative_to(folder))
    return zip_path.stat().st_size


def main() -> int:
    parser = argparse.ArgumentParser(description="Build drop-in webserver folder for Cactus Press")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT, help="Destination folder (default: dist/www)")
    parser.add_argument("--zip", action="store_true", help="Also package as dist/cactus-www.zip")
    parser.add_argument("--skip-build", action="store_true", help="Package existing dist/site without rebuilding")
    args = parser.parse_args()

    if not args.skip_build:
        res = subprocess.run([sys.executable, str(ROOT / "scripts" / "build.py")])
        if res.returncode != 0:
            return res.returncode

    if not SITE_DIR.exists():
        print(f"Error: built site not found at {SITE_DIR}", file=sys.stderr)
        return 1

    out_dir = args.out.resolve()
    file_count, total_bytes = copy_clean_tree(SITE_DIR, out_dir)

    # Write drop-in webserver essentials
    (out_dir / ".htaccess").write_text(HTACCESS, encoding="utf-8")
    (out_dir / "_headers").write_text(CLOUDFLARE_HEADERS, encoding="utf-8")
    (out_dir / "404.html").write_text(NOT_FOUND_HTML, encoding="utf-8")

    manifest = {
        "publisher": "Cactus Press",
        "builtAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "files": file_count + 3,
        "totalBytes": total_bytes,
        "dropInstructions": "Upload the entire contents of this folder to your webserver document root (Apache, Nginx, Caddy, Cloudflare Pages, Netlify, or S3).",
    }
    (out_dir / "DEPLOY_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    print(f"\nWebserver drop-in folder ready -> {out_dir}")
    print(f"  Files: {manifest['files']} · Size: {total_bytes / 1024:.1f} KiB")

    if args.zip:
        zip_path = DIST_DIR / "cactus-www.zip"
        zbytes = zip_folder(out_dir, zip_path)
        print(f"  Archive ready -> {zip_path} ({zbytes / 1024:.1f} KiB)")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
