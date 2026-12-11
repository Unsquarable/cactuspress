---
description: Cactus Press architectural, botanical design, visual parity, and build verification invariants.
---

# Cactus Press — Workspace Rules

## 1. Visual & Botanical Style Parity
- **Match `scripts/cactus_gen.py` exactly** for all procedural botanical specimens (Cacti, Vines, future species):
  - Use the shared `500x470` coordinate frame (`cx=250, cy=225`), bold `8.5px` `#161614` ink outlines, clean flat botanical fills (avoid busy inner dashed stripes), shared `CACTUS_PALETTES`, `FLOWER_HUES`, `POT_PALETTES`, and `_random_pot_base(...)`.
  - Anchor every thorn, leaf, flower, and berry directly onto sampled curve points—never place floating ornaments.
  - Keep specimen simplicity high; scale canopy fullness/height with domain metrics (e.g., Vine cutting count), while keeping pot size uniform on the market table.
- **Keep metaphors 100% botanical:** Never mix literal publishing formats (e.g., "hardcover monograph") into cultivar/botanical copy. Wild Cacti → grafted thornless ornamental in a bow tie; Wild Vines (tangled potted messes on stakes) → tidy glossy hanging pot with crimson satin ribbon and one flowering tendril.
- **Fair Table & Modal Layout Hygiene:**
  - Keep `TIPS` jar and `CULTIVARS` book in `.left-props-dock` (lower-left floor, mirroring `.basket-dock` lower-right) so both shelves scroll cleanly pole-to-pole without covering props or clipping plants.
  - Modals (especially `.lab-sheet`) must never trigger horizontal scroll (`overflow-x: hidden; box-sizing: border-box;`).

## 2. Architecture & Anti-Drift Rules
- **Declarative species over scattered flags:** Avoid spreading `if species == ...` branches across builders. Prefer parameterized/declarative species definitions with descriptive methods and dedicated view renderers so adding a new species does not risk missing covers, vignettes, search, or Mailroom UI.
- **Zero-dependency Python 3 stdlib** for core build/runtime scripts (WeasyPrint remains optional locally and installed in CI).
- **Decoupled content root:** Always read/write content via `scripts/cactus_paths.py` (`CACTUS_CONTENT_ROOT`) so Mailroom and `/tmp` E2E tests work against external content folders.
- **Inline JS inside Python triple-quoted strings:** Never write bare `\n` inside JS string literals (use `\\n`). After editing `scripts/build_site.py` or `cactus-mailroom/mailroom/studio_ui.py`, always extract inline `<script>` blocks and verify with `node --check`.
- **Untracked local directories:** Never commit `demos/` or `state/` unless explicitly requested.

## 3. Releases & Tracking
- **Release naming:** Only major releases (`v1.0`, `v2.0`) get a cactus codename; minor/patch releases (`v1.0.x`, `v1.1.x`) use plain SemVer.
- **GitHub Project:** Track cross-repo issues and roadmap items on `Unsquarable` Project #2 (`Cactus Press`).
