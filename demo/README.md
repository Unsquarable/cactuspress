# Cactus Press — Boxed Demo Dataset

This folder preserves the original Cactus Press pilot/boilerplate dataset so the live `content/` directory stays a **clean production slate** for real works and real market stalls.

## What's Inside

- `demo/content/works/2026-0001` – `2026-0006`: Sample works demonstrating Schema.org JSON-LD, Bleed Scale reports, Encounters in the Wild, Spreading Cactus Clusters, Cultivar/Domestication notices, and custom vignettes.
- `demo/content/stalls/2026-0001` & `2026-0002`: Two sample federated stalls (*First Prick* and *AI Readers Club*).
- `demo/content/collections/2026-0001` & `2026-0002`: Synced collection manifests for the two demo stalls.
- `demo/stalls.json`: Registry snippet pointing to the two demo stalls.

> **Note:** Cactus Mailroom's `? Example` buttons and AI Prompt Bundle automatically fall back to `demo/content/works/2026-0001/work.jsonld` whenever `content/works/` has no pilot work yet, so editors always have live examples even on a brand-new catalog.

## Quick Commands

```bash
# Check whether demo content is currently loaded
python3 scripts/demo_mode.py --status

# Load the full demo catalog into content/ and build the demo portal
python3 scripts/demo_mode.py --load
python3 scripts/build.py

# Remove ONLY the demo IDs (never touches your real works or stalls!)
python3 scripts/demo_mode.py --clean
python3 scripts/build.py
```
