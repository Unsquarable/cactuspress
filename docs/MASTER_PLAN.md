# Cactus Press — Master Plan, Audit & Architectural Decision Record

> **Cactus Press** (`https://cactuspress.eu`) is a bespoke, human-driven indie exhibition fair and static publisher for wild, non-disciplinary works: prickly, hard to touch, tangled across venues—yet funny, corny, proudly handmade, and **explicitly welcoming to both human and AI readers**.

**Current Release & Health Status (December 2026):**
- **Cactus Press Portal & Engine (`Unsquarable/cactuspress`)**: **`v1.2.0` (`ENGINE_VERSION = "1.2.0"`)** — Live on GitHub Pages at `https://cactuspress.eu`. Multi-species declarative architecture (**Wild Cacti + Wild Vines**), modular `portal/` package (`scripts/build_site.py` reduced from 9,732 to 146 lines + standalone `portal/assets/fair.js`), **Horticulturalists Editorial Board**, SHA-256 incremental build cache, lazy-loaded catalogue search, and **27/27 automated tests passing**.
- **Cactus Mailroom Desktop Studio (`Unsquarable/cactus-mailroom`)**: **`v1.0.4+`** — Cross-platform Electron desktop studio (macOS arm64/x64, Windows, Linux) with extracted static frontend (`mailroom/ui/studio.html`, `studio.css`, `studio.js`) and `mailroom/work_store.py` (`studio_ui.py` reduced from 7,118 to 2,155 lines), bundled `cactuspress-engine` (`scripts/`, `generators/`, `species/`, `portal/`), zero-Python PyInstaller backend, guided ZIP import/export, live Zettlr external-editor sync, auto-update notifications, Wild Vine Trail of Cuttings editor, and **11/11 automated tests passing**.
- **GitHub Project Board**: Tracked across both repositories on [`Unsquarable` Project #2 (`Cactus Press`)](https://github.com/orgs/Unsquarable/projects/2).

---

## 1. System Architecture Overview

Everything lives in collective **GitHub repositories** as the single source of truth. The standalone **Cactus Mailroom** desktop app (`cactus-mailroom`) bundles `cactuspress-engine` and coordinates human-in-the-loop editing, IMAP/SMTP inbox ingestion, live Zettlr sync, Word/LaTeX conversion, stall curation, and publishing. Zero-dependency Python 3 stdlib scripts + GitHub Actions transform content into a **100% static exhibition fair**, **AI-ready endpoints**, **academic harvesting feeds (ResourceSync Z39.99 + OAI-PMH 2.0 XML + FAIR Signposting)**, **EPUB 3**, and **single-column linked A5 PDFs** (via WeasyPrint in CI).

```mermaid
flowchart LR
    subgraph Mailroom["Cactus Mailroom v1.0.4+ (Electron + Zero-Python Sidecar + Zettlr Sync)"]
        MAIL["Shared IMAP/SMTP Inbox"]
        STUDIO["Local Editor Studio (Wild Cactus + Wild Vine + Cutting Woodcuts)"]
        IMPORT["Guided ZIP Config/Work Import & Auto-Update"]
    end

    subgraph GitHub["Collective GitHub Repositories (Unsquarable/cactuspress + cactus-mailroom)"]
        SRC["content/works/<slug>/ (work.jsonld + manuscript.md + assets/)"]
        STALLS["content/stalls/<slug>/ + stalls.json (Local & Federated)"]
        BOARD["content/horticulturalists.jsonld + content/pages/ + content/world/"]
    end

    subgraph Engine["Declarative Engine v1.2.0 (species/ + portal/ + scripts/build_cache.py)"]
        REG["species/ Registry (SpeciesDefinition: CactusSpecies, VineSpecies)"]
        CACHE["SHA-256 Content-Hash Cache (dist/.cache/, --force bypass)"]
        SYNC["sync_stalls.py -> validate.py -> ai_review.py"]
        ART["make_cover.py + make_vignettes.py (Procedural SVG)"]
        BOOKS["build_books.py (EPUB 3 + WeasyPrint A5 Linked PDF)"]
        SSG["build_site.py + portal/css.py (Fair + Reading Rooms + Feeds + Search)"]
    end

    subgraph Live["GitHub Pages (https://cactuspress.eu — Zero DB, Zero Cookies)"]
        FAIR["Exhibition Fair (Pole-to-Pole Shelves + Lower Props Dock + Lazy FIND)"]
        READ["Botanical Specimen Sheet + Reading Room + Trail of Cuttings"]
        HORT["Horticulturalists Editorial Board (/horticulturalists/)"]
        AI["AI Endpoints (llms.txt, llms-full.txt, ai.txt, raw.md, agents.json)"]
        ACAD["Academic Indexing (ResourceSync Z39.99, OAI-PMH XML, FAIR Signposting)"]
    end

    MAIL <--> STUDIO
    IMPORT --> STUDIO
    STUDIO -->|"Git Commits / Draft PRs"| GitHub
    SRC & STALLS & BOARD --> SYNC --> ART --> BOOKS --> SSG
    REG -.-> SYNC & ART & BOOKS & SSG
    CACHE -.-> ART & BOOKS
    SSG --> FAIR & READ & HORT & AI & ACAD
```

---

## 2. Initiatives, Implemented Features & Key Architectural Decisions

### Initiative 1: Data Model, Schema.org JSON-LD & OAI Identity — ✅ Complete
- **Implemented:**
  - Permanent canonical OAI identifiers (`oai:cactuspress.eu:work/<slug>`, `oai:cactuspress.eu:collection/<slug>`).
  - Static OAI resolver routes (`/oai/work/<slug>/`, `/oai/collection/<slug>/`), root `/catalog.jsonld`, and embedded `<script type="application/ld+json">` on every HTML page.
  - Offline ISO 7064 (MOD 11-2) ORCID validation in `scripts/validate.py`.
  - External Schema.org `abstract` field across CLI, Mailroom, Specimen Sheet, Reading Room, EPUB 3, A5 PDF, search index, and Dublin Core exports.
  - Decoupled content root via `scripts/cactus_paths.py` (`CACTUS_CONTENT_ROOT`), enabling external content folders, Mailroom bundling, and isolated `/tmp` E2E tests.
- **Decisions:** Zero-database Git-as-truth; immutable OAI slugs; federated stall overlays (`stalls.json` + `scripts/sync_stalls.py`).

### Initiative 2: Multi-Species Botanical Taxonomy & Declarative Registry (`v1.2.0`) — ✅ Complete (`#3`)
- **Implemented:**
  - **Wild Cacti (`species/cactus.py`)**: Sharp, standalone non-disciplinary works rejected by polite venues; 4-level **Bleed Scale** (`tickled` → `impaled`), Encounters in the Wild, and thornless bow-tie **Cactus Cultivars**.
  - **Wild Vines (`species/vine.py`)**: Self-censored or stretched arguments split across multiple papers, chapters, talks, or interventions. Published Wild Vines consist of an **original, unpublished Introduction** (`manuscript.md`) uniting a structured **Trail of Cuttings** (`cactus:vineTrail`, ≥3 cuttings across ≥2 venues/years) with 4-axis procedural **Cutting Woodcuts** (`generators/cuttings.py`: `tool`, `vessel`, `state`, `stamp`), 4-level **Tangle Scale** (`tendril` → `canopy`), Tangela-inspired thorny potted vines climbing rustic stakes (`generators/vines.py`), and glossy hanging-pot **Vine Cultivars** with a crimson satin ribbon and one flowering tendril.
  - **Declarative `species/` Package**: `SpeciesDefinition` base contract (`validate`, `scaffold_fields`, `render_specimen_svg`, `render_cultivar_svg`, `render_evidence_html`, `render_evidence_xhtml`, `evidence_toc_entry`, `render_evidence_md`, `search_metadata`, `mail_template`) + `SPECIES_REGISTRY` + `register_species()`. Eliminated scattered `if is_vine:` flags across all 8 pipeline scripts.
  - **Workspace Rules & Runbooks**: Added `GEMINI.md` invariants and `.agents/skills/add-wild-species/SKILL.md` so future wild species can be added cleanly without drift.
- **Decisions:** Declarative polymorphic species over scattered flags; 100% botanical metaphors across all UI copy; shared `500×470` / `8.5px` ink visual parity across all procedural flora.

### Initiative 3: Horticulturalists Editorial Board — ✅ Complete
- **Implemented:**
  - Dedicated editorial board data (`content/horticulturalists.jsonld`) and permanent page (`/horticulturalists/`) + `/horticulturalists.jsonld` + Gazette Page 4 preview + sitemap & AI manifest links.
  - Procedural early-20th-century botanical lab group photograph (`generators/horticulturalists.py`) outside *The Cactus Botanical Lab* with thorny dome architecture, desert-travel garments, custom researcher avatars (Alessio Antonini, Sam Brooker, Sally Blackburn-Daniels), scalable multi-row layout (3 → 5 → 12–20+ members), and interactive magnifying-glass inspection (click on desktop, drag on mobile) with ORCID, Google Scholar, and website links.
- **Decisions:** Ground the non-disciplinary project in verifiable academic stewardship for both human visitors and AI crawlers without breaking the handmade botanical aesthetic.

### Initiative 4: Static Portal, Fair Table UX, Modular CSS & Lazy Search — ✅ Complete (`#3`, `#4`)
- **Implemented:**
  - **Exhibition Fair**: Lower-left `.left-props-dock` (`TIPS` jar + always-visible `CULTIVARS` book mirroring `.basket-dock`), pole-to-pole synchronized scrolling across both shelves, centered basket (`Drag here to take home`), species-aware visitor touch reactions (`SPECIES_TOUCH_PREFIXES`), and upgraded multi-species **Botanical Lab** with illustrated decision boxes above the fold and zero horizontal scroll.
  - **Modular Portal CSS (`portal/css.py`)**: Extracted ~2,672 lines of CSS out of `scripts/build_site.py` (reducing `build_site.py` by ~28% while avoiding Python's stdlib `site` module name).
  - **Lazy-Loaded Catalogue Search (`FIND`)**: Stopped inlining `search-index.json` into `index.html`; `FIND` now fetches `search-index.json` on first modal open and filters across title, author, cuttings, species, stall, edginess, and cultivar status.
  - **AI-Ready & Academic Harvesting**: `/robots.txt`, `/llms.txt`, `/llms-full.txt`, `/ai.txt`, `/.well-known/agents.json`, `/humans.txt`, ResourceSync Z39.99 (`/.well-known/resourcesync`, `/resourcesync/capabilitylist.xml`, `/resourcesync/resourcelist.xml`), static OAI-PMH 2.0 XML (`/oai/pmh/`), Highwire/Dublin Core meta tags, FAIR Signposting, Atom 1.0, JSON Feed 1.1, and OPML.

### Initiative 5: Incremental Content-Hash Build Cache & Book Pipeline — ✅ Complete (`#4`)
- **Implemented:**
  - **SHA-256 Incremental Build Cache (`scripts/build_cache.py`)**: Hashes `work.jsonld`, `manuscript.md`, `assets/*`, shared config/tokens, and `ENGINE_VERSION` into `dist/.cache/<stage>-<slug>.sha256`. Unchanged works skip cover, vignette, EPUB 3, and WeasyPrint PDF rebuilds automatically; `--force` bypasses the cache.
  - **EPUB 3 + Single-Column Linked A5 PDF (`scripts/build_books.py`)**: Validated EPUB 3 zip/XML (including Trail of Cuttings XHTML with `&#183;` numeric entities and bundled `assets/*`) + single-column A5 print/PDF optimized for small screens and crisp A5 printing.

### Initiative 6: Standalone Cactus Mailroom Desktop Studio (`v1.0.4+`) — ✅ Complete
- **Implemented:**
  - Cross-platform GitHub Actions release builds (macOS arm64/x64, Windows, Linux) + zero-cost GitHub Releases auto-update check.
  - Bundled `cactuspress-engine` git submodule so Mailroom can compile portals standalone without a separate repo checkout.
  - Guided first-run ZIP import/export (config + works folder with target path selection), live Zettlr/external-editor file sync, and full Wild Vine + Trail of Cuttings repeater with live inline Cutting Woodcut previews.

### Initiative 7: Comprehensive Automated Testing — ✅ Complete
- **Implemented:** **36/36 automated tests** across both repos:
  - `cactuspress` (26 tests): `tests/test_cactus.py`, `tests/test_validation.py`, `tests/test_generators.py`, `tests/test_converters_and_cli.py`, `tests/test_e2e_portal.py` (including strict XML validation of EPUB 3, OAI-PMH, ResourceSync, Atom, OPML, sitemap, `node --check` on inline JS across 6 pages, and incremental cache verification).
  - `cactus-mailroom` (10 tests): `tests/test_mailroom.py`.

---

## 3. Roadmap Status & Next Horizons

| Phase / Issue | Scope | Status |
| :--- | :--- | :---: |
| **Phases 1–6** | Foundation, JSON-LD/OAI, Procedural Art, EPUB 3 + A5 PDF, Static Fair, Mailroom `v1.0.4`, Launch (`cactuspress.eu`), Academic Harvesting | ✅ Done |
| **Phase 7 (`cactus-mailroom#3`)** | Multi-Species Taxonomy (Wild Vines + Trail of Cuttings + Cutting Woodcuts) & Horticulturalists Editorial Board | ✅ Done |
| **Phase 8 (`cactuspress#3`, `#4`)** | Declarative `species/` Registry, `portal/css.py` modularization, SHA-256 Incremental Build Cache, Lazy `search-index.json`, 36-Test Suite | ✅ Done |
| **Phase 9 (`cactuspress#2`)** | Full modularization of `scripts/build_site.py` (9,732 → 146 lines across `portal/*` + `portal/assets/fair.js`), deduplicated `portal/markdown.py`, and Mailroom UI extraction (`mailroom/ui/studio.{html,css,js}` + `mailroom/work_store.py`) + 38-test suite | ✅ Done |
| **Horizon 10 (`cactus-mailroom#1`)** | Tag Mailroom `v1.1.0` desktop release (with Wild Vines + `v1.2.0` engine) & live QA of distributed multi-editor IMAP/SMTP + federated stall PR workflows | 🧭 Planned |
| **Horizon 11 (`cactuspress#1`)** | Register growing archive on **CORE** (via ResourceSync) and optional lightweight Cloudflare Worker OAI-PMH 2.0 router for BASE / OpenDOAR | 🧭 Planned |
