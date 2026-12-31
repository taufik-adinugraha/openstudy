// Checks how the road page (/road-test/) turns scrolling, swiping and keys into journeys. Runs without a browser, on the server:
//   node openstudy/tools/road-drive-check.mjs
import { makeDrive, listen } from "../src/scripts/home/road-drive.js";

globalThis.document = { body: {} }; globalThis.getComputedStyle = (el) => ({ overflowY: el.overflowY ?? "visible" });
const on = {}, root = { addEventListener: (k, f) => (on[k] = f), removeEventListener() {} };
const el = (o = {}) => ({ nodeType: 1, matches: () => false, closest: () => null, parentElement: null, scrollTop: 0, scrollHeight: 100, clientHeight: 100, ...o }), here = el();
let now = 0, nudged = 0, drive, bad = 0;
const fresh = (start = 0) => { nudged = 0; now += 5000; drive = makeDrive({ stops: 5, start, onNudge: () => nudged++ }); listen(drive, { root }); };
const run = (ms) => { for (let t = 0; t < ms; t += 16) { now += 16; drive.step(0.016); } }, rest = () => { let n = 0; while (drive.moving && n++ < 2000) run(16); return drive.q; };
const wheel = (dy, o = {}) => { let stopped = false; on.wheel({ deltaY: dy, deltaX: 0, deltaMode: 0, timeStamp: now, target: here, preventDefault: () => (stopped = true), ...o }); return stopped; };
const flick = (sign, n, fade, hitch = () => 16) => { for (let i = 0; i < n; i++) { wheel(sign * (i < 6 ? 10 + i * 12 : Math.max(1, 80 * Math.exp(-(i - 6) / fade)))); run(hitch(i)); } };
const swipe = (dy, dx = 0) => { const t = (k) => [{ clientX: 100 + dx * k, clientY: 300 + dy * k }]; on.touchstart({ touches: t(0), target: here }); for (let i = 1; i <= 8; i++) { on.touchmove({ touches: t(i / 8), cancelable: true, preventDefault() {} }); run(16); } };
const key = (k, o = {}) => on.keydown({ key: k, target: here, preventDefault() {}, ...o });
const is = (what, got, want) => { const ok = JSON.stringify(got) === JSON.stringify(want); if (!ok) bad++; console.log(`${ok ? "ok  " : "BAD "} ${what}${ok ? "" : `: got ${JSON.stringify(got)}, wanted ${JSON.stringify(want)}`}`); };

fresh(); wheel(-100); is("one notch up drives to the next stop, all the way", rest(), 1);
wheel(-100); run(600); wheel(-100); run(300); wheel(-100); is("more notches on the way are ignored", rest(), 2);
run(800); wheel(100); is("scrolling down goes back one stop", rest(), 1);
fresh(); flick(-1, 70, 14); is("a trackpad flick is one journey", rest(), 1);
fresh(); flick(-1, 420, 80); is("a flick whose tail outlasts the journey is still one", rest(), 1);
fresh(); flick(-1, 300, 60, (i) => (i % 40 === 39 ? 420 : 16)); is("the same on a machine that stutters", rest(), 1);
fresh(); flick(-1, 70, 14); rest(); run(500); flick(-1, 70, 14); is("a second flick after the first journey drives on", rest(), 2);
fresh(); flick(-1, 60, 14); rest(); wheel(-2); run(16); flick(-1, 60, 14); is("a harder push straight after arriving counts", rest(), 2);
fresh(2); wheel(-100); run(1500); const mid = drive.q; wheel(100); is("the other way half way turns round", [mid > 2.1 && mid < 2.9, rest()], [true, 2]);
fresh(); wheel(100); is("nothing lies behind the start: a nudge", [rest(), nudged], [0, 1]);
fresh(4); wheel(-100); is("nothing lies beyond the end: a nudge", [rest(), nudged], [4, 1]);
fresh(1); is("a pinch is left to the browser", [wheel(-50, { ctrlKey: true }), drive.to], [false, 1]);
is("a sideways movement drives nowhere", [wheel(3, { deltaX: 80 }), drive.to], [true, 1]);
fresh(1); for (let i = 0; i < 40; i++) { wheel(i % 5 === 2 ? 14 : 3, { deltaX: i % 5 === 2 ? 9 : 30 }); run(16); } is("a sideways sweep that wavers up and down drives nowhere", [drive.to, nudged], [1, 0]);
fresh(1); wheel(1, { deltaX: 6 }); run(16); flick(-1, 60, 14); is("a push up straight after a sideways one drives on", rest(), 2);
fresh(1); const list = el({ overflowY: "auto", scrollHeight: 500, scrollTop: 50 }); is("a list that can scroll keeps its scroll", [wheel(-120, { target: el({ parentElement: list }) }), drive.to], [false, 1]);
fresh(1); swipe(120); is("a finger moving down (a scroll up) drives forward", rest(), 2); swipe(-120); is("a finger moving up goes back", rest(), 1); swipe(10, 140); is("a sideways swipe drives nowhere", rest(), 1);
fresh(); key("ArrowUp"); is("arrow up: forward", rest(), 1); key("ArrowDown"); is("arrow down: back", rest(), 0); key(" "); is("space: forward", rest(), 1); key("End"); is("End: the last stop", rest(), 4); key("Home"); is("Home: the start", rest(), 0);
key(" ", { target: el({ closest: (s) => (s.includes("button") ? here : null) }) }); is("space on a button is the button's", drive.to, 0);
{ fresh(); wheel(-100); let last = 0, back = 0, top = 0, n = 0; while (drive.moving) { run(16); n++; back = Math.min(back, drive.q - last); top = Math.max(top, drive.q - last); last = drive.q; } is("the journey never runs backwards, takes 3 to 4 seconds and has no jolt", [back > -1e-9, n * 0.016 > 3 && n * 0.016 < 4, top < 0.0105], [true, true, true]); }
console.log(bad ? `${bad} wrong` : "all right"); process.exit(bad ? 1 : 0);
