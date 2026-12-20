# 3D Character & Physical Motion Style DNA (Extracted from Reference Reel `Df7ikLnik7j`)

Apply this animation style to **all further animated explainer & storytelling videos** (especially 9:16 vertical shorts and 3D WebGL / Three.js / OpenFilm productions), unless the user explicitly specifies an alternate visual style.

> **Scope Extracted:** Strictly **human character design/acting** and **world-space motion of objects & cameras** (excluding reference branding, watermarks, subtitles aesthetic, or topic content).

---

## 1. Human Character Architecture ("The Human")

Build and animate every on-screen narrator, host, scientist, or crowd figure as an **articulated 3D mid-poly proportional human** (never flat 2D stick/chibi blobs):

- **Proportions & Silhouette:** Realistic ~7.5-head adult human anatomy (`torso`, `pelvis`, `neck`, `head`, `L/R upper arm`, `L/R forearm`, `hands`, `thighs`, `shins`, `feet`) built in Three.js / WebGL or rigged 3D meshes.
- **Materials & Wardrobe:** Matte skin shading with clear brow, nose bridge, and expressive jaw/mouth opening shapes synced to stressed vocal beats. Distinct, solid-color recognizable wardrobe per role (e.g., bright casual hoodie + jeans for the everyday host; pale button-up shirt + slacks + dark neck lanyard for lab/briefing presenters; role-specific tunic/props for historical scenes).
- **Direct-to-Lens Expressive Acting:**
  - **Eye Contact & Head Tilts:** Character eyes lock onto the active camera during direct address, executing crisp `8°–15°` head cocks before punchlines or plot twists.
  - **Conversational Hand/Arm Gestures:** Asymmetrical forearm raises, open-palm emphasis gestures, finger counts, and pointing toward adjacent props or screens (never stiff A-pose arms).
  - **Physical Held Props:** Characters physically hold and tilt props toward the lens (e.g., briefing cards, printed paper dossiers, flashlights/torches) synced to explanatory beats.
  - **Grounded Staging & Motion:** Characters occupy physical 3D environments—sitting angled ~35° on living-room furniture twisting to speak over a shoulder, stepping forward smoothly from behind podiums into medium close-up, or standing third-person / over-shoulder in front of towering 3D dioramas with continuous subtle idle chest breathing.

---

## 2. World-Space Object & Camera Motion ("The Motion of Things")

Replace static 2D slides and boxy overlays with **continuous physical 3D camera journeys and tangible diorama mechanics**:

- **Seamless Portal & Screen Dive Transitions:** Move directly *through* a scene element into the next world—e.g., dollying into an animated billboard, window frame, rock fracture, or living-room TV screen so the screen image expands to become the next 3D environment (`1.5–4.0s` beat cadence).
- **Stepped / Escalating Camera Tracks:** Link multi-era or multi-scale concepts using continuous 3D camera climbs or tilts along physical terrain (e.g., tilting up a giant stone staircase where each step stages a self-contained diorama: cell -> aquarium -> caveman -> city -> orrery solar system -> spiral galaxy).
- **Tangible 3D Diorama Props (No Floating Cards):** Stage ideas as physical scale models resting inside real 3D lighting and surfaces:
  - Brass/steel rotating planetary orreries mounted on stone ledges.
  - Vertical rockets blasting from urban streets with flickering multi-cone exhaust glow and expanding multi-sphere smoke billows.
  - Glowing fractured ground seams splitting open to reveal fossils, magma, or subterranean strata.
  - Towering translucent geometric energy walls/barriers behind human figures to convey physical obstacles or thresholds.
- **Articulated Mechanical Precision:** Machines (rovers, drill arms, satellite dish arrays, sample capsules) move strictly along realistic mechanical pivots—joints rotate smoothly on axis pins, linear actuators/sample tubes telescope cleanly out of housings, and rotating arrays sweep in coordinated unison.
- **Dynamic Camera Grammar:** Combine slow dolly creep during setup lines (`scale/z` push) with brisk whip-pans, dramatic crane tilt-ups, and rapid zoom-ins to macro details (`easing: cubic-bezier / easeInOutCubic`), keeping constant spatial depth across cuts.

---

## 3. Pipeline Integration
- Combine this style with [openfilm_trigger.md](file:///c:/Users/c-deepak.sharma/Desktop/content/.agents/rules/openfilm_trigger.md) (`film.html` + Three.js WebGL `window.film.frame(t)` deterministic scenes) and save all final rendered MP4s into `1.final content/`.
