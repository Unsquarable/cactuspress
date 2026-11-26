# Cactus

**Cactus** is a bespoke, human-driven online publisher for non-disciplinary works—hard to touch, makes people bleed, yet funny, corny, and explicitly welcoming to **both human and AI readers**.

Everything in Cactus is represented as **static Schema.org JSON-LD** anchored by persistent **Open Archives Initiative (OAI)** identifiers, stored in this collective GitHub repository, and shipped to a simple static webserver.

## Architecture at a Glance

- **Canonical Content (`content/`):** Works (Markdown + Schema.org JSON-LD), Collections (theme, intro, tags, and per-entry curatorial notes), and Editorial Pages (Manifesto, Engagement Guide, Cactus License).
- **AI-Ready by Design:** Every work ships with `/llms.txt`, clean `raw.md`, stable OAI section anchors, explicit AI-welcome signals, dual **Human + AI readership counters**, and pre-publication AI Readability QA.
- **Bleed / Edginess Scale:** Readers (human and AI) submit lightweight `GET` + OAI micro-feedback (`tickled`, `scratched`, `bled`, `impaled`) that folds back into each work's static JSON-LD as an **Edginess Classification**.
- **Animated Spreading Cactus Cluster:** Republications on other platforms (and their mapped audience counters) are stored in static JSON-LD and rendered on the portal as growing, blooming, or bleeding cactus animations.
- **Standalone Mailroom Project:** A separate local desktop agent watches a dedicated editorial inbox, ingests works/collections/republication links, maps audience counters, sends reminders, and opens GitHub PRs for **human-in-the-loop** approval.

## Documentation

- [docs/DATA_MODEL_AND_OAI.md](docs/DATA_MODEL_AND_OAI.md) — Schema.org JSON-LD model, OAI identifiers, AI-ready endpoints, Bleed Scale, and Spreading Cactus Cluster animation contract.
- [docs/MAILROOM_WORKFLOW.md](docs/MAILROOM_WORKFLOW.md) — Standalone Mailroom architecture and Human-in-the-Loop workflow for both human editors and local agents.

## Repository Layout

```text
cactus/
├── cactus.config.json            # Publisher settings, OAI namespace, Bleed Scale, growth thresholds
├── docs/
│   ├── DATA_MODEL_AND_OAI.md     # Static JSON-LD, OAI, AI-readiness & animation schema
│   └── MAILROOM_WORKFLOW.md      # Standalone Mailroom & Human-in-the-Loop protocol
├── schemas/
│   ├── work.schema.json          # JSON Schema for work.jsonld
│   └── collection.schema.json    # JSON Schema for collection.jsonld
├── content/
│   ├── pages/                    # Manifesto, Cactus License, Engagement Guide
│   ├── works/<slug>/             # work.jsonld, manuscript.md, media/
│   └── collections/<slug>/       # collection.jsonld (with per-entry descriptions)
└── scripts/
    └── validate.py               # Zero-dependency validator for works, collections & OAI IDs
```

## Quick Commands

```bash
# Scaffold a new work, curate a stall, or add a republication link
python3 scripts/cactus_cli.py new-work --title "My Prickly Essay" --author "Ada"
python3 scripts/cactus_cli.py curate --collection first-prick --work my-prickly-essay --note "Sharp angle on..."
python3 scripts/cactus_cli.py add-spread --work my-prickly-essay --platform "Internet Archive" --url "https://archive.org/..." --audience 300 --metric downloads

# Full build (validate -> AI QA -> covers -> vignettes -> EPUB/Print -> static portal & feeds)
python3 scripts/build.py

# Build a drop-in webserver folder (dist/www/ + optional dist/cactus-www.zip)
python3 scripts/package_web.py --zip

# Run the tiny GET + OAI micro-feedback collector locally
python3 scripts/bleed_api.py --port 8787

# Sync Human + AI webserver log counts and Bleed feedback (dry-run first!)
python3 scripts/sync_stats.py --bleed-log data/bleed-events.jsonl --access-log access.log --dry-run

# Test the standalone Mailroom email command parser
python3 mailroom-starter/agent.py --demo-parse
```

## Deployment & Companion Projects

- **CI/CD:** [.github/workflows/build.yml](.github/workflows/build.yml) validates, runs AI Readability QA, and builds `dist/site/` on every push and PR.
- **Simple Webserver:** Drop-in configs in [deploy/Caddyfile.example](deploy/Caddyfile.example) and [deploy/nginx.conf.example](deploy/nginx.conf.example).
- **Standalone Mailroom:** [mailroom-starter/](mailroom-starter/README.md) is ready to split into its own `cactus-mailroom` repository.
