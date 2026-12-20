# Content — AI Video & Motion Graphics Production Studio

End-to-end code-drawn video, shorts, and animated explainer workspace powered by **Lemo-Opuscar (99 styles, English Edition)**, **Motion Video Director**, **OpenFilm**, and **HyperFrames**.

---

## 1. Prerequisites (Install Before Running)

All runtimes, packages, and engines below **must be installed** before building or rendering any project in this repository.

### A. System Software
| Requirement | Version | Purpose |
|---|---|---|
| **Git** | `2.35+` | Sparse-checkout for the Lemo-Opuscar style library (Windows: includes Git Bash) |
| **Node.js & npm** | `20+` | Renderers (`video.mjs`, `still.mjs`, `events.mjs`), HyperFrames, OpenFilm, Three.js, GSAP |
| **Python** | `3.11 – 3.13` | Kokoro TTS, `faster-whisper` ASR verification, audio mixing (`mix.py`), part extraction (`extract.py`) |
| **FFmpeg** | `7+` | Frame-to-MP4 encoding, `-14 LUFS` loudness normalization (`mux.sh`), frame extraction |
| **Playwright Chromium** | `chromium-headless-shell` | Headless browser rendering for Canvas 2D, SVG, and WebGL2/Three.js scenes |

### B. Workspace Node Dependencies
Run from the repository root:
```bash
npm install
```
Installs `hyperframes`, `gsap`, `three`, `playwright`, and `postcss`.

### C. Lemo-Opuscar Library & All Package Tiers (`~/lemo-opuscar`)
Run via Git Bash (Windows: `C:\Program Files\Git\bin\bash.exe` or `AppData\Local\Programs\Git\bin\bash.exe`):
```sh
# 1. Clone or update the Lemo-Opuscar library into ~/lemo-opuscar
sh .agents/skills/lemo-opuscar/scripts/setup.sh

# 2. Install all 3 dependency tiers: core (Node + Playwright + Python), voice (Kokoro + Whisper), music (numba)
sh .agents/skills/lemo-opuscar/scripts/setup.sh deps voice music

# 3. (Optional) Checkout all 99 style demos, posters, and styleboard locally
cd ~/lemo-opuscar && MSYS_NO_PATHCONV=1 git sparse-checkout add "/styles/*/demo/" "/styles/*/poster.jpg" "/styleboard/"
```
Verify Playwright headless browser is installed inside `~/lemo-opuscar`:
```bash
cd ~/lemo-opuscar
node node_modules/playwright-core/cli.js install chromium-headless-shell
```

### D. MCP Servers & Plugins
- **OpenFilm MCP Server** (`.agents/plugins/openfilm/server.cjs`): Powers `openfilm_doctor`, `openfilm_scaffold`, `openfilm_look`, `openfilm_render`, `openfilm_open`, `openfilm_get`.
- **HyperFrames CLI**: `npx hyperframes preview --background`, `npm run check`, `npm run render`.

---

## 2. Skills, Agents & Rules

### Skills (`.agents/skills/`)
| Skill | Path | Role |
|---|---|---|
| **lemo-opuscar** *(English Edition)* | `.agents/skills/lemo-opuscar/SKILL.md` | Directs and produces code-drawn short films in any of the 99 library styles (**English-first** titles, subtitles, and narration) |
| **motion-video-director** | `.agents/skills/motion-video-director/SKILL.md` | Primary 6-in-1 hybrid motion graphics engine (Canvas 2D, SVG, Three.js, GSAP, p5.brush) |
| **educational-motion-design** | `.agents/skills/educational-motion-design/SKILL.md` | 15-style educational explainer storyboard and visual system |
| **motionvideo** | `.agents/skills/motionvideo/SKILL.md` | Named motion design techniques ("Moves") |

### Built-in Subagents
- **`image-generator`**: Generates chroma-green paper-puppet sheets and visual assets for `✦` styles (e.g., `comic-history`, `manga-panels`, `text-flash-cuts`).
- **`browser`**: Live Chrome DevTools inspection and web app interaction.
- **`research`**: Read-only codebase and documentation exploration.

### Active Rules (`.agents/rules/` & `AGENTS.md`)
- **`primary_engine.md`**: Routes motion/video creation through `motion-video-director` + `1.final content/` output rule.
- **`openfilm_trigger.md`**: Activates OpenFilm (`film.html` + `window.film`) and MCP tools.
- **`ultimate_style_dna.md` & `video_style_dna.md`**: 6-in-1 hybrid standard (50mm/85mm `f/1.8` bokeh, 4:1+ rim light, 3-layer `-14 LUFS` audio).
- **`space_explainer_reference.md`**: Locks future `flat-space-explainer` space shorts to the visual grammar of `2. reference videos/` with zero text/gauge overlap, realistic EVA astronauts, WAV-locked scene cuts, and `-16 dB` SFX bridge ducking.

---

## 3. All Styles Available

### Workspace Master Hybrid (6-in-1)
1. **Cinematic 3D & Spatial Depth** (prime bokeh, 4:1+ amber rim light, orbital dollies)
2. **Vox-Style Archival Collage** (halftone newsprint, torn paper, forensic cutouts)
3. **3D Exploded Teardown & Anatomy** (axis disassembly, X-ray shells, schematic callouts)
4. **Isometric Flow & Systems** (2.5D grids, animated packet routes)
5. **Kurzgesagt Vector & Scale Benchmarks** (flat vibrant 2D, circular zoom lenses)
6. **Kinetic Typography & HUD Telemetry** (bold grotesk type, rolling digital counters)

### All 99 Lemo-Opuscar Styles (`~/lemo-opuscar/styles/`)
*(Styles marked `✦` require `image-generator` or an external image tool.)*

- **Edit & Documentary (8):** `caption-news`, `newsreel`, `countdown`, `city-symphony`, `visual-investigation`, `kino-montage`, `telestrator`, `news-package`
- **Painting & Illustration (5):** `crayon-book`, `watercolor`, `impasto`, `urban-sketch`, `colored-pencil`
- **Sketch & Board (7):** `one-line`, `whiteboard`, `chalkboard`, `sketchnote`, `stick-explainer`, `ipad-sketch`, `marker-paper`
- **Traditional Crafts (7):** `ink-wash`, `shadow-puppet`, `ukiyoe`, `papercut-red`, `paper-lantern`, `stained-glass`, `gilded-illumination`
- **Print & Printmaking (8):** `risograph`, `halftone-dossier`, `woodcut`, `engraving`, `silkscreen-poster`, `printed-long-take`, `pop-art`, `vintage-collage`
- **Graphic & Type (8):** `swiss-motion`, `spy-titles`, `art-deco`, `pictogram-motion`, `bauhaus-shapes`, `flat-space-explainer`, `text-flash-cuts` ✦, `silhouette-rhythm`
- **Line Diagrams (8):** `blueprint`, `iso-infographic`, `teardown`, `hardcore-info`, `precise-mechanism`, `instruction-manual`, `pen-plotter`, `assembly-line-diagram`
- **Cartoons (6):** `rubber-hose`, `cel-anime-80s`, `scifi-toon`, `midcentury-toon`, `comic-history` ✦, `manga-panels` ✦
- **Games (4):** `pixel-rpg`, `hd-2d`, `microgame`, `game-show`
- **Film & Tape (5):** `ascii-crt`, `silent-film`, `backrooms`, `scratch-film`, `double-exposure`
- **Screens & Interfaces (6):** `dark-keynote`, `living-screencast`, `hologram-hud`, `desktop-flythrough`, `spreadsheet`, `one-bit-dither`
- **Light & Lines (5):** `circuit-board`, `firefly-pointillism`, `flow-field`, `oscilloscope-math`, `neon-tubes`
- **3D & Miniature (8):** `brick-toy`, `paper-popup`, `tilt-shift`, `lowpoly-island`, `glass-product`, `memphis-diorama`, `isometric-picture-book`, `crayon-world`
- **Instruments & Evidence (8):** `satellite-briefing`, `briefing-board`, `lidar-survey`, `microscope`, `archive-lighttable`, `security-xray`, `dark-documentary`, `thermal-camera`
- **Data & Maps (6):** `dataviz`, `white-model`, `data-physical`, `transit-map`, `map-explainer`, `pip-simulation`

---

## 4. Tools & Production Pipeline

### Lemo-Opuscar Core Pipeline (run from `~/lemo-opuscar`)
```bash
# 1. Generate English voiceover + verify with Whisper ASR (target: 0 mismatches)
.venv/Scripts/python.exe core/tts/tts.py "<project>/vo/lines.json" "<project>/vo"
.venv/Scripts/python.exe core/tts/asr_check.py "<project>/vo/lines.json" "<project>/vo" --lang en

# 2. Extract events & preview keyframe stills before full render
node core/render/events.mjs "<project>" --out "<project>/out/events.json"
node core/render/still.mjs "<project>" --size 1080x1920 1.5 8.0 18.0

# 3. Render full video (24 fps, multi-worker)
node core/render/video.mjs "<project>" --size 1080x1920 --fps 24 --workers 3 --out "<project>/out/video.mp4"

# 4. Mix narration + foley + score, then master (-14 LUFS) into 1.final content/
.venv/Scripts/python.exe "<project>/mix.py" --events "<project>/out/events.json" --from 0 --to <dur> --out "<project>/out/mix.wav"
sh core/render/mux.sh "<project>/out/video.mp4" "<project>/out/mix.wav" "1.final content/<name>.mp4" 24 0
```

### HyperFrames & OpenFilm Commands
```bash
npm run dev       # HyperFrames foreground preview
npm run check     # Lint + runtime + layout + motion + contrast check
npm run render    # HyperFrames MP4 render
```

---

## 5. Project Folder Layout
- `1.final content/` — All final rendered master MP4s and `.srt` subtitle files.
- `2. reference videos/` — Space explainer reference videos (`mars`, `saturn`, `venus`, `moon`).
- `.agents/` — Workspace skills, rules, and OpenFilm plugin.
- `moon-landing-comic-history/`, `black-hole-fall/`, `mercury-landing/`, `impasto-painted-sky/`, `pluto-landing/` — Individual film projects (`TREATMENT.md`, `index.html`, `mix.py`, `vo/`, `fonts/`, `tools/`).
