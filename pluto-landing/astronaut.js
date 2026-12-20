import * as THREE from './vendor/three.module.js';

function mulberry32(a) {
  return function() {
    let t = a += 0x6D2B79F5;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function makeFabricBump() {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 256;
  const x = c.getContext('2d');
  const r = mulberry32(77);
  x.fillStyle = '#808080';
  x.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 500; i++) {
    x.strokeStyle = r() > 0.5 ? 'rgba(255,255,255,0.18)' : 'rgba(0,0,0,0.20)';
    x.lineWidth = 1 + r() * 2.5;
    x.beginPath();
    const px = r() * 256, py = r() * 256;
    x.moveTo(px, py);
    x.lineTo(px + (r() - 0.5) * 40, py + (r() - 0.5) * 28);
    x.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  return t;
}

function makeNasaBadgeTex() {
  const c = document.createElement('canvas');
  c.width = 128; c.height = 128;
  const x = c.getContext('2d');
  x.fillStyle = '#0b3d91';
  x.beginPath(); x.arc(64, 64, 58, 0, Math.PI * 2); x.fill();
  x.strokeStyle = '#fc3d21'; x.lineWidth = 7;
  x.beginPath(); x.moveTo(14, 78); x.quadraticCurveTo(64, 18, 114, 54); x.stroke();
  x.fillStyle = '#ffffff'; x.font = 'bold 28px sans-serif'; x.textAlign = 'center';
  x.fillText('NASA', 64, 74);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function makeFlagTex() {
  const c = document.createElement('canvas');
  c.width = 128; c.height = 80;
  const x = c.getContext('2d');
  for (let i = 0; i < 13; i++) {
    x.fillStyle = i % 2 === 0 ? '#b22234' : '#ffffff';
    x.fillRect(0, i * (80 / 13), 128, 80 / 13 + 1);
  }
  x.fillStyle = '#3c3b6e';
  x.fillRect(0, 0, 56, 44);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

function makeCrackedGoldTex() {
  const c = document.createElement('canvas');
  c.width = 256; c.height = 256;
  const x = c.getContext('2d');
  const g = x.createRadialGradient(128, 128, 10, 128, 128, 128);
  g.addColorStop(0, 'rgba(255,212,102,0.55)');
  g.addColorStop(0.7, 'rgba(184,123,30,0.45)');
  g.addColorStop(1, 'rgba(59,36,8,0.65)');
  x.fillStyle = g; x.fillRect(0, 0, 256, 256);
  const r = mulberry32(901);
  x.strokeStyle = 'rgba(15, 10, 5, 0.9)';
  for (let i = 0; i < 20; i++) {
    const a = (i / 20) * Math.PI * 2 + (r() - 0.5) * 0.2;
    x.lineWidth = 1.5 + r() * 2.5;
    x.beginPath(); x.moveTo(128, 128);
    x.lineTo(128 + Math.cos(a) * 120, 128 + Math.sin(a) * 120);
    x.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const fabricBump = makeFabricBump();
const nasaTex = makeNasaBadgeTex();
const flagTex = makeFlagTex();
const crackedGoldTex = makeCrackedGoldTex();

let sharedFaceTex = null;
export function loadFaceTexture(url = './assets/astro_face.jpg') {
  if (!sharedFaceTex) {
    const loader = new THREE.TextureLoader();
    sharedFaceTex = loader.load(url);
    sharedFaceTex.colorSpace = THREE.SRGBColorSpace;
  }
  return sharedFaceTex;
}

/**
 * Builds a high-detail 3D Astronaut Explorer Model matching the reference sheet:
 * - Sculpted 3D head with cropped face texture + short hair + clear/gold visor helmet
 * - Weathered off-white suit with burnt-orange straps, pads & boot soles
 * - Chest DCM with NASA badge, screen, & corrugated breathing hoses
 * - Detailed PLSS backpack with central orange port
 */
export function buildExplorerAstronaut({
  faceUrl = './assets/astro_face.jpg',
  crackedVisor = false,
  helmetOpen = false,
  visorTint = 0.28
} = {}) {
  const g = new THREE.Group();

  const suitWhite = new THREE.MeshStandardMaterial({
    color: '#dad6ce', roughness: 0.56, metalness: 0.12, bumpMap: fabricBump, bumpScale: 0.035
  });
  const suitDark = new THREE.MeshStandardMaterial({
    color: '#1e222a', roughness: 0.72, metalness: 0.18, bumpMap: fabricBump, bumpScale: 0.025
  });
  const orangeMat = new THREE.MeshStandardMaterial({
    color: '#d95f18', roughness: 0.45, metalness: 0.22
  });
  const metalTrim = new THREE.MeshStandardMaterial({
    color: '#7c8490', roughness: 0.32, metalness: 0.78
  });
  const skinBase = new THREE.MeshStandardMaterial({
    color: '#4e3122', roughness: 0.62, metalness: 0.04
  });
  const hairMat = new THREE.MeshStandardMaterial({
    color: '#171412', roughness: 0.90
  });

  const faceTex = loadFaceTexture(faceUrl);
  const faceMat = new THREE.MeshStandardMaterial({
    map: faceTex, roughness: 0.58, metalness: 0.03
  });

  // --- PELVIS & WAIST BELT ---
  const pelvis = new THREE.Mesh(new THREE.CapsuleGeometry(0.175, 0.12, 8, 18), suitWhite);
  pelvis.scale.set(1.12, 1.0, 0.80);
  g.add(pelvis);

  const belt = new THREE.Mesh(new THREE.CylinderGeometry(0.205, 0.205, 0.07, 20), suitWhite);
  belt.scale.set(1.06, 1.0, 0.78);
  belt.position.set(0, 0.11, 0);
  pelvis.add(belt);

  const buckle = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.06, 0.05), metalTrim);
  buckle.position.set(0, 0.11, 0.155);
  pelvis.add(buckle);

  // --- TORSO + CHEST DCM + HOSES + PLSS BACKPACK ---
  const torso = new THREE.Mesh(new THREE.CapsuleGeometry(0.21, 0.34, 10, 20), suitWhite);
  torso.scale.set(1.10, 1.0, 0.78);
  torso.position.set(0, 0.36, 0);
  pelvis.add(torso);

  // Black harness straps
  for (const sx of [-0.11, 0.11]) {
    const strap = new THREE.Mesh(new THREE.BoxGeometry(0.038, 0.48, 0.35), suitDark);
    strap.position.set(sx, 0.02, 0);
    torso.add(strap);
  }

  // Chest DCM Control Box
  const dcm = new THREE.Mesh(new THREE.BoxGeometry(0.26, 0.29, 0.10), suitWhite);
  dcm.position.set(0, 0.05, 0.175);
  torso.add(dcm);

  const nasaPlate = new THREE.Mesh(
    new THREE.CircleGeometry(0.055, 24),
    new THREE.MeshBasicMaterial({ map: nasaTex })
  );
  nasaPlate.position.set(0, 0.08, 0.052);
  dcm.add(nasaPlate);

  const screen = new THREE.Mesh(
    new THREE.PlaneGeometry(0.10, 0.065),
    new THREE.MeshBasicMaterial({ color: '#2a4654' })
  );
  screen.position.set(0, -0.045, 0.052);
  dcm.add(screen);

  // Dual corrugated breathing hoses
  for (const sx of [-1, 1]) {
    const curve = new THREE.CatmullRomCurve3([
      new THREE.Vector3(sx * 0.11, -0.05, 0.18),
      new THREE.Vector3(sx * 0.21, -0.11, 0.10),
      new THREE.Vector3(sx * 0.18, -0.14, -0.10)
    ]);
    const hose = new THREE.Mesh(new THREE.TubeGeometry(curve, 14, 0.026, 8, false), suitDark);
    torso.add(hose);
  }

  // PLSS Backpack (detailed off-white + central orange ring port)
  const plss = new THREE.Mesh(new THREE.BoxGeometry(0.36, 0.48, 0.21), suitWhite);
  plss.position.set(0, 0.05, -0.22);
  torso.add(plss);

  const plssCore = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.068, 0.04, 20), orangeMat);
  plssCore.rotation.x = Math.PI / 2;
  plssCore.position.set(0, 0.06, -0.105);
  plss.add(plssCore);

  const plssLens = new THREE.Mesh(new THREE.CylinderGeometry(0.042, 0.042, 0.045, 16), suitDark);
  plssLens.rotation.x = Math.PI / 2;
  plssLens.position.set(0, 0.06, -0.108);
  plss.add(plssLens);

  for (const sx of [-0.12, 0.12]) {
    const vent = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.12, 0.05), orangeMat);
    vent.position.set(sx, 0.21, -0.02);
    plss.add(vent);
  }

  // --- NECK COLLAR + SCULPTED 3D HEAD + HELMET ---
  const neckRing = new THREE.Mesh(new THREE.TorusGeometry(0.155, 0.026, 12, 28), orangeMat);
  neckRing.rotation.x = Math.PI / 2;
  neckRing.position.set(0, 0.29, 0.01);
  torso.add(neckRing);

  const headGroup = new THREE.Group();
  headGroup.position.set(0, 0.44, 0.01);
  torso.add(headGroup);

  // Inner human cranium + hair
  const cranium = new THREE.Mesh(new THREE.SphereGeometry(0.135, 24, 20), skinBase);
  cranium.scale.set(0.88, 1.06, 0.96);
  headGroup.add(cranium);

  const hairCap = new THREE.Mesh(
    new THREE.SphereGeometry(0.138, 24, 16, 0, Math.PI * 2, 0, Math.PI * 0.48),
    hairMat
  );
  hairCap.scale.set(0.89, 1.06, 0.97);
  hairCap.rotation.x = -0.15;
  headGroup.add(hairCap);

  // UV-mapped curved front face patch
  const faceGeo = new THREE.SphereGeometry(0.140, 28, 24, Math.PI * 0.26, Math.PI * 0.48, 0.35, Math.PI * 0.58);
  const faceMesh = new THREE.Mesh(faceGeo, faceMat);
  faceMesh.rotation.y = 0; // faces +Z (Wait: in Three.js SphereGeometry phi=PI/2 is +Z! Let's verify: x = -r cos(phi) sin(theta), z = r sin(phi) sin(theta) -> phi=PI/2 gives z=+r!)
  faceMesh.scale.set(0.90, 1.06, 0.98);
  headGroup.add(faceMesh);

  if (!helmetOpen) {
    // Outer protective white helmet shell (open front face window)
    const shellGeo = new THREE.SphereGeometry(0.205, 28, 22, Math.PI * 0.72, Math.PI * 1.56, 0.1, Math.PI * 0.85);
    const shell = new THREE.Mesh(shellGeo, suitWhite);
    headGroup.add(shell);

    // Orange top/back racing stripe on helmet (starts at back -Z, arcs over top +Y)
    const hStripe = new THREE.Mesh(new THREE.TorusGeometry(0.206, 0.016, 8, 24, Math.PI * 0.58), orangeMat);
    hStripe.rotation.y = Math.PI / 2;
    hStripe.rotation.z = 0.0;
    headGroup.add(hStripe);

    // Clear or Cracked-Gold Visor Bubble
    const visorMat = crackedVisor
      ? new THREE.MeshStandardMaterial({ map: crackedGoldTex, transparent: true, opacity: 0.78, metalness: 0.8, roughness: 0.15 })
      : new THREE.MeshStandardMaterial({ color: '#ffd280', transparent: true, opacity: visorTint, metalness: 0.88, roughness: 0.08 });
    const visor = new THREE.Mesh(
      new THREE.SphereGeometry(0.195, 24, 18, Math.PI * 0.22, Math.PI * 0.56, 0.25, Math.PI * 0.65),
      visorMat
    );
    headGroup.add(visor);
  }

  // --- ARTICULATED ARMS (Pauldrons + Patches + Ribbed Elbows + Armored Gloves) ---
  const limbs = {};
  for (const [name, sx] of [['L', -1], ['R', 1]]) {
    const sh = new THREE.Group();
    sh.position.set(sx * 0.275, 0.18, 0);
    torso.add(sh);

    // Shoulder pauldron
    const pauldron = new THREE.Mesh(new THREE.CapsuleGeometry(0.095, 0.10, 8, 14), suitWhite);
    pauldron.position.y = -0.05;
    sh.add(pauldron);

    const pStripe = new THREE.Mesh(new THREE.CylinderGeometry(0.098, 0.098, 0.04, 16), orangeMat);
    pStripe.position.y = -0.10;
    sh.add(pStripe);

    // Left arm USA flag / Right arm NASA patch
    const patchMesh = new THREE.Mesh(
      new THREE.PlaneGeometry(0.085, 0.055),
      new THREE.MeshBasicMaterial({ map: sx < 0 ? flagTex : nasaTex, side: THREE.DoubleSide })
    );
    patchMesh.rotation.y = sx * Math.PI / 2;
    patchMesh.position.set(sx * 0.098, -0.04, 0);
    sh.add(patchMesh);

    const up = new THREE.Mesh(new THREE.CapsuleGeometry(0.075, 0.20, 8, 12), suitWhite);
    up.position.y = -0.18;
    sh.add(up);

    // Ribbed black elbow joint
    const elbJoint = new THREE.Mesh(new THREE.CylinderGeometry(0.068, 0.068, 0.09, 12), suitDark);
    elbJoint.position.y = -0.30;
    sh.add(elbJoint);

    const el = new THREE.Group();
    el.position.y = -0.31;
    sh.add(el);

    const lo = new THREE.Mesh(new THREE.CapsuleGeometry(0.068, 0.20, 8, 12), suitWhite);
    lo.position.y = -0.14;
    el.add(lo);

    const cuff = new THREE.Mesh(new THREE.CylinderGeometry(0.070, 0.070, 0.04, 14), metalTrim);
    cuff.position.y = -0.25;
    el.add(cuff);

    const glove = new THREE.Mesh(new THREE.SphereGeometry(0.076, 14, 12), suitDark);
    glove.scale.set(0.88, 1.35, 0.75);
    glove.position.y = -0.31;
    el.add(glove);

    limbs[name + 'Arm'] = { sh, el };
  }

  // --- ARTICULATED LEGS (Orange Thigh Bands + Knee Pads + Lug Boots) ---
  for (const [name, sx] of [['L', -1], ['R', 1]]) {
    const hip = new THREE.Group();
    hip.position.set(sx * 0.13, -0.10, 0);
    pelvis.add(hip);

    const th = new THREE.Mesh(new THREE.CapsuleGeometry(0.098, 0.26, 8, 14), suitWhite);
    th.position.y = -0.20;
    hip.add(th);

    const thighBand = new THREE.Mesh(new THREE.CylinderGeometry(0.102, 0.102, 0.06, 16), orangeMat);
    thighBand.rotation.z = sx * 0.22;
    thighBand.position.y = -0.22;
    hip.add(thighBand);

    const knJoint = new THREE.Mesh(new THREE.CylinderGeometry(0.086, 0.086, 0.10, 14), suitDark);
    knJoint.position.y = -0.39;
    hip.add(knJoint);

    const kneePad = new THREE.Mesh(new THREE.BoxGeometry(0.13, 0.14, 0.08), suitWhite);
    kneePad.position.set(0, -0.39, 0.075);
    hip.add(kneePad);

    const kn = new THREE.Group();
    kn.position.y = -0.40;
    hip.add(kn);

    const sn = new THREE.Mesh(new THREE.CapsuleGeometry(0.086, 0.26, 8, 14), suitWhite);
    sn.position.y = -0.18;
    kn.add(sn);

    const bootUpper = new THREE.Mesh(new THREE.BoxGeometry(0.145, 0.11, 0.24), suitWhite);
    bootUpper.position.set(0, -0.36, 0.035);
    kn.add(bootUpper);

    const bootSole = new THREE.Mesh(new THREE.BoxGeometry(0.155, 0.045, 0.255), orangeMat);
    bootSole.position.set(0, -0.425, 0.035);
    kn.add(bootSole);

    limbs[name + 'Leg'] = { hip, kn };
  }

  return { group: g, limbs, headGroup };
}
