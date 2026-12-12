# Cactus Press — Multi-Species Botanical Taxonomy

**Cactus Press** (`https://cactuspress.eu`) is the umbrella brand and exhibition fair for **wild, non-disciplinary academic species** — each species representing a distinct vice or distorting behaviour of conventional academic publishing.

Rather than forcing every pathology of scholarly publishing into a single mould, **The Botanical Lab** maintains an extensible **`speciesRegistry`** in [`cactus.config.json`](../cactus.config.json). New species can be added cleanly as new publishing distortions are identified.

---

## Species 1: Wild Cactus (`cactus:speciesType: "cactus"`)

- **Academic Pathology Addressed:** Disciplinary gatekeeping and polite rejection of sharp, unclassifiable, or uncomfortable ideas that fall between departments.
- **Botanical Lab Admission Rule:** At least one documented **Encounter in the Wild** (`cactus:wildObservations`) — a desk-rejection, peer-review injury, or bewildered editorial letter proving the work actually pricked someone outside the lab.
- **Exhibition Fair Display:** Potted deterministic procedural cactus seated on the stall's wooden market table.
- **Reader Feedback Scale (Bleed Scale):**
  1. `tickled` — **Fuzzy Spine**
  2. `scratched` — **Paper Cut**
  3. `bled` — **Properly Pricked**
  4. `impaled` — **Full Saguaro**
- **Cultivar Conversion (Memorial of Lost Species):** When a verified wild cactus is later accepted by a conventional publisher — *grafted, bred thornless, dressed in a bow tie, and sold behind a paywall as a polite ornamental plant*.

---

## Species 2: Wild Vine (`cactus:speciesType: "vine"`)

- **Academic Pathology Addressed:** Academic **self-censorship and fragmentation** — when researchers avoid stating what they truly value head-on, stretching a single core argument thin across multiple papers, book chapters, talks, and interventions. Trimmed into small, polite samplers, the underlying shape becomes hidden and unrecognisable (*"too long and thin; cannot live without external support"*).
- **Data Model:** A Vine is a **first-class Work** (`content/works/<slug>/`) with its own canonical OAI identifier (`oai:cactuspress.eu:work/<slug>`), Specimen Sheet, Reading Room, EPUB 3, A5 Linked PDF, and CORE ResourceSync record:
  - `manuscript.md` holds the author's bespoke **Full-Picture Synthesis / Introduction** naming the hidden core argument head-on.
  - `work.jsonld` carries `"cactus:speciesType": "vine"` and a structured `"cactus:vineTrail"` array of **Cuttings**:
    ```json
    "cactus:vineTrail": [
      {
        "title": "Fragment Title",
        "year": 2022,
        "venue": "Journal / Conference / Book",
        "kind": "paper",
        "url": "https://doi.org/10.xxxx/yyyy",
        "access": "paywalled",
        "whatWasPruned": "What core claim was toned down, deferred, or cut here to pass review.",
        "localAppendix": ""
      }
    ]
    ```
- **Botanical Lab Admission Rule:**
  1. **Multiple connected contributions** (`cactus:vineTrail` — papers, chapters, talks, or interventions).
  2. Each cutting includes bibliographic details (`title`, `year`, `venue`) plus an explicit `whatWasPruned` author annotation.
  3. An original unpublished **Introduction** (`manuscript.md`) weaving those scattered contributions into one coherent argument.
- **Exhibition Fair Display:** Deterministic procedural **Potted Wild Vine** scrambling in an entangled mess up a rustic wooden/bamboo stake, tripod, or hoop right on the Market Table alongside Wild Cacti (sharing unified pole-to-pole horizontal scrolling and the 2-tier riser shelf).
- **Reader Feedback Scale (Tangle Scale):**
  1. `tendril` — **Loose Tendril**
  2. `entangled` — **Mildly Entangled**
  3. `rootbound` — **Root-Bound**
  4. `canopy` — **Full Jungle Canopy**
- **Cultivar Conversion (Memorial of Lost Species):** When a wild vine is later invited by a conventional press to be *pruned tidy off its rustic stake, tucked into a glossy hanging pot with a nice satin ribbon, and sold as a polite conservatory houseplant behind a paywall* — honoured in the tabletop **Cultivars Memorial Book** with its **Vine Cultivar** hanging-pot Polaroid and link to the commercial edition.

---

## Species 3: Wild Weed — *Ruderal Chasmophyte* (`cactus:speciesType: "weed"`)

- **Technical Botanical Terms:** **Chasmophyte** (*chasma* = crack/fissure + *phyton* = plant) & **Ruderal** (*rudus* = rubble/broken masonry — pioneer species bringing life back to barren concrete).
- **Academic Pathology Addressed:** Lifeless, stale disciplinary concrete — small, vital ideas built on an academic's own experience and vision that sprout in hairline cracks (position papers, backwater workshops, or accepted, peer-reviewed conference extended abstracts left without proceedings or persistent identifiers, lost in email exchanges), starved of space/light or dismissed with *"Who said that?"* as if original opinion requires a prior citation.
- **Botanical Lab Admission Rule:**
  1. **Cracks & Walls** (`cactus:crackProvenance`): name the `concreteWall` (stale disciplinary assumption/wall) and `originCrack` (where the weed sprouted). `eradicationAttempt` is **optional** (e.g., reviewers demanding a literature citation for a genuinely new opinion, or being stomped on sight).
  2. **Rescued & Transplanted:** Original abstracts/sprouts are welcome intact or expanded with all the space they need to grow—no artificial length requirement, anchored with a permanent OAI identifier.
- **Exhibition Fair Display:** Deterministic procedural **Wild Weed** (`generators/weeds.py`) bursting out of a cracked grey concrete slab wedged into a market pot.
- **Reader Feedback Scale (Crack Scale):**
  1. `hairline` — **Hairline Sprout**
  2. `fissure` — **Paving Cracker**
  3. `uprooter` — **Slab Lifter**
  4. `overgrown` — **Wall Breaker**
- **Cultivar Conversion (Memorial of Lost Species):** When a discipline stops stomping on the idea and rebrands it as a safe trend — *bleached, trimmed to one polite sprig, and boxed inside a minimalist designer concrete cube with white Zen pebbles and a `"CURATED"` tag*.

---

## Extensibility for Future Species

Thanks to the declarative **`species/`** registry (`species/base.py`, `species/__init__.py`), introducing a new wild species takes a single `SpeciesDefinition` subclass + procedural generator in `generators/` (see `.agents/skills/add-wild-species/SKILL.md`).
