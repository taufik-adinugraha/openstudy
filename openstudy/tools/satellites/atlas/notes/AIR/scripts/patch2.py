import json, os
SCR = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad"
p = os.path.join(SCR, "parts", "AIR.json")
d = json.load(open(p))
R = {r["id"]: r for r in d["instruments"]}
s = R["sage-iii"]
for src in s["sources"]:
    if src["url"] == "https://sage.nasa.gov/":
        src["quote"] = "SAGE III and INSPYRE Assess PyroCb‑Driven Stratospheric Smoke Injection from 2026 Wildfires ... SAGE III Instrument Detects Stratospheric Effects of Indonesian Volcanic Eruption"
a = R["ace-fts"]
for src in a["sources"]:
    if "Kigali" in src["quote"]:
        src["quote"] = ("While the international community was making efforts to eliminate CFCs, new products were introduced to replace them: hydrofluorocarbons (HFCs), which are powerful greenhouse gases. "
                        "To curb the growing concentration of HFCs in the atmosphere, the Kigali Amendment was made to the Montreal Protocol in order to limit HFC emissions. ... "
                        "It was used to observe the injection of aerosols into the stratosphere by the 2019–20 Australian bushfires. ... The eruption of the Hunga Tonga volcano on January 15, 2022, was so powerful that a large amount of material was injected into the stratosphere. "
                        "SCISAT observations were used to estimate the quantity of water vapour injected into the stratosphere and to monitor the situation.")
mae = R["maestro"]
mae["infer"] = ("Height profiles of ozone, nitrogen dioxide and the haze of aerosol and thin cloud, taken at the same moments and along the same line of sight as ACE-FTS. "
                "It also gives a water vapour product. Profiles are few, one per sunrise or sunset.")
e = R["uvsq-ers"]
e["infer"] = ("How much sunlight the Earth reflects and how much heat it sends to space, the two sides of the planet's energy budget. "
              "Its very wide view gives regional averages rather than detailed maps.")
u = R["uvsq-spectrometer"]
u["infer"] = ("Carbon dioxide and methane measured by a spectrometer that fits in a 10 cm cube, aiming at about 1 to 2 ppm for carbon dioxide. "
              "Access to its data is restricted.")
d["inventory_contradictions"] = [
  {"satellite": "sentinel-5p", "field": "sensors[TROPOMI].bands_or_frequency",
   "inventory_says": "NIR 710-775 nm",
   "source_says": "the near-infrared bands cover 675-725 nm and 725-775 nm",
   "url": "https://sentiwiki.copernicus.eu/web/s5p-products",
   "quote": "L1B_RA_BD5 | NIR | 675 - 725 | Radiance product band 5 | L1B_RA_BD6 | 725 - 775 | Radiance product band 6"},
  {"satellite": "gosat-2", "field": "sensors[TANSO-CAI-2].swath_km",
   "inventory_says": "1000",
   "source_says": "920 km",
   "url": "https://www.gosat-2.nies.go.jp/about/spacecraft_and_instruments/",
   "quote": "| Spatial Resolution | 460 m | 920m | 460 m | 920m | Swath | 920 km"},
  {"satellite": "gosat-2", "field": "sensors[TANSO-CAI-2].resolution_m",
   "inventory_says": "500 (0.5 km in most bands, 1.0 km in 1.63 um)",
   "source_says": "460 m, and 920 m in the shortwave-infrared bands",
   "url": "https://www.gosat-2.nies.go.jp/about/spacecraft_and_instruments/",
   "quote": "| Spatial Resolution | 460 m | 920m | 460 m | 920m | Swath | 920 km"},
  {"satellite": "scisat", "field": "sensors[ACE-FTS].bands_or_frequency",
   "inventory_says": "2-13 um at 0.02 cm-1 resolution",
   "source_says": "2.2 to 13.3 µm (750-4400 cm-1) at 0.02 cm-1",
   "url": "https://uwaterloo.ca/atmospheric-chemistry-experiment/instruments/ace-fts",
   "quote": "It is a high spectral resolution (0.02 cm-1) Fourier Transform Spectrometer (FTS) operating from 2.2 to 13.3 µm (750-4400 cm-1)"},
  {"satellite": "odin", "field": "sensors[OSIRIS].bands_or_frequency",
   "inventory_says": "0.28-0.80 um",
   "source_says": "spectrograph 274 nm to 810 nm",
   "url": "https://research-groups.usask.ca/osiris/",
   "quote": "The OSIRIS spectrograph measures from 274 nm to 810 nm with a single line of sight that is scanned through a range of tangent altitudes."},
  {"satellite": "sage-iii-iss", "field": "sensors[SAGE III].bands_or_frequency",
   "inventory_says": "nine spectral regions between 290 and 1550 nm",
   "source_says": "280 nm to 1040 nm, plus a channel at 1550 nm",
   "url": "https://sage.nasa.gov/missions/about-sage-iii-meteor-3m/",
   "quote": "The new detector design enhances the measurement capability to provide atmospheric spectral coverage from 280 nm to 1040 nm, with a spectral resolution of about 1.2 nm, plus a channel at 1550 nm for separating aerosols and clouds, and for measuring larger aerosols."}
]
d["notes"] = (
  "All 19 instruments done (15 R + 4 O). "
  "Band counts: TROPOMI 8 rests on KNMI's product names L1B_RA_BD1 through L1B_RA_BD8 plus SentiWiki's '4 spectrometers, each electronically split in two bands'; TANSO-FTS-2's 5 rests on NIES's band labels 'Band 1, 2, and 3' / 'Band 4 and 5'; MicroCarb's 4 is stated by CNES ('four spectral bands'). "
  "MLS, SAGE III, ACE-FTS, OSIRIS, SMR and the UVSQ instruments have no stated band count, so 'bands' is null. "
  "SAGE III's spectral range comes from NASA's SAGE III instrument description on the Meteor-3M page (same instrument design as the ISS unit). "
  "MLS: NASA JPL says the 190 GHz receiver is duty-cycled since May 2024 (per_satellite note); the status of the 2.5 THz (OH) receiver was not checked. "
  "MicroCarb is listed 'upcoming' in the inventory while CNES's page says 'Status | In operation'; that is a list decision (no public data yet), not changed here. "
  "UVSQ-Sat NG facts rest only on the CEOS handbook (instrument status 'Being developed', mission 'Commissioning'); no LATMOS page or paper could be read (MDPI blocks curl). "
  "Tanager: Planet docs give about 426 bands and 380-2500 nm; Carbon Mapper and CEOS give 400-2500 nm and an 18.6-24.2 km swath. "
  "The shared WebSearch budget ran out partway through; later sources were found from known agency URLs and the CEOS handbook index."
)
tmp = p + ".tmp"
json.dump(d, open(tmp, "w"), indent=2, ensure_ascii=False)
os.replace(tmp, p)
print("ok")
