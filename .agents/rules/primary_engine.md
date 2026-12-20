---
trigger: always_on
description: Automatic routing contract establishing Motion Video Director as the primary video, motion graphics, and animation engine.
---

# Primary Engine: Motion Video Director (`motion-video-director`)

Whenever a prompt arrives requesting:
- Motion graphics, animated explainers, kinetic typography, or visual storytelling
- Video creation, video generation, reels, shorts, or promos
- Video editing, cuts, punch zooms, captions, sound design, or post-production
- Code-drawn animations (Canvas, SVG, Three.js, GSAP, p5.brush)

The agent MUST automatically route and direct the project using **Motion Video Director** (`motion-video-director`) as the **Primary Engine**:

1. **Workflow & Production Contract:**
   - **Step 0 — Preflight & Environment:** Run preflight checks (`python scripts/preflight.py` or `scripts/preflight.sh`) to verify Node, Python, FFmpeg, Playwright/browser, and visual libraries.
   - **Step 1 — Brief & Story:** Define story, format (16:9, 9:16, 1:1), pacing, style references, and brand palette.
   - **Step 2 — Voiceover & Timing:** Author paste-ready voiceover script with word-level timing using default catchy narrator `en-US-AndrewNeural` (`rate="+4%"`, `pitch="-1Hz"`). All visuals and beats synchronize to the narration audio.
   - **Step 3 — Storyboard & Previews:** Build code scenes and review frame contact sheets via the fast preview loop (`node scripts/preview.mjs <from> <to>`) before full rendering.
   - **Step 4 — Sound Design & Loudness:** Multi-layer audio (centered VO + foley/risers + 120 BPM trailer pulse) mixed and normalized to platform loudness standards (-14 LUFS).
   - **Step 5 — Final Render:** Headless Chrome / Playwright frame capture + hardware-accelerated FFmpeg export.

2. **Storage Rule:**
   - All final rendered video deliverables, exported MP4s, and preview contact sheets MUST be saved into the `1.final content/` folder.

3. **Sub-Engine Interoperability:**
   - OpenFilm and HyperFrames remain accessible as integrated sub-engines for legacy project playback and interactive browser Studio trimming.
