import * as THREE from './vendor/three.module.js';

let _toonGrad = null;
function getToonGrad() {
  if (_toonGrad) return _toonGrad;
  const data = new Uint8Array([
    115, 115, 115, 255,
    185, 185, 185, 255,
    240, 240, 240, 255,
    255, 255, 255, 255,
  ]);
  _toonGrad = new THREE.DataTexture(data, 4, 1, THREE.RGBAFormat);
  _toonGrad.minFilter = THREE.NearestFilter;
  _toonGrad.magFilter = THREE.NearestFilter;
  _toonGrad.needsUpdate = true;
  return _toonGrad;
}

const OUTLINE_MAT = new THREE.MeshBasicMaterial({ color: 0x111322, side: THREE.BackSide });

export function toonMat(color, opts = {}) {
  return new THREE.MeshToonMaterial({ color, gradientMap: getToonGrad(), ...opts });
}

export function addPart(parent, geo, mat, outlineScale = 1.055) {
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  parent.add(mesh);
  if (outlineScale > 1.0) {
    const out = new THREE.Mesh(geo, OUTLINE_MAT);
    out.scale.setScalar(outlineScale);
    mesh.add(out);
  }
  return mesh;
}

export function createRendererAndCanvas(canvas2d) {
  const glCanvas = document.createElement('canvas');
  glCanvas.width = 1080;
  glCanvas.height = 1920;
  const renderer = new THREE.WebGLRenderer({
    canvas: glCanvas, antialias: true, alpha: false,
    preserveDrawingBuffer: true, powerPreference: 'high-performance',
  });
  renderer.setSize(1080, 1920, false);
  renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  return { renderer, glCanvas, ctx2d: canvas2d.getContext('2d') };
}

export function setupSceneLighting(bgColor = 0x0B1028) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bgColor);

  const camera = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.1, 200);
  const hemi = new THREE.HemisphereLight(0xA8C8FF, 0x1C1E38, 1.15);
  scene.add(hemi);

  const key = new THREE.DirectionalLight(0xFFF3D8, 1.6);
  key.position.set(4.5, 8.5, 6.5);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.near = 1;
  key.shadow.camera.far = 35;
  key.shadow.camera.left = -8;
  key.shadow.camera.right = 8;
  key.shadow.camera.top = 8;
  key.shadow.camera.bottom = -8;
  key.shadow.bias = -0.001;
  scene.add(key);

  const rim = new THREE.DirectionalLight(0x4EE8FF, 0.85);
  rim.position.set(-4.5, 4.0, -5.5);
  scene.add(rim);

  return { scene, camera, hemi, key, rim };
}

function makeEyeUnit(scale = 1, skinColor = 0xF0A98E, irisColor = 0x26547C) {
  const g = new THREE.Group();
  const sclera = new THREE.Mesh(
    new THREE.SphereGeometry(0.115 * scale, 18, 16),
    new THREE.MeshBasicMaterial({ color: 0xFFFFFF })
  );
  sclera.scale.set(1, 1.12, 0.72);
  g.add(sclera);

  const out = new THREE.Mesh(new THREE.SphereGeometry(0.122 * scale, 16, 14), OUTLINE_MAT);
  out.scale.set(1, 1.12, 0.65);
  out.position.z = -0.01;
  g.add(out);

  const iris = new THREE.Mesh(
    new THREE.SphereGeometry(0.056 * scale, 14, 12),
    new THREE.MeshBasicMaterial({ color: irisColor })
  );
  iris.scale.set(1, 1, 0.45);
  iris.position.set(0, -0.005, 0.068 * scale);
  g.add(iris);

  const pupil = new THREE.Mesh(
    new THREE.SphereGeometry(0.032 * scale, 12, 10),
    new THREE.MeshBasicMaterial({ color: 0x111118 })
  );
  pupil.scale.set(1, 1, 0.45);
  pupil.position.set(0, -0.005, 0.080 * scale);
  g.add(pupil);

  const shine = new THREE.Mesh(
    new THREE.SphereGeometry(0.018 * scale, 10, 8),
    new THREE.MeshBasicMaterial({ color: 0xFFFFFF })
  );
  shine.position.set(0.020 * scale, 0.025 * scale, 0.088 * scale);
  g.add(shine);

  const lid = new THREE.Mesh(
    new THREE.SphereGeometry(0.122 * scale, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.55),
    toonMat(skinColor)
  );
  lid.scale.set(1.02, 1.14, 0.78);
  lid.visible = false;
  g.add(lid);

  return { group: g, lid, iris, pupil };
}

function makeCapsuleLimb(rTop, rBot, len, mat) {
  const g = new THREE.Group();
  addPart(g, new THREE.CylinderGeometry(rTop, rBot, len, 14), mat).position.y = -len / 2;
  return g;
}

/**
 * Astronaut Buster 3D: Chunky white/orange NASA toon hero with see-through glass bubble helmet,
 * X-ray stink-fog glass, hinged PLSS charcoal backpack, and full comedy expressiveness!
 */
export function createAstronautBuster3D() {
  const root = new THREE.Group();
  const skinMat = toonMat(0xF0A98E);
  const hairMat = toonMat(0x4A2B1D);
  const suitWhite = toonMat(0xF4F6FB);
  const suitShade = toonMat(0xCBD4E6);
  const stripeOrange = toonMat(0xFF6B2B);
  const navyMat = toonMat(0x1E2749);
  const darkMetal = toonMat(0x2F3756);

  const body = new THREE.Group();
  root.add(body);

  // Puffy spacesuit torso
  const torso = addPart(body, new THREE.CylinderGeometry(0.38, 0.36, 0.82, 18), suitWhite);
  torso.position.y = 1.16;
  // Orange NASA belt & chest stripe
  const belt = addPart(body, new THREE.TorusGeometry(0.365, 0.055, 12, 24), stripeOrange);
  belt.rotation.x = Math.PI / 2;
  belt.position.y = 0.80;

  // Chest DCM (Display & Control Module)
  const chestBox = addPart(body, new THREE.BoxGeometry(0.36, 0.24, 0.14), suitShade);
  chestBox.position.set(0, 1.24, 0.34);
  const btnRed = addPart(chestBox, new THREE.SphereGeometry(0.035, 10, 10), toonMat(0xFF3E55, { emissive: 0x660011 }), 1.0);
  btnRed.position.set(-0.09, 0.04, 0.07);
  const btnGreen = addPart(chestBox, new THREE.SphereGeometry(0.035, 10, 10), toonMat(0x42FF85, { emissive: 0x005522 }), 1.0);
  btnGreen.position.set(0.09, 0.04, 0.07);
  const dialBar = addPart(chestBox, new THREE.BoxGeometry(0.20, 0.04, 0.02), navyMat, 1.0);
  dialBar.position.set(0, -0.05, 0.075);

  // Neck ring collar
  const collar = addPart(body, new THREE.TorusGeometry(0.31, 0.06, 12, 24), stripeOrange);
  collar.rotation.x = Math.PI / 2;
  collar.position.y = 1.56;

  // PLSS Backpack with hinged charcoal filter hatch!
  const backpack = new THREE.Group();
  backpack.position.set(0, 1.22, -0.44);
  body.add(backpack);
  addPart(backpack, new THREE.BoxGeometry(0.68, 0.84, 0.34), suitWhite);
  const packStripe = addPart(backpack, new THREE.BoxGeometry(0.70, 0.10, 0.36), navyMat, 1.02);
  packStripe.position.y = 0.22;

  // Inner glowing charcoal canister (visible when backpackDoor swings open!)
  const charcoalCore = addPart(backpack, new THREE.CylinderGeometry(0.14, 0.14, 0.42, 14), toonMat(0x222630), 1.04);
  charcoalCore.position.set(0, -0.04, -0.10);
  const coreGlow = addPart(charcoalCore, new THREE.CylinderGeometry(0.145, 0.145, 0.10, 14), toonMat(0x42FF85, { emissive: 0x1A8844 }), 1.0);
  coreGlow.position.y = 0.08;

  const packDoorPivot = new THREE.Group();
  packDoorPivot.position.set(-0.26, -0.04, -0.18);
  backpack.add(packDoorPivot);
  const packDoor = addPart(packDoorPivot, new THREE.BoxGeometry(0.52, 0.50, 0.05), suitShade);
  packDoor.position.set(0.26, 0, 0);

  // Head & expressive face inside transparent bubble helmet
  const head = new THREE.Group();
  head.position.set(0, 1.88, 0.02);
  body.add(head);

  const cranium = addPart(head, new THREE.SphereGeometry(0.30, 22, 18), skinMat, 1.045);
  cranium.scale.set(0.98, 1.04, 0.96);

  // Fluffy toon brown hair tuft peeking above forehead
  const hairBack = addPart(head, new THREE.SphereGeometry(0.31, 18, 14, 0, Math.PI * 2, 0, Math.PI * 0.56), hairMat, 1.04);
  hairBack.rotation.x = -0.35;
  hairBack.position.y = 0.02;
  const hairTuft = addPart(head, new THREE.ConeGeometry(0.11, 0.22, 10), hairMat, 1.04);
  hairTuft.position.set(0.05, 0.33, 0.08);
  hairTuft.rotation.z = -0.35;

  // Big cartoon eyes
  const eyeL = makeEyeUnit(0.95, 0xF0A98E, 0x26547C);
  eyeL.group.position.set(-0.11, 0.03, 0.235);
  head.add(eyeL.group);
  const eyeR = makeEyeUnit(0.95, 0xF0A98E, 0x26547C);
  eyeR.group.position.set(0.11, 0.03, 0.235);
  head.add(eyeR.group);

  // Expressive thick eyebrows
  const browMat = toonMat(0x3B2014);
  const browL = addPart(head, new THREE.BoxGeometry(0.13, 0.038, 0.04), browMat, 1.04);
  browL.position.set(-0.11, 0.165, 0.265);
  const browR = addPart(head, new THREE.BoxGeometry(0.13, 0.038, 0.04), browMat, 1.04);
  browR.position.set(0.11, 0.165, 0.265);

  // Cute round nose
  const nose = addPart(head, new THREE.SphereGeometry(0.055, 12, 10), toonMat(0xE2886E), 1.04);
  nose.position.set(0, -0.025, 0.29);

  // Mouth states
  const mouthOpen = new THREE.Mesh(
    new THREE.SphereGeometry(0.068, 14, 12),
    new THREE.MeshBasicMaterial({ color: 0x3D1214 })
  );
  mouthOpen.scale.set(1.15, 0.85, 0.45);
  mouthOpen.position.set(0, -0.145, 0.268);
  head.add(mouthOpen);

  const mouthSmirk = addPart(head, new THREE.TorusGeometry(0.07, 0.018, 8, 14, Math.PI), toonMat(0x3D1214), 1.0);
  mouthSmirk.rotation.z = Math.PI;
  mouthSmirk.position.set(0, -0.125, 0.27);
  mouthSmirk.visible = false;

  // Translucent green stink fog inside helmet + clear glass dome!
  const visorFogMat = new THREE.MeshBasicMaterial({
    color: 0x58F76F, transparent: true, opacity: 0.0, depthWrite: false,
  });
  const visorFog = new THREE.Mesh(new THREE.SphereGeometry(0.415, 22, 18), visorFogMat);
  head.add(visorFog);

  const glassMat = new THREE.MeshPhysicalMaterial({
    color: 0xCBEBFF, transparent: true, opacity: 0.26,
    roughness: 0.08, metalness: 0.05, clearcoat: 1.0, depthWrite: false,
  });
  const glassDome = new THREE.Mesh(new THREE.SphereGeometry(0.45, 24, 20), glassMat);
  head.add(glassDome);
  const domeRim = new THREE.Mesh(new THREE.SphereGeometry(0.46, 20, 16), OUTLINE_MAT);
  head.add(domeRim);

  // Puffy arms & orange gloves
  const armL = new THREE.Group();
  armL.position.set(-0.46, 1.44, 0);
  body.add(armL);
  addPart(armL, new THREE.SphereGeometry(0.13, 12, 12), stripeOrange);
  makeCapsuleLimb(0.115, 0.105, 0.48, suitWhite).parent || null;
  const upperL = makeCapsuleLimb(0.115, 0.105, 0.48, suitWhite);
  armL.add(upperL);
  const gloveL = addPart(armL, new THREE.SphereGeometry(0.11, 14, 12), stripeOrange);
  gloveL.position.y = -0.50;

  const armR = new THREE.Group();
  armR.position.set(0.46, 1.44, 0);
  body.add(armR);
  addPart(armR, new THREE.SphereGeometry(0.13, 12, 12), stripeOrange);
  const upperR = makeCapsuleLimb(0.115, 0.105, 0.48, suitWhite);
  armR.add(upperR);
  const gloveR = addPart(armR, new THREE.SphereGeometry(0.11, 14, 12), stripeOrange);
  gloveR.position.y = -0.50;

  // Puffy legs & chunky moon boots
  const legL = new THREE.Group();
  legL.position.set(-0.18, 0.78, 0);
  body.add(legL);
  legL.add(makeCapsuleLimb(0.145, 0.125, 0.56, suitWhite));
  const bootL = addPart(legL, new THREE.BoxGeometry(0.24, 0.16, 0.34), darkMetal);
  bootL.position.set(0, -0.60, 0.05);

  const legR = new THREE.Group();
  legR.position.set(0.18, 0.78, 0);
  body.add(legR);
  legR.add(makeCapsuleLimb(0.145, 0.125, 0.56, suitWhite));
  const bootR = addPart(legR, new THREE.BoxGeometry(0.24, 0.16, 0.34), darkMetal);
  bootR.position.set(0, -0.60, 0.05);

  function pose({
    t = 0,
    talk = false,
    blink = false,
    mood = 'normal', // 'normal' | 'panic' | 'gross' | 'smug' | 'terror'
    pinchNose = false,
    bellyClutch = false,
    thumbsUp = false,
    wiggle = false,
    zeroG = true,
    packOpen = 0,
    stinkFog = 0,
    visorVisible = true,
  } = {}) {
    glassDome.visible = visorVisible;
    domeRim.visible = visorVisible;
    visorFogMat.opacity = Math.max(0, Math.min(0.65, stinkFog * 0.58));

    // Zero-G gentle float
    const bob = zeroG ? Math.sin(t * 2.4) * 0.07 : 0;
    const sway = zeroG ? Math.sin(t * 1.4) * 0.05 : 0;
    body.position.set(wiggle ? Math.sin(t * 18.0) * 0.04 : 0, bob, 0);
    body.rotation.set(zeroG ? Math.sin(t * 1.6) * 0.04 : 0, 0, sway);

    // Legs pose
    if (wiggle) {
      legL.rotation.set(Math.sin(t * 14) * 0.45, 0, -0.15);
      legR.rotation.set(-Math.sin(t * 14) * 0.45, 0, 0.15);
    } else if (zeroG) {
      legL.rotation.set(0.15 + Math.sin(t * 2.1) * 0.08, 0, -0.08);
      legR.rotation.set(-0.10 + Math.cos(t * 2.1) * 0.08, 0, 0.08);
    } else {
      legL.rotation.set(0, 0, 0);
      legR.rotation.set(0, 0, 0);
    }

    // Arms pose
    if (pinchNose) {
      armL.rotation.set(-1.15, 0.3, 0.45);
      armR.rotation.set(-2.05, -0.35, -0.55); // Hand up near face visor!
    } else if (bellyClutch) {
      armL.rotation.set(-0.95, 0.55, 0.45);
      armR.rotation.set(-0.95, -0.55, -0.45);
    } else if (thumbsUp) {
      armL.rotation.set(0.1, 0, -0.25);
      armR.rotation.set(-1.35, -0.2, 0.55);
    } else if (mood === 'panic' || mood === 'terror') {
      armL.rotation.set(-2.15 + Math.sin(t * 10) * 0.15, 0.25, -0.35);
      armR.rotation.set(-2.15 - Math.sin(t * 10) * 0.15, -0.25, 0.35);
    } else {
      armL.rotation.set(Math.sin(t * 2.0) * 0.12, 0, -0.24);
      armR.rotation.set(-Math.sin(t * 2.0) * 0.12, 0, 0.24);
    }

    // Backpack door opening
    packDoorPivot.rotation.y = -packOpen * 1.95;

    // Blink
    eyeL.lid.visible = blink;
    eyeR.lid.visible = blink;

    // Eyes & brows by mood
    browL.rotation.z = 0;
    browR.rotation.z = 0;
    eyeL.pupil.position.x = 0;
    eyeR.pupil.position.x = 0;
    mouthOpen.visible = true;
    mouthSmirk.visible = false;

    if (mood === 'panic' || mood === 'terror') {
      browL.rotation.z = 0.38;
      browR.rotation.z = -0.38;
      browL.position.y = 0.19;
      browR.position.y = 0.19;
      mouthOpen.scale.set(1.25, 1.45 + (mood === 'terror' ? Math.sin(t * 20) * 0.15 : 0), 0.45);
    } else if (mood === 'gross') {
      browL.rotation.z = -0.32;
      browR.rotation.z = 0.32;
      browL.position.y = 0.145;
      browR.position.y = 0.145;
      eyeL.pupil.position.x = 0.02; // slightly cross-eyed comic gag
      eyeR.pupil.position.x = -0.02;
      mouthOpen.scale.set(1.2, 0.55, 0.45);
    } else if (mood === 'smug') {
      browL.rotation.z = 0.18;
      browR.rotation.z = -0.15;
      browL.position.y = 0.17;
      browR.position.y = 0.16;
      eyeR.lid.visible = true; // cheeky wink!
      mouthOpen.visible = false;
      mouthSmirk.visible = true;
    } else {
      browL.position.y = 0.165;
      browR.position.y = 0.165;
      const mouthH = talk ? (0.45 + Math.abs(Math.sin(t * 14)) * 0.75) : 0.35;
      mouthOpen.scale.set(1.05, mouthH, 0.45);
    }
  }

  return { root, body, head, backpack, packDoorPivot, pose };
}

/**
 * Rich deterministic Space Station, Earth, Green Stink Cloud, Flammable Gas Molecules,
 * Activated Charcoal Filter Hero Cartridge & Comic Floating Space Burrito!
 */
export function createSpaceProps3D() {
  const group = new THREE.Group();

  // 1. Deterministic twinkling starfield backdrop
  const starGroup = new THREE.Group();
  const starMat = new THREE.MeshBasicMaterial({ color: 0xE8F1FF });
  const warmStarMat = new THREE.MeshBasicMaterial({ color: 0xFFE382 });
  for (let i = 0; i < 85; i++) {
    const sx = ((i * 73) % 100) / 100 * 14 - 7;
    const sy = ((i * 137) % 100) / 100 * 16 - 5;
    const sz = -6.5 - (i % 5) * 1.4;
    const s = new THREE.Mesh(
      new THREE.OctahedronGeometry(0.032 + (i % 3) * 0.015, 0),
      i % 4 === 0 ? warmStarMat : starMat
    );
    s.position.set(sx, sy, sz);
    starGroup.add(s);
  }
  group.add(starGroup);

  // 2. Curved giant vibrant Earth horizon below
  const earthGroup = new THREE.Group();
  earthGroup.position.set(0, -6.2, -3.5);
  const earthMat = toonMat(0x1E88E5);
  const earth = addPart(earthGroup, new THREE.SphereGeometry(5.8, 36, 28), earthMat, 1.01);
  const atmoRim = new THREE.Mesh(
    new THREE.SphereGeometry(5.95, 32, 24),
    new THREE.MeshBasicMaterial({ color: 0x62C8FF, transparent: true, opacity: 0.22, depthWrite: false })
  );
  earthGroup.add(atmoRim);

  const landMat = toonMat(0x4CAF50);
  for (let i = 0; i < 6; i++) {
    const patch = new THREE.Mesh(new THREE.SphereGeometry(1.1 + (i % 2) * 0.5, 14, 12), landMat);
    const a = -0.6 + i * 0.35;
    patch.position.set(Math.sin(a) * 5.3, Math.cos(a) * 4.8 + 0.5, (i % 2 === 0 ? 1.5 : -0.8));
    patch.scale.set(1.2, 0.65, 1.0);
    earth.add(patch);
  }
  group.add(earthGroup);

  // 3. Space Station Cabin & Gold Solar Arrays + Submarine "DO NOT OPEN" Hatch
  const issGroup = new THREE.Group();
  const hullMat = toonMat(0xDCE4F2);
  const solarMat = toonMat(0x1E3D8F);
  const goldMat = toonMat(0xF6B93B);
  const mainTube = addPart(issGroup, new THREE.CylinderGeometry(0.85, 0.85, 3.6, 20), hullMat);
  mainTube.rotation.z = Math.PI / 2;
  const ringBand = addPart(issGroup, new THREE.TorusGeometry(0.88, 0.08, 10, 24), goldMat);
  ringBand.rotation.y = Math.PI / 2;

  for (const side of [-1, 1]) {
    const wing = addPart(issGroup, new THREE.BoxGeometry(0.95, 2.8, 0.06), solarMat);
    wing.position.set(side * 1.45, 0.9, -0.35);
    wing.rotation.x = 0.35;
  }

  // Round Airlock Hatch Door ("DO NOT OPEN")
  const hatchGroup = new THREE.Group();
  hatchGroup.position.set(0, 0, 0.90);
  addPart(hatchGroup, new THREE.CylinderGeometry(0.56, 0.56, 0.14, 24), toonMat(0xFF4757)).rotation.x = Math.PI / 2;
  const hatchWheel = addPart(hatchGroup, new THREE.TorusGeometry(0.24, 0.045, 10, 20), goldMat);
  hatchWheel.position.z = 0.10;
  issGroup.add(hatchGroup);
  group.add(issGroup);

  // 4. Comic Green Stink Gas Clouds (used inside/outside suit)
  const gasGroup = new THREE.Group();
  const gasMat = toonMat(0x63F56B, { emissive: 0x1D6A24 });
  const gasPuffs = [];
  for (let i = 0; i < 8; i++) {
    const puff = addPart(gasGroup, new THREE.SphereGeometry(0.18 + (i % 3) * 0.06, 14, 12), gasMat, 1.06);
    gasGroup.add(puff);
    gasPuffs.push(puff);
  }
  group.add(gasGroup);

  // 5. Flammable CH4 & H2S Gas Molecules + Cartoon Danger Sparks
  const moleculesGroup = new THREE.Group();
  const cMat = toonMat(0x2F3542);
  const hMat = toonMat(0xFF9F1A, { emissive: 0x663000 });
  const sMat = toonMat(0xFFE054, { emissive: 0x554400 });
  const sparks = [];
  const sparkMat = new THREE.MeshBasicMaterial({ color: 0xFFDD33 });

  for (let m = 0; m < 4; m++) {
    const mol = new THREE.Group();
    const core = addPart(mol, new THREE.SphereGeometry(0.16, 14, 12), m % 2 === 0 ? cMat : sMat, 1.05);
    for (let k = 0; k < 4; k++) {
      const orb = addPart(mol, new THREE.SphereGeometry(0.085, 12, 10), hMat, 1.05);
      const a = (k / 4) * Math.PI * 2;
      orb.position.set(Math.cos(a) * 0.25, Math.sin(a) * 0.22, (k % 2 ? 0.12 : -0.12));
    }
    mol.position.set((m - 1.5) * 0.85, 1.4 + (m % 2) * 0.45, 0.35);
    moleculesGroup.add(mol);
  }
  for (let s = 0; s < 6; s++) {
    const sp = new THREE.Mesh(new THREE.OctahedronGeometry(0.10, 0), sparkMat);
    moleculesGroup.add(sp);
    sparks.push(sp);
  }
  group.add(moleculesGroup);

  // 6. Hero Activated Charcoal Filter Cartridge Scene (exposed honeycomb charcoal core!)
  const filterGroup = new THREE.Group();
  const capMat = toonMat(0xCBD5E6);
  const topCap = addPart(filterGroup, new THREE.CylinderGeometry(0.62, 0.62, 0.24, 22), capMat);
  topCap.position.y = 0.38;
  const botCap = addPart(filterGroup, new THREE.CylinderGeometry(0.62, 0.62, 0.24, 22), capMat);
  botCap.position.y = -0.38;
  const charcoalBlock = addPart(filterGroup, new THREE.CylinderGeometry(0.54, 0.54, 0.56, 18), toonMat(0x222630));
  charcoalBlock.position.y = 0;
  const scrubRing = addPart(filterGroup, new THREE.TorusGeometry(0.60, 0.055, 10, 24), toonMat(0x42FF85, { emissive: 0x167838 }));
  scrubRing.rotation.x = Math.PI / 2;
  const dirtyOrbs = [];
  const cleanOrbs = [];
  const cleanMat = toonMat(0x52D1FF, { emissive: 0x114B75 });
  for (let i = 0; i < 5; i++) {
    const d = addPart(filterGroup, new THREE.SphereGeometry(0.11, 12, 10), gasMat, 1.05);
    const c = addPart(filterGroup, new THREE.SphereGeometry(0.10, 12, 10), cleanMat, 1.05);
    dirtyOrbs.push(d);
    cleanOrbs.push(c);
  }
  group.add(filterGroup);

  // 7. Giant Comic Foil Space Burrito!
  const burritoGroup = new THREE.Group();
  const tortillaMat = toonMat(0xF3C677);
  const foilMat = toonMat(0xCBD5E1);
  const beanMat = toonMat(0x7B3F20);
  const lettuceMat = toonMat(0x4CD137);
  addPart(burritoGroup, new THREE.CapsuleGeometry(0.28, 0.72, 10, 18), tortillaMat).rotation.z = 0.35;
  const foilWrap = addPart(burritoGroup, new THREE.CylinderGeometry(0.295, 0.285, 0.54, 18), foilMat);
  foilWrap.position.set(0.09, -0.22, 0);
  foilWrap.rotation.z = 0.35;
  for (let b = 0; b < 5; b++) {
    const bit = addPart(
      burritoGroup,
      new THREE.SphereGeometry(0.085, 10, 10),
      b % 2 === 0 ? lettuceMat : beanMat,
      1.04
    );
    bit.position.set(-0.18 + Math.cos(b * 1.4) * 0.14, 0.36 + (b % 2) * 0.08, Math.sin(b * 1.4) * 0.14);
  }
  group.add(burritoGroup);

  return {
    group,
    starGroup,
    earthGroup,
    earth,
    issGroup,
    hatchWheel,
    gasGroup,
    gasPuffs,
    moleculesGroup,
    sparks,
    filterGroup,
    dirtyOrbs,
    cleanOrbs,
    burritoGroup,
  };
}
