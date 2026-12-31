// What the home page has to do before its road shows, and what it does after. The time to the first picture is spent in the reader's own
// graphics card, not in the download, so this counts the work: no browser and no graphics card, three's real renderer on a stand-in
// that only counts. On the server:
//   node openstudy/tools/road-load.mjs [stop to start at, 0..6]
//   node openstudy/tools/road-load.mjs plates        the Questions page instead (cabinet.js), one plate after the other
// "programs" are what a graphics card has to compile, the slowest part; "source" is how much there is of them.
import fs from "fs"; import { fileURLToPath } from "url";
const root = fileURLToPath(new URL("..", import.meta.url)).replace(/\/$/, ""), from = Number(process.argv[2] ?? 0), J = (f) => JSON.parse(fs.readFileSync(`${root}/src/data/${f}`));
const n = { programs: 0, source: 0, draws: 0, triangles: 0, uploaded: 0 }, zero = () => Object.fromEntries(Object.keys(n).map((k) => [k, 0])), ids = new Map(), src = new WeakMap(), log = [];
let target = null, shown = null, wait = 0;
const id = (k) => { if (!ids.has(k)) ids.set(k, 40000 + ids.size); return ids.get(k); }, bytes = (x) => (typeof x === "number" ? x : x?.byteLength ?? 0);
const calls = {
  getExtension: (k) => new Proxy({}, { get: (_, p) => (p === "toString" ? () => k : /^[A-Z0-9_]+$/.test(String(p)) ? id(p) : () => null) }), getSupportedExtensions: () => [],
  getContextAttributes: () => ({ alpha: false, depth: true, stencil: false, antialias: true }), getShaderPrecisionFormat: () => ({ precision: 23, rangeMin: 127, rangeMax: 127 }),
  getParameter: (p) => (p === id("VERSION") ? "WebGL 2.0" : p === id("SHADING_LANGUAGE_VERSION") ? "WebGL GLSL ES 3.00" : p === id("VIEWPORT") || p === id("SCISSOR_BOX") ? [0, 0, 1440, 754] : p === id("MAX_SAMPLES") ? 4 : String([...ids].find(([, v]) => v === p)?.[0]).startsWith("MAX") ? 4096 : 32),
  createShader: () => ({}), createProgram: () => ({ from: performance.now() }), shaderSource: (s, t) => src.set(s, t.length), attachShader: (p, s) => { n.source += src.get(s) ?? 0; }, linkProgram: () => { n.programs++; },
  getProgramParameter: (p, k) => (k === id("ACTIVE_UNIFORMS") || k === id("ACTIVE_ATTRIBUTES") || k === id("ACTIVE_UNIFORM_BLOCKS") ? 0 : true), getShaderParameter: () => true, getProgramInfoLog: () => "", getShaderInfoLog: () => "", getError: () => 0, isContextLost: () => false,
  checkFramebufferStatus: () => id("FRAMEBUFFER_COMPLETE"), bindFramebuffer: (_, f) => { target = f; }, getAttribLocation: () => 0, getUniformLocation: () => null,
  bufferData: (_, d) => { n.uploaded += bytes(d); }, bufferSubData: (_, __, d) => { n.uploaded += bytes(d); },
};
const draw = (count, copies = 1) => { n.draws++; n.triangles += (count / 3) * copies; if (!target) shown?.(); };
Object.assign(calls, { drawElements: (_, c) => draw(c), drawArrays: (_, __, c) => draw(c), drawElementsInstanced: (_, c, __, ___, k) => draw(c, k), drawArraysInstanced: (_, __, c, k) => draw(c, k) });
const gl = new Proxy(calls, { get: (o, p) => o[p] ?? (/^[A-Z][A-Z0-9_]+$/.test(String(p)) ? id(p) : (o[p] = /^create|^fence/.test(String(p)) ? () => ({}) : () => null)), has: () => true });
const paper = () => new Proxy({}, { get: () => (w, h) => ({ addColorStop() {}, data: new Uint8ClampedArray(4 * (w > 0 && h > 0 ? w * h : 65536)) }), set: () => true });
globalThis.window = globalThis; globalThis.self = globalThis; globalThis.devicePixelRatio = 1; globalThis.screen = { width: 1440, height: 900 }; globalThis.matchMedia = () => ({ matches: false }); globalThis.requestAnimationFrame = (f) => setTimeout(() => f(performance.now()), 16); globalThis.cancelAnimationFrame = clearTimeout;
globalThis.ResizeObserver = class { observe() {} disconnect() {} }; globalThis.document = { hidden: false, addEventListener() {}, removeEventListener() {}, createElement: () => ({ getContext: paper, addEventListener() {}, style: {} }), createElementNS: () => ({ getContext: paper, addEventListener() {}, style: {} }) };
const say = (what, from_) => { const d = zero(); for (const k in n) d[k] = Math.round(n[k] - from_[k]); console.log(what.padEnd(34), `${d.programs} programs, ${Math.round(d.source / 1000)} KB of source, ${d.draws} draws, ${Math.round(d.triangles / 1000)}k triangles, ${(d.uploaded / 1e6).toFixed(1)} MB sent to the card`); return { ...n }; };
if (process.argv[2] === "plates") {
  const watch = []; globalThis.IntersectionObserver = class { constructor(f) { watch.push(f); } observe() {} disconnect() {} }; const paint = document.createElement; document.createElement = () => { const c = paint(), on = c.getContext; c.width = c.height = 1; c.getContext = (k, ...a) => (k === "webgl2" ? gl : on(k, ...a)); c.setAttribute = () => {}; c.removeEventListener = () => {}; return c; };
  const { cabinet, STANDS } = await import(`${root}/src/scripts/home/cabinet.js`), DATA = { homes: { lit: 83, dark: 17 }, rice: { came: 85, late: 3, lost: 12 }, car: { coal: 66, gas: 22, clean: 12 }, fire: Object.entries(J("../../../cases/fire-haze/web/src/data/season.json").season_by_year), forest: { then: { year: 2016, n: 93 }, now: { year: 2025, n: 30 } }, columns: Array.from({ length: 15 }, (_, i) => [2011 + i, i === 9 ? -2 : 5]) };
  let failed = null; const slots = Object.entries(DATA).map(([k, d]) => ({ stand: STANDS[k](d), canvas: { name: k, clientWidth: 560, clientHeight: 350, width: 0, height: 0, classList: { add() {} }, addEventListener() {}, removeEventListener() {}, getContext: () => ({ drawImage() {} }) } })), t = performance.now(), c = cabinet(slots, { onLost: () => { failed = true; } }); let was = say("the engine itself", zero());
  for (const [i, s] of slots.entries()) { const e = [{ target: s.canvas, isIntersecting: true }], t1 = performance.now(); for (const f of watch) f(e); for (let k = 0; k < 200 && !failed && (!c.info().plates[i].up || c.info().busy); k++) await new Promise((r) => setTimeout(r, 10)); if (failed) break; await new Promise((r) => setTimeout(r, 120)); was = say(`${s.canvas.name}, ${Math.round(performance.now() - t1)} ms`, was); }
  console.log(failed ? "WRONG: it gave up" : `all ${slots.length} plates in ${Math.round(performance.now() - t)} ms`); process.exit(failed ? 1 : 0);
}
const t0 = performance.now(), { road } = await import(`${root}/src/scripts/home/road.js`), { makeDrive } = await import(`${root}/src/scripts/home/road-drive.js`), t1 = performance.now();
const canvas = { clientWidth: 1440, clientHeight: 754, width: 1, height: 1, style: {}, setAttribute() {}, addEventListener() {}, removeEventListener() {}, getContext: () => gl }, panel = { offsetTop: 98, offsetLeft: 144, offsetWidth: 464, children: [{ offsetHeight: 10, offsetTop: 340 }], querySelector: () => null };
const seasons = Object.entries(J("../../../cases/fire-haze/web/src/data/season.json").season_by_year), drive = makeDrive({ stops: 7, start: from });
const a = road(canvas, { drive, panels: Array(7).fill(panel), lights: J("road-lights.json").points, country: J("road-country.json").rings, grid: { coal: 66, gas: 22, clean: 12 }, harvest: { came: 85, late: 3, lost: 12 }, seasons, felled: { then: { year: 2016, n: 93 }, now: { year: 2025, n: 30 } }, end: () => null, onLeg() {} });
const t2 = performance.now(); let was = say("while the scene is put together", zero()); await a.ready; const t3 = performance.now(); was = say("then until the first picture", was);
if (a.whole) { await a.whole; was = say("after it, while the reader looks", was); } else await new Promise((r) => setTimeout(r, 300));
drive.put(0); for (let q = 0; q <= 6; q += 0.25) a.settle(q); say("then on a drive through all of it", was);
console.log(`three and the scripts read in ${Math.round(t1 - t0)} ms, the scene put together in ${Math.round(t2 - t1)} ms, the first picture ${Math.round(t3 - t2)} ms later (on this machine, whose stand-in card compiles in no time)`);
process.exit(0);
