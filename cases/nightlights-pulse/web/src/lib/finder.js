// The regency card of the dark-sky finder, as an HTML string: built once at build time for the card the page opens on,
// and again in the browser for any regency the reader picks, so both read the same way. Every figure comes from
// public/data/revamp_regencies.json (pipeline/revamp_web.py) or revamp.json's levels; nothing here computes a result
// except the mean dates of the next new moons, which are astronomy, not the study's.
const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"];
const n0 = (v) => Math.round(v).toLocaleString("en-US");
const p0 = (v) => `${Math.round(v * 100)}%`;

let pending = null;
export function loadRegencies(base) {
  pending ??= fetch(`${base}/data/revamp_regencies.json`).then((r) => {
    if (!r.ok) throw new Error(`the regency data did not load (${r.status})`);
    return r.json();
  });
  return pending;
}

// the sky over a regency, in words, against the levels the page names (sky.json / revamp.json): the share of the
// natural sky's own glow the artificial light adds
export function skyWords(r, LV) {
  if (r == null) return "";
  if (r < LV.pristine) return "Pristine: artificial light adds almost nothing to the natural sky.";
  if (r < LV.polluted) return `Below the level where a sky counts as polluted (${p0(LV.polluted)} of the natural sky's own glow).`;
  if (r <= LV.milky_way) return "Polluted, but the Milky Way still shows clearly.";
  if (r < LV.mw_lost) return `The Milky Way is fading here: it shows clearly only while the added light is at most the natural sky's own, and is lost at about ${Math.round(LV.mw_lost)} times it.`;
  if (r < LV.no_adapt) return "The Milky Way can no longer be seen from here.";
  return "So bright that eyes never fully adapt to the dark.";
}

// "added light" said plainly: "8% of the natural sky's own glow", "1.9 times it"
const added = (r) => (r < 1 ? `${Math.max(1, Math.round(r * 100))}% of the natural sky's own glow` : `${r < 10 ? r.toFixed(1) : Math.round(r)} times the natural sky's own glow`);

// a strip from no added light to the brightest level, on a log scale, with the named levels marked and the regency's sky
function strip(r, LV) {
  const lo = Math.log10(0.005), hi = Math.log10(40), W = 300;
  const x = (v) => Math.round(((Math.log10(Math.max(v, 0.005)) - lo) / (hi - lo)) * (W - 12) + 6);
  const marks = [[LV.polluted, "polluted"], [LV.mw_lost, "Milky Way lost"]];
  let s = `<svg class="fc-strip" viewBox="0 0 ${W} 44" role="img" aria-label="${esc(`Artificial light adds ${added(r)}`)}">`;
  s += `<defs><linearGradient id="fcg" x1="0" x2="1"><stop offset="0" stop-color="#171431"/><stop offset=".45" stop-color="#721f81"/><stop offset=".7" stop-color="#f1605d"/><stop offset="1" stop-color="#fcfdbf"/></linearGradient></defs>`;
  s += `<rect x="6" y="16" width="${W - 12}" height="8" rx="4" fill="url(#fcg)"/>`;
  for (const [v, t] of marks) s += `<line x1="${x(v)}" x2="${x(v)}" y1="12" y2="28" class="fc-tick"/><text x="${x(v)}" y="40" text-anchor="middle" class="fc-tl">${esc(t)}</text>`;
  s += `<path d="M${x(r)} 13l-5 -8h10Z" class="fc-you"/></svg>`;
  return s;
}

// twelve small bars: each month's share of clear observations at the destination; the three best are filled
function months(clear, best, title) {
  const W = 300, H = 46, bw = 19, gap = (W - 12 * bw) / 11, mx = Math.max(...clear, 0.01);
  let s = `<svg class="fc-months" viewBox="0 0 ${W} ${H + 14}" role="img" aria-label="${esc(title)}">`;
  clear.forEach((v, i) => {
    const h = Math.max(1.5, (v / mx) * H), x = i * (bw + gap);
    s += `<rect x="${x.toFixed(1)}" y="${(H - h).toFixed(1)}" width="${bw}" height="${h.toFixed(1)}" rx="2" class="${best.includes(i + 1) ? "on" : ""}"><title>${MONTHS[i]}: ${p0(v)} of nights clear</title></rect>`;
    s += `<text x="${(x + bw / 2).toFixed(1)}" y="${H + 12}" text-anchor="middle">${MON[i][0]}</text>`;
  });
  return s + "</svg>";
}

// the mean new moon after a date (a reference new moon, 6 January 2000 18:14 UTC, plus whole synodic months): accurate
// to about a day, which is enough for planning a night out
export function newMoons(from = new Date(), k = 3) {
  const REF = Date.UTC(2000, 0, 6, 18, 14), SYN = 29.530588853 * 864e5;
  let i = Math.ceil((from.getTime() - REF) / SYN);
  const out = [];
  for (let j = 0; j < k; j++, i++) out.push(new Date(REF + i * SYN));
  return out;
}
const dshort = (d) => `${d.getUTCDate()} ${MON[d.getUTCMonth()]}`;

// The page's question, answered for one regency from its own yearly rate of growth in light (growth_pct_yr, a true
// percentage a year over the years the page passes as LV.y0 and LV.y1): yes where the light grew, as the page's share of
// regencies that got brighter counts it; no where it did not; and no answer where clouds hid the regency in too many
// months for the study to measure its growth (well_observed), as the page's limits say.
const sp1 = (v) => (Math.abs(v) < 0.05 ? "0.0" : `${v < 0 ? "−" : ""}${Math.abs(v).toFixed(1)}`);
function answer(e, LV) {
  const yrs = LV.y0 && LV.y1 ? ` from ${LV.y0} to ${LV.y1}` : "";
  const v = e.growth_pct_yr;
  const [cls, a] = v == null || !e.well_observed
    ? ["unsure", "<b>Cannot say:</b> clouds hid it too often for the satellite to measure how its light changed."]
    : v > 0 ? ["yes", `<b>Yes:</b> the satellite saw its light grow by ${sp1(v)}% a year${yrs}.`]
    : ["no", `<b>No:</b> the satellite saw its light change by ${sp1(v)}% a year${yrs}.`];
  return `<div class="fc-answer ${cls}"><p class="fc-q">Is the night getting brighter here?</p><p class="fc-a">${a}</p></div>`;
}

const LEVEL = { milky_way: "Milky Way clearly visible", truly_dark: "Truly dark", pristine: "Pristine" };
const LEVEL_DEF = (LV) => ({ milky_way: `added light at most the natural sky's own`, truly_dark: `added light at most ${p0(LV.truly_dark)} of it`, pristine: `added light at most ${p0(LV.pristine)} of it` });

export function cardHTML(e, LV, opts = {}) {
  if (!e) return "";
  const def = LEVEL_DEF(LV);
  const where = (d) => (d.km < 1 ? `Right where its people live, in ${esc(d.in)}` : `<b>${n0(d.km)} km</b> away, in ${esc(d.in)}`);
  const dest = ["milky_way", "truly_dark", "pristine"].map((k) => {
    const d = e[k];
    if (!d) return `<li class="fc-d none"><h4>${LEVEL[k]} <span>${def[k]}</span></h4><p>None on the same island, on the study's map.</p></li>`;
    const best = d.best.map((m) => MONTHS[m - 1]).join(", ");
    const core = k === "milky_way" && d.core_hours ? d.core_hours : null;
    const coreTop = core ? core.map((h, i) => [h, i]).sort((a, b) => b[0] - a[0]).slice(0, 3).map(([, i]) => MONTHS[i]) : null;
    return `<li class="fc-d lv-${k}"><h4>${LEVEL[k]} <span>${def[k]}</span></h4>`
      + `<p class="fc-where">${where(d)} <a class="fc-go" href="${esc(d.maps)}" aria-label="Directions to ${esc(d.in)} in Google Maps">Directions</a></p>`
      + `<p class="fc-best">Clearest nights there: ${esc(best)}${coreTop ? `. The Milky Way's bright centre is up longest in ${esc(coreTop.slice(0, 2).join(" and "))}` : ""}.</p>`
      + months(d.clear, d.best, `Share of nights clear at the ${LEVEL[k].toLowerCase()} site, month by month: the clearest are ${best}`)
      + `</li>`;
  }).join("");
  const dark = e.dark != null ? `<div><dt>People where no light is seen at night</dt><dd><b>${p0(e.dark)}</b> <span>${n0(e.dark_people)} of ${n0(e.people)}</span></dd></div>` : "";
  const elec = e.electricity_pct != null ? `<div><dt>Households with electricity, survey</dt><dd><b>${e.electricity_pct.toFixed(1)}%</b></dd></div>` : "";
  const hole = /hole/.test(e.spread ?? "") ? `<p class="fc-note">The building map has gaps here, so its people were placed with a second population map (GHS-POP).</p>` : "";
  const moons = opts.moons !== false ? `<p class="fc-moon">Moonlight is least near a new moon, when the side of the Moon facing Earth is unlit. The next new moons: ${newMoons(opts.now).map(dshort).join(", ")} (to within about a day).</p>` : "";
  return `<header class="fc-h"><h3>${esc(e.name)}</h3><p>${esc(e.province ?? "")}</p></header>`
    + answer(e, LV)
    + `<dl class="fc-stats">${dark}${elec}</dl>${hole}`
    + `<div class="fc-sky"><p class="fc-k">The sky where its people live, on the study's map</p><p class="fc-v">Artificial light adds ${added(e.sky_ratio)} <span>(${e.sky_mag.toFixed(2)} mag/arcsec²)</span></p>`
    + strip(e.sky_ratio, LV) + `<p class="fc-w">${esc(skyWords(e.sky_ratio, LV))}</p></div>`
    + `<p class="fc-k">The nearest skies, on the study's map</p>`
    + `<p class="fc-note">In a straight line on the same island, from the centre of where its people live, not from each home.</p>`
    + `<ol class="fc-dests">${dest}</ol>${moons}`;
}
