// One tooltip for every chart and map on the page: on hover over a mark or a tap on it, and on the arrow keys when a chart has
// focus (Tab reaches each chart once, not each mark). The read-out is an aria-live region, so a screen reader hears
// each mark as the arrow keys reach it. Text is set with textContent, never innerHTML; its first line is the name.
// Listening is delegated to the document and the text is read when shown, so a map whose tab or frame changes its
// marks' text (data-tip) needs nothing re-bound.
const tip = document.getElementById("tip");
if (tip) {
  let current = null;
  const show = (el, x, y) => {
    const lines = (el.getAttribute("data-tip") || "").split("\n");
    tip.replaceChildren();
    lines.forEach((ln, i) => {
      if (i) tip.appendChild(document.createElement("br"));
      if (i === 0) { const b = document.createElement("b"); b.textContent = ln; tip.appendChild(b); }
      else tip.appendChild(document.createTextNode(ln));
    });
    tip.hidden = false;
    const r = tip.getBoundingClientRect();
    let left = x + 14, top = y + 14;
    if (left + r.width > innerWidth - 8) left = x - r.width - 14;
    if (top + r.height > innerHeight - 8) top = y - r.height - 14;
    tip.style.left = Math.max(6, left) + "px";
    tip.style.top = Math.max(6, top) + "px";
  };
  const hide = () => { current = null; tip.hidden = true; document.querySelectorAll(".chart .on").forEach((e) => e.classList.remove("on")); };
  const markOf = (t) => (t instanceof Element ? t.closest(".chart [data-tip]") : null);
  document.addEventListener("pointermove", (e) => {
    const el = markOf(e.target);
    if (el) { current = el; show(el, e.clientX, e.clientY); }
    else if (current) hide();
  }, { passive: true });
  document.addEventListener("pointerleave", hide);
  // a tap (touch or pen) shows the same read-out, since there is no hover to show it
  document.addEventListener("pointerdown", (e) => {
    if (e.pointerType === "mouse") return;
    const el = markOf(e.target);
    if (el) { current = el; show(el, e.clientX, e.clientY); }
    else if (current) hide();
  }, { passive: true });
  // keyboard: a focused chart steps through its marks in document order
  const pos = new WeakMap();
  document.addEventListener("keydown", (e) => {
    const svg = e.target instanceof Element ? e.target.closest("svg.chart[tabindex]") : null;
    if (!svg || svg.hasAttribute("data-own-keys")) return;
    const marks = [...svg.querySelectorAll("[data-tip]")];
    if (!marks.length) return;
    let i = pos.get(svg) ?? -1;
    const go = (k) => {
      marks.forEach((m) => m.classList.remove("on"));
      i = (k + marks.length) % marks.length;
      pos.set(svg, i);
      const m = marks[i];
      m.classList.add("on");
      const r = m.getBoundingClientRect();
      show(m, r.left + r.width / 2, r.top + Math.min(r.height / 2, 40));
    };
    if (e.key === "ArrowRight" || e.key === "ArrowDown") { e.preventDefault(); go(i + 1); }
    else if (e.key === "ArrowLeft" || e.key === "ArrowUp") { e.preventDefault(); go(i - 1); }
    else if (e.key === "Home") { e.preventDefault(); go(0); }
    else if (e.key === "End") { e.preventDefault(); go(marks.length - 1); }
    else if (e.key === "Escape") hide();
  });
  document.addEventListener("focusout", (e) => { if (e.target instanceof Element && e.target.matches("svg.chart")) hide(); });
  addEventListener("scroll", () => { if (!document.activeElement?.matches?.("svg.chart")) hide(); }, { passive: true });
}

// The same read-out, for components that place it themselves (the dot strips find the nearest dot).
export function showTip(text, x, y) {
  const t = document.getElementById("tip");
  if (!t) return;
  const lines = String(text).split("\n");
  t.replaceChildren();
  lines.forEach((ln, i) => {
    if (i) t.appendChild(document.createElement("br"));
    if (i === 0) { const b = document.createElement("b"); b.textContent = ln; t.appendChild(b); }
    else t.appendChild(document.createTextNode(ln));
  });
  t.hidden = false;
  const r = t.getBoundingClientRect();
  let left = x + 14, top = y + 14;
  if (left + r.width > innerWidth - 8) left = x - r.width - 14;
  if (top + r.height > innerHeight - 8) top = y - r.height - 14;
  t.style.left = Math.max(6, left) + "px";
  t.style.top = Math.max(6, top) + "px";
}
export function hideTip() { const t = document.getElementById("tip"); if (t) t.hidden = true; }

// Wide tables scroll sideways inside their box; a keyboard can reach and scroll each one, named by its caption.
for (const tw of document.querySelectorAll(".tw")) {
  if (tw.hasAttribute("tabindex")) continue;
  tw.setAttribute("tabindex", "0");
  tw.setAttribute("role", "region");
  const cap = tw.querySelector("caption")?.textContent?.replace(/\s+/g, " ").trim();
  if (cap) tw.setAttribute("aria-label", cap);
}
