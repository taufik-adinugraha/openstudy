// The turntable beside a lesson's title (pages/learn/trees.astro, networks.astro, validation.astro).
//   lessonOpening(() => import("./open-tree.js"), async () => data, { reduced });       data: what the scene shows, asked for only when it is drawn
// Without WebGL, with Save-Data or when anything fails, the flat picture in the page stays (the class "glossy", set in the page's head
// script, says that the scene is to be drawn). It also tells the lab's plate how wide the scroll bar is (--sbw, styles/lesson.css).
export function lessonOpening(scene, data, { reduced }) {
  const html = document.documentElement, $ = (s) => document.querySelector(s), bar = () => html.style.setProperty("--sbw", `${innerWidth - html.clientWidth}px`); bar(); addEventListener("resize", bar);
  const canvas = $("[data-scene]"), act = $("[data-act]"), btn = $("[data-toggle]"); let it = null, moving = false;
  const plain = () => { it?.dispose(); it = null; act.hidden = true; html.classList.remove("glossy"); };
  btn.addEventListener("click", () => it?.play(!moving));
  if (html.classList.contains("glossy")) Promise.all([scene(), data(), document.fonts?.load('600 40px "IBM Plex Sans"')]).then(async ([{ opening }, shown]) => {
    it = opening(canvas, { data: shown, still: reduced, onMove: (yes) => { moving = yes; btn.textContent = yes ? "Pause" : "Play"; }, onLost: plain });
    await it.ready; if (!it) return; canvas.classList.add("on"); act.hidden = reduced;
  }).catch((e) => { console.error(e); plain(); });
}
