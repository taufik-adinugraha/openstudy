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
 * PLACEMENT. Top right, directly under the header, measured rather than guessed: the
 * header is .topbar on site pages and .bar on case pages, and its height differs between
 * them and again on a phone. It is fixed, so it stays put as the reader scrolls.
 *
 * The bottom of the screen was tried first and is genuinely crowded: .totop owns bottom
 * right, and case pages put a sticky view-switcher across the bottom that sat directly on
 * this panel's input row at 375px. Top right is the only corner with nothing in it.
 *
 * No JavaScript, no widget, and nothing else on the page changes. That is the right
 * failure: navigation help is an addition, and every page is readable without it.
 */
(function () {
  "use strict";
  if (window.__askMounted) return;
  window.__askMounted = true;

  var ENDPOINT = "/assistant/api/ask";
  var STREAM = "/assistant/api/stream";

  /* WHAT THE READER CAN SEE. Asked "i'm seeing this panel" on /learn/orbits/, the assistant
     received those five words and a URL, and the reader pasted the panel's text in by hand to
     be understood. Now each question carries the page's own account of its screen, where a
     page gives one (window.openstudyView: the globe is WebGL, and no text walk can say which
     satellite is selected), followed by the words inside the browser window. Never this
     widget's own panel, which holds the reader's questions: what goes is page text only. */
  var VIEW_MAX = 3000;
  function visibleWords(limit) {
    var H = window.innerHeight, W = window.innerWidth, out = [], seen = {}, n = 0, t;
    var skip = ".ask-panel, .ask-fab, .ask-scrim, script, style, noscript, header, footer, nav, [hidden], [aria-hidden='true']";
    var walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
    while ((t = walk.nextNode()) && n < limit) {
      var el = t.parentElement, w = (t.nodeValue || "").replace(/\s+/g, " ").trim();
      if (!el || !w || seen[w] || el.closest(skip)) continue;
      var r = el.getBoundingClientRect();
      if (!r.width || !r.height || r.bottom < 0 || r.top > H || r.right < 0 || r.left > W) continue;
      var cs = window.getComputedStyle(el);
      if (cs.visibility === "hidden" || cs.display === "none" || +cs.opacity === 0) continue;
      seen[w] = 1; out.push(w); n += w.length + 1;
    }
    return out.join(" ").slice(0, limit);
  }
  function pageView() {
    var own = "";
    try { if (typeof window.openstudyView === "function") own = String(window.openstudyView() || "").slice(0, VIEW_MAX); } catch (e) {}
    var words = "";
    try { words = visibleWords(Math.max(0, VIEW_MAX - own.length - 40)); } catch (e) {}
    return own && words ? own + "\n\nWords on screen: " + words : own || words;
  }
  var OPEN_KEY = "openstudy.ask.open";

  /* ── styles ───────────────────────────────────────────────────────────────────────
     Written against the site's own tokens where they exist, with literal fallbacks,
     because this file is shared across eleven apps whose token names agree but whose
     values do not. */
  var css = `
  /* The launcher is a small robot holding up a board. It has to read as a button at a
     glance and as a drawing at second glance, so: no gradients, two colours from the
     page's own tokens, and every moving part slow enough to ignore while reading. */
  /* The vertical anchor is set by place() at runtime — under the top bar on a wide
     screen, above the Top button on a phone. This bottom is only the value the button
     holds in the moment before that first call, and if the script ever fails after the
     stylesheet is injected: without it the fallback is the static position, which is
     wherever the button would have landed in normal flow and is not a viewport offset at
     all. It reserves the same strip tokens.css does for the fixed furniture. */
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
  /* An author rule setting display:flex OUTRANKS the UA stylesheet's [hidden] rule, so
     setting panel.hidden did nothing and the panel was open on every page load. Found by
     screenshotting the closed state instead of assuming it. No backticks in here: this
     block lives inside a template literal, and one of them ended the string and broke
     the whole file. */
  .ask-panel[hidden], .ask-fab[hidden], .ask-scrim[hidden] { display: none !important; }
  /* On a phone the panel fills most of the width, and its background token is the same
     colour as the page, so a 1px border was all that separated the two layers — the eye
     had nothing to latch onto. A scrim fixes that for the cost of one solid layer.
     NOT a backdrop blur: blurring a whole page is expensive on mobile GPUs and janks
     while the panel animates, iOS has a long history of bugs with it on fixed elements,
     and blurred bright content is still bright — it moves detail around without reliably
     adding contrast. Dimming does add contrast, and it gives tap-outside-to-close free.
     Narrow screens only: dimming a whole desktop page behind a small panel is heavy. */
  .ask-scrim { position: fixed; inset: 0; z-index: 95; background: rgba(0, 0, 0, 0.78);
    -webkit-tap-highlight-color: transparent; }
  @media (min-width: 40.0625rem) { .ask-scrim { display: none !important; } }
  .ask-panel { position: fixed; right: 1rem; z-index: 96;
    width: min(24rem, calc(100vw - 2rem)); max-height: min(32rem, calc(100vh - 2rem));
    display: flex; flex-direction: column;
    font-family: var(--sans, "IBM Plex Sans", system-ui, sans-serif);
    background: var(--ground, #0d1117);
    border: 1px solid var(--accent, #8fd6c8); border-radius: 12px;
    overflow: hidden; box-shadow: 0 10px 50px rgba(0,0,0,0.6); }
  /* Padding trimmed with the title: 0.6rem was sized to sit around two lines of text,
     and left behind an empty band once they went. The rules for the bold and span
     elements went with them rather than lingering as dead selectors.
     NOTE: no backticks in this file's CSS comments, ever. The whole stylesheet is a
     JavaScript template literal, so a backtick here terminates it and the widget stops
     loading on all 41 pages. This is the second time; the first is why ops/assistant
     test runs node --check at all. */
  .ask-head { display: flex; align-items: center; gap: 0.5rem;
    padding: 0.35rem 0.5rem 0.35rem 0.7rem;
    border-bottom: 1px solid var(--rule, #223); }
  /* The meter says how many questions are left before it matters, not after. A cap a
     visitor discovers by hitting it feels arbitrary; one they can see is just a rule. */
  .ask-meter { display: flex; align-items: center; gap: 0.4rem; padding: 0 0.7rem 0.55rem;
    font-size: 10px; color: var(--muted, #8a9); }
  .ask-bar { flex: 1 1 auto; height: 3px; border-radius: 2px;
    background: color-mix(in srgb, var(--muted, #8a9) 28%, transparent); overflow: hidden; }
  .ask-bar i { display: block; height: 100%; background: var(--accent, #8fd6c8);
    transition: width 0.3s ease; }
  .ask-meter[data-low="1"] { color: var(--accent, #8fd6c8); }
  .ask-meter[data-low="1"] .ask-bar i { background: #e0a33a; }
  .ask-meter[data-out="1"] .ask-bar i { background: #d1655a; }
  /* THE THREAD SURVIVES NAVIGATION, so a reader needs a way to end it. Without this
     the only way to clear a conversation is to close the tab — which matters most on a
     shared or borrowed computer, where the previous person's questions would otherwise
     still be sitting there. Hidden until there is something to clear, so it never
     advertises itself on an empty panel. */
  .ask-clear { margin-left: auto; background: none; border: 0; cursor: pointer;
    color: var(--muted, #8a9); font-family: inherit; font-size: 10.5px;
    letter-spacing: 0.03em; padding: 0 0.35rem; }
  .ask-clear:hover, .ask-clear:focus-visible { color: var(--accent, #8fd6c8); }
  .ask-clear[hidden] { display: none !important; }
  .ask-x { background: none; border: 0; cursor: pointer;
    color: var(--muted, #8a9); font-size: 15px; line-height: 1; padding: 0 0.2rem; }
  .ask-x:hover, .ask-x:focus-visible { color: var(--ink, #e6edf3); }
  /* SIZED IN px, NOT rem, AND THAT IS DELIBERATE. rem is a multiple of the root font
     size, which the reader's browser can raise — and the panel then grows with it while
     nothing else here is designed to. Two reductions in rem produced no visible change at
     all, which is the signature of a value that is not the one being rendered. px is the
     size asked for.

     12px against the page's 17.28px prose. 11px was one step too far: small
     enough to read as fine print rather than as the panel's own voice. The panel is a narrow column of interface
     text, not an article: it is read in glances, it sits over the writing rather than
     among it, and matching the prose made it shout. */
  .ask-log { flex: 1 1 auto; min-height: 0;
    overflow-y: auto; padding: 0.7rem; display: flex; flex-direction: column;
    gap: 0.6rem; font-size: 12px; line-height: 1.5; color: var(--ink, #e6edf3); }
  /* A DIRECT DECLARATION BEATS INHERITANCE, WHICH IS WHY .ask-log's SIZE NEVER APPLIED.
     Every case page's stylesheet carries a rule like
         p,li { font-size: 1.08rem; line-height: 1.72; color: var(--muted-fg) }
     and the panel's own text is <p class="ask-a">, <p class="ask-q">, <p class="ask-hint">.
     Setting font-size on .ask-log sizes the CONTAINER; those paragraphs never inherit it,
     because they have a rule of their own that matches — and no amount of specificity on
     the container changes that, since inheritance only fills what nothing else declares.
     So three published reductions moved the meter, the disclosure and the links (which do
     carry their own sizes) and left the actual answers at the page's prose size, which is
     also why they changed size from one case to the next: each app sets a different p size.
     Scoped to .ask-panel so it outranks the page's bare type selector. */
  .ask-panel p, .ask-panel li { margin: 0; font-size: 12px; line-height: 1.5;
    color: var(--ink, #e6edf3); }
  .ask-panel .ask-hint { color: var(--muted, #8a9); }
  .ask-panel .ask-hint b { color: var(--ink, #e6edf3); font-weight: 600; }
  .ask-panel .ask-q { color: var(--muted, #8a9); }
  .ask-q::before { content: "you  "; color: var(--accent, #8fd6c8); }
  .ask-a { white-space: pre-wrap; }
  /* Blocks inside one answer, spaced by the container so a paragraph followed by a list
     does not double up on margins. */
  .ask-body { display: flex; flex-direction: column; gap: 0.4rem; }
  /* BOLD CARRIES THE ACCENT, which is the one colour this panel already owns — the "you"
     prefix and the links use it, so emphasis joins a palette rather than introducing one.
     Weight and colour together, because colour alone does not survive a reader who cannot
     distinguish it. */
  .ask-a strong, .ask-panel li strong { font-weight: 600; color: var(--accent, #8fd6c8); }
  .ask-a em, .ask-panel li em { font-style: italic; color: var(--ink, #e6edf3); }
  .ask-a code, .ask-panel li code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: .92em; padding: 0 0.2em; border-radius: 3px;
    background: color-mix(in oklab, var(--ink, #e6edf3) 12%, transparent); }
  .ask-panel .ask-h { font-weight: 600; color: var(--accent, #8fd6c8); }
  .ask-panel .ask-list { margin: 0; padding-left: 1.1rem; display: flex;
    flex-direction: column; gap: 0.15rem; }
  .ask-panel .ask-list li { white-space: pre-wrap; }
  .ask-panel .ask-list li::marker { color: var(--muted, #8a9); }
  /* THEY WERE ANCHORS ALL ALONG, and nobody could tell. color:inherit with a thin accent
     underline was an attempt to keep the prose calm, and it made a link look like prose
     that happened to be underlined — reported, correctly, as "not as links?". The panel
     already has one link colour, on the chips below every answer; an inline link is the
     same thing in the middle of a sentence, so it gets the same colour. Underline stays,
     because colour alone is not a link affordance for a reader who cannot see it. */
  a.ask-inline { color: var(--accent, #8fd6c8); text-decoration: underline;
                 text-underline-offset: 2px; text-decoration-thickness: 1px; }
  a.ask-inline:hover { text-decoration-thickness: 2px; }
  a.ask-inline:focus-visible { outline: 2px solid var(--accent, #8fd6c8); outline-offset: 1px;
                               border-radius: 2px; }
  /* --rule is the panel's BORDER colour, near-black against a near-black ground, which is
     right for an edge and far too faint for a rule that has to be seen inside the panel.
     Mixed off --ink instead, so it reads on either theme, and given real space above and
     below: a separator is mostly whitespace with a line in it, and thickening a line that
     nobody can see would just make a heavier invisible line. */
  /* Sits between the log and the form, so it reads as a property of the input rather than
     as another message. Coloured off the accent used for the out-of-quota bar, at low
     saturation: this is information, not an error the reader caused. */
  .ask-panel .ask-closed { margin: 0; padding: 0.5rem 0.7rem 0; font-size: 11px;
    line-height: 1.45; color: var(--muted, #8a9);
    border-top: 1px solid color-mix(in oklab, var(--ink, #e6edf3) 18%, transparent); }
  .ask-sep { height: 0; margin: 0.85rem 0 0.5rem; border: 0;
    border-top: 1px solid var(--rule, #223);
    border-top-color: color-mix(in oklab, var(--ink, #e6edf3) 32%, transparent); }
  .ask-links { display: flex; flex-direction: column; gap: 0.2rem; margin-top: 0.35rem; }
  .ask-links a { color: var(--accent, #8fd6c8); text-decoration: underline;
    text-underline-offset: 2px; font-size: 11.5px; }
  /* Two classes, so these keep their own sizes against the .ask-panel p rule above. */
  .ask-panel .ask-kind { font-size: 9.5px; letter-spacing: 0.04em; text-transform: uppercase;
    color: var(--muted, #8a9); }
  /* The running dots. Sequenced by delay rather than by three separate keyframes, so
     the cadence is in one place if it needs changing. Under prefers-reduced-motion they
     stop and stay visible: the ellipsis still reads as waiting, it just does not move. */
  @keyframes ask-dot { 0%, 60%, 100% { opacity: 0.2 } 30% { opacity: 1 } }
  .ask-think i { font-style: normal; opacity: 0.2;
    animation: ask-dot 1.4s ease-in-out infinite; }
  .ask-think i:nth-of-type(2) { animation-delay: 0.2s; }
  .ask-think i:nth-of-type(3) { animation-delay: 0.4s; }
  @media (prefers-reduced-motion: reduce) {
    .ask-think i { animation: none; opacity: 1; } }
  .ask-panel .ask-note { font-size: 9.5px; line-height: 1.45; color: var(--muted, #8a9); }
  .ask-form { display: flex; gap: 0.4rem; padding: 0.6rem 0.7rem;
    border-top: 1px solid var(--rule, #223); }
  .ask-form input { flex: 1 1 auto; min-width: 0; padding: 0.45rem 0.5rem;
    font: inherit; font-size: 12.5px; color: var(--ink, #e6edf3);
    background: transparent; border: 1px solid var(--rule, #223); border-radius: 8px; }
  .ask-form input:focus-visible { outline: 2px solid var(--accent, #8fd6c8);
    outline-offset: 1px; }
  .ask-form button { padding: 0.45rem 0.6rem; font: inherit; font-size: 12px;
    color: var(--accent, #8fd6c8); background: transparent;
    border: 1px solid var(--accent, #8fd6c8); border-radius: 8px; cursor: pointer; }
  .ask-form button[disabled] { opacity: 0.5; cursor: default; }
  /* The disclosure. Small, but permanently on screen rather than in the welcome text that
     scrolls away after the first answer — a notice a reader has to scroll back to find is
     not a notice. Sits under the input, where the words are actually typed. */
  .ask-note { padding: 0 0.7rem 0.6rem; font-size: 9.5px; line-height: 1.45;
    color: var(--muted, #8a9); }
  .ask-note a { color: inherit; text-decoration: underline; text-underline-offset: 2px; }
  .ask-note a:hover, .ask-note a:focus-visible { color: var(--accent, #8fd6c8); }
  /* iOS Safari zooms the whole page when a focused input is smaller than 16px,
     so the panel would jump and re-centre on every tap. The phone keeps 16px on
     the input alone; everything else stays at the smaller desktop size. */
  @media (max-width: 640px) { .ask-form input { font-size: 16px; } }
  @media print { .ask-fab, .ask-panel { display: none !important; } }
  @media (max-width: 26rem) { .ask-panel { right: 0.5rem; width: calc(100vw - 1rem); }
    .ask-fab { right: 0.5rem; } }
  `;
  var style = document.createElement("style");
  style.textContent = css;
  document.head.appendChild(style);

  /* ── markup ────────────────────────────────────────────────────────────────────── */
  var fab = document.createElement("button");
  fab.type = "button";
  fab.className = "ask-fab";
  fab.setAttribute("aria-expanded", "false");
  /* Drawn inline rather than loaded: one request fewer, it inherits the page's colours
     through currentColor and the token fallbacks, and the parts that move need classes
     the stylesheet above can reach. aria-hidden because the button carries the name. */
  fab.setAttribute("aria-label", "Ask me — find a page or a definition on this site");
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
  panel.setAttribute("aria-label", "Find something on this site");
  panel.hidden = true;
  panel.innerHTML =
    /* NO TITLE AND NO SUBTITLE. The panel is unmistakably a chat panel, and the
       welcome line below already says what it can and cannot do — a heading plus a
       subtitle plus the meter plus the welcome was four rows of explanation before a
       reader could type. The accessible name is set on the panel itself, so a screen
       reader still announces it. */
    '<div class="ask-head">' +
    '<button type="button" class="ask-clear" hidden>Clear</button>' +
    '<button type="button" class="ask-x" aria-label="Close">&times;</button></div>' +
    '<div class="ask-meter" aria-live="polite"><span class="ask-count"></span>' +
    '<span class="ask-bar"><i style="width:100%"></i></span></div>' +
    '<div class="ask-log" aria-live="polite"></div>' +
    /* THE REFUSAL BELONGS BESIDE THE FIELD IT CLOSES, not in the log. Delivered as an
       answer it scrolled with the conversation, so the one sentence explaining why the
       input is dead could be several answers up the panel by the time the reader looked
       for it — and it is the only thing on screen that explains a disabled field. Pinned
       here it sits between the last answer and the input, and it cannot scroll away. */
    '<p class="ask-closed" role="status" hidden></p>' +
    '<form class="ask-form"><input type="text" name="q" autocomplete="off" ' +
    'placeholder="Where is the rice study?" maxlength="500" ' +
    'aria-label="Your question" /><button type="submit">Ask</button></form>' +
    '<p class="ask-note">Questions are kept to improve this assistant. ' +
    'Never your IP address or anything identifying \u2014 ' +
    '<a href="/rights/#visitors">what is recorded, and for how long</a>.</p>';

  var scrim = document.createElement("div");
  scrim.className = "ask-scrim";
  scrim.hidden = true;
  document.body.appendChild(scrim);
  document.body.appendChild(fab);
  document.body.appendChild(panel);

  var turns = [];

  /* THE THREAD SURVIVES NAVIGATION, which it did not before. A reader asked why the
     conversation vanished when they came back to it, and the cause was not the close
     button: closing and reopening on the same page kept everything, because the log was
     DOM and `turns` was a local. What lost it was FOLLOWING A LINK — a new page loads a
     fresh copy of this script — and since links also close the panel, the two actions
     looked identical from the outside. Their reason for wanting it back is the obvious
     one: to re-check a link they had already been given.

     sessionStorage, not localStorage: per tab, and gone when the tab closes, which is
     what /rights/#visitors already describes ("the browser holds the last few
     exchanges"). Capped, because a transcript is unbounded and the quota is not. */
  /* THE BLOCK PATTERNS LIVE UP HERE FOR A REASON, and it cost an hour to find it. They
     used to sit beside rich(), which is further down the file than the init sequence that
     calls restoreThread() — and `var` hoists the DECLARATION, not the assignment. So a
     restored thread reached rich() while all three were still undefined: BULLET.exec threw,
     the render fallback caught it, and the reader saw their previous answer as raw text with
     the asterisks showing and no links. Live answers were fine, because by then the
     assignments had run. Reported as "i click, move page, chat window closed, then the
     response become unrendered again", which is exactly what that is.

     Function declarations hoist whole, which is why rich() and separate() themselves could
     stay where they read best. Values cannot. */
  var BULLET = /^\s*[-*\u2022]\s+(.*)$/;
  var NUMBER = /^\s*\d+[.)]\s+(.*)$/;
  var HEADING = /^\s*#{1,4}\s+(.*)$/;

  var THREAD_KEY = "openstudy.ask.thread";
  var THREAD_MAX = 24;

  function saveThread(entries) {
    try {
      sessionStorage.setItem(THREAD_KEY, JSON.stringify(entries.slice(-THREAD_MAX)));
    } catch (e) { /* private mode, or full — the thread is a convenience, not the feature */ }
  }
  function readThread() {
    try {
      var v = JSON.parse(sessionStorage.getItem(THREAD_KEY) || "[]");
      return Array.isArray(v) ? v : [];
    } catch (e) { return []; }
  }
  var thread = readThread();
  var meter = panel.querySelector(".ask-meter");
  var count = panel.querySelector(".ask-count");
  var bar = panel.querySelector(".ask-bar i");
  var log = panel.querySelector(".ask-log");
  var closedNote = panel.querySelector(".ask-closed");
  var form = panel.querySelector(".ask-form");
  var input = form.querySelector("input");
  var send = form.querySelector("button");

  /* The opening line does the work a placeholder cannot: it says what this will and will
     not do, so nobody spends their first question discovering the limit. */
  /* Built by a function rather than once, because clearing the conversation has to put
     the welcome back and a node that has been removed cannot be re-appended blind. */
  function welcome() {
    var el = document.createElement("p");
    el.className = "ask-hint";
    /* THE GREETING HAS TO MATCH WHAT THIS READER CAN ACTUALLY GET, and for a while it
       described a capability the assistant had outgrown. "I know the site's map rather
       than its contents" was written when that was all there was; reader mode now
       retrieves a case's technical article and answers from it. But it is still exactly
       true for a visitor, who gets the free tier only — so promising explanations to
       everyone would be the same fault in the other direction.

       canExplain comes from /assistant/api/quota, which reports whether this browser has
       long answers available. Until it answers, the modest version is shown: claiming
       less than you can do costs a reader one question, claiming more costs them their
       trust in the answer they get. */
    el.innerHTML = canExplain
      ? "<b>Hi \u2014 ask me about this case, or where to find something.</b> " +
        "I can read the technical article behind a page and explain what a finding " +
        "means, in whatever depth you want. \ud83d\ude0a"
      : "<b>Hi \u2014 I can find pages and explain terms.</b> " +
        "For what a finding means I will point you at the section that says it, in the " +
        "author's own words rather than mine. \ud83d\ude0a";
    return el;
  }
  var hint = welcome();
  log.appendChild(hint);

  function setCanExplain(on) {
    if (canExplain === !!on) return;
    canExplain = !!on;
    /* REWRITTEN ONLY WHILE IT IS STILL THE ONLY THING IN THE PANEL. The quota call
       resolves after the greeting is drawn, so the sentence has to be replaceable — but
       swapping it while the reader is part-way through an answer above it would be worse
       than leaving one stale line at the top of a conversation they have moved past. */
    if (hint && hint.parentNode === log && log.children.length === 1) {
      var fresh = welcome();
      log.replaceChild(fresh, hint);
      hint = fresh;
    }
  }

  /* `moveFocus` is false on the initial call. Without it the launcher took focus on every
     page load — which drew a focus ring around the robot on a page nobody had touched,
     and would have moved a keyboard or screen-reader user away from the top of the
     document before they had read a word of it. Focus should follow a click, not a load. */
  function setOpen(open, moveFocus) {
    panel.hidden = !open;
    scrim.hidden = !open;
    fab.hidden = open;
    fab.setAttribute("aria-expanded", open ? "true" : "false");
    try { sessionStorage.setItem(OPEN_KEY, open ? "1" : "0"); } catch (e) { /* private mode */ }
    if (!moveFocus) return;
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
  /* Sit under the header, measured. It is .topbar on site pages and .bar on case pages,
     both <header>, and its height differs between the two and again on a phone — so a
     hardcoded offset would be wrong on most pages. Re-measured on resize and on scroll,
     because a sticky header can change height as it condenses. */
  /* THE FIRST <header> IS NOT ALWAYS A BAR. This took document.querySelector("header"),
     which on the five stamp-bar dashboards and on poverty is the slim pinned strip it was
     written for — and on rice, forest and transit is <header class="hero">, a hero the
     height of the viewport. The robot was then anchored to the BOTTOM of that hero:
     measured on /rice/ at an 813px viewport, top = 1175px, which is 362px below the fold,
     so the assistant could not be reached at all on that page. And because place() re-runs
     on scroll, the hero's bottom edge climbs as the reader scrolls and the robot climbed
     with it — the drift that was reported. The two branches of the old code were also
     identical apart from a clamp, so the comment about a scrolled-out header described
     something the code did not do.

     What the placement actually wants is the bottom of a bar that STAYS: fixed or sticky,
     pinned near the top, and bar-shaped rather than hero-shaped. Anything else means there
     is no bar to sit under, and the gap alone is right. Bars are also not always <header> —
     rice and haze pin a <nav> — so both are considered and the lowest qualifying edge
     wins. */
  function headerBottom() {
    var gap = 12;
    var vh = window.innerHeight;
    var best = 0;
    var bars = document.querySelectorAll("header, nav");
    for (var i = 0; i < bars.length; i++) {
      var cs = window.getComputedStyle(bars[i]);
      if (cs.position !== "fixed" && cs.position !== "sticky") continue;
      var r = bars[i].getBoundingClientRect();
      if (r.height === 0) continue;
      if (r.height > vh * 0.3) continue;   // a hero, not a bar
      if (r.top > vh * 0.5) continue;      // pinned somewhere else, not the top
      if (r.bottom > best) best = r.bottom;
    }
    return Math.max(gap, Math.round(best) + gap);
  }

  /* On a phone the launcher sits above the Top button instead of under the header —
     asked for, and it keeps the reader's thumb near the other controls rather than making
     them reach the top of the screen. Measured off .totop, which is fixed and holds its
     position even while invisible, so the stack is: view-switcher, Top, robot.
     The PANEL stays anchored under the header on every width. Bottom-anchoring it on a
     phone would put the input under the on-screen keyboard, which is where it was when
     this was tried the other way round. */
  function narrow() {
    return window.matchMedia("(max-width: 40rem)").matches;
  }

  function aboveTotop() {
    var t = document.querySelector(".totop");
    var gap = 10;
    if (!t) return gap;
    var r = t.getBoundingClientRect();
    if (r.height === 0) return gap;
    return Math.round(window.innerHeight - r.top + gap);
  }

  function place() {
    var t = headerBottom();
    panel.style.top = t + "px";
    panel.style.maxHeight = Math.max(260, window.innerHeight - t - 16) + "px";
    if (narrow()) {
      fab.style.top = "auto";
      fab.style.bottom = aboveTotop() + "px";
    } else {
      fab.style.bottom = "auto";
      fab.style.top = t + "px";
    }
  }

  place();
  window.addEventListener("resize", place);
  window.addEventListener("orientationchange", place);
  window.addEventListener("scroll", place, { passive: true });

  fab.addEventListener("click", function () {
    setOpen(true, true);
    loadQuota();
    /* IT USED TO RENDER THE APOLOGY INTO THE LOG HERE, and reported as: "everytime i close
       then open, it adds that explanation". It did — one copy per click, stacking up, each
       one looking like a fresh reply to a question nobody asked.

       The intent was right and the mechanism was wrong. A reader who clicks a sleeping
       robot is owed the reason immediately, but the reason is a property of the panel's
       state, not an event in the conversation, and the log is a list of events. It is now
       a pinned line above the input, written by showMeter from what loadQuota returns —
       so it is present the moment the panel opens, exactly once, however many times the
       reader opens it. */
  });

  /* ASKED ON LOAD, NOT ONLY ON OPEN. The whole point of a sleeping launcher is that it
     answers "can this help me?" before it is clicked, so the state has to be known before
     the first click. One request, no allowance consumed, and it fails silently: a robot
     that looks awake when it is asleep is a smaller fault than a page that breaks because
     a status call did not come back. */
  loadQuota();
  panel.querySelector(".ask-x").addEventListener("click", function () { setOpen(false, true); });

  /* CLEARING MEANS CLEARING. The rendered log, the stored transcript and the turns sent
     to the model as context all go — leaving any one of them behind would mean a
     conversation that looks gone and still shapes the next answer. Focus returns to the
     input, because a reader who just cleared is about to type. */
  var clearBtn = panel.querySelector(".ask-clear");
  function showClear() {
    clearBtn.hidden = thread.length === 0;
  }
  function clearThread() {
    thread.length = 0;
    turns.length = 0;
    try { sessionStorage.removeItem(THREAD_KEY); } catch (e) { /* private mode */ }
    log.innerHTML = "";
    /* NO GREETING OVER A DISABLED FIELD. "Hi — I can find pages and explain terms" above a
       box that cannot be typed into invites a question the reader is not allowed to ask,
       and puts a second, cheerier account of the panel's state directly above the line
       explaining that it is closed. When the notice is up, the notice is the whole panel. */
    if (!closedNote || closedNote.hidden) {
      hint = welcome();
      log.appendChild(hint);
    }
    showClear();
    input.value = "";
    if (!input.disabled) input.focus();
  }
  clearBtn.addEventListener("click", clearThread);
  scrim.addEventListener("click", function () { setOpen(false, true); });

  /* CLICK AWAY TO CLOSE, at every width. The scrim already did this below 40rem, but the
     scrim is display:none above it — so on a desktop the panel could only be dismissed by
     the × or Escape, and a reader who clicked back onto the page reasonably expected it to
     go. It was reported as an inconsistency between mobile and desktop, which is exactly
     what it was.

     pointerdown, not click, and the difference matters: a gesture that STARTS inside the
     panel and ends outside it — dragging a text selection out of the log to copy an
     answer — fires a click whose target is outside, and would dismiss the panel in the
     middle of selecting from it.

     No focus argument, so dismissing this way does not pull focus to the launcher: the
     reader was clicking at something else and that is where they should stay. */
  document.addEventListener("pointerdown", function (e) {
    if (panel.hidden) return;
    if (panel.contains(e.target) || fab.contains(e.target)) return;
    setOpen(false);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape" && !panel.hidden) setOpen(false, true);
  });

  /* Sticky across a click-through: the assistant hands out links, and a reader who
     follows one should not have to reopen it and retype. Session, not local — it should
     not still be open next week. */
  /* #ask opens it on arrival. Two reasons: a link can point a reader straight at the
     assistant, and the open state becomes reachable in a screenshot, which is the only
     way the panel's mobile layout can actually be checked rather than assumed. */
  restoreThread();
  showClear();
  try {
    if (location.hash === "#ask" || sessionStorage.getItem(OPEN_KEY) === "1") { setOpen(true); loadQuota(); }
    else setOpen(false);
  } catch (e) { setOpen(location.hash === "#ask"); }

  function human(sec) {
    if (!sec || sec <= 90) return "shortly";
    var m = Math.round(sec / 60);
    if (m < 60) return "in about " + m + " minutes";
    var h = Math.round(sec / 3600);
    return h <= 1 ? "in about an hour" : "in about " + h + " hours";
  }

  /* WHY THE REASON IS STORED RATHER THAN COMPOSED. The apology names a time the browser
     does not know ("back in about four hours"), and the rate limiter's wording is
     deliberately kept in one place on the server. So the widget holds the sentence it was
     last given and shows it; it never writes its own. */
  var asleepMsg = "";
  /* Whether this browser can get a long answer. Starts false so the panel never promises
     what it cannot deliver before the server has been asked. */
  var canExplain = false;

  function setAsleep(on, msg) {
    if (msg) asleepMsg = msg;
    fab.classList.toggle("ask-asleep", !!on);
    fab.setAttribute("aria-label", on
      ? "Out of questions for today \u2014 open to see why"
      : "Ask me \u2014 find a page or a definition on this site");
  }

  /* Picked from what the server sent, not translated here: the Indonesian apology is the
     rate limiter's own, and a page in Indonesian should get it. */
  function limitText(d) {
    var id = (document.documentElement.lang || "").toLowerCase().indexOf("id") === 0;
    return (id && d.message_id) ? d.message_id : (d.message || d.answer || "");
  }

  /* The strip above the log has room for a status, not a sentence. */
  function shortOut(d) {
    var id = (document.documentElement.lang || "").toLowerCase().indexOf("id") === 0;
    /* THE BOX SHUTS FOR MORE THAN ONE REASON NOW. "no long answers left today" is the
       right status only when the day's allowance ran out; when the service that writes
       the answers cannot be reached, it names the wrong cause and promises a tomorrow
       nobody can keep. The server sends the short form with the reason it actually
       found, and this falls back to the allowance wording when it does not. */
    if (d && (id ? d.short_id : d.short)) return id ? d.short_id : d.short;
    return id ? "jawaban panjang habis hari ini" : "no long answers left today";
  }

  /* "back tomorrow" is advice, and for two of the three walls it is wrong advice: an
     empty balance does not refill overnight on its own, and an unreachable endpoint may
     be back in a minute. */
  function closedPlaceholder(d) {
    var id = (document.documentElement.lang || "").toLowerCase().indexOf("id") === 0;
    var why = d && d.blocked;
    if (why === "credit") return id ? "asisten tidak aktif" : "assistant is off";
    if (why === "busy") return id ? "coba lagi sebentar" : "try again shortly";
    if (why === "unreachable" || why === "unavailable") {
      return id ? "asisten tidak tersedia" : "assistant unavailable";
    }
    return id ? "kembali besok" : "back tomorrow";
  }

  function showMeter(d) {
    if (!d) return;
    /* UNMETERED: hide the bar and stay awake. A visitor gets the free path only, which
       has nothing to count — and a meter reading "5 of 5 long answers" to someone who
       cannot have one is worse than no meter at all. */
    if (d.metered === false) {
      meter.hidden = true;
      input.disabled = send.disabled = false;
      setAsleep(false);
      setCanExplain(false);
      return;
    }
    meter.hidden = false;
    setCanExplain((d.remaining || 0) > 0);
    if (typeof d.remaining !== "number") return;
    var lim = d.limit || 5;
    var left = Math.max(0, d.remaining);
    /* IT COUNTS LONG ANSWERS, NOT QUESTIONS. Definitions and page lookups are free and
       unmetered, so "questions left" overstated the limit in the reader's favour and then
       broke its own promise: the box went dead while the assistant could still have found
       them a page. The label names the thing that is actually scarce. */
    count.textContent = left === 0
      ? "no long answers left \u2014 back " + human(d.reset_in)
        + "; you can still ask where something is or what a word means"
      : left + " of " + lim + " long answers left today";
    /* ONE MECHANISM FOR BOTH MODES. Ladder mode does not close the box — lookups and
       definitions still work there — but "why did the answers get shorter?" deserves the
       same pinned sentence rather than a line in the strip and nothing else. */
    if (closedNote) {
      if (left === 0 && limitText(d)) {
        closedNote.textContent = limitText(d);
        closedNote.hidden = false;
      } else {
        closedNote.hidden = true;
        closedNote.textContent = "";
      }
    }
    bar.style.width = Math.round((left / lim) * 100) + "%";
    meter.setAttribute("data-low", left > 0 && left <= 2 ? "1" : "0");
    meter.setAttribute("data-out", left === 0 ? "1" : "0");
    /* THE FIELD STAYS OPEN AT ZERO, which is the opposite of what it used to do. Running
       out of long answers is not running out of the assistant: "where is the rice case?"
       and "what is peat?" still work, and disabling the box hid a service that was still
       there.

       EXCEPT WHEN THE SERVER SAYS CLOSED. In full-LLM mode there is no second service to
       keep the box open for — every answer comes from the model, and the router underneath
       is a safety net for a failed call, not a product. Answering the twenty-first question
       out of it would put a different voice and a different length under the same name,
       which reads as the assistant getting worse rather than as a budget ending. So the
       server decides (it owns the policy and the clock) and sends `closed`; here we only
       carry it out. */
    if (d.closed) {
      input.value = "";
      input.disabled = send.disabled = true;
      input.placeholder = closedPlaceholder(d);
      /* The meter keeps the short form — "no long answers left" — and the sentence with
         the reset time goes above the field. Two places, one fact, different lengths:
         the strip is a status, the notice is the explanation. */
      count.textContent = shortOut(d);
      if (closedNote) {
        closedNote.textContent = limitText(d);
        closedNote.hidden = false;
      }
      /* The greeting is drawn before the quota call resolves, so on a first load into a
         closed panel it is already there and has to be taken back down. Only while it is
         still the only thing in the log — never over a conversation the reader has had. */
      if (hint && hint.parentNode === log && log.children.length === 1) {
        hint.remove();
      }
      meter.setAttribute("data-out", "1");
      bar.style.width = "0%";
      setAsleep(true, limitText(d));
      return;
    }
    if (closedNote) { closedNote.hidden = true; closedNote.textContent = ""; }
    input.disabled = send.disabled = false;
    input.placeholder = left === 0
      ? "ask for a page or a term"
      : "Where is\u2026 / what does\u2026 mean?";
    setAsleep(left === 0, limitText(d));
  }

  /* Asked on open, so the meter is honest before the first question rather than after
     it. Consumes no allowance of its own. */
  function loadQuota() {
    fetch("/assistant/api/quota")
      .then(function (r) { return r.json(); })
      .then(showMeter)
      .catch(function () { count.textContent = ""; });
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  /* MODEL PROSE IS NOT PLAIN TEXT ANY MORE, and it was being rendered as though it were.
     A full-LLM answer arrives with **emphasis**, with lists, and with paths written inside
     sentences — "itu ada di halaman /about/ dan /cv/" — and textContent showed the
     asterisks as asterisks and the paths as three unclickable words. A path that reads like
     a link and does nothing is worse than one never offered: the reader tries it, nothing
     happens, and the fault looks like the site's.

     A SUBSET, NOT A MARKDOWN LIBRARY. Bold, italic, code, links, bullets, numbers and a
     heading line — what a model actually reaches for when it explains something in a small
     panel. No tables, no images, no HTML passthrough. A parser this size can be read in one
     sitting and cannot surprise anyone, which a 40 kB dependency in the critical path of
     every answer cannot claim.

     NO innerHTML, EVER, and that is the whole design. Every piece of model output becomes a
     text node; only the wrappers are elements this code creates. A model that writes
     "<script>" gets a text node reading <script>. And the only paths that become anchors
     are the ones the SERVER vetted and listed in d.inline, matched as literal strings — so
     an invented path stays exactly what it is now, text. */
  function inlineInto(node, text, paths) {
    var esc = paths.map(function (p) { return p.replace(/[.*+?^${}()|[\]\\#-]/g, "\\$&"); });
    var parts = ["\\*\\*([^*\\n]+)\\*\\*",          // **bold**
                 "(?:\\*|_)([^*_\\n]+)(?:\\*|_)",       // *italic* / _italic_
                 "`([^`\\n]+)`",                        // `code`
                 "\\[([^\\]\\n]+)\\]\\((/[^)\\s]*)\\)"];  // [label](/path/)
    if (esc.length) parts.push("(" + esc.join("|") + ")");
    var re = new RegExp(parts.join("|"), "g");
    var at = 0, m;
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
        /* A markdown link is honoured only if the server vetted its target. Otherwise the
           label is kept and the link dropped — the reader loses nothing they could have
           used, and gains no dead link. */
        if (paths.indexOf(m[5]) >= 0) node.appendChild(link(m[5], m[4]));
        else node.appendChild(document.createTextNode(m[4]));
      } else if (m[6] != null) node.appendChild(link(m[6], m[6]));
      at = m.index + m[0].length;
    }
    if (at < text.length) node.appendChild(document.createTextNode(text.slice(at)));
    return node;
  }

  /* ONE RULE BETWEEN EXCHANGES. Four answers deep, the panel was a single column of text
     where a reader had to work out from the wording where one answer stopped and the next
     question began — and plain mode made that worse, because the answers are now long
     enough to fill the panel on their own. Drawn before the question that starts a new
     exchange, never above the first, so it separates rather than decorates. */
  function separate() {
    if (log.querySelector(".ask-q")) log.appendChild(el("hr", "ask-sep"));
  }


  function rich(text, inline) {
    var frag = document.createDocumentFragment();
    var paths = (inline || []).slice().sort(function (a, b) { return b.length - a.length; });
    var lines = String(text == null ? "" : text).split("\n");
    var para = [], list = null, listTag = "";

    function flushPara() {
      if (!para.length) return;
      var s = para.join("\n").trim();
      para = [];
      if (s) frag.appendChild(inlineInto(el("p", "ask-a"), s, paths));
    }
    function flushList() {
      if (list) frag.appendChild(list);
      list = null; listTag = "";
    }
    lines.forEach(function (line) {
      var b = BULLET.exec(line), n = !b && NUMBER.exec(line), h = HEADING.exec(line);
      if (b || n) {
        var tag = b ? "ul" : "ol";
        flushPara();
        if (listTag !== tag) { flushList(); list = el(tag, "ask-list"); listTag = tag; }
        list.appendChild(inlineInto(el("li"), (b || n)[1], paths));
        return;
      }
      flushList();
      if (h) { flushPara(); frag.appendChild(inlineInto(el("p", "ask-h"), h[1], paths)); return; }
      if (!line.trim()) { flushPara(); return; }
      para.push(line);
    });
    flushList();
    flushPara();
    return frag;
  }

  function render(answer, links, kind, inline, source) {
    var wrap = el("div", "ask-body");
    /* A PARSER IN THE CRITICAL PATH NEEDS A WAY TO FAIL SMALL. If anything in the markdown
       pass throws — a pathological regex, an odd Unicode case — the reader must still get
       the words. Plain text is a worse rendering, not a lost answer. */
    try {
      wrap.appendChild(rich(answer, inline));
      wrap.appendChild(document.createComment(""));
    } catch (err) {
      if (window.console && console.error) console.error("[assistant] render:", err);
      while (wrap.firstChild) wrap.removeChild(wrap.firstChild);
      wrap.appendChild(el("p", "ask-a", String(answer == null ? "" : answer)));
    }
    /* The blocks come back as siblings, not wrapped in one <p>: a list inside a paragraph
       is invalid HTML and the browser silently reparents it, which is how "why is there a
       gap above every bullet" usually starts. */
    if (links && links.length) {
      var box = el("div", "ask-links");
      links.forEach(function (l) {
        var a = el("a", null, l.label ? l.label + " →" : l.url + " →");
        a.href = l.url;
        /* Close on the way out. The flag matters more than the visual: the open state is
           remembered across pages, so without this the panel reopened on arrival and sat
           on top of the very section it had just sent the reader to. */
        a.addEventListener("click", function () { setOpen(false); });
        box.appendChild(a);
      });
      wrap.appendChild(box);
    }
    /* Only a question that needs the author's judgement gets this label. "refer" also
       covers the usage limit, off-topic questions and a server that cannot answer, and
       "for the author" under any of those read as an internal tag. */
    if (kind === "refer" && source === "judgement")
      wrap.appendChild(el("p", "ask-kind", "a question for the author"));
    log.appendChild(wrap);
    log.scrollTop = log.scrollHeight;
  }

  /* Replay what this tab has already been told, so a reader who followed a link can still
     find it. Rendered through the same render() as a live answer, so a restored exchange
     cannot drift in appearance from a fresh one. */
  function restoreThread() {
    if (!thread.length) return;
    if (hint && hint.parentNode) hint.remove();
    log.appendChild(el("p", "ask-kind", "earlier in this visit"));
    thread.forEach(function (t) {
      separate();
      log.appendChild(el("p", "ask-q", t.q));
      render(t.a, t.links, t.kind, t.inline, t.source);
      turns.push({ role: "user", text: t.q });
      turns.push({ role: "model", text: t.a });
    });
    log.scrollTop = log.scrollHeight;
  }

  /* THE HANDLER CANNOT BE ALLOWED TO THROW. Everything a reader does with this widget goes
     through this one listener, so an exception anywhere inside it leaves the field disabled,
     the dots spinning and no answer coming — a dead panel with no explanation, which is
     indistinguishable from a broken site. The catch re-opens the field, says so once, and
     puts the real error on the console where it can be read. */
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    try {
      onAsk();
    } catch (err) {
      if (window.console && console.error) console.error("[assistant] ask failed:", err);
      input.disabled = send.disabled = false;
      var p = el("p", "ask-a", "Something went wrong in this panel, not with your question. "
        + "Reloading the page usually fixes it.");
      log.appendChild(p);
    }
  });

  function onAsk() {
    var q = input.value.trim();
    if (!q) return;
    separate();
    log.appendChild(el("p", "ask-q", q));
    input.value = "";
    input.disabled = send.disabled = true;
    /* "looking…" was a static line, and a widget that takes seven seconds to answer
       needs to look alive while it does. The dots run instead: the word is set once and
       three spans fade in sequence, which costs three elements and no timer. */
    var thinking = el("p", "ask-kind ask-think");
    thinking.innerHTML = "thinking<i>.</i><i>.</i><i>.</i>";
    log.appendChild(thinking);
    log.scrollTop = log.scrollHeight;

    /* The browser keeps the thread, not the server: nothing to secure, nothing to expire,
       and closing the tab really is the end of it. Four exchanges is enough for "and the
       technical one?" to make sense and short enough not to bloat every request. */
    turns.push({ role: "user", text: q });
    /* ── streaming ──────────────────────────────────────────────────────────────────
       The answer arrives as it is written. Measured on the live endpoint: the first
       words land at 2.6s where the whole answer took 7.3s, so the reader spends four
       fewer seconds looking at three dots.

       WHY fetch AND NOT EventSource: EventSource is GET-only, and the question, the
       thread and the page path travel in a body — a 500-character question in a URL
       would end up in a request line, and this endpoint deliberately logs none.

       WHY THE FINAL EVENT CARRIES THE TEXT AGAIN: what streamed is prose the server has
       not finished vetting. The link whitelist runs when the links arrive, which is
       after the prose by design, and the empty-answer guard can still rewrite the whole
       thing. So the `done` event's text replaces what was drawn. They are normally
       identical; when they are not, the vetted one wins.

       AND IT FALLS BACK. No ReadableStream, a proxy that buffers, a connection that
       drops mid-answer: any of those and it re-asks the plain endpoint, which is
       unchanged and still correct. A reader should never lose an answer to an
       optimisation. */
    var body = JSON.stringify({ q: q, history: turns.slice(-8),
                                path: location.pathname, view: pageView() });

    function finish(d, drawn) {
      thinking.remove();
      /* A CLOSED ANSWER IS NOT AN ANSWER. Rendering it into the log put the same sentence
         in two places at once — once scrolling, once pinned — and left a "reply" in the
         thread that would be restored on the next page as though it had been one. The
         pinned notice below the log is the whole response now. */
      if (d.closed) {
        if (drawn) drawn.remove();
        showMeter(d);
        log.scrollTop = log.scrollHeight;
        return;
      }
      var a = d.answer || (d.detail
        ? "Something went wrong on our side, not yours. "
          + "Clearing the conversation usually fixes it."
        : "No answer came back \u2014 try asking again.");
      turns.push({ role: "model", text: a.slice(0, 600) });
      if (drawn) drawn.remove();
      render(a, d.links, d.kind, d.inline, d.source);
      thread.push({ q: q, a: a, links: d.links || [], kind: d.kind,
                    inline: d.inline || [], source: d.source });
      saveThread(thread);
      showClear();
      showMeter(d);
    }

    /* ONE RETRY, BECAUSE THE ONLY THING THAT REGULARLY BREAKS THIS IS A DEPLOY.
       Restarting the assistant takes about a second — measured on the box: systemd
       "Stopping" at 05:21:24, "Application startup complete" at 05:21:25 — and nginx has
       no retry configured on that location, so a question asked inside that second comes
       back 502. The stream path already falls back to this one, but both attempts happen
       within the same second, so the fallback rides out nothing.

       A single retry after a pause covers the whole window. Deliberately narrow: only a
       network error or a 502/503/504, never a 4xx, and never more than once. A reader who
       is genuinely offline should be told so, not left watching a spinner while the widget
       tries again on their behalf. */
    function askOnce() {
      return fetch(ENDPOINT, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: body
      }).then(function (r) {
        if (r.status === 502 || r.status === 503 || r.status === 504) {
          throw new Error("backend restarting");
        }
        return r.json();
      });
    }

    function plain() {
      return askOnce().catch(function () {
        return new Promise(function (ok) { setTimeout(ok, 1500); }).then(askOnce);
      }).then(function (d) { finish(d); });
    }

    function streamed() {
      if (!window.ReadableStream || !window.TextDecoder) return plain();
      /* Declared out here so the .catch below can remove exactly what the stream drew. */
      var live = null;
      return fetch(STREAM, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: body
      }).then(function (r) {
        if (!r.ok || !r.body) throw new Error("no stream");
        var reader = r.body.getReader();
        var dec = new TextDecoder();
        var buf = "";
        var done = null;

        function pump() {
          return reader.read().then(function (res) {
            buf += dec.decode(res.value || new Uint8Array(), { stream: !res.done });
            /* Events are separated by a blank line. Anything after the last one is a
               partial event and stays in the buffer. */
            var parts = buf.split("\n\n");
            buf = parts.pop();
            parts.forEach(function (chunk) {
              var ev = /^event:\s*(\w+)/m.exec(chunk);
              var dt = /^data:\s*(.*)$/m.exec(chunk);
              if (!ev || !dt) return;
              var data;
              try { data = JSON.parse(dt[1]); } catch (e) { return; }
              if (ev[1] === "delta" && data.text) {
                if (!live) {
                  thinking.remove();
                  live = el("p", "ask-a");
                  log.appendChild(live);
                }
                live.textContent += data.text;
                log.scrollTop = log.scrollHeight;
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
        /* Anything at all went wrong. Clear whatever was drawn and ask again plainly,
           because half an answer is worse than a slow one. */
        /* REMOVE WHAT THIS ATTEMPT DREW, not whatever .ask-a the selector finds first.
           `.ask-a:last-child` matched the last paragraph of any earlier answer too — and
           now that one answer can be several paragraphs inside .ask-body, it matched them
           far more often. A retry could delete a paragraph of the previous answer. */
        if (live && live.parentNode) live.remove();
        return plain();
      });
    }

    /* Whichever path ran, the field comes back. A `finally` in promise form: this must
       happen after a success, after a fallback, and after both failing. */
    streamed().then(function () {
      input.disabled = send.disabled = false;
      input.focus();
    }, function () {
      thinking.remove();
      render("I could not reach the assistant. Every page is still where it was — the "
           + "full list is on the work page.",
           [{ url: "/work/", label: "Every question, and what came back" }], "error");
      input.disabled = send.disabled = false;
      input.focus();
    });
  }
})();
