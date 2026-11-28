// The home page's opening picture (the owner, 28 November 2026): a neural network in the shape of a brain, its neurons
// firing as laser pulses along the connections; the brain turns a little, then the network flows into the shape of
// Indonesia, in about six seconds. Then the glow fades: the map stays as plain dots and lines, with now and then a
// laser-like pulse running along it (the owner, the same day), so it never goes fully still.
//
//   import { brainMap } from "../scripts/home/brain-map.js";
//   brainMap(hostElement, { reducedMotion });       // returns { replay, dispose }
//
// The brain is drawn here from a seeded random field (two hemispheres with a groove between them, the cerebellum and the
// brain stem); Indonesia comes from src/data/brain-map-points.json (tools/brain-map-points.py, from the Natural Earth
// coastline). Each neuron of the brain is given a place on the map, west to east as left to right, so the network flows
// across rather than scattering. Nothing is data: it is an illustration.
import * as THREE from "three";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { LineSegments2 } from "three/examples/jsm/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "three/examples/jsm/lines/LineSegmentsGeometry.js";
import { LineMaterial } from "three/examples/jsm/lines/LineMaterial.js";
import MAP from "../../data/brain-map-points.json";

const MINT = new THREE.Color("#4FD8C0"), MINT_DEEP = new THREE.Color("#2A9C8C"), AMBER = new THREE.Color("#FFC56B");
const WHITE = new THREE.Color("#F4FFFC"), GROUND = new THREE.Color("#0A0E0D");   // --accent, and --ground behind it
const T = { in: 0.6, turnEnd: 3.2, morph0: 2.5, spread: 0.7, travel: 1.7, brainOff: [3.0, 4.1], mapOn: [3.9, 5.0], settle: 6.0 };

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const sine = (x) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(x));
const ramp = (t, [a, b]) => clamp((t - a) / (b - a));

function rand(seed) {                                  // mulberry32: the same brain on every visit
  return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}

// ── the brain: points near the surface of two hemispheres, the cerebellum and the stem ──
function brainPoints(n, R) {
  const out = [];
  const gyri = (u, v) => 0.045 * Math.sin(11 * u + 3.2 * Math.sin(4 * v)) * Math.sin(9 * v + 2.1 * Math.cos(5 * u));
  while (out.length < n) {
    const k = R();
    if (k < 0.1) {                                     // the cerebellum, two lobes under the back
      const s = R() < 0.5 ? -1 : 1, u = R() * Math.PI * 2, v = Math.acos(2 * R() - 1), sh = 0.86 + 0.14 * Math.cbrt(R());
      out.push([s * 0.2 + 0.22 * Math.sin(v) * Math.cos(u) * sh, -0.42 + 0.15 * Math.cos(v) * sh + 0.012 * Math.sin(24 * u),
        -0.5 + 0.2 * Math.sin(v) * Math.sin(u) * sh]);
      continue;
    }
    if (k < 0.125) {                                   // the stem
      const a = R() * Math.PI * 2, h = R();
      out.push([0.06 * Math.cos(a), -0.36 - 0.42 * h, -0.24 - 0.12 * h + 0.06 * Math.sin(a)]);
      continue;
    }
    const s = R() < 0.5 ? -1 : 1;                      // a hemisphere
    const u = R() * Math.PI * 2, v = Math.acos(2 * R() - 1);
    let x = Math.sin(v) * Math.cos(u), y = Math.cos(v), z = Math.sin(v) * Math.sin(u);
    if (s * x < -0.15) { x = -x; }                     // keep each half on its own side, a flat inner face
    const sh = 0.84 + 0.16 * Math.cbrt(R()) + gyri(u, v);
    x *= 0.34 * sh; y *= 0.5 * sh; z *= 0.78 * sh;
    x += s * 0.3;                                      // the two halves side by side, a groove between
    if (y < -0.05) y *= 0.62;                          // flatter underneath
    if (y < 0.02 && z > -0.2 && z < 0.5) {                                                   // the temporal lobes
      const k = 1 - Math.abs(z - 0.15) / 0.35; x += s * 0.05 * k; y -= 0.13 * k * Math.min(1, -y / 0.2 + 0.4);
    }
    if (Math.abs(x) < 0.07) y -= 0.05;                 // the groove dips at the top
    out.push([x, y + 0.06, z]);
  }
  return out;
}

function knn(P, k, maxD) {                             // each point joined to its k nearest, no doubles
  const n = P.length / 3, seen = new Set(), E = [];
  for (let i = 0; i < n; i++) {
    const best = [];
    for (let j = 0; j < n; j++) {
      if (j === i) continue;
      const dx = P[3 * i] - P[3 * j], dy = P[3 * i + 1] - P[3 * j + 1], dz = P[3 * i + 2] - P[3 * j + 2];
      const d = dx * dx + dy * dy + dz * dz;
      if (d > maxD * maxD) continue;
      if (best.length < k) { best.push([d, j]); best.sort((a, b) => a[0] - b[0]); }
      else if (d < best[k - 1][0]) { best[k - 1] = [d, j]; best.sort((a, b) => a[0] - b[0]); }
    }
    for (const [, j] of best) { const key = i < j ? i * n + j : j * n + i; if (!seen.has(key)) { seen.add(key); E.push(i, j); } }
  }
  return E;
}

function glowTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 64;
  const g = c.getContext("2d"), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.12, "rgba(255,255,255,0.85)");
  r.addColorStop(0.3, "rgba(255,255,255,0.22)"); r.addColorStop(0.6, "rgba(255,255,255,0.04)"); r.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

function pointsMaterial(tex, px) {
  return new THREE.ShaderMaterial({
    uniforms: { uTex: { value: tex }, uPx: { value: px } },
    vertexShader: `uniform float uPx; attribute float aSize; attribute vec3 aColor; varying vec3 vC;
      void main() { vC = aColor; vec4 mv = modelViewMatrix * vec4(position, 1.0);
        gl_PointSize = aSize * uPx / -mv.z; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform sampler2D uTex; varying vec3 vC;
      void main() { vec4 t = texture2D(uTex, gl_PointCoord); gl_FragColor = vec4(vC * t.a, t.a); }`,
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  });
}

export function brainMap(host, { reducedMotion = false } = {}) {
  const small = host.clientWidth < 380;                // the desktop column is about 450 to 520 px wide
  const R = rand(20261128);
  // ── Indonesia's neurons (fewer on a phone) and the brain's, the same count ──
  const pick = (arr, every) => arr.filter((_, i) => i % every === 0);
  const land = pick(MAP.land, small ? 2 : 1), coast = pick(MAP.coast, small ? 2 : 1);
  const mapLL = [...land.map((p) => [...p, 0]), ...coast.map((p) => [...p, 1])];
  const n = mapLL.length;
  const MAPW = 3.3, cLon = 117.9, cLat = -2.4, sc = MAPW / 46.2;
  const mapXYZ = mapLL.map(([lo, la]) => [(lo - cLon) * sc, (la - cLat) * sc, (R() - 0.5) * 0.03]);
  // seen from the side (its front to the right), the view in which a brain reads as a brain
  const brainXYZ = brainPoints(n, R).map(([x, y, z]) => [z * 1.3, y * 1.3, -x * 1.3]);

  // pair them: left to right as west to east, then within each slice bottom to top as south to north
  const bOrd = [...brainXYZ.keys()].sort((a, b) => brainXYZ[a][0] - brainXYZ[b][0]);
  const mOrd = [...mapXYZ.keys()].sort((a, b) => mapXYZ[a][0] - mapXYZ[b][0]);
  const pairTo = new Int32Array(n), SL = small ? 40 : 70;
  for (let s = 0; s < n; s += SL) {
    const bs = bOrd.slice(s, s + SL).sort((a, b) => brainXYZ[a][1] - brainXYZ[b][1]);
    const ms = mOrd.slice(s, s + SL).sort((a, b) => mapXYZ[a][1] - mapXYZ[b][1]);
    bs.forEach((b, i) => { pairTo[b] = ms[i]; });
  }
  const A = new Float32Array(3 * n), B = new Float32Array(3 * n), delay = new Float32Array(n), isCoast = new Uint8Array(n);
  const lift = new Float32Array(3 * n);
  for (let i = 0; i < n; i++) {
    const m = pairTo[i];
    A.set(brainXYZ[i], 3 * i); B.set(mapXYZ[m], 3 * i); isCoast[i] = mapLL[m][2];
    delay[i] = T.spread * clamp((mapXYZ[m][0] / MAPW) + 0.5) + 0.12 * R();      // a wave from west to east
    lift[3 * i] = (R() - 0.5) * 0.3; lift[3 * i + 1] = 0.04 + 0.14 * R(); lift[3 * i + 2] = 0.18 + 0.3 * R();
  }
  const bE = knn(A, 3, 0.2), mE = knn(B, 3, 0.11);
  const adj = (E) => { const a = Array.from({ length: n }, () => []); for (let e = 0; e < E.length; e += 2) { a[E[e]].push(e / 2); a[E[e + 1]].push(e / 2); } return a; };
  const bAdj = adj(bE), mAdj = adj(mE);

  // ── the stage ──
  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: "high-performance" });
  const dpr = Math.min(window.devicePixelRatio || 1, small ? 1.5 : 2);
  renderer.setPixelRatio(dpr);
  renderer.setClearColor(GROUND, 1);
  host.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  scene.background = GROUND.clone();                  // as the scene's background, not only the clear colour: through the
                                                      // bloom passes a clear colour came out converted twice (grey)
  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 50);
  const group = new THREE.Group(); scene.add(group);
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.75, 0.12, 0.5);
  composer.addPass(bloom); composer.addPass(new OutputPass());
  const tex = glowTexture();

  // neurons
  const pos = new Float32Array(A), size = new Float32Array(n), col = new Float32Array(3 * n), glow = new Float32Array(n);
  const base = new Float32Array(n);
  for (let i = 0; i < n; i++) base[i] = (small ? 7 : 6.2) * (0.75 + 0.5 * R());
  const nGeo = new THREE.BufferGeometry();
  nGeo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  nGeo.setAttribute("aSize", new THREE.BufferAttribute(size, 1));
  nGeo.setAttribute("aColor", new THREE.BufferAttribute(col, 3));
  const nMat = pointsMaterial(tex, 1);
  group.add(new THREE.Points(nGeo, nMat));

  // connections: one set for the brain, one for the map
  const lines = (E, color) => {
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(E.length * 3), 3));
    const m = new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false });
    const l = new THREE.LineSegments(g, m); group.add(l); return l;
  };
  const bLines = lines(bE, MINT_DEEP), mLines = lines(mE, MINT_DEEP);
  const writeLines = (l, E) => { const p = l.geometry.attributes.position.array;
    for (let e = 0; e < E.length; e++) { p[3 * e] = pos[3 * E[e]]; p[3 * e + 1] = pos[3 * E[e] + 1]; p[3 * e + 2] = pos[3 * E[e] + 2]; }
    l.geometry.attributes.position.needsUpdate = true; };

  // laser pulses: a bright head and a short streak behind it, travelling along a connection
  // each pulse keeps its last TRAIL positions and draws them as a line that fades to its tail, so it reads as a laser
  // streak even across several short connections
  const PN = reducedMotion ? 0 : small ? 70 : 150, TRAIL = 14, MAP_PULSES = 4;
  const pulses = Array.from({ length: PN }, () => ({ on: false }));
  const hPos = new Float32Array(3 * PN), hSize = new Float32Array(PN), hCol = new Float32Array(3 * PN);
  const hGeo = new THREE.BufferGeometry();
  hGeo.setAttribute("position", new THREE.BufferAttribute(hPos, 3));
  hGeo.setAttribute("aSize", new THREE.BufferAttribute(hSize, 1));
  hGeo.setAttribute("aColor", new THREE.BufferAttribute(hCol, 3));
  const hMat = pointsMaterial(tex, 1);
  group.add(new THREE.Points(hGeo, hMat));
  const sPos = new Float32Array(6 * (TRAIL - 1) * PN), sCol = new Float32Array(6 * (TRAIL - 1) * PN);
  // the trails are drawn as lines a few pixels wide (as the CNN lesson's laser view does), so a pulse still reads as a
  // laser once the glow is gone; their buffers are written in place every frame, nothing reallocated
  const sGeo = new LineSegmentsGeometry();
  sGeo.setPositions(sPos); sGeo.setColors(sCol);
  const sPosBuf = sGeo.attributes.instanceStart.data, sColBuf = sGeo.attributes.instanceColorStart.data;
  const sMat = new LineMaterial({ linewidth: 2.2, vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false });
  const trails = new LineSegments2(sGeo, sMat); trails.frustumCulled = false; group.add(trails);

  // the next connection: at random to start; after that, on the map, the one that goes on most nearly straight, so a
  // pulse runs like a laser along the islands instead of zig-zagging
  const fire = (p, from, map) => {
    const E = map ? mE : bE, list = (map ? mAdj : bAdj)[from];
    if (!list.length) { p.on = false; return; }
    let e = list[Math.floor(R() * list.length)];
    if (map && p.on && p.b === from) {
      const px = pos[3 * from] - pos[3 * p.a], py = pos[3 * from + 1] - pos[3 * p.a + 1], pl = Math.hypot(px, py) || 1;
      let best = -9;
      for (const c of list) {
        const o = E[2 * c] === from ? E[2 * c + 1] : E[2 * c];
        if (o === p.a) continue;                                   // never straight back
        const qx = pos[3 * o] - pos[3 * from], qy = pos[3 * o + 1] - pos[3 * from + 1], ql = Math.hypot(qx, qy) || 1;
        const score = (px * qx + py * qy) / (pl * ql) + 0.35 * R();
        if (score > best) { best = score; e = c; }
      }
    }
    const a = E[2 * e], b = E[2 * e + 1];
    Object.assign(p, { on: true, map, a: a === from ? a : b, b: a === from ? b : a, t: 0,
      v: map ? 1.3 + 0.6 * R() : 1.4 + 1.6 * R() });
  };
  const spawn = (p, map) => { p.hop = 0; p.trail = []; fire(p, Math.floor(R() * n), map); };

  // ── sizing: the brain's height and the map's width both fit ──
  let W = 1, H = 1;
  function resize() {
    W = Math.max(1, host.clientWidth); H = Math.max(1, host.clientHeight);
    renderer.setSize(W, H, false); composer.setSize(W, H); sMat.resolution.set(W, H);
    bloom.resolution.set(W / 2, H / 2);
    camera.aspect = W / H;
    const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    const dist = Math.max(1.9 / 2 / tan, (MAPW * 1.22) / 2 / (tan * camera.aspect));
    camera.position.set(0, 0.15, dist); camera.lookAt(0, -0.02, 0); camera.updateProjectionMatrix();
    nMat.uniforms.uPx.value = hMat.uniforms.uPx.value = H * dpr * 0.017;   // sizes follow the picture's height
    if (reducedMotion) frame(99, 0);
  }
  resize();
  const ro = new ResizeObserver(resize); ro.observe(host);

  // ── one frame at time t (seconds since the start) ──
  let t0 = performance.now(), last = t0, raf = 0, running = false, visible = true;
  function frame(t, dt) {
    const fadeIn = sine(t / T.in);
    // turn: the brain swings a little, then faces the reader as it becomes the map, which tilts back like a table
    const morphAll = clamp((t - T.morph0) / (T.spread + 0.12 + T.travel));
    group.rotation.y = t < T.turnEnd ? -0.45 + 0.75 * sine(t / T.turnEnd) : 0.3 * (1 - sine((t - T.turnEnd) / 1.8));
    group.rotation.x = 0.06 - 0.36 * sine(morphAll * 1.05);
    group.rotation.z = 0;
    if (t > T.settle) group.rotation.y += 0.035 * Math.sin((t - T.settle) * 0.35);      // never fully still
    group.position.y = -0.04 * sine(morphAll);

    let moving = false;
    for (let i = 0; i < n; i++) {
      const raw = clamp((t - T.morph0 - delay[i]) / T.travel), p = ease(raw);
      if (raw > 0 && raw < 1) moving = true;
      const arc = Math.sin(Math.PI * p);
      for (let k = 0; k < 3; k++) pos[3 * i + k] = A[3 * i + k] + (B[3 * i + k] - A[3 * i + k]) * p + lift[3 * i + k] * arc;
      const to = isCoast[i] ? AMBER : MINT;
      const g = glow[i]; glow[i] = g * Math.exp(-dt * 3.2);
      const w = Math.min(1, g * 0.8), dim = fadeIn * (isCoast[i] ? 0.34 + 0.46 * p : 0.34 + 0.12 * p) * (1 + 1.2 * w);
      col[3 * i] = ((MINT.r + (to.r - MINT.r) * p) * (1 - w) + WHITE.r * w) * dim;          // no objects made per frame
      col[3 * i + 1] = ((MINT.g + (to.g - MINT.g) * p) * (1 - w) + WHITE.g * w) * dim;
      col[3 * i + 2] = ((MINT.b + (to.b - MINT.b) * p) * (1 - w) + WHITE.b * w) * dim;
      size[i] = base[i] * (1 + 0.95 * g) * (1 - 0.4 * p);
    }
    nGeo.attributes.position.needsUpdate = nGeo.attributes.aColor.needsUpdate = nGeo.attributes.aSize.needsUpdate = true;
    const unglow = ramp(t, [T.mapOn[0], T.settle - 0.4]);          // the map is drawn plain: no bloom once it has formed
    bloom.strength = 0.75 * (1 - unglow); bloom.enabled = unglow < 1;
    bLines.material.opacity = 0.5 * fadeIn * (1 - ramp(t, T.brainOff));
    mLines.material.opacity = 0.5 * ramp(t, T.mapOn);
    if (bLines.material.opacity > 0.001) writeLines(bLines, bE);
    if (mLines.material.opacity > 0.001 && (moving || !mLines.userData.written)) { writeLines(mLines, mE); mLines.userData.written = !moving; }
    bLines.visible = bLines.material.opacity > 0.001; mLines.visible = mLines.material.opacity > 0.001;

    // pulses: on the brain until it dissolves, on the map once it has formed; a pulse that arrives lights its neuron
    // and often sets off the next one from there, so activity runs through the network in chains
    const onBrain = t < T.brainOff[1] - 0.3, onMap = t > T.mapOn[0];
    let mapLive = 0; for (const P of pulses) if (P.on && P.map) mapLive++;
    for (let q = 0; q < PN; q++) {
      const P = pulses[q];
      if (!P.on) {
        if (onBrain) { if (R() < dt * 6) spawn(P, false); }
        else if (onMap && mapLive < MAP_PULSES && R() < dt * 1.2) { spawn(P, true); mapLive++; }   // now and then
      }
      else {
        if ((P.map && !onMap) || (!P.map && !onBrain)) P.on = false;
        else {
          const ax = pos[3 * P.a], ay = pos[3 * P.a + 1], az = pos[3 * P.a + 2];
          const len = Math.hypot(pos[3 * P.b] - ax, pos[3 * P.b + 1] - ay, pos[3 * P.b + 2] - az) || 0.01;
          P.t += (dt * P.v * 0.5) / len;
          if (P.t >= 1) {
            if (!P.map) glow[P.b] = 1;                 // neurons flare in the brain only
            P.hop++;
            if (P.hop < (P.map ? 22 : 7) && R() < (P.map ? 0.96 : 0.78)) fire(P, P.b, P.map); else P.on = false;
          }
        }
      }
      const show = P.on ? 1 : 0;
      if (show) {
        const ax = pos[3 * P.a], ay = pos[3 * P.a + 1], az = pos[3 * P.a + 2], bx = pos[3 * P.b], by = pos[3 * P.b + 1], bz = pos[3 * P.b + 2];
        const h = Math.min(1, P.t);
        const x = ax + (bx - ax) * h, y = ay + (by - ay) * h, z = az + (bz - az) * h;
        hPos[3 * q] = x; hPos[3 * q + 1] = y; hPos[3 * q + 2] = z;
        P.trail.push(x, y, z); if (P.trail.length > 3 * TRAIL) P.trail.splice(0, 3);
        const c = P.map ? AMBER : WHITE, k = fadeIn, m = P.trail.length / 3, o = 6 * (TRAIL - 1) * q;
        hCol[3 * q] = c.r * k; hCol[3 * q + 1] = c.g * k; hCol[3 * q + 2] = c.b * k; hSize[q] = P.map ? 4.5 : small ? 13 : 11;
        for (let j = 0; j < TRAIL - 1; j++) {
          const v = o + 6 * j;
          if (j + 1 >= m) { sCol.fill(0, v, v + 6); continue; }
          const lit = (P.map ? 1 : 0.38) * k;                                   // under the brain's bloom, dimmer
          const f0 = (j + 1) / (m - 1 || 1) * lit, f1 = (j + 2) / (m - 1 || 1) * lit;   // brighter toward the head
          for (let d = 0; d < 3; d++) { sPos[v + d] = P.trail[3 * j + d]; sPos[v + 3 + d] = P.trail[3 * j + 3 + d]; }
          sCol[v] = c.r * f0 * (j ? 1 : 0); sCol[v + 1] = c.g * f0 * (j ? 1 : 0); sCol[v + 2] = c.b * f0 * (j ? 1 : 0);
          sCol[v + 3] = c.r * f1; sCol[v + 4] = c.g * f1; sCol[v + 5] = c.b * f1;
        }
      } else { hSize[q] = 0; if (P.trail) P.trail.length = 0; sCol.fill(0, 6 * (TRAIL - 1) * q, 6 * (TRAIL - 1) * (q + 1)); }
    }
    hGeo.attributes.position.needsUpdate = hGeo.attributes.aColor.needsUpdate = hGeo.attributes.aSize.needsUpdate = true;
    sPosBuf.array.set(sPos); sPosBuf.needsUpdate = true; sColBuf.array.set(sCol); sColBuf.needsUpdate = true;
    composer.render();
  }

  function loop(now) {
    raf = 0;
    if (!running) return;
    const t = (now - t0) / 1000;
    if (t > T.settle + 1 && now - last < 32) { raf = requestAnimationFrame(loop); return; }   // settled: about 30 frames a second
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    frame(t, dt);
    raf = requestAnimationFrame(loop);
  }
  function start() { if (running || reducedMotion || !visible || document.hidden) return; running = true; last = performance.now(); raf = requestAnimationFrame(loop); }
  function stop() { running = false; if (raf) cancelAnimationFrame(raf); raf = 0; }

  if (reducedMotion) frame(99, 0);                    // the finished map, still, for readers who ask for less motion (resize redraws it)
  else start();
  const io = new IntersectionObserver((es) => { visible = es[0].isIntersecting; if (visible) { const gap = performance.now() - last; t0 += Math.max(0, gap - 16); start(); } else stop(); }, { rootMargin: "80px" });
  io.observe(host);
  const vis = () => { if (document.hidden) stop(); else { const gap = performance.now() - last; t0 += Math.max(0, gap - 16); start(); } };
  document.addEventListener("visibilitychange", vis);

  return {
    replay() { if (reducedMotion) return; bloom.enabled = true; for (const p of pulses) p.on = false; glow.fill(0); mLines.userData.written = false; t0 = performance.now(); last = t0; start(); },
    dispose() { stop(); io.disconnect(); ro.disconnect(); document.removeEventListener("visibilitychange", vis); renderer.dispose(); renderer.domElement.remove(); },
  };
}
