import json
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
BEATS_PATH = os.path.join(ROOT, "beats.json")
OUT_PATH = os.path.join(ROOT, "shots", "shared.js")
os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)

if os.path.exists(BEATS_PATH):
    with open(BEATS_PATH, "r", encoding="utf-8") as f:
        beats_data = json.load(f)
else:
    beats_data = {
        "voice": "en-US-AndrewNeural",
        "total_duration": 0.0,
        "shots": {},
        "lines": [],
        "captions": [],
    }

beats_json_str = json.dumps(beats_data, indent=2)

SHARED_JS = f"""// 16:9 OpenFilm Three.js Shared Shader, Planetary World, Voyager 1 & Kinetic HUD Engine
// Production: "HOW FAR IS ONE LIGHT-DAY? (VOYAGER 1)" (1920x1080)
export const W = 1920;
export const H = 1080;

export let BEATS = {beats_json_str};

export function setBeats(b) {{
  if (b && typeof b === 'object') {{
    BEATS = b;
  }}
  return BEATS;
}}

export async function loadBeats(url = '../beats.json') {{
  try {{
    const res = await fetch(url);
    if (res && res.ok) {{
      const data = await res.json();
      if (data && typeof data === 'object') {{
        BEATS = data;
      }}
    }}
  }} catch (_) {{
    // Fallback to embedded BEATS if fetch is unavailable
  }}
  return BEATS;
}}

// =========================================================================
// DETERMINISTIC MATH & 3D FBM NOISE
// =========================================================================
export const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const invlerp = (a, b, v) => clamp((v - a) / Math.max(1e-6, b - a));
export const smoothstep = (e0, e1, x) => {{
  const t = clamp((x - e0) / Math.max(1e-6, e1 - e0));
  return t * t * (3 - 2 * t);
}};
export const easeOutCubic = x => 1 - Math.pow(1 - clamp(x), 3);
export const easeInOutCubic = x => {{
  const t = clamp(x);
  return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
}};

export function hash(n) {{
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453123;
  return s - Math.floor(s);
}}

function hash3(ix, iy, iz, seed = 0) {{
  const s = Math.sin(ix * 127.1 + iy * 311.7 + iz * 74.7 + seed * 19.3) * 43758.5453123;
  return s - Math.floor(s);
}}

function noise3(x, y, z, seed = 0) {{
  const ix = Math.floor(x), iy = Math.floor(y), iz = Math.floor(z);
  const fx = x - ix, fy = y - iy, fz = z - iz;
  const u = fx * fx * (3 - 2 * fx);
  const v = fy * fy * (3 - 2 * fy);
  const w = fz * fz * (3 - 2 * fz);
  const c000 = hash3(ix, iy, iz, seed),     c100 = hash3(ix + 1, iy, iz, seed);
  const c010 = hash3(ix, iy + 1, iz, seed), c110 = hash3(ix + 1, iy + 1, iz, seed);
  const c001 = hash3(ix, iy, iz + 1, seed), c101 = hash3(ix + 1, iy, iz + 1, seed);
  const c011 = hash3(ix, iy + 1, iz + 1, seed), c111 = hash3(ix + 1, iy + 1, iz + 1, seed);
  return lerp(
    lerp(lerp(c000, c100, u), lerp(c010, c110, u), v),
    lerp(lerp(c001, c101, u), lerp(c011, c111, u), v),
    w
  );
}}

function fbm3(x, y, z, seed = 0, oct = 5) {{
  let s = 0, a = 0.5, f = 1.0, norm = 0;
  for (let i = 0; i < oct; i++) {{
    s += a * noise3(x * f, y * f, z * f, seed + i * 7.13);
    norm += a;
    a *= 0.5;
    f *= 2.04;
  }}
  return s / norm;
}}

export function getSpeechLevel(absT, beatsObj = BEATS) {{
  const b = (beatsObj && typeof beatsObj === 'object') ? beatsObj : BEATS;
  const lines = b && Array.isArray(b.lines) ? b.lines : [];
  for (let i = 0; i < lines.length; i++) {{
    const ln = lines[i];
    if (absT >= ln.start && absT <= ln.end) {{
      const dur = Math.max(0.1, (ln.duration ?? (ln.end - ln.start)));
      const u = (absT - ln.start) / dur;
      const env = smoothstep(0.0, 0.08, u) * (1 - smoothstep(0.90, 1.0, u));
      const syllable = 0.45 + 0.55 * Math.abs(Math.sin(absT * 14.5 + Math.sin(absT * 6.2)));
      return clamp(env * syllable);
    }}
  }}
  const caps = b && Array.isArray(b.captions) ? b.captions : [];
  for (let i = 0; i < caps.length; i++) {{
    const cap = caps[i];
    if (absT >= cap.start && absT <= cap.end) {{
      const dur = Math.max(0.1, cap.end - cap.start);
      const u = (absT - cap.start) / dur;
      const env = smoothstep(0.0, 0.08, u) * (1 - smoothstep(0.90, 1.0, u));
      const syllable = 0.45 + 0.55 * Math.abs(Math.sin(absT * 14.5 + Math.sin(absT * 6.2)));
      return clamp(env * syllable);
    }}
  }}
  return 0;
}}

// =========================================================================
// PROCEDURAL PLANETARY TEXTURE & FRESNEL ATMOSPHERE BUILDER
// =========================================================================
function buildCraterList(count, seed) {{
  const list = [];
  for (let i = 0; i < count; i++) {{
    const u = hash(i * 3.17 + seed * 1.3);
    const v = hash(i * 7.91 + seed * 2.9);
    const theta = u * Math.PI * 2;
    const cosP = 2 * v - 1;
    const sinP = Math.sqrt(Math.max(0, 1 - cosP * cosP));
    const rad = lerp(0.055, 0.24, Math.pow(hash(i * 11.43 + seed), 2.1));
    list.push({{
      x: sinP * Math.cos(theta),
      y: cosP,
      z: sinP * Math.sin(theta),
      rad,
      depth: lerp(0.45, 1.0, hash(i * 17.3 + seed))
    }});
  }}
  return list;
}}

function evalCraterField(nx, ny, nz, craters) {{
  let delta = 0;
  let rim = 0;
  for (let i = 0; i < craters.length; i++) {{
    const c = craters[i];
    const dot = nx * c.x + ny * c.y + nz * c.z;
    if (dot < 0.85) continue;
    const ang = Math.acos(clamp(dot, -1, 1));
    if (ang < c.rad * 1.45) {{
      const q = ang / c.rad;
      if (q < 0.85) {{
        const bowl = (1 - (q / 0.85) * (q / 0.85)) * c.depth;
        delta -= bowl * 0.52;
      }} else {{
        const r = Math.exp(-Math.pow((q - 0.96) / 0.16, 2)) * c.depth;
        delta += r * 0.26;
        rim = Math.max(rim, r);
      }}
    }}
  }}
  return {{ delta, rim }};
}}

function makeFresnelMat(THREE, colorHex, power, scale, side, opacity) {{
  return new THREE.ShaderMaterial({{
    uniforms: {{
      glowColor: {{ value: new THREE.Color(colorHex) }},
      fPower: {{ value: power }},
      fScale: {{ value: scale }},
      fOpacity: {{ value: opacity }},
    }},
    vertexShader: `
      varying vec3 vNormal;
      varying vec3 vViewPos;
      void main() {{
        vNormal = normalize(normalMatrix * normal);
        vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
        vViewPos = -mvPosition.xyz;
        gl_Position = projectionMatrix * mvPosition;
      }}
    `,
    fragmentShader: `
      uniform vec3 glowColor;
      uniform float fPower;
      uniform float fScale;
      uniform float fOpacity;
      varying vec3 vNormal;
      varying vec3 vViewPos;
      void main() {{
        vec3 n = normalize(vNormal);
        vec3 v = normalize(vViewPos);
        float ndv = fScale > 0.0 ? dot(n, v) : dot(-n, v);
        float rim = pow(clamp(abs(fScale) - ndv, 0.0, 1.0), fPower);
        gl_FragColor = vec4(glowColor, rim * fOpacity);
      }}
    `,
    side,
    blending: THREE.AdditiveBlending,
    transparent: true,
    depthWrite: false,
  }});
}}

const _PRELOADED_IMGS = {{}};
const _TEX_MODES = ['earth', 'mars', 'moon', 'jupiter', 'saturn'];
if (typeof Image !== 'undefined' && typeof window !== 'undefined') {{
  for (const m of _TEX_MODES) {{
    const sufs = ['col', 'rgh', 'bmp'];
    if (m === 'earth') sufs.push('cld');
    for (const s of sufs) {{
      const k = `${{m}}_${{s}}`;
      const im = new Image();
      im.src = `../assets/textures/${{k}}.png`;
      _PRELOADED_IMGS[k] = im;
    }}
  }}
  const ringIm = new Image();
  ringIm.src = '../assets/textures/saturn_ring.png';
  _PRELOADED_IMGS['saturn_ring'] = ringIm;
}}

function loadPrebakedPng(THREE, key, isSrgb) {{
  const url = `../assets/textures/${{key}}.png`;
  const im = _PRELOADED_IMGS[key];
  if (im && im.complete && im.naturalWidth > 0) {{
    const tex = new THREE.Texture(im);
    if (isSrgb) tex.colorSpace = THREE.SRGBColorSpace;
    tex.needsUpdate = true;
    return tex;
  }}
  const loader = new THREE.TextureLoader();
  const tex = loader.load(url, (t) => {{ t.needsUpdate = true; }});
  if (isSrgb) tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}}

function buildSaturnRingTexture(THREE) {{
  if (typeof Image !== 'undefined' && typeof window !== 'undefined' && typeof THREE.TextureLoader === 'function') {{
    return loadPrebakedPng(THREE, 'saturn_ring', true);
  }}

  const size = 1024;
  const cv = document.createElement('canvas');
  cv.width = size;
  cv.height = size;
  const cx = cv.getContext('2d');
  const img = cx.createImageData(size, size);

  const innerFrac = 1.28 / 2.42;

  for (let py = 0; py < size; py++) {{
    const dy = ((py + 0.5) / size) * 2.0 - 1.0;
    for (let px = 0; px < size; px++) {{
      const dx = ((px + 0.5) / size) * 2.0 - 1.0;
      const r = Math.hypot(dx, dy);
      const idx = (py * size + px) * 4;

      if (r < innerFrac - 0.008 || r > 1.0) {{
        img.data[idx] = 0;
        img.data[idx + 1] = 0;
        img.data[idx + 2] = 0;
        img.data[idx + 3] = 0;
        continue;
      }}

      const t = clamp((r - innerFrac) / (1.0 - innerFrac), 0, 1);
      const ang = Math.atan2(dy, dx);

      const wave1 = 0.5 + 0.5 * Math.sin(t * 240.0);
      const wave2 = 0.5 + 0.5 * Math.sin(t * 530.0 + 1.17);
      const wave3 = 0.5 + 0.5 * Math.cos(t * 92.0 - 0.4);
      const ringlet = wave1 * 0.50 + wave2 * 0.30 + wave3 * 0.20;
      const azim = 0.96 + 0.04 * Math.sin(ang * 4.0 + t * 26.0);

      let rr = 220, gg = 204, bb = 174, aa = 0.0;

      if (t < 0.155) {{
        // C Ring (faint dusky crepe ring)
        const cFade = smoothstep(0.0, 0.035, t);
        rr = lerp(138, 168, ringlet);
        gg = lerp(124, 152, ringlet);
        bb = lerp(108, 134, ringlet);
        aa = cFade * lerp(0.08, 0.26, ringlet);
      }} else if (t < 0.562) {{
        // B Ring (bright dense icy/cream ring)
        const bEnv = smoothstep(0.15, 0.19, t) * (1.0 - smoothstep(0.552, 0.564, t));
        rr = lerp(206, 246, ringlet);
        gg = lerp(186, 232, ringlet);
        bb = lerp(152, 202, ringlet);
        aa = bEnv * lerp(0.64, 0.94, ringlet);
      }} else if (t < 0.635) {{
        // Cassini Division (sharp dark gap)
        const wallL = 1.0 - smoothstep(0.560, 0.573, t);
        const wallR = smoothstep(0.623, 0.638, t);
        const wall = Math.max(wallL, wallR);
        rr = lerp(96, 188, wall);
        gg = lerp(92, 174, wall);
        bb = lerp(96, 154, wall);
        aa = lerp(0.025, 0.46, wall);
      }} else if (t < 0.945) {{
        // A Ring + narrow Encke Gap around t = 0.872
        const aEnv = smoothstep(0.630, 0.644, t) * (1.0 - smoothstep(0.935, 0.948, t));
        const encke = 1.0 - Math.exp(-Math.pow((t - 0.872) / 0.0065, 2));
        rr = lerp(194, 228, ringlet);
        gg = lerp(180, 216, ringlet);
        bb = lerp(158, 194, ringlet);
        aa = aEnv * encke * lerp(0.42, 0.70, ringlet);
      }} else {{
        // F Ring narrow outer shepherd filament
        const fRing = Math.exp(-Math.pow((t - 0.972) / 0.0075, 2));
        rr = 224; gg = 212; bb = 190;
        aa = fRing * 0.34;
      }}

      const outerFade = 1.0 - smoothstep(0.985, 1.0, t);
      img.data[idx] = Math.round(clamp(rr * azim, 0, 255));
      img.data[idx + 1] = Math.round(clamp(gg * azim, 0, 255));
      img.data[idx + 2] = Math.round(clamp(bb * azim, 0, 255));
      img.data[idx + 3] = Math.round(clamp(aa * outerFade * 255, 0, 255));
    }}
  }}

  cx.putImageData(img, 0, 0);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}}

function evalJupiterBand(latW) {{
  // Smooth multi-band Jovian zonal color profile
  const belts = [
    {{ c: 0.00,  w: 0.095, col: [242, 228, 202], alt: 0.88 }}, // Equatorial Zone (ivory cream)
    {{ c: 0.17,  w: 0.065, col: [164, 84,  44],  alt: 0.28 }}, // North Equatorial Belt (rust)
    {{ c: -0.18, w: 0.072, col: [158, 76,  38],  alt: 0.25 }}, // South Equatorial Belt (rust)
    {{ c: 0.30,  w: 0.055, col: [236, 214, 178], alt: 0.78 }}, // North Tropical Zone (cream)
    {{ c: -0.32, w: 0.055, col: [232, 208, 170], alt: 0.75 }}, // South Tropical Zone (cream)
    {{ c: 0.43,  w: 0.050, col: [196, 134, 78],  alt: 0.45 }}, // North Temperate Belt (ochre)
    {{ c: -0.45, w: 0.052, col: [188, 126, 72],  alt: 0.44 }}, // South Temperate Belt (ochre)
    {{ c: 0.56,  w: 0.052, col: [224, 192, 148], alt: 0.65 }}, // N. Temperate Zone
    {{ c: -0.58, w: 0.052, col: [218, 186, 142], alt: 0.62 }}, // S. Temperate Zone
    {{ c: 0.68,  w: 0.055, col: [168, 124, 88],  alt: 0.40 }}, // High-N Belt
    {{ c: -0.70, w: 0.055, col: [162, 120, 86],  alt: 0.38 }}, // High-S Belt
  ];

  let wSum = 0.001;
  let r = 0, g = 0, b = 0, alt = 0;
  for (let i = 0; i < belts.length; i++) {{
    const bd = belts[i];
    const d = (latW - bd.c) / bd.w;
    const wt = Math.exp(-d * d * 0.9);
    r += bd.col[0] * wt;
    g += bd.col[1] * wt;
    b += bd.col[2] * wt;
    alt += bd.alt * wt;
    wSum += wt;
  }}

  const polar = smoothstep(0.68, 0.92, Math.abs(latW));
  const br = lerp(r / wSum, 122, polar);
  const bg = lerp(g / wSum, 114, polar);
  const bb = lerp(b / wSum, 108, polar);
  const bAlt = lerp(alt / wSum, 0.45, polar);
  return {{ r: br, g: bg, b: bb, alt: bAlt }};
}}

function evalSaturnBand(latW) {{
  const belts = [
    {{ c: 0.00,  w: 0.14, col: [246, 231, 194], alt: 0.85 }}, // Equatorial bright cream-gold
    {{ c: 0.22,  w: 0.09, col: [214, 184, 128], alt: 0.55 }}, // N. Tropical butterscotch
    {{ c: -0.22, w: 0.09, col: [218, 188, 132], alt: 0.56 }}, // S. Tropical butterscotch
    {{ c: 0.38,  w: 0.08, col: [236, 214, 166], alt: 0.72 }}, // Mid-N champagne
    {{ c: -0.38, w: 0.08, col: [234, 210, 162], alt: 0.70 }}, // Mid-S champagne
    {{ c: 0.54,  w: 0.09, col: [198, 166, 110], alt: 0.48 }}, // N. Temperate ochre
    {{ c: -0.54, w: 0.09, col: [196, 164, 108], alt: 0.48 }}, // S. Temperate ochre
    {{ c: 0.70,  w: 0.08, col: [176, 156, 118], alt: 0.44 }},
    {{ c: -0.70, w: 0.08, col: [174, 154, 116], alt: 0.44 }},
  ];

  let wSum = 0.001;
  let r = 0, g = 0, b = 0, alt = 0;
  for (let i = 0; i < belts.length; i++) {{
    const bd = belts[i];
    const d = (latW - bd.c) / bd.w;
    const wt = Math.exp(-d * d * 0.85);
    r += bd.col[0] * wt;
    g += bd.col[1] * wt;
    b += bd.col[2] * wt;
    alt += bd.alt * wt;
    wSum += wt;
  }}

  const polar = smoothstep(0.72, 0.94, Math.abs(latW));
  return {{
    r: lerp(r / wSum, 132, polar),
    g: lerp(g / wSum, 138, polar),
    b: lerp(b / wSum, 122, polar),
    alt: lerp(alt / wSum, 0.42, polar),
  }};
}}

function buildPlanetTextures(THREE, mode, seed) {{
  // Fast zero-CPU path in browser: load pre-baked high-res PNG textures!
  if (typeof Image !== 'undefined' && typeof window !== 'undefined' && typeof THREE.TextureLoader === 'function') {{
    const texKey = _TEX_MODES.includes(mode) ? mode : 'earth';
    return {{
      map: loadPrebakedPng(THREE, `${{texKey}}_col`, true),
      roughnessMap: loadPrebakedPng(THREE, `${{texKey}}_rgh`, false),
      bumpMap: loadPrebakedPng(THREE, `${{texKey}}_bmp`, false),
      cloudMap: texKey === 'earth' ? loadPrebakedPng(THREE, 'earth_cld', true) : null,
      emissiveMap: null,
    }};
  }}

  const isGas = (mode === 'jupiter' || mode === 'saturn');
  const tw = isGas ? 1024 : 768;
  const th = isGas ? 512 : 384;

  const cCol = document.createElement('canvas'); cCol.width = tw; cCol.height = th;
  const cRgh = document.createElement('canvas'); cRgh.width = tw; cRgh.height = th;
  const cBmp = document.createElement('canvas'); cBmp.width = tw; cBmp.height = th;
  const cCld = mode === 'earth' ? document.createElement('canvas') : null;
  if (cCld) {{ cCld.width = tw; cCld.height = th; }}

  const gCol = cCol.getContext('2d'), imgCol = gCol.createImageData(tw, th);
  const gRgh = cRgh.getContext('2d'), imgRgh = gRgh.createImageData(tw, th);
  const gBmp = cBmp.getContext('2d'), imgBmp = gBmp.createImageData(tw, th);
  const gCld = cCld ? cCld.getContext('2d') : null;
  const imgCld = gCld ? gCld.createImageData(tw, th) : null;

  const craters = (mode === 'mars' || mode === 'moon')
    ? buildCraterList(mode === 'moon' ? 42 : 26, seed + (mode === 'moon' ? 301 : 107))
    : null;

  const grsLon = 1.15;
  const grsLat = -0.375;

  for (let y = 0; y < th; y++) {{
    const v = y / (th - 1);
    const phi = v * Math.PI;
    const sinP = Math.sin(phi), cosP = Math.cos(phi);
    const lat = Math.abs(cosP);

    for (let x = 0; x < tw; x++) {{
      const u = x / tw;
      const theta = u * Math.PI * 2;
      const nx = sinP * Math.cos(theta);
      const ny = cosP;
      const nz = sinP * Math.sin(theta);

      const idx = (y * tw + x) * 4;
      let r = 128, g = 128, b = 128, rough = 180, bump = 128;

      if (mode === 'earth') {{
        const cont = fbm3(nx * 2.15, ny * 2.15, nz * 2.15, seed, 5);
        const ridge = fbm3(nx * 7.5, ny * 7.5, nz * 7.5, seed + 51, 4);
        const elev = cont * 0.82 + ridge * 0.18;

        if (lat > 0.84 - ridge * 0.09) {{
          r = 228; g = 238; b = 248; rough = 175; bump = 170;
        }} else if (elev > 0.505) {{
          const dry = fbm3(nx * 3.6 + 4.1, ny * 3.6, nz * 3.6, seed + 99, 3);
          const aridity = clamp((0.66 - lat) * 1.45) * smoothstep(0.42, 0.65, dry);
          const peak = smoothstep(0.66, 0.82, elev);
          r = lerp(lerp(36, 174, aridity), 214, peak) + ridge * 26;
          g = lerp(lerp(114, 138, aridity), 218, peak) + ridge * 18;
          b = lerp(lerp(46, 86, aridity), 226, peak) + ridge * 12;
          rough = 222;
          bump = clamp((elev - 0.49) * 4.4, 0, 1) * 245;
        }} else {{
          const shelf = smoothstep(0.43, 0.505, elev);
          r = lerp(5, 24, shelf);
          g = lerp(28, 96, shelf);
          b = lerp(84, 158, shelf);
          rough = 46;
          bump = 12;
        }}

        if (imgCld) {{
          const swirl = fbm3(nx * 2.8, ny * 3.6, nz * 2.8, seed + 177, 3) * 0.65;
          const cld = fbm3(nx * 4.1 + swirl, ny * 5.6, nz * 4.1 - swirl, seed + 140, 4);
          const ca = Math.round(smoothstep(0.48, 0.72, cld) * 212);
          imgCld.data[idx] = 248;
          imgCld.data[idx + 1] = 251;
          imgCld.data[idx + 2] = 255;
          imgCld.data[idx + 3] = ca;
        }}
      }} else if (mode === 'mars') {{
        const macro = fbm3(nx * 2.3, ny * 2.3, nz * 2.3, seed, 5);
        const micro = fbm3(nx * 9.5, ny * 9.5, nz * 9.5, seed + 44, 4);
        const cr = evalCraterField(nx, ny, nz, craters);

        const canWarp = (fbm3(nx * 5.0, ny * 5.0, nz * 5.0, seed + 88, 3) - 0.5) * 0.14;
        const canLon = smoothstep(1.05, 1.38, theta) * (1 - smoothstep(2.38, 2.75, theta));
        const canLat = Math.exp(-Math.pow((ny + canWarp - 0.04) / 0.042, 2));
        const canyon = canLon * canLat;

        const elev = clamp(macro * 0.72 + micro * 0.28 + cr.delta * 0.35 - canyon * 0.42, 0, 1);

        if (lat > 0.87 - micro * 0.06) {{
          r = 236; g = 224; b = 218; rough = 185; bump = 185;
        }} else {{
          const basalt = smoothstep(0.32, 0.54, macro);
          r = lerp(92, 206, basalt) + micro * 38 - canyon * 72 + cr.rim * 28;
          g = lerp(42, 92, basalt) + micro * 22 - canyon * 40 + cr.rim * 16;
          b = lerp(30, 46, basalt) + micro * 12 - canyon * 20;
          rough = 228;
          bump = clamp(elev * 245, 0, 255);
        }}
      }} else if (mode === 'moon') {{
        const maria = fbm3(nx * 1.9, ny * 1.9, nz * 1.9, seed, 4);
        const grain = fbm3(nx * 11.5, ny * 11.5, nz * 11.5, seed + 61, 4);
        const cr = evalCraterField(nx, ny, nz, craters);
        const isMare = smoothstep(0.46, 0.56, maria);
        const base = lerp(74, 168, isMare) + grain * 36 + cr.delta * 46 + cr.rim * 42;
        r = base; g = base * 1.01; b = base * 1.03;
        rough = 238;
        bump = clamp(128 + cr.delta * 135 + grain * 42 - (1 - isMare) * 28, 0, 255);
      }} else if (mode === 'jupiter') {{
        const jet = fbm3(nx * 3.4, ny * 13.5, nz * 3.4, seed + 19, 4) - 0.5;
        const turb = fbm3(nx * 10.5 + jet * 1.4, ny * 26.0, nz * 10.5 - jet * 1.4, seed + 53, 4) - 0.5;
        const micro = fbm3(nx * 24.0, ny * 40.0, nz * 24.0, seed + 97, 3) - 0.5;

        // Great Red Spot deflection + anticyclonic vortex
        let dLon = theta - grsLon;
        while (dLon > Math.PI) dLon -= Math.PI * 2;
        while (dLon < -Math.PI) dLon += Math.PI * 2;
        const dLat = ny - grsLat;
        const q = Math.hypot(dLon / 0.25, dLat / 0.13);

        const latW = ny + jet * 0.055 + turb * 0.022 + (q < 1.6 ? Math.sign(dLat) * Math.exp(-q * 1.5) * 0.032 : 0);
        const band = evalJupiterBand(latW);

        // Festoons & turbulent white/blue-grey ovals along equatorial borders
        const festoon = Math.exp(-Math.pow((ny - 0.095) / 0.035, 2)) * smoothstep(0.56, 0.78, fbm3(nx * 7.5, ny * 14.0, nz * 7.5, seed + 131, 3));
        r = band.r + turb * 28 + micro * 16 - festoon * 46;
        g = band.g + turb * 20 + micro * 12 - festoon * 28;
        b = band.b + turb * 14 + micro * 8 + festoon * 12;

        let bHeight = band.alt + turb * 0.16 + micro * 0.08;

        if (q < 1.38) {{
          const collar = Math.exp(-Math.pow((q - 1.04) / 0.18, 2));
          r = lerp(r, 238, collar * 0.55);
          g = lerp(g, 218, collar * 0.55);
          b = lerp(b, 192, collar * 0.55);

          if (q < 1.02) {{
            const coreMix = 1.0 - smoothstep(0.68, 1.02, q);
            const swirlAng = Math.atan2(dLat / 0.13, dLon / 0.25) + (1.0 - q) * 4.2;
            const spiral = 0.5 + 0.5 * Math.sin(swirlAng * 3.0 + q * 11.0 + turb * 4.0);
            const grsR = lerp(176, 224, spiral) + (1.0 - q) * 14;
            const grsG = lerp(64, 108, spiral) + (1.0 - q) * 8;
            const grsB = lerp(38, 66, spiral);
            r = lerp(r, grsR, coreMix);
            g = lerp(g, grsG, coreMix);
            b = lerp(b, grsB, coreMix);
            bHeight += coreMix * (0.22 + 0.12 * spiral);
          }}
        }}

        rough = Math.round(lerp(222, 184, clamp(bHeight, 0, 1)));
        bump = Math.round(clamp(78 + bHeight * 142, 0, 255));
      }} else if (mode === 'saturn') {{
        const haze = fbm3(nx * 2.5, ny * 11.0, nz * 2.5, seed + 29, 4) - 0.5;
        const fine = fbm3(nx * 8.5, ny * 24.0, nz * 8.5, seed + 67, 3) - 0.5;
        const hex = ny > 0.84 ? Math.cos(theta * 6.0) * 0.014 * smoothstep(0.84, 0.94, ny) : 0;
        const latW = ny + haze * 0.018 + fine * 0.008 + hex;
        const band = evalSaturnBand(latW);

        r = band.r + haze * 16 + fine * 9;
        g = band.g + haze * 14 + fine * 8;
        b = band.b + haze * 10 + fine * 6;
        rough = Math.round(lerp(224, 198, clamp(band.alt, 0, 1)));
        bump = Math.round(clamp(96 + band.alt * 92 + fine * 20, 0, 255));
      }}

      imgCol.data[idx] = Math.round(clamp(r, 0, 255));
      imgCol.data[idx + 1] = Math.round(clamp(g, 0, 255));
      imgCol.data[idx + 2] = Math.round(clamp(b, 0, 255));
      imgCol.data[idx + 3] = 255;

      imgRgh.data[idx] = rough; imgRgh.data[idx + 1] = rough; imgRgh.data[idx + 2] = rough; imgRgh.data[idx + 3] = 255;
      imgBmp.data[idx] = bump; imgBmp.data[idx + 1] = bump; imgBmp.data[idx + 2] = bump; imgBmp.data[idx + 3] = 255;
    }}
  }}

  gCol.putImageData(imgCol, 0, 0);
  gRgh.putImageData(imgRgh, 0, 0);
  gBmp.putImageData(imgBmp, 0, 0);

  const map = new THREE.CanvasTexture(cCol);
  map.colorSpace = THREE.SRGBColorSpace;
  const roughnessMap = new THREE.CanvasTexture(cRgh);
  const bumpMap = new THREE.CanvasTexture(cBmp);

  let cloudMap = null;
  if (gCld && imgCld) {{
    gCld.putImageData(imgCld, 0, 0);
    cloudMap = new THREE.CanvasTexture(cCld);
    cloudMap.colorSpace = THREE.SRGBColorSpace;
  }}

  return {{ map, roughnessMap, bumpMap, cloudMap, emissiveMap: null }};
}}

export function createPlanet(THREE, radius, mode = 'earth', seed = 11, opts = {{}}) {{
  const grp = new THREE.Group();
  const tex = buildPlanetTextures(THREE, mode, seed);

  const surfGeo = new THREE.SphereGeometry(radius, 64, 48);

  const matOpts = {{
    map: tex.map,
    roughnessMap: tex.roughnessMap,
    roughness: mode === 'earth' ? 0.86 : (mode === 'jupiter' || mode === 'saturn' ? 0.88 : 0.92),
    metalness: 0.04,
    bumpMap: tex.bumpMap,
    bumpScale: radius * ((mode === 'jupiter' || mode === 'saturn') ? 0.014 : 0.042),
  }};

  const surf = new THREE.Mesh(surfGeo, new THREE.MeshStandardMaterial(matOpts));
  if (mode === 'saturn') {{
    // Subtle oblate spheroid flattening of Saturn (~0.90 polar ratio)
    surf.scale.set(1.0, 0.905, 1.0);
  }} else if (mode === 'jupiter') {{
    surf.scale.set(1.0, 0.935, 1.0);
  }}
  grp.add(surf);

  let clouds = null;
  if (mode === 'earth' && tex.cloudMap) {{
    clouds = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.018, 48, 36),
      new THREE.MeshStandardMaterial({{
        map: tex.cloudMap,
        transparent: true,
        depthWrite: false,
        roughness: 0.96,
      }})
    );
    grp.add(clouds);
  }}

  // Dual-layer Fresnel Atmospheric Rim Shaders (FrontSide atmo + BackSide outerRim)
  let atmo = null;
  let outerRim = null;
  let rings = null;

  if (mode === 'earth') {{
    atmo = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.055, 48, 36),
      makeFresnelMat(THREE, 0x4EA8FF, 2.8, 1.0, THREE.FrontSide, 0.92)
    );
    outerRim = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.145, 40, 28),
      makeFresnelMat(THREE, 0x38BDF8, 3.6, -0.58, THREE.BackSide, 0.44)
    );
    grp.add(atmo, outerRim);
  }} else if (mode === 'mars') {{
    atmo = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.045, 48, 36),
      makeFresnelMat(THREE, 0xFF6B2B, 3.0, 1.0, THREE.FrontSide, 0.72)
    );
    outerRim = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.125, 40, 28),
      makeFresnelMat(THREE, 0xDC4A1D, 3.8, -0.56, THREE.BackSide, 0.34)
    );
    grp.add(atmo, outerRim);
  }} else if (mode === 'moon') {{
    atmo = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.028, 44, 32),
      makeFresnelMat(THREE, 0xE2E8F0, 3.8, 1.0, THREE.FrontSide, 0.46)
    );
    outerRim = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.08, 36, 24),
      makeFresnelMat(THREE, 0x94A3B8, 4.2, -0.54, THREE.BackSide, 0.18)
    );
    grp.add(atmo, outerRim);
  }} else if (mode === 'jupiter') {{
    atmo = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.045, 48, 36),
      makeFresnelMat(THREE, 0xF5B971, 2.9, 1.0, THREE.FrontSide, 0.76)
    );
    atmo.scale.set(1.0, 0.935, 1.0);
    outerRim = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.135, 40, 28),
      makeFresnelMat(THREE, 0xD97736, 3.7, -0.58, THREE.BackSide, 0.36)
    );
    outerRim.scale.set(1.0, 0.935, 1.0);
    grp.add(atmo, outerRim);
  }} else if (mode === 'saturn') {{
    atmo = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.044, 48, 36),
      makeFresnelMat(THREE, 0xFDE68A, 3.0, 1.0, THREE.FrontSide, 0.68)
    );
    atmo.scale.set(1.0, 0.905, 1.0);
    outerRim = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.13, 40, 28),
      makeFresnelMat(THREE, 0xD4A359, 3.8, -0.56, THREE.BackSide, 0.30)
    );
    outerRim.scale.set(1.0, 0.905, 1.0);
    grp.add(atmo, outerRim);

    const ringTex = buildSaturnRingTexture(THREE);
    const ringGeo = new THREE.RingGeometry(radius * 1.28, radius * 2.42, 128, 2);
    const ringMat = new THREE.MeshStandardMaterial({{
      map: ringTex,
      transparent: true,
      side: THREE.DoubleSide,
      depthWrite: false,
      roughness: 0.74,
      metalness: 0.05,
    }});
    rings = new THREE.Mesh(ringGeo, ringMat);
    rings.rotation.x = -Math.PI * 0.5;
    grp.add(rings);

    // Iconic 26.7° Saturnian axial tilt (ZXY order prevents wobble if rotation.y is animated)
    grp.rotation.order = 'ZXY';
    grp.rotation.z = opts.ringTilt ?? 0.466;
    grp.rotation.x = opts.ringPitch ?? 0.12;
  }}

  grp.userData = {{ surf, clouds, atmo, outerRim, rings, mode, radius }};
  return grp;
}}

// =========================================================================
// SCULPTED 3D VOYAGER 1 SPACECRAFT MODEL
// =========================================================================
function makeGoldenRecordTex(THREE) {{
  const cv = document.createElement('canvas');
  cv.width = 256;
  cv.height = 256;
  const cx = cv.getContext('2d');

  // Rich brushed gold-plated surface
  const bg = cx.createRadialGradient(128, 128, 8, 128, 128, 128);
  bg.addColorStop(0.0, '#FFF1A8');
  bg.addColorStop(0.45, '#F5C443');
  bg.addColorStop(0.85, '#C88D1B');
  bg.addColorStop(1.0, '#8C5B08');
  cx.fillStyle = bg;
  cx.fillRect(0, 0, 256, 256);

  // Concentric phonograph groove rings
  cx.strokeStyle = 'rgba(110, 68, 8, 0.42)';
  for (let r = 24; r <= 114; r += 6) {{
    cx.lineWidth = (r === 54 || r === 96) ? 2.2 : 1.0;
    cx.beginPath();
    cx.arc(128, 128, r, 0, Math.PI * 2);
    cx.stroke();
  }}

  // Pulsar map radial rays (lower-left quadrant homage)
  cx.strokeStyle = 'rgba(255, 246, 196, 0.85)';
  cx.lineWidth = 1.8;
  const px = 92, py = 152;
  for (let i = 0; i < 14; i++) {{
    const a = (i / 14) * Math.PI * 2 + 0.15;
    const len = 16 + hash(i * 5.7) * 28;
    cx.beginPath();
    cx.moveTo(px, py);
    cx.lineTo(px + Math.cos(a) * len, py + Math.sin(a) * len);
    cx.stroke();
  }}

  // Upper-right circle + hydrogen hyperfine symbol
  cx.beginPath();
  cx.arc(166, 92, 16, 0, Math.PI * 2);
  cx.stroke();
  cx.beginPath();
  cx.arc(166, 148, 10, 0, Math.PI * 2);
  cx.arc(192, 148, 10, 0, Math.PI * 2);
  cx.stroke();

  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}}

export function createVoyagerMesh(THREE, scale = 1.0) {{
  const root = new THREE.Group();

  // Shared materials
  const dishWhiteMat = new THREE.MeshStandardMaterial({{
    color: 0xF1F5F9,
    roughness: 0.42,
    metalness: 0.10,
    side: THREE.DoubleSide,
  }});
  const busDarkMat = new THREE.MeshStandardMaterial({{
    color: 0x1E2530,
    roughness: 0.48,
    metalness: 0.58,
  }});
  const foilGoldMat = new THREE.MeshStandardMaterial({{
    color: 0xEAB308,
    roughness: 0.30,
    metalness: 0.82,
    emissive: 0x78350F,
    emissiveIntensity: 0.18,
  }});
  const strutSilverMat = new THREE.MeshStandardMaterial({{
    color: 0xCBD5E1,
    roughness: 0.36,
    metalness: 0.72,
  }});
  const rtgBodyMat = new THREE.MeshStandardMaterial({{
    color: 0x262930,
    roughness: 0.56,
    metalness: 0.62,
    emissive: 0xFF5A1F,
    emissiveIntensity: 0.32,
  }});
  const rtgFinMat = new THREE.MeshStandardMaterial({{
    color: 0x3A2D28,
    roughness: 0.50,
    metalness: 0.55,
    emissive: 0xFF4500,
    emissiveIntensity: 0.42,
  }});

  // 1. 3.7m White Parabolic High-Gain Antenna Dish (radius = 1.85m, centered at +Y)
  const dishGroup = new THREE.Group();
  const dishRadius = 1.85;
  const lathePts = [];
  const segs = 22;
  for (let i = 0; i <= segs; i++) {{
    const u = i / segs;
    const r = u * dishRadius;
    const y = 0.34 + 0.42 * (u * u);
    lathePts.push(new THREE.Vector2(r, y));
  }}
  const dishGeo = new THREE.LatheGeometry(lathePts, 48);
  const dishMesh = new THREE.Mesh(dishGeo, dishWhiteMat);
  dishGroup.add(dishMesh);

  // Outer structural rim lip + central feed hub
  const rimTorus = new THREE.Mesh(
    new THREE.TorusGeometry(dishRadius, 0.032, 10, 48),
    dishWhiteMat
  );
  rimTorus.rotation.x = Math.PI * 0.5;
  rimTorus.position.y = 0.76;
  dishGroup.add(rimTorus);

  const feedHub = new THREE.Mesh(
    new THREE.CylinderGeometry(0.18, 0.24, 0.22, 16),
    strutSilverMat
  );
  feedHub.position.y = 0.44;
  dishGroup.add(feedHub);

  // Sub-reflector & Tripod Feed Struts above the parabolic dish focus
  const subReflectorY = 1.56;
  const subRef = new THREE.Mesh(
    new THREE.CylinderGeometry(0.24, 0.16, 0.14, 24),
    dishWhiteMat
  );
  subRef.position.y = subReflectorY;
  dishGroup.add(subRef);

  const subCap = new THREE.Mesh(
    new THREE.CylinderGeometry(0.12, 0.22, 0.08, 24),
    strutSilverMat
  );
  subCap.position.y = subReflectorY + 0.09;
  dishGroup.add(subCap);

  const upVec = new THREE.Vector3(0, 1, 0);
  for (let i = 0; i < 3; i++) {{
    const ang = (i / 3) * Math.PI * 2 + 0.35;
    const pStart = new THREE.Vector3(Math.cos(ang) * 1.48, 0.62, Math.sin(ang) * 1.48);
    const pEnd = new THREE.Vector3(Math.cos(ang) * 0.16, subReflectorY - 0.04, Math.sin(ang) * 0.16);
    const dir = new THREE.Vector3().subVectors(pEnd, pStart);
    const len = dir.length();
    const mid = new THREE.Vector3().addVectors(pStart, pEnd).multiplyScalar(0.5);

    const strut = new THREE.Mesh(
      new THREE.CylinderGeometry(0.024, 0.028, len, 8),
      strutSilverMat
    );
    strut.position.copy(mid);
    strut.quaternion.setFromUnitVectors(upVec, dir.clone().normalize());
    dishGroup.add(strut);
  }}
  root.add(dishGroup);

  // 2. Decagonal Bus Body (10-sided main electronics ring beneath dish)
  const busGroup = new THREE.Group();
  const busMain = new THREE.Mesh(
    new THREE.CylinderGeometry(0.92, 0.92, 0.48, 10),
    busDarkMat
  );
  busMain.position.y = 0.08;
  busGroup.add(busMain);

  // Top/bottom adapter collar connecting bus to HGA dish
  const busCollar = new THREE.Mesh(
    new THREE.CylinderGeometry(0.76, 0.88, 0.16, 10),
    strutSilverMat
  );
  busCollar.position.y = 0.34;
  busGroup.add(busCollar);

  // 10-bay louver & thermal blanket facets around decagon
  for (let i = 0; i < 10; i++) {{
    const a = (i / 10) * Math.PI * 2 + Math.PI / 10;
    const bay = new THREE.Mesh(
      new THREE.BoxGeometry(0.42, 0.32, 0.05),
      i % 3 === 0 ? foilGoldMat : strutSilverMat
    );
    bay.position.set(Math.sin(a) * 0.89, 0.08, Math.cos(a) * 0.89);
    bay.rotation.y = a;
    busGroup.add(bay);
  }}
  root.add(busGroup);

  // 3. Glowing Gold-Plated Circular Golden Record Plaque (mounted on +Z decagon face)
  const recordGroup = new THREE.Group();
  const recordTex = makeGoldenRecordTex(THREE);
  const recordMat = new THREE.MeshStandardMaterial({{
    map: recordTex,
    color: 0xFFD966,
    metalness: 0.90,
    roughness: 0.20,
    emissive: 0xFF9E1B,
    emissiveIntensity: 0.52,
  }});
  const recordRim = new THREE.Mesh(
    new THREE.CylinderGeometry(0.19, 0.19, 0.025, 32),
    foilGoldMat
  );
  recordRim.rotation.x = Math.PI * 0.5;
  recordGroup.add(recordRim);

  const recordFace = new THREE.Mesh(
    new THREE.CylinderGeometry(0.17, 0.17, 0.032, 32),
    recordMat
  );
  recordFace.rotation.x = Math.PI * 0.5;
  recordGroup.add(recordFace);

  recordGroup.position.set(0, 0.08, 0.935);
  root.add(recordGroup);

  // 4. Long Lattice Magnetometer Boom (extending along +X, ~9.2m truss)
  const magBoom = new THREE.Group();
  const magLen = 9.2;
  const magAngle = -0.06;
  const magBayCount = 18;
  const bayLen = magLen / magBayCount;
  const triR = 0.095;

  // 3 longitudinal longeron rods
  for (let k = 0; k < 3; k++) {{
    const la = (k / 3) * Math.PI * 2;
    const rod = new THREE.Mesh(
      new THREE.CylinderGeometry(0.011, 0.011, magLen, 6),
      strutSilverMat
    );
    rod.rotation.z = -Math.PI * 0.5;
    rod.position.set(magLen * 0.5, Math.cos(la) * triR, Math.sin(la) * triR);
    magBoom.add(rod);
  }}

  // Repeating triangular lattice cross-frames & diagonal bracing
  for (let b = 0; b <= magBayCount; b++) {{
    const bx = b * bayLen;
    for (let k = 0; k < 3; k++) {{
      const a0 = (k / 3) * Math.PI * 2;
      const a1 = ((k + 1) / 3) * Math.PI * 2;
      const p0 = new THREE.Vector3(bx, Math.cos(a0) * triR, Math.sin(a0) * triR);
      const p1 = new THREE.Vector3(bx, Math.cos(a1) * triR, Math.sin(a1) * triR);
      const d = new THREE.Vector3().subVectors(p1, p0);
      const brace = new THREE.Mesh(
        new THREE.CylinderGeometry(0.007, 0.007, d.length(), 5),
        strutSilverMat
      );
      brace.position.copy(p0).addScaledVector(d, 0.5);
      brace.quaternion.setFromUnitVectors(upVec, d.clone().normalize());
      magBoom.add(brace);

      if (b < magBayCount) {{
        const p2 = new THREE.Vector3(bx + bayLen, Math.cos(a1) * triR, Math.sin(a1) * triR);
        const dd = new THREE.Vector3().subVectors(p2, p0);
        const diag = new THREE.Mesh(
          new THREE.CylinderGeometry(0.006, 0.006, dd.length(), 5),
          strutSilverMat
        );
        diag.position.copy(p0).addScaledVector(dd, 0.5);
        diag.quaternion.setFromUnitVectors(upVec, dd.clone().normalize());
        magBoom.add(diag);
      }}
    }}
  }}

  // Mid-span & tip magnetometer canisters
  const magTip = new THREE.Mesh(
    new THREE.CylinderGeometry(0.075, 0.075, 0.24, 12),
    foilGoldMat
  );
  magTip.rotation.z = -Math.PI * 0.5;
  magTip.position.set(magLen + 0.12, 0, 0);
  magBoom.add(magTip);

  const magMid = new THREE.Mesh(
    new THREE.CylinderGeometry(0.065, 0.065, 0.18, 12),
    strutSilverMat
  );
  magMid.rotation.z = -Math.PI * 0.5;
  magMid.position.set(magLen * 0.56, 0, 0);
  magBoom.add(magMid);

  magBoom.position.set(0.88, 0.04, 0);
  magBoom.rotation.z = magAngle;
  root.add(magBoom);

  // 5. Science Boom + Scan Platform (extending toward -X / -Z)
  const scienceBoom = new THREE.Group();
  const sciRod = new THREE.Mesh(
    new THREE.CylinderGeometry(0.042, 0.056, 3.1, 10),
    strutSilverMat
  );
  sciRod.rotation.z = Math.PI * 0.5;
  sciRod.position.set(-1.55, 0, 0);
  scienceBoom.add(sciRod);

  // Cross-brace truss
  const sciBrace = new THREE.Mesh(
    new THREE.CylinderGeometry(0.022, 0.022, 2.7, 8),
    strutSilverMat
  );
  sciBrace.rotation.z = Math.PI * 0.5 + 0.16;
  sciBrace.position.set(-1.35, 0.22, 0);
  scienceBoom.add(sciBrace);

  // Scan Platform & Instrument Suite
  const scanPlatform = new THREE.Group();
  scanPlatform.position.set(-3.12, 0.04, 0);

  const platBase = new THREE.Mesh(
    new THREE.BoxGeometry(0.48, 0.36, 0.54),
    busDarkMat
  );
  scanPlatform.add(platBase);

  // Narrow-angle ISS telescope + wide-angle camera + UV/IRIS spectrometers
  const issBarrel = new THREE.Mesh(
    new THREE.CylinderGeometry(0.11, 0.12, 0.62, 16),
    dishWhiteMat
  );
  issBarrel.rotation.z = Math.PI * 0.5;
  issBarrel.position.set(-0.34, 0.12, 0.12);
  scanPlatform.add(issBarrel);

  const issLens = new THREE.Mesh(
    new THREE.CylinderGeometry(0.085, 0.085, 0.04, 16),
    new THREE.MeshStandardMaterial({{ color: 0x0F172A, metalness: 0.9, roughness: 0.1, emissive: 0x1E3A8A, emissiveIntensity: 0.25 }})
  );
  issLens.rotation.z = Math.PI * 0.5;
  issLens.position.set(-0.65, 0.12, 0.12);
  scanPlatform.add(issLens);

  const irisBox = new THREE.Mesh(
    new THREE.BoxGeometry(0.36, 0.22, 0.24),
    foilGoldMat
  );
  irisBox.position.set(-0.22, -0.06, -0.18);
  scanPlatform.add(irisBox);

  scienceBoom.add(scanPlatform);
  scienceBoom.position.set(-0.88, -0.02, -0.22);
  scienceBoom.rotation.y = 0.26;
  root.add(scienceBoom);

  // Twin V-shaped PRA/PWS whip antennas (6.4m sleek rods)
  const antennas = new THREE.Group();
  for (const sgn of [-1, 1]) {{
    const whip = new THREE.Mesh(
      new THREE.CylinderGeometry(0.009, 0.014, 6.2, 6),
      strutSilverMat
    );
    whip.rotation.z = sgn * 0.72;
    whip.rotation.x = 0.42;
    whip.position.set(sgn * 2.1, -1.65, -1.35);
    antennas.add(whip);
  }}
  root.add(antennas);

  // 6. Finned Plutonium-238 RTG Cylinder with Faint Warm Thermal Glow
  const rtg = new THREE.Group();
  const rtgArm = new THREE.Mesh(
    new THREE.CylinderGeometry(0.045, 0.055, 2.35, 10),
    strutSilverMat
  );
  rtgArm.rotation.z = Math.PI * 0.5;
  rtgArm.position.set(-1.18, 0, 0);
  rtg.add(rtgArm);

  // 3 stacked MHW-RTG nuclear cylindrical modules
  const rtgCore = new THREE.Mesh(
    new THREE.CylinderGeometry(0.21, 0.21, 1.38, 16),
    rtgBodyMat
  );
  rtgCore.rotation.z = Math.PI * 0.5;
  rtgCore.position.set(-2.55, 0, 0);
  rtg.add(rtgCore);

  // 8 radial cooling fins along the RTG cylinder
  for (let f = 0; f < 8; f++) {{
    const fa = (f / 8) * Math.PI * 2;
    const fin = new THREE.Mesh(
      new THREE.BoxGeometry(1.32, 0.022, 0.14),
      rtgFinMat
    );
    fin.position.set(-2.55, Math.sin(fa) * 0.24, Math.cos(fa) * 0.24);
    fin.rotation.x = -fa;
    rtg.add(fin);
  }}

  // Faint warm thermal infrared glow envelope around RTG
  const rtgGlowMat = new THREE.MeshBasicMaterial({{
    color: 0xFF6B2B,
    transparent: true,
    opacity: 0.16,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  }});
  const rtgGlow = new THREE.Mesh(
    new THREE.SphereGeometry(0.62, 20, 16),
    rtgGlowMat
  );
  rtgGlow.scale.set(1.85, 0.85, 0.85);
  rtgGlow.position.set(-2.55, 0, 0);
  rtg.add(rtgGlow);

  rtg.position.set(-0.78, -0.18, 0.58);
  rtg.rotation.y = -0.68;
  rtg.rotation.z = 0.22;
  root.add(rtg);

  if (scale !== 1.0) {{
    root.scale.setScalar(scale);
  }}

  root.userData = {{
    dish: dishGroup,
    bus: busGroup,
    goldenRecord: recordGroup,
    magBoom,
    scienceBoom,
    scanPlatform,
    antennas,
    rtg,
    rtgGlow,
  }};
  return root;
}}

// =========================================================================
// DETERMINISTIC 3D STARFIELD
// =========================================================================
export function createStarfield(THREE, count = 1800, minR = 50, maxR = 160) {{
  const pos = new Float32Array(count * 3);
  const cols = new Float32Array(count * 3);

  for (let i = 0; i < count; i++) {{
    const u = hash(i * 1.73 + 0.5);
    const v = hash(i * 3.91 + 1.2);
    const w = hash(i * 7.13 + 2.7);
    const theta = u * Math.PI * 2;
    const phi = Math.acos(2 * v - 1);
    const r = lerp(minR, maxR, w);

    pos[i * 3] = r * Math.sin(phi) * Math.cos(theta);
    pos[i * 3 + 1] = r * Math.cos(phi);
    pos[i * 3 + 2] = r * Math.sin(phi) * Math.sin(theta);

    const temp = hash(i * 11.73);
    const bright = lerp(0.55, 1.0, Math.pow(hash(i * 17.19), 1.4));
    if (temp > 0.72) {{
      cols[i * 3] = 1.0 * bright;
      cols[i * 3 + 1] = 0.84 * bright;
      cols[i * 3 + 2] = 0.65 * bright;
    }} else if (temp < 0.28) {{
      cols[i * 3] = 0.72 * bright;
      cols[i * 3 + 1] = 0.88 * bright;
      cols[i * 3 + 2] = 1.0 * bright;
    }} else {{
      cols[i * 3] = 0.96 * bright;
      cols[i * 3 + 1] = 0.97 * bright;
      cols[i * 3 + 2] = 1.0 * bright;
    }}
  }}

  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(cols, 3));

  const cv = document.createElement('canvas');
  cv.width = 32; cv.height = 32;
  const cx = cv.getContext('2d');
  const gr = cx.createRadialGradient(16, 16, 0, 16, 16, 16);
  gr.addColorStop(0.0, 'rgba(255,255,255,1.0)');
  gr.addColorStop(0.35, 'rgba(235,245,255,0.8)');
  gr.addColorStop(1.0, 'rgba(0,0,0,0)');
  cx.fillStyle = gr;
  cx.fillRect(0, 0, 32, 32);
  const starTex = new THREE.CanvasTexture(cv);
  starTex.colorSpace = THREE.SRGBColorSpace;

  return new THREE.Points(
    geo,
    new THREE.PointsMaterial({{
      size: 0.55,
      map: starTex,
      vertexColors: true,
      transparent: true,
      opacity: 0.92,
      blending: THREE.AdditiveBlending,
      depthWrite: false,
    }})
  );
}}

// =========================================================================
// 16:9 CINEMA HUD, TELEMETRY BADGES, SLAM CARDS & KINETIC CAPTIONS
// =========================================================================
function drawBadgePill(ctx, text, cx, cy, accent) {{
  ctx.save();
  ctx.font = '900 26px Jost, sans-serif';
  const tw = ctx.measureText(text).width;
  const pw = tw + 40;
  const ph = 46;
  const x = cx - pw * 0.5;
  const y = cy - ph * 0.5;

  ctx.shadowColor = accent;
  ctx.shadowBlur = 18;
  ctx.fillStyle = 'rgba(6, 10, 20, 0.90)';
  ctx.strokeStyle = accent;
  ctx.lineWidth = 2.0;
  ctx.beginPath();
  ctx.roundRect(x, y, pw, ph, 10);
  ctx.fill();
  ctx.shadowColor = 'transparent';
  ctx.stroke();

  ctx.fillStyle = accent;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, cx, cy + 1);
  ctx.restore();
  return pw;
}}

export function drawHUD(ctx, absT, beatsObj = BEATS, callout = null, opts = {{}}) {{
  // Graceful compatibility if caller passes (ctx, absT, callout, opts)
  let bObj = beatsObj;
  let cObj = callout;
  let oObj = opts;
  if (
    bObj &&
    typeof bObj === 'object' &&
    bObj.captions === undefined &&
    bObj.lines === undefined &&
    bObj.shots === undefined &&
    (bObj.title !== undefined || bObj.slam !== undefined || bObj.kicker !== undefined || bObj.numberTag !== undefined)
  ) {{
    oObj = callout || {{}};
    cObj = bObj;
    bObj = BEATS;
  }}
  const activeBeats = (bObj && typeof bObj === 'object') ? bObj : BEATS;
  const safeOpts = oObj || {{}};

  ctx.clearRect(0, 0, W, H);

  // 1. Subtle f/1.8 optical radial edge vignette
  const vig = ctx.createRadialGradient(W * 0.5, H * 0.5, W * 0.30, W * 0.5, H * 0.5, W * 0.64);
  vig.addColorStop(0.0, 'rgba(0, 0, 0, 0)');
  vig.addColorStop(1.0, 'rgba(2, 5, 14, 0.48)');
  ctx.fillStyle = vig;
  ctx.fillRect(0, 0, W, H);

  // 2. Top & bottom cinema letterbox gradient washes
  const topWash = ctx.createLinearGradient(0, 0, 0, 175);
  topWash.addColorStop(0.0, 'rgba(2, 4, 10, 0.76)');
  topWash.addColorStop(1.0, 'rgba(2, 4, 10, 0.0)');
  ctx.fillStyle = topWash;
  ctx.fillRect(0, 0, W, 175);

  const botWash = ctx.createLinearGradient(0, H - 260, 0, H);
  botWash.addColorStop(0.0, 'rgba(2, 4, 10, 0.0)');
  botWash.addColorStop(1.0, 'rgba(2, 4, 10, 0.86)');
  ctx.fillStyle = botWash;
  ctx.fillRect(0, H - 260, W, 260);

  // 3. Callout Overlay: Full-Frame Slam Shock Card OR Telemetry HUD
  if (cObj && (cObj.alpha === undefined || cObj.alpha > 0.02)) {{
    const alpha = clamp(cObj.alpha ?? 1.0);
    const accent = cObj.accent ?? safeOpts.accent ?? '#FF9E2C';
    ctx.save();
    ctx.globalAlpha = alpha;

    if (cObj.slam === true) {{
      // Full-frame dark/amber shock title card
      const slamY = cObj.y ?? H * 0.46;
      const slamScale = cObj.scale ?? 1.0;

      const bgWash = ctx.createRadialGradient(W * 0.5, slamY, 40, W * 0.5, slamY, W * 0.58);
      bgWash.addColorStop(0.0, 'rgba(18, 9, 4, 0.88)');
      bgWash.addColorStop(0.55, 'rgba(6, 8, 16, 0.78)');
      bgWash.addColorStop(1.0, 'rgba(2, 4, 10, 0.62)');
      ctx.fillStyle = bgWash;
      ctx.fillRect(0, 0, W, H);

      const bandH = 310;
      const bandG = ctx.createLinearGradient(0, slamY - bandH * 0.55, 0, slamY + bandH * 0.55);
      bandG.addColorStop(0.0, 'rgba(4, 6, 12, 0.0)');
      bandG.addColorStop(0.18, 'rgba(8, 8, 14, 0.88)');
      bandG.addColorStop(0.82, 'rgba(8, 8, 14, 0.88)');
      bandG.addColorStop(1.0, 'rgba(4, 6, 12, 0.0)');
      ctx.fillStyle = bandG;
      ctx.fillRect(0, slamY - bandH * 0.55, W, bandH * 1.1);

      ctx.save();
      ctx.translate(W * 0.5, slamY);
      ctx.scale(slamScale, slamScale);
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';

      if (cObj.kicker) {{
        ctx.font = '800 22px Jost, sans-serif';
        ctx.fillStyle = accent;
        ctx.fillText(String(cObj.kicker).toUpperCase(), 0, -104);
      }}

      const titleStr = String(cObj.title || '');
      let lines;
      if (titleStr.includes('\\n')) {{
        lines = titleStr.split('\\n').filter(Boolean);
      }} else if (titleStr.length > 20 && titleStr.includes(' ')) {{
        const words = titleStr.split(' ');
        const mid = Math.ceil(words.length / 2);
        lines = [words.slice(0, mid).join(' '), words.slice(mid).join(' ')];
      }} else {{
        lines = [titleStr];
      }}

      const sz = cObj.size ?? (lines.length > 1 ? 82 : 94);
      ctx.font = `900 ${{sz}}px Jost, sans-serif`;

      lines.forEach((ln, idx) => {{
        const ly = lines.length === 1 ? 0 : (idx === 0 ? -sz * 0.55 : sz * 0.55);
        const isHotLine = (lines.length > 1 && idx === lines.length - 1) || cObj.highlightAll;
        ctx.shadowColor = isHotLine ? accent : 'rgba(0, 0, 0, 0.95)';
        ctx.shadowBlur = isHotLine ? 30 : 22;
        ctx.fillStyle = isHotLine ? accent : '#FFFFFF';
        ctx.fillText(ln, 0, ly);
      }});
      ctx.shadowColor = 'transparent';

      if (cObj.numberTag) {{
        drawBadgePill(ctx, String(cObj.numberTag), 0, lines.length > 1 ? 116 : 86, accent);
      }} else if (cObj.sub) {{
        ctx.font = '700 28px Jost, sans-serif';
        ctx.fillStyle = 'rgba(226, 232, 240, 0.92)';
        ctx.fillText(String(cObj.sub), 0, lines.length > 1 ? 114 : 84);
      }}
      ctx.restore();
    }} else {{
      // Crisp 16:9 telemetry title + numeric badge callout
      const align = cObj.align ?? 'center';
      const x = cObj.x ?? (align === 'left' ? 92 : (align === 'right' ? W - 92 : W * 0.5));
      const y = cObj.y ?? 128;
      const sz = cObj.size ?? 62;

      const glowCx = align === 'left' ? x + 220 : (align === 'right' ? x - 220 : x);
      const sg = ctx.createRadialGradient(glowCx, y, 25, glowCx, y, 480);
      sg.addColorStop(0.0, 'rgba(3, 6, 14, 0.80)');
      sg.addColorStop(1.0, 'rgba(3, 6, 14, 0.0)');
      ctx.fillStyle = sg;
      ctx.fillRect(0, Math.max(0, y - 140), W, 280);

      ctx.textAlign = align;
      ctx.textBaseline = 'alphabetic';

      if (cObj.kicker) {{
        ctx.font = '800 19px Jost, sans-serif';
        ctx.fillStyle = accent;
        ctx.fillText(String(cObj.kicker).toUpperCase(), x, y - sz * 0.92);
      }}

      if (cObj.title) {{
        ctx.font = `900 ${{sz}}px Jost, sans-serif`;
        ctx.shadowColor = 'rgba(0, 0, 0, 0.94)';
        ctx.shadowBlur = 22;
        ctx.fillStyle = '#FFFFFF';
        ctx.fillText(String(cObj.title), x, y);
        ctx.shadowColor = 'transparent';
      }}

      const ruleW = 136;
      const ruleX = align === 'center' ? x - ruleW * 0.5 : (align === 'right' ? x - ruleW : x);
      ctx.fillStyle = accent;
      ctx.fillRect(ruleX, y + 14, ruleW, 3.5);

      if (cObj.sub) {{
        ctx.font = '600 23px Jost, sans-serif';
        ctx.fillStyle = 'rgba(226, 232, 240, 0.92)';
        ctx.fillText(String(cObj.sub), x, y + 48);
      }}

      if (cObj.numberTag) {{
        const tagY = cObj.sub ? y + 92 : y + 54;
        ctx.font = '900 26px Jost, sans-serif';
        const tagW = ctx.measureText(String(cObj.numberTag)).width + 40;
        const tagCx = align === 'center' ? x : (align === 'left' ? x + tagW * 0.5 : x - tagW * 0.5);
        drawBadgePill(ctx, String(cObj.numberTag), tagCx, tagY, accent);
      }}
    }}

    ctx.restore();
  }}

  // 4. Optional custom comparison charts / distance maps
  if (typeof safeOpts.customDraw === 'function') {{
    safeOpts.customDraw(ctx);
  }}

  // 5. Clean High-Contrast Widescreen Documentary Subtitles (centered at y = 988)
  //    Matches previous 16:9 cinema series: crisp white typography over subtle dark cinema scrim
  const caps = Array.isArray(activeBeats.captions) ? activeBeats.captions : [];
  let active = null;
  let activeIdx = -1;
  for (let i = 0; i < caps.length; i++) {{
    const nextStart = (i + 1 < caps.length) ? caps[i + 1].start : Infinity;
    const winStart = caps[i].start - 0.03;
    const winEnd = Math.min(caps[i].end + 0.08, nextStart - 0.01);
    if (absT >= winStart && absT <= winEnd) {{
      active = caps[i];
      activeIdx = i;
      break;
    }}
  }}

  if (active) {{
    const nextStart = (activeIdx + 1 < caps.length) ? caps[activeIdx + 1].start : Infinity;
    const winStart = active.start - 0.03;
    const winEnd = Math.min(active.end + 0.08, nextStart - 0.01);
    const fi = smoothstep(winStart, active.start + 0.06, absT);
    const fo = 1.0 - smoothstep(Math.max(active.end - 0.04, winEnd - 0.06), winEnd, absT);
    const capAlpha = Math.min(fi, fo);

    if (capAlpha > 0.02) {{
      const text = String(active.text || '');
      const cy = safeOpts.capY ?? 988;

      ctx.save();
      ctx.globalAlpha = capAlpha;
      ctx.font = '600 28px Jost, sans-serif';
      const tw = ctx.measureText(text).width;
      const maxTw = 1480;
      const textScale = tw > maxTw ? (maxTw / tw) : 1.0;
      const drawW = tw * textScale;
      const bw = Math.min(1560, drawW + 56);
      const bh = 50;
      const bx = (W - bw) * 0.5;
      const by = cy - bh * 0.5;

      ctx.shadowColor = 'rgba(0, 0, 0, 0.85)';
      ctx.shadowBlur = 22;
      ctx.shadowOffsetY = 5;

      ctx.beginPath();
      ctx.roundRect(bx, by, bw, bh, 10);
      ctx.fillStyle = 'rgba(3, 7, 14, 0.82)';
      ctx.fill();
      ctx.shadowColor = 'transparent';
      ctx.shadowOffsetY = 0;

      ctx.strokeStyle = 'rgba(255, 255, 255, 0.14)';
      ctx.lineWidth = 1.15;
      ctx.stroke();

      ctx.translate(W * 0.5, cy + 1);
      if (textScale < 1.0) ctx.scale(textScale, textScale);
      ctx.shadowColor = 'rgba(0, 0, 0, 0.96)';
      ctx.shadowBlur = 12;
      ctx.shadowOffsetY = 2;
      ctx.fillStyle = '#F8FAFC';
      ctx.textAlign = 'center';
      ctx.textBaseline = 'middle';
      ctx.fillText(text, 0, 0);
      ctx.restore();
    }}
  }}
}}
"""

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(SHARED_JS)

print("Generated 16:9 Voyager 1 shared.js ->", OUT_PATH, "size:", os.path.getsize(OUT_PATH))
