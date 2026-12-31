// Checks how the openings of the studies' own pages behave (scripts/home/open-stage.js and the four scenes on it), with no browser and a
// clock of its own:
//   node openstudy/tools/open-check.mjs        (on the server, where three.js is)
import fs from "fs"; import { fileURLToPath } from "url"; import * as THREE from "three";
const home = fileURLToPath(new URL("../src/scripts/home/", import.meta.url)), tmp = `${home}open-stage-check-${process.pid}.tmp.js`;
fs.writeFileSync(tmp, fs.readFileSync(home + "open-stage.js", "utf8").replace(/new THREE\.WebGLRenderer\([^;]*\);/, "globalThis.__r;").replace(/studio\(renderer,[^)]*\)/g, "globalThis.__tex()"));
let now = 0, queue = [], drawn = 0, table = null; const bad = [], doc = {};
globalThis.__tex = () => new THREE.Texture(); globalThis.__r = { shadowMap: {}, debug: {}, info: { render: {} }, setClearColor() {}, setPixelRatio() {}, setSize() {}, setRenderTarget() {}, clear() {}, dispose() {}, compileAsync: async () => {}, render(s) { drawn++; table = s.children.find((x) => x.isGroup); } };
Object.defineProperty(globalThis, "performance", { value: { now: () => now }, configurable: true }); globalThis.requestAnimationFrame = (f) => queue.push(f); globalThis.cancelAnimationFrame = () => { queue = []; };
globalThis.window = globalThis; globalThis.devicePixelRatio = 2; globalThis.screen = { width: 1440, height: 900 }; globalThis.matchMedia = () => ({ matches: false }); let see = null;
globalThis.ResizeObserver = class { observe() {} disconnect() {} }; globalThis.IntersectionObserver = class { constructor(f) { see = (yes) => f([{ isIntersecting: yes }]); } observe() {} disconnect() {} };
globalThis.document = { hidden: false, addEventListener: (k, f) => { doc[k] = f; }, removeEventListener() {}, createElement: () => ({ getContext: () => new Proxy({}, { get: () => (w, h) => ({ addColorStop() {}, data: new Uint8ClampedArray(4 * (w > 0 && h > 0 ? w * h : 65536)) }), set: () => true }) }) };
globalThis.__stage = (await import(tmp).finally(() => fs.unlinkSync(tmp))).stage;
const SETS = { car: { coal: 66, gas: 22, clean: 12 }, rice: { came: 85, late: 3, lost: 12 }, fire: Array.from({ length: 15 }, (_, i) => [String(2012 + i), 1000 * (1 + ((i * 7) % 11))]), forest: { then: { year: 2016, n: 93 }, now: { year: 2025, n: 30 } }, homes: { lit: 83, dark: 17 }, columns: Array.from({ length: 15 }, (_, i) => [2011 + i, i === 9 ? -2 : 5]) };
for (const scene of Object.keys(SETS)) {
const file = `${home}open-${scene}-check-${process.pid}.tmp.js`; fs.writeFileSync(file, fs.readFileSync(`${home}open-${scene}.js`, "utf8").replace('import { stage } from "./open-stage.js";', "const stage = globalThis.__stage;"));
const { opening } = await import(file).finally(() => fs.unlinkSync(file)), ok = (yes, what) => { if (!yes) bad.push(`${scene}: ${what}`); }; drawn = 0; now += 1e5;
const make = async (still) => { const on = {}, said = [], cl = new Set(); const cv = { clientWidth: 900, clientHeight: 560, classList: { add: (c) => cl.add(c), remove: (c) => cl.delete(c) }, addEventListener: (k, f) => { on[k] = f; }, removeEventListener: (k) => { delete on[k]; } }; queue = []; const o = opening(cv, { data: SETS[scene], still, onMove: (y) => said.push(y) }); await o.ready; return { o, on, said, cl }; };
const run = (s) => { const end = now + s * 1000; let n = 0; while (now < end) { now += 16; const q = queue; queue = []; for (const f of q) { f(now); n++; } } return n; };

{ const { o, on, said } = await make(false); ok(run(1) === 0, "it draws before it is on the screen"); see(true); ok(said.at(-1) === true, "it does not say that it moves"); run(0.5); const a = o.info(); ok(a.round > 0.1 && a.t < 1, "the play does not begin at its beginning");
  run(7); ok(o.info().t === o.info().long, "its play is not over after 7 s"); ok(Math.abs(table.rotation.y) < 0.2, "the turntable has not come round"); run(22); ok(said.at(-1) === false && run(2) === 0, "it does not come to rest by itself");
  on.pointerenter({}); ok(run(1) > 30 && said.at(-1) === true, "it does not wake when the reader comes to it");
  on.pointerdown({ pointerId: 1, clientX: 100, timeStamp: now }); for (let i = 1; i <= 60; i++) { run(0.016); on.pointermove({ pointerId: 1, clientX: 100 + 30 * i, timeStamp: now }); } ok(o.info().held > 0.7 && o.info().held <= 0.7201, `a long drag turns it to ${o.info().held}, not to its limit`);
  on.pointerup({ pointerId: 1, timeStamp: now }); run(2); ok(Math.abs(table.rotation.y) < 0.95, "it runs on past its limit"); on.pointermove({ pointerId: 1, clientX: 0, timeStamp: now }); ok(o.info().held > 0.7, "it turns with no finger on it");
  o.play(false); ok(run(2) === 0 && said.at(-1) === false, "Pause does not stop it"); on.pointerenter({}); ok(run(1) === 0, "it moves while paused"); o.play(true); ok(run(1) > 30 && said.at(-1) === true, "Play does not start it");
  see(false); run(0.1); ok(run(2) === 0, "it draws while off the screen"); see(true); ok(run(1) > 30, "it does not go on when it is back on the screen"); document.hidden = true; run(0.1); document.hidden = false; doc.visibilitychange(); ok(run(1) > 30, "it does not go on when the tab is back"); o.dispose(); ok(run(1) === 0 && !Object.keys(on).length, "it goes on after its end"); }
{ const { o, on, said } = await make(true), a = o.info(); ok(drawn > 0 && a.t === a.long && a.round === 1, "the still picture is not a finished one"); see(true); on.pointerenter({}); on.pointerdown({ pointerId: 1, clientX: 0, timeStamp: 0 }); ok(run(2) === 0 && !said.length, "it moves under reduced motion"); o.dispose(); }
}
console.log(bad.length ? bad.map((b) => `WRONG: ${b}`).join("\n") : "all right"); process.exit(bad.length ? 1 : 0);
