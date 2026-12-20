---
name: lemo-opuscar
description: Direct and produce a short film made entirely in code in English, using any of the 99 styles from the Lemo-Opuscar library (e.g., Impasto Oil Painting, Watercolor Brush, Ukiyo-e, Satellite Briefing, Exploded Teardown, Risograph Print, Blueprint, Dark Tech Keynote, 3D Map Explainer). Use when the user asks for a video, film, short, promo, explainer, or animation in a named style, wants to browse or preview style demos, wants to adapt or create a custom style, or asks which film styles are available. Not for plain editing, trimming, or converting existing video files.
---

# Lemo-Opuscar (English Edition)

The styles, guides, demos, and rendering tools live in the Lemo-Opuscar library (`github.com/lemomo-ai/lemo-opuscar`), installed locally at `~/lemo-opuscar` (`$LIB`).

## Language Policy: English First

**Always use English as the primary language** for all generated content unless the user explicitly asks for another language:

- **No Chinese text generation:** Do not generate Chinese titles, labels, subtitles, narration, or bilingual Chinese+English stacks.
- **Override bilingual `STYLE.md` templates:** Many `STYLE.md` files in `$LIB/styles/` show a Chinese line above an English line (the demo convention). For all films, render **English only** as a single clean line in the primary (upper) line's position, size, and typographic weight.
- **Skip the language prompt:** Do not ask the `"Language 语言"` question from `$LIB/AGENTS.md`. Default immediately to English for UI, voiceover, burned-in captions, and `.srt` subtitle files.
- **Voiceover default:** Use English narration (e.g., `en-US-AndrewNeural` at `rate="+4%"`, `pitch="-1Hz"`, or Kokoro offline English voice `af_heart` / `am_michael`).

## Setup & Dependencies

1. **Verify library & packages:** Run `setup.sh` via Git Bash:
   ```sh
   sh "<skill base directory>/scripts/setup.sh"
   ```
   To install or update all tiers (`core`, `voice`, `music`):
   ```sh
   sh "<skill base directory>/scripts/setup.sh" deps voice music
   ```
   To fetch a specific style's demo source and poster (if not already checked out):
   ```sh
   sh "<skill base directory>/scripts/setup.sh" demo <slug>
   ```
2. **Follow the directing workflow:** Read `$LIB/AGENTS.md` and `$LIB/DIRECTOR.md` for story structure, treatment (`TREATMENT.md`), look development, beat-synced audio, and self-checks—applying the **English First** override above.

## Skill-Mode Path & Command Rules

| Item | Rule |
|---|---|
| **Project folder** | `<name>/` in the current workspace (lowercase letters, digits, hyphens; avoid `#` and `?`). Where guides say `films/<name>/`, use this folder. |
| **Final deliverables** | Save final rendered MP4 outputs into `1.final content/`. |
| **Running tools** | Run from `$LIB` with the project's absolute path: `cd "$LIB" && node core/render/still.mjs "<project>" 1.5 3` |
| **Library URLs in pages** | Use root-relative URLs: `/core/lib.js`, `/node_modules/three/...` (project is served at `/@film/`). |
| **Scripts & `build.sh`** | Reference `$LIB/...` with `LIB=<path>` at the top of `build.sh`; never `../..`. |
| **Demo reference** | Read `$LIB/styles/<slug>/STYLE.md` first, write `TREATMENT.md`, then inspect `$LIB/styles/<slug>/demo/` only for technical patterns (brush engines, rigs, shaders, mixes)—never copy the demo's story or Chinese text. |

## Delivery

Deliver all files listed in `$LIB/DIRECTOR.md` §11 inside the project folder, and export the final master MP4 to `1.final content/`.
