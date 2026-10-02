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
//   - Side-looking radar paints its strip off to its own side (strip.js): Sentinel-1 to
//     the right of its path, NISAR to the left; SWOT on both sides with a gap below it.
//   - Cameras that need sunlight stop painting on the night side.
//   - Geostationary satellites are ~42,000 km from Earth's centre; the far view pulls back
//     to show them.
//   - The ride-along model is enlarged thousands of times and its shape simplified;
//     the page says so while it is on screen.
//
// A HUNDRED OBJECTS, KEPT READABLE AND CHEAP. Every satellite is propagated every frame
// (one SGP4 call each), but only the "featured" ones -- chosen by the page -- get labels,
// light trails and lines to the pin; the rest are small, dimmer dots on faint rings.
// Nothing per frame compares satellites with each other: labels are laid out only for the
// featured few, and orbit rings are re-sampled a few at a time, stalest first.

import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { EffectComposer } from "three/examples/jsm/postprocessing/EffectComposer.js";
import { RenderPass } from "three/examples/jsm/postprocessing/RenderPass.js";
import { UnrealBloomPass } from "three/examples/jsm/postprocessing/UnrealBloomPass.js";
import { OutputPass } from "three/examples/jsm/postprocessing/OutputPass.js";
import { twoline2satrec, propagate, gstime, eciToEcf, ecfToLookAngles } from "satellite.js";
import { sunEci } from "./sun.js";
import { stripSpan, inStrip } from "./strip.js";
import { SATELLITES, FAMILIES } from "../../data/satellites.js";

const R = 6371;
const UP = new THREE.Vector3(0, 1, 0);
const DEG = Math.PI / 180;
const VIEWS = { wide: 6.6, earth: 1.9, far: 23 };   // wide: Earth ~45% of the height, room around it
export const MODEL_SCALE = 7000;               // how much the ride-along model is enlarged
// Dot sizes, in Earth radii. A geostationary dot can pass close to the camera (the wide view
// sits about as far out as their ring), where a fixed size would fill the screen, so every
// dot is also capped at `cap` times its distance from the camera: about 3% of the height.
const DOT = { low: 0.055, high: 0.16, quiet: 0.62, on: 1.8, cap: 0.022 };
const RING_MS = 3;                                  // ms per frame spent re-sampling orbit rings
// High orbits: geostationary, or a long loop out past it (Arktika-M). No strip, no ride.
export const isHigh = (meta) => !!meta && (!!meta.geostationary || meta.regime === "highly elliptical");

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
// Everything is lit in linear light and written as HDR; OutputPass tone-maps (ACES) and
// converts to sRGB once, and the bloom pass sees true brightness -- so city lights, the
// sun's glint on the sea and the atmosphere's edge glow the way they do from orbit.
const EARTH_FS = `uniform sampler2D dayTex; uniform sampler2D nightTex; uniform sampler2D landTex; uniform vec3 sun;
  varying vec2 vUv; varying vec3 vN; varying vec3 vP;
  void main(){
    vec3 n = normalize(vN), v = normalize(cameraPosition - vP);
    float d = dot(n, sun);
    float dayMix = smoothstep(-0.12, 0.12, d);
    vec3 albedo = texture2D(dayTex, vUv).rgb;
    float water = 1.0 - smoothstep(0.35, 0.65, texture2D(landTex, vUv).r);
    float diff = clamp((d + 0.06) / 1.06, 0.0, 1.0);
    vec3 dayCol = albedo * diff * 1.85;
    // the sun's reflection on open water: a tight core and a wide sheen
    vec3 h = normalize(sun + v); float nh = max(dot(n, h), 0.0);
    // (kept below the bloom threshold except at its very core: facing the camera, a hotter
    //  glint blew out into a white blob that hid the ocean it is meant to light)
    dayCol += vec3(1.0, 0.9, 0.74) * water * (pow(nh, 220.0) * 1.15 + pow(nh, 18.0) * 0.05) * smoothstep(0.0, 0.25, d);
    // blue haze where the view grazes the lit atmosphere
    float fres = pow(1.0 - max(dot(v, n), 0.0), 3.0);
    dayCol = mix(dayCol, vec3(0.28, 0.52, 1.0) * 1.1, fres * 0.6 * dayMix);
    // the warm band along dawn and dusk
    float tw = smoothstep(-0.2, 0.0, d) * (1.0 - smoothstep(0.0, 0.2, d));
    dayCol += vec3(1.0, 0.42, 0.16) * tw * 0.16;
    vec3 nt = texture2D(nightTex, vUv).rgb;
    float lum = dot(nt, vec3(0.2126, 0.7152, 0.0722));
    vec3 lights = vec3(1.0, 0.70, 0.40) * smoothstep(0.015, 0.30, lum) * 2.4 + nt * 0.05;
    gl_FragColor = vec4(mix(lights, dayCol, dayMix), 1.0); }`;
const HALO_VS = `varying vec3 vNV; varying vec3 vNW;
  void main(){ vNV = normalize(normalMatrix * normal); vNW = normalize(mat3(modelMatrix) * normal);
    gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const HALO_FS = `uniform vec3 sun; uniform float uGain; varying vec3 vNV; varying vec3 vNW;
  void main(){ float i = pow(max(0.0, 0.72 - dot(vNV, vec3(0.0, 0.0, 1.0))), 3.0);
    float s = dot(vNW, sun), lit = smoothstep(-0.3, 0.35, s);
    float tw = smoothstep(-0.38, -0.05, s) * (1.0 - smoothstep(-0.05, 0.25, s));
    vec3 c = mix(vec3(0.04, 0.08, 0.2), vec3(0.32, 0.62, 1.0), lit) + vec3(1.0, 0.42, 0.18) * tw * 0.9;
    gl_FragColor = vec4(c * i * (0.25 + 2.4 * lit + 1.4 * tw) * uGain, 1.0); }`;
// Stars with size and colour: a few bright, many faint, crowded toward one band so the
// sky has the grain of a real one rather than evenly sprinkled dots.
const STAR_VS = `attribute float aSize; attribute vec3 aColor; uniform float uPx; varying vec3 vC;
  void main(){ vC = aColor; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_PointSize = aSize * uPx; }`;
const STAR_FS = `varying vec3 vC; void main(){ float d = length(gl_PointCoord - 0.5);
  gl_FragColor = vec4(vC * smoothstep(0.5, 0.0, d), 1.0); }`;
// A strip drawn as a scanning beam: bright down the middle, soft at the edges, a glowing
// leading line, older ground fading.
const RIB_VS = `attribute float aSide; attribute float aIdx; uniform float uCount; uniform float uFade;
  varying float vSide; varying float vAge;
  void main(){ vSide = aSide; vAge = (uCount - 1.0 - aIdx) / uFade; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
// uGap: for an instrument imaging both sides of its track (SWOT), the share of each half
// left unimaged along the track; the strip is then two lobes, each brightest in its middle.
const RIB_FS = `uniform vec3 uColor; uniform float uOpacity; uniform float uGap; varying float vSide; varying float vAge;
  void main(){ float u = abs(vSide * 2.0 - 1.0);
    if (u < uGap) discard;
    float e = uGap > 0.0 ? 1.0 - abs(2.0 * (u - uGap) / (1.0 - uGap) - 1.0) : 1.0 - u;
    float body = 0.3 + 0.7 * smoothstep(0.0, 0.85, e);
    float fade = max(0.2, exp(-max(vAge, 0.0)));
    float scan = (1.0 - smoothstep(0.0, 0.015, max(vAge, 0.0))) * 3.0;
    gl_FragColor = vec4(uColor * (body * fade + scan * e) * smoothstep(0.0, 0.1, e) * uOpacity, 1.0); }`;
// The instrument's view: faint at the satellite, brighter where it meets the ground.
const BEAM_VS = `attribute float aTip; varying float vTip; void main(){ vTip = aTip; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
const BEAM_FS = `uniform vec3 uColor; varying float vTip; void main(){ gl_FragColor = vec4(uColor * mix(0.34, 0.02, vTip), 1.0); }`;

// ── a strip of ground, painted sample by sample ─────────────────────────────────────
class Ribbon {
  constructor(parent, color, cap, opacity, fade = 1e9, gap = 0) {
    this.cap = cap; this.count = 0;
    this.pos = new Float32Array(cap * 6);
    this.geo = new THREE.BufferGeometry();
    this.attr = new THREE.BufferAttribute(this.pos, 3); this.attr.setUsage(THREE.DynamicDrawUsage);
    this.geo.setAttribute("position", this.attr);
    const idx = new Uint32Array((cap - 1) * 6);
    for (let i = 0; i < cap - 1; i++) { const a = i * 2; idx.set([a, a + 1, a + 2, a + 1, a + 3, a + 2], i * 6); }
    this.geo.setIndex(new THREE.BufferAttribute(idx, 1));
    this.geo.setDrawRange(0, 0);
    const side = new Float32Array(cap * 2), idxA = new Float32Array(cap * 2);
    for (let i = 0; i < cap; i++) { side[i * 2 + 1] = 1; idxA[i * 2] = idxA[i * 2 + 1] = i; }
    this.geo.setAttribute("aSide", new THREE.BufferAttribute(side, 1));
    this.geo.setAttribute("aIdx", new THREE.BufferAttribute(idxA, 1));
    this.uni = { uColor: { value: new THREE.Color(color) }, uOpacity: { value: opacity }, uCount: { value: 0 }, uFade: { value: fade },
      uGap: { value: gap } };
    this.mesh = new THREE.Mesh(this.geo, new THREE.ShaderMaterial({ uniforms: this.uni, vertexShader: RIB_VS, fragmentShader: RIB_FS,
      transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }));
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
    this.uni.uCount.value = this.count;
    this.geo.setDrawRange(0, Math.max(0, (this.count - 1) * 6));
  }
  clear() { this.count = 0; this.uni.uCount.value = 0; this.geo.setDrawRange(0, 0); }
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
function buildModel(kind, side = 1) {
  // side: +1 for a radar looking right of its track, -1 for one looking left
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
    // A side-looking radar's antenna is the point: Sentinel-1's is 12.3 m long, along the
    // direction of travel, tilted to look down and to one side -- the side it images.
    const ant = box(12.3, 0.84, 0.18, white); ant.position.set(0, -0.3, side * 1.35); ant.rotation.x = side * 0.55; g.add(ant);
    wing(5, -side).forEach((m) => g.add(m));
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
const modelKind = (meta) => (meta.offset && meta.look !== "both" ? "radar" : isHigh(meta) ? "geo" : "optical");

// ─────────────────────────────────────────────────────────────────────────────────────
export function createSim(host, opts) {
  const { orbits, textures, labels, reducedMotion, onTick, onSelect, onPin, onLook, onLost, onZoomHint, onSolo } = opts;

  const canvas = document.createElement("canvas");
  canvas.className = "sim-canvas";
  canvas.setAttribute("role", "img");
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
  let dpr = Math.min(window.devicePixelRatio || 1, 2);
  renderer.setPixelRatio(dpr);
  renderer.setClearColor(0x020306, 1);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(38, 1, 0.001, 300);
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(512, 512), 0.75, 0.55, 0.86);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());
  let inset = 0;                                   // px of the stage covered by a floating panel
  const controls = new OrbitControls(camera, canvas);
  Object.assign(controls, { enableDamping: true, dampingFactor: 0.08, enablePan: false, enableZoom: false,
    rotateSpeed: 0.5, minDistance: 1.08, maxDistance: 34 });
  controls.touches = { ONE: -1, TWO: THREE.TOUCH.DOLLY_ROTATE };

  // stars
  const starUni = { uPx: { value: dpr } };
  {
    const r = rng(7), n = 5200, pos = new Float32Array(n * 3), size = new Float32Array(n), col = new Float32Array(n * 3);
    const band = new THREE.Vector3(0.35, 0.86, 0.36).normalize();         // the galactic plane's pole, roughly
    for (let i = 0; i < n; i++) {
      let v;
      if (r() < 0.45) {                                                     // crowd toward the band
        const a = r() * Math.PI * 2, t = (r() + r() + r() - 1.5) * 0.28;
        const u = new THREE.Vector3().crossVectors(band, new THREE.Vector3(0, 0, 1)).normalize(), w = new THREE.Vector3().crossVectors(band, u);
        v = u.multiplyScalar(Math.cos(a)).addScaledVector(w, Math.sin(a)).addScaledVector(band, t).normalize();
      } else { const z = r() * 2 - 1, th = r() * Math.PI * 2, q = Math.sqrt(1 - z * z); v = new THREE.Vector3(q * Math.cos(th), z, q * Math.sin(th)); }
      pos.set([v.x * 140, v.y * 140, v.z * 140], i * 3);
      const m = Math.pow(r(), 6);                                           // most faint, a few bright
      size[i] = 1.1 + m * 3.4;
      const temp = r(), b = 0.35 + m * 1.6;
      const c = temp < 0.12 ? [1.0, 0.78, 0.6] : temp < 0.3 ? [0.75, 0.85, 1.0] : [0.92, 0.95, 1.0];
      col.set([c[0] * b, c[1] * b, c[2] * b], i * 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("aSize", new THREE.BufferAttribute(size, 1));
    g.setAttribute("aColor", new THREE.BufferAttribute(col, 3));
    scene.add(new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: starUni, vertexShader: STAR_VS, fragmentShader: STAR_FS,
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })));
  }

  // Earth, with sharper textures fetched only once the reader comes close
  const loader = new THREE.TextureLoader();
  const tex = (url, srgb = true) => { const t = loader.load(url); t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); return t; };
  const earthUni = { dayTex: { value: tex(textures.day) }, nightTex: { value: tex(textures.night) },
    landTex: { value: textures.land ? tex(textures.land, false) : null }, sun: { value: new THREE.Vector3(1, 0, 0) } };
  const haloUni = { sun: earthUni.sun, uGain: { value: 1 } };
  const earth = new THREE.Group(); scene.add(earth);
  const globe = new THREE.Mesh(new THREE.SphereGeometry(1, 160, 80),
    new THREE.ShaderMaterial({ uniforms: earthUni, vertexShader: EARTH_VS, fragmentShader: EARTH_FS }));
  earth.add(globe);
  scene.add(new THREE.Mesh(new THREE.SphereGeometry(1.06, 96, 48), new THREE.ShaderMaterial({
    uniforms: haloUni, vertexShader: HALO_VS, fragmentShader: HALO_FS, side: THREE.BackSide,
    blending: THREE.AdditiveBlending, transparent: true, depthWrite: false })));
  let sharp = false;
  function sharpen() {
    if (sharp || !textures.day4k) return; sharp = true;
    loader.load(textures.day4k, (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; earthUni.dayTex.value = t; });
    loader.load(textures.night4k, (t) => { t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; earthUni.nightTex.value = t; });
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
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.018, 0.022, 64), new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffc857).multiplyScalar(1.6),
    transparent: true, opacity: 0.9, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }));
  const ring2 = ring.clone(); ring2.material = ring.material.clone();
  pinGroup.add(ring, ring2);
  function placePin() {
    const p = latLonVec(pin.lat, pin.lon, 1.003);
    pinDot.position.copy(p); ring.position.copy(p); ring2.position.copy(p);
    // lookAt() works in WORLD space and the ring lives on the turning Earth, so orient it
    // in the Earth's own frame: the ring's +z onto the local vertical.
    ring.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), p.clone().normalize()); ring2.quaternion.copy(ring.quaternion);
  }
  placePin();
  // ── satellites ──
  // One sprite texture per family colour, shared: a hundred canvases would be a hundred uploads.
  const glows = {};
  const glowFor = (hex) => (glows[hex] ??= glowTexture(hex, 0.12));
  const sats = orbits.sats.filter((s) => SATELLITES[s.id]).map((s) => {
    const meta = SATELLITES[s.id], fam = FAMILIES[meta.family];
    let rec = null; try { rec = twoline2satrec(s.tle1, s.tle2); } catch (e) { return null; }
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowFor(fam.color), depthWrite: false, transparent: true,
      color: new THREE.Color(2.2, 2.2, 2.2), blending: THREE.AdditiveBlending }));
    sprite.userData.id = s.id; sprite.visible = false; scene.add(sprite);
    const ringGeo = new THREE.BufferGeometry();
    ringGeo.setAttribute("position", new THREE.BufferAttribute(new Float32Array(241 * 3), 3));
    ringGeo.setAttribute("color", new THREE.BufferAttribute(new Float32Array(241 * 3), 3));
    const orbit = new THREE.Line(ringGeo, new THREE.LineBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false,
      blending: THREE.AdditiveBlending }));
    orbit.visible = false; scene.add(orbit);              // shown once its ring has been sampled
    // Labels are not in the tab order: there are a hundred of them and they move. The page's
    // satellite picker is the keyboard route to every one.
    const label = document.createElement("button");
    label.type = "button"; label.className = "sim-label hid"; label.dataset.id = s.id; label.tabIndex = -1;
    label.style.setProperty("--c", fam.color); label.textContent = meta.name;
    label.title = `${meta.name}: click to select, double-click to show only this one`;
    label.addEventListener("click", () => select(s.id));
    label.addEventListener("dblclick", (e) => { e.preventDefault(); select(s.id); onSolo?.(s.id); });
    labels?.append(label);
    return { id: s.id, meta, fam, rec, sprite, orbit, label, ringAt: -Infinity, color: new THREE.Color(fam.color),
      // featured until the page says otherwise: setFeatured only touches what changes
      span: stripSpan(meta), high: isHigh(meta), featured: true, painted: null,
      periodMin: (2 * Math.PI) / rec.no, pos: null, vel: null, prevPt: null, ahead: null, ribbon: null, lastSample: null };
  }).filter(Boolean);
  const byId = Object.fromEntries(sats.map((s) => [s.id, s]));
  canvas.setAttribute("aria-label", `A turning Earth with ${sats.length} real satellites on their orbits, and a pin marking a place on the ground.`);
  const upLines = new THREE.LineSegments(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({
    vertexColors: true, transparent: true, opacity: 0.55, depthWrite: false }));
  upLines.geometry.setAttribute("position", new THREE.BufferAttribute(new Float32Array(Math.max(1, sats.length) * 6), 3));
  upLines.geometry.setAttribute("color", new THREE.BufferAttribute(new Float32Array(Math.max(1, sats.length) * 6), 3));
  upLines.frustumCulled = false; scene.add(upLines);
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
  const tip = new Float32Array(66); tip[0] = 1;
  beamGeo.setAttribute("aTip", new THREE.BufferAttribute(tip, 1));
  const beamUni = { uColor: { value: new THREE.Color(1, 1, 1) } };
  const beam = new THREE.Mesh(beamGeo, new THREE.ShaderMaterial({ uniforms: beamUni, vertexShader: BEAM_VS, fragmentShader: BEAM_FS,
    transparent: true, side: THREE.DoubleSide, depthWrite: false, blending: THREE.AdditiveBlending }));
  beam.frustumCulled = false; scene.add(beam);
  const fan = (() => { const i = []; for (let k = 1; k <= 64; k++) i.push(0, k, k + 1); return new THREE.BufferAttribute(new Uint16Array(i), 1); })();
  const nadir = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xe8efec, transparent: true, opacity: 0.35 }));
  nadir.geometry.setAttribute("position", new THREE.BufferAttribute(new Float32Array(6), 3));
  nadir.frustumCulled = false; scene.add(nadir);

  // ── state ──
  let simMs = Date.now(), speed = reducedMotion ? 1 : 60, playing = !reducedMotion;
  // `speed` is what was asked for; `rate` is what the clock runs at, eased toward it over
  // about a second and a half, so a jump from x60 to eight hours a second is a slow push,
  // not a lurch. Reduced motion gets the asked-for speed at once.
  let rate = speed, lastG = null, exposure = 1.05;
  let selected = null, mode = "free", stripOf = null, coverage = null, model = null, modelFor = null;
  const looks = {};                                   // live counts during coverage

  const state = (s, ms) => { const pv = propagate(s.rec, new Date(ms)); return pv && pv.position && typeof pv.position !== "boolean" ? pv : null; };
  const subPoint = (pos, ms) => { const f = eciToEcf(pos, gst(ms)); return new THREE.Vector3(f.x, f.z, -f.y).normalize(); };
  const toWorld = (v, ms) => v.clone().applyAxisAngle(UP, gst(ms));
  const rot = (p, axis, ang) => p.clone().multiplyScalar(Math.cos(ang)).addScaledVector(axis, Math.sin(ang)).normalize();
  // The strip's two edges at ground point p, `right` being the right of the direction of
  // flight. strip.js says where they lie: below, to one side, or both sides.
  function edges(s, p, right) {
    return [rot(p, right, s.span.lo / R), rot(p, right, s.span.hi / R)];
  }
  const gapOf = (s) => (s.span && s.span.gap ? s.span.gap / Math.max(Math.abs(s.span.lo), Math.abs(s.span.hi)) : 0);
  const sunlit = (p, ms) => toWorld(p, ms).dot(sunDir(ms)) > 0;
  function refreshRing(s, ms) {
    const a = s.orbit.geometry.attributes.position;
    for (let k = 0; k <= 240; k++) { const pv = state(s, ms + (k / 240) * s.periodMin * 60000); if (pv) { const v = toScene(pv.position); a.setXYZ(k, v.x, v.y, v.z); } }
    a.needsUpdate = true; s.orbit.geometry.computeBoundingSphere(); s.ringAt = ms;
  }

  // The orbit ring doubles as a light trail: bright just behind the satellite, fading back
  // along a quarter of the orbit, and a faint thread for the rest. Only featured satellites
  // and the selected one carry a trail; the others keep a thread one shade, painted once.
  function paintTrail(s) {
    const c = s.orbit.geometry.attributes.color, N = 240;
    const on = s === selected;
    if (!on && !s.featured) {
      const key = coverage ? "qc" : "q";
      if (s.painted === key) return;
      const b = coverage ? 0.02 : 0.032;
      for (let k = 0; k <= N; k++) c.setXYZ(k, s.color.r * b, s.color.g * b, s.color.b * b);
      c.needsUpdate = true; s.painted = key; return;
    }
    s.painted = null;
    const f = ((((simMs - s.ringAt) / (s.periodMin * 60000)) % 1) + 1) % 1 * N;
    const base = coverage ? 0.05 : on ? 0.28 : 0.1, len = N * 0.28, head = on ? 2.4 : 1.5;
    for (let k = 0; k <= N; k++) {
      const behind = (((f - k) % N) + N) % N;
      const b = behind < len ? Math.max(base, head * Math.pow(1 - behind / len, 2.2)) : base;
      c.setXYZ(k, s.color.r * b, s.color.g * b, s.color.b * b);
    }
    c.needsUpdate = true;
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
      let [a, b] = edges(s, p, right);
      if (!lit) { a = p; b = p; }
      s.ribbon.push(a, b, rolling);
    }
    if (coverage) {
      const J = latLonVec(pin.lat, pin.lon);
      const ahead = J.dot(f) > 0;
      if (s.ahead === true && !ahead && J.dot(p) > 0.75) {
        const km = Math.asin(Math.max(-1, Math.min(1, J.dot(right)))) * R;
        if (inStrip(s.span, km) && (!s.meta.daylightOnly || sunlit(J, ms))) {
          looks[s.id] = (looks[s.id] || 0) + 1;
          pulse = 1; onLook?.({ id: s.id, ms, count: looks[s.id] });
        }
      }
      s.ahead = ahead;
    }
  }

  function select(id) {
    const was = selected;
    selected = byId[id] ?? null;
    if (was) was.label.classList.remove("on");
    if (selected) { selected.label.classList.add("on"); beamUni.uColor.value.set(selected.fam.color); }
    beam.visible = nadir.visible = !!selected && mode !== "ride";
    if (!coverage) showStrip(selected && selected.span ? selected.id : null);
    onSelect?.(selected ? selected.id : null);
  }

  function showStrip(id) {
    if (stripOf && stripOf !== id && !coverage) { byId[stripOf]?.ribbon?.dispose(); if (byId[stripOf]) byId[stripOf].ribbon = null; }
    stripOf = id;
    const s = byId[id];
    if (s && !s.ribbon) { s.ribbon = new Ribbon(earth, s.fam.color, 6000, 0.9, 900, gapOf(s)); s.prevPt = null; s.lastSample = null; }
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
    for (const s of sats) if (coverage.paint.has(s.id) && s.span) s.ribbon = new Ribbon(earth, s.fam.color, 16000, 0.3, 1e9, gapOf(s));
    select(selected?.id);
  }

  // ── camera ──
  let tween = null;
  const ridePrev = { pos: null, up: null };
  // SLOW AND SOFT. At 1.3 s with a cubic ease the camera peaked at three times its average
  // speed, and a reader called the tour dizzying. Now 2.4 s with a sine ease: a quarter of
  // the peak angular speed, and every flight still ends where it did.
  function flyTo(dir, dist, ms = 2400, target = new THREE.Vector3()) {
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
  const fit = () => Math.max(1, 0.95 / ((host.clientWidth - inset) / Math.max(1, host.clientHeight)));
  function view(name) {
    if (mode === "ride") exitRide();
    if (name === "far") {
      // Pull back to whichever high satellite is selected; Himawari-9, the lesson's example,
      // when none is.
      const h = selected?.high ? selected : byId[41836] ?? sats.find((x) => x.high);
      const hd = ensurePos(h) ? toScene(h.pos).normalize() : pinWorld();
      const side = new THREE.Vector3().crossVectors(hd, UP).normalize();
      flyTo(hd.clone().multiplyScalar(0.55).addScaledVector(side, 1).add(new THREE.Vector3(0, 0.35, 0)), VIEWS.far * fit(), 3000);
      return;
    }
    const d = pinWorld().add(new THREE.Vector3(0, name === "earth" ? 0.12 : 0.28, 0));
    if (name === "earth") sharpen();
    flyTo(d, (VIEWS[name] ?? VIEWS.wide) * (name === "earth" ? 1 : fit()));
  }
  function ride(id) {
    const s = byId[id]; if (!s || s.high || !ensurePos(s)) return false;
    // OrbitControls clamps the camera to [minDistance, maxDistance] from its target on
    // every update. At the globe's 1.08 it shoved the camera 6,900 km off the satellite
    // it was meant to hug, so riding needs its own limits.
    controls.minDistance = 0.004; controls.maxDistance = 0.6;
    select(id); mode = "ride"; beam.visible = nadir.visible = false; sharpen();
    if (modelFor !== id) { if (model) scene.remove(model); model = buildModel(modelKind(s.meta), s.meta.look === "left" ? -1 : 1); modelFor = id; scene.add(model); }
    model.visible = true; s.sprite.visible = false;
    const p = toScene(s.pos), up = p.clone().normalize();
    const fwd = toScene(s.vel).addScaledVector(up, -toScene(s.vel).dot(up)).normalize();
    const side = new THREE.Vector3().crossVectors(fwd, up);
    const offset = fwd.clone().multiplyScalar(-0.03).addScaledVector(up, 0.012).addScaledVector(side, 0.02);
    ridePrev.pos = p.clone(); ridePrev.up = up.clone();
    flyTo(offset, offset.length(), 2800, p);
    return true;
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
  // A dot is picked by its place on screen, not by its sprite: with a hundred small dots a
  // finger needs some room. The nearest shown dot within 14 px (or its own drawn size) of
  // the tap wins, unless the Earth is in front of it.
  const ray = new THREE.Raycaster(), ndc = new THREE.Vector2(); let down = null;
  const pv3 = new THREE.Vector3();
  function pickAt(clientX, clientY) {
    const r = canvas.getBoundingClientRect();
    let best = null, bestD = Infinity;
    for (const s of sats) {
      if (!isShown(s) || !s.sprite.visible) continue;
      pv3.copy(s.sprite.position).project(camera);
      if (pv3.z > 1) continue;
      const x = r.left + ((pv3.x + 1) / 2) * r.width, y = r.top + ((1 - pv3.y) / 2) * r.height;
      const d = Math.hypot(x - clientX, y - clientY);
      const reach = Math.max(14, (s.sprite.scale.x / (2 * Math.tan((camera.fov * DEG) / 2) * camera.position.distanceTo(s.sprite.position))) * r.height * 0.3);
      if (d < reach && d < bestD && !occluded(s.sprite.position)) { best = s; bestD = d; }
    }
    return best;
  }
  canvas.addEventListener("pointerdown", (e) => { down = [e.clientX, e.clientY]; });
  canvas.addEventListener("pointerup", (e) => {
    if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5) return;
    const r = canvas.getBoundingClientRect();
    ndc.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
    ray.setFromCamera(ndc, camera);
    const hit = pickAt(e.clientX, e.clientY);
    if (hit) { select(hit.id); return; }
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
      s.orbit.visible = on && s.ringAt > -Infinity;
      if (!on) { s.sprite.visible = false; s.label.classList.add("hid"); s.ahead = null; s.prevPt = null; s.lastSample = null; }
    }
    if (selected && !shown.has(selected.id)) { if (mode === "ride") exitRide(); select(null); }
  }
  // Featured satellites get a label, a light trail and a line to the pin; the rest are dots.
  function setFeatured(ids) {
    const f = new Set(ids);
    for (const s of sats) {
      const on = f.has(s.id);
      if (on === s.featured) continue;
      s.featured = on; s.painted = null;
      s.sprite.material.color.setScalar(on ? 2.2 : 1.1);
      s.sprite.material.opacity = on ? 1 : 0.8;
      if (!on) s.label.classList.add("hid");
    }
  }
  // Double-click a satellite's dot: show only it (the page toggles back on a second one).
  canvas.addEventListener("dblclick", (e) => {
    const hit = pickAt(e.clientX, e.clientY);
    if (hit) { select(hit.id); onSolo?.(hit.id); }
  });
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
    // NEVER NEGATIVE. A frame's timestamp can fall just before the last one (a restarted
    // loop, a throttled tab). That once only nudged the clock back; now dt drives eased
    // values, and a negative step pushes them AWAY from their targets, frame after frame:
    // the exposure ran off to white.
    const dt = Math.max(0, Math.min(0.1, (now - last) / 1000)); last = now;
    rate = reducedMotion ? speed : rate + (speed - rate) * (1 - Math.exp(-dt / 0.5));
    if (playing) simMs += dt * 1000 * rate;
    const g = gst(simMs);
    // HOW OFTEN HOLDS THE GROUND STILL. It runs at eight simulated hours a second, and in
    // the stars' frame that turned the globe a third of a revolution every second while
    // day and night swept across it three times a second: a reader got dizzy. While the
    // strips are painted, the camera turns with the Earth, so only the strips move.
    if (coverage && lastG !== null) {
      const dg = Math.atan2(Math.sin(g - lastG), Math.cos(g - lastG));
      camera.position.applyAxisAngle(UP, dg); controls.target.applyAxisAngle(UP, dg);
      if (tween) for (const v of [tween.from, tween.to, tween.fromT, tween.toT]) v.applyAxisAngle(UP, dg);
    }
    lastG = g;
    earth.rotation.y = g;
    // ...and lit steadily from beside the camera, not by the racing sun. Which strips count
    // as daylight is still decided by the real sun (sunlit() in sample()); only the shading
    // on screen stops strobing.
    let sd;
    if (coverage) {
      const cd = camera.position.clone().normalize(), side = new THREE.Vector3().crossVectors(UP, cd).normalize();
      sd = cd.addScaledVector(side, -0.5).addScaledVector(UP, 0.35).normalize();
    } else sd = sunDir(simMs);
    earthUni.sun.value.copy(sd); sunLight.position.copy(sd).multiplyScalar(10);

    // A plane precesses about a degree a day; at time-lapse speeds refreshing every 40
    // simulated minutes would recompute each ring a dozen times a second for nothing. And a
    // hundred rings falling due together would stall one frame, so only a few milliseconds a
    // frame go to them: the selected and featured first, then the stalest.
    const stale = Math.max(40 * 60000, speed * 2000), due = [];
    for (const s of sats) {
      if (!isShown(s)) continue;
      const pv = state(s, simMs);
      if (!pv) { s.sprite.visible = false; continue; }
      s.pos = pv.position; s.vel = pv.velocity;
      s.sprite.position.copy(toScene(pv.position)); s.sprite.visible = !(mode === "ride" && s === selected);
      if (Math.abs(simMs - s.ringAt) > stale) due.push(s);
      if (s.ringAt > -Infinity) paintTrail(s);
      // strips and coverage: fixed simulated-time steps, independent of frame rate
      const painting = s.ribbon && (coverage || s.id === stripOf);
      if ((painting || coverage) && s.span) {
        const step = (coverage ? 90 : 20) * 1000;
        if (s.lastSample === null) s.lastSample = simMs - step;
        let n = 0;
        while (s.lastSample + step <= simMs && n < 300) { s.lastSample += step; sample(s, s.lastSample, !coverage); n++; }
        if (n >= 300) { s.lastSample = simMs; s.prevPt = null; if (!coverage) s.ribbon?.clear(); }
      }
    }
    if (due.length) {
      const pri = (s) => (s === selected ? 2 : s.featured ? 1 : 0);
      due.sort((a, b) => pri(b) - pri(a) || Math.abs(simMs - b.ringAt) - Math.abs(simMs - a.ringAt));
      const t0 = performance.now();
      for (const s of due) {
        refreshRing(s, simMs); s.painted = null; s.orbit.visible = true; paintTrail(s);
        if (performance.now() - t0 > RING_MS) break;
      }
    }

    // lines from the pin to the featured satellites above its horizon (a line to every one of
    // a hundred would be a fan of spokes, and the geostationary ones sit off-screen)
    const pw = toWorld(latLonVec(pin.lat, pin.lon, 1.003), simMs), pn = pw.clone().normalize();
    const la = upLines.geometry.attributes.position, lc = upLines.geometry.attributes.color;
    let nUp = 0;
    for (const s of sats) {
      if (!s.pos || !isShown(s) || !(s.featured || s === selected)) continue;
      const sp = s.sprite.position;
      if (tmp.copy(sp).sub(pw).dot(pn) > 0) {
        la.setXYZ(nUp * 2, pw.x, pw.y, pw.z); la.setXYZ(nUp * 2 + 1, sp.x, sp.y, sp.z);
        lc.setXYZ(nUp * 2, s.color.r * 0.5, s.color.g * 0.5, s.color.b * 0.5); lc.setXYZ(nUp * 2 + 1, s.color.r, s.color.g, s.color.b);
        nUp++;
      }
    }
    upLines.geometry.setDrawRange(0, nUp * 2); la.needsUpdate = true; lc.needsUpdate = true;
    upLines.visible = !coverage;                   // at eight hours a second they only flicker
    pulse = Math.max(0, pulse - dt * 1.4);
    // two ripples, half a cycle apart, spreading and fading; a recorded look adds a flash
    for (const [rg, off] of [[ring, 0], [ring2, 0.5]]) {
      const k = ((now / 2400) + off) % 1;
      rg.scale.setScalar(1 + k * 3.2 + pulse * 2);
      rg.material.opacity = (1 - k) * 0.85 + pulse * 0.6;
    }

    updateBeam();
    if (mode === "ride") updateRide();

    if (tween) {
      const k = Math.min(1, (now - tween.t0) / tween.ms), e = 0.5 - 0.5 * Math.cos(Math.PI * k);
      const a = tween.from.clone().sub(tween.fromT), b = tween.to.clone().sub(tween.toT);
      const t = tween.fromT.clone().lerp(tween.toT, e);
      const dir = a.clone().normalize().lerp(b.clone().normalize(), e).normalize();
      const dist = a.length() + (b.length() - a.length()) * e;
      controls.target.copy(t); camera.position.copy(t).addScaledVector(dir, dist);
      if (k >= 1) tween = null;
    }
    controls.update();
    // Dot sizes: featured full size, the rest smaller, the selected larger -- and none bigger
    // on screen than DOT.cap allows, however close the camera comes.
    for (const s of sats) {
      if (!s.pos || !s.sprite.visible) continue;
      const k = s === selected ? DOT.on : s.featured ? 1 : DOT.quiet;
      const alt = Math.hypot(s.pos.x, s.pos.y, s.pos.z) - R;
      const d = camera.position.distanceTo(s.sprite.position);
      s.sprite.scale.setScalar(k * Math.min(alt > 10000 ? DOT.high : DOT.low, DOT.cap * d));
    }
    // EXPOSURE FOLLOWS THE CAMERA IN. The Earth is lit at nearly twice its texture's
    // brightness so that, seen whole, its day side glows against space. Riding along, that
    // ground fills the frame, the bloom pass catches all of it, and the screen went white.
    // Hugging the Earth, the exposure comes down and the bloom backs off, gently.
    const near = 1 - THREE.MathUtils.smoothstep(camera.position.length(), 1.2, 2.0), kE = 1 - Math.exp(-dt / 0.4);
    exposure = THREE.MathUtils.clamp(exposure + ((1.05 - 0.5 * near) - exposure) * kE, 0.5, 1.1);
    renderer.toneMappingExposure = exposure;
    bloom.strength = 0.75 - 0.6 * near; bloom.threshold = 0.86 + 0.5 * near;
    // THE ATMOSPHERE'S GLOW IS DRAWN FOR THE VIEW FROM AFAR: a thin rim round the disc. From
    // 800 km up, looking toward the horizon, the same shell covers most of the screen at
    // full strength, and bloom turned it into a white wall. Up close it fades to a trace.
    haloUni.uGain.value = 1 - 0.93 * near;
    composer.render();
    adapt(now);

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
    for (const s of sats) {
      if (s.pos && s.sprite.visible && (s === selected || (s.featured && !coverage))) items.push({ el: s.label, p: s.sprite.position, pri: s === selected ? 2 : 1 });
      else if (!s.label.classList.contains("hid")) s.label.classList.add("hid");
    }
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
    } else if (!s.span) {
      beam.visible = false;                      // no strip to point at: an altimeter, a GPS receiver
    } else {
      const vel = toScene(s.vel), fw = vel.clone().addScaledVector(pw, -vel.dot(pw)).normalize();
      const right = new THREE.Vector3().crossVectors(fw, pw).normalize(), [a, b] = edges(s, pw, right);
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

  // Bloom is the most expensive thing drawn. If the device cannot keep up, it goes first,
  // then pixel density -- the picture gets plainer before it gets choppy.
  let fT = [], quality = 2;
  function adapt(now) {
    fT.push(now); if (fT.length < 90) return;
    const avg = (fT[fT.length - 1] - fT[0]) / (fT.length - 1); fT = [];
    if (avg > 34 && quality === 2) { quality = 1; bloom.enabled = false; }
    else if (avg > 34 && quality === 1) { quality = 0; dpr = 1; renderer.setPixelRatio(1); starUni.uPx.value = 1; resize(); }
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
    renderer.setSize(w, h, false); composer.setPixelRatio(dpr); composer.setSize(w, h); camera.aspect = w / h;
    // Shift the picture up by a tenth of the height: the Earth sits above centre and the
    // captions get open space below it. A view offset, not a moved target, so turning
    // the globe still turns it about its own centre.
    // and left by half the floating panel, so the Earth centres in the open space
    camera.setViewOffset(w, h, Math.round(inset / 2), Math.round(h * (w < 760 ? 0.14 : 0.1)), w, h);
    camera.updateProjectionMatrix();
  }
  new ResizeObserver(resize).observe(host); resize();
  new IntersectionObserver((es) => { visible = es[0].isIntersecting; run(); }, { threshold: 0.01 }).observe(host);
  document.addEventListener("visibilitychange", run);
  function run() { const go = visible && !document.hidden; renderer.setAnimationLoop(go ? frame : null); if (go) last = performance.now(); }

  // First frame: aimed at the pin, the whole low-orbit shell in view.
  resize();
  // Open far out and glide in: the first thing a reader sees is the whole system turning.
  const aim = pinWorld().add(new THREE.Vector3(0, 0.28, 0)).normalize();
  if (reducedMotion) camera.position.copy(aim.clone().multiplyScalar(VIEWS.wide * fit()));
  else {
    const side = new THREE.Vector3().crossVectors(aim, UP).normalize();
    camera.position.copy(aim.clone().addScaledVector(side, -0.9).add(new THREE.Vector3(0, 0.5, 0)).normalize().multiplyScalar(26));
    flyTo(aim, VIEWS.wide * fit(), 3600);
  }
  controls.update();
  run();

  return {
    select, view, ride, exitRide, zoomBy, setCoverage, setPin, setShown, setFeatured,
    setInset(px) { inset = Math.max(0, px || 0); resize(); },
    setSpeed(x) { speed = x; if (x === 1) rate = 1; }, play(on) { playing = on; },
    now() { simMs = Date.now(); for (const s of sats) { s.ribbon?.clear(); s.prevPt = null; s.lastSample = null; } if (coverage) setCoverage([...coverage.paint]); },
    fullscreenTouch(on) { controls.touches = on ? { ONE: THREE.TOUCH.ROTATE, TWO: THREE.TOUCH.DOLLY_ROTATE } : { ONE: -1, TWO: THREE.TOUCH.DOLLY_ROTATE }; },
    get simMs() { return simMs; }, get speed() { return speed; }, get mode() { return mode; },
    get ids() { return sats.map((s) => s.id); },
  };
}
