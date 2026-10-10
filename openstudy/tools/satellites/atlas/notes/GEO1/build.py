# Builds SCR/parts/GEO1.json (scratch helper; not part of the repo).
import json
import os

READ = "2026-10-10"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "parts", "GEO1.json")


def S(url, publisher, quote, kind="agency", via=None):
    d = {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": READ}
    if via:
        d["via"] = via
    return d


def spec(kind, text, src, bands=None, rng=None, unit=None, radar_band=None, cf=None, fu=None, wl=None, wlu=None):
    return {"kind": kind, "bands": bands, "range": rng, "unit": unit, "radar_band": radar_band,
            "centre_frequency": cf, "frequency_unit": fu, "wavelength": wl, "wavelength_unit": wlu,
            "text": text, "src": src}


# ---------------------------------------------------------------- URLs
OSPO_GUIDE = "https://www.ospo.noaa.gov/resources/documents/PDFs/Beginners_Guide_to_GOES-R_Series_Data.pdf"
OSPO_STATUS = "https://www.ospo.noaa.gov/Operations/GOES/status.html"
ABI_TECH = "https://www.goes-r.gov/spacesegment/ABI-tech-summary.html"
ABI_PAGE = "https://www.goes-r.gov/spacesegment/abi.html"
GLM_PAGE = "https://www.goes-r.gov/spacesegment/glm.html"
GOESNOP = "https://www.nasa.gov/pdf/112855main_GOESNOPWeb1.pdf"
FCI_GUIDE = "https://user.eumetsat.int/strapi/api/user-guides?filters%5Bslug%5D=mtg-fci-level-1c-data-guide"
LI_GUIDE = "https://user.eumetsat.int/strapi/api/user-guides?filters%5Bslug%5D=mtg-li-level-2-data-guide"
IRS_GUIDE = "https://user.eumetsat.int/strapi/api/user-guides?filters%5Bslug%5D=mtg-irs-level-1-data-guide"
SEVIRI_GUIDE = "https://user.eumetsat.int/strapi/api/user-guides?filters%5Bslug%5D=msg-high-rate-seviri-level-1-5-data-guide"
EUM_SERIES = "https://www.eumetsat.int/our-satellites/meteosat-series"
EUM_MSG_SERV = "https://www.eumetsat.int/msg-services"
EUM_MSG_INSTR = "https://www.eumetsat.int/meteosat-second-gen-instruments"
EUM_MFG = "https://www.eumetsat.int/meteosat-first-generation"
EUM_S4 = "https://www.eumetsat.int/sentinel-4"
EUM_MVIRI_CDR = "https://api.eumetsat.int/data/browse/1.0.0/collections/EO%3AEUM%3ADAT%3A0880?format=json"
EUM_IRS_COLL = "https://api.eumetsat.int/data/browse/1.0.0/collections/EO%3AEUM%3ADAT%3A0741?format=json"
EUM_IMG_SERV = "https://www.eumetsat.int/meteosat-third-generation-imaging-services"
ESA_FCI = "https://www.esa.int/Applications/Observing_the_Earth/Meteorological_missions/Meteosat_Third_Generation/Flexible_Combined_Imager"
ESA_LI = "https://www.esa.int/Applications/Observing_the_Earth/Meteorological_missions/Meteosat_Third_Generation/Lightning_Imager"
ESA_IRS = "https://www.esa.int/Applications/Observing_the_Earth/Meteorological_missions/Meteosat_Third_Generation/Infrared_Sounder"
ESA_MTGI2 = "https://www.esa.int/Applications/Observing_the_Earth/Meteorological_missions/meteosat_third_generation/MTG-I2_completes_Europe_s_latest_weather_trio"
ESA_MTGI2_ORBIT = "https://www.esa.int/Applications/Observing_the_Earth/Meteorological_missions/meteosat_third_generation/MTG-I2_reaches_its_final_orbit"
ESA_MTGI_KIT = "https://esamultimedia.esa.int/docs/EarthObservation/MTG-I_mission_kit_260706.pdf"
ESA_WHY_MSG = "https://www.esa.int/Applications/Observing_the_Earth/Meteorological_missions/Meteosat/Why_we_need_MSG"
ESA_S4_SPEC = "https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-4/Sentinel-4_spectrometer"
ESA_S4_FACTS = "https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-4/Facts_and_Figures"
ESA_S4_BROCH = "https://esamultimedia.esa.int/docs/EarthObservation/SENTINEL_4_brochure_250619.pdf"
ESA_S4_FIRST = "https://www.esa.int/Applications/Observing_the_Earth/Copernicus/Sentinel-4/Sentinel-4_offers_first_glimpses_of_air_pollutants"
TEMPO_INSTR = "https://tempo.si.edu/instrument.html"
TEMPO_OVER = "https://tempo.si.edu/overview.html"
EPIC_PAGE = "https://epic.gsfc.nasa.gov/about/epic"
NISTAR_PAGE = "https://epic.gsfc.nasa.gov/about/nistar"
GERB_BAMS = "https://journals.ametsoc.org/view/journals/bams/86/7/bams-86-7-945.xml"
GGSPS = "https://ggsps.rl.ac.uk/"

NOAA_OSPO = "NOAA NESDIS OSPO"
NOAA_GOESR = "NOAA NESDIS (GOES-R program)"
EUM = "EUMETSAT"
EUM_UP = "EUMETSAT (User Portal data guide)"
ESA = "ESA"

GOESR_SATS = ["goes-19", "goes-18", "goes-16", "goes-17"]
MSG_SATS = ["meteosat-8", "meteosat-9", "meteosat-10", "meteosat-11"]

# ---------------------------------------------------------------- ABI
abi = {
    "id": "abi", "acronym": "ABI", "name": "Advanced Baseline Imager",
    "satellites": GOESR_SATS,
    "type": "visible and infrared imager",
    "measures": "Sunlight reflected by clouds, land and sea, and heat given off by them, in 16 bands from visible blue light to thermal infrared.",
    "spectrum": spec("optical and infrared",
                     "16 bands from 0.47 µm (blue) to 13.3 µm (thermal infrared): 2 visible, 4 near-infrared and 10 infrared",
                     [0, 1], bands=16, rng=[0.47, 13.3], unit="µm"),
    "ground_detail": {"best": 0.5, "typical": 2, "unit": "km",
                      "text": "0.5 km in the red visible band; 1 km or 2 km in the other bands",
                      "src": [0, 2]},
    "swath": None,
    "revisit": {"text": "full disk every 10 minutes; the continental US (or the Pacific US) every 5 minutes; two movable 1,000 by 1,000 km areas every 60 seconds, or one every 30 seconds",
                "scope": "fixed view", "src": [3, 4, 5]},
    "per_satellite": [
        {"satellites": ["goes-19"], "note": "GOES-East since 7 April 2025, at 75.2° W.", "src": [6, 7]},
        {"satellites": ["goes-18"], "note": "GOES-West since 4 January 2023, at 137.0° W.", "src": [8, 9]},
        {"satellites": ["goes-16"], "note": "Was GOES-East from 18 December 2017 to 7 April 2025; now kept in on-orbit storage at 104.7° W as the backup satellite.", "src": [10, 11]},
        {"satellites": ["goes-17"], "note": "Was GOES-West from 12 February 2019 to 4 January 2023. A cooling fault (loop heat pipe) made some infrared images saturate in seasons of extra solar heating, so from February 2020 it used a reduced scan timeline then. Now in on-orbit storage.", "src": [10, 12, 13]},
    ],
    "infer": "Where storms, hurricanes and fires form and how fast they grow, by day and night. Cloud-top temperature, water vapour, and dust, smoke or volcanic ash told apart from cloud. Winds traced by following clouds and water vapour from one image to the next.",
    "sources": [
        S(OSPO_GUIDE, NOAA_OSPO, "ABI is a multi-channel passive imaging radiometer that images Earth’s weather, oceans and environment with 16 spectral bands (2 visible, 4 near-infrared, and 10 infrared channels). ... Spatial resolution is 0.5, 1, or 2 km, depending on the band"),
        S(ABI_TECH, NOAA_GOESR, "| 1 | 0.47 | Visible | Blue | 1 ... | 16 | 13.3 | Infrared | CO2 longwave | 2"),
        S(ABI_TECH, NOAA_GOESR, "| 2 | 0.64 | Visible | Red | 0.5"),
        S(OSPO_GUIDE, NOAA_OSPO, "Mode 6 - The default operational mode for GOES-East & West. Produces a full disk every 10 minutes, a CONUS/PACUS image every 5 minutes, and images of both mesoscale domains every 60 seconds."),
        S(OSPO_GUIDE, NOAA_OSPO, "Mesoscale domains are 1,000 by 1,000 km movable rectangular regions."),
        S(OSPO_GUIDE, NOAA_OSPO, "In Mode 6, the ABI on both GOES-East and GOES-West scans either the same mesoscale domain every 30 seconds, or two separate mesoscale domains every 60 seconds."),
        S(OSPO_STATUS, NOAA_OSPO, "GOES-19 became GOES-EAST on April 7th, 2025 at 1500 UTC, replacing GOES-16."),
        S(OSPO_STATUS, NOAA_OSPO, "Spacecraft Location: 75.2W"),
        S(OSPO_STATUS, NOAA_OSPO, "GOES-18 became GOES-WEST at 1800Z on January 4, 2023, replacing GOES-17."),
        S(OSPO_STATUS, NOAA_OSPO, "Spacecraft Location: 137.0 West"),
        S(OSPO_GUIDE, NOAA_OSPO, "Operational position GOES-East GOES-West GOES-West GOES-East Operations start Dec. 18, 2017 Feb. 12, 2019 Jan. 4, 2023 Apr. 7, 2025 Operations end Apr. 7, 2025 Jan. 4, 2023"),
        S(OSPO_STATUS, NOAA_OSPO, "Spacecraft Location: 104.7 West (location as of June 2025) ... Operational Status: On-Orbit Storage ... Notes: GOES-16 has replaced GOES-17 and GOES-14 (tandem) as the \"GOES-BACKUP\" satellite should GOES-18 or -19 need replacement on June 12, 2025."),
        S(OSPO_GUIDE, NOAA_OSPO, "A “cooling timeline” version of Mode 3 was also utilized by GOES-17, starting in February 2020, to mitigate image saturation due to the loop heat pipe (LHP) anomaly during the seasons of extra solar heating (late Feb-early April, late Aug-early Oct)."),
        S(OSPO_STATUS, NOAA_OSPO, "GOES-16 | On-Orbit Storage | BLUE | GOES-17 | On-Orbit Storage | BLUE"),
        S(ABI_PAGE, NOAA_GOESR, "The remaining ten are infrared channels that track temperature, clouds, volcanic ash, water vapor, ozone, and wind."),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {"swath": "it sees the whole disk of the Earth from a fixed point in geostationary orbit"},
    "pointers": [],
}

# ---------------------------------------------------------------- GLM
glm = {
    "id": "glm", "acronym": "GLM", "name": "Geostationary Lightning Mapper",
    "satellites": GOESR_SATS,
    "type": "lightning imager",
    "measures": "Brief flashes of light from lightning inside clouds, between clouds and to the ground, seen from above by day and night.",
    "spectrum": spec("optical", "one narrow near-infrared band at 777.4 nm", [0, 1], bands=1, wl=[777.4], wlu="nm"),
    "ground_detail": {"best": 8, "typical": None, "unit": "km",
                      "text": "8 km below the satellite, 14 km at the edge of its view", "src": [1]},
    "swath": None,
    "revisit": {"text": "continuous: 500 images of the Earth every second (a 2 ms frame), up to 52° N latitude",
                "scope": "fixed view", "src": [1, 2]},
    "per_satellite": [],
    "infer": "Where lightning is striking, over land and open ocean, and how fast it is increasing; a sudden jump often comes before severe weather. Lightning likely to start wildfires, and storms built by fire smoke. It also catches bright meteors.",
    "sources": [
        S(GLM_PAGE, NOAA_GOESR, "The Geostationary Lightning Mapper (GLM) is a single-channel, near-infrared optical detector on the GOES-R Series satellites."),
        S(GLM_PAGE, NOAA_GOESR, "Near uniform spatial resolution 8 km nadir, 14 km edge fov Coverage up to 52 deg N lat 70-90% flash detection day and night Single band 777.4 nm 2 ms frame rate"),
        S(GLM_PAGE, NOAA_GOESR, "The instrument takes 500 images of Earth every second, allowing it to measure the shape of a meteor’s light curve"),
    ],
    "disagreements": [], "unverified": [],
    "not_applicable": {"swath": "it stares at the whole disk from a fixed point in geostationary orbit"},
    "pointers": [],
}

# ---------------------------------------------------------------- GOES Imager (GOES-N/O/P)
goes_imager = {
    "id": "goes-imager", "acronym": "GOES Imager", "name": "GOES Imager (GOES-N, O, P series)",
    "satellites": ["ews-g2"],
    "type": "visible and infrared imager",
    "measures": "Sunlight reflected by clouds and the surface in one visible channel, and heat and water vapour in four infrared channels.",
    "spectrum": spec("optical and infrared",
                     "5 channels from 0.52 to 13.70 µm: one visible (0.52-0.71 µm) and four infrared",
                     [0, 1], bands=5, rng=[0.52, 13.70], unit="µm"),
    "ground_detail": {"best": 1, "typical": 4, "unit": "km",
                      "text": "1 km in the visible channel, 4 km in the infrared channels (the 13.00-13.70 µm channel is 8 km on GOES-N, 4 km on GOES-O and GOES-P)",
                      "src": [1, 2]},
    "swath": None,
    "revisit": {"text": "scans a chosen 3,000 by 3,000 km area in three minutes, or a 1,000 by 1,000 km area in 41 seconds",
                "scope": "fixed view", "src": [3]},
    "per_satellite": [],
    "infer": "Cloud cover by day and night, cloud height and temperature, water vapour, and sea surface temperature. Fog at night, water and ice clouds told apart, and hot spots such as fires and volcanoes. Its few channels and coarse infrared pixels show less than newer imagers.",
    "sources": [
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "imaging radiometer that uses data obtained from its five channels to continuously produce images of the Earth’s surface"),
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "visible - 0.52 - 0.71 Daytime cloud cover 1 3.73 - 4.07 Nighttime cloud cover 4 5.80 - 7.30 Water vapor 4 10.20 - 11.20 Earth and cloud images; sea surface temperature and water vapor 4 13.00 - 13.70 Cloud cover and cloud height 8 on GOES-N; 4 on GOES-O&P"),
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "Each range of Imager wavelengths generates images with square pixels that are 1 km, 4 km, or 8 km on each side. ... Note that the resolution for the 13.00 - 13.70 µm wavelength changes for GOES-O&P, from 8km to 4 km."),
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "The rate of scanning allows the instrument to gather data in its five spectral channels while stepping north-to-south from a 1,864 x 1,864-mile area (3,000 x 3,000 km) in three minutes and from an area of 621 x 621 miles (1,000 x 1,000 km) in just 41 seconds."),
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "It allows users to identify fog at night, distinguish between water and ice clouds during daytime hours, detect hot spots (such as volcanoes and forest fires), locate a hurricane eye, and acquire measurements of ground and sea surface temperatures."),
        S(ABI_PAGE, NOAA_GOESR, "It provides three times more spectral data with four times the resolution, and delivers it five times faster than the previous GOES-N series, which launched its final satellite in 2010."),
    ],
    "disagreements": [],
    "unverified": [{"field": "revisit.full_disk", "why": "no agency page found giving the full-disk time of this imager on EWS-G2; the brochure gives only area scan times"}],
    "not_applicable": {"swath": "it scans chosen areas of the disk from a fixed point in geostationary orbit"},
    "pointers": ["https://space.oscar.wmo.int/satellites/view/ews_g2"],
}

# ---------------------------------------------------------------- GOES Sounder (O)
goes_sounder = {
    "id": "goes-sounder", "acronym": "GOES Sounder", "name": "GOES Sounder (GOES-N, O, P series)",
    "satellites": ["ews-g2"],
    "type": "infrared sounder",
    "measures": "Heat given off by the air at different heights, in 18 infrared bands and one visible band, to work out temperature, moisture and ozone through the atmosphere.",
    "spectrum": spec("optical and infrared",
                     "19 channels: one visible (0.70 µm) and 18 infrared, centred from 3.74 to 14.71 µm",
                     [0, 1, 2], bands=19, rng=[0.70, 14.71], unit="µm"),
    "ground_detail": {"best": 10, "typical": 10, "unit": "km", "text": "10 km round footprint in every channel", "src": [3]},
    "swath": None,
    "revisit": None,
    "per_satellite": [],
    "infer": "Temperature and moisture profiles of the air, surface and cloud-top temperatures, and ozone. How unstable the air is, which shows where severe storms may form. Clouds block the infrared soundings below them.",
    "sources": [
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "The Sounder probes the atmosphere measuring emitted radiation in one visible band and 18 thermal bands that are sensitive to temperature, moisture, and ozone as well as to reflected solar radiation."),
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "Longwave 14.71 1 Temperature sounding ... 4.13 3.98 3.74 0.70 Temperature sounding"),
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "the reflected solar energy bypasses the filter wheel completely and goes directly to the 19th channel visible detector."),
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "All Sounder channels generate data that have circular pixels with 10-km (6.2-mile) diameters."),
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "It gathers data over an approximately circular area extending from 60° north to 60° south latitude, allowing meteorologists to deduce atmospheric temperature and moisture profiles, surface and cloud-top temperatures, and ozone distributions"),
        S(GOESNOP, "NASA / NOAA (GOES-N,O,P brochure)", "Cloud contaminated soundings are operationally flagged and are not used."),
    ],
    "disagreements": [],
    "unverified": [{"field": "revisit", "why": "no agency page found giving how often the sounder covers an area on EWS-G2"},
                   {"field": "per_satellite", "why": "the sounder on EWS-G2 is reported as degraded, but the status page that would say so (NESDIS GOES-15 status) refused automated reads"}],
    "not_applicable": {"swath": "it scans chosen areas of the disk from a fixed point in geostationary orbit"},
    "pointers": ["https://space.oscar.wmo.int/satellites/view/ews_g2"],
}

# ---------------------------------------------------------------- FCI
fci = {
    "id": "fci", "acronym": "FCI", "name": "Flexible Combined Imager",
    "satellites": ["meteosat-12", "mtg-i2"],
    "type": "visible and infrared imager",
    "measures": "Sunlight reflected by clouds, land and sea, and heat given off by them, in 16 channels from visible blue light to thermal infrared.",
    "spectrum": spec("optical and infrared",
                     "16 channels centred from 0.444 µm (blue) to 13.3 µm (thermal infrared)",
                     [0, 1], bands=16, rng=[0.444, 13.3], unit="µm"),
    "ground_detail": {"best": 0.5, "typical": 2, "unit": "km",
                      "text": "1 km in the visible and near-infrared channels, 2 km in the infrared channels; four channels are also sent at 0.5 km (visible, near-infrared) or 1 km (infrared)",
                      "src": [1, 2, 3]},
    "swath": None,
    "revisit": {"text": "full disk every 10 minutes from one satellite; the northern quarter of the disk (Europe) every 2.5 minutes from the second",
                "scope": "fixed view", "src": [4, 5]},
    "per_satellite": [
        {"satellites": ["meteosat-12"], "note": "The main satellite at 0° longitude, imaging the full disk every 10 minutes. A fault in its on-board calibration device means blackbody measurements are missing, so noise tables in its data files are empty.", "src": [6, 7]},
        {"satellites": ["mtg-i2"], "note": "Launched on 27 August 2026; once commissioned it is to run the rapid scan of Europe every 2.5 minutes.", "src": [8, 9]},
    ],
    "infer": "Where storms, fog, fires and dust form and how fast they change, by day and night. Cloud-top temperature and height, water vapour, thin cirrus and aerosols such as volcanic ash. True-colour images of Europe and Africa.",
    "sources": [
        S(FCI_GUIDE, EUM_UP, "The FCI has channels over 16 spectral ranges covering visible to infrared wavelengths."),
        S(FCI_GUIDE, EUM_UP, "| VIS 0.4 | 0.444µm | 0.060µm | 1.0km ... | IR 13.3 | 13.300µm | 0.600µm | 2.0km Table 1: FCI spectral channel spectral and spatial properties"),
        S(FCI_GUIDE, EUM_UP, "The spectral channels VIS 0.6, NIR 2.2, IR 3.8 and IR 10.5 are delivered both in Normal Resolution (NR) and High Resolution (HR) spatial sampling configurations."),
        S(FCI_GUIDE, EUM_UP, "| VIS 0.6 | 0.640µm | 0.050µm | 1.0km 0.5km (HR) ... | IR 3.8 | 3.800µm | 0.400µm | 2.0km 1.0km (HR)"),
        S(FCI_GUIDE, EUM_UP, "These requirements are reflected in the design which allows for scanning the full Earth disc in 10 minutes in support of the full disc scanning service (FDSS), or the upper quarter of the disc, ie, Europe) in 2.5 minutes in support of the rapid scanning service (RSS)."),
        S(FCI_GUIDE, EUM_UP, "In the full operational constellation, one MTG-I satellite performs the full Earth-disc scanning in a 10-minute repeat cycle, the second covers the northern quarter of the full disc, ie, LAC4_4 (Figure 4), over Europe in 2.5 minutes."),
        S(EUM_SERIES, EUM, "Meteosat-12 Launched on 13 December 2022 - primary operational satellite at 0 degrees providing full disc imagery every 10 minutes"),
        S(FCI_GUIDE, EUM_UP, "The radiometric noise look-up tables are currently not populated in the Meteosat-12 FCI data files. This issue is due to missing blackbody measurements caused by the FCI on-board calibration device anomaly."),
        S(EUM_SERIES, EUM, "MTG-I2 (to be renamed Meteosat-14 after commissioning) Launched 27 August 2026"),
        S(ESA_MTGI2, ESA, "For MTG-I2, it will provide the rapid scanning service over Europe, delivering new observations every 2.5 minutes."),
        S(ESA_FCI, ESA, "It operates at wavelengths between 0.3 and 13.3 microns, and has a spatial resolution of 1–2 km delivering a full image of Earth every 10 minutes."),
        S(EUM_IMG_SERV, EUM, "Improved detection of very thin cirrus clouds assisted with 1.375µm channel ... True colour imagery available for the first time, supported by new 0.44µm and 0.51µm channels"),
    ],
    "disagreements": [
        {"field": "spectrum", "values": [{"text": "0.444 µm to 13.3 µm", "src": [1]}, {"text": "0.3 to 13.3 microns", "src": [10]}],
         "show": "0.444 µm to 13.3 µm",
         "why": "EUMETSAT's channel table gives each channel's centre wavelength, the shortest being 0.444 µm; ESA's overview page gives a rounder span with no channel table."},
    ],
    "unverified": [],
    "not_applicable": {"swath": "it sees the whole disk of the Earth from a fixed point in geostationary orbit"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/fci"],
}

# ---------------------------------------------------------------- LI
li = {
    "id": "li", "acronym": "LI", "name": "Lightning Imager",
    "satellites": ["meteosat-12", "mtg-i2"],
    "type": "lightning imager",
    "measures": "Brief flashes of light from lightning inside clouds, between clouds and to the ground, seen from above by day and night with four cameras.",
    "spectrum": spec("optical", "a narrow near-infrared band at 777.4 nm, 1.9 nm wide, where lightning makes oxygen glow", [0], wl=[777.4], wlu="nm"),
    "ground_detail": {"best": 4.5, "typical": 7, "unit": "km",
                      "text": "4.5 km below the satellite, about 7 km over central Europe", "src": [1]},
    "swath": None,
    "revisit": {"text": "continuous, day and night, with a 1 ms frame; covers 84% of the Earth disk seen from 0° longitude, including all EUMETSAT member states",
                "scope": "fixed view", "src": [2, 3]},
    "per_satellite": [],
    "infer": "Where lightning is striking across Europe, Africa and the nearby oceans, and how fast it is increasing; a jump in lightning warns of a strengthening storm. Useful for aircraft routing and for tracking storms over sea, where radar is scarce. It cannot tell cloud-to-ground from cloud-to-cloud flashes.",
    "sources": [
        S(LI_GUIDE, EUM_UP, "Spectral band: narrowband filter centred over the neutral oxygen triplet at 777.4nm with 1.9nm bandwidth"),
        S(LI_GUIDE, EUM_UP, "The spatial resolution of LI varies within its FOV: at sub-satellite point the sampling distance is 4.5km, while over central Europe it is about 7km (see Figure 1)."),
        S(LI_GUIDE, EUM_UP, "the required FOV coverage for the mission is 84% of the Earth disc observable from the 0° longitude geostationary position, and 100% of the territories of all the EUMETSAT member states."),
        S(LI_GUIDE, EUM_UP, "Temporal sampling: the integration time (frame rate) of 1ms period is comparable to the typical duration of pulses"),
        S(LI_GUIDE, EUM_UP, "The so-called LI Optical Head (LOH) includes four identical optical cameras (OC)."),
        S(ESA_LI, ESA, "It provides a continuous monitoring of more than 80% of the Earth disc for detecting lightning discharges taking place either between clouds or from cloud and ground."),
        S(ESA_LI, ESA, "The detection chain monitors these events, in a narrow spectral band centred on 777 nm, with a detector readout rate of 1 kHz and a spatial resolution around 10 km."),
        S(EUM_SERIES, EUM, "Four cameras cover more than 86% of the Earth disc visible from the satellite and detect lightning including cloud-to-cloud, cloud-to-ground, and intracloud flashes."),
        S(EUM_IMG_SERV, EUM, "Note: with optical pulse detection, it is not possible to distinguish between cloud-to-ground and cloud-to-cloud lightning"),
        S(ESA_MTGI2, ESA, "The Lightning Imager carried on MTG-I2 provides exactly the same capabilities and can be used for very accurate, short-term forecasting of rapidly evolving weather conditions"),
    ],
    "disagreements": [
        {"field": "ground_detail", "values": [{"text": "4.5 km below the satellite, about 7 km over central Europe", "src": [1]}, {"text": "around 10 km", "src": [6]}],
         "show": "4.5 km below the satellite, about 7 km over central Europe",
         "why": "The EUMETSAT data guide gives the sampling at the point below the satellite and over Europe; ESA's overview gives one rounded figure."},
        {"field": "revisit", "values": [{"text": "84% of the Earth disk", "src": [2]}, {"text": "more than 80% of the Earth disk", "src": [5]}, {"text": "more than 86% of the Earth disk", "src": [7]}],
         "show": "84% of the Earth disk",
         "why": "84% is the coverage stated in EUMETSAT's technical data guide; the two overview pages give rounded lower or higher figures."},
    ],
    "unverified": [],
    "not_applicable": {"swath": "it stares at most of the disk from a fixed point in geostationary orbit"},
    "pointers": [],
}

# ---------------------------------------------------------------- SEVIRI
seviri = {
    "id": "seviri", "acronym": "SEVIRI", "name": "Spinning Enhanced Visible and InfraRed Imager",
    "satellites": MSG_SATS,
    "type": "visible and infrared imager",
    "measures": "Sunlight reflected by clouds, land and sea, and heat given off by them, in 12 channels: 11 narrow ones plus one broad high-resolution visible channel.",
    "spectrum": spec("optical and infrared",
                     "12 channels: 11 narrow ones centred from 0.6 µm to 13.4 µm, plus one broad high-resolution visible channel",
                     [0, 1, 2], bands=12, rng=[0.6, 13.4], unit="µm"),
    "ground_detail": {"best": 1, "typical": 3, "unit": "km",
                      "text": "3 km below the satellite in 11 channels; 1 km in the high-resolution visible channel", "src": [1]},
    "swath": None,
    "revisit": {"text": "full disk every 15 minutes; in rapid-scan mode the northern third of the disk (Europe) every five minutes",
                "scope": "fixed view", "src": [3, 4]},
    "per_satellite": [
        {"satellites": ["meteosat-8"], "note": "Retired on 1 July 2022.", "src": [5]},
        {"satellites": ["meteosat-9"], "note": "Images the Indian Ocean every 15 minutes from 45.5° E; planned to operate until 2027.", "src": [6, 7]},
        {"satellites": ["meteosat-10"], "note": "Provides the full-disk service from 0° longitude.", "src": [8]},
        {"satellites": ["meteosat-11"], "note": "Provides the rapid scan of Europe and North Africa every five minutes from 9.5° E.", "src": [9]},
    ],
    "infer": "Cloud cover, cloud-top temperature, fog, dust and fires over Europe, Africa and the Atlantic, day and night. Water vapour and ozone channels show air masses; winds are traced by following clouds from image to image. Its long record since 2002 supports climate studies.",
    "sources": [
        S(SEVIRI_GUIDE, EUM_UP, "The Spinning Enhanced Visible and InfraRed Imager (SEVIRI) is MSG's primary instrument and has the capacity to observe the Earth in 12 spectral channels."),
        S(SEVIRI_GUIDE, EUM_UP, "Of these 12 spectral channels, 11 provide measurements with a resolution of 3km at the sub-satellite point with the 12th, the High Resolution Visible (HRV) channel, providing measurements with a resolution of 1km."),
        S(SEVIRI_GUIDE, EUM_UP, "Figure 3: Visible band centred on 0.6µm - Channel 1 (VIS 0.6) ... Figure 13: Carbon Dioxide band centred on 13.4µm - Channel 11 (IR 13.4: CO2) Figure 14: Broadband high-resolution visible band - Channel 12 (HRV)"),
        S(SEVIRI_GUIDE, EUM_UP, "The SEVIRI instrument allows for a complete image scan (Full Earth Scan) once every 15-minute period."),
        S(SEVIRI_GUIDE, EUM_UP, "The rapid scanning service (RSS) scans the northern third of the Meteosat disc every five minutes."),
        S(EUM_SERIES, EUM, "Meteosat-8 Launched on 28 August 2002, retired 1 July 2022"),
        S(EUM_MSG_SERV, EUM, "The operational Indian Ocean Data Coverage (IODC) service is delivered by the Meteosat-9 satellite from its position at 45.5°E. ... The satellite provides image data in twelve spectral channels every 15 minutes."),
        S(EUM_SERIES, EUM, "Meteosat-9 Launched on 22 December 2005 - provides imagery over the Indian Ocean. Operating until 2027."),
        S(EUM_MSG_SERV, EUM, "The nominal coverage of the prime MSG service — the geostationary service from the MSG satellite located at 0 degrees longitude — includes the whole of Europe, the Atlantic Ocean, all of Africa and locations where the elevation to the satellite is greater than or equal to 10°. This service is currently provided by the Meteosat-10 satellite."),
        S(EUM_MSG_SERV, EUM, "The RSS, provided by the Meteosat-11 satellite, delivers rapid scan high rate SEVIRI image data, as well as a selection of advanced meteorological products from a position at 9.5 °E."),
        S(SEVIRI_GUIDE, EUM_UP, "Geostationary satellite data from MSG cover the time range from 28 August 2002 to the present day."),
    ],
    "disagreements": [], "unverified": [],
    "not_applicable": {"swath": "it sees the whole disk of the Earth from a fixed point in geostationary orbit"},
    "pointers": [],
}

# ---------------------------------------------------------------- GERB (O)
gerb = {
    "id": "gerb", "acronym": "GERB", "name": "Geostationary Earth Radiation Budget",
    "satellites": MSG_SATS,
    "type": "broadband radiometer",
    "measures": "All the sunlight the Earth reflects and all the heat it gives off, in two broad channels, to track the Earth's energy balance.",
    "spectrum": spec("optical and infrared",
                     "2 broad channels: sunlight from 0.32 to 4.0 µm, and a total channel from 0.32 to 30 µm; their difference gives the heat given off, 4.0 to 30 µm",
                     [0], bands=2, rng=[0.32, 30], unit="µm"),
    "ground_detail": {"best": "44.6 x 39.3", "typical": None, "unit": "km",
                      "text": "44.6 km north-south by 39.3 km east-west below the satellite", "src": [1]},
    "swath": None,
    "revisit": {"text": "every 15 minutes", "scope": "fixed view", "src": [1]},
    "per_satellite": [
        {"satellites": ["meteosat-8"], "note": "Carried the first GERB to fly, which began sending data on 12 December 2002.", "src": [2, 3]},
    ],
    "infer": "How much sunlight the Earth reflects and how much heat it sends to space, through the day. How clouds, dust and smoke change that balance over Europe and Africa. Its pixels are coarse, so it pairs with an imager for detail.",
    "sources": [
        S(EUM_MSG_INSTR, EUM, "The GERB instrument has two broadband channels: one covering the solar spectrum (0.32 to 4.0µm), the other covering a wider portion of the electromagnetic spectrum (0.32 to 30µm). Together these channels are used to derive the thermal radiation emitted by the Earth in the spectral range 4.0 to 30µm."),
        S(GERB_BAMS, "Harries et al., Bull. Amer. Meteor. Soc. 86(7), 2005 (GERB team)", "Measurements at high absolute accuracy of the reflected sunlight from the Earth, and the thermal radiation emitted by the Earth are made every 15 min, with a spatial resolution at the subsatellite point of 44.6 km (north–south) by 39.3 km (east–west).", kind="paper"),
        S(GERB_BAMS, "Harries et al., Bull. Amer. Meteor. Soc. 86(7), 2005 (GERB team)", "The first GERB instrument is an instrument of opportunity on Meteosat-8", kind="paper"),
        S(GGSPS, "RAL Space (GERB ground segment, STFC)", "The first GERB instrument launched, GERB-2, began data transmission on 12th December 2002. As of April 2018 the current operational instrument is GERB-4."),
        S(EUM_MSG_INSTR, EUM, "GERB fills in the gaps in the thermal radiation spectrum missed by the SEVIRI channels, but measures the thermal radiation at a coarser spatial resolution."),
    ],
    "disagreements": [], "unverified": [],
    "not_applicable": {"swath": "it scans the whole disk from a fixed point in geostationary orbit"},
    "pointers": [],
}

# ---------------------------------------------------------------- MVIRI
mviri = {
    "id": "mviri", "acronym": "MVIRI", "name": "Meteosat Visible and Infrared Imager",
    "satellites": ["meteosat-7"],
    "type": "visible and infrared imager",
    "measures": "Sunlight reflected by clouds and the surface in one visible channel, and heat and water vapour in two infrared channels.",
    "spectrum": spec("optical and infrared", "3 channels: visible, water vapour (infrared) and thermal infrared", [0, 1], bands=3),
    "ground_detail": {"best": 2.5, "typical": 5, "unit": "km",
                      "text": "2.5 km in the visible channel, 5 km in the infrared channels", "src": [2, 3]},
    "swath": None,
    "revisit": {"text": "full disk every 30 minutes", "scope": "fixed view", "src": [0]},
    "per_satellite": [
        {"satellites": ["meteosat-7"], "note": "The last satellite of the first Meteosat generation: launched on 2 September 1997, retired on 31 March 2017.", "src": [4, 5]},
    ],
    "infer": "Cloud cover and cloud-top temperature by day and night, and where the upper air is moist or dry. Winds traced by following clouds and water vapour from image to image. Its records have been reprocessed into long climate data series.",
    "sources": [
        S(ESA_WHY_MSG, ESA, "It builds up images of the Earth's surface and atmosphere in 12 different wavelengths once every 15 minutes, compared to three wavelengths once every 30 minutes for the comparable instrument on earlier Meteosat satellites."),
        S(EUM_MVIRI_CDR, "EUMETSAT (Data Store collection record)", "Release 2 of the Fundamental Climate Data Record (FCDR) of the Meteosat Visible and Infrared Imager (MVIRI) onboard the Meteosat First Generation (MFG) provides georectified, recalibrated, anomaly qualified, and consolidated Level 1.5 data of the visible (VIS), infrared (IR) and water vapor (WV) bands"),
        S(ESA_WHY_MSG, ESA, "SEVIRI can pick out features as small as one kilometre across in the visible compared to 2.5 km for Meteosat. In the infrared, SEVIRI resolves features 3 km across compared with 5 km for Meteosat."),
        S(EUM_MSG_INSTR, EUM, "The improved horizontal image resolution for the visible light spectral channel (1km as opposed to 2.5km) also helps weather forecasters in detecting and predicting the onset or end of severe weather."),
        S(EUM_MFG, EUM, "Meteosat-7, the final satellite in the series, was launched on 2 September 1997."),
        S(EUM_SERIES, EUM, "Meteosat-7 Launched on 2 September 1997, retired 31 March 2017"),
        S(ESA_WHY_MSG, ESA, "Four of the 12 SEVIRI channels look at sunlight reflected from Earth's surface and clouds – compared to just one on Meteosat. The remaining eight channels monitor thermal infrared wavelengths - against two on Meteosat."),
        S(EUM_SERIES, EUM, "The Meteosat satellites are also able to deliver information on winds by observing the displacement of clouds and water vapour patterns"),
    ],
    "disagreements": [],
    "unverified": [{"field": "spectrum.range", "why": "no agency page that curl or WebFetch could read gives the wavelength limits of the three channels"}],
    "not_applicable": {"swath": "it saw the whole disk of the Earth from a fixed point in geostationary orbit"},
    "pointers": [],
}

# ---------------------------------------------------------------- IRS (MTG-S)
irs = {
    "id": "irs-mtg", "acronym": "IRS", "name": "InfraRed Sounder (MTG-S)",
    "satellites": ["mtg-s1"],
    "type": "hyperspectral infrared sounder",
    "measures": "Heat given off by the air and surface, split into 1953 narrow infrared channels, to map temperature and humidity at different heights.",
    "spectrum": spec("infrared",
                     "2 infrared bands, long-wave and mid-wave, recorded as 1953 spectral samples (877 long-wave, 1076 mid-wave); spectral resolution 0.625 cm-1",
                     [0, 1, 2, 3], bands=2),
    "ground_detail": {"best": 4, "typical": None, "unit": "km",
                      "text": "4 km below the satellite, growing to 10 km and more near the edge of the disk", "src": [4]},
    "swath": None,
    "revisit": {"text": "Europe every 30 minutes; the other three parts of the disk are scanned in between, in a sequence that repeats every six hours",
                "scope": "fixed view", "src": [5, 6, 7]},
    "per_satellite": [],
    "infer": "Temperature and humidity at different heights, every half hour over Europe, showing where storms are about to form. Winds at different heights, by tracking moisture patterns. Some trace gases such as ozone and carbon monoxide; thick cloud blocks the view below it.",
    "sources": [
        S(IRS_GUIDE, EUM_UP, "The design of the IRS instrument is based on an infrared Michelson interferometer, which includes a detection chain composed of two types of imaging detectors (MWIR and LWIR)"),
        S(IRS_GUIDE, EUM_UP, "After calibration, the spectral radiances are provided on 877 spectral samples in LWIR and 1076 in MWIR (see section Spectral Grid)."),
        S(IRS_GUIDE, EUM_UP, "The MTG-IRS L1b measurements consist of signal — the radiances for 1953 wavenumbers — and noise."),
        S(ESA_IRS, ESA, "Using interferometric techniques in two spectral bands (longwave infrared and mid-wave infrared), with a spatial resolution of 4 x 4 km and a spectral resolution of 0.625 cm-1, it supports nowcasting applications."),
        S(IRS_GUIDE, EUM_UP, "the spatial sampling on the Earth surface is 4km at nadir, increasing up to 10km, and above, near the limb (Figure 1)."),
        S(IRS_GUIDE, EUM_UP, "LAC 4, the northernmost LAC covering Europe, will be scanned every 30 minutes; LACs 1, 2 and 3 will be imaged in-between, successively (Figure 3 and Figure 4)."),
        S(IRS_GUIDE, EUM_UP, "A repeat sequence is typically six hours long (ie, contains a sequence of 24 LACs) after which it is re-iterated."),
        S(EUM_IRS_COLL, "EUMETSAT (Data Store collection record)", "LAC4 covering Europe is scanned every 30 minutes, and LACs 1, 2 and 3 are scanned in a different sequence."),
        S(ESA_IRS, ESA, "MTG-S scans the full Earth disc every 60 minutes and provides local-area coverage on a repeat cycle of 15 minutes"),
        S(IRS_GUIDE, EUM_UP, "It is, thus, important to note that there is no such concept as a ‘full disc scan’ for IRS"),
        S(EUM_SERIES, EUM, "MTG-S1 (to be renamed Meteosat-13 after commissioning), launched on 1 July 2025"),
        S("https://www.eumetsat.int/meteosat-third-generation-sounding-services", EUM, "Forecasting pollution and monitoring of atmospheric minor constituents will be helped by estimates of diurnal variations of tropospheric contributions of atmospheric trace gases such as O3 and CO"),
    ],
    "disagreements": [
        {"field": "revisit", "values": [{"text": "Europe every 30 minutes; no full-disk scan as such, the sequence repeats every six hours", "src": [5, 6, 9]}, {"text": "full Earth disk every 60 minutes", "src": [8]}],
         "show": "Europe every 30 minutes; the other three parts of the disk are scanned in between, in a sequence that repeats every six hours",
         "why": "EUMETSAT, which operates the satellite, describes the actual scan pattern in its data guide and says IRS has no full-disk scan as such; ESA's page gives a simpler summary."},
    ],
    "unverified": [{"field": "spectrum.range", "why": "the operator's guide gives the band limits only in 10^5 m-1 notation; no readable agency page gives them in cm-1 or µm"}],
    "not_applicable": {"swath": "it steps across the disk from a fixed point in geostationary orbit"},
    "pointers": [],
}

# ---------------------------------------------------------------- UVN (Sentinel-4)
uvn = {
    "id": "uvn-sentinel-4", "acronym": "UVN", "name": "Copernicus Sentinel-4 ultraviolet, visible and near-infrared spectrometer",
    "satellites": ["copernicus-sentinel-4", "mtg-s1"],
    "type": "ultraviolet, visible and near-infrared spectrometer",
    "measures": "Sunlight scattered back by the air and surface, split into fine colour steps in three bands, to measure air pollutants such as nitrogen dioxide, ozone, sulphur dioxide and formaldehyde.",
    "spectrum": spec("ultraviolet",
                     "3 bands: ultraviolet 305-400 nm, visible 400-500 nm, near-infrared 750-775 nm; spectral resolution 0.5 nm (305-500 nm) and 0.12 nm (750-775 nm)",
                     [0, 1, 2], bands=3, rng=[305, 775], unit="nm"),
    "ground_detail": {"best": 8, "typical": None, "unit": "km", "text": "8 km x 8 km", "src": [1, 2]},
    "swath": None,
    "revisit": {"text": "every hour in daylight over Europe and part of North Africa", "scope": "fixed view", "src": [3, 4]},
    "per_satellite": [
        {"satellites": ["copernicus-sentinel-4", "mtg-s1"], "note": "Launched on 1 July 2025 on MTG-S1. First images came out during commissioning; operational service is expected to begin in 2027.", "src": [5, 6, 7]},
    ],
    "infer": "Hour-by-hour maps of nitrogen dioxide, ozone, sulphur dioxide, formaldehyde and aerosols over Europe, showing how pollution builds and drifts during the day. Plumes from traffic, industry, fires and volcanoes. Cloud hides the air below it.",
    "sources": [
        S(ESA_S4_BROCH, ESA, "Sentinel-4’s UVN imaging spectrometer measures solar light reflected by the Earth operating in three bands covering the ultraviolet (305-400 nm), the visible (400-500 ... nm) and the near infrared (750-775 nm) wavelength ranges."),
        S(ESA_S4_BROCH, ESA, "Spatial resolution 8 km x 8 km ... Spectral resolution in nanometres 0.5 nm (305–500 nm range) 0.12 nm (750-775 nm range)"),
        S(EUM_S4, EUM, "The UVN is a spectrometer that measures in the ultraviolet (UV: 305–400nm), the visible (VIS: 400–500nm) and the near infrared (NIR: 750–775nm), with a spatial sampling resolution of around 8km."),
        S(ESA_S4_SPEC, ESA, "Sentinel-4 provides air quality observations every 60 minutes covering Europe and part of north Africa."),
        S(EUM_S4, EUM, "Copernicus Sentinel-4 will monitor air quality, trace gases and aerosols over Europe at high spatial resolution every hour during the day."),
        S(ESA_S4_FIRST, ESA, "The Sentinel-4 spectrometer is still undergoing commissioning for its operational life – so these first images, featured below, are merely an early glimpse of what’s to come."),
        S(ESA_S4_FACTS, ESA, "Launch: 1 July 2025 (embarked on MTG-S1)"),
        S("https://www.eumetsat.int/eumetsat-takes-charge-copernicus-sentinel-4", EUM, "EUMETSAT will now take the mission through the final preparations needed before it becomes operational, including preparing the systems that will process its observations and deliver data and products to users, with operational service expected to begin in 2027."),
    ],
    "disagreements": [], "unverified": [],
    "not_applicable": {"swath": "it scans Europe from a fixed point in geostationary orbit"},
    "pointers": [],
}

# ---------------------------------------------------------------- TEMPO
tempo = {
    "id": "tempo", "acronym": "TEMPO", "name": "Tropospheric Emissions: Monitoring of Pollution",
    "satellites": ["tempo"],
    "type": "ultraviolet-visible spectrometer",
    "measures": "Sunlight scattered back by the air and surface, split into fine colour steps, to measure ozone, nitrogen dioxide, formaldehyde and aerosols over North America.",
    "spectrum": spec("ultraviolet",
                     "293 to 741 nm (ultraviolet and visible) with a gap from 494 to 538 nm, sampled every 0.2 nm; spectral resolution 0.6 nm",
                     [0], rng=[293, 741], unit="nm"),
    "ground_detail": {"best": "2 x 4.75", "typical": None, "unit": "km",
                      "text": "2 km north-south by 4.75 km east-west at the centre of its view (33.5° N, 89.2° W)", "src": [1]},
    "swath": None,
    "revisit": {"text": "North America every daylight hour; on occasion a smaller strip every 10 minutes or less, for events such as wildfires, dust storms or eruptions",
                "scope": "fixed view", "src": [2, 3]},
    "per_satellite": [],
    "infer": "Hour-by-hour maps of air pollution across North America: nitrogen dioxide from traffic and industry, ozone, formaldehyde and aerosols. How pollution builds and drifts through the day, down to neighbourhood scale. Cloud hides the air below it, and it sees only in daylight.",
    "sources": [
        S(TEMPO_INSTR, "Smithsonian Astrophysical Observatory (TEMPO mission team, for NASA)", "Spectral range: 293–741 nm (UV, visible); spectral sampling: 0.2 nm; spectral resolution: 0.6 nm. Two 2D detectors (2048 x 1028 pixels) image the full spectral range except for a gap from 494–538 nm for each geospatial scene."),
        S(TEMPO_INSTR, "Smithsonian Astrophysical Observatory (TEMPO mission team, for NASA)", "Spatial resolution: 2 km/pixel in the North-South direction, 4.75 km/pixel in the East-West direction at the center of the field of regard (33.5° N, 89.2° W)."),
        S(TEMPO_INSTR, "Smithsonian Astrophysical Observatory (TEMPO mission team, for NASA)", "This vantage point allows TEMPO to maintain a constant view of North America so that the instrument's light-collecting mirror can make a complete East to West scan of the field of regard each and every hour during daytime."),
        S(TEMPO_INSTR, "Smithsonian Astrophysical Observatory (TEMPO mission team, for NASA)", "High time resolution (10 minutes or less) “special operations” occur on occasion where a limited East-West region is scanned at high frequency. These can be performed for special science experiments, or to respond to events like wildfires, dust outbreaks, or volcanic eruptions."),
        S(TEMPO_INSTR, "Smithsonian Astrophysical Observatory (TEMPO mission team, for NASA)", "The TEMPO instrument is a grating spectrometer sensitive to visible and ultraviolet wavelengths of light which is attached to the Earth-facing side of the commercial telecommunications satellite IS-40e in geostationary orbit."),
        S(TEMPO_OVER, "Smithsonian Astrophysical Observatory (TEMPO mission team, for NASA)", "This vantage point enables TEMPO to track hourly variations in ozone, nitrogen dioxide, aerosols and other key elements of air pollution from the Atlantic to the Pacific, and from the Yucatán Peninsula to the northern parts of Canada."),
    ],
    "disagreements": [],
    "unverified": [{"field": "spectrum.bands", "why": "it is a spectrometer; the sources give the range and sampling, not a band count"}],
    "not_applicable": {"swath": "its mirror scans North America from a fixed point in geostationary orbit"},
    "pointers": [],
}

# ---------------------------------------------------------------- EPIC
epic = {
    "id": "epic", "acronym": "EPIC", "name": "Earth Polychromatic Imaging Camera",
    "satellites": ["dscovr"],
    "type": "multispectral imager (whole Earth)",
    "measures": "The whole sunlit face of the Earth, photographed from about 1.6 million km away in 10 narrow colours from ultraviolet to near-infrared.",
    "spectrum": spec("optical", "10 narrow channels from 317 nm (ultraviolet) to 780 nm (near-infrared)", [0], bands=10, rng=[317, 780], unit="nm"),
    "ground_detail": {"best": 8, "typical": 24, "unit": "km",
                      "text": "pixels of 8 x 8 km near the equator (sharpness about 12 x 12 km in visible light); images averaged on board to 1024 x 1024 elements, about 24 x 24 km",
                      "src": [1]},
    "swath": None,
    "revisit": {"text": "the whole sunlit side of the Earth every 60 to 100 minutes", "scope": "fixed view", "src": [2]},
    "per_satellite": [],
    "infer": "Ozone, aerosols such as smoke and dust, cloud reflectivity and cloud height over the whole sunlit globe at once. Plant cover and ultraviolet light reaching the ground. Pixels are coarse, and areas near the edge of the disk are seen at a slant.",
    "sources": [
        S(EPIC_PAGE, "NASA GSFC (EPIC team)", "EPIC (Earth Polychromatic Imaging Camera) is a 10-channel spectroradiometer (317 – 780 nm) onboard NOAA’s DSCOVR (Deep Space Climate Observatory) spacecraft."),
        S(EPIC_PAGE, "NASA GSFC (EPIC team)", "The pixel size projected onto the Earth near the equator is 8x8 km squared with an optical resolution of about 12x12 km squared for visible wavelengths. ... To reduce the amount of data transmitted from DSCOVR, four pixels are averaged onboard the spacecraft yielding downloaded images of 1024 x1024 elements at an estimated optical resolution of approximately 24x24 km squared."),
        S(EPIC_PAGE, "NASA GSFC (EPIC team)", "The ten channels are listed in Table 1 along with their primary applications for the data that will be obtained for the entire globe (sunrise to sunset) every 60 to 100 minutes."),
        S(EPIC_PAGE, "NASA GSFC (EPIC team)", "The DSCOVR spacecraft is located at the Earth-Sun Lagrange-1 (L-1) point giving EPIC a unique angular perspective that will be used in science applications to measure ozone, aerosols, cloud reflectivity, cloud height, vegetation properties, and UV radiation estimates at Earth's surface."),
        S(NISTAR_PAGE, "NASA GSFC (EPIC team)", "This point is between the Earth and the Sun, approximately 1.6 million kilometers [1 million miles] from Earth"),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {"swath": "it photographs the whole sunlit disk at once from the L1 point"},
    "pointers": [],
}

# ---------------------------------------------------------------- NISTAR (O)
nistar = {
    "id": "nistar", "acronym": "NISTAR", "name": "NIST Advanced Radiometer",
    "satellites": ["dscovr"],
    "type": "broadband radiometer",
    "measures": "All the sunlight reflected and heat given off by the whole sunlit side of the Earth, measured as one point in four broad channels.",
    "spectrum": spec("optical and infrared", "4 broad channels covering 0.2 µm to 100 µm", [0, 1], bands=4, rng=[0.2, 100], unit="µm"),
    "ground_detail": None,
    "swath": None,
    "revisit": {"text": "continuous view of the sunlit Earth, measured minute by minute", "scope": "fixed view", "src": [0, 2]},
    "per_satellite": [],
    "infer": "The Earth's energy balance: how much sunlight the whole sunlit side reflects and how much heat it sends to space. How that changes with the seasons and with cloud. It gives one number for the whole disk, not a map.",
    "sources": [
        S(NISTAR_PAGE, "NASA GSFC (EPIC team)", "NISTAR employs three electrical substitution radiometers and a photodiode to measure reflected sunlight and infrared emission from the Earth. NISTAR measures the absolute irradiance integrated over the entire sunlit face of Earth in four broadband channels minute-by-minute."),
        S(NISTAR_PAGE, "NASA GSFC (EPIC team)", "NISTAR’s science goal is to provide measurements of the total outgoing radiation from the Earth in the wavelength range of 0.2 μm to 100 μm with an accuracy of 1.5 % or better."),
        S(NISTAR_PAGE, "NASA GSFC (EPIC team)", "NISTAR is an instrument that measures the outgoing radiation from the Earth. It resides on the DSCOVR spacecraft that is orbiting the Lagrangian L-1 point, which affords a continuous view of the “Earth at noon.”"),
        S(NISTAR_PAGE, "NASA GSFC (EPIC team)", "NISTAR has a one degree field of view that acts as one large pixel that encompasses the entire sunlit side of the Earth."),
    ],
    "disagreements": [], "unverified": [],
    "not_applicable": {"ground_detail": "it sees the whole sunlit side of the Earth as one point",
                       "swath": "it sees the whole sunlit side of the Earth at once from the L1 point"},
    "pointers": [],
}

instruments = [abi, glm, goes_imager, fci, li, seviri, mviri, irs, uvn, tempo, epic, goes_sounder, gerb, nistar]

by_satellite = {
    "goes-19": ["abi", "glm"],
    "goes-18": ["abi", "glm"],
    "goes-16": ["abi", "glm"],
    "goes-17": ["abi", "glm"],
    "ews-g2": ["goes-imager", "goes-sounder"],
    "meteosat-12": ["fci", "li"],
    "mtg-i2": ["fci", "li"],
    "meteosat-8": ["seviri", "gerb"],
    "meteosat-9": ["seviri", "gerb"],
    "meteosat-10": ["seviri", "gerb"],
    "meteosat-11": ["seviri", "gerb"],
    "meteosat-7": ["mviri"],
    "mtg-s1": ["irs-mtg", "uvn-sentinel-4"],
    "copernicus-sentinel-4": ["uvn-sentinel-4"],
    "tempo": ["tempo"],
    "dscovr": ["epic", "nistar"],
}

also_carries = {
    "goes-19": ["GMAG magnetometer", "SUVI solar ultraviolet imager", "EXIS solar extreme-ultraviolet and X-ray sensors", "SEISS space-environment particle sensors", "CCOR compact coronagraph"],
    "goes-18": ["GMAG magnetometer", "SUVI solar ultraviolet imager", "EXIS solar extreme-ultraviolet and X-ray sensors", "SEISS space-environment particle sensors"],
    "goes-16": ["magnetometer", "SUVI solar ultraviolet imager", "EXIS solar extreme-ultraviolet and X-ray sensors", "SEISS space-environment particle sensors"],
    "goes-17": ["magnetometer", "SUVI solar ultraviolet imager", "EXIS solar extreme-ultraviolet and X-ray sensors", "SEISS space-environment particle sensors"],
    "ews-g2": ["SEM space-environment monitor (particle sensors, magnetometer, X-ray and extreme-ultraviolet sensors)", "SXI solar X-ray imager", "data collection and search-and-rescue relays"],
    "meteosat-12": ["data collection and retransmission service", "GEOSAR search-and-rescue relay"],
    "mtg-i2": ["data collection and retransmission service", "GEOSAR search-and-rescue relay"],
    "meteosat-8": ["search-and-rescue repeater", "data collection system"],
    "meteosat-9": ["search-and-rescue repeater", "data collection system"],
    "meteosat-10": ["search-and-rescue repeater", "data collection system"],
    "meteosat-11": ["search-and-rescue repeater", "data collection system"],
    "dscovr": ["PlasMag solar-wind plasma and magnetic-field instruments"],
    "tempo": ["hosted on the Intelsat 40e communications satellite"],
}

inventory_contradictions = [
    {"satellite": "goes-16", "field": "list", "inventory_says": "retired",
     "source_says": "On-Orbit Storage at 104.7 West, kept as the GOES-BACKUP satellite (not sending data, but not retired)",
     "url": OSPO_STATUS,
     "quote": "Spacecraft Location: 104.7 West (location as of June 2025) ... Operational Status: On-Orbit Storage ... Notes: GOES-16 has replaced GOES-17 and GOES-14 (tandem) as the \"GOES-BACKUP\" satellite should GOES-18 or -19 need replacement on June 12, 2025."},
    {"satellite": "goes-17", "field": "list", "inventory_says": "retired",
     "source_says": "On-Orbit Storage (not sending data, but not retired)",
     "url": OSPO_STATUS,
     "quote": "GOES-16 | On-Orbit Storage | BLUE | GOES-17 | On-Orbit Storage | BLUE"},
    {"satellite": "mtg-i2", "field": "list", "inventory_says": "upcoming",
     "source_says": "launched 27 August 2026, in commissioning (to be renamed Meteosat-14)",
     "url": EUM_SERIES,
     "quote": "MTG-I2 (to be renamed Meteosat-14 after commissioning) Launched 27 August 2026"},
    {"satellite": "copernicus-sentinel-4", "field": "sensors[0].bands_or_frequency", "inventory_says": "305-400 nm, 400-500 nm (0.5 nm), 755-775 nm (0.2 nm)",
     "source_says": "near-infrared band 750-775 nm, spectral resolution 0.12 nm",
     "url": ESA_S4_BROCH,
     "quote": "Spatial resolution 8 km x 8 km ... Spectral resolution in nanometres 0.5 nm (305–500 nm range) 0.12 nm (750-775 nm range)"},
    {"satellite": "copernicus-sentinel-4", "field": "instrument", "inventory_says": "305-500 nm, 755-775 nm",
     "source_says": "near-infrared band 750-775 nm",
     "url": EUM_S4,
     "quote": "The UVN is a spectrometer that measures in the ultraviolet (UV: 305–400nm), the visible (VIS: 400–500nm) and the near infrared (NIR: 750–775nm), with a spatial sampling resolution of around 8km."},
    {"satellite": "mtg-s1", "field": "sensors[0].bands_or_frequency", "inventory_says": "0.604 cm-1 resolution",
     "source_says": "spectral resolution of 0.625 cm-1",
     "url": ESA_IRS,
     "quote": "Using interferometric techniques in two spectral bands (longwave infrared and mid-wave infrared), with a spatial resolution of 4 x 4 km and a spectral resolution of 0.625 cm-1, it supports nowcasting applications."},
    {"satellite": "meteosat-9", "field": "sensors[1].bands_or_frequency (GERB)", "inventory_says": "0.32-4.0 µm and 0.32-100 µm",
     "source_says": "0.32 to 4.0 µm and 0.32 to 30 µm",
     "url": EUM_MSG_INSTR,
     "quote": "The GERB instrument has two broadband channels: one covering the solar spectrum (0.32 to 4.0µm), the other covering a wider portion of the electromagnetic spectrum (0.32 to 30µm)."},
    {"satellite": "meteosat-10", "field": "sensors[1].bands_or_frequency (GERB)", "inventory_says": "0.32-4.0 µm and 0.32-100 µm",
     "source_says": "0.32 to 4.0 µm and 0.32 to 30 µm",
     "url": EUM_MSG_INSTR,
     "quote": "The GERB instrument has two broadband channels: one covering the solar spectrum (0.32 to 4.0µm), the other covering a wider portion of the electromagnetic spectrum (0.32 to 30µm)."},
    {"satellite": "meteosat-11", "field": "sensors[1].bands_or_frequency (GERB)", "inventory_says": "0.32-4.0 µm and 0.32-100 µm",
     "source_says": "0.32 to 4.0 µm and 0.32 to 30 µm",
     "url": EUM_MSG_INSTR,
     "quote": "The GERB instrument has two broadband channels: one covering the solar spectrum (0.32 to 4.0µm), the other covering a wider portion of the electromagnetic spectrum (0.32 to 30µm)."},
    {"satellite": "meteosat-10", "field": "sensors[1].coverage and resolution_m (GERB)", "inventory_says": "full disk every 5 min; 42000 m",
     "source_says": "measurements every 15 min; 44.6 km (north-south) by 39.3 km (east-west) at the subsatellite point",
     "url": GERB_BAMS,
     "quote": "Measurements at high absolute accuracy of the reflected sunlight from the Earth, and the thermal radiation emitted by the Earth are made every 15 min, with a spatial resolution at the subsatellite point of 44.6 km (north–south) by 39.3 km (east–west)."},
    {"satellite": "dscovr", "field": "sensors[0].resolution_m (EPIC)", "inventory_says": "10000",
     "source_says": "8 x 8 km pixels near the equator (about 12 x 12 km optical resolution); downloaded images about 24 x 24 km",
     "url": EPIC_PAGE,
     "quote": "The pixel size projected onto the Earth near the equator is 8x8 km squared with an optical resolution of about 12x12 km squared for visible wavelengths. ... To reduce the amount of data transmitted from DSCOVR, four pixels are averaged onboard the spacecraft yielding downloaded images of 1024 x1024 elements at an estimated optical resolution of approximately 24x24 km squared."},
    {"satellite": "tempo", "field": "sensors[0].resolution_m", "inventory_says": "2000 x 4750 at the sub-satellite point",
     "source_says": "2 km by 4.75 km at the center of the field of regard (33.5° N, 89.2° W), not at the sub-satellite point",
     "url": TEMPO_INSTR,
     "quote": "Spatial resolution: 2 km/pixel in the North-South direction, 4.75 km/pixel in the East-West direction at the center of the field of regard (33.5° N, 89.2° W)."},
]

notes = ""  # filled below

part = {
    "batch": "GEO1",
    "satellites_owned": ["goes-19", "goes-18", "goes-16", "goes-17", "ews-g2", "meteosat-12", "mtg-i2",
                         "meteosat-8", "meteosat-9", "meteosat-10", "meteosat-11", "meteosat-7", "mtg-s1",
                         "copernicus-sentinel-4", "tempo", "dscovr"],
    "instruments": instruments,
    "by_satellite": by_satellite,
    "also_carries": also_carries,
    "inventory_contradictions": inventory_contradictions,
    "notes": notes,
}

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        part["notes"] = open(sys.argv[1], encoding="utf-8").read().strip()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(part, f, ensure_ascii=False, indent=1)
    print("wrote", os.path.abspath(OUT), len(instruments), "instruments")
