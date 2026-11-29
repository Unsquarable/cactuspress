# Cactus Press Wiki

Welcome to the **Cactus Press** documentation wiki.

Cactus Press (`cactuspress.eu`) is a human-driven, AI-welcoming indie exhibition fair for rare, prickly, non-disciplinary works found in the wild. Every work is anchored by a persistent OAI identifier (`oai:cactuspress.eu:work/YYYY-NNNN`), stored as static Schema.org JSON-LD + Markdown, and curated onto market stalls.

## Documentation Map

1. **[Getting Started & Demo Mode](Getting-Started-and-Demo-Mode)** — Clean production slate, loading/cleaning the boxed `demo/` dataset, and publishing your first real work.
2. **[Editorial Workflow & Cactus Mailroom](Editorial-Workflow-and-Mailroom)** — Using the **Cactus Mailroom** desktop app, Work Checklist, AI Prompt Bundles, versioning, and IMAP/SMTP email commands.
3. **[Stalls & Federation](Stalls-and-Federation)** — Creating local or remote stalls, Master Editor vs. Stall Curator permissions, and per-stall `mailto:` routing.
4. **[Wild Species, Botanical Lab & Cactopedia](Wild-Species-Botanical-Lab-and-Cactopedia)** — The Wild Species Verification Rule, Bleed Scale, Encounters in the Wild, Cultivar/Domestication notices, and Cactopedia Extravaganza!
5. **[Metadata, OAI & AI-Readiness](Metadata-OAI-and-AI-Readiness)** — Schema.org JSON-LD fields, publication lifecycle (`draft` → `published`), `/llms.txt`, custom covers, and parametric SVG vignettes.
6. **[Desktop App & Deployment](Desktop-App-and-Deployment)** — Building the zero-Python Electron desktop app (`.dmg` / `.exe` / `.AppImage`), CI/CD, and static webserver hosting.

## Pushing This Wiki to GitHub

To publish `docs/wiki/` directly to your GitHub repository Wiki:

```bash
git clone git@github.com:Unsquarable/cactuspress.wiki.git /tmp/cactuspress.wiki
cp docs/wiki/*.md /tmp/cactuspress.wiki/
cd /tmp/cactuspress.wiki && git add . && git commit -m "Sync Cactus Press Wiki" && git push
```
