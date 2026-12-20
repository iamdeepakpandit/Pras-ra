import * as THREE from './vendor/three.module.js';

// Shared 3-step cel gradient map for stylized 3D toon rendering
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
  return new THREE.MeshToonMaterial({
    color,
    gradientMap: getToonGrad(),
    ...opts,
  });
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
    canvas: glCanvas,
    antialias: true,
    alpha: false,
    preserveDrawingBuffer: true,
    powerPreference: 'high-performance',
  });
  renderer.setSize(1080, 1920, false);
  renderer.setPixelRatio(1);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  return { renderer, glCanvas, ctx2d: canvas2d.getContext('2d') };
}

export function setupSceneLighting(bgColor = 0x161D42) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bgColor);

  const camera = new THREE.PerspectiveCamera(40, 1080 / 1920, 0.1, 250);

  // Cool sky/indigo bounce fill
  const hemi = new THREE.HemisphereLight(0x98B8FF, 0x26284F, 1.05);
  scene.add(hemi);

  // Warm 3200K key light
  const key = new THREE.DirectionalLight(0xFFF0D0, 1.55);
  key.position.set(4.5, 8.5, 6.5);
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.near = 1;
  key.shadow.camera.far = 35;
  key.shadow.camera.left = -7;
  key.shadow.camera.right = 7;
  key.shadow.camera.top = 7;
  key.shadow.camera.bottom = -7;
  key.shadow.bias = -0.001;
  scene.add(key);

  // Warm amber back-rim light (3200K separation)
  const rim = new THREE.DirectionalLight(0xFFB347, 0.85);
  rim.position.set(-4.5, 4.5, -5.5);
  scene.add(rim);

  return { scene, camera, hemi, key, rim };
}

function makeEyeUnit(scale = 1, skinColor = 0xE66A8B) {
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
    new THREE.MeshBasicMaterial({ color: 0x3D2318 })
  );
  iris.scale.set(1, 1, 0.45);
  iris.position.set(0, 0, 0.068 * scale);
  g.add(iris);

  const pupil = new THREE.Mesh(
    new THREE.SphereGeometry(0.032 * scale, 12, 10),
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

  // Upper eyelid dome (rotates down to blink or droop)
  const lid = new THREE.Mesh(
    new THREE.SphereGeometry(0.118 * scale, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.52),
    toonMat(skinColor)
  );
  lid.scale.set(1.03, 1.14, 0.76);
  lid.rotation.x = -0.65;
  g.add(lid);

  return { group: g, iris, pupil, lid };
}

function makeArm(upperLen, foreLen, skinMat, sleeveMat, cuffMat = null, scale = 1) {
  const shoulder = new THREE.Group();
  addPart(shoulder, new THREE.SphereGeometry(0.14 * scale, 14, 12), sleeveMat, 1.07);
  const upper = addPart(shoulder, new THREE.CapsuleGeometry(0.115 * scale, upperLen, 8, 14), sleeveMat, 1.07);
  upper.position.y = -upperLen * 0.5;

  const elbow = new THREE.Group();
  elbow.position.y = -upperLen;
  shoulder.add(elbow);

  const fore = addPart(elbow, new THREE.CapsuleGeometry(0.105 * scale, foreLen, 8, 14), sleeveMat, 1.07);
  fore.position.y = -foreLen * 0.5;

  if (cuffMat) {
    const cuff = addPart(elbow, new THREE.CylinderGeometry(0.135 * scale, 0.14 * scale, 0.12 * scale, 16), cuffMat, 1.06);
    cuff.position.y = -foreLen + 0.02 * scale;
  }

  const hand = new THREE.Group();
  hand.position.y = -foreLen - 0.06 * scale;
  elbow.add(hand);
  const palm = addPart(hand, new THREE.SphereGeometry(0.12 * scale, 14, 12), skinMat, 1.08);
  palm.scale.set(1.05, 1.1, 0.72);
  // Subtle sculpted fingers
  for (let i = -1.5; i <= 1.5; i += 1) {
    const f = addPart(hand, new THREE.CapsuleGeometry(0.025 * scale, 0.09 * scale, 5, 8), skinMat, 1.08);
    f.position.set(i * 0.042 * scale, -0.11 * scale, 0.01 * scale);
  }
  const thumb = addPart(hand, new THREE.CapsuleGeometry(0.027 * scale, 0.07 * scale, 5, 8), skinMat, 1.08);
  thumb.position.set(0.11 * scale, -0.02 * scale, 0.04 * scale);
  thumb.rotation.z = -0.65;

  return { shoulder, elbow, hand };
}

// ============================================================
// 1. THE KING — Sculpted 3D Rigged Character
// ============================================================
export function createKing3D() {
  const root = new THREE.Group();
  const skinMat = toonMat(0xE66A8B);
  const noseMat = toonMat(0xEC7898);
  const robeMat = toonMat(0x7353B4);
  const sashMat = toonMat(0xED4C7C);
  const goldMat = toonMat(0xF2C033);
  const whiteMat = toonMat(0xFAF6EB);
  const rubyMat = toonMat(0xE63858);
  const darkMat = new THREE.MeshBasicMaterial({ color: 0x151117 });

  const body = new THREE.Group();
  root.add(body);

  // Legs (seated bent forward)
  for (const side of [-1, 1]) {
    const leg = addPart(body, new THREE.CapsuleGeometry(0.19, 0.42, 8, 14), robeMat, 1.05);
    leg.position.set(side * 0.34, 0.34, 0.25);
    leg.rotation.x = Math.PI * 0.42;
    leg.rotation.z = side * -0.15;
    const shoe = addPart(body, new THREE.SphereGeometry(0.16, 12, 10), goldMat, 1.06);
    shoe.scale.set(0.95, 0.72, 1.45);
    shoe.position.set(side * 0.38, 0.14, 0.56);
  }

  // Round jolly belly torso
  const torso = new THREE.Group();
  torso.position.y = 0.48;
  body.add(torso);

  const belly = addPart(torso, new THREE.SphereGeometry(0.76, 24, 20), robeMat, 1.045);
  belly.scale.set(1.06, 1.12, 0.94);
  belly.position.y = 0.56;

  // Pink waist sash + center knot
  const sash = addPart(torso, new THREE.TorusGeometry(0.74, 0.13, 14, 28), sashMat, 1.05);
  sash.rotation.x = Math.PI / 2;
  sash.scale.set(1.04, 0.92, 1.15);
  sash.position.y = 0.26;

  const knot = addPart(torso, new THREE.SphereGeometry(0.15, 14, 12), sashMat, 1.06);
  knot.position.set(0, 0.26, 0.73);

  // Gold tunic buttons
  for (const by of [0.48, 0.72, 0.96, 1.16]) {
    const btn = addPart(torso, new THREE.SphereGeometry(0.068, 12, 10), goldMat, 1.07);
    btn.scale.set(1, 1, 0.55);
    btn.position.set(0, by, 0.72 - (by - 0.56) * 0.22);
  }

  // Pearl necklace (13 white pearls)
  for (let i = 0; i < 13; i++) {
    const ang = -Math.PI * 0.46 + (i / 12) * Math.PI * 0.92;
    const pearl = addPart(torso, new THREE.SphereGeometry(0.062, 10, 8), whiteMat, 1.08);
    pearl.position.set(Math.sin(ang) * 0.38, 1.16 - Math.cos(ang) * 0.26, 0.50 + Math.cos(ang) * 0.16);
  }

  // Gold collar
  const collar = addPart(torso, new THREE.TorusGeometry(0.32, 0.05, 10, 22), goldMat, 1.06);
  collar.rotation.x = Math.PI * 0.48;
  collar.position.set(0, 1.28, 0.05);

  // Arms
  const armL = makeArm(0.42, 0.38, skinMat, robeMat, goldMat, 1.05);
  armL.shoulder.position.set(-0.68, 1.12, 0.06);
  torso.add(armL.shoulder);

  const armR = makeArm(0.42, 0.38, skinMat, robeMat, goldMat, 1.05);
  armR.shoulder.position.set(0.68, 1.12, 0.06);
  torso.add(armR.shoulder);

  // Head Group
  const headGroup = new THREE.Group();
  headGroup.position.set(0, 1.32, 0.08);
  torso.add(headGroup);

  const head = addPart(headGroup, new THREE.SphereGeometry(0.43, 24, 20), skinMat, 1.05);
  head.scale.set(1.04, 1.14, 0.96);
  head.position.y = 0.42;

  // Double chin cushion
  const chin = addPart(headGroup, new THREE.SphereGeometry(0.28, 16, 12), skinMat, 1.05);
  chin.scale.set(1.25, 0.65, 0.9);
  chin.position.set(0, 0.12, 0.22);

  // Ears
  for (const s of [-1, 1]) {
    const ear = addPart(headGroup, new THREE.SphereGeometry(0.09, 12, 10), skinMat, 1.06);
    ear.scale.set(0.65, 1.15, 0.7);
    ear.position.set(s * 0.44, 0.42, -0.02);
  }

  // Big bulbous nose
  const nose = addPart(headGroup, new THREE.SphereGeometry(0.165, 18, 14), noseMat, 1.055);
  nose.scale.set(1.08, 0.92, 1.12);
  nose.position.set(0, 0.42, 0.45);

  // Eyes
  const eyeL = makeEyeUnit(1.05, 0xE66A8B);
  eyeL.group.position.set(-0.155, 0.56, 0.37);
  headGroup.add(eyeL.group);

  const eyeR = makeEyeUnit(1.05, 0xE66A8B);
  eyeR.group.position.set(0.155, 0.56, 0.37);
  headGroup.add(eyeR.group);

  // Thick black eyebrows
  const browL = addPart(headGroup, new THREE.CapsuleGeometry(0.034, 0.14, 6, 10), darkMat, 1.0);
  browL.rotation.z = Math.PI / 2 - 0.12;
  browL.position.set(-0.16, 0.77, 0.38);

  const browR = addPart(headGroup, new THREE.CapsuleGeometry(0.034, 0.14, 6, 10), darkMat, 1.0);
  browR.rotation.z = -Math.PI / 2 + 0.12;
  browR.position.set(0.16, 0.77, 0.38);

  // Curled Handlebar Mustache (TubeGeometry left & right)
  const mustGroup = new THREE.Group();
  mustGroup.position.set(0, 0.30, 0.42);
  headGroup.add(mustGroup);
  for (const s of [-1, 1]) {
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(0, 0.02, 0.04),
      new THREE.Vector3(s * 0.16, 0.0, 0.02),
      new THREE.Vector3(s * 0.34, -0.05, -0.02),
      new THREE.Vector3(s * 0.46, 0.07, -0.05),
    ]);
    const tube = new THREE.Mesh(new THREE.TubeGeometry(curve, 16, 0.058, 10, false), darkMat);
    mustGroup.add(tube);
  }

  // Mouth (dark cavity + tongue)
  const mouth = new THREE.Group();
  mouth.position.set(0, 0.18, 0.40);
  headGroup.add(mouth);
  const mouthCavity = new THREE.Mesh(
    new THREE.SphereGeometry(0.11, 14, 12),
    new THREE.MeshBasicMaterial({ color: 0x3D0F1E })
  );
  mouthCavity.scale.set(1.3, 0.35, 0.6);
  mouth.add(mouthCavity);

  // White Jeweled Turban + Gold Band + Ruby + Feather
  const turban = new THREE.Group();
  turban.position.set(0, 0.80, -0.02);
  headGroup.add(turban);

  const turbMain = addPart(turban, new THREE.SphereGeometry(0.45, 22, 16), whiteMat, 1.05);
  turbMain.scale.set(1.12, 0.68, 1.05);
  const turbBand = addPart(turban, new THREE.TorusGeometry(0.43, 0.045, 10, 26), goldMat, 1.05);
  turbBand.rotation.x = Math.PI * 0.56;
  turbBand.position.set(0, -0.09, 0.03);

  const brooch = addPart(turban, new THREE.CylinderGeometry(0.09, 0.09, 0.05, 16), goldMat, 1.07);
  brooch.rotation.x = Math.PI / 2;
  brooch.position.set(0, 0.05, 0.44);
  const ruby = addPart(turban, new THREE.SphereGeometry(0.06, 12, 10), rubyMat, 1.05);
  ruby.scale.set(1, 1, 0.6);
  ruby.position.set(0, 0.05, 0.46);

  const feather = addPart(turban, new THREE.CapsuleGeometry(0.06, 0.22, 6, 12), whiteMat, 1.06);
  feather.scale.set(1.1, 1.0, 0.35);
  feather.position.set(0, 0.32, 0.22);
  feather.rotation.x = -0.25;

  function pose(p = {}) {
    const t = p.t || 0;
    const mood = p.mood || 'neutral'; // neutral | bored | laugh | shock | yawn
    const talk = p.talk ? (0.45 + 0.55 * Math.abs(Math.sin(t * 14.0))) : 0;
    const blink = p.blink ? 1 : 0;

    // Breathing + laugh bounce
    const laughOsc = mood === 'laugh' ? Math.abs(Math.sin(t * 13.0)) : 0;
    torso.position.y = 0.48 + Math.sin(t * 2.5) * 0.015 + laughOsc * 0.07;
    torso.rotation.x = mood === 'bored' ? 0.12 : (mood === 'laugh' ? -0.12 - laughOsc * 0.08 : 0);
    headGroup.rotation.y = p.headYaw || 0;
    headGroup.rotation.x = (p.headPitch || 0) + (mood === 'laugh' ? -0.18 - laughOsc * 0.1 : 0);
    headGroup.rotation.z = mood === 'bored' ? -0.14 : 0;

    // Eyelids & pupils
    let lidRot = -0.95; // open
    let pupilScale = 1.0;
    if (blink) lidRot = 0.12;
    else if (mood === 'bored') lidRot = -0.35;
    else if (mood === 'laugh' || mood === 'yawn') lidRot = 0.08;
    else if (mood === 'shock') { lidRot = -1.25; pupilScale = 0.58; }

    eyeL.lid.rotation.x = lidRot;
    eyeR.lid.rotation.x = lidRot;
    eyeL.pupil.scale.set(pupilScale, pupilScale, 0.45);
    eyeR.pupil.scale.set(pupilScale, pupilScale, 0.45);

    // Eyebrows
    const browY = mood === 'shock' ? 0.84 : (mood === 'bored' ? 0.73 : 0.77);
    browL.position.y = browY;
    browR.position.y = browY;
    browL.rotation.z = mood === 'bored' ? Math.PI / 2 + 0.18 : (mood === 'shock' ? Math.PI / 2 - 0.25 : Math.PI / 2 - 0.12);
    browR.rotation.z = mood === 'bored' ? -Math.PI / 2 - 0.18 : (mood === 'shock' ? -Math.PI / 2 + 0.25 : -Math.PI / 2 + 0.12);

    // Mouth
    if (mood === 'laugh') {
      mouthCavity.scale.set(1.45, 0.95 + laughOsc * 0.35, 0.65);
    } else if (mood === 'yawn') {
      mouthCavity.scale.set(1.1, 1.35, 0.65);
    } else if (mood === 'shock') {
      mouthCavity.scale.set(0.85, 0.85, 0.65);
    } else if (talk > 0) {
      mouthCavity.scale.set(1.2, 0.25 + talk * 0.65, 0.6);
    } else {
      mouthCavity.scale.set(1.15, 0.14, 0.55);
    }

    // Arms (-X swings downward arm forward toward camera +Z; -Z on armL swings outward left; +Z on armR swings outward right)
    if (mood === 'bored') {
      // Right hand raised forward to rest under chin
      armR.shoulder.rotation.set(-1.15, -0.25, 0.25);
      armR.elbow.rotation.set(-1.35, 0, -0.35);
      armL.shoulder.rotation.set(-0.32, 0, -0.38);
      armL.elbow.rotation.set(-0.55, 0, 0);
    } else if (mood === 'shock') {
      armL.shoulder.rotation.set(-0.65, 0.2, -0.58);
      armL.elbow.rotation.set(-1.05, 0, -0.25);
      armR.shoulder.rotation.set(-1.15, -0.2, 0.22);
      armR.elbow.rotation.set(-1.42, 0, 0.35);
    } else if (mood === 'laugh') {
      armL.shoulder.rotation.set(-0.55, 0, -0.52 - laughOsc * 0.14);
      armL.elbow.rotation.set(-0.95, 0, -0.32);
      armR.shoulder.rotation.set(-0.55, 0, 0.52 + laughOsc * 0.14);
      armR.elbow.rotation.set(-0.95, 0, 0.32);
    } else if (mood === 'yawn') {
      armR.shoulder.rotation.set(-1.45, -0.35, 0.15);
      armR.elbow.rotation.set(-1.45, 0, -0.42);
      armL.shoulder.rotation.set(-0.25, 0, -0.45);
      armL.elbow.rotation.set(-0.45, 0, 0);
    } else {
      const spread = p.armSpread !== undefined ? p.armSpread : 1.05;
      armL.shoulder.rotation.set(p.armLX ?? -0.55, 0, -spread);
      armL.elbow.rotation.set(p.elbowLX ?? -0.35, 0, 0);
      armR.shoulder.rotation.set(p.armRX ?? -0.55, 0, spread);
      armR.elbow.rotation.set(p.elbowRX ?? -0.35, 0, 0);
    }
  }

  return { root, torso, headGroup, armL, armR, pose };
}

// ============================================================
// 2. THE OLD SAGE — Sculpted 3D Rigged Character
// ============================================================
export function createSage3D() {
  const root = new THREE.Group();
  const skinMat = toonMat(0xDF7B7A);
  const kurtaMat = toonMat(0xEFE5C2);
  const ropeMat = toonMat(0x9E7B4F);
  const dhotiMat = toonMat(0x6C90C4);
  const whiteHairMat = toonMat(0xF5F3EE);

  const pelvis = new THREE.Group();
  pelvis.position.y = 0.92;
  root.add(pelvis);

  // Articulated legs for real walking
  const legL = new THREE.Group();
  legL.position.set(-0.15, 0, 0);
  pelvis.add(legL);
  const shinL = addPart(legL, new THREE.CapsuleGeometry(0.11, 0.72, 6, 12), dhotiMat, 1.06);
  shinL.position.y = -0.42;
  const footL = addPart(legL, new THREE.SphereGeometry(0.095, 10, 8), skinMat, 1.07);
  footL.scale.set(0.9, 0.55, 1.6);
  footL.position.set(0, -0.84, 0.08);

  const legR = new THREE.Group();
  legR.position.set(0.15, 0, 0);
  pelvis.add(legR);
  const shinR = addPart(legR, new THREE.CapsuleGeometry(0.11, 0.72, 6, 12), dhotiMat, 1.06);
  shinR.position.y = -0.42;
  const footR = addPart(legR, new THREE.SphereGeometry(0.095, 10, 8), skinMat, 1.07);
  footR.scale.set(0.9, 0.55, 1.6);
  footR.position.set(0, -0.84, 0.08);

  // Kurta tunic torso
  const torso = new THREE.Group();
  pelvis.add(torso);
  const tunic = addPart(torso, new THREE.CylinderGeometry(0.24, 0.34, 0.95, 18), kurtaMat, 1.055);
  tunic.position.y = 0.45;
  const belt = addPart(torso, new THREE.TorusGeometry(0.27, 0.04, 8, 22), ropeMat, 1.06);
  belt.rotation.x = Math.PI / 2;
  belt.position.y = 0.35;

  const armL = makeArm(0.36, 0.34, skinMat, kurtaMat, null, 0.85);
  armL.shoulder.position.set(-0.30, 0.82, 0);
  torso.add(armL.shoulder);

  const armR = makeArm(0.36, 0.34, skinMat, kurtaMat, null, 0.85);
  armR.shoulder.position.set(0.30, 0.82, 0);
  torso.add(armR.shoulder);

  // Hand-held white paper prop attached optionally to right hand
  const handPaper = addPart(armR.hand, new THREE.BoxGeometry(0.34, 0.014, 0.44), toonMat(0xFAF8F2), 1.04);
  handPaper.position.set(0, -0.06, 0.24);
  handPaper.visible = false;

  // Head
  const headGroup = new THREE.Group();
  headGroup.position.set(0, 0.96, 0.02);
  torso.add(headGroup);

  const head = addPart(headGroup, new THREE.SphereGeometry(0.29, 20, 18), skinMat, 1.055);
  head.scale.set(0.92, 1.18, 0.96);
  head.position.y = 0.32;

  for (const s of [-1, 1]) {
    const ear = addPart(headGroup, new THREE.SphereGeometry(0.075, 10, 8), skinMat, 1.06);
    ear.scale.set(0.55, 1.2, 0.7);
    ear.position.set(s * 0.28, 0.31, -0.02);
    // White side hair tuft
    const tuft = addPart(headGroup, new THREE.SphereGeometry(0.08, 10, 8), whiteHairMat, 1.06);
    tuft.scale.set(0.65, 1.1, 1.1);
    tuft.position.set(s * 0.26, 0.40, -0.05);
  }

  // Nose & Pointed White Beard
  const nose = addPart(headGroup, new THREE.CapsuleGeometry(0.045, 0.09, 6, 8), skinMat, 1.06);
  nose.position.set(0, 0.30, 0.27);
  nose.rotation.x = 0.25;

  const beard = addPart(headGroup, new THREE.SphereGeometry(0.11, 14, 12), whiteHairMat, 1.06);
  beard.scale.set(0.88, 1.45, 0.72);
  beard.position.set(0, 0.04, 0.20);

  const eyeL = makeEyeUnit(0.78, 0xDF7B7A);
  eyeL.group.position.set(-0.10, 0.39, 0.23);
  headGroup.add(eyeL.group);
  const eyeR = makeEyeUnit(0.78, 0xDF7B7A);
  eyeR.group.position.set(0.10, 0.39, 0.23);
  headGroup.add(eyeR.group);

  // White eyebrows & mustache
  for (const s of [-1, 1]) {
    const eb = addPart(headGroup, new THREE.CapsuleGeometry(0.022, 0.09, 5, 8), whiteHairMat, 1.06);
    eb.rotation.z = Math.PI / 2;
    eb.position.set(s * 0.10, 0.48, 0.25);

    const mb = addPart(headGroup, new THREE.CapsuleGeometry(0.02, 0.08, 5, 8), whiteHairMat, 1.06);
    mb.rotation.z = s * -1.25;
    mb.position.set(s * 0.06, 0.21, 0.27);
  }

  const mouth = new THREE.Mesh(
    new THREE.SphereGeometry(0.055, 10, 8),
    new THREE.MeshBasicMaterial({ color: 0x4A1824 })
  );
  mouth.scale.set(1.2, 0.2, 0.6);
  mouth.position.set(0, 0.15, 0.25);
  headGroup.add(mouth);

  function pose(p = {}) {
    const t = p.t || 0;
    const walk = p.walkSpeed || 0;
    const stride = walk > 0 ? Math.sin(t * 7.5) * 0.48 * walk : 0;
    legL.rotation.x = stride;
    legR.rotation.x = -stride;
    pelvis.position.y = 0.92 + Math.abs(stride) * 0.08;

    headGroup.rotation.y = p.headYaw || 0;
    headGroup.rotation.x = p.headPitch || 0;

    const blink = p.blink ? 1 : 0;
    eyeL.lid.rotation.x = blink ? 0.12 : -0.42;
    eyeR.lid.rotation.x = blink ? 0.12 : -0.42;

    const talk = p.talk ? (0.35 + 0.65 * Math.abs(Math.sin(t * 14.0))) : 0;
    mouth.scale.set(1.15, 0.14 + talk * 0.52, 0.6);

    handPaper.visible = !!p.holdPaper;
    if (p.holdPaper) {
      armR.shoulder.rotation.set(-0.85, -0.1, 0.16);
      armR.elbow.rotation.set(-0.45, 0, 0);
      armL.shoulder.rotation.set(stride * 0.5, 0, -0.18);
      armL.elbow.rotation.set(-0.25, 0, 0);
    } else {
      armL.shoulder.rotation.set(p.armLX ?? (stride * 0.65), 0, -(p.armSpread ?? 0.18));
      armL.elbow.rotation.set(p.elbowLX ?? -0.35, 0, 0);
      armR.shoulder.rotation.set(p.armRX ?? (-stride * 0.65), 0, (p.armSpread ?? 0.18));
      armR.elbow.rotation.set(p.elbowRX ?? -0.35, 0, 0);
    }
  }

  return { root, pelvis, torso, headGroup, armL, armR, handPaper, pose };
}

// ============================================================
// 3. THE TREASURER — Tall Lanky Green-Robed Courtier
// ============================================================
export function createTreasurer3D() {
  const root = new THREE.Group();
  const baseSkin = new THREE.Color(0xE66C85);
  const paleSkin = new THREE.Color(0xF7F5EE);
  const skinMat = toonMat(0xE66C85);
  const greenMat = toonMat(0x0D8E52);
  const goldMat = toonMat(0xF2C033);
  const darkMat = new THREE.MeshBasicMaterial({ color: 0x161218 });

  const body = new THREE.Group();
  root.add(body);

  const tunic = addPart(body, new THREE.CylinderGeometry(0.24, 0.34, 1.35, 18), greenMat, 1.055);
  tunic.position.y = 0.72;
  const sash = addPart(body, new THREE.CylinderGeometry(0.28, 0.29, 0.22, 18), goldMat, 1.055);
  sash.position.y = 0.56;

  for (const by of [0.76, 0.94, 1.12, 1.28]) {
    const b = addPart(body, new THREE.SphereGeometry(0.04, 10, 8), goldMat, 1.06);
    b.position.set(0, by, 0.26);
  }

  const armL = makeArm(0.40, 0.38, skinMat, greenMat, null, 0.82);
  armL.shoulder.position.set(-0.29, 1.32, 0);
  body.add(armL.shoulder);

  const armR = makeArm(0.40, 0.38, skinMat, greenMat, null, 0.82);
  armR.shoulder.position.set(0.29, 1.32, 0);
  body.add(armR.shoulder);

  const headGroup = new THREE.Group();
  headGroup.position.set(0, 1.44, 0.02);
  body.add(headGroup);

  const neck = addPart(headGroup, new THREE.CylinderGeometry(0.085, 0.10, 0.18, 12), skinMat, 1.06);
  neck.position.y = 0.08;

  const head = addPart(headGroup, new THREE.SphereGeometry(0.28, 20, 18), skinMat, 1.055);
  head.scale.set(0.84, 1.32, 0.92);
  head.position.y = 0.42;

  for (const s of [-1, 1]) {
    const ear = addPart(headGroup, new THREE.SphereGeometry(0.07, 10, 8), skinMat, 1.06);
    ear.scale.set(0.55, 1.15, 0.7);
    ear.position.set(s * 0.25, 0.42, -0.02);
  }

  // Long pointed nose
  const nose = addPart(headGroup, new THREE.ConeGeometry(0.06, 0.24, 12), skinMat, 1.06);
  nose.rotation.x = Math.PI * 0.62;
  nose.position.set(0, 0.38, 0.28);

  const eyeL = makeEyeUnit(0.88, 0xE66C85);
  eyeL.group.position.set(-0.095, 0.50, 0.22);
  headGroup.add(eyeL.group);
  const eyeR = makeEyeUnit(0.88, 0xE66C85);
  eyeR.group.position.set(0.095, 0.50, 0.22);
  headGroup.add(eyeR.group);

  const browL = addPart(headGroup, new THREE.CapsuleGeometry(0.02, 0.11, 5, 8), darkMat, 1.0);
  browL.position.set(-0.10, 0.60, 0.24);
  const browR = addPart(headGroup, new THREE.CapsuleGeometry(0.02, 0.11, 5, 8), darkMat, 1.0);
  browR.position.set(0.10, 0.60, 0.24);

  // Thin drooping mustache
  for (const s of [-1, 1]) {
    const m = addPart(headGroup, new THREE.CapsuleGeometry(0.018, 0.10, 5, 8), darkMat, 1.0);
    m.rotation.z = s * 0.45;
    m.position.set(s * 0.07, 0.25, 0.24);
  }

  const mouth = new THREE.Mesh(
    new THREE.SphereGeometry(0.06, 10, 8),
    new THREE.MeshBasicMaterial({ color: 0x3A101D })
  );
  mouth.scale.set(1.2, 0.25, 0.6);
  mouth.position.set(0, 0.20, 0.23);
  headGroup.add(mouth);

  // Tall Green Turban with Gold Crest
  const turban = addPart(headGroup, new THREE.CylinderGeometry(0.24, 0.27, 0.38, 18), greenMat, 1.055);
  turban.position.y = 0.78;
  const turbTop = addPart(headGroup, new THREE.SphereGeometry(0.24, 16, 12), greenMat, 1.055);
  turbTop.scale.set(1, 0.55, 1);
  turbTop.position.y = 0.96;
  const crest = addPart(headGroup, new THREE.SphereGeometry(0.055, 10, 8), goldMat, 1.06);
  crest.scale.set(1, 1.2, 0.5);
  crest.position.set(0, 0.80, 0.26);

  function pose(p = {}) {
    const t = p.t || 0;
    const pale = p.pale || 0;
    skinMat.color.copy(baseSkin).lerp(paleSkin, pale);

    const laughOsc = p.laugh ? Math.abs(Math.sin(t * 14.0)) : 0;
    body.position.y = laughOsc * 0.05;
    const tremble = p.tremble ? Math.sin(t * 60.0) * 0.025 : 0;
    headGroup.position.x = tremble;
    headGroup.rotation.y = p.headYaw || 0;
    headGroup.rotation.x = p.headPitch || (p.laugh ? -0.15 : 0);

    let lidRot = p.laugh ? 0.08 : (p.shock ? -1.25 : -0.92);
    if (p.blink) lidRot = 0.12;
    eyeL.lid.rotation.x = lidRot;
    eyeR.lid.rotation.x = lidRot;

    const pScale = p.shock ? 0.55 : 1.0;
    eyeL.pupil.scale.set(pScale, pScale, 0.45);
    eyeR.pupil.scale.set(pScale, pScale, 0.45);

    browL.rotation.z = p.shock || p.worried ? Math.PI / 2 + 0.35 : Math.PI / 2 - 0.1;
    browR.rotation.z = p.shock || p.worried ? -Math.PI / 2 - 0.35 : -Math.PI / 2 + 0.1;

    if (p.laugh) {
      mouth.scale.set(1.3, 0.9, 0.6);
      armR.shoulder.rotation.set(-1.25, -0.35, 0.25);
      armR.elbow.rotation.set(-1.15, 0, -0.3);
      armL.shoulder.rotation.set(-0.2, 0, -0.22);
      armL.elbow.rotation.set(-0.3, 0, 0);
    } else if (p.shock) {
      mouth.scale.set(1.1, 1.05, 0.65);
      armL.shoulder.rotation.set(-0.6, 0, -0.40);
      armL.elbow.rotation.set(-0.85, 0, 0);
      armR.shoulder.rotation.set(-0.6, 0, 0.40);
      armR.elbow.rotation.set(-0.85, 0, 0);
    } else if (p.scribble) {
      mouth.scale.set(1.0, 0.25, 0.6);
      const scr = Math.sin(t * 28) * 0.14;
      armR.shoulder.rotation.set(-0.85, 0.2, 0.18);
      armR.elbow.rotation.set(-0.75 + scr, 0, -0.25);
      armL.shoulder.rotation.set(-0.75, -0.15, -0.22);
      armL.elbow.rotation.set(-0.65, 0, 0.2);
    } else {
      mouth.scale.set(1.0, 0.2, 0.6);
      armL.shoulder.rotation.set(-0.15, 0, -0.18);
      armL.elbow.rotation.set(-0.35, 0, 0);
      armR.shoulder.rotation.set(-0.15, 0, 0.18);
      armR.elbow.rotation.set(-0.35, 0, 0);
    }
  }

  return { root, body, headGroup, armL, armR, pose };
}

// ============================================================
// 4. ROYAL THRONE HALL & TABLE ENVIRONMENT
// ============================================================
export function createPalaceHall3D() {
  const g = new THREE.Group();
  const floorMat = toonMat(0x5B2839);
  const rugMat = toonMat(0x9E273A);
  const rugTrimMat = toonMat(0xE8B432);
  const wallMat = toonMat(0x1D2856);
  const tealMat = toonMat(0x126E7B);
  const goldMat = toonMat(0xF2C033);
  const woodMat = toonMat(0x5A323B);

  // Palace floor + crimson royal carpet
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(24, 24), floorMat);
  floor.rotation.x = -Math.PI / 2;
  floor.receiveShadow = true;
  g.add(floor);

  const rug = new THREE.Mesh(new THREE.BoxGeometry(5.8, 0.02, 8.5), rugMat);
  rug.position.set(0, 0.01, 0.4);
  rug.receiveShadow = true;
  g.add(rug);

  const rugTrim = new THREE.Mesh(new THREE.BoxGeometry(6.1, 0.015, 8.8), rugTrimMat);
  rugTrim.position.set(0, 0.005, 0.4);
  g.add(rugTrim);

  // Back & side indigo stone walls
  const backWall = new THREE.Mesh(new THREE.BoxGeometry(20, 11, 0.5), wallMat);
  backWall.position.set(0, 5.5, -5.8);
  backWall.receiveShadow = true;
  g.add(backWall);

  // Sunlit courtyard archway opening on back-right (for Sage entrance & exit!)
  const skyPanel = new THREE.Mesh(
    new THREE.PlaneGeometry(3.2, 4.4),
    new THREE.MeshBasicMaterial({ color: 0x72ADE8 })
  );
  skyPanel.position.set(1.6, 2.2, -5.52);
  g.add(skyPanel);
  const courtyardSand = new THREE.Mesh(
    new THREE.PlaneGeometry(3.2, 1.3),
    new THREE.MeshBasicMaterial({ color: 0xC9A88C })
  );
  courtyardSand.position.set(1.6, 0.65, -5.50);
  g.add(courtyardSand);
  // Courtyard tree foliage + trunk
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.11, 0.14, 1.6, 8), new THREE.MeshBasicMaterial({ color: 0x523728 }));
  trunk.position.set(2.1, 1.4, -5.45);
  g.add(trunk);
  const foliage = new THREE.Mesh(new THREE.SphereGeometry(0.68, 12, 10), new THREE.MeshBasicMaterial({ color: 0x3D7A3C }));
  foliage.scale.set(1.25, 0.9, 0.5);
  foliage.position.set(2.0, 2.5, -5.42);
  g.add(foliage);

  // Stone pillars flanking hall
  for (const px of [-3.4, 3.4]) {
    const col = addPart(g, new THREE.CylinderGeometry(0.28, 0.32, 6.5, 14), toonMat(0x28366B), 1.03);
    col.position.set(px, 3.25, -3.2);
  }

  // Ornate Teal & Gold Scalloped Royal Throne
  const throne = new THREE.Group();
  throne.position.set(0, 0, -1.6);
  g.add(throne);

  const seatBase = addPart(throne, new THREE.BoxGeometry(2.1, 0.55, 1.4), tealMat, 1.03);
  seatBase.position.y = 0.275;
  const cushion = addPart(throne, new THREE.BoxGeometry(1.75, 0.16, 1.15), rugMat, 1.03);
  cushion.position.set(0, 0.62, 0.05);

  const throneBack = addPart(throne, new THREE.CylinderGeometry(1.25, 1.25, 0.24, 24), tealMat, 1.03);
  throneBack.rotation.x = Math.PI / 2;
  throneBack.scale.set(1.0, 1.0, 1.38);
  throneBack.position.set(0, 1.75, -0.58);

  const goldArch = addPart(throne, new THREE.TorusGeometry(1.28, 0.075, 10, 32), goldMat, 1.02);
  goldArch.scale.set(1.0, 1.38, 1.0);
  goldArch.position.set(0, 1.75, -0.46);

  // Sun-wheel emblem on throne back
  const sunRing = addPart(throne, new THREE.TorusGeometry(0.28, 0.035, 8, 22), goldMat, 1.02);
  sunRing.position.set(0, 2.65, -0.42);
  for (let a = 0; a < 8; a++) {
    const spoke = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.52, 0.04), goldMat);
    spoke.rotation.z = (a * Math.PI) / 4;
    spoke.position.set(0, 2.65, -0.42);
    throne.add(spoke);
  }

  for (const s of [-1, 1]) {
    const arm = addPart(throne, new THREE.BoxGeometry(0.26, 0.68, 1.35), tealMat, 1.03);
    arm.position.set(s * 0.98, 0.85, 0.02);
  }

  // Royal Wooden Table in foreground
  const table = new THREE.Group();
  table.position.set(0, 0, 1.55);
  g.add(table);

  const tableTop = addPart(table, new THREE.BoxGeometry(3.2, 0.14, 1.75), woodMat, 1.025);
  tableTop.position.y = 1.05;
  for (const [lx, lz] of [[-1.35, -0.68], [1.35, -0.68], [-1.35, 0.68], [1.35, 0.68]]) {
    const leg = addPart(table, new THREE.BoxGeometry(0.14, 1.05, 0.14), woodMat, 1.03);
    leg.position.set(lx, 0.525, lz);
  }

  // Brass standing lamp on left side
  const lampGroup = new THREE.Group();
  lampGroup.position.set(-2.35, 0, -2.1);
  g.add(lampGroup);
  addPart(lampGroup, new THREE.CylinderGeometry(0.18, 0.28, 0.12, 14), goldMat, 1.04).position.y = 0.06;
  addPart(lampGroup, new THREE.CylinderGeometry(0.05, 0.07, 1.8, 10), goldMat, 1.04).position.y = 0.95;
  addPart(lampGroup, new THREE.CylinderGeometry(0.24, 0.12, 0.14, 14), goldMat, 1.04).position.y = 1.88;
  const flame = new THREE.Mesh(
    new THREE.ConeGeometry(0.08, 0.24, 10),
    new THREE.MeshBasicMaterial({ color: 0xFFE36B })
  );
  flame.position.y = 2.08;
  lampGroup.add(flame);

  return { group: g, throne, table, flame };
}

// ============================================================
// 5. ARTICULATED 3D FOLDING PAPER RIG
// ============================================================
export function createFoldingPaper3D() {
  const g = new THREE.Group();
  const paperMat = toonMat(0xFAF8F2);
  const edgeMat = toonMat(0xD3D1DC);

  const baseHalf = addPart(g, new THREE.BoxGeometry(0.55, 0.02, 0.82), paperMat, 1.03);
  baseHalf.position.set(0.275, 0.01, 0);

  const hinge = new THREE.Group();
  hinge.position.set(0, 0.02, 0);
  g.add(hinge);
  const flapHalf = addPart(hinge, new THREE.BoxGeometry(0.55, 0.02, 0.82), paperMat, 1.03);
  flapHalf.position.set(-0.275, -0.01, 0);

  // Stack block (grows vertically for Fold 3 -> 7 -> 14 -> 20!)
  const stackBlock = addPart(g, new THREE.BoxGeometry(0.75, 1.0, 0.95), edgeMat, 1.03);
  stackBlock.visible = false;

  function setFold(foldFrac, thickness = 0.02, scale = 1.0) {
    g.scale.setScalar(scale);
    hinge.visible = true;
    baseHalf.visible = true;
    stackBlock.visible = false;
    baseHalf.scale.y = thickness / 0.02;
    baseHalf.position.y = thickness * 0.5;
    hinge.position.y = thickness;
    flapHalf.scale.y = thickness / 0.02;
    hinge.rotation.z = -foldFrac * Math.PI;
  }

  function setStack(height, width = 0.75, depth = 0.95) {
    hinge.visible = false;
    baseHalf.visible = false;
    stackBlock.visible = true;
    stackBlock.scale.set(width / 0.75, height, depth / 0.95);
    stackBlock.position.y = height * 0.5;
  }

  return { group: g, setFold, setStack };
}

// ============================================================
// 6. COURT JESTER & TREASURE PROPS (Goblets, Coins, Rubies)
// ============================================================
export function createJester3D() {
  const g = new THREE.Group();
  const redMat = toonMat(0xE03E4F);
  const tealMat = toonMat(0x28A0C0);
  const goldMat = toonMat(0xF2C033);
  const skinMat = toonMat(0xEB9890);

  const torso = addPart(g, new THREE.CylinderGeometry(0.14, 0.19, 0.55, 12), redMat, 1.06);
  torso.position.y = 0.72;
  for (const s of [-1, 1]) {
    const leg = addPart(g, new THREE.CapsuleGeometry(0.06, 0.35, 6, 8), tealMat, 1.06);
    leg.position.set(s * 0.09, 0.28, 0);
  }
  const head = addPart(g, new THREE.SphereGeometry(0.16, 14, 12), skinMat, 1.06);
  head.position.y = 1.15;
  for (const s of [-1, 0, 1]) {
    const horn = addPart(g, new THREE.ConeGeometry(0.06, 0.22, 8), s === 0 ? goldMat : tealMat, 1.06);
    horn.position.set(s * 0.14, 1.35, 0);
    horn.rotation.z = s * -0.45;
  }
  const armL = addPart(g, new THREE.CapsuleGeometry(0.045, 0.32, 5, 8), tealMat, 1.06);
  armL.position.set(-0.24, 0.90, 0.08);
  armL.rotation.z = 0.75;
  const armR = addPart(g, new THREE.CapsuleGeometry(0.045, 0.32, 5, 8), redMat, 1.06);
  armR.position.set(0.24, 0.90, 0.08);
  armR.rotation.z = -0.75;

  const balls = [];
  const ballColors = [0xFF4B5C, 0xFFE054, 0x38B6FF];
  for (let i = 0; i < 3; i++) {
    const b = addPart(g, new THREE.SphereGeometry(0.065, 10, 8), toonMat(ballColors[i]), 1.08);
    balls.push(b);
  }

  function animate(t) {
    g.position.y = Math.abs(Math.sin(t * 6.0)) * 0.06;
    for (let i = 0; i < 3; i++) {
      const ph = t * 5.4 + (i * Math.PI * 2) / 3;
      balls[i].position.set(Math.sin(ph) * 0.35, 1.48 + Math.abs(Math.cos(ph)) * 0.55, 0.12);
    }
  }
  return { group: g, animate };
}

export function createTreasureProps3D() {
  const g = new THREE.Group();
  const goldMat = toonMat(0xF5C335);
  const rubyMat = toonMat(0xE82848);

  // Gold coin stacks & goblets on the royal wooden table (y = 1.12)
  for (const [cx, cz, count] of [[-0.95, 1.75, 5], [-0.72, 1.92, 3], [0.85, 1.65, 6], [1.05, 1.88, 4]]) {
    for (let k = 0; k < count; k++) {
      const coin = addPart(g, new THREE.CylinderGeometry(0.085, 0.085, 0.028, 14), goldMat, 1.06);
      coin.position.set(cx, 1.135 + k * 0.03, cz);
    }
  }
  for (const [gx, gz, tilted] of [[-1.12, 1.42, false], [0.68, 1.95, true], [1.18, 1.38, false]]) {
    const gob = new THREE.Group();
    gob.position.set(gx, tilted ? 1.21 : 1.12, gz);
    if (tilted) gob.rotation.z = Math.PI * 0.48;
    addPart(gob, new THREE.CylinderGeometry(0.11, 0.05, 0.14, 14), goldMat, 1.05).position.y = 0.24;
    addPart(gob, new THREE.CylinderGeometry(0.028, 0.028, 0.16, 10), goldMat, 1.05).position.y = 0.12;
    addPart(gob, new THREE.CylinderGeometry(0.08, 0.09, 0.03, 12), goldMat, 1.05).position.y = 0.015;
    g.add(gob);
  }
  // Sparkling ruby pile
  for (let i = 0; i < 11; i++) {
    const rx = -0.35 + ((i * 37) % 10) * 0.055;
    const rz = 1.62 + ((i * 53) % 7) * 0.05;
    const ry = 1.15 + (i % 3) * 0.035;
    const gem = addPart(g, new THREE.OctahedronGeometry(0.065, 0), rubyMat, 1.07);
    gem.position.set(rx, ry, rz);
    gem.rotation.set(i * 0.5, i * 0.9, 0.3);
  }
  return g;
}

// ============================================================
// 7. ROOF BURST, EVEREST, COSMOS & STUDY DESK 3D SETS
// ============================================================
export function createRoofBurst3D() {
  const g = new THREE.Group();
  const stoneMat = toonMat(0xD8A878);
  const tileMat = toonMat(0xBD4D3B);
  const dustMat = toonMat(0xEDE6D8);

  // Shattered roof dome ring & flying terracotta tiles
  const dome = addPart(g, new THREE.SphereGeometry(2.0, 18, 12, 0, Math.PI * 2, 0, Math.PI * 0.45), stoneMat, 1.03);
  dome.position.set(0, 6.2, -0.5);

  const shards = [];
  for (let i = 0; i < 16; i++) {
    const ang = (i / 16) * Math.PI * 2;
    const shard = addPart(g, new THREE.BoxGeometry(0.32, 0.10, 0.24), i % 2 ? tileMat : stoneMat, 1.05);
    shard.userData = { ang, speed: 1.5 + (i % 4) * 0.6, baseY: 5.5 + (i % 3) * 0.4 };
    shards.push(shard);
  }
  const clouds = [];
  for (let i = 0; i < 10; i++) {
    const ang = (i / 10) * Math.PI * 2;
    const puff = addPart(g, new THREE.SphereGeometry(0.42 + (i % 3) * 0.14, 12, 10), dustMat, 1.04);
    puff.userData = { ang, speed: 0.9 + (i % 3) * 0.4, baseY: 5.0 + (i % 2) * 0.5 };
    clouds.push(puff);
  }

  function animate(blastProg) {
    dome.position.y = 6.2 + blastProg * 1.45;
    dome.rotation.z = blastProg * 0.12;
    for (const s of shards) {
      const r = 0.9 + blastProg * s.userData.speed * 1.8;
      s.position.set(Math.cos(s.userData.ang) * r, s.userData.baseY + blastProg * 2.2, Math.sin(s.userData.ang) * r);
      s.rotation.set(blastProg * 3.5, blastProg * 2.1, s.userData.ang);
    }
    for (const c of clouds) {
      const r = 0.8 + blastProg * c.userData.speed * 1.6;
      c.position.set(Math.cos(c.userData.ang) * r, c.userData.baseY + blastProg * 1.1, Math.sin(c.userData.ang) * r);
      c.scale.setScalar(0.5 + blastProg * 0.9);
    }
  }
  return { group: g, animate };
}

export function createEverest3D() {
  const g = new THREE.Group();
  const rockMat = toonMat(0x465E96);
  const snowMat = toonMat(0xF4F7FC);
  const cloudMat = toonMat(0xFFFFFF);
  const paperMat = toonMat(0xFAF8F2);

  // Main Mount Everest Cone + snow cap
  const peak = addPart(g, new THREE.ConeGeometry(2.6, 5.2, 7), rockMat, 1.03);
  peak.position.set(-0.95, 2.6, -1.0);
  const cap = addPart(g, new THREE.ConeGeometry(1.12, 2.25, 7), snowMat, 1.03);
  cap.position.set(-0.95, 4.1, -1.0);

  // Flanking Himalayan peaks
  const p2 = addPart(g, new THREE.ConeGeometry(2.0, 3.6, 6), toonMat(0x374B7D), 1.03);
  p2.position.set(1.8, 1.8, -2.5);
  const p3 = addPart(g, new THREE.ConeGeometry(1.8, 3.2, 6), toonMat(0x374B7D), 1.03);
  p3.position.set(-2.5, 1.6, -2.4);

  // Towering 3D folded paper column rising straight past Everest
  const pillar = addPart(g, new THREE.BoxGeometry(0.85, 14.0, 0.85), paperMat, 1.03);
  pillar.position.set(1.15, 7.0, 0.2);

  const clouds = [];
  for (const [cx, cy, cz, cs] of [[-1.9, 3.2, 0.4, 0.9], [1.6, 2.7, 1.1, 1.0], [-0.4, 5.7, -0.6, 0.8]]) {
    const cg = new THREE.Group();
    cg.position.set(cx, cy, cz);
    cg.scale.setScalar(cs);
    addPart(cg, new THREE.SphereGeometry(0.45, 12, 10), cloudMat, 1.04);
    addPart(cg, new THREE.SphereGeometry(0.36, 10, 8), cloudMat, 1.04).position.set(-0.35, -0.06, 0);
    addPart(cg, new THREE.SphereGeometry(0.38, 10, 8), cloudMat, 1.04).position.set(0.35, -0.05, 0);
    g.add(cg);
    clouds.push({ cg, baseX: cx });
  }

  function animate(t, riseFrac) {
    pillar.position.y = -3.5 + riseFrac * 10.5;
    for (let i = 0; i < clouds.length; i++) {
      clouds[i].cg.position.x = clouds[i].baseX + Math.sin(t * 0.9 + i) * 0.25;
    }
  }
  return { group: g, animate };
}

export function createCosmos3D() {
  const g = new THREE.Group();
  const earthMat = toonMat(0x3285E6);
  const landMat = toonMat(0x49A858);
  const moonMat = toonMat(0xF6EED0);
  const craterMat = toonMat(0xDBD0A8);
  const paperMat = toonMat(0xFAF8F2);
  const cloudMat = toonMat(0xFFFFFF);

  // Curved Earth Sphere at y = -4.2
  const earth = addPart(g, new THREE.SphereGeometry(4.4, 28, 22), earthMat, 1.02);
  earth.position.set(0, -4.4, 0);
  const cont1 = addPart(g, new THREE.SphereGeometry(1.4, 14, 12), landMat, 1.0);
  cont1.scale.set(1.5, 0.35, 1.1);
  cont1.position.set(-0.8, -0.18, 0.9);
  const cont2 = addPart(g, new THREE.SphereGeometry(1.1, 14, 12), landMat, 1.0);
  cont2.scale.set(1.3, 0.35, 1.0);
  cont2.position.set(1.1, -0.35, 1.2);

  // Starfield spheres
  for (let i = 0; i < 85; i++) {
    const st = new THREE.Mesh(
      new THREE.SphereGeometry(0.035 + (i % 3) * 0.02, 6, 6),
      new THREE.MeshBasicMaterial({ color: 0xFFF8D6 })
    );
    st.position.set(
      Math.sin(i * 19.7) * 6.5,
      1.5 + ((i * 1.37) % 16),
      -3.5 - (i % 5) * 0.8
    );
    g.add(st);
  }

  // Orbiting Clouds at y = 1.6..3.8
  for (const [cx, cy, cz] of [[-1.4, 2.0, 1.0], [1.4, 2.8, 0.8], [-1.1, 4.6, 0.5]]) {
    const cg = new THREE.Group();
    cg.position.set(cx, cy, cz);
    addPart(cg, new THREE.SphereGeometry(0.42, 10, 8), cloudMat, 1.04);
    addPart(cg, new THREE.SphereGeometry(0.32, 10, 8), cloudMat, 1.04).position.set(0.32, -0.05, 0);
    g.add(cg);
  }

  // Glowing Paper Bridge from Earth (y = 0) up to Moon (y = 14.2)
  const bridge = addPart(g, new THREE.BoxGeometry(0.55, 14.5, 0.55), paperMat, 1.03);
  bridge.position.set(0, 7.0, 0);

  // Full Moon at y = 15.2
  const moon = addPart(g, new THREE.SphereGeometry(1.45, 24, 20), moonMat, 1.03);
  moon.position.set(0, 15.2, 0);
  for (const [mx, my, mz, mr] of [[-0.45, 15.5, 1.32, 0.25], [0.5, 15.0, 1.32, 0.19], [-0.1, 14.7, 1.38, 0.28]]) {
    const cr = addPart(g, new THREE.SphereGeometry(mr, 12, 10), craterMat, 1.0);
    cr.scale.set(1, 1, 0.35);
    cr.position.set(mx, my, mz);
  }

  function animate(riseFrac) {
    bridge.scale.y = Math.max(0.05, riseFrac);
    bridge.position.y = (14.2 * bridge.scale.y) * 0.5;
  }
  return { group: g, animate };
}

export function createStudyDesk3D() {
  const g = new THREE.Group();
  const woodMat = toonMat(0x5B333C);
  const wallMat = toonMat(0x1C213D);
  const brassMat = toonMat(0xDDA93E);
  const scrollMat = toonMat(0xF4EAD2);

  const desk = new THREE.Mesh(new THREE.BoxGeometry(10, 0.4, 8), woodMat);
  desk.position.set(0, 0, 0);
  desk.receiveShadow = true;
  g.add(desk);

  const wall = new THREE.Mesh(new THREE.BoxGeometry(12, 8, 0.4), wallMat);
  wall.position.set(0, 4, -3.2);
  g.add(wall);

  // Sculpted Brass Diya Oil Lamp on upper-left
  const lamp = new THREE.Group();
  lamp.position.set(-1.1, 0.2, -1.1);
  g.add(lamp);
  addPart(lamp, new THREE.CylinderGeometry(0.32, 0.42, 0.08, 16), brassMat, 1.04).position.y = 0.04;
  addPart(lamp, new THREE.CylinderGeometry(0.08, 0.11, 0.72, 12), brassMat, 1.04).position.y = 0.44;
  addPart(lamp, new THREE.CylinderGeometry(0.36, 0.16, 0.18, 16), brassMat, 1.04).position.y = 0.88;
  const flame = new THREE.Mesh(
    new THREE.ConeGeometry(0.09, 0.26, 10),
    new THREE.MeshBasicMaterial({ color: 0xFFE36B })
  );
  flame.position.set(0.24, 1.06, 0);
  lamp.add(flame);

  const lampLight = new THREE.PointLight(0xFFCB66, 2.2, 8);
  lampLight.position.set(-0.85, 1.45, -1.0);
  g.add(lampLight);

  // Canvas-textured Ancient Manuscript Scroll whose geometric fold lines animate!
  const texCanvas = document.createElement('canvas');
  texCanvas.width = 512;
  texCanvas.height = 640;
  const tctx = texCanvas.getContext('2d');
  const scrollTex = new THREE.CanvasTexture(texCanvas);
  scrollTex.colorSpace = THREE.SRGBColorSpace;

  const scrollMesh = addPart(
    g,
    new THREE.BoxGeometry(1.75, 0.03, 2.2),
    new THREE.MeshToonMaterial({ map: scrollTex, gradientMap: getToonGrad() }),
    1.03
  );
  scrollMesh.position.set(0.22, 0.22, 0.35);
  scrollMesh.rotation.y = -0.08;

  function drawScrollGrid(subP, lockShake) {
    tctx.fillStyle = '#F2E7CF';
    tctx.fillRect(0, 0, 512, 640);
    tctx.strokeStyle = '#A83232';
    tctx.lineWidth = 6;
    tctx.strokeRect(24, 24, 464, 592);
    tctx.strokeStyle = '#2B5387';
    tctx.lineWidth = 3;
    tctx.strokeRect(34, 34, 444, 572);

    // Wavy script decoration
    tctx.strokeStyle = '#4B3A2E';
    tctx.lineWidth = 4;
    for (const yb of [76, 104, 132, 505, 535, 565]) {
      tctx.beginPath();
      for (let x = 64; x <= 448; x += 24) {
        const wy = yb + ((x / 24) % 2 === 0 ? -5 : 5);
        if (x === 64) tctx.moveTo(x, wy);
        else tctx.lineTo(x, wy);
      }
      tctx.stroke();
    }

    // Center geometric crease diagram
    tctx.fillStyle = '#E6D6B3';
    tctx.strokeStyle = lockShake ? '#D02E28' : '#A83232';
    tctx.lineWidth = lockShake ? 8 : 5;
    tctx.fillRect(106, 190, 300, 260);
    tctx.strokeRect(106, 190, 300, 260);

    const cols = Math.min(8, Math.pow(2, Math.floor(subP * 3.5)));
    tctx.strokeStyle = '#241C18';
    tctx.lineWidth = 3;
    for (let c = 1; c < cols; c++) {
      const lx = 106 + (300 * c) / cols;
      tctx.beginPath(); tctx.moveTo(lx, 190); tctx.lineTo(lx, 450); tctx.stroke();
    }
    if (subP > 0.45) {
      const rows = Math.min(8, Math.pow(2, Math.floor((subP - 0.35) * 4)));
      for (let r = 1; r < rows; r++) {
        const ly = 190 + (260 * r) / rows;
        tctx.beginPath(); tctx.moveTo(106, ly); tctx.lineTo(406, ly); tctx.stroke();
      }
    }
    scrollTex.needsUpdate = true;
  }

  return { group: g, flame, lampLight, drawScrollGrid };
}
