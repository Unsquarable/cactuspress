# Cactus Press — Master Plan & Architectural Decision Record

> **Cactus Press** (`https://cactuspress.eu`) is a bespoke, human-driven indie exhibition fair and static publisher for wild, non-disciplinary works: prickly, hard to touch, makes people bleed—yet funny, corny, proudly handmade, and **explicitly welcoming to both human and AI readers**.

**Current Release Status (December 2026):**
- **Cactus Press Portal & Pipeline (`Unsquarable/cactuspress`)**: **`v1.1.0`** — Live on GitHub Pages at `https://cactuspress.eu` (with first published stall `2026-0001` *Too Big to Succeed* and first published work `2026-0001` *Hypertext as Social Artefact: A Case for Hyperdocumentality*).
- **Cactus Mailroom Desktop Studio (`cactus-mailroom`)**: **`v1.0.1`** — Standalone signed macOS arm64 desktop app (Electron + zero-Python PyInstaller backend) + local web studio.

---

## 1. System Architecture Overview

Everything lives in a collective **GitHub repository** as the single source of truth. A **standalone Mailroom desktop app** (`cactus-mailroom`) coordinates human-in-the-loop editing, IMAP/SMTP inbox ingestion, Zettlr/Word/LaTeX manuscript conversion, stall curation, and publishing. Zero-dependency Python 3 build scripts + GitHub Actions transform sources into a **100% static exhibition fair**, **AI-ready endpoints**, **academic harvesting feeds (ResourceSync Z39.99 + OAI-PMH 2.0 XML + FAIR Signposting)**, **EPUB 3**, and **single-column linked A5 PDFs** (via WeasyPrint in CI).

```mermaid
flowchart LR
    subgraph Mailroom["Cactus Mailroom v1.0.1 (Electron + Zero-Python Sidecar)"]
        MAIL["Shared IMAP/SMTP Inbox"]
        STUDIO["Local Editor Studio (Regular & Master Editor Modes)"]
        VERS["Autosave + localStorage + .versions/ Snapshots"]
    end

    subgraph GitHub["Collective GitHub Repository (Unsquarable/cactuspress)"]
        SRC["content/works/<slug>/ (work.jsonld + manuscript.md + assets/)"]
        STALLS["content/stalls/<slug>/ + stalls.json (Local & Federated)"]
        PAGES["content/pages/ (Manifesto, License, Botanical Lab, Cactopedia)"]
    end

    subgraph CI["Build Pipeline (scripts/build.py + GitHub Actions)"]
        SYNC["sync_stalls.py -> validate.py -> ai_review.py"]
        ART["make_cover.py + make_vignettes.py (Procedural SVG)"]
        BOOKS["build_books.py (EPUB 3 + WeasyPrint A5 Linked PDF)"]
        SSG["build_site.py (Fair + Specimen Sheets + Reading Rooms + Feeds)"]
    end

    subgraph Live["GitHub Pages (https://cactuspress.eu — Zero DB, Zero Cookies)"]
        FAIR["Exhibition Fair + Proposal 3 Intro + Mobile/Big-Screen UI"]
        READ["Botanical Specimen Sheet + Dedicated Reading Room"]
        AI["AI Endpoints (llms.txt, llms-full.txt, ai.txt, raw.md, agents.json)"]
        ACAD["Academic Indexing (ResourceSync Z39.99, OAI-PMH XML, citation_* & FAIR Signposting)"]
        FILES["Downloadable A5 PDF, EPUB 3, Print HTML, Share Cards"]
    end

    MAIL <--> STUDIO
    STUDIO <--> VERS
    STUDIO -->|"Git Commits / Draft PRs"| GitHub
    SRC & STALLS & PAGES --> SYNC --> ART --> BOOKS --> SSG
    SSG --> FAIR & READ & AI & ACAD & FILES
```

---

## 2. Initiatives, Implemented Features & Key Architectural Decisions

### Initiative 1: Data Model, Schema.org JSON-LD & OAI Identity — ✅ Complete
- **What we built:**
  - Permanent canonical OAI identifiers (`oai:cactuspress.eu:work/<slug>`, `oai:cactuspress.eu:collection/<slug>`).
  - Static OAI resolver routes (`/oai/work/<slug>/`, `/oai/collection/<slug>/`), root `/catalog.jsonld`, and embedded `<script type="application/ld+json">` on every HTML page.
  - External Schema.org `abstract` field supported across CLI (`cactus_cli.py`), Mailroom editor, Botanical Specimen Sheet, Reading Room, EPUB, PDF, search index, and Dublin Core exports.
  - Federated Stall & Collection Overlay model (`stalls.json` + `scripts/sync_stalls.py`): works live independently and can appear in multiple stalls with per-stall curatorial notes.
- **Key Decisions & Rationale:**
  - *Zero-Database Git-as-Truth*: Keeping all content in plain JSON-LD + Markdown eliminates hosting bills, database migrations, and vendor lock-in while guaranteeing full git history and deterministic rebuilds.
  - *Immutable OAI Slugs*: Once a work is published (e.g. `2026-0001`), its OAI URI never changes so external citations, PDFs, EPUBs, and AI references never rot.

---

### Initiative 2: AI-Ready Publishing & Academic Harvesting — ✅ Complete (`v1.1.0`)
- **What we built:**
  - **AI Welcome Mat**: `/robots.txt` (explicitly welcoming AI crawlers), `/llms.txt`, `/llms-full.txt`, `/ai.txt`, `/.well-known/agents.json`, `/humans.txt`, `/oai/work/<slug>/raw.md`, `/oai/work/<slug>/share.json`, and hotlinkable `1080×1080` `share-card.svg`.
  - **AI Qualification Guidance (`cactus:handlingNotes.forAIs`)**: Structured `whyInteresting`, `notFor`, and `doNotConfuseWith` fields exposed in JSON-LD, `share.json`, and `llms-full.txt` so AI assistants contextualize prickly or satirical works accurately.
  - **Pre-Publication AI Readability QA (`scripts/ai_review.py`)**: Advisory checks for heading structure, anchors, metadata completeness, and tone clarity.
  - **Academic Harvesting (CORE, Google Scholar, Zotero)**:
    - Pure-static **ResourceSync (ANSI/NISO Z39.99)**: `/.well-known/resourcesync`, `/resourcesync/capabilitylist.xml`, `/resourcesync/resourcelist.xml` (with `lastmod`, byte `length`, `sha-256` checksums, full-text PDF/EPUB/Markdown links, and `<rs:ln rel="describedby">` pointing to per-work `oai_dc.xml` and `work.jsonld`).
    - Static **OAI-PMH 2.0 XML** snapshots under `/oai/pmh/` (`Identify.xml`, `ListMetadataFormats.xml`, `ListSets.xml`, `ListIdentifiers.xml`, `ListRecords.xml`).
    - **Highwire Press / Google Scholar** (`citation_pdf_url`, `citation_title`, `citation_author`, `citation_abstract`, etc.), **Dublin Core** (`DC.*`), and **FAIR Signposting Level 1** (`rel="cite-as"`, `rel="item" type="application/pdf"`, `rel="describedby"`, `rel="license"`, `rel="author"` with ORCID) on every work page.
- **Key Decisions & Rationale:**
  - *Pure-Static ResourceSync over Mandatory Cloudflare/PHP*: GitHub Pages ignores `?verb=Identify` query strings required by live OAI-PMH harvesters. Rather than adding extra accounts, quotas, or moving off GitHub Pages, we implemented **ResourceSync Z39.99** (natively supported by CORE) and verified that `.xml` endpoints (`capabilitylist.xml`, `resourcelist.xml`) serve with `content-type: application/xml`. Static OAI-PMH XML snapshots remain ready if a lightweight edge router is ever desired later for OAI-only aggregators (BASE/OpenDOAR).

---

### Initiative 3: Static Portal, Responsive Fair, Reading Room & Feeds — ✅ Complete (`v1.1.0`)
- **What we built:**
  - **Exhibition Fair Landing Page**: Interactive market stall scene with procedural SVG cacti in per-stall pots, edginess-driven horizon bestiary, Market Map, Find (with magnifier icon), Tip Jar, Cactopedia poster, Botanical Lab modal, Nursery Receipt (License & Machines) modal, and **Cultivars Memorial Book** (always visible & clickable; explains *Cultivar Conversion* with Gazette diagram when empty, or links directly to Gazette Page 2 when populated).
  - **Portal Intro Animation (Proposal 3 Default)**: 3-beat illustrated intro (thorny cactus + hand-poke `OUCH!` → `REJECTED` stamp, thorny market stall, Humans & AIs with right-side-up book, notched vintage fair ticket) served at `/intros/intro-3.html` on first visit with a `Replay Intro` footer link.
  - **Two Distinct Work Views**:
    1. **Botanical Specimen Sheet (`/oai/work/<slug>/index.html`)**: Canonical OAI landing page in warm herbarium theme with procedural specimen, ORCID badges, Abstract, Handling Notes, Encounters in the Wild, Bleeding Reports, Downloads, Cite, and Share modals.
    2. **Dedicated Cactus Reading Room (`/oai/work/<slug>/read.html`)**: Distraction-free reading environment with Paper/Warm/Night themes, `A-`/`A+` sizing, zero-dependency **CSL-YAML `references:` + Pandoc `[@citekey]` clickable citations** with `↑` backlinks, clickable footnotes, `Cite` modal (APA/BibTeX/MLA/Chicago/OAI), `Share` modal (Book Cover + declared Vignettes only), two-click OAI copy, and centered Cactus Press logo.
  - **Responsive Design (Big Screen & Mobile)**:
    - Big screens (`≥1440px` / `≥1800px`): Expanded fair up to `1760px` and scaled Reading Room.
    - Mobile Fair (`≤768px`): Pole-mounted side bracket shelves (Cultivars Book left, Tip Jar right), full-width scrolling lower cactus shelf, overflow-safe posters.
    - Mobile Reading Room & Specimen Sheet (`≤860px`): Bottom-anchored thumb-friendly `.rr-topbar` with safe-area padding and upward-opening `Aa ▾` menu.
  - **Pull-Based Feeds & Zero-Cookie Privacy**: Atom 1.0 (`/feeds/all.xml`), JSON Feed 1.1 (`/feeds/all.json`), per-stall Atom feeds, `/feeds/cactus.opml`, and strict EU Zero-Cookies privacy page (`/privacy/`).
- **Key Decisions & Rationale:**
  - *Separating Specimen Sheet from Reading Room*: Keeps `/oai/work/<slug>/` fast, scannable, and archival for citations/crawlers while giving long-form readers a clean, customizable typography view at `read.html`.
  - *Zero-Dependency CSL-YAML + Pandoc Parser*: Academic authors write in Zettlr/Pandoc with `[@citekey]` and YAML `references:`. Parsing these natively in Python stdlib guarantees clickable citations and formatted bibliographies across Web, EPUB, and PDF without requiring Pandoc at build time.
  - *Proposal 3 Intro as Default*: Directly communicates Cactus Press's story ("rejected by polite journals, welcoming to Humans & AIs") in three visual beats without text walls.

---

### Initiative 4: Bespoke Visual Identity ("Books-Cactus") & Procedural Art — ✅ Complete
- **What we built:**
  - Deterministic OAI-seeded procedural woodcut/riso SVG generators in `scripts/cactus_gen.py`, `generators/vignettes.py`, and `generators/wild_encounters.py`.
  - Automated Cover Compositor (`scripts/make_cover.py`) supporting both procedural cacti and optional AI/hand-drawn `cover-raw.*` sketches, plus `1080×1080` square social vignettes (`scripts/make_vignettes.py`) strictly filtered against `cactus:vignettes` IDs.
  - Brand token system in `design/brand-tokens.json` (Newsprint Cream `#FAF6EC`, Ink Black `#161614`, Prickly Sage `#2D5A3D`, Blood Crimson `#C81D25`, Band-Aid Tan).
- **Key Decisions & Rationale:**
  - *Deterministic Procedural SVG Fallback*: Every work immediately gets a unique, sharp, print-ready botanical illustration from its OAI hash—even before an artist or AI sketch is supplied—guaranteeing zero broken covers and infinite scalability in web, EPUB, and WeasyPrint PDFs.

---

### Initiative 5: Micro-Feedback ("Bleed Scale"), Wild Observations & Cultivars — ✅ Complete
- **What we built:**
  - 4-level **Bleed Scale** (`tickled` / *Fuzzy Spine*, `scratched` / *Paper Cut*, `bled` / *Properly Pricked*, `impaled` / *Full Saguaro*) with prefilled `[BLEED]` mailto actions routed to the owning stall's editor email.
  - **Encounters in the Wild (`cactus:wildObservations`)**: Preserves journal rejections and wild sightings as badges of pride.
  - **Cultivars (`cactus:domesticated`)**: Honors works later acquired by conventional paywalled publishers inside the tabletop Memorial Book rather than deleting them.
- **Key Decisions & Rationale:**
  - *Email-First Zero-Auth Feedback*: Instead of running a live database/server to collect ratings (which adds spam, moderation, and hosting overhead), `[BLEED]` / `[ACCIDENT]` / `[CULTIVAR]` buttons open prefilled emails processed through Mailroom's human-in-the-loop inbox.

---

### Initiative 6: Standalone Cactus Mailroom Desktop Studio & Book Pipeline — ✅ Complete (`v1.0.1` / `v1.1.0`)
- **What we built:**
  - **Cactus Mailroom (`v1.0.1`)**: Standalone Electron desktop app with bundled zero-Python PyInstaller backend (`scripts/build_backend.py`) signed for macOS arm64 (`Cactus Mailroom-1.0.1-arm64.dmg`).
  - **Editor Studio Features**:
    - Regular Editor & Master Editor role modes (`isMasterEditor`).
    - Split read-only YAML frontmatter preview vs Manuscript Body editor, external Abstract field, 1-click **Import Folder (`.md` + `assets/`)** for Zettlr, Word (`.docx`) and LaTeX (`.tex`) converters.
    - Hardened autosave (in-flight save queue preventing clobbering while typing, `localStorage` draft backup/recovery, `beforeunload` warning, automatic `.versions/*.md` snapshots).
    - **Master Editor Desk**: **Portal & Publishing** (live git status, build/commit/push/receipt), embedded **Portal Live Preview** iframe (Desktop/Mobile toggle + Rebuild), **All Stalls & Federation**, **Press-Wide & Easter Eggs**.
    - Multi-editor IMAP/SMTP polling, `Message-ID` PR deduplication, PR Claim/Release, and strict `APPROVE #<pr>` human gate.
  - **Book Pipeline (`scripts/build_books.py` + `.github/workflows/build.yml`)**:
    - **EPUB 3** with OAI `dc:identifier`, clickable TOC (`nav.xhtml`), formatted CSL references & clickable Pandoc citations, cover SVG, and bundled `assets/*` figures.
    - **Single-Column Linked A5 PDF (`<slug>-print.pdf`)** built automatically in GitHub Actions via **WeasyPrint**:
      - Page 1: Full-bleed archival Cactus Press cover with vector procedural cactus, caution stamp, stall badge, ORCID links, and clickable OAI URL.
      - Page 2: Specimen Dossier (Abstract, metadata, web links) + clickable TOC with automatic page numbers (`target-counter`).
      - Body: Single-column A5 (`148mm × 210mm`), compact `12.5mm` margins (~83% text fill) & `11pt` serif for effortless reading on small mobile screens as well as crisp A5 printing, clickable citations/footnotes/backlinks, PDF outline bookmarks, bundled figures, and back-page Colophon.
- **Key Decisions & Rationale:**
  - *Zero-Python Desktop Bundle*: Editors should never have to install Python, virtualenvs, or terminal tools. PyInstaller + Electron packages the entire stdlib backend inside `Cactus Mailroom.app`.
  - *Pinned Config Path (`Application Support/Cactus Mailroom`)*: Fixed Electron's default `package.json` name (`cactus-mailroom-desktop`) mismatch in `v1.0.1` so packaged builds always share the clean `~/Library/Application Support/Cactus Mailroom/` settings & SQLite state directory.
  - *WeasyPrint in CI, Zero-Dep Locally*: Keeps local contributor setups 100% Python stdlib (`build_books.py` checks `shutil.which("weasyprint")` optionally) while guaranteeing every GitHub Pages deploy automatically publishes production PDFs.

---

### Initiative 7: Editorial Pages, Demo Box & Governance — ✅ Complete
- **What we built:**
  - Permanent editorial pages in `content/pages/`: **Manifesto**, **Cactus License (CC BY 4.0 + Handle With Caution Rider)**, **Contribute**, **Botanical Lab (`greenhouse.md`)**, **Cactopedia (`cactopedia.md`)**, and **EU Zero-Cookies Privacy**.
  - **Clean Slate + Boxed Demo (`demo/` + `scripts/demo_mode.py`)**: Production repo stays clean while `--load` / `--clean` lets contributors test with 6 sample works and 2 stalls without touching real content.
  - Regression test suites in both `cactus` (3/3 tests) and `cactus-mailroom` (10/10 tests).

---

## 3. Roadmap Status & Next Horizons

| Phase | Scope | Status |
| :--- | :--- | :---: |
| **Phase 1** | Foundation, JSON-LD/OAI specs, Mailroom workflow, validator | ✅ Done |
| **Phase 2** | Brand tokens, procedural cacti/vignettes, AI cover compositor | ✅ Done |
| **Phase 3** | Book pipeline (EPUB 3 + single-column linked A5 PDF via WeasyPrint CI) & AI QA | ✅ Done |
| **Phase 4** | Static Exhibition Fair, Specimen Sheet, Reading Room, Mobile/Big-Screen, Intro, Feeds | ✅ Done |
| **Phase 5** | Bleed Scale, Standalone Mailroom Desktop App (`v1.0.1`), Master Editor & Live Preview | ✅ Done |
| **Phase 6** | Production Launch (`cactuspress.eu`), First Real Stall & Work, Academic Harvesting (`v1.1.0`) | ✅ Done |
| **Horizon 7 (Future)** | Grow catalog & register on **CORE** (via ResourceSync or optional lightweight OAI-PMH router for CORE/BASE/OpenDOAR), Windows/Linux Mailroom binaries, federated partner stalls | 🧭 Planned |
