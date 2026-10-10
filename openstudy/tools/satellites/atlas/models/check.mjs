// Loads each converted GLB the way the page will: three.js's GLTFLoader with three's own
// DRACOLoader (its draco_decoder.wasm, from three/examples/jsm/libs/draco/gltf/, run in a
// worker thread) and MeshoptDecoder. Prints one JSON record per file (triangles, bounds,
// textures, size, sha256) and, with --previews <dir>, draws a four-view picture of what three
// decoded (front, right side, top, three-quarter), shaded flat with each material's colour.
//
//   node check.mjs [--previews dir] file.glb ...
//
// Exit code 1 if any file fails to load or is not centred and scaled as expected.
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import sharp from 'sharp';
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { Worker as NodeWorker } from 'node:worker_threads';
import { resolveObjectURL } from 'node:buffer';
import { fileURLToPath } from 'node:url';

// Node has fetch, Blob and URL.createObjectURL, so three's ImageBitmapLoader works if
// createImageBitmap exists. This one decodes the image fully with sharp (so a broken texture
// fails the check) and keeps its mean colour for the preview.
globalThis.self = globalThis; // GLTFLoader reads self.URL
globalThis.createImageBitmap = async (blob) => {
  const buf = Buffer.from(await blob.arrayBuffer());
  const { data, info } = await sharp(buf).removeAlpha().raw().toBuffer({ resolveWithObject: true });
  const mean = [0, 0, 0];
  const n = info.width * info.height;
  for (let i = 0; i < n; i++) for (let c = 0; c < 3; c++) mean[c] += data[i * 3 + c];
  return { width: info.width, height: info.height, mean: mean.map((v) => v / n / 255), close() {} };
};

// DRACOLoader fetches its decoder files and runs them in a Web Worker. Node's fetch cannot read
// file: URLs and Node has no Web Worker, so: file: URLs are read from disk, and a Worker is a
// worker_threads thread running the same script text DRACOLoader builds for the browser.
const netFetch = globalThis.fetch;
globalThis.fetch = async (input, init) => {
  const url = typeof input === 'string' ? input : input.url;
  if (url.startsWith('file:')) return new Response(fs.readFileSync(fileURLToPath(url)));
  return netFetch(input, init);
};
globalThis.ProgressEvent ??= class extends Event {
  constructor(type, init = {}) {
    super(type);
    Object.assign(this, init);
  }
};
globalThis.Worker = class {
  constructor(url) {
    this.onmessage = null;
    this.queue = [];
    resolveObjectURL(url).text().then((body) => {
      const src = [
        "const { parentPort } = require('node:worker_threads');",
        'globalThis.self = globalThis;',
        'globalThis.postMessage = (data, transfer) => parentPort.postMessage(data, transfer);',
        body,
        "parentPort.on('message', (data) => onmessage({ data }));",
      ].join('\n');
      this.w = new NodeWorker(src, { eval: true });
      this.w.on('message', (data) => this.onmessage && this.onmessage({ data }));
      this.w.on('error', (e) => console.error('draco worker:', e));
      for (const [m, t] of this.queue) this.w.postMessage(m, t);
    });
  }
  postMessage(m, t) {
    if (this.w) this.w.postMessage(m, t);
    else this.queue.push([m, t]);
  }
  terminate() {
    if (this.w) this.w.terminate();
  }
};
const dracoDir = new URL('.', import.meta.resolve('three/examples/jsm/libs/draco/gltf/draco_decoder.wasm')).href;

const args = process.argv.slice(2);
let previews = null;
const files = [];
for (let i = 0; i < args.length; i++) {
  if (args[i] === '--previews') previews = args[++i];
  else files.push(args[i]);
}
if (previews) fs.mkdirSync(previews, { recursive: true });

const dracoLoader = new DRACOLoader().setDecoderPath(dracoDir);
const loader = new GLTFLoader();
loader.setDRACOLoader(dracoLoader);
loader.setMeshoptDecoder(MeshoptDecoder);

function glbJSON(buf) {
  const len = buf.readUInt32LE(12);
  return JSON.parse(new TextDecoder().decode(buf.subarray(20, 20 + len)));
}

const toSRGB = (c) => (c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055);

function collect(scene) {
  scene.updateMatrixWorld(true);
  const tris = []; // flat array of [ax,ay,az,bx,by,bz,cx,cy,cz,r,g,b]
  let triangles = 0;
  let vertices = 0;
  let meshes = 0;
  const v = new THREE.Vector3();
  scene.traverse((o) => {
    if (!o.isMesh) return;
    meshes++;
    const g = o.geometry;
    const pos = g.attributes.position;
    const idx = g.index;
    const count = idx ? idx.count : pos.count;
    triangles += count / 3;
    vertices += pos.count;
    const mats = Array.isArray(o.material) ? o.material : [o.material];
    const m = mats[0];
    const col = m.color ? [m.color.r, m.color.g, m.color.b].map(toSRGB) : [0.8, 0.8, 0.8];
    const mean = m.map && m.map.image && m.map.image.mean;
    const rgb = mean ? col.map((c, k) => c * mean[k]) : col;
    const world = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) {
      v.fromBufferAttribute(pos, i).applyMatrix4(o.matrixWorld);
      world[i * 3] = v.x;
      world[i * 3 + 1] = v.y;
      world[i * 3 + 2] = v.z;
    }
    for (let t = 0; t + 2 < count; t += 3) {
      const a = idx ? idx.getX(t) : t;
      const b = idx ? idx.getX(t + 1) : t + 1;
      const c = idx ? idx.getX(t + 2) : t + 2;
      tris.push([
        world[a * 3], world[a * 3 + 1], world[a * 3 + 2],
        world[b * 3], world[b * 3 + 1], world[b * 3 + 2],
        world[c * 3], world[c * 3 + 1], world[c * 3 + 2],
        rgb[0], rgb[1], rgb[2],
      ]);
    }
  });
  return { tris, triangles, vertices, meshes };
}

// Orthographic views; each maps a world point to [screenX, screenY, depth] (depth: larger is nearer).
const S = 360;
const VIEWS = [
  ['front', (x, y, z) => [x, y, z], 1.1],
  ['right', (x, y, z) => [-z, y, x], 1.1],
  ['top', (x, y, z) => [x, -z, y], 1.1],
  ['three-quarter', (x, y, z) => {
    const ca = Math.cos(Math.PI / 4), sa = Math.sin(Math.PI / 4);
    const x1 = ca * x + sa * z, z1 = -sa * x + ca * z; // yaw 45 degrees
    const cb = Math.cos(0.5), sb = Math.sin(0.5);
    const y2 = cb * y - sb * z1, z2 = sb * y + cb * z1; // pitch down
    return [x1, y2, z2];
  }, 1.75],
];

function render(tris, centre, longest) {
  // the preview is fitted to the model's box, whatever its units
  const f = 2 / (longest || 1);
  const W = S * 2, H = S * 2;
  const img = Buffer.alloc(W * H * 3, 236);
  for (let vi = 0; vi < VIEWS.length; vi++) {
    const [, proj, span] = VIEWS[vi];
    const ox = (vi % 2) * S, oy = Math.floor(vi / 2) * S;
    const zb = new Float32Array(S * S).fill(-Infinity);
    const k = (S / 2 - 6) / span;
    for (const t of tris) {
      const q = (i) => proj((t[i] - centre.x) * f, (t[i + 1] - centre.y) * f, (t[i + 2] - centre.z) * f);
      const p = [q(0), q(3), q(6)];
      const sx = p.map((q) => S / 2 + q[0] * k), sy = p.map((q) => S / 2 - q[1] * k), sz = p.map((q) => q[2]);
      // face normal in view space, for shading
      const ux = p[1][0] - p[0][0], uy = p[1][1] - p[0][1], uz = p[1][2] - p[0][2];
      const wx = p[2][0] - p[0][0], wy = p[2][1] - p[0][1], wz = p[2][2] - p[0][2];
      let nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx;
      const nl = Math.hypot(nx, ny, nz) || 1;
      nx /= nl; ny /= nl; nz /= nl;
      const shade = 0.3 + 0.7 * Math.abs(nx * 0.35 + ny * 0.55 + nz * 0.76);
      const r = Math.min(255, t[9] * shade * 255), g = Math.min(255, t[10] * shade * 255), b = Math.min(255, t[11] * shade * 255);
      const x0 = Math.max(0, Math.floor(Math.min(...sx))), x1 = Math.min(S - 1, Math.ceil(Math.max(...sx)));
      const y0 = Math.max(0, Math.floor(Math.min(...sy))), y1 = Math.min(S - 1, Math.ceil(Math.max(...sy)));
      const area = (sx[1] - sx[0]) * (sy[2] - sy[0]) - (sx[2] - sx[0]) * (sy[1] - sy[0]);
      if (Math.abs(area) < 1e-9) continue;
      for (let y = y0; y <= y1; y++) {
        for (let x = x0; x <= x1; x++) {
          const px = x + 0.5, py = y + 0.5;
          const w0 = ((sx[1] - px) * (sy[2] - py) - (sx[2] - px) * (sy[1] - py)) / area;
          const w1 = ((sx[2] - px) * (sy[0] - py) - (sx[0] - px) * (sy[2] - py)) / area;
          const w2 = 1 - w0 - w1;
          if (w0 < 0 || w1 < 0 || w2 < 0) continue;
          const z = w0 * sz[0] + w1 * sz[1] + w2 * sz[2];
          const zi = y * S + x;
          if (z <= zb[zi]) continue;
          zb[zi] = z;
          const o = ((oy + y) * W + ox + x) * 3;
          img[o] = r; img[o + 1] = g; img[o + 2] = b;
        }
      }
    }
    // a thin frame between views (screen up is +Y in the front, right and three-quarter views)
    for (let i = 0; i < S; i++) {
      for (const [x, y] of [[ox + i, oy], [ox, oy + i]]) {
        const o = (y * W + x) * 3;
        img[o] = img[o + 1] = img[o + 2] = 160;
      }
    }
  }
  return sharp(img, { raw: { width: W, height: H, channels: 3 } }).png();
}

let failed = 0;
for (const f of files) {
  const rec = { file: path.basename(f) };
  try {
    const buf = fs.readFileSync(f);
    rec.bytes = buf.length;
    rec.sha256 = crypto.createHash('sha256').update(buf).digest('hex');
    const json = glbJSON(buf);
    rec.extensionsUsed = json.extensionsUsed || [];
    rec.extensionsRequired = json.extensionsRequired || [];
    const ab = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.length);
    const gltf = await loader.parseAsync(ab, '');
    const { tris, triangles, vertices, meshes } = collect(gltf.scene);
    const box = new THREE.Box3().setFromObject(gltf.scene, true); // precise: from the vertices
    const size = box.getSize(new THREE.Vector3());
    const centre = box.getCenter(new THREE.Vector3());
    const textures = new Set();
    gltf.scene.traverse((o) => {
      if (!o.isMesh) return;
      for (const m of Array.isArray(o.material) ? o.material : [o.material]) {
        for (const k of Object.keys(m)) if (m[k] && m[k].isTexture && m[k].image) textures.add(m[k].image);
      }
    });
    rec.triangles = triangles;
    rec.vertices = vertices;
    rec.meshes = meshes;
    rec.textures = [...textures].map((im) => `${im.width}x${im.height}`);
    rec.size = [size.x, size.y, size.z].map((x) => +x.toFixed(4));
    rec.centre = [centre.x, centre.y, centre.z].map((x) => +x.toFixed(4));
    const longest = Math.max(size.x, size.y, size.z);
    const centred = Math.max(...rec.centre.map(Math.abs)) < 0.01;
    const scaled = Math.abs(longest - 2) < 0.02;
    rec.ok = triangles > 0 && centred && scaled && Math.max(...rec.textures.map((t) => Math.max(...t.split('x').map(Number))), 0) <= 1024;
    if (!rec.ok) rec.error = `centred=${centred} scaled=${scaled}`;
    if (previews) await render(tris, centre, longest).toFile(path.join(previews, rec.file.replace(/\.glb$/, '.png')));
  } catch (e) {
    rec.ok = false;
    rec.error = String(e && e.message ? e.message : e);
  }
  if (!rec.ok) failed++;
  console.log(JSON.stringify(rec));
}
dracoLoader.dispose();
process.exit(failed ? 1 : 0);
