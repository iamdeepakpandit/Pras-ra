import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';

const ROOT = path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1'));
const TEX_DIR = path.join(ROOT, 'assets', 'textures');
fs.mkdirSync(TEX_DIR, { recursive: true });

function crc32(buf) {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) {
    c ^= buf[i];
    for (let k = 0; k < 8; k++) c = (c >>> 1) ^ (c & 1 ? 0xedb88320 : 0);
  }
  return (c ^ 0xffffffff) >>> 0;
}
function chunk(type, data) {
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length, 0);
  const t = Buffer.from(type, 'ascii');
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(Buffer.concat([t, data])), 0);
  return Buffer.concat([len, t, data, crc]);
}
function encodePng(w, h, rgba) {
  const raw = Buffer.alloc((w * 4 + 1) * h);
  for (let y = 0; y < h; y++) {
    raw[y * (w * 4 + 1)] = 0;
    Buffer.from(rgba.buffer, rgba.byteOffset + y * w * 4, w * 4).copy(raw, y * (w * 4 + 1) + 1);
  }
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(w, 0);
  ihdr.writeUInt32BE(h, 4);
  ihdr[8] = 8; ihdr[9] = 6;
  return Buffer.concat([
    Buffer.from([137, 80, 78, 71, 13, 10, 26, 10]),
    chunk('IHDR', ihdr),
    chunk('IDAT', zlib.deflateSync(raw, { level: 6 })),
    chunk('IEND', Buffer.alloc(0)),
  ]);
}

globalThis.document = {
  createElement() {
    const cv = {
      width: 256,
      height: 128,
      _img: null,
      getContext() {
        return {
          createImageData(w, h) {
            return { width: w, height: h, data: new Uint8ClampedArray(w * h * 4) };
          },
          putImageData(img) { cv._img = img; },
          createRadialGradient() { return { addColorStop() {} }; },
          fillRect() {},
        };
      },
    };
    return cv;
  },
};

class MockTex { constructor(cv) { this.cv = cv; } }
class MockColor { constructor() {} lerp() { return this; } setHex() { return this; } }
class MockAttr {}
class MockGeo {
  constructor() { this.attributes = { position: { count: 0, getX:()=>0, getY:()=>0, getZ:()=>0, setXYZ(){}, needsUpdate:false } }; }
  setAttribute() {}
  computeVertexNormals() {}
}
class MockMat { constructor(o) { this.opts = o || {}; } }
class MockObj {
  constructor() { this.children = []; this.position = { set(){} }; this.rotation = { set(){} }; this.scale = { set(){} }; this.matrix = {}; this.userData = {}; }
  add(...items) { this.children.push(...items); }
  updateMatrix() {}
}
class MockMesh extends MockObj {
  constructor(geo, mat) { super(); this.geometry = geo; this.material = mat; }
}
class MockInstanced extends MockObj {
  constructor() { super(); this.instanceMatrix = { needsUpdate: false }; }
  setMatrixAt() {}
  setColorAt() {}
}
const MockTHREE = {
  Group: MockObj, Mesh: MockMesh, Points: MockMesh, InstancedMesh: MockInstanced, Object3D: MockObj,
  SphereGeometry: MockGeo, IcosahedronGeometry: MockGeo, DodecahedronGeometry: MockGeo, BufferGeometry: MockGeo,
  BufferAttribute: MockAttr, CanvasTexture: MockTex,
  MeshStandardMaterial: MockMat, ShaderMaterial: MockMat, PointsMaterial: MockMat,
  Color: MockColor, FrontSide: 0, BackSide: 1, AdditiveBlending: 2, SRGBColorSpace: 'srgb',
};

const S = await import('./shots/shared.js');

function saveTex(tex, name) {
  if (!tex || !tex.cv || !tex.cv._img) return;
  const { width, height, data } = tex.cv._img;
  const outPath = path.join(TEX_DIR, name);
  fs.writeFileSync(outPath, encodePng(width, height, data));
  console.log(`Baked ${name} (${width}x${height}, ${(fs.statSync(outPath).size / 1024).toFixed(1)} KB)`);
}

for (const job of [
  { mode: 'earth', seed: 11 },
  { mode: 'mars', seed: 23 },
  { mode: 'moon', seed: 37 },
  { mode: 'magma', seed: 77 },
  { mode: 'asteroid', seed: 7 },
]) {
  const grp = S.createPlanet(MockTHREE, 1.0, job.mode, job.seed);
  const surfMat = grp.userData.surf?.material?.opts || {};
  const cloudMat = grp.userData.clouds?.material?.opts || {};
  saveTex(surfMat.map, `${job.mode}_col.png`);
  saveTex(surfMat.roughnessMap, `${job.mode}_rgh.png`);
  saveTex(surfMat.bumpMap, `${job.mode}_bmp.png`);
  saveTex(surfMat.emissiveMap, `${job.mode}_emi.png`);
  saveTex(cloudMat.map, `${job.mode}_cld.png`);
}
