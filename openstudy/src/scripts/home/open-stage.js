// The turntable that opens a study's own page: the glossy object of the study's stop on the road (the
// home page), beside the question. The reader can turn it; the page scrolls as any page does. (The owner, 31 December 2026, of
// the look of the road on other pages: "yes, try it on the electric car study page", then "yes, do the same for rice, fire and
// forest".) What stands on it comes from open-car.js, open-rice.js, open-fire.js and open-forest.js; the page's part is
// shared/components/Opening.astro.
//
//   const o = stage(canvas, { build, size, rim, top, tilt, long, still, onMove, onLost });     // { ready, play(yes), redraw(), info, dispose }
//
// build({ env, flare, group }) puts the things in group, on the ground y = 0 of a round table of radius size, the reader at +z, and
// returns { set(t, clock, { yaw, eye }), points }: t is the seconds its little play has run, 0..long, clock the seconds that move
// the small things, points what else must stay in the picture. rim and top are the table's colours, tilt how steeply it is looked
// down on (radians). It draws only while it is on the screen, comes to rest some seconds after everything has arrived or the reader
// last touched it, and moves again when they come back to it. onMove(yes) says which. still: one finished picture and no movement
// (reduced motion). The canvas is see-through: the page's own ground is behind the table.
import * as THREE from "three";
import { DARK, INK, clamp, lacquer, lin, smooth, studio } from "./road-look.js";

const R = 5.0, THICK = 0.34, FOV = 26;                         // every table is drawn this large, whatever the size of what stands on it
const TURN = 0.72, REST = 18000;                              // how far it turns either way; milliseconds until it comes to rest

const BIAS = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);

// ── the parts a table is drawn with, shared by every table a page has (this file draws one table on its own canvas, cabinet.js many) ──
export function softLight() {                                 // a soft spot of light that reaches nothing inside its square
  const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
  for (const [k, a] of [[0, 1], [0.07, 0.8], [0.18, 0.4], [0.34, 0.14], [0.55, 0.04], [0.8, 0.006], [1, 0]]) g.addColorStop(k, `rgba(255,255,255,${a})`);
  x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
}
export function moon(fine) {
  const sun = new THREE.DirectionalLight(lin(DARK.moon), 1.05); sun.position.set(-13, 15, 9); sun.castShadow = true; sun.shadow.mapSize.setScalar(fine); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.03; sun.shadow.radius = 2.4;
  Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 4, far: 40 }); sun.layers.enable(1); return sun;
}
export const looking = () => { const cam = new THREE.PerspectiveCamera(FOV, 1, 1, 90), back = new THREE.PerspectiveCamera(FOV, 1, 1, 90); back.layers.set(1); return { cam, back }; };       // the reader's view, and the mirror's, which does not see the turntable itself
export const mirrored = () => { const glass = new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); return { glass, mirror: { uMir: { value: glass.texture }, uMirM: { value: new THREE.Matrix4() }, uMirK: { value: 0 } } }; };

// ── a turntable and what stands on it. The table: a round slab, its top a dark lacquer that mirrors softly, a line of light around its edge ──
export function makeTable({ env, flare, mirror }, { build, size: S = R, rim, top: ground = "#3B6F7A", tilt = 0.3 }) {
  const table = new THREE.Group(), things = new THREE.Group(); table.add(things);
  const act = build({ env, flare, group: things }); things.scale.setScalar(R / S);
  things.traverse((o) => o.layers.enable(1));
  const top = new THREE.Mesh(new THREE.CircleGeometry(R - 0.1, 120).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: lin(ground), roughness: 0.38 })); top.receiveShadow = true;
  top.material.customProgramCacheKey = () => "open-top";
  top.material.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, mirror);
    s.vertexShader = s.vertexShader.replace("#include <common>", "#include <common>\nvarying vec3 vW; varying vec2 vR;").replace("#include <begin_vertex>", `#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.0)).xyz; vR = position.xz / ${R.toFixed(2)};`);
    s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vW; varying vec2 vR; uniform sampler2D uMir; uniform mat4 uMirM; uniform float uMirK;")
      .replace("#include <color_fragment>", `#include <color_fragment>
        float rr = length(vR), ra = fwidth(rr) + 1e-4; diffuseColor.rgb *= mix(1.0, 0.42, smoothstep(0.35, 1.0, rr));
        diffuseColor.rgb *= 1.0 - 0.45 * (1.0 - smoothstep(0.0025, 0.0025 + ra, abs(rr - 0.93)));`)
      .replace("#include <opaque_fragment>", `
        { vec4 q = uMirM * vec4(vW, 1.0); vec3 V = normalize(cameraPosition - vW); float fr = mix(0.10, 0.62, pow(1.0 - clamp(V.y, 0.0, 1.0), 2.2)) * uMirK;
          vec4 m = vec4(0.0); vec2 c0 = q.xy / max(q.w, 1e-3); float sp = 0.0030;           // a soft mirror: lacquer, not water
          for (int i = 0; i < 6; i++){ float a = float(i) * 1.0472 + 0.4; m += texture2D(uMir, c0 + vec2(cos(a), 1.7 * sin(a)) * sp * (0.6 + 0.8 * mod(float(i), 2.0)), 1.4) / 6.0; }
          outgoingLight = outgoingLight * (1.0 - fr * m.a) + m.rgb * fr; }
        #include <opaque_fragment>`);
  };
  table.add(top);
  const e = 0.1, slab = [[0, -THICK], [R - 0.3, -THICK], [R - 0.08, -THICK + 0.07], [R, -THICK + 0.18], [R, -e], [R - 0.03, -e * 0.32], [R - e, -0.004]].map(([x, y]) => new THREE.Vector2(x, y));
  const body = new THREE.Mesh(new THREE.LatheGeometry(slab, 140), lacquer(env, INK, { envMapIntensity: 1.1, side: THREE.DoubleSide })); body.receiveShadow = true; table.add(body);
  table.add(new THREE.Mesh(new THREE.TorusGeometry(R + 0.005, 0.035, 10, 200).rotateX(Math.PI / 2).translate(0, -THICK * 0.42, 0), new THREE.MeshStandardMaterial({ color: lin(rim), emissive: lin(rim), emissiveIntensity: 0.95, roughness: 0.2, envMap: env })));

  const PTS = [];                                              // what the camera must keep in the picture, however the table is turned
  for (let i = 0; i < 48; i++) { const a = (i / 48) * 2 * Math.PI; for (const y of [0, -THICK]) PTS.push(new THREE.Vector3(R * Math.cos(a), y, R * Math.sin(a))); }
  for (const t of [-0.3, 0, 0.3]) for (const p of act.points ?? []) PTS.push(p.clone().multiplyScalar(R / S).applyAxisAngle(new THREE.Vector3(0, 1, 0), t));
  return { table, act, tilt, PTS };
}
// the camera stands as near as the whole of it fits; into: the mirror's matrix for that view
const aim = new THREE.Vector3(), v = new THREE.Vector3();
export function frame({ tilt: TILT, PTS }, { cam, back }, W, H, into) {
  cam.aspect = W / H; let D = 24, y = 1.6;
  for (let i = 0; i < 18; i++) {
    aim.set(0, y, 0); cam.position.set(0, y + D * Math.sin(TILT), D * Math.cos(TILT)); cam.lookAt(aim); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    let x = 0, lo = 9, hi = -9; for (const p of PTS) { v.copy(p).project(cam); x = Math.max(x, Math.abs(v.x)); lo = Math.min(lo, v.y); hi = Math.max(hi, v.y); }
    y += ((hi + lo) / 2) * D * Math.tan((FOV * Math.PI) / 360); D *= 1 + 0.85 * (Math.max(x / 0.975, (hi - lo) / 1.93) - 1);
  }
  back.aspect = cam.aspect; back.position.set(0, -cam.position.y, cam.position.z); back.up.set(0, -1, 0); back.lookAt(0, -aim.y, 0); back.updateProjectionMatrix(); back.updateMatrixWorld();
  into.copy(BIAS).multiply(back.projectionMatrix).multiply(back.matrixWorldInverse);
}
// builds the programs of these things for this view, in the background; to: the mirror's target, or null for the page
export const programs = async (renderer, scene, list, view, to) => { renderer.setRenderTarget(to); const p = renderer.compileAsync({ traverse: (f) => list.forEach(f), traverseVisible() {} }, view, scene); renderer.setRenderTarget(null); await p; };
export const solids = (o) => { const all = []; o.traverse((x) => { if (x.isMesh || x.isPoints) all.push(x); }); return all; };
export const inMirror = (o) => o.layers.isEnabled(1);

export function stage(canvas, { long, still = false, onMove, onLost, ...what }) {
  const phone = matchMedia("(pointer: coarse)").matches || Math.min(screen.width, screen.height) < 700;
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: "high-performance" });
  renderer.setClearColor(0x000000, 0); renderer.toneMapping = THREE.NeutralToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.debug.checkShaderErrors = false;
  const FINE = phone ? 256 : 512, pm = new THREE.PMREMGenerator(renderer), env = studio(renderer, FINE, "dark", pm, false), fill = studio(renderer, FINE, "pale", pm);
  const scene = new THREE.Scene(), eyes = looking(), { cam, back } = eyes, { glass, mirror } = mirrored(); scene.environment = fill; scene.environmentIntensity = 0.24; scene.add(moon(phone ? 1024 : 2048));
  const it = makeTable({ env, flare: softLight(), mirror }, what), { table, act } = it; scene.add(table); let mir = 1, rise = false;          // how strongly the table is to mirror; whether that has begun

  let W = 0, H = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
  const pixels = () => { renderer.setPixelRatio(dpr); renderer.setSize(W, H, false); if (mir) glass.setSize(Math.round(W * Math.min(1, 800 / W)), Math.round(H * Math.min(1, 800 / W))); };
  function size() {
    const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; W = w; H = h;
    dpr = Math.min(dpr, Math.max(1, Math.sqrt(2.4e6 / (W * H)))); frame(it, eyes, W, H, mirror.uMirM.value); pixels(); if (live) draw();
  }

  // ── its little play: the turntable comes round while the things on it begin; then it sways ──
  let t = 0, round = 0, clock = 0, held = 0, speed = 0, grip = null;
  function perform(dt) { round = Math.min(1, round + dt / 2.6); if (round > 0.12) t = Math.min(long, t + dt); return t < long; }
  const finish = () => { t = long; round = 1; };
  function draw() {
    const came = 1 - (1 - round) ** 3, yaw = held + 0.15 * Math.sin(clock * 0.42) - (1 - came) * 1.15; table.rotation.y = yaw; act.set(t, clock, { yaw, eye: cam.position });
    if (mirror.uMirK.value) { renderer.setRenderTarget(glass); renderer.clear(); renderer.render(scene, back); renderer.setRenderTarget(null); renderer.shadowMap.autoUpdate = false; }
    renderer.render(scene, cam); renderer.shadowMap.autoUpdate = true;
  }

  let raf = 0, last = 0, stirred = 0, live = false, dead = false, seen = false, paused = false, moving = false, slow = 0.016, n = 0;
  const tell = (yes) => { if (moving !== yes) { moving = yes; onMove?.(yes); } };
  function tick(now) {
    raf = 0; if (dead || !live || !seen || paused) return; const dt = clamp((now - last) / 1000, 0, 0.05); last = now;
    if (perform(dt) || grip) stirred = now; if (rise && mirror.uMirK.value < mir) { mirror.uMirK.value = Math.min(mir, mirror.uMirK.value + dt / 0.8); stirred = now; } const awake = clamp((REST - (now - stirred)) / 1600); clock += dt * smooth(awake, 0, 1);
    if (!grip) { held = clamp(held + speed * dt, -TURN, TURN); speed *= Math.exp(-dt * 3.2); } draw();
    // a machine that cannot keep up gives up pixels first, then the mirror, rather than stutter
    if (++n > 20) { slow = slow * 0.95 + dt * 0.05; if (n > 60 && slow > 0.027) { if (dpr > 1.05) { dpr = Math.max(1, dpr * 0.8); pixels(); } else mir = mirror.uMirK.value = 0; draw(); n = 0; slow = 0.016; } }
    if (awake > 0) wake(); else tell(false);
  }
  const wake = () => { if (!raf && live && !dead && seen && !paused && !document.hidden) raf = requestAnimationFrame(tick); };
  const stir = () => { if (still || paused || dead) return; if (!raf) { last = performance.now(); n = 0; } stirred = performance.now(); wake(); if (raf) tell(true); };

  // ── turning it: a sideways drag. An up or down one is the page's ──
  const down = (ev) => { if (still || ev.button) return; grip = { id: ev.pointerId, x: ev.clientX, t: ev.timeStamp }; speed = 0; paused = false; canvas.setPointerCapture?.(ev.pointerId); canvas.classList.add("held"); stir(); };
  const move = (ev) => { if (!grip || ev.pointerId !== grip.id) return; const by = (ev.clientX - grip.x) * (2.2 / Math.max(320, W)), dt = Math.max(8, ev.timeStamp - grip.t) / 1000; held = clamp(held + by, -TURN, TURN); speed = clamp(0.6 * speed + 0.4 * (by / dt), -2.5, 2.5); grip.x = ev.clientX; grip.t = ev.timeStamp; stir(); };
  const up = (ev) => { if (!grip || ev.pointerId !== grip.id) return; if (ev.timeStamp - grip.t > 90) speed = 0; grip = null; canvas.classList.remove("held"); };
  const over = () => { if (!grip) stir(); };
  const on = { pointerdown: down, pointermove: move, pointerup: up, pointercancel: up, pointerenter: over }; for (const k in on) canvas.addEventListener(k, on[k]);
  const lost = (ev) => { ev.preventDefault(); if (!dead) onLost?.(); }; canvas.addEventListener("webglcontextlost", lost);
  const onShow = () => { if (!document.hidden && moving) stir(); }; document.addEventListener("visibilitychange", onShow);
  const ro = new ResizeObserver(size); ro.observe(canvas);
  const io = new IntersectionObserver((all) => { const was = seen; seen = all[all.length - 1].isIntersecting; if (seen && !was) stir(); }); io.observe(canvas);

  // the first picture comes first: what the table shows is made ready, then, while it already turns, what it mirrors
  const ready = (async () => {
    finish(); size(); await programs(renderer, scene, solids(scene), cam, null); if (dead) return;
    if (still) { await programs(renderer, scene, solids(scene).filter(inMirror), back, glass); if (dead) return; mirror.uMirK.value = mir; } else t = round = 0;
    live = true; draw(); stir(); if (!still) programs(renderer, scene, solids(scene).filter(inMirror), back, glass).then(() => { if (dead) return; rise = true; stir(); });
  })();
  return {
    ready, play(yes) { paused = !yes; if (yes) stir(); else { cancelAnimationFrame(raf); raf = 0; tell(false); } },
    info: () => ({ dpr, slow, moving, paused, t, long, round, held, mirror: mirror.uMirK.value, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles }), size, finish() { finish(); draw(); }, redraw() { if (live && !dead) { draw(); stir(); } },
    dispose() {
      dead = true; cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); for (const k in on) canvas.removeEventListener(k, on[k]); canvas.removeEventListener("webglcontextlost", lost); document.removeEventListener("visibilitychange", onShow);
      scene.traverse((o) => { o.geometry?.dispose?.(); for (const m of [].concat(o.material ?? [])) m.dispose?.(); }); glass.dispose(); env.dispose(); fill.dispose(); renderer.dispose();
    },
  };
}
