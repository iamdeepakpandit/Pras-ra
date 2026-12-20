import * as THREE from './vendor/three.module.js';

let _toonGrad = null;
function getToonGrad() {
  if (_toonGrad) return _toonGrad;
  const data = new Uint8Array([
    118, 118, 118, 255,
    188, 188, 188, 255,
    242, 242, 242, 255,
    255, 255, 255, 255,
  ]);
  _toonGrad = new THREE.DataTexture(data, 4, 1, THREE.RGBAFormat);
  _toonGrad.minFilter = THREE.NearestFilter;
  _toonGrad.magFilter = THREE.NearestFilter;
  _toonGrad.needsUpdate = true;
  return _toonGrad;
}

const OUTLINE_MAT = new THREE.MeshBasicMaterial({ color: 0x0E1220, side: THREE.BackSide });

export function toonMat(color, opts = {}) {
  return new THREE.MeshToonMaterial({ color, gradientMap: getToonGrad(), ...opts });
}

export function addPart(parent, geo, mat, outlineScale = 1.052) {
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

export function setupSceneLighting(bgColor = 0x050814) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(bgColor);

  const camera = new THREE.PerspectiveCamera(38, 1080 / 1920, 0.1, 200);
  const hemi = new THREE.HemisphereLight(0xA8D4FF, 0x161E38, 1.18);
  scene.add(hemi);

  const key = new THREE.DirectionalLight(0xFFF4DC, 1.6);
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

  const rim = new THREE.DirectionalLight(0x38BDF8, 0.95);
  rim.position.set(-4.5, 4.0, -5.5);
  scene.add(rim);

  return { scene, camera, hemi, key, rim };
}

function makeEyeUnit(scale = 1, skinColor = 0xF5AD91, irisColor = 0x1E65A7) {
  const g = new THREE.Group();
  const sclera = new THREE.Mesh(
    new THREE.SphereGeometry(0.118 * scale, 18, 16),
    new THREE.MeshBasicMaterial({ color: 0xFFFFFF })
  );
  sclera.scale.set(1, 1.12, 0.72);
  g.add(sclera);

  const out = new THREE.Mesh(new THREE.SphereGeometry(0.125 * scale, 16, 14), OUTLINE_MAT);
  out.scale.set(1, 1.12, 0.65);
  out.position.z = -0.01;
  g.add(out);

  const iris = new THREE.Mesh(
    new THREE.SphereGeometry(0.058 * scale, 14, 12),
    new THREE.MeshBasicMaterial({ color: irisColor })
  );
  iris.scale.set(1, 1, 0.45);
  iris.position.set(0, -0.004, 0.070 * scale);
  g.add(iris);

  const pupil = new THREE.Mesh(
    new THREE.SphereGeometry(0.032 * scale, 12, 10),
    new THREE.MeshBasicMaterial({ color: 0x0F172A })
  );
  pupil.scale.set(1, 1, 0.45);
  pupil.position.set(0, -0.004, 0.082 * scale);
  g.add(pupil);

  const shine = new THREE.Mesh(
    new THREE.SphereGeometry(0.018 * scale, 10, 8),
    new THREE.MeshBasicMaterial({ color: 0xFFFFFF })
  );
  shine.position.set(0.022 * scale, 0.026 * scale, 0.090 * scale);
  g.add(shine);

  const lid = new THREE.Mesh(
    new THREE.SphereGeometry(0.125 * scale, 16, 12, 0, Math.PI * 2, 0, Math.PI * 0.56),
    toonMat(skinColor)
  );
  lid.scale.set(1.02, 1.14, 0.78);
  lid.visible = false;
  g.add(lid);

  return { group: g, lid, iris, pupil };
}

/**
 * Upgraded Hero Astronaut v2: Articulated upper/lower limbs, ribbed suit joints,
 * silver chest DCM with glowing LEDs, coiled O2 umbilical, translucent tear/sweat shell,
 * hair tuft, flushing jogging cheeks, blinking eyelids, and glass helmet option!
 */
export function createHeroAstronaut3D(variant = 'buster') {
  const isMaya = variant === 'maya';
  const root = new THREE.Group();
  const skinColor = isMaya ? 0xF7BE9E : 0xF3AA8E;
  const skinMat = toonMat(skinColor);
  const hairMat = toonMat(isMaya ? 0xEAB308 : 0x4A2B1D);
  const suitWhite = toonMat(0xF6F8FC);
  const suitRib = toonMat(0xCBD5E1);
  const accentMat = toonMat(isMaya ? 0x0EA5E9 : 0xFF6B2B);
  const navyMat = toonMat(0x1E293B);

  const body = new THREE.Group();
  root.add(body);

  // Chunky upper torso + suit waist ring + ribbed bands
  const torso = addPart(body, new THREE.CylinderGeometry(0.39, 0.36, 0.84, 20), suitWhite);
  torso.position.y = 1.16;
  const chestBand = addPart(body, new THREE.TorusGeometry(0.382, 0.036, 10, 24), suitRib);
  chestBand.rotation.x = Math.PI / 2;
  chestBand.position.y = 0.96;
  const belt = addPart(body, new THREE.TorusGeometry(0.37, 0.055, 12, 24), accentMat);
  belt.rotation.x = Math.PI / 2;
  belt.position.y = 0.78;

  // Detailed Chest Control Box + LED status lights
  const chestBox = addPart(body, new THREE.BoxGeometry(0.38, 0.25, 0.14), suitRib);
  chestBox.position.set(0, 1.25, 0.35);
  const ledRed = addPart(chestBox, new THREE.SphereGeometry(0.034, 10, 10), toonMat(0xEF4444, { emissive: 0x770000 }), 1.0);
  ledRed.position.set(-0.10, 0.04, 0.072);
  const ledCyan = addPart(chestBox, new THREE.SphereGeometry(0.034, 10, 10), toonMat(0x38BDF8, { emissive: 0x006699 }), 1.0);
  ledCyan.position.set(0.10, 0.04, 0.072);
  const screenStrip = addPart(chestBox, new THREE.BoxGeometry(0.22, 0.048, 0.02), navyMat, 1.0);
  screenStrip.position.set(0, -0.05, 0.075);

  // Ribbed Collar Ring
  const collar = addPart(body, new THREE.TorusGeometry(0.32, 0.06, 12, 24), accentMat);
  collar.rotation.x = Math.PI / 2;
  collar.position.y = 1.57;

  // Coiled O2 Side Hose connecting Backpack -> Chest Box
  const hoseMat = toonMat(0x64748B);
  const hose = addPart(body, new THREE.TorusGeometry(0.28, 0.032, 8, 18, Math.PI * 0.9), hoseMat, 1.04);
  hose.position.set(0.34, 1.22, -0.02);
  hose.rotation.set(0, Math.PI / 2, 0.3);

  // Chunky PLSS Backpack with metallic radiator fins
  const backpack = new THREE.Group();
  backpack.position.set(0, 1.24, -0.44);
  body.add(backpack);
  addPart(backpack, new THREE.BoxGeometry(0.68, 0.82, 0.34), suitWhite);
  addPart(backpack, new THREE.BoxGeometry(0.70, 0.10, 0.36), accentMat, 1.02).position.y = 0.24;
  addPart(backpack, new THREE.BoxGeometry(0.50, 0.28, 0.06), navyMat, 1.02).position.set(0, -0.10, -0.17);

  // Expressive Head & Face inside Clear Dome
  const head = new THREE.Group();
  head.position.set(0, 1.90, 0.02);
  body.add(head);

  const cranium = addPart(head, new THREE.SphereGeometry(0.31, 24, 20), skinMat, 1.045);
  cranium.scale.set(0.98, 1.05, 0.96);

  // Hair cap + dynamic swoop tuft
  const hairCap = addPart(head, new THREE.SphereGeometry(0.32, 18, 14, 0, Math.PI * 2, 0, Math.PI * 0.54), hairMat, 1.04);
  hairCap.rotation.x = -0.36;
  hairCap.position.y = 0.02;
  const hairTuft = addPart(head, new THREE.ConeGeometry(0.115, 0.24, 10), hairMat, 1.04);
  hairTuft.position.set(isMaya ? -0.08 : 0.06, 0.34, 0.09);
  hairTuft.rotation.z = isMaya ? 0.42 : -0.35;

  // Glossy eyes
  const eyeL = makeEyeUnit(1.0, skinColor, isMaya ? 0x16A34A : 0x1E65A7);
  eyeL.group.position.set(-0.115, 0.035, 0.24);
  head.add(eyeL.group);
  const eyeR = makeEyeUnit(1.0, skinColor, isMaya ? 0x16A34A : 0x1E65A7);
  eyeR.group.position.set(0.115, 0.035, 0.24);
  head.add(eyeR.group);

  // Thick expressive eyebrows
  const browMat = toonMat(isMaya ? 0x854D0E : 0x3B2014);
  const browL = addPart(head, new THREE.BoxGeometry(0.14, 0.04, 0.04), browMat, 1.04);
  browL.position.set(-0.115, 0.175, 0.27);
  const browR = addPart(head, new THREE.BoxGeometry(0.14, 0.04, 0.04), browMat, 1.04);
  browR.position.set(0.115, 0.175, 0.27);

  // Flushing jogging cheeks
  const blushMat = new THREE.MeshBasicMaterial({ color: 0xFB7185, transparent: true, opacity: 0.0 });
  const blushL = new THREE.Mesh(new THREE.SphereGeometry(0.06, 10, 8), blushMat);
  blushL.scale.set(1.2, 0.7, 0.4);
  blushL.position.set(-0.19, -0.05, 0.24);
  head.add(blushL);
  const blushR = blushL.clone();
  blushR.position.x = 0.19;
  head.add(blushR);

  // Nose
  addPart(head, new THREE.SphereGeometry(0.056, 12, 10), toonMat(0xE2886E), 1.04).position.set(0, -0.025, 0.30);

  // Animated talking/expressive mouths
  const mouthOpen = new THREE.Mesh(
    new THREE.SphereGeometry(0.07, 14, 12),
    new THREE.MeshBasicMaterial({ color: 0x3D1214 })
  );
  mouthOpen.scale.set(1.15, 0.85, 0.45);
  mouthOpen.position.set(0, -0.145, 0.275);
  head.add(mouthOpen);

  const mouthSmile = addPart(head, new THREE.TorusGeometry(0.075, 0.018, 8, 14, Math.PI), toonMat(0x3D1214), 1.0);
  mouthSmile.rotation.z = Math.PI;
  mouthSmile.position.set(0, -0.12, 0.28);
  mouthSmile.visible = false;

  // Dual Translucent Wobbling Cyan Tear/Sweat Blobs directly on Eyes & Face!
  const waterMat = new THREE.MeshPhysicalMaterial({
    color: 0x38BDF8, emissive: 0x075985, emissiveIntensity: 0.45,
    transparent: true, opacity: 0.72, roughness: 0.05, clearcoat: 1.0, depthWrite: false,
  });
  const tearBlobL = new THREE.Mesh(new THREE.SphereGeometry(0.13, 18, 16), waterMat);
  tearBlobL.position.set(-0.115, 0.03, 0.31);
  tearBlobL.visible = false;
  head.add(tearBlobL);
  const tearBlobR = new THREE.Mesh(new THREE.SphereGeometry(0.13, 18, 16), waterMat);
  tearBlobR.position.set(0.115, 0.03, 0.31);
  tearBlobR.visible = false;
  head.add(tearBlobR);

  // Full Face Sweat-Sponge Halo Shell
  const faceSpongeMat = new THREE.MeshPhysicalMaterial({
    color: 0x38BDF8, emissive: 0x0284C7, emissiveIntensity: 0.35,
    transparent: true, opacity: 0.0, roughness: 0.08, clearcoat: 1.0, depthWrite: false,
  });
  const faceSponge = new THREE.Mesh(new THREE.SphereGeometry(0.39, 22, 18), faceSpongeMat);
  faceSponge.position.set(0, -0.02, 0.04);
  head.add(faceSponge);

  // Optional Outer Glass Dome Helmet
  const glassDome = new THREE.Mesh(
    new THREE.SphereGeometry(0.46, 24, 20),
    new THREE.MeshPhysicalMaterial({
      color: 0xE0F2FE, transparent: true, opacity: 0.22,
      roughness: 0.06, clearcoat: 1.0, depthWrite: false,
    })
  );
  head.add(glassDome);
  const domeRim = new THREE.Mesh(new THREE.SphereGeometry(0.47, 20, 16), OUTLINE_MAT);
  head.add(domeRim);

  // Articulated Shoulder + Upper Arm + Elbow Joint + Forearm + Orange Glove!
  function buildArm(side) {
    const sh = new THREE.Group();
    sh.position.set(side * 0.47, 1.44, 0);
    body.add(sh);
    addPart(sh, new THREE.SphereGeometry(0.135, 12, 12), accentMat);
    addPart(sh, new THREE.CylinderGeometry(0.115, 0.105, 0.26, 12), suitWhite).position.y = -0.14;
    addPart(sh, new THREE.TorusGeometry(0.112, 0.025, 8, 16), suitRib).rotation.x = Math.PI / 2;

    const elbow = new THREE.Group();
    elbow.position.y = -0.27;
    sh.add(elbow);
    addPart(elbow, new THREE.CylinderGeometry(0.105, 0.095, 0.24, 12), suitWhite).position.y = -0.12;
    const glove = addPart(elbow, new THREE.SphereGeometry(0.115, 14, 12), accentMat);
    glove.position.y = -0.26;
    return { sh, elbow };
  }
  const armL = buildArm(-1);
  const armR = buildArm(1);

  // Articulated Hip + Thigh + Knee + Shin + Moon Boot!
  function buildLeg(side) {
    const hip = new THREE.Group();
    hip.position.set(side * 0.18, 0.78, 0);
    body.add(hip);
    addPart(hip, new THREE.CylinderGeometry(0.145, 0.128, 0.30, 14), suitWhite).position.y = -0.15;

    const knee = new THREE.Group();
    knee.position.y = -0.30;
    hip.add(knee);
    addPart(knee, new THREE.TorusGeometry(0.132, 0.026, 8, 16), suitRib).rotation.x = Math.PI / 2;
    addPart(knee, new THREE.CylinderGeometry(0.128, 0.115, 0.28, 14), suitWhite).position.y = -0.14;
    const boot = addPart(knee, new THREE.BoxGeometry(0.25, 0.16, 0.36), navyMat);
    boot.position.set(0, -0.32, 0.05);
    return { hip, knee };
  }
  const legL = buildLeg(-1);
  const legR = buildLeg(1);

  function pose({
    t = 0,
    talk = false,
    blink = false,
    mood = 'normal', // 'normal' | 'shock' | 'pain' | 'happy' | 'terror'
    tearLevel = 0,   // 0..1 growing tear domes directly over eyes!
    sweatLevel = 0,  // 0..1 growing sponge water halo over face!
    jogSpeed = 0,
    wipeArm = false,
    helmet = true,
    zeroG = true,
    flush = 0,
  } = {}) {
    glassDome.visible = helmet;
    domeRim.visible = helmet;
    blushMat.opacity = flush * 0.55;

    // Eye tear domes bulge & wobble
    if (tearLevel > 0.02) {
      tearBlobL.visible = true;
      tearBlobR.visible = true;
      const w = Math.sin(t * 9.5) * 0.12 * tearLevel;
      const s = 0.45 + tearLevel * 1.15;
      tearBlobL.scale.set(s + w, s - w * 0.7, s * 0.85);
      tearBlobR.scale.set(s - w, s + w * 0.7, s * 0.85);
    } else {
      tearBlobL.visible = false;
      tearBlobR.visible = false;
    }

    // Face sweat sponge halo
    faceSpongeMat.opacity = Math.min(0.68, sweatLevel * 0.65);
    faceSponge.scale.setScalar(0.88 + sweatLevel * 0.34 + Math.sin(t * 9) * 0.03 * sweatLevel);

    // Zero-G bob or treadmill jog bounce
    if (jogSpeed > 0.1) {
      const cyc = t * 13.0 * jogSpeed;
      body.position.set(0, Math.abs(Math.sin(cyc)) * 0.14, 0);
      body.rotation.set(0.12, Math.sin(cyc * 0.5) * 0.08, 0);

      legL.hip.rotation.x = Math.sin(cyc) * 0.72;
      legL.knee.rotation.x = Math.max(0, -Math.cos(cyc)) * 0.85;
      legR.hip.rotation.x = -Math.sin(cyc) * 0.72;
      legR.knee.rotation.x = Math.max(0, Math.cos(cyc)) * 0.85;

      armL.sh.rotation.set(-Math.sin(cyc) * 0.65, 0, -0.22);
      armL.elbow.rotation.x = -1.15;
      armR.sh.rotation.set(Math.sin(cyc) * 0.65, 0, 0.22);
      armR.elbow.rotation.x = -1.15;
    } else {
      body.position.set(0, zeroG ? Math.sin(t * 2.3) * 0.07 : 0, 0);
      body.rotation.set(zeroG ? Math.sin(t * 1.6) * 0.05 : 0, 0, zeroG ? Math.sin(t * 1.4) * 0.05 : 0);

      legL.hip.rotation.x = zeroG ? 0.14 + Math.sin(t * 2.1) * 0.08 : 0;
      legL.knee.rotation.x = zeroG ? 0.18 : 0;
      legR.hip.rotation.x = zeroG ? -0.10 + Math.cos(t * 2.1) * 0.08 : 0;
      legR.knee.rotation.x = zeroG ? 0.12 : 0;

      if (wipeArm) {
        armL.sh.rotation.set(0.15, 0, -0.26);
        armL.elbow.rotation.x = -0.35;
        armR.sh.rotation.set(-1.75 + Math.sin(t * 8) * 0.15, -0.45, 0.45);
        armR.elbow.rotation.x = -1.35;
      } else if (mood === 'terror' || mood === 'shock') {
        armL.sh.rotation.set(-2.15 + Math.sin(t * 11) * 0.15, 0.25, -0.35);
        armL.elbow.rotation.x = -0.65;
        armR.sh.rotation.set(-2.15 - Math.sin(t * 11) * 0.15, -0.25, 0.35);
        armR.elbow.rotation.x = -0.65;
      } else {
        armL.sh.rotation.set(Math.sin(t * 2.0) * 0.12, 0, -0.25);
        armL.elbow.rotation.x = -0.25;
        armR.sh.rotation.set(-Math.sin(t * 2.0) * 0.12, 0, 0.25);
        armR.elbow.rotation.x = -0.25;
      }
    }

    eyeL.lid.visible = blink || mood === 'pain';
    eyeR.lid.visible = blink || mood === 'pain';

    browL.rotation.z = 0; browR.rotation.z = 0;
    browL.position.y = 0.175; browR.position.y = 0.175;
    mouthOpen.visible = true;
    mouthSmile.visible = false;

    if (mood === 'shock' || mood === 'terror') {
      browL.rotation.z = 0.38; browR.rotation.z = -0.38;
      browL.position.y = 0.20; browR.position.y = 0.20;
      mouthOpen.scale.set(1.25, 1.45, 0.45);
    } else if (mood === 'pain') {
      browL.rotation.z = -0.35; browR.rotation.z = 0.35;
      browL.position.y = 0.145; browR.position.y = 0.145;
      mouthOpen.scale.set(1.25, 0.60, 0.45);
    } else if (mood === 'happy') {
      browL.rotation.z = 0.15; browR.rotation.z = -0.15;
      mouthOpen.visible = false;
      mouthSmile.visible = true;
    } else {
      const mh = talk ? (0.45 + Math.abs(Math.sin(t * 13)) * 0.72) : 0.35;
      mouthOpen.scale.set(1.05, mh, 0.45);
    }
  }

  return { root, body, head, pose };
}

/**
 * Rich 3D Space Props: Deterministic Stars, Glowing Earth, Treadmill Deck,
 * Zero-G Water Droplets Cluster, Twisted Towel Tube + Spiraling Rings, Turbine Cabin Fan!
 */
export function createSpaceWaterProps3D() {
  const group = new THREE.Group();

  // 1. Deterministic 3D Stars
  const starGroup = new THREE.Group();
  const sm1 = new THREE.MeshBasicMaterial({ color: 0xE2E8F0 });
  const sm2 = new THREE.MeshBasicMaterial({ color: 0x74E3FF });
  for (let i = 0; i < 85; i++) {
    const sx = ((i * 73) % 100) / 100 * 14 - 7;
    const sy = ((i * 137) % 100) / 100 * 16 - 5;
    const sz = -6.5 - (i % 5) * 1.4;
    const s = new THREE.Mesh(new THREE.OctahedronGeometry(0.032 + (i % 3) * 0.015, 0), i % 4 === 0 ? sm2 : sm1);
    s.position.set(sx, sy, sz);
    starGroup.add(s);
  }
  group.add(starGroup);

  // 2. Curved Glowing Earth Horizon
  const earthGroup = new THREE.Group();
  earthGroup.position.set(0, -6.3, -3.5);
  const earth = addPart(earthGroup, new THREE.SphereGeometry(5.8, 36, 28), toonMat(0x0EA5E9), 1.01);
  earthGroup.add(new THREE.Mesh(
    new THREE.SphereGeometry(5.96, 32, 24),
    new THREE.MeshBasicMaterial({ color: 0x7DD3FC, transparent: true, opacity: 0.22, depthWrite: false })
  ));
  const landMat = toonMat(0x22C55E);
  for (let i = 0; i < 6; i++) {
    const p = new THREE.Mesh(new THREE.SphereGeometry(1.15 + (i % 2) * 0.45, 14, 12), landMat);
    const a = -0.6 + i * 0.35;
    p.position.set(Math.sin(a) * 5.3, Math.cos(a) * 4.8 + 0.5, i % 2 === 0 ? 1.5 : -0.8);
    p.scale.set(1.25, 0.62, 1.0);
    earth.add(p);
  }
  group.add(earthGroup);

  // 3. ISS Orbital Treadmill Deck with animated belt bars
  const treadmillGroup = new THREE.Group();
  addPart(treadmillGroup, new THREE.BoxGeometry(1.85, 0.22, 1.05), toonMat(0x1E293B));
  addPart(treadmillGroup, new THREE.BoxGeometry(1.92, 0.08, 1.10), toonMat(0x38BDF8)).position.y = -0.06;
  const beltSlats = [];
  for (let i = 0; i < 6; i++) {
    const slat = addPart(treadmillGroup, new THREE.BoxGeometry(0.10, 0.03, 0.90), toonMat(0x64748B), 1.0);
    slat.position.y = 0.12;
    beltSlats.push(slat);
  }
  group.add(treadmillGroup);

  // 4. Floating Zero-G Cyan Water Droplets Cluster + Spiraling Sweat Projectile
  const dropsGroup = new THREE.Group();
  const dropMat = new THREE.MeshPhysicalMaterial({
    color: 0x38BDF8, emissive: 0x0369A1, emissiveIntensity: 0.4,
    transparent: true, opacity: 0.82, roughness: 0.05, clearcoat: 1.0,
  });
  const droplets = [];
  for (let i = 0; i < 16; i++) {
    const d = new THREE.Mesh(new THREE.SphereGeometry(0.08 + (i % 3) * 0.035, 14, 12), dropMat);
    dropsGroup.add(d);
    droplets.push(d);
  }
  group.add(dropsGroup);

  // 5. Giant 3D Cabin Turbine Fan
  const fanGroup = new THREE.Group();
  addPart(fanGroup, new THREE.TorusGeometry(0.75, 0.08, 12, 24), toonMat(0x334155));
  const fanBlades = new THREE.Group();
  fanGroup.add(fanBlades);
  for (let i = 0; i < 4; i++) {
    const b = addPart(fanBlades, new THREE.BoxGeometry(0.58, 0.16, 0.04), toonMat(0x38BDF8));
    const a = (i / 4) * Math.PI * 2;
    b.position.set(Math.cos(a) * 0.34, Math.sin(a) * 0.34, 0);
    b.rotation.set(0.35, 0, a);
  }
  addPart(fanBlades, new THREE.SphereGeometry(0.14, 12, 12), toonMat(0xF8FAFC));
  group.add(fanGroup);

  // 6. Twisted Zero-G Towel & Helical Water Ribbons + Sleeves
  const towelGroup = new THREE.Group();
  const clothMat = toonMat(0xE0F2FE);
  const stripeMat = toonMat(0x38BDF8);
  const towelSegs = [];
  for (let i = 0; i < 9; i++) {
    const seg = new THREE.Group();
    seg.position.x = -0.68 + i * 0.17;
    addPart(seg, new THREE.CylinderGeometry(0.18, 0.18, 0.19, 14), i % 2 === 0 ? clothMat : stripeMat).rotation.z = Math.PI / 2;
    towelGroup.add(seg);
    towelSegs.push(seg);
  }
  // Left & Right Spacesuit Sleeves + Orange Gloves holding the ends!
  for (const s of [-1, 1]) {
    addPart(towelGroup, new THREE.SphereGeometry(0.19, 14, 12), toonMat(0xFF6B2B)).position.set(s * 0.88, 0, 0);
    addPart(towelGroup, new THREE.CylinderGeometry(0.17, 0.18, 1.35, 14), toonMat(0xF6F8FC)).rotation.z = Math.PI / 2;
    towelGroup.children[towelGroup.children.length - 1].position.set(s * 1.58, 0, 0);
  }
  const spiralDrops = [];
  for (let i = 0; i < 22; i++) {
    const sd = new THREE.Mesh(new THREE.SphereGeometry(0.068 + (i % 3) * 0.02, 12, 10), dropMat);
    towelGroup.add(sd);
    spiralDrops.push(sd);
  }
  group.add(towelGroup);

  return {
    group,
    starGroup,
    earthGroup,
    earth,
    treadmillGroup,
    beltSlats,
    dropsGroup,
    droplets,
    fanGroup,
    fanBlades,
    towelGroup,
    towelSegs,
    spiralDrops,
  };
}
