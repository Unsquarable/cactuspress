# Cactus Press — Visitor Character Design & Validation Spec

Every market visitor character in Cactus Press is defined in `content/characters.json` and rendered in **two synchronized views** so the visitor standing at the market stall is unmistakably the same character walking down the avenues in the Bird's-Eye Market Map.

## Required Dual-View Contract

Every entry in `content/characters.json` **MUST** include:

| Field | Required | Format / Spec |
| :--- | :--- | :--- |
| `id` | Yes | Unique kebab-case slug (`^[a-z0-9-]+$`) |
| `name` | Yes | Short display name (e.g. `Sun-Hat Botanist`) |
| `greeting` | No | One short line spoken when stepping up to a stall |
| `backViewSvg` | **Yes** | Inline SVG (`viewBox="0 0 120 120"`) showing the visitor from behind at the market table (hats/hair layered on top of head, bold `#161614` ink strokes `3–4px`, flat neo-brutalist cartoon palette) |
| `topDownSvg` | **Yes** | Inline SVG (`viewBox="0 0 48 48"`) showing the **exact same visitor from directly above** for the Bird's-Eye Market Map (matching jacket/shoulder color, hat/headgear, and signature prop such as backpack, antenna, or hair bun) |

## Visual Consistency Guidelines
1. **Color Continuity**: The primary coat/shoulder color and signature headgear/prop color in `topDownSvg` MUST match `backViewSvg` so readers immediately recognize themselves on the map.
2. **Stroke & Contrast**: Use `#161614` ink outlines (`stroke-width` `2.2–3px` in 48×48 top-down view; `3–4px` in 120×120 back view) so the character reads crisply against the compacted dirt road (`#D6BA82`).
3. **Zero External Assets**: Both SVGs must be self-contained inline vector markup (no external URLs, `<image>`, or `<script>` tags).

## Automated Validation
`scripts/validate.py` validates `content/characters.json` on every build (`python3 scripts/build.py`):
- Verifies unique `id`s and non-empty `name`s.
- Fails the build if either `backViewSvg` or `topDownSvg` is missing, lacks `<svg` / `viewBox`, or contains unsafe `<script` tags.
