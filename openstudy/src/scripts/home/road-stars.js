// Indonesia as a constellation in the road's sky (the owner, 31 December 2026: "i like indonesia map as constellation of
// starts, instead of real map in the sky").
//
//   const { stars, lines } = constellation(country, lights);      // in degrees; road.js puts them in the sky
//
// country: the islands' outlines (Natural Earth, data/road-country.json: rings of longitude, latitude, ...). lights: where NASA's
// satellite saw light in 2025 ([longitude, latitude, brightness], data/road-lights.json). A star stands at every turn of a
// coast worth a turn, and at the brightest place of each region; thin lines join them, as on a star chart. Everything else
// that is alight is the fine dust between them. stars: [longitude, latitude, size 0..1, kind], kind 0 a coast, 1 a bright
// place, 2 dust; lines: [longitude, latitude, longitude, latitude, kind].
const gap = (a, b) => { const x = a[0] - b[0], y = a[1] - b[1]; return Math.sqrt(x * x + y * y); };

// the turns of a line that lie further than eps from the straight way between their neighbours (Douglas and Peucker)
function turns(p, eps) {
  if (p.length < 3) return p;
  const [a, b] = [p[0], p[p.length - 1]], L = gap(a, b) || 1e-9; let far = 0, k = 0;
  for (let i = 1; i < p.length - 1; i++) { const e = L < 1e-6 ? gap(p[i], a) : Math.abs((b[0] - a[0]) * (a[1] - p[i][1]) - (a[0] - p[i][0]) * (b[1] - a[1])) / L; if (e > far) { far = e; k = i; } }
  return far > eps ? [...turns(p.slice(0, k + 1), eps).slice(0, -1), ...turns(p.slice(k), eps)] : [a, b];
}
const inside = ([x, y], r) => { let o = false; for (let i = 0, j = r.length - 1; i < r.length; j = i++) if (r[i][1] > y !== r[j][1] > y && x < ((r[j][0] - r[i][0]) * (y - r[i][1])) / (r[j][1] - r[i][1]) + r[i][0]) o = !o; return o; };

export function constellation(country, lights) {
  const stars = [], lines = [], coast = [];
  for (const flat of country) {
    const r = []; for (let i = 0; i < flat.length; i += 2) r.push([flat[i], flat[i + 1]]); if (gap(r[0], r[r.length - 1]) < 1e-6) r.pop();
    const xs = r.map((p) => p[0]), ys = r.map((p) => p[1]), size = Math.hypot(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys));
    if (size < 1) { stars.push([(Math.max(...xs) + Math.min(...xs)) / 2, (Math.max(...ys) + Math.min(...ys)) / 2, 0.1 + 0.16 * size, 0]); continue; }       // a small island is one star
    let far = 0; for (let i = 1; i < r.length; i++) if (gap(r[i], r[0]) > gap(r[far], r[0])) far = i;            // cut where the island is longest, and take each side's turns
    const eps = Math.min(0.34, Math.max(0.2, size * 0.05)), n = [...turns(r.slice(0, far + 1), eps).slice(0, -1), ...turns([...r.slice(far), r[0]], eps).slice(0, -1)];
    n.forEach((p, i) => { stars.push([...p, 0.14 + 0.2 * ((i * 7) % 5) / 4, 0]); const q = n[(i + 1) % n.length]; if (n.length > 2 || i === 0) lines.push([...p, ...q, 0]); });
    coast.push({ r, n, c: [] });
  }
  // the brightest places (by all the light within half a degree of them), no two near each other, each joined to the coast it
  // lies by and to the nearest one before it on its island
  const about = (p) => { let a = 0; for (const o of lights) { const x = o[0] - p[0], y = o[1] - p[1]; if (x * x + y * y < 0.25) a += o[2]; } return a; };
  const most = Math.max(...lights.map((p) => p[2])), top = [], bright = lights.map((p) => [...p, about(p)]).sort((a, b) => b[3] - a[3]);
  for (const p of bright) { if (top.length >= 28) break; if (top.every((t) => gap(t, p) > 1.7)) top.push(p); }
  for (const p of top) {
    stars.push([p[0], p[1], 0.45 + 0.55 * Math.sqrt(p[3] / top[0][3]), 1]);
    const isle = coast.find((k) => inside(p, k.r)) ?? coast.map((k) => [Math.min(...k.n.map((q) => gap(q, p))), k]).sort((a, b) => a[0] - b[0])[0]?.[1]; if (!isle) continue;
    const near = [...isle.n].sort((a, b) => gap(a, p) - gap(b, p))[0], mate = [...isle.c].sort((a, b) => gap(a, p) - gap(b, p))[0];
    if (near && gap(near, p) > 0.25 && gap(near, p) < 2.6) lines.push([p[0], p[1], ...near, 1]);
    if (mate && gap(mate, p) < 5) lines.push([p[0], p[1], mate[0], mate[1], 1]);
    isle.c.push(p);
  }
  for (const p of lights) stars.push([p[0], p[1], 0.05 + 0.2 * Math.sqrt(p[2] / most), 2]);
  return { stars, lines };
}
