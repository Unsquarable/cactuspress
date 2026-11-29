# Cactus Press — Administrator Guide

This guide is for the **Press Administrator** managing `cactuspress.eu` (`Unsquarable/cactuspress`).

---

## 1. Repository Map (Where Everything Lives)

| Path | Purpose |
| :--- | :--- |
| `cactus.config.json` | Publisher name, domain (`cactuspress.eu`), OAI prefix (`oai:cactuspress.eu`), contact email (`cactuspress.eu@gmail.com`), CC BY 4.0 + Cactus Rider, Bleed Scale. |
| `stalls.json` | **Federated Stall Registry** — list of active stalls (`sourceUrl` can be a local folder path OR a remote HTTPS `stall.json` link). |
| `content/stalls/<id>/` | Self-contained local stall folders (`stall.json` + `works/<oai-id>/`). |
| `content/pages/*.md` | Editable Markdown for all global press copy: `manifesto.md`, `greenhouse.md`, `ai-readers.md`, `cactus-license.md`, `contribute.md`. |
| `content/world/*.json` | Validated registries for `characters.json` (dual-view), `creatures.json` (horizon & map), and `landscapes.json` (map verge props). |
| `docs/CACTUS_CONTENT_MANIFEST.json` | Single source of truth for AI copywriting & illustration validation (fetched automatically by Cactus Mailroom). |
| `generators/` | Extensible procedural generators (`cacti.py`, `characters.py`, `creatures.py`, `landscapes.py`). |
| `scripts/` | Zero-dependency Python 3 build, sync, validation, EPUB, LaTeX, and CLI tools. |
| `tests/test_cactus.py` | Automated regression suite for schemas, world registries, generators, and manifest. |

---

## 2. Everyday Admin Workflows

### Build & Preview Locally
```bash
cd /Users/apa224/Code/cactus
python3 scripts/build.py
python3 -m http.server 8099 --directory dist/site
```
`scripts/build.py` runs the full pipeline in order:
1. `sync_stalls.py` (syncs local `content/stalls/` + remote HTTPS stalls in `stalls.json`, falling back to `content/stalls-cache/` if a remote link is down)
2. `validate.py` (checks OAI IDs, works, collections, dual-view characters, creatures, landscapes)
3. `ai_review.py --all` (AI Readability QA reports)
4. `make_cover.py --all` & `make_vignettes.py --all`
5. `build_books.py --all` (EPUB 3 + A5 Print HTML)
6. `build_site.py` (Market UI, Bird's-Eye Market Map, `search-index.json` Attractions Catalogue, Gift Box, `404.html`, and AI manifests `robots.txt`, `ai.txt`, `llms.txt`, `llms-full.txt`, `.well-known/agents.json`, `sitemap.xml`, Atom/JSON/OPML feeds)

### Run Tests Before Deploying
```bash
python3 -m unittest discover -s tests -v
```

### Edit Global Press Copy
Edit any Markdown file in `content/pages/` directly on GitHub or in Obsidian/VS Code:
- `content/pages/manifesto.md` (Gazette Page 1)
- `content/pages/greenhouse.md` (Gazette Page 2 — `{contact_email}` auto-expands)
- `content/pages/ai-readers.md` (Gazette Page 3 — `{oai_prefix}` auto-expands)
- `content/pages/cactus-license.md` & `content/pages/contribute.md`

---

## 3. Onboarding a New Federated Stall (Editor-in-Charge)

1. The editor creates a standalone stall folder using **Cactus Mailroom → Scripts & Tools → Stall Repo Setup** (hosted on Google Drive, Nextcloud, or their own GitHub repo).
2. Add one entry to `stalls.json`:
   ```json
   {
     "id": "2026-0003",
     "name": "Desert Zines",
     "curator": "Elena",
     "contact": "elena@example.org",
     "sourceUrl": "https://raw.githubusercontent.com/elena/desert-zines/main/stall.json",
     "mirrorPolicy": "copy-on-build",
     "active": true
   }
   ```
3. Run `python3 scripts/build.py`. The new stall automatically appears on the **Bird's-Eye Market Map** (which incrementally expands its gravel road lanes up to 50+ stalls) and in the **Attractions Catalogue** (`search-index.json`).

---

## 4. Expanding Procedural Generators & Content Manifest

- **New Visitor Character**: Add an entry to `content/world/characters.json` with **both** `backViewSvg` (`0 0 120 120`) and `topDownSvg` (`0 0 48 48`) per `docs/CHARACTER_DESIGN_SPEC.md`, or generate one with `generators.generate_character_pair(...)`.
- **New Creature / Map Prop**: Add to `content/world/creatures.json` or `content/world/landscapes.json`.
- **Updating Validation Rules**: Edit `docs/CACTUS_CONTENT_MANIFEST.json`. If you make a breaking rule change, bump `"schemaVersion"` so Cactus Mailroom alerts editors to update.

---

## 5. Deployment

`dist/site/` is 100% static HTML/CSS/SVG/JSON/EPUB with zero runtime backend required. Serve it with Caddy (`deploy/Caddyfile.example`), Nginx (`deploy/nginx.conf.example`), Cloudflare Pages, or GitHub Pages. Both configs already wire custom `404.html` and `Access-Control-Allow-Origin: *` for AI inline `share-card.svg` and `share.json` embeds.
