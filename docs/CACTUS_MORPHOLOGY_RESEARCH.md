# Cactaceae Morphology Research & Procedural Generator Spec

To give every Cactus Press work a genuinely distinct botanical silhouette (deterministically seeded from its canonical `OAI` identifier), `scripts/cactus_gen.py` models **10 real Cactaceae stem morphologies**:

| Code | Botanical Inspiration | Growth Form | Key Structural Features |
| :--- | :--- | :--- | :--- |
| `barrel` | *Ferocactus / Echinocactus* | **Globose** | Plump spherical stem with vertical accordion ribs, perimeter spine rays, and apical crown flowers. |
| `prickly_pear` | *Opuntia* | **Cladode** | Jointed, flattened oval photosynthetic pads branching at organic angles with tunas/blooms. |
| `pincushion_cluster` | *Mammillaria* | **Cespitose** | Dense mat/cluster of 5 spherical offsets (pups) shading each other at the base. |
| `saguaro` | *Carnegiea gigantea* | **Arborescent Columnar** | Tall ribbed central trunk with curved asymmetric lateral arms and apical bloom. |
| `organ_pipe` | *Stenocereus thurberi* | **Basal Multi-Stem Columnar** | 5–6 slender upright ribbed stems fanning out directly from the root crown. |
| `star_cactus` | *Astrophytum myriostigma* | **Fluted Star-Globose** | Dramatic geometric 5–8 pointed star ribs speckled with white flocculose trichome flecks (natural desert sunscreen). |
| `bunny_ears` | *Opuntia microdasys* | **Paired Cladode** | Symmetrical rabbit-ear twin pads dotted with neat rows of velvety glochid areoles. |
| `spiral_column` | *Cereus forbesii 'Spiralis'* | **Helical Columnar** | Upright column whose ribs twist diagonally in a sculptural corkscrew spiral. |
| `old_man` | *Cephalocereus senilis* | **Woolly Cephalium Columnar** | Column cloaked in wispy white fibrous hair strands concealing sharp spines beneath. |
| `crested_brain` | *Cristata* (Fasciation) | **Cristate / Fasciated** | Elongated meristem mutation forming a surreal, wavy, fan-shaped brain-like ridge. |

## Thorn Scaling (`thorn_level` 1–4)
Every species dynamically scales its spine count, length, and geometry (fine needles at Level 1–2, fierce tapered woodcut thorns at Level 3–4) from the work's reader-rated `cactus:edginess` score.

## Observations in the Wild (Rejection Field Sketches)
Each species entry in the Botanical Field Guide also records **rejections** from journals, publishers, or committees as a badge of pride (`cactus:wildObservations`), paired with procedural woodcut field sketches of someone in the wild getting pricked (`stepped_on`, `sat_on`, `hugged`, `dropped_in_lap`, `tripped_into`).

## Next Iteration Notes (Procedural Generator Roadmap)
- **Word-Count–Driven Cactus Size**: In the next iteration of `scripts/cactus_gen.py` and the marketplace table renderer in `scripts/build_site.py`, the physical size of each generated cactus should reflect how large the contribution is in terms of words (computed from `manuscript.md` or stored via Schema.org `wordCount`):
  - Short pamphlets / notes (e.g. `< 1,000` words) → compact, low-profile seedlings or small pots.
  - Medium essays (e.g. `1,000–5,000` words) → standard mid-height specimens.
  - Long-form monographs / books (`> 5,000` words) → taller, denser, multi-pad or branching columnar specimens (using a smooth logarithmic scale clamped to safe shelf/pole bounds so big works feel substantial without crowding neighbors).
