// The home page's opening picture (the owner, 28 November 2026): one network of neurons that keeps turning while it
// becomes, in a loop, a brain, the map of Indonesia and the openstudy.id logo, about three seconds each. In the brain
// the neurons fire as laser pulses and flare where a pulse lands; the map and the logo are drawn plain, with now and
// then a laser-like pulse running along them.
//
//   import { brainMap } from "../scripts/home/brain-map.js";
//   brainMap(hostElement, { reducedMotion });       // returns { replay, dispose }
//
// The brain is drawn from a seeded random field (two hemispheres, the temporal lobe, the cerebellum and the stem, seen
// from the side); Indonesia comes from src/data/brain-map-points.json (tools/brain-map-points.py, from the Natural Earth
// coastline); the logo is drawn on a hidden canvas from the site's own mark and wordmark and sampled pixel by pixel,
// keeping each pixel's colour. Each neuron has a place in all three, paired left to right, so the network flows across
// rather than scattering. Nothing here is data: it is an illustration.
import * as THREE from "three";
import { LineSegments2 } from "three/examples/jsm/lines/LineSegments2.js";
import { LineSegmentsGeometry } from "three/examples/jsm/lines/LineSegmentsGeometry.js";
import { LineMaterial } from "three/examples/jsm/lines/LineMaterial.js";
import MAP from "../../data/brain-map-points.json";

const MINT = new THREE.Color("#4FD8C0"), MINT_DEEP = new THREE.Color("#2A9C8C"), AMBER = new THREE.Color("#FFC56B");
const WHITE = new THREE.Color("#F4FFFC");
const MARK = "M11.6 9.6L6.2 12.7L6.2 19.3L11.6 22.4L20.4 9.6L25.8 12.7L25.8 19.3L20.4 22.4";   // the brand mark, Page.astro

// The canvas is transparent, so the page's own soft glow behind it shows through and no box shows (an opaque canvas
// did). Light is added up on it, and each neuron writes as much opacity as it has brightness (a canvas whose pixels
// carry colour with no opacity is dropped by the browser), so on the dark page it reads as added light.
const ADD = { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation,
  blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.SrcAlphaFactor, blendDstAlpha: THREE.OneFactor };
const ADD_PREMULTIPLIED = { ...ADD, blendSrc: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor };   // the neurons' own shader
// three's line materials, patched the same way: colour times opacity, and opacity = brightness, so a trail's dark tail
// writes nothing (with plain opacity it drew as a black line over the page's glow)
function lightOnly(material) {
  material.onBeforeCompile = (sh) => {
    sh.fragmentShader = sh.fragmentShader.replace("#include <premultiplied_alpha_fragment>", `#include <premultiplied_alpha_fragment>
      gl_FragColor.rgb *= gl_FragColor.a; gl_FragColor.a = max(gl_FragColor.r, max(gl_FragColor.g, gl_FragColor.b));`);
  };
  material.customProgramCacheKey = () => "light-only";
  return material;
}

const STEP = 3, CYCLE = 3 * STEP;                     // brain, map, logo: three seconds each, then round again
const HOLD = 1.75, SPREAD = 0.35, TRAVEL = 0.9;       // in each step: the shape holds, then flows west to east
const BRAIN = 0, MAPS = 1, LOGO = 2;
const LINE_ALPHA = [0.5, 0.5, 0.38], SIZE = [1, 0.6, 0.62], PITCH = [0.05, -0.28, -0.06];

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ease = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const sine = (x) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(x));
const ramp = (t, a, b) => clamp((t - a) / (b - a));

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
    if (s * x < -0.15) x = -x;                         // keep each half on its own side, a flat inner face
    const sh = 0.84 + 0.16 * Math.cbrt(R()) + gyri(u, v);
    x *= 0.34 * sh; y *= 0.5 * sh; z *= 0.78 * sh;
    x += s * 0.3;                                      // the two halves side by side, a groove between
    if (y < -0.05) y *= 0.62;                          // flatter underneath
    if (y < 0.02 && z > -0.2 && z < 0.5) {             // the temporal lobes
      const q = 1 - Math.abs(z - 0.15) / 0.35; x += s * 0.05 * q; y -= 0.13 * q * Math.min(1, -y / 0.2 + 0.4);
    }
    if (Math.abs(x) < 0.07) y -= 0.05;                 // the groove dips at the top
    out.push([x, y + 0.06, z]);
  }
  // seen from the side (its front to the right), the view in which a brain reads as a brain
  return out.map(([x, y, z]) => [z * 1.3, y * 1.3, -x * 1.3]);
}

// ── the logo: the mark and the wordmark drawn on a hidden canvas, sampled pixel by pixel ──
const LOGOW = 3.3;
async function logoPoints(n, R) {
  try { await document.fonts.load('600 110px "IBM Plex Sans"'); } catch { /* the fallback face is close enough */ }
  const S = 5, W = 232 * S, H = 56 * S;               // brand/logo/logo-dark.svg's own layout, five times larger
  const draw = (paint) => {
    const c = document.createElement("canvas"); c.width = W; c.height = H;
    const g = c.getContext("2d", { willReadFrequently: true }); paint(g); return g.getImageData(0, 0, W, H).data;
  };
  const mark = draw((g) => {
    g.translate(4 * S, 8 * S); g.scale(1.25 * S, 1.25 * S);
    g.strokeStyle = "#4FD8C0"; g.lineWidth = 3.1; g.lineJoin = "miter"; g.miterLimit = 9; g.stroke(new Path2D(MARK));
  });
  const word = draw((g) => {
    g.font = '600 110px "IBM Plex Sans", "Helvetica Neue", Helvetica, Arial, sans-serif'; g.textBaseline = "middle";
    g.fillStyle = "#E8EFEC"; g.fillText("openstudy", 56 * S, 28 * S);
    g.fillStyle = "#4FD8C0"; g.fillText(".id", 56 * S + g.measureText("openstudy").width + 2, 28 * S);
  });
  const pick = (data, k) => {
    const all = [];
    for (let y = 1; y < H; y += 3) for (let x = 1; x < W; x += 3) {
      const o = 4 * (y * W + x); if (data[o + 3] > 140) all.push([x, y, data[o], data[o + 1], data[o + 2]]);
    }
    for (let i = all.length - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [all[i], all[j]] = [all[j], all[i]]; }
    const out = [];
    for (let i = 0; i < k; i++) { const p = all[i % all.length]; out.push(i < all.length ? p : [p[0] + R() * 2 - 1, p[1] + R() * 2 - 1, p[2], p[3], p[4]]); }
    return out;
  };
  const nMark = Math.round(n * 0.3);
  return [...pick(mark, nMark), ...pick(word, n - nMark)].map(([x, y, r, g, b]) => ({
    p: [((x - W / 2) / W) * LOGOW, (-(y - H / 2) / W) * LOGOW, (R() - 0.5) * 0.02],
    c: new THREE.Color().setRGB(r / 255, g / 255, b / 255, THREE.SRGBColorSpace),
  }));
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

// pair two point sets left to right, and within each slice bottom to top, so a shape flows into the next across
function pairUp(from, to, slice) {
  const n = from.length, out = new Int32Array(n);
  const fo = [...from.keys()].sort((a, b) => from[a][0] - from[b][0]), tsorted = [...to.keys()].sort((a, b) => to[a][0] - to[b][0]);
  for (let s = 0; s < n; s += slice) {
    const fs = fo.slice(s, s + slice).sort((a, b) => from[a][1] - from[b][1]);
    const ts = tsorted.slice(s, s + slice).sort((a, b) => to[a][1] - to[b][1]);
    fs.forEach((f, i) => { out[f] = ts[i]; });
  }
  return out;
}

function glowTexture() {                               // a tight halo: the glow is each neuron's own, no bloom pass
  const c = document.createElement("canvas"); c.width = c.height = 64;
  const g = c.getContext("2d"), r = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  r.addColorStop(0, "rgba(255,255,255,1)"); r.addColorStop(0.1, "rgba(255,255,255,0.8)");
  r.addColorStop(0.24, "rgba(255,255,255,0.2)"); r.addColorStop(0.45, "rgba(255,255,255,0.035)"); r.addColorStop(1, "rgba(255,255,255,0)");
  g.fillStyle = r; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

function pointsMaterial(tex) {
  return new THREE.ShaderMaterial({
    uniforms: { uTex: { value: tex }, uPx: { value: 1 } },
    vertexShader: `uniform float uPx; attribute float aSize; attribute vec3 aColor; varying vec3 vC;
      void main() { vC = aColor; vec4 mv = modelViewMatrix * vec4(position, 1.0);
        gl_PointSize = aSize * uPx / -mv.z; gl_Position = projectionMatrix * mv; }`,
    fragmentShader: `uniform sampler2D uTex; varying vec3 vC;
      void main() { vec4 t = texture2D(uTex, gl_PointCoord); gl_FragColor = vec4(vC * t.a * t.a, 1.0);
        #include <colorspace_fragment>
        gl_FragColor.a = max(gl_FragColor.r, max(gl_FragColor.g, gl_FragColor.b));   // opacity = brightness
      }`,
    ...ADD_PREMULTIPLIED,
  });
}

export function brainMap(host, { reducedMotion = false } = {}) {
  const small = host.clientWidth < 380;                // the desktop column is about 450 to 520 px wide
  const R = rand(20261128);

  // ── the three shapes, one place per neuron in each ──
  const pick = (arr, every) => arr.filter((_, i) => i % every === 0);
  const land = pick(MAP.land, small ? 2 : 1), coast = pick(MAP.coast, small ? 2 : 1);
  const mapLL = [...land.map((p) => [...p, 0]), ...coast.map((p) => [...p, 1])];
  const n = mapLL.length;
  const MAPW = 3.3, sc = MAPW / 46.2;
  const mapXYZ = mapLL.map(([lo, la]) => [(lo - 117.9) * sc, (la + 2.4) * sc, (R() - 0.5) * 0.03]);
  const brainXYZ = brainPoints(n, R);
  const b2m = pairUp(brainXYZ, mapXYZ, small ? 40 : 70);

  const SH = [new Float32Array(3 * n), new Float32Array(3 * n), new Float32Array(3 * n)];   // positions, by shape
  const CO = [new Float32Array(3 * n), new Float32Array(3 * n), new Float32Array(3 * n)];   // colours, by shape
  const delay = new Float32Array(n), lift = new Float32Array(3 * n);
  for (let i = 0; i < n; i++) {
    const m = b2m[i];
    SH[BRAIN].set(brainXYZ[i], 3 * i); SH[MAPS].set(mapXYZ[m], 3 * i);
    CO[BRAIN].set([MINT.r * 0.34, MINT.g * 0.34, MINT.b * 0.34], 3 * i);
    const c = mapLL[m][2] ? AMBER : MINT, d = mapLL[m][2] ? 0.8 : 0.46;
    CO[MAPS].set([c.r * d, c.g * d, c.b * d], 3 * i);
    delay[i] = SPREAD * clamp(mapXYZ[m][0] / MAPW + 0.5) + 0.08 * R();      // a wave from west to east
    lift[3 * i] = (R() - 0.5) * 0.3; lift[3 * i + 1] = 0.04 + 0.14 * R(); lift[3 * i + 2] = 0.18 + 0.3 * R();
  }
  SH[LOGO].set(SH[MAPS]); CO[LOGO].set(CO[MAPS]);    // until the logo has been drawn (a few milliseconds)
  const E = [knn(SH[BRAIN], 3, 0.2), knn(SH[MAPS], 3, 0.11), []];
  const adjOf = (Es) => { const a = Array.from({ length: n }, () => []); for (let e = 0; e < Es.length; e += 2) { a[Es[e]].push(e / 2); a[Es[e + 1]].push(e / 2); } return a; };
  const ADJ = [adjOf(E[0]), adjOf(E[1]), adjOf([])];

  // ── the stage ──
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, premultipliedAlpha: true, powerPreference: "high-performance" });
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(dpr);
  renderer.setClearColor(0x000000, 0);
  host.appendChild(renderer.domElement);
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(30, 1, 0.1, 50);
  const group = new THREE.Group(); scene.add(group);
  const tex = glowTexture();

  // neurons
  const pos = new Float32Array(SH[BRAIN]), size = new Float32Array(n), col = new Float32Array(3 * n), glow = new Float32Array(n);
  const base = new Float32Array(n);
  for (let i = 0; i < n; i++) base[i] = 6.2 * (0.75 + 0.5 * R());
  const nGeo = new THREE.BufferGeometry();
  nGeo.setAttribute("position", new THREE.BufferAttribute(pos, 3));
  nGeo.setAttribute("aSize", new THREE.BufferAttribute(size, 1));
  nGeo.setAttribute("aColor", new THREE.BufferAttribute(col, 3));
  const nMat = pointsMaterial(tex);
  group.add(new THREE.Points(nGeo, nMat));

  // connections: one set per shape, each faded in and out with its shape
  const L = [0, 1, 2].map(() => {
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(3), 3));
    const l = new THREE.LineSegments(g, lightOnly(new THREE.LineBasicMaterial({ color: MINT_DEEP, opacity: 0, ...ADD_PREMULTIPLIED })));
    l.visible = false; group.add(l); return l;
  });
  const setEdges = (k) => { L[k].geometry.setAttribute("position", new THREE.BufferAttribute(new Float32Array(Math.max(3, E[k].length * 3)), 3)); L[k].userData.still = false; };
  setEdges(0); setEdges(1);
  const writeLines = (k) => { const p = L[k].geometry.attributes.position.array, Ek = E[k];
    for (let e = 0; e < Ek.length; e++) { p[3 * e] = pos[3 * Ek[e]]; p[3 * e + 1] = pos[3 * Ek[e] + 1]; p[3 * e + 2] = pos[3 * Ek[e] + 2]; }
    L[k].geometry.attributes.position.needsUpdate = true; };

  // the logo, as soon as the font is ready; paired to the map's places, left to right
  logoPoints(n, R).then((pts) => {
    const m2l = pairUp(mapXYZ, pts.map((q) => q.p), small ? 40 : 70);
    for (let i = 0; i < n; i++) { const q = pts[m2l[b2m[i]]]; SH[LOGO].set(q.p, 3 * i);
      CO[LOGO].set([q.c.r * 0.78, q.c.g * 0.78, q.c.b * 0.78], 3 * i); }
    E[LOGO] = knn(SH[LOGO], 3, 0.07); ADJ[LOGO] = adjOf(E[LOGO]); setEdges(LOGO);
  }).catch(() => { /* the logo step then shows the map */ });

  // laser pulses: each keeps its last TRAIL positions, drawn as a line a few pixels wide that fades to its tail
  const PN = reducedMotion ? 0 : 40, TRAIL = 14, PLAIN_PULSES = 4, BRAIN_PULSES = 8;   // occasional, in the brain too (the owner)
  const pulses = Array.from({ length: PN }, () => ({ on: false, trail: [] }));
  const hPos = new Float32Array(3 * PN), hSize = new Float32Array(PN), hCol = new Float32Array(3 * PN);
  const hGeo = new THREE.BufferGeometry();
  hGeo.setAttribute("position", new THREE.BufferAttribute(hPos, 3));
  hGeo.setAttribute("aSize", new THREE.BufferAttribute(hSize, 1));
  hGeo.setAttribute("aColor", new THREE.BufferAttribute(hCol, 3));
  const hMat = pointsMaterial(tex);
  group.add(new THREE.Points(hGeo, hMat));
  const sPos = new Float32Array(6 * (TRAIL - 1) * Math.max(1, PN)), sCol = new Float32Array(6 * (TRAIL - 1) * Math.max(1, PN));
  const sGeo = new LineSegmentsGeometry();
  sGeo.setPositions(sPos); sGeo.setColors(sCol);
  const sPosBuf = sGeo.attributes.instanceStart.data, sColBuf = sGeo.attributes.instanceColorStart.data;
  const sMat = lightOnly(new LineMaterial({ linewidth: 2.2, vertexColors: true, ...ADD_PREMULTIPLIED }));
  const trails = new LineSegments2(sGeo, sMat); trails.frustumCulled = false; group.add(trails);

  // the next connection: at random in the brain; on the map and the logo, the one that goes on most nearly straight,
  // so a pulse runs like a laser instead of zig-zagging
  const fire = (p, from, shape) => {
    const Es = E[shape], list = ADJ[shape][from];
    if (!list || !list.length) { p.on = false; return; }
    let e = list[Math.floor(R() * list.length)];
    if (shape !== BRAIN && p.on && p.b === from) {
      const px = pos[3 * from] - pos[3 * p.a], py = pos[3 * from + 1] - pos[3 * p.a + 1], pl = Math.hypot(px, py) || 1;
      let best = -9;
      for (const c of list) {
        const o = Es[2 * c] === from ? Es[2 * c + 1] : Es[2 * c];
        if (o === p.a) continue;
        const qx = pos[3 * o] - pos[3 * from], qy = pos[3 * o + 1] - pos[3 * from + 1], ql = Math.hypot(qx, qy) || 1;
        const score = (px * qx + py * qy) / (pl * ql) + 0.35 * R();
        if (score > best) { best = score; e = c; }
      }
    }
    const a = Es[2 * e], b = Es[2 * e + 1];
    Object.assign(p, { on: true, shape, a: a === from ? a : b, b: a === from ? b : a, t: 0,
      v: shape === BRAIN ? 1.4 + 1.6 * R() : 1.3 + 0.6 * R() });
  };
  const spawn = (p, shape) => { p.hop = 0; p.trail.length = 0; fire(p, Math.floor(R() * n), shape); };

  // ── sizing: the brain's height and the widest shape both fit ──
  let W = 1, H = 1;
  function resize() {
    W = Math.max(1, host.clientWidth); H = Math.max(1, host.clientHeight);
    renderer.setSize(W, H, false); sMat.resolution.set(W, H);
    camera.aspect = W / H;
    const tan = Math.tan(THREE.MathUtils.degToRad(camera.fov / 2));
    const dist = Math.max(1.95 / 2 / tan, (Math.max(MAPW, LOGOW) * 1.22) / 2 / (tan * camera.aspect));
    camera.position.set(0, 0.15, dist); camera.lookAt(0, -0.02, 0); camera.updateProjectionMatrix();
    nMat.uniforms.uPx.value = hMat.uniforms.uPx.value = H * dpr * 0.017;   // sizes follow the picture's height
    if (reducedMotion) frame(STEP + 1, 0);
  }

  // ── one frame at time t (seconds since the start) ──
  let t0 = performance.now(), last = t0, raf = 0, running = false, visible = true;
  const WH = [WHITE.r * 0.5, WHITE.g * 0.5, WHITE.b * 0.5];
  function frame(t, dt) {
    const fadeIn = sine(t / 0.6);
    t = Math.max(0, t);                                 // a frame's timestamp can fall a hair before the start
    const u = t % CYCLE, k = Math.min(2, Math.floor(u / STEP)), s = u - k * STEP;
    const from = k, to = (k + 1) % 3;
    const flow = ease(clamp((s - HOLD) / (SPREAD + 0.08 + TRAVEL)));

    // always turning: a slow swing either way (a full turn would show the map and the logo edge-on, and backwards)
    group.rotation.y = 0.38 * Math.sin((2 * Math.PI * t) / CYCLE - 0.5);
    group.rotation.x = PITCH[from] + (PITCH[to] - PITCH[from]) * flow;

    let moving = false;
    const A = SH[from], B = SH[to], CA = CO[from], CB = CO[to], zA = SIZE[from], zB = SIZE[to];
    for (let i = 0; i < n; i++) {
      const raw = clamp((s - HOLD - delay[i]) / TRAVEL), p = ease(raw);
      if (raw > 0 && raw < 1) moving = true;
      const arc = Math.sin(Math.PI * p);
      for (let q = 0; q < 3; q++) pos[3 * i + q] = A[3 * i + q] + (B[3 * i + q] - A[3 * i + q]) * p + lift[3 * i + q] * arc;
      const g = glow[i]; glow[i] = g * Math.exp(-dt * 3.2);
      const w = Math.min(1, g * 0.6), f = fadeIn * (1 + 0.7 * w);
      for (let q = 0; q < 3; q++) col[3 * i + q] = ((CA[3 * i + q] + (CB[3 * i + q] - CA[3 * i + q]) * p) * (1 - w) + WH[q] * w) * f;
      size[i] = base[i] * (zA + (zB - zA) * p) * (1 + 0.8 * g);
    }
    nGeo.attributes.position.needsUpdate = nGeo.attributes.aColor.needsUpdate = nGeo.attributes.aSize.needsUpdate = true;

    // connections: the old shape's fade as it starts to flow, the new shape's come in as it settles
    for (let q = 0; q < 3; q++) {
      const a = q === from ? 1 - ramp(s, HOLD - 0.05, HOLD + 0.6) : q === to ? ramp(s, HOLD + 0.85, STEP) : 0;
      L[q].material.opacity = LINE_ALPHA[q] * a * fadeIn;
      L[q].visible = L[q].material.opacity > 0.001 && E[q].length > 0;
      if (L[q].visible && (moving || !L[q].userData.still)) { writeLines(q); L[q].userData.still = !moving; }
      if (!L[q].visible) L[q].userData.still = false;
    }

    // pulses run on the shape that is holding: many in the brain, where a neuron flares as one lands; now and then on
    // the map and the logo, which stay plain
    const live = s < HOLD - 0.1 ? from : s > STEP - 0.15 ? to : -1;
    let plain = 0, inBrain = 0; for (const P of pulses) if (P.on) { if (P.shape === BRAIN) inBrain++; else plain++; }
    for (let q = 0; q < PN; q++) {
      const P = pulses[q];
      if (P.on && P.shape !== live) P.on = false;
      if (!P.on) {
        if (live === BRAIN) { if (inBrain < BRAIN_PULSES && R() < dt * 2) { spawn(P, BRAIN); inBrain++; } }
        else if (live >= 0 && plain < PLAIN_PULSES && R() < dt * 1.2) { spawn(P, live); plain++; }
      } else {
        const ax = pos[3 * P.a], ay = pos[3 * P.a + 1], az = pos[3 * P.a + 2];
        const len = Math.hypot(pos[3 * P.b] - ax, pos[3 * P.b + 1] - ay, pos[3 * P.b + 2] - az) || 0.01;
        P.t += (dt * P.v * 0.5) / len;
        if (P.t >= 1) {
          if (P.shape === BRAIN) glow[P.b] = 1;
          P.hop++;
          const brain = P.shape === BRAIN;
          if (P.hop < (brain ? 7 : 22) && R() < (brain ? 0.78 : 0.96)) fire(P, P.b, P.shape); else P.on = false;
        }
      }
      if (P.on) {
        const ax = pos[3 * P.a], ay = pos[3 * P.a + 1], az = pos[3 * P.a + 2], bx = pos[3 * P.b], by = pos[3 * P.b + 1], bz = pos[3 * P.b + 2];
        const h = Math.min(1, P.t), x = ax + (bx - ax) * h, y = ay + (by - ay) * h, z = az + (bz - az) * h;
        hPos[3 * q] = x; hPos[3 * q + 1] = y; hPos[3 * q + 2] = z;
        P.trail.push(x, y, z); if (P.trail.length > 3 * TRAIL) P.trail.splice(0, 3);
        const brain = P.shape === BRAIN, c = brain ? WHITE : AMBER, hb = fadeIn * (brain ? 0.6 : 1);
        const m = P.trail.length / 3, o = 6 * (TRAIL - 1) * q;
        hCol[3 * q] = c.r * hb; hCol[3 * q + 1] = c.g * hb; hCol[3 * q + 2] = c.b * hb;
        hSize[q] = brain ? 9 : 4.5;
        const lit = (brain ? 0.45 : 1) * fadeIn;
        for (let j = 0; j < TRAIL - 1; j++) {
          const v = o + 6 * j;
          if (j + 1 >= m) { sCol.fill(0, v, v + 6); sPos.fill(0, v, v + 6); continue; }       // unused: nothing drawn
          const f0 = ((j + 1) / (m - 1 || 1)) * lit, f1 = ((j + 2) / (m - 1 || 1)) * lit;   // brighter toward the head
          for (let d = 0; d < 3; d++) { sPos[v + d] = P.trail[3 * j + d]; sPos[v + 3 + d] = P.trail[3 * j + 3 + d]; }
          sCol[v] = j ? c.r * f0 : 0; sCol[v + 1] = j ? c.g * f0 : 0; sCol[v + 2] = j ? c.b * f0 : 0;
          sCol[v + 3] = c.r * f1; sCol[v + 4] = c.g * f1; sCol[v + 5] = c.b * f1;
        }
      } else { hSize[q] = 0; P.trail.length = 0; sCol.fill(0, 6 * (TRAIL - 1) * q, 6 * (TRAIL - 1) * (q + 1)); sPos.fill(0, 6 * (TRAIL - 1) * q, 6 * (TRAIL - 1) * (q + 1)); }
    }
    hGeo.attributes.position.needsUpdate = hGeo.attributes.aColor.needsUpdate = hGeo.attributes.aSize.needsUpdate = true;
    sPosBuf.array.set(sPos); sPosBuf.needsUpdate = true; sColBuf.array.set(sCol); sColBuf.needsUpdate = true;
    renderer.render(scene, camera);
  }

  function loop(now) {
    raf = 0;
    if (!running) return;
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    frame((now - t0) / 1000, dt);
    raf = requestAnimationFrame(loop);
  }
  function start() { if (running || reducedMotion || !visible || document.hidden) return; running = true; last = performance.now(); raf = requestAnimationFrame(loop); }
  function stop() { running = false; if (raf) cancelAnimationFrame(raf); raf = 0; }
  const resume = () => { const gap = performance.now() - last; t0 += Math.max(0, gap - 16); start(); };   // carry on where it was

  resize();                                            // for reduced motion this draws the map, still, and that is all
  const ro = new ResizeObserver(resize); ro.observe(host);
  start();
  const io = new IntersectionObserver((es) => { visible = es[0].isIntersecting; if (visible) resume(); else stop(); }, { rootMargin: "80px" });
  io.observe(host);
  const vis = () => { if (document.hidden) stop(); else resume(); };
  document.addEventListener("visibilitychange", vis);

  return {
    replay() { if (reducedMotion) return; for (const p of pulses) p.on = false; glow.fill(0); t0 = performance.now(); last = t0; start(); },
    dispose() { stop(); io.disconnect(); ro.disconnect(); document.removeEventListener("visibilitychange", vis); renderer.dispose(); renderer.domElement.remove(); },
  };
}
