---
name: add-wild-species
description: >-
  Step-by-step runbook for adding a new wild botanical species (beyond Wild Cacti and Wild Vines)
  across Cactus Press and Cactus Mailroom without missing covers, vignettes, validation, or UI touchpoints.
---

# Add a New Wild Species to Cactus Press & Mailroom

Use this runbook whenever introducing a new academic-publishing pathology as a botanical species.
Prefer parameterized/declarative species definitions (descriptive methods + dedicated views) over ad-hoc `if` flags.

## 1. Taxonomy & Config
1. Register the species in `cactus.config.json` under `speciesRegistry` (pathology, admission rule, `displayMode`, `feedbackScale`, `cultivarConversion`) and add its 4-level scale if distinct from `bleedScale`/`tangleScale`.
2. Document it in `docs/BOTANICAL_TAXONOMY.md` and map its 4 scale codes in `EDGINESS_TO_THORN_LEVEL` (`scripts/cactus_gen.py`).

## 2. Procedural Generators (Style Parity with `cactus_gen.py`)
1. Create `generators/<species>.py` exporting:
   - Specimen generator in `500x470` coordinates using `8.5px` `#161614` strokes and `_random_pot_base(...)`.
   - Botanical Cultivar generator (domesticated nursery form staying 100% inside the botanical metaphor).
   - Gazette mechanism & cultivar explainer SVGs.
2. If the species has a per-item evidence unit (like Cactus rejections or Vine cuttings), create a 4-axis procedural woodcut generator (mirroring `generators/cuttings.py`).

## 3. All Pipeline Touchpoints (Do Not Miss Any)
- `scripts/validate.py`: validate `cactus:speciesType`, evidence schema, and novel-manuscript minimum word count.
- `scripts/cactus_cli.py`: add `--species <type>` scaffolding in `new-work`.
- `scripts/make_cover.py`: route cover emblem to the new species generator.
- `scripts/make_vignettes.py` + `generators/vignettes.py`: pass `speciesType` and route vignette art.
- `scripts/build_books.py`: cover badge, species emblem, and evidence dossier in EPUB 3 & A5 PDF.
- `scripts/build_site.py`:
  - Market Table (`render_specimen_pot`), Cultivars Memorial Book, Gift Box (`gift_catalog`).
  - Specimen Sheet & Reading Room (use species-appropriate evidence view; hide Cactus-only rejection box when not applicable).
  - Visitor touch reactions (`reactAt` prefixes), Attractions Search (`search-index.json` + species dropdown).
  - Gazette Page 2, Wild Species Extravaganza showcase, Botanical Lab graphical decision box & disguise.
  - `llms.txt`, `llms-full.txt`, and `.well-known/agents.json`.
- `scripts/mail_templates.py`: add `mailto_work(..., species="<type>")` and wire into `/contribute/`, Tip Jar, and Lab.
- `content/pages/`: update `manifesto.md`, `greenhouse.md`, and `cactopedia.md`.

## 4. Cactus Mailroom Sync
- `mailroom/studio_ui.py`: add template option in `tool-new-work` and `#ed-species`, add evidence repeater + live woodcut preview, persist in `/api/work/save`, and update readiness check.
- `mailroom/repo_ops.py`: parse `Species-Type: <type>` on incoming `[WORK]` emails.

## 5. End-to-End Verification (Before Pushing)
1. Scaffold a temporary published specimen in `/tmp` via `CACTUS_CONTENT_ROOT=/tmp/test-species python3 scripts/cactus_cli.py new-work --species <type>`.
2. Confirm `validate.py` rejects invalid/incomplete evidence and passes valid evidence.
3. Run `python3 scripts/build.py`, `python3 -m unittest discover -s tests -v`, and `node --check` on extracted inline `<script>` blocks in both repos.
4. Visually inspect the Market Table, Specimen Sheet, Gazette Page 2, Cultivars Book, and Botanical Lab in a browser.
