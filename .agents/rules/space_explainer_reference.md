# Space Explainer Reference Standard (`2. reference videos/` + `flat-space-explainer`)

Whenever creating any **space-related short video** using `flat-space-explainer` (9:16 vertical, `1080×1920`, `24 fps`), use the visual language of `2. reference videos/` (`what_if_you_landed_on_mars_9x16.mp4`, `saturn`, `venus`, `moon`) **AND** apply the quality upgrades below:

---

## 1. Visual Language to Match (`2. reference videos/`)
- **Format:** `1080×1920` (9:16), `24 fps`, English-only bold geometric sans (`Jost`).
- **Dark Rounded Telemetry Boxes:** `#0F1430` fill with `3–4 px` planet-themed border (red/orange for heat/danger, ice-blue for cold, gold for hooks, purple for twists):
  - **Top Box:** Bold white uppercase headline + colored 1-line subtitle.
  - **Bottom Box:** Scientific data readout (e.g., `PRESSURE`, `GRAVITY`, `TEMPERATURE`, `COMPOSITION`).
- **Hero Rocket:** Crisp white body with dark ink outline, red nose cone and fins, flickering orange-gold thruster flame, and round blue porthole window.
- **Scientific Instruments:** Analog pressure/speedometer dials with green-to-red arcs, vertical thermometers, orbital dotted rings, and scale comparison silhouettes.

---

## 2. Mandatory Improvements Over the Reference Videos
1. **Zero Text & Gauge Overlap:**
   - Ensure every headline fits comfortably inside its rounded box with ≥ `36 px` horizontal padding.
   - Keep dial needles, arcs, and labels cleanly separated (never let a dial needle or arc cross through text).
   - Respect 9:16 platform safe zones (keep bottom boxes above the bottom `15%` and clear of the right-side UI column).
2. **Realistic EVA Astronaut (Never Robotic):**
   - Draw the astronaut in a detailed pressurized EVA spacesuit (PLSS backpack, hoses, chest DCM, ribbed joint bellows, treaded boots, glass helmet visor with a visible human face inside).
3. **Richer `flat-space-explainer` Depth & 3D Planets:**
   - Use **two-tone terminators**, subtle **atmospheric rim glow**, **3-layer parallax starfields**, and **Three.js 3D lit planets** where appropriate, plus smooth anticipation/overshoot easing on character & rocket moves.
4. **Audio, Pacing & SFX Bridges:**
   - Use a **single consistent narrator voice** across all scenes (`am_michael` or `en-US-AndrewNeural`), verified with `faster-whisper` (`0` mismatches).
   - Lock every scene cut to exact measured WAV durations (`vo_end + 0.65s` bridge) so narration never spills across scene cuts.
   - Place scene-oriented SFX in the **silent bridge gaps** between voiceover lines and duck SFX by `-16 dB` during speech, mastered to `-14 LUFS`.
5. **Output Location:** Save all final master MP4s and `.srt` files to `1.final content/`.
