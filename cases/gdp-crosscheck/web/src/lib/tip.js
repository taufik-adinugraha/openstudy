// One tooltip for every chart on the page: on hover over a mark or a period, and on the arrow
// keys when a chart has focus (Tab reaches each chart once, not each point). The read-out is an
// aria-live region, so a screen reader hears each period as the arrow keys reach it. Text is set
// with textContent, never innerHTML; its first line is the period or name.
const tip = document.getElementById("tip");
if (tip) {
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
  const hide = () => { tip.hidden = true; document.querySelectorAll(".chart .on").forEach((e) => e.classList.remove("on")); };
  document.querySelectorAll(".chart [data-tip]").forEach((el) => {
    el.addEventListener("pointermove", (e) => show(el, e.clientX, e.clientY));
    el.addEventListener("pointerleave", hide);
  });
  document.querySelectorAll("svg.chart[tabindex]").forEach((svg) => {
    const marks = [...svg.querySelectorAll("[data-tip]")];
    if (!marks.length) return;
    let i = -1;
    const go = (k) => {
      marks.forEach((m) => m.classList.remove("on"));
      i = (k + marks.length) % marks.length;
      const m = marks[i];
      m.classList.add("on");
      const r = m.getBoundingClientRect();
      show(m, r.left + r.width / 2, r.top + Math.min(r.height / 2, 40));
    };
    svg.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight" || e.key === "ArrowDown") { e.preventDefault(); go(i + 1); }
      else if (e.key === "ArrowLeft" || e.key === "ArrowUp") { e.preventDefault(); go(i - 1); }
      else if (e.key === "Home") { e.preventDefault(); go(0); }
      else if (e.key === "End") { e.preventDefault(); go(marks.length - 1); }
      else if (e.key === "Escape") hide();
    });
    svg.addEventListener("blur", hide);
  });
  addEventListener("scroll", () => { if (!document.activeElement?.matches?.("svg.chart")) hide(); }, { passive: true });
}
