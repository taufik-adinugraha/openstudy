// The home page as a road (the owner, 31 December 2026: "road style for the whole homepage"; then, of the first test, a glossy
// and shiny look, and "once scrolled let it drive/move to destination, dont stop midway").
//
//   import { road } from "../scripts/home/road.js";
//   const r = road(canvas, { drive, panels, lights, country, grid, harvest, seasons, felled, end, onLeg, onLost });     // returns { dispose, settle, info, size }
//
// THE READER CHOOSES A DIRECTION, THE CAR DRIVES THERE. drive (road-drive.js) turns a scroll, a swipe or a key into one whole
// journey to the next stop. This asks it where the car is, q, and draws that place: q = 0 the start, 1 light at night, 2
// electric cars, 3 rice, 4 fire, 5 forest (road-stops.js), 6 the wall of all studies; every movement below is a number that depends on q. What happens at a
// stop once the car is there (windows light, the cubes land, the battery fills) runs on time and ends by itself; a few seconds
// after that nothing moves beside the text.
//
// THE LOOK (road-look.js): the site's own dark theme. Matt, rounded houses and trees under a low moon, distance fading into dark
// air, and only the thing a stop is about polished, under studio lamps. A few windows are lit all along the road; at the first
// stop the rest of the town's come on.
//
// WHAT IS DATA AND WHAT IS NOT. Indonesia stands in the sky as a constellation (road-stars.js): its warm stars are NASA's Black
// Marble for 2025 (lights: [longitude, latitude, brightness], tools/road-lights.py), its pale ones lie on Natural Earth's coasts
// (country, tools/road-country.py). The hundred cubes at the charger are the shares of the public grid that the study counts
// (grid); the sheaves (harvest), the flames (seasons) and the stumps (felled) are the other studies' own counts. The rest of the sky, the hills, the town and the car are an illustration.
//
// THE END: the road ends in a circle, and the wall of all studies (road-wall.js, on the page) stands on its far edge. end() says
// where the wall stands on the screen, in pixels from the top: { from: where its place begins, top, foot }.
import * as THREE from "three";
import { makeCar } from "./road-car.js";
import { constellation } from "./road-stars.js";
import { fire, forest, rice, tree } from "./road-stops.js";
import { AMBER, CLEAN, COAL, DARK, GAS, INK, MINT, Pile, VIOLET, clamp, curve, lacquer, lin, mix, rand, roundBox, satin, smooth, studio } from "./road-look.js";

// ── the road's line: d is the distance along it (metres, away from the reader, -z), roadX where it lies ──
const near1 = (q, i, w) => 1 - smooth(Math.abs(q - i), 0, w);           // 1 at stop i, gone w before and after it
const roadX = (d) => 11 * Math.sin(d / 41 + 0.4) + 4 * Math.sin(d / 19 + 2.2) - 7.5;
const roadA = (d) => Math.atan((roadX(d + 0.5) - roadX(d - 0.5)));       // its direction, turned from straight ahead
const HALF = 3.6, LAMP = 20, TOWN = 196, BAY = 284, PARK = 288, RICE = 384, FIRE = 506, WOOD = 628, END = 772, DISC = 13, LAST = 6;      // (RICE, FIRE and WOOD: where the reader stops for them)
// the scenes of those three: how far on, how far to the right (+) or left (-), and the land kept flat for them
const SCENES = [[3, RICE + 27, 16.5], [4, FIRE + 29, -16], [5, WOOD + 30, 19]].map(([q, d, off]) => ({ q, d, off, side: Math.sign(off), pull: { 3: 9, 4: 8, 5: 10 }[q] }));       // (pull: how much further back a tall, narrow screen stands)
const bayOut = (d) => 10.5 * smooth(d, BAY - 24, BAY - 4) * (1 - smooth(d, BAY + 14, BAY + 44));        // the bay on the left, where the car charges
// the car keeps to the left lane, as traffic does here, swings into the bay and out of it again
const carOff = (d) => -1.8 * (1 - smooth(d, END - 40, END - 4)) - 8.2 * smooth(d, PARK - 30, PARK - 2) * (1 - smooth(d, PARK + 2, PARK + 38));
const at = (d, off, y = 0, v = new THREE.Vector3()) => { const a = roadA(d); return v.set(roadX(d) + off * Math.cos(a), y, -d + off * Math.sin(a)); };

// ── the land: flat beside the road, rising into soft hills ──
const hash = (x, y) => { let a = (x * 123.34) % 1, b = (y * 456.21) % 1; a = a < 0 ? a + 1 : a; b = b < 0 ? b + 1 : b; const s = a * (a + 45.32) + b * (b + 45.32); a += s; b += s; return (((a * b) % 1) + 1) % 1; };
const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = smooth(x - i, 0, 1), v = smooth(y - j, 0, 1); return mix(mix(hash(i, j), hash(i + 1, j), u), mix(hash(i, j + 1), hash(i + 1, j + 1), u), v); };
const FOOT = -0.3;                                            // the land lies this much under the road, which is a slab
function height(x, d) {
  const off = x - roadX(d), rd = Math.abs(off), t = (d - TOWN) / 80, b = (d - BAY - 12) / 42, shore = smooth(d + 0.12 * Math.abs(x), END - 44, END + 4); let own = 1; for (const s of SCENES) own *= 1 - 0.97 * Math.exp(-(((d - s.d) / 36) ** 4)) * smooth(off * s.side, 0, 8) * (1 - smooth(off * s.side, 62, 96));
  const cape = d < END ? rd : Math.hypot(x - roadX(END), d - END), flat = Math.max(0, 1 - 0.95 * Math.exp(-(t ** 4)) - (off < 0 ? 0.92 * Math.exp(-b * b) : 0)), n = noise(x * 0.019 + 7, d * 0.019 + 3) * 0.8 + noise(x * 0.047 + 2, d * 0.047) * 0.2;
  return FOOT + flat * own * smooth(rd, 13, 80) * (2.5 + 30 * n * n * smooth(rd, 18, 115) + 5 * n) * (1 - shore) - 2.2 * shore * smooth(cape, 15, 27);
}

const NOISE = `
  float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  float noise(vec2 p){ vec2 i = floor(p), f = fract(p), u = f * f * (3.0 - 2.0 * f);
    return mix(mix(hash(i), hash(i + vec2(1, 0)), u.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), u.x), u.y); }`;
const LIGHTS = `
  uniform float uN, uCam, uTown; uniform vec4 uCar;
  float roadX(float d){ return 11.0 * sin(d / 41.0 + 0.4) + 4.0 * sin(d / 19.0 + 2.2) - 7.5; }
  // the light the street lamps throw at (distance along, metres from the centre line); they stand on alternate sides
  float lampPool(float d, float off){ float s = 0.0;
    for (int i = -1; i <= 1; i++){ float k = floor(d / 20.0 + 0.5) + float(i), side = mod(k, 2.0) * 2.0 - 1.0;
      vec2 r = vec2((d - k * 20.0) * 0.8, off - side * 3.0); s += exp(-dot(r, r) / 24.0); }
    return s * uN; }
  float beam(vec2 p){ vec2 r = p - uCar.xy; float al = dot(r, uCar.zw), la = r.x * uCar.w - r.y * uCar.z, w = 1.0 + al * 0.17;
    return uN * smoothstep(1.2, 5.0, al) * exp(-al / 15.0) * exp(-la * la / (w * w)); }`;
const OUT = `
  #include <colorspace_fragment>
`;                                                       // (each on its own line: three only reads an include there)

export function road(canvas, { drive, panels = [], lights, country, grid, harvest, seasons, felled, end = () => null, onLeg, onLost }) {
  const phone = matchMedia("(pointer: coarse)").matches || Math.min(screen.width, screen.height) < 700;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: "high-performance" });
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
  const scene = new THREE.Scene(), AIR = lin(DARK.air), cam = new THREE.PerspectiveCamera(42, 1, 0.3, 1600), back = new THREE.PerspectiveCamera(42, 1, 0.3, 1600);
  back.layers.set(1);                                         // the mirror in the road sees only what is worth mirroring (layer 1)
  scene.fog = new THREE.FogExp2(AIR, 1 / 215); scene.fog.color = AIR;
  const env = studio(renderer, phone ? 256 : 512, "dark"), fill = studio(renderer, 256, "pale"); scene.environment = fill; scene.environmentIntensity = 0.17;       // env: what the polished things mirror
  const U = { uN: { value: 1 }, uT: { value: 0 }, uTown: { value: 0 }, uCam: { value: 0 }, uAir: { value: AIR }, uCar: { value: new THREE.Vector4(0, 0, 0, -1) }, uPx: { value: 1 }, uH: { value: 800 } };
  // (uN: how dark it is, 0..1. The road is dark all the way)
  const share = (own = {}) => Object.assign({}, U, own), R = rand(20261231), Y = new THREE.Vector3(0, 1, 0);
  const show = (o, { cast = false, take = false, seen = false } = {}) => { o.castShadow = cast; o.receiveShadow = take; if (seen) o.layers.enable(1); scene.add(o); return o; };
  const hook = (mat, key, vert, frag) => { mat.customProgramCacheKey = () => `road-${key}`; mat.onBeforeCompile = (s) => { Object.assign(s.uniforms, U, mat.userData.own); s.vertexShader = vert(s.vertexShader); s.fragmentShader = frag(s.fragmentShader); }; return mat; };
  const after = (t, name, more) => t.replace(`#include <${name}>`, `#include <${name}>\n${more}`);

  const sun = new THREE.DirectionalLight(lin(DARK.moon), 0.85), SUN = new THREE.Vector3(-0.60, 0.62, 0.30).normalize(), AREA = 64;
  sun.castShadow = true; sun.shadow.mapSize.setScalar(phone ? 1024 : 2048); sun.shadow.bias = -0.0005; sun.shadow.normalBias = 0.05; sun.shadow.radius = 2.2;
  Object.assign(sun.shadow.camera, { left: -AREA, right: AREA, top: AREA, bottom: -AREA, near: 5, far: 260 }); scene.add(sun, sun.target); sun.layers.enable(1);
  const S1 = new THREE.Vector3().crossVectors(SUN, Y).normalize(), S2 = new THREE.Vector3().crossVectors(S1, SUN), STEP = (2 * AREA) / sun.shadow.mapSize.x;
  const flare = (() => {                                      // a soft spot of light that reaches nothing inside its square
    const c = document.createElement("canvas"); c.width = c.height = 128; const x = c.getContext("2d"), g = x.createRadialGradient(64, 64, 0, 64, 64, 64);
    for (const [k, a] of [[0, 1], [0.07, 0.8], [0.18, 0.4], [0.34, 0.14], [0.55, 0.04], [0.8, 0.006], [1, 0]]) g.addColorStop(k, `rgba(255,255,255,${a})`);
    x.fillStyle = g; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c);
  })();
  const ADD = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending };

  // ── the sky ──
  const far = new THREE.Group(); scene.add(far);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(1200, 40, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false,
    uniforms: share({ uZen: { value: lin(DARK.zenith) }, uHor: { value: lin(DARK.horizon) } }),
    vertexShader: "varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
    fragmentShader: `varying vec3 vD; uniform vec3 uZen, uHor, uAir; uniform float uTown, uN; ${NOISE}
      void main(){ vec3 d = normalize(vD); float y = max(d.y, 0.0), az = atan(d.x, -d.z);
        vec3 c = mix(mix(uAir, uHor, smoothstep(0.0, 0.10, y)), uZen, smoothstep(0.08, 0.75, y));
        vec3 s = normalize(vec3(${SUN.x}, 0.42, -0.62)); float k = max(dot(d, s), 0.0); c += vec3(1.0, 0.86, 0.62) * (0.10 * pow(k, 6.0) + 0.16 * pow(k, 60.0)) * (1.0 - uN);
        c += vec3(0.95, 0.52, 0.18) * uTown * uN * exp(-y / 0.07) * exp(-az * az / 0.8) * 0.13;
        c += (hash(gl_FragCoord.xy) - 0.5) / 255.0; gl_FragColor = vec4(c, 1.0); ${OUT} }` }));
  sky.renderOrder = -10; sky.frustumCulled = false; sky.layers.enable(1); far.add(sky);
  {
    const N = 900, p = new Float32Array(N * 3), a = new Float32Array(N * 2);
    for (let i = 0; i < N; i++) { const az = (R() - 0.5) * Math.PI * 1.4, el = Math.asin(0.05 + 0.95 * R() ** 1.2), r = 1150; p.set([Math.sin(az) * Math.cos(el) * r, Math.sin(el) * r, -Math.cos(az) * Math.cos(el) * r], 3 * i); a.set([R() ** 3, R()], 2 * i); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("aS", new THREE.BufferAttribute(a, 2));
    const m = new THREE.Points(g, new THREE.ShaderMaterial({ ...ADD, uniforms: share(),
      vertexShader: "attribute vec2 aS; uniform float uN, uT, uPx, uTown; varying float vA; void main(){ vA = (0.25 + 0.75 * aS.x) * smoothstep(0.55, 1.0, uN) * (1.0 - 0.45 * uTown) * (0.86 + 0.14 * sin(uT * (1.5 + aS.y * 3.0) + aS.y * 60.0)); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_PointSize = uPx * (1.4 + 2.4 * aS.x); }",
      fragmentShader: `varying float vA; void main(){ float d = length(gl_PointCoord - 0.5); if (d > 0.5 || vA < 0.01) discard; gl_FragColor = vec4(vec3(0.82, 0.95, 1.0) * vA * smoothstep(0.5, 0.08, d), 1.0); ${OUT} }` }));
    m.frustumCulled = false; m.renderOrder = -9; far.add(m);
  }
  // three volcanoes, as smooth as the rest
  {
    for (const [x, z, h, w, sd] of [[-330, -520, 84, 190, 5], [-160, -640, 46, 150, 8], [360, -560, 100, 215, 12]]) {
      const r = rand(sd), ph = r() * 6, pts = []; for (let i = 0; i <= 40; i++) { const u = 1 - i / 40; pts.push(new THREE.Vector2(Math.max(0.055, u) * w, u < 0.055 ? h * 0.875 : h * (1 - u) ** 1.85 * 1.05)); }
      const g = new THREE.LatheGeometry(pts, 72), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const an = Math.atan2(p.getZ(i), p.getX(i)), k = 1 + 0.045 * Math.sin(an * 5 + ph) + 0.03 * Math.sin(an * 11 + ph * 2); p.setX(i, p.getX(i) * k); p.setZ(i, p.getZ(i) * k); } g.computeVertexNormals();
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: share({ uTop: { value: h } }), vertexShader: "varying vec3 vP, vN2; void main(){ vP = position; vN2 = normal; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }",
        fragmentShader: `varying vec3 vP, vN2; uniform vec3 uAir; uniform float uTop, uN; void main(){ float l = 0.5 + 0.5 * dot(normalize(vN2), vec3(${SUN.x}, ${SUN.y}, ${SUN.z})), k = clamp(vP.y / uTop, 0.0, 1.0);
          vec3 c = mix(uAir * mix(vec3(0.70, 0.86, 0.90), vec3(0.62), uN), uAir * mix(vec3(1.03, 1.03, 1.02), vec3(1.25), uN), l); gl_FragColor = vec4(mix(uAir, c, 0.62 * smoothstep(0.0, 0.7, k)), 1.0); ${OUT} }` }));
      m.position.set(x, -8, z); m.renderOrder = -7; far.add(m);
    }
  }

  // ── the land and the sea beyond it, with a map's contour lines ──
  {
    const xs = [], ds = []; for (let x = -210; x <= 210; x += Math.abs(x) < 60 ? 2.5 : 5) xs.push(x); xs.unshift(-900, -420, -290); xs.push(290, 420, 900); for (let d = -60; d <= END + 44; d += d < END - 56 ? 4 : 2.5) ds.push(d); ds.push(END + 84, END + 204, END + 464, END + 900);
    const p = [], idx = [], n = xs.length;
    for (const d of ds) for (const x of xs) p.push(x, height(x, d), -d);
    for (let j = 0; j < ds.length - 1; j++) for (let i = 0; i < n - 1; i++) { const a = j * n + i; idx.push(a, a + 1, a + n, a + 1, a + n + 1, a + n); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx); g.computeVertexNormals();
    const mat = hook(new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8 }), "land", (v) => after(after(v, "common", "varying vec3 vP;"), "begin_vertex", "vP = position;"),
      (f) => after(after(after(f, "common", `varying vec3 vP; uniform vec3 uLow, uHigh, uSea; ${NOISE} ${LIGHTS}`), "color_fragment", `
        float dd = -vP.z, off = vP.x - roadX(dd), hh = vP.y - ${FOOT.toFixed(1)}; vec3 c0 = mix(uLow, uHigh, smoothstep(0.0, 16.0, hh));
        float k = hh / 1.8 + 0.5, w = fwidth(k), li = 1.0 - smoothstep(0.0, 1.3, abs(fract(k - 0.5) - 0.5) / max(w, 1e-4));
        c0 = mix(c0, mix(vec3(0.20, 0.52, 0.52), vec3(0.16, 0.62, 0.58), uN), li * 0.26 * (1.0 - smoothstep(0.35, 0.9, w)) * smoothstep(0.35, 1.2, hh));
        float sea = smoothstep(-0.7, -1.15, hh); c0 = mix(c0, uSea, sea); c0 = mix(c0, vec3(0.95, 0.98, 0.96) * (1.0 - 0.75 * uN), 0.6 * smoothstep(-0.35, -0.7, hh) * (1.0 - smoothstep(-0.8, -1.1, hh)));
        diffuseColor.rgb = c0;`), "roughnessmap_fragment", "roughnessFactor = mix(roughnessFactor, 0.22, sea);").replace("#include <emissivemap_fragment>", `#include <emissivemap_fragment>
        totalEmissiveRadiance += vec3(1.0, 0.66, 0.30) * (lampPool(dd, off) * 0.16 + uN * uTown * 0.13 * exp(-pow((dd - ${TOWN + 14}.0) / 52.0, 2.0)) * exp(-pow(off / 64.0, 2.0))) + vec3(0.8, 0.95, 1.0) * beam(vP.xz) * 0.2;`));
    mat.userData.own = { uLow: { value: lin(DARK.ground) }, uHigh: { value: lin(DARK.slope) }, uSea: { value: lin(DARK.water) } };
    const m = show(new THREE.Mesh(g, mat), { take: true }), cut = ds.findIndex((d) => d >= END + 42) * (n - 1) * 6, open = mat.clone(), g2 = g.clone(); m.frustumCulled = false;
    // the open sea is drawn first and hides nothing, so that nothing stands cut off in it
    g.setDrawRange(0, cut); g2.setDrawRange(cut, Infinity); open.depthWrite = false; open.userData.own = mat.userData.own; open.onBeforeCompile = mat.onBeforeCompile; open.customProgramCacheKey = mat.customProgramCacheKey;
    const m2 = show(new THREE.Mesh(g2, open), { take: true }); m2.frustumCulled = false; m2.renderOrder = -5;
  }

  // ── the road: a slab with a satin top that mirrors what stands on it, and a polished edge that changes colour from study to study ──
  const glass = new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const mirror = { uMir: { value: glass.texture }, uMirM: { value: new THREE.Matrix4() }, uMirK: { value: phone && ((navigator.deviceMemory ?? 8) < 6 || (navigator.hardwareConcurrency ?? 8) < 6) ? 0 : 1 } };
  const accentAt = (d, c = new THREE.Color()) => c.copy(lin(MINT)).lerp(lin(AMBER), smooth(d, 84, 132)).lerp(lin(VIOLET), smooth(d, 238, 268)).lerp(lin("#B9D95A"), smooth(d, 338, 376)).lerp(lin("#FF6B35"), smooth(d, RICE + 72, RICE + 104)).lerp(lin("#3FCB8C"), smooth(d, FIRE + 74, FIRE + 106)).lerp(lin(MINT), smooth(d, WOOD + 72, WOOD + 104));
  {
    const D0 = -44, D1 = END - DISC + 1, N = D1 - D0 + 1, p = [], o = [], idx = [], sp = [], si = [], v = new THREE.Vector3();
    for (let i = 0; i < N; i++) {
      const d = D0 + i, L = -HALF - bayOut(d);
      at(d, L, 0, v); p.push(v.x, 0, v.z); sp.push(v.x, -0.01, v.z, v.x, -0.7, v.z); at(d, HALF, 0, v); p.push(v.x, 0, v.z); sp.push(v.x, -0.01, v.z, v.x, -0.7, v.z); o.push(L, d, HALF, d);
      if (i < N - 1) { const a = 2 * i, b = 4 * i; idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3); si.push(b, b + 1, b + 4, b + 4, b + 1, b + 5, b + 2, b + 6, b + 3, b + 6, b + 7, b + 3); }
    }
    // the road's end is a round place that looks over the sea
    const c = at(END, 0), base = o.length / 2; p.push(c.x, 0, c.z); o.push(99, END); for (let k = 0; k <= 72; k++) { const a = (k / 72) * 2 * Math.PI; p.push(c.x + DISC * Math.cos(a), 0, c.z + DISC * Math.sin(a)); o.push(99, END); if (k < 72) idx.push(base, base + 2 + k, base + 1 + k); }
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setAttribute("aO", new THREE.Float32BufferAttribute(o, 2)); g.setAttribute("normal", new THREE.Float32BufferAttribute(p.map((_, i) => (i % 3 === 1 ? 1 : 0)), 3)); g.setIndex(idx);
    const mat = hook(new THREE.MeshStandardMaterial({ color: lin("#7DB4BD"), roughness: 0.42 }), "top", (t) => after(after(t, "common", "attribute vec2 aO; varying vec2 vO; varying vec3 vP;"), "begin_vertex", "vO = aO; vP = position;"),
      (f) => after(after(f, "common", `varying vec2 vO; varying vec3 vP; uniform sampler2D uMir; uniform mat4 uMirM; uniform float uMirK; ${LIGHTS}`), "color_fragment", `
        float off = vO.x, dd = vO.y, on = step(off, 90.0), aa = max(fwidth(off), 0.01);
        float dash = (1.0 - smoothstep(0.075, 0.075 + aa, abs(off))) * smoothstep(0.40 + fwidth(dd / 8.0), 0.40, abs(fract(dd / 8.0) - 0.5) * 1.8) * on * smoothstep(${END - 34}.0, ${END - 38}.0, dd);
        diffuseColor.rgb = mix(diffuseColor.rgb * (1.0 - 0.45 * uN), vec3(0.97, 0.99, 0.98), dash * 0.92);`).replace("#include <opaque_fragment>", `
        { vec4 q = uMirM * vec4(vP, 1.0); vec3 V = normalize(cameraPosition - vP); float fr = mix(0.12, 0.60, pow(1.0 - clamp(V.y, 0.0, 1.0), 2.2)), far = distance(cameraPosition, vP);
          vec3 m = vec3(0.0); vec2 c0 = q.xy / max(q.w, 1e-3); float sp = 0.0032;          // a soft mirror: satin, not water
          for (int i = 0; i < 6; i++){ float a = float(i) * 1.0472 + 0.4; m += texture2D(uMir, c0 + vec2(cos(a), 1.7 * sin(a)) * sp * (0.6 + 0.8 * mod(float(i), 2.0)), 1.6).rgb / 6.0; } outgoingLight = mix(outgoingLight, m, fr * uMirK * (1.0 - 0.6 * smoothstep(40.0, 160.0, far)));
          float ofs = on > 0.5 ? off : 0.0; outgoingLight += vec3(1.0, 0.70, 0.34) * lampPool(dd, ofs) * 0.15 * on + vec3(0.8, 0.95, 1.0) * beam(vP.xz) * 0.26; }
        #include <opaque_fragment>`));
    mat.userData.own = mirror; const top = show(new THREE.Mesh(g, mat), { take: true }); top.frustumCulled = false;
    const sg = new THREE.BufferGeometry(); sg.setAttribute("position", new THREE.Float32BufferAttribute(sp, 3)); sg.setIndex(si); sg.computeVertexNormals();
    const skirt = satin(INK, { side: THREE.DoubleSide }); show(new THREE.Mesh(sg, skirt), { cast: false, take: true }).frustumCulled = false;
    const rim = show(new THREE.Mesh(new THREE.CylinderGeometry(DISC, DISC, 0.72, 96, 1, true), skirt), { take: true }); rim.position.set(c.x, -0.37, c.z);
    // the edges: two polished tubes
    const edge = new Pile(), tube = (pts, n, col) => { const t = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n, 0.11, 8), m = t.attributes.position, b = edge.p.length / 3; edge.add(t); for (let i = 0; i < m.count; i++) { col(-m.getZ(i), CC); edge.c[3 * (b + i)] = CC.r; edge.c[3 * (b + i) + 1] = CC.g; edge.c[3 * (b + i) + 2] = CC.b; } }, CC = new THREE.Color();
    for (const s of [-1, 1]) { const pts = []; for (let d = D0; d < END - DISC; d += 2) pts.push(at(d, s < 0 ? -HALF - bayOut(d) : HALF, 0.05)); pts.push(at(END - DISC * 0.958, s * HALF, 0.05)); tube(pts, pts.length * 2, accentAt); }
    { const pts = [], g0 = 0.279, m0 = at(END - DISC, 0), a0 = Math.atan2(m0.z - c.z, m0.x - c.x); for (let k = 0; k <= 60; k++) { const a = a0 + g0 + (k / 60) * (2 * Math.PI - 2 * g0); pts.push(new THREE.Vector3(c.x + DISC * Math.cos(a), 0.05, c.z + DISC * Math.sin(a))); } tube(pts, 160, accentAt); }
    const em = hook(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.14, envMap: env, envMapIntensity: 0.9 }), "edge", (t) => t, (f) => after(after(f, "common", "uniform float uN;"), "emissivemap_fragment", "totalEmissiveRadiance += diffuseColor.rgb * (0.10 + 0.95 * uN);"));
    show(new THREE.Mesh(edge.geometry(), em), { cast: true, seen: true }).frustumCulled = false;
  }

  // ── the town of the first stop: rounded porcelain, set-back panes, each window lit in its own turn ──
  {
    const T = {}, pile = (d, front) => (T[`${front ? 1 : 0}${Math.floor(d / 52)}`] ??= new Pile()), WALL = ["#F7F5F0", "#EEF3F2", "#F9F1E8", "#E6EFEF", "#F3EFE9"], ROOF = ["#E5B9A3", "#DDA98F", "#EBCDBD", "#CFE0DE", "#E8C4B0"], v = new THREE.Vector3(), pick = (a) => a[Math.floor(R() * a.length)];
    for (const side of [-1, 1]) for (const [row, off0] of [10.5, 21, 33, 46, 60].entries()) for (let d = 142 + row * 4; d < 254; d += 10) {
      if (R() < 0.10 + row * 0.03 || (side < 0 && d > 238) || (side > 0 && d < 164 - row * 5 && row < 3)) continue;
      const dd = d + (R() - 0.5) * 2.4, w = 5.8 + R() * 2, dp = 5.8 + R() * 1.8, two = R() < 0.3, h = two ? 5.8 : 3.3 + R() * 0.5; at(dd, side * (off0 + (R() - 0.5) * 2.4), 0, v);
      const a = -roadA(dd) + (R() - 0.5) * 0.14, s = R(), roof = pick(ROOF);
      pile(dd, row < 2).box({ x: v.x, y: FOOT, z: v.z, a, w, h: h + 0.3, d: dp, r: 0.24, seg: row < 2 ? 2 : 1, c: pick(WALL), glass: true, s }).box({ x: v.x, y: h - 0.05, z: v.z, a, w: w * 1.18, h: 0.34, d: dp * 1.18, r: 0.15, seg: 1, c: "#FBFAF7" }).box({ x: v.x, y: h + 0.2, z: v.z, a, w: w * 1.12, h: 1.7 + R() * 0.5, d: dp * 1.12, r: 0.22, seg: row < 2 ? 2 : 1, c: roof, top: w > dp ? [0.45, 0.16] : [0.16, 0.45] });
    }
    for (let i = 0; i < 70; i++) {
      const side = R() < 0.6 ? 1 : -1, d = 200 + R() * 96, off = side * (34 + R() * 78), h = 10 + 32 * R() ** 1.6 * smooth(d, 194, 240), w = 8 + R() * 6, dp = 8 + R() * 6, a = -roadA(d) + (R() - 0.5) * 0.3; if (side < 0 && d > 232 && off > -66) continue;
      at(d, off, 0, v); const c = pick(["#EAF1F1", "#F5F4F0", "#DFEAEC", "#F2EEE8"]);
      pile(d, false).box({ x: v.x, y: FOOT, z: v.z, a, w, h, d: dp, r: 0.5, seg: 2, c, glass: true, s: R() }).box({ x: v.x, y: h - 0.35, z: v.z, a, w: w * 0.9, h: 0.9, d: dp * 0.9, r: 0.3, seg: 1, c: "#FBFAF7" }).box({ x: v.x + 1, y: h + 0.4, z: v.z, a, w: w * 0.34, h: 1.5, d: dp * 0.3, r: 0.25, seg: 1, c: "#E3ECEC" });
    }
    // a few homes and a small shop along the way to it
    for (const [d, off, w, dp, h, c, rf] of [[34, 15.5, 6.6, 6, 3.5, "#F9F1E8", "#E5B9A3"], [52, -17, 6.2, 6.4, 3.4, "#F7F5F0", "#DDA98F"], [70, 19, 7.4, 6, 5.8, "#EEF3F2", "#EBCDBD"], [96, -15, 6.4, 6, 3.5, "#F7F5F0", "#E8C4B0"], [108, 17, 6.4, 6.6, 3.4, "#F9F1E8", "#CFE0DE"], [124, -22, 7, 6, 5.8, "#EEF3F2", "#E5B9A3"], [334, 17, 6.8, 6, 3.5, "#F9F1E8", "#DDA98F"], [352, -17, 6.4, 6.2, 5.8, "#F7F5F0", "#EBCDBD"], [366, -19, 6.4, 6, 3.4, "#EEF3F2", "#E5B9A3"], [398, -16, 6.6, 6, 3.5, "#F7F5F0", "#DDA98F"], [416, -21, 6.4, 6.2, 3.5, "#F9F1E8", "#E5B9A3"], [462, 17, 6.6, 6, 3.5, "#F9F1E8", "#EBCDBD"], [474, -16, 6.4, 6.4, 5.8, "#EEF3F2", "#E8C4B0"], [486, 20, 6.4, 6, 3.4, "#F7F5F0", "#DDA98F"]]) {
      at(d, off, 0, v); const y = height(v.x, d), a = -roadA(d) + 0.1; pile(d, true).box({ x: v.x, y: y - 0.6, z: v.z, a, w, h: h + 0.6, d: dp, r: 0.24, c, glass: true, s: R() }).box({ x: v.x, y: y + h - 0.05, z: v.z, a, w: w * 1.18, h: 0.34, d: dp * 1.18, r: 0.15, seg: 1, c: "#FBFAF7" }).box({ x: v.x, y: y + h + 0.2, z: v.z, a, w: w * 1.12, h: 1.9, d: dp * 1.12, r: 0.22, c: rf, top: [0.45, 0.16] });
    }
    const mat = hook(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62 }), "town", (t) => after(after(t, "common", "attribute vec4 aF; attribute float aS; varying vec4 vF; varying float vS; varying float vUp;"), "begin_vertex", "vF = aF; vS = aS; vUp = abs(normal.y);"),
      (f) => after(after(after(after(f, "common", `varying vec4 vF; varying float vS, vUp; uniform float uTown, uN, uT; float wIn = 0.0, wOn = 0.0; vec3 wC = vec3(0.0);
          float wh(vec3 p){ p = fract(p * vec3(0.1031, 0.1030, 0.0973)); p += dot(p, p.yzx + 33.33); return fract((p.x + p.y) * p.z); }`), "color_fragment", `
        if (vF.z > 0.0) {
          float tall = step(8.0, vF.w); vec2 n = max(vec2(1.0), floor(vec2(vF.z / 2.05, (vF.w - 0.4) / 2.7))), cell = vec2(vF.z, vF.w - 0.4) / n, q = vec2(vF.x, vF.y - 0.2) / cell, f0 = fract(q), id = floor(q), aw = fwidth(q) + 1e-4;
          vec2 m = (f0 - vec2(0.5, 0.52)) * cell, hb = cell * vec2(mix(0.29, 0.36, tall), mix(0.27, 0.34, tall)), e = abs(m) - hb + 0.14; float sd = length(max(e, 0.0)) + min(max(e.x, e.y), 0.0) - 0.14, px = max(aw.x * cell.x, aw.y * cell.y);
          float far = smoothstep(0.30, 0.85, max(aw.x, aw.y)), body = step(0.0, q.y) * step(q.y, n.y) * step(vUp, 0.4); wIn = mix(1.0 - smoothstep(-px, px, sd), 0.42, far) * body;
          float rim = (1.0 - smoothstep(0.10, 0.10 + px, sd)) * body * (1.0 - far); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(1.0), rim * 0.55);
          float set = mix(mix(0.46, 1.0, smoothstep(0.02, 0.42, hb.y - m.y)) * mix(0.72, 1.0, smoothstep(0.0, 0.22, m.x + hb.x)), 0.9, far);          // the wall's own shadow in the opening: the pane is set back
          diffuseColor.rgb = mix(diffuseColor.rgb, mix(vec3(0.20, 0.44, 0.52), vec3(0.34, 0.60, 0.67), smoothstep(-hb.y, hb.y, m.y)) * set, wIn);
          float h = wh(vec3(id + vS * 91.0, vF.z * 3.1)), h2 = wh(vec3(id.yx + 11.0, vS * 57.0 + vF.z)); wOn = smoothstep(h * 0.92, h * 0.92 + 0.05, uTown) * step(h2, 0.74);
          float bar = min(smoothstep(0.03, 0.03 + px, abs(m.x)), 1.0); wC = mix(vec3(1.0, 0.56, 0.16), vec3(1.0, 0.76, 0.40), fract(h2 * 7.3)) * (0.62 + 0.55 * fract(h * 13.0)) * mix(bar * 0.35 + 0.65, 1.0, max(far, tall)) * (0.75 + 0.35 * smoothstep(hb.y, -hb.y, m.y)); }
        diffuseColor.rgb *= mix(0.80, 1.0, smoothstep(0.0, 1.7, vF.y)); diffuseColor.rgb *= mix(vec3(1.0), vec3(0.62, 0.72, 0.76), uN);`), "roughnessmap_fragment", "roughnessFactor = mix(roughnessFactor, 0.10, wIn);"), "emissivemap_fragment", `
        totalEmissiveRadiance += wC * wIn * wOn * (0.10 + 1.15 * uN) * (0.97 + 0.03 * sin(uT * 3.0 + vS * 80.0)) + diffuseColor.rgb * vec3(1.0, 0.62, 0.28) * uTown * uN * 0.30 * exp(-vF.y / 3.0) * step(0.001, vF.z);`));
    for (const k in T) show(new THREE.Mesh(T[k].geometry(true), mat), { cast: true, take: true, seen: k[0] === "1" });
  }

  // ── trees: a ball on a pin; and coconut palms with thick smooth leaves ──
  const crowd = (geo, mat, all, o, step = 70) => { const parts = {}; for (const t of all) (parts[Math.floor(-t.p.z / step)] ??= []).push(t); for (const k in parts) some(geo, mat, parts[k], o); };
  const some = (geo, mat, list, o) => { const m = new THREE.InstancedMesh(geo, mat, list.length), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), c = new THREE.Color(); list.forEach((t, i) => { m.setMatrixAt(i, M.compose(t.p, Q.setFromAxisAngle(Y, t.a), new THREE.Vector3(t.s, t.sy ?? t.s, t.s))); if (t.c) m.setColorAt(i, c.set(t.c)); }); m.computeBoundingSphere(); return show(m, o); };
  {
    const ball = new Pile().add(new THREE.SphereGeometry(1, 16, 11).scale(1, 1.06, 1).translate(0, 2.2, 0)).add(new THREE.CylinderGeometry(0.085, 0.11, 1.4, 8, 1, true).translate(0, 0.6, 0), "#7FA5A6"), LEAF = ["#A9D8C9", "#93CDBB", "#BFE3D6", "#84C4B4", "#CBE6D3"], list = [], v = new THREE.Vector3();
    const near = (d, off) => (off < 0 && d > BAY - 34 && d < BAY + 56 && off > -34) || (Math.abs(d - TOWN) < 58 && Math.abs(off) > 8 && Math.abs(off) < 70) || SCENES.some((s) => off * s.side > 0 && d > s.d - 46 && d < s.d + 40 && Math.abs(off) < 66) || (d > WOOD - 30 && d < END - 48);
    for (let i = 0; i < 480; i++) { const d = -10 + R() * (END + 4), side = R() < 0.5 ? -1 : 1, off = side * (7.4 + 74 * R() ** 1.5); if (near(d, off) || (d < 26 && Math.abs(off) < 15) || (d > END - 44 && Math.abs(off) < 26)) continue; at(d, off, 0, v); v.y = height(v.x, d) - 0.05; if (v.y < -0.8) continue; list.push({ p: v.clone(), a: 0, s: 0.75 + R() * 0.75, c: LEAF[Math.floor(R() * LEAF.length)] }); }
    for (let d = 146; d < 250; d += 10) for (const side of [-1, 1]) if (!(side < 0 && d > 238) && !(side > 0 && d < 156)) { at(d + 5, side * 6.1, FOOT, v); list.push({ p: v.clone(), a: 0, s: 0.8 + R() * 0.2, c: LEAF[Math.floor(R() * LEAF.length)] }); }
    crowd(ball.geometry(), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.42 }), list, { cast: true, take: true });

    const P = new Pile(), bend = (y) => 0.02 * y * y, trunk = new THREE.CylinderGeometry(0.11, 0.2, 7, 10, 10, true).translate(0, 3.5, 0), tp = trunk.attributes.position;
    for (let i = 0; i < tp.count; i++) tp.setX(i, tp.getX(i) + bend(tp.getY(i))); trunk.computeVertexNormals(); P.add(trunk, "#D8CDBD");
    for (let k = 0; k < 9; k++) {
      const an = (k / 9) * Math.PI * 2 + (k % 2) * 0.16, up = k % 2 ? 0.95 : 0.5, len = 2.9 + (k % 3) * 0.25, p = [], idx = [], S = 12, C = 8;
      for (let i = 0; i <= S; i++) { const t = i / S, wd = 0.05 + 0.46 * Math.sin(Math.PI * Math.min(1, t * 0.95 + 0.05)) ** 0.8 * (1 - 0.35 * t), r = t * len, y = up * r * 0.6 - 0.235 * r * r;
        for (let j = 0; j < C; j++) { const a = (j / C) * 2 * Math.PI, z = Math.cos(a) * wd, h = Math.sin(a) * 0.06 * (1.1 - t) - 0.42 * z * z / Math.max(wd, 0.05); p.push(bend(7) + r * Math.cos(an) - z * Math.sin(an), 7 + y + h, r * Math.sin(an) + z * Math.cos(an)); } }
      for (let i = 0; i < S; i++) for (let j = 0; j < C; j++) { const a = i * C + j, b = i * C + ((j + 1) % C); idx.push(a, a + C, b, b, a + C, b + C); }
      const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3)); g.setIndex(idx); g.computeVertexNormals(); P.add(g, k % 2 ? "#86C9B6" : "#A3D7C6");
    }
    for (let k = 0; k < 3; k++) P.add(new THREE.SphereGeometry(0.17, 12, 8).translate(bend(7) + 0.2 * Math.cos(k * 2.1), 6.82, 0.2 * Math.sin(k * 2.1)), "#E9B56B");
    const pl = []; for (const [d, off, s] of [[40, 8.6, 1.05], [47, 10.6, 0.85], [44, -8.8, 1.0], [62, -9.2, 1.1], [78, 8.7, 0.95], [84, 10.8, 1.1], [100, -8.8, 1.0], [118, 9.2, 1.05], [BAY + 24, -24.5, 1.05], [BAY + 30, -21, 0.85], [BAY + 18, -27.5, 0.9], [318, 9, 1], [340, -9.4, 1.05], [346, -11.6, 0.85], [360, 9.2, 1.0], [384, -9, 1.05], [404, -9.6, 0.95], [432, -9, 1.1], [438, -11.4, 0.85], [456, 8.8, 1.0], [468, 9.6, 0.9], [482, -9, 1.05], [-4, -13, 1]]) { at(d, off, 0, v); v.y = height(v.x, d) - 0.05; pl.push({ p: v.clone(), a: R() * 6.28, s }); }
    crowd(P.geometry(), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.4, side: THREE.DoubleSide }), pl, { cast: true, take: true, seen: true });
  }

  // ── the forest: tall trees on both sides of the road, and a clearing among them for the study's count (road-stops.js) ──
  const seat = ({ d, off, q }) => { const c = at(d, off, FOOT + 0.02), e = at([RICE, FIRE, WOOD][q - 3], [-4, 3, -4][q - 3]); return { c, a: Math.atan2(e.x - c.x, e.z - c.z) }; };
  const acts = [rice({ env }, harvest), fire({ env, glow: flare }, seasons), forest({ env }, felled)]; SCENES.forEach((s, i) => { const { c, a } = seat(s); s.at = c; s.act = acts[i]; acts[i].group.position.copy(c); acts[i].group.rotation.y = a; scene.add(acts[i].group); }); acts[1].fires.layers.enable(1);
  {
    const w = SCENES[2], c = w.at, a = w.act.group.rotation.y, v = new THREE.Vector3(), list = [], TINT = ["#5FA98E", "#4F9A80", "#74B79C", "#458F78", "#86C2A6"];
    for (let i = 0; i < 620 && list.length < 330; i++) { const d = WOOD - 24 + R() * (END - 52 - WOOD + 24), side = R() < 0.62 ? 1 : -1, off = side * (8.5 + 66 * R() ** 1.25); at(d, off, 0, v); const x = (v.x - c.x) * Math.cos(a) - (v.z - c.z) * Math.sin(a), z = (v.x - c.x) * Math.sin(a) + (v.z - c.z) * Math.cos(a);
      if ((Math.abs(x) < w.act.half + 2.2 && z > -w.act.back - 2.5) || (side > 0 && z > w.act.front + 2)) continue; v.y = height(v.x, d) - 0.1; if (v.y < -0.8) continue; list.push({ p: v.clone(), a: R() * 6.28, s: 1.35 + R() * 0.75, sy: 1.5 + R() * 0.9, c: TINT[Math.floor(R() * TINT.length)] }); }
    crowd(tree(0.6), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5 }), list, { cast: true, take: true });
  }

  // ── street lamps: a slim pole and a polished ball, alight ──
  {
    const poles = [], bulbs = [], p = [], v = new THREE.Vector3(); for (let k = -1; k * LAMP < END - 24; k++) { const d = k * LAMP, side = (((k % 2) + 2) % 2) * 2 - 1; if (SCENES.some((s) => s.side === side && d > s.d - 36 && d < s.d + 14)) continue; const out = side < 0 ? -HALF - bayOut(d) - 0.8 : HALF + 0.8; at(d, out, FOOT, v); poles.push({ p: v.clone(), a: 0, s: 1 }); at(d, out, 5.0, v); bulbs.push({ p: v.clone(), a: 0, s: 1 }); p.push(v.x, v.y, v.z); }
    crowd(new THREE.CylinderGeometry(0.05, 0.08, 5.1, 10).translate(0, 2.55, 0), satin("#4E808B", { roughness: 0.35 }), poles, { cast: true, seen: true });
    crowd(new THREE.SphereGeometry(0.3, 24, 16), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.1, emissive: lin("#FFC873"), emissiveIntensity: 1.6 }), bulbs, { cast: true, seen: true });
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.Float32BufferAttribute(p, 3));
    const m = new THREE.Points(g, new THREE.ShaderMaterial({ ...ADD, uniforms: share(), vertexShader: "uniform float uH, uN; varying float vA; void main(){ vec4 mv = modelViewMatrix * vec4(position, 1.0); vA = uN * exp(-pow(-mv.z / 330.0, 1.6)); gl_Position = projectionMatrix * mv; gl_PointSize = clamp(uH * 3.0 * projectionMatrix[1][1] / -mv.z, 3.0, 300.0); }",
      fragmentShader: `varying float vA; void main(){ float d = length(gl_PointCoord - 0.5); if (d > 0.5 || vA < 0.01) discard; gl_FragColor = vec4(vec3(1.0, 0.72, 0.38) * exp(-d * d * 34.0) * 0.42 * (1.0 - d * 2.0) * vA, 1.0); ${OUT} }` })); m.frustumCulled = false; m.renderOrder = 4; m.layers.enable(1); scene.add(m);
  }

  // ── the country: a constellation. A star at every turn of a coast and at each bright place, thin lines between them, and the
  //    rest of its lights as dust ──
  const land = new THREE.Group(), K = 5, LON = 118, LAT = -11.2, TALL = 17.3 * K, WIDE = 46.2 * K; scene.add(land);     // 5 units a degree; it stands on its southern edge
  {
    const { stars, lines } = constellation(country, lights), own = { uShow: { value: 1 }, uGrow: { value: 1 } }, X = (x) => (x - LON) * K, Yy = (y) => (y - LAT) * K; land.sky = own;
    const n = stars.length, p = new Float32Array(n * 3), a = new Float32Array(n * 3); stars.forEach(([x, y, v, k], i) => { p.set([X(x), Yy(y), 0], 3 * i); a.set([v, R(), k], 3 * i); });
    const g = new THREE.BufferGeometry(); g.setAttribute("position", new THREE.BufferAttribute(p, 3)); g.setAttribute("aS", new THREE.BufferAttribute(a, 3));
    const dots = new THREE.Points(g, new THREE.ShaderMaterial({ ...ADD, uniforms: share(own),
      vertexShader: "attribute vec3 aS; uniform float uPx, uT, uShow, uGrow, uTown; varying float vA, vK, vV; void main(){ float dust = step(1.5, aS.z); vK = aS.z; vV = aS.x; vA = uShow * (0.88 + 0.12 * sin(uT * (1.2 + aS.y * 2.4) + aS.y * 60.0)) * mix(1.0, 0.35 + 0.65 * uTown, dust); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); gl_PointSize = uPx * uGrow * mix(8.0 + 26.0 * aS.x, 2.0 + 7.0 * aS.x, dust); }",
      fragmentShader: `varying float vA, vK, vV; void main(){ vec2 c = (gl_PointCoord - 0.5) * 2.0; float d = length(c); if (d > 1.0 || vA < 0.01) discard; float edge = 1.0 - d, dust = step(1.5, vK), warm = step(0.5, vK);
        float star = exp(-d * d * 60.0) * 1.5 + exp(-d * d * 9.0) * 0.30 + (exp(-abs(c.x) * 34.0) * exp(-abs(c.y) * 5.0) + exp(-abs(c.y) * 34.0) * exp(-abs(c.x) * 5.0)) * 0.42 * smoothstep(0.25, 0.8, vV);
        float s = mix(star, exp(-d * d * 5.0) * 0.55, dust) * edge * vA; vec3 col = mix(vec3(0.80, 0.94, 1.0), vec3(1.0, 0.74, 0.40), warm); col = mix(col, vec3(1.0), 0.65 * exp(-d * d * 70.0) * (1.0 - dust)); gl_FragColor = vec4(col * s, 1.0); ${OUT} }` }));
    // a line is a strip as wide on the screen wherever it lies: each corner knows its own end, the other end and its side
    const q0 = [], q1 = [], l = [], ix = []; lines.forEach(([x, y, u, v, k], i) => { const A = [X(x), Yy(y), 0], B = [X(u), Yy(v), 0]; for (const [e, o, side, along] of [[A, B, 1, 0], [A, B, -1, 0], [B, A, -1, 1], [B, A, 1, 1]]) { q0.push(...e); q1.push(...o); l.push(side, along, k); } const b = 4 * i; ix.push(b, b + 1, b + 2, b + 2, b + 1, b + 3); });
    const h = new THREE.BufferGeometry(); h.setAttribute("position", new THREE.Float32BufferAttribute(q0, 3)); h.setAttribute("aB", new THREE.Float32BufferAttribute(q1, 3)); h.setAttribute("aL", new THREE.Float32BufferAttribute(l, 3)); h.setIndex(ix);
    const links = new THREE.Mesh(h, new THREE.ShaderMaterial({ ...ADD, side: THREE.DoubleSide, uniforms: share(own),
      vertexShader: "attribute vec3 aB, aL; uniform float uH, uPx; varying float vT, vK; void main(){ vT = aL.y; vK = aL.z; vec4 a = projectionMatrix * modelViewMatrix * vec4(position, 1.0), b = projectionMatrix * modelViewMatrix * vec4(aB, 1.0); float asp = projectionMatrix[1][1] / projectionMatrix[0][0]; vec2 d = (b.xy / b.w - a.xy / a.w) * vec2(asp, 1.0); d /= max(length(d), 1e-6); a.xy += vec2(-d.y / asp, d.x) * aL.x * 0.65 * uPx / uH * a.w; gl_Position = a; }",
      fragmentShader: `varying float vT, vK; uniform float uShow; void main(){ float s = smoothstep(0.0, 0.14, vT) * smoothstep(1.0, 0.86, vT) * uShow; if (s < 0.01) discard; gl_FragColor = vec4(mix(vec3(0.42, 0.72, 0.82) * 0.42, vec3(1.0, 0.72, 0.40) * 0.34, vK) * s, 1.0); ${OUT} }` }));
    for (const m of [links, dots]) { m.frustumCulled = false; m.renderOrder = -4; land.add(m); }
  }

  // ── the car, and the second stop: a charger, and a hundred polished cubes, one for each percent of the grid's electricity ──
  const car = makeCar({ env, flare }); scene.add(car.group); car.group.traverse((o) => o.layers.enable(1));
  const A0 = new THREE.Vector3(), B0 = new THREE.Vector3(), pose = (d) => { at(d - 0.4, carOff(d - 0.4), 0, A0); at(d + 0.4, carOff(d + 0.4), 0, B0); car.group.position.set((A0.x + B0.x) / 2, 0, (A0.z + B0.z) / 2); car.group.rotation.y = Math.atan2(-(B0.z - A0.z), B0.x - A0.x); };
  const stop2 = new THREE.Group(), wall = {}, ink = lacquer(env, INK, { envMapIntensity: 1.3 }), shell = lacquer(env, "#F4FAF9", { roughness: 0.22, envMapIntensity: 1.2 }); let cable, flow; scene.add(stop2);
  {
    pose(PARK); car.group.updateMatrixWorld(true);
    const port = car.port.clone().applyMatrix4(car.group.matrixWorld), W0 = at(BAY + 15.5, -13.2), look = at(BAY - 4, 0), face = Math.atan2(look.x - W0.x, look.z - W0.z), s = 0.62, q = s + 0.06;
    const m = new THREE.InstancedMesh(roundBox(s, s, s, 0.15, 3), lacquer(env, "#FFFFFF"), 100), c = new THREE.Color();
    m.material.onBeforeCompile = (f) => { f.fragmentShader = f.fragmentShader.replace("#include <emissivemap_fragment>", "#include <emissivemap_fragment>\n totalEmissiveRadiance = diffuseColor.rgb * 0.26;"); };        // (a little light of its own, so that its colour reads in the dark)
    for (let i = 0; i < 100; i++) m.setColorAt(i, c.set(i < grid.coal ? COAL : i < grid.coal + grid.gas ? GAS : CLEAN));
    m.frustumCulled = false; m.castShadow = true; m.receiveShadow = true; m.position.set(W0.x, 0.24 + s / 2, W0.z); m.rotation.y = face; stop2.add(m); wall.mesh = m; wall.q = q;
    const put = (geo, mat, x, y, z, g = stop2) => { const o = new THREE.Mesh(geo, mat); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; g.add(o); return o; };
    put(roundBox(10 * q + 0.7, 0.5, 1.5, 0.12, 3), shell, W0.x, -0.01, W0.z).rotation.y = face; put(roundBox(10 * q + 0.86, 0.2, 1.66, 0.09, 2), ink, W0.x, -0.06, W0.z).rotation.y = face;
    const C = port.clone().lerp(W0, 0.42); C.y = 0; const ch = new THREE.Group(); ch.position.copy(C); ch.rotation.y = Math.atan2(look.x - C.x, look.z - C.z); stop2.add(ch);
    put(roundBox(1.1, 0.16, 0.9, 0.07, 3), ink, 0, 0.08, 0, ch); put(roundBox(0.82, 2.05, 0.5, 0.2, 5), shell, 0, 1.14, 0, ch); put(roundBox(0.56, 0.74, 0.06, 0.028, 3), ink, 0, 1.56, 0.245, ch).castShadow = false;
    wall.led = new THREE.MeshStandardMaterial({ color: lin("#BFFFF0"), emissive: lin(MINT), emissiveIntensity: 1.2, roughness: 0.3 }); for (let k = 0; k < 3; k++) { const b = put(roundBox(0.3 - k * 0.0, 0.07, 0.03, 0.014, 1), wall.led, 0, 1.42 + k * 0.14, 0.285, ch); b.castShadow = false; }
    put(roundBox(0.84, 0.07, 0.52, 0.03, 2), lacquer(env, VIOLET), 0, 0.72, 0, ch);
    const side = new THREE.Vector3(0.42, 1.05, 0.06).applyAxisAngle(Y, ch.rotation.y).add(C), mid = side.clone().lerp(port, 0.5); mid.y = 0.12;
    const foot = new THREE.Vector3(W0.x, 0.1, W0.z).lerp(new THREE.Vector3(C.x, 0.1, C.z), 0.14), low = foot.clone().lerp(C, 0.55); low.y = 0.09;
    const line = new THREE.CatmullRomCurve3([foot, low, new THREE.Vector3(C.x, 0.1, C.z).lerp(side, 0.6).setY(0.2), side, mid, port], false, "centripetal");
    cable = put(new THREE.TubeGeometry(line, 140, 0.055, 12), lacquer(env, VIOLET), 0, 0, 0); cable.full = cable.geometry.index.count;
    flow = new THREE.InstancedMesh(new THREE.SphereGeometry(0.095, 16, 12), new THREE.MeshStandardMaterial({ color: lin("#D9FFF6"), emissive: lin("#7DFFE4"), emissiveIntensity: 0.9, roughness: 0.15 }), 9); flow.line = line; flow.frustumCulled = false; stop2.add(flow);
    stop2.traverse((o) => o.layers.enable(1));
  }
  const dummy = new THREE.Object3D();
  const setWall = (k) => {                                     // k 0..1: the cubes land from the bottom row up, each with a small settle
    if (wall.k === k) return; wall.k = k;
    for (let i = 0; i < 100; i++) {
      const col = i % 10, row = Math.floor(i / 10), t = clamp((k * 1.3 - i / 100) / 0.3), e = 1 - (1 - t) ** 3, dip = -0.07 * Math.sin(Math.PI * clamp((t - 0.72) / 0.28)) * (row ? 1 : 0.4);
      dummy.position.set((col - 4.5) * wall.q, row * wall.q + (1 - e) * 3.2 + dip * 0.4, 0); dummy.scale.setScalar(Math.max(0.0001, smooth(t, 0, 0.25))); dummy.updateMatrix(); wall.mesh.setMatrixAt(i, dummy.matrix);
    }
    wall.mesh.instanceMatrix.needsUpdate = true;
  };

  // ── the journey: every number against q ──
  const J = {
    d: curve([[0, 0], [0.5, 58], [1, 130], [1.5, 214], [2, 280.5], [2.5, 334], [3, RICE], [3.5, RICE + 62], [4, FIRE], [4.5, FIRE + 62], [5, WOOD], [5.5, WOOD + 60], [6, END - 29]]),
    h: curve([[0, 2.9], [0.45, 3.6], [1, 12.5], [1.45, 5], [2, 2.35], [2.5, 5.5], [3, 12.5], [3.48, 5], [4, 5.2], [4.5, 5], [5, 13], [5.5, 5.5], [6, 5]]),
    off: curve([[0, 1.2], [1, -0.5], [1.5, 1.2], [2, -1.6], [2.5, 1.4], [3, -4], [3.5, 1], [4, 3], [4.5, 0], [5, -4], [5.5, 1], [6, 0]]),
    look: curve([[0, 0], [0.6, 0], [1, 0.12], [1.5, 0], [1.72, -0.1], [2, -0.76], [2.3, -0.2], [2.55, 0], [6, 0]]),   // turned right (+) or left (-) of the way ahead; from the third stop on it looks at the scene
    tip: curve([[0, 0.05], [0.5, 0.0], [1, -0.115], [1.5, -0.04], [2, -0.02], [2.5, 0.0], [3, -0.21], [3.5, -0.02], [4, 0.03], [4.5, 0.0], [5, -0.2], [5.5, 0.0], [6, 0.0]]),       // tipped up (+) or down (-)
    car: curve([[0, 11.5], [0.5, 78], [1, 158], [1.5, 236], [2, PARK], [2.5, 356], [3, RICE + 57], [3.5, RICE + 96], [4, FIRE + 18], [4.5, FIRE + 90], [5, WOOD + 58], [5.5, WOOD + 98], [6, END - 4]]),
    tilt: curve([[0, 78], [1, 68], [2.4, 74], [6, 84]]), away: curve([[0, 440], [1, 540], [2.4, 460], [6, 440]]), up: curve([[0, 38], [1, 8], [2.4, 26], [5.4, 26], [6, 16]]),       // the constellation: how upright, how far, how high
    sx: () => 0,                                             // the picture moved right (+) or left (-), in widths, to leave the words their side (size)
    sy: () => 0,                                             // the same on a tall screen, moved down (+) or up (-), in heights: there the words stand below the picture (size)
  };
  // what happens at a stop runs on time: there is how long the car has stood at it, a share of its little play
  const play = { town: 0, plug: 0, wall: 0, charge: 0, act3: 0, act4: 0, act5: 0 }, LONG = { 3: 5.2, 4: 3.4, 5: 5.6 };
  function perform(dt, all) {
    const n1 = 1 - smooth(Math.abs(q - 1), 0.02, 0.3), at2 = Math.abs(q - 2) < 0.035, run = (k, on, up, down) => { play[k] = all ? (on ? 1 : 0) : clamp(play[k] + (on ? dt / up : -dt / down)); };
    play.town = all ? n1 : (n1 >= play.town ? Math.min(n1, play.town + dt / 2.4) : Math.max(n1, play.town - dt / 0.8)); if (q > 1 && q < 1.62) play.town = Math.max(play.town, 1 - smooth(q, 1.3, 1.62));
    run("wall", q > 1.86 && q < 2.45, 1.9, 0.6); run("plug", at2, 0.7, 0.3); run("charge", at2 && play.plug > 0.9, 2.6, 0.5);
    let busy = false; for (const i of [3, 4, 5]) { const k = `act${i}`, far = Math.abs(q - i); if (all) play[k] = far < 0.5 ? 1 : 0; else if (far > 0.6) play[k] = 0; else if (far < 0.035 || play[k] > 0) { play[k] = Math.min(1, play[k] + dt / LONG[i]); if (play[k] < 1) busy = true; } }
    return busy || (n1 > 0.9 && play.town < 1) || (q > 1.86 && q < 2.45 && play.wall < 1) || (at2 && play.charge < 1);
  }
  let W = 0, H = 0, tall = false, dpr = Math.min(window.devicePixelRatio || 1, 2), q = drive.q, clock = 0, last = 0, stirred = 0, raf = 0, dead = false, live = false, focal = 900, stand = null, slow = 0.016, seen = 0;
  const LOW = Math.min(1.15, dpr);
  const pixels = () => { renderer.setPixelRatio(dpr); renderer.setSize(W, H, false); U.uPx.value = dpr * clamp(H / 780, 0.85, 1.4); U.uH.value = H * dpr * 0.5; if (mirror.uMirK.value) { const k = Math.min(1, 900 / W); glass.setSize(Math.round(W * k), Math.round(H * k)); } };
  function size() {
    W = canvas.clientWidth; H = canvas.clientHeight; if (!W || !H) return;
    tall = W / H < 0.95; cam.aspect = W / H;
    cam.fov = tall ? clamp(2 * THREE.MathUtils.radToDeg(Math.atan(Math.tan(THREE.MathUtils.degToRad(18.5)) / (W / H))), 42, 66) : 2 * THREE.MathUtils.radToDeg(Math.atan(Math.tan(THREE.MathUtils.degToRad(21)) / clamp(W / H / 1.75, 0.62, 1)));     // (a squarer screen sees wider, so the picture and the words both fit)
    dpr = Math.min(dpr, Math.max(1, Math.sqrt(2.6e6 / (W * H)))); pixels();                 // (a large screen needs no more than this many pixels)
    // the end: the far edge of the circle lies at the wall's foot, and the constellation stands between the wall and the words over it
    focal = H / 2 / Math.tan(THREE.MathUtils.degToRad(cam.fov / 2)); stand = end(); const rim = (focal * (J.h(LAST) + (tall ? 0.9 : 0))) / (END - J.d(LAST) + DISC), last = clamp((stand ? stand.foot : 0.66 * H) / H - 0.5 - rim / H, -0.2, 0.14);
    if (tall) {                                                // each stop's picture stands in the middle of what its words leave free; the last number is where its subject lies
      const mid = (i, own) => { const p = panels[i], f = p ? [...p.children].find((c) => c.offsetHeight) : null; return f ? clamp((p.offsetTop + p.offsetTop + f.offsetTop) / 2 / H - 0.5 + own, -0.34, 0.12) : -0.12; };
      const lead = panels[0]?.querySelector(".lead"), s = lead ? clamp((panels[0].offsetTop + lead.offsetTop + lead.offsetHeight) / H - 0.40, 0.08, 0.21) : 0.15, a = mid(1, 0.05), b = mid(2, 0.0);
      J.sy = curve([[0, s], [0.5, 0.04], [1, a], [1.5, -0.04], [2, b], [2.5, -0.04], [3, mid(3, -0.13)], [3.5, -0.04], [4, mid(4, 0.05)], [4.5, -0.04], [5, mid(5, -0.09)], [5.5, -0.04], [LAST, last]]);
    }
    else {                                                     // each picture stands in the middle of the space its words leave free, left or right of them
      const free = (i) => { const p = panels[i]; if (!p) return 0; const l = p.offsetLeft, r = l + p.offsetWidth; return l > W - r ? clamp((l - 24) / 2 / W - 0.5, -0.3, 0) : clamp((r + 24 + W) / 2 / W - 0.5, 0, 0.3); };
      J.sy = curve([[0, -0.05], [0.5, 0], [LAST - 0.6, 0], [LAST, last]]); J.sx = curve([[0, 0.16], [0.5, 0.05], [1, 0.14], [1.5, 0.04], [2, free(2)], [2.5, 0], [3, free(3)], [3.5, 0], [4, free(4)], [4.5, 0], [5, free(5)], [5.5, 0], [LAST, 0]]);
    }
    if (live) { draw(); wake(); }
  }
  let sx = 0, sy = 0; const eye = new THREE.Vector3(), aim = new THREE.Vector3(), N3 = new THREE.Vector3(), M4 = new THREE.Matrix4(), BIAS = new THREE.Matrix4().set(0.5, 0, 0, 0.5, 0, 0.5, 0, 0.5, 0, 0, 0.5, 0.5, 0, 0, 0, 1);
  const CIRCLE = at(END, 0);
  function place() {
    const d = J.d(q), k = tall ? 1 : 0, still = 1 - smooth(Math.abs(q - 2), 0.1, 0.4), pull = k ? SCENES.reduce((v, s) => v + s.pull * near1(q, s.q, 0.5), 0) : 0;
    at(d - 6.4 * k * still - pull, J.off(q) + k * (2.2 * still - 1.5 * near1(q, 0, 0.6)), J.h(q) + 0.9 * k * (1 - still), eye); cam.position.copy(eye);
    const ahead = roadA(d + 16) * 0.72 + J.look(q) * (1 - 0.19 * k * still), toEnd = smooth(q, LAST - 0.45, LAST); let a = mix(ahead, Math.atan2(CIRCLE.x - eye.x, eye.z - CIRCLE.z), toEnd); const t = J.tip(q); for (const s of SCENES) { const w = 1 - smooth(Math.abs(q - s.q), 0.06, 0.5); if (w > 0) a = mix(a, Math.atan2(s.at.x - eye.x, eye.z - s.at.z) - (s.q === 3 ? 0.07 * k : 0), w); } 
    aim.set(eye.x + Math.sin(a) * 50, eye.y + Math.tan(t) * 50, eye.z - Math.cos(a) * 50); cam.lookAt(aim);
    sx = tall ? 0 : J.sx(q); sy = J.sy(q); cam.setViewOffset(W, H, -sx * W, -sy * H, W, H); cam.updateProjectionMatrix(); cam.updateMatrixWorld();

    U.uT.value = clock; U.uCam.value = d; U.uTown.value = 0.24 + 0.76 * play.town;
    far.position.set(eye.x * 0.86, 0, eye.z);
    const near = smooth(q, LAST - 0.55, LAST), turn = a * (tall ? Math.max(near, 1 - still) : near); let away = J.away(q), up = J.up(q) + (eye.y - 3) * 0.9, show = 1 - Math.max(near1(q, 2, 0.5), smooth(q, 2, 2.4) * (1 - near));     // (it goes out from the charger on, where it would stand behind the words, and comes back over the wall; on a tall screen the constellation is always straight ahead)
    if (near && stand) {                                       // over the wall, as large as the place left there; where the wall needs that place, it goes out
      const room = stand.top - stand.from, tallest = Math.max(40, Math.min(room - 26, (0.84 * W * TALL) / WIDE)), z = (TALL * focal) / tallest;
      away = mix(away, z, near); up = mix(up, eye.y + ((H * (0.5 + sy) - (stand.top - (room - tallest) / 2)) / focal) * z, near); show *= mix(1, smooth(room, 80, 112), near);
    }
    land.position.set(eye.x + Math.sin(turn) * away, up, eye.z - Math.cos(turn) * away); land.rotation.set(-THREE.MathUtils.degToRad(90 - J.tilt(q)), -turn, 0, "YXZ");
    land.sky.uShow.value = show; land.visible = show > 0.01; land.sky.uGrow.value = clamp((WIDE * focal) / away / 560, 0.5, 1.3);
    const cd = J.car(q) + k * (7.5 * near1(q, 0, 0.6) + 15 * near1(q, 1, 0.6)); pose(cd); const dir = car.group.rotation.y; U.uCar.value.set(car.group.position.x, car.group.position.z, Math.cos(dir), -Math.sin(dir));
    car.set({ roll: cd, charge: play.charge, gauge: play.plug, glow: 1.4, face: eye });
    for (const s of SCENES) { s.act.group.visible = Math.abs(q - s.q) < 0.95; if (s.act.group.visible) s.act.set(play[`act${s.q}`], clock); }
    stop2.visible = q > 1.4 && q < 2.9;
    if (stop2.visible) {
      setWall(play.wall); cable.visible = play.plug > 0.01; cable.geometry.setDrawRange(0, Math.floor((cable.full * smooth(play.plug, 0, 0.9)) / 72) * 72); flow.visible = play.plug > 0.95;
      if (flow.visible) { for (let i = 0; i < 9; i++) { flow.line.getPointAt((i / 9 + clock * 0.14) % 1, dummy.position); dummy.scale.setScalar(smooth(play.charge, 0, 0.12)); dummy.updateMatrix(); flow.setMatrixAt(i, dummy.matrix); } flow.instanceMatrix.needsUpdate = true; }
    }
    // the sun's shadows cover the piece of road ahead; their map moves in whole steps of its own grid, so that edges do not crawl
    N3.set(eye.x + Math.sin(a) * AREA * 0.62, 0, eye.z - Math.cos(a) * AREA * 0.62); const u = N3.dot(S1), v = N3.dot(S2); N3.addScaledVector(S1, Math.round(u / STEP) * STEP - u).addScaledVector(S2, Math.round(v / STEP) * STEP - v); sun.target.position.copy(N3); sun.position.copy(N3).addScaledVector(SUN, 130);

  }
  function draw() {
    place();
    if (mirror.uMirK.value) {                                  // the same view from under the road, for what its top mirrors
      back.position.set(eye.x, -eye.y, eye.z); back.up.set(0, -1, 0); back.lookAt(aim.x, -aim.y, aim.z); back.fov = cam.fov; back.aspect = cam.aspect; back.setViewOffset(W, H, sx * W, -sy * H, W, H); back.updateProjectionMatrix(); back.updateMatrixWorld();
      mirror.uMirM.value.copy(BIAS).multiply(back.projectionMatrix).multiply(M4.copy(back.matrixWorld).invert());
      renderer.setRenderTarget(glass); renderer.clear(); renderer.render(scene, back); renderer.setRenderTarget(null);
    }
    renderer.shadowMap.needsUpdate = true; renderer.render(scene, cam);
  }
  const REST = 3500;       // REST: milliseconds the small movements go on once everything has arrived
  function frame(now) {
    raf = 0; if (dead) return;
    const dt = clamp((now - last) / 1000, 0, 0.05); last = now;       // (never less than nothing: a frame's time can be older than the scroll that asked for it)
    q = drive.step(dt); if (perform(dt) || drive.moving) stirred = now;
    clock += dt * clamp((REST - (now - stirred)) / 900); draw(); onLeg?.(q);
    // a machine that cannot keep up gives up pixels first, then the mirror, rather than stutter
    if (++seen > 20) { if (dt < 0.049 || dt < slow * 2) slow = slow * 0.95 + dt * 0.05; if (seen > 60 && slow > 0.027) { if (dpr > LOW + 0.01) { dpr = Math.max(LOW, dpr * 0.8); pixels(); draw(); } else mirror.uMirK.value = 0; seen = 0; slow = 0.016; } }        // (a canvas that changes size is emptied, so it is drawn again at once)
    if (drive.moving || now - stirred < REST) wake();
  }
  const wake = () => { if (!raf && live && !dead && !document.hidden) raf = requestAnimationFrame(frame); };
  const stir = () => { if (!raf) { last = performance.now(); seen = 0; } stirred = performance.now(); wake(); }; drive.wake = stir;
  const onShow = () => { if (!document.hidden) { last = performance.now(); wake(); } };
  const ro = new ResizeObserver(size); ro.observe(canvas);
  const lost = (e) => { e.preventDefault(); if (!dead) onLost?.(); }; canvas.addEventListener("webglcontextlost", lost);      // a phone short of memory can take the picture away: the page then goes back to its list
  document.addEventListener("visibilitychange", onShow);
  // every stop is made ready before the first picture, so none makes the reader wait: the programs are built in the background
  // (the page stays quick meanwhile), then the town and the charger are drawn once, unseen, a frame apart
  const pause = () => new Promise((r) => (document.hidden ? setTimeout(r, 30) : requestAnimationFrame(r)));
  const ready = (async () => {
    size(); q = 2; perform(0, true); place(); const a = renderer.compileAsync(scene, cam); renderer.setRenderTarget(glass); const b = renderer.compileAsync(scene, back); renderer.setRenderTarget(null); await Promise.all([a, b]);
    for (const s of [1, 2, 3, 4, 5, 0.6]) { await pause(); if (dead) return; q = s; perform(0, true); draw(); }
    await pause(); if (dead) return; q = drive.q; perform(0, false); live = true; draw(); onLeg?.(q); stir(); document.fonts?.ready.then(() => dead || size());
  })();
  return {
    ready, get q() { return q; }, info: () => ({ dpr, slow, mirror: mirror.uMirK.value, calls: renderer.info.render.calls, triangles: renderer.info.render.triangles, play: { ...play } }),
    settle(v) { if (!live) return; if (v !== undefined) drive.put(v); q = drive.q; perform(0, true); draw(); onLeg?.(q); },         // a place with everything there finished, at once
    size, dispose() { dead = true; canvas.removeEventListener("webglcontextlost", lost); cancelAnimationFrame(raf); ro.disconnect(); document.removeEventListener("visibilitychange", onShow);
      scene.traverse((o) => { o.geometry?.dispose?.(); for (const m of [].concat(o.material ?? [])) m.dispose?.(); }); glass.dispose(); env.dispose(); fill.dispose(); renderer.dispose(); },
  };
}
