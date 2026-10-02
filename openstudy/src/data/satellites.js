// What each satellite on /learn/orbits/ is FOR. Where it is comes from orbits.json,
// which ops/orbits refreshes daily; this file is keyed by the same catalogue numbers.
//
// Every claim here was checked against something, not remembered:
//   - which cases use which satellite: read from each case's pipeline/config.py
//     (forest-watch marks Sentinel-1 out of scope; jakarta-sinking's own radar run is
//     deferred, so neither is linked to Sentinel-1). Checked again 2026-10-02 for the
//     newer cases: rice-asean reads Sentinel-1C and 1D (its monitor record counts scenes
//     by platform: An Giang on both, Karawang on 1D); air-asean reads VIIRS fire detections
//     from Suomi NPP only (FIRMS VIIRS_SNPP_SP and _NRT); gdp-crosscheck reads no satellite
//     data; el-nino-rice's sea-temperature map is NOAA OISST v2.1, whose satellite input since
//     October 2021 is NOAA's ACSPO SST, "~5" satellites with AVHRR and VIIRS (ncei.noaa.gov
//     OISST page, and the file headers: "Satellite data: ... NOAA ACSPO SST"); ACSPO's LEO
//     products draw on VIIRS on Suomi NPP, NOAA-20 and NOAA-21 and AVHRR on MetOp-B and C
//     (PO.DAAC L3S_LEO_DY-STAR-v2.81), so El Nino is linked to those, through that map;
//   - crossing times quoted in the lesson: computed with SGP4 from the element sets of
//     2026-09-24, over a week of passes across Indonesia;
//   - who is still imaging: the Planetary Computer archive's latest scene per platform
//     (Sentinel-1A's last is 2026-06-29, so it is not drawn);
//   - who flies where relative to whom: orbital phase from the same element sets. 1C/1D
//     and Landsat 8/9 are each one plane, 180 degrees apart; the operational Sentinel-2
//     pair is 2B/2C (180 degrees), with 2A 37 degrees ahead of 2B; Suomi NPP and NOAA-20
//     are 82 minutes apart in planes 1.6 degrees apart, so no simple phasing is claimed.
//
//   - who owns and who flies each one, launch dates and status: the agencies' own pages
//     (esa.int, eu-space.europa.eu, copernicus.eu, defence-industry-space.ec.europa.eu,
//     dataspace.copernicus.eu, usgs.gov, nasa.gov, science.nasa.gov, noaa.gov, nesdis.noaa.gov,
//     jma.go.jp), cross-checked against WMO OSCAR, 2026-09-25. The EU owns the Sentinels and
//     ESA develops and flies them; no source states EU ownership of Sentinel-5P (ESA and the
//     Netherlands Space Office developed it), and NASA handed Landsat 8's operations, not its
//     ownership, to USGS, so both are worded accordingly. Launch dates are UTC.
//   - Suomi NPP's end: NOAA OSPO notice of 2026-10-01 18:28 UTC (ospo.noaa.gov MSG_20261001_1828),
//     which moved the date from 1 to 2 November because 1 November is a Sunday. NASA's
//     Earthdata alert (last updated 2026-09-25) still says 1 November; NOAA flies the
//     satellite and its notice is the later one.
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
  riceasean:   { href: "/riceasean/plain/",   title: "Rice Season Watch: when the rains start in five rice regions" },
  airasean:    { href: "/airasean/plain/",    title: "Air across ASEAN: estimating daily PM2.5 beyond Thailand" },
  elnino:      { href: "/elnino/plain/",      title: "El Niño and Indonesia's rice: the sea-temperature map" },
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
           owner: "European Union (Copernicus)", operator: "ESA", launched: "2024-12-05",
           cases: ["rice", "riceasean"] },
  66315: { name: "Sentinel-1D", group: "Sentinel-1 radar", family: "radar", instrument: "C-band radar",
           swath: 250, offset: [350, 600], daylightOnly: false,
           detail: "The other half of the radar pair, in the same orbit as 1C and half a lap behind it.",
           owner: "European Union (Copernicus)", operator: "ESA", launched: "2025-11-04",
           status: "Fully operational since May 2026; it replaces Sentinel-1A.",
           cases: ["rice", "riceasean"] },
  40697: { name: "Sentinel-2A", group: "Sentinel-2", family: "light", instrument: "13-band camera, 10 m detail",
           swath: 290, daylightOnly: true,
           detail: "The oldest of three, launched in 2015 and still imaging, about ten minutes ahead of 2B.",
           owner: "European Union (Copernicus)", operator: "ESA", launched: "2015-06-23",
           status: "Replaced by Sentinel-2C in January 2025; still imaging on an extension to the end of 2026.",
           cases: ["forest", "poverty", "rice"] },
  42063: { name: "Sentinel-2B", group: "Sentinel-2", family: "light", instrument: "13-band camera, 10 m detail",
           swath: 290, daylightOnly: true,
           detail: "Flies half an orbit from 2C. As a pair they come back over the same place every five days.",
           owner: "European Union (Copernicus)", operator: "ESA", launched: "2017-03-07",
           cases: ["forest", "poverty", "rice"] },
  60989: { name: "Sentinel-2C", group: "Sentinel-2", family: "light", instrument: "13-band camera, 10 m detail",
           swath: 290, daylightOnly: true,
           detail: "The newest of three, launched September 2024, half an orbit from 2B.",
           owner: "European Union (Copernicus)", operator: "ESA", launched: "2024-09-05",
           cases: ["forest", "poverty", "rice"] },
  39084: { name: "Landsat 8", group: "Landsat", family: "light", instrument: "Camera, 30 m detail",
           swath: 185, daylightOnly: true,
           detail: "Part of the longest continuous record of Earth's surface, which began in 1972.",
           owner: "NASA and USGS, jointly (United States)", operator: "USGS", launched: "2013-02-11",
           cases: ["forest"] },
  49260: { name: "Landsat 9", group: "Landsat", family: "light", instrument: "Camera, 30 m detail",
           swath: 185, daylightOnly: true,
           detail: "Half an orbit from Landsat 8 in the same orbit, so together they revisit every eight days.",
           owner: "USGS (United States)", operator: "USGS", launched: "2021-09-27",
           cases: ["forest"] },
  42969: { name: "Sentinel-5P", group: "Sentinel-5P", family: "air", instrument: "Spectrometer (TROPOMI)",
           swath: 2600, daylightOnly: true,
           detail: "Splits sunlight into a detailed spectrum to find the gases and smoke it passed through.",
           owner: "EU Copernicus programme, developed by ESA with the Netherlands", operator: "ESA", launched: "2017-10-13",
           cases: ["haze"] },
  37849: { name: "Suomi NPP", group: "VIIRS", family: "light", instrument: "VIIRS, wide-view imager",
           swath: 3040, daylightOnly: false,
           detail: "Covers most of Indonesia in one strip. Finds fires by their heat and towns by their lights.",
           owner: "NASA and NOAA (United States)", operator: "NOAA", launched: "2011-10-28",
           status: "NOAA stops delivering its data at 13:00 UTC on 2 November 2026 and points users to NOAA-21 and NOAA-20.",
           cases: ["haze", "airquality", "nightlights", "poverty", "airasean", "elnino"] },
  43013: { name: "NOAA-20", group: "VIIRS", family: "light", instrument: "VIIRS, wide-view imager",
           swath: 3040, daylightOnly: false,
           detail: "Carries a second VIIRS on the same early-afternoon schedule as Suomi NPP.",
           owner: "NOAA (United States)", operator: "NOAA", launched: "2017-11-18",
           cases: ["nightlights", "poverty", "elnino"] },
  25994: { name: "Terra", group: "MODIS", family: "light", instrument: "MODIS, wide-view imager",
           swath: 2330, daylightOnly: false,
           detail: "Launched 1999. Built to cross the equator at 10:30; now drifting earlier.",
           owner: "NASA (United States), with instruments from Japan and Canada", operator: "NASA", launched: "1999-12-18",
           status: "NASA expects its science to end in February 2027.",
           cases: ["haze", "rice"] },
  27424: { name: "Aqua", group: "MODIS", family: "light", instrument: "MODIS, wide-view imager",
           swath: 2330, daylightOnly: false,
           detail: "Launched 2002. Built to cross at 13:30; now drifting later.",
           owner: "NASA (United States), with Japan and Brazil", operator: "NASA", launched: "2002-05-04",
           status: "NASA expects its science to end in September 2027.",
           cases: ["haze", "rice"] },
  41836: { name: "Himawari-9", group: "Himawari", family: "light", instrument: "Weather imager, whole disc",
           swath: null, daylightOnly: false, geostationary: true,
           detail: "Japan's weather satellite. Photographs this entire half of the planet every ten minutes.",
           owner: "Japan Meteorological Agency", operator: "JMA, through its contractor HOPE", launched: "2016-11-02",
           status: "Japan's main weather satellite since December 2022; Himawari-8 stood in from October to November 2025.",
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
