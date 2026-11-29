# Getting Started & Demo Mode

Cactus Press is intentionally **zero-dependency Python 3** (standard library only). No Node build chain, no database server, and no third-party Python packages are required to build the static portal.

## 1. Clean Production Slate vs. Boxed Demo

By default, `content/works/`, `content/stalls/`, and `content/collections/` are **empty** so you can start authoring real works without deleting sample files.

The original pilot works (`2026-0001`–`2026-0006`) and sample stalls (*First Prick*, *AI Readers Club*) are boxed safely inside `demo/`.

```bash
# Inspect current mode
python3 scripts/demo_mode.py --status

# Load the full demo fair into content/ and build it
python3 scripts/demo_mode.py --load
python3 scripts/build.py

# Preview the built site locally
python3 -m http.server 8098 --directory dist/site
```

When you are ready to return to a clean slate (or remove demo works without touching any real works you created):

```bash
python3 scripts/demo_mode.py --clean
python3 scripts/build.py
```

## 2. Creating Your First Real Stall & Work

### Via Cactus Mailroom (Recommended for Editors)
1. Open the **Cactus Mailroom** desktop app (or run `python3 run_mailroom.py --studio`).
2. In **Client Setup & Settings**, point **Cactus Repo Path** to your local `cactus` checkout and enter your Editor Name & Email.
3. Open **Scripts & Tools → New Work** (or import a `.md` / `.tex` manuscript) to scaffold your first work with the next opaque OAI ID (`2026-0001`).
4. Work through the **Work Checklist** — clicking any unchecked item jumps straight to the exact editor field and highlights what is missing.
5. In **Validate & Publish**, assign the work to your stall, set status to `published`, and click **Build Site**.

### Via CLI
```bash
# 1. Scaffold a new work (created with cactus:publicationStatus = "draft")
python3 scripts/cactus_cli.py new-work \
  --title "Your Wild Work Title" \
  --author "Author Name" \
  --description "One crisp, concrete tagline."

# 2. Edit content/works/2026-0001/manuscript.md and work.jsonld
#    Set "cactus:publicationStatus": "published" when ready to go live

# 3. Validate and build the full portal
python3 scripts/build.py
```

> **Draft safety:** Works with `cactus:publicationStatus` set to `draft`, `in-review`, or `archived` are automatically skipped by `sync_stalls.py` and `build_site.py` so half-finished drafts never leak to the live portal (pass `--include-drafts` to preview drafts locally).
