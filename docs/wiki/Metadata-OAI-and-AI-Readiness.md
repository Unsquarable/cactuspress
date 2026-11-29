# Metadata, OAI & AI-Readiness

Every Cactus Press work is a static folder under `content/works/<slug>/` anchored by an opaque **Open Archives Initiative (OAI)** identifier:

```text
oai:cactuspress.eu:work/2026-0001
```

## Work Directory Structure

```text
content/works/2026-0001/
├── work.jsonld          # Canonical Schema.org + cactus:* metadata
├── manuscript.md        # Markdown body with YAML frontmatter
├── cover.svg            # Optional custom cover (.svg, .png, .jpg, .webp)
└── assets/              # Optional work-local images/files copied into dist/site/oai/work/<slug>/assets/
```

## Key `work.jsonld` Extensions

- `cactus:publicationStatus`: `draft` | `in-review` | `published` | `archived` (new works default to `draft` and are excluded from production builds until set to `published`).
- `cactus:lastModified` & `cactus:revision`: UTC timestamp and monotonic integer bumped on every Mailroom save.
- `cactus:aiReadiness`: `aiWelcome`, `toneNotes`, `qaPass`, and `handlingNotes` (`forHumans` and `forAIs`).
- `cactus:editorialEncounter`: Field encounter tale plus parametric sketch config (`incident`, `victim`, `setting`, `reaction`) rendered by `generators/wild_encounters.py` using the work's exact OAI cactus species.
- `cactus:vignettes`: Parametric 1080×1080 woodcut/riso cards (`backdrop`, `base`, `accessory`, `companion`, `callout`, `sceneSentence`, `postText`) composed by `generators/vignettes.py` around the work's untouched OAI cactus (`generate_cactus_group(oai, ...)`).
- `cactus:bleedSummary`, `cactus:spreads`, `cactus:domesticated`: Static reader feedback, republication spread clusters, and cultivar notices.

## AI-Ready Endpoints Built into `dist/site/`

- `/llms.txt` — Press index, Cactopedia pointer, and direct links to all works and `raw.md` files.
- `/style-guide/ai-guide.md` — House voice, palette, and semantically annotated SVG spec for AI assistants.
- `/oai/work/<slug>/raw.md` & `/oai/work/<slug>/work.jsonld` — Clean machine-readable full text and Schema.org metadata.
- `/oai/work/<slug>/book.epub` & `/oai/work/<slug>/print.html` — Portable offline reading & print editions.
