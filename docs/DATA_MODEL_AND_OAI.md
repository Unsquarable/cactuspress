# Cactus Data Model, OAI & AI-Ready Specification

Every published entity in Cactus is stored and served as **static Schema.org JSON-LD** anchored by a persistent **OAI identifier**. No runtime database is required.

---

## 1. OAI Identifier Standard (Opaque IDs & Canonical URLs)

All works and collections carry a canonical, title-independent Open Archives Initiative (OAI) URI using sequential opaque IDs (`YYYY-NNNN`) so titles can evolve without ever breaking links:

```text
oai:<domain>:<entity-type>/<YYYY-NNNN>
```

Examples (configured in `cactus.config.json`):
- Work: `oai:cactuspress.eu:work/2026-0001` → served directly at `/oai/work/2026-0001/`
- Collection: `oai:cactuspress.eu:collection/2026-0001` → served directly at `/oai/collection/2026-0001/`
- Section anchor (for exact human & AI citations): `oai:cactuspress.eu:work/2026-0001#sec-2`

### Resolution & Syndication
- Every static portal build serves works directly at `/oai/work/<id>/` (with `raw.md`, `work.jsonld`, `share.json`, `share-card.svg`, and `<id>.epub`) and collections at `/oai/collection/<id>/` (with `collection.jsonld`, `feed.xml`, and `feed.json`).
- Every exported **EPUB 3** embeds the OAI in `dc:identifier`; every **Print PDF** prints the OAI and resolver QR code in the colophon.

---

## 2. Schema.org JSON-LD Structure

### Works (`content/works/<slug>/work.jsonld`)
Uses `@context` combining `https://schema.org` with a small `cactus` namespace (`https://cactuspress.eu/ns#`) for Cactus-specific extensions:
- `@id`: Canonical OAI identifier (`oai:cactuspress.eu:work/<slug>`)
- `@type`: `Book` | `CreativeWork` | `Article` | `VisualArtwork`
- `identifier`: OAI identifier (`PropertyValue` or string)
- `license`: Canonical Creative Commons URL (e.g., `https://creativecommons.org/licenses/by/4.0/`)
- `cactus:licenseRider`: Human/AI-readable *"Handle With Caution"* Cactus rider
- `cactus:aiReadiness`: Explicit AI-reader metadata:
  - `aiWelcome`: `true`
  - `rawMarkdownUrl`: `/works/<slug>/raw.md`
  - `toneNotes`: Plain-language note on irony/satire/corny humour so AI readers don't misread dry wit
  - `lastAiReview`: Date & pass status of `cactus ai-review`
- `interactionStatistic`: Array of Schema.org `InteractionCounter` objects tracking:
  - **Human Readers** (`cactus:HumanReadAction`)
  - **AI Readers** (`cactus:AIReadAction`)
  - **Bleed Scale Votes** (`cactus:BleedTickled`, `cactus:BleedScratched`, `cactus:BleedBled`, `cactus:BleedImpaled`)
- `cactus:edginess`: Computed summary (`score` 1.0–4.0, `label`, `dominantLevel`)
- `sameAs`: Flat list of external republication URLs
- `cactus:spread`: Rich array of external republications mapped by the standalone Mailroom for the **Animated Spreading Cactus Cluster**:
  ```json
  {
    "platform": "Internet Archive",
    "url": "https://archive.org/details/hello-thorns",
    "audienceCount": 312,
    "audienceMetric": "downloads",
    "counterSource": "api",
    "lastChecked": "2026-11-26",
    "growthStage": "flowering",
    "animation": "bloom-pop"
  }
  ```

### Collections (`content/collections/<slug>/collection.jsonld`)
- `@id`: `oai:cactuspress.eu:collection/<slug>`
- `@type`: `["Collection", "ItemList"]`
- `name`, `description` (editorial intro), `about` (theme), `keywords` (tags)
- `itemListElement`: Ordered array of `ListItem` objects where:
  - `position`: 1-based integer
  - `item`: `{ "@id": "oai:cactuspress.eu:work/<slug>" }`
  - `description`: **Dedicated curatorial description for this work inside this specific collection**

---

## 3. Portal Animation Contract (Spreading Cactus Cluster)

Because the portal is 100% static, animations are driven purely from `cactus:spread` in each work's `work.jsonld` (embedded in the page's `<script type="application/ld+json">`):

| `growthStage` | Audience Threshold | `animation` Token | Visual Behaviour |
| :--- | :--- | :--- | :--- |
| `seedling` | `< 50` (or uncounted) | `sway-soft` | Tiny potted sprout gently swaying |
| `pad` | `50 – 249` | `pad-pulse` | Prickly cactus pad pulsing with tiny spines |
| `flowering` | `250 – 999` | `bloom-pop` | Desert flower blooming atop the pad |
| `bleeding-cluster` | `1000+` | `bleed-drip` | Multi-pad cluster with slow crimson blood-drop animation |

Each pad links to its external `url`, displays the `platform` name and `audienceCount` (`audienceMetric`), and respects `prefers-reduced-motion`.

---

## 4. AI-Ready Static Endpoints

Every static site build emits:
- `/robots.txt` — Explicitly welcomes AI crawlers & agents and links to `/llms.txt`.
- `/llms.txt` & `/llms-full.txt` — Structured directory of Cactus, Manifesto, Collections, Works, OAI resolution, and the `GET /api/bleed` endpoint for `reader=ai`.
- `/works/<slug>/raw.md` — Clean Markdown with YAML/JSON-LD frontmatter and `#sec-N` anchors.
- `/catalog.jsonld` — Complete static `@graph` of publisher, works, and collections.
- `/feeds/all.xml`, `/collections/<slug>/feed.xml`, `/feeds/cactus.opml` — Pull-based static subscriptions.
