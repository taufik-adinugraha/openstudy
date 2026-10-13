// A small TeX-to-MathML converter, for the formulas on the technical pages.
//
// Formulas are written the way a mathematician types them (\frac{a}{b}, x_i^2, \sum_{i=1}^{n})
// and turned into MathML when the site is built, so the browser typesets them itself: no
// script, no font download, and a screen reader can read them. It covers the subset those
// pages use, and throws on anything it does not know rather than printing it wrong.
//
//   tex(String.raw`p_d = \frac{e^{s_d}}{\sum_{k=0}^{9} e^{s_k}}`)  ->  '<math display="block">…</math>'

const LETTER = { alpha: "α", beta: "β", gamma: "γ", delta: "δ", epsilon: "ϵ", varepsilon: "ε", eta: "η", theta: "θ", lambda: "λ", mu: "μ",
  sigma: "σ", phi: "ϕ", varphi: "φ", partial: "∂", ell: "ℓ", infty: "∞", Delta: "Δ" };
const OP = { cdot: "·", times: "×", leftarrow: "←", rightarrow: "→", le: "≤", ge: "≥", ne: "≠", approx: "≈", sim: "∼", in: "∈",
  dots: "…", ldots: "…", cdots: "⋯", pm: "±", lfloor: "⌊", rfloor: "⌋", "{": "{", "}": "}", mid: "|", colon: ":", bmod: "mod" };
const BIG = { sum: "∑", prod: "∏" };
const NAMED = ["max", "min", "exp", "log", "tanh", "mod", "argmax"];
const SPACE = { ",": "0.17em", ";": "0.28em", " ": "0.28em", quad: "1em", qquad: "2em", "!": "-0.17em" };
const ACCENT = { bar: "¯", hat: "^", tilde: "~" };
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

function tokens(src) {
  const out = []; let i = 0;
  while (i < src.length) {
    const c = src[i];
    if (/\s/.test(c)) { i++; continue; }
    if (c === "\\") {
      const m = /^\\([a-zA-Z]+|.)/.exec(src.slice(i)); const name = m[1]; i += m[0].length;
      if (name === "text" || name === "mathrm") {                       // the braces' contents, verbatim
        while (src[i] === " ") i++;
        if (src[i] !== "{") throw new Error(`mathml: \\${name} needs braces`);
        let depth = 1, j = i + 1; while (j < src.length && depth) { if (src[j] === "{") depth++; else if (src[j] === "}") depth--; j++; }
        out.push({ t: name, v: src.slice(i + 1, j - 1) }); i = j; continue;
      }
      out.push({ t: "cmd", v: name }); continue;
    }
    const num = /^\d+(\.\d+)?/.exec(src.slice(i));
    if (num) { out.push({ t: "num", v: num[0] }); i += num[0].length; continue; }
    if (/[a-zA-Z]/.test(c)) { out.push({ t: "id", v: c }); i++; continue; }
    out.push({ t: "sym", v: c }); i++;
  }
  return out;
}

export function tex(src, { display = true } = {}) {
  const T = tokens(src); let k = 0;
  const peek = () => T[k], is = (v) => T[k] && T[k].t === "sym" && T[k].v === v;
  function row(stop) {                                   // until a closing brace, a \right, or the end
    const parts = [];
    while (k < T.length && !(stop === "}" && is("}")) && !(stop === "right" && peek().t === "cmd" && peek().v === "right")) parts.push(scripted());
    return parts.length === 1 ? parts[0] : `<mrow>${parts.join("")}</mrow>`;
  }
  function group() {                                     // one argument: {…} or a single atom
    if (is("{")) { k++; const r = row("}"); if (!is("}")) throw new Error(`mathml: unclosed brace in ${src}`); k++; return r; }
    return atom();
  }
  function atom() {
    const tk = T[k++]; if (!tk) throw new Error(`mathml: formula ends early: ${src}`);
    if (tk.t === "num") return `<mn>${tk.v}</mn>`;
    if (tk.t === "id") return `<mi>${tk.v}</mi>`;
    if (tk.t === "text") return `<mtext>${esc(tk.v).replace(/^ +| +$/g, (m) => "\u00a0".repeat(m.length))}</mtext>`;   // a space at either end must survive
    if (tk.t === "mathrm") return `<mi mathvariant="normal">${esc(tk.v)}</mi>`;
    if (tk.t === "sym") {
      if (tk.v === "{") { k--; return group(); }
      if (tk.v === "'") return `<mo>′</mo>`;
      if (tk.v === "-") return `<mo>−</mo>`;
      if ("()[]|".includes(tk.v)) return `<mo stretchy="false">${tk.v}</mo>`;     // only \left and \right grow with their contents
      if ("+=,<>/!:;.".includes(tk.v)) return `<mo>${esc(tk.v)}</mo>`;
      throw new Error(`mathml: unexpected "${tk.v}" in ${src}`);
    }
    const c = tk.v;
    if (c === "frac") { const a = group(), b = group(); return `<mfrac>${a}${b}</mfrac>`; }
    if (c === "sqrt") return `<msqrt>${group()}</msqrt>`;
    if (c in ACCENT) return `<mover accent="true">${group()}<mo>${ACCENT[c]}</mo></mover>`;
    if (c === "left" || c === "right") {
      const d = T[k++]; const ch = d.t === "cmd" ? OP[d.v] : d.v;
      if (c === "right") throw new Error(`mathml: \\right without \\left in ${src}`);
      const inner = row("right"); k++;                    // the \right itself
      const e = T[k++]; const close = e.t === "cmd" ? OP[e.v] : e.v;
      return `<mrow><mo fence="true" stretchy="true">${esc(ch)}</mo>${inner}<mo fence="true" stretchy="true">${esc(close)}</mo></mrow>`;
    }
    if (c in LETTER) return `<mi>${LETTER[c]}</mi>`;
    if (c in OP) return `<mo>${OP[c]}</mo>`;
    if (c in BIG) return `<mo largeop="true">${BIG[c]}</mo>`;
    if (NAMED.includes(c)) return `<mi mathvariant="normal">${c}</mi>`;
    if (c in SPACE) return `<mspace width="${SPACE[c]}"/>`;
    throw new Error(`mathml: unknown command \\${c} in ${src}`);
  }
  function scripted() {
    const start = k, base = atom();
    const big = T[start].t === "cmd" && (T[start].v in BIG || ["max", "min", "argmax"].includes(T[start].v));
    let sub = null, sup = null;
    for (;;) {
      if (is("_") && sub === null) { k++; sub = group(); }
      else if (is("^") && sup === null) { k++; sup = group(); }
      else if (is("'") && sup === null) { k++; sup = `<mo>′</mo>`; }
      else break;
    }
    if (sub === null && sup === null) return base;
    if (big && display) return sub !== null && sup !== null ? `<munderover>${base}${sub}${sup}</munderover>` : sub !== null ? `<munder>${base}${sub}</munder>` : `<mover>${base}${sup}</mover>`;
    return sub !== null && sup !== null ? `<msubsup>${base}${sub}${sup}</msubsup>` : sub !== null ? `<msub>${base}${sub}</msub>` : `<msup>${base}${sup}</msup>`;
  }
  const body = row(null);
  if (k < T.length) throw new Error(`mathml: could not read all of ${src}`);
  return `<math${display ? ' display="block"' : ""}>${body}</math>`;
}
