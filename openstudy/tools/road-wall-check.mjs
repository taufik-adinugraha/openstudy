// Checks how the wall of all studies (the home page) lays out any number of them on any screen, with no browser, on the server:
//   node openstudy/tools/road-wall-check.mjs
// A cover's height is worked out here from the longest question; in the browser the page is asked for it.
import { FIND, plan, wall } from "../src/scripts/home/road-wall.js";
const LONGEST = 78;                                           // letters in the longest question there is
const text = (c) => { const f = Math.min(16.5, Math.max(13.5, c * 0.064)), lines = Math.ceil(LONGEST / Math.floor(((c - 26) / (f * 0.5)) * 0.9)); return 11 + 15 + 5 + lines * f * 1.27 + 13; };
// each screen: width, height, and what the bars and words over and under the wall take of it, without and with the finding tools
const SCREENS = [["laptop", 1440, 754, 158, 158, 118], ["small laptop", 1280, 633, 158, 158, 118], ["large", 1920, 970, 162, 162, 122], ["wide", 2560, 1300, 162, 162, 122], ["tablet", 820, 1090, 158, 158, 130], ["phone", 390, 700, 140, 186, 150], ["tall phone", 430, 830, 140, 186, 150], ["small phone", 360, 600, 140, 186, 150], ["phone on its side", 844, 390, 124, 124, 58]];
let bad = 0; const no = (w) => { bad++; console.log("BAD  " + w); }, deg = (r) => Math.round((r * 180) / Math.PI);
for (const [name, w, h, over, more, under] of SCREENS) {
  const line = [];
  for (let n = 1; n <= 120; n++) {
    const room = h - (n < FIND ? over : more) - under, tall = (c, look) => Math.ceil([0.6, 0.46, 0.3][look] * c + text(c)), p = plan({ n, w, room, tall }), who = `${name}, ${n} studies`;
    const high = p.rows * p.high + (p.rows - 1) * p.gap, arc = p.cols * p.step, seen = 2 * p.half;
    if (high > room + 1) no(`${who}: the wall is ${high} px high and has ${room}`);
    if (p.cols * p.rows < n || (p.cols - 1) * p.rows >= n) no(`${who}: ${p.cols} by ${p.rows} does not hold them`);
    if (p.step * p.R < p.cover * 1.05) no(`${who}: covers touch`);
    if (p.cover < 170 || p.cover > 322 || p.cover > w * 0.72) no(`${who}: a cover is ${p.cover} px wide`);
    if (p.turns === "no" && arc > seen) no(`${who}: it stands still and ${deg(arc - seen)} degrees of it are out of sight`);
    if (p.turns === "round" && arc < seen + 1.4 * p.step) no(`${who}: its two ends meet in sight`);
    if (p.turns !== "no" && w > 700 && n > 40 && p.rows === 1 && room > 350) no(`${who}: one row only`);
    if ([1, 3, 6, 8, 12, 18, 24, 40, 60, 120].includes(n)) line.push(`${n}: ${p.cols}x${p.rows} ${p.cover}px${["", " low", " strip"][p.look]} ${p.turns}`);
  }
  console.log(`${name} ${w}x${h}\n     ${line.join(" | ")}`);
}

// ── how it is used, on a stand-in for the page ──
const evs = (o) => Object.assign(o, { on: {}, addEventListener(k, f) { (this.on[k] ??= []).push(f); }, removeEventListener() {}, fire(k, e = {}) { const v = { timeStamp: now, target: this, preventDefault() { this.stopped = true; }, ...e }; for (const f of this.on[k] ?? []) f(v); return v; } });
let now = 1000, frames = []; const set = (k, v) => Object.defineProperty(globalThis, k, { value: v, configurable: true, writable: true });
const el = (o = {}) => { const c = new Set(), a = {}; return evs({ dataset: {}, style: { setProperty(k, v) { this[k] = v; } }, hidden: false, textContent: "", value: "", clientWidth: 0, clientHeight: 0, offsetTop: 0, classList: { add: (...x) => x.forEach((y) => c.add(y)), remove: (...x) => x.forEach((y) => c.delete(y)), toggle: (x, y) => (y ?? !c.has(x) ? c.add(x) : c.delete(x)), contains: (x) => c.has(x) }, setAttribute: (k, v) => (a[k] = v), getAttribute: (k) => a[k], removeAttribute: (k) => delete a[k], closest: () => null, matches: () => true, ...o }); };
set("window", evs({})); set("performance", { now: () => now }); set("requestAnimationFrame", (f) => frames.push(f)); set("cancelAnimationFrame", () => {}); set("ResizeObserver", class { observe() {} disconnect() {} }); set("document", {}); set("sessionStorage", { setItem() {}, getItem: () => null });
const NAMES = ["Economy", "Food", "Land and forest"], run = (ms) => { for (let t = 0; t < ms; t += 16) { now += 16; const f = frames; frames = []; f.forEach((g) => g(now)); } };
function page(n, w, h, over, under) {
  const list = el(), li = Array.from({ length: n }, (_, i) => { const a = el(); Object.defineProperty(a, "offsetHeight", { get: () => { const c = parseFloat(list.style["--cover"]); return Math.ceil([0.6, 0.46, 0.3][list.dataset.look] * c + text(c)); } }); return Object.assign(el({ dataset: { subject: NAMES[i % 3], text: `Question ${i} about ${["Kopi", "Café prices", "rice"][i % 3]}` } }), { a, querySelector: () => a }); });
  const p = { "[data-wall]": el({ clientHeight: h - over - under, offsetTop: over - 98 }), "[data-wall] ul": Object.assign(list, { children: li }), "[data-find]": el({ hidden: true }), "[data-find] input": el(), "[data-found]": el() }, turns = [-1, 1].map((k) => el({ dataset: { turn: String(k) } })), chips = ["", ...NAMES].map((x) => el({ dataset: { subjectChoice: x } }));
  const root = el({ clientWidth: w, offsetTop: 98, querySelector: (s) => p[s], querySelectorAll: (s) => (s.includes("turn") ? turns : chips) }); let put = null; const it = wall(root, { onPlace: (x) => (put = x) }); it.open(true); run(2500);
  return { it, root, li, chips, turns, field: p["[data-find] input"], find: p["[data-find]"], said: p["[data-found]"], ul: p["[data-wall] ul"], shown: () => li.filter((x) => !x.classList.contains("off") && Number(x.style.opacity) > 0.5).length, at: () => li.map((x) => (x.classList.contains("off") ? "" : x.style.transform)).join(), place: () => put };
}
const is = (what, got, want) => { if (JSON.stringify(got) !== JSON.stringify(want)) no(`${what}: got ${JSON.stringify(got)}, wanted ${JSON.stringify(want)}`); else console.log("ok   " + what); };
{ const p = page(6, 1440, 754, 158, 118); is("six studies on a laptop: all there, standing still, no tools", [p.shown(), p.turns.every((b) => b.hidden), p.find.hidden, frames.length], [6, true, true, 0]);
  const x = p.place(); is("the picture is told where the wall stands", [x.from, x.top > x.from + 60, x.foot > x.top + 150, x.foot < 754 - 118], [158, true, true, true]); }
{ const p = page(24, 1440, 754, 158, 118), first = p.at(); is("twenty-four: some out of sight, arrows and tools there", [p.shown() < 24, p.shown() > 8, p.turns.some((b) => b.hidden), p.find.hidden], [true, true, false, false]);
  const seen = new Set(), note = () => p.li.forEach((x, i) => x.classList.contains("off") || seen.add(i)); note(); for (let i = 0; i < 6; i++) { p.turns[1].fire("click"); run(1500); note(); } is("the right arrow brings every one of them past", seen.size, 24);
  p.root.fire("wheel", { deltaX: 0, deltaY: -60 }); const a = p.at(); run(300); is("up and down do not turn it", p.at(), a); const e = p.root.fire("wheel", { deltaX: 120, deltaY: 2 }); run(500); is("a sideways scroll turns it", [e.stopped, p.at() !== a], [true, true]);
  const b = p.at(); p.root.fire("pointerdown", { button: 0, clientX: 700, clientY: 300, pointerId: 1 }); for (let i = 1; i <= 20; i++) { now += 16; window.fire("pointermove", { clientX: 700 - 15 * i, clientY: 300, pointerId: 1 }); } window.fire("pointerup", { pointerId: 1 }); const c = p.ul.fire("click"); run(2500); is("dragging turns it, and the end of a drag opens nothing", [p.at() !== b, c.stopped, frames.length], [true, true, 0]);
  now += 500; is("a plain click opens the study", p.ul.fire("click").stopped, undefined);
  const z = p.at(); p.root.fire("pointerdown", { button: 0, clientX: 700, clientY: 300, pointerId: 2 }); for (let i = 1; i <= 9; i++) window.fire("pointermove", { clientX: 700 + i, clientY: 300 - 12 * i, pointerId: 2 }); run(300); is("a finger that moves up is the car's", p.at(), z);
  p.chips[2].fire("click"); run(2500); is("a subject leaves its own studies", [p.shown(), p.said.textContent, p.chips[2].getAttribute("aria-pressed"), p.li[0].a.tabIndex, p.li[1].a.tabIndex], [8, "8 studies", "true", -1, 0]);
  p.chips[0].fire("click"); p.field.value = "cafe"; p.field.fire("input"); run(2500); is("the search finds words without their accents", [p.said.textContent, p.shown()], ["8 studies", 8]);
  p.field.value = "question 23"; p.field.fire("input"); run(2500); is("and every word counts", p.said.textContent, "1 study"); p.field.value = "zebra"; p.field.fire("input"); run(2500); is("nothing found is said", [p.said.textContent, p.shown()], ["No study on this yet.", 0]);
  p.field.fire("keydown", { key: "Escape" }); run(2500); is("Escape empties the search", [p.field.value, p.said.textContent, p.shown() > 8], ["", "", true]);
  const far = p.li.findIndex((x) => x.classList.contains("off")); p.li[far].a.fire("focus"); run(2000); is("the keyboard brings a cover out of sight into view", p.li[far].classList.contains("off"), false);
  p.it.open(false); run(1500); is("the covers go as the car leaves", [p.shown(), frames.length], [0, 0]); }
{ const p = page(24, 390, 700, 186, 170); const o = p.at(); p.root.fire("pointerdown", { button: 0, clientX: 300, clientY: 300, pointerId: 1 }); for (let i = 1; i <= 12; i++) { now += 16; window.fire("pointermove", { clientX: 300 - 12 * i, clientY: 301, pointerId: 1 }); } window.fire("pointerup", { pointerId: 1 }); run(3000); const mid = p.li.some((x) => !x.classList.contains("off") && Math.abs(parseFloat(x.style.transform.slice(8))) < 0.2); is("on a phone a swipe turns it and a cover comes to rest in the middle", [p.at() !== o, mid], [true, true]); }
console.log(bad ? `${bad} wrong` : "all right"); process.exit(bad ? 1 : 0);
