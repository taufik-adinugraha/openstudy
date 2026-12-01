// The tools of "Explore the data" on the trade page. Each tool reads its part of the JSON written into the page
// (#xd-data), or fetches a larger record the first time it is needed (public/data/explorer.json: BPS's exports and
// imports by HS chapter and partner; public/data/space_2024.json: the product space). Charts carry class "chart" and
// `data-tip` marks, so the page's one tooltip serves them on hover and on the arrow keys. Text is always set with
// textContent. Nothing here computes a result: sums, shares and value per tonne of what the records hold.
import { data, h, s, r1, f, int, pct, lin, ticks, niceMax, chips, frame, svg, table, say } from "./explore-dom.js";

const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const CLS = ["k-1", "k-2", "k-3", "k-4", "k-5", "k-mute", "k-1"];
const bn = (usd, d = 1) => `US$${f(usd / 1e9, d)} billion`;
const cap = (t) => (t ? t[0].toUpperCase() + t.slice(1) : t);

// horizontal bars with the value at each bar's tip: rows [{label, v, lab, tip, cls}]
function hbars(W, narrow, rows, aria, fmt = (v) => f(v, 1)) {
  const lw = narrow ? 128 : 220, rh = 30, m = { t: 8, r: narrow ? 70 : 96, b: 24, l: lw }, H = m.t + m.b + rows.length * rh;
  const max = niceMax(Math.max(1e-9, ...rows.map((r) => r.v)), 4), x = lin(0, max, m.l, W - m.r);
  const g = svg(W, H, "hbars", aria);
  for (const t of ticks(0, max, narrow ? 3 : 4)) {
    g.append(s("line", { class: `grid${t === 0 ? " zero" : ""}`, x1: r1(x(t)), x2: r1(x(t)), y1: m.t - 4, y2: H - m.b + 4 }), s("text", { class: "tick", x: r1(x(t)), y: H - 8, "text-anchor": "middle" }, fmt(t)));
  }
  rows.forEach((r, i) => {
    const yy = m.t + i * rh + rh / 2, w = Math.max(1, x(r.v) - x(0));
    const lab = r.label.length > (narrow ? 19 : 34) ? `${r.label.slice(0, narrow ? 18 : 33)}…` : r.label;
    g.append(s("text", { class: "row-label", x: lw - 8, y: r1(yy + 4), "text-anchor": "end" }, lab),
      s("rect", { class: `bar ${r.cls ?? "k-1"}`, x: r1(x(0)), y: r1(yy - 7), width: r1(w), height: 14, rx: 3 }),
      s("text", { class: "val", x: r1(x(r.v) + 6), y: r1(yy + 4) }, r.lab ?? fmt(r.v)),
      s("rect", { class: "hit", x: 0, y: r1(yy - rh / 2), width: W, height: rh, "data-tip": r.tip ?? `${r.label}\n${fmt(r.v)}` }));
  });
  return g;
}
// lines over evenly spaced steps: o = {labels, series: [{cls, name, ys}], yfmt, every, tipHead}
function lines(W, narrow, o, aria) {
  if (!o) return svg(W, 10, "lines", aria);
  const H = narrow ? 250 : 300, m = { t: 16, r: 14, b: 28, l: narrow ? 44 : 54 };
  const all = o.series.flatMap((q) => q.ys.filter((v) => v != null && isFinite(v)));
  const max = niceMax(Math.max(1e-9, ...all), 4), n = o.labels.length;
  const x = (i) => m.l + ((W - m.l - m.r) * i) / Math.max(1, n - 1), y = lin(0, max, H - m.b, m.t);
  const g = svg(W, H, "lines", aria);
  for (const t of ticks(0, max, 4)) g.append(s("line", { class: `grid${t === 0 ? " zero" : ""}`, x1: m.l, x2: W - m.r, y1: r1(y(t)), y2: r1(y(t)) }), s("text", { class: "tick", x: m.l - 6, y: r1(y(t)) + 4, "text-anchor": "end" }, o.yfmt(t)));
  const every = Math.max(1, Math.ceil(n / (narrow ? 5 : 9)));
  o.labels.forEach((lab, i) => { if (i % every === 0) g.append(s("text", { class: "tick", x: r1(x(i)), y: H - 8, "text-anchor": "middle" }, lab)); });
  for (const q of o.series) {
    let d = "", pen = false;
    q.ys.forEach((v, i) => { if (v == null || !isFinite(v)) { pen = false; return; } d += `${pen ? "L" : "M"}${r1(x(i))} ${r1(y(v))}`; pen = true; });
    g.append(s("path", { class: `ln ${q.cls}`, d }));
  }
  o.labels.forEach((lab, i) => {
    const a = i ? (x(i - 1) + x(i)) / 2 : m.l, b = i < n - 1 ? (x(i) + x(i + 1)) / 2 : W - m.r;
    const tip = `${o.tipLabels?.[i] ?? lab}\n${o.series.map((q) => `${q.name}: ${q.ys[i] == null || !isFinite(q.ys[i]) ? "no record" : o.yfmt(q.ys[i])}`).join("\n")}`;
    g.append(s("rect", { class: "hit", x: r1(a), y: m.t, width: r1(Math.max(1, b - a)), height: H - m.b - m.t, "data-tip": tip }));
  });
  return g;
}

// ── 1. any product group, any partner ───────────────────────────────────────────────────────────────────────────
function initProducts(el) {
  const D = data();
  const lead = el.querySelector("[data-lead]"), sel = el.querySelector("[data-sel]"), selLabel = el.querySelector("[data-sel-label]"), yearBox = el.querySelector("[data-year]");
  fetch(`${D.base}/data/explorer.json`).then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json(); }).then((E) => {
    const st = { flow: "X", year: String(E.years[E.years.length - 1]), by: "ch", key: null };
    for (const y of E.years) yearBox.append(h("button", { type: "button", "data-v": String(y), "aria-pressed": String(y) === st.year ? "true" : "false", text: String(y) }));
    const options = () => {
      const rec = E[st.flow][st.year];
      const items = st.by === "ch" ? Object.entries(rec.ch).map(([c, [v]]) => ({ k: c, say: `${cap(E.chapters[c])} (chapter ${c})`, v })) : Object.entries(rec.pt).map(([p, [v]]) => ({ k: p, say: E.partners[p], v }));
      items.sort((a, b) => b.v - a.v);
      const keep = items.some((i) => i.k === st.key) ? st.key : items[0].k;
      sel.replaceChildren(...items.map((i) => h("option", { value: i.k, text: i.say, selected: i.k === keep })));
      st.key = keep; sel.value = keep;
      selLabel.textContent = st.by === "ch" ? "Product group, largest first" : "Country, largest first";
    };
    let rows = [], aria = "";
    const paint = frame(el.querySelector("[data-chart]"), (W, narrow) => hbars(W, narrow, rows, aria, (v) => f(v, 0)));
    const update = () => {
      const rec = E[st.flow][st.year], verb = st.flow === "X" ? "sold" : "bought", prep = st.flow === "X" ? "to" : "from";
      const [tot, list] = st.by === "ch" ? rec.ch[st.key] : rec.pt[st.key];
      const name = st.by === "ch" ? E.chapters[st.key].toLowerCase() : E.partners[st.key];
      rows = list.map(([k, v]) => ({ label: st.by === "ch" ? E.partners[k] : cap(E.chapters[k]), v: v / 1e9, cls: st.flow === "X" ? "k-2" : "k-1", lab: `${f(v / 1e9, 1)} · ${pct((100 * v) / tot, 0)}`,
        tip: `${st.by === "ch" ? E.partners[k] : `${cap(E.chapters[k])} (chapter ${k})`}\n${bn(v, 2)}\n${pct((100 * v) / tot, 1)} of the ${st.by === "ch" ? "product group" : "country's total"}` }));
      aria = st.by === "ch" ? `The largest partners for ${name}, ${st.year}, US$ billion.` : `The largest product groups Indonesia ${verb} ${prep} ${name}, ${st.year}, US$ billion.`;
      say(lead, st.by === "ch"
        ? [`In ${st.year} Indonesia ${verb} `, [bn(tot, tot >= 1e10 ? 1 : 2)], ` of ${name}: `, [pct((100 * tot) / rec.total, 1)], ` of all it ${verb}. The largest ${st.flow === "X" ? "buyers" : "suppliers"}, in US$ billion and as a share of the group:`]
        : [`In ${st.year} Indonesia ${verb} `, [bn(tot, tot >= 1e10 ? 1 : 2)], ` of goods ${prep} ${name}: `, [pct((100 * tot) / rec.total, 1)], ` of all it ${verb}. The largest product groups:`]);
      table(el.querySelector("[data-table]"), `${st.by === "ch" ? cap(name) : name}, ${st.year}, ${verb}`, [st.by === "ch" ? "Country" : "Product group", "US$ million", "Share"], rows.map((r, i) => [r.label, int(list[i][1] / 1e6), pct((100 * list[i][1]) / tot, 1)]));
      paint();
    };
    chips(el.querySelector("[data-flow]"), (v) => { st.flow = v; options(); update(); });
    chips(yearBox, (v) => { st.year = v; options(); update(); });
    chips(el.querySelector("[data-by]"), (v) => { st.by = v; st.key = null; options(); update(); });
    sel.addEventListener("change", () => { st.key = sel.value; update(); });
    options(); update();
  }).catch(() => { lead.textContent = "BPS's records could not be loaded."; });
}

// ── 2. partners over the years ──────────────────────────────────────────────────────────────────────────────────
function initPartners(el) {
  const D = data().flows, lead = el.querySelector("[data-lead]");
  const st = { groups: D.groups.slice(0, 3).map((g) => g.k), flow: "exports", measure: "share" };
  let o = null, aria = "";
  const paint = frame(el.querySelector("[data-chart]"), (W, narrow) => lines(W, narrow, o, aria));
  const update = () => {
    const rec = D[st.flow], years = Object.keys(rec).map(Number).sort((a, b) => a - b), verb = st.flow === "exports" ? "sold" : "bought";
    const val = (y, k) => (st.measure === "share" ? (100 * rec[y].parts[k]) / rec[y].total : rec[y].parts[k] / 1e3);
    o = { labels: years.map(String), yfmt: (v) => (st.measure === "share" ? `${f(v, 0)}%` : f(v, 0)),
      series: D.groups.map((g, i) => ({ g, i })).filter(({ g }) => st.groups.includes(g.k)).map(({ g, i }) => ({ cls: CLS[i], name: g.say, ys: years.map((y) => val(y, g.k)) })) };
    o.yfmtTip = o.yfmt;
    const yfmtFull = (v) => (st.measure === "share" ? pct(v, 1) : `US$${f(v, 1)} billion`);
    o.yfmt2 = yfmtFull;
    const first = years[0], last = years[years.length - 1], lead1 = o.series[0];
    aria = `What Indonesia ${verb}, by partner, ${first} to ${last}, ${st.measure === "share" ? "as a share of the total" : "in US$ billion"}.`;
    say(lead, lead1 ? [`${lead1.name}: `, [yfmtFull(lead1.ys[0])], ` of what Indonesia ${verb} in ${first}, `, [yfmtFull(lead1.ys[lead1.ys.length - 1])], ` in ${last}.`] : ["Choose a partner."]);
    const full = { ...o, yfmt: o.yfmt };
    o = full;
    table(el.querySelector("[data-table]"), `What Indonesia ${verb}, by partner (${st.measure === "share" ? "% of the total" : "US$ billion"})`, ["Year", ...o.series.map((q) => q.name)], years.map((y, i) => [String(y), ...o.series.map((q) => f(q.ys[i], 1))]));
    paint();
  };
  chips(el.querySelector("[data-groups]"), (v) => { st.groups = v; update(); }, { single: false });
  chips(el.querySelector("[data-flow]"), (v) => { st.flow = v; update(); });
  chips(el.querySelector("[data-measure]"), (v) => { st.measure = v; update(); });
  update();
}

// ── 3. the nickel chain, month by month ─────────────────────────────────────────────────────────────────────────
function initChain(el) {
  const D = data().chain, lead = el.querySelector("[data-lead]");
  const st = { groups: D.groups.slice(0, 3).map((g) => g.k), measure: "usd" };
  const labels = D.months.map((m) => (m.slice(5) === "01" ? m.slice(0, 4) : MON[+m.slice(5) - 1])), tipLabels = D.months.map((m) => `${MON[+m.slice(5) - 1]} ${m.slice(0, 4)}`);
  const val = (k, i) => { const u = D.monthly[k].usd[i], kg = D.monthly[k].kg[i]; return st.measure === "usd" ? u / 1e6 : st.measure === "kg" ? kg / 1e6 : kg > 0 ? u / (kg / 1e3) : null; };
  const UNIT = { usd: "US$ million", kg: "thousand tonnes", unit: "US$ per tonne" };
  let o = null, aria = "";
  const paint = frame(el.querySelector("[data-chart]"), (W, narrow) => lines(W, narrow, o, aria));
  const update = () => {
    o = { labels, tipLabels, yfmt: (v) => int(v), series: D.groups.map((g, i) => ({ g, i })).filter(({ g }) => st.groups.includes(g.k)).map(({ g, i }) => ({ cls: CLS[i], name: g.say, ys: D.months.map((_, j) => val(g.k, j)) })) };
    aria = `Exports of the nickel chain by product and month, ${UNIT[st.measure]}.`;
    const q = o.series[0], n = D.months.length;
    say(lead, q ? [`${q.name}: `, [`${int(q.ys[0])} ${UNIT[st.measure]}`], ` in ${tipLabels[0]}, `, [`${int(q.ys[n - 1])}`], ` in ${tipLabels[n - 1]}.`] : ["Choose a product."]);
    table(el.querySelector("[data-table]"), `The nickel chain's exports by month (${UNIT[st.measure]})`, ["Month", ...o.series.map((x) => x.name)], D.months.map((m, j) => [tipLabels[j], ...o.series.map((x) => (x.ys[j] == null ? "—" : int(x.ys[j])))]));
    paint();
  };
  chips(el.querySelector("[data-groups]"), (v) => { st.groups = v; update(); }, { single: false });
  chips(el.querySelector("[data-measure]"), (v) => { st.measure = v; update(); });
  update();
}

// ── 4. the fuel bill, year by year ──────────────────────────────────────────────────────────────────────────────
function initBill(el) {
  const B = data().bill, lead = el.querySelector("[data-lead]"), range = el.querySelector("[data-year]");
  let rows = [], aria = "";
  const max = Math.max(...B.flatMap((r) => [Math.abs(r.P), Math.abs(r.V), Math.abs(r.change)])) / 1e3;
  const paint = frame(el.querySelector("[data-chart]"), (W, narrow) => {
    const lw = narrow ? 110 : 170, rh = 34, m = { t: 8, r: 60, b: 24, l: lw }, H = m.t + m.b + rows.length * rh;
    const top = niceMax(max, 4), x = lin(-top, top, m.l, W - m.r), g = svg(W, H, "hbars", aria);
    for (const t of ticks(-top, top, narrow ? 4 : 6)) g.append(s("line", { class: `grid${t === 0 ? " zero" : ""}`, x1: r1(x(t)), x2: r1(x(t)), y1: m.t - 4, y2: H - m.b + 4 }), s("text", { class: "tick", x: r1(x(t)), y: H - 8, "text-anchor": "middle" }, f(t, 0)));
    rows.forEach((r, i) => {
      const yy = m.t + i * rh + rh / 2, a = Math.min(x(0), x(r.v)), w = Math.max(1, Math.abs(x(r.v) - x(0)));
      g.append(s("text", { class: "row-label", x: lw - 8, y: r1(yy + 4), "text-anchor": "end" }, r.label), s("rect", { class: `bar ${r.cls}`, x: r1(a), y: r1(yy - 8), width: r1(w), height: 16, rx: 3 }),
        s("text", { class: "val", x: r1(r.v >= 0 ? x(r.v) + 6 : x(r.v) - 6), y: r1(yy + 4), "text-anchor": r.v >= 0 ? "start" : "end" }, f(r.v, 1)),
        s("rect", { class: "hit", x: 0, y: r1(yy - rh / 2), width: W, height: rh, "data-tip": `${r.label}\nUS$${f(r.v, 2)} billion` }));
    });
    return g;
  });
  const update = () => {
    const r = B.find((q) => q.year === +range.value) ?? B[B.length - 1];
    rows = [{ label: "From prices", v: r.P / 1e3, cls: "k-2" }, { label: "From volumes", v: r.V / 1e3, cls: "k-1" }, { label: "Remainder", v: r.remainder / 1e3, cls: "k-mute" }, { label: "The whole change", v: r.change / 1e3, cls: "k-3" }];
    aria = `The change in the oil import bill in ${r.year}, split into prices and volumes, US$ billion.`;
    const led = Math.abs(r.P) > Math.abs(r.V) ? "prices" : "volumes";
    say(lead, [`In ${r.year} the bill for imported crude oil and oil products ${r.change >= 0 ? "rose" : "fell"} by `, [`US$${f(Math.abs(r.change) / 1e3, 1)} billion`], `. ${cap(led)} moved it more: `, [`${f(r.P / 1e3, 1)}`], " from prices and ", [`${f(r.V / 1e3, 1)}`], " from volumes, in US$ billion."]);
    paint();
  };
  range.addEventListener("input", update);
  update();
}

// ── 5. look up a product ────────────────────────────────────────────────────────────────────────────────────────
function initLookup(el) {
  const D = data(), q = el.querySelector("[data-q]"), hits = el.querySelector("[data-hits]"), lead = el.querySelector("[data-lead]");
  let S = null, loading = null;
  const load = () => (loading ??= fetch(`${D.base}/data/space_2024.json`).then((r) => r.json()).then((j) => { S = j; S.sorted = [...j.nodes].sort((a, b) => a.p - b.p); }));
  const run = () => {
    const t = q.value.trim().toLowerCase();
    if (!S || t.length < 2) { hits.replaceChildren(); lead.textContent = t.length ? "Type at least two letters." : ""; return; }
    const found = S.nodes.filter((n) => n.n.toLowerCase().includes(t) || n.id.startsWith(t) || (S.chapters[n.c] ?? "").toLowerCase().includes(t)).sort((a, b) => b.t - a.t);
    lead.textContent = found.length ? `${found.length} product ${found.length === 1 ? "heading matches" : "headings match"}; the most traded come first.` : "No product heading matches.";
    hits.replaceChildren(...found.slice(0, 10).map((n) => {
      const rank = S.sorted.indexOf(n) + 1, above = Math.round((100 * (rank - 1)) / S.sorted.length);
      return h("li", {}, [h("b", { text: n.n }), ` (heading ${n.id}; ${S.chapters[n.c] ?? `chapter ${n.c}`}). `,
        h("span", { class: "lit", text: n.l ? "Indonesia exports it competitively. " : "Indonesia does not export it competitively. " }),
        `Complexity score ${f(n.p, 2)}, higher than ${above}% of products. World trade in ${S.year}: US$${f(n.t / 1e3, 1)} billion.`]);
    }));
  };
  q.addEventListener("focus", () => load().then(run), { once: true });
  q.addEventListener("input", () => load().then(run));
}

// ── 6. a claim and its record ───────────────────────────────────────────────────────────────────────────────────
function initClaims(el) {
  if (!el) return;
  const C = data().claims, sel = el.querySelector("[data-sel]"), lead = el.querySelector("[data-lead]");
  let rows = [], aria = "";
  const paint = frame(el.querySelector("[data-chart]"), (W, narrow) => hbars(W, narrow, rows, aria, (v) => f(v, 1)));
  const update = () => {
    const c = C.find((x) => x.id === sel.value) ?? C[0];
    const fig = c.floor ? null : c.usd;   // a floor is not one figure: no bar is drawn for it
    rows = [...(fig != null ? [{ label: "The claim's figure", v: fig / 1e9, cls: "k-mute", lab: f(fig / 1e9, 1) }] : []), ...c.counts.filter((k) => k.value_usd != null).map((k) => ({ label: cap(k.name), v: k.value_usd / 1e9, cls: "k-1", lab: f(k.value_usd / 1e9, 1), tip: `${cap(k.name)}${k.year ? `, ${k.year}` : ""}\n${bn(k.value_usd, 2)}` }))];
    aria = `The claim's figure beside the record's counts, US$ billion.`;
    say(lead, [`${c.who}${c.role ? `, ${c.role}` : ""}, ${c.date}: «${c.quote}» `, c.floor ? `The claim gives a floor, ${c.said}, not one figure. ` : "", c.outcome === "matches the records" ? ["Matches the records. "] : "", c.reason ?? c.matched ?? ""]);
    paint();
  };
  sel.addEventListener("change", update);
  update();
}

const root = document.getElementById("xd");
if (root) {
  for (const [k, init] of [["products", initProducts], ["partners", initPartners], ["chain", initChain], ["bill", initBill], ["lookup", initLookup], ["claims", initClaims]]) {
    try { const el = root.querySelector(`[data-tool="${k}"]`); if (el) init(el); } catch (e) { console.error(`explore: ${k}`, e); }
  }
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
