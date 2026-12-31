// The look of the road (road.js, road-car.js): the site's own dark theme, in which the thing a stop is about is polished and lit
// like a car in a photographer's studio, and all the rest is matt and quiet (the owner, 31 December 2026: "i'm not asking light
// theme, what i ask is how we build the objects"). Colours, what polished things mirror, and solids with rounded edges.
import * as THREE from "three";

export const DARK = { air: "#12343C", zenith: "#051219", horizon: "#1E4F58", ground: "#173B42", slope: "#1C4850", water: "#0E2F39", moon: "#A8D8E8" };
export const INK = "#17444F", MINT = "#22CDB3", AMBER = "#FFB31A", VIOLET = "#8E72FF", COAL = "#D9A746", GAS = "#7C8FA6", CLEAN = "#5ABE86";
const READ = new Map();                                        // (each colour is read from its text once: the town alone asks for thousands)
export const lin = (hex) => { let c = READ.get(hex); if (!c) READ.set(hex, (c = new THREE.Color(hex))); return c.clone(); };
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (x, a, b) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const mix = (a, b, t) => a + (b - a) * t;
export function rand(seed) {                                  // mulberry32: the same town on every visit
  return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
// a smooth curve through [q, value] pairs that never overshoots them (Fritsch and Carlson's monotone cubic)
export function curve(keys) {
  const n = keys.length, x = keys.map((k) => k[0]), y = keys.map((k) => k[1]), d = [], m = new Array(n);
  for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (x[i + 1] - x[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i]);
  return (q) => {
    if (q <= x[0]) return y[0]; if (q >= x[n - 1]) return y[n - 1];
    let i = 0; while (q > x[i + 1]) i++;
    const h = x[i + 1] - x[i], t = (q - x[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * y[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}

// ── what things mirror: four large soft lamps with straight edges, and narrow dark boards that draw a thing's outline, as a
//    photographer lights a car. In the dark studio only the lamps are bright, so they stand as crisp shapes on the lacquer; the
//    pale one, used faintly, is the soft light on everything matt ──
const ROOM = { dark: ["#0A2028", "#22565F", "#0A1D22"], pale: ["#8FC6D2", "#EFF8F7", "#B4D2D0"] };
// (one maker for all the maps a page asks for in a go, and all of one size: its programs are then built once, not once a map)
export function studio(renderer, size, room, pm = new THREE.PMREMGenerator(renderer), last = true) {
  const s = new THREE.Scene(), g = new THREE.SphereGeometry(40, 32, 24);
  s.add(new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { z: { value: lin(ROOM[room][0]) }, h: { value: lin(ROOM[room][1]) }, g: { value: lin(ROOM[room][2]) } },
    vertexShader: "varying vec3 v; void main(){ v = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `varying vec3 v; uniform vec3 z, h, g; void main(){ float y = normalize(v).y; vec3 c = mix(h * 1.02, z * 0.78, smoothstep(0.02, 0.7, y)); c = mix(c, g * 0.66, smoothstep(0.0, -0.16, y)); gl_FragColor = vec4(c, 1.0); }` })));
  const board = (w, h, az, el, c, k, turn = 0) => {           // az: turned from straight ahead (-z) to the right, el: up, in degrees
    const a = az * Math.PI / 180, e = el * Math.PI / 180, m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: lin(c).multiplyScalar(k), side: THREE.DoubleSide }));
    m.position.set(Math.sin(a) * Math.cos(e) * 20, Math.sin(e) * 20, -Math.cos(a) * Math.cos(e) * 20); m.lookAt(0, 0, 0); m.rotateZ(turn); s.add(m);
  };
  board(17, 7, -14, 52, "#FFFFFF", 5.2); board(13, 5, 158, 40, "#FFF7EA", 4.2); board(5, 13, -78, 30, "#FFFFFF", 3.8); board(9, 5, 84, 36, "#E8FBF8", 3.2);
  board(3.2, 9, -38, 4, INK, 0.8); board(3.2, 9, 44, 5, INK, 0.8); board(4, 7, 124, 3, INK, 0.85); board(4, 7, -128, 3, INK, 0.85); board(70, 1.1, 180, -3, INK, 0.8);
  const t = pm.fromScene(s, 0, 0.1, 100, { size }).texture; if (last) pm.dispose();
  s.traverse((o) => { o.geometry?.dispose(); o.material?.dispose(); }); return t;
}
export const lacquer = (env, color, o = {}) => new THREE.MeshPhysicalMaterial({ color: lin(color), roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.025, envMap: env, ...o });
export const satin = (color, o = {}) => new THREE.MeshStandardMaterial({ color: lin(color), roughness: 0.5, ...o });

// ── a box whose edges are round by r metres whatever its size: every corner of the box is an eighth of a ball ──
const GRID = {};
function grid(seg) {
  if (GRID[seg]) return GRID[seg];
  const v = [], idx = [], n = 2 * seg + 1, at = (i) => (i <= seg ? [-1, -Math.tan((Math.PI / 4) * (1 - i / seg))] : [1, Math.tan((Math.PI / 4) * ((i - seg - 1) / seg))]);
  for (let f = 0; f < 6; f++) {
    const ax = f >> 1, sg = f % 2 ? -1 : 1, u = (ax + 1) % 3, w = (ax + 2) % 3, base = v.length;
    for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) {
      const a = at(i), b = at(j), c = [0, 0, 0], s = [0, 0, 0]; c[ax] = sg; c[u] = a[1]; c[w] = b[1]; s[ax] = sg; s[u] = a[0]; s[w] = b[0];
      const l = Math.hypot(...c); v.push({ n: c.map((k) => k / l), s, ax });
      if (i < n && j < n) { const p = base + i * (n + 1) + j, q = p + n + 1; if (sg > 0) idx.push(p, q, p + 1, q, q + 1, p + 1); else idx.push(p, p + 1, q, q, p + 1, q + 1); }
    }
  }
  return (GRID[seg] = { v, idx });
}
// many solids in one mesh. top: how much of its width and depth a box keeps at its top (a roof keeps little). glass: its sides carry windows
export class Pile {
  constructor() { this.p = []; this.n = []; this.c = []; this.f = []; this.s = []; this.i = []; }
  box({ x = 0, y = 0, z = 0, a = 0, w, h, d, r = 0.2, seg = 2, c = "#ffffff", top = [1, 1], glass = false, s = 0 }) {
    const G = grid(seg), base = this.p.length / 3, ca = Math.cos(a), sa = Math.sin(a), col = lin(c), tx = 1 - top[0], tz = 1 - top[1];
    r = Math.min(r, w / 2, h / 2, d / 2);
    for (const v of G.v) {
      let X = v.s[0] * (w / 2 - r) + v.n[0] * r, Z = v.s[2] * (d / 2 - r) + v.n[2] * r, [nx, ny, nz] = v.n; const Y = h / 2 + v.s[1] * (h / 2 - r) + v.n[1] * r;
      const side = v.ax !== 1 && glass; this.f.push((v.ax === 0 ? Z + d / 2 : X + w / 2), Y, side ? (v.ax === 0 ? d : w) : 0, h); this.s.push(s);
      if (tx || tz) { const fx = 1 - (tx * Y) / h, fz = 1 - (tz * Y) / h; nx /= fx; nz /= fz; ny += (X * tx * nx + Z * tz * nz) / h; X *= fx; Z *= fz; const l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l; }
      this.p.push(x + X * ca + Z * sa, y + Y, z - X * sa + Z * ca); this.n.push(nx * ca + nz * sa, ny, -nx * sa + nz * ca); this.c.push(col.r, col.g, col.b);
    }
    for (const k of G.idx) this.i.push(base + k); return this;
  }
  // any other geometry, in one colour
  add(geo, c = "#ffffff", m) {
    const g = geo.index ? geo : geo.clone().setIndex([...Array(geo.attributes.position.count).keys()]); if (m) g.applyMatrix4(m);
    const base = this.p.length / 3, P = g.attributes.position, N = g.attributes.normal, col = lin(c);
    for (let i = 0; i < P.count; i++) { this.p.push(P.getX(i), P.getY(i), P.getZ(i)); this.n.push(N.getX(i), N.getY(i), N.getZ(i)); this.c.push(col.r, col.g, col.b); this.f.push(0, P.getY(i), 0, 1); this.s.push(0); }
    for (let i = 0; i < g.index.count; i++) this.i.push(base + g.index.getX(i)); return this;
  }
  geometry(windows = false) {
    const g = new THREE.BufferGeometry(), F = (a, k) => new THREE.Float32BufferAttribute(a, k);
    g.setAttribute("position", F(this.p, 3)); g.setAttribute("normal", F(this.n, 3)); g.setAttribute("color", F(this.c, 3)); if (windows) { g.setAttribute("aF", F(this.f, 4)); g.setAttribute("aS", F(this.s, 1)); }
    g.setIndex(this.i); return g;
  }
}
export const roundBox = (w, h, d, r, seg = 2) => { const g = new Pile().box({ w, h, d, r, seg, y: -h / 2 }).geometry(); g.deleteAttribute("color"); return g; };

// a skin over cross-sections: sec(k) gives for k = 0..1 along the length { x, w, y0, y1, n }: a rounded rectangle 2w wide from y0
// to y1, n its squareness. half: only its upper part
export function loft(sec, K, M, half = false) {
  const p = [], idx = [], R = half ? M + 1 : M;
  for (let i = 0; i <= K; i++) {
    const { x, w, y0, y1, n } = sec(i / K), yc = half ? y0 : (y0 + y1) / 2, hh = half ? y1 - y0 : (y1 - y0) / 2;
    for (let j = 0; j < R; j++) { const t = (half ? Math.PI : 2 * Math.PI) * (j / M), c = Math.cos(t), s = Math.sin(t), e = 2 / n; p.push(x, yc + hh * Math.sign(s) * Math.abs(s) ** e, w * Math.sign(c) * Math.abs(c) ** e); }
  }
  for (let i = 0; i < K; i++) for (let j = 0; j < (half ? M : R); j++) { const a = i * R + j, b = i * R + ((j + 1) % R), c = a + R, d = b + R; idx.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx); g.computeVertexNormals(); return g;
}
