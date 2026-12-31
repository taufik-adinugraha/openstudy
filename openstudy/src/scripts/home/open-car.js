// The opening of the electric car study (/electric-car/): the glossy car, charger and hundred cubes of its stop on the road, on a
// polished turntable beside the question. The reader can turn it; the page scrolls as any page does. (The owner, 31 December
// 2026, of the look of the road on other pages: "yes, try it on the electric car study page".)
//
//   const o = opening(canvas, { grid: { coal, gas, clean }, still, onMove, onLost });     // { ready, play(yes), info, dispose }
//
// It draws only while it is on the screen, comes to rest some seconds after everything has arrived or the reader last touched
// it, and moves again when they come back to it. onMove(yes) says which. still: one finished picture and no movement (reduced
// motion). The canvas is see-through: the page's own ground is behind the turntable.
import * as THREE from "three";
import { makeCar } from "./road-car.js";
import { charge } from "./road-charge.js";
import { DARK, INK, VIOLET, clamp, lacquer, lin, smooth, studio } from "./road-look.js";

const R = 5.0, THICK = 0.34, FOV = 26, TILT = 0.30;             // the turntable's size, and how steeply it is looked down on (radians)
const TURN = 0.72, REST = 18000;                              // how far it turns either way; milliseconds until it comes to rest
const CAR = { x: -1.05, z: 1.95, a: -0.36, size: 1.2 }, CUBES = new THREE.Vector3(-0.1, 0, -2.45), POST = new THREE.Vector3(3.2, 0, 0.55), LOOK = new THREE.Vector3(0.4, 0, 14);

export function opening(canvas, { grid, still = false, onMove, onLost }) {
  const phone = matchMedia("(pointer: coarse)").matches || Math.min(screen.width, screen.height) < 700;
  const renderer = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: "high-performance" });
  renderer.setClearColor(0x000000, 0); renderer.toneMapping = THREE.NeutralToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(FOV, 1, 1, 90), back = new THREE.PerspectiveCamera(FOV, 1, 1, 90); back.layers.set(1);       // the mirror in the turntable does not see the turntable
  const env = studio(renderer, phone ? 256 : 512, "dark"), fill = studio(renderer, 256, "pale"); scene.environment = fill; scene.environmentIntensity = 0.24;
  const sun = new THREE.DirectionalLight(lin(DARK.moon), 1.05); sun.position.set(-13, 15, 9); sun.castShadow = true; sun.shadow.mapSize.setScalar(phone ? 1024 : 2048); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.03; sun.shadow.radius = 2.4;
  Object.assign(sun.shadow.camera, { left: -8, right: 8, top: 8, bottom: -8, near: 4, far: 40 }); sun.layers.enable(1); scene.add(sun);
  const flare = (() => {                                      // a soft spot of light that reaches nothing inside its square
    const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
    for (const [k, a] of [[0, 1], [0.07, 0.8], [0.18, 0.4], [0.34, 0.14], [0.55, 0.04], [0.8, 0.006], [1, 0]]) g.addColorStop(k, `rgba(255,255,255,${a})`);
    x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
  })();

  // ── what stands on it ──
  const table = new THREE.Group(), things = new THREE.Group(); scene.add(table); table.add(things);
  const car = makeCar({ env, flare }); car.group.position.set(CAR.x, 0, CAR.z); car.group.rotation.y = CAR.a; car.group.scale.setScalar(CAR.size); car.group.updateMatrix(); things.add(car.group);
  const stop = charge({ env, grid, port: car.nose[0].clone().applyMatrix4(car.group.matrix), out: car.nose[1].clone().applyMatrix4(car.group.matrix), wall: CUBES, post: POST, look: LOOK, cube: 0.45, hand: -1, inside: true }); things.add(stop.group);
  things.traverse((o) => o.layers.enable(1));

  // ── the turntable: a round slab, its top a dark lacquer that mirrors softly, a line of light around its edge ──
  const glass = new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const mirror = { uMir: { value: glass.texture }, uMirM: { value: new THREE.Matrix4() }, uMirK: { value: 1 } }, BIAS = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  const top = new THREE.Mesh(new THREE.CircleGeometry(R - 0.1, 120).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: lin("#3B6F7A"), roughness: 0.38 })); top.receiveShadow = true;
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
  table.add(new THREE.Mesh(new THREE.TorusGeometry(R + 0.005, 0.035, 10, 200).rotateX(Math.PI / 2).translate(0, -THICK * 0.42, 0), new THREE.MeshStandardMaterial({ color: lin(VIOLET), emissive: lin(VIOLET), emissiveIntensity: 0.95, roughness: 0.2, envMap: env })));

  // ── the camera stands as near as the whole of it fits, however it is turned ──
  let W = 0, H = 0, dpr = Math.min(window.devicePixelRatio || 1, 2); const aim = new THREE.Vector3(), v = new THREE.Vector3(), PTS = [];
  for (let i = 0; i < 48; i++) { const a = (i / 48) * 2 * Math.PI; for (const y of [0, -THICK]) PTS.push(new THREE.Vector3(R * Math.cos(a), y, R * Math.sin(a))); }
  for (const t of [-0.3, 0, 0.3]) for (const s of [-1, 1]) PTS.push(new THREE.Vector3(s * 2.7, stop.height + 0.05, 0).add(CUBES).applyAxisAngle(new THREE.Vector3(0, 1, 0), t));
  const pixels = () => { renderer.setPixelRatio(dpr); renderer.setSize(W, H, false); if (mirror.uMirK.value) glass.setSize(Math.round(W * Math.min(1, 800 / W)), Math.round(H * Math.min(1, 800 / W))); };
  function size() {
    const w = canvas.clientWidth, h = canvas.clientHeight; if (!w || !h) return; W = w; H = h;
    dpr = Math.min(dpr, Math.max(1, Math.sqrt(2.4e6 / (W * H)))); cam.aspect = W / H; let D = 24, y = 1.6;
    for (let i = 0; i < 18; i++) {
      aim.set(0, y, 0); cam.position.set(0, y + D * Math.sin(TILT), D * Math.cos(TILT)); cam.lookAt(aim); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
      let x = 0, lo = 9, hi = -9; for (const p of PTS) { v.copy(p).project(cam); x = Math.max(x, Math.abs(v.x)); lo = Math.min(lo, v.y); hi = Math.max(hi, v.y); }
      y += ((hi + lo) / 2) * D * Math.tan((FOV * Math.PI) / 360); D *= 1 + 0.85 * (Math.max(x / 0.975, (hi - lo) / 1.93) - 1);
    }
    back.aspect = cam.aspect; back.position.set(0, -cam.position.y, cam.position.z); back.up.set(0, -1, 0); back.lookAt(0, -aim.y, 0); back.updateProjectionMatrix(); back.updateMatrixWorld();
    mirror.uMirM.value.copy(BIAS).multiply(back.projectionMatrix).multiply(back.matrixWorldInverse); pixels(); if (live) draw();
  }

  // ── its little play: the turntable comes round while the cubes land, the cable is laid, the battery fills; then it sways ──
  const act = { wall: 0, plug: 0, charge: 0, round: 0 }; let clock = 0, held = 0, speed = 0, grip = null;
  function perform(dt) {
    const run = (k, on, s) => { if (on) act[k] = Math.min(1, act[k] + dt / s); };
    run("round", true, 2.6); run("wall", act.round > 0.12, 1.9); run("plug", act.wall >= 1, 0.7); run("charge", act.plug > 0.9, 2.6); return act.charge < 1;
  }
  const finish = () => { act.wall = act.plug = act.charge = act.round = 1; };
  function draw() {
    const came = 1 - (1 - act.round) ** 3, yaw = held + 0.15 * Math.sin(clock * 0.42) - (1 - came) * 1.15; table.rotation.y = yaw;
    car.set({ charge: act.charge, gauge: act.plug, lamps: 0.45, spill: 0, glow: 1.4, face: cam.position, turn: yaw }); stop.set({ ...act, clock });
    if (mirror.uMirK.value) { renderer.setRenderTarget(glass); renderer.clear(); renderer.render(scene, back); renderer.setRenderTarget(null); renderer.shadowMap.autoUpdate = false; }
    renderer.render(scene, cam); renderer.shadowMap.autoUpdate = true;
  }

  let raf = 0, last = 0, stirred = 0, live = false, dead = false, seen = false, paused = false, moving = false, slow = 0.016, n = 0;
  const tell = (yes) => { if (moving !== yes) { moving = yes; onMove?.(yes); } };
  function frame(now) {
    raf = 0; if (dead || !live || !seen || paused) return; const dt = clamp((now - last) / 1000, 0, 0.05); last = now;
    if (perform(dt) || grip) stirred = now; const awake = clamp((REST - (now - stirred)) / 1600); clock += dt * smooth(awake, 0, 1);
    if (!grip) { held = clamp(held + speed * dt, -TURN, TURN); speed *= Math.exp(-dt * 3.2); } draw();
    // a machine that cannot keep up gives up pixels first, then the mirror, rather than stutter
    if (++n > 20) { slow = slow * 0.95 + dt * 0.05; if (n > 60 && slow > 0.027) { if (dpr > 1.05) { dpr = Math.max(1, dpr * 0.8); pixels(); } else mirror.uMirK.value = 0; draw(); n = 0; slow = 0.016; } }
    if (awake > 0) wake(); else tell(false);
  }
  const wake = () => { if (!raf && live && !dead && seen && !paused && !document.hidden) raf = requestAnimationFrame(frame); };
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

  const ready = (async () => {                                 // everything is made ready before the first picture, so that nothing stutters as it arrives
    finish(); size(); const a = renderer.compileAsync(scene, cam); renderer.setRenderTarget(glass); const b = renderer.compileAsync(scene, back); renderer.setRenderTarget(null); await Promise.all([a, b]); if (dead) return; draw();
    if (!still) act.wall = act.plug = act.charge = act.round = 0; live = true; draw(); stir();
  })();
  return {
    ready, play(yes) { paused = !yes; if (yes) stir(); else { cancelAnimationFrame(raf); raf = 0; tell(false); } },
    info: () => ({ dpr, slow, moving, act: { ...act }, held, mirror: mirror.uMirK.value, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles }), size, finish() { finish(); draw(); },
    dispose() {
      dead = true; cancelAnimationFrame(raf); ro.disconnect(); io.disconnect(); for (const k in on) canvas.removeEventListener(k, on[k]); canvas.removeEventListener("webglcontextlost", lost); document.removeEventListener("visibilitychange", onShow);
      scene.traverse((o) => { o.geometry?.dispose?.(); for (const m of [].concat(o.material ?? [])) m.dispose?.(); }); glass.dispose(); env.dispose(); fill.dispose(); renderer.dispose();
    },
  };
}
