import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT, "beats.json"), "r", encoding="utf-8") as f:
    BEATS = json.load(f)

SHOTS_DIR = os.path.join(ROOT, "shots")
os.makedirs(SHOTS_DIR, exist_ok=True)


def shot_html(shot_id, title, body_js):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, height=1920">
<title>{title}</title>
<style>
  @font-face {{
    font-family: 'Jost';
    src: url('../assets/fonts/Jost.ttf') format('truetype');
    font-weight: 100 900;
    font-style: normal;
  }}
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #02050c; }}
  canvas {{ position: absolute; inset: 0; width: 1080px; height: 1920px; display: block; }}
</style>
</head>
<body>
<canvas id="gl" width="1080" height="1920"></canvas>
<canvas id="hud" width="1080" height="1920"></canvas>
<script type="module">
import * as THREE from '../assets/lib/three.module.js';
import * as S from './shared.js';

const {{ W, H, BEATS, clamp, lerp, invlerp, smoothstep, easeOutCubic, easeInOutCubic, hash }} = S;
const SHOT_START = BEATS.shots["{shot_id}"].start;
const SHOT_DUR = BEATS.shots["{shot_id}"].end - BEATS.shots["{shot_id}"].start;

const glCanvas = document.getElementById('gl');
const hudCanvas = document.getElementById('hud');
const ctx = hudCanvas.getContext('2d');

const renderer = new THREE.WebGLRenderer({{
  canvas: glCanvas,
  antialias: true,
  powerPreference: 'high-performance',
  preserveDrawingBuffer: true
}});
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(44, W / H, 0.08, 260);
scene.add(camera);

const LOADED_TEX = [];
function loadImgTex(url) {{
  const texLoader = new THREE.TextureLoader();
  const tex = texLoader.load(url);
  tex.colorSpace = THREE.SRGBColorSpace;
  LOADED_TEX.push(new Promise(res => {{
    const im = new Image();
    im.onload = () => res();
    im.onerror = () => res();
    im.src = url;
  }}));
  return tex;
}}

{body_js}

window.film = {{
  ready: false,
  async init() {{
    await Promise.all(LOADED_TEX);
    if (document.fonts && document.fonts.ready) await document.fonts.ready;
    renderer.render(scene, camera);
    this.ready = true;
  }},
  frame(t) {{
    const absT = SHOT_START + t;
    const sp = S.getSpeechLevel(absT);
    renderAt(t, absT, sp);
    renderer.render(scene, camera);
  }}
}};
</script>
</body>
</html>
"""


SHOT1_BODY = """
scene.background = loadImgTex('../assets/images/nebula_bg.jpg');
scene.fog = new THREE.FogExp2(0x030816, 0.015);

// 3-point Cel-Toon + Cinema Rim Lighting (crisp explorer shading + planetary contrast)
const hemi = new THREE.HemisphereLight(0xA6C8FF, 0x262B4E, 1.30);
scene.add(hemi);
const keyLight = new THREE.DirectionalLight(0xFFF3DB, 1.85);
keyLight.position.set(3.2, 4.8, 5.2);
scene.add(keyLight);
const rimLight = new THREE.DirectionalLight(0xF59E0B, 1.15);
rimLight.position.set(-4.2, 2.8, -3.5);
scene.add(rimLight);
const holoPt = new THREE.PointLight(0x38BDF8, 1.6, 8);
holoPt.position.set(0.35, 1.5, 0.2);
scene.add(holoPt);

// Observatory Glass Floor + Glowing Pedestal Rings
const obsGroup = new THREE.Group();
scene.add(obsGroup);

const deck = new THREE.Mesh(
  new THREE.CylinderGeometry(4.6, 5.0, 0.16, 48),
  new THREE.MeshStandardMaterial({ color: 0x0A162B, metalness: 0.72, roughness: 0.24 })
);
deck.position.y = -0.08;
obsGroup.add(deck);

const deckRing = new THREE.Mesh(
  new THREE.TorusGeometry(2.15, 0.022, 12, 72),
  new THREE.MeshBasicMaterial({ color: 0x38BDF8, transparent: true, opacity: 0.65 })
);
deckRing.rotation.x = Math.PI * 0.5;
deckRing.position.y = 0.012;
obsGroup.add(deckRing);

const railRing = new THREE.Mesh(
  new THREE.TorusGeometry(2.85, 0.024, 10, 64, Math.PI * 1.15),
  new THREE.MeshStandardMaterial({ color: 0x1E293B, metalness: 0.85, roughness: 0.2 })
);
railRing.rotation.x = Math.PI * 0.5;
railRing.rotation.z = -Math.PI * 0.075;
railRing.position.set(0, 0.92, -0.35);
obsGroup.add(railRing);

const stars = S.createStarfield(THREE, 950, 14, 72);
scene.add(stars);

// Upgraded Cel-Toon Explorer Host (centered well inside left third so never cropped)
const host = S.createHumanRig(THREE, { role: 'host', withTablet: true });
host.root.position.set(-0.42, 0, 0.35);
host.root.rotation.y = 0.32;
scene.add(host.root);

// Earth & Hestia Hologram Worlds
const earth = S.createPlanet(THREE, 0.48, 'earth', 11);
earth.position.set(0.42, 1.56, -0.22);
scene.add(earth);

const hestia = S.createPlanet(THREE, 0.70, 'hestia', 29);
hestia.position.set(0.40, 1.62, -0.15);
hestia.scale.setScalar(0.001);
scene.add(hestia);

// Earth Extremes Full-Screen Parallax Showcase Plate (Beat 2: Ice vs Desert)
const extremesTex = loadImgTex('../assets/images/earth_extremes.jpg');
const extremesMat = new THREE.MeshBasicMaterial({ map: extremesTex, transparent: true, opacity: 0.0, depthTest: false, depthWrite: false });
const extremesPlane = new THREE.Mesh(new THREE.PlaneGeometry(13.2, 23.4), extremesMat);
extremesPlane.position.set(0, 0, -24);
extremesPlane.renderOrder = -5;
camera.add(extremesPlane);

// Deterministic floating ice/ember motes for Beat 2
const moteCount = 90;
const moteGeo = new THREE.BufferGeometry();
const motePos = new Float32Array(moteCount * 3);
const moteCol = new Float32Array(moteCount * 3);
for (let i = 0; i < moteCount; i++) {
  const isIce = i < moteCount / 2;
  const c = new THREE.Color(isIce ? 0xBAE6FD : 0xFBBF24);
  moteCol[i*3] = c.r; moteCol[i*3+1] = c.g; moteCol[i*3+2] = c.b;
}
moteGeo.setAttribute('position', new THREE.BufferAttribute(motePos, 3));
moteGeo.setAttribute('color', new THREE.BufferAttribute(moteCol, 3));
const moteMat = new THREE.PointsMaterial({ size: 0.055, vertexColors: true, transparent: true, opacity: 0.0, blending: THREE.AdditiveBlending, depthTest: false });
const motes = new THREE.Points(moteGeo, moteMat);
motes.renderOrder = 6;
camera.add(motes);

function drawHookPanel(ctx, t) {
  // Subtle HUD comparison bars during Beat 2 (Earth extremes)
  const a = smoothstep(2.7, 3.3, t) * (1 - smoothstep(6.3, 6.85, t));
  if (a <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = a;
  const pw = 880, px = (W - pw) / 2, py = 1235;
  ctx.fillStyle = 'rgba(4,10,22,0.78)';
  ctx.strokeStyle = 'rgba(56,189,248,0.45)';
  ctx.lineWidth = 2;
  ctx.beginPath();
  ctx.roundRect(px, py, pw, 155, 22);
  ctx.fill(); ctx.stroke();

  const cols = [
    { label: 'FROZEN ICE', val: '-60°C', pct: 0.28, col: '#7DD3FC' },
    { label: 'SCORCHING DESERT', val: '+52°C', pct: 0.22, col: '#F59E0B' },
    { label: 'EMPTY OCEAN', val: '71%', pct: 0.71, col: '#38BDF8' }
  ];
  const cw = (pw - 80) / 3;
  cols.forEach((c, idx) => {
    const cx = px + 32 + idx * (cw + 12);
    ctx.fillStyle = 'rgba(248,250,252,0.78)';
    ctx.font = '700 20px "Jost", sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText(c.label, cx, py + 42);

    ctx.fillStyle = c.col;
    ctx.font = '800 38px "Jost", sans-serif';
    ctx.fillText(c.val, cx, py + 92);

    ctx.fillStyle = 'rgba(255,255,255,0.14)';
    ctx.beginPath(); ctx.roundRect(cx, py + 114, cw - 12, 12, 6); ctx.fill();
    ctx.fillStyle = c.col;
    const fillP = easeOutCubic(clamp((t - 2.9 - idx * 0.15) / 0.9, 0, 1));
    ctx.beginPath(); ctx.roundRect(cx, py + 114, (cw - 12) * c.pct * fillP, 12, 6); ctx.fill();
  });
  ctx.restore();
}

function renderAt(t, absT, sp) {
  earth.userData.surf.rotation.y = t * 0.34;
  earth.userData.clouds.rotation.y = t * 0.42;
  hestia.userData.surf.rotation.y = t * 0.30 + 0.5;
  hestia.userData.clouds.rotation.y = t * 0.38;
  stars.rotation.y = t * 0.015;

  // Beat timings inside s01 (0 -> 12.232s):
  // 0.0 - 2.5s: Observatory Hook with Earth & Explorer Host
  // 2.5 - 6.9s: Dive into Earth -> Earth Extremes Ice/Desert Plate
  // 6.9 - 10.9s: Reveal Hestia with Explorer Host
  // 10.9 - 12.232s: Dive directly INTO Hestia portal!
  const enterExtremes = smoothstep(2.15, 2.75, t);
  const exitExtremes  = smoothstep(6.65, 7.15, t);
  const extMask = enterExtremes * (1 - exitExtremes);
  extremesMat.opacity = extMask;
  extremesPlane.position.x = Math.sin(t * 0.5) * 0.22;
  extremesPlane.scale.setScalar(1.0 + extMask * 0.08);

  // Motes positions computed purely from t
  moteMat.opacity = extMask * 0.78;
  for (let i = 0; i < moteCount; i++) {
    const isIce = i < moteCount / 2;
    const speed = 0.4 + hash(i * 3.1) * 0.6;
    const x = (hash(i * 11.7) - 0.5) * 6.4 + Math.sin(t * speed + i) * 0.25;
    const yBase = isIce ? lerp(0.4, 4.4, hash(i * 5.3)) : lerp(-4.4, -0.4, hash(i * 5.3));
    const y = yBase + ((t * speed * (isIce ? -0.5 : 0.6) + hash(i) * 4) % 1.4) - 0.7;
    const z = -9.5 + hash(i * 7.1) * 4.5;
    motePos[i*3] = x; motePos[i*3+1] = y; motePos[i*3+2] = z;
  }
  moteGeo.attributes.position.needsUpdate = true;

  // Planet swap (Earth -> Hestia) and hide observatory props cleanly behind full-bleed plate
  const swapH = smoothstep(6.85, 7.55, t);
  earth.scale.setScalar(Math.max(0.001, (1 - swapH) * (1 - smoothstep(1.9, 2.55, t))));
  hestia.scale.setScalar(Math.max(0.001, easeOutCubic(swapH)));
  holoPt.color.setHex(swapH > 0.5 ? 0x10B981 : 0x38BDF8);
  obsGroup.visible = extMask < 0.15;
  earth.visible = extMask < 0.85;

  // Host hides cleanly during full-bleed Earth Extremes cutaway; switches curious -> point on Hestia reveal!
  host.root.visible = extMask < 0.15;
  const hostPose = swapH > 0.45 ? 'point' : 'curious';
  S.poseHuman(host, t, sp, {
    pose: hostPose,
    headYaw: lerp(0.20, 0.28, swapH),
    armRX: lerp(-0.58, -1.28, swapH) - sp * 0.22,
    armLX: -0.42 + sp * 0.08
  });

  // Tighter first-second hook: camera opens ALREADY gliding inward toward Earth -> crash zoom into Ice/Desert!
  const hookPush = easeOutCubic(smoothstep(0.0, 2.05, t));
  const divePortal = easeInOutCubic(smoothstep(10.85, SHOT_DUR, t));
  let camX = lerp(-0.14, 0.08, hookPush);
  let camY = lerp(1.52, 1.46, hookPush);
  let camZ = lerp(3.45, 2.75, hookPush);
  let lookX = lerp(-0.04, 0.06, hookPush), lookY = 1.40, lookZ = 0.0;

  if (extMask > 0.001) {
    camX = lerp(camX, 0.46, extMask);
    camY = lerp(camY, 1.48, extMask);
    camZ = lerp(camZ, 0.72, extMask);
    lookX = lerp(lookX, 0.46, extMask);
    lookY = lerp(lookY, 1.48, extMask);
    lookZ = lerp(lookZ, -0.25, extMask);
  }
  if (swapH > 0.001 && divePortal < 0.001) {
    camZ = lerp(camZ, 3.68, smoothstep(6.8, 7.6, t));
    camX = lerp(camX, 0.02, smoothstep(6.8, 7.6, t));
    lookX = lerp(lookX, 0.02, smoothstep(6.8, 7.6, t));
  }
  if (divePortal > 0.001) {
    camX = lerp(camX, 0.42, divePortal);
    camY = lerp(camY, 1.56, divePortal);
    camZ = lerp(camZ, 0.18, divePortal);
    lookX = lerp(lookX, 0.42, divePortal);
    lookY = lerp(lookY, 1.56, divePortal);
    lookZ = lerp(lookZ, -0.25, divePortal);
  }
  camera.position.set(camX, camY, camZ);
  camera.lookAt(lookX, lookY, lookZ);

  let callout = null;
  if (t < 2.65) {
    callout = {
      kicker: 'PLANET EARTH',
      title: 'A PARADISE?',
      sub: 'Looks Alive From Orbit — Until You Zoom In',
      y: 255, accent: '#38BDF8',
      alpha: smoothstep(0.25, 0.75, t) * (1 - smoothstep(2.15, 2.65, t)),
      size: 74
    };
  } else if (t < 6.85) {
    callout = {
      kicker: 'EARTH REALITY CHECK',
      title: 'MOSTLY EXTREME',
      sub: 'Frozen Poles • Arid Deserts • Barren Open Oceans',
      y: 255, accent: '#F59E0B',
      alpha: smoothstep(2.70, 3.25, t) * (1 - smoothstep(6.25, 6.85, t)),
      size: 70
    };
  } else {
    callout = {
      kicker: 'ASTROBIOLOGY MODEL',
      title: 'HESTIA',
      sub: 'Engineered To Outperform Earth',
      y: 255, accent: '#10B981',
      alpha: smoothstep(7.05, 7.65, t) * (1 - smoothstep(10.85, 11.65, t)),
      size: 86
    };
  }

  S.drawHUD(ctx, absT, callout, {
    accent: swapH > 0.5 ? '#10B981' : '#38BDF8',
    customDraw: (c) => drawHookPanel(c, t)
  });

  if (divePortal > 0.78) {
    const fl = invlerp(0.78, 1.0, divePortal);
    ctx.fillStyle = `rgba(16,185,129,${(fl * 0.92).toFixed(3)})`;
    ctx.fillRect(0, 0, W, H);
  }
}
"""


SHOT2_BODY = """
scene.background = new THREE.Color(0x03050e);
scene.fog = new THREE.FogExp2(0x040612, 0.008);

const hemi = new THREE.HemisphereLight(0xFFD6A8, 0x162442, 1.15);
scene.add(hemi);
const kSunLight = new THREE.PointLight(0xFF9F43, 3.4, 34);
kSunLight.position.set(1.2, 1.8, 1.6);
scene.add(kSunLight);
const rimLight = new THREE.DirectionalLight(0x38BDF8, 1.0);
rimLight.position.set(-4, -2, 3);
scene.add(rimLight);

const stars = S.createStarfield(THREE, 1250, 14, 95);
scene.add(stars);

// Beat 1 Group: Our Yellow Sun vs Orange K-Dwarf + Orbiting Miniature Hestia
const starCompGroup = new THREE.Group();
scene.add(starCompGroup);

const yellowSun = S.createStarMesh(THREE, 0.62, 'sun');
yellowSun.position.set(-0.92, 2.28, -2.1);
starCompGroup.add(yellowSun);

const orangeDwarf = S.createStarMesh(THREE, 1.12, 'orange');
orangeDwarf.position.set(0.76, 1.68, -1.5);
starCompGroup.add(orangeDwarf);

const orbitRing = new THREE.Mesh(
  new THREE.TorusGeometry(2.10, 0.016, 12, 96),
  new THREE.MeshBasicMaterial({ color: 0xFBBF24, transparent: true, opacity: 0.45 })
);
orbitRing.position.copy(orangeDwarf.position);
orbitRing.rotation.x = Math.PI * 0.36;
orbitRing.rotation.y = 0.24;
starCompGroup.add(orbitRing);

const orbitHestia = S.createPlanet(THREE, 0.24, 'hestia', 55);
starCompGroup.add(orbitHestia);

// Beat 2 Group: Earth vs +70% Larger Tropical Archipelago Hestia (framed cleanly within 1080px!)
const planetCompGroup = new THREE.Group();
planetCompGroup.position.set(0, 1.56, 0.1);
planetCompGroup.scale.setScalar(0.001);
scene.add(planetCompGroup);

const earthSmall = S.createPlanet(THREE, 0.46, 'earth', 11);
earthSmall.position.set(-0.72, 0.38, -0.25);
planetCompGroup.add(earthSmall);

const hestiaBig = S.createPlanet(THREE, 0.78, 'hestia', 33);
hestiaBig.position.set(0.56, -0.06, 0.10);
planetCompGroup.add(hestiaBig);

function drawComparisonWidget(ctx, t) {
  // Stellar Lifespan Timeline (0.4 -> 5.9s) vs Planetary Surface Gauge (6.4 -> 11.7s)
  if (t < 6.1) {
    const a = smoothstep(0.45, 0.95, t) * (1 - smoothstep(5.55, 6.05, t));
    if (a <= 0.01) return;
    ctx.save();
    ctx.globalAlpha = a;
    const pw = 880, px = (W - pw) / 2, py = 1235;
    ctx.fillStyle = 'rgba(4,9,20,0.80)';
    ctx.strokeStyle = 'rgba(251,146,60,0.52)';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.roundRect(px, py, pw, 165, 22); ctx.fill(); ctx.stroke();

    const fillP = easeOutCubic(clamp((t - 0.65) / 1.45, 0, 1));
    ctx.textAlign = 'left';
    // Bar 1: Our Sun (10B)
    ctx.fillStyle = '#FDE047';
    ctx.font = '700 22px "Jost", sans-serif';
    ctx.fillText('OUR YELLOW SUN — 10 BILLION YRS', px + 34, py + 48);
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.beginPath(); ctx.roundRect(px + 34, py + 62, pw - 68, 16, 8); ctx.fill();
    ctx.fillStyle = '#FACC15';
    ctx.beginPath(); ctx.roundRect(px + 34, py + 62, (pw - 68) * (10 / 70) * fillP, 16, 8); ctx.fill();

    // Bar 2: Orange K-Dwarf (70B)
    ctx.fillStyle = '#FB923C';
    ctx.font = '800 24px "Jost", sans-serif';
    ctx.fillText('ORANGE K-DWARF — 70 BILLION YRS (7× LONGER)', px + 34, py + 114);
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.beginPath(); ctx.roundRect(px + 34, py + 128, pw - 68, 18, 9); ctx.fill();
    ctx.fillStyle = '#F97316';
    ctx.beginPath(); ctx.roundRect(px + 34, py + 128, (pw - 68) * fillP, 18, 9); ctx.fill();
    ctx.restore();
  } else {
    const a = smoothstep(6.45, 7.05, t) * (1 - smoothstep(11.35, 11.85, t));
    if (a <= 0.01) return;
    ctx.save();
    ctx.globalAlpha = a;
    const pw = 880, px = (W - pw) / 2, py = 1235;
    ctx.fillStyle = 'rgba(4,12,22,0.82)';
    ctx.strokeStyle = 'rgba(45,212,191,0.52)';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.roundRect(px, py, pw, 165, 22); ctx.fill(); ctx.stroke();

    const fillP = easeOutCubic(clamp((t - 6.65) / 1.35, 0, 1));
    ctx.textAlign = 'left';
    ctx.fillStyle = '#94A3B8';
    ctx.font = '700 22px "Jost", sans-serif';
    ctx.fillText('EARTH (LEFT) — DRY SUPERCONTINENTS', px + 34, py + 48);
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.beginPath(); ctx.roundRect(px + 34, py + 62, pw - 68, 16, 8); ctx.fill();
    ctx.fillStyle = '#38BDF8';
    ctx.beginPath(); ctx.roundRect(px + 34, py + 62, (pw - 68) * 0.588 * fillP, 16, 8); ctx.fill();

    ctx.fillStyle = '#2DD4BF';
    ctx.font = '800 24px "Jost", sans-serif';
    ctx.fillText('HESTIA (RIGHT) — +70% TROPICAL ARCHIPELAGOS', px + 34, py + 114);
    ctx.fillStyle = 'rgba(255,255,255,0.12)';
    ctx.beginPath(); ctx.roundRect(px + 34, py + 128, pw - 68, 18, 9); ctx.fill();
    ctx.fillStyle = '#10B981';
    ctx.beginPath(); ctx.roundRect(px + 34, py + 128, (pw - 68) * fillP, 18, 9); ctx.fill();
    ctx.restore();
  }
}

function renderAt(t, absT, sp) {
  stars.rotation.y = t * 0.015;
  yellowSun.userData.core.rotation.y = t * 0.14;
  orangeDwarf.userData.core.rotation.y = t * 0.18;

  // Miniature Hestia orbiting K-Dwarf along tilted torus
  const ang = t * 0.72 + 1.05;
  const ox = Math.cos(ang) * 2.10;
  const oz = Math.sin(ang) * 2.10;
  const pLocal = new THREE.Vector3(ox, 0, oz).applyEuler(new THREE.Euler(Math.PI * 0.36 - Math.PI * 0.5, 0.24, 0));
  orbitHestia.position.copy(orangeDwarf.position).add(pLocal);
  orbitHestia.userData.surf.rotation.y = t * 0.5;
  orbitHestia.userData.clouds.rotation.y = t * 0.65;

  // Swap cleanly from Twin Stars to Twin Planets at t = 5.8..6.65
  const swapP = smoothstep(5.85, 6.65, t);
  starCompGroup.scale.setScalar(Math.max(0.001, 1 - swapP));
  planetCompGroup.scale.setScalar(Math.max(0.001, easeOutCubic(swapP)));

  earthSmall.userData.surf.rotation.y = t * 0.32;
  earthSmall.userData.clouds.rotation.y = t * 0.40;
  hestiaBig.userData.surf.rotation.y = t * 0.30 + 0.4;
  hestiaBig.userData.clouds.rotation.y = t * 0.38;

  // Continuous camera push + atmosphere entry at end
  const camP = easeInOutCubic(invlerp(0.0, 11.4, t));
  const diveP = easeInOutCubic(smoothstep(11.35, SHOT_DUR, t));

  let cx = lerp(-0.08, 0.04, camP);
  let cy = lerp(1.78, 1.56, camP);
  let cz = lerp(5.95, 4.45, camP);
  let lx = lerp(0.0, -0.02, camP);
  let ly = lerp(1.80, 1.50, camP);
  let lz = lerp(-1.2, 0.0, camP);

  if (diveP > 0.001) {
    cx = lerp(cx, 0.56, diveP);
    cy = lerp(cy, 1.50, diveP);
    cz = lerp(cz, 0.40, diveP);
    lx = lerp(lx, 0.56, diveP);
    ly = lerp(ly, 1.50, diveP);
    lz = lerp(lz, 0.10, diveP);
  }
  camera.position.set(cx, cy, cz);
  camera.lookAt(lx, ly, lz);

  let callout = null;
  if (t < 6.0) {
    callout = {
      kicker: 'STELLAR ENERGY',
      title: '70 BILLION YRS',
      sub: 'Orange K-Dwarf (Right) vs 10B-Yr Sun (Left)',
      y: 255, accent: '#FB923C',
      alpha: smoothstep(0.25, 0.75, t) * (1 - smoothstep(5.45, 5.95, t)),
      size: 72
    };
  } else {
    callout = {
      kicker: 'SURFACE ARCHITECTURE',
      title: '+70% LARGER',
      sub: 'Thousands of Lush Tropical Islands & Warm Coasts',
      y: 255, accent: '#2DD4BF',
      alpha: smoothstep(6.25, 6.85, t) * (1 - smoothstep(11.4, 12.15, t)),
      size: 76
    };
  }

  S.drawHUD(ctx, absT, callout, {
    accent: swapP > 0.5 ? '#2DD4BF' : '#FB923C',
    customDraw: (c) => drawComparisonWidget(c, t)
  });

  if (t < 0.45) {
    const fl = 1 - invlerp(0.0, 0.45, t);
    ctx.fillStyle = `rgba(16,185,129,${(fl * 0.78).toFixed(3)})`;
    ctx.fillRect(0, 0, W, H);
  }
  if (diveP > 0.72) {
    const fl = invlerp(0.72, 1.0, diveP);
    ctx.fillStyle = `rgba(45,212,191,${(fl * 0.90).toFixed(3)})`;
    ctx.fillRect(0, 0, W, H);
  }
}
"""


SHOT3_BODY = """
scene.background = new THREE.Color(0x041822);
scene.fog = new THREE.FogExp2(0x052838, 0.016);

const hemi = new THREE.HemisphereLight(0xFFF0D4, 0x0A4B5C, 1.45);
scene.add(hemi);
const sunDir = new THREE.DirectionalLight(0xFFD29D, 1.85);
sunDir.position.set(4, 7, 5);
scene.add(sunDir);

// Camera-locked seamless dual backdrop planes (negative renderOrder so all 3D flyers, clouds & fish draw ON TOP!)
const skyTex = loadImgTex('../assets/images/archipelago_sky.jpg');
const skyMat = new THREE.MeshBasicMaterial({ map: skyTex, transparent: true, opacity: 1.0, depthTest: false, depthWrite: false });
const skyPlane = new THREE.Mesh(new THREE.PlaneGeometry(13.8, 24.5), skyMat);
skyPlane.position.set(0, 0, -24);
skyPlane.renderOrder = -10;
camera.add(skyPlane);

const reefTex = loadImgTex('../assets/images/sunlit_reef.jpg');
const reefMat = new THREE.MeshBasicMaterial({ map: reefTex, transparent: true, opacity: 0.0, depthTest: false, depthWrite: false });
const reefPlane = new THREE.Mesh(new THREE.PlaneGeometry(13.8, 24.5), reefMat);
reefPlane.position.set(0, 0, -24);
reefPlane.renderOrder = -9;
camera.add(reefPlane);

// Soft Canvas Radial Sprite Texture for Volumetric Air Clouds / Underwater Bubbles (zero flat boxes!)
function makeSoftGlowTex(r, g, b) {
  const c = document.createElement('canvas'); c.width = 128; c.height = 128;
  const cx = c.getContext('2d');
  const gr = cx.createRadialGradient(64,64,4,64,64,62);
  gr.addColorStop(0.0, `rgba(${r},${g},${b},0.62)`);
  gr.addColorStop(0.45, `rgba(${r},${g},${b},0.20)`);
  gr.addColorStop(1.0, `rgba(${r},${g},${b},0.0)`);
  cx.fillStyle = gr; cx.fillRect(0,0,128,128);
  return new THREE.CanvasTexture(c);
}
const cloudSprTex = makeSoftGlowTex(255, 244, 224);
const mistGroup = new THREE.Group();
scene.add(mistGroup);
for (let i = 0; i < 16; i++) {
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: cloudSprTex, transparent: true, opacity: 0.34, depthWrite: false }));
  sp.scale.set(2.8 + hash(i*2.1)*2.4, 1.3 + hash(i*4.3)*0.9, 1);
  sp.userData = {
    x: (hash(i*1.7) - 0.5) * 6.8,
    y: 0.4 + hash(i*7.9) * 3.0,
    z0: -8.5 + hash(i*5.3) * 10.0,
    spd: 0.65 + hash(i*9.1) * 0.55
  };
  mistGroup.add(sp);
}

// Translucent Ocean Surface Portal between Sky & Reef (visible only during plunge)
const seaSurf = new THREE.Mesh(
  new THREE.PlaneGeometry(24, 24, 24, 24),
  new THREE.MeshBasicMaterial({ color: 0x2DD4BF, transparent: true, opacity: 0.42, side: THREE.DoubleSide })
);
seaSurf.rotation.x = Math.PI * 0.5;
seaSurf.position.y = -0.95;
scene.add(seaSurf);

// 3 Hero Cel-Toon Giant Winged Flyers (clean mid-ground silhouettes soaring above islands!)
const flyers = [S.createGiantFlyer(THREE), S.createGiantFlyer(THREE), S.createGiantFlyer(THREE)];
flyers[0].scale.setScalar(0.46);
flyers[1].scale.setScalar(0.36);
flyers[2].scale.setScalar(0.28);
flyers.forEach(f => scene.add(f));

// 32 Bold Cel-Toon Reef Fish School for Beat 2 (Shallow Sunlit Coral Seafloor)
const fishGroup = new THREE.Group();
fishGroup.position.y = -2.35;
scene.add(fishGroup);
const fishList = [];
const fishCols = [0x38BDF8, 0xFBBF24, 0x34D399, 0xFB7185, 0x2DD4BF];
for (let i = 0; i < 32; i++) {
  const fg = new THREE.Group();
  const body = new THREE.Mesh(
    new THREE.ConeGeometry(0.088, 0.34, 8),
    new THREE.MeshToonMaterial({ color: fishCols[i % fishCols.length] })
  );
  body.rotation.x = Math.PI * 0.5;
  fg.add(body);
  const tail = new THREE.Mesh(
    new THREE.ConeGeometry(0.072, 0.15, 4),
    new THREE.MeshToonMaterial({ color: fishCols[(i + 2) % fishCols.length] })
  );
  tail.rotation.x = -Math.PI * 0.5;
  tail.position.z = -0.21;
  fg.add(tail);
  fg.userData = {
    r: 0.72 + hash(i * 4.3) * 1.45,
    ang0: hash(i * 9.7) * Math.PI * 2,
    spd: 0.55 + hash(i * 2.1) * 0.45,
    y0: (hash(i * 6.3) - 0.5) * 1.65,
    tail
  };
  fishList.push(fg);
  fishGroup.add(fg);
}

// Volumetric Coral Sunbeams & Marine Snow under Ocean
const sunBeams = new THREE.Group();
sunBeams.position.y = -2.2;
scene.add(sunBeams);
for (let i = 0; i < 5; i++) {
  const cone = new THREE.Mesh(
    new THREE.ConeGeometry(0.55 + i * 0.16, 4.6, 16, 1, true),
    new THREE.MeshBasicMaterial({ color: 0x67E8F9, transparent: true, opacity: 0.10, blending: THREE.AdditiveBlending, side: THREE.DoubleSide, depthWrite: false })
  );
  cone.position.set(-1.1 + i * 0.55, 0.2, -1.6 + (i % 2) * 0.6);
  cone.rotation.z = -0.14;
  sunBeams.add(cone);
}

function drawEnvBadges(ctx, t) {
  if (t < 8.1) {
    const a = smoothstep(0.45, 0.95, t) * (1 - smoothstep(7.45, 8.05, t));
    if (a <= 0.01) return;
    ctx.save();
    ctx.globalAlpha = a;
    const pw = 880, px = (W - pw) / 2, py = 1245;
    ctx.fillStyle = 'rgba(6,16,24,0.78)';
    ctx.strokeStyle = 'rgba(245,158,11,0.55)';
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.roundRect(px, py, pw, 130, 22); ctx.fill(); ctx.stroke();

    const items = [
      { k: 'SURFACE TEMP', v: '+5°C WARMER', col: '#FBBF24' },
      { k: 'ATMOSPHERE', v: 'THICKER O2', col: '#34D399' },
      { k: 'BIOME', v: 'GIANT FLIGHT', col: '#38BDF8' }
    ];
    const cw = pw / 3;
    items.forEach((it, idx) => {
      const cx = px + cw * (idx + 0.5);
      ctx.textAlign = 'center';
      ctx.fillStyle = 'rgba(241,245,249,0.76)';
      ctx.font = '700 20px "Jost", sans-serif';
      ctx.fillText(it.k, cx, py + 44);
      ctx.fillStyle = it.col;
      ctx.font = '800 32px "Jost", sans-serif';
      ctx.fillText(it.v, cx, py + 94);
    });
    ctx.restore();
  }
}

function renderAt(t, absT, sp) {
  // Smooth plunge into turquoise ocean across t = 7.75 .. 8.75s
  const plunge = easeInOutCubic(smoothstep(7.75, 8.85, t));

  skyMat.opacity = 1.0 - plunge;
  reefMat.opacity = plunge;
  skyPlane.position.x = Math.sin(t * 0.4) * 0.25;
  reefPlane.position.x = Math.sin(t * 0.35 + 1.1) * 0.20;

  mistGroup.visible = plunge < 0.92;
  mistGroup.children.forEach((sp, i) => {
    const zSpan = 16.0;
    const zOff = ((sp.userData.z0 + t * sp.userData.spd + 10) % zSpan) - 10;
    sp.position.set(sp.userData.x, sp.userData.y, zOff);
    sp.material.opacity = 0.32 * (1 - plunge);
  });

  seaSurf.visible = plunge > 0.04 && plunge < 0.88;
  // Undulating deterministic ocean surface waves during plunge
  if (seaSurf.visible) {
    const pos = seaSurf.geometry.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const px = pos.getX(i), py = pos.getY(i);
      pos.setZ(i, Math.sin(px * 0.9 + t * 4.5) * 0.14 + Math.cos(py * 1.1 + t * 3.8) * 0.12);
    }
    pos.needsUpdate = true;
  }

  // Flyers gliding majestically in 3D space (well inside camera frustum, never clipping lens!)
  flyers.forEach((f, idx) => {
    f.visible = plunge < 0.85;
    const ph = t * 2.4 + idx * 1.45;
    const flap = Math.sin(ph) * 0.44;
    f.userData.wingL.rotation.z = flap;
    f.userData.wingR.rotation.z = -flap;
    const offsets = [
      { x: -0.45, y: 2.02, z: -1.15 },
      { x:  0.48, y: 2.38, z: -1.85 },
      { x:  0.02, y: 1.72, z: -2.55 }
    ];
    const o = offsets[idx];
    f.position.set(
      o.x + Math.sin(t * 0.85 + idx * 1.3) * 0.32,
      o.y + Math.cos(ph * 0.55) * 0.14,
      o.z + Math.sin(t * 0.5 + idx) * 0.45
    );
    f.rotation.y = Math.sin(t * 0.7 + idx) * 0.22 + (idx === 0 ? 0.25 : -0.2);
    f.rotation.z = Math.cos(t * 0.85 + idx) * 0.14;
  });

  // Reef fish & underwater sunbeams
  fishList.forEach((fg, idx) => {
    const a = fg.userData.ang0 + t * fg.userData.spd;
    fg.position.set(Math.cos(a) * fg.userData.r, fg.userData.y0 + Math.sin(t * 1.8 + idx) * 0.12, Math.sin(a) * fg.userData.r);
    fg.rotation.y = -a;
    fg.userData.tail.rotation.y = Math.sin(t * 12 + idx) * 0.34;
  });
  sunBeams.rotation.y = Math.sin(t * 0.28) * 0.12;

  // 2-beat sky flight: panoramic island formation (0->3.8s) -> sleek 3/4 tracking sweep alongside lead flyer (3.8->7.6s) -> plunge underwater!
  const closeSweep = smoothstep(3.4, 4.6, t) * (1 - smoothstep(7.2, 8.0, t));
  const camX = lerp(Math.sin(t * 0.55) * 0.24, flyers[0].position.x + 0.72, closeSweep);
  const camY = lerp(2.05, -2.28, plunge) + closeSweep * (flyers[0].position.y + 0.24 - 2.05);
  const camZ = lerp(lerp(3.40 - t * 0.08, 3.25, plunge), flyers[0].position.z + 2.95, closeSweep);
  const lookX = lerp(0, flyers[0].position.x, closeSweep);
  const lookY = lerp(1.62, -2.42, plunge) + closeSweep * (flyers[0].position.y - 1.62);
  const lookZ = lerp(-1.2, flyers[0].position.z, closeSweep);
  camera.position.set(camX, camY, camZ);
  camera.lookAt(lookX, lookY, lookZ);

  let callout = null;
  if (t < 8.1) {
    callout = {
      kicker: 'ATMOSPHERE & CLIMATE',
      title: '+5°C • THICKER O2',
      sub: 'Denser Air Lets Giant Creatures Take Wing',
      y: 255, accent: '#F59E0B',
      alpha: smoothstep(0.3, 0.9, t) * (1 - smoothstep(7.45, 8.05, t)),
      size: 70
    };
  } else {
    callout = {
      kicker: 'SHALLOW REEFS',
      title: 'SUNLIT SEAS',
      sub: 'Light Pours Directly To The Coral Floor',
      y: 255, accent: '#2DD4BF',
      alpha: smoothstep(8.55, 9.15, t) * (1 - smoothstep(SHOT_DUR - 0.65, SHOT_DUR - 0.05, t)),
      size: 76
    };
  }

  S.drawHUD(ctx, absT, callout, {
    accent: plunge > 0.5 ? '#2DD4BF' : '#F59E0B',
    customDraw: (c) => drawEnvBadges(c, t)
  });

  if (t < 0.45) {
    const fl = 1 - invlerp(0.0, 0.45, t);
    ctx.fillStyle = `rgba(45,212,191,${(fl * 0.78).toFixed(3)})`;
    ctx.fillRect(0, 0, W, H);
  }
  const fOut = smoothstep(SHOT_DUR - 0.45, SHOT_DUR, t);
  if (fOut > 0.01) {
    ctx.fillStyle = `rgba(2,5,12,${(fOut * 0.90).toFixed(3)})`;
    ctx.fillRect(0, 0, W, H);
  }
}
"""


SHOT4_BODY = """
scene.background = loadImgTex('../assets/images/nebula_bg.jpg');
scene.fog = new THREE.FogExp2(0x030714, 0.012);

// Rich 3-Point Cel-Toon Lighting on Skybridge Scientist
const hemi = new THREE.HemisphereLight(0xB8D8FF, 0x1D284E, 1.35);
scene.add(hemi);
const keyLight = new THREE.DirectionalLight(0xFFF3DB, 1.85);
keyLight.position.set(2.6, 5.2, 5.6);
scene.add(keyLight);
const rimLight = new THREE.DirectionalLight(0x34D399, 1.15);
rimLight.position.set(-4.0, 2.6, -2.8);
scene.add(rimLight);
const bridgeGlow = new THREE.PointLight(0x2DD4BF, 1.6, 10);
bridgeGlow.position.set(0, 1.2, 1.0);
scene.add(bridgeGlow);

const stars = S.createStarfield(THREE, 1250, 14, 85);
scene.add(stars);

// Sleek Glass Skybridge extending forward toward viewer
const bridge = new THREE.Mesh(
  new THREE.BoxGeometry(1.75, 0.09, 9.5),
  new THREE.MeshStandardMaterial({ color: 0x0C1C38, metalness: 0.75, roughness: 0.16 })
);
bridge.position.set(0, -0.045, -1.0);
scene.add(bridge);

[-0.86, 0.86].forEach(bx => {
  const trim = new THREE.Mesh(
    new THREE.BoxGeometry(0.045, 0.06, 9.5),
    new THREE.MeshBasicMaterial({ color: 0x38BDF8 })
  );
  trim.position.set(bx, 0.012, -1.0);
  scene.add(trim);
});

// Upgraded Cel-Toon Skybridge Scientist
const scientist = S.createHumanRig(THREE, { role: 'scientist', withTablet: false });
scene.add(scientist.root);

// Spinning Earth (9M species) vs Bioluminescent Hestia (300M+ species) — cleanly inside frame margins!
const earth = S.createPlanet(THREE, 0.44, 'earth', 11);
earth.position.set(-0.78, 2.08, -0.35);
scene.add(earth);

const hestia = S.createPlanet(THREE, 0.64, 'hestia', 29);
hestia.position.set(0.74, 2.12, -0.25);
scene.add(hestia);

function makeBioSwarm(THREE, radius, count, colHex) {
  const geo = new THREE.BufferGeometry();
  const pos = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    const phi = Math.acos(1 - 2 * hash(i * 4.7));
    const th = hash(i * 9.3) * Math.PI * 2;
    const r = radius * (1.16 + hash(i * 2.3) * 0.34);
    pos[i*3]   = Math.sin(phi) * Math.cos(th) * r;
    pos[i*3+1] = Math.cos(phi) * r;
    pos[i*3+2] = Math.sin(phi) * Math.sin(th) * r;
  }
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  return new THREE.Points(geo, new THREE.PointsMaterial({ color: colHex, size: 0.046, transparent: true, opacity: 0.90 }));
}
const earthSwarm = makeBioSwarm(THREE, 0.48, 38, 0xFBBF24);
earth.add(earthSwarm);
const hestiaSwarm = makeBioSwarm(THREE, 0.72, 360, 0x34D399);
hestia.add(hestiaSwarm);

function drawBioCounter(ctx, t) {
  const a = smoothstep(0.45, 1.0, t) * (1 - smoothstep(SHOT_DUR - 0.85, SHOT_DUR - 0.15, t));
  if (a <= 0.01) return;
  ctx.save();
  ctx.globalAlpha = a;
  const pw = 880, px = (W - pw) / 2, py = 1235;
  ctx.fillStyle = 'rgba(4,10,24,0.82)';
  ctx.strokeStyle = 'rgba(52,211,153,0.55)';
  ctx.lineWidth = 2;
  ctx.beginPath(); ctx.roundRect(px, py, pw, 155, 22); ctx.fill(); ctx.stroke();

  const roll = easeOutCubic(clamp((t - 0.5) / 2.6, 0, 1));
  const eVal = Math.round(roll * 9);
  const hVal = Math.round(roll * 300);

  // Left: Earth 9M
  ctx.textAlign = 'left';
  ctx.fillStyle = '#FBBF24';
  ctx.font = '700 22px "Jost", sans-serif';
  ctx.fillText('EARTH BIODIVERSITY', px + 34, py + 44);
  ctx.fillStyle = '#F8FAFC';
  ctx.font = '800 44px "Jost", sans-serif';
  ctx.fillText(`~${eVal}M SPECIES`, px + 34, py + 96);

  // Right: Hestia 300M+
  ctx.textAlign = 'right';
  ctx.fillStyle = '#34D399';
  ctx.font = '700 22px "Jost", sans-serif';
  ctx.fillText('HESTIA ESTIMATE', px + pw - 34, py + 44);
  ctx.fillStyle = '#34D399';
  ctx.font = '800 44px "Jost", sans-serif';
  ctx.fillText(`${hVal}M+ SPECIES`, px + pw - 34, py + 96);

  // Comparison track bar
  const trackW = pw - 68;
  ctx.fillStyle = 'rgba(255,255,255,0.12)';
  ctx.beginPath(); ctx.roundRect(px + 34, py + 118, trackW, 14, 7); ctx.fill();
  ctx.fillStyle = '#34D399';
  ctx.beginPath(); ctx.roundRect(px + 34, py + 118, trackW * roll, 14, 7); ctx.fill();
  ctx.fillStyle = '#FBBF24';
  ctx.beginPath(); ctx.roundRect(px + 34, py + 118, Math.max(12, trackW * 0.045 * roll), 14, 7); ctx.fill();

  ctx.restore();
}

function renderAt(t, absT, sp) {
  earth.userData.surf.rotation.y = t * 0.26;
  earth.userData.clouds.rotation.y = t * 0.34;
  earthSwarm.rotation.y = -t * 0.18;
  hestia.userData.surf.rotation.y = t * 0.28 + 0.8;
  hestia.userData.clouds.rotation.y = t * 0.36;
  hestiaSwarm.rotation.y = -t * 0.22;
  stars.rotation.y = t * 0.012;

  // Deterministic Skybridge Walk (0.0 -> 2.1s) -> Earth gaze -> Hestia gaze -> Wide Awe Finale!
  const walkP = smoothstep(0.0, 2.1, t);
  const isWalking = walkP < 0.98 ? (1 - smoothstep(1.75, 2.1, t)) : 0.0;
  scientist.root.position.set(0.0, 0, lerp(-1.15, 0.56, easeOutCubic(walkP)));

  const lookRight = smoothstep(3.4, 4.3, t);
  const climax = smoothstep(5.9, 6.9, t);
  const sciPose = climax > 0.5 ? 'awe' : (walkP > 0.65 ? 'present' : 'neutral');
  const sciYaw = lerp(lerp(-0.28, 0.26, lookRight), 0.0, climax);
  S.poseHuman(scientist, t, sp, {
    pose: sciPose,
    walk: isWalking,
    torsoYaw: sciYaw * 0.45,
    headYaw: sciYaw,
    headTilt: lerp(0.04, 0.10, climax) * Math.sin(t * 1.2 + 0.4)
  });

  const push = easeInOutCubic(invlerp(0.0, SHOT_DUR, t));
  camera.position.set(lerp(0.16, 0.0, push), lerp(1.52, 1.56, push), lerp(4.55, 3.65, push));
  camera.lookAt(0, lerp(1.44, 1.50, push), lerp(-0.55, 0.0, push));

  let callout = null;
  if (t < 6.0) {
    callout = {
      kicker: 'COMPLEX LIFE BIODIVERSITY',
      title: '9M vs 100M+',
      sub: 'Earth (Left) vs Superhabitable Hestia (Right)',
      y: 255, accent: '#34D399',
      alpha: smoothstep(0.45, 1.05, t) * (1 - smoothstep(5.4, 6.0, t)),
      size: 74
    };
  } else {
    callout = {
      kicker: 'A BETTER PARADISE',
      title: 'TRULY ALIVE',
      sub: 'Somewhere Out There, Earth Looks Barely Alive',
      y: 255, accent: '#2DD4BF',
      alpha: smoothstep(6.2, 6.8, t) * (1 - smoothstep(SHOT_DUR - 0.85, SHOT_DUR - 0.1, t)),
      size: 76
    };
  }
  S.drawHUD(ctx, absT, callout, {
    accent: '#34D399',
    customDraw: (c) => drawBioCounter(c, t)
  });

  const fIn = smoothstep(0.0, 0.35, t);
  const fOut = 1 - smoothstep(SHOT_DUR - 0.85, SHOT_DUR, t);
  const dim = 1 - Math.min(fIn, fOut);
  if (dim > 0.01) {
    ctx.fillStyle = `rgba(2,5,12,${dim.toFixed(3)})`;
    ctx.fillRect(0, 0, W, H);
  }
}
"""


SHOTS = [
    ("s01", "shot1.html", "Scene 1 - Explorer Host, Earth Extremes & Hestia Portal", SHOT1_BODY),
    ("s02", "shot2.html", "Scene 2 - Sun vs Orange K-Dwarf & +70% Archipelagos", SHOT2_BODY),
    ("s03", "shot3.html", "Scene 3 - Canopy Flyers & Sunlit Coral Reefs", SHOT3_BODY),
    ("s04", "shot4.html", "Scene 4 - Skybridge Scientist Finale", SHOT4_BODY),
]

sections = []
for sid, fname, title, body in SHOTS:
    with open(os.path.join(SHOTS_DIR, fname), "w", encoding="utf-8") as f:
        f.write(shot_html(sid, title, body))
    st = BEATS["shots"][sid]["start"]
    dur = BEATS["shots"][sid]["end"] - st
    sections.append(f'  <section><iframe src="shots/{fname}#t=0,{dur:.3f}" at="{st:.3f}"></iframe></section>')
    print(f"Wrote shots/{fname} (at={st:.3f}s dur={dur:.3f}s)")

sections.append('  <section><audio src="assets/audio/soundtrack_master.mp3" at="0"></audio></section>')

FILM_HTML = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=1080, height=1920">
<title>Hestia: A World Better Than Earth</title>
</head>
<body style="margin:0;background:#02050c;">
{chr(10).join(sections)}
</body>
</html>
"""

with open(os.path.join(ROOT, "film.html"), "w", encoding="utf-8") as f:
    f.write(FILM_HTML)
print(f"Wrote declarative 9:16 Three.js film.html (total {BEATS['total_duration']:.3f}s)")
