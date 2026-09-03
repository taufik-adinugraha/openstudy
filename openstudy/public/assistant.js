/* The navigation assistant, whole, in one file.
 *
 * WHY ONE FILE AND NOT A COMPONENT. It has to appear on 41 pages built by 11 separate
 * Astro apps, each with its own root, none able to import from another — the constraint
 * that has shaped every shared thing in this repo. A component would mean 41 copies of
 * the markup, the styles and the fetch logic, drifting. This is served once from
 * /assistant.js and every page includes it with a single script tag: one copy, one place
 * to fix, and the pages stay static files.
 *
 * It injects its own markup and styles so a page needs to know nothing about it.
 *
 * PLACEMENT. Bottom LEFT, because .totop already owns bottom right on every page and
 * appears on scroll — putting a launcher there would have them fighting exactly when a
 * reader is deepest into an article. That collision has happened once on this site
 * already, between the Top button and the technical-view pill on mobile.
 *
 * No JavaScript, no widget, and nothing else on the page changes. That is the right
 * failure: navigation help is an addition, and every page is readable without it.
 */
(function () {
  "use strict";
  if (window.__askMounted) return;
  window.__askMounted = true;

  var ENDPOINT = "/assistant/api/ask";
  var OPEN_KEY = "openstudy.ask.open";

  /* ── styles ───────────────────────────────────────────────────────────────────────
     Written against the site's own tokens where they exist, with literal fallbacks,
     because this file is shared across eleven apps whose token names agree but whose
     values do not. */
  var css = `
  .ask-fab { position: fixed; left: 1rem; bottom: 1rem; z-index: 80;
    display: inline-flex; align-items: center; gap: 0.4rem; padding: 0.5rem 0.8rem;
    font-family: var(--sans, "IBM Plex Sans", system-ui, sans-serif); font-size: 0.82rem;
    color: var(--accent, #8fd6c8); background: var(--ground, #0d1117);
    border: 1px solid var(--accent, #8fd6c8); border-radius: 2px; cursor: pointer;
    -webkit-backdrop-filter: blur(6px); backdrop-filter: blur(6px); }
  .ask-fab:hover, .ask-fab:focus-visible { background: var(--accent, #8fd6c8);
    color: var(--ground, #0d1117); }
  /* An author rule setting display:flex OUTRANKS the UA stylesheet's [hidden] rule, so
     setting panel.hidden did nothing and the panel was open on every page load. Found by
     screenshotting the closed state instead of assuming it. No backticks in here: this
     block lives inside a template literal, and one of them ended the string and broke
     the whole file. */
  .ask-panel[hidden], .ask-fab[hidden] { display: none !important; }
  .ask-panel { position: fixed; left: 1rem; bottom: 1rem; z-index: 81;
    width: min(24rem, calc(100vw - 2rem)); max-height: min(32rem, calc(100vh - 2rem));
    display: flex; flex-direction: column;
    font-family: var(--sans, "IBM Plex Sans", system-ui, sans-serif);
    background: var(--ground, #0d1117); border: 1px solid var(--rule, #223);
    border-radius: 2px; box-shadow: 0 8px 40px rgba(0,0,0,0.45); }
  .ask-head { display: flex; align-items: baseline; gap: 0.5rem; padding: 0.6rem 0.7rem;
    border-bottom: 1px solid var(--rule, #223); }
  .ask-head b { font-size: 0.82rem; color: var(--ink, #e6edf3); font-weight: 600; }
  .ask-head span { font-size: 0.72rem; color: var(--muted, #8a9); }
  .ask-x { margin-left: auto; background: none; border: 0; cursor: pointer;
    color: var(--muted, #8a9); font-size: 1rem; line-height: 1; padding: 0 0.2rem; }
  .ask-x:hover, .ask-x:focus-visible { color: var(--ink, #e6edf3); }
  .ask-log { overflow-y: auto; padding: 0.7rem; display: flex; flex-direction: column;
    gap: 0.7rem; font-size: 0.82rem; line-height: 1.55; color: var(--ink, #e6edf3); }
  .ask-hint { color: var(--muted, #8a9); }
  .ask-hint b { color: var(--ink, #e6edf3); font-weight: 600; }
  .ask-q { color: var(--muted, #8a9); }
  .ask-q::before { content: "you  "; color: var(--accent, #8fd6c8); }
  .ask-a { white-space: pre-wrap; }
  .ask-links { display: flex; flex-direction: column; gap: 0.2rem; margin-top: 0.35rem; }
  .ask-links a { color: var(--accent, #8fd6c8); text-decoration: underline;
    text-underline-offset: 2px; font-size: 0.8rem; }
  .ask-kind { font-size: 0.68rem; letter-spacing: 0.04em; text-transform: uppercase;
    color: var(--muted, #8a9); }
  .ask-form { display: flex; gap: 0.4rem; padding: 0.6rem 0.7rem;
    border-top: 1px solid var(--rule, #223); }
  .ask-form input { flex: 1 1 auto; min-width: 0; padding: 0.45rem 0.5rem;
    font: inherit; font-size: 0.82rem; color: var(--ink, #e6edf3);
    background: transparent; border: 1px solid var(--rule, #223); border-radius: 2px; }
  .ask-form input:focus-visible { outline: 2px solid var(--accent, #8fd6c8);
    outline-offset: 1px; }
  .ask-form button { padding: 0.45rem 0.6rem; font: inherit; font-size: 0.8rem;
    color: var(--accent, #8fd6c8); background: transparent;
    border: 1px solid var(--accent, #8fd6c8); border-radius: 2px; cursor: pointer; }
  .ask-form button[disabled] { opacity: 0.5; cursor: default; }
  @media print { .ask-fab, .ask-panel { display: none !important; } }
  @media (max-width: 26rem) { .ask-panel { left: 0.5rem; bottom: 0.5rem;
    width: calc(100vw - 1rem); } .ask-fab { left: 0.5rem; bottom: 0.5rem; } }
  `;
  var style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  /* ── markup ────────────────────────────────────────────────────────────────────── */
  var fab = document.createElement("button");
  fab.type = "button";
  fab.className = "ask-fab";
  fab.setAttribute("aria-expanded", "false");
  fab.innerHTML = '<span aria-hidden="true">&#9663;</span> Find something';

  var panel = document.createElement("div");
  panel.className = "ask-panel";
  panel.setAttribute("role", "dialog");
  panel.setAttribute("aria-label", "Find something on this site");
  panel.hidden = true;
  panel.innerHTML =
    '<div class="ask-head"><b>Find something</b><span>pages and words, not opinions</span>' +
    '<button type="button" class="ask-x" aria-label="Close">&times;</button></div>' +
    '<div class="ask-log" aria-live="polite"></div>' +
    '<form class="ask-form"><input type="text" name="q" autocomplete="off" ' +
    'placeholder="Where is the rice study?" maxlength="500" ' +
    'aria-label="Your question" /><button type="submit">Ask</button></form>';

  document.body.appendChild(fab);
  document.body.appendChild(panel);

  var log = panel.querySelector(".ask-log");
  var form = panel.querySelector(".ask-form");
  var input = form.querySelector("input");
  var send = form.querySelector("button");

  /* The opening line does the work a placeholder cannot: it says what this will and will
     not do, so nobody spends their first question discovering the limit. */
  var hint = document.createElement("p");
  hint.className = "ask-hint";
  hint.innerHTML = "<b>I can find pages and define terms.</b> Ask where something is, " +
    "or what a word on a page means. Anything needing judgement — whether a finding " +
    "can be relied on, what it implies — goes to the author instead, and I will say so.";
  log.appendChild(hint);

  function setOpen(open) {
    panel.hidden = !open;
    fab.hidden = open;
    fab.setAttribute("aria-expanded", open ? "true" : "false");
    try { sessionStorage.setItem(OPEN_KEY, open ? "1" : "0"); } catch (e) { /* private mode */ }
    if (open) input.focus();
    else fab.focus();
  }

  /* ── keeping clear of the site's own bottom furniture ────────────────────────────
     Case pages carry a sticky view-switcher that moves to the BOTTOM of the screen at
     narrow widths, spanning the full width. At 375px it sat directly on top of this
     panel's input row — the field was there and unusable — and it hid the launcher
     completely. The site already offsets its Top button above that bar with hardcoded
     values, which is why those two collided once before.
     So this measures instead of guessing: find the bar, check it really is fixed near the
     bottom of THIS viewport, and sit above it. Re-run on resize and orientation change,
     because the bar returns to the top of the page on a wide screen. */
  function clearance() {
    var gap = 10;
    var bar = document.querySelector(".viewnav");
    if (!bar) return gap;
    var cs = window.getComputedStyle(bar);
    if (cs.position !== "fixed" && cs.position !== "sticky") return gap;
    var r = bar.getBoundingClientRect();
    if (r.height === 0 || r.bottom < window.innerHeight * 0.6) return gap;
    return Math.round(window.innerHeight - r.top + gap);
  }

  function place() {
    var b = clearance();
    fab.style.bottom = b + "px";
    panel.style.bottom = b + "px";
    // and the panel must not then run off the top of a short screen
    panel.style.maxHeight = Math.max(220, window.innerHeight - b - 16) + "px";
  }

  place();
  window.addEventListener("resize", place);
  window.addEventListener("orientationchange", place);

  fab.addEventListener("click", function () { setOpen(true); });
  panel.querySelector(".ask-x").addEventListener("click", function () { setOpen(false); });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !panel.hidden) setOpen(false);
  });

  /* Sticky across a click-through: the assistant hands out links, and a reader who
     follows one should not have to reopen it and retype. Session, not local — it should
     not still be open next week. */
  /* #ask opens it on arrival. Two reasons: a link can point a reader straight at the
     assistant, and the open state becomes reachable in a screenshot, which is the only
     way the panel's mobile layout can actually be checked rather than assumed. */
  try {
    if (location.hash === "#ask" || sessionStorage.getItem(OPEN_KEY) === "1") setOpen(true);
    else setOpen(false);
  } catch (e) { setOpen(location.hash === "#ask"); }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  function render(answer, links, kind) {
    var wrap = el("div");
    wrap.appendChild(el("p", "ask-a", answer));
    if (links && links.length) {
      var box = el("div", "ask-links");
      links.forEach(function (l) {
        var a = el("a", null, l.label ? l.label + " →" : l.url + " →");
        a.href = l.url;
        box.appendChild(a);
      });
      wrap.appendChild(box);
    }
    if (kind === "refer") wrap.appendChild(el("p", "ask-kind", "for the author"));
    log.appendChild(wrap);
    log.scrollTop = log.scrollHeight;
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var q = input.value.trim();
    if (!q) return;
    log.appendChild(el("p", "ask-q", q));
    input.value = "";
    input.disabled = send.disabled = true;
    var thinking = el("p", "ask-kind", "looking…");
    log.appendChild(thinking);
    log.scrollTop = log.scrollHeight;

    fetch(ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ q: q })
    })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        thinking.remove();
        render(d.answer || "No answer came back.", d.links, d.kind);
      })
      .catch(function () {
        thinking.remove();
        render("I could not reach the assistant. Every page is still where it was — the "
             + "full list is on the work page.",
             [{ url: "/work/", label: "Every question, and what came back" }], "refer");
      })
      .then(function () {
        input.disabled = send.disabled = false;
        input.focus();
      });
  });
})();
