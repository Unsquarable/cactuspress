# Wild Species, Botanical Lab & Wild Species Q&A

Cactus Press is **not** a conventional academic publisher — it is an exhibition fair for **wild, rare, non-disciplinary botanical specimens** representing different distorting pressures of academic publishing.

## 1. The Two Wild Species

### Wild Cacti (`cactus`) — *Sharp & Rejected*
- **What it represents:** Standalone, unclassifiable, prickly works rejected or desk-rejected by polite disciplinary venues.
- **Evidence:** Documented **Encounters in the Wild** (`cactus:wildObservations`: `stepped_on`, `sat_on`, `hugged`, `dropped_in_lap`, `tripped_into`).
- **Scale:** 4-level **Bleed Scale** (`tickled` / *Fuzzy Spine*, `scratched` / *Paper Cut*, `bled` / *Properly Pricked*, `impaled` / *Full Saguaro*).
- **Cultivar Form:** Grafted onto institutional rootstock, bred thornless, wearing a polite bow tie.

### Wild Vines (`vine`) — *Stretched Across Papers*
- **What it represents:** Self-censored or overly stretched core arguments split across multiple papers, chapters, talks, or interventions so that no single venue ever saw the full picture.
- **Manuscript Rule:** The `manuscript.md` of a published Wild Vine is an **original, unpublished Introduction** (≥20 words) that finally states the hidden thesis uniting the scattered works.
- **Evidence:** A structured **Trail of Cuttings** (`cactus:vineTrail`, ≥3 cuttings across ≥2 distinct venues or years), each illustrated by a deterministic 4-axis **Cutting Woodcut** (`generators/cuttings.py`: `tool`, `vessel`, `state`, `stamp`).
- **Visual Form:** Tangela-inspired thorny potted vines climbing rustic stakes on the Market Table (`generators/vines.py`), scaling canopy height and coils with cutting count.
- **Scale:** 4-level **Tangle Scale** (`tendril` / *Single Tendril*, `entangled` / *Mildly Entangled*, `rootbound` / *Root-Bound*, `canopy` / *Full Canopy*).
- **Cultivar Form:** Pruned into a tidy glossy hanging pot with a crimson satin ribbon and one polite flowering tendril.

## 2. The Botanical Lab (`← BOTANICAL LAB`)

Accessible from the fair sign (**`← BOTANICAL LAB`**) and `/greenhouse/`:
- **Step 1 — Illustrated Species Choice:** Visitors choose between big visual decision cards (*Sharp & Rejected* vs. *Stretched Across Papers*) above the fold; selecting one smoothly scrolls to that species' verification checklist.
- **Step 2 — Interactive Disguise Test:**
  - *Wild Cactus:* Ticking *Encounter in the Wild* pops off the impostor's fake mustache.
  - *Wild Vine:* Ticking the 6-point checklist (including *Human & AI Legible*) pops off the impostor's bowler hat & fake glasses.
- **Step 3 — Prefilled Submission:** Slams the **`VERIFIED WILD`** stamp and generates a species-specific `[WORK] [CACTUS]` or `[WORK] [VINE]` email draft.

## 3. Wild Species Q&A (`/cactopedia/`) & Cultivars

- Linked via the right-pole fair poster (**`EXTRAVAGANZA! · WILD · SPECIES & Q&A`**) and footer (**`Wild Species (Q&A)`**).
- Provides an illustrated `FAQPage` JSON-LD glossary for both humans and AI agents.
- **Cultivars Memorial Book** sits in the lower-left floor dock (`.left-props-dock`) beside the `TIPS` jar, honoring domesticated Cactus & Vine specimens without deleting them.
