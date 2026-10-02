// The element sets a page draws from: the daily refresh if the API answers quickly, merged
// with the copy built into the page. Both are real CelesTrak element sets; they differ by
// age, not kind.
//
// MERGED, NOT EITHER-OR. The refresh and the built-in copy can list different satellites
// (a satellite added to the page before the server's list catches up, or one the feed
// missed today). Each satellite takes whichever of its two element sets is newer, so the
// page always draws everything either copy has, from the freshest elements available.

export async function loadOrbits(fallback, { timeoutMs = 2500, url = "/assistant/api/orbits" } = {}) {
  let live = null;
  try {
    const c = new AbortController(); const t = setTimeout(() => c.abort(), timeoutMs);
    const r = await fetch(url, { signal: c.signal, headers: { accept: "application/json" } });
    clearTimeout(t);
    if (r.ok) live = await r.json();
  } catch (e) {}
  return mergeOrbits(live, fallback);
}

export function mergeOrbits(live, fallback) {
  if (!live || !Array.isArray(live.sats) || !live.sats.length) return fallback;
  const by = new Map(fallback.sats.map((s) => [s.id, s]));
  let newer = 0;
  for (const s of live.sats) {
    const old = by.get(s.id);
    if (!old || String(s.epoch) > String(old.epoch)) { by.set(s.id, s); newer++; }
  }
  if (!newer) return fallback;
  const fetched = String(live.fetched) > String(fallback.fetched) ? live.fetched : fallback.fetched;
  return { ...fallback, fetched, sats: [...by.values()].sort((a, b) => a.id - b.id) };
}
