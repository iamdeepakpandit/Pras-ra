// Deterministic Three.js 3D Mars & Space Scene Factory for HyperFrames
// Uses seeded noise (zero Math.random) and pure time-based renderAt(t).

function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hash2(ix, iy) {
  let n = Math.imul(ix, 374761393) + Math.imul(iy, 668265263);
  n = (n ^ (n >>> 13)) >>> 0;
  n = Math.imul(n, 1274126177) >>> 0;
  return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
}

function valueNoise2D(x, y, periodX) {
  const xi = Math.floor(x);
  const yi = Math.floor(y);
  const xf = x - xi;
  const yf = y - yi;
  const u = xf * xf * (3 - 2 * xf);
  const v = yf * yf * (3 - 2 * yf);
  const x0 = ((xi % periodX) + periodX) % periodX;
  const x1 = (x0 + 1) % periodX;
  const a = hash2(x0, yi);
  const b = hash2(x1, yi);
  const c = hash2(x0, yi + 1);
  const d = hash2(x1, yi + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}

function fbmTileable(u, v, octaves = 5) {
  let sum = 0;
  let amp = 0.5;
  let freq = 6;
  for (let o = 0; o < octaves; o++) {
    sum += amp * valueNoise2D(u * freq, v * freq, freq);
    freq *= 2;
    amp *= 0.5;
  }
  return sum;
}

export function createMarsTextures(THREE) {
  const w = 768;
  const h = 384;
  const colCanvas = document.createElement("canvas");
  colCanvas.width = w;
  colCanvas.height = h;
  const colCtx = colCanvas.getContext("2d");
  const colImg = colCtx.createImageData(w, h);

  const bumpCanvas = document.createElement("canvas");
  bumpCanvas.width = w;
  bumpCanvas.height = h;
  const bumpCtx = bumpCanvas.getContext("2d");
  const bumpImg = bumpCtx.createImageData(w, h);

  // Seeded craters
  const rng = mulberry32(2028);
  const craters = [];
  for (let i = 0; i < 65; i++) {
    craters.push({
      u: rng(),
      v: 0.14 + rng() * 0.72,
      r: 0.012 + rng() * 0.036,
      depth: 0.4 + rng() * 0.6,
    });
  }

  for (let y = 0; y < h; y++) {
    const v = y / h;
    const lat = Math.abs(v - 0.5) * 2.0; // 0 equator -> 1 poles
    for (let x = 0; x < w; x++) {
      const u = x / w;
      const n = fbmTileable(u, v, 5);
      const detail = fbmTileable(u + 0.37, v + 0.19, 3);

      // Valles Marineris canyon scar near equator
      const canyonDist = Math.abs(v - (0.52 + 0.03 * Math.sin(u * 12))) / 0.035;
      const canyonMask = u > 0.25 && u < 0.58 ? Math.max(0, 1 - canyonDist) : 0;

      let height = n * 0.72 + detail * 0.28 - canyonMask * 0.32;

      // Apply craters
      for (let c = 0; c < craters.length; c++) {
        const cr = craters[c];
        let du = Math.abs(u - cr.u);
        if (du > 0.5) du = 1 - du;
        const dv = (v - cr.v) * 0.5;
        const dist = Math.sqrt(du * du + dv * dv) / cr.r;
        if (dist < 1.2) {
          if (dist < 0.8) {
            height -= (1 - (dist / 0.8) ** 2) * 0.22 * cr.depth;
          } else {
            const rim = 1 - Math.abs(dist - 0.98) / 0.22;
            if (rim > 0) height += rim * 0.12 * cr.depth;
          }
        }
      }

      height = Math.max(0, Math.min(1, height));

      // Mars color palette: dark basaltic plains -> rusty ochre -> dusty orange -> polar ice
      let r = 112 + height * 128;
      let g = 40 + height * 68;
      let b = 22 + height * 32;

      if (canyonMask > 0.2) {
        r *= 0.72;
        g *= 0.68;
        b *= 0.68;
      }

      // Polar ice caps
      const polarThreshold = 0.86 + (n - 0.5) * 0.08;
      if (lat > polarThreshold) {
        const iceMix = Math.min(1, (lat - polarThreshold) / 0.06);
        r = r * (1 - iceMix) + 236 * iceMix;
        g = g * (1 - iceMix) + 228 * iceMix;
        b = b * (1 - iceMix) + 222 * iceMix;
      }

      const idx = (y * w + x) * 4;
      colImg.data[idx] = Math.min(255, Math.max(0, r));
      colImg.data[idx + 1] = Math.min(255, Math.max(0, g));
      colImg.data[idx + 2] = Math.min(255, Math.max(0, b));
      colImg.data[idx + 3] = 255;

      const bVal = Math.round(height * 255);
      bumpImg.data[idx] = bVal;
      bumpImg.data[idx + 1] = bVal;
      bumpImg.data[idx + 2] = bVal;
      bumpImg.data[idx + 3] = 255;
    }
  }
  colCtx.putImageData(colImg, 0, 0);
  bumpCtx.putImageData(bumpImg, 0, 0);

  const map = new THREE.CanvasTexture(colCanvas);
  map.wrapS = THREE.RepeatWrapping;
  map.colorSpace = THREE.SRGBColorSpace;
  const bumpMap = new THREE.CanvasTexture(bumpCanvas);
  bumpMap.wrapS = THREE.RepeatWrapping;
  return { map, bumpMap };
}

export function createEarthTextures(THREE) {
  const w = 512;
  const h = 256;
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  const ctx = c.getContext("2d");
  const img = ctx.createImageData(w, h);
  for (let y = 0; y < h; y++) {
    const v = y / h;
    const lat = Math.abs(v - 0.5) * 2;
    for (let x = 0; x < w; x++) {
      const u = x / w;
      const n = fbmTileable(u + 0.15, v, 5);
      const cloud = fbmTileable(u + 0.62, v + 0.31, 4);
      let r, g, b;
      if (lat > 0.87) {
        r = 235; g = 245; b = 255;
      } else if (n > 0.52) {
        // Land
        const veg = Math.max(0, 1 - Math.abs(lat - 0.35) * 1.5);
        r = 46 + (1 - veg) * 110;
        g = 115 + veg * 45;
        b = 48;
      } else {
        // Ocean
        r = 14 + n * 24;
        g = 62 + n * 58;
        b = 148 + n * 70;
      }
      if (cloud > 0.62) {
        const cm = Math.min(0.85, (cloud - 0.62) * 3.2);
        r = r * (1 - cm) + 250 * cm;
        g = g * (1 - cm) + 252 * cm;
        b = b * (1 - cm) + 255 * cm;
      }
      const idx = (y * w + x) * 4;
      img.data[idx] = r;
      img.data[idx + 1] = g;
      img.data[idx + 2] = b;
      img.data[idx + 3] = 255;
    }
  }
  ctx.putImageData(img, 0, 0);
  const map = new THREE.CanvasTexture(c);
  map.wrapS = THREE.RepeatWrapping;
  map.colorSpace = THREE.SRGBColorSpace;
  return map;
}

export function createMarsAtmosphere(THREE, radius) {
  return new THREE.ShaderMaterial({
    transparent: true,
    side: THREE.BackSide,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
    uniforms: {
      uColor: { value: new THREE.Color(0xff6b35) },
    },
    vertexShader: `
      varying vec3 vNormal;
      varying vec3 vViewPos;
      void main() {
        vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
        vNormal = normalize(normalMatrix * normal);
        vViewPos = -mvPosition.xyz;
        gl_Position = projectionMatrix * mvPosition;
      }
    `,
    fragmentShader: `
      uniform vec3 uColor;
      varying vec3 vNormal;
      varying vec3 vViewPos;
      void main() {
        float ndotv = clamp(dot(-vNormal, normalize(vViewPos)), 0.0, 1.0);
        float glow = pow(ndotv, 4.2) * 0.72;
        gl_FragColor = vec4(uColor * glow, glow);
      }
    `,
  });
}

export function createStarfield(THREE, count = 700, seed = 99) {
  const rng = mulberry32(seed);
  const pos = new Float32Array(count * 3);
  for (let i = 0; i < count; i++) {
    const theta = rng() * Math.PI * 2;
    const phi = Math.acos(2 * rng() - 1);
    const rad = 18 + rng() * 30;
    pos[i * 3] = rad * Math.sin(phi) * Math.cos(theta);
    pos[i * 3 + 1] = rad * Math.sin(phi) * Math.sin(theta);
    pos[i * 3 + 2] = rad * Math.cos(phi) - 10;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  const mat = new THREE.PointsMaterial({ color: 0xe2e8f0, size: 0.08, transparent: true, opacity: 0.85 });
  return new THREE.Points(geo, mat);
}

export function createPizzaBox3D(THREE) {
  const group = new THREE.Group();
  // Cardboard pizza box
  const boxGeo = new THREE.BoxGeometry(0.95, 0.12, 0.95);
  const c = document.createElement("canvas");
  c.width = 256;
  c.height = 256;
  const ctx = c.getContext("2d");
  ctx.fillStyle = "#d9b382";
  ctx.fillRect(0, 0, 256, 256);
  ctx.fillStyle = "#dc2626";
  ctx.fillRect(0, 20, 256, 18);
  ctx.fillRect(0, 218, 256, 18);
  ctx.beginPath();
  ctx.arc(128, 128, 58, 0, Math.PI * 2);
  ctx.fillStyle = "#ef4444";
  ctx.fill();
  ctx.beginPath();
  ctx.arc(128, 128, 46, 0, Math.PI * 2);
  ctx.fillStyle = "#fef08a";
  ctx.fill();
  // Pepperonis
  [[112, 112], [144, 116], [126, 144], [108, 138], [148, 142]].forEach(([px, py]) => {
    ctx.beginPath();
    ctx.arc(px, py, 9, 0, Math.PI * 2);
    ctx.fillStyle = "#b91c1c";
    ctx.fill();
  });
  const topTex = new THREE.CanvasTexture(c);
  topTex.colorSpace = THREE.SRGBColorSpace;
  const sideMat = new THREE.MeshStandardMaterial({ color: 0xc29b6a, roughness: 0.85 });
  const topMat = new THREE.MeshStandardMaterial({ map: topTex, roughness: 0.65 });
  const mesh = new THREE.Mesh(boxGeo, [sideMat, sideMat, topMat, sideMat, sideMat, sideMat]);
  group.add(mesh);
  return group;
}
