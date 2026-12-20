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

const OUTLINE_MAT = new THREE.MeshBasicMaterial({ color: 0x151018, side: THREE.BackSide });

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

export function setupSceneLighting(bgColor = 0x18152C) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bgColor);

  const camera = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.1, 200);
  const hemi = new THREE.HemisphereLight(0x9BB8FF, 0x261E3C, 1.05);
  scene.add(hemi);

  const key = new THREE.DirectionalLight(0xFFF0D0, 1.55);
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

  const rim = new THREE.DirectionalLight(0xFFB347, 0.85);
  rim.position.set(-4.5, 4.5, -5.5);
  scene.add(rim);

  return { scene, camera, hemi, key, rim };
}

function makeEyeUnit(scale = 1, skinColor = 0xE79982, irisColor = 0x3D2318) {
  const g = new THREE.Group();
  const sclera = new THREE.Mesh(
    new THREE.SphereGeometry(0.11 * scale, 18, 16),
    new THREE.MeshBasicMaterial({ color: 0xFFFFFF })
  );
  sclera.scale.set(1, 1.12, 0.72);
  g.add(sclera);

  const out = new THREE.Mesh(new THREE.SphereGeometry(0.116 * scale, 16, 14), OUTLINE_MAT);
  out.scale.set(1, 1.12, 0.65);
  out.position.z = -0.01;
  g.add(out);

  const iris = new THREE.Mesh(
    new THREE.SphereGeometry(0.055 * scale, 14, 12),
    new THREE.MeshBasicMaterial({ color: irisColor })
  );
  iris.scale.set(1, 1, 0.45);
  iris.position.set(0, 0, 0.068 * scale);
  g.add(iris);

  const pupil = new THREE.Mesh(
    new THREE.SphereGeometry(0.031 * scale, 12, 10),
    new THREE.MeshBasicMaterial({ color: 0x100D12 })
  );
  pupil.scale.set(1, 1, 0.45);
  pupil.position.set(0, 0, 0.08 * scale);
  g.add(pupil);

  const glint = new THREE.Mesh(
    new THREE.SphereGeometry(0.013 * scale, 8, 8),
    new THREE.MeshBasicMaterial({ color: 0xFFFFFF })
  );
  glint.position.set(0.02 * scale, 0.024 * scale, 0.092 * scale);
  g.add(glint);

  const lidMat = toonMat(skinColor);
  const lid = new THREE.Mesh(
    new THREE.SphereGeometry(0.118 * scale, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.52),
    lidMat
  );
  lid.scale.set(1.03, 1.14, 0.76);
  lid.rotation.x = -0.85;
  g.add(lid);

  return { group: g, iris, pupil, lid, lidMat };
}

function makeArm(upperLen, foreLen, skinMat, sleeveMat, cuffMat = null, scale = 1) {
  const shoulder = new THREE.Group();
  addPart(shoulder, new THREE.SphereGeometry(0.13 * scale, 14, 12), sleeveMat, 1.07);
  const upper = addPart(shoulder, new THREE.CapsuleGeometry(0.105 * scale, upperLen, 8, 12), sleeveMat, 1.07);
  upper.position.y = -upperLen * 0.5;

  const elbow = new THREE.Group();
  elbow.position.y = -upperLen;
  shoulder.add(elbow);

  const fore = addPart(elbow, new THREE.CapsuleGeometry(0.095 * scale, foreLen, 8, 12), sleeveMat, 1.07);
  fore.position.y = -foreLen * 0.5;

  if (cuffMat) {
    const cuff = addPart(elbow, new THREE.CylinderGeometry(0.12 * scale, 0.125 * scale, 0.11 * scale, 14), cuffMat, 1.06);
    cuff.position.y = -foreLen + 0.02 * scale;
  }

  const hand = new THREE.Group();
  hand.position.y = -foreLen - 0.05 * scale;
  elbow.add(hand);
  const palm = addPart(hand, new THREE.SphereGeometry(0.11 * scale, 12, 10), skinMat, 1.08);
  palm.scale.set(1.0, 1.05, 0.72);
  for (let i = -1.5; i <= 1.5; i += 1) {
    const f = addPart(hand, new THREE.CapsuleGeometry(0.022 * scale, 0.08 * scale, 5, 8), skinMat, 1.08);
    f.position.set(i * 0.038 * scale, -0.10 * scale, 0.01 * scale);
  }
  return { shoulder, elbow, hand };
}

// ============================================================
// 1. EMPEROR DARIUS — Tall Crimson & Gold Monarch
// ============================================================
export function createCrimsonKing3D() {
  const root = new THREE.Group();
  const skinMat = toonMat(0xE89882);
  const crimsonMat = toonMat(0x9E1D34);
  const goldMat = toonMat(0xF2C033);
  const emeraldMat = toonMat(0x28D47C);
  const darkMat = new THREE.MeshBasicMaterial({ color: 0x161117 });

  const pelvis = new THREE.Group();
  pelvis.position.y = 0.92;
  root.add(pelvis);

  const legL = new THREE.Group();
  legL.position.set(-0.18, 0, 0);
  pelvis.add(legL);
  addPart(legL, new THREE.CapsuleGeometry(0.12, 0.72, 6, 12), toonMat(0x3B1A2B), 1.06).position.y = -0.42;
  const bootL = addPart(legL, new THREE.SphereGeometry(0.11, 10, 8), goldMat, 1.07);
  bootL.scale.set(0.9, 0.6, 1.5);
  bootL.position.set(0, -0.84, 0.08);

  const legR = new THREE.Group();
  legR.position.set(0.18, 0, 0);
  pelvis.add(legR);
  addPart(legR, new THREE.CapsuleGeometry(0.12, 0.72, 6, 12), toonMat(0x3B1A2B), 1.06).position.y = -0.42;
  const bootR = addPart(legR, new THREE.SphereGeometry(0.11, 10, 8), goldMat, 1.07);
  bootR.scale.set(0.9, 0.6, 1.5);
  bootR.position.set(0, -0.84, 0.08);

  const torso = new THREE.Group();
  pelvis.add(torso);
  const robe = addPart(torso, new THREE.CylinderGeometry(0.32, 0.44, 1.15, 20), crimsonMat, 1.05);
  robe.position.y = 0.52;
  const sash = addPart(torso, new THREE.TorusGeometry(0.36, 0.06, 10, 24), goldMat, 1.05);
  sash.rotation.x = Math.PI / 2;
  sash.position.y = 0.35;

  // Gold shoulder epaulets
  for (const s of [-1, 1]) {
    const ep = addPart(torso, new THREE.SphereGeometry(0.18, 12, 10), goldMat, 1.06);
    ep.scale.set(1.1, 0.65, 1.0);
    ep.position.set(s * 0.40, 1.02, 0);
  }

  const armL = makeArm(0.40, 0.36, skinMat, crimsonMat, goldMat, 0.95);
  armL.shoulder.position.set(-0.42, 0.98, 0);
  torso.add(armL.shoulder);

  const armR = makeArm(0.40, 0.36, skinMat, crimsonMat, goldMat, 0.95);
  armR.shoulder.position.set(0.42, 0.98, 0);
  torso.add(armR.shoulder);

  const headGroup = new THREE.Group();
  headGroup.position.set(0, 1.12, 0.02);
  torso.add(headGroup);

  const head = addPart(headGroup, new THREE.SphereGeometry(0.34, 22, 18), skinMat, 1.055);
  head.scale.set(0.94, 1.15, 0.95);
  head.position.y = 0.36;

  // Sharp pointed black goatee & curved mustache
  const goatee = addPart(headGroup, new THREE.ConeGeometry(0.11, 0.28, 12), darkMat, 1.0);
  goatee.rotation.x = Math.PI;
  goatee.position.set(0, 0.02, 0.25);

  const nose = addPart(headGroup, new THREE.ConeGeometry(0.065, 0.19, 10), skinMat, 1.06);
  nose.rotation.x = Math.PI * 0.62;
  nose.position.set(0, 0.36, 0.34);

  const eyeL = makeEyeUnit(0.9, 0xE89882);
  eyeL.group.position.set(-0.12, 0.45, 0.28);
  headGroup.add(eyeL.group);
  const eyeR = makeEyeUnit(0.9, 0xE89882);
  eyeR.group.position.set(0.12, 0.45, 0.28);
  headGroup.add(eyeR.group);

  const browL = addPart(headGroup, new THREE.CapsuleGeometry(0.026, 0.12, 5, 8), darkMat, 1.0);
  browL.position.set(-0.12, 0.58, 0.30);
  const browR = addPart(headGroup, new THREE.CapsuleGeometry(0.026, 0.12, 5, 8), darkMat, 1.0);
  browR.position.set(0.12, 0.58, 0.30);

  const mouth = new THREE.Mesh(new THREE.SphereGeometry(0.08, 12, 10), new THREE.MeshBasicMaterial({ color: 0x3A0D1C }));
  mouth.scale.set(1.2, 0.25, 0.6);
  mouth.position.set(0, 0.20, 0.28);
  headGroup.add(mouth);

  // Tall Gold Crown + Crimson Velvet Cap + Emerald Gem
  const crownGroup = new THREE.Group();
  crownGroup.position.set(0, 0.68, 0);
  headGroup.add(crownGroup);
  addPart(crownGroup, new THREE.CylinderGeometry(0.32, 0.34, 0.18, 18), goldMat, 1.05);
  addPart(crownGroup, new THREE.SphereGeometry(0.30, 18, 12), crimsonMat, 1.05).position.y = 0.12;
  const gem = addPart(crownGroup, new THREE.OctahedronGeometry(0.08, 0), emeraldMat, 1.07);
  gem.position.set(0, 0.05, 0.34);
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const sp = addPart(crownGroup, new THREE.ConeGeometry(0.05, 0.18, 8), goldMat, 1.06);
    sp.position.set(Math.sin(a) * 0.29, 0.16, Math.cos(a) * 0.29);
  }

  function pose(p = {}) {
    const t = p.t || 0;
    const mood = p.mood || 'neutral'; // neutral | panic | laugh | shock
    const walk = p.walkSpeed || 0;
    const stride = walk > 0 ? Math.sin(t * 7.5) * 0.45 * walk : 0;
    legL.rotation.x = stride;
    legR.rotation.x = -stride;
    pelvis.position.y = 0.92 + Math.abs(stride) * 0.06;

    const laughOsc = mood === 'laugh' ? Math.abs(Math.sin(t * 14.0)) : 0;
    torso.position.y = laughOsc * 0.05;
    headGroup.rotation.y = p.headYaw || 0;
    headGroup.rotation.x = (p.headPitch || 0) + (mood === 'laugh' ? -0.15 : 0);

    crownGroup.position.y = mood === 'shock' ? 0.80 + Math.abs(Math.sin(t * 25)) * 0.04 : 0.68;

    let lidRot = -0.90;
    let pScale = 1.0;
    if (p.blink) lidRot = 0.12;
    else if (mood === 'laugh') lidRot = 0.08;
    else if (mood === 'shock' || mood === 'panic') { lidRot = -1.25; pScale = 0.62; }
    eyeL.lid.rotation.x = lidRot;
    eyeR.lid.rotation.x = lidRot;
    eyeL.pupil.scale.set(pScale, pScale, 0.45);
    eyeR.pupil.scale.set(pScale, pScale, 0.45);

    browL.rotation.z = mood === 'panic' || mood === 'shock' ? Math.PI / 2 + 0.28 : Math.PI / 2 - 0.16;
    browR.rotation.z = mood === 'panic' || mood === 'shock' ? -Math.PI / 2 - 0.28 : -Math.PI / 2 + 0.16;

    const talk = p.talk ? (0.4 + 0.6 * Math.abs(Math.sin(t * 14.0))) : 0;
    if (mood === 'laugh') mouth.scale.set(1.35, 0.9 + laughOsc * 0.3, 0.65);
    else if (mood === 'shock') mouth.scale.set(1.1, 1.25, 0.65);
    else if (talk > 0) mouth.scale.set(1.15, 0.25 + talk * 0.65, 0.6);
    else mouth.scale.set(1.1, 0.15, 0.55);

    if (mood === 'panic') {
      const wave = Math.sin(t * 10.0) * 0.35;
      armL.shoulder.rotation.set(-1.35 + wave, 0, -0.65);
      armL.elbow.rotation.set(-0.85, 0, 0);
      armR.shoulder.rotation.set(-1.35 - wave, 0, 0.65);
      armR.elbow.rotation.set(-0.85, 0, 0);
    } else if (mood === 'laugh') {
      armL.shoulder.rotation.set(-0.55, 0, -0.45 - laughOsc * 0.15);
      armL.elbow.rotation.set(-0.95, 0, 0);
      armR.shoulder.rotation.set(-0.55, 0, 0.45 + laughOsc * 0.15);
      armR.elbow.rotation.set(-0.95, 0, 0);
    } else if (mood === 'shock') {
      armL.shoulder.rotation.set(-0.75, 0, -0.65);
      armL.elbow.rotation.set(-1.1, 0, 0);
      armR.shoulder.rotation.set(-0.75, 0, 0.65);
      armR.elbow.rotation.set(-1.1, 0, 0);
    } else {
      armL.shoulder.rotation.set(p.armLX ?? (-0.35 + stride * 0.5), 0, -(p.armSpread ?? 0.25));
      armL.elbow.rotation.set(p.elbowLX ?? -0.35, 0, 0);
      armR.shoulder.rotation.set(p.armRX ?? (-0.35 - stride * 0.5), 0, p.armSpread ?? 0.25);
      armR.elbow.rotation.set(p.elbowRX ?? -0.35, 0, 0);
    }
  }

  return { root, pelvis, torso, headGroup, pose };
}

// ============================================================
// 2. ARIA THE YOUNG ALCHEMIST — Clever Female Scholar
// ============================================================
export function createAriaAlchemist3D() {
  const root = new THREE.Group();
  const skinMat = toonMat(0xF0A68E);
  const tealCoatMat = toonMat(0x16808E);
  const indigoMat = toonMat(0x283B7A);
  const goldMat = toonMat(0xF2C033);
  const hairMat = toonMat(0x2B1B1D);
  const chalkMat = toonMat(0xFAF8F2);
  const vialMat = new THREE.MeshBasicMaterial({ color: 0x38F2AF });

  const pelvis = new THREE.Group();
  pelvis.position.y = 0.88;
  root.add(pelvis);

  const legL = new THREE.Group();
  legL.position.set(-0.14, 0, 0);
  pelvis.add(legL);
  addPart(legL, new THREE.CapsuleGeometry(0.095, 0.68, 6, 10), indigoMat, 1.06).position.y = -0.38;
  addPart(legL, new THREE.SphereGeometry(0.09, 10, 8), toonMat(0x523127), 1.07).position.set(0, -0.79, 0.06);

  const legR = new THREE.Group();
  legR.position.set(0.14, 0, 0);
  pelvis.add(legR);
  addPart(legR, new THREE.CapsuleGeometry(0.095, 0.68, 6, 10), indigoMat, 1.06).position.y = -0.38;
  addPart(legR, new THREE.SphereGeometry(0.09, 10, 8), toonMat(0x523127), 1.07).position.set(0, -0.79, 0.06);

  const torso = new THREE.Group();
  pelvis.add(torso);
  addPart(torso, new THREE.CylinderGeometry(0.20, 0.30, 0.88, 18), tealCoatMat, 1.055).position.y = 0.42;
  const belt = addPart(torso, new THREE.TorusGeometry(0.23, 0.04, 8, 20), goldMat, 1.06);
  belt.rotation.x = Math.PI / 2;
  belt.position.y = 0.25;

  const armL = makeArm(0.32, 0.30, skinMat, tealCoatMat, goldMat, 0.80);
  armL.shoulder.position.set(-0.26, 0.78, 0);
  torso.add(armL.shoulder);

  const armR = makeArm(0.32, 0.30, skinMat, tealCoatMat, goldMat, 0.80);
  armR.shoulder.position.set(0.26, 0.78, 0);
  torso.add(armR.shoulder);

  // Chalk stick & glowing pipette vial held by Aria
  const chalk = addPart(armR.hand, new THREE.CylinderGeometry(0.025, 0.025, 0.22, 10), chalkMat, 1.06);
  chalk.rotation.x = Math.PI / 2;
  chalk.position.set(0, -0.05, 0.14);

  const vial = addPart(armL.hand, new THREE.CylinderGeometry(0.04, 0.055, 0.20, 12), vialMat, 1.06);
  vial.position.set(0, -0.06, 0.12);

  const headGroup = new THREE.Group();
  headGroup.position.set(0, 0.90, 0.02);
  torso.add(headGroup);

  const head = addPart(headGroup, new THREE.SphereGeometry(0.27, 20, 18), skinMat, 1.055);
  head.scale.set(0.95, 1.08, 0.95);
  head.position.y = 0.30;

  // Hair cap + braided ponytail + golden hair clasp
  const hairCap = addPart(headGroup, new THREE.SphereGeometry(0.29, 18, 14, 0, Math.PI * 2, 0, Math.PI * 0.62), hairMat, 1.03);
  hairCap.position.set(0, 0.33, -0.02);
  hairCap.rotation.x = -0.25;

  const braid = addPart(headGroup, new THREE.CapsuleGeometry(0.075, 0.42, 6, 10), hairMat, 1.05);
  braid.position.set(0, 0.12, -0.26);
  braid.rotation.x = 0.35;

  // Brass Alchemist Goggles on forehead!
  for (const s of [-1, 1]) {
    const rim = addPart(headGroup, new THREE.TorusGeometry(0.075, 0.02, 8, 16), goldMat, 1.05);
    rim.position.set(s * 0.095, 0.51, 0.21);
    rim.rotation.x = -0.3;
    const lens = new THREE.Mesh(new THREE.CircleGeometry(0.062, 14), new THREE.MeshBasicMaterial({ color: 0x62EFFF }));
    lens.position.set(s * 0.095, 0.51, 0.225);
    lens.rotation.x = -0.3;
    headGroup.add(lens);
  }

  const eyeL = makeEyeUnit(0.82, 0xF0A68E, 0x1E6A60);
  eyeL.group.position.set(-0.095, 0.33, 0.22);
  headGroup.add(eyeL.group);
  const eyeR = makeEyeUnit(0.82, 0xF0A68E, 0x1E6A60);
  eyeR.group.position.set(0.095, 0.33, 0.22);
  headGroup.add(eyeR.group);

  const browL = addPart(headGroup, new THREE.CapsuleGeometry(0.018, 0.085, 5, 8), hairMat, 1.0);
  browL.rotation.z = Math.PI / 2 - 0.12;
  browL.position.set(-0.095, 0.42, 0.24);
  const browR = addPart(headGroup, new THREE.CapsuleGeometry(0.018, 0.085, 5, 8), hairMat, 1.0);
  browR.rotation.z = -Math.PI / 2 + 0.12;
  browR.position.set(0.095, 0.42, 0.24);

  const mouth = new THREE.Mesh(new THREE.SphereGeometry(0.055, 10, 8), new THREE.MeshBasicMaterial({ color: 0x8A2538 }));
  mouth.scale.set(1.2, 0.22, 0.6);
  mouth.position.set(0, 0.16, 0.23);
  headGroup.add(mouth);

  function pose(p = {}) {
    const t = p.t || 0;
    const walk = p.walkSpeed || 0;
    const stride = walk > 0 ? Math.sin(t * 8.0) * 0.45 * walk : 0;
    legL.rotation.x = stride;
    legR.rotation.x = -stride;
    pelvis.position.y = 0.88 + Math.abs(stride) * 0.06;

    headGroup.rotation.y = p.headYaw || 0;
    headGroup.rotation.x = p.headPitch || 0;

    eyeL.lid.rotation.x = p.blink ? 0.12 : -0.92;
    eyeR.lid.rotation.x = p.blink ? 0.12 : -0.92;

    const talk = p.talk ? (0.35 + 0.65 * Math.abs(Math.sin(t * 14.0))) : 0;
    mouth.scale.set(1.15, 0.16 + talk * 0.55, 0.6);

    chalk.visible = !!p.holdChalk;
    vial.visible = !!p.holdVial;

    if (p.pointUp) {
      armR.shoulder.rotation.set(-2.2, 0, 0.25);
      armR.elbow.rotation.set(-0.35, 0, 0);
      armL.shoulder.rotation.set(-0.4, 0, -0.2);
      armL.elbow.rotation.set(-0.6, 0, 0);
    } else if (p.pour) {
      const dip = Math.sin(t * 8.0) * 0.25;
      armL.shoulder.rotation.set(-1.1 + dip, 0, -0.18);
      armL.elbow.rotation.set(-0.65, 0, 0);
      armR.shoulder.rotation.set(-0.7, 0, 0.25);
      armR.elbow.rotation.set(-0.6, 0, 0);
    } else {
      armL.shoulder.rotation.set(p.armLX ?? (stride * 0.6), 0, -(p.armSpread ?? 0.18));
      armL.elbow.rotation.set(p.elbowLX ?? -0.35, 0, 0);
      armR.shoulder.rotation.set(p.armRX ?? (-stride * 0.6), 0, p.armSpread ?? 0.18);
      armR.elbow.rotation.set(p.elbowRX ?? -0.35, 0, 0);
    }
  }

  return { root, pelvis, torso, headGroup, pose };
}

// ============================================================
// 3. ROYAL GUARD — Comic Helmeted Taster (with Sick State!)
// ============================================================
export function createGuard3D() {
  const root = new THREE.Group();
  const baseSkin = new THREE.Color(0xE89B84);
  const sickSkin = new THREE.Color(0x74E354);
  const skinMat = toonMat(0xE89B84);
  const armorMat = toonMat(0x526488);
  const tunicMat = toonMat(0xB83242);
  const goldMat = toonMat(0xF2C033);

  const body = new THREE.Group();
  root.add(body);
  addPart(body, new THREE.CylinderGeometry(0.24, 0.28, 0.95, 16), tunicMat, 1.05).position.y = 0.58;
  addPart(body, new THREE.CylinderGeometry(0.26, 0.26, 0.28, 16), armorMat, 1.05).position.y = 0.85;

  const armL = makeArm(0.32, 0.30, skinMat, armorMat, null, 0.82);
  armL.shoulder.position.set(-0.29, 0.98, 0);
  body.add(armL.shoulder);

  const armR = makeArm(0.32, 0.30, skinMat, armorMat, null, 0.82);
  armR.shoulder.position.set(0.29, 0.98, 0);
  body.add(armR.shoulder);

  // Silver goblet in right hand
  const goblet = new THREE.Group();
  goblet.position.set(0, -0.05, 0.14);
  armR.hand.add(goblet);
  addPart(goblet, new THREE.CylinderGeometry(0.08, 0.04, 0.11, 12), toonMat(0xD8E0EB), 1.06).position.y = 0.08;
  addPart(goblet, new THREE.CylinderGeometry(0.02, 0.02, 0.10, 8), toonMat(0xD8E0EB), 1.06);

  const headGroup = new THREE.Group();
  headGroup.position.set(0, 1.08, 0);
  body.add(headGroup);

  addPart(headGroup, new THREE.SphereGeometry(0.25, 16, 14), skinMat, 1.055).position.y = 0.26;
  const eyeL = makeEyeUnit(0.80, 0xE89B84);
  eyeL.group.position.set(-0.085, 0.28, 0.21);
  headGroup.add(eyeL.group);
  const eyeR = makeEyeUnit(0.80, 0xE89B84);
  eyeR.group.position.set(0.085, 0.28, 0.21);
  headGroup.add(eyeR.group);

  const mouth = new THREE.Mesh(new THREE.SphereGeometry(0.055, 10, 8), new THREE.MeshBasicMaterial({ color: 0x3A101D }));
  mouth.scale.set(1.2, 0.2, 0.6);
  mouth.position.set(0, 0.14, 0.21);
  headGroup.add(mouth);

  // Domed Steel Helmet + Plume
  const helm = addPart(headGroup, new THREE.SphereGeometry(0.27, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.55), armorMat, 1.05);
  helm.position.y = 0.31;
  addPart(headGroup, new THREE.ConeGeometry(0.07, 0.18, 10), goldMat, 1.06).position.y = 0.62;

  // Dizzy stars orbiting head when sick!
  const starsGroup = new THREE.Group();
  starsGroup.position.y = 0.72;
  headGroup.add(starsGroup);
  for (let i = 0; i < 3; i++) {
    const a = (i / 3) * Math.PI * 2;
    const st = addPart(starsGroup, new THREE.OctahedronGeometry(0.065, 0), goldMat, 1.08);
    st.position.set(Math.cos(a) * 0.34, 0, Math.sin(a) * 0.34);
  }
  starsGroup.visible = false;

  function pose(p = {}) {
    const t = p.t || 0;
    const sick = p.sick || 0;
    skinMat.color.copy(baseSkin).lerp(sickSkin, sick);
    eyeL.lidMat.color.copy(skinMat.color);
    eyeR.lidMat.color.copy(skinMat.color);

    starsGroup.visible = sick > 0.4;
    if (starsGroup.visible) {
      starsGroup.rotation.y = t * 5.0;
      headGroup.rotation.z = Math.sin(t * 7.0) * 0.16;
    } else {
      headGroup.rotation.z = 0;
    }

    goblet.visible = p.holdGoblet !== false;
    if (p.drink) {
      armR.shoulder.rotation.set(-1.35, -0.15, 0.15);
      armR.elbow.rotation.set(-1.25, 0, 0);
      headGroup.rotation.x = -0.35;
      mouth.scale.set(1.0, 0.9, 0.6);
    } else if (sick > 0.4) {
      armL.shoulder.rotation.set(-0.7, 0, -0.35);
      armR.shoulder.rotation.set(-0.7, 0, 0.35);
      headGroup.rotation.x = 0.12;
      mouth.scale.set(1.2, 0.85, 0.6);
    } else {
      armR.shoulder.rotation.set(-0.65, 0, 0.15);
      armR.elbow.rotation.set(-0.65, 0, 0);
      armL.shoulder.rotation.set(-0.2, 0, -0.15);
      headGroup.rotation.x = 0;
      mouth.scale.set(1.1, 0.2, 0.6);
    }

    eyeL.lid.rotation.x = p.blink ? 0.12 : (sick > 0.4 ? -0.38 : -0.92);
    eyeR.lid.rotation.x = p.blink ? 0.12 : (sick > 0.4 ? -0.38 : -0.92);
  }

  return { root, headGroup, pose };
}

// ============================================================
// 4. STONE PALACE CELLAR, BARRELS, GOBLETS & HOURGLASS
// ============================================================
export function createWineCellar3D() {
  const g = new THREE.Group();
  const floorMat = toonMat(0x3B2834);
  const wallMat = toonMat(0x212445);
  const oakMat = toonMat(0x8A5232);
  const ironMat = toonMat(0x363A48);
  const tableMat = toonMat(0x5B333C);

  const floor = new THREE.Mesh(new THREE.PlaneGeometry(26, 26), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  g.add(floor);

  const backWall = new THREE.Mesh(new THREE.BoxGeometry(22, 10, 0.5), wallMat);
  backWall.position.set(0, 5, -5.5);
  g.add(backWall);

  // Wooden tasting table
  const table = new THREE.Group();
  table.position.set(0, 0, 1.35);
  g.add(table);
  addPart(table, new THREE.BoxGeometry(4.4, 0.14, 1.4), tableMat, 1.025).position.y = 1.05;
  for (const [lx, lz] of [[-1.9, -0.52], [1.9, -0.52], [-1.9, 0.52], [1.9, 0.52]]) {
    addPart(table, new THREE.BoxGeometry(0.14, 1.05, 0.14), tableMat, 1.03).position.set(lx, 0.525, lz);
  }

  // Background oak barrel racks
  const barrels = [];
  for (let row = 0; row < 2; row++) {
    for (let col = -3; col <= 3; col++) {
      const b = new THREE.Group();
      b.position.set(col * 1.15, 0.62 + row * 1.15, -3.2);
      addPart(b, new THREE.CylinderGeometry(0.45, 0.45, 0.95, 14), oakMat, 1.04);
      addPart(b, new THREE.TorusGeometry(0.46, 0.035, 8, 16), ironMat, 1.02).rotation.x = Math.PI / 2;
      g.add(b);
      barrels.push(b);
    }
  }

  // Hero labeled Barrel #330 with removable cork + green smoke!
  const heroBarrel = new THREE.Group();
  heroBarrel.position.set(0, 0, -0.5);
  addPart(heroBarrel, new THREE.CylinderGeometry(0.55, 0.55, 1.25, 18), oakMat, 1.04).position.y = 0.625;
  for (const hy of [0.22, 0.62, 1.02]) {
    const hoop = addPart(heroBarrel, new THREE.TorusGeometry(0.56, 0.04, 8, 22), ironMat, 1.02);
    hoop.rotation.x = Math.PI / 2;
    hoop.position.y = hy;
  }
  const cork = addPart(heroBarrel, new THREE.CylinderGeometry(0.11, 0.09, 0.16, 12), toonMat(0xD2A46E), 1.06);
  cork.position.set(0, 1.28, 0);
  g.add(heroBarrel);

  // Poison green smoke puffs
  const smokeGroup = new THREE.Group();
  smokeGroup.position.set(0, 1.35, 0);
  heroBarrel.add(smokeGroup);
  const smokePuffs = [];
  for (let i = 0; i < 7; i++) {
    const sp = addPart(smokeGroup, new THREE.SphereGeometry(0.18 + (i % 3) * 0.06, 10, 8), toonMat(0x42F575), 1.05);
    smokePuffs.push(sp);
  }
  smokeGroup.visible = false;

  // 10 Silver Goblets on tasting table
  const goblets = [];
  const silverMat = toonMat(0xDCE4EF);
  for (let i = 0; i < 10; i++) {
    const gob = new THREE.Group();
    gob.position.set(-1.62 + i * 0.36, 1.12, 1.35);
    addPart(gob, new THREE.CylinderGeometry(0.095, 0.05, 0.14, 14), silverMat, 1.05).position.y = 0.18;
    addPart(gob, new THREE.CylinderGeometry(0.025, 0.025, 0.14, 10), silverMat, 1.05).position.y = 0.08;
    addPart(gob, new THREE.CylinderGeometry(0.075, 0.085, 0.025, 12), silverMat, 1.05).position.y = 0.012;
    const wineDisc = new THREE.Mesh(
      new THREE.CylinderGeometry(0.085, 0.085, 0.02, 12),
      new THREE.MeshBasicMaterial({ color: 0x9C1B3D })
    );
    wineDisc.position.y = 0.23;
    gob.add(wineDisc);
    g.add(gob);
    goblets.push({ gob, wineDisc });
  }

  // 3D Sand Hourglass
  const hourglass = new THREE.Group();
  hourglass.position.set(0, 1.12, 1.35);
  const goldMat = toonMat(0xF2C033);
  const glassMat = new THREE.MeshToonMaterial({ color: 0xC8F0FF, transparent: true, opacity: 0.48 });
  const sandMat = toonMat(0xF7C631);
  addPart(hourglass, new THREE.CylinderGeometry(0.32, 0.34, 0.06, 16), goldMat, 1.04).position.y = 0.03;
  addPart(hourglass, new THREE.CylinderGeometry(0.32, 0.34, 0.06, 16), goldMat, 1.04).position.y = 0.92;
  const topBulb = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.42, 14), glassMat);
  topBulb.rotation.x = Math.PI;
  topBulb.position.y = 0.68;
  hourglass.add(topBulb);
  const botBulb = new THREE.Mesh(new THREE.ConeGeometry(0.24, 0.42, 14), glassMat);
  botBulb.position.y = 0.27;
  hourglass.add(botBulb);
  const sandBot = new THREE.Mesh(new THREE.ConeGeometry(0.20, 0.35, 12), sandMat);
  sandBot.position.y = 0.22;
  hourglass.add(sandBot);
  const sandTop = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.30, 12), sandMat);
  sandTop.rotation.x = Math.PI;
  sandTop.position.y = 0.62;
  hourglass.add(sandTop);
  g.add(hourglass);
  hourglass.visible = false;

  return { group: g, table, heroBarrel, cork, smokeGroup, smokePuffs, goblets, hourglass, sandTop, sandBot };
}

// ============================================================
// 5. PALACE THRONE HALL, POISON DROP HOOK & BINARY COSMOS
// ============================================================
export function createPalaceHall3D() {
  const g = new THREE.Group();
  const floorMat = toonMat(0x522536);
  const rugMat = toonMat(0x9E273A);
  const goldMat = toonMat(0xF2C033);
  const wallMat = toonMat(0x1B234E);
  const tealMat = toonMat(0x136E7A);

  const floor = new THREE.Mesh(new THREE.PlaneGeometry(24, 24), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  g.add(floor);

  const rug = new THREE.Mesh(new THREE.BoxGeometry(5.6, 0.02, 8.5), rugMat);
  rug.position.set(0, 0.01, 0.4);
  g.add(rug);

  const wall = new THREE.Mesh(new THREE.BoxGeometry(22, 11, 0.5), wallMat);
  wall.position.set(0, 5.5, -5.8);
  g.add(wall);

  // Bright courtyard doorway on back-right
  const skyPanel = new THREE.Mesh(new THREE.PlaneGeometry(3.0, 4.2), new THREE.MeshBasicMaterial({ color: 0x72ADE8 }));
  skyPanel.position.set(1.5, 2.1, -5.52);
  g.add(skyPanel);

  // Royal Crimson/Gold Throne
  const throne = new THREE.Group();
  throne.position.set(0, 0, -1.7);
  g.add(throne);
  addPart(throne, new THREE.BoxGeometry(2.0, 0.52, 1.3), tealMat, 1.03).position.y = 0.26;
  const back = addPart(throne, new THREE.CylinderGeometry(1.18, 1.18, 0.22, 22), tealMat, 1.03);
  back.rotation.x = Math.PI / 2;
  back.scale.set(1, 1, 1.35);
  back.position.set(0, 1.72, -0.55);
  const rim = addPart(throne, new THREE.TorusGeometry(1.22, 0.07, 10, 28), goldMat, 1.02);
  rim.scale.set(1, 1.35, 1);
  rim.position.set(0, 1.72, -0.44);

  return { group: g, throne };
}

export function createPoisonHook3D() {
  const g = new THREE.Group();
  const oakMat = toonMat(0x885030);
  const ironMat = toonMat(0x363A48);
  const greenDropMat = new THREE.MeshBasicMaterial({ color: 0x42FF7A });

  // Open barrel below
  const barrel = new THREE.Group();
  barrel.position.set(0, -1.2, 0);
  addPart(barrel, new THREE.CylinderGeometry(0.75, 0.75, 1.5, 20), oakMat, 1.04);
  const hoop = addPart(barrel, new THREE.TorusGeometry(0.76, 0.05, 8, 22), ironMat, 1.02);
  hoop.rotation.x = Math.PI / 2;
  hoop.position.y = 0.55;
  const wineTop = new THREE.Mesh(
    new THREE.CircleGeometry(0.70, 20),
    new THREE.MeshBasicMaterial({ color: 0x7A1634 })
  );
  wineTop.rotation.x = -Math.PI / 2;
  wineTop.position.y = 0.76;
  barrel.add(wineTop);
  g.add(barrel);

  // Glass vial pipette tip above
  const tip = addPart(g, new THREE.ConeGeometry(0.14, 0.55, 12), toonMat(0xB8E8FF), 1.04);
  tip.rotation.x = Math.PI;
  tip.position.set(0, 1.55, 0);

  // Glowing green poison drop
  const drop = new THREE.Mesh(new THREE.SphereGeometry(0.13, 14, 12), greenDropMat);
  drop.scale.set(0.85, 1.35, 0.85);
  g.add(drop);

  // Ripple ring on splash
  const ripple = new THREE.Mesh(
    new THREE.TorusGeometry(0.25, 0.03, 8, 24),
    greenDropMat
  );
  ripple.rotation.x = Math.PI / 2;
  ripple.position.y = -0.42;
  g.add(ripple);

  function animate(dropFrac) {
    if (dropFrac < 0.72) {
      const f = dropFrac / 0.72;
      drop.visible = true;
      drop.position.set(0, 1.25 - f * f * 1.65, 0);
      ripple.visible = false;
    } else {
      const r = (dropFrac - 0.72) / 0.28;
      drop.visible = false;
      ripple.visible = true;
      ripple.scale.setScalar(1.0 + r * 2.2);
    }
  }
  return { group: g, animate };
}

export function createBinaryCosmos3D() {
  const g = new THREE.Group();
  const earthMat = toonMat(0x2F85E6);
  const landMat = toonMat(0x47A858);
  const goldMat = toonMat(0xFFE054);

  const globe = new THREE.Group();
  addPart(globe, new THREE.SphereGeometry(1.35, 24, 20), earthMat, 1.03);
  const c1 = addPart(globe, new THREE.SphereGeometry(0.55, 12, 10), landMat, 1.0);
  c1.scale.set(1.3, 0.9, 0.45);
  c1.position.set(-0.4, 0.2, 1.15);
  const c2 = addPart(globe, new THREE.SphereGeometry(0.48, 12, 10), landMat, 1.0);
  c2.scale.set(1.1, 1.2, 0.45);
  c2.position.set(0.55, -0.25, 1.12);
  g.add(globe);

  // Orbiting glowing binary nodes (cubes & spheres for 1s and 0s!)
  const nodes = [];
  for (let i = 0; i < 24; i++) {
    const isOne = i % 2 === 0;
    const mesh = addPart(
      g,
      isOne ? new THREE.BoxGeometry(0.11, 0.24, 0.11) : new THREE.TorusGeometry(0.10, 0.035, 8, 14),
      new THREE.MeshBasicMaterial({ color: isOne ? 0x42FF96 : 0xFFE054 }),
      1.06
    );
    mesh.userData = { angle: (i / 24) * Math.PI * 2, radius: 1.9 + (i % 3) * 0.35, yOff: ((i % 5) - 2) * 0.45 };
    nodes.push(mesh);
  }

  function animate(t) {
    globe.rotation.y = t * 0.45;
    for (const n of nodes) {
      const a = n.userData.angle + t * 0.65;
      n.position.set(Math.cos(a) * n.userData.radius, n.userData.yOff + Math.sin(t * 2 + a) * 0.15, Math.sin(a) * n.userData.radius);
      n.rotation.y = a;
    }
  }
  return { group: g, animate };
}
