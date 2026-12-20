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

SHARED_JS = f"""// 16:9 OpenFilm Three.js Shared Shader, Planetary World & Kinetic HUD Engine
// Production: "WHAT IF EARTH COLLIDED WITH MARS?" (1920x1080)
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
const _TEX_MODES = ['earth', 'mars', 'moon', 'magma', 'asteroid'];
if (typeof Image !== 'undefined' && typeof window !== 'undefined') {{
  for (const m of _TEX_MODES) {{
    const sufs = ['col', 'rgh', 'bmp'];
    if (m === 'earth') sufs.push('cld');
    if (m === 'magma' || m === 'asteroid') sufs.push('emi');
    for (const s of sufs) {{
      const k = `${{m}}_${{s}}`;
      const im = new Image();
      im.src = `../assets/textures/${{k}}.png`;
      _PRELOADED_IMGS[k] = im;
    }}
  }}
}}

function buildPlanetTextures(THREE, mode, seed) {{
  // Fast zero-CPU path in browser: load pre-baked identical high-res PNG textures!
  if (typeof Image !== 'undefined' && typeof window !== 'undefined' && typeof THREE.TextureLoader === 'function') {{
    const loader = new THREE.TextureLoader();
    const loadPng = (suffix, isSrgb) => {{
      const url = `../assets/textures/${{mode}}_${{suffix}}.png`;
      const im = _PRELOADED_IMGS[`${{mode}}_${{suffix}}`];
      if (im && im.complete && im.naturalWidth > 0) {{
        const tex = new THREE.Texture(im);
        if (isSrgb) tex.colorSpace = THREE.SRGBColorSpace;
        tex.needsUpdate = true;
        return tex;
      }}
      const tex = loader.load(url, (t) => {{ t.needsUpdate = true; }});
      if (isSrgb) tex.colorSpace = THREE.SRGBColorSpace;
      return tex;
    }};
    return {{
      map: loadPng('col', true),
      roughnessMap: loadPng('rgh', false),
      bumpMap: loadPng('bmp', false),
      cloudMap: mode === 'earth' ? loadPng('cld', true) : null,
      emissiveMap: (mode === 'magma' || mode === 'asteroid') ? loadPng('emi', true) : null,
    }};
  }}

  const tw = mode === 'asteroid' ? 512 : 768;
  const th = mode === 'asteroid' ? 256 : 384;

  const cCol = document.createElement('canvas'); cCol.width = tw; cCol.height = th;
  const cRgh = document.createElement('canvas'); cRgh.width = tw; cRgh.height = th;
  const cBmp = document.createElement('canvas'); cBmp.width = tw; cBmp.height = th;
  const cCld = mode === 'earth' ? document.createElement('canvas') : null;
  const cEmi = (mode === 'magma' || mode === 'asteroid') ? document.createElement('canvas') : null;
  if (cCld) {{ cCld.width = tw; cCld.height = th; }}
  if (cEmi) {{ cEmi.width = tw; cEmi.height = th; }}

  const gCol = cCol.getContext('2d'), imgCol = gCol.createImageData(tw, th);
  const gRgh = cRgh.getContext('2d'), imgRgh = gRgh.createImageData(tw, th);
  const gBmp = cBmp.getContext('2d'), imgBmp = gBmp.createImageData(tw, th);
  const gCld = cCld ? cCld.getContext('2d') : null;
  const imgCld = gCld ? gCld.createImageData(tw, th) : null;
  const gEmi = cEmi ? cEmi.getContext('2d') : null;
  const imgEmi = gEmi ? gEmi.createImageData(tw, th) : null;

  const craters = (mode === 'mars' || mode === 'moon')
    ? buildCraterList(mode === 'moon' ? 42 : 26, seed + (mode === 'moon' ? 301 : 107))
    : null;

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
      let er = 0, eg = 0, eb = 0;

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

        // Valles Marineris equatorial tectonic canyon scar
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
      }} else if (mode === 'magma') {{
        const warp = fbm3(nx * 3.4, ny * 3.4, nz * 3.4, seed + 17, 4) * 0.72;
        const f1 = fbm3(nx * 4.2 + warp, ny * 4.2 - warp, nz * 4.2 + warp, seed, 5);
        const f2 = fbm3(nx * 8.6 - warp, ny * 8.6 + warp, nz * 8.6, seed + 93, 4);
        const ridge1 = 1.0 - Math.abs(f1 * 2.0 - 1.0);
        const ridge2 = 1.0 - Math.abs(f2 * 2.0 - 1.0);
        const crack = clamp(Math.pow(ridge1, 5.2) * 0.92 + Math.pow(ridge2, 6.8) * 0.65, 0, 1);
        const crustTex = fbm3(nx * 14.0, ny * 14.0, nz * 14.0, seed + 131, 3);

        // Obsidian crust plates vs molten fissure veins
        const heat = smoothstep(0.18, 0.88, crack);
        r = lerp(20 + crustTex * 24, 255, heat);
        g = lerp(14 + crustTex * 16, lerp(92, 238, crack), heat);
        b = lerp(18 + crustTex * 18, lerp(10, 145, Math.pow(crack, 2.4)), heat);
        rough = Math.round(lerp(215 - crustTex * 55, 58, heat));
        bump = Math.round(clamp((1 - heat) * (150 + crustTex * 95), 0, 255));

        const emi = smoothstep(0.14, 0.86, crack);
        er = Math.round(255 * emi);
        eg = Math.round(lerp(42, 224, Math.pow(emi, 1.5)) * emi);
        eb = Math.round(lerp(4, 128, Math.pow(emi, 3.0)) * emi);
      }} else {{
        // 'asteroid': charred dark-basalt + silicate scorch + subtle magma/entry-heat veins
        const rock = fbm3(nx * 5.2, ny * 5.2, nz * 5.2, seed, 5);
        const fine = fbm3(nx * 15.0, ny * 15.0, nz * 15.0, seed + 71, 3);
        const fissure = Math.pow(1.0 - Math.abs(fbm3(nx * 6.5, ny * 6.5, nz * 6.5, seed + 113, 4) * 2.0 - 1.0), 6.0);
        const shade = 28 + rock * 48 + fine * 26;
        r = shade * 1.08 + fissure * 185;
        g = shade * 0.98 + fissure * 68;
        b = shade * 0.92 + fissure * 14;
        rough = 235;
        bump = Math.round(clamp((rock * 0.65 + fine * 0.35 - fissure * 0.25) * 255, 0, 255));
        const emi = smoothstep(0.28, 0.95, fissure);
        er = Math.round(255 * emi);
        eg = Math.round(96 * emi);
        eb = Math.round(18 * emi);
      }}

      imgCol.data[idx] = Math.round(clamp(r, 0, 255));
      imgCol.data[idx + 1] = Math.round(clamp(g, 0, 255));
      imgCol.data[idx + 2] = Math.round(clamp(b, 0, 255));
      imgCol.data[idx + 3] = 255;

      imgRgh.data[idx] = rough; imgRgh.data[idx + 1] = rough; imgRgh.data[idx + 2] = rough; imgRgh.data[idx + 3] = 255;
      imgBmp.data[idx] = bump; imgBmp.data[idx + 1] = bump; imgBmp.data[idx + 2] = bump; imgBmp.data[idx + 3] = 255;

      if (imgEmi) {{
        imgEmi.data[idx] = er;
        imgEmi.data[idx + 1] = eg;
        imgEmi.data[idx + 2] = eb;
        imgEmi.data[idx + 3] = 255;
      }}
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

  let emissiveMap = null;
  if (gEmi && imgEmi) {{
    gEmi.putImageData(imgEmi, 0, 0);
    emissiveMap = new THREE.CanvasTexture(cEmi);
    emissiveMap.colorSpace = THREE.SRGBColorSpace;
  }}

  return {{ map, roughnessMap, bumpMap, cloudMap, emissiveMap }};
}}

function buildAsteroidGeometry(THREE, radius, seed) {{
  const geo = new THREE.IcosahedronGeometry(radius, 4);
  const pos = geo.attributes.position;
  const craters = buildCraterList(10, seed + 511);

  for (let i = 0; i < pos.count; i++) {{
    const vx = pos.getX(i), vy = pos.getY(i), vz = pos.getZ(i);
    const len = Math.max(1e-6, Math.hypot(vx, vy, vz));
    const nx = vx / len, ny = vy / len, nz = vz / len;

    const macro = fbm3(nx * 1.9, ny * 1.9, nz * 1.9, seed, 4) - 0.5;
    const crag = fbm3(nx * 5.8, ny * 5.8, nz * 5.8, seed + 37, 3) - 0.5;
    const cr = evalCraterField(nx, ny, nz, craters);

    const disp = 1.0 + macro * 0.44 + crag * 0.16 + cr.delta * 0.22;
    pos.setXYZ(
      i,
      nx * radius * disp * 1.22,
      ny * radius * disp * 0.86,
      nz * radius * disp * 0.96
    );
  }}
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  return geo;
}}

export function createPlanet(THREE, radius, mode = 'earth', seed = 11, opts = {{}}) {{
  const grp = new THREE.Group();
  const tex = buildPlanetTextures(THREE, mode, seed);

  const surfGeo = mode === 'asteroid'
    ? buildAsteroidGeometry(THREE, radius, seed)
    : new THREE.SphereGeometry(radius, 64, 48);

  const matOpts = {{
    map: tex.map,
    roughnessMap: tex.roughnessMap,
    roughness: mode === 'earth' ? 0.86 : 0.92,
    metalness: mode === 'magma' ? 0.14 : 0.06,
    bumpMap: tex.bumpMap,
    bumpScale: radius * (mode === 'asteroid' ? 0.045 : 0.042),
  }};

  if (tex.emissiveMap) {{
    matOpts.emissive = new THREE.Color(0xffffff);
    matOpts.emissiveMap = tex.emissiveMap;
    matOpts.emissiveIntensity = mode === 'magma'
      ? (opts.emissiveIntensity ?? 2.15)
      : (opts.heat ?? opts.emissiveIntensity ?? 0.35);
  }}

  const surf = new THREE.Mesh(surfGeo, new THREE.MeshStandardMaterial(matOpts));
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

  // Dual-layer Fresnel Atmospheric / Thermal Rim Shaders
  let atmo = null;
  let outerRim = null;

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
  }} else if (mode === 'magma') {{
    atmo = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.052, 48, 36),
      makeFresnelMat(THREE, 0xFF7A28, 2.5, 1.0, THREE.FrontSide, 0.95)
    );
    outerRim = new THREE.Mesh(
      new THREE.SphereGeometry(radius * 1.16, 40, 28),
      makeFresnelMat(THREE, 0xFF3B00, 3.2, -0.60, THREE.BackSide, 0.52)
    );
    grp.add(atmo, outerRim);
  }} else if (mode === 'asteroid') {{
    const heatAmt = opts.heat ?? 0.35;
    if (heatAmt > 0.02) {{
      atmo = new THREE.Mesh(
        buildAsteroidGeometry(THREE, radius * 1.03, seed),
        makeFresnelMat(THREE, 0xFF6B2B, 2.9, 1.0, THREE.FrontSide, clamp(heatAmt * 0.75, 0.1, 0.85))
      );
      grp.add(atmo);
    }}
  }}

  grp.userData = {{ surf, clouds, atmo, outerRim, mode, radius }};
  return grp;
}}

// =========================================================================
// MOLTEN DEBRIS & EJECTA RING (Points + Tumbling Instanced Shards)
// =========================================================================
function makeEmberSpriteTex(THREE) {{
  const cv = document.createElement('canvas');
  cv.width = 64; cv.height = 64;
  const cx = cv.getContext('2d');
  const g = cx.createRadialGradient(32, 32, 2, 32, 32, 32);
  g.addColorStop(0.0, 'rgba(255, 255, 255, 1.0)');
  g.addColorStop(0.35, 'rgba(255, 210, 140, 0.85)');
  g.addColorStop(0.72, 'rgba(255, 107, 43, 0.25)');
  g.addColorStop(1.0, 'rgba(0, 0, 0, 0.0)');
  cx.fillStyle = g;
  cx.fillRect(0, 0, 64, 64);
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}}

export function createDebrisRing(THREE, innerR, outerR, count = 1600, colorHex = 0xFF6B2B) {{
  const grp = new THREE.Group();
  const baseCol = new THREE.Color(colorHex);
  const hotCol = new THREE.Color(0xFFF3C4);
  const coolCol = new THREE.Color(0x7C2D12);

  // 1. Glowing Molten Dust & Ejecta Points
  const pos = new Float32Array(count * 3);
  const cols = new Float32Array(count * 3);
  const dustAngle = new Float32Array(count);
  const dustRadius = new Float32Array(count);
  const dustY = new Float32Array(count);
  const dustSpeed = new Float32Array(count);
  const dustPhase = new Float32Array(count);

  const tmp = new THREE.Color();
  for (let i = 0; i < count; i++) {{
    const u = hash(i * 1.91 + 0.7);
    const rFrac = Math.pow(hash(i * 3.37 + 2.1), 0.85);
    const r = lerp(innerR, outerR, rFrac);
    const th = u * Math.PI * 2;
    const spread = lerp(0.05, 0.24, rFrac) * (outerR - innerR) * 0.28;
    const yOff = (hash(i * 5.71 + 4.3) - 0.5) * 2.0 * spread;

    dustAngle[i] = th;
    dustRadius[i] = r;
    dustY[i] = yOff;
    dustSpeed[i] = (0.38 + 0.18 * hash(i * 7.13)) / Math.pow(Math.max(0.5, r / Math.max(0.5, innerR)), 1.15);
    dustPhase[i] = hash(i * 9.83) * Math.PI * 2;

    pos[i * 3] = Math.cos(th) * r;
    pos[i * 3 + 1] = yOff;
    pos[i * 3 + 2] = Math.sin(th) * r;

    const heat = 1.0 - rFrac * 0.75;
    if (hash(i * 13.7) > 0.72) {{
      tmp.copy(baseCol).lerp(hotCol, 0.45 + 0.45 * heat);
    }} else {{
      tmp.copy(coolCol).lerp(baseCol, 0.45 + 0.55 * heat);
    }}
    cols[i * 3] = tmp.r;
    cols[i * 3 + 1] = tmp.g;
    cols[i * 3 + 2] = tmp.b;
  }}

  const dustGeo = new THREE.BufferGeometry();
  dustGeo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  dustGeo.setAttribute('color', new THREE.BufferAttribute(cols, 3));

  const dustMat = new THREE.PointsMaterial({{
    size: clamp((outerR - innerR) * 0.048, 0.08, 0.42),
    map: makeEmberSpriteTex(THREE),
    vertexColors: true,
    transparent: true,
    opacity: 0.92,
    blending: THREE.AdditiveBlending,
    depthWrite: false,
  }});
  const dust = new THREE.Points(dustGeo, dustMat);
  grp.add(dust);

  // 2. Tumbling 3D Rock Shards (InstancedMesh)
  const shardCount = Math.min(260, Math.max(36, Math.floor(count * 0.12)));
  const shardGeo = new THREE.DodecahedronGeometry(1.0, 0);
  const shardMat = new THREE.MeshStandardMaterial({{
    color: 0x3A2E2A,
    roughness: 0.82,
    metalness: 0.15,
    emissive: baseCol,
    emissiveIntensity: 0.55,
  }});
  const shards = new THREE.InstancedMesh(shardGeo, shardMat, shardCount);

  const shardData = [];
  const dummy = new THREE.Object3D();
  const baseScale = clamp((outerR - innerR) * 0.018, 0.025, 0.16);

  for (let i = 0; i < shardCount; i++) {{
    const rFrac = hash(i * 4.19 + 11.3);
    const r = lerp(innerR, outerR, rFrac);
    const th = hash(i * 2.83 + 5.1) * Math.PI * 2;
    const yOff = (hash(i * 6.47 + 1.9) - 0.5) * (outerR - innerR) * 0.11;
    const spd = (0.34 + 0.16 * hash(i * 8.11)) / Math.pow(Math.max(0.5, r / Math.max(0.5, innerR)), 1.15);
    const sx = baseScale * lerp(0.5, 1.85, hash(i * 12.1));
    const sy = baseScale * lerp(0.4, 1.35, hash(i * 15.7));
    const sz = baseScale * lerp(0.5, 1.75, hash(i * 19.3));
    const rxSpd = (hash(i * 21.1) - 0.5) * 2.4;
    const rySpd = (hash(i * 23.9) - 0.5) * 2.6;
    const phase = hash(i * 27.3) * Math.PI * 2;

    shardData.push({{ r, th, yOff, spd, sx, sy, sz, rxSpd, rySpd, phase }});

    dummy.position.set(Math.cos(th) * r, yOff, Math.sin(th) * r);
    dummy.rotation.set(phase, phase * 1.3, 0);
    dummy.scale.set(sx, sy, sz);
    dummy.updateMatrix();
    shards.setMatrixAt(i, dummy.matrix);

    const glowPick = hash(i * 31.7);
    if (glowPick > 0.62) {{
      tmp.copy(baseCol).lerp(hotCol, (glowPick - 0.62) * 1.4);
    }} else {{
      tmp.setHex(0x2D2420).lerp(baseCol, glowPick * 0.65);
    }}
    shards.setColorAt(i, tmp);
  }}
  shards.instanceMatrix.needsUpdate = true;
  if (shards.instanceColor) shards.instanceColor.needsUpdate = true;
  grp.add(shards);

  grp.userData = {{
    THREE,
    innerR,
    outerR,
    dust,
    dustAngle,
    dustRadius,
    dustY,
    dustSpeed,
    dustPhase,
    shards,
    shardData,
    dummy,
  }};
  return grp;
}}

export function updateDebris(ring, t = 0) {{
  if (!ring || !ring.userData) return;
  const u = ring.userData;
  if (u.dust && u.dustAngle) {{
    const posAttr = u.dust.geometry.attributes.position;
    const arr = posAttr.array;
    const n = u.dustAngle.length;
    for (let i = 0; i < n; i++) {{
      const a = u.dustAngle[i] + u.dustSpeed[i] * t;
      const r = u.dustRadius[i];
      arr[i * 3] = Math.cos(a) * r;
      arr[i * 3 + 1] = u.dustY[i] + Math.sin(t * 1.4 + u.dustPhase[i]) * 0.06;
      arr[i * 3 + 2] = Math.sin(a) * r;
    }}
    posAttr.needsUpdate = true;
  }}

  if (u.shards && u.shardData && u.dummy) {{
    const dummy = u.dummy;
    const list = u.shardData;
    for (let i = 0; i < list.length; i++) {{
      const s = list[i];
      const a = s.th + s.spd * t;
      dummy.position.set(
        Math.cos(a) * s.r,
        s.yOff + Math.sin(t * 1.2 + s.phase) * 0.05,
        Math.sin(a) * s.r
      );
      dummy.rotation.set(
        s.phase + s.rxSpd * t,
        s.phase * 1.3 + s.rySpd * t,
        s.phase * 0.7
      );
      dummy.scale.set(s.sx, s.sy, s.sz);
      dummy.updateMatrix();
      u.shards.setMatrixAt(i, dummy.matrix);
    }}
    u.shards.instanceMatrix.needsUpdate = true;
  }}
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
    const accent = cObj.accent ?? safeOpts.accent ?? '#FF6B2B';
    ctx.save();
    ctx.globalAlpha = alpha;

    if (cObj.slam === true) {{
      // Full-frame dark/amber shock title card
      const slamY = cObj.y ?? H * 0.46;
      const slamScale = cObj.scale ?? 1.0;

      const bgWash = ctx.createRadialGradient(W * 0.5, slamY, 40, W * 0.5, slamY, W * 0.58);
      bgWash.addColorStop(0.0, 'rgba(18, 6, 4, 0.88)');
      bgWash.addColorStop(0.55, 'rgba(6, 8, 16, 0.78)');
      bgWash.addColorStop(1.0, 'rgba(2, 4, 10, 0.62)');
      ctx.fillStyle = bgWash;
      ctx.fillRect(0, 0, W, H);

      // Horizontal dark cinema band behind slam title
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
      // Crisp 16:9 top-corner or centered telemetry title + numeric badge callout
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

  // 5. Kinetic Word-by-Word Highlighted Captions centered cleanly at y = 965
  const caps = Array.isArray(activeBeats.captions) ? activeBeats.captions : [];
  let active = null;
  for (let i = 0; i < caps.length; i++) {{
    if (absT >= caps[i].start - 0.02 && absT <= caps[i].end + 0.04) {{
      active = caps[i];
      break;
    }}
  }}

  if (active) {{
    const fi = smoothstep(active.start - 0.02, active.start + 0.04, absT);
    const fo = 1.0 - smoothstep(active.end - 0.03, active.end + 0.04, absT);
    const capAlpha = Math.min(fi, fo);

    if (capAlpha > 0.02) {{
      const cy = safeOpts.capY ?? 965;
      const hiCol = safeOpts.accent ?? '#FF6B2B';
      const wList = (Array.isArray(active.words) && active.words.length > 0)
        ? active.words
        : [{{ word: active.text || '', start: active.start, end: active.end }}];

      ctx.save();
      ctx.globalAlpha = capAlpha;
      ctx.textBaseline = 'middle';
      ctx.font = '800 36px Jost, sans-serif';

      const spaceW = 18;
      const widths = wList.map(w => ctx.measureText(String(w.word || '')).width);
      const rawTotalW = widths.reduce((acc, v) => acc + v, 0) + spaceW * Math.max(0, wList.length - 1);
      const maxSpan = 1380;
      const fitScale = rawTotalW > maxSpan ? (maxSpan / rawTotalW) : 1.0;

      const pillW = Math.min(1500, rawTotalW * fitScale + 72);
      const pillH = 68;

      ctx.shadowColor = 'rgba(0, 0, 0, 0.85)';
      ctx.shadowBlur = 22;
      ctx.shadowOffsetY = 6;
      ctx.fillStyle = 'rgba(4, 8, 18, 0.86)';
      ctx.beginPath();
      ctx.roundRect(W * 0.5 - pillW * 0.5, cy - pillH * 0.5, pillW, pillH, 34);
      ctx.fill();
      ctx.shadowColor = 'transparent';
      ctx.shadowOffsetY = 0;

      ctx.strokeStyle = 'rgba(255, 255, 255, 0.16)';
      ctx.lineWidth = 1.5;
      ctx.stroke();

      let curX = W * 0.5 - (rawTotalW * fitScale) * 0.5;
      for (let idx = 0; idx < wList.length; idx++) {{
        const w = wList[idx];
        const wText = String(w.word || '');
        const wSpan = widths[idx] * fitScale;
        const isCurrent = absT >= w.start - 0.03 && absT <= w.end + 0.06;
        const isSpoken = absT > w.end + 0.06;

        ctx.save();
        ctx.translate(curX + wSpan * 0.5, cy);
        const pop = isCurrent ? 1.07 : 1.0;
        ctx.scale(fitScale * pop, fitScale * pop);
        ctx.font = isCurrent ? '900 36px Jost, sans-serif' : '700 36px Jost, sans-serif';
        ctx.textAlign = 'center';
        if (isCurrent) {{
          ctx.shadowColor = hiCol;
          ctx.shadowBlur = 18;
          ctx.fillStyle = hiCol;
        }} else {{
          ctx.shadowColor = 'rgba(0, 0, 0, 0.9)';
          ctx.shadowBlur = 10;
          ctx.fillStyle = isSpoken ? '#FFFFFF' : 'rgba(226, 232, 240, 0.72)';
        }}
        ctx.fillText(wText, 0, 1);
        ctx.restore();

        curX += wSpan + spaceW * fitScale;
      }}
      ctx.restore();
    }}
  }}
}}
"""

with open(OUT_PATH, "w", encoding="utf-8") as f:
    f.write(SHARED_JS)

print("Generated 16:9 Earth-Mars shared.js ->", OUT_PATH, "size:", os.path.getsize(OUT_PATH))
