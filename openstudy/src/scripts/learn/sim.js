// The simulation on /learn/orbits/: real satellites, real orbits, the real sun, and a pin
// the reader can put anywhere on Earth.
//
// THE FRAME IS INERTIAL, ON PURPOSE. Orbits are rings fixed against the stars and the
// Earth turns underneath them -- the idea the lesson exists to show. Scene units are
// Earth radii; ECI and Earth-fixed vectors map in as (x, z, -y), which keeps handedness,
// so an Earth group rotated about +y by Greenwich sidereal time turns Earth-fixed into
// inertial exactly.
//
// Drawn true rather than simple, because simple-but-wrong is this page's likeliest
// failure:
//   - Sentinel-1 looks SIDEWAYS: its strip runs 350-600 km to the right of its path.
//   - Cameras that need sunlight stop painting on the night side.
//   - Himawari is ~42,000 km from Earth's centre; the far view pulls back to show it.
//   - The ride-along model is enlarged thousands of times and its shape simplified;
//     the page says so while it is on screen.

import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { twoline2satrec, propagate, gstime, eciToEcf, ecfToLookAngles } from "satellite.js";
import { sunEci } from "./sun.js";
import { SATELLITES, FAMILIES } from "../../data/satellites.js";

const R = 6371;
const UP = new THREE.Vector3(0, 1, 0);
const DEG = Math.PI / 180;
const VIEWS = { wide: 5.4, earth: 1.9, far: 22 };
export const MODEL_SCALE = 7000;               // how much the ride-along model is enlarged

const toScene = (v) => new THREE.Vector3(v.x / R, v.z / R, -v.y / R);
export function latLonVec(lat, lon, r = 1) {
  const a = lat * DEG, b = lon * DEG;
  return new THREE.Vector3(r * Math.cos(a) * Math.cos(b), r * Math.sin(a), -r * Math.cos(a) * Math.sin(b));
}
function vecLatLon(v) {
  const n = v.clone().normalize();
  return [Math.asin(n.y) / DEG, Math.atan2(-n.z, n.x) / DEG];
}
function sunDir(ms) { const s = sunEci(ms); return new THREE.Vector3(s.x, s.z, -s.y).normalize(); }
const gst = (ms) => gstime(new Date(ms));

// Deterministic, so the starfield is the same on every visit and every screenshot.
function rng(seed) {
  return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function glowTexture(hex, core = 0.16) {
  const c = document.createElement("canvas"); c.width = c.height = 64;
  const g = c.getContext("2d"), grd = g.createRadialGradient(32, 32, 0, 32, 32, 32);
  grd.addColorStop(0, "rgba(255,255,255,1)"); grd.addColorStop(core, hex);
  grd.addColorStop(0.42, hex + "55"); grd.addColorStop(1, hex + "00");
  g.fillStyle = grd; g.fillRect(0, 0, 64, 64);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

const EARTH_VS = `varying vec2 vUv; varying vec3 vN; varying vec3 vP;
  void main(){ vUv = uv; vN = normalize(mat3(modelMatrix) * normal);
    vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;
// Sampled raw, written raw: the photograph reaches the screen as encoded. City lights are
// lifted and warmed -- Black Marble is radiance, and a straight copy hides most towns.
const EARTH_FS = `uniform sampler2D dayTex; uniform sampler2D nightTex; uniform vec3 sun;
  varying vec2 vUv; varying vec3 vN; varying vec3 vP;
  void main(){
    vec3 n = normalize(vN); float d = dot(n, sun);
    float dayMix = smoothstep(-0.08, 0.14, d);
    vec3 day = texture2D(dayTex, vUv).rgb * (0.14 + 0.95 * max(d, 0.0));
    vec3 nt = texture2D(nightTex, vUv).rgb; float lum = dot(nt, vec3(0.299, 0.587, 0.114));
    vec3 lights = vec3(1.0, 0.80, 0.52) * smoothstep(0.10, 0.55, lum) * 1.35 + nt * 0.08;
    vec3 col = mix(lights, day, dayMix);
    vec3 v = normalize(cameraPosition - vP); float rim = pow(1.0 - max(dot(v, n), 0.0), 2.6);
    col += vec3(0.30, 0.58, 0.95) * rim * (0.06 + 0.75 * smoothstep(-0.2, 0.3, d));
    gl_FragColor = vec4(col, 1.0); }`;
// The blue edge of the atmosphere, brighter on the sunlit side, as it is from orbit.
const HALO_VS = `varying vec3 vNV; varying vec3 vNW;
  void main(){ vNV = normalize(normalMatrix * normal); vNW = normalize(mat3(modelMatrix) * normal);
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const HALO_FS = `uniform vec3 sun; varying vec3 vNV; varying vec3 vNW;
  void main(){ float i = pow(max(0.0, 0.70 - dot(vNV, vec3(0.0, 0.0, 1.0))), 3.2);
    float lit = smoothstep(-0.35, 0.45, dot(vNW, sun));
    vec3 c = mix(vec3(0.08, 0.14, 0.30), vec3(0.36, 0.66, 1.0), lit);
    gl_FragColor = vec4(c * i * (0.25 + 1.35 * lit), 1.0); }`;

// ── a strip of ground, painted sample by sample ─────────────────────────────────────
class Ribbon {
  constructor(parent, color, cap, opacity) {
    this.cap = cap; this.count = 0;
    this.pos = new Float32Array(cap * 6);
    this.geo = new THREE.BufferGeometry();
    this.attr = new THREE.BufferAttribute(this.pos, 3); this.attr.setUsage(THREE.DynamicDrawUsage);
    this.geo.setAttribute("position", this.attr);
    const idx = new Uint32Array((cap - 1) * 6);
    for (let i = 0; i < cap - 1; i++) { const a = i * 2; idx.set([a, a + 1, a + 2, a + 1, a + 3, a + 2], i * 6); }
    this.geo.setIndex(new THREE.BufferAttribute(idx, 1));
    this.geo.setDrawRange(0, 0);
    this.mesh = new THREE.Mesh(this.geo, new THREE.MeshBasicMaterial({ color, transparent: true, opacity,
      side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = 2;
    parent.add(this.mesh);
  }
  push(a, b, rolling) {
    if (this.count >= this.cap) {
      if (!rolling) return;
      this.pos.copyWithin(0, 6); this.count = this.cap - 1;
      this.attr.clearUpdateRanges();                 // a shift touches everything
    }
    const k = 1.004, o = this.count * 6;
    this.pos[o] = a.x * k; this.pos[o + 1] = a.y * k; this.pos[o + 2] = a.z * k;
    this.pos[o + 3] = b.x * k; this.pos[o + 4] = b.y * k; this.pos[o + 5] = b.z * k;
    if (this.count < this.cap - 1 || !rolling) this.attr.addUpdateRange(o, 6);
    this.count++;
    this.attr.needsUpdate = true;
    this.geo.setDrawRange(0, Math.max(0, (this.count - 1) * 6));
  }
  clear() { this.count = 0; this.geo.setDrawRange(0, 0); }
  dispose() { this.mesh.parent?.remove(this.mesh); this.geo.dispose(); this.mesh.material.dispose(); }
}

// ── the ride-along model: a generic stand-in per kind, in metres, then enlarged ──────
function panelTexture() {
  const c = document.createElement("canvas"); c.width = 256; c.height = 64;
  const g = c.getContext("2d"); g.fillStyle = "#23488f"; g.fillRect(0, 0, 256, 64);
  g.strokeStyle = "#5b86d0"; g.lineWidth = 2;
  for (let x = 0; x <= 256; x += 16) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, 64); g.stroke(); }
  for (let y = 0; y <= 64; y += 16) { g.beginPath(); g.moveTo(0, y); g.lineTo(256, y); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}
function buildModel(kind) {
  const g = new THREE.Group();
  const foil = new THREE.MeshStandardMaterial({ color: 0xc8a24a, metalness: 0.75, roughness: 0.32 });
  const white = new THREE.MeshStandardMaterial({ color: 0xd6d9dc, metalness: 0.2, roughness: 0.6 });
  const dark = new THREE.MeshStandardMaterial({ color: 0x1b1f24, metalness: 0.4, roughness: 0.5 });
  const cells = new THREE.MeshStandardMaterial({ map: panelTexture(), metalness: 0.35, roughness: 0.45, side: THREE.DoubleSide });
  const box = (w, h, d, m) => new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
  // Axes: +x along the direction of travel, +y away from Earth, +z to the right.
  const body = box(3.4, 1.8, 2.2, foil); g.add(body);
  const lens = box(0.8, 0.3, 0.8, dark); lens.position.set(0.6, -1.05, 0); g.add(lens);
  const wing = (len, side) => {
    const panel = new THREE.Mesh(new THREE.PlaneGeometry(2.0, len), cells);
    panel.rotation.x = Math.PI / 2; panel.position.set(0, 0.3, side * (1.2 + len / 2));
    const arm = box(0.12, 0.12, 0.6, white); arm.position.set(0, 0.3, side * 1.3);
    return [panel, arm];
  };
  if (kind === "radar") {
    // Sentinel-1's antenna is the point: 12.3 m long, along the direction of travel,
    // tilted to look down and to the right.
    const ant = box(12.3, 0.84, 0.18, white); ant.position.set(0, -0.3, 1.35); ant.rotation.x = 0.55; g.add(ant);   // face turned down and right
    wing(5, -1).forEach((m) => g.add(m));
  } else if (kind === "geo") {
    wing(8, -1).forEach((m) => g.add(m));
    const dish = new THREE.Mesh(new THREE.CylinderGeometry(0.9, 0.9, 0.12, 24), white);
    dish.position.set(0, -1.1, 0); g.add(dish);
  } else {
    wing(7, -1).forEach((m) => g.add(m));
  }
  g.scale.setScalar(MODEL_SCALE / 1000 / R);          // metres -> km -> Earth radii, enlarged
  return g;
}
const modelKind = (meta) => (meta.family === "radar" ? "radar" : meta.geostationary ? "geo" : "optical");

// ─────────────────────────────────────────────────────────────────────────────────────
export function createSim(host, opts) {
  const { orbits, textures, labels, reducedMotion, onTick, onSelect, onPin, onLook, onLost, onZoomHint } = opts;

  const canvas = document.createElement("canvas");
  canvas.className = "sim-canvas";
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", "A turning Earth with thirteen real satellites on their orbits, and a pin marking a place on the ground.");
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: false, powerPreference: "high-performance" });
  } catch (e) {
    // three.js needs WebGL 2 (since r163). WebGL 1 present means an old browser; neither
    // means WebGL is off -- graphics acceleration disabled, or Chrome blocking it after a
    // GPU crash. The fixes differ, so the page is told which.
    let webgl1 = false;
    try { const c = document.createElement("canvas"); webgl1 = !!(c.getContext("webgl") || c.getContext("experimental-webgl")); } catch (_) {}
    return { failed: true, webgl1, message: String((e && e.message) || e) };
  }
  host.prepend(canvas);
  canvas.addEventListener("webglcontextlost", (e) => { e.preventDefault(); onLost?.(true); });
  canvas.addEventListener("webglcontextrestored", () => onLost?.(false));
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.setClearColor(0x030507, 1);
  renderer.outputColorSpace = THREE.SRGBColorSpace;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, 1, 0.001, 300);
  const controls = new OrbitControls(camera, canvas);
  Object.assign(controls, { enableDamping: true, dampingFactor: 0.08, enablePan: false, enableZoom: false,
    rotateSpeed: 0.5, minDistance: 1.08, maxDistance: 34 });
  controls.touches = { ONE: -1, TWO: THREE.TOUCH.DOLLY_ROTATE };

  // stars: many faint, a few bright
  for (const [n, size, op, seed] of [[3200, 1.0, 0.45, 7], [260, 2.0, 0.8, 11]]) {
    const r = rng(seed), p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const u = r() * 2 - 1, th = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
      p.set([120 * s * Math.cos(th), 120 * u, 120 * s * Math.sin(th)], i * 3);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xc8d6e0, size, sizeAttenuation: false,
      transparent: true, opacity: op, depthWrite: false })));
  }

  // Earth, with sharper textures fetched only once the reader comes close
  const loader = new THREE.TextureLoader();
  const raw = (url) => { const t = loader.load(url); t.colorSpace = THREE.NoColorSpace;
    t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); return t; };
  const earthUni = { dayTex: { value: raw(textures.day) }, nightTex: { value: raw(textures.night) },
    sun: { value: new THREE.Vector3(1, 0, 0) } };
  const haloUni = { sun: earthUni.sun };
  const earth = new THREE.Group(); scene.add(earth);
  const globe = new THREE.Mesh(new THREE.SphereGeometry(1, 160, 80),
    new THREE.ShaderMaterial({ uniforms: earthUni, vertexShader: EARTH_VS, fragmentShader: EARTH_FS }));
  earth.add(globe);
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(1.07, 96, 48), new THREE.ShaderMaterial({
    uniforms: haloUni, vertexShader: HALO_VS, fragmentShader: HALO_FS, side: THREE.BackSide,
    blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })));
  let sharp = false;
  function sharpen() {
    if (sharp || !textures.day4k) return; sharp = true;
    loader.load(textures.day4k, (t) => { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 8; earthUni.dayTex.value = t; });
    loader.load(textures.night4k, (t) => { t.colorSpace = THREE.NoColorSpace; t.anisotropy = 8; earthUni.nightTex.value = t; });
  }

  // lights, for the ride-along model only (the Earth shades itself)
  const sunLight = new THREE.DirectionalLight(0xffffff, 2.4); scene.add(sunLight);
  scene.add(new THREE.AmbientLight(0x8899aa, 0.35));
  // A soft fill carried with the camera. Over the night side the sun lights only the far
  // face of the model and the reader sees a black shape; the model is an admitted
  // stand-in, so making its shape readable is fair where darkening the real Earth is not.
  const fill = new THREE.PointLight(0xc8d8e8, 1.6, 0, 0);
  camera.add(fill); scene.add(camera);

  // ── the pin ──
  let pin = { lat: -6.2, lon: 106.85, name: "Jakarta" };
  const pinGroup = new THREE.Group(); earth.add(pinGroup);
  const pinDot = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture("#FFC857", 0.3), depthWrite: false, transparent: true }));
  pinDot.scale.setScalar(0.05); pinGroup.add(pinDot);
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.018, 0.024, 48), new THREE.MeshBasicMaterial({ color: 0xffc857,
    transparent: true, opacity: 0.9, side: THREE.DoubleSide, depthWrite: false }));
  pinGroup.add(ring);
  function placePin() {
    const p = latLonVec(pin.lat, pin.lon, 1.003);
    pinDot.position.copy(p); ring.position.copy(p);
    // lookAt() works in WORLD space and the ring lives on the turning Earth, so orient it
    // in the Earth's own frame: the ring's +z onto the local vertical.
    ring.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), p.clone().normalize());
  }
  placePin();
  const upLines = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({
    vertexColors: true, transparent: true, opacity: 0.55, depthWrite: false }));
  upLines.geometry.setAttribute("position", new THREE.BufferAttribute(new Float32Array(26 * 6), 3));
  upLines.geometry.setAttribute("color", new THREE.BufferAttribute(new Float32Array(26 * 6), 3));
  upLines.frustumCulled = false; scene.add(upLines);

  // ── satellites ──
  const sats = orbits.sats.filter((s) => SATELLITES[s.id]).map((s) => {
    const meta = SATELLITES[s.id], fam = FAMILIES[meta.family];
    const rec = twoline2satrec(s.tle1, s.tle2);
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTexture(fam.color), depthWrite: false, transparent: true }));
    sprite.userData.id = s.id; scene.add(sprite);
    const ringGeo = new THREE.BufferGeometry();
    ringGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(241 * 3), 3));
    const orbit = new THREE.Line(ringGeo, new THREE.LineBasicMaterial({ color: fam.color, transparent: true, opacity: 0.22, depthWrite: false }));
    scene.add(orbit);
    const label = document.createElement("button");
    label.type = "button"; label.className = "sim-label"; label.dataset.id = s.id;
    label.style.setProperty("--c", fam.color); label.textContent = meta.name;
    label.addEventListener("click", () => select(s.id));
    labels?.append(label);
    return { id: s.id, meta, fam, rec, sprite, orbit, label, ringAt: -Infinity, color: new THREE.Color(fam.color),
      periodMin: (2 * Math.PI) / rec.no, pos: null, vel: null, prevPt: null, ahead: null, ribbon: null, lastSample: null };
  });
  const byId = Object.fromEntries(sats.map((s) => [s.id, s]));
  // Which satellites the reader has chosen to see. A hidden one is not merely invisible:
  // it is not propagated, painted, counted, pointed at, plotted or clickable.
  let shown = new Set(sats.map((s) => s.id));
  const isShown = (s) => shown.has(s.id);
  const pinLabel = document.createElement("span"); pinLabel.className = "sim-label pin"; labels?.append(pinLabel);
  // The distance from the pin to the selected satellite, on the line between them.
  const distLabel = document.createElement("span"); distLabel.className = "sim-label dist"; labels?.append(distLabel);
  const selLine = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineDashedMaterial({ color: 0xffc857,
    dashSize: 0.02, gapSize: 0.014, transparent: true, opacity: 0.95, depthWrite: false }));
  selLine.geometry.setAttribute("position", new THREE.BufferAttribute(new Float32Array(6), 3));
  selLine.frustumCulled = false; selLine.visible = false; scene.add(selLine);

  // beam and nadir line for the selected satellite
  const beamGeo = new THREE.BufferGeometry();
  beamGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(66 * 3), 3));
  const beam = new THREE.Mesh(beamGeo, new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.12,
    side: THREE.DoubleSide, depthWrite: false }));
  beam.frustumCulled = false; scene.add(beam);
  const fan = (() => { const i = []; for (let k = 1; k <= 64; k++) i.push(0, k, k + 1); return new THREE.BufferAttribute(new Uint16Array(i), 1); })();
  const nadir = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xe8efec, transparent: true, opacity: 0.35 }));
  nadir.geometry.setAttribute("position", new THREE.BufferAttribute(new Float32Array(6), 3));
  nadir.frustumCulled = false; scene.add(nadir);

  // ── state ──
  let simMs = Date.now(), speed = reducedMotion ? 1 : 60, playing = !reducedMotion;
  let selected = null, mode = "free", stripOf = null, coverage = null, model = null, modelFor = null;
  const looks = {};                                   // live counts during coverage

  const state = (s, ms) => { const pv = propagate(s.rec, new Date(ms)); return pv && pv.position && typeof pv.position !== "boolean" ? pv : null; };
  const subPoint = (pos, ms) => { const f = eciToEcf(pos, gst(ms)); return new THREE.Vector3(f.x, f.z, -f.y).normalize(); };
  const toWorld = (v, ms) => v.clone().applyAxisAngle(UP, gst(ms));
  const rot = (p, axis, ang) => p.clone().multiplyScalar(Math.cos(ang)).addScaledVector(axis, Math.sin(ang)).normalize();
  function edges(meta, p, right) {
    if (meta.offset) return [rot(p, right, meta.offset[0] / R), rot(p, right, meta.offset[1] / R)];
    const h = meta.swath / 2 / R; return [rot(p, right, -h), rot(p, right, h)];
  }
  const sunlit = (p, ms) => toWorld(p, ms).dot(sunDir(ms)) > 0;
  function refreshRing(s, ms) {
    const a = s.orbit.geometry.attributes.position;
    for (let k = 0; k <= 240; k++) { const pv = state(s, ms + (k / 240) * s.periodMin * 60000); if (pv) { const v = toScene(pv.position); a.setXYZ(k, v.x, v.y, v.z); } }
    a.needsUpdate = true; s.orbit.geometry.computeBoundingSphere(); s.ringAt = ms;
  }

  // One sample of a satellite's ground strip: paint it (if it has a ribbon) and check
  // whether the pin just went abeam inside the strip (if coverage is counting).
  function sample(s, ms, rolling) {
    const pv = state(s, ms); if (!pv) return;
    const p = subPoint(pv.position, ms);
    if (!s.prevPt) { s.prevPt = p; return; }
    const f = p.clone().sub(s.prevPt); f.addScaledVector(p, -f.dot(p)).normalize();
    const right = new THREE.Vector3().crossVectors(f, p).normalize();
    s.prevPt = p;
    const lit = !s.meta.daylightOnly || sunlit(p, ms);
    if (s.ribbon) {
      let [a, b] = edges(s.meta, p, right);
      if (!lit) { a = p; b = p; }
      s.ribbon.push(a, b, rolling);
    }
    if (coverage) {
      const J = latLonVec(pin.lat, pin.lon);
      const ahead = J.dot(f) > 0;
      if (s.ahead === true && !ahead && J.dot(p) > 0.75) {
        const km = Math.asin(Math.max(-1, Math.min(1, J.dot(right)))) * R;
        const inStrip = s.meta.offset ? km >= s.meta.offset[0] && km <= s.meta.offset[1] : Math.abs(km) <= s.meta.swath / 2;
        if (inStrip && (!s.meta.daylightOnly || sunlit(J, ms))) {
          looks[s.id] = (looks[s.id] || 0) + 1;
          pulse = 1; onLook?.({ id: s.id, ms, count: looks[s.id] });
        }
      }
      s.ahead = ahead;
    }
  }

  function select(id) {
    selected = byId[id] ?? null;
    for (const s of sats) {
      const on = s === selected;
      s.orbit.material.opacity = on ? 0.8 : coverage ? 0.1 : 0.22;
      s.sprite.scale.setScalar((s.meta.geostationary ? 0.2 : 0.06) * (on ? 1.8 : 1));
      s.label.classList.toggle("on", on);
    }
    if (selected) { beam.material.color.set(selected.fam.color); }
    beam.visible = nadir.visible = !!selected && mode !== "ride";
    if (!coverage) showStrip(selected && !selected.meta.geostationary ? selected.id : null);
    onSelect?.(selected ? selected.id : null);
  }

  function showStrip(id) {
    if (stripOf && stripOf !== id && !coverage) { byId[stripOf]?.ribbon?.dispose(); if (byId[stripOf]) byId[stripOf].ribbon = null; }
    stripOf = id;
    const s = byId[id];
    if (s && !s.ribbon) { s.ribbon = new Ribbon(earth, s.fam.color, 6000, 0.42); s.prevPt = null; s.lastSample = null; }
  }

  // Coverage: paint strips for a set of satellites and count every time the pin falls
  // inside one. Counting runs for all low satellites; painting only for `paint`, because
  // the wide imagers cover everything and would wash the globe out.
  function setCoverage(paint) {
    for (const s of sats) { s.ribbon?.dispose(); s.ribbon = null; s.prevPt = null; s.ahead = null; s.lastSample = null; }
    for (const k in looks) delete looks[k];
    stripOf = null;
    if (!paint) { coverage = null; select(selected?.id); return; }
    coverage = { startMs: simMs, paint: new Set(paint) };
    for (const s of sats) if (coverage.paint.has(s.id) && s.meta.swath) s.ribbon = new Ribbon(earth, s.fam.color, 16000, 0.2);
    select(selected?.id);
  }

  // ── camera ──
  let tween = null;
  const ridePrev = { pos: null, up: null };
  function flyTo(dir, dist, ms = 1300, target = new THREE.Vector3()) {
    const to = dir.clone().normalize().multiplyScalar(dist).add(target);
    if (reducedMotion) { camera.position.copy(to); controls.target.copy(target); controls.update(); return; }
    tween = { from: camera.position.clone(), to, fromT: controls.target.clone(), toT: target.clone(), t0: performance.now(), ms };
  }
  function pinWorld() { return toWorld(latLonVec(pin.lat, pin.lon), simMs); }
  // A mode can be entered before the first frame has placed anything (a ?mode= link).
  function ensurePos(s) {
    if (s && !s.pos) { const pv = state(s, simMs); if (pv) { s.pos = pv.position; s.vel = pv.velocity; } }
    return s && s.pos;
  }
  // Portrait screens have a narrow horizontal field of view; back off so the rings fit.
  const fit = () => Math.max(1, 0.95 / camera.aspect);
  function view(name) {
    if (mode === "ride") exitRide();
    if (name === "far") {
      const h = byId[41836]; const hd = ensurePos(h) ? toScene(h.pos).normalize() : pinWorld();
      const side = new THREE.Vector3().crossVectors(hd, UP).normalize();
      flyTo(hd.clone().multiplyScalar(0.55).addScaledVector(side, 1).add(new THREE.Vector3(0, 0.35, 0)), VIEWS.far * fit(), 1700);
      return;
    }
    const d = pinWorld().add(new THREE.Vector3(0, name === "earth" ? 0.12 : 0.28, 0));
    if (name === "earth") sharpen();
    flyTo(d, (VIEWS[name] ?? VIEWS.wide) * (name === "earth" ? 1 : fit()));
  }
  function ride(id) {
    const s = byId[id]; if (!ensurePos(s)) return;
    // OrbitControls clamps the camera to [minDistance, maxDistance] from its target on
    // every update. At the globe's 1.08 it shoved the camera 6,900 km off the satellite
    // it was meant to hug, so riding needs its own limits.
    controls.minDistance = 0.004; controls.maxDistance = 0.6;
    select(id); mode = "ride"; beam.visible = nadir.visible = false; sharpen();
    if (modelFor !== id) { if (model) scene.remove(model); model = buildModel(modelKind(s.meta)); modelFor = id; scene.add(model); }
    model.visible = true; s.sprite.visible = false;
    const p = toScene(s.pos), up = p.clone().normalize();
    const fwd = toScene(s.vel).addScaledVector(up, -toScene(s.vel).dot(up)).normalize();
    const side = new THREE.Vector3().crossVectors(fwd, up);
    const offset = fwd.clone().multiplyScalar(-0.03).addScaledVector(up, 0.012).addScaledVector(side, 0.02);
    ridePrev.pos = p.clone(); ridePrev.up = up.clone();
    flyTo(offset, offset.length(), 1600, p);
  }
  function exitRide() {
    mode = "free"; if (model) model.visible = false;
    controls.minDistance = 1.08; controls.maxDistance = 34;
    if (selected) selected.sprite.visible = true;
    beam.visible = nadir.visible = !!selected;
  }
  function zoomBy(f) {
    const off = camera.position.clone().sub(controls.target);
    const min = controls.minDistance, max = controls.maxDistance;
    const d = THREE.MathUtils.clamp(off.length() * f, min, max);
    camera.position.copy(controls.target).add(off.setLength(d));
    if (mode !== "ride" && d < 2.2) sharpen();
  }
  // Scrolling belongs to the page; zooming needs a pinch (which browsers report as a
  // wheel with ctrlKey) or a held modifier, unless the sim is full-screen.
  let hintAt = 0;
  canvas.addEventListener("wheel", (e) => {
    const full = document.fullscreenElement && document.fullscreenElement.contains(canvas);
    if (e.ctrlKey || e.metaKey || full) {
      e.preventDefault(); zoomBy(Math.exp(e.deltaY * (e.ctrlKey ? 0.01 : 0.0015)));
    } else if (performance.now() - hintAt > 2500) { hintAt = performance.now(); onZoomHint?.(); }
  }, { passive: false });

  // ── picking: satellites select, the Earth moves the pin ──
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); let down = null;
  canvas.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
  canvas.addEventListener("pointerup", (e) => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    const r = canvas.getBoundingClientRect();
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = ray.intersectObjects(sats.filter(isShown).map((s) => s.sprite))[0];
    if (hit) { select(hit.object.userData.id); return; }
    const g = ray.intersectObject(globe)[0];
    if (g) {
      const local = earth.worldToLocal(g.point.clone());
      const [lat, lon] = vecLatLon(local);
      setPin(lat, lon, null);
      onPin?.({ lat, lon });
    }
  });
  function setShown(ids) {
    shown = new Set(ids);
    for (const s of sats) {
      const on = shown.has(s.id);
      s.orbit.visible = on;
      if (!on) { s.sprite.visible = false; s.label.classList.add("hid"); s.ahead = null; s.prevPt = null; s.lastSample = null; }
    }
    if (selected && !shown.has(selected.id)) { if (mode === "ride") exitRide(); select(null); }
  }
  function setPin(lat, lon, name) {
    pin = { lat, lon, name }; placePin();
    if (coverage) setCoverage([...coverage.paint]);
  }

  // ── labels ──
  const proj = new THREE.Vector3();
  function occluded(p) {
    // Is p hidden behind the Earth from the camera?
    const c = camera.position, d = p.clone().sub(c), L = d.length(); d.divideScalar(L);
    const t = -c.dot(d); if (t < 0 || t > L) return false;
    return c.clone().addScaledVector(d, t).lengthSq() < 0.998;
  }
  // Labels are laid out in priority order -- the pin, then the selected satellite, then
  // the rest -- and a label that would overlap one already placed is hidden rather than
  // piled on top. Widths are measured once per text, not every frame.
  let avoid = [], avoidAt = 0;
  function layoutLabels(items, w, h) {
    items.sort((a, b) => b.pri - a.pri);
    if (performance.now() - avoidAt > 500) {          // overlays move rarely; measure twice a second
      avoidAt = performance.now();
      const hr = host.getBoundingClientRect();
      avoid = (opts.avoid ?? []).filter((e) => e && !e.hidden && e.offsetParent !== null).map((e) => {
        const r = e.getBoundingClientRect(); return { x: r.left - hr.left, y: r.top - hr.top, w: r.width, h: r.height };
      });
    }
    const rects = avoid.slice();
    for (const it of items) {
      proj.copy(it.p).project(camera);
      let hide = proj.z > 1 || Math.abs(proj.x) > 1.05 || Math.abs(proj.y) > 1.05 || occluded(it.p);
      const x = ((proj.x + 1) / 2) * w + 10, y = ((1 - proj.y) / 2) * h - 10;
      if (!it.el._w || it.el._t !== it.el.textContent) { it.el._w = it.el.offsetWidth || 90; it.el._t = it.el.textContent; }
      const bw = it.el._w + 4, bh = 22;
      if (!hide) for (const r of rects) if (x < r.x + r.w && x + bw > r.x && y < r.y + r.h && y + bh > r.y) { hide = true; break; }
      it.el.classList.toggle("hid", hide);
      if (!hide) { it.el.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px)`; rects.push({ x, y, w: bw, h: bh }); }
    }
  }

  // ── loop ──
  let last = performance.now(), lastTick = 0, visible = true, pulse = 0;
  const tmp = new THREE.Vector3();
  function frame(now) {
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    if (playing) simMs += dt * 1000 * speed;
    const g = gst(simMs);
    earth.rotation.y = g;
    const sd = sunDir(simMs); earthUni.sun.value.copy(sd); sunLight.position.copy(sd).multiplyScalar(10);

    for (const s of sats) {
      if (!isShown(s)) continue;
      const pv = state(s, simMs);
      if (!pv) { s.sprite.visible = false; continue; }
      s.pos = pv.position; s.vel = pv.velocity;
      s.sprite.position.copy(toScene(pv.position)); s.sprite.visible = !(mode === "ride" && s === selected);
      // A plane precesses about a degree a day; at time-lapse speeds refreshing every 40
      // simulated minutes would recompute each ring a dozen times a second for nothing.
      if (Math.abs(simMs - s.ringAt) > Math.max(40 * 60000, speed * 2000)) refreshRing(s, simMs);
      // strips and coverage: fixed simulated-time steps, independent of frame rate
      const painting = s.ribbon && (coverage || s.id === stripOf);
      if ((painting || coverage) && s.meta.swath) {
        const step = (coverage ? 90 : 20) * 1000;
        if (s.lastSample === null) s.lastSample = simMs - step;
        let n = 0;
        while (s.lastSample + step <= simMs && n < 300) { s.lastSample += step; sample(s, s.lastSample, !coverage); n++; }
        if (n >= 300) { s.lastSample = simMs; s.prevPt = null; if (!coverage) s.ribbon?.clear(); }
      }
    }

    // lines from the pin to everything above its horizon
    const pw = toWorld(latLonVec(pin.lat, pin.lon, 1.003), simMs), pn = pw.clone().normalize();
    const la = upLines.geometry.attributes.position, lc = upLines.geometry.attributes.color;
    let nUp = 0;
    for (const s of sats) {
      if (!s.pos || !isShown(s)) continue;
      const sp = s.sprite.position;
      if (tmp.copy(sp).sub(pw).dot(pn) > 0) {
        la.setXYZ(nUp * 2, pw.x, pw.y, pw.z); la.setXYZ(nUp * 2 + 1, sp.x, sp.y, sp.z);
        lc.setXYZ(nUp * 2, s.color.r * 0.5, s.color.g * 0.5, s.color.b * 0.5); lc.setXYZ(nUp * 2 + 1, s.color.r, s.color.g, s.color.b);
        nUp++;
      }
    }
    upLines.geometry.setDrawRange(0, nUp * 2); la.needsUpdate = true; lc.needsUpdate = true;
    pulse = Math.max(0, pulse - dt * 1.4);
    ring.scale.setScalar(1 + pulse * 2.5 + 0.12 * Math.sin(now / 420));
    ring.material.opacity = 0.55 + 0.4 * pulse;

    updateBeam();
    if (mode === "ride") updateRide();

    if (tween) {
      const k = Math.min(1, (now - tween.t0) / tween.ms), e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
      const a = tween.from.clone().sub(tween.fromT), b = tween.to.clone().sub(tween.toT);
      const t = tween.fromT.clone().lerp(tween.toT, e);
      const dir = a.clone().normalize().lerp(b.clone().normalize(), e).normalize();
      const dist = a.length() + (b.length() - a.length()) * e;
      controls.target.copy(t); camera.position.copy(t).addScaledVector(dir, dist);
      if (k >= 1) tween = null;
    }
    controls.update();
    renderer.render(scene, camera);

    const w = host.clientWidth, h = host.clientHeight;
    const pinText = pin.name || `${Math.abs(pin.lat).toFixed(1)}° ${pin.lat < 0 ? "S" : "N"}, ${Math.abs(pin.lon).toFixed(1)}° ${pin.lon < 0 ? "W" : "E"}`;
    if (pinLabel.textContent !== pinText) pinLabel.textContent = pinText;
    const items = [{ el: pinLabel, p: pw, pri: 3 }];
    // Selected satellite above the pin's horizon: a dashed line and its distance.
    const sl = selected && isShown(selected) && selected.pos && mode !== "ride" ? selected.sprite.position : null;
    const up = sl && tmp.copy(sl).sub(pw).dot(pn) > 0;
    selLine.visible = !!up;
    if (up) {
      const a = selLine.geometry.attributes.position; a.setXYZ(0, pw.x, pw.y, pw.z); a.setXYZ(1, sl.x, sl.y, sl.z);
      a.needsUpdate = true; selLine.computeLineDistances();
      const km = sl.distanceTo(pw) * R;
      const txt = `${(Math.round(km / 10) * 10).toLocaleString("en-GB")} km`;
      if (distLabel.textContent !== txt) distLabel.textContent = txt;
      items.push({ el: distLabel, p: pw.clone().lerp(sl, 0.5), pri: 2.5 });
    } else distLabel.classList.add("hid");
    for (const s of sats) if (s.pos && s.sprite.visible) items.push({ el: s.label, p: s.sprite.position, pri: s === selected ? 2 : 1 });
      else s.label.classList.add("hid");
    layoutLabels(items, w, h);

    if (now - lastTick > 250) { lastTick = now; onTick?.(snapshot()); }
  }

  function updateBeam() {
    const s = selected; if (!s || !s.pos || mode === "ride") return;
    const sp = toScene(s.pos), p = subPoint(s.pos, simMs), pw = toWorld(p, simMs);
    const nA = nadir.geometry.attributes.position; nA.setXYZ(0, sp.x, sp.y, sp.z); nA.setXYZ(1, pw.x, pw.y, pw.z); nA.needsUpdate = true;
    const bA = beam.geometry.attributes.position;
    if (s.meta.geostationary) {
      const th = Math.acos(1 / sp.length());
      const u = UP.clone().cross(pw).normalize(), w2 = new THREE.Vector3().crossVectors(pw, u);
      bA.setXYZ(0, sp.x, sp.y, sp.z);
      for (let k = 0; k <= 64; k++) {
        const a = (k / 64) * Math.PI * 2;
        const d = pw.clone().multiplyScalar(Math.cos(th)).addScaledVector(u, Math.sin(th) * Math.cos(a)).addScaledVector(w2, Math.sin(th) * Math.sin(a));
        bA.setXYZ(k + 1, d.x, d.y, d.z);
      }
      if (beam.geometry.index !== fan) beam.geometry.setIndex(fan);
      beam.geometry.setDrawRange(0, 192); beam.visible = true;
    } else {
      const vel = toScene(s.vel), fw = vel.clone().addScaledVector(pw, -vel.dot(pw)).normalize();
      const right = new THREE.Vector3().crossVectors(fw, pw).normalize(), [a, b] = edges(s.meta, pw, right);
      beam.visible = !s.meta.daylightOnly || sunlit(p, simMs);
      bA.setXYZ(0, sp.x, sp.y, sp.z); bA.setXYZ(1, a.x, a.y, a.z); bA.setXYZ(2, b.x, b.y, b.z);
      if (beam.geometry.index) beam.geometry.setIndex(null);
      beam.geometry.setDrawRange(0, 3);
    }
    bA.needsUpdate = true;
  }

  // Follow the satellite: keep the camera's offset, turned with the satellite's own
  // change of "up", so the Earth stays beneath the reader instead of swinging round.
  function updateRide() {
    const s = selected; if (!s || !s.pos || !model) return;
    const p = toScene(s.pos), up = p.clone().normalize();
    const vel = toScene(s.vel), fwd = vel.clone().addScaledVector(up, -vel.dot(up)).normalize();
    const side = new THREE.Vector3().crossVectors(fwd, up);
    model.position.copy(p);
    model.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(fwd, up, side));
    if (ridePrev.pos && !tween) {
      const q = new THREE.Quaternion().setFromUnitVectors(ridePrev.up, up);
      const off = camera.position.clone().sub(ridePrev.pos).applyQuaternion(q);
      camera.position.copy(p).add(off); controls.target.copy(p);
    } else if (tween) {                          // keep the fly-in aimed at a moving target
      const off = tween.to.clone().sub(tween.toT); tween.toT.copy(p); tween.to.copy(p).add(off);
    }
    ridePrev.pos = p.clone(); ridePrev.up = up.clone();
  }

  function readout(s) {
    if (!s || !s.pos) return null;
    const r = Math.hypot(s.pos.x, s.pos.y, s.pos.z), v = Math.hypot(s.vel.x, s.vel.y, s.vel.z);
    const p = subPoint(s.pos, simMs), [lat, lon] = vecLatLon(p);
    const d = new Date(simMs);
    const lst = (((d.getUTCHours() + d.getUTCMinutes() / 60 + lon / 15) % 24) + 24) % 24;
    const la = ecfToLookAngles({ latitude: pin.lat * DEG, longitude: pin.lon * DEG, height: 0 }, eciToEcf(s.pos, gst(simMs)));
    return { id: s.id, altKm: r - R, speedKms: v, periodMin: s.periodMin, lat, lon, lst,
      lit: sunlit(p, simMs), imaging: !s.meta.daylightOnly || sunlit(p, simMs),
      fromPin: { km: la.rangeSat, el: la.elevation / DEG, az: la.azimuth / DEG } };
  }

  function overhead() {
    const obs = { latitude: pin.lat * DEG, longitude: pin.lon * DEG, height: 0 };
    const g = gst(simMs), out = [];
    for (const s of sats) {
      if (!s.pos || !isShown(s)) continue;
      const la = ecfToLookAngles(obs, eciToEcf(s.pos, g));
      if (la.elevation > 0) out.push({ id: s.id, az: la.azimuth / DEG, el: la.elevation / DEG, km: la.rangeSat });
    }
    return out;
  }

  function snapshot() {
    const d = new Date(simMs);
    const pinLst = (((d.getUTCHours() + d.getUTCMinutes() / 60 + pin.lon / 15) % 24) + 24) % 24;
    return { simMs, speed, playing, mode, pin: { ...pin, lst: pinLst, lit: sunlit(latLonVec(pin.lat, pin.lon), simMs) },
      selected: readout(selected), overhead: overhead(),
      coverage: coverage ? { days: (simMs - coverage.startMs) / 86400000, looks: { ...looks } } : null };
  }

  function resize() {
    const w = host.clientWidth, h = host.clientHeight;
    renderer.setSize(w, h, false); camera.aspect = w / h;
    // Shift the picture up by a tenth of the height: the Earth sits above centre and the
    // captions get open space below it. A view offset, not a moved target, so turning
    // the globe still turns it about its own centre.
    camera.setViewOffset(w, h, 0, Math.round(h * (w < 760 ? 0.14 : 0.1)), w, h);
    camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(host); resize();
  new IntersectionObserver((es) => { visible = es[0].isIntersecting; run(); }, { threshold: 0.01 }).observe(host);
  document.addEventListener("visibilitychange", run);
  function run() { const go = visible && !document.hidden; renderer.setAnimationLoop(go ? frame : null); if (go) last = performance.now(); }

  // First frame: aimed at the pin, the whole low-orbit shell in view.
  resize();
  camera.position.copy(pinWorld().add(new THREE.Vector3(0, 0.28, 0)).normalize().multiplyScalar(VIEWS.wide * fit()));
  controls.update();
  run();

  return {
    select, view, ride, exitRide, zoomBy, setCoverage, setPin, setShown,
    setSpeed(x) { speed = x; }, play(on) { playing = on; },
    now() { simMs = Date.now(); for (const s of sats) { s.ribbon?.clear(); s.prevPt = null; s.lastSample = null; } if (coverage) setCoverage([...coverage.paint]); },
    fullscreenTouch(on) { controls.touches = on ? { ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_ROTATE } : { ONE: -1, TWO: THREE.TOUCH.DOLLY_ROTATE }; },
    get simMs() { return simMs; }, get speed() { return speed; }, get mode() { return mode; },
  };
}
