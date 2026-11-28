// The dashboard in "Explore the data": starts each tool on its part of the page, and keeps the tools' chips in step
// with the tool on screen. Each tool is on its own, so one that cannot start leaves the others working.
import { initCity } from "./explore-city.js";
import { initRiders } from "./explore-riders.js";
import { initShare } from "./explore-share.js";
import { initClock } from "./explore-clock.js";
import { initJam } from "./explore-jam.js";
import { initCost } from "./explore-cost.js";
import { initAir } from "./explore-air.js";

const root = document.getElementById("xd");
if (root) {
  for (const [k, init] of [["city", initCity], ["riders", initRiders], ["share", initShare], ["clock", initClock], ["jam", initJam], ["cost", initCost], ["air", initAir]]) {
    try { init(root.querySelector(`[data-tool="${k}"]`)); } catch (e) { console.error(`explore: ${k}`, e); }
  }
  // the tools' chips sit under the page's own section chips, whatever their height
  const sec = document.querySelector(".secnav");
  const setTop = () => root.style.setProperty("--xd-sec", `${sec ? sec.offsetHeight : 0}px`);
  setTop();
  addEventListener("resize", setTop, { passive: true });
  const links = [...root.querySelectorAll(".xd-nav a[data-x]")];
  const heads = links.map((a) => document.getElementById(a.dataset.x)).filter(Boolean);
  const strip = root.querySelector(".xd-nav-in");
  let shown = null, queued = false;
  const track = () => {
    queued = false;
    const line = innerHeight * 0.4;
    let cur = "";
    for (const el of heads) if (el.getBoundingClientRect().top <= line) cur = el.id;
    if (cur === shown) return;
    shown = cur;
    for (const a of links) {
      if (a.dataset.x === cur) { a.setAttribute("aria-current", "true"); if (strip) strip.scrollTo({ left: a.offsetLeft - 16, behavior: "auto" }); }
      else a.removeAttribute("aria-current");
    }
  };
  if (links.length) {
    addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(track); } }, { passive: true });
    track();
  }
}
