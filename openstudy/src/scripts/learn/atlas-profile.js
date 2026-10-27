// The atlas profile: everything the page says about one satellite, built from the inventory
// (src/data/satellites.js), its element set (src/data/orbits.json), the instrument table
// (src/data/atlas-instruments.json, loaded on the first profile) and the model list
// (src/data/atlas-models.json). Formatting only: a line the data does not have is left out,
// and every number is read or computed here, never typed.

import ORBITS from "../../data/orbits.json";
import MODELS from "../../data/atlas-models.json";
import { SATELLITES, FAMILIES, AS_OF, CASE } from "../../data/satellites.js";
import { dateText, awayText } from "./sat-text.js";
import { typeLine, forLine, usesOf, badgeOf, badgeLevel, accessDetail, isTasked, isDaylightOnly, lookOf } from "./sat-fields.js";
import { meanOrbit, isSunSync, ascendingNodeTime, descendingNodeTime, clock, SUN_RATE } from "./orbit-math.js";
import { LISTS, ORBIT_KINDS, orbitKind } from "./atlas-entries.js";
import { schematicSVG, schematicWords } from "./atlas-schematic.js";

const esc = (t) => String(t ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
const fmt = (x, d = 0) => Number(x).toLocaleString("en-GB", { maximumFractionDigits: d, minimumFractionDigits: d });
const MU = 398600.4418, RE = 6378.137;
const TLE = Object.fromEntries(ORBITS.sats.map((s) => [s.id, s]));
export const ORBIT_DATE = ORBITS.fetched.slice(0, 10);
export const modelOf = (id) => MODELS.satellites[id] ?? null;
export const MODEL_PATH = MODELS.path;
// What a model shows: this satellite or one built to its design ("own"), or another spacecraft
// standing in for it (the station that carries an instrument, a sister or a look-alike).
const OWN_FITS = new Set(["exact", "twin", "same series"]);
export const modelKind = (id) => { const m = modelOf(id); return !m ? "none" : OWN_FITS.has(m.fit) ? "own" : "stand"; };
export const MODEL_KINDS = { own: "Its own 3D model", stand: "A labelled stand-in", none: "A schematic only" };
// A licensed model exists but is not shown yet (a 3D-printing kit not yet assembled for the web).
const NOT_YET = new Set(MODELS.not_yet_shown ?? []);
// Short words for the flag on a stand-in model, by how it fits.
const STAND_FLAG = { sister: "Stand-in: a sister satellite", similar: "Stand-in: a similar satellite",
  "host platform": "Stand-in: the spacecraft that carries it" };
const cap = (s) => (s ? s[0].toUpperCase() + s.slice(1) : s);
const lonText = (d) => `${fmt(Math.abs(d), 1)}° ${d < 0 ? "W" : "E"}`;

// ── the orbit, from the element set where there is one ──
export function orbitFacts(e) {
  const t = e.norad != null ? TLE[e.norad] : null;
  const s = e.norad != null ? SATELLITES[e.norad] : null;
  const lonDeg = typeof e.lonDeg === "number" ? e.lonDeg : typeof s?.lonDeg === "number" ? s.lonDeg : null;
  const kind = orbitKind(e);
  if (!t) {
    const alt = typeof e.altKm === "number" ? e.altKm : typeof s?.altKm === "number" ? s.altKm : null;
    const altPair = e.altKm && typeof e.altKm === "object" ? e.altKm : null;
    return { fromElements: false, kind, lonDeg, line: e.orbitLine ?? awayText(e),
      altKm: alt, apogee: altPair?.apogee ?? null, perigee: altPair?.perigee ?? null,
      incDeg: e.incDeg ?? s?.incDeg ?? null, periodMin: e.periodMin ?? s?.periodMin ?? null };
  }
  const m = meanOrbit(t.tle1, t.tle2);
  const revs = parseFloat(t.tle2.slice(52, 63)), n = revs * 2 * Math.PI / 86400;
  const a = Math.cbrt(MU / (n * n));                     // as the orbits lesson states heights
  const argp = parseFloat(t.tle2.slice(34, 42));
  const facts = { fromElements: true, kind, lonDeg, line: e.orbitLine ?? null, epoch: t.epoch,
    aKm: a, e: m.e, incDeg: m.incDeg, argpDeg: argp, periodMin: 1440 / revs,
    altKm: a - RE, perigee: a * (1 - m.e) - RE, apogee: a * (1 + m.e) - RE,
    geo: !!s?.geostationary };
  if (!facts.geo && kind !== "other") {
    facts.sso = isSunSync(m);
    facts.south = descendingNodeTime(m); facts.north = ascendingNodeTime(m);
    facts.driftDaily = m.nodeRate - SUN_RATE;          // degrees a day the plane gains on the sun
  }
  return facts;
}

// A small drawing of the orbit, to scale, seen from above the equator at a slant.
export function orbitSVG(f, color) {
  if (!f.fromElements || !(f.aKm > 0)) return "";
  const W = 260, H = 170, EL = 18 * Math.PI / 180, AZ = 32 * Math.PI / 180;
  const d = [Math.cos(EL) * Math.sin(AZ), -Math.cos(EL) * Math.cos(AZ), Math.sin(EL)];
  const norm = (v) => { const l = Math.hypot(...v); return v.map((x) => x / l); };
  const cross = (u, v) => [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
  const dot = (u, v) => u[0] * v[0] + u[1] * v[1] + u[2] * v[2];
  const right = norm(cross([0, 0, 1], d)), up = cross(d, right);
  const i = f.incDeg * Math.PI / 180, w = (f.argpDeg ?? 0) * Math.PI / 180, ecc = f.e ?? 0;
  const p = (f.aKm / RE) * (1 - ecc * ecc);
  const pts = [];
  for (let k = 0; k <= 240; k++) {
    const nu = (k / 240) * 2 * Math.PI, r = p / (1 + ecc * Math.cos(nu));
    const x0 = r * Math.cos(nu + w), y0 = r * Math.sin(nu + w);
    pts.push([x0, y0 * Math.cos(i), y0 * Math.sin(i)]);
  }
  const eq = [];
  for (let k = 0; k <= 120; k++) { const a = (k / 120) * 2 * Math.PI; eq.push([Math.cos(a), Math.sin(a), 0]); }
  const rmax = Math.max(1.15, ...pts.map((q) => Math.hypot(...q)));
  const s = (Math.min(W, H) / 2 - 12) / rmax, cx = W / 2, cy = H / 2;
  const proj = (q) => [cx + dot(q, right) * s, cy - dot(q, up) * s, dot(q, d)];
  const hidden = (q) => { const [x, y, z] = proj(q); return z < 0 && Math.hypot(x - cx, y - cy) < s; };
  const path = (arr, wantHidden) => {
    let out = "", on = false;
    for (const q of arr) {
      const h = hidden(q), [x, y] = proj(q);
      if (h === wantHidden) { out += `${on ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`; on = true; } else on = false;
    }
    return out;
  };
  const back = (arr) => { let o = "", on = false; for (const q of arr) { const z = proj(q)[2]; const [x, y] = proj(q); if (z < 0) { o += `${on ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`; on = true; } else on = false; } return o; };
  const front = (arr) => { let o = "", on = false; for (const q of arr) { const z = proj(q)[2]; const [x, y] = proj(q); if (z >= 0) { o += `${on ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`; on = true; } else on = false; } return o; };
  const pole = proj([0, 0, 1.18]), pole0 = proj([0, 0, 1]);
  const gid = `og${Math.round(f.aKm)}${Math.round(f.incDeg * 10)}`;
  return `<svg viewBox="0 0 ${W} ${H}" class="orbit-svg" role="img" aria-label="${esc(`Drawing to scale of its orbit around the Earth, tilted ${fmt(f.incDeg, 1)}° to the equator`)}">
    <defs><radialGradient id="${gid}" cx="40%" cy="36%" r="70%"><stop offset="0" stop-color="#2d6b8a"/><stop offset="1" stop-color="#0d2230"/></radialGradient></defs>
    <path d="${path(pts, true)}" fill="none" stroke="${color}" stroke-width="1.2" stroke-dasharray="2 3" opacity="0.5"/>
    <path d="${back(eq)}" fill="none" class="os-eq" stroke-dasharray="2 3"/>
    <circle cx="${cx}" cy="${cy}" r="${s.toFixed(1)}" fill="url(#${gid})"/>
    <path d="${front(eq)}" fill="none" class="os-eq"/>
    <line x1="${pole0[0].toFixed(1)}" y1="${pole0[1].toFixed(1)}" x2="${pole[0].toFixed(1)}" y2="${pole[1].toFixed(1)}" class="os-eq"/>
    <text x="${pole[0].toFixed(1)}" y="${(pole[1] - 3).toFixed(1)}" text-anchor="middle" class="os-t">N</text>
    <path d="${path(pts, false)}" fill="none" stroke="${color}" stroke-width="1.8"/>
  </svg>`;
}

// ── words ──
const LIST_WORD = (e) => LISTS[e.list]?.label ?? "";
// The status label in plain words, then the line; a line that starts "Working" says the label already.
const LABEL_WORDS = {
  "operating": "Operating",
  "extended mission": "Extended mission: working past its planned lifetime",
  "commissioning": "Commissioning: being tested after launch",
  "standby": "Standby: kept as a spare",
  "partly working": "Partly working",
  "retired": "Retired",
};
export function statusWords(e) {
  const label = e.statusLabel ? LABEL_WORDS[e.statusLabel] ?? cap(e.statusLabel) : null;
  const line = e.statusLine ?? null;
  // a line that already says the label ("Retired after ...", or "Working" for operating) stands alone
  const says = new RegExp(`^(${e.statusLabel === "operating" ? "working|operating" : e.statusLabel})\\b`, "i");
  if (label && line) return says.test(line) ? line : `${label}. ${line}`;
  return line || label || null;
}
const flownBy = (e) => (e.operator && !(e.owner ?? "").toLowerCase().includes(e.operator.toLowerCase()) ? e.operator : null);
const famChips = (e) => {
  const fams = e.norad != null && !SATELLITES[e.norad]?.parts ? SATELLITES[e.norad].families ?? [e.family] : [e.family];
  return fams.map((k) => `<span class="chip"><i style="background:${FAMILIES[k].color}" aria-hidden="true"></i>${esc(FAMILIES[k].label)}</span>`).join("");
};

// One lap: minutes for a low orbit, hours for a long one; a geostationary lap is one turn of the
// Earth measured against the stars, which is why it is not quite 24 hours.
function lapWords(min, geo) {
  if (geo) return `${Math.floor(min / 60)} hours ${fmt(Math.round(min % 60))} minutes: one turn of the Earth, measured against the stars`;
  return min >= 600 ? `${fmt(min / 60, 1)} hours` : `${fmt(min, 1)} minutes`;
}
function orbitBlock(e, f) {
  const color = FAMILIES[e.family].color, rows = [];
  if (f.fromElements) {
    if (f.geo) {
      rows.push(["Height", `${fmt(f.altKm)} km above the equator`]);
      if (f.lonDeg !== null) rows.push(["Stays over", lonText(f.lonDeg)]);
    } else if (f.apogee - f.perigee > 200) {
      rows.push(["Height", `${fmt(f.perigee)} to ${fmt(f.apogee)} km`]);
    } else rows.push(["Height", `${fmt(f.altKm)} km`]);
    rows.push(["Tilt to the equator", `${fmt(f.incDeg, 1)}°${f.incDeg > 90 && f.kind === "sso" ? " (over 90°: it flies slightly against the Earth's turn, which keeps it in step with the sun)" : ""}`]);
    rows.push(["One lap", lapWords(f.periodMin, f.geo)]);
    if (f.south !== undefined) {
      // Within a tenth of the sun's pace, the crossing time is worth stating (and its drift);
      // farther off, it slides round the clock and only the length of that cycle means anything.
      const drift = Math.abs(f.driftDaily);
      if (drift < 0.1 * SUN_RATE) {
        rows.push(["Crosses the equator", `heading south at ${clock(f.south)}, heading north at ${clock(f.north)}, local sun time`]);
        if (!f.sso) {
          const perMonth = (drift / 15) * 60 * (365.2422 / 12);   // minutes of local time a month
          rows.push(["", `Drifting: those are the times on ${dateText(f.epoch.slice(0, 10))}, and they move by about ${fmt(perMonth)} minutes a month, because the orbit no longer keeps exact pace with the sun.`]);
        }
      } else {
        rows.push(["Crosses the equator", `at a different local time each day: the time slides through all 24 hours every ${fmt(360 / drift)} days`]);
      }
    }
  } else if (e.regime === "l1") {
    rows.push(["Where", "It circles a point between the Earth and the Sun, where it keeps the sunlit face of the Earth in view"]);
  } else {
    // no element set: the agency's planned figures, said to be that
    if (f.apogee && f.perigee) rows.push(["Planned height (agency)", `${fmt(f.perigee)} to ${fmt(f.apogee)} km`]);
    else if (typeof f.altKm === "number") rows.push(["Planned height (agency)", `${fmt(f.altKm)} km`]);
    if (typeof f.incDeg === "number") rows.push(["Tilt to the equator", `${fmt(f.incDeg, 1)}°`]);
    if (typeof f.periodMin === "number") rows.push(["One lap", lapWords(f.periodMin, false)]);
  }
  // The strip's width is given once, by each instrument below; here only where it lies.
  const strip = [];
  if (!f.geo) {
    if (["left", "right"].includes(lookOf(e))) strip.push(`It records a strip off to the ${lookOf(e)} of its path.`);
    else if (lookOf(e) === "both") strip.push("It records strips on both sides of its path.");
  }
  if (isTasked(e)) strip.push("It records only the places it is asked to point at.");
  if (isDaylightOnly(e)) strip.push("It needs daylight.");
  const svg = orbitSVG(f, color);
  return `<section class="pf-sec pf-orbit" aria-labelledby="pf-h-orbit">
    <h3 id="pf-h-orbit">Its orbit <span>${esc(ORBIT_KINDS[f.kind] ?? "")}</span></h3>
    <div class="pf-orbit-in${svg ? "" : " no-svg"}">
      ${svg ? `<figure class="pf-osvg">${svg}<figcaption>Drawn to scale.</figcaption></figure>` : ""}
      <div>
        ${rows.length ? `<dl class="pf-dl">${rows.map(([k, v]) => `<div${k ? "" : ' class="sub"'}><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join("")}</dl>` : ""}
        ${f.line && !f.fromElements ? `<p class="pf-small">${esc(f.line)}</p>` : ""}
        ${strip.length ? `<p class="pf-small">${esc(strip.join(" "))}</p>` : ""}
        ${f.fromElements ? `<p class="pf-src">Computed from the orbit CelesTrak published for ${esc(dateText(f.epoch.slice(0, 10)))}.</p>` : ""}
      </div>
    </div>
  </section>`;
}

// ── instruments ──
const SIGNAL = (k) => (["radar", "microwave", "radio"].includes(k) ? "Frequency" : k ? "Wavelengths" : "Signal");
function cell(inst, field) {
  if (inst[field]) return esc(inst[field]);
  if (inst.na?.[field]) return `<span class="na">Does not apply: ${esc(inst.na[field])}</span>`;
  return '<span class="na">No source gives this</span>';
}
function instBlock(inst, e) {
  const notes = inst.notes.filter((n) => n.satellites.includes(e.id)).map((n) => n.note);
  return `<article class="inst">
    <h4><span class="acr">${esc(inst.acronym)}</span> ${inst.name !== inst.acronym ? esc(inst.name) : ""}</h4>
    <p class="inst-type">${esc(cap(inst.type))}</p>
    <p class="inst-meas">${esc(inst.measures)}</p>
    <dl class="inst-dl">
      <div><dt>${SIGNAL(inst.kind)}</dt><dd>${cell(inst, "spectrum")}</dd></div>
      <div><dt>Detail on the ground</dt><dd>${cell(inst, "ground")}</dd></div>
      <div><dt>Swath</dt><dd>${cell(inst, "swath")}</dd></div>
      <div><dt>How often it sees a place</dt><dd>${cell(inst, "revisit")}</dd></div>
    </dl>
    <p class="inst-infer"><b>What you can learn from it.</b> ${esc(inst.infer)}</p>
    ${notes.map((n) => `<p class="inst-note">${esc(n)}</p>`).join("")}
    ${inst.sources.length ? `<details class="inst-src"><summary>Sources <b>${inst.sources.length}</b></summary><ul>${inst.sources.map((s) =>
      `<li><a href="${esc(s.url)}" rel="noopener">${esc(s.publisher || new URL(s.url).host)}</a></li>`).join("")}</ul></details>` : ""}
  </article>`;
}
export function instrumentsOf(INST, e) {
  return (INST?.by_satellite?.[e.id] ?? []).map((k) => INST.instruments[k]).filter(Boolean);
}
function instSection(INST, e) {
  if (!INST) return `<section class="pf-sec" aria-labelledby="pf-h-inst"><h3 id="pf-h-inst">What it carries</h3><p class="pf-small" data-inst-wait>Loading its instruments…</p></section>`;
  const list = instrumentsOf(INST, e), also = INST.also_carries?.[e.id] ?? [];
  return `<section class="pf-sec" aria-labelledby="pf-h-inst">
    <h3 id="pf-h-inst">What it carries <span>${list.length === 1 ? "one instrument" : `${list.length} instruments`}</span></h3>
    <div class="insts">${list.map((x) => instBlock(x, e)).join("")}</div>
    ${also.length ? `<p class="pf-small">Also on board: ${esc(also.join("; "))}.</p>` : ""}
  </section>`;
}

// ── the model, or the schematic ──
export function modelBlock(e, INST) {
  const m = modelOf(e.id);
  if (m) {
    const stand = m.fit !== "exact" && m.label;
    const flag = modelKind(e.id) === "stand" ? STAND_FLAG[m.fit] ?? "Stand-in: not this satellite" : null;
    return `<figure class="pf-model" data-model="${esc(MODEL_PATH + m.file)}" data-bytes="${m.bytes}">
      <div class="mv" role="img" aria-label="${esc(`3D model${flag ? " standing in for" : " of"} ${e.name}: drag sideways to turn it, or use the buttons below`)}">
        ${flag ? `<p class="mv-flag" aria-hidden="true">${esc(flag)}</p>` : ""}
        <p class="mv-status">Loading the 3D model (${fmt(m.bytes / 1024)} KB)…</p>
      </div>
      <div class="mv-ctl" role="group" aria-label="Turn the model">
        <button type="button" data-mv="left" aria-label="Turn left">←</button>
        <button type="button" data-mv="right" aria-label="Turn right">→</button>
        <button type="button" data-mv="up" aria-label="Tilt up">↑</button>
        <button type="button" data-mv="down" aria-label="Tilt down">↓</button>
        <button type="button" data-mv="in" aria-label="Closer">+</button>
        <button type="button" data-mv="out" aria-label="Farther">−</button>
        <button type="button" data-mv="reset">Reset view</button>
        <span class="mv-hint">Drag sideways to turn it.</span>
      </div>
      ${stand ? (flag ? `<p class="mv-stand"><b>Stand-in.</b> ${esc(m.label)}</p>` : `<p class="mv-stand is-own">${esc(m.label)}</p>`) : ""}
      ${m.note ? `<p class="mv-note">${esc(m.note)}</p>` : ""}
      <figcaption class="mv-credit">${esc(m.credit)}. <a href="${esc(m.licence_url)}" rel="noopener">Licence</a> · <a href="${esc(m.model_page)}" rel="noopener">The model's page</a></figcaption>
    </figure>`;
  }
  const insts = instrumentsOf(INST, e);
  const words = schematicWords(insts);
  const why = NOT_YET.has(e.id)
    ? `A licensed 3D model of ${esc(e.name)} exists, but it is a kit for 3D printing that is not yet assembled for the web, so this is a schematic.`
    : `No 3D model of ${esc(e.name)} can be shown here, so this is a schematic.`;
  return `<figure class="pf-model is-schematic">
    ${schematicSVG({ name: e.name, color: FAMILIES[e.family].color, instruments: insts })}
    <figcaption class="mv-credit">${why}
      ${words.length ? `The shapes stand for what it carries: ${esc(words.join("; "))}. The labels are the instruments' short names, each described below under What it carries.` : ""}</figcaption>
  </figure>`;
}

// Which of our cases read this satellite's data, and how where it is through a product made from them.
// Only the listed cases (`listed`, a Set of their keys from the page) are named; a satellite read only by cases that
// are not listed gets an empty string, and the profile leaves out its "Used in" block.
function usedIn(e, listed) {
  const keys = e.cases ?? [];
  if (!keys.length) {
    return `<p class="pf-small">${e.list === "retired" ? "No published case of ours read its data." : "No published case of ours reads its data yet."}</p>`;
  }
  const shown = keys.filter((k) => CASE[k] && listed?.has(k));
  if (!shown.length) return "";
  return `<ul class="pf-cases">${shown.map((k) => {
    const via = e.cases_via?.[k];
    return `<li><a href="${esc(CASE[k].href)}">${esc(CASE[k].title)}</a>${via ? ` <span>${esc(via)}</span>` : ""}</li>`;
  }).join("")}</ul>`;
}

// ── the whole profile ──
export function profileHTML(e, INST, { liveHref, listed }) {
  const f = orbitFacts(e), used = usedIn(e, listed);
  const st = statusWords(e), who = flownBy(e), b = badgeOf(e), detail = accessDetail(e);
  const facts = [
    ["Status", st],
    ["What comes next", e.endLine],
    e.list === "retired" && e.data_stopped ? ["Data stopped", dateText(e.data_stopped)] : null,
    ["Owner", e.owner],
    who ? ["Flown by", who] : null,
    ["Launched", e.launched ? dateText(e.launched) : null],
    e.hostName ? ["Carried on", e.hostName] : null,
  ].filter((r) => r && r[1]);
  const data = e.list === "upcoming" ? `<p class="pf-data"><span class="badge" data-level="none">No data out yet</span> ${esc(e.accessLine ?? "")}</p>`
    : `<p class="pf-data">${b ? `<span class="badge" data-level="${esc(badgeLevel(e) ?? "")}">${esc(b)}</span>` : ""}${detail ? ` ${esc(detail)}` : ""}${e.data?.url ? ` <a href="${esc(e.data.url)}" rel="noopener">${esc(e.data.label || "Get the data")}</a>` : e.data?.label ? ` ${esc(e.data.label)}` : ""}</p>`;
  const uses = usesOf(e);
  const live = liveHref ? `<p class="pf-live"><a href="${esc(liveHref)}">See where it is now, on the live globe →</a></p>`
    : `<p class="pf-small">Not on the live globe: ${esc((e.noElements ? "there is no published orbit to draw it from" : e.list === "operating" ? (awayText(e) ?? "there is no current orbit to draw it from") : e.list === "retired" ? "it no longer sends data" : "its data are not public yet").replace(/\.$/, ""))}.</p>`;
  return `
    <div class="pf-top">
      ${modelBlock(e, INST)}
      <div class="pf-facts">
        <p class="pf-type">${esc(typeLine(e) ?? FAMILIES[e.family].label)}</p>
        ${forLine(e) ? `<p class="pf-for">${esc(forLine(e))}</p>` : ""}
        ${uses.length ? `<ul class="pf-uses" aria-label="Used for">${uses.map((u) => `<li>${esc(u)}</li>`).join("")}</ul>` : ""}
        <p class="pf-asof">Status as of ${esc(dateText(AS_OF))}</p>
        <dl class="pf-dl">${facts.map(([k, v]) => `<div><dt>${esc(k)}</dt><dd>${esc(v)}</dd></div>`).join("")}</dl>
        <p class="pf-k">Its data</p>
        ${data}
        ${live}
      </div>
    </div>
    ${orbitBlock(e, f)}
    ${instSection(INST, e)}
    ${used ? `<section class="pf-sec" aria-labelledby="pf-h-used">
      <h3 id="pf-h-used">Used in</h3>
      ${used}
    </section>` : ""}
    <p class="pf-words">Words such as altimeter, swath or GHz are explained in <a href="#glossary" data-glossary>the glossary at the foot of the page</a>.</p>`;
}

export function headHTML(e) {
  return `<p class="pf-kick">${famChips(e)}<span class="pf-list" data-list="${esc(e.list)}">${esc(LIST_WORD(e))}</span></p>`;
}
