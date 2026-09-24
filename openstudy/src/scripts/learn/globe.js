// The globe on /learn/orbits/: real satellites, real orbits, the real sun.
//
// THE FRAME IS INERTIAL, ON PURPOSE. Orbits are drawn as rings fixed against the stars
// and the Earth turns underneath them. That is the one idea the lesson exists to show:
// a satellite does not "fly over" a place so much as the place turns under a ring that
// is already there, which is why each lap images a new strip further west.
//
// Scene units are Earth radii. Positions come from SGP4 (satellite.js) run on element
// sets that ops/orbits refreshes daily. ECI and Earth-fixed vectors map into the scene
// as (x, z, -y): three.js is y-up, and this keeps the handedness, so an Earth group
// rotated about +y by Greenwich sidereal time turns Earth-fixed into inertial exactly.
//
// Things drawn true rather than simple, because simple-but-wrong is the failure this
// section is most likely to commit:
//   - Sentinel-1 looks SIDEWAYS. Its strip runs 350-600 km to the right of its path.
//   - Cameras that need sunlight stop painting on the night side.
//   - Himawari is ~42,000 km from Earth's centre, not a little above the others; the
//     "Find Himawari" view pulls back far enough to show that.

import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { twoline2satrec, propagate, gstime, eciToEcf } from "satellite.js";
import { sunEci } from "./sun.js";
import { SATELLITES, FAMILIES } from "../../data/satellites.js";

const R = 6371;                        // km per scene unit
const JAKARTA = [-6.2, 106.85];
const INDONESIA = [-2.5, 118.0];
const NEAR = 3.3, FAR = 21;            // camera distances, in Earth radii
const STEP_S = 20;                     // swath sampling, simulated seconds
const CAP = 6000;                      // swath samples kept: 33 simulated hours

const toScene = (v) => new THREE.Vector3(v.x / R, v.z / R, -v.y / R);
function latLon(lat, lon, r = 1) {
  const a = THREE.MathUtils.degToRad(lat), b = THREE.MathUtils.degToRad(lon);
  return new THREE.Vector3(r * Math.cos(a) * Math.cos(b), r * Math.sin(a), -r * Math.cos(a) * Math.sin(b));
}
function sunDir(ms) {
  const s = sunEci(ms);
  return new THREE.Vector3(s.x, s.z, -s.y).normalize();
}

// Deterministic, so the starfield is the same on every visit and in every screenshot.
function rng(seed) {
  return () => {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function glowTexture(hex) {
  const c = document.createElement("canvas"); c.width = c.height = 64;
  const g = c.getContext("2d");
  const grd = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  grd.addColorStop(0, "rgba(255,255,255,1)");
  grd.addColorStop(0.18, hex);
  grd.addColorStop(0.45, hex + "66");
  grd.addColorStop(1, hex + "00");
  g.fillStyle = grd; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

const EARTH_VS = `
  varying vec2 vUv; varying vec3 vN; varying vec3 vP;
  void main() {
    vUv = uv;
    vN = normalize(mat3(modelMatrix) * normal);
    vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz;
    gl_Position = projectionMatrix * viewMatrix * w;
  }`;
// Textures are sampled raw and written raw (no colour-space include), so the photograph
// reaches the screen as it was encoded. City lights are lifted and warmed: Black Marble
// is radiance, and at 2048 px a straight copy leaves most towns invisible.
const EARTH_FS = `
  uniform sampler2D dayTex; uniform sampler2D nightTex; uniform vec3 sun;
  varying vec2 vUv; varying vec3 vN; varying vec3 vP;
  void main() {
    vec3 n = normalize(vN);
    float d = dot(n, sun);
    float dayMix = smoothstep(-0.10, 0.16, d);
    vec3 day = texture2D(dayTex, vUv).rgb * (0.16 + 0.92 * max(d, 0.0));
    vec3 nt = texture2D(nightTex, vUv).rgb;
    float lum = dot(nt, vec3(0.299, 0.587, 0.114));
    vec3 lights = vec3(1.0, 0.80, 0.50) * smoothstep(0.10, 0.55, lum) * 1.3 + nt * 0.10;
    vec3 col = mix(lights, day, dayMix);
    vec3 v = normalize(cameraPosition - vP);
    float rim = pow(1.0 - max(dot(v, n), 0.0), 3.0);
    col += vec3(0.28, 0.60, 0.85) * rim * (0.10 + 0.55 * dayMix);
    gl_FragColor = vec4(col, 1.0);
  }`;
const HALO_VS = `varying vec3 vN; void main(){ vN = normalize(normalMatrix * normal);
  gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const HALO_FS = `varying vec3 vN; void main(){ float i = pow(0.66 - dot(vN, vec3(0,0,1.0)), 4.0);
  gl_FragColor = vec4(0.30, 0.62, 0.90, 1.0) * i * 1.4; }`;

export function mountGlobe(host, { orbits, textures, onSelect, onTick, onLost, reducedMotion }) {
  const canvas = document.createElement("canvas");
  canvas.className = "globe-canvas";
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label",
    "A turning Earth with thirteen real satellites on their orbits. The selected satellite paints the strip of ground its instrument records.");
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: "high-performance" });
  } catch (e) {
    // three.js needs WebGL 2 (since r163). Say which of the two failures this is, because
    // the fixes differ: WebGL 1 present means an old browser; neither means WebGL is off,
    // usually graphics acceleration disabled, or Chrome blocking it after a GPU crash.
    let webgl1 = false;
    try { const c = document.createElement("canvas"); webgl1 = !!(c.getContext("webgl") || c.getContext("experimental-webgl")); } catch (_) {}
    return { failed: true, webgl1, message: String((e && e.message) || e) };
  }
  host.prepend(canvas);
  // A GPU process that crashes mid-visit leaves the canvas black with no error. Tell the
  // page, so the reader sees why instead of an empty box.
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); onLost?.(true); });
  canvas.addEventListener("webglcontextrestored", () => onLost?.(false));
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setClearColor(0x05080a, 1);
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(40, 1, 0.05, 200);
  const controls = new OrbitControls(camera, canvas);
  Object.assign(controls, { enableDamping: true, dampingFactor: 0.08, enablePan: false,
    minDistance: 1.35, maxDistance: 26, rotateSpeed: 0.55, zoomSpeed: 0.8 });
  // One finger belongs to the page. A square globe that captured single-finger swipes
  // would stop a phone reader scrolling past it; the page sets touch-action: pan-y and
  // the globe answers to two fingers, as map apps do. -1 is not a TOUCH constant, so
  // OrbitControls treats a single touch as "no gesture".
  controls.touches = { ONE: -1, TWO: THREE.TOUCH.DOLLY_ROTATE };

  // ── stars ──
  {
    const r = rng(7), n = 1400, p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const u = r() * 2 - 1, th = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
      p.set([60 * s * Math.cos(th), 60 * u, 60 * s * Math.sin(th)], i * 3);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0x8fa6a0, size: 1.1,
      sizeAttenuation: false, transparent: true, opacity: 0.55, depthWrite: false })));
  }

  // ── Earth ──
  const loader = new THREE.TextureLoader();
  const raw = (url) => { const t = loader.load(url); t.colorSpace = THREE.NoColorSpace;
    t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); return t; };
  const earthUni = { dayTex: { value: raw(textures.day) }, nightTex: { value: raw(textures.night) },
    sun: { value: new THREE.Vector3(1, 0, 0) } };
  const earth = new THREE.Group();
  earth.add(new THREE.Mesh(new THREE.SphereGeometry(1, 128, 64),
    new THREE.ShaderMaterial({ uniforms: earthUni, vertexShader: EARTH_VS, fragmentShader: EARTH_FS })));
  scene.add(earth);
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(1.08, 64, 32),
    new THREE.ShaderMaterial({ vertexShader: HALO_VS, fragmentShader: HALO_FS, side: THREE.BackSide,
      blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })));

  // Jakarta: the "you are here" colour from tokens.css, fixed to the turning Earth.
  const jk = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture("#FFC857"),
    depthWrite: false, transparent: true }));
  jk.position.copy(latLon(JAKARTA[0], JAKARTA[1], 1.004)); jk.scale.setScalar(0.045);
  earth.add(jk);

  // ── satellites ──
  const sats = orbits.sats.filter((s) => SATELLITES[s.id]).map((s) => {
    const meta = SATELLITES[s.id], fam = FAMILIES[meta.family];
    const rec = twoline2satrec(s.tle1, s.tle2);
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(fam.color),
      depthWrite: false, transparent: true }));
    sprite.userData.id = s.id;
    sprite.scale.setScalar(meta.geostationary ? 0.22 : 0.075);
    scene.add(sprite);
    const ringGeo = new THREE.BufferGeometry();
    ringGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(181 * 3), 3));
    const ring = new THREE.Line(ringGeo, new THREE.LineBasicMaterial({ color: fam.color,
      transparent: true, opacity: 0.16, depthWrite: false }));
    scene.add(ring);
    return { id: s.id, meta, fam, rec, sprite, ring, ringAt: -Infinity,
      periodMin: (2 * Math.PI) / rec.no, pos: null, vel: null };
  });
  const byId = Object.fromEntries(sats.map((s) => [s.id, s]));

  // ── the selected satellite's strip, beam and nadir line ──
  const swathPos = new Float32Array(CAP * 2 * 3);
  const swathGeo = new THREE.BufferGeometry();
  swathGeo.setAttribute("position", new THREE.BufferAttribute(swathPos, 3));
  {
    const idx = new Uint32Array((CAP - 1) * 6);
    for (let i = 0; i < CAP - 1; i++) {
      const a = i * 2, b = a + 1, c = a + 2, d = a + 3;
      idx.set([a, b, c, b, d, c], i * 6);
    }
    swathGeo.setIndex(new THREE.BufferAttribute(idx, 1));
  }
  swathGeo.setDrawRange(0, 0);
  const swathMat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.42,
    side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending });
  const swath = new THREE.Mesh(swathGeo, swathMat);
  swath.renderOrder = 2; swath.frustumCulled = false;
  earth.add(swath);

  const beamGeo = new THREE.BufferGeometry();
  beamGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(66 * 3), 3));
  const beam = new THREE.Mesh(beamGeo, new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true,
    opacity: 0.13, side: THREE.DoubleSide, depthWrite: false }));
  beam.frustumCulled = false; scene.add(beam);
  const nadirGeo = new THREE.BufferGeometry();
  nadirGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(6), 3));
  const nadir = new THREE.Line(nadirGeo, new THREE.LineBasicMaterial({ color: 0xe8efec,
    transparent: true, opacity: 0.35 }));
  nadir.frustumCulled = false; scene.add(nadir);

  let count = 0, lastSample = null, lastPt = null;
  let selected = null;

  function clearSwath() { count = 0; lastSample = null; lastPt = null; swathGeo.setDrawRange(0, 0); }

  function select(id) {
    selected = byId[id] ?? null;
    for (const s of sats) {
      const on = s === selected;
      s.ring.material.opacity = on ? 0.75 : 0.16;
      s.sprite.scale.setScalar((s.meta.geostationary ? 0.22 : 0.075) * (on ? 1.9 : 1));
    }
    clearSwath();
    if (selected) {
      swathMat.color.set(selected.fam.color);
      beam.material.color.set(selected.fam.color);
    }
    beam.visible = nadir.visible = !!selected;
    onSelect?.(selected ? selected.id : null);
  }

  // ── time ──
  let simMs = Date.now(), speed = reducedMotion ? 1 : 60, playing = !reducedMotion;

  function state(s, ms) {
    const pv = propagate(s.rec, new Date(ms));
    if (!pv || !pv.position || typeof pv.position === "boolean") return null;
    return pv;
  }

  function refreshRing(s, ms) {
    const a = s.ring.geometry.attributes.position;
    for (let k = 0; k <= 180; k++) {
      const pv = state(s, ms + (k / 180) * s.periodMin * 60000);
      if (!pv) continue;
      const v = toScene(pv.position);
      a.setXYZ(k, v.x, v.y, v.z);
    }
    a.needsUpdate = true; s.ring.geometry.computeBoundingSphere(); s.ringAt = ms;
  }

  // Earth-fixed unit vector below the satellite, in the Earth group's own frame.
  function subPoint(pv, ms) {
    const f = eciToEcf(pv.position, gstime(new Date(ms)));
    return new THREE.Vector3(f.x, f.z, -f.y).normalize();
  }
  const rot = (p, axis, ang) => p.clone().multiplyScalar(Math.cos(ang)).addScaledVector(axis, Math.sin(ang)).normalize();

  function edges(meta, p, right) {
    if (meta.offset) {
      return [rot(p, right, meta.offset[0] / R), rot(p, right, meta.offset[1] / R)];
    }
    const h = meta.swath / 2 / R;
    return [rot(p, right, -h), rot(p, right, h)];
  }

  function sunlit(p, ms) {
    // Is the ground point p (Earth frame) in daylight at time ms?
    const w = p.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), gstime(new Date(ms)));
    return w.dot(sunDir(ms)) > 0;
  }

  function pushSample(ms) {
    const s = selected;
    const pv = state(s, ms); if (!pv) return;
    const p = subPoint(pv, ms);
    if (!lastPt) { lastPt = p; return; }
    const f = p.clone().sub(lastPt); f.addScaledVector(p, -f.dot(p)).normalize();
    const right = new THREE.Vector3().crossVectors(f, p).normalize();
    lastPt = p;
    const lit = !s.meta.daylightOnly || sunlit(p, ms);
    let [a, b] = edges(s.meta, p, right);
    if (!lit) { a = p; b = p; }                   // zero-width: nothing recorded here
    if (count >= CAP) { swathPos.copyWithin(0, 6); count = CAP - 1; }
    swathPos.set([a.x * 1.004, a.y * 1.004, a.z * 1.004, b.x * 1.004, b.y * 1.004, b.z * 1.004], count * 6);
    count++;
    swathGeo.attributes.position.needsUpdate = true;
    swathGeo.setDrawRange(0, Math.max(0, (count - 1) * 6));
  }

  function updateBeam(ms) {
    const s = selected; if (!s || !s.pos) return;
    const sp = toScene(s.pos);
    const nA = nadir.geometry.attributes.position;
    const pv = { position: s.pos };
    const p = subPoint(pv, ms);
    const g = gstime(new Date(ms));
    const toWorld = (v) => v.clone().applyAxisAngle(new THREE.Vector3(0, 1, 0), g);
    const pw = toWorld(p);
    nA.setXYZ(0, sp.x, sp.y, sp.z); nA.setXYZ(1, pw.x, pw.y, pw.z); nA.needsUpdate = true;
    const bA = beam.geometry.attributes.position;
    if (s.meta.geostationary) {
      // The whole visible disc: every point within ~81 degrees of the sub-point.
      const th = Math.acos(1 / sp.length());
      const u = new THREE.Vector3(0, 1, 0).cross(pw).normalize(), w = new THREE.Vector3().crossVectors(pw, u);
      bA.setXYZ(0, sp.x, sp.y, sp.z);
      for (let k = 0; k <= 64; k++) {
        const a = (k / 64) * Math.PI * 2;
        const d = pw.clone().multiplyScalar(Math.cos(th))
          .addScaledVector(u, Math.sin(th) * Math.cos(a)).addScaledVector(w, Math.sin(th) * Math.sin(a));
        bA.setXYZ(k + 1, d.x, d.y, d.z);
      }
      // Indexed fan: the draw range counts INDICES (64 triangles x 3), not vertices.
      if (!beam.userData.fan) {
        const idx = []; for (let k = 1; k <= 64; k++) idx.push(0, k, k + 1);
        beam.userData.fan = new THREE.BufferAttribute(new Uint16Array(idx), 1);
      }
      if (beam.geometry.index !== beam.userData.fan) beam.geometry.setIndex(beam.userData.fan);
      beam.geometry.setDrawRange(0, 192);
    } else {
      if (!lastPt) return;
      const vel = toScene(s.vel);
      const fw = vel.clone().addScaledVector(pw, -vel.dot(pw)).normalize();
      const right = new THREE.Vector3().crossVectors(fw, pw).normalize();
      const [a, b] = edges(s.meta, pw, right);
      const lit = !s.meta.daylightOnly || sunlit(p, ms);
      beam.visible = lit;
      bA.setXYZ(0, sp.x, sp.y, sp.z); bA.setXYZ(1, a.x, a.y, a.z); bA.setXYZ(2, b.x, b.y, b.z);
      if (beam.geometry.index) beam.geometry.setIndex(null);
      beam.geometry.setDrawRange(0, 3);
    }
    bA.needsUpdate = true;
  }

  // ── camera helpers ──
  let tween = null;
  function flyTo(dir, dist, ms = 1100) {
    const from = camera.position.clone(), to = dir.clone().normalize().multiplyScalar(dist);
    if (reducedMotion) { camera.position.copy(to); controls.update(); return; }
    tween = { from, to, t0: performance.now(), ms };
  }
  function worldOf(lat, lon) {
    return latLon(lat, lon).applyAxisAngle(new THREE.Vector3(0, 1, 0), gstime(new Date(simMs)));
  }
  function centreIndonesia() {
    const d = worldOf(INDONESIA[0], INDONESIA[1]).add(new THREE.Vector3(0, 0.25, 0));
    flyTo(d, NEAR);
  }
  function findHimawari() {
    const h = byId[41836]; if (!h || !h.pos) return;
    const hd = toScene(h.pos).normalize();
    const side = new THREE.Vector3().crossVectors(hd, new THREE.Vector3(0, 1, 0)).normalize();
    flyTo(hd.clone().multiplyScalar(0.55).addScaledVector(side, 1).add(new THREE.Vector3(0, 0.35, 0)), FAR, 1600);
    select(41836);
  }

  // ── picking on the canvas ──
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2();
  let down = null;
  canvas.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
  canvas.addEventListener("pointerup", (e) => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    const r = canvas.getBoundingClientRect();
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(sats.map((s) => s.sprite))[0];
    if (hit) select(hit.object.userData.id);
  });

  // ── loop ──
  let last = performance.now(), lastTick = 0, visible = true;
  function frame(now) {
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    if (playing) simMs += dt * 1000 * speed;

    const g = gstime(new Date(simMs));
    earth.rotation.y = g;
    earthUni.sun.value.copy(sunDir(simMs));

    for (const s of sats) {
      const pv = state(s, simMs);
      if (!pv) { s.sprite.visible = false; continue; }
      s.sprite.visible = true; s.pos = pv.position; s.vel = pv.velocity;
      s.sprite.position.copy(toScene(pv.position));
      if (Math.abs(simMs - s.ringAt) > 45 * 60000) refreshRing(s, simMs);
    }

    if (selected && !selected.meta.geostationary) {
      if (lastSample === null) lastSample = simMs - STEP_S * 1000;
      let n = 0;
      while (lastSample + STEP_S * 1000 <= simMs && n < 400) {
        lastSample += STEP_S * 1000; pushSample(lastSample); n++;
      }
      if (n >= 400) { clearSwath(); lastSample = simMs; }   // a jump, not a stride
    }
    updateBeam(simMs);

    if (tween) {
      const k = Math.min(1, (now - tween.t0) / tween.ms), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
      const a = tween.from.clone().normalize(), b = tween.to.clone().normalize();
      const dist = tween.from.length() + (tween.to.length() - tween.from.length()) * e;
      camera.position.copy(a.lerp(b, e).normalize().multiplyScalar(dist));
      if (k >= 1) tween = null;
    }
    controls.update();
    renderer.render(scene, camera);

    if (now - lastTick > 250) {
      lastTick = now;
      onTick?.({ simMs, speed, playing, selected: selected && readout(selected) });
    }
  }

  function readout(s) {
    if (!s.pos) return null;
    const r = Math.hypot(s.pos.x, s.pos.y, s.pos.z);
    const v = Math.hypot(s.vel.x, s.vel.y, s.vel.z);
    const p = subPoint({ position: s.pos }, simMs);
    const lat = THREE.MathUtils.radToDeg(Math.asin(p.y));
    const lon = THREE.MathUtils.radToDeg(Math.atan2(-p.z, p.x));
    const d = new Date(simMs);
    const lst = ((d.getUTCHours() + d.getUTCMinutes() / 60 + lon / 15) % 24 + 24) % 24;
    return { id: s.id, altKm: r - R, speedKms: v, periodMin: s.periodMin, lat, lon, lst,
      lit: sunlit(p, simMs), imaging: !s.meta.daylightOnly || sunlit(p, simMs) };
  }

  function resize() {
    const w = host.clientWidth, h = host.clientHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / h; camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(host);
  resize();

  // Stop drawing when nobody can see it: off-screen, or in a background tab.
  new IntersectionObserver((es) => { visible = es[0].isIntersecting; run(); }, { threshold: 0.01 }).observe(host);
  document.addEventListener("visibilitychange", run);
  function run() {
    const go = visible && !document.hidden;
    renderer.setAnimationLoop(go ? frame : null);
    if (go) last = performance.now();
  }

  // Start aimed at Indonesia, with Sentinel-2B selected: the strip it paints is the
  // lesson, and a camera over the reader's own country is the fastest way in.
  camera.position.copy(worldOf(INDONESIA[0], INDONESIA[1]).add(new THREE.Vector3(0, 0.25, 0)).normalize().multiplyScalar(NEAR));
  controls.update();
  select(42063);
  run();

  return {
    select,
    setSpeed(x) { speed = x; },
    play(on) { playing = on; },
    now() { simMs = Date.now(); clearSwath(); },
    clear: clearSwath,
    centreIndonesia,
    findHimawari,
    back() { centreIndonesia(); },
    get simMs() { return simMs; },
  };
}
