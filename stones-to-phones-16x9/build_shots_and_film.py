import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT, "beats.json"), "r", encoding="utf-8") as f:
    BEATS = json.load(f)

SHOTS_DIR = os.path.join(ROOT, "shots")
os.makedirs(SHOTS_DIR, exist_ok=True)

ALL_URLS = {
    "ref01": "../assets/images/ref01_stone_sand.jpg",
    "ref02": "../assets/images/ref02_bronze_lens.jpg",
    "ref03": "../assets/images/ref03_tubes_transistor.jpg",
    "ref04": "../assets/images/ref04_euv_chamber.jpg",
    "ref05": "../assets/images/ref05_phone_cutaway.jpg",
    "ref06": "../assets/images/ref06_flint_fire.jpg",
    "ref07": "../assets/images/ref07_sand_silicon.jpg",
    "ref08": "../assets/images/ref08_steam_telegraph.jpg",
    "ref09": "../assets/images/ref09_virus_transistor.jpg",
    "flint": "../assets/images/real_flint_rock.jpg",
    "wafer": "../assets/images/real_wafer_iridescent.jpg",
    "die486": "../assets/images/real_die_intel486.jpg",
    "cleanroomLitho": "../assets/images/real_cleanroom_litho.jpg",
    "laserHead": "../assets/images/real_laser_litho_head.jpg",
    "spChipPenny": "../assets/sprites/nasa_chip_penny.jpg",
    "spKeyboard": "../assets/sprites/real_keyboard_dark.jpg",
    "spFiber": "../assets/sprites/real_fiber_bokeh.jpg",
    "spCircuitRack": "../assets/sprites/real_circuit_rack.jpg",
    "spEarthOrbit": "../assets/sprites/real_earth_lights_orbit.jpg",
    "spCleanMirror": "../assets/sprites/real_cleanroom_mirror.jpg",
    "spEarthGlobe": "../assets/sprites/nasa_earth_night_globe.jpg",
    "spForging": "../assets/sprites/real_forging_sparks.jpg",
    "spForgingWeld": "../assets/sprites/real_forging_weld.jpg",
    "spLiquid": "../assets/sprites/real_liquid_metal.jpg",
    "spArcFlash": "../assets/sprites/real_arc_flash.jpg",
    "spTesla": "../assets/sprites/real_tesla_plasma.jpg",
    "spFabRails": "../assets/sprites/real_fab_rails.jpg",
    "spTemNano": "../assets/sprites/real_tem_nanosheet.jpg",
    "spSatOptics": "../assets/sprites/real_sat_optics_dark.jpg",
}


def shot_html(shot_id, title, keys, body_js):
    needed = json.dumps({k: ALL_URLS[k] for k in keys})
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1920, height=1080">
<title>{title}</title>
<style>
  @font-face {{
    font-family: 'Jost';
    src: url('../assets/fonts/Jost.ttf') format('truetype');
    font-weight: 100 900;
    font-style: normal;
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
  canvas {{ display: block; width: 1920px; height: 1080px; }}
</style>
<script src="shared.js"></script>
</head>
<body>
<canvas id="c" width="1920" height="1080"></canvas>
<script>
(() => {{
  const D = window.DOC;
  const {{ W, H, BEATS, clamp, lerp, invlerp, smoothstep, easeOutCubic, easeInOutCubic }} = D;
  const SHOT_START = BEATS.shots["{shot_id}"].start;
  const SHOT_DUR = BEATS.shots["{shot_id}"].end - BEATS.shots["{shot_id}"].start;
  const cv = document.getElementById('c');
  const ctx = cv.getContext('2d');

  const NEEDED = {needed};
  const IMG = {{}};
  for (const [k, u] of Object.entries(NEEDED)) {{
    const im = new Image();
    im.src = u;
    IMG[k] = im;
  }}

  window.film = {{
    ready: false,
    async init() {{
      await Promise.all(Object.values(IMG).map(im => new Promise(res => {{
        if (im.complete) return res();
        im.onload = res;
        im.onerror = res;
      }})));
      await Promise.all(Object.values(IMG).map(im => (im.decode ? im.decode().catch(() => {{}}) : Promise.resolve())));
      if (document.fonts && document.fonts.ready) await document.fonts.ready;
      this.ready = true;
    }},
    frame(t) {{
      const absT = SHOT_START + t;
{body_js}
    }}
  }};
}})();
</script>
</body>
</html>
"""


SHOT1_BODY = """      D.drawObsidianStudio(ctx, t, { mode: t > 10.2 ? 'cyan' : 'amber', lightX: 0.48, lightY: 0.44 });

      // 0.0 -> 5.4s: Macro push on Ref 01 stone/quartz + diagonal wipe into glowing processor core (Ref 05)
      const p1End = 1.0 - smoothstep(4.9, 5.7, t);
      if (p1End > 0.01) {
        ctx.save();
        ctx.globalAlpha = p1End * smoothstep(-0.20, 0.35, t);
        const split = lerp(0.96, 0.28, easeInOutCubic(invlerp(1.9, 4.3, t)));
        D.drawSplitScreen(
          ctx, split, 145,
          () => {
            D.drawRealSceneBg(ctx, IMG.ref01, t, { alpha: 0.96, scale: 1.01 + t * 0.020 });
          },
          () => {
            D.drawRealSceneBg(ctx, IMG.ref05, Math.max(0, t - 1.8), { alpha: 0.86, scale: 1.65 - (t - 1.8) * 0.06 });
            D.drawChipFlythrough(ctx, t, 0.72);
          },
          { glow: '#FF9E1B' }
        );
        D.drawKineticPhrase(ctx, '3,000,000 YEARS', 'Curiosity Forged in Stone, Metal & Sand', 112, 860, smoothstep(0.35, 1.0, t) * (1 - smoothstep(4.6, 5.3, t)), '#FF9E1B', { kicker: 'THE ORIGIN' });
        ctx.restore();
      }

      // 5.1 -> 10.8s: Animated 3-panel cinema Triptych syncing "stone, metal, and plain beach sand"
      const pTrip = smoothstep(4.9, 5.6, t) * (1 - smoothstep(10.2, 11.0, t));
      if (pTrip > 0.01) {
        D.drawTriptych(ctx, [
          { img: IMG.flint, kicker: '01 • RAW EARTH', title: 'STONE', sub: 'Granite & Flint Silica', accent: '#FF9E1B', reveal: invlerp(5.2, 6.2, t) },
          { img: IMG.spForging, sprite: { cols: 5, rows: 4, frames: 20 }, prog: (t - 5.1) * 0.28, kicker: '02 • REFINED ORE', title: 'METAL', sub: 'Copper & Foundry Iron', accent: '#FACC15', reveal: invlerp(6.8, 7.8, t) },
          { img: IMG.ref07, kicker: '03 • PURE QUARTZ', title: 'SAND', sub: 'SiO2 Crystal Lattice', accent: '#22D3EE', reveal: invlerp(8.3, 9.3, t) },
        ], t, pTrip);
      }

      // 10.4 -> 14.5s: Quartz Sand -> Monocrystalline Ingot/Wafer + Silicon Purification Flow + NASA Chip/Penny scale
      const pPurify = smoothstep(10.2, 10.9, t) * (1 - smoothstep(13.8, 14.6, t));
      if (pPurify > 0.01) {
        const subSplit = lerp(0.88, 0.42, easeInOutCubic(invlerp(11.6, 13.4, t)));
        ctx.save();
        ctx.globalAlpha = pPurify;
        D.drawSplitScreen(
          ctx, subSplit, 120,
          () => D.drawRealSceneBg(ctx, IMG.ref07, t - 10.0, { alpha: 0.90, scale: 1.02 + (t - 10.0) * 0.014 }),
          () => D.drawFullBleedSprite(ctx, IMG.spChipPenny, { cols: 4, rows: 3, frames: 12 }, (t - 11.2) * 0.28, t - 11.2, { alpha: 0.94, scale: 1.05 }),
          { glow: '#22D3EE' }
        );
        D.drawSiliconPurifyAnim(ctx, t, invlerp(10.4, 12.8, t), pPurify * (1 - smoothstep(13.4, 14.2, t)));
        D.drawKineticPhrase(ctx, '99.9999999% Si', 'Beach Sand Purified Into Atomic Logic', W - 110, 170, smoothstep(10.6, 11.2, t) * (1 - smoothstep(13.6, 14.4, t)), '#22D3EE', { align: 'right', kicker: 'SILICON INGOT' });
        ctx.restore();
      }

      // 14.0 -> 18.707s: Dark 3D Silicon Flythrough + Unbroken Chain Reaction Nodes
      const cChain = smoothstep(13.8, 14.6, t);
      if (cChain > 0.01) {
        D.drawRealSceneBg(ctx, IMG.wafer, t - 13.8, { alpha: 0.36 * cChain, scale: 1.04 + (t - 13.8) * 0.014 });
        D.drawChipFlythrough(ctx, t - 11.0, 0.85 * cChain);
        D.drawChainReactionNodes(ctx, t, smoothstep(14.2, 17.8, t), cChain);
        D.drawKineticPhrase(ctx, 'CHAIN REACTION', 'Stone to Silicon Intelligence — One Continuous Path', W * 0.5, 185, cChain * (1 - smoothstep(17.9, 18.6, t)), '#22D3EE', { align: 'center', kicker: 'THE THESIS', size: 64 });
      }

      const fadeOut = 1 - smoothstep(SHOT_DUR - 0.38, SHOT_DUR, t);
      if (fadeOut < 0.99) {
        ctx.fillStyle = `rgba(0,0,0,${(1 - fadeOut).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
      }
      D.drawFilmGrain(ctx, absT, 0.020, { cool: t > 10.4 });
      D.drawDocCaption(ctx, absT, { accent: t > 10.4 ? 'rgba(34, 211, 238, 0.55)' : 'rgba(255, 158, 27, 0.55)' });"""


SHOT2_BODY = """      D.drawObsidianStudio(ctx, t, { mode: t > 20.0 ? 'cyan' : 'amber', lightX: 0.46, lightY: 0.46 });

      // 0.0 -> 5.75s: Cracking Flint Stones (Ref 06) exploding into ballistic embers + forging sparks
      const aFire = smoothstep(-0.2, 0.35, t) * (1 - smoothstep(5.1, 5.9, t));
      if (aFire > 0.01) {
        const splitF = lerp(0.95, 0.40, easeInOutCubic(invlerp(2.2, 4.3, t)));
        ctx.save();
        ctx.globalAlpha = aFire;
        D.drawSplitScreen(
          ctx, splitF, 130,
          () => D.drawRealSceneBg(ctx, IMG.ref06, t, { alpha: 0.96, scale: 1.02 + t * 0.018 }),
          () => D.drawFullBleedSprite(ctx, IMG.spForging, { cols: 5, rows: 4, frames: 20 }, t * 0.28, t, { alpha: 0.90, scale: 1.05 }),
          { glow: '#FF9E1B' }
        );
        D.drawFlintSparksAnim(ctx, t, W * 0.5, H * 0.52, aFire * 0.85);
        D.drawKineticPhrase(ctx, 'FLINT & FIRE', 'First Controlled Chemical Energy', 112, 178, smoothstep(0.4, 1.1, t) * (1 - smoothstep(4.9, 5.6, t)), '#FF9E1B', { kicker: 'THE SPARK' });
        ctx.restore();
      }

      // 5.5 -> 11.75s: Farming, Cities & Writing -> Real ISS Night Orbit Civilization Lights
      const aCity = smoothstep(5.3, 6.1, t) * (1 - smoothstep(11.1, 11.9, t));
      if (aCity > 0.01) {
        D.drawFullBleedSprite(ctx, IMG.spEarthOrbit, { cols: 4, rows: 3, frames: 12 }, (t - 5.3) * 0.18, t - 5.3, { alpha: 0.94 * aCity, scale: 1.04 + (t - 5.3) * 0.012 });
        D.drawKineticPhrase(ctx, 'CITIES & WRITING', 'Knowledge Outlives One Lifetime', W - 112, 178, smoothstep(5.8, 6.6, t) * (1 - smoothstep(10.8, 11.6, t)), '#FACC15', { align: 'right', kicker: 'COLLECTIVE MEMORY' });
      }

      // 11.5 -> 16.6s: Melting Solid Rock -> Copper, Bronze & Iron (Ref 02 Crucible Glow -> Real Welding Sparks)
      const aMelt = smoothstep(11.3, 12.1, t) * (1 - smoothstep(16.0, 16.8, t));
      if (aMelt > 0.01) {
        const sm = lerp(0.88, 0.36, easeInOutCubic(invlerp(12.8, 15.1, t)));
        ctx.save();
        ctx.globalAlpha = aMelt;
        D.drawSplitScreen(
          ctx, sm, 130,
          () => D.drawRealSceneBg(ctx, IMG.ref02, t - 11.3, { alpha: 0.96, scale: 1.28, panX: 210 }),
          () => D.drawFullBleedSprite(ctx, IMG.spForgingWeld, { cols: 4, rows: 3, frames: 12 }, (t - 12.6) * 0.32, t - 12.6, { alpha: 0.95, scale: 1.06 }),
          { glow: '#FF9E1B' }
        );
        D.drawKineticPhrase(ctx, 'COPPER • BRONZE • IRON', 'Furnaces Unlocked Metallurgy', 112, 855, smoothstep(11.8, 12.5, t) * (1 - smoothstep(15.7, 16.5, t)), '#FF9E1B', { kicker: 'METALLURGY', size: 52 });
        ctx.restore();
      }

      // 16.3 -> 20.5s: Total Plot Twist -> Melting Sand into Clear Glass (Ref 02 sweep to optical glass)
      const aGlass = smoothstep(16.1, 16.9, t) * (1 - smoothstep(19.9, 20.7, t));
      if (aGlass > 0.01) {
        const pan = lerp(80, -80, invlerp(16.4, 20.2, t));
        D.drawRealSceneBg(ctx, IMG.ref02, t - 16.1, { alpha: 0.95 * aGlass, scale: 1.12, panX: pan });
        D.drawKineticPhrase(ctx, 'SAND INTO GLASS', 'Refracting Light at n = 1.52', W - 112, 178, smoothstep(16.5, 17.2, t) * (1 - smoothstep(19.6, 20.3, t)), '#7DD3FC', { align: 'right', kicker: 'PLOT TWIST • SILICA OPTICS' });
      }

      // 20.1 -> 26.8s: Telescopes & Microscopes -> NASA Precision Mirrors Split w/ Live Snell Raytrace
      const aOptics = smoothstep(19.9, 20.7, t) * (1 - smoothstep(26.1, 26.9, t));
      if (aOptics > 0.01) {
        const sOpt = lerp(0.42, 0.0, easeInOutCubic(invlerp(22.6, 25.4, t)));
        ctx.save();
        ctx.globalAlpha = aOptics;
        D.drawSplitScreen(
          ctx, sOpt, 125,
          () => D.drawFullBleedSprite(ctx, IMG.spCleanMirror, { cols: 5, rows: 3, frames: 15 }, (t - 19.9) * 0.20, t - 19.9, { alpha: 0.92, scale: 1.05 }),
          () => D.drawOpticalRaytrace(ctx, t - 19.9, smoothstep(22.2, 24.8, t), 1.0),
          { glow: '#7DD3FC' }
        );
        D.drawKineticPhrase(ctx, 'BENDING LIGHT', 'Telescopes to Stars • Microscopes to Cells', 112, 175, smoothstep(20.4, 21.1, t) * (1 - smoothstep(25.8, 26.6, t)), '#7DD3FC', { kicker: 'CURVED LENSES', size: 54 });
        ctx.restore();
      }

      // 26.4 -> 32.257s: Exact optics needed for computers -> Optical Fiber Conduits & Laser Litho Lens
      const aTools = smoothstep(26.2, 27.0, t);
      if (aTools > 0.01) {
        const st = lerp(0.85, 0.25, easeInOutCubic(invlerp(27.8, 30.6, t)));
        ctx.save();
        ctx.globalAlpha = aTools;
        D.drawSplitScreen(
          ctx, st, 125,
          () => D.drawFullBleedSprite(ctx, IMG.spFiber, { cols: 4, rows: 3, frames: 12 }, (t - 26.2) * 0.26, t - 26.2, { alpha: 0.92, scale: 1.05 }),
          () => D.drawRealSceneBg(ctx, IMG.laserHead, t - 26.5, { alpha: 0.92, scale: 1.05 + (t - 26.5) * 0.014 }),
          { glow: '#22D3EE' }
        );
        D.drawKineticPhrase(ctx, 'FUTURE COMPUTE OPTICS', 'Light Itself Becomes the Chisel', W - 112, 178, smoothstep(26.8, 27.5, t) * (1 - smoothstep(31.4, 32.1, t)), '#22D3EE', { align: 'right', kicker: 'CENTURIES LATER', size: 50 });
        ctx.restore();
      }

      const fadeOut = 1 - smoothstep(SHOT_DUR - 0.38, SHOT_DUR, t);
      if (fadeOut < 0.99) {
        ctx.fillStyle = `rgba(0,0,0,${(1 - fadeOut).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
      }
      D.drawFilmGrain(ctx, absT, 0.020, { cool: t > 19.5 });
      D.drawDocCaption(ctx, absT, { accent: t > 19.5 ? 'rgba(125, 211, 252, 0.55)' : 'rgba(255, 158, 27, 0.55)' });"""


SHOT3_BODY = """      D.drawObsidianStudio(ctx, t, { mode: t < 9.8 ? 'violet' : 'amber', lightX: 0.5, lightY: 0.45 });

      // 0.0 -> 3.8s: Printing press, Steam Engine & Leyden Jar Batteries (Ref 08 chiaroscuro studio)
      const aSteam = smoothstep(-0.2, 0.35, t) * (1 - smoothstep(3.4, 4.1, t));
      if (aSteam > 0.01) {
        D.drawRealSceneBg(ctx, IMG.ref08, t, { alpha: 0.96 * aSteam, scale: 1.01 + t * 0.016 });
        D.drawKineticPhrase(ctx, 'STEAM & SPARKS', 'Mechanizing Muscle, Capturing Charge', 112, 178, smoothstep(0.35, 0.95, t) * (1 - smoothstep(3.2, 3.8, t)), '#A78BFA', { kicker: 'THE INDUSTRIAL LEAP' });
      }

      // 3.7 -> 9.8s: Trapping Electricity -> High-Voltage Arcs + Tesla Plasma + Illuminated Planet Grid
      const aElec = smoothstep(3.5, 4.2, t) * (1 - smoothstep(9.2, 10.0, t));
      if (aElec > 0.01) {
        const nEarth = lerp(0.95, 0.15, easeInOutCubic(invlerp(5.8, 8.2, t)));
        ctx.save();
        ctx.globalAlpha = aElec;
        D.drawSplitScreen(
          ctx, nEarth, 130,
          () => {
            if (t < 5.6) {
              D.drawFullBleedSprite(ctx, IMG.spArcFlash, { cols: 4, rows: 3, frames: 12 }, (t - 3.5) * 0.32, t - 3.5, { alpha: 0.92, scale: 1.06 });
            } else {
              D.drawFullBleedSprite(ctx, IMG.spTesla, { cols: 5, rows: 4, frames: 20 }, (t - 3.5) * 0.30, t - 3.5, { alpha: 0.90, scale: 1.04 });
            }
            D.drawHighVoltageArc(ctx, t, 0.55);
          },
          () => D.drawFullBleedSprite(ctx, IMG.spEarthGlobe, { cols: 5, rows: 4, frames: 20 }, (t - 5.8) * 0.20, t - 5.8, { alpha: 0.94, scale: 1.05 }),
          { glow: '#A78BFA' }
        );
        D.drawKineticPhrase(ctx, 'TAMING LIGHTNING', 'Batteries • Continental Signals • Night Grid', W - 112, 178, smoothstep(3.8, 4.4, t) * (1 - smoothstep(9.0, 9.7, t)), '#A78BFA', { align: 'right', kicker: 'ELECTROMAGNETISM', size: 52 });
        ctx.restore();
      }

      // 9.5 -> 17.6s: Vacuum Tube Binary Switches (1 / 0) on Ref 03 macro studio
      const aTubes = smoothstep(9.3, 10.0, t) * (1 - smoothstep(17.0, 17.8, t));
      if (aTubes > 0.01) {
        D.drawRealSceneBg(ctx, IMG.ref03, t - 9.3, { alpha: 0.52 * aTubes, scale: 1.02 + (t - 9.3) * 0.008 });
        D.drawLogicTransition(ctx, t - 9.3, 0.0, aTubes);
        D.drawKineticPhrase(ctx, 'ONES & ZEROS', 'Vacuum Tubes Gate Electron Streams', 112, 175, smoothstep(9.8, 10.5, t) * (1 - smoothstep(16.6, 17.4, t)), '#FF9E1B', { kicker: 'BINARY SWITCHES' });
      }

      // 17.4 -> 24.7s: Machine Does Math -> Room-Sized Computers & Burnout Crisis (Split w/ NASA Circuit Rack)
      const aBurn = smoothstep(17.2, 18.0, t) * (1 - smoothstep(24.0, 24.8, t));
      if (aBurn > 0.01) {
        const sBurn = lerp(0.55, 0.35, easeInOutCubic(invlerp(18.6, 21.8, t)));
        ctx.save();
        ctx.globalAlpha = aBurn;
        D.drawSplitScreen(
          ctx, sBurn, 115,
          () => D.drawFullBleedSprite(ctx, IMG.spCircuitRack, { cols: 4, rows: 3, frames: 12 }, (t - 17.2) * 0.28, t - 17.2, { alpha: 0.90, scale: 1.06 }),
          () => {
            D.drawRealSceneBg(ctx, IMG.ref03, t - 9.3, { alpha: 0.42, scale: 1.06 });
            D.drawLogicTransition(ctx, t - 9.3, invlerp(20.0, 24.7, t) * 0.45, 1.0);
          },
          { glow: '#EF4444' }
        );
        D.drawKineticPhrase(ctx, 'ROOM-SIZED FRAGILITY', 'Hot Glass Filaments Burned Out Constantly', W - 112, 175, smoothstep(18.2, 18.9, t) * (1 - smoothstep(23.7, 24.5, t)), '#EF4444', { align: 'right', kicker: 'THE CATCH', size: 48 });
        ctx.restore();
      }

      // 24.4 -> 30.642s: Solid-State Transistor Breakthrough -> Macro Die486 & Wafer Crossfade
      const aTrans = smoothstep(24.2, 24.9, t);
      if (aTrans > 0.01) {
        const sTr = lerp(0.82, 0.38, easeInOutCubic(invlerp(25.5, 28.4, t)));
        ctx.save();
        ctx.globalAlpha = aTrans;
        D.drawSplitScreen(
          ctx, sTr, 125,
          () => {
            D.drawRealSceneBg(ctx, IMG.ref03, t - 24.0, { alpha: 0.55, scale: 1.12 });
            D.drawLogicTransition(ctx, t - 9.3, 0.65 + invlerp(24.4, 27.6, t) * 0.35, 1.0);
          },
          () => D.drawRealSceneBg(ctx, IMG.die486, t - 24.4, { alpha: 0.94, scale: 1.04 + (t - 24.4) * 0.016 }),
          { glow: '#22D3EE' }
        );
        D.drawKineticPhrase(ctx, 'THE TRANSISTOR', 'Solid-State Switch Carved From Silicon Sand', 112, 175, smoothstep(24.8, 25.4, t) * (1 - smoothstep(29.8, 30.5, t)), '#22D3EE', { kicker: 'SOLID-STATE LEAP', size: 56 });
        ctx.restore();
      }

      const fadeOut = 1 - smoothstep(SHOT_DUR - 0.38, SHOT_DUR, t);
      if (fadeOut < 0.99) {
        ctx.fillStyle = `rgba(0,0,0,${(1 - fadeOut).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
      }
      D.drawFilmGrain(ctx, absT, 0.020, { cool: t > 24.0 });
      D.drawDocCaption(ctx, absT, { accent: t > 24.0 ? 'rgba(34, 211, 238, 0.55)' : 'rgba(167, 139, 250, 0.55)' });"""


SHOT4_BODY = """      D.drawObsidianStudio(ctx, t, { mode: 'violet', lightX: 0.48, lightY: 0.45 });

      // 0.0 -> 7.2s: Flipping Microscope Lenses Backward -> Inverted Optical Projection
      const aInvert = smoothstep(-0.2, 0.35, t) * (1 - smoothstep(6.6, 7.4, t));
      if (aInvert > 0.01) {
        D.drawRealSceneBg(ctx, IMG.laserHead, t, { alpha: 0.38 * aInvert, scale: 1.03 + t * 0.008 });
        D.drawPhotolithoShrink(ctx, t, aInvert);
        D.drawKineticPhrase(ctx, 'SHRINKING LIGHT', 'Microscope Lenses Flipped Backward', 112, 175, smoothstep(0.4, 1.0, t) * (1 - smoothstep(6.3, 7.0, t)), '#FF9E1B', { kicker: 'REVERSE OPTICS' });
      }

      // 7.0 -> 12.2s: Photolithography Printing -> Yellow Cleanroom Split into Real Overhead Fab Rails
      const aClean = smoothstep(6.8, 7.5, t) * (1 - smoothstep(11.6, 12.4, t));
      if (aClean > 0.01) {
        const sFab = lerp(0.85, 0.35, easeInOutCubic(invlerp(8.2, 10.6, t)));
        ctx.save();
        ctx.globalAlpha = aClean;
        D.drawSplitScreen(
          ctx, sFab, 130,
          () => D.drawRealSceneBg(ctx, IMG.cleanroomLitho, t - 6.8, { alpha: 0.94, scale: 1.04 + (t - 6.8) * 0.01 }),
          () => D.drawFullBleedSprite(ctx, IMG.spFabRails, { cols: 4, rows: 3, frames: 12 }, (t - 8.0) * 0.25, t - 8.0, { alpha: 0.92, scale: 1.05 }),
          { glow: '#FACC15' }
        );
        D.drawKineticPhrase(ctx, 'PHOTOLITHOGRAPHY', 'Printing Billions of Traces With Light', 112, 855, smoothstep(7.3, 8.0, t) * (1 - smoothstep(11.3, 12.0, t)), '#FACC15', { kicker: 'SILICON FOUNDRY', size: 52 });
        ctx.restore();
      }

      // 11.9 -> 15.8s: Smaller than Wavelength of Light -> Real Iridescent Silicon Diffraction Wafer
      const aWall = smoothstep(11.7, 12.4, t) * (1 - smoothstep(15.2, 16.0, t));
      if (aWall > 0.01) {
        D.drawRealSceneBg(ctx, IMG.wafer, t - 11.7, { alpha: 0.92 * aWall, scale: 1.05 + (t - 11.7) * 0.020 });
        D.drawKineticPhrase(ctx, 'DIFFRACTION WALL', 'Switches Got Smaller Than Light Itself', W * 0.5, 190, smoothstep(12.1, 12.7, t) * (1 - smoothstep(14.9, 15.6, t)), '#F43F5E', { align: 'center', kicker: 'THE BARRIER', size: 58 });
      }

      // 15.5 -> 22.2s: Extreme Ultraviolet System (Ref 04 Chamber + NASA Mirror Split)
      const aEuvIntro = smoothstep(15.3, 16.0, t) * (1 - smoothstep(21.6, 22.4, t));
      if (aEuvIntro > 0.01) {
        const sEuv = lerp(0.94, 0.34, easeInOutCubic(invlerp(17.8, 20.6, t)));
        ctx.save();
        ctx.globalAlpha = aEuvIntro;
        D.drawSplitScreen(
          ctx, sEuv, 135,
          () => D.drawRealSceneBg(ctx, IMG.ref04, t - 15.3, { alpha: 0.94, scale: 1.02 + (t - 15.3) * 0.014 }),
          () => D.drawFullBleedSprite(ctx, IMG.spCleanMirror, { cols: 5, rows: 3, frames: 15 }, (t - 17.8) * 0.22, t - 17.8, { alpha: 0.94, scale: 1.05 }),
          { glow: '#A78BFA' }
        );
        D.drawKineticPhrase(ctx, 'EXTREME ULTRAVIOLET', '13.5nm Wavelength Vacuum Architecture', 112, 175, smoothstep(15.8, 16.5, t) * (1 - smoothstep(21.3, 22.0, t)), '#A78BFA', { kicker: 'EUV SYSTEM', size: 54 });
        ctx.restore();
      }

      // 21.9 -> 29.4s: Tin Droplets Blasted Twice -> 40x Hotter Than Sun Surface (Physics Over Ref 04)
      const aPlasma = smoothstep(21.7, 22.5, t) * (1 - smoothstep(28.8, 29.6, t));
      if (aPlasma > 0.01) {
        D.drawRealSceneBg(ctx, IMG.ref04, t - 21.7, { alpha: 0.40 * aPlasma, scale: 1.08 });
        D.drawEUVChamberPhysics(ctx, t - 21.9, 0.5, aPlasma);
        D.drawKineticPhrase(ctx, '220,000 K PLASMA', 'Dual Laser Pulses Blast Molten Tin at 50 kHz', 112, 175, smoothstep(22.4, 23.1, t) * (1 - smoothstep(28.5, 29.3, t)), '#22D3EE', { kicker: '40x SUN SURFACE', size: 54 });
      }

      // 29.1 -> 33.4s: Bragg Mirrors Flat (<1mm over Germany) -> Real Electron Microscopy 5nm Nanosheets!
      const aMirrorNano = smoothstep(28.9, 29.6, t) * (1 - smoothstep(32.8, 33.6, t));
      if (aMirrorNano > 0.01) {
        const sMir = lerp(0.86, 0.36, easeInOutCubic(invlerp(30.0, 31.8, t)));
        ctx.save();
        ctx.globalAlpha = aMirrorNano;
        D.drawSplitScreen(
          ctx, sMir, 120,
          () => D.drawFullBleedSprite(ctx, IMG.spCleanMirror, { cols: 5, rows: 3, frames: 15 }, (t - 28.9) * 0.24, t - 28.9, { alpha: 0.92, scale: 1.06 }),
          () => D.drawFullBleedSprite(ctx, IMG.spTemNano, { cols: 4, rows: 3, frames: 12 }, (t - 29.8) * 0.22, t - 29.8, { alpha: 0.94, scale: 1.05 }),
          { glow: '#22D3EE' }
        );
        D.drawKineticPhrase(ctx, '5nm SILICON GATES', 'Mirrors Flat to < 1mm Scaled Across Germany', W - 112, 175, smoothstep(29.3, 29.9, t) * (1 - smoothstep(32.0, 32.7, t)), '#22D3EE', { align: 'right', kicker: 'REAL ELECTRON MICROSCOPY', size: 50 });
        ctx.restore();
      }

      // 33.2 -> 37.530s: Ref 09 Nanoscale FinFET vs Virus + Scale Rings Compare!
      const aScale = smoothstep(33.0, 33.7, t);
      if (aScale > 0.01) {
        D.drawRealSceneBg(ctx, IMG.ref09, t - 33.0, { alpha: 0.72 * aScale, scale: 1.02 + (t - 33.0) * 0.016 });
        D.drawScaleZoomCompare(ctx, t - 33.0, invlerp(33.4, 36.8, t), aScale * 0.94);
        D.drawKineticPhrase(ctx, 'SMALLER THAN A VIRUS', '3–5 Nanometer Transistors', W * 0.5, 175, smoothstep(33.5, 34.2, t) * (1 - smoothstep(SHOT_DUR - 0.5, SHOT_DUR, t)), '#22D3EE', { align: 'center', kicker: 'NANOSCALE REALITY', size: 54 });
      }

      const fadeOut = 1 - smoothstep(SHOT_DUR - 0.38, SHOT_DUR, t);
      if (fadeOut < 0.99) {
        ctx.fillStyle = `rgba(0,0,0,${(1 - fadeOut).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
      }
      D.drawFilmGrain(ctx, absT, 0.022, { cool: true });
      D.drawDocCaption(ctx, absT, { accent: 'rgba(139, 92, 246, 0.60)' });"""


SHOT5_BODY = """      D.drawObsidianStudio(ctx, t, { mode: t < 10.6 ? 'cyan' : 'amber', lightX: 0.5, lightY: 0.48 });

      // 0.0 -> 5.4s: Real chip next to penny zooming out -> Matte-black phone processor cutaway
      const aMicro = smoothstep(-0.2, 0.40, t) * (1 - smoothstep(4.7, 5.5, t));
      if (aMicro > 0.01) {
        const sp1 = lerp(0.88, 0.25, easeInOutCubic(invlerp(1.4, 4.4, t)));
        ctx.save();
        ctx.globalAlpha = aMicro;
        D.drawSplitScreen(
          ctx, sp1, 130,
          () => D.drawFullBleedSprite(ctx, IMG.spChipPenny, { cols: 4, rows: 3, frames: 12 }, t * 0.24, t, { alpha: 0.95, scale: 1.06 }),
          () => D.drawWaferToPhoneCutaway(ctx, t, IMG.ref05, 0.22, 1.0),
          { glow: '#22D3EE' }
        );
        D.drawKineticPhrase(ctx, '10+ BILLION SWITCHES', 'Flipping Billions of Times Per Second', 112, 175, smoothstep(0.45, 1.1, t) * (1 - smoothstep(4.5, 5.2, t)), '#22D3EE', { kicker: 'SMALLER THAN A FINGERNAIL', size: 54 });
        ctx.restore();
      }

      // 5.1 -> 10.8s: Stream Video, Translate Languages, Connect Worldwide -> Keyboard & ISS Earth Orbit Split!
      const aConn = smoothstep(4.9, 5.7, t) * (1 - smoothstep(10.1, 10.9, t));
      if (aConn > 0.01) {
        const sp2 = lerp(0.86, 0.34, easeInOutCubic(invlerp(6.5, 9.2, t)));
        ctx.save();
        ctx.globalAlpha = aConn;
        D.drawSplitScreen(
          ctx, sp2, 125,
          () => D.drawFullBleedSprite(ctx, IMG.spKeyboard, { cols: 4, rows: 3, frames: 12 }, (t - 4.9) * 0.28, t - 4.9, { alpha: 0.94, scale: 1.06 }),
          () => D.drawFullBleedSprite(ctx, IMG.spEarthOrbit, { cols: 4, rows: 3, frames: 12 }, (t - 6.2) * 0.20, t - 6.2, { alpha: 0.94, scale: 1.05 }),
          { glow: '#FF9E1B' }
        );
        D.drawKineticPhrase(ctx, 'PLANETARY INTELLIGENCE', 'Stream • Translate • Connect Worldwide', W - 112, 175, smoothstep(5.5, 6.2, t) * (1 - smoothstep(9.9, 10.7, t)), '#FF9E1B', { align: 'right', kicker: 'SILICON AT WORK', size: 52 });
        ctx.restore();
      }

      // 10.5 -> 15.6s: Flashback Comparison: Flint Sparks in Cave (Ref 06) <-> EUV Tin Plasma Lasers (Ref 04)
      const aEcho = smoothstep(10.3, 11.0, t) * (1 - smoothstep(14.9, 15.6, t));
      if (aEcho > 0.01) {
        ctx.save();
        ctx.globalAlpha = aEcho;
        D.drawSplitScreen(
          ctx, 0.50, 140,
          () => D.drawRealSceneBg(ctx, IMG.ref06, t - 10.3, { alpha: 0.96, scale: 1.04 + (t - 10.3) * 0.015 }),
          () => D.drawRealSceneBg(ctx, IMG.ref04, t - 10.3, { alpha: 0.96, scale: 1.04 + (t - 10.3) * 0.015 }),
          { glow: '#FACC15' }
        );
        D.drawKineticPhrase(ctx, 'STONE  ->  PLASMA', 'We Never Stopped Reshaping the Earth', W * 0.5, 178, smoothstep(10.7, 11.3, t) * (1 - smoothstep(14.7, 15.4, t)), '#FACC15', { align: 'center', kicker: '3 MILLION YEARS LATER', size: 54 });
        ctx.restore();
      }

      // 15.4 -> 20.407s: Iconic Final Close -> Glowing Phone Processor Cutaway Pullback ("Until it woke up.")
      const aClose = smoothstep(15.2, 16.0, t);
      if (aClose > 0.01) {
        const pPull = invlerp(15.2, 19.2, t);
        D.drawWaferToPhoneCutaway(ctx, t, IMG.ref05, lerp(0.55, 1.0, pPull), aClose);
        const cEnd = smoothstep(16.0, 16.7, t) * (1 - smoothstep(SHOT_DUR - 1.0, SHOT_DUR - 0.1, t));
        D.drawKineticPhrase(ctx, 'UNTIL IT WOKE UP', 'We Kept Refining Sand', W * 0.5, 195, cEnd, '#FACC15', { align: 'center', kicker: 'STONE TO SILICON', size: 62 });
      }

      const endFade = 1 - smoothstep(SHOT_DUR - 1.15, SHOT_DUR, t);
      if (endFade < 0.99) {
        ctx.fillStyle = `rgba(0,0,0,${(1 - endFade).toFixed(3)})`;
        ctx.fillRect(0, 0, W, H);
      }
      D.drawFilmGrain(ctx, absT, 0.020, { cool: t < 10.6 });
      D.drawDocCaption(ctx, absT, { accent: 'rgba(255, 158, 27, 0.55)' });"""


SHOTS = [
    ("s01", "shot1.html", "Act 1 - The Hook", ["ref01", "ref05", "ref07", "flint", "wafer", "spForging", "spChipPenny"], SHOT1_BODY),
    ("s02", "shot2.html", "Act 2 - Fire, Metal, and Glass", ["ref02", "ref06", "laserHead", "spForging", "spForgingWeld", "spEarthOrbit", "spCleanMirror", "spFiber"], SHOT2_BODY),
    ("s03", "shot3.html", "Act 3 - Taming Lightning & Logic", ["ref03", "ref08", "die486", "spTesla", "spArcFlash", "spEarthGlobe", "spCircuitRack"], SHOT3_BODY),
    ("s04", "shot4.html", "Act 4 - Printing With Star-Hot Plasma", ["ref04", "ref09", "wafer", "laserHead", "cleanroomLitho", "spCleanMirror", "spFabRails", "spTemNano"], SHOT4_BODY),
    ("s05", "shot5.html", "Act 5 - The Payoff", ["ref04", "ref05", "ref06", "spChipPenny", "spKeyboard", "spEarthOrbit"], SHOT5_BODY),
]

sections = []
for sid, fname, title, keys, body in SHOTS:
    with open(os.path.join(SHOTS_DIR, fname), "w", encoding="utf-8") as f:
        f.write(shot_html(sid, title, keys, body))
    st = BEATS["shots"][sid]["start"]
    dur = BEATS["shots"][sid]["end"] - st
    sections.append(f'  <section><iframe src="shots/{fname}#t=0,{dur:.3f}" at="{st:.3f}"></iframe></section>')
    print(f"Wrote shots/{fname} ({len(keys)} assets, at={st:.3f}s dur={dur:.3f}s)")

sections.append('  <section><audio src="assets/audio/soundtrack_master.mp3" at="0"></audio></section>')

FILM_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1920, height=1080">
<title>How We Went From Stones to Phones?</title>
</head>
<body style="margin:0;background:#000;">
{chr(10).join(sections)}
</body>
</html>
"""

with open(os.path.join(ROOT, "film.html"), "w", encoding="utf-8") as f:
    f.write(FILM_HTML)
print(f"Wrote declarative film.html (total {BEATS['total_duration']:.3f}s)")
