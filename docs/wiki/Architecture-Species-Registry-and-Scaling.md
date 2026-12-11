# Architecture, Declarative Species Registry & Scaling (`v1.2.0`)

Cactus Press is engineered to stay **zero-dependency Python 3 stdlib** while scaling cleanly to new wild species, hundreds of works, and federated editorial stalls.

## 1. Declarative Species Registry (`species/`)

Instead of scattering `if species == ...` branches across builders, every wild species is defined once as a `SpeciesDefinition` subclass in `species/`:

- [`species/base.py`](../../species/base.py) — Abstract contract: `validate()`, `scaffold_fields()`, `render_specimen_svg()`, `render_cultivar_svg()`, `render_evidence_html()`, `render_evidence_xhtml()`, `evidence_toc_entry()`, `render_evidence_md()`, `search_metadata()`, `mail_template()`, and declarative metadata (`scale_key`, `scale_noun`, `touch_prefixes`, etc.).
- [`species/cactus.py`](../../species/cactus.py) — `CactusSpecies` (`CACTUS_SPECIES`).
- [`species/vine.py`](../../species/vine.py) — `VineSpecies` (`VINE_SPECIES_DEF`).
- [`species/__init__.py`](../../species/__init__.py) — Exports `ENGINE_VERSION = "1.2.0"`, `SPECIES_REGISTRY`, `get_species()`, `all_species()`, and `register_species()`.

All 8 pipeline scripts (`validate.py`, `cactus_cli.py`, `make_cover.py`, `generators/vignettes.py`, `build_books.py`, `mail_templates.py`, `build_site.py`) resolve behavior polymorphically through `get_species(work)`. See `.agents/skills/add-wild-species/SKILL.md` for the full runbook to add a third species.

## 2. Modular Portal Package (`portal/`) & Lazy Catalogue Search

`scripts/build_site.py` is now a thin **146-line orchestrator** delegating to focused modules inside `portal/` (named `portal/` to avoid shadowing Python's stdlib `site` module):

- `portal/css.py` — Books-Cactus & Fair stylesheet (`build_css(tokens)`).
- `portal/markdown.py` — Shared Markdown, CSL-YAML references, and Pandoc citation renderer (reused by both the portal and `scripts/build_books.py`).
- `portal/common.py` — `PortalContext`, `page_shell`, share-card SVG, and Atom/JSON feed builders.
- `portal/standalone.py` — Manifesto, License, Privacy, Cactopedia, Style Guide, 404, and Gift Box pages.
- `portal/work_pages.py` — Per-work Botanical Specimen Sheet, Reading Room, `oai_dc.xml`, `share.json`, and asset bundling.
- `portal/harvesting.py` — Collections, Atom/JSON/OPML feeds, Horticulturalists board, AI manifests, OAI-PMH 2.0 XML, and ResourceSync Z39.99.
- `portal/fair.py` + `portal/assets/fair.js` — Exhibition Fair (`index.html`), modals, Cultivars album, and standalone JS verified directly with `node --check`.
- **Lazy `search-index.json`**: `index.html` no longer inlines the full search catalog JSON. Opening the `FIND` modal triggers `ensureSearchIndexLoaded()`, fetching and caching `search-index.json` on demand so initial page weight stays constant as the archive grows.

## 3. Content-Hash Incremental Build Cache (`scripts/build_cache.py`)

- Computes a SHA-256 fingerprint over `work.jsonld`, `manuscript.md`, `assets/*`, shared config/tokens, and `ENGINE_VERSION`, stored in `dist/.cache/<stage>-<slug>.sha256`.
- Wired into `make_cover.py`, `make_vignettes.py`, `build_books.py`, and `build.py`.
- Unchanged works skip expensive SVG, EPUB 3, and WeasyPrint PDF rebuilds automatically. Pass `--force` (`python3 scripts/build.py --force`) to rebuild everything from scratch.

## 4. Horticulturalists Editorial Board (`/horticulturalists/`)

- Driven by `content/horticulturalists.jsonld` and rendered procedurally via `generators/horticulturalists.py`.
- Supports multi-row staggered scaling (3 → 5 → 12–20+ board members) with interactive magnifying-glass inspection, ORCID/Scholar links, and structured JSON-LD (`/horticulturalists.jsonld`).

## 5. Automated Verification Suite (36 Tests)

Run all tests across both repositories back-to-back:

```bash
# Cactus Press (26 tests: validation, generators, CLI/converters, E2E portal, XML/EPUB/JS/cache)
python3 -m unittest discover -s tests -v

# Cactus Mailroom (10 tests: parser, daemon, trust gate, triage, federated stalls)
PYTHONPATH=../cactus-mailroom python3 -m unittest discover -s ../cactus-mailroom/tests -v
```
