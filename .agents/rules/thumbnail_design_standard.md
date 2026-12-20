# Elite Thumbnail Design Standard (Editorial Surrealism, Cinema Depth & Visual Metaphors)

Derived from the user's 4 master reference sheets saved in `.agents/rules/thumbnail_references/`:
- `ref_creative_dprt_grid.jpg` (3-plane editorial/political surrealism, behind-subject mastheads, dual-tone rim light, tactile miniature worlds)
- `ref_storytelling_hook_grid.jpg` (high-CTR storytelling metaphors, 1-word top anchor + arrow, Before/After central anchor, dramatic POV motion)
- `ref_editorial_collage_torn_shatter.jpg` (torn archival paper peel, shattered glass reflections, chromatic aberration, diegetic sunglasses reflection)
- `ref_high_contrast_metaphor_pair.jpg` (mixed editorial type hierarchy, glowing practical screen under-lighting, clean flanking split typography)

Whenever designing or generating **any thumbnail** for `16:9` documentaries or `9:16` Shorts covers, enforce this standard together with `.agents/rules/youtube_2027_outlier_prerequisites.md`.

---

## 1. Core Architectural Rule: 3-Plane Depth (Zero Flat Stickers)

Every thumbnail MUST read cleanly in **< 0.5 seconds at mobile size** using distinct foreground, hero, and background layers:
1. **Background Plane:** Clean, uncluttered atmosphere with at most **1 visual idea** (deep obsidian void, teal-cyan storm, warm gold luxury, or `50/50` Before/After environment split). Never noisy rainbow confetti or generic glowing wireframe grids.
2. **Hero Midground Plane (Crystal-Sharp Subject):** Photorealistic / miniature studio macro subject, physical metaphor object, historical/human subject, or dramatic scale confrontation lit with a hard directional key + **opposite-temperature rim light**.
3. **Foreground Depth Cue (`f/1.8` Framing):** Cupped hands, silhouette props, lens glare/shattered glass shards, swirling atmospheric dust, or shallow-DoF edge blur to create physical dimensionality inside the frame.

---

## 2. Proven Compositional Archetypes (Pick One Per Video)

1. **Depth-Occluded Masthead (`BG → Giant Type → Hero`):**
   - Place **1–2 oversized bold condensed words** (`white` / `cool silver`) directly **behind** the hero's hands, shoulders, spacecraft, or miniature model (`ref_creative_dprt_grid.jpg`: *NEFT BOZORI*, *GRENLANDIYA*), creating instant magazine-cover 3D depth.
2. **Tactile Scale Juxtaposition / Physical Metaphor:**
   - Condense the abstract story into a literal physical object interaction: oversized human hands framing a miniature Earth/reactor/facility, trapped miniature inside a cage, torn jagged archival paper peeling open to reveal an intense close-up eye/artifact, or shattered glass shards reflecting multiple angles (`ref_editorial_collage_torn_shatter.jpg`).
3. **Centered Anchor Split (`Before / After` or `Side-by-Side`):**
   - Place the hero anchor dead-center (`planet`, `object`, or `intense protagonist eyes`) dividing contrasting `Left vs Right` worlds (`DAY 1` rundown vs `DAY 5` monumental, Cyan Earth vs Warm Amber Void, Sunlit Surface vs Abyss).
4. **Flanking Contrast / Practical Screen Under-Lighting:**
   - Illuminate the hero subject tightly from a glowing practical source (monitor, Nokia/smartphone screen, hologram, dying star, RTG glow) against pitch-black surroundings, with **at most 2 flanking short words** straddling left and right of center (`Brain [subject] dead` style in `ref_high_contrast_metaphor_pair.jpg`).
5. **Clean Story Hook + Top Whisper Anchor (`0–1` Word + Optional Micro-Arrow):**
   - High-drama action/mystery scene with eyes or motion leading straight toward **0 words** (default `youtube_2027_outlier_prerequisites.md`) or **1 short lowercase/uppercase curiosity word at top-left/top** (`empty`, `Speed`, `Overthinking...`) plus at most one tiny clean red arrow pointing directly to the anomaly (`ref_storytelling_hook_grid.jpg`).

---

## 3. Lighting, Palette & Tactile Texture Rules

- **Strict Two-Tone Color Discipline:** Pair **1 cool temperature** (deep teal, cyan, abyssal cobalt `#0284C7` / `#38BDF8`) against **1 warm or danger accent** (molten amber `#F59E0B`, crimson `#EF4444`, crisp signal yellow `#FACC15`). Avoid 4+ competing neon hues.
- **Practical Motivation & Rim Separation:** Always motivate highlights from a visible source in frame (screen glow on cheeks/eyeballs, golden reactor bounce on fingers, cyan Earth limb glow on dark metal, stark directional studio side-key with `4:1` contrast).
- **Editorial Tactile Detail (Doc / Investigation Topics):** Use physical micro-textures cleanly — crumpled heavyweight paper fibers, deckled paper tear edges, etched banknote/engraving hatching, subtle shattered acrylic cracks, brushed metal scratches, or genuine optical bokeh rather than blurry AI smudging.

---

## 4. Typography & Anti-Slop Ban List

- **Text Budget (Synced with 2027 Outlier Strategy):**
  - **Default for Pure Visual Metaphor / Scale:** `0 words` (clean visual curiosity loop).
  - **When Typography Is Used:** Strict maximum **`1–2 short words`** (never a whole title repeat, never 4–6 word stacked clickbait sentences!).
  - **Typography Integration Modes Only:**
    1. *Depth-Occluded Masthead* behind hero foreground (`NEFT BOZORI`, `SILENCE`, `LOST`).
    2. *Clean Top Editorial Anchor* with crisp negative space & eyeline (`Overthinking...`, `empty`, `DAY 1 | DAY 5`).
    3. *Mixed Editorial Highlight Box* (`red italic serif box` + `thin light/outline sans`, `ref_high_contrast_metaphor_pair.jpg`).
    4. *Diegetic In-World Text* baked naturally into a prop (`sunglasses reflection`, `LED population sign`, `device screen`, `chalkboard`).
- **STRICTLY BANNED (Never Generate Again):**
  - **NO** stacked multi-line grunge/yellow/red boxed clickbait slabs (`WHERE ARE THE ALIENS? ARE WE ALONE?`).
  - **NO** outer borders, glowing sticker outlines around cutouts, YouTube logos, red `X` / checkmarks, emoji spam, or money/number badges.
  - **NO** plastic waxy AI skin or symmetrical lifeless mannequin poses — always direct realistic gaze, natural pores/fabric/metal wear, and directional drama.

---

## 5. Generation & Inspection Workflow

1. **Inspect References:** Before drafting any thumbnail brief, review the patterns in `.agents/rules/thumbnail_references/` and pick **1 specific Archetype / Proven Format + 2-color lighting pair + tactile metaphor**.
2. **Generate 2–3 Distinct Format Candidates (`A/B/C` Test Rule):** Never generate 3 slight variations of the same layout. When creating high-stakes `16:9` thumbnails, test **2–3 completely different proven formats** (e.g., *Depth-Occluded Masthead* vs. *#6 Serif Statement* vs. *#7 Two-Word Contrast* or *#11 Caps Banner*) so YouTube Studio A/B testing can optimize for watch time. Pass explicit camera optics (`35mm/50mm/85mm f/1.8`), lighting separation, 3-plane depth placement, and text occlusion rule directly in the prompt.
3. **Mandatory `120px` Mobile "Thumb Test":** Inspect every generated image via `read_file` and mentally shrink it to ~`120px` wide (phone feed size). If you cannot read the core conflict/emotion at thumb size, simplify immediately—remove secondary props, check unclipped faces/hands, and verify compliance with `.agents/rules/youtube_2027_outlier_prerequisites.md`.

---

## 6. Proven High-CTR Format Library (vidIQ 500-Breakout & 24-Format Study)

Derived from `@HitachiVisuals` (*24 YouTube Thumbnail Formats That Work Disgustingly Good*) and vidIQ's 500-breakout study:

- **2026 Face & Expression Rule:**
  - `69%` of breakout thumbnails (`80%` of top 50) include a human face (`89%` have a face, high contrast, or both).
  - **Only `5%` use an exaggerated "shocked" screaming face.** Winning faces are **calm, deadpan, quietly worried, or reacting *to* the anomaly** (*"a face reacting to the thing beats showing the thing alone"*).
- **Top Formats for Science, Space & Faceless Documentaries (Pick & Mix Across Niches):**
  1. **#6 The Serif Statement (*Veritasium*):** Dark minimal image + **2–4 words in sentence case in an elegant serif font ending with a period** (e.g. `"It's never random."`, `"This feels illegal."`) + **one word underlined in red**. Calm authority stands out in a feed full of yelling ALL-CAPS.
  2. **#7 The Two-Word Contrast (*Veritasium* / Scale Explainers):** Two contrasting objects/scales side-by-side with **1 crisp word above each** (`Visible` vs `Invisible`, `1.0 G` vs `0.14 G`, `Then` vs `Now`). The visual contrast *is* the lesson.
  3. **#11 The Caps Banner (*Kurzgesagt* / Faceless Explainers):** Rich full-frame illustration with **1 bold all-caps headline (`max 3 words`, white with dark stroke) pinned cleanly across the top edge** (`WHAT NASA FOUND`, `100% AI`, `95% DEATH RATE`).
  4. **#2 The Split-Reality Subject (*MrBeast* / Extreme Environments):** One astronaut/subject split vertically down the middle between two extreme environments (`57° C` vs `-71° C`, `Frost` vs `Boil`), labeled cleanly on each half.
  5. **#9 The Marker Arrow (*Johnny Harris* / Scale & Hidden Detail):** **1 hand-drawn/marker red arrow + 1 word** pointing directly at an easy-to-miss scale detail (tiny diver under an island, tiny Earth in a sunbeam). Never clip-art arrows; 1 arrow max.
  6. **#24 Damaged / Burning Icon (*MagnatesMedia* / Faceless "Truth About X"):** One recognizable object/planet/symbol dead-center in a dark room showing **one clear sign of damage** (crack, fire, red alert) — dark background + one hot accent color.
  7. **#23 The Cinematic Portrait (*Johnny Harris* / Long-Form Essay):** Golden-hour or harsh-weather close-up lit like a movie poster with `0–2` words, signaling film-level production value.
  8. **Cross-Niche Stealing Rule:** Adapt non-science formats into space/science (e.g., **#1 Day Counter** `DAY 148`, **#16 Giant Number** `-75%` + worried face, **#21 Absurd Pile** for scale hyperbole) so thumbnails never look like clones of other space channels.
