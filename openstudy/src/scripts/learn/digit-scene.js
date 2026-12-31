// The pictures lesson's stage: a convolutional network drawn whole, in 3D, while it works.
//
// Six walls from left to right: the drawing (28 x 28), eight filter maps, the same eight
// shrunk, sixteen filter maps, those shrunk, and ten answers. Every small square is one
// unit of the network and glows with its value for the drawing on the pad. Beams follow
// the strongest evidence for the answer from the pixels to the digit (cnn.js: trace), with
// packets of light running along them in the direction the numbers flow. Pointing at a
// square shows what that one unit reads in the wall before it.
//
// The page owns the network and the pad; this file only draws what it is given.
//   const scene = createScene(host, { reducedMotion, onPick, insets });
//   insets(): { l, r, t, b } in px, the parts of the stage that panels cover; the network is fitted and
//   centred in what is left, while the glow still fills the whole stage
//   scene.update(A, links, rival)   A: cnn.js activations; links, rival: trace() results
//   scene.look(unit, looksAt)       mark one unit and what it reads; null to clear

import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { LineSegments2 } from "three/examples/jsm/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "three/examples/jsm/lines/LineSegmentsGeometry.js";
import { LineMaterial } from "three/examples/jsm/lines/LineMaterial.js";

const D = 34;                                    // distance between walls
export const WALLS = [
  { maps: 1, n: 28, T: 28, cols: 1, gap: 0, name: "Your drawing", sub: "28 × 28 pixels" },
  { maps: 8, n: 28, T: 14, cols: 2, gap: 2, name: "8 filters", sub: "8 maps, 28 × 28" },
  { maps: 8, n: 14, T: 14, cols: 2, gap: 2, name: "Shrunk", sub: "8 maps, 14 × 14" },
  { maps: 16, n: 14, T: 6.6, cols: 4, gap: 1.2, name: "16 filters", sub: "16 maps, 14 × 14" },
  { maps: 16, n: 4, T: 6.6, cols: 4, gap: 1.2, name: "Shrunk", sub: "16 maps, 4 × 4" },
];
const OUT_STEP = 3.4, BAR0 = 6.5, BAR = 15;
const wallX = (l) => (l - 2.5) * D;
const rowsOf = (L) => Math.ceil(L.maps / L.cols);
const wallH = (L) => rowsOf(L) * L.T + (rowsOf(L) - 1) * L.gap;
const wallW = (L) => L.cols * L.T + (L.cols - 1) * L.gap;

// centre of one unit; layer 5 is the answers (row = digit)
export function unitPos(layer, map, row, col, v = new THREE.Vector3()) {
  if (layer === 5) return v.set(wallX(5), (4.5 - row) * OUT_STEP, 0);
  const L = WALLS[layer], pitch = L.T + L.gap, cell = L.T / L.n;
  const tz = ((map % L.cols) - (L.cols - 1) / 2) * pitch, ty = ((rowsOf(L) - 1) / 2 - Math.floor(map / L.cols)) * pitch;
  return v.set(wallX(layer), ty + L.T / 2 - (row + 0.5) * cell, tz - L.T / 2 + (col + 0.5) * cell);
}

// linear-light colours; values above 1 bloom
const OFF = [0.008, 0.017, 0.02], TEAL = [0.1, 0.86, 0.66], HOT = [1.25, 1.9, 1.7];
const INK = [1.45, 1.36, 1.15], LASER = [0.12, 1.0, 0.78], RIVAL = [1.0, 0.38, 0.1], AMBER = [1.0, 0.64, 0.19];
function ramp(v, out, k) {
  if (v <= 0) { out[k] = OFF[0]; out[k + 1] = OFF[1]; out[k + 2] = OFF[2]; return; }
  const t = Math.pow(v > 1 ? 1 : v, 0.72);
  if (t < 0.62) { const u = t / 0.62; for (let c = 0; c < 3; c++) out[k + c] = OFF[c] + (TEAL[c] - OFF[c]) * u; }
  else { const u = (t - 0.62) / 0.38; for (let c = 0; c < 3; c++) out[k + c] = TEAL[c] + (HOT[c] - TEAL[c]) * u * u; }
}

function makeBeams(N, { width, dashed = false, dashSize = 1, gapSize = 1 }) {
  const geo = new LineSegmentsGeometry();
  geo.setPositions(new Float32Array(N * 6)); geo.setColors(new Float32Array(N * 6));
  const dist = new THREE.InstancedInterleavedBuffer(new Float32Array(N * 2), 2, 1);
  geo.setAttribute("instanceDistanceStart", new THREE.InterleavedBufferAttribute(dist, 1, 0));
  geo.setAttribute("instanceDistanceEnd", new THREE.InterleavedBufferAttribute(dist, 1, 1));
  const mat = new LineMaterial({ linewidth: width, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, dashed, dashSize, gapSize });
  const line = new LineSegments2(geo, mat); line.frustumCulled = false; geo.instanceCount = 0;
  const P = geo.attributes.instanceStart.data, C = geo.attributes.instanceColorStart.data;
  let n = 0;
  return {
    line, mat,
    begin() { n = 0; },
    // a to b, colour rgb times gain; d0: distance along the flow at a, for the travelling packets
    add(a, b, rgb, gain, d0 = 0) {
      if (n >= N) return;
      const p = P.array, c = C.array, k = n * 6;
      p[k] = a.x; p[k + 1] = a.y; p[k + 2] = a.z; p[k + 3] = b.x; p[k + 4] = b.y; p[k + 5] = b.z;
      for (let j = 0; j < 3; j++) c[k + j] = c[k + 3 + j] = rgb[j] * gain;
      dist.array[n * 2] = d0; dist.array[n * 2 + 1] = d0 + a.distanceTo(b);
      n++;
    },
    end() { geo.instanceCount = n; P.needsUpdate = true; C.needsUpdate = true; dist.needsUpdate = true; },
  };
}

export function createScene(host, { reducedMotion = false, onPick, insets } = {}) {
  let renderer;
  try { renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false, powerPreference: "high-performance" }); }
  catch (e) { return { failed: true }; }
  const canvas = renderer.domElement;
  canvas.className = "ds-canvas"; canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", "The network in 3D: six walls of small squares, one square for each unit, with beams of light from the drawing to the answer");
  host.prepend(canvas);
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(dpr);
  renderer.setClearColor(0x06161c, 1);              // the lab's window (styles/lesson.css)
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.0;

  const scene = new THREE.Scene(), root = new THREE.Group(); scene.add(root);
  const camera = new THREE.PerspectiveCamera(30, 1, 1, 2000);
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(512, 512), 0.42, 0.45, 0.86);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());

  // ── the units: one small square each, coloured by value ──
  const counts = WALLS.map((L) => L.maps * L.n * L.n), starts = []; let total = 0;
  for (const c of counts) { starts.push(total); total += c; }
  const quad = new THREE.PlaneGeometry(1, 1).rotateY(-Math.PI / 2);
  const cells = new THREE.InstancedMesh(quad, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }), total);
  cells.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(total * 3), 3);
  cells.frustumCulled = false;
  {
    const m = new THREE.Matrix4(), p = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3();
    let k = 0;
    WALLS.forEach((L, l) => {
      const cell = L.T / L.n, fill = cell >= 1 ? 0.88 : 1;
      for (let f = 0; f < L.maps; f++) for (let r = 0; r < L.n; r++) for (let c = 0; c < L.n; c++) {
        unitPos(l, f, r, c, p); s.set(1, cell * fill, cell * fill); m.compose(p, q, s); cells.setMatrixAt(k++, m);
      }
    });
    for (let i = 0; i < total; i++) ramp(0, cells.instanceColor.array, i * 3);
  }
  root.add(cells);

  // a thin frame round every map, so a dark map still reads as a screen
  {
    const pts = [];
    WALLS.forEach((L, l) => {
      for (let f = 0; f < L.maps; f++) {
        const a = unitPos(l, f, 0, 0), b = unitPos(l, f, L.n - 1, L.n - 1), h = L.T / L.n / 2 + 0.12;
        const y0 = a.y + h, y1 = b.y - h, z0 = a.z - h, z1 = b.z + h, x = a.x;
        pts.push(x, y0, z0, x, y0, z1, x, y0, z1, x, y1, z1, x, y1, z1, x, y1, z0, x, y1, z0, x, y0, z0);
      }
    });
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pts, 3));
    root.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: new THREE.Color(0.035, 0.11, 0.1) })));
  }

  // ── the ten answers: a plate and a bar each ──
  const plates = [], bars = [];
  {
    const pg = new THREE.PlaneGeometry(2.5, 2.5).rotateY(-Math.PI / 2), bg = new THREE.BoxGeometry(1, 0.9, 0.9).translate(0.5, 0, 0);
    for (let k = 0; k < 10; k++) {
      const p = new THREE.Mesh(pg, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })); unitPos(5, 0, k, 0, p.position); root.add(p); plates.push(p);
      const b = new THREE.Mesh(bg, new THREE.MeshBasicMaterial()); b.position.set(wallX(5) + BAR0, p.position.y, 0); b.scale.x = 0.01; root.add(b); bars.push(b);
    }
  }

  // ── beams ──
  const PERIOD = 2.5 * D, SPEED = 46;
  const glow = makeBeams(420, { width: 1.2 });
  const packets = makeBeams(420, { width: 2.4, dashed: true, dashSize: 4, gapSize: PERIOD - 4 });
  const probe = makeBeams(200, { width: 1.6 });
  root.add(glow.line, packets.line, probe.line);
  packets.line.visible = !reducedMotion;

  // ── captions and digits, as text over the picture ──
  const labels = document.createElement("div"); labels.className = "ds-labels"; labels.setAttribute("aria-hidden", "true"); host.append(labels);
  const tags = [];
  const tag = (cls, html, pos) => { const e = document.createElement("span"); e.className = cls; e.innerHTML = html; labels.append(e); tags.push({ e, pos }); return e; };
  WALLS.forEach((L, l) => tag(`ds-cap${l === 2 || l === 4 ? " minor" : ""}`, `<b>${L.name}</b><i>${L.sub}</i>`, new THREE.Vector3(wallX(l), -wallH(L) / 2 - 2.5, 0)));
  tag("ds-cap", "<b>Answer</b><i>10 scores</i>", new THREE.Vector3(wallX(5) + 3, -5 * OUT_STEP - 2.5, 0));
  const digitTags = Array.from({ length: 10 }, (_, k) => tag("ds-digit", String(k), new THREE.Vector3(wallX(5) + 3.6, (4.5 - k) * OUT_STEP, 0)));
  const pctTag = tag("ds-pct", "", new THREE.Vector3());

  // ── camera ──
  const controls = new OrbitControls(camera, canvas);
  Object.assign(controls, { enablePan: false, enableZoom: false, enableDamping: !reducedMotion, dampingFactor: 0.08, rotateSpeed: 0.55,
    minAzimuthAngle: -1.32, maxAzimuthAngle: -0.16, minPolarAngle: 1.02, maxPolarAngle: 1.52 });
  canvas.style.touchAction = "pan-y";              // after OrbitControls, which sets it to none
  const BOX = { x0: wallX(0) - 1, x1: wallX(5) + BAR0 + BAR + 5, y: 34, z: 16 };
  const target = new THREE.Vector3((BOX.x0 + BOX.x1) / 2, -1.5, 0);
  let took = false, W = 0, H = 0, dirty = true;
  controls.target.copy(target);
  controls.addEventListener("start", () => { took = true; });
  controls.addEventListener("change", () => { dirty = true; });
  function fit() {
    const ins = insets?.() ?? { l: 0, r: 0, t: 0, b: 0 };
    const xr = Math.max(0.2, (W - ins.l - ins.r) / W), yr = Math.max(0.2, (H - ins.t - ins.b) / H);   // the free share of the stage
    const cx = (ins.l - ins.r) / W, cy = (ins.b - ins.t) / H;                                           // its centre, in -1..1
    // a view offset slides the whole picture, so the network sits in the free part without the camera turning
    if (cx || cy) camera.setViewOffset(W, H, -(ins.l - ins.r) / 2, -(ins.t - ins.b) / 2, W, H); else camera.clearViewOffset();
    const aspect = (W * xr) / Math.max(1, H * yr);
    let dir;
    if (took) dir = camera.position.clone().sub(target).normalize();
    else {
      const az = THREE.MathUtils.degToRad(THREE.MathUtils.clamp(58 - (aspect - 1.2) * 22, 40, 58)), el = THREE.MathUtils.degToRad(13);
      dir = new THREE.Vector3(-Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
    }
    const v = new THREE.Vector3(); let lo = 40, hi = 900;
    const inside = (R) => {
      camera.position.copy(target).addScaledVector(dir, R); camera.lookAt(target); camera.updateMatrixWorld(); camera.updateProjectionMatrix();
      for (const x of [BOX.x0, BOX.x1]) for (const y of [-BOX.y - 5, BOX.y]) for (const z of [-BOX.z, BOX.z]) { v.set(x, y, z).project(camera); if (Math.abs(v.x - cx) > 0.95 * xr || Math.abs(v.y - cy) > 0.93 * yr) return false; }
      return true;
    };
    for (let i = 0; i < 22; i++) { const mid = (lo + hi) / 2; if (inside(mid)) hi = mid; else lo = mid; }
    camera.position.copy(target).addScaledVector(dir, hi); camera.lookAt(target); controls.update();
  }
  function resize() {
    const w = host.clientWidth, h = host.clientHeight; if (w < 20 || h < 20) return;
    W = w; H = h; renderer.setSize(w, h, false); composer.setPixelRatio(dpr); composer.setSize(w, h);
    camera.aspect = w / h; camera.updateProjectionMatrix(); fit(); labels.classList.toggle("tight", w * Math.max(0.2, 1 - ((insets?.().l ?? 0) + (insets?.().r ?? 0)) / w) < 620); dirty = true;
  }

  // ── what the page gives us ──
  let best = -1;
  function update(A, links = [], rival = []) {
    const col = cells.instanceColor.array;
    const mx = (a) => { let m = 0; for (let i = 0; i < a.length; i++) if (a[i] > m) m = a[i]; return m; };
    for (let i = 0; i < 784; i++) { const v = A.x[i], k = i * 3; for (let c = 0; c < 3; c++) col[k + c] = OFF[c] + (INK[c] - OFF[c]) * v * v; }
    const n1 = Math.max(mx(A.c1), 1.6), n2 = Math.max(mx(A.c2), 4);
    const fill = (vals, at, norm) => { for (let i = 0; i < vals.length; i++) ramp(vals[i] / norm, col, (at + i) * 3); };
    fill(A.c1, starts[1], n1); fill(A.p1, starts[2], n1); fill(A.c2, starts[3], n2); fill(A.p2, starts[4], n2);
    cells.instanceColor.needsUpdate = true;
    best = A.best;
    for (let k = 0; k < 10; k++) {
      const p = A.prob[k], c = [0, 0, 0]; ramp(0.18 + 0.82 * p, c, 0);
      plates[k].material.color.setRGB(c[0], c[1], c[2]);
      bars[k].scale.x = Math.max(0.01, p * BAR);
      const bc = k === A.best ? LASER : [0.05, 0.3, 0.25]; bars[k].material.color.setRGB(bc[0], bc[1], bc[2]);
      digitTags[k].classList.toggle("on", k === A.best);
    }
    pctTag.textContent = `${Math.round(A.prob[A.best] * 100)}%`;
    tags[tags.length - 1].pos.set(wallX(5) + BAR0 + A.prob[A.best] * BAR + 2.2, (4.5 - A.best) * OUT_STEP, 0);
    const a = new THREE.Vector3(), b = new THREE.Vector3();
    glow.begin(); packets.begin();
    for (const [list, rgb, k] of [[links, LASER, 1], [rival, RIVAL, 0.7]]) for (const L of list) {
      unitPos(...L.from, a); unitPos(...L.to, b);
      glow.add(a, b, rgb, k * (0.045 + 0.17 * L.s), L.from[0] * D);
      packets.add(a, b, rgb, k * (0.28 + 0.8 * L.s), L.from[0] * D);
    }
    glow.end(); packets.end();
    dirty = true;
  }

  // one unit marked, with what it reads in the wall before it
  function look(unit, reads) {
    const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), d = new THREE.Vector3();
    probe.begin();
    const rect = (layer, map, r0, c0, r1, c1, gain) => {
      const h = layer === 5 ? 1.4 : WALLS[layer].T / WALLS[layer].n / 2;
      unitPos(layer, map, r0, c0, a); unitPos(layer, map, r1, c1, b);
      const y0 = a.y + h, y1 = b.y - h, z0 = a.z - h, z1 = b.z + h, x = a.x - 0.05;
      const cs = [[y0, z0], [y0, z1], [y1, z1], [y1, z0]];
      for (let i = 0; i < 4; i++) { c.set(x, cs[i][0], cs[i][1]); d.set(x, cs[(i + 1) % 4][0], cs[(i + 1) % 4][1]); probe.add(c, d, AMBER, gain); }
      return cs.map(([y, z]) => new THREE.Vector3(x, y, z));
    };
    if (unit) {
      const [layer, map, row, colm] = unit;
      const own = rect(layer, map, row, colm, row, colm, 1.6);
      for (const bx of reads?.boxes || []) { const cs = rect(bx[0], bx[1], bx[2], bx[3], bx[4], bx[5], 1.1); for (let i = 0; i < 4; i++) probe.add(cs[i], own[i], AMBER, 0.5); }
      if (reads?.inputs?.length) {
        const m = Math.abs(reads.inputs[0].v) || 1; unitPos(...unit, b);
        for (const e of reads.inputs) { unitPos(...e.from, a); probe.add(a, b, e.v > 0 ? LASER : RIVAL, 0.25 + 0.9 * Math.abs(e.v) / m); }
      }
    }
    probe.end();
    glow.line.visible = !unit; packets.line.visible = !unit && !reducedMotion;
    dirty = true;
  }

  // ── which unit is under the pointer: the walls are flat, so this is plain geometry ──
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(), inv = new THREE.Matrix4(), o = new THREE.Vector3(), dv = new THREE.Vector3();
  function pick(clientX, clientY) {
    const r = canvas.getBoundingClientRect();
    ndc.set(((clientX - r.left) / r.width) * 2 - 1, -((clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera); inv.copy(root.matrixWorld).invert();
    o.copy(ray.ray.origin).applyMatrix4(inv); dv.copy(ray.ray.direction).transformDirection(inv);
    if (Math.abs(dv.x) < 1e-6) return null;
    let hit = null, tBest = Infinity;
    for (let l = 0; l <= 5; l++) {
      const t = (wallX(l) - o.x) / dv.x; if (t <= 0 || t >= tBest) continue;
      const y = o.y + dv.y * t, z = o.z + dv.z * t;
      if (l === 5) { const k = Math.round(4.5 - y / OUT_STEP); if (k >= 0 && k <= 9 && Math.abs(z) < 1.8 && Math.abs(y - (4.5 - k) * OUT_STEP) < 1.6) { hit = [5, 0, k, 0]; tBest = t; } continue; }
      const L = WALLS[l], pitch = L.T + L.gap, rows = rowsOf(L);
      const cz = Math.floor((z + wallW(L) / 2 + L.gap / 2) / pitch), ry = Math.floor((wallH(L) / 2 + L.gap / 2 - y) / pitch);
      if (cz < 0 || cz >= L.cols || ry < 0 || ry >= rows) continue;
      const f = ry * L.cols + cz; if (f >= L.maps) continue;
      const c0 = unitPos(l, f, 0, 0), cell = L.T / L.n;
      const cc = Math.floor((z - (c0.z - cell / 2)) / cell), rr = Math.floor(((c0.y + cell / 2) - y) / cell);
      if (cc < 0 || cc >= L.n || rr < 0 || rr >= L.n) continue;
      hit = [l, f, rr, cc]; tBest = t;
    }
    return hit;
  }
  let downAt = null;
  canvas.addEventListener("pointermove", (e) => { if (e.pointerType === "mouse" && !e.buttons) onPick?.(pick(e.clientX, e.clientY)); });
  canvas.addEventListener("pointerleave", (e) => { if (e.pointerType === "mouse") onPick?.(null); });
  canvas.addEventListener("pointerdown", (e) => { downAt = [e.clientX, e.clientY]; });
  canvas.addEventListener("pointerup", (e) => { if (downAt && Math.hypot(e.clientX - downAt[0], e.clientY - downAt[1]) < 6 && e.pointerType !== "mouse") onPick?.(pick(e.clientX, e.clientY)); downAt = null; });

  // ── drawing ──
  let running = false, visible = true, t0 = performance.now(), sway = 0;
  const v = new THREE.Vector3();
  function place() {
    for (const t of tags) {
      v.copy(t.pos).applyMatrix4(root.matrixWorld).project(camera);
      t.e.style.transform = `translate(${((v.x + 1) / 2 * W).toFixed(1)}px, ${((1 - v.y) / 2 * H).toFixed(1)}px)`;
    }
  }
  function frame(now) {
    if (!running) return;
    const t = (now - t0) / 1000;
    if (!reducedMotion) {
      sway += ((took ? 0 : 1) - sway) * 0.04;
      root.rotation.y = 0.07 * sway * Math.sin(t * 0.32); root.updateMatrixWorld();
      packets.mat.dashOffset = -((t * SPEED) % PERIOD);
      controls.update(); dirty = true;
    }
    if (dirty) { place(); composer.render(); dirty = false; }
    requestAnimationFrame(frame);
  }
  const start = () => { if (!running && visible) { running = true; requestAnimationFrame(frame); } };
  const stop = () => { running = false; };
  new ResizeObserver(resize).observe(host);
  new IntersectionObserver((es) => { visible = es[0].isIntersecting; if (visible) start(); else stop(); }, { rootMargin: "60px" }).observe(host);
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); stop(); });
  canvas.addEventListener("webglcontextrestored", () => { dirty = true; start(); });
  resize(); start();

  return { update, look, pick, resize, get best() { return best; } };
}
