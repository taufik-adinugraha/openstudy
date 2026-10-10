// The atlas profile's 3D viewer: one WebGL canvas, reused from one satellite to the next.
//
// Loaded only when a profile with a model is first opened (the page imports this module
// dynamically), so a reader who never opens one never downloads three.js's loaders or the
// Draco decoder. The models are Draco-compressed GLB files (src/data/atlas-models.json);
// the decoder lives at /learn/atlas/draco/ and is fetched once, on the first model.
//
// Every model was normalised when it was converted: centred at the origin, its longest side
// 2 units, +Y up. So one camera rule fits them all: a three-quarter view from above and to
// one side, far enough back for the whole bounding sphere.
//
// Light: a neutral studio environment (RoomEnvironment) for the metals and foils of the NASA
// models, plus one warm key light standing in for the sun. Under reduced motion the model
// never turns by itself and the controls stop without easing.

import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { DRACOLoader } from "three/examples/jsm/loaders/DRACOLoader.js";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

const VIEW = new THREE.Vector3(1.15, 0.62, 1.35).normalize();   // the three-quarter starting view
const FOV = 32;

export function createViewer(host, { reducedMotion = false, onFirstFrame } = {}) {
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "low-power" });
  } catch (e) {
    return null;
  }
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  renderer.setPixelRatio(dpr);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.setClearColor(0x000000, 0);
  const canvas = renderer.domElement;
  canvas.className = "mv-canvas";
  host.prepend(canvas);

  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  const room = new RoomEnvironment();
  scene.environment = pmrem.fromScene(room, 0.04).texture;
  room.dispose?.();
  scene.environmentIntensity = 0.75;
  const sun = new THREE.DirectionalLight(0xfff1dc, 2.2);
  sun.position.set(3, 4, 2);
  scene.add(sun);
  scene.add(new THREE.HemisphereLight(0xbfd6ff, 0x1a1410, 0.5));

  const camera = new THREE.PerspectiveCamera(FOV, 1, 0.01, 100);
  const controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  // The wheel scrolls the profile, and a vertical swipe scrolls it on a phone: the model turns
  // with a sideways drag, and the + and - buttons zoom. OrbitControls sets touch-action to none
  // when it attaches, so this comes after it.
  controls.enableZoom = false;
  canvas.style.touchAction = "pan-y";
  controls.enableDamping = !reducedMotion;
  controls.dampingFactor = 0.08;
  controls.rotateSpeed = 0.8;
  controls.autoRotate = !reducedMotion;
  controls.autoRotateSpeed = 0.7;
  // A person who turns it has taken over: it stops turning by itself.
  controls.addEventListener("start", () => { controls.autoRotate = false; wake(); });
  controls.addEventListener("change", () => wake());

  const draco = new DRACOLoader().setDecoderPath("/learn/atlas/draco/");
  const loader = new GLTFLoader().setDRACOLoader(draco);

  let model = null, home = { dist: 4 }, running = false, idleFrames = 0, visible = true, first = true;
  let token = 0;

  function size() {
    const w = Math.max(1, host.clientWidth), h = Math.max(1, host.clientHeight);
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    wake();
  }
  const ro = new ResizeObserver(size);
  ro.observe(host);
  const io = new IntersectionObserver((es) => { visible = es[0].isIntersecting; wake(); });
  io.observe(host);
  // The profile is rebuilt for every satellite; the canvas moves into the new one.
  function attach(next) {
    if (next === host) return;
    ro.unobserve(host); io.unobserve(host);
    host = next; host.prepend(canvas);
    ro.observe(host); io.observe(host);
    size();
  }

  function frame() {
    if (!visible) { stop(); return; }
    const moved = controls.update();
    renderer.render(scene, camera);
    if (first && model) { first = false; onFirstFrame?.(); }
    // Keep drawing while it turns or eases; otherwise stop after a moment and wait.
    idleFrames = controls.autoRotate || moved ? 0 : idleFrames + 1;
    if (idleFrames > 30) stop();
  }
  function wake() { idleFrames = 0; if (!running && visible) { running = true; renderer.setAnimationLoop(frame); } }
  function stop() { running = false; renderer.setAnimationLoop(null); }

  function disposeModel() {
    if (!model) return;
    scene.remove(model);
    model.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      const mats = o.material ? (Array.isArray(o.material) ? o.material : [o.material]) : [];
      for (const m of mats) {
        for (const v of Object.values(m)) if (v && v.isTexture) v.dispose();
        m.dispose();
      }
    });
    model = null;
  }

  function frameModel(obj) {
    const sphere = new THREE.Box3().setFromObject(obj).getBoundingSphere(new THREE.Sphere());
    obj.position.sub(sphere.center);
    const r = Math.max(0.2, sphere.radius);
    // The bounding sphere is generous for a long, flat model, so frame a little inside it.
    const dist = (r / Math.sin((FOV / 2) * Math.PI / 180)) * 0.86;
    home = { dist };
    controls.minDistance = r * 0.6;
    controls.maxDistance = dist * 3;
    reset();
  }
  function reset() {
    controls.target.set(0, 0, 0);
    camera.position.copy(VIEW).multiplyScalar(home.dist);
    camera.near = home.dist / 100; camera.far = home.dist * 10;
    camera.updateProjectionMatrix();
    controls.update();
    wake();
  }

  return {
    canvas,
    attach,
    // Load one model; resolves when it is in the scene. A later load cancels an earlier one.
    load(url, onProgress) {
      const my = ++token;
      return new Promise((resolve, reject) => {
        loader.load(url, (gltf) => {
          if (my !== token) { resolve(false); return; }
          disposeModel();
          model = gltf.scene;
          frameModel(model);
          scene.add(model);
          first = true;
          controls.autoRotate = !reducedMotion;
          size();
          resolve(true);
        }, (ev) => onProgress?.(ev.loaded, ev.total), (err) => { if (my === token) reject(err); else resolve(false); });
      });
    },
    clear() { token++; disposeModel(); renderer.clear(); },
    // Keyboard and button controls: turn about the vertical axis, move closer or farther.
    turn(deg) {
      controls.autoRotate = false;
      const a = (deg * Math.PI) / 180, p = camera.position.clone().sub(controls.target);
      p.applyAxisAngle(new THREE.Vector3(0, 1, 0), a);
      camera.position.copy(controls.target).add(p);
      controls.update(); wake();
    },
    tilt(deg) {
      controls.autoRotate = false;
      const p = camera.position.clone().sub(controls.target);
      const s = new THREE.Spherical().setFromVector3(p);
      s.phi = Math.min(Math.PI - 0.15, Math.max(0.15, s.phi - (deg * Math.PI) / 180));
      camera.position.copy(controls.target).add(new THREE.Vector3().setFromSpherical(s));
      controls.update(); wake();
    },
    zoom(f) {
      controls.autoRotate = false;
      const p = camera.position.clone().sub(controls.target);
      const d = Math.min(controls.maxDistance, Math.max(controls.minDistance, p.length() * f));
      camera.position.copy(controls.target).add(p.setLength(d));
      controls.update(); wake();
    },
    reset() { controls.autoRotate = !reducedMotion; reset(); },
    pause() { stop(); },
    resume() { wake(); },
    dispose() {
      token++; stop(); ro.disconnect(); io.disconnect(); disposeModel();
      controls.dispose(); draco.dispose(); pmrem.dispose(); renderer.dispose(); renderer.forceContextLoss(); canvas.remove();
    },
  };
}
