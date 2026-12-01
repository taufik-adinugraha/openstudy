// The page's furniture in the browser, the same on the main page and the article: outside links open in a new tab,
// the word list opens when a link points at it, the section chips follow the reader, pictures fade in once, and the
// "Top" button appears after a scroll.
for (const a of document.querySelectorAll('a[href^="http"], a[href^="//"]')) {
  if (!a.host || a.host === location.host) continue;
  a.target = "_blank";
  const rels = new Set((a.rel || "").split(/\s+/).filter(Boolean));
  rels.add("noopener");
  a.rel = [...rels].join(" ");
}
for (const a of document.querySelectorAll('a[href="#glossary"]')) {
  a.addEventListener("click", () => { const d = document.getElementById("glossary"); if (d) d.open = true; });
}
const bar = document.querySelector(".stamp-bar");
const setBar = () => { if (bar) document.documentElement.style.setProperty("--hdr", `${bar.offsetHeight}px`); };
setBar();
addEventListener("resize", setBar, { passive: true });
const chips = [...document.querySelectorAll(".secnav a[data-sec]")];
const starts = chips.map((a) => document.getElementById(a.dataset.sec ?? "")).filter(Boolean);
const strip = document.querySelector(".secnav-in");
let shown = "", queued = false;
const track = () => {
  queued = false;
  const line = innerHeight * 0.35;
  let cur = "";
  for (const el of starts) if (el.getBoundingClientRect().top <= line) cur = el.id;
  if (cur === shown) return;
  shown = cur;
  for (const a of chips) {
    if (a.dataset.sec === cur) { a.setAttribute("aria-current", "true"); if (strip) strip.scrollTo({ left: a.offsetLeft - 16, behavior: "auto" }); }
    else a.removeAttribute("aria-current");
  }
};
if (chips.length) {
  addEventListener("scroll", () => { if (!queued) { queued = true; requestAnimationFrame(track); } }, { passive: true });
  addEventListener("resize", track, { passive: true });
  track();
}
const vizzes = [...document.querySelectorAll(".viz")];
if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const io = new IntersectionObserver((es) => { for (const e of es) if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); } }, { rootMargin: "0px 0px -8% 0px" });
  vizzes.forEach((v) => io.observe(v));
} else vizzes.forEach((v) => v.classList.add("in"));
const totop = document.querySelector(".totop");
if (totop) {
  const sync = () => { if (window.scrollY > 600) totop.setAttribute("data-show", ""); else totop.removeAttribute("data-show"); };
  addEventListener("scroll", sync, { passive: true });
  sync();
  totop.addEventListener("click", () => window.scrollTo({ top: 0, behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" }));
}
