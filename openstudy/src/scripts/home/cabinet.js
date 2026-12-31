// Many turntables on one page (the Questions page, src/pages/work.astro): each study's plate shows the glossy object of its stop on the
// road. ONE graphics engine draws them all, one after the other, out of sight, and each picture is copied to its own plate, so a
// page of plates costs the reader's machine little more than one (each engine of its own would build the same programs again).
//
//   const c = cabinet([{ canvas, stand, touch }], { still, onLost });     // { info, dispose }
//
// stand: what stands there, from STANDS below, given its study's own numbers. A plate's object is made when the plate comes near the
// screen, plays its little play when it is seen, and comes to rest; it moves again when the reader returns to it or points at touch
// (the plate). still: finished pictures, no movement (reduced motion).
import * as THREE from "three";
import { clamp, smooth, studio } from "./road-look.js";
import { frame, inMirror, looking, makeTable, mirrored, moon, programs, softLight, solids } from "./open-stage.js";
import { stand as car } from "./open-car.js";
import { stand as rice } from "./open-rice.js";
import { stand as fire } from "./open-fire.js";
import { stand as forest } from "./open-forest.js";
import { stand as homes } from "./open-homes.js";
import { stand as columns } from "./open-columns.js";

export const STANDS = { car, rice, fire, forest, homes, columns };
const REST = 7000;                                            // milliseconds from the end of its play until it stands still

export function cabinet(slots, { still = false, onLost } = {}) {
  const phone = matchMedia("(pointer: coarse)").matches || Math.min(screen.width, screen.height) < 700, sheet = document.createElement("canvas");
  const renderer = new THREE.WebGLRenderer({ canvas: sheet, alpha: true, antialias: true, powerPreference: "high-performance" });
  renderer.setClearColor(0x000000, 0); renderer.toneMapping = THREE.NeutralToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.debug.checkShaderErrors = false;
  const FINE = phone ? 256 : 512, pm = new THREE.PMREMGenerator(renderer), env = studio(renderer, FINE, "dark", pm, false), fill = studio(renderer, FINE, "pale", pm);
  const scene = new THREE.Scene(), { glass, mirror } = mirrored(), flare = softLight(); scene.environment = fill; scene.environmentIntensity = 0.24; scene.add(moon(phone ? 1024 : 2048));
  const all = slots.map(({ canvas, stand, touch }) => ({ canvas, stand, touch: touch ?? canvas, pen: canvas.getContext("2d"), W: 0, H: 0, it: null, eyes: looking(), m: new THREE.Matrix4(), k: 0, rise: false, up: false, t: 0, round: 0, clock: 0, stirred: -1e9, seen: false, near: false }));
  let RW = 0, RH = 0, dpr = Math.min(window.devicePixelRatio || 1, 2), mir = 1, raf = 0, last = 0, n = 0, slow = 0.016, dead = false, busy = false;

  // the sheet is as large as the largest plate's picture; each draws in its lower left corner
  function pixels() {
    if (!RW) return; renderer.setPixelRatio(dpr); renderer.setSize(RW, RH, false); if (mir) { const k = Math.min(1, 700 / RW); glass.setSize(Math.round(RW * k), Math.round(RH * k)); }
    for (const s of all) if (s.W) { const w = Math.round(s.W * dpr), h = Math.round(s.H * dpr); if (s.canvas.width !== w || s.canvas.height !== h) { s.canvas.width = w; s.canvas.height = h; } if (s.up) draw(s); }
  }
  function size() {
    for (const s of all) { s.W = s.canvas.clientWidth; s.H = s.canvas.clientHeight; if (s.it && s.W && s.H) frame(s.it, s.eyes, s.W, s.H, s.m); }
    RW = Math.max(...all.map((s) => s.W)); RH = Math.max(...all.map((s) => s.H)); if (!RW || !RH) return; dpr = Math.min(dpr, Math.max(1, Math.sqrt(1.6e6 / (RW * RH)))); pixels();
  }
  function draw(s) {
    if (!s.W || !s.H) return; for (const o of all) if (o.it) o.it.table.visible = o === s;
    const yaw = 0.15 * Math.sin(s.clock * 0.42) - (1 - s.round) ** 3 * 1.15; s.it.table.rotation.y = yaw; s.it.act.set(s.t, s.clock, { yaw, eye: s.eyes.cam.position }); mirror.uMirM.value.copy(s.m); mirror.uMirK.value = s.k;
    if (s.k) { renderer.setRenderTarget(glass); renderer.clear(); renderer.render(scene, s.eyes.back); renderer.setRenderTarget(null); renderer.shadowMap.autoUpdate = false; }
    renderer.setViewport(0, 0, s.W, s.H); renderer.render(scene, s.eyes.cam); renderer.shadowMap.autoUpdate = true;
    const w = s.canvas.width, h = s.canvas.height; s.pen.globalCompositeOperation = "copy"; s.pen.drawImage(sheet, 0, sheet.height - h, w, h, 0, 0, w, h);
  }

  function tick(now) {
    raf = 0; if (dead) return; const dt = clamp((now - last) / 1000, 0, 0.05); last = now; let on = false;
    for (const s of all) {
      if (!s.up || !s.seen) continue; const long = s.stand.long;
      if (s.t < long) { s.round = Math.min(1, s.round + dt / 2.2); if (s.round > 0.12) s.t = Math.min(long, s.t + dt); s.stirred = now; } if (s.rise && s.k < mir) { s.k = Math.min(mir, s.k + dt / 0.8); s.stirred = Math.max(s.stirred, now - REST + 1000); }
      const awake = clamp((REST - (now - s.stirred)) / 1600); if (!awake) continue; on = true; s.clock += dt * smooth(awake, 0, 1); draw(s);
    }
    // a machine that cannot keep up gives up pixels first, then the mirror, rather than stutter
    if (!busy && ++n > 20) { slow = slow * 0.95 + dt * 0.05; if (n > 60 && slow > 0.027) { if (dpr > 1.05) dpr = Math.max(1, dpr * 0.8); else { mir = 0; for (const s of all) s.k = 0; } pixels(); n = 0; slow = 0.016; } }
    if (on) wake();
  }
  const wake = () => { if (!raf && !dead && !still && !document.hidden) raf = requestAnimationFrame(tick); };
  const stir = (s) => { if (still || dead || !s.up) return; if (!raf) { last = performance.now(); n = 0; } s.stirred = performance.now(); wake(); };

  // ── each is made when its plate comes near, the one nearest the top first ──
  const pause = () => new Promise((r) => (document.hidden ? setTimeout(r, 30) : requestAnimationFrame(r)));
  async function work() {
    if (busy || dead) return; busy = true;
    try {
      for (let s; (s = all.find((o) => o.near && !o.it)); ) {
        await pause(); if (dead) return; s.it = makeTable({ env, flare, mirror }, s.stand); s.it.table.visible = false; scene.add(s.it.table); frame(s.it, s.eyes, s.W || 1, s.H || 1, s.m); const parts = solids(s.it.table);
        await programs(renderer, scene, parts, s.eyes.cam, null); if (dead) return;
        if (still) { await programs(renderer, scene, parts.filter(inMirror), s.eyes.back, glass); if (dead) return; s.k = mir; s.t = s.stand.long; s.round = 1; }
        s.up = true; draw(s); s.canvas.classList.add("on"); stir(s);
        if (!still && mir) { await programs(renderer, scene, parts.filter(inMirror), s.eyes.back, glass); if (dead) return; s.rise = true; stir(s); }
      }
    } catch (e) { if (!dead) { console.error(e); onLost?.(); } } finally { busy = false; n = 0; slow = 0.016; }
  }

  const of = (el) => all.find((s) => s.canvas === el), onSee = (list) => { for (const e of list) { const s = of(e.target), was = s.seen; s.seen = e.isIntersecting; if (s.seen && !was) stir(s); } }, onNear = (list) => { for (const e of list) of(e.target).near = e.isIntersecting; work(); };
  const see = new IntersectionObserver(onSee, { threshold: 0.12 }), close = new IntersectionObserver(onNear, { rootMargin: "60% 0px" }), ro = new ResizeObserver(size), over = new Map();
  size(); for (const s of all) { see.observe(s.canvas); close.observe(s.canvas); ro.observe(s.canvas); const f = () => stir(s); over.set(s, f); s.touch.addEventListener("pointerenter", f); s.touch.addEventListener("focusin", f); }
  const lost = (e) => { e.preventDefault(); if (!dead) onLost?.(); }, onShow = () => { if (!document.hidden) { last = performance.now(); wake(); } }; sheet.addEventListener("webglcontextlost", lost); document.addEventListener("visibilitychange", onShow);
  return {
    info: () => ({ dpr, slow, mir, busy, plates: all.map((s) => ({ up: s.up, seen: s.seen, t: s.t, long: s.stand.long, k: s.k })) }),
    dispose() {
      dead = true; cancelAnimationFrame(raf); see.disconnect(); close.disconnect(); ro.disconnect(); sheet.removeEventListener("webglcontextlost", lost); document.removeEventListener("visibilitychange", onShow); for (const [s, f] of over) { s.touch.removeEventListener("pointerenter", f); s.touch.removeEventListener("focusin", f); }
      scene.traverse((o) => { o.geometry?.dispose?.(); for (const m of [].concat(o.material ?? [])) m.dispose?.(); }); glass.dispose(); env.dispose(); fill.dispose(); renderer.dispose();
    },
  };
}
