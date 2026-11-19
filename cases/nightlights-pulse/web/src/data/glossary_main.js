/**
 * The words of the night-lights main page, in plain language, beside the site-wide glossary (glossary.js, which
 * ops/glossary manages and this file never edits). An entry is shown only when the page uses one of its names; an entry
 * here takes the place of the shared entry it names in `replaces`, and DROP lists shared entries the page's text matches
 * by accident and that explain nothing it says (NOAA is on the page only as the publisher of the elevation data). No
 * definition uses another term that needs defining, and none states a figure: the two that need one, colour temperature
 * and sky brightness, take the source record's own sentence, which the page passes in from context.json (`record`).
 */
const MAIN = {
  blackmarble: { term: "Black Marble", names: ["Black Marble"], replaces: ["Black Marble"],
    plain: "NASA's maps of the Earth at night: how much light each patch of ground sends up, measured by satellite and cleaned of moonlight and cloud. This page reads them month by month, year by year and, for Nyepi, night by night." },
  skyglow: { term: "skyglow", names: ["skyglow", "sky glow", "added glow"],
    plain: "The glow of the whole night sky where artificial light shining upward is scattered back down by the air. It is what hides the stars, far beyond the lamps that cause it." },
  magnitude: { term: "magnitude (mag/arcsec²)", names: ["magnitude", "magnitudes", "mag/arcsec²"], record: "magnitude",
    plain: "The astronomers' scale for how bright the night sky is, in magnitudes per square arcsecond. It runs the other way from brightness: the bigger the number, the darker the sky." },
  kelvin: { term: "kelvin (K), colour temperature", names: ["kelvin", "colour temperature", /\d\s?K\b/], record: "kelvin",
    plain: "Colour temperature, in kelvin (K), describes the colour of a light. Lower numbers mean warmer-looking light with less blue in it." },
  gasflare: { term: "gas flare", names: ["gas flare", "gas flares", "gas flames", "flares"],
    plain: "A flame that burns off unwanted gas at an oil or gas field, day and night. From space it is a bright, steady light with no town under it, so the study takes the flares it knows of out of the light record." },
  pln: { term: "PLN", names: ["PLN"],
    plain: "Perusahaan Listrik Negara, Indonesia's state power company, which runs the grid. A home can have electricity without PLN: from a village generator, a solar kit or another supplier. On this page, a home \"on PLN\" is one where PLN's electricity is the main source of lighting, as BPS's household survey asks it." },
  regency: { term: "regency and city (kabupaten and kota)", names: ["regency", "regencies", "kabupaten", "kota"], replaces: ["regency"],
    plain: "The areas each province is divided into: a regency (kabupaten) is mostly rural, a city (kota) is a town with its own government. Indonesia publishes most of its statistics for each of them, and this page counts the two kinds together." },
  nanometre: { term: "nanometre", names: ["nanometre", "nanometres"], replaces: ["nm, µm and GHz"],
    plain: "A millionth of a millimetre, the unit for the wavelength of light. Blue light has shorter waves than red; the satellite behind this page cannot see the shortest, which is where white LEDs give out much of theirs." },
  susenas: { term: "Susenas", names: ["Susenas"], replaces: ["Susenas"],
    plain: "Indonesia's national household survey, run by BPS. BPS asks each household its main source of lighting. On this page the survey gives the share of homes that use electricity in each regency, and in each province the share whose main source of lighting is electricity and the share for which it is PLN's electricity." },
  grdp: { term: "GRDP (PDRB)", names: ["GRDP", "PDRB"], replaces: ["GRDP / PDRB"],
    plain: "Gross regional domestic product: the size of a regency's or province's economy in a year, as BPS measures it. \"Real\" means at constant prices, so its growth is growth in goods and services, not in prices." },
};
// shared entries the page's text matches by accident
const DROP = ["NOAA", "Palma ratio"];

const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const uses = (text, name) => (name instanceof RegExp ? name.test(text)
  : new RegExp(`(?<![A-Za-z])${esc(name)}(?![A-Za-z])`, name === name.toLowerCase() ? "i" : "").test(text));
const flat = (x) => (Array.isArray(x) ? x.flatMap(flat) : typeof x === "string" ? [x] : []);
const lower = (s) => String(s).toLowerCase();

/**
 * This page's terms that the text uses, taking the place of the shared entries they replace, then the shared entries
 * left, sorted by term. `textParts` is the page's source and every sentence it builds, as strings or nested arrays of
 * strings; `shared` is glossaryFor's result; `records` holds a record's own sentence for an entry that names a `record`.
 */
export function mainGlossaryFor(textParts, shared, records = {}) {
  const text = flat(textParts).join(" ").replace(/\s+/g, " ");
  const own = Object.values(MAIN).filter((e) => e.names.some((n) => uses(text, n)))
    .map((e) => ({ term: e.term, plain: (e.record && records[e.record]) || e.plain, replaces: e.replaces ?? [] }));
  const taken = new Set([...own.flatMap((g) => [g.term, ...g.replaces]), ...DROP].map(lower));
  const rest = shared.filter((g) => !taken.has(lower(g.term)));
  return [...own.map(({ term, plain }) => ({ term, plain })), ...rest].sort((a, b) => a.term.localeCompare(b.term));
}
