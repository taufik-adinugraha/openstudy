// A labelled schematic for a satellite with no licensed 3D model: a plain body, one solar
// wing, and a symbol for each instrument it carries, chosen from what kind of instrument it
// is (a dish for a microwave radiometer, a long flat panel for an imaging radar, a telescope
// for a camera or a laser). It says on its face that it is not the real design: the shapes
// and their places are generic, and only the list of instruments is the satellite's own.

const esc = (t) => String(t ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

// What symbol an instrument gets, from its type and the kind of signal it measures.
export function glyphOf(inst) {
  const t = String(inst?.type ?? "").toLowerCase(), k = inst?.kind ?? "";
  if (/ranging/.test(t)) return "ranging";
  if (/gradiometer/.test(t)) return "inside";
  if (/magnetometer/.test(t)) return "magnetometer";
  if (k === "lidar" || /lidar|laser/.test(t)) return "lidar";
  if (/altimeter|wave-measuring radar/.test(t)) return "altimeter";
  if (k === "radar" && /scatterometer/.test(t)) return "scatterometer";
  if (/rain radar|cloud radar/.test(t)) return "radardown";
  if (k === "radar") return "sar";
  if (k === "radio" || /gnss|radio occultation|reflectometry/.test(t)) return "gnss";
  if (k === "microwave") return "dish";
  if (/solar|total sunlight|looks at the sun|x-ray/.test(t)) return "sun";
  if (/spectrometer|sounder|spectrograph|polarimet|radiometer/.test(t)) return "spectrometer";
  return "camera";
}

// Plain words for each symbol, for the caption.
const WORDS = {
  sar: "a long flat radar antenna that looks to the side",
  altimeter: "a dish that times radar echoes from straight below",
  scatterometer: "a radar dish that sweeps a wide strip",
  radardown: "a radar that looks straight down through cloud and rain",
  lidar: "a telescope that fires and catches laser pulses",
  gnss: "antennas that pick up navigation-satellite signals",
  ranging: "a link that measures the distance to a twin satellite",
  magnetometer: "magnetic sensors on a boom",
  dish: "a dish that collects the faint microwaves the Earth gives off",
  sun: "a sensor that looks at the Sun",
  inside: "a sensor inside the body that measures gravity",
  spectrometer: "a spectrometer that splits light into many narrow colours",
  camera: "a telescope that images the ground below",
};

export function schematicSVG({ name, color = "#4FD8C0", instruments = [] }) {
  const W = 480, H = 300;
  const below = [], side = [], top = [], inside = [];
  for (const inst of instruments.slice(0, 7)) {
    const g = glyphOf(inst);
    if (g === "sar" || g === "ranging" || g === "magnetometer") side.push({ inst, g });
    else if (g === "gnss" || g === "sun") top.push({ inst, g });
    else if (g === "inside") inside.push({ inst, g });
    else if (below.length < 5) below.push({ inst, g });
  }
  const bw = Math.max(140, 34 * below.length), bx = 170 - Math.max(0, bw - 140) / 2, by = 92, bh = 74;   // the body
  const parts = [];
  const label = (x, y, text, anchor = "middle") =>
    `<text x="${x}" y="${y}" text-anchor="${anchor}" class="sc-l">${esc(text)}</text>`;
  // Earth, below
  parts.push(`<path d="M0 ${H - 8} Q ${W / 2} ${H - 46} ${W} ${H - 8} L ${W} ${H} L 0 ${H} Z" class="sc-earth"/>`);
  parts.push(`<text x="${W - 12}" y="${H - 14}" text-anchor="end" class="sc-dim">Towards Earth</text>`);
  // solar wing, to the left
  const wx = Math.max(8, bx - 150);
  parts.push(`<line x1="${bx}" y1="${by + bh / 2}" x2="${wx + 128}" y2="${by + bh / 2}" class="sc-rod"/>`);
  parts.push(`<rect x="${wx}" y="${by + bh / 2 - 22}" width="128" height="44" class="sc-solar"/>`);
  for (let i = 1; i < 4; i++) parts.push(`<line x1="${wx + i * 32}" y1="${by + bh / 2 - 22}" x2="${wx + i * 32}" y2="${by + bh / 2 + 22}" class="sc-grid"/>`);
  parts.push(`<line x1="${wx}" y1="${by + bh / 2}" x2="${wx + 128}" y2="${by + bh / 2}" class="sc-grid"/>`);
  parts.push(label(wx + 64, by + bh / 2 + 40, "solar panel"));
  // body
  parts.push(`<rect x="${bx}" y="${by}" width="${bw}" height="${bh}" rx="3" class="sc-body"/>`);
  if (inside.length) {
    inside.forEach(({ inst }, i) => {
      const x = bx + bw / 2 - 30 + i * 8, y = by + 18 + i * 8;
      parts.push(`<rect x="${x}" y="${y}" width="60" height="30" rx="2" class="sc-inst" stroke="${color}" stroke-dasharray="3 2"/>`);
      parts.push(label(x + 30, y + 19, inst.acronym || inst.name));
    });
  } else parts.push(`<text x="${bx + bw / 2}" y="${by + bh / 2 + 4}" text-anchor="middle" class="sc-dim">body</text>`);

  // below the body: instruments that look down
  const n = below.length;
  below.forEach(({ inst, g }, i) => {
    const x = bx + (bw * (i + 1)) / (n + 1), y = by + bh;
    // labels spread wider than the body when there are many, on two rows
    const lx = n >= 4 ? 40 + ((W - 80) * (i + 0.5)) / n : x, ly = y + 62 + (n > 2 && i % 2 ? 16 : 0);
    const st = `stroke="${color}"`;
    if (g === "camera" || g === "spectrometer") {
      parts.push(`<path d="M${x - 9} ${y} h18 v14 h-18 z" class="sc-inst" ${st}/>`);
      if (g === "spectrometer") parts.push(`<line x1="${x - 5}" y1="${y + 16}" x2="${x + 5}" y2="${y + 16}" ${st} stroke-width="2"/>`);
      else parts.push(`<ellipse cx="${x}" cy="${y + 16}" rx="7" ry="2.5" class="sc-inst" ${st}/>`);
      parts.push(`<path d="M${x - 5} ${y + 19} L ${x - 26} ${y + 46} M${x + 5} ${y + 19} L ${x + 26} ${y + 46}" class="sc-beam" ${st}/>`);
    } else if (g === "lidar") {
      parts.push(`<path d="M${x - 7} ${y} h14 v18 h-14 z" class="sc-inst" ${st}/>`);
      parts.push(`<line x1="${x}" y1="${y + 18}" x2="${x}" y2="${y + 50}" class="sc-beam" ${st} stroke-dasharray="2 3"/>`);
    } else if (g === "altimeter" || g === "radardown") {
      parts.push(`<path d="M${x - 14} ${y + 4} Q ${x} ${y + 26} ${x + 14} ${y + 4}" class="sc-inst" ${st}/>`);
      parts.push(`<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 12}" ${st}/>`);
      parts.push(`<path d="M${x - 4} ${y + 22} L ${x - 8} ${y + 48} M${x + 4} ${y + 22} L ${x + 8} ${y + 48}" class="sc-beam" ${st}/>`);
    } else if (g === "scatterometer") {
      parts.push(`<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 12}" ${st}/>`);
      parts.push(`<ellipse cx="${x}" cy="${y + 16}" rx="13" ry="5" class="sc-inst" ${st}/>`);
      parts.push(`<path d="M${x - 10} ${y + 20} L ${x - 40} ${y + 48} M${x + 10} ${y + 20} L ${x + 40} ${y + 48}" class="sc-beam" ${st}/>`);
    } else {
      // a microwave dish, tilted to sweep a cone
      parts.push(`<line x1="${x}" y1="${y}" x2="${x}" y2="${y + 10}" ${st}/>`);
      parts.push(`<path d="M${x - 15} ${y + 8} Q ${x - 4} ${y + 30} ${x + 15} ${y + 22}" class="sc-inst" ${st}/>`);
      parts.push(`<path d="M${x - 6} ${y + 24} L ${x - 30} ${y + 48} M${x + 8} ${y + 26} L ${x + 30} ${y + 48}" class="sc-beam" ${st}/>`);
    }
    parts.push(`<line x1="${x}" y1="${y + 48}" x2="${lx}" y2="${ly - 12}" class="sc-lead"/>`);
    parts.push(label(lx, ly, inst.acronym || inst.name));
  });

  // to the side: imaging radar panels, ranging links, booms
  side.forEach(({ inst, g }, i) => {
    const y = by + 14 + i * 26, x = bx + bw;
    const st = `stroke="${color}"`;
    if (g === "sar") {
      parts.push(`<line x1="${x}" y1="${y + 6}" x2="${x + 10}" y2="${y + 6}" class="sc-rod"/>`);
      parts.push(`<rect x="${x + 10}" y="${y}" width="${W - x - 30}" height="12" class="sc-inst sc-panel" ${st}/>`);
      parts.push(`<path d="M${x + 60} ${y + 14} L ${x + 30} ${H - 40} M${x + 140} ${y + 14} L ${x + 110} ${H - 40}" class="sc-beam" ${st}/>`);
      parts.push(label(x + 18, y - 4, `${inst.acronym || inst.name}: radar antenna`, "start"));
    } else if (g === "ranging") {
      parts.push(`<path d="M${x} ${y + 2} l 18 -6 v 16 z" class="sc-inst" ${st}/>`);
      parts.push(`<line x1="${x + 20}" y1="${y + 4}" x2="${W - 10}" y2="${y + 4}" class="sc-beam" ${st} stroke-dasharray="6 4"/>`);
      parts.push(label(x + 26, y - 6, `${inst.acronym || inst.name}: link to its twin`, "start"));
    } else {
      parts.push(`<line x1="${x}" y1="${y + 6}" x2="${x + 110}" y2="${y + 6}" class="sc-rod"/>`);
      parts.push(`<circle cx="${x + 114}" cy="${y + 6}" r="5" class="sc-inst" ${st}/>`);
      parts.push(label(x + 126, y + 10, inst.acronym || inst.name, "start"));
    }
  });

  // on top: navigation-signal antennas and sun sensors, looking up and out
  top.forEach(({ inst, g }, i) => {
    const x = bx + 30 + i * 60, y = by;
    const st = `stroke="${color}"`;
    if (g === "gnss") {
      parts.push(`<rect x="${x - 10}" y="${y - 6}" width="20" height="6" class="sc-inst" ${st}/>`);
      parts.push(`<path d="M${x - 14} ${y - 14} q 14 -10 28 0 M${x - 22} ${y - 22} q 22 -16 44 0" class="sc-beam" ${st}/>`);
    } else {
      parts.push(`<rect x="${x - 7}" y="${y - 14}" width="14" height="14" class="sc-inst" ${st}/>`);
      parts.push(`<line x1="${x}" y1="${y - 14}" x2="${x}" y2="${y - 34}" class="sc-beam" ${st}/>`);
    }
    parts.push(label(x, y - 32 - (g === "gnss" ? 2 : 6), inst.acronym || inst.name));
  });

  parts.unshift(`<rect x="0" y="0" width="${W}" height="24" class="sc-band"/>`,
    `<text x="10" y="16" class="sc-warn">Schematic, not the real design</text>`);
  return `<svg viewBox="0 0 ${W} ${H}" class="schematic" role="img" aria-label="${esc(`Schematic of ${name}, not its real design: a plain body and solar panel with a symbol for each instrument it carries`)}">${parts.join("")}</svg>`;
}

// One sentence on what the drawing shows, for under it.
export function schematicWords(instruments) {
  const seen = new Set(), bits = [];
  for (const inst of instruments.slice(0, 6)) {
    const g = glyphOf(inst);
    if (seen.has(g)) continue;
    seen.add(g);
    bits.push(WORDS[g]);
  }
  return bits;
}
