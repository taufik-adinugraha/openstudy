// The product space in three dimensions (the old case's picture, rebuilt for 2024 by its own rules): every product a
// dot at the place the pipeline gave it, a line between two products that the same countries tend to export, and the
// products Indonesia exports competitively lit. The file (public/data/space_2024.json) and three.js load only when the
// reader asks for the picture or scrolls to it. Nothing here computes a result.
const root = document.querySelector("[data-space]");
if (root) {
  const box = root.querySelector(".space-box"), cv = root.querySelector("canvas"), tip = root.querySelector(".space-tip"), go = root.querySelector(".space-go");
  let started = false;
  const start = async () => {
    if (started) return;
    started = true;
    go.textContent = "Loading…";
    try {
      const [THREE, { OrbitControls }, D] = await Promise.all([import("three"), import("three/addons/controls/OrbitControls.js"),
        fetch(`${root.dataset.base}/data/space_2024.json`).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json(); })]);
      go.remove();
      const css = getComputedStyle(document.documentElement);
      const col = (name, fallback) => new THREE.Color(css.getPropertyValue(name).trim() || fallback);
      const LIT = col("--accent", "#D9722C"), DIM = col("--structure", "#AEB6C2");
      const renderer = new THREE.WebGLRenderer({ canvas: cv, antialias: true, alpha: true });
      renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
      const scene = new THREE.Scene();
      const camera = new THREE.PerspectiveCamera(50, 1, 0.01, 10);
      camera.position.set(0.55, 0.35, 0.75);
      const controls = new OrbitControls(camera, cv);
      controls.enableDamping = true; controls.autoRotate = !matchMedia("(prefers-reduced-motion: reduce)").matches; controls.autoRotateSpeed = 0.5;
      const n = D.nodes.length, idx = new Map(D.nodes.map((d, i) => [d.id, i]));
      const pos = new Float32Array(n * 3), colr = new Float32Array(n * 3), size = new Float32Array(n);
      const tmax = Math.max(...D.nodes.map((d) => d.t));
      D.nodes.forEach((d, i) => {
        pos.set([d.x, d.y, d.z], i * 3);
        const c = d.l ? LIT : DIM;
        colr.set([c.r, c.g, c.b], i * 3);
        size[i] = (d.l ? 0.016 : 0.008) * (0.7 + 1.6 * Math.sqrt(d.t / tmax));
      });
      const g = new THREE.BufferGeometry();
      g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
      g.setAttribute("color", new THREE.BufferAttribute(colr, 3));
      g.setAttribute("size", new THREE.BufferAttribute(size, 1));
      const mat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexColors: true,
        vertexShader: "attribute float size; varying vec3 vc; void main(){ vc = color; vec4 mv = modelViewMatrix * vec4(position,1.0); gl_PointSize = size * 900.0 / -mv.z; gl_Position = projectionMatrix * mv; }",
        fragmentShader: "varying vec3 vc; void main(){ float d = length(gl_PointCoord - 0.5); if (d > 0.5) discard; float a = smoothstep(0.5, 0.0, d); gl_FragColor = vec4(vc, 0.25 + 0.75 * a); }" });
      const points = new THREE.Points(g, mat);
      scene.add(points);
      const ep = new Float32Array(D.edges.length * 6);
      D.edges.forEach(([a, b], k) => { const i = idx.get(a), j = idx.get(b); ep.set([pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2], pos[j * 3], pos[j * 3 + 1], pos[j * 3 + 2]], k * 6); });
      const eg = new THREE.BufferGeometry();
      eg.setAttribute("position", new THREE.BufferAttribute(ep, 3));
      scene.add(new THREE.LineSegments(eg, new THREE.LineBasicMaterial({ color: DIM, transparent: true, opacity: 0.12 })));
      const fit = () => { const w = box.clientWidth, h = box.clientHeight; renderer.setSize(w, h, false); camera.aspect = w / h; camera.updateProjectionMatrix(); };
      fit(); addEventListener("resize", fit, { passive: true });
      // the nearest dot under the pointer, found on the screen
      const v = new THREE.Vector3();
      const near = (px, py) => {
        const r = cv.getBoundingClientRect();
        let best = -1, bd = 14 * 14;
        for (let i = 0; i < n; i++) {
          v.set(pos[i * 3], pos[i * 3 + 1], pos[i * 3 + 2]).project(camera);
          if (v.z > 1) continue;
          const dx = (v.x * 0.5 + 0.5) * r.width - px, dy = (-v.y * 0.5 + 0.5) * r.height - py, d2 = dx * dx + dy * dy;
          if (d2 < bd) { bd = d2; best = i; }
        }
        return best;
      };
      const show = (e) => {
        const r = cv.getBoundingClientRect(), i = near(e.clientX - r.left, e.clientY - r.top);
        if (i < 0) { tip.hidden = true; return; }
        const d = D.nodes[i];
        tip.textContent = `${d.n} (heading ${d.id}, ${D.chapters[d.c] ?? `chapter ${d.c}`}). ${d.l ? "Indonesia exports it competitively." : "Indonesia does not export it competitively."} Complexity score ${d.p.toFixed(2)}.`;
        tip.hidden = false;
      };
      cv.addEventListener("pointermove", show);
      cv.addEventListener("pointerdown", () => { controls.autoRotate = false; });
      cv.addEventListener("pointerleave", () => { tip.hidden = true; });
      let visible = true;
      if ("IntersectionObserver" in window) new IntersectionObserver((es) => { for (const e of es) visible = e.isIntersecting; }).observe(box);
      const loop = () => { if (visible) { controls.update(); renderer.render(scene, camera); } requestAnimationFrame(loop); };
      loop();
    } catch (e) {
      go.textContent = "The 3-D picture could not be loaded.";
      go.disabled = true;
      console.error("space3d", e);
    }
  };
  go.addEventListener("click", start);
  if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches && !matchMedia("(max-width: 40rem)").matches) {
    const io = new IntersectionObserver((es) => { for (const e of es) if (e.isIntersecting) { io.disconnect(); start(); } }, { rootMargin: "200px" });
    io.observe(box);
  }
}
