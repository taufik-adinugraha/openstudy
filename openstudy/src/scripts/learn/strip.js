// Where an instrument's strip lies across its track, in signed km: positive is to the right
// of the direction of flight, negative to the left. Shared by the globe (sim.js), the pass
// counts (passes.js) and the hub card (card-globe.js), so all three draw and count the same
// strip.
//
//   - a camera looking straight down: -swath/2 .. +swath/2
//   - a side-looking radar: its `offset` (near and far edge from the point below) on its
//     `look` side -- Sentinel-1 looks right, NISAR left
//   - an interferometer with strips on both sides (SWOT): -far .. +far, with the gap of
//     +-near along the track left out
// Geostationary satellites have no strip: they stare at one disc of the Earth.

export function stripSpan(meta) {
  if (!meta || !meta.swath || meta.geostationary) return null;
  if (meta.offset) {
    const [near, far] = meta.offset;
    if (meta.look === "both") return { lo: -far, hi: far, gap: near };
    if (meta.look === "left") return { lo: -far, hi: -near, gap: 0 };
    return { lo: near, hi: far, gap: 0 };
  }
  return { lo: -meta.swath / 2, hi: meta.swath / 2, gap: 0 };
}

export function inStrip(span, km) {
  return !!span && km >= span.lo && km <= span.hi && Math.abs(km) >= span.gap;
}
