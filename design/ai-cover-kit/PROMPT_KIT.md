# Cactus — AI Cover Art Prompt Kit

Because Cactus relies on **AI to sketch cover illustrations**, consistency is enforced in **two layers**:
1. **This Prompt Kit** (keeps raw AI sketches in the exact same woodcut/risograph visual family).
2. **The Cover Compositor (`scripts/make_cover.py`)** (normalizes colours to the Cactus palette, adds paper grain, places the sketch inside the fixed **Cactus Grid**, and stamps typography + OAI + caution badge).

---

## 1. Master Style Block (Always Include)

Copy-paste this block into your image generator around your `[SUBJECT]`:

```text
Vintage 1970s botanical woodcut and 2-color risograph ink illustration of [SUBJECT],
centered isolated emblem on a plain flat warm cream paper background (#F5F0E1),
bold uneven black ink linework with crisp stipple shading, limited palette of ink black,
deep desert sage green, and a single tiny crimson red accent, deadpan humorous surrealist
editorial book-cover art, generous empty margin around the subject, flat 2D graphic print,
hand-stamped zine texture, no text, no letters, no border frame.
```

---

## 2. Strict Negative Prompt (Always Exclude)

```text
text, letters, typography, words, watermark, signature, frame, border, photorealistic,
3D render, glossy, plastic, gradient background, lens flare, anime, neon, busy background,
cluttered scene, soft airbrush, stock photo, mockup, book mockup, hands holding a book mockup
```

> **Why no text & no book mockup?** The compositor script (`scripts/make_cover.py`) adds the exact Cactus typography, thorn border, caution stamp, and OAI block programmatically so every book in the catalogue aligns to the pixel.

---

## 3. Composition Safe-Zone Rules

When sketching or picking from AI generations, verify:
- **Aspect ratio:** `1:1` square (it slots into the `1240×1180` safe art box in the middle of the `1600×2400` Cactus cover).
- **Isolated silhouette:** The subject floats cleanly on a plain cream/white background with at least 15% breathing room on all four sides.
- **One strong visual pun:** Avoid complex multi-character scenes. One unforgettable object wins at thumbnail size.

---

## 4. Books-Cactus Visual Pun Cookbook

Need inspiration for `[SUBJECT]`? Combine the work's theme with a prickly, corny books-cactus metaphor:

- *An open hardcover book sprouting tiny saguaro needles along its spine, with a single red band-aid stuck to the page corner.*
- *A pair of heavy leather gardening gloves gingerly holding a tiny sharp pamphlet dripping one stylized crimson ink drop.*
- *A terracotta pot containing a folded paperback book instead of a cactus, blooming a tiny desert flower.*
- *A fountain pen nib transforming into a prickly pear pad with a tiny cartoon "ouch" thorn.*
- *A magnifying glass inspecting a botanical cross-section of a footnote covered in spines.*

---

## 5. Editor Workflow (From AI Sketch to Finished Covers)

1. Generate 4–6 sketches using the **Master Style Block** + **Negative Prompt** above (attaching 1–2 previous Cactus `cover-raw.png` files as style references whenever your AI tool supports image references).
2. Pick the sharpest, funniest sketch and save it as:
   `content/works/<slug>/cover-raw.png`
3. Run the cover compositor:
   ```bash
   python3 scripts/make_cover.py <slug>
   ```
4. Inspect the generated `cover-web.svg` (front cover for web & EPUB) and `cover-print-wrap.svg` (full print wrap with dynamic spine, back blurb, Cactus License rider, and OAI colophon).

---

## 6. Square Adv Vignettes (LinkedIn, Social Media & Email)

To spread individual entries easily, Cactus also generates **standard `1080×1080` square vignettes** paired with ready-to-paste LinkedIn, social, and email copy + a direct link to the work (or section anchor):

- **Visual consistency:** Use the **exact same Master Style Block & Negative Prompt** above, targeting a simple 1-object scene that illustrates the vignette's one-sentence hook.
- **Optional custom sketch:** Save a vignette-specific sketch as `content/works/<slug>/media/<vignette-id>.png` and reference it in `cactus:vignettes[].rawImage` (if omitted, the generator reuses `cover-raw.*` or the OAI-seeded books-cactus emblem).
- **Generate vignettes & share packs:**
  ```bash
  python3 scripts/make_vignettes.py <slug>
  ```
  Outputs `dist/vignettes/<slug>/<vignette-id>.svg` (`1080×1080`) and `dist/vignettes/<slug>/<vignette-id>-share.md` (LinkedIn post, short social blurb, and email snippet with canonical link + OAI).

