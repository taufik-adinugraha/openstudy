/* "Ask me", the site's assistant, whole, in one file.
 *
 * WHY ONE FILE AND NOT A COMPONENT. It has to appear on every page of every Astro app on the
 * site, each with its own root, none able to import from another. This is served once from
 * /assistant.js and every page includes it with one script tag: one copy, one place to fix,
 * and the pages stay static files. It injects its own markup and styles.
 *
 * THE PANEL, AS REDESIGNED ON 20 NOVEMBER 2026 (the owner: "too crowded ... make it cleaner so
 * user can be more comfortable ... provide button instead of links"). What changed and why:
 *   - one header row with a name, Clear and Close; the usage meter only appears when it
 *     matters (two answers or fewer left), instead of a bar above every conversation;
 *   - an empty panel shows one sentence and up to three suggested questions for this page;
 *   - answers in a readable size; bold no longer wears the link colour, so it does not look
 *     clickable;
 *   - after an answer, one to three BUTTONS to the page or section that answers it, labelled
 *     with what they open. The server vets every address against the site map; a plain text
 *     link is kept only for an outside source;
 *   - earlier exchanges fold to their question, one click to reopen, so the panel does not
 *     become a scroll of old answers;
 *   - the privacy line is one short line under the input.
 * Kept: keyboard use and labels, reduced motion, the phone layout, the site's tokens and
 * fonts, the closed and limit notices, streaming with its fallbacks, the thread across pages.
 *
 * PLACEMENT. Top right, directly under the header, measured rather than guessed: the header is
 * .topbar on site pages and .bar on case pages, and its height differs between them and again
 * on a phone. On a phone the launcher sits above the Top button instead.
 *
 * No JavaScript, no widget, and nothing else on the page changes. That is the right failure:
 * the assistant is an addition, and every page is readable without it.
 */
(function () {
  "use strict";
  if (window.__askMounted) return;
  window.__askMounted = true;

  var ENDPOINT = "/assistant/api/ask";
  var STREAM = "/assistant/api/stream";
  var ID = (document.documentElement.lang || "").toLowerCase().indexOf("id") === 0;
  function T(en, id) { return ID ? id : en; }

  /* WHAT THE READER CAN SEE. Each question carries the page's own account of its screen, where
     a page gives one (window.openstudyView: the orbits globe is WebGL, and no text walk can say
     which satellite is selected), then the reader's choices in the page's own finders, then the
     words inside the browser window. Never this widget's panel, which holds the reader's
     questions: what goes is page state only. */
  var VIEW_MAX = 3000;
  function visible(el) {
    var r = el.getBoundingClientRect();
    if (!r.width || !r.height || r.bottom < 0 || r.top > window.innerHeight ||
        r.right < 0 || r.left > window.innerWidth) return false;
    var cs = window.getComputedStyle(el);
    return !(cs.visibility === "hidden" || cs.display === "none" || +cs.opacity === 0);
  }
  function visibleWords(limit) {
    var out = [], seen = {}, n = 0, t;
    var skip = ".ask-panel, .ask-fab, .ask-scrim, script, style, noscript, header, footer, nav, [hidden], [aria-hidden='true']";
    var walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
    while ((t = walk.nextNode()) && n < limit) {
      var el = t.parentElement, w = (t.nodeValue || "").replace(/\s+/g, " ").trim();
      if (!el || !w || seen[w] || el.closest(skip) || !visible(el)) continue;
      seen[w] = 1; out.push(w); n += w.length + 1;
    }
    return out.join(" ").slice(0, limit);
  }
  /* THE FINDERS KEEP THE READER'S CHOICE WHERE NO TEXT WALK LOOKS. A province picked in a
     <select>, a regency typed into a search box: asked "how does this province compare with
     2015?", the assistant had the card's numbers and could not say which province it was.
     Only visible page controls outside this panel, and never anything that could hold
     personal details. */
  function controlValues() {
    var out = [];
    var els = document.querySelectorAll("select, input");
    for (var i = 0; i < els.length && out.length < 6; i++) {
      var el = els[i], type = (el.getAttribute("type") || "text").toLowerCase();
      if (el.closest(".ask-panel")) continue;
      if (el.tagName === "INPUT" && ["text", "search", "number", "range"].indexOf(type) < 0) continue;
      if (/name|mail|tel|address|cc-|password/i.test(el.getAttribute("autocomplete") || "")) continue;
      if (!visible(el)) continue;
      var v = el.tagName === "SELECT"
        ? (el.options[el.selectedIndex] ? el.options[el.selectedIndex].textContent : "")
        : el.value;
      v = String(v || "").replace(/\s+/g, " ").trim();
      if (!v) continue;
      var lab = el.getAttribute("aria-label") || (el.labels && el.labels[0] ? el.labels[0].textContent : "")
        || el.getAttribute("placeholder") || "";
      lab = lab.replace(/\s+/g, " ").trim().slice(0, 60);
      out.push((lab ? lab + ": " : "") + v.slice(0, 80));
    }
    return out.join("; ");
  }
  function pageView() {
    var own = "", ctl = "", words = "";
    try { if (typeof window.openstudyView === "function") own = String(window.openstudyView() || "").slice(0, VIEW_MAX); } catch (e) {}
    try { ctl = controlValues(); } catch (e) {}
    var head = [own, ctl ? "Chosen on the page: " + ctl : ""].filter(Boolean).join("\n\n");
    try { words = visibleWords(Math.max(0, VIEW_MAX - head.length - 40)); } catch (e) {}
    return head && words ? head + "\n\nWords on screen: " + words : head || words;
  }
  var OPEN_KEY = "openstudy.ask.open";

  /* ── styles ───────────────────────────────────────────────────────────────────────
     Written against the site's own tokens, with literal fallbacks, because this file is shared
     across apps whose token names agree but whose values do not. NO BACKTICKS IN THIS CSS,
     comments included: the stylesheet is a JavaScript template literal, and one backtick ends
     it and stops the widget loading on every page. */
  var css = `
  .ask-fab { position: fixed; right: 1rem; bottom: 6.4rem; z-index: 80; padding: 0;
    line-height: 0; background: none; border: 0; cursor: pointer; }
  @media (max-width: 40rem) { .ask-fab { bottom: 12.9rem; } }
  .ask-fab svg { display: block; overflow: visible; }
  .ask-robot { transform-origin: 50% 90%; }
  .ask-eye { transform-origin: center; }
  .ask-board { transform-origin: 46px 30px; }
  .ask-fab:hover .ask-specs, .ask-fab:focus-visible .ask-specs { stroke-width: 3; }
  .ask-fab:hover .ask-plate, .ask-fab:focus-visible .ask-plate {
    fill: var(--accent, #8fd6c8); }
  .ask-fab:hover .ask-word, .ask-fab:focus-visible .ask-word {
    fill: var(--ground, #0d1117); }
  .ask-fab:focus-visible { outline: 2px solid var(--accent, #8fd6c8); outline-offset: 3px;
    border-radius: 10px; }

  /* A gentle bob, a blink, a pulsing antenna and a tilt of the board. Four small loops
     on different periods so they never sync into a march. */
  @keyframes ask-bob   { 0%,100% { transform: translateY(0) }
                         50%     { transform: translateY(-2.5px) } }
  @keyframes ask-blink { 0%,92%,100% { transform: scaleY(1) }
                         96%         { transform: scaleY(0.1) } }
  @keyframes ask-pulse { 0%,100% { opacity: 1 } 50% { opacity: 0.25 } }
  @keyframes ask-tilt  { 0%,100% { transform: rotate(-3deg) }
                         50%     { transform: rotate(2.5deg) } }
  .ask-robot { animation: ask-bob 3.2s ease-in-out infinite; }
  .ask-eye   { animation: ask-blink 5.1s ease-in-out infinite; }
  .ask-ant   { animation: ask-pulse 2.3s ease-in-out infinite; }
  .ask-board { animation: ask-tilt 4.7s ease-in-out infinite; }

  /* ASLEEP. The allowance is used up, and the launcher says so before it is clicked
     rather than after a question is typed and refused. Open eyes become lids, the board
     reads zzz, the mouth goes slack, the legs are tucked away, the bob slows to breathing
     and the antenna stops pulsing and dims: an object that is off, not one that is broken.

     A LYING-DOWN POSE WAS TRIED AND REVERTED. It was a second full drawing, horizontal,
     with its own head, torso, board and ground shadow — more faithful to sleep and much
     more markup, and it changed the launcher's silhouette so completely that the button
     stopped being recognisably the same object between its two states. Standing still,
     minus the legs, reads as settled without redrawing the robot. */
  .ask-fab.ask-asleep .ask-word,
  .ask-fab.ask-asleep .ask-eye,
  .ask-fab.ask-asleep .ask-feet,
  .ask-fab.ask-asleep .ask-smile { display: none; }
  .ask-lid, .ask-zzz, .ask-float { display: none; }
  .ask-fab.ask-asleep .ask-lid,
  .ask-fab.ask-asleep .ask-zzz,
  .ask-fab.ask-asleep .ask-float { display: block; }
  .ask-fab.ask-asleep .ask-robot { animation-duration: 5.4s; }
  .ask-fab.ask-asleep .ask-ant { animation: none; opacity: 0.3; }
  .ask-fab.ask-asleep .ask-board { animation-duration: 7.5s; }
  /* The plate dims so the sleeping state reads at a glance even where the eyes are too
     small to see. */
  .ask-fab.ask-asleep .ask-plate { opacity: 0.55; }
  .ask-fab.ask-asleep:hover .ask-plate { opacity: 1; }
  @keyframes ask-drift { 0%   { opacity: 0; transform: translate(0, 0) scale(0.7) }
                         25%  { opacity: 0.9 }
                         100% { opacity: 0; transform: translate(7px, -16px) scale(1.15) } }
  .ask-float { animation: ask-drift 3.6s ease-out infinite; }
  .ask-float2 { animation-delay: 1.2s; }
  .ask-float3 { animation-delay: 2.4s; }
  @media (prefers-reduced-motion: reduce) {
    .ask-robot, .ask-eye, .ask-ant, .ask-board { animation: none !important; }
    /* The drifting z's are the one animation here that carries meaning, so they are
       not removed outright — they stop moving and stay visible instead. */
    .ask-float { animation: none !important; opacity: 0.75 !important; } }
  .ask-panel[hidden], .ask-fab[hidden], .ask-scrim[hidden], .ask-panel [hidden] { display: none !important; }
  /* On a phone the panel fills most of the width over a page of the same colour, so a scrim
     dims the page behind it (and gives tap-outside-to-close). Narrow screens only. */
  .ask-scrim { position: fixed; inset: 0; z-index: 95; background: rgba(0, 0, 0, 0.72);
    -webkit-tap-highlight-color: transparent; }
  @media (min-width: 40.0625rem) { .ask-scrim { display: none !important; } }

  .ask-panel { position: fixed; right: 1rem; z-index: 96;
    width: min(25rem, calc(100vw - 2rem)); max-height: min(36rem, calc(100vh - 2rem));
    display: flex; flex-direction: column;
    font-family: var(--sans, "IBM Plex Sans", system-ui, sans-serif);
    color: var(--ink, #e6edf3);
    background: var(--panel, var(--ground, #0d1117));
    border: 1px solid color-mix(in srgb, var(--ink, #e6edf3) 16%, transparent);
    border-radius: 14px; overflow: hidden;
    box-shadow: 0 18px 60px rgba(0, 0, 0, 0.55); }
  @media (prefers-reduced-motion: no-preference) {
    .ask-panel { animation: ask-in 0.16s ease-out; }
    @keyframes ask-in { from { opacity: 0; transform: translateY(-4px) } to { opacity: 1; transform: none } } }
  /* px, not rem: a rem-sized panel grows with a reader's larger root font while nothing else
     in it is designed to, and the page's own p and li rules would otherwise win over
     inheritance. Scoped to .ask-panel so it outranks the page's bare type selectors. */
  .ask-panel p, .ask-panel li { margin: 0; font-size: 13.5px; line-height: 1.6; color: inherit; }

  .ask-head { display: flex; align-items: center; gap: 0.25rem;
    padding: 0.55rem 0.5rem 0.55rem 0.95rem;
    border-bottom: 1px solid color-mix(in srgb, var(--ink, #e6edf3) 10%, transparent); }
  .ask-title { flex: 1 1 auto; font-size: 13px; font-weight: 600; letter-spacing: 0.01em; }
  .ask-head button { min-width: 2rem; height: 2rem; padding: 0 0.55rem; border: 0; border-radius: 8px;
    background: none; cursor: pointer; font: inherit; font-size: 12.5px;
    color: var(--muted, #8a9a95); }
  .ask-head button:hover, .ask-head button:focus-visible { color: var(--ink, #e6edf3);
    background: color-mix(in srgb, var(--ink, #e6edf3) 8%, transparent); }
  .ask-head .ask-x { font-size: 18px; line-height: 1; }
  /* Clear: the broom and the word as one outlined unit, so it is easy to see. A display rule would beat the
     hidden attribute's own display:none, so [hidden] is restated. */
  .ask-head .ask-clear { display: inline-flex; align-items: center; gap: 0.3rem; padding: 0 0.6rem 0 0.5rem;
    border: 1px solid color-mix(in srgb, var(--ink, #e6edf3) 22%, transparent); border-radius: 999px; }
  .ask-head .ask-clear[hidden] { display: none; }
  .ask-head .ask-clear .ask-broom { flex: 0 0 auto; }

  .ask-log { flex: 1 1 auto; min-height: 0; overflow-y: auto; overscroll-behavior: contain;
    padding: 0.9rem 0.95rem 0.4rem; display: flex; flex-direction: column; gap: 0.9rem; }

  /* The empty panel: one sentence and a few questions this page can answer. */
  .ask-panel .ask-hello { color: var(--muted, #8a9a95); }
  .ask-sugg { display: flex; flex-direction: column; align-items: flex-start; gap: 0.4rem;
    margin-top: 0.7rem; }
  .ask-sugg button { max-width: 100%; text-align: left; padding: 0.45rem 0.75rem;
    font: inherit; font-size: 13px; line-height: 1.35; color: var(--ink, #e6edf3); cursor: pointer;
    background: color-mix(in srgb, var(--ink, #e6edf3) 6%, transparent);
    border: 1px solid color-mix(in srgb, var(--ink, #e6edf3) 12%, transparent); border-radius: 10px; }
  .ask-sugg button:hover, .ask-sugg button:focus-visible {
    border-color: color-mix(in srgb, var(--accent, #4fd8c0) 60%, transparent); }

  /* One exchange: the question, folded to one line once a newer one is asked. */
  .ask-ex { display: flex; flex-direction: column; gap: 0.55rem; }
  .ask-ex > summary { list-style: none; cursor: pointer; align-self: flex-end; max-width: 88%;
    padding: 0.45rem 0.75rem; border-radius: 12px 12px 4px 12px;
    font-size: 13px; line-height: 1.45; color: var(--ink, #e6edf3);
    background: color-mix(in srgb, var(--accent, #4fd8c0) 14%, transparent); }
  .ask-ex > summary::-webkit-details-marker { display: none; }
  .ask-ex:not([open]) > summary { align-self: stretch; max-width: none; border-radius: 10px;
    color: var(--muted, #8a9a95); background: none;
    border: 1px solid color-mix(in srgb, var(--ink, #e6edf3) 10%, transparent); }
  .ask-ex:not([open]) > summary::before { content: "\\25B8\\00A0\\00A0"; }
  .ask-ex > summary:focus-visible { outline: 2px solid var(--accent, #4fd8c0); outline-offset: 2px; }

  .ask-body { display: flex; flex-direction: column; gap: 0.55rem; }
  .ask-a { white-space: pre-wrap; }
  /* Bold carries weight, not the link colour: in the accent it looked clickable. */
  .ask-panel .ask-body strong { font-weight: 650; color: var(--ink, #e6edf3); }
  .ask-panel .ask-body em { font-style: italic; }
  .ask-panel .ask-body code { font-family: var(--mono, ui-monospace, Menlo, monospace); font-size: 0.92em;
    padding: 0 0.2em; border-radius: 3px; background: color-mix(in srgb, var(--ink, #e6edf3) 10%, transparent); }
  .ask-panel .ask-h { font-weight: 600; }
  .ask-panel .ask-list { margin: 0; padding-left: 1.15rem; display: flex; flex-direction: column; gap: 0.25rem; }
  .ask-panel .ask-list li::marker { color: var(--muted, #8a9a95); }
  a.ask-inline { color: var(--accent, #4fd8c0); text-decoration: underline; text-underline-offset: 2px;
    text-decoration-thickness: 1px; }
  a.ask-inline:focus-visible { outline: 2px solid var(--accent, #4fd8c0); outline-offset: 1px; border-radius: 2px; }

  /* THE BUTTONS. Where to go next, each labelled with what it opens; the first is the answer. */
  .ask-acts { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-top: 0.15rem; }
  a.ask-act { display: inline-flex; align-items: center; gap: 0.35rem; min-height: 2.1rem;
    padding: 0.35rem 0.8rem; border-radius: 999px; text-decoration: none;
    font-size: 12.5px; font-weight: 600; line-height: 1.25; color: var(--accent, #4fd8c0);
    border: 1px solid color-mix(in srgb, var(--accent, #4fd8c0) 55%, transparent); }
  a.ask-act::after { content: "\\2192"; font-weight: 400; }
  a.ask-act:hover { background: color-mix(in srgb, var(--accent, #4fd8c0) 12%, transparent); }
  a.ask-act.ask-act-1 { color: var(--ground, #0d1117); background: var(--accent, #4fd8c0);
    border-color: var(--accent, #4fd8c0); }
  a.ask-act.ask-act-1:hover { background: color-mix(in srgb, var(--accent, #4fd8c0) 85%, var(--ink, #fff)); }
  a.ask-act:focus-visible { outline: 2px solid var(--ink, #e6edf3); outline-offset: 2px; }

  /* Waiting: three dots. Under reduced motion they stop and stay visible. */
  @keyframes ask-dot { 0%, 60%, 100% { opacity: 0.25 } 30% { opacity: 1 } }
  .ask-wait { display: inline-flex; gap: 0.3rem; padding: 0.3rem 0; }
  .ask-wait i { width: 6px; height: 6px; border-radius: 50%; background: var(--muted, #8a9a95);
    animation: ask-dot 1.4s ease-in-out infinite; }
  .ask-wait i:nth-of-type(2) { animation-delay: 0.2s; }
  .ask-wait i:nth-of-type(3) { animation-delay: 0.4s; }
  @media (prefers-reduced-motion: reduce) { .ask-wait i { animation: none; opacity: 0.8; } }

  /* The notices belong beside the field they concern, not in the log, where they would
     scroll away: the closed notice (the day's or the month's answers are used up, or the
     service is down) and, only when it matters, how many answers are left. */
  .ask-panel .ask-closed, .ask-panel .ask-left { padding: 0.55rem 0.95rem 0; font-size: 12.5px;
    line-height: 1.5; color: var(--muted, #8a9a95); }
  .ask-panel .ask-closed { border-top: 1px solid color-mix(in srgb, var(--ink, #e6edf3) 10%, transparent); }

  .ask-form { display: flex; align-items: center; gap: 0.4rem; margin: 0.6rem 0.75rem 0;
    padding: 0.25rem 0.25rem 0.25rem 0.8rem; border-radius: 12px;
    border: 1px solid color-mix(in srgb, var(--ink, #e6edf3) 18%, transparent);
    background: color-mix(in srgb, var(--ink, #e6edf3) 4%, transparent); }
  .ask-form:focus-within { border-color: var(--accent, #4fd8c0); }
  .ask-form input { flex: 1 1 auto; min-width: 0; padding: 0.5rem 0; border: 0; outline: 0;
    background: transparent; font: inherit; font-size: 14px; color: var(--ink, #e6edf3); }
  .ask-form input::placeholder { color: var(--muted, #8a9a95); opacity: 1; }
  .ask-form button { flex: 0 0 auto; width: 2.25rem; height: 2.25rem; border: 0; border-radius: 9px;
    display: grid; place-items: center; cursor: pointer;
    color: var(--ground, #0d1117); background: var(--accent, #4fd8c0); }
  .ask-form button:focus-visible { outline: 2px solid var(--ink, #e6edf3); outline-offset: 2px; }
  .ask-form button[disabled], .ask-form input[disabled] { opacity: 0.45; cursor: default; }
  .ask-panel .ask-note { padding: 0.45rem 0.95rem 0.7rem; font-size: 11px; line-height: 1.45;
    color: var(--muted, #8a9a95); }
  .ask-note a { color: inherit; text-decoration: underline; text-underline-offset: 2px; }
  .ask-note a:hover, .ask-note a:focus-visible { color: var(--ink, #e6edf3); }
  .ask-sr { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden;
    clip: rect(0, 0, 0, 0); white-space: nowrap; border: 0; }

  /* iOS Safari zooms the page when a focused input is under 16px. */
  @media (max-width: 640px) { .ask-form input { font-size: 16px; }
    a.ask-act { min-height: 2.5rem; } }
  @media (max-width: 26rem) { .ask-panel { right: 0.5rem; width: calc(100vw - 1rem); }
    .ask-fab { right: 0.5rem; } }
  @media print { .ask-fab, .ask-panel { display: none !important; } }
  `;
  var style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  /* ── markup ────────────────────────────────────────────────────────────────────── */
  var fab = document.createElement("button");
  fab.type = "button";
  fab.className = "ask-fab";
  fab.setAttribute("aria-expanded", "false");
  fab.setAttribute("aria-label", T("Ask me: questions about this site", "Tanya: pertanyaan tentang situs ini"));
  fab.innerHTML = [
    '<svg width="60" height="64" viewBox="0 0 86 92" role="img" aria-hidden="true" focusable="false">',
    '<g class="ask-robot">',
    // the board it holds up, and the arm holding it
    '<g class="ask-board">',
    '<rect x="8" y="2" width="70" height="26" rx="4"',
    ' fill="var(--ground, #0d1117)" stroke="var(--accent, #8fd6c8)" stroke-width="2.6"',
    ' class="ask-plate"/>',
    '<text x="43" y="19" text-anchor="middle" class="ask-word"',
    ' font-family="var(--sans, IBM Plex Sans, system-ui, sans-serif)" font-size="16"',
    ' font-weight="700" fill="var(--accent, #8fd6c8)">ask me</text>',
    // the same board, asleep. Two texts rather than one rewritten in JS, so the swap
    // is a class on the button and needs no DOM surgery at the moment it happens.
    // EACH z BIGGER THAN THE LAST, which needs three tspans: font-size on the <text>
    // sets one size for the whole string, so "zzz" as a single run can only ever be
    // uniform. The tspans share the parent's baseline, so the letters grow upward from a
    // common line — 19 with its baseline at 21 reaches y=7 inside a board that starts at
    // y=2, which is the tallest that fits.
    '<text x="43" y="21" text-anchor="middle" class="ask-zzz"',
    ' font-family="var(--sans, IBM Plex Sans, system-ui, sans-serif)"',
    ' font-weight="700" letter-spacing="1.5"',
    ' fill="var(--accent, #8fd6c8)">',
    '<tspan font-size="11">z</tspan>',
    '<tspan font-size="15">z</tspan>',
    '<tspan font-size="19">z</tspan>',
    '</text>',
    '</g>',
    '<path d="M30 40 L30 31" stroke="var(--accent, #8fd6c8)" stroke-width="3"',
    ' stroke-linecap="round" fill="none"/>',
    // antenna
    '<path d="M43 44 L43 37" stroke="var(--accent, #8fd6c8)" stroke-width="2.6"',
    ' stroke-linecap="round"/>',
    '<circle class="ask-ant" cx="43" cy="35" r="3" fill="var(--accent, #8fd6c8)"/>',
    // head, with a visor the eyes sit on
    '<rect x="22" y="44" width="42" height="30" rx="9"',
    ' fill="var(--ground, #0d1117)" stroke="var(--accent, #8fd6c8)" stroke-width="2.6"/>',
    // eyes, sitting inside the glasses. They keep the blink class; the lenses do not,
    // so the frames stay put while the eyes blink behind them.
    '<circle class="ask-eye" cx="34" cy="57" r="3.2" fill="var(--accent, #8fd6c8)"/>',
    '<circle class="ask-eye" cx="52" cy="57" r="3.2" fill="var(--accent, #8fd6c8)"/>',
    // big round glasses: two lenses, a bridge, and short temples to the head edges.
    // r=7.5 is as large as fits — the lenses span 26 to 60 inside a head of 22 to 64,
    // and the eyes moved up a point so the frames clear the smile below.
    '<g class="ask-specs" fill="none" stroke="var(--accent, #8fd6c8)"',
    ' stroke-width="2.4" stroke-linecap="round">',
    '<circle cx="34" cy="57" r="7.5"/>',
    '<circle cx="52" cy="57" r="7.5"/>',
    '<path d="M41.5 56 L44.5 56"/>',
    '<path d="M26.5 55 L22 53"/>',
    '<path d="M59.5 55 L64 53"/>',
    '</g>',
    // a small smile, so it reads as friendly rather than as a warning icon
    // closed lids for the sleeping state, drawn where the eyes are so the glasses
    // still frame them
    '<g class="ask-lid" fill="none" stroke="var(--accent, #8fd6c8)"',
    ' stroke-width="2.4" stroke-linecap="round">',
    '<path d="M30.5 57.5 Q34 60 37.5 57.5"/>',
    '<path d="M48.5 57.5 Q52 60 55.5 57.5"/>',
    '</g>',
    // asleep, the mouth is a slack line rather than a smile
    '<path class="ask-lid" d="M39.5 70 L46.5 70" stroke="var(--accent, #8fd6c8)"',
    ' stroke-width="2.4" stroke-linecap="round" fill="none"/>',
    '<path class="ask-smile" d="M38 69 Q43 72.5 48 69" stroke="var(--accent, #8fd6c8)" stroke-width="2.4"',
    ' stroke-linecap="round" fill="none"/>',
    // body and feet
    '<rect x="27" y="76" width="32" height="12" rx="4"',
    ' fill="var(--ground, #0d1117)" stroke="var(--accent, #8fd6c8)" stroke-width="2.6"/>',
    '<path class="ask-feet" d="M33 88 L33 91 M53 88 L53 91"',
    ' stroke="var(--accent, #8fd6c8)" stroke-width="2.5" stroke-linecap="round"/>',
    '</g>',
    // three z's drifting off the head, OUTSIDE the bobbing group so they rise straight
    // up rather than inheriting the bob and wobbling sideways.
    //
    // SIZE GROWS WITH HEIGHT: 7 nearest the head, then 9, then 11. It was the other way
    // round, which read as a z shrinking into the distance — the wrong metaphor. These
    // are not receding, they are a breath expanding as it leaves, so the one furthest out
    // is the largest. The per-z scale in ask-drift then grows each one along its own
    // travel as well, so the two effects agree instead of cancelling.
    //
    // The top z is at x=69 rather than 71: at font-size 11 its glyph reaches about x=76,
    // and the drift adds 7 more, which would sit past the 86-unit viewBox. It still
    // renders (the svg is overflow:visible) but the button is pinned 1rem from the
    // viewport edge, so there is not much room to spend.
    '<g fill="var(--accent, #8fd6c8)"',
    ' font-family="var(--sans, IBM Plex Sans, system-ui, sans-serif)" font-weight="700">',
    '<text class="ask-float" x="64" y="46" font-size="7">z</text>',
    '<text class="ask-float ask-float2" x="67" y="40" font-size="9">z</text>',
    '<text class="ask-float ask-float3" x="69" y="33" font-size="11">z</text>',
    '</g>',
    '</svg>'
  ].join("");

  var panel = document.createElement("div");
  panel.className = "ask-panel";
  panel.setAttribute("role", "dialog");
  panel.setAttribute("aria-modal", "false");
  panel.setAttribute("aria-labelledby", "ask-title");
  panel.hidden = true;
  panel.innerHTML =
    '<div class="ask-head"><span class="ask-title" id="ask-title">' + T("Ask me", "Tanya") + '</span>' +
    // THE BROOM AND THE WORD ARE ONE BUTTON (the owner, 20 November 2026: "add broom icon next to 'clear' (both
    // as one unit) ... so people notice easily"). The icon is decoration; the word stays the button's name.
    '<button type="button" class="ask-clear" hidden>' +
      '<svg class="ask-broom" viewBox="0 0 24 24" width="15" height="15" aria-hidden="true" focusable="false" fill="none" ' +
      'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M20 4l-7.5 7.5"/><path d="M10 9l5 5-3 6-8-8z"/><path d="M6.7 14.7l1.8-1.8M9.3 17.3l1.8-1.8"/></svg>' +
      '<span>' + T("Clear", "Hapus") + '</span></button>' +
    '<button type="button" class="ask-x" aria-label="' + T("Close", "Tutup") + '">&times;</button></div>' +
    '<div class="ask-log" aria-live="polite" aria-relevant="additions"></div>' +
    '<p class="ask-closed" role="status" hidden></p>' +
    '<p class="ask-left" role="status" hidden></p>' +
    '<form class="ask-form"><label class="ask-sr" for="ask-q">' + T("Your question", "Pertanyaan Anda") + '</label>' +
    '<input id="ask-q" type="text" name="q" autocomplete="off" maxlength="500" placeholder="' +
    T("Ask a question", "Tulis pertanyaan") + '" />' +
    '<button type="submit" aria-label="' + T("Ask", "Tanya") + '">' +
    '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true" focusable="false">' +
    '<path d="M3 8h9M8.5 4l3.5 4-3.5 4" fill="none" stroke="currentColor" stroke-width="1.9" ' +
    'stroke-linecap="round" stroke-linejoin="round"/></svg></button></form>' +
    '<p class="ask-note">' + T("Questions are kept, never who asked. ", "Pertanyaan disimpan, tanpa identitas penanya. ") +
    '<a href="/rights/#visitors">' + T("Details", "Rinciannya") + '</a></p>';

  var scrim = document.createElement("div");
  scrim.className = "ask-scrim";
  scrim.hidden = true;
  document.body.appendChild(scrim);
  document.body.appendChild(fab);
  document.body.appendChild(panel);

  var turns = [];
  /* THE THREAD SURVIVES NAVIGATION: a reader who follows a button and comes back should still
     find the answer that sent them. sessionStorage: per tab, gone when the tab closes, which
     is what /rights/#visitors describes. Capped. The block patterns sit up here because var
     hoists the declaration and not the value, and restoreThread() runs before rich()'s line. */
  var BULLET = /^\s*[-*•]\s+(.*)$/;
  var NUMBER = /^\s*\d+[.)]\s+(.*)$/;
  var HEADING = /^\s*#{1,4}\s+(.*)$/;
  var THREAD_KEY = "openstudy.ask.thread";
  var THREAD_MAX = 24;
  function saveThread(entries) {
    try { sessionStorage.setItem(THREAD_KEY, JSON.stringify(entries.slice(-THREAD_MAX))); } catch (e) {}
  }
  function readThread() {
    try { var v = JSON.parse(sessionStorage.getItem(THREAD_KEY) || "[]"); return Array.isArray(v) ? v : []; }
    catch (e) { return []; }
  }
  var thread = readThread();
  var log = panel.querySelector(".ask-log");
  var closedNote = panel.querySelector(".ask-closed");
  var leftNote = panel.querySelector(".ask-left");
  var form = panel.querySelector(".ask-form");
  var input = form.querySelector("input");
  var send = form.querySelector("button");
  var clearBtn = panel.querySelector(".ask-clear");

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  /* SUGGESTED QUESTIONS, by the kind of page. Three at most, and only on an empty panel: they
     are a way in, not furniture. */
  function suggestions() {
    var p = location.pathname, site = /^\/(about|work|stack|standards|rights|contribute|cv|errata|people)\//;
    if (p === "/" || p === "") return [T("What is openstudy.id?", "Apa itu openstudy.id?"),
      T("Which studies are there?", "Studi apa saja yang ada?"), T("How are the results checked?", "Bagaimana hasilnya diperiksa?")];
    if (/^\/learn\/$/.test(p)) return [T("Which lessons are there?", "Pelajaran apa saja yang ada?")];
    if (/^\/learn\//.test(p)) return [T("What does this lesson show?", "Apa yang ditunjukkan pelajaran ini?")];
    if (site.test(p)) return [T("What is on this page?", "Apa isi halaman ini?")];
    if (/\/article\/$/.test(p)) return [T("What did the checks find?", "Apa hasil pemeriksaannya?"),
      T("Which data does it use?", "Data apa yang dipakai?")];
    if (/^\/[a-z0-9-]+\/$/.test(p)) return [T("What is the short answer?", "Apa jawaban singkatnya?"),
      T("What can't this study show?", "Apa yang tidak bisa ditunjukkan studi ini?"),
      T("Where can I explore the data?", "Di mana saya bisa menjelajahi datanya?")];
    return [];
  }

  /* The opening: one sentence, then the suggestions. Never over a closed field: a greeting
     above a box that cannot be typed into invites a question nobody may ask. */
  function hello() {
    var box = el("div", "ask-hello");
    box.appendChild(el("p", null, T("Ask about this page or anything on the site. Answers come from the site's own pages.",
      "Tanyakan tentang halaman ini atau apa saja di situs ini. Jawabannya diambil dari halaman situs ini sendiri.")));
    var s = suggestions();
    if (s.length) {
      var row = el("div", "ask-sugg");
      s.forEach(function (q) {
        var b = el("button", null, q);
        b.type = "button";
        b.addEventListener("click", function () { if (!input.disabled) { input.value = q; ask(); } });
        row.appendChild(b);
      });
      box.appendChild(row);
    }
    return box;
  }
  var helloBox = null;
  function showHello() {
    if (helloBox || thread.length || !closedNote.hidden) return;
    helloBox = hello();
    log.appendChild(helloBox);
  }
  function dropHello() { if (helloBox) { helloBox.remove(); helloBox = null; } }

  /* `moveFocus` is false on the initial call: focus follows a click, not a page load.
     ON A TOUCH SCREEN FOCUS GOES TO THE PANEL'S NAME, NOT THE FIELD: focusing the field raises
     the on-screen keyboard, which covers the suggestions on opening and half of every answer
     after it. A keyboard or screen-reader user still lands inside the dialog either way. */
  var touch = window.matchMedia && window.matchMedia("(pointer: coarse)").matches;
  var title = panel.querySelector(".ask-title");
  title.setAttribute("tabindex", "-1");
  function focusField() { (touch ? title : input).focus(); }
  function setOpen(open, moveFocus) {
    panel.hidden = !open;
    scrim.hidden = !open;
    fab.hidden = open;
    fab.setAttribute("aria-expanded", open ? "true" : "false");
    try { sessionStorage.setItem(OPEN_KEY, open ? "1" : "0"); } catch (e) {}
    if (open) { showHello(); place(); }
    if (!moveFocus) return;
    if (open) focusField(); else fab.focus();
  }

  /* ── keeping clear of the site's own furniture ─────────────────────────────────────
     The panel sits under the bar that stays (fixed or sticky, near the top, bar-shaped, not a
     hero), measured on every resize and scroll because the bar's height changes. On a phone the
     launcher sits above the Top button, near the reader's thumb; the panel stays under the
     header, where the on-screen keyboard cannot cover its input. */
  function headerBottom() {
    var gap = 12, vh = window.innerHeight, best = 0;
    var bars = document.querySelectorAll("header, nav");
    for (var i = 0; i < bars.length; i++) {
      var cs = window.getComputedStyle(bars[i]);
      if (cs.position !== "fixed" && cs.position !== "sticky") continue;
      var r = bars[i].getBoundingClientRect();
      if (r.height === 0 || r.height > vh * 0.3 || r.top > vh * 0.5) continue;
      if (r.bottom > best) best = r.bottom;
    }
    return Math.max(gap, Math.round(best) + gap);
  }
  function narrow() { return window.matchMedia("(max-width: 40rem)").matches; }
  function aboveTotop() {
    var t = document.querySelector(".totop"), gap = 10;
    if (!t) return gap;
    var r = t.getBoundingClientRect();
    return r.height === 0 ? gap : Math.round(window.innerHeight - r.top + gap);
  }
  function place() {
    var t = headerBottom();
    panel.style.top = t + "px";
    panel.style.maxHeight = Math.max(280, window.innerHeight - t - 16) + "px";
    if (narrow()) { fab.style.top = "auto"; fab.style.bottom = aboveTotop() + "px"; }
    else { fab.style.bottom = "auto"; fab.style.top = t + "px"; }
  }
  place();
  window.addEventListener("resize", place);
  window.addEventListener("orientationchange", place);
  window.addEventListener("scroll", place, { passive: true });

  fab.addEventListener("click", function () { setOpen(true, true); loadQuota(); });
  panel.querySelector(".ask-x").addEventListener("click", function () { setOpen(false, true); });
  scrim.addEventListener("click", function () { setOpen(false, true); });
  /* Click away to close, at every width. pointerdown, not click: a text selection dragged out
     of the panel ends outside it and must not dismiss it. */
  document.addEventListener("pointerdown", function (e) {
    if (panel.hidden || panel.contains(e.target) || fab.contains(e.target)) return;
    setOpen(false);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !panel.hidden) setOpen(false, true);
  });

  /* CLEARING MEANS CLEARING: the drawn log, the stored transcript and the turns sent back as
     context all go, which matters on a shared or borrowed computer. */
  function showClear() { clearBtn.hidden = thread.length === 0; }
  function clearThread() {
    thread.length = 0;
    turns.length = 0;
    try { sessionStorage.removeItem(THREAD_KEY); } catch (e) {}
    log.innerHTML = "";
    helloBox = null;
    showHello();
    showClear();
    input.value = "";
    if (!input.disabled) focusField();
  }
  clearBtn.addEventListener("click", clearThread);

  /* ── the meter and the closed states ───────────────────────────────────────────────
     The server owns the policy and the clock, so the widget only carries out what /quota and
     each answer report: metered or not, how many answers are left, and whether the box is
     closed, with the sentence that says why. */
  var asleepMsg = "";
  function human(sec) {
    if (!sec || sec <= 90) return T("shortly", "sebentar lagi");
    var m = Math.round(sec / 60);
    if (m < 60) return T("in about " + m + " minutes", "sekitar " + m + " menit lagi");
    var h = Math.round(sec / 3600);
    return h <= 1 ? T("in about an hour", "sekitar satu jam lagi") : T("in about " + h + " hours", "sekitar " + h + " jam lagi");
  }
  function setAsleep(on, msg) {
    if (msg) asleepMsg = msg;
    fab.classList.toggle("ask-asleep", !!on);
    fab.setAttribute("aria-label", on
      ? T("Ask me is resting: open to see why", "Asisten sedang istirahat: buka untuk melihat alasannya")
      : T("Ask me: questions about this site", "Tanya: pertanyaan tentang situs ini"));
  }
  function limitText(d) { return (ID && d.message_id) ? d.message_id : (d.message || d.answer || ""); }
  /* "back tomorrow" is wrong advice for an empty balance or an unreachable service. */
  function closedPlaceholder(d) {
    var why = d && d.blocked;
    if (why === "credit") return T("assistant is off", "asisten tidak aktif");
    if (why === "busy") return T("try again shortly", "coba lagi sebentar");
    if (why === "unreachable" || why === "unavailable") return T("assistant unavailable", "asisten tidak tersedia");
    return T("back tomorrow", "kembali besok");
  }
  function showMeter(d) {
    if (!d) return;
    if (d.metered === false) {
      leftNote.hidden = true;
      closedNote.hidden = true;
      input.disabled = send.disabled = false;
      setAsleep(false);
      return;
    }
    if (typeof d.remaining !== "number" && !d.closed) return;
    var left = Math.max(0, d.remaining || 0);
    if (d.closed) {
      input.value = "";
      input.disabled = send.disabled = true;
      input.placeholder = closedPlaceholder(d);
      closedNote.textContent = limitText(d);
      closedNote.hidden = !closedNote.textContent;
      leftNote.hidden = true;
      if (helloBox && log.children.length === 1) dropHello();
      setAsleep(true, limitText(d));
      return;
    }
    closedNote.hidden = true;
    closedNote.textContent = "";
    input.disabled = send.disabled = false;
    input.placeholder = T("Ask a question", "Tulis pertanyaan");
    /* SHOWN ONLY WHEN IT MATTERS. A count above every conversation was noise for a reader who
       will ask two questions; two or fewer left is worth a line. */
    if (left === 0) {
      leftNote.textContent = limitText(d) || T("No long answers left today; they come back " + human(d.reset_in) + ".",
        "Jawaban panjang habis untuk hari ini; kembali " + human(d.reset_in) + ".");
      leftNote.hidden = false;
    } else if (left <= 2) {
      leftNote.textContent = left === 1 ? T("1 answer left today", "Sisa 1 jawaban hari ini")
                                        : T(left + " answers left today", "Sisa " + left + " jawaban hari ini");
      leftNote.hidden = false;
    } else {
      leftNote.hidden = true;
    }
    setAsleep(left === 0, limitText(d));
  }
  function loadQuota() {
    fetch("/assistant/api/quota").then(function (r) { return r.json(); }).then(showMeter).catch(function () {});
  }
  /* Asked on load, not only on open: a sleeping launcher should say so before it is clicked. */
  loadQuota();

  /* ── rendering an answer ───────────────────────────────────────────────────────────
     A SUBSET OF MARKDOWN, NOT A LIBRARY: bold, italic, code, links, bullets, numbers and a
     heading line. NO innerHTML FOR MODEL TEXT, EVER: every piece of model output becomes a text
     node, and the only paths that become links are the ones the server vetted and listed in
     d.inline, matched as literal strings. A path the server did not vet stays text. */
  function inlineInto(node, text, paths, labels) {
    var esc = paths.map(function (p) { return p.replace(/[.*+?^${}()|[\]\\#-]/g, "\\$&"); });
    var parts = ["\\*\\*([^*\\n]+)\\*\\*", "(?:\\*|_)([^*_\\n]+)(?:\\*|_)", "`([^`\\n]+)`",
                 "\\[([^\\]\\n]+)\\]\\((/[^)\\s]*)\\)"];
    if (esc.length) parts.push("(" + esc.join("|") + ")");
    var re = new RegExp(parts.join("|"), "g"), at = 0, m;
    function link(href, label) {
      var a = el("a", "ask-inline", label);
      a.href = href;
      a.addEventListener("click", function () { setOpen(false); });
      return a;
    }
    while ((m = re.exec(text)) !== null) {
      if (m.index > at) node.appendChild(document.createTextNode(text.slice(at, m.index)));
      if (m[1] != null) node.appendChild(el("strong", null, m[1]));
      else if (m[2] != null) node.appendChild(el("em", null, m[2]));
      else if (m[3] != null) node.appendChild(el("code", null, m[3]));
      else if (m[4] != null && m[5] != null) {
        if (paths.indexOf(m[5]) >= 0) node.appendChild(link(m[5], m[4]));
        else node.appendChild(document.createTextNode(m[4]));
      } else if (m[6] != null) node.appendChild(link(m[6], (labels && labels[m[6]]) || m[6]));
      at = m.index + m[0].length;
    }
    if (at < text.length) node.appendChild(document.createTextNode(text.slice(at)));
    return node;
  }
  function rich(text, inline, labels) {
    var frag = document.createDocumentFragment();
    var paths = (inline || []).slice().sort(function (a, b) { return b.length - a.length; });
    var lines = String(text == null ? "" : text).split("\n");
    var para = [], list = null, listTag = "";
    function flushPara() {
      if (!para.length) return;
      var s = para.join("\n").trim();
      para = [];
      if (s) frag.appendChild(inlineInto(el("p", "ask-a"), s, paths, labels));
    }
    function flushList() { if (list) frag.appendChild(list); list = null; listTag = ""; }
    lines.forEach(function (line) {
      var b = BULLET.exec(line), n = !b && NUMBER.exec(line), h = HEADING.exec(line);
      if (b || n) {
        var tag = b ? "ul" : "ol";
        flushPara();
        if (listTag !== tag) { flushList(); list = el(tag, "ask-list"); listTag = tag; }
        list.appendChild(inlineInto(el("li"), (b || n)[1], paths, labels));
        return;
      }
      flushList();
      if (h) { flushPara(); frag.appendChild(inlineInto(el("p", "ask-h"), h[1], paths, labels)); return; }
      if (!line.trim()) { flushPara(); return; }
      para.push(line);
    });
    flushList();
    flushPara();
    return frag;
  }

  /* One exchange is a <details>: open while it is the latest, folded to its question once a
     newer one is asked. Native, so it opens with Enter or Space and screen readers announce it
     as expandable. */
  function addExchange(q) {
    dropHello();
    var old = log.querySelectorAll("details.ask-ex[open]");
    for (var i = 0; i < old.length; i++) old[i].open = false;
    var ex = el("details", "ask-ex");
    ex.open = true;
    ex.appendChild(el("summary", null, q));
    var slot = el("div", "ask-slot");
    ex.appendChild(slot);
    log.appendChild(ex);
    return slot;
  }
  function render(slot, d) {
    while (slot.firstChild) slot.removeChild(slot.firstChild);
    var wrap = el("div", "ask-body");
    try { wrap.appendChild(rich(d.answer, d.inline, d.inline_labels)); }
    catch (err) {
      /* a parser in the critical path fails small: plain text is a worse rendering, not a lost answer */
      if (window.console && console.error) console.error("[assistant] render:", err);
      while (wrap.firstChild) wrap.removeChild(wrap.firstChild);
      wrap.appendChild(el("p", "ask-a", String(d.answer == null ? "" : d.answer)));
    }
    /* THE BUTTONS. d.actions from a current server; d.links from an older one, so this file
       and the server can be deployed in either order. Three at most, and never two with one
       label. Each closes the panel on the way out: the open state is remembered across pages,
       and the panel would otherwise sit on top of the very section it sent the reader to. */
    var acts = (d.actions && d.actions.length ? d.actions : d.links) || [];
    var row = el("div", "ask-acts"), seen = {};
    for (var i = 0; i < acts.length && row.children.length < 3; i++) {
      var a = acts[i], label = String(a.label || "").trim();
      if (!a.url || !label || seen[label.toLowerCase()]) continue;
      seen[label.toLowerCase()] = 1;
      var b = el("a", "ask-act" + (row.children.length === 0 ? " ask-act-1" : ""), label);
      b.href = a.url;
      b.addEventListener("click", function () { setOpen(false); });
      row.appendChild(b);
    }
    if (row.children.length) wrap.appendChild(row);
    slot.appendChild(wrap);
  }
  function scrollToLatest(slot) {
    /* Keep the start of the new answer in view, not its end: a reader reads from the top. */
    var ex = slot.parentNode;
    log.scrollTop = Math.max(0, ex.offsetTop - log.offsetTop - 8);
  }

  /* Replay what this tab has already been told, folded except the last, so a reader who
     followed a button can still find the answer that sent them. */
  function restoreThread() {
    if (!thread.length) return;
    thread.forEach(function (t, i) {
      var slot = addExchange(t.q);
      render(slot, { answer: t.a, actions: t.actions || t.links, inline: t.inline, inline_labels: t.inline_labels });
      turns.push({ role: "user", text: t.q });
      turns.push({ role: "model", text: String(t.a || "").slice(0, 600) });
      if (i < thread.length - 1) slot.parentNode.open = false;
    });
    log.scrollTop = log.scrollHeight;
  }
  restoreThread();
  showClear();
  try {
    if (location.hash === "#ask" || sessionStorage.getItem(OPEN_KEY) === "1") { setOpen(true); loadQuota(); }
    else setOpen(false);
  } catch (e) { setOpen(location.hash === "#ask"); }

  /* THE HANDLER CANNOT BE ALLOWED TO THROW: an exception here leaves a dead panel that looks
     like a broken site. The catch reopens the field and says so once. */
  form.addEventListener("submit", function (e) { e.preventDefault(); ask(); });
  function ask() {
    try { onAsk(); }
    catch (err) {
      if (window.console && console.error) console.error("[assistant] ask failed:", err);
      input.disabled = send.disabled = false;
      log.appendChild(el("p", "ask-a", T("Something went wrong in this panel, not with your question. Reloading the page usually fixes it.",
        "Ada yang salah di panel ini, bukan pada pertanyaan Anda. Memuat ulang halaman biasanya memperbaikinya.")));
    }
  }

  function onAsk() {
    var q = input.value.trim();
    if (!q || input.disabled) return;
    var slot = addExchange(q);
    input.value = "";
    input.disabled = send.disabled = true;
    var waiting = el("p", "ask-wait");
    waiting.setAttribute("role", "status");
    waiting.setAttribute("aria-label", T("Looking that up", "Sedang mencari"));
    waiting.innerHTML = "<i></i><i></i><i></i>";
    slot.appendChild(waiting);
    log.setAttribute("aria-busy", "true");
    scrollToLatest(slot);

    /* The browser keeps the thread, not the server: four exchanges back is enough for "and
       the technical one?" to make sense. */
    /* THE EARLIER TURNS ONLY. The question itself travels as q; it used to be pushed first and
       so arrived twice, once as the last turn of the history and once as the question. */
    var body = JSON.stringify({ q: q, history: turns.slice(-8), path: location.pathname, view: pageView() });
    turns.push({ role: "user", text: q });

    function finish(d, drawn) {
      waiting.remove();
      log.removeAttribute("aria-busy");
      /* A CLOSED ANSWER IS NOT AN ANSWER: the pinned notice above the input is the response,
         and the exchange is taken back out rather than left as a reply to restore later. */
      if (d.closed) {
        if (drawn) drawn.remove();
        slot.parentNode.remove();
        turns.pop();
        showMeter(d);
        showHello();
        return;
      }
      var a = d.answer || (d.detail
        ? T("Something went wrong on our side, not yours. Clearing the conversation usually fixes it.",
            "Ada yang salah di sisi kami, bukan di sisi Anda. Menghapus percakapan biasanya memperbaikinya.")
        : T("No answer came back. Please try asking again.", "Tidak ada jawaban. Silakan coba lagi."));
      turns.push({ role: "model", text: a.slice(0, 600) });
      if (drawn) drawn.remove();
      render(slot, { answer: a, actions: d.actions, links: d.links, inline: d.inline, inline_labels: d.inline_labels });
      thread.push({ q: q, a: a, actions: (d.actions && d.actions.length ? d.actions : d.links) || [],
                    inline: d.inline || [], inline_labels: d.inline_labels || {}, kind: d.kind, source: d.source });
      saveThread(thread);
      showClear();
      showMeter(d);
      scrollToLatest(slot);
    }

    /* ONE RETRY, for the moment a deploy restarts the service: a network error or a 502/503/504,
       never a 4xx, never more than once. */
    function askOnce() {
      return fetch(ENDPOINT, { method: "POST", headers: { "Content-Type": "application/json" }, body: body })
        .then(function (r) {
          if (r.status === 502 || r.status === 503 || r.status === 504) throw new Error("backend restarting");
          return r.json();
        });
    }
    function plain() {
      return askOnce().catch(function () {
        return new Promise(function (ok) { setTimeout(ok, 1500); }).then(askOnce);
      }).then(function (d) { finish(d); });
    }
    /* STREAMED: server-sent events over POST, read with fetch, because the question and the
       thread travel in a body. The final event carries the vetted text again and replaces what
       was drawn. Anything going wrong falls back to the plain endpoint: half an answer is worse
       than a slow one. */
    function streamed() {
      if (!window.ReadableStream || !window.TextDecoder) return plain();
      var live = null;
      return fetch(STREAM, { method: "POST", headers: { "Content-Type": "application/json" }, body: body })
        .then(function (r) {
          if (!r.ok || !r.body) {
            /* a 429 with a closed body is an answer, not a failure: it says the box is shut */
            if (r.status === 429) return r.json().then(function (d) { finish(d); });
            throw new Error("no stream");
          }
          var reader = r.body.getReader(), dec = new TextDecoder(), buf = "", done = null;
          function pump() {
            return reader.read().then(function (res) {
              buf += dec.decode(res.value || new Uint8Array(), { stream: !res.done });
              var parts = buf.split("\n\n");
              buf = parts.pop();
              parts.forEach(function (chunk) {
                var ev = /^event:\s*(\w+)/m.exec(chunk), dt = /^data:\s*(.*)$/m.exec(chunk);
                if (!ev || !dt) return;
                var data;
                try { data = JSON.parse(dt[1]); } catch (e) { return; }
                if (ev[1] === "delta" && data.text) {
                  if (!live) { waiting.remove(); live = el("p", "ask-a"); slot.appendChild(live); }
                  live.textContent += data.text;
                } else if (ev[1] === "done") {
                  done = data;
                }
              });
              if (res.done) {
                if (!done) throw new Error("stream ended with no answer");
                finish(done, live);
                return;
              }
              return pump();
            });
          }
          return pump();
        }).catch(function () {
          if (live && live.parentNode) live.remove();
          return plain();
        });
    }
    streamed().then(function () {
      input.disabled = send.disabled = !closedNote.hidden;
      if (!input.disabled && !touch) input.focus();
    }, function () {
      waiting.remove();
      log.removeAttribute("aria-busy");
      render(slot, { answer: T("I could not reach the assistant. Every page is still where it was.",
                               "Asisten tidak dapat dihubungi. Semua halaman tetap ada di tempatnya."),
                     actions: [{ url: "/work/", label: T("See every study", "Lihat semua studi") }] });
      input.disabled = send.disabled = false;
      if (!touch) input.focus();
    });
  }
})();
