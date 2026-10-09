// Colour classes for the province maps. A measure that stays at or above zero takes five steps of one hue; one
// that crosses zero (a net change in recorded capacity) also takes a neutral class for no change and one cool class
// for less recorded, which is a change in the books, not a closure. Breaks come from the values themselves: equal
// steps over a fixed range (the 0 to 100 scores), or the window of a 1-3-10 ladder that leaves no class nearly
// empty. Nothing here is a result; it only decides which colour a value is drawn in.
const LADDER = [0.1, 0.3, 1, 3, 10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000];

function ladderBreaks(pos) {
  const max = Math.max(...pos);
  let best = null;
  for (let i = 0; i + 3 < LADDER.length; i++) {
    const br = LADDER.slice(i, i + 4);
    if (br[3] >= max) break;
    const counts = [0, 0, 0, 0, 0];
    for (const v of pos) counts[br.filter((b) => v >= b).length]++;
    const score = Math.min(...counts);
    if (!best || score >= best.score) best = { br, score };
  }
  return best ? best.br : [max / 5, (2 * max) / 5, (3 * max) / 5, (4 * max) / 5];
}

// values: {code: number | null}; ramp: "clean" | "coal" | "access" | "x"; fixed: [lo, hi] for equal steps;
// zero: the largest absolute value read as no change (only where the measure can cross zero); scale: multiplies
// values before the ladder is applied (shares are laddered in per cent).
export function classes(values, { ramp, fixed = null, zero = null, scale = 1 } = {}) {
  const vals = Object.values(values).filter((v) => v != null && isFinite(v));
  const diverging = zero != null;
  let br;
  if (fixed) {
    const [lo, hi] = fixed;
    br = [1, 2, 3, 4].map((i) => lo + ((hi - lo) * i) / 5);
  } else {
    const pos = vals.filter((v) => (diverging ? v > zero : true)).map((v) => v * scale).filter((v) => v > 0);
    br = ladderBreaks(pos).map((b) => b / scale);
  }
  const cls = (v) => {
    if (v == null || !isFinite(v)) return "f-na";
    if (diverging && Math.abs(v) <= zero) return "f-zero";
    if (diverging && v < 0) return "f-neg";
    return `f-${ramp}-${br.filter((b) => v >= b).length + 1}`;
  };
  return {
    br, cls,
    hasNeg: diverging && vals.some((v) => v < -zero),
    hasZero: diverging && vals.some((v) => Math.abs(v) <= zero),
  };
}

// The legend's entries, lowest first: [{cls, text}]. fmt formats one break.
export function legend(c, ramp, fmt, { neg = "less recorded", zero = "no change" } = {}) {
  const out = [];
  if (c.hasNeg) out.push({ cls: "f-neg", text: neg });
  if (c.hasZero) out.push({ cls: "f-zero", text: zero });
  const b = c.br;
  out.push({ cls: `f-${ramp}-1`, text: `under ${fmt(b[0])}` });
  for (let i = 1; i < b.length; i++) out.push({ cls: `f-${ramp}-${i + 1}`, text: `${fmt(b[i - 1])} to ${fmt(b[i])}` });
  out.push({ cls: `f-${ramp}-${b.length + 1}`, text: `${fmt(b[b.length - 1])} or more` });
  return out;
}

// The rings of a province outline, from its path ("M x,y x,y … Z M …"), as arrays of [x, y].
export function rings(d) {
  return String(d).split(/[Mm]/).map((part) => part.replace(/[Zz]/g, " ").trim()).filter(Boolean)
    .map((part) => part.split(/[\s]+/).map((pt) => pt.split(",").map(Number)).filter((p) => p.length === 2 && p.every((v) => isFinite(v))));
}
const inRing = (x, y, r) => {
  let c = false;
  for (let i = 0, j = r.length - 1; i < r.length; j = i++) {
    const [xi, yi] = r[i], [xj, yj] = r[j];
    if ((yi > y) !== (yj > y) && x < ((xj - xi) * (y - yi)) / (yj - yi) + xi) c = !c;
  }
  return c;
};

// Names for chosen provinces, placed in open sea beside them so that no name sits over any province, with a short
// leader line from the name to the province's own label point. provs: province_shapes.json `provinces`; codes: the
// provinces to name; text(code): the name. Returns [{code, text, x, y, lx, ly, ex, ey}] in viewBox units: (x, y) is
// the name's centre baseline, (lx, ly) the province's label point and (ex, ey) where the leader meets the name's box.
export function placeLabels(provs, codes, text, { fs = 24, W = 1000, H = 387, pad = 5 } = {}) {
  const polys = provs.map((p) => rings(p.d));
  const inside = (x, y) => polys.some((rs) => rs.some((r) => inRing(x, y, r)));
  const clash = (b) => polys.some((rs) => rs.some((r) => r.some(([x, y]) => x >= b.x0 && x <= b.x1 && y >= b.y0 && y <= b.y1)))
    || [[b.x0, b.y0], [b.x1, b.y0], [b.x0, b.y1], [b.x1, b.y1], [(b.x0 + b.x1) / 2, (b.y0 + b.y1) / 2]].some(([x, y]) => inside(x, y));
  const taken = [];
  const out = [];
  for (const code of codes) {
    const p = provs.find((q) => q.code === code);
    if (!p) continue;
    const t = text(code), w = [...t].length * fs * 0.6, h = fs;
    const [lx, ly] = p.label;
    let best = null;
    for (const dist of [36, 52, 70, 90, 115, 140, 170, 210, 260]) {
      for (let a = 0; a < 360 && !best; a += 10) {
        const rad = (a * Math.PI) / 180;
        const cx = lx + dist * Math.cos(rad), cy = ly + dist * Math.sin(rad);
        const b = { x0: cx - w / 2 - pad, x1: cx + w / 2 + pad, y0: cy - h / 2 - pad, y1: cy + h / 2 + pad };
        if (b.x0 < 0 || b.x1 > W || b.y0 < 0 || b.y1 > H) continue;
        if (taken.some((q) => !(b.x1 < q.x0 || b.x0 > q.x1 || b.y1 < q.y0 || b.y0 > q.y1))) continue;
        if (clash(b)) continue;
        best = { cx, cy, b };
      }
      if (best) break;
    }
    if (!best) continue;
    taken.push(best.b);
    // the leader runs from the label point to the nearest point of the name's box
    const ex = Math.min(Math.max(lx, best.b.x0), best.b.x1), ey = Math.min(Math.max(ly, best.b.y0), best.b.y1);
    out.push({ code, text: t, x: best.cx, y: best.cy + fs * 0.35, lx, ly, ex, ey });
  }
  return out;
}
