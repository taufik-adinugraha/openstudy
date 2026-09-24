// What each satellite on /learn/orbits/ is FOR. Where it is comes from orbits.json,
// which ops/orbits refreshes daily; this file is keyed by the same catalogue numbers.
//
// Every claim here was checked against something, not remembered:
//   - which cases use which satellite: read from each case's pipeline/config.py
//     (forest-watch marks Sentinel-1 out of scope; jakarta-sinking's own radar run is
//     deferred, so neither is linked to Sentinel-1);
//   - crossing times quoted in the lesson: computed with SGP4 from the element sets of
//     2026-09-24, over a week of passes across Indonesia;
//   - who is still imaging: the Planetary Computer archive's latest scene per platform
//     (Sentinel-1A's last is 2026-06-29, so it is not drawn);
//   - who flies where relative to whom: orbital phase from the same element sets. 1C/1D
//     and Landsat 8/9 are each one plane, 180 degrees apart; the operational Sentinel-2
//     pair is 2B/2C (180 degrees), with 2A 37 degrees ahead of 2B; Suomi NPP and NOAA-20
//     are 82 minutes apart in planes 1.6 degrees apart, so no simple phasing is claimed.
//
// FAMILY IS WHAT IT SENSES, not what it is called. Three colours, because three is the
// most a categorical palette on this near-black ground can carry with every pair still
// distinguishable under colour-blindness (validated all-pairs, dark surface #0A0E0D and
// panel #121918). Names always appear in text, so colour is never the only cue.

export const FAMILIES = {
  light: { label: "Light and heat", color: "#1FA27A",
           blurb: "Records sunlight bouncing off the ground, and the heat the ground gives off." },
  radar: { label: "Radar", color: "#D95926",
           blurb: "Sends its own microwave pulses and times the echo, so darkness and cloud do not stop it." },
  air:   { label: "The air itself", color: "#3987E5",
           blurb: "Measures gases and fine particles by the colours of sunlight they absorb." },
};

// Case links go to each case's plain-language page: the reader who arrives here is the
// reader that page was written for.
const CASE = {
  rice:        { href: "/rice/plain/",        title: "Java's rice harvest, read from radar" },
  forest:      { href: "/forest/plain/",      title: "A clearing alert near a palm oil mill" },
  poverty:     { href: "/poverty/plain/",     title: "Can you see poverty from space?" },
  haze:        { href: "/haze/plain/",        title: "Who caused the haze?" },
  airquality:  { href: "/airquality/plain/",  title: "Is the air where you live being measured?" },
  nightlights: { href: "/nightlights/plain/", title: "Is your night getting brighter?" },
};

// swath: width of the strip imaged on one pass, km. offset: for side-looking radar, the
// strip's near and far edges measured from the point directly below, to the RIGHT of the
// direction of flight. Sentinel-1's interferometric wide mode spans incidence angles of
// 29.1-46.0 degrees, which from 693 km up puts the strip roughly 350-600 km to one side.
// daylightOnly: instruments that need the sun. They switch off on the night side, and
// the globe shows that rather than painting a strip nobody recorded.
export const SATELLITES = {
  62261: { name: "Sentinel-1C", group: "Sentinel-1 radar", family: "radar", instrument: "C-band radar",
           swath: 250, offset: [350, 600], daylightOnly: false,
           detail: "One of Europe's radar pair. It looks sideways: pointed straight down, echoes from left and right would arrive together and could not be told apart.",
           cases: ["rice"] },
  66315: { name: "Sentinel-1D", group: "Sentinel-1 radar", family: "radar", instrument: "C-band radar",
           swath: 250, offset: [350, 600], daylightOnly: false,
           detail: "The other half of the radar pair, in the same orbit as 1C and half a lap behind it.",
           cases: ["rice"] },
  40697: { name: "Sentinel-2A", group: "Sentinel-2", family: "light", instrument: "13-band camera, 10 m detail",
           swath: 290, daylightOnly: true,
           detail: "The oldest of three, launched in 2015 and still imaging, about ten minutes ahead of 2B.",
           cases: ["forest", "poverty", "rice"] },
  42063: { name: "Sentinel-2B", group: "Sentinel-2", family: "light", instrument: "13-band camera, 10 m detail",
           swath: 290, daylightOnly: true,
           detail: "Flies half an orbit from 2C. As a pair they come back over the same place every five days.",
           cases: ["forest", "poverty", "rice"] },
  60989: { name: "Sentinel-2C", group: "Sentinel-2", family: "light", instrument: "13-band camera, 10 m detail",
           swath: 290, daylightOnly: true,
           detail: "The newest of three, launched September 2024, half an orbit from 2B.",
           cases: ["forest", "poverty", "rice"] },
  39084: { name: "Landsat 8", group: "Landsat", family: "light", instrument: "Camera, 30 m detail",
           swath: 185, daylightOnly: true,
           detail: "Part of the longest continuous record of Earth's surface, which began in 1972.",
           cases: ["forest"] },
  49260: { name: "Landsat 9", group: "Landsat", family: "light", instrument: "Camera, 30 m detail",
           swath: 185, daylightOnly: true,
           detail: "Half an orbit from Landsat 8 in the same orbit, so together they revisit every eight days.",
           cases: ["forest"] },
  42969: { name: "Sentinel-5P", group: "Sentinel-5P", family: "air", instrument: "Spectrometer (TROPOMI)",
           swath: 2600, daylightOnly: true,
           detail: "Splits sunlight into a detailed spectrum to find the gases and smoke it passed through.",
           cases: ["haze"] },
  37849: { name: "Suomi NPP", group: "VIIRS", family: "light", instrument: "VIIRS, wide-view imager",
           swath: 3040, daylightOnly: false,
           detail: "Covers most of Indonesia in one strip. Finds fires by their heat and towns by their lights.",
           cases: ["haze", "airquality", "nightlights", "poverty"] },
  43013: { name: "NOAA-20", group: "VIIRS", family: "light", instrument: "VIIRS, wide-view imager",
           swath: 3040, daylightOnly: false,
           detail: "Carries a second VIIRS on the same early-afternoon schedule as Suomi NPP.",
           cases: ["nightlights", "poverty"] },
  25994: { name: "Terra", group: "MODIS", family: "light", instrument: "MODIS, wide-view imager",
           swath: 2330, daylightOnly: false,
           detail: "Launched 1999. Built to cross the equator at 10:30; now drifting earlier.",
           cases: ["haze", "rice"] },
  27424: { name: "Aqua", group: "MODIS", family: "light", instrument: "MODIS, wide-view imager",
           swath: 2330, daylightOnly: false,
           detail: "Launched 2002. Built to cross at 13:30; now drifting later.",
           cases: ["haze", "rice"] },
  41836: { name: "Himawari-9", group: "Himawari", family: "light", instrument: "Weather imager, whole disc",
           swath: null, daylightOnly: false, geostationary: true,
           detail: "Japan's weather satellite. Photographs this entire half of the planet every ten minutes.",
           cases: [] },
};

// Display order for the picker: by family, then the way a reader would group them --
// sibling satellites together, newest-generation instruments first. Object keys that
// look like integers iterate in numeric order, which put Terra first and scattered the
// Sentinel-2s, so the order is stated rather than inherited.
export const ORDER = [40697, 42063, 60989, 39084, 49260, 37849, 43013, 25994, 27424, 41836,
                      62261, 66315, 42969];

export function casesFor(id) {
  return (SATELLITES[id]?.cases ?? []).map((k) => CASE[k]).filter(Boolean);
}
export { CASE };
