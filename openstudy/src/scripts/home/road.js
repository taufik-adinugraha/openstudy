// The home page as a road (the owner, 31 December 2026: "road style for the whole homepage ... when people scroll, it goes to
// the road, not traditional scrolling up/down"). A small test first: the start, two stops and the arrival.
//
//   import { road } from "../scripts/home/road.js";
//   const r = road(canvas, { legs, lights, coast, grid });     // returns { dispose }
//
// THE READER DRIVES. The page scrolls the ordinary way; this only reads how far it has gone and puts the camera at that
// place on the road, so stopping stops it and scrolling back goes back. legs are the page's own tall blocks, one for the
// start, each stop and the arrival: q counts them (q = 1.5 is half way through the second), and every movement below is a
// number that depends on q. Small movements that run on time (the energy in the cable, the twinkle of windows) go on for
// a few seconds after the last scroll and then rest, so nothing keeps moving beside text a reader is reading.
//
// WHAT IS DATA AND WHAT IS NOT. The lit country on the horizon is NASA's Black Marble for 2025 (lights: [longitude, latitude,
// brightness], tools/road-lights.py) and the coastline's points (coast). The hundred cubes at the second stop are the
// electricity on the public grid (grid: { coal, gas, clean }, whole cubes that add to 100). The road, the hills, the town and
// the car are an illustration.
import * as THREE from "three";
import { makeCar } from "./road-car.js";

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (x, a, b) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const mix = (a, b, t) => a + (b - a) * t;
function rand(seed) {                                         // mulberry32: the same town on every visit
  return () => { seed |= 0; seed = (seed + 0x6d2b79f5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
// a smooth curve through [q, value] pairs that never overshoots them (Fritsch and Carlson's monotone cubic)
function curve(keys) {
  const n = keys.length, x = keys.map((k) => k[0]), y = keys.map((k) => k[1]), d = [], m = new Array(n);
  for (let i = 0; i < n - 1; i++) d.push((y[i + 1] - y[i]) / (x[i + 1] - x[i]));
  m[0] = d[0]; m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i]);
  return (q) => {
    if (q <= x[0]) return y[0]; if (q >= x[n - 1]) return y[n - 1];
    let i = 0; while (q > x[i + 1]) i++;
    const h = x[i + 1] - x[i], t = (q - x[i]) / h, t2 = t * t, t3 = t2 * t;
    return (2 * t3 - 3 * t2 + 1) * y[i] + (t3 - 2 * t2 + t) * h * m[i] + (-2 * t3 + 3 * t2) * y[i + 1] + (t3 - t2) * h * m[i + 1];
  };
}

// ── the road's line: d is the distance along it (metres, away from the reader, -z), roadX where it lies ──
const roadX = (d) => 11 * Math.sin(d / 41 + 0.4) + 4 * Math.sin(d / 19 + 2.2) - 7.5;
const roadA = (d) => Math.atan((roadX(d + 0.5) - roadX(d - 0.5)));       // its direction, turned from straight ahead
const LAMP = 20, HALF = 3.6, TOWN = 196, BAY = 284;
const bayOut = (d) => 10.5 * smooth(d, BAY - 13, BAY - 1) * (1 - smooth(d, BAY + 11, BAY + 22));   // the bay on the left, where the car charges
// the car keeps to the left lane, as traffic does here, and swings into the bay
const PARK = 288, carOff = (d) => -1.8 - 8.4 * smooth(d, PARK - 18, PARK - 1);
const at = (d, off, y = 0, v = new THREE.Vector3()) => { const a = roadA(d); return v.set(roadX(d) + off * Math.cos(a), y, -d + off * Math.sin(a)); };

const COMMON = `
  uniform float uCam, uTown, uFogK; uniform vec3 uFog; uniform vec4 uCar; uniform float uHead;
  float roadX(float d){ return 11.0 * sin(d / 41.0 + 0.4) + 4.0 * sin(d / 19.0 + 2.2) - 7.5; }
  float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float noise(vec2 p){ vec2 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y); }
  float lampOn(float d){ return smoothstep(uCam + 96.0, uCam + 58.0, d); }
  // the light the street lamps throw at (distance along, metres from the centre line); they stand on alternate sides
  float lampPool(float d, float off){ float s = 0.0;
    for (int i = -1; i <= 1; i++){ float k = floor(d / 20.0 + 0.5) + float(i), side = mod(k, 2.0) * 2.0 - 1.0;
      vec2 r = vec2((d - k * 20.0) * 0.8, off - side * 3.0); s += exp(-dot(r, r) / 22.0) * lampOn(k * 20.0); }
    return s; }
  float beam(vec2 p){ vec2 r = p - uCar.xy; float al = dot(r, uCar.zw), la = r.x * uCar.w - r.y * uCar.z, w = 1.0 + al * 0.17;
    return uHead * smoothstep(1.2, 5.0, al) * exp(-al / 15.0) * exp(-la * la / (w * w)); }
  vec3 fogged(vec3 c, float dist){ float f = 1.0 - exp(-pow(dist * uFogK, 1.6)); return mix(c, uFog, f); }`;
const OUT = `
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
`;                                                       // (each on its own line: three only reads an include there)

export function road(canvas, { legs, lights, coast, grid, onLeg, onLost }) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.08;
  const scene = new THREE.Scene(), FOG = new THREE.Color("#0e2023");
  scene.background = FOG.clone();
  const cam = new THREE.PerspectiveCamera(42, 1, 0.3, 1400);
  const U = { uCam: { value: 0 }, uTown: { value: 0 }, uFog: { value: FOG }, uFogK: { value: 1 / 165 }, uCar: { value: new THREE.Vector4(0, 0, 0, -1) }, uHead: { value: 1 }, uT: { value: 0 }, uPx: { value: 1 } };
  const share = (own = {}) => Object.assign({}, U, own);
  const R = rand(20261231);

  // ── light: what the car's paint reflects, a cool moon, and a little sky ──
  {
    const env = new THREE.Scene();
    env.add(new THREE.Mesh(new THREE.SphereGeometry(20, 24, 12), new THREE.MeshBasicMaterial({ color: 0x0c1a22, side: THREE.BackSide })));
    const panel = (w, h, x, y, z, c, k) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: new THREE.Color(c).multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); env.add(m); };
    panel(16, 5, 2, 13, 9, 0xe8fbff, 2.7); panel(9, 4, 13, 5, 2, 0x8fe6d8, 1.3); panel(18, 2, -4, 3, -16, 0xffc98a, 1.5);
    const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(env, 0.04).texture; pm.dispose(); scene.environmentIntensity = 0.62;
  }
  const moon = new THREE.DirectionalLight(0xbfe4ee, 1.15); moon.position.set(60, 90, 70); scene.add(moon);
  scene.add(new THREE.HemisphereLight(0x5e8f96, 0x0a1210, 0.62));

  const flare = (() => {                                      // a soft spot of light that reaches nothing inside its square
    const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
    for (const [k, a] of [[0, 1], [0.07, 0.8], [0.18, 0.4], [0.34, 0.14], [0.55, 0.04], [0.8, 0.006], [1, 0]]) g.addColorStop(k, `rgba(255,255,255,${a})`);
    x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
  })();
  const ADD = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending };

  // ── the sky: night, the Milky Way, the glow of the country ahead; a town's light rises into it and drowns the stars ──
  const sky = new THREE.Mesh(new THREE.SphereGeometry(900, 40, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: share({ uAhead: { value: 1 } }),
    vertexShader: `varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
    fragmentShader: `varying vec3 vD; uniform float uAhead; ${COMMON}
      void main(){ vec3 d = normalize(vD); float el = max(d.y, 0.0), az = atan(d.x, -d.z);
        vec3 c = mix(uFog, vec3(0.006, 0.013, 0.022), 1.0 - exp(-el * 5.5));
        float b = dot(d, normalize(vec3(0.62, 0.55, 0.30))), n = noise(d.xy * 7.0 + d.z * 5.0) * 0.6 + noise(d.yz * 17.0 + d.x * 9.0) * 0.4;
        float band = exp(-b * b / 0.03) * (0.35 + 0.9 * n) - exp(-b * b / 0.005) * 0.4 * n;
        c += vec3(0.046, 0.060, 0.080) * max(band, 0.0) * smoothstep(0.04, 0.3, el) * (1.0 - 0.93 * uTown);
        vec3 glow = vec3(0.62, 0.33, 0.10) * uAhead * exp(-el / 0.055) * exp(-az * az / 0.16) * 0.42 + vec3(0.34, 0.20, 0.085) * uTown * exp(-el / 0.19) * exp(-az * az / 1.5) * 0.44;
        if (d.y < 0.0) {                                             // below the horizon, beyond the hills: the sea, with the glow lying on it in streaks
          float s = noise(vec2(az * 26.0, 7.0 / (0.012 - d.y))) * 0.6 + noise(vec2(az * 80.0, 19.0 / (0.012 - d.y))) * 0.4;
          c = mix(uFog, vec3(0.0055, 0.0145, 0.0185), smoothstep(0.0, 0.03, -d.y)); glow *= exp(d.y * 26.0) * (0.12 + 0.75 * s * s); }
        c += glow;
        c += (hash(gl_FragCoord.xy) - 0.5) / 255.0;                  // (a grain too fine to see, so the dark sky has no steps)
        gl_FragColor = vec4(c, 1.0); ${OUT} }` }));
  sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);
  const stars = (() => {
    const N = 1500, p = new Float32Array(N * 3), a = new Float32Array(N * 2);
    for (let i = 0; i < N; i++) {
      const az = (R() - 0.5) * Math.PI * 1.5, el = Math.asin(0.03 + 0.97 * Math.pow(R(), 1.25)), r = 880;
      p.set([Math.sin(az) * Math.cos(el) * r, Math.sin(el) * r, -Math.cos(az) * Math.cos(el) * r], 3 * i); a.set([Math.pow(R(), 3.2), R()], 2 * i);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("aS", new THREE.BufferAttribute(a, 2));
    const m = new THREE.Points(g, new THREE.ShaderMaterial({ ...ADD, uniforms: share(),
      vertexShader: `attribute vec2 aS; uniform float uTown, uT, uPx; varying float vA; varying float vH; void main(){
        vA = (0.32 + 0.9 * aS.x) * smoothstep(uTown * 1.02 - 0.2, uTown * 1.02 + 0.02, aS.x + 0.02) * (0.86 + 0.14 * sin(uT * (1.5 + aS.y * 3.0) + aS.y * 60.0)); vH = aS.y;
        gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_PointSize = uPx * (1.5 + 2.6 * aS.x); }`,
      fragmentShader: `varying float vA, vH; void main(){ float d = length(gl_PointCoord - 0.5); if (d > 0.5) discard;
        gl_FragColor = vec4(mix(vec3(0.75, 0.88, 1.0), vec3(1.0, 0.86, 0.68), step(0.78, vH)) * vA * smoothstep(0.5, 0.08, d), 1.0); ${OUT} }` }));
    m.frustumCulled = false; m.renderOrder = -9; scene.add(m); return m;
  })();

  // ── far things that move with the reader, as a horizon does: three volcanoes, and the country itself ──
  const far = new THREE.Group(); scene.add(far);
  const cone = (x, z, h, w, seed) => {
    const g = new THREE.PlaneGeometry(1, 1, 72, 18), p = g.attributes.position, r = rand(seed), ph = [r() * 6, r() * 6, r() * 6];
    for (let i = 0; i < p.count; i++) {
      const u = p.getX(i) * 2, v = p.getY(i) + 0.5, a = Math.abs(u);
      let top = Math.pow(1 - a, 1.75) + 0.035 * Math.sin(u * 13 + ph[0]) * (1 - a) + 0.018 * Math.sin(u * 31 + ph[1]) * (1 - a);
      if (a < 0.055) top = Math.min(top, 0.9 + 0.012 * Math.sin(u * 90 + ph[2]));       // the crater's rim
      p.setXYZ(i, u * w, Math.max(0, top) * h * v, 0);
    }
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: share({ uH: { value: h } }), side: THREE.DoubleSide,
      vertexShader: `varying vec3 vP; varying vec2 vU; void main(){ vP = position; vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec3 vP; varying vec2 vU; uniform float uH; ${COMMON} void main(){
        float k = clamp(vP.y / uH, 0.0, 1.0), ridge = noise(vec2(vP.x * 0.32 + vP.y * 0.25, vP.y * 0.05)) * 0.6 + noise(vec2(vP.x * 0.9 - vP.y * 0.4, 3.0)) * 0.4;
        vec3 c = mix(uFog * 1.02, vec3(0.020, 0.043, 0.052) * (0.72 + 0.6 * ridge), smoothstep(0.0, 0.55, k));
        c += vec3(0.05, 0.085, 0.09) * smoothstep(0.965, 1.0, vU.y) * k; c += vec3(0.10, 0.055, 0.02) * uTown * exp(-k * 7.0);
        gl_FragColor = vec4(c, 1.0); ${OUT} }` }));
    m.position.set(x, -6, z); m.renderOrder = -7; far.add(m);
  };
  cone(-285, -470, 74, 175, 5); cone(-150, -520, 40, 125, 8); cone(330, -480, 88, 190, 12);

  const country = new THREE.Group(); scene.add(country);
  const K = 5, LON = 118, LAT = -11.2;                        // 5 units a degree; the map stands on its southern edge
  const land = (() => {
    const n = lights.length, m = coast.length, p = new Float32Array((n + m) * 3), a = new Float32Array((n + m) * 2);
    lights.forEach(([x, y, v], i) => { p.set([(x - LON) * K, (y - LAT) * K, 0], 3 * i); a.set([v, R()], 2 * i); });
    coast.forEach(([x, y], i) => { p.set([(x - LON) * K, (y - LAT) * K, 0], 3 * (n + i)); a.set([-1, R()], 2 * (n + i)); });
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("aS", new THREE.BufferAttribute(a, 2));
    const mat = new THREE.ShaderMaterial({ ...ADD, uniforms: share({ uScale: { value: 1 }, uCoast: { value: 0.5 }, uGain: { value: 1 } }),
      vertexShader: `attribute vec2 aS; uniform float uT, uPx, uScale, uCoast, uGain; varying vec3 vC; varying float vCore; void main(){
        float v = max(aS.x, 0.0), tw = 0.93 + 0.07 * sin(uT * 2.0 + aS.y * 50.0);
        vC = aS.x < 0.0 ? vec3(0.31, 0.85, 0.75) * uCoast : mix(vec3(0.95, 0.42, 0.10), vec3(1.0, 0.83, 0.52), smoothstep(0.25, 0.95, v)) * (0.35 + 1.1 * v) * tw * uGain;
        vCore = aS.x < 0.0 ? 0.0 : 1.0; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv;
        gl_PointSize = uPx * (aS.x < 0.0 ? 1.15 + 0.35 * uScale : (1.7 + 5.2 * v * v) * uScale); }`,
      fragmentShader: `varying vec3 vC; varying float vCore; void main(){ float d = length(gl_PointCoord - 0.5); if (d > 0.5) discard;
        float k = mix(smoothstep(0.5, 0.1, d), exp(-d * d * 46.0) * 1.25 + exp(-d * d * 11.0) * 0.36, vCore);
        gl_FragColor = vec4(vC * k, 1.0); ${OUT} }` });
    const pts = new THREE.Points(g, mat); pts.frustumCulled = false; pts.renderOrder = -6; country.add(pts); return mat.uniforms;
  })();

  // ── the ground: flat beside the road, rising into hills, drawn with a map's contour lines ──
  const ground = (() => {
    const g = new THREE.PlaneGeometry(360, 400, 120, 132).rotateX(-Math.PI / 2).translate(0, 0, -170);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: share(),
      vertexShader: `varying vec3 vW; varying float vH; ${COMMON}
        void main(){ vec4 w = modelMatrix * vec4(position, 1.0); float d = -w.z, rd = abs(w.x - roadX(d));
          float t = (d - ${TOWN}.0) / 78.0, b = (d - ${BAY + 8}.0) / 30.0, flatK = 1.0 - 0.93 * exp(-t * t * t * t) - 0.8 * exp(-b * b) * step(w.x, roadX(d));
          float n = noise(w.xz * 0.021 + 7.0) * 0.72 + noise(w.xz * 0.058 + 2.0) * 0.28;
          vH = max(flatK, 0.0) * smoothstep(11.0, 95.0, rd) * (3.0 + 27.0 * n * n * smoothstep(20.0, 120.0, rd) + 7.0 * n);
          w.y += vH; vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`,
      fragmentShader: `varying vec3 vW; varying float vH; ${COMMON}
        void main(){ vec3 N = normalize(cross(dFdx(vW), dFdy(vW))); float d = -vW.z, off = vW.x - roadX(d), dist = distance(vW, cameraPosition);
          float g = noise(mat2(0.79, 0.61, -0.61, 0.79) * vW.xz * 0.9) * 0.55 + noise(mat2(0.36, 0.93, -0.93, 0.36) * vW.xz * 4.3) * 0.45;
          vec3 c = mix(vec3(0.0105, 0.0215, 0.0195), vec3(0.018, 0.037, 0.035), clamp(vH / 16.0, 0.0, 1.0)) * (0.8 + 0.4 * g);
          c *= 0.62 + 0.75 * max(dot(N, normalize(vec3(0.5, 0.72, 0.48))), 0.0);
          float k = vH / 1.5 + 0.5, w = fwidth(k), li = 1.0 - smoothstep(0.0, 1.35, abs(fract(k - 0.5) - 0.5) / max(w, 1e-4));
          c += vec3(0.10, 0.30, 0.27) * li * 0.42 * (1.0 - smoothstep(0.35, 0.9, w)) * smoothstep(0.35, 1.2, vH);
          c += vec3(0.30, 0.185, 0.085) * lampPool(d, off) * 0.23 * (0.7 + 0.6 * g);
          c += vec3(0.24, 0.145, 0.06) * uTown * exp(-pow((d - ${TOWN + 14}.0) / 50.0, 2.0)) * exp(-pow(off / 62.0, 2.0)) * 0.23 * (0.6 + 0.8 * g);
          c += vec3(0.55, 0.66, 0.72) * beam(vW.xz) * 0.3 * (0.6 + 0.8 * g);
          gl_FragColor = vec4(fogged(c, dist), 1.0); ${OUT} }` }));
    m.frustumCulled = false; scene.add(m); return m;
  })();

  // ── the road: asphalt, its dashes, and an edge of light that takes the colour of the study it is passing ──
  {
    const D0 = -40, D1 = 640, N = D1 - D0 + 1, p = new Float32Array(N * 6), o = new Float32Array(N * 4), idx = [], v = new THREE.Vector3();
    for (let i = 0; i < N; i++) {
      const d = D0 + i, L = -HALF - bayOut(d);
      at(d, L, 0.02, v); p.set([v.x, v.y, v.z], 6 * i); at(d, HALF, 0.02, v); p.set([v.x, v.y, v.z], 6 * i + 3); o.set([L, d, HALF, d], 4 * i);
      if (i < N - 1) idx.push(2 * i, 2 * i + 1, 2 * i + 2, 2 * i + 2, 2 * i + 1, 2 * i + 3);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("aO", new THREE.BufferAttribute(o, 2)); g.setIndex(idx);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: share(), transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4,
      vertexShader: `attribute vec2 aO; varying vec2 vO; varying vec3 vW; void main(){ vO = aO; vW = position; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.0); }`,
      fragmentShader: `varying vec2 vO; varying vec3 vW; ${COMMON}
        float bay(float d){ return 10.5 * smoothstep(${BAY - 13}.0, ${BAY - 1}.0, d) * (1.0 - smoothstep(${BAY + 11}.0, ${BAY + 22}.0, d)); }
        void main(){ float off = vO.x, d = vO.y, dist = distance(vW, cameraPosition), g = 0.5 + (noise(mat2(0.79, 0.61, -0.61, 0.79) * vW.xz * 1.7) - 0.5) * 0.7 + (noise(mat2(0.36, 0.93, -0.93, 0.36) * vW.xz * 13.0) - 0.5) * 0.5 * (1.0 - smoothstep(6.0, 26.0, dist));
          vec3 mint = vec3(0.078, 0.68, 0.53), amber = vec3(0.86, 0.40, 0.06), violet = vec3(0.42, 0.25, 0.92);
          vec3 acc = mix(mix(mix(mint, amber, smoothstep(92.0, 142.0, d)), violet, smoothstep(244.0, 270.0, d)), mint, smoothstep(330.0, 390.0, d));
          vec3 c = vec3(0.0205, 0.0245, 0.0262) * (0.75 + 0.5 * g);
          float L = -${HALF} - bay(d), e = min(off - L, ${HALF} - off), aa = max(fwidth(off), 0.012);
          float dash = (1.0 - smoothstep(0.07, 0.07 + aa, abs(off))) * smoothstep(0.42, 0.40, abs(fract(d / 8.0) - 0.5) * 1.9) ;
          c += vec3(0.30, 0.31, 0.29) * dash * 0.55;
          float lit = 0.28 + 0.72 * smoothstep(uCam + 150.0, uCam + 40.0, d);
          float line = 1.0 - smoothstep(0.07, 0.07 + aa, abs(e - 0.30)), halo = exp(-pow(abs(e - 0.30) / 0.42, 1.2));
          c += acc * (line * 1.5 + halo * 0.24) * lit;
          float inBay = smoothstep(1.0, 3.0, bay(d)) * step(off, -${HALF}); c += violet * 0.012 * inBay;
          c += vec3(0.36, 0.235, 0.115) * lampPool(d, off) * 0.36 * (0.75 + 0.5 * g);
          c += vec3(0.62, 0.74, 0.80) * beam(vW.xz) * 0.42 * (0.75 + 0.5 * g);
          gl_FragColor = vec4(fogged(c, dist), smoothstep(640.0, 560.0, d)); ${OUT} }` }));
    m.frustumCulled = false; m.renderOrder = -1; scene.add(m);
  }

  // ── street lamps: they come on as the reader nears them ──
  {
    const first = -1, last = 27, n = last - first + 1;
    const pole = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.045, 0.075, 5.4, 8).translate(0, 2.7, 0), new THREE.MeshStandardMaterial({ color: 0x4b5a5c, roughness: 0.6, metalness: 0.4 }), n);
    const arm = new THREE.InstancedMesh(new THREE.BoxGeometry(1.5, 0.06, 0.09).translate(-0.62, 5.38, 0), pole.material, n);
    const p = new Float32Array(n * 3), a = new Float32Array(n), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), S = new THREE.Vector3(1, 1, 1), v = new THREE.Vector3();
    for (let i = 0; i < n; i++) {
      const k = first + i, d = k * LAMP, side = (((k % 2) + 2) % 2) * 2 - 1, out = side < 0 ? -HALF - bayOut(d) - 0.9 : HALF + 0.9;
      Q.setFromAxisAngle(Y, -roadA(d) + (side < 0 ? Math.PI : 0)); M4.compose(at(d, out, 0, v), Q, S); pole.setMatrixAt(i, M4); arm.setMatrixAt(i, M4);
      at(d, out - side * 1.3, 5.3, v); p.set([v.x, v.y, v.z], 3 * i); a[i] = d;
    }
    scene.add(pole, arm); pole.frustumCulled = arm.frustumCulled = false;
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("aD", new THREE.BufferAttribute(a, 1));
    const m = new THREE.Points(g, new THREE.ShaderMaterial({ ...ADD, uniforms: share({ uH: { value: 800 } }), vertexShader: `attribute float aD; varying float vA; uniform float uH; ${COMMON}
        void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); vA = (0.10 + 0.9 * lampOn(aD)) * exp(-pow(-mv.z * uFogK * 0.6, 1.6)); gl_Position = projectionMatrix * mv; gl_PointSize = clamp(uH * 2.5 * projectionMatrix[1][1] / -mv.z, 3.0, 260.0); }`,
      fragmentShader: `varying float vA; void main(){ float d = length(gl_PointCoord - 0.5); if (d > 0.5) discard; float e = 1.0 - d * 2.0;
        gl_FragColor = vec4(vec3(1.0, 0.74, 0.42) * (exp(-d * d * 420.0) * 2.4 + exp(-d * d * 46.0) * 0.34 * e) * vA, 1.0); ${OUT} }` }));
    m.frustumCulled = false; m.renderOrder = 4; scene.add(m); U.uLampH = m.material.uniforms.uH;
  }

  // ── the first stop's town: houses along the road, taller buildings behind, each window lit in its own turn ──
  const windowed = (mat, roof = false) => {
    mat.customProgramCacheKey = () => (roof ? "road-roof" : "road-wall");       // (three tells programs apart by the hook's text, which is the same for both)
    mat.onBeforeCompile = (s) => {
      s.uniforms.uTown = U.uTown; s.uniforms.uT = U.uT;
      s.vertexShader = s.vertexShader.replace("#include <common>", `#include <common>
        attribute vec4 aDim; varying vec3 vO; varying vec4 vDim; varying vec3 vNo;`).replace("#include <begin_vertex>", `#include <begin_vertex>
        vO = position; vDim = aDim; vNo = normal;`);
      if (roof) {
        s.fragmentShader = s.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vO; varying vec4 vDim; varying vec3 vNo; uniform float uTown, uT;")
          .replace("#include <color_fragment>", `#include <color_fragment>
          { float r = vO.y * vDim.y / 0.17, a = fwidth(r), f = fract(r), row = floor(r), along = abs(vNo.x) > abs(vNo.z) ? vO.z * vDim.z : vO.x * vDim.x;
            float t = along / 0.3 + mod(row, 2.0) * 0.5, b = fwidth(t), g = abs(fract(t) - 0.5) * 2.0, near = 1.0 - smoothstep(0.25, 0.7, max(a, b));
            diffuseColor.rgb *= mix(0.92, (0.62 + 0.5 * f) * (0.8 + 0.25 * smoothstep(0.05, 0.4, 1.0 - g)), near); }`)
          .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
          totalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, 0.62, 0.30) * uTown * 0.20 * exp(-vO.y * 2.2);`);
        return;
      }
      s.fragmentShader = s.fragmentShader.replace("#include <common>", `#include <common>
        varying vec3 vO; varying vec4 vDim; varying vec3 vNo; uniform float uTown, uT;
        float wh(vec3 p){ p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }`)
        .replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
        if (abs(vNo.y) < 0.5) {
          bool sx = abs(vNo.x) > 0.5; float wide = sx ? vDim.z : vDim.x, u = ((sx ? vO.z : vO.x) + 0.5) * wide, y = vO.y * vDim.y;
          float cw = wide / max(1.0, floor(wide / 1.7)), ch = vDim.y / max(1.0, floor(vDim.y / 2.5)); vec2 q = vec2(u / cw, y / ch), f = fract(q), id = floor(q);
          vec2 aw = fwidth(q) + 1e-3; float win = smoothstep(0.22 - aw.x, 0.22 + aw.x, f.x) * smoothstep(0.78 + aw.x, 0.78 - aw.x, f.x) * smoothstep(0.30 - aw.y, 0.30 + aw.y, f.y) * smoothstep(0.80 + aw.y, 0.80 - aw.y, f.y);
          win = mix(win, 0.28, smoothstep(0.35, 0.9, max(aw.x, aw.y)));
          float h = wh(vec3(id + vDim.w * 91.0, sx ? 7.0 : 3.0) + vNo.x + vNo.z), h2 = wh(vec3(id.yx + 11.0, vDim.w * 57.0));
          float on = smoothstep(h * 0.94, h * 0.94 + 0.05, uTown) * step(h2, 0.70);
          vec3 lc = h2 < 0.08 ? vec3(0.50, 0.76, 1.0) : mix(vec3(1.0, 0.44, 0.10), vec3(1.0, 0.68, 0.30), fract(h2 * 7.3));
          vec2 p = vec2((f.x - 0.22) / 0.56, (f.y - 0.30) / 0.50); float near = 1.0 - smoothstep(0.03, 0.09, max(aw.x, aw.y));      // the place inside the pane, 0..1
          float bars = min(smoothstep(0.018, 0.018 + aw.x * 2.0, abs(p.x - 0.5)), smoothstep(0.02, 0.02 + aw.y * 2.0, abs(p.y - 0.66)));
          float fold = 0.82 + 0.18 * sin(p.x * 34.0 + h * 20.0), cur = 1.0 - 0.45 * fold * step(0.4, fract(h * 29.0)) * (1.0 - smoothstep(0.16, 0.22, min(p.x, 1.0 - p.x)));
          float room = 0.55 + 0.75 * exp(-dot(p - vec2(0.3 + 0.4 * fract(h * 7.0), 0.85), p - vec2(0.3 + 0.4 * fract(h * 7.0), 0.85)) * 2.4);
          float pane = win * mix(1.0, bars * cur * room, near);
          totalEmissiveRadiance += lc * pane * on * (0.34 + 0.62 * fract(h * 13.0)) * (0.96 + 0.04 * sin(uT * 3.0 + h * 80.0)) * 1.5;
          vec2 o = max(abs(f - vec2(0.5, 0.55)) - vec2(0.28, 0.25), 0.0) * vec2(cw, ch); totalEmissiveRadiance += diffuseColor.rgb * lc * on * exp(-length(o) * 4.5) * (1.0 - win) * 0.16;
          diffuseColor.rgb *= 1.0 - 0.72 * win; float up = vO.y * vDim.y;
          diffuseColor.rgb *= (0.55 + 0.45 * smoothstep(0.0, 1.1, up)) * (0.55 + 0.45 * smoothstep(0.0, 0.7, vDim.y - up)); }        // darker at the foot and under the eaves
          totalEmissiveRadiance += diffuseColor.rgb * vec3(1.0, 0.60, 0.28) * uTown * 0.22 * exp(-vO.y * vDim.y / 3.2);`);
    };
    return mat;
  };
  const place = (geo, mat, list) => {                          // list: { x, y, z, a, w, h, d, c, s }
    const m = new THREE.InstancedMesh(geo, mat, list.length), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), c = new THREE.Color(), dim = new Float32Array(list.length * 4);
    list.forEach((b, i) => { M4.compose(new THREE.Vector3(b.x, b.y, b.z), Q.setFromAxisAngle(Y, b.a), new THREE.Vector3(b.w, b.h, b.d)); m.setMatrixAt(i, M4); m.setColorAt(i, c.set(b.c)); dim.set([b.w, b.h, b.d, b.s], 4 * i); });
    geo.setAttribute("aDim", new THREE.InstancedBufferAttribute(dim, 4)); m.frustumCulled = false; scene.add(m); return m;
  };
  {
    const walls = [], roofs = [], WALL = ["#8d8676", "#7d8078", "#99907c", "#6f7a78", "#87796a"], ROOF = ["#5a3226", "#663a2a", "#4c2f28", "#47525a"], v = new THREE.Vector3();
    for (const side of [-1, 1]) for (const [row, off0] of [9.5, 19.5, 31, 43.5, 57].entries()) for (let d = 140 + row * 4; d < 258; d += 8.6) {
      if (R() < 0.13 + row * 0.03 || (side < 0 && d > 246)) continue;
      const dd = d + (R() - 0.5) * 3.2, off = side * (off0 + 4.5 * smooth(d, 212, 230) + (R() - 0.5) * 3), w = 5 + R() * 2.4, dp = 5 + R() * 2.2, h = R() < 0.24 ? 5.4 : 2.9 + R() * 0.7;
      at(dd, off, 0, v); const a = -roadA(dd) + (R() - 0.5) * 0.16;
      walls.push({ x: v.x, y: 0, z: v.z, a, w, h, d: dp, c: WALL[Math.floor(R() * WALL.length)], s: R() });
      roofs.push({ x: v.x, y: h, z: v.z, a, w: w * 1.2, h: 1.5 + R() * 0.7, d: dp * 1.2, c: ROOF[Math.floor(R() * ROOF.length)], s: 0 });
    }
    const TALL = ["#55656a", "#4c5c66", "#66706c", "#5a5f6b"];
    for (let i = 0; i < 62; i++) {
      const side = R() < 0.62 ? 1 : -1, d = 205 + R() * 92, off = side * (30 + R() * 74), h = 9 + 30 * Math.pow(R(), 1.7) * smooth(d, 196, 244), w = 7 + R() * 6, dp = 7 + R() * 6;
      if (side < 0 && d > 240 && off > -58) continue;
      at(d, off, 0, v); walls.push({ x: v.x, y: 0, z: v.z, a: -roadA(d) + (R() - 0.5) * 0.3, w, h, d: dp, c: TALL[Math.floor(R() * TALL.length)], s: R() });
    }
    place(new THREE.BoxGeometry(1, 1, 1).translate(0, 0.5, 0), windowed(new THREE.MeshLambertMaterial({ color: 0xffffff })), walls);
    place(new THREE.ConeGeometry(Math.SQRT1_2, 1, 4).rotateY(Math.PI / 4).translate(0, 0.5, 0), windowed(new THREE.MeshLambertMaterial({ color: 0xffffff, flatShading: true }), true), roofs);
  }

  // ── coconut palms beside the road ──
  {
    const pos = [], nor = [], col = [], leaf = [];
    const add = (g, c) => { const q = g.index ? g.toNonIndexed() : g; q.computeVertexNormals(); const P = q.attributes.position.array, N = q.attributes.normal.array; for (let i = 0; i < P.length; i += 3) { pos.push(P[i], P[i + 1], P[i + 2]); nor.push(N[i], N[i + 1], N[i + 2]); col.push(...c); const l = q.attributes.aL?.array; leaf.push(l ? l[(i / 3) * 2] : -1, l ? l[(i / 3) * 2 + 1] : 0); } };
    const bend = (y) => 0.021 * y * y, trunk = new THREE.CylinderGeometry(0.1, 0.2, 7.4, 6, 7, true).translate(0, 3.7, 0), tp = trunk.attributes.position;
    for (let i = 0; i < tp.count; i++) tp.setX(i, tp.getX(i) + bend(tp.getY(i)));
    add(trunk, [0.13, 0.12, 0.10]);
    for (let k = 0; k < 11; k++) {
      const an = (k / 11) * Math.PI * 2 + (k % 2) * 0.2, up = k % 2 ? 0.9 : 0.35, len = 3.1 + (k % 3) * 0.3, g = new THREE.PlaneGeometry(1, 1, 8, 2), p = g.attributes.position, L = new Float32Array(p.count * 2);
      for (let i = 0; i < p.count; i++) {
        const t = p.getX(i) + 0.5, s = p.getY(i) * 2, w = 0.72 * Math.sin(Math.PI * Math.min(1, t * 0.93 + 0.07)) * (1 - 0.35 * t), r = t * len;
        const y = up * r * 0.62 - 0.27 * r * r - Math.abs(s) * w * 0.55, x = r * Math.cos(an) - s * w * Math.sin(an), z = r * Math.sin(an) + s * w * Math.cos(an);
        p.setXYZ(i, bend(7.4) + x, 7.35 + y, z); L.set([t, s], 2 * i);
      }
      g.setAttribute("aL", new THREE.BufferAttribute(L, 2));
      add(g, [0.075, 0.15, 0.115]);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute("normal", new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute("color", new THREE.Float32BufferAttribute(col, 3)); g.setAttribute("aL", new THREE.Float32BufferAttribute(leaf, 2));
    const list = [], v = new THREE.Vector3();
    for (let i = 0; i < 118; i++) {
      const d = -6 + R() * 470, side = R() < 0.5 ? -1 : 1, off = side * (7.5 + 26 * Math.pow(R(), 1.6));
      if ((d > 142 && d < 262 && Math.abs(off) > 8.2 && R() < 0.75) || (side < 0 && d > BAY - 30 && d < BAY + 34)) continue;
      if ((d < 46 && Math.abs(off) < 15 - d * 0.12) || (d > 116 && d < 176) || (d > 306 && d < 372 && Math.abs(off) < 15)) continue;           // (none so near the camera that it fills the picture)
      at(d, off, 0, v); list.push([v.clone(), R() * 6.28, 0.72 + R() * 0.55]);
    }
    for (const [d, off, s] of [[BAY + 27, -21, 1.15], [BAY + 31, -15, 0.95], [BAY + 25, -26.5, 1.0], [44, 9.4, 0.95], [52, 11.6, 0.8], [47, -9.4, 1.0]]) list.push([at(d, off), R() * 6.28, s]);
    const mat = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
    mat.onBeforeCompile = (f) => {
      f.vertexShader = f.vertexShader.replace("#include <common>", "#include <common>\nattribute vec2 aL; varying vec2 vL;").replace("#include <begin_vertex>", "#include <begin_vertex>\nvL = aL;");
      f.fragmentShader = f.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec2 vL;").replace("#include <color_fragment>", `#include <color_fragment>
        if (vL.x >= 0.0) { float s = abs(vL.y), r = vL.x * 19.0 - s * 2.6, w = fwidth(r), k = abs(fract(r) - 0.5) * 2.0;            // each leaflet narrows to its tip
          if (w < 0.8 && s > 0.1 && k > 1.02 - 0.72 * (s - 0.1)) discard;
          diffuseColor.rgb *= 0.72 + 0.5 * s + 0.35 * smoothstep(0.12, 0.0, s); }`);
    };
    const m = new THREE.InstancedMesh(g, mat, list.length), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0);
    list.forEach(([p, a, s], i) => { m.setMatrixAt(i, M4.compose(p, Q.setFromAxisAngle(Y, a), new THREE.Vector3(s, s, s))); }); m.frustumCulled = false; scene.add(m);
  }
  scene.fog = new THREE.FogExp2(FOG, 1 / 190);

  // ── the car, and the second stop: a charger, a wall of a hundred cubes, one for each percent of the grid's electricity ──
  const car = makeCar(flare); scene.add(car.group);
  const pose = (d) => { const a = at(d - 0.4, carOff(d - 0.4)), b = at(d + 0.4, carOff(d + 0.4)); car.group.position.set((a.x + b.x) / 2, 0.02, (a.z + b.z) / 2); car.group.rotation.y = Math.atan2(-(b.z - a.z), b.x - a.x); };
  const stop2 = new THREE.Group(); scene.add(stop2);
  const wall = { mesh: null, n: 100 };
  let cable, beads;
  {
    pose(PARK); car.group.updateMatrixWorld(true);
    const port = car.port.clone().applyMatrix4(car.group.matrixWorld);
    // the wall stands beyond the car and faces the reader
    const W = at(BAY + 17, -15), eye = at(BAY - 4, 2.8), face = Math.atan2(eye.x - W.x, eye.z - W.z);
    const s = 0.5, gap = 0.075, q = s + gap, sh = new THREE.Shape(), r = 0.08, h = s / 2 - r;
    sh.moveTo(-h, -s / 2); sh.lineTo(h, -s / 2); sh.quadraticCurveTo(s / 2, -s / 2, s / 2, -h); sh.lineTo(s / 2, h); sh.quadraticCurveTo(s / 2, s / 2, h, s / 2); sh.lineTo(-h, s / 2); sh.quadraticCurveTo(-s / 2, s / 2, -s / 2, h); sh.lineTo(-s / 2, -h); sh.quadraticCurveTo(-s / 2, -s / 2, -h, -s / 2);
    const cube = new THREE.ExtrudeGeometry(sh, { depth: s * 0.8, bevelEnabled: true, bevelThickness: 0.04, bevelSize: 0.03, bevelSegments: 2, curveSegments: 4 });
    const mat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.42, metalness: 0.15, emissive: 0xffffff, emissiveIntensity: 1 });
    mat.onBeforeCompile = (f) => { f.fragmentShader = f.fragmentShader.replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n totalEmissiveRadiance = diffuseColor.rgb * 0.5;"); };
    const m = new THREE.InstancedMesh(cube, mat, 100), c = new THREE.Color(), COL = { coal: "#D9A746", gas: "#66788F", clean: "#5ABE86" };
    for (let i = 0; i < 100; i++) m.setColorAt(i, c.set(i < grid.coal ? COL.coal : i < grid.coal + grid.gas ? COL.gas : COL.clean));
    m.frustumCulled = false; m.position.set(W.x, 0.55, W.z); m.rotation.y = face; stop2.add(m); wall.mesh = m; wall.q = q;
    const plinth = new THREE.Mesh(new THREE.BoxGeometry(10 * q + 0.5, 0.3, 1.1), new THREE.MeshStandardMaterial({ color: 0x2a3538, roughness: 0.6, metalness: 0.3 })); plinth.position.set(W.x, 0.15, W.z); plinth.rotation.y = face; stop2.add(plinth);
    const glow = new THREE.Mesh(new THREE.PlaneGeometry(15, 13), new THREE.MeshBasicMaterial({ map: flare, color: 0x8a5a1c, ...ADD, opacity: 0.55, fog: false })); glow.position.set(W.x - Math.sin(face) * 1.2, 3.2, W.z - Math.cos(face) * 1.2); glow.rotation.y = face; stop2.add(glow); wall.glow = glow;
    // the charger, between the wall and the car
    const C = port.clone().lerp(W, 0.40); C.y = 0; const ch = new THREE.Group(); ch.position.copy(C); ch.rotation.y = Math.atan2(eye.x - C.x, eye.z - C.z); stop2.add(ch);
    const post = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 0.42, bevelEnabled: true, bevelThickness: 0.05, bevelSize: 0.04, bevelSegments: 3, curveSegments: 6 }), new THREE.MeshStandardMaterial({ color: 0xdfe8ea, roughness: 0.4, metalness: 0.3 }));
    post.scale.set(1.35, 3.5, 1); post.position.set(0, 0.95, -0.2); ch.add(post);
    const scr = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.46), new THREE.MeshBasicMaterial({ color: 0x0c1a1d })); scr.position.set(0, 1.42, 0.285); ch.add(scr);
    const led = new THREE.Mesh(new THREE.PlaneGeometry(0.42, 0.055), new THREE.MeshBasicMaterial({ color: 0x9b84ff })); led.position.set(0, 1.08, 0.286); ch.add(led);
    const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: flare, color: 0x8a72ff, ...ADD, opacity: 0.5, fog: false })); halo.position.set(0, 1.1, 0.5); halo.scale.setScalar(2.1); ch.add(halo);
    const side = new THREE.Vector3(0.36, 1.0, 0.1).applyAxisAngle(new THREE.Vector3(0, 1, 0), ch.rotation.y).add(C);
    const mid = side.clone().lerp(port, 0.5); mid.y = 0.16;
    const foot = new THREE.Vector3(W.x, 0.32, W.z).lerp(new THREE.Vector3(C.x, 0.32, C.z), 0.12), low = foot.clone().lerp(C, 0.5); low.y = 0.09;
    const line = new THREE.CatmullRomCurve3([foot, low, new THREE.Vector3(C.x, 0.12, C.z).lerp(side, 0.5).setY(0.14), side, mid, port], false, "centripetal");
    cable = new THREE.Mesh(new THREE.TubeGeometry(line, 90, 0.045, 8), new THREE.MeshStandardMaterial({ color: 0x1b2427, roughness: 0.5, emissive: 0x2aa6c8, emissiveIntensity: 0.35 })); stop2.add(cable);
    const N = 11, g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(new Float32Array(N * 3), 3));
    const bm = new THREE.Points(g, new THREE.ShaderMaterial({ ...ADD, uniforms: share({ uOn: { value: 0 }, uH: { value: 800 } }), vertexShader: `uniform float uH; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = uH * 0.34 * projectionMatrix[1][1] / -mv.z; }`,
      fragmentShader: `uniform float uOn; void main(){ float d = length(gl_PointCoord - 0.5); if (d > 0.5) discard; gl_FragColor = vec4(vec3(0.35, 0.88, 1.0) * (exp(-d * d * 60.0) * 1.7 + exp(-d * d * 14.0) * 0.3) * uOn, 1.0); ${OUT} }` }));
    bm.frustumCulled = false; bm.renderOrder = 6; stop2.add(bm); beads = { line, N, pos: g.attributes.position, U: bm.material.uniforms };
  }
  const dummy = new THREE.Object3D();
  const setWall = (k) => {                                     // k 0..1: the cubes arrive from the bottom row up
    for (let i = 0; i < 100; i++) {
      const col = i % 10, row = Math.floor(i / 10), t = clamp((k * 1.35 - i / 100) / 0.35), e = 1 - Math.pow(1 - t, 3);
      dummy.position.set((col - 4.5) * wall.q, row * wall.q + (1 - e) * 2.4, 0); dummy.scale.setScalar(Math.max(0.0001, e)); dummy.updateMatrix(); wall.mesh.setMatrixAt(i, dummy.matrix);
    }
    wall.mesh.instanceMatrix.needsUpdate = true; wall.glow.material.opacity = 0.5 * k;
  };

  // ── the journey: every number against q (0 start, 1 the town, 2 the charger, 3 the arrival, 4 its end) ──
  const J = {
    d: curve([[0, 0], [0.3, 12], [1.0, 104], [1.18, 122], [1.62, 143], [2.0, 252], [2.18, BAY - 5.5], [2.64, BAY - 3.5], [3.0, 356], [3.35, 398], [4, 410]]),
    h: curve([[0, 3.3], [0.3, 3.4], [0.9, 4.6], [1.18, 10.5], [1.62, 13.5], [2.0, 3.6], [2.14, 2.7], [2.64, 2.9], [3.0, 7], [3.4, 17], [4, 18]]),
    off: curve([[0, 1.3], [1, 1.2], [1.3, -1.5], [1.7, -1.5], [2.0, 1.4], [2.16, 2.8], [2.64, 2.8], [3, 0.6], [4, 0]]),
    look: curve([[0, 0], [1.0, 0], [1.2, 0.12], [1.62, 0.17], [1.92, 0], [2.02, -0.12], [2.2, -0.84], [2.62, -0.86], [2.93, 0], [4, 0]]),   // turned right (+) or left (-) of the way ahead
    tip: curve([[0, 0.045], [0.3, 0.02], [1.0, -0.05], [1.2, -0.12], [1.62, -0.13], [2.0, -0.03], [2.16, -0.005], [2.62, 0.0], [3.0, 0.03], [3.5, 0.06], [4, 0.06]]),  // tipped up (+) or down (-)
    car: curve([[0, 13.5], [0.3, 29], [1.0, 138], [1.2, 166], [1.62, 205], [1.98, 268], [2.12, PARK], [4, PARK]]),
    town: curve([[0.55, 0], [0.98, 0.12], [1.2, 0.42], [1.5, 1], [1.75, 1], [2.05, 0.3], [2.3, 0.12], [3, 0]]),
    gauge: curve([[2.13, 0], [2.24, 1], [2.72, 1], [2.86, 0]]), charge: curve([[2.18, 0.04], [2.62, 1]]), wall: curve([[1.97, 0], [2.2, 1]]), plug: curve([[2.12, 0], [2.2, 1]]),
    tilt: curve([[0, 48], [1, 46], [2.8, 48], [3.42, 74], [4, 76]]), away: curve([[0, 430], [1, 400], [2, 380], [2.9, 360], [3.42, 226], [4, 216]]), up: curve([[0, 9], [2.8, 9], [3.42, -4], [4, -6]]),
    sx: () => 0,                                             // the picture moved right (+) or left (-), in widths, to leave the words their side (size)
    sy: () => 0,                                             // the same on a tall screen, moved down (+) or up (-), in heights: there the words stand below the picture (size)
    gold: curve([[0, 1], [3, 1.05], [3.42, 1.25], [4, 1.25]]),
  };
  let W = 0, H = 0, tall = false, dpr = Math.min(window.devicePixelRatio || 1, 2), q = 0, target = 0, clock = 0, lastScroll = 0, last = 0, raf = 0, dead = false, slow = 0.016, seen = 0;
  const LOW = Math.min(1.15, dpr);
  const pixels = () => { renderer.setPixelRatio(dpr); renderer.setSize(W, H, false); U.uPx.value = dpr * clamp(H / 780, 0.85, 1.4); U.uLampH.value = beads.U.uH.value = H * dpr * 0.5; };
  const tops = () => { const y = window.scrollY; return legs.map((l) => l.getBoundingClientRect().top + y); };
  let T = [], E = 0;
  function size() {
    W = canvas.clientWidth; H = canvas.clientHeight; if (!W || !H) return;
    tall = W / H < 0.95; cam.aspect = W / H;
    cam.fov = tall ? clamp(2 * THREE.MathUtils.radToDeg(Math.atan(Math.tan(THREE.MathUtils.degToRad(18.5)) / (W / H))), 42, 68) : 2 * THREE.MathUtils.radToDeg(Math.atan(Math.tan(THREE.MathUtils.degToRad(21)) / clamp(W / H / 1.75, 0.62, 1)));     // (a squarer screen sees wider, so the picture and the words both fit)
    dpr = Math.min(dpr, Math.max(1, Math.sqrt(3.4e6 / (W * H)))); pixels();                 // (a large screen needs no more than this many pixels)
    if (tall) {                                                // each stop's picture stands in the middle of what its words leave free; the last number is where its subject lies
      const mid = (i, own) => { const p = legs[i].querySelector(".panel"), f = p?.firstElementChild ? [...p.children].find((c) => c.offsetHeight) : null; return f ? clamp((p.offsetTop + p.offsetTop + f.offsetTop) / 2 / H - 0.5 + own, -0.32, 0.1) : -0.12; };
      const lead = legs[0].querySelector(".lead"), s = lead ? clamp((lead.offsetParent.offsetTop + lead.offsetTop + lead.offsetHeight) / H - 0.415, 0.1, 0.21) : 0.15;       // at the start the words are above and the country begins under them
      const a = mid(1, 0.066), b = mid(2, -0.026), c = mid(3, -0.02); J.sy = curve([[0, s], [0.4, 0.08], [1.05, a], [1.65, a], [2.12, b], [2.65, b], [3.05, c], [4, c]]);
    }
    else { const p = legs[2].querySelector(".panel"), x = p ? clamp((p.offsetLeft - 24) / 2 / W - 0.49, -0.3, 0) : -0.17; J.sx = curve([[0, 0.15], [0.12, 0.15], [0.6, 0.03], [1.1, 0.135], [1.7, 0.135], [2.05, -0.02], [2.18, x], [2.65, x], [2.95, 0], [4, 0]]); }     // the second stop's picture stands in the middle of the space left of its words
    T = tops(); E = T[T.length - 1] + legs[legs.length - 1].offsetHeight; read(); if (last) draw(); wake();
  }
  // where the reader is, in legs: a leg's own top at the top of the window is a whole number
  function read() {
    const y = window.scrollY, n = T.length; let v = 0;
    if (n) { const top = Math.max(0, T[0]); if (y <= top) v = 0; else { v = n; for (let i = 0; i < n; i++) { const a = i ? T[i] : top, b = i < n - 1 ? T[i + 1] : E; if (y < b) { v = i + (y - a) / (b - a); break; } } } }
    target = Math.max(0, v);
  }
  const eye = new THREE.Vector3(), aim = new THREE.Vector3();
  function draw() {
    const d = J.d(q), h = J.h(q), k = tall ? 1 : 0, cd = J.car(q) + 4 * k * (1 - smooth(q, 0, 0.5)), parked = smooth(q, 2.0, 2.12);
    at(d, J.off(q), h + 1.2 * k * (1 - parked), eye); cam.position.copy(eye);
    const a = roadA(d + 16) * 0.72 + J.look(q) * (tall ? 0.94 : 1), t = J.tip(q);
    aim.set(eye.x + Math.sin(a) * 50, eye.y + Math.tan(t) * 50, eye.z - Math.cos(a) * 50); cam.lookAt(aim);
    const sx = tall ? 0 : J.sx(q), sy = tall ? J.sy(q) : 0;
    cam.setViewOffset(W, H, -sx * W, -sy * H, W, H); cam.updateProjectionMatrix();
    U.uCam.value = d; U.uTown.value = J.town(q); U.uT.value = clock;
    sky.position.copy(eye); stars.position.copy(eye); sky.material.uniforms.uAhead.value = 1 - 0.55 * smooth(q, 3, 3.5);
    const cell = 3; ground.position.set(Math.round(eye.x / cell) * cell, 0, Math.round((eye.z + 60) / cell) * cell);
    far.position.set(eye.x * 0.86, 0, eye.z); far.visible = q < 3.9;
    const fit = Math.max(1, 122 / (Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)) * cam.aspect * 226));     // on a narrow screen the country stands further off, so all of it fits
    country.position.set(eye.x + Math.sin(a) * 40 * smooth(q, 2.9, 3.3), J.up(q) + (eye.y - 3) * 0.9, eye.z - J.away(q) * mix(1, fit, smooth(q, 2.9, 3.4)));
    country.rotation.x = -THREE.MathUtils.degToRad(90 - J.tilt(q)); land.uScale.value = mix(0.62, 1.18, smooth(q, 2.8, 3.45)) * (tall ? mix(0.82, 0.6, smooth(q, 2.8, 3.45)) : 1); land.uCoast.value = mix(0.34, 0.62, smooth(q, 2.8, 3.45)); land.uGain.value = J.gold(q);
    country.visible = true;
    pose(cd); const dir = car.group.rotation.y; U.uCar.value.set(car.group.position.x, car.group.position.z, Math.cos(dir), -Math.sin(dir)); U.uHead.value = 1 - parked;
    car.set({ roll: cd, charge: J.charge(q), gauge: J.gauge(q), lamps: 1 - 0.7 * parked, tail: 0.62 - 0.45 * parked, face: eye });
    stop2.visible = q > 1.9 && q < 3.05;
    if (stop2.visible) {
      setWall(J.wall(q)); const on = J.plug(q); cable.visible = on > 0.02; beads.U.uOn.value = on;
      for (let i = 0; i < beads.N; i++) { beads.line.getPointAt((i / beads.N + clock * 0.11 + q * 0.9) % 1, aim); beads.pos.setXYZ(i, aim.x, aim.y, aim.z); } beads.pos.needsUpdate = true;
    }
    renderer.render(scene, cam);
  }
  const REST = 4500;                                           // milliseconds the small movements go on after the last scroll
  function frame(now) {
    raf = 0; if (dead) return;
    const dt = clamp((now - last) / 1000, 0, 0.06); last = now;       // (never less than nothing: a frame's time can be older than the scroll that asked for it)
    q += (target - q) * (1 - Math.exp(-dt * 7.5)); if (Math.abs(target - q) < 0.0002) q = target;
    const idle = now - lastScroll; clock += dt * clamp((REST - idle) / 900);
    draw(); onLeg?.(q);
    // a phone that cannot keep up gets fewer pixels, then fewer still, rather than a stutter
    if (++seen > 20) { slow = slow * 0.96 + dt * 0.04; if (seen > 70 && slow > 0.028 && dpr > LOW) { dpr = Math.max(LOW, dpr * 0.8); seen = 0; slow = 0.016; pixels(); draw(); } }        // (a canvas that changes size is emptied, so it is drawn again at once)
    if (q !== target || idle < REST) wake();
  }
  const wake = () => { if (!raf && !dead && !document.hidden) { raf = requestAnimationFrame(frame); } };
  const onScroll = () => { if (!raf) { last = performance.now(); seen = 0; } lastScroll = performance.now(); read(); wake(); };
  const onShow = () => { if (!document.hidden) { last = performance.now(); wake(); } };
  const ro = new ResizeObserver(size); ro.observe(canvas); ro.observe(document.body);
  const lost = (e) => { e.preventDefault(); if (!dead) onLost?.(); }; canvas.addEventListener("webglcontextlost", lost);      // a phone short of memory can take the picture away: the page then goes back to its list
  addEventListener("scroll", onScroll, { passive: true }); document.addEventListener("visibilitychange", onShow);
  // every stop is made ready before the first picture (the charger's things are drawn once, unseen), so none makes the reader wait
  setWall(0); renderer.compile(scene, cam); size(); q = 2.4; draw();
  lastScroll = last = performance.now(); q = target; draw(); wake(); document.fonts?.ready.then(() => dead || size());
  return {
    get q() { return q; }, info: () => ({ dpr, slow, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles }),
    jump(v) { q = target = v; draw(); onLeg?.(q); },
    dispose() { dead = true; canvas.removeEventListener("webglcontextlost", lost); cancelAnimationFrame(raf); ro.disconnect(); removeEventListener("scroll", onScroll); document.removeEventListener("visibilitychange", onShow);
      scene.traverse((o) => { o.geometry?.dispose?.(); for (const m of [].concat(o.material ?? [])) m.dispose?.(); }); renderer.dispose(); },
  };
}
