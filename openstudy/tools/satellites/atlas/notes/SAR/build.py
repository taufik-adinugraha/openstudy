"""Scratch builder for parts/SAR.json (batch SAR). Run: python3 -I build.py OUTFILE"""
import json
import sys

READ = "2026-10-10"


def src(url, publisher, kind, quote, via=None):
    d = {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": READ}
    if via:
        d["via"] = via
    return d


def radar(band, freq, unit, text, srcs, wl=None):
    return {"kind": "radar", "bands": None, "range": None, "unit": None,
            "radar_band": band, "centre_frequency": freq, "frequency_unit": unit,
            "wavelength": wl, "wavelength_unit": "cm" if wl is not None else None,
            "text": text, "src": srcs}


# ---------------------------------------------------------------- URLs
JPL_RADARS = "https://nisar.jpl.nasa.gov/mission/observatory/radars/"
NISAR_HB = "https://assets.science.nasa.gov/content/dam/science/missions/nisar/nisar-jpl/pdf/NISAR_FINAL_9-6-19.pdf"
ASF_NISAR = "https://nisar-docs.asf.alaska.edu/nisar-intro"
NRSC_NISAR = "https://bhoonidhi.nrsc.gov.in/NISAR/"
ISRO_NISAR = "https://www.isro.gov.in/ISRO_EN/NISARS_Band_SAR_Data_Products_Release.html"
CEOS = "https://database.eohandbook.com/database/instrumentsummary.aspx?instrumentID="
BIO_DESC = "https://earth.esa.int/eogateway/missions/biomass/description"
BIO_IMG = "https://esa.int/ESA_Multimedia/Images/2025/02/Biomass_on_forests"
BIO_FACTS = "https://www.esa.int/Applications/Observing_the_Earth/FutureEO/Biomass/Facts_and_figures"
S1 = "https://sentiwiki.copernicus.eu/web/s1-mission"
S1A_END = "https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-1/Time_to_say_goodbye_to_Sentinel-1A"
PALSAR = "https://www.eorc.jaxa.jp/ALOS/en/alos/sensor/palsar_e.htm"
AVNIR2 = "https://www.eorc.jaxa.jp/ALOS/en/alos/sensor/avnir2_e.htm"
PRISM = "https://www.eorc.jaxa.jp/ALOS/en/alos/sensor/prism_e.htm"
ALOS = "https://www.eorc.jaxa.jp/ALOS/en/alos/a1_about_e.htm"
ALOS_END = "https://global.jaxa.jp/press/2011/05/20110512_daichi_e.html"
A2_SENSOR = "https://www.eorc.jaxa.jp/ALOS/en/alos-2/a2_sensor_e.htm"
A2_ABOUT = "https://www.eorc.jaxa.jp/ALOS/en/alos-2/a2_about_e.htm"
A2_APPX = "https://www.eorc.jaxa.jp/AMSR/news/pdf/APPENDIX4_ALOS-2.pdf"
CSA_COMP = "https://www.asc-csa.gc.ca/eng/satellites/radarsat/technical-features/radarsat-comparison.asp"
CSA_CHAR = "https://www.asc-csa.gc.ca/eng/satellites/radarsat/technical-features/characteristics.asp"
CSA_RCM = "https://www.asc-csa.gc.ca/eng/satellites/radarsat/what-is-rcm.asp"
CSA_RS1 = "https://www.asc-csa.gc.ca/eng/satellites/radarsat1/what-is-radarsat1.asp"
ESA_RS = "https://earth.esa.int/eogateway/missions/radarsat"
ESA_RS_DESC = "https://earth.esa.int/eogateway/missions/radarsat/description"
ASF_SEASAT = "https://asf.alaska.edu/data-sets/sar-data-sets/seasat/"
NSSDC_SEASAT_SAR = "https://nssdc.gsfc.nasa.gov/nmc/experiment/display.action?id=1978-064A-02"
ERS_SAR = "https://earth.esa.int/eogateway/instruments/sar-ers"
ERS_SAR_DESC = "https://earth.esa.int/eogateway/instruments/sar-ers/description"
ERS_WS_DESC = "https://earth.esa.int/eogateway/instruments/ws/description"
ERS_MISSION = "https://earth.esa.int/eogateway/missions/ers"
ERS_DESC = "https://earth.esa.int/eogateway/missions/ers/description"
ASAR_DESC = "https://earth.esa.int/eogateway/instruments/asar/description"

NASA_JPL = "NASA / JPL (NISAR mission site)"
NASA_HB = "NASA / JPL (NISAR Science Users' Handbook, 2019)"
ASF = "NASA / Alaska Satellite Facility DAAC"
NRSC = "ISRO / NRSC (Bhoonidhi NISAR page)"
ISRO = "ISRO"
CEOSP = "CEOS EO Handbook"
ESA_EO = "ESA (Earth Online eoGateway)"
ESA = "ESA"
SENTI = "ESA / Copernicus (SentiWiki)"
JAXA = "JAXA / EORC"
CSA = "Canadian Space Agency"

instruments = []

# ================================================================ NISAR L-SAR
instruments.append({
    "id": "nisar-l-sar", "acronym": "L-SAR", "name": "NISAR L-band Synthetic Aperture Radar",
    "satellites": ["nisar"],
    "type": "imaging radar, L-band",
    "measures": "How strongly the ground, ice and forests send back the satellite's own radar pulses, and tiny changes in their distance between passes; its 24 cm waves work day and night, through cloud and partly through tree canopies.",
    "spectrum": radar("L", 1.257, "GHz",
                      "L-band, centre frequency 1.257 GHz (wavelength 24 cm); sends and receives both horizontal and vertical polarisation",
                      [3, 2], wl=24),
    "ground_detail": {"best": "2 x 7", "typical": None, "unit": "m",
                      "text": "7 m along the track; 2 to 8 m across it, depending on the mode",
                      "src": [0, 4]},
    "swath": {"km": 242, "text": "242 km", "src": [0]},
    "revisit": {"text": "repeats its track every 12 days, covering the whole globe in each cycle",
                "scope": "one satellite", "src": [1]},
    "per_satellite": [],
    "infer": "How much the ground rises or sinks, down to a few millimetres a year, from earthquakes, volcanoes or groundwater pumping. How fast glaciers and ice sheets move. How much wood forests hold, where forest is lost, and which fields are crops or flooded.",
    "sources": [
        src(JPL_RADARS, NASA_JPL, "agency",
            "The L-SAR is capable of 242-kilometer swaths with 7-meter resolution along track (the direction of travel) and 2- to 8-m resolution cross-track, depending on the viewing mode."),
        src(JPL_RADARS, NASA_JPL, "agency",
            "The NISAR system comprises a dual frequency, fully polarimetric radar, with an imaging swath greater than 150 miles (240 km). This design permits complete global coverage every 12-days"),
        src(JPL_RADARS, NASA_JPL, "agency",
            "The focus of NASA's science goals for NISAR is the 24-cm-wavelength, side-looking, fully polarimetric, interferometric L-SAR supplied by JPL."),
        src(NISAR_HB, NASA_HB, "agency",
            "PARAMETERS S-BAND L-BAND Frequency 3.2 GHz ± 37.5 MHz 1.257 GHz ± 40 MHz"),
        src(ASF_NISAR, ASF, "agency",
            "The L-SAR instrument operates at a wavelength of 24 cm. Most L-band acquisitions have a swath width of about 240 km, an along-track resolution of 7 m, and a cross-track resolution of 2 to 8 m (depending on mode)."),
        src(CEOS + "1526", CEOSP, "ceos",
            "Resolution 10m resolution [Best Resolution: 10m] Swath 240 km (12-day repeat and global coverage) [Max Swath: 240 km]"),
        src(CEOS + "1526", CEOSP, "ceos", "Waveband Microwave: 1.25 GHz"),
        src(JPL_RADARS, NASA_JPL, "agency",
            "the L-SAR data can be used to produce repeat-pass interferograms sensitive to large-scale land deformation rates as small as 4 mm/year"),
        src(NISAR_HB, NASA_HB, "agency",
            "NISAR will serve to estimate above ground biomass, identify croplands and inundated extent, and detect forest disturbances."),
    ],
    "disagreements": [
        {"field": "spectrum", "values": [{"text": "1.257 GHz", "src": [3]}, {"text": "1.25 GHz", "src": [6]}],
         "show": "1.257 GHz", "why": "The mission handbook gives the centre frequency to more figures; the other value is the same rounded."},
        {"field": "ground_detail", "values": [{"text": "7 m along track, 2 to 8 m across track by mode", "src": [0, 4]},
                                              {"text": "10 m", "src": [5]}],
         "show": "7 m along track, 2 to 8 m across track by mode",
         "why": "The JPL instrument page and the NASA data centre agree and give the mode-by-mode values; 10 m is a single summary figure."},
        {"field": "swath", "values": [{"text": "242 km", "src": [0]}, {"text": "240 km", "src": [5]}],
         "show": "242 km", "why": "JPL built the radar and states 242 km; 240 km is a rounded figure (JPL itself writes 240 km next to 150 miles)."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ NISAR S-SAR
instruments.append({
    "id": "nisar-s-sar", "acronym": "S-SAR", "name": "NISAR S-band Synthetic Aperture Radar",
    "satellites": ["nisar"],
    "type": "imaging radar, S-band",
    "measures": "How strongly the ground, crops, coasts and ice send back the satellite's own radar pulses, at a shorter wavelength than NISAR's L-band radar; it works day and night and through cloud.",
    "spectrum": radar("S", 3.2, "GHz",
                      "S-band, centre frequency 3.2 GHz (wavelength 9.4 cm)",
                      [0, 1], wl=9.4),
    "ground_detail": {"best": "2 x 6", "typical": None, "unit": "m",
                      "text": "6 m along the track; 2 to 25 m across it (measured along the radar's line of sight), depending on the mode",
                      "src": [3]},
    "swath": {"km": 242, "text": "242 km, through the same reflector as the L-band radar", "src": [4]},
    "revisit": {"text": "repeats its track every 12 days; it records mostly over India and over chosen sites elsewhere",
                "scope": "one satellite", "src": [5, 2, 9]},
    "per_satellite": [],
    "infer": "Soil moisture, crop growth, flooding and coastal change, mostly across India. Himalayan glaciers, landslides and mangroves. Used together with the L-band radar, it helps tell different surfaces and kinds of vegetation apart.",
    "sources": [
        src(NISAR_HB, NASA_HB, "agency",
            "PARAMETERS S-BAND L-BAND Frequency 3.2 GHz ± 37.5 MHz 1.257 GHz ± 40 MHz"),
        src(JPL_RADARS, NASA_JPL, "agency",
            "The NISAR spacecraft will accommodate two fully capable synthetic aperture radar instruments (24 cm wavelength L-SAR and 9.4 cm wavelength S-SAR)"),
        src(ASF_NISAR, ASF, "agency",
            "The S-band SAR (S-SAR) instrument, developed in a collaboration between NASA and the Indian Space Research Organization (ISRO), operates at a wavelength of 9.3 cm and is primarily used for acquisitions over India."),
        src(CEOS + "1665", CEOSP, "ceos",
            "Resolution 6m (Azimuth), 2-25 m (Slant Range) [Best Resolution: 6m] Swath 230 km min [Max Swath: 244 km]"),
        src(NRSC_NISAR, NRSC, "agency",
            "creates a narrow strip of radiated energy on the 12-m reflector that illuminates the full 242 km swath on the ground"),
        src(NRSC_NISAR, NRSC, "agency",
            "NISAR will orbit Earth in a near-polar, sun-synchronous orbit, passing over the same spots on Earth at consistent local times, every 12 days"),
        src(ISRO_NISAR, ISRO, "agency",
            "This architecture allows the observatory to achieve an exceptional combination of wide-swath (~240 km) and high-resolution imaging without traditional coverage trade-offs."),
        src(NRSC_NISAR, NRSC, "agency",
            "ISRO identified science and applications that were complementary to the primary mission objectives: agricultural monitoring and characterization, landslide studies, Himalayan glacier studies, soil moisture, coastal processes, coastal winds, and monitoring hazards."),
        src(NISAR_HB, NASA_HB, "agency",
            "Use of L-band and S-band jointly to study differential surface roughness and volume scattering effects, improving classification of natural surfaces."),
        src(NISAR_HB, NASA_HB, "agency", "S-band multi-mode targeted radar imaging"),
        src(NRSC_NISAR, NRSC, "agency",
            "enabling high-resolution tracking of surface moisture, forest biomass, crop areas, mangroves, and wetlands"),
        src(NRSC_NISAR, NRSC, "agency", "Given the width of the swath (~244 km)"),
    ],
    "disagreements": [
        {"field": "spectrum", "values": [{"text": "wavelength 9.4 cm", "src": [1]}, {"text": "wavelength 9.3 cm", "src": [2]}],
         "show": "wavelength 9.4 cm", "why": "The JPL mission page, which describes both radars side by side, gives 9.4 cm; the data centre's 9.3 cm is the only other value found."},
        {"field": "swath", "values": [{"text": "242 km", "src": [4]}, {"text": "about 240 km", "src": [6]},
                                      {"text": "about 244 km", "src": [11]}, {"text": "230 km at least, 244 km at most", "src": [3]}],
         "show": "242 km", "why": "Both radars share one reflector and swath; the NRSC page and the JPL page both give 242 km for it; the other figures are approximate or ranges."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ Biomass
instruments.append({
    "id": "biomass-sar", "acronym": "P-band SAR", "name": "Biomass P-band Synthetic Aperture Radar",
    "satellites": ["biomass"],
    "type": "imaging radar, P-band",
    "measures": "Radar echoes at a wavelength of around 70 cm, long enough to pass through forest canopies and return from trunks and branches, in four combinations of horizontal and vertical polarisation.",
    "spectrum": radar("P", 435, "MHz",
                      "P-band, 435 MHz (wavelength around 70 cm), 6 MHz bandwidth; fully polarimetric (HH, HV, VH and VV)",
                      [0, 1, 2], wl=70),
    "ground_detail": {"best": "9 x 50", "typical": "50 x 50", "unit": "m",
                      "text": "9 x 50 m in single-look images, 50 x 50 m in ground-range images; forest maps are made at 200 m",
                      "src": [2, 3]},
    "swath": {"km": 55, "text": "one of three swaths, 55, 53 or 45 km wide, chosen by rolling the satellite", "src": [2, 4]},
    "revisit": {"text": "returns to the same track every three days to build a stack of images of each place (seven in the first, tomographic phase; three after); covering all its target forests takes 504 days in the first phase and 273 days after",
                "scope": "one satellite", "src": [4, 5]},
    "per_satellite": [],
    "infer": "How much wood and carbon forests hold, and how tall they are, mapped at 200 m. Where forest is degraded, cleared or regrowing over the years. It does not record over most of North America and Europe, where it must stay silent near US space-tracking radars.",
    "sources": [
        src(BIO_DESC, ESA_EO, "agency",
            "The Biomass SAR operates at 435 Mhz with a 6 MHz bandwidth and fully polarimetric transmit and receive chain."),
        src(BIO_IMG, ESA, "agency",
            "The Biomass satellite carries the first P-band synthetic aperture radar to observe Earth from space. Thanks to its long wavelength, around 70 cm, the radar signal can penetrate all the way through the forest canopy."),
        src(CEOS + "1722", CEOSP, "ceos",
            "Resolution SLC: 9x50 m2, GRD: 50x50 m2 [Best Resolution: 50m] Swath Stripmap with three swath (steered by rolling the satellite) with swath widths of 55, 53 and 45 km ... P-band: 435 MHz; four polarization channels - HH, HV, VH, and VV"),
        src(BIO_DESC, ESA_EO, "agency",
            "maps of forest biomass and forest height at a resolution of 200 m will be generated"),
        src(BIO_DESC, ESA_EO, "agency",
            "The satellite’s near-repeat cycle is three days. The baseline observation principle is based on double-baseline interferometric acquisitions. The SAR will operate in a standard stripmap left-looking imaging geometry. The satellite will roll in orbit, enabling access to three swaths."),
        src(BIO_DESC, ESA_EO, "agency",
            "During this phase, the SAR will acquire a tomographic stack of seven images for each point in the acquisition mask. ... During this phase, the SAR will acquire an interferometric stack of three images for each point in the acquisition mask. ... A Global Cycle will consist of 504 days during the Tomographic phase, and 273 days during the Interferometric phase."),
        src(BIO_DESC, ESA_EO, "agency",
            "Biomass will be unable to operate within line-of-sight of the SOTR radars, which mainly excludes North America and Europe."),
        src(BIO_FACTS, ESA, "agency",
            "Deliver the first global, repeat systematic estimates of forest biomass and height to reduce major uncertainties in the knowledge of carbon stocks and fluxes on land, including carbon fluxes associated with land-use change, forest degradation and forest regrowth."),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ Sentinel-1 C-SAR
instruments.append({
    "id": "c-sar-s1", "acronym": "C-SAR", "name": "C-band Synthetic Aperture Radar",
    "satellites": ["sentinel-1a", "sentinel-1b", "sentinel-1c", "sentinel-1d"],
    "type": "imaging radar, C-band",
    "measures": "How strongly land, sea and ice send back the satellite's own radar pulses, at a wavelength of about 5.55 cm, so it images day and night and through cloud, in one or two polarisations.",
    "spectrum": radar("C", 5.405, "GHz",
                      "C-band, 5.405 GHz (wavelength about 5.55 cm); single (HH or VV) or dual (HH+HV or VV+VH) polarisation",
                      [0], wl=5.55),
    "ground_detail": {"best": "5 x 5", "typical": "5 x 20", "unit": "m",
                      "text": "Interferometric Wide (IW, the main mode over land): 5 x 20 m; Stripmap: slightly better than 5 x 5 m; Extra Wide: 20 x 40 m; Wave mode: 5 x 5 m in 20 x 20 km vignettes",
                      "src": [1, 2, 3, 5]},
    "swath": {"km": 250, "text": "250 km in IW mode; 400 km in Extra Wide mode; 80 km in Stripmap", "src": [1, 2, 3]},
    "revisit": {"text": "every 12 days for one satellite; every 6 days (exact repeat) with two; counting both ascending and descending passes, two satellites see the equator every 3 days and the Arctic in under a day",
                "scope": "constellation", "src": [6, 7]},
    "per_satellite": [
        {"satellites": ["sentinel-1a"], "note": "Launched 3 April 2014; its operational duties ended on 29 June 2026.", "src": [8, 9]},
        {"satellites": ["sentinel-1b"], "note": "Launched 25 April 2016; a power-supply fault left it unable to deliver radar data from 23 December 2021, and the end of its mission was announced on 3 August 2022.", "src": [8]},
        {"satellites": ["sentinel-1a", "sentinel-1b"], "note": "Could run the main imaging modes for up to 25 minutes per orbit, against 30 minutes for the later pair.", "src": [10]},
        {"satellites": ["sentinel-1c", "sentinel-1d"], "note": "Launched 5 December 2024 and 4 November 2025; this pair now carries the mission, with a one-day shift in the six-day pattern of the first pair.", "src": [8, 11]},
    ],
    "infer": "Floods, oil slicks, ships and sea ice, imaged whatever the weather. Slow movement of the ground from earthquakes, volcanoes or subsidence, by comparing repeat passes. Changes in crops, forests, snow and glaciers through cloudy seasons.",
    "sources": [
        src(S1, SENTI, "agency",
            "Centre frequency | 5.405 GHz (corresponding to a wavelength of ~5.55 cm) | Bandwidth | 0-100 MHz (programmable) | Polarisation | HH+HV, VV+VH, VV, HH"),
        src(S1, SENTI, "agency",
            "The Interferometric Wide (IW) swath mode is the main acquisition mode over land and satisfies the majority of service requirements. It acquires data with a 250 km swath at 5 m by 20 m spatial resolution (single look)."),
        src(S1, SENTI, "agency",
            "Stripmap (SM) mode acquires data with an 80 km swath at slightly better than 5 m by 5 m spatial resolution (single look)."),
        src(S1, SENTI, "agency",
            "EW mode acquires data over a 400 km swath at 20 m by 40 m spatial resolution."),
        src(S1, SENTI, "agency",
            "Table 7: Characteristics of Extra Wide swath mode | Characteristics | Value | Swath width | 410 km"),
        src(S1, SENTI, "agency",
            "Wave mode acquires data in 20 km by 20 km vignettes, at 5 m by 5 m spatial resolution, every 100 km along the orbit"),
        src(S1, SENTI, "agency",
            "A single Sentinel-1 satellite is potentially able to map the entire world in the Interferometric Wide swath mode once every 12 days, with 175 orbits per cycle. The two-satellite constellation offers a 6 day exact repeat cycle."),
        src(S1, SENTI, "agency",
            "the revisit rate (ascending/descending) is significantly greater at higher latitudes than at the equator: less than 1 day at the Arctic and provides coverage over Europe and Canada, main shipping routes in 1-3 days and in 3 days at the equator."),
        src(S1, SENTI, "agency",
            "Sentinel-1A was launched on 3 April 2014. Sentinel-1B was launched on 25 April 2016. The spacecraft experienced an anomaly related to the instrument electronics power supply provided by the satellite platform, leaving it unable to deliver radar data since 23 December 2021, as a consequence, ESA and EC announced the end of the Sentinel-1B mission on 3 August 2022. Sentinel-1C was launched on 5 December 2024. Sentinel-1D was launched on 4 November 2025."),
        src(S1A_END, ESA, "agency",
            "ESA’s Operations Centre in Germany confirmed that Sentinel-1A's operational duties ended on 29 June 2026."),
        src(S1, SENTI, "agency",
            "The SM, IW and EW imaging modes can operate for a maximum duty cycle of 30 min per orbit (25 minutes for Sentinel-1A and Sentinel-1B)."),
        src(S1, SENTI, "agency",
            "The C/D configuration differs slightly from the original A/B pair, introducing a one-day shift in the six-day revisiting pattern of the Sentinel-1 observation timeline."),
        src(CEOS + "939", CEOSP, "ceos",
            "Resolution Strip mode: 9 m, Interferometric wide swath mode: 20 m, extra-wide swath mode: 50 m, wave mode: 50 m"),
        src(S1, SENTI, "agency",
            "Sentinel-1 main Mission Objectives and Applications are: Global land masses monitoring Sea-ice monitoring Land-ice monitoring Ocean & Marine monitoring Maritime surveillance Emergency response"),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "Extra Wide mode 400 km", "src": [3]}, {"text": "Extra Wide mode 410 km", "src": [4]}],
         "show": "Extra Wide mode 400 km", "why": "The same page gives 400 km in its text and 410 km in its table; the text value is shown, and the CEOS summary also gives 400 km."},
        {"field": "ground_detail", "values": [{"text": "IW 5 x 20 m, Stripmap 5 x 5 m, EW 20 x 40 m (single look)", "src": [1, 2, 3]},
                                              {"text": "IW 20 m, Stripmap 9 m, EW 50 m", "src": [12]}],
         "show": "IW 5 x 20 m, Stripmap 5 x 5 m, EW 20 x 40 m (single look)",
         "why": "The mission's own page gives the single-look resolution of each mode; the coarser figures appear to describe multi-look products."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ PALSAR
instruments.append({
    "id": "palsar", "acronym": "PALSAR", "name": "Phased Array type L-band Synthetic Aperture Radar",
    "satellites": ["alos"],
    "type": "imaging radar, L-band",
    "measures": "How strongly land, forest and ice send back the satellite's own L-band radar pulses, day and night and through cloud, in single, dual or full polarisation.",
    "spectrum": radar("L", 1270, "MHz", "L-band, centre frequency 1270 MHz", [0]),
    "ground_detail": {"best": 7, "typical": 10, "unit": "m",
                      "text": "Fine mode: 7 to 44 m across track with one polarisation, 14 to 88 m with two (10 m in standard Fine-mode products); ScanSAR: 100 m; polarimetric mode: 24 to 89 m",
                      "src": [0, 2]},
    "swath": {"km": 70, "text": "40 to 70 km in Fine mode; 250 to 350 km in ScanSAR mode; 20 to 65 km in polarimetric mode", "src": [0, 1]},
    "revisit": {"text": "repeats its track every 46 days (sub-cycle 2 days)", "scope": "one satellite", "src": [4]},
    "per_satellite": [],
    "infer": "Maps of forest cover, land use and disaster damage made through cloud, day or night, from 2006 to 2011. Ground movement after earthquakes and volcanic unrest, by comparing images from repeat passes. Its archive is a reference for later L-band radars looking at the same places.",
    "sources": [
        src(PALSAR, JAXA, "agency",
            "PALSAR Characteristic | Mode | Fine | ScanSAR | Polarimetric (Experimental mode)*1 | Center Frequency | 1270 MHz(L-band) ... Range Resolution | 7 to 44m | 14 to 88m | 100m (multi look) | 24 to 89m | Observation Swath | 40 to 70km | 40 to 70km | 250 to 350km | 20 to 65km"),
        src(PALSAR, JAXA, "agency",
            "ScanSAR, which will enable us to acquire a 250 to 350km width of SAR images (depending on the number of scans) at the expense of spatial resolution."),
        src(CEOS + "364", CEOSP, "ceos",
            "Accuracy Surface Resolution:10 m (Fine Mode); Surface Resolution:100 m (Scan Mode)"),
        src(CEOS + "364", CEOSP, "ceos",
            "Hi-res: 7 - 44 m or 14 - 88 m, ScanSAR mode: 35 - 77 m or 70 - 154 m, Polarimetry: 24 - 88 m [Best Resolution: 7m] Swath High resolution mode: 70 km, Scan SAR mode: 250 - 360 km, Polarimetry: 30 km"),
        src(ALOS, JAXA, "agency", "Repeat Cycle: 46 days Sub Cycle: 2 days"),
        src(ALOS, JAXA, "agency",
            "ALOS will be used for cartography, regional observation, disaster monitoring, and resource surveying."),
        src(ALOS, JAXA, "agency", "Launch Date | Jan. 24, 2006"),
        src(ALOS_END, "JAXA", "agency", "DAICHI (ALOS) Operation Completion May 12, 2011 (JST)"),
        src(PALSAR, JAXA, "agency",
            "The Phased Array type L-band Synthetic Aperture Radar (PALSAR) is an active microwave sensor using L-band frequency to achieve cloud-free and day-and-night land observation."),
    ],
    "disagreements": [
        {"field": "swath", "values": [{"text": "ScanSAR 250 to 350 km; polarimetric 20 to 65 km", "src": [0]},
                                      {"text": "ScanSAR 250 to 360 km; polarimetric 30 km", "src": [3]}],
         "show": "ScanSAR 250 to 350 km; polarimetric 20 to 65 km", "why": "JAXA operated the instrument and gives these figures in its specification table."},
        {"field": "ground_detail", "values": [{"text": "ScanSAR 100 m", "src": [0, 2]}, {"text": "ScanSAR 35 to 77 m or 70 to 154 m", "src": [3]}],
         "show": "ScanSAR 100 m", "why": "JAXA's table gives 100 m for ScanSAR products (multi look); the CEOS range seems to describe range resolution before multi-looking."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ AVNIR-2
instruments.append({
    "id": "avnir-2", "acronym": "AVNIR-2", "name": "Advanced Visible and Near Infrared Radiometer type 2",
    "satellites": ["alos"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by land, coast and water in four colours: blue, green, red and near-infrared.",
    "spectrum": {"kind": "optical", "bands": 4, "range": [0.42, 0.89], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "4 bands from 0.42 to 0.89 µm (blue, green, red, near-infrared)", "src": [0]},
    "ground_detail": {"best": 10, "typical": 10, "unit": "m", "text": "10 m at nadir", "src": [0]},
    "swath": {"km": 70, "text": "70 km at nadir", "src": [0]},
    "revisit": {"text": "can point up to 44 degrees to either side to see a disaster area sooner; the satellite's track repeats every 46 days",
                "scope": "on request", "src": [1, 2]},
    "per_satellite": [],
    "infer": "Land cover and land use maps at 10 m: fields, forest, towns, wetlands and coastlines. Quick looks at disaster areas by pointing sideways. Cloud blocks it.",
    "sources": [
        src(AVNIR2, JAXA, "agency",
            "AVNIR-2 Characteristics | Number of Bands | 4 | Wavelength | Band 1 : 0.42 to 0.50 micrometers Band 2 : 0.52 to 0.60 micrometers Band 3 : 0.61 to 0.69 micrometers Band 4 : 0.76 to 0.89 micrometers | Spatial Resolution | 10m (at Nadir) | Swath Width | 70km (at Nadir)"),
        src(AVNIR2, JAXA, "agency",
            "A cross-track pointing function for prompt observation of disaster areas is another improvement. The pointing angle of AVNIR-2 is +44 and - 44 degree."),
        src(ALOS, JAXA, "agency", "Repeat Cycle: 46 days Sub Cycle: 2 days"),
        src(AVNIR2, JAXA, "agency",
            "It provides better spatial land-coverage maps and land-use classification maps for monitoring regional environments."),
        src(CEOS + "363", CEOSP, "ceos",
            "Resolution 10 m [Best Resolution: 10m] Swath 70 km"),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ PRISM
instruments.append({
    "id": "prism-alos", "acronym": "PRISM", "name": "Panchromatic Remote-sensing Instrument for Stereo Mapping",
    "satellites": ["alos"],
    "type": "panchromatic stereo camera",
    "measures": "Sunlight reflected by the ground in one broad visible band, seen forward, straight down and backward on the same pass, so that heights can be measured from the overlapping views.",
    "spectrum": {"kind": "optical", "bands": 1, "range": [0.52, 0.77], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "1 panchromatic band, 0.52 to 0.77 µm", "src": [0]},
    "ground_detail": {"best": 2.5, "typical": 2.5, "unit": "m", "text": "2.5 m at nadir", "src": [0]},
    "swath": {"km": 70, "text": "70 km looking straight down; 35 km where all three views overlap", "src": [0, 1]},
    "revisit": {"text": "the satellite's track repeats every 46 days", "scope": "one satellite", "src": [2]},
    "per_satellite": [],
    "infer": "Elevation models of the land surface, built from its forward, nadir and backward views. Detailed maps of terrain, towns and roads. Cloud blocks it.",
    "sources": [
        src(PRISM, JAXA, "agency",
            "PRISM Characteristics | Number of Bands | 1 (Panchromatic) | Wavelength | 0.52 to 0.77 micrometers ... | Spatial Resolution | 2.5m (at Nadir) | Swath Width | 70km (Nadir only) / 35km (Triplet mode)"),
        src(PRISM, JAXA, "agency",
            "PRISM has three independent optical systems for viewing nadir, forward and backward producing a stereoscopic image along the satellite's track. Each telescope consists of three mirrors and several CCD detectors for push-broom scanning. The nadir-viewing telescope covers a width of 70km; forward and backward telescopes cover 35km each."),
        src(ALOS, JAXA, "agency", "Repeat Cycle: 46 days Sub Cycle: 2 days"),
        src(PRISM, JAXA, "agency",
            "The Panchromatic Remote-sensing Instrument for Stereo Mapping (PRISM) is a panchromatic radiometer with 2.5m spatial resolution at nadir. Its extracted data will provide a highly accurate digital surface model (DSM)."),
        src(ALOS, JAXA, "agency",
            "ALOS will be used for cartography, regional observation, disaster monitoring, and resource surveying."),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ PALSAR-2
instruments.append({
    "id": "palsar-2", "acronym": "PALSAR-2", "name": "Phased Array type L-band Synthetic Aperture Radar-2",
    "satellites": ["alos-2"],
    "type": "imaging radar, L-band",
    "measures": "How strongly land, forest and ice send back the satellite's own L-band radar pulses, day and night and through cloud; it can look to the left or the right of its track.",
    "spectrum": radar("L", 1257.5, "MHz",
                      "L-band, centre frequency 1257.5, 1236.5 or 1278.5 MHz (chosen to avoid interfering with satellite navigation signals)",
                      [0]),
    "ground_detail": {"best": "3 x 1", "typical": None, "unit": "m",
                      "text": "Spotlight: 3 x 1 m (across x along track); Stripmap: 3 m (Ultrafine), 6 m (High-sensitive) or 10 m (Fine); ScanSAR: 100 m (Normal) or 60 m (Wide)",
                      "src": [1, 2]},
    "swath": {"km": 70, "text": "Spotlight 25 x 25 km; Stripmap 50 km (Ultrafine and High-sensitive) or 70 km (Fine), 30 to 40 km in full polarisation; ScanSAR 350 km (Normal) or 490 km (Wide)",
              "src": [1, 2]},
    "revisit": {"text": "repeats its track every 14 days; looking left or right, it can reach places across a band 2,320 km wide, so a place can be imaged more often",
                "scope": "one satellite", "src": [3, 4]},
    "per_satellite": [],
    "infer": "Forest cover and deforestation in cloudy tropical regions, mapped year after year. Ground movement after earthquakes, volcanic eruptions and landslides, by comparing passes. Flood and disaster damage, imaged quickly by pointing to either side.",
    "sources": [
        src(A2_APPX, "JAXA", "agency",
            "with a selected center frequency either 1257.5, 1236.5 or 1278.5 MHz in order to avoid interference to Radio Navigation Satellite Services which use L-band"),
        src(A2_SENSOR, JAXA, "agency",
            "Observation mode | Spotlight | Stripmap | ScanSAR | Ultrafine [3m] | High sensitive [6m] | Fine [10m] | Normal | Wide ... Resolution (m) | 3×1 (Rg×Az) | 3 | 6 | 10 | 100 (3 looks) | 60 ... Swath (km) | 25×25 (Rg×Az) | 50 | 50 | 40 | 70 | 30 | 350 (5 scans) | 490 (7 scans) | Polarization∗ | SP | SP/DP | SP/DP/CP | FP | SP/DP/CP | FP | SP/DP | SP/DP"),
        src(A2_SENSOR, JAXA, "agency",
            "ALOS-2/PALSAR-2 will have a spotlight mode (1m×3m resolution in azimuth×range direction), whilst ALOS/PALSAR has a 10 m resolution."),
        src(A2_ABOUT, JAXA, "agency", "Revisit cycle | 14 days"),
        src(A2_SENSOR, JAXA, "agency",
            "The observation repetition frequency of ALOS-2 was improved by expanding the observable range of the satellite up to about 3 times (from 870km to 2,320km), as well as giving ALOS-2 a right-and-left looking function, which was not available on ALOS."),
        src(CEOS + "1589", CEOSP, "ceos", "Waveband Microwave: L-Band 1270 MHz"),
        src(A2_SENSOR, JAXA, "agency",
            "This all-weather observing capability is suitable for monitoring disasters rapidly. In addition, L-band microwave can reach to the ground partially penetrating through vegetation"),
        src(A2_ABOUT, JAXA, "agency",
            "1) Disaster monitoring of damage areas, both in considerable detail, and when these areas may be large 2) Continuous updating of data archives related to national land and infrastructure information 3) Effective monitoring of cultivated areas 4) Global monitoring of tropical rain forests to identify carbon sinks."),
    ],
    "disagreements": [
        {"field": "spectrum", "values": [{"text": "1257.5, 1236.5 or 1278.5 MHz", "src": [0]}, {"text": "1270 MHz", "src": [5]}],
         "show": "1257.5, 1236.5 or 1278.5 MHz", "why": "JAXA's own instrument description names the three selectable centre frequencies; 1270 MHz is the frequency of the earlier PALSAR."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ RCM SAR
instruments.append({
    "id": "rcm-sar", "acronym": "SAR", "name": "RADARSAT Constellation Mission C-band Synthetic Aperture Radar",
    "satellites": ["rcm-1", "rcm-2", "rcm-3"],
    "type": "imaging radar, C-band",
    "measures": "How strongly sea, ice and land send back the satellite's own C-band radar pulses, day and night and through cloud, always looking to the right, with several polarisation choices including one that sends a circularly polarised wave (compact polarimetry).",
    "spectrum": radar("C", 5.405, "GHz",
                      "C-band, 5.405 GHz, 100 MHz bandwidth; HH, VV, HV, VH and compact polarimetry",
                      [0]),
    "ground_detail": {"best": "1 x 3", "typical": None, "unit": "m",
                      "text": "Spotlight 1 x 3 m; Very High Resolution 3 m; High Resolution 5 m; Quad-Polarization 9 m; Medium Resolution 16, 30 or 50 m; Low Resolution 100 m",
                      "src": [1]},
    "swath": {"km": 350, "text": "350 km at 50 m (the medium-resolution mode the mission was built around); 500 km at 100 m; 125 km at 30 m; 30 km at 16 m and 5 m; 20 km at 3 m, in Spotlight and in Quad-Polarization",
              "src": [1, 2]},
    "revisit": {"text": "with all three satellites: the same view every four days (an exact repeat, for radar interferometry), daily access to 90% of the world, and up to four passes a day in Canada's far north",
                "scope": "constellation", "src": [3, 4, 5]},
    "per_satellite": [],
    "infer": "Sea ice, icebergs, ships and oil slicks in Canadian waters and the Arctic, seen daily. Slow ground and infrastructure movement, from images repeated every four days. Floods, crops and wetlands across Canada.",
    "sources": [
        src(CSA_COMP, CSA, "agency",
            "Radar | | RADARSAT-1 | RADARSAT-2 | RADARSAT Constellation | Active antenna | C-Band | C-Band | C-Band | Centre frequency | 5.3 GHz | 5.405 GHz | 5.405 GHz | Bandwidth | 30 MHz | 100 MHz | 100 MHz | Polarization | HH | HH, VV, HV, VH | HH, VV, HV, VH, Compact Polarimetry"),
        src(CSA_COMP, CSA, "agency",
            "Beam modes | Nominal swath width (km) | Approximate resolution (m) | Low Resolution 100 m | 500 | 100 × 100 | Medium Resolution 50 m | 350 | 50 × 50 | Medium Resolution 30 m | 125 | 30 × 30 | Medium Resolution 16 m | 30 | 16 × 16 | High Resolution 5 m | 30 | 5 × 5 | Very High Resolution 3 m | 20 | 3 × 3 @ 35° | Low Noise | 350 | 100 × 100 | Ship Detection | 350 | Variable | Spotlight | 20 [5 km in azimuth] | 1 × 3 @ 35° | Quad-Polarization | 20 | 9 × 9"),
        src(CSA_CHAR, CSA, "agency",
            "The system is designed as a medium-resolution mission primarily dedicated to regular monitoring of broad geographic areas."),
        src(CSA_CHAR, CSA, "agency",
            "The RADARSAT Constellation provides a four-day exact revisit, allowing coherent change detection using an InSAR mode. It also provides an average daily global re-look capability for several imaging modes."),
        src(CSA_CHAR, CSA, "agency",
            "The three-satellite configuration provides on average daily coverage of Canada's maritime approaches and frequent coverage of Canada's land, as well as daily access to 90% of the world to Canadian and international users."),
        src(CSA_RCM, CSA, "agency",
            "The system offers up to four passes per day in Canada's far north, and several passes per day over the Northwest Passage."),
        src(CSA_COMP, CSA, "agency",
            "Look direction | Right-looking | Routine left- and right-looking operation Increased re-visit time for improved monitoring efficiencies | Right-looking"),
        src(CSA_CHAR, CSA, "agency",
            "An innovative feature of the RCM is the addition of the Compact-Polarization option. Many benefits are expected from the polarimetric information brought by this circularly polarized transmission."),
        src(CEOS + "946", CEOSP, "ceos",
            "Microwave: C band 5.405 GHz: HH, VV, HV, VH polarization - includes Quad polarization imaging mode and compact polarimetry."),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ RADARSAT-1 SAR
instruments.append({
    "id": "radarsat-1-sar", "acronym": "SAR", "name": "RADARSAT-1 Synthetic Aperture Radar",
    "satellites": ["radarsat-1"],
    "type": "imaging radar, C-band",
    "measures": "How strongly sea, ice and land send back the satellite's own C-band radar pulses, sent and received horizontally (HH), day and night and through cloud, with a beam that could be steered to different swaths.",
    "spectrum": radar("C", 5.3, "GHz",
                      "C-band, 5.3 GHz (wavelength 5.6 cm), 30 MHz bandwidth; HH polarisation only",
                      [0, 1], wl=5.6),
    "ground_detail": {"best": 8, "typical": 30, "unit": "m",
                      "text": "Fine: 8 m; Standard and Wide: 30 m; ScanSAR Narrow 50 m and Wide 100 m; Extended beams 18 to 30 m",
                      "src": [2]},
    "swath": {"km": 100, "text": "Standard 100 km; Wide 150 km; Fine 45 km; ScanSAR Narrow 300 km and Wide 500 km; Extended High 75 km and Low 170 km",
              "src": [3]},
    "revisit": {"text": "repeats its track every 24 days; its steerable beam could reach a band 1175 km wide, so a place could be imaged more often; up to 28 minutes of imaging per orbit",
                "scope": "one satellite", "src": [4, 5, 6]},
    "per_satellite": [],
    "infer": "Sea-ice charts for shipping in Canadian and Arctic waters, and ships and oil slicks at sea. Land, flood and forest mapping through cloud. Ground movement from pairs of images, by radar interferometry.",
    "sources": [
        src(CSA_COMP, CSA, "agency",
            "Radar | | RADARSAT-1 | RADARSAT-2 | RADARSAT Constellation | Active antenna | C-Band | C-Band | C-Band | Centre frequency | 5.3 GHz | 5.405 GHz | 5.405 GHz | Bandwidth | 30 MHz | 100 MHz | 100 MHz | Polarization | HH | HH, VV, HV, VH | HH, VV, HV, VH, Compact Polarimetry"),
        src(ESA_RS, ESA_EO, "agency",
            "The SAR can image Earth at a single microwave frequency of 5.3 GHz, in the C band (wavelength of 5.6 cm)."),
        src(CEOS + "456", CEOSP, "ceos",
            "Nominal resolutions: Standard: 30 m (4 looks); Wide: 30 m (4 looks); Fine: 8 m (1 look); ScanSAR (N/W): 50 m / 100 m (4/8 looks); Extended (H/L): 18 - 27 m / 30 m (4/4 looks)."),
        src(CEOS + "456", CEOSP, "ceos",
            "Standard: 100 km (inc.: 20 - 49 deg); Wide: 150 km (inc.: 20 - 45 deg), Fine: 45 km (inc.: 37 - 47 deg); ScanSAR (N/W): 300/500 km (inc.: 20 - 49 deg); Extended (H/L): 75/170 km (inc.: 52 - 58 / 10 - 22 deg)."),
        src(ESA_RS, ESA_EO, "agency",
            "Orbit Duration | 100.7 min | Orbit Type | Sun-synchronous (14 orbits per day) | Descending Node | 6 hours | Ascending Node | 18 hours | Repeat Cycle | 24 days"),
        src(ESA_RS_DESC, ESA_EO, "agency",
            "synthetic aperture radar (SAR) instrument that could be steered to collect data over a 1175 km wide area using seven beam modes"),
        src(CSA_RS1, CSA, "agency",
            "RADARSAT-1 could acquire up to 28 minutes of data for each 100.7-minute orbit."),
        src(CSA_RS1, CSA, "agency",
            "It provided useful information to both commercial and scientific users in such fields as disaster management, interferometry, agriculture, cartography, hydrology, forestry, oceanography, ice studies and coastal monitoring."),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ Seasat SAR
instruments.append({
    "id": "seasat-sar", "acronym": "SAR", "name": "Seasat Synthetic Aperture Radar",
    "satellites": ["seasat"],
    "type": "imaging radar, L-band",
    "measures": "How strongly the sea surface, sea ice and land send back the satellite's own L-band radar pulses, sent and received horizontally (HH), showing waves, currents and ice through cloud.",
    "spectrum": radar("L", 1275, "MHz",
                      "L-band, 1275 MHz (wavelength 23.5 cm), 19 MHz bandwidth; HH polarisation",
                      [0, 1], wl=23.5),
    "ground_detail": {"best": 25, "typical": 25, "unit": "m", "text": "25 m (4 looks)", "src": [0, 3]},
    "swath": {"km": 100, "text": "100 km, to the right of the track", "src": [0, 3]},
    "revisit": {"text": "no regular revisit: with no on-board recorder it imaged only while in view of one of five receiving stations, about 500 passes in all",
                "scope": "one satellite", "src": [2, 4]},
    "per_satellite": [],
    "infer": "Ocean wave patterns, currents, sea ice and oil slicks in the summer and autumn of 1978. Its images are an early reference for later radar views of the same coasts, ice and land.",
    "sources": [
        src(ASF_SEASAT, ASF, "agency",
            "Seasat 1 SAR Instrument Paremeter | Value | Polarization | HH | Look Direction | Right | Footprint | 100 km x 15 km | Image Frame Size | 100 km x 100 km | Image Resolution | 25 m | Number of Looks | 4 | Bandwidth | 19 MHz"),
        src(ASF_SEASAT, ASF, "agency", "Frequency | 1275 MHz (L-Band) | Radar Wavelength | 23.5 cm"),
        src(ASF_SEASAT, ASF, "agency",
            "Seasat 1 did not have an onboard recording capability for data. Received SAR echoes were downlinked in real-time to five ground receiving stations"),
        src(NSSDC_SEASAT_SAR, "NASA (NSSDCA)", "agency",
            "The SAR, imaging in the L-band (1.275 GHz), looked to the starboard side of the subsatellite track with a swath 100 km wide at a 20-deg incidence angle. The images had a spatial resolution of 25 m."),
        src(NSSDC_SEASAT_SAR, "NASA (NSSDCA)", "agency",
            "The SAR data were not recorded on board the satellite, but were transmitted to the earth and recorded at ground stations. Data were collected from about 500 passes, with an average pass duration of 5 min."),
        src(NSSDC_SEASAT_SAR, "NASA (NSSDCA)", "agency",
            "The imaging radar functioned through clouds and nominal rain to provide wave patterns near shoreline and pictures of ice, oil spills, current patterns, and similar features."),
        src(ASF_SEASAT, ASF, "agency", "Launch June 26, 1978"),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ ERS AMI image mode
instruments.append({
    "id": "ami-sar", "acronym": "AMI-SAR", "name": "Active Microwave Instrument, image mode (synthetic aperture radar)",
    "satellites": ["ers-1", "ers-2"],
    "type": "imaging radar, C-band",
    "measures": "How strongly sea, ice and land send back the satellite's own C-band radar pulses, sent and received vertically (VV), day and night and through cloud; a wave mode also took small images of the open ocean.",
    "spectrum": radar("C", 5.3, "GHz", "C-band, 5.3 GHz (wavelength 5.6 cm); VV polarisation", [0], wl=5.6),
    "ground_detail": {"best": 30, "typical": 30, "unit": "m",
                      "text": "about 30 m: 26 m across track and 6 to 30 m along track; wave mode took 5 x 5 km images every 200 km",
                      "src": [1, 2]},
    "swath": {"km": 100, "text": "about 100 km, starting 250 km to the right of the track (102.5 km sent to the ground, 80.4 km at full quality)",
              "src": [0, 3]},
    "revisit": {"text": "repeats its track every 35 days in the standard orbit (3-day and, for ERS-1, 168-day phases were also flown); imaging was limited to about 10 to 12 minutes per orbit and to times within reach of a receiving station",
                "scope": "one satellite", "src": [4, 5, 6]},
    "per_satellite": [
        {"satellites": ["ers-1"], "note": "Launched 17 July 1991; its mission ended on 10 March 2000.", "src": [7]},
        {"satellites": ["ers-2"], "note": "Launched 21 April 1995; its last radar images were taken on 4 July 2011, and the mission ended on 5 September 2011.", "src": [7]},
        {"satellites": ["ers-1", "ers-2"], "note": "In the tandem mission, which lasted about nine months until May 1996, ERS-2 passed over the same ground one day after ERS-1.", "src": [8, 9]},
    ],
    "infer": "Oil spills, ships and sea ice, seen through cloud, and flooding on land. Ground movement of a few centimetres from earthquakes, landslides or glacier flow, by comparing passes. Land heights from the tandem image pairs.",
    "sources": [
        src(ERS_SAR_DESC, ESA_EO, "agency",
            "Swath width: | 102.5 km (telemetered), 80.4 km (full performance) | Swath standoff: | 250 km to the right of the satellite track ... Frequency: | 5.3 GHz (C-band) | Wave length: | 5.6 cm | Bandwidth: | 15.55+-0.1 MHz | Polarization: | VV"),
        src(ERS_SAR_DESC, ESA_EO, "agency",
            "In image mode the SAR provided high resolution two-dimensional images with a spatial resolution of 26 m in range (across track) and between 6 m and 30 m in azimuth (along track)."),
        src(ERS_SAR_DESC, ESA_EO, "agency",
            "In Wave Mode, the SAR measured the ocean radar reflectivity over 5 km by 5 km imagettes at intervals of 200 km along track."),
        src(ERS_SAR_DESC, ESA_EO, "agency",
            "In Image Mode, the SAR obtained strips of high-resolution imagery, 100 km in width, to the right of the satellite track."),
        src(ERS_SAR_DESC, ESA_EO, "agency", "The standard operational mode provided a 35 day repeat orbit."),
        src(ERS_DESC, ESA_EO, "agency", "Repeat cycle | 3-day, 35-day, 168-day (ERS-1) 3-day, 35-day (ERS-2)"),
        src(ERS_SAR_DESC, ESA_EO, "agency",
            "Power considerations limited the SAR operating time to a maximum of about 12 minutes per orbit. The data rate of 105 Mbit/second was too high to allow on-board storage, and so images were only acquired if the satellite was within range of receiving ground stations. ... Image data was acquired for a maximum duration of approximately ten minutes per orbit."),
        src(ERS_SAR, ESA_EO, "agency",
            "The ERS-1 satellite launched on 17 July 1991 and ERS-2 followed on 21 April 1995, providing continuity for ERS-1. ... The ERS-1 mission ended on 10 March 2000, far exceeding its expected lifespan. The last ERS-2 SAR data was acquired on 4 July 2011 and the ERS-2 mission itself ended on 5 September 2011."),
        src(ERS_MISSION, ESA_EO, "agency",
            "a tandem mission was implemented following the launch of ERS-2, whereby ERS-2 passed the same point on the ground one day later than ERS-1."),
        src(ERS_SAR_DESC, ESA_EO, "agency",
            "This interferometric technique was strengthened during the tandem phase of ERS-1 and -2, which lasted for about nine months (until May 1996)."),
        src(ERS_SAR_DESC, ESA_EO, "agency",
            "An emergent technique, interferometric SAR (InSAR) can be used, under suitable conditions, to derive elevation models or to detect small surface movements, of the order of a few centimetres. These movements can be caused by earthquakes, landslides or glacier advancement."),
        src(ERS_SAR_DESC, ESA_EO, "agency",
            "Most of the man-made illegal or accidental spills are clearly visible on radar images. Ships can be detected and tracked from their wakes."),
        src(CEOS + "433", CEOSP, "ceos",
            "Resolution 30 m [Best Resolution: 30m] Swath 100 km"),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ ERS AMI wind scatterometer
instruments.append({
    "id": "ami-wind", "acronym": "AMI-WS", "name": "Active Microwave Instrument, wind scatterometer mode",
    "satellites": ["ers-1", "ers-2"],
    "type": "radar scatterometer, C-band",
    "measures": "How strongly the sea surface sends back radar pulses seen from three directions (ahead, sideways and behind), which gives wind speed and direction over the ocean.",
    "spectrum": radar("C", 5.3, "GHz", "C-band, 5.3 GHz; VV polarisation", [0]),
    "ground_detail": {"best": 50, "typical": 50, "unit": "km", "text": "50 km cells on a 25 km grid", "src": [1, 2]},
    "swath": {"km": 500, "text": "500 km, to the right of the track", "src": [2, 3]},
    "revisit": {"text": "the satellite's track repeats every 35 days in the standard orbit; the scatterometer could not run while the radar was imaging",
                "scope": "one satellite", "src": [4, 5]},
    "per_satellite": [
        {"satellites": ["ers-2"], "note": "ERS-2's wind record runs from 21 April 1995 to 5 July 2011.", "src": [0]},
        {"satellites": ["ers-1"], "note": "ERS-1's mission ended on 10 March 2000.", "src": [6]},
    ],
    "infer": "Wind speed and direction over the oceans, used in weather and wave forecasts and in climate studies. Where sea ice lies, and how wet the soil is over land. Cloud and rain do not stop it, since it works at microwave wavelengths.",
    "sources": [
        src(ERS_WS_DESC, ESA_EO, "agency",
            "Time Period | 21 April 1995 – 5 July 2011 | Frequency | 5.3 GHz ± 52 kHz (C band) | Antenna Azimuth Orientations | Three fixed | Polarizations | Linear vertical (VV)"),
        src(ERS_WS_DESC, ESA_EO, "agency",
            "the resolution of the ERS scatterometer was 50 km, though the grid sampling was 25 km."),
        src(ERS_WS_DESC, ESA_EO, "agency",
            "The antenna radar beams illuminated a swath 500 km wide as the satellite advanced along its orbit and each provided measurements of radar backscatter from the sea surface for overlapping 50 km resolution cells using 25 km grid-spacing."),
        src(ERS_WS_DESC, ESA_EO, "agency",
            "It used three sideways-looking antennae to the right with respect to satellite track: one looking forward at 45 degrees (fore-beam) in the direction of the satellite flight path, another one sideways (mid-beam), and one facing 45 degrees in the rear direction"),
        src(ERS_SAR_DESC, ESA_EO, "agency", "The standard operational mode provided a 35 day repeat orbit."),
        src(ERS_SAR_DESC, ESA_EO, "agency",
            "The SAR in Image Mode and the Wind Scatterometer could not be operated in parallel, but the wind and wave modes were capable of interleaved operation - wind/wave mode."),
        src(ERS_SAR, ESA_EO, "agency",
            "The ERS-1 mission ended on 10 March 2000, far exceeding its expected lifespan."),
        src(ERS_WS_DESC, ESA_EO, "agency",
            "Information from the ERS wind scatterometer provided a unique source of data on sea surface wind speed and direction which has important applications in weather and wave forecasting and the investigation of climate models and elaboration. The assimilation of scatterometer data into atmospheric forecasting models greatly improved the description of cyclonic features"),
        src(ERS_WS_DESC, ESA_EO, "agency",
            "There are numerous other applications, such as sea ice presence over the sea surface and soil moisture index over land surface."),
        src(ERS_WS_DESC, ESA_EO, "agency",
            "Because the scatterometer operated at microwave wavelengths, the measurements are available irrespective of weather conditions."),
        src(CEOS + "435", CEOSP, "ceos",
            "Resolution Cells of 50 x 50 km at 25 km intervals Swath 500 km"),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

# ================================================================ Envisat ASAR
instruments.append({
    "id": "asar", "acronym": "ASAR", "name": "Advanced Synthetic Aperture Radar",
    "satellites": ["envisat"],
    "type": "imaging radar, C-band",
    "measures": "How strongly sea, ice and land send back the satellite's own C-band radar pulses, day and night and through cloud, with a beam steered electronically to one of several swaths and five polarisation choices.",
    "spectrum": radar("C", 5.331, "GHz",
                      "C-band, 5.331 GHz; VV, HH, or two together (VV/HH, HV/HH or VH/VV)",
                      [0, 1]),
    "ground_detail": {"best": 30, "typical": None, "unit": "m",
                      "text": "Image, Alternating Polarisation and Wave modes: about 30 m; Wide Swath: 150 m; Global Monitoring: 1 km",
                      "src": [2, 3]},
    "swath": {"km": 100, "text": "Image mode: one of seven swaths, about 58 to 109 km wide; Wide Swath and Global Monitoring: 405 km; Wave mode: 5 x 5 km vignettes every 100 km",
              "src": [4, 3, 5]},
    "revisit": {"text": "repeats its track every 35 days", "scope": "one satellite", "src": [6]},
    "per_satellite": [],
    "infer": "Oil slicks, ships, sea ice and floods, seen through cloud. Ground movement from earthquakes, volcanoes and subsidence, by comparing passes. Ocean waves from its wave-mode images.",
    "sources": [
        src(ASAR_DESC, ESA_EO, "agency",
            "it was mixed with the local oscillator frequency to generate the RF signal centred on 5.331 GHz"),
        src(ASAR_DESC, ESA_EO, "agency",
            "ASAR measured the radar backscatter of the Earth's surface at C-band with a choice of five polarisation modes: VV, HH, VV/HH, HV/HH, or VH/VV"),
        src(ASAR_DESC, ESA_EO, "agency",
            "Spatial Resolution: Image, Wave and Alternating Polarisation modes: approx 30m x 30m.Wide Swath mode: aprox 150m x 150m. Global Monitoring mode: aprox1000m x 1000m."),
        src(ASAR_DESC, ESA_EO, "agency",
            "The Global Monitoring Mode provided low resolution images (1 km) using ScanSAR technique over a 405 km swath at HH or VV polarisation. ... In the Wide Swath Mode the ScanSAR technique was used, providing images of a wider strip (405 km) with medium resolution (150 m) in HH or VV polarisation."),
        src(ASAR_DESC, ESA_EO, "agency",
            "In Image Mode the ASAR generated high spatial resolution products (30 m) similar to the ERS SAR instrument. It imaged one of the seven swaths located over a range of incidence angles spanning from 15 to 45 degrees in HH or VV polarisation. ... IS1 | 108.4 - 109.0 | 14.1 - 14.4 | 22.2 - 22.3 ... IS7 | 57.8 - 58.0 | 42.2 - 42.6 | 45.1 - 45.3"),
        src(ASAR_DESC, ESA_EO, "agency",
            "it generated vignettes, minimum size of 5 km x 5 km, similar to ERS AMI wave mode, spaced 100 km along-track in HH or VV polarisation."),
        src(ASAR_DESC, ESA_EO, "agency", "Standard ASAR operations provided a 35 day repeat orbit."),
        src(ASAR_DESC, ESA_EO, "agency",
            "Tandem missions, joint interferometric modes with ERS-2 and Envisat SAR instruments, occurred four times throughout Envisat's lifetime."),
        src(ASAR_DESC, ESA_EO, "agency",
            "ASAR had applications across the disciplines of ocean and coastal data, land, natural disasters and snow and ice."),
        src(CEOS + "344", CEOSP, "ceos",
            "Image, wave and alternating polarisation modes: approx 30 x 30 m, Wide swath mode: 150 x 150 m, Global monitoring mode: 950 m x 950 m"),
        src(ASAR_DESC, ESA_EO, "agency",
            "Swath Width: Image and alternating polarisation modes: up to 100km, Wave mode:5km, Wide swath and global monitoring modes: 400km or more"),
    ],
    "disagreements": [
        {"field": "ground_detail", "values": [{"text": "Global Monitoring 1 km", "src": [3]}, {"text": "Global Monitoring 950 m", "src": [9]}],
         "show": "Global Monitoring 1 km", "why": "ESA's instrument description gives 1 km (about 1000 m) in two places."},
        {"field": "swath", "values": [{"text": "Image mode swaths 57.8 to 109.0 km", "src": [4]}, {"text": "Image mode up to 100 km", "src": [10]}],
         "show": "Image mode swaths about 58 to 109 km", "why": "The per-swath table on the same ESA page is more detailed than its summary line."},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": [],
})

part = {
    "batch": "SAR",
    "satellites_owned": ["nisar", "biomass", "sentinel-1a", "sentinel-1b", "sentinel-1c", "sentinel-1d", "alos",
                         "alos-2", "rcm-1", "rcm-2", "rcm-3", "radarsat-1", "seasat", "ers-1", "ers-2", "envisat"],
    "instruments": instruments,
    "by_satellite": {
        "nisar": ["nisar-l-sar", "nisar-s-sar"],
        "biomass": ["biomass-sar"],
        "sentinel-1a": ["c-sar-s1"],
        "sentinel-1b": ["c-sar-s1"],
        "sentinel-1c": ["c-sar-s1"],
        "sentinel-1d": ["c-sar-s1"],
        "alos": ["palsar", "prism-alos", "avnir-2"],
        "alos-2": ["palsar-2"],
        "rcm-1": ["rcm-sar"],
        "rcm-2": ["rcm-sar"],
        "rcm-3": ["rcm-sar"],
        "radarsat-1": ["radarsat-1-sar"],
        "seasat": ["seasat-sar"],
        "ers-1": ["ami-sar", "ami-wind", "ra-ers"],
        "ers-2": ["ami-sar", "ami-wind", "ra-ers"],
        "envisat": ["asar", "ra-2"],
    },
    "also_carries": {
        "sentinel-1c": ["AIS receiver that picks up ship identification signals"],
        "sentinel-1d": ["AIS receiver that picks up ship identification signals"],
        "rcm-1": ["AIS receiver that picks up ship identification signals"],
        "rcm-2": ["AIS receiver that picks up ship identification signals"],
        "rcm-3": ["AIS receiver that picks up ship identification signals"],
        "seasat": ["ALT radar altimeter", "SASS wind scatterometer", "SMMR scanning multichannel microwave radiometer",
                   "VIRR visible and infrared radiometer"],
        "ers-1": ["ATSR along-track scanning radiometer", "MWR microwave radiometer", "PRARE tracking system",
                  "laser retro-reflector"],
        "ers-2": ["ATSR-2 along-track scanning radiometer", "GOME ozone spectrometer", "MWR microwave radiometer",
                  "PRARE tracking system", "laser retro-reflector"],
        "envisat": ["MERIS imaging spectrometer", "AATSR along-track scanning radiometer", "MIPAS infrared limb sounder",
                    "GOMOS star-occultation spectrometer", "SCIAMACHY atmospheric spectrometer", "MWR microwave radiometer",
                    "DORIS orbit-tracking receiver", "laser retro-reflector"],
    },
    "inventory_contradictions": [
        {"satellite": "sentinel-1c", "field": "sensors[0].resolution_m",
         "inventory_says": "IW 5 x 20; EW 25 x 80; SM 4 x 5 (OSCAR)",
         "source_says": "Stripmap slightly better than 5 m by 5 m; EW 20 m by 40 m",
         "url": S1,
         "quote": "Stripmap (SM) mode acquires data with an 80 km swath at slightly better than 5 m by 5 m spatial resolution (single look). ... EW mode acquires data over a 400 km swath at 20 m by 40 m spatial resolution."},
        {"satellite": "sentinel-1d", "field": "sensors[0].resolution_m",
         "inventory_says": "IW 5 x 20; EW 25 x 80; SM 4 x 5 (OSCAR)",
         "source_says": "Stripmap slightly better than 5 m by 5 m; EW 20 m by 40 m",
         "url": S1,
         "quote": "Stripmap (SM) mode acquires data with an 80 km swath at slightly better than 5 m by 5 m spatial resolution (single look). ... EW mode acquires data over a 400 km swath at 20 m by 40 m spatial resolution."},
        {"satellite": "biomass", "field": "sensors[0].swath_km",
         "inventory_says": "50-60 per sub-swath (three sub-swaths)",
         "source_says": "three swaths 55, 53 and 45 km wide",
         "url": CEOS + "1722",
         "quote": "Stripmap with three swath (steered by rolling the satellite) with swath widths of 55, 53 and 45 km"},
        {"satellite": "nisar", "field": "sensors[1].resolution_m (S-SAR)",
         "inventory_says": "2-6 (OSCAR)",
         "source_says": "6 m along track (azimuth); 2-25 m in slant range",
         "url": CEOS + "1665",
         "quote": "Resolution 6m (Azimuth), 2-25 m (Slant Range) [Best Resolution: 6m]"},
        {"satellite": "radarsat-1", "field": "instrument",
         "inventory_says": "beams steerable across a 500 km wide band",
         "source_says": "the beam could be steered to collect data over a 1175 km wide area using seven beam modes",
         "url": ESA_RS_DESC,
         "quote": "synthetic aperture radar (SAR) instrument that could be steered to collect data over a 1175 km wide area using seven beam modes"},
        {"satellite": "radarsat-1", "field": "sensors[0].notes (Fine beam)",
         "inventory_says": "Fine about 8-9 m over 50 km at 37-47 deg",
         "source_says": "Fine: 8 m over 45 km at 37 - 47 deg",
         "url": CEOS + "456",
         "quote": "Fine: 8 m (1 look) ... Fine: 45 km (inc.: 37 - 47 deg)"},
    ],
    "notes": (
        "swath.km is the width in the main or standard mode, with every mode in swath.text: Sentinel-1 IW 250 km "
        "(SentiWiki calls IW the main mode over land); PALSAR and PALSAR-2 Fine 70 km; RCM Medium Resolution 50 m, 350 km "
        "(CSA: 'designed as a medium-resolution mission'); RADARSAT-1 Standard 100 km; ASAR Image mode 100 km; "
        "Biomass the widest of its three swaths, 55 km. ground_detail.typical is null where no source names a typical "
        "mode (NISAR L and S, PALSAR-2, RCM, ASAR). "
        "Sources not used for a field: ALOS-2 also carries the CIRC infrared camera and the SPAISE2 AIS receiver, but no "
        "JAXA page read today lists them, so also_carries for alos-2 is left empty. The inventory's RCM revisit "
        "'12 days each' was not found on the CSA pages read (they give only the constellation's four-day exact revisit); "
        "not a contradiction, just unconfirmed. Seasat: ASF says 106 days of operation, NASA NSSDCA says '105 days in "
        "orbit' and that it failed on October 10, 1978; CEOS gives an end-of-life date of 08 Oct 1978. ERS-2: a tape "
        "recorder failure on 22 June 2003 limited its low-bit-rate instruments to real-time coverage near ESA stations "
        "(ESA ERS description); ESA's page does not say in so many words that the wind scatterometer is one of them, so "
        "no per-satellite note was added for ami-wind. Sentinel-1: SentiWiki gives the EW swath as 400 km in its text "
        "and 410 km in its table (recorded as a disagreement; the inventory's 1c/1d sensors use 410). The NISAR "
        "handbook used is the 2019 first edition (the 2025 second edition's PDF link was not found on the NASA page). "
        "PALSAR-2's 1270 MHz in the CEOS database looks carried over from PALSAR; JAXA's appendix gives three "
        "selectable centre frequencies. CEOS instrument ids used: 1526 NISAR L-SAR, 1665 NISAR S-SAR, 1722 Biomass, "
        "939 Sentinel-1, 364 PALSAR, 363 AVNIR-2, 443 PRISM, 1589 PALSAR-2, 946 RCM, 456 RADARSAT-1, 433 AMI image "
        "mode, 435 AMI scatterometer, 344 ASAR."
    ),
}

json.dump(part, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print("wrote", sys.argv[1], len(instruments), "instruments")
