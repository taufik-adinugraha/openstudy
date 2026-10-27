// Indonesia's ISPU (PermenLHK P.14/2020) and the US AQI (40 CFR 58 Appendix G, as revised in 2024) for a 24-hour PM2.5
// mean, from the breakpoints in data/revamp/scales.json (checked by pipeline/revamp_context.py: the US table word for
// word, ISPU's printed table by eye). Used at build time for the rulers and in the reader's browser by the converter.
// Nothing here is a result of the study: it is each regulation's own arithmetic.
//
// ISPU: the index is drawn straight between the band's ends, I = (Ia - Ib) / (Xa - Xb) x (X - Xb) + Ib, and rounded, as in
// the regulation's worked example (31.4 µg/m³ gives 69.92, so 70); its category is read from the rounded index (1-50
// Baik, 51-100 Sedang, 101-200 Tidak Sehat, 201-300 Sangat Tidak Sehat, 301 and above Berbahaya). Above 500 µg/m³ the
// table ends.
// US AQI: the concentration is first truncated to one decimal, then drawn straight within its band and rounded; above
// the top band the index continues on the top band's line, as the regulation's footnote says.

export function ispu(S, c) {
  if (c == null || !isFinite(c) || c < 0) return null;
  const B = S.bands;
  if (c > B[B.length - 1].hi) return { index: null, above: true, cat: S.categories[S.categories.length - 1] };
  const b = B.find((x) => c <= x.hi) ?? B[B.length - 1];
  const raw = ((b.ihi - b.ilo) / (b.hi - b.lo)) * (c - b.lo) + b.ilo;
  const index = Math.round(raw);
  const cat = S.categories.find((k) => index <= (k.to ?? Infinity)) ?? S.categories[S.categories.length - 1];
  return { index, raw, cat, band: b };
}

export function usaqi(S, c) {
  if (c == null || !isFinite(c) || c < 0) return null;
  const k = 10 ** (S.truncate_decimals ?? 1);
  const t = Math.floor(c * k + 1e-9) / k;
  const B = S.bands;
  let b = B.find((x) => t >= x.lo && t <= x.hi);
  const top = B[B.length - 1];
  const above = t > top.hi;
  if (!b) b = above ? top : B.find((x) => t < x.lo) ?? top;
  const raw = ((b.ihi - b.ilo) / (b.hi - b.lo)) * (t - b.lo) + b.ilo;
  return { index: Math.round(raw), raw, truncated: t, cat: { name: b.name }, band: b, above };
}

// the ISPU category of each band, for drawing: a band is named by the category its upper index falls in
export const ispuBands = (S) => S.bands.map((b, i) => ({ lo: b.lo, hi: b.hi, name: S.categories[i]?.name ?? b.name, en: S.categories[i]?.en ?? b.en, i }));
export const aqiBands = (S) => S.bands.map((b, i) => ({ lo: b.lo, hi: b.hi, name: b.name, i }));
