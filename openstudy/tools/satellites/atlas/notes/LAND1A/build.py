"""Build parts/LAND1A.json from the records below (scratch builder; quotes copied from page_text.py output)."""
import json
import os
import sys

SCR = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad"
OUT = os.path.join(SCR, "parts", "LAND1A.json")
READ = "2026-10-10"


def S(url, publisher, quote, kind="agency", via=None):
    d = {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": READ}
    if via:
        d["via"] = via
    return d


USGS_L8 = "https://www.usgs.gov/landsat-missions/landsat-8"
USGS_L9 = "https://www.usgs.gov/landsat-missions/landsat-9"
USGS_L7 = "https://www.usgs.gov/landsat-missions/landsat-7"
USGS_L5 = "https://www.usgs.gov/landsat-missions/landsat-5"
USGS_L4 = "https://www.usgs.gov/landsat-missions/landsat-4"
NASA_L9 = "https://science.nasa.gov/mission/landsat-9/"
NASA_L8 = "https://science.nasa.gov/mission/landsat-8/"
NASA_OLI = "https://science.nasa.gov/mission/landsat/oli/"
NASA_TIRS = "https://science.nasa.gov/mission/landsat/tirs/"
NASA_ETM = "https://science.nasa.gov/mission/landsat/etm-plus/"
L7_HB = ("https://d9-wret.s3.us-west-2.amazonaws.com/assets/palladium/production/s3fs-public/media/files/"
         "LSDS-1927_Landsat7-Data-Users-Handbook-v3.pdf")
EROS_TM = ("https://www.usgs.gov/centers/eros/science/"
           "usgs-eros-archive-landsat-archives-landsat-4-5-thematic-mapper-collection-2")
EROS_MSS = ("https://www.usgs.gov/centers/eros/science/"
            "usgs-eros-archive-landsat-archives-landsat-1-5-multispectral-scanner")
S2 = "https://sentiwiki.copernicus.eu/web/s2-mission"
ESA_PV = "https://earth.esa.int/eogateway/missions/proba-v"
ESA_PV_DESC = "https://earth.esa.int/eogateway/missions/proba-v/description"
ESA_PV_OBJ = "https://earth.esa.int/eogateway/missions/proba-v/objectives"
ESA_VGT = "https://earth.esa.int/eogateway/instruments/vegetation-proba-v"
PV_PAPER = "https://earth.esa.int/eogateway/documents/20142/37627/Proba-V%20Standard%20Products%20and%20Quality"
TERRASCOPE_PV = "https://docs.terrascope.be/DataProducts/PROBA-V/ProductsOverview.html"
CEOS_PV = "https://database.eohandbook.com/database/missionsummary.aspx?missionID=737"
EROS_HYP = "https://www.usgs.gov/centers/eros/science/usgs-eros-archive-earth-observing-one-eo-1-hyperion"
EROS_ALI = "https://www.usgs.gov/centers/eros/science/usgs-eros-archive-earth-observing-one-eo-1-ali"
EROS_EO1 = "https://www.usgs.gov/centers/eros/science/earth-observing-1-eo-1"
EROS_EO1_SENSORS = "https://www.usgs.gov/centers/eros/eo-1-sensors"
NASA_EO1_END = "https://www.nasa.gov/technology/nasa-says-goodbye-to-a-pathfinder-earth-satellite-after-17-years/"
CEOS_EO1 = "https://database.eohandbook.com/database/missionsummary.aspx?missionID=203"

L8_ORBIT_Q = ("Has a 16-day repeat cycle with an equatorial crossing time of 10:12 a.m. +/- 5 minutes "
              "8-day offset with Landsat 9")
L9_CONST_Q = ("By joining Landsat 8 in orbit, Landsat 9 doubles the data that researchers can use to study Earth. "
              "Landsat 9 carries enhanced versions of the instruments on Landsat 8: The Operational Land Imager (OLI) "
              "and the Thermal Infrared Sensor (TIRS). This constellation observes the same location on Earth every "
              "8 days")

# ------------------------------------------------------------------ OLI
oli = {
    "id": "oli", "acronym": "OLI", "name": "Operational Land Imager",
    "satellites": ["landsat-8", "landsat-9"],
    "type": "multispectral imager",
    "measures": ("Sunlight reflected by land, water and cloud in visible, near-infrared and shortwave-infrared light, "
                 "in nine bands, one of them a sharper black-and-white (panchromatic) band."),
    "spectrum": {"kind": "optical", "bands": 9, "range": [0.43, 2.29], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "9 bands from 0.43 to 2.29 µm, including a panchromatic band and a band for spotting thin cirrus cloud",
                 "src": [0, 5]},
    "ground_detail": {"best": 15, "typical": 30, "unit": "m",
                      "text": "15 m in the panchromatic band, 30 m in the other bands", "src": [0, 1]},
    "swath": {"km": 185, "text": "185 km", "src": [1, 3]},
    "revisit": {"text": "every 16 days from each satellite; every 8 days with both satellites working together",
                "scope": "constellation", "src": [2, 4]},
    "per_satellite": [
        {"satellites": ["landsat-9"],
         "note": ("The copy on this satellite, OLI-2, sends 14-bit data against 12-bit on Landsat 8, "
                  "which shows finer differences over dark water and dense forest."),
         "src": [6, 7]},
    ],
    "infer": ("Land cover and how it changes: farms, forests, cities, lakes and coasts, continuing the Landsat record "
              "that began in 1972. Ratios of its red and near-infrared bands show how green plants are, and its cirrus "
              "band picks out thin high cloud. Cloud blocks the view."),
    "sources": [
        S(USGS_L8, "USGS Landsat Missions",
          "Nine spectral bands, including a pan band: Band 1 Coastal Aerosol (0.43 - 0.45 µm) 30 m ... "
          "Band 7 SWIR 2 (2.11 - 2.29 µm) 30 m Band 8 Panchromatic (PAN) (0.50 - 0.68 µm) 15 m "
          "Band 9 Cirrus (1.36 - 1.38 µm) 30 m"),
        S(USGS_L8, "USGS Landsat Missions",
          "Landsat 8 images have 15-meter panchromatic and 30-meter multi-spectral spatial resolutions along a "
          "185 km (115 mi) swath."),
        S(USGS_L8, "USGS Landsat Missions", L8_ORBIT_Q),
        S(NASA_OLI, "NASA Science (Landsat)",
          "OLI provides images with 15-meter panchromatic and 30-meter multi-spectral spatial resolutions across a "
          "185 km wide swath"),
        S(NASA_L9, "NASA Science (Landsat 9)", L9_CONST_Q),
        S(NASA_L9, "NASA Science (Landsat 9)",
          "OLI provides data in the following spectral bands: Band 1: Coastal/Aerosol (0.43 – 0.45 µm) ... "
          "Band 7: Shortwave-Infrared 2 (2.11 – 2.29 µm) Band 8: Panchromatic (0.50 – 0.68 µm) "
          "Band 9: Cirrus (1.36 – 1.38 µm) Spatial resolution: 30 m (VSWIR), 15 m (panchromatic) Data: 14-bit integers"),
        S(USGS_L9, "USGS Landsat Missions",
          "Landsat 9 improvements include higher radiometric resolution for OLI (14-bit quantization increased from "
          "12-bits for Landsat 8) allowing sensors to detect more subtle differences, especially over darker areas "
          "such as water or dense forests."),
        S(NASA_L9, "NASA Science (Landsat 9)",
          "The Operational Landsat Imager 2 (OLI-2) at Ball Aerospace, prelaunch."),
        S(NASA_OLI, "NASA Science (Landsat)",
          "Two new bands were added: a blue band (band 1; 0.433–0.453 μm) primarily for coastal ocean color "
          "observations, and a shortwave infrared band (band 9; 1.360–1.390 μm) positioned over a strong water "
          "vapor absorption feature for cirrus cloud detection."),
        S(EROS_MSS, "USGS EROS",
          "Landsat 1-5 Multispectral Scanner (MSS) Collection 2 Level-1 80-meter multispectral data. Delivered data "
          "processed to 60-meter pixel size. (1972-2013)"),
    ],
    "disagreements": [
        {"field": "spectrum",
         "values": [{"text": "band 1 from 0.43 µm; cirrus band 1.36 - 1.38 µm", "src": [0, 5]},
                    {"text": "band 1 from 0.433 µm; cirrus band 1.360 - 1.390 µm", "src": [8]}],
         "show": "0.43 to 2.29 µm (cirrus band 1.36 - 1.38 µm)",
         "why": ("USGS and NASA's Landsat 9 page give the band edges used for the data products; NASA's OLI "
                 "instrument page gives the design band edges with one more decimal. The difference does not change "
                 "the range shown.")},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/oli"],
}

# ------------------------------------------------------------------ TIRS
tirs = {
    "id": "tirs", "acronym": "TIRS", "name": "Thermal Infrared Sensor",
    "satellites": ["landsat-8", "landsat-9"],
    "type": "thermal infrared imager",
    "measures": "Heat given off by land and water, in two thermal-infrared bands, from which surface temperature is worked out.",
    "spectrum": {"kind": "infrared", "bands": 2, "range": [10.6, 12.51], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "2 bands: 10.6 to 11.19 µm and 11.5 to 12.51 µm", "src": [0, 3]},
    "ground_detail": {"best": 100, "typical": 100, "unit": "m",
                      "text": "100 m (delivered resampled to 30 m pixels)", "src": [3]},
    "swath": {"km": 185, "text": "185 km", "src": [2]},
    "revisit": {"text": "every 16 days from each satellite; every 8 days with both satellites working together",
                "scope": "constellation", "src": [4, 5]},
    "per_satellite": [
        {"satellites": ["landsat-8"],
         "note": "Stray light reached its detectors; a correction has been applied to its thermal data since February 2017.",
         "src": [6]},
        {"satellites": ["landsat-9"],
         "note": "The copy on this satellite, TIRS-2, has improved optics that fix the stray-light problem, and a 5-year design life.",
         "src": [6, 7]},
    ],
    "infer": ("Land surface temperature, used to track how much water crops use and to map hot and cool parts of "
              "cities, lakes and rivers. Its 100 m pixels are coarser than the 30 m images taken alongside. "
              "Cloud blocks it."),
    "sources": [
        S(USGS_L8, "USGS Landsat Missions",
          "Thermal Infrared Sensor (TIRS) Two spectral bands: Band 10 TIRS 1 (10.6 - 11.19 µm) 100 m "
          "Band 11 TIRS 2 (11.5 - 12.51 µm) 100 m"),
        S(NASA_TIRS, "NASA Science (Landsat)",
          "TIRS collects data in two thermal-infrared spectral bands at 100 m spatial resolution. Bands 10 "
          "(10.6-11.2 μm) and 11 (11.5-12.5 μm) allow the sensor to separate Earth's surface temperature from "
          "atmospheric temperature effects."),
        S(NASA_TIRS, "NASA Science (Landsat)",
          "Each QWIP array is 640 detectors long cross-track allowing for overlap between the arrays to produce an "
          "effective linear array of 1850 pixels spanning the 185 km ground swath with a 100 m spatial resolution."),
        S(NASA_L9, "NASA Science (Landsat 9)",
          "TIRS provides data in the following spectral bands: Band 10: Thermal-infrared 1 (10.60 – 11.19 µm) "
          "Band 11: Thermal-infrared 2 (11.50 – 12.51 µm) Spatial resolution: 100 m (resampled to 30 m)"),
        S(USGS_L8, "USGS Landsat Missions", L8_ORBIT_Q),
        S(NASA_L9, "NASA Science (Landsat 9)", L9_CONST_Q),
        S(NASA_TIRS, "NASA Science (Landsat)",
          "Landsat 9 TIRS was designed with additional redundancies to meet requirements for a 5-year design life. "
          "Landsat 8 TIRS had a notable problem with stray light reaching the focal plane. In February 2017, an "
          "algorithm was implemented to correct the thermal data. In Landsat 9, engineers improved optics inside the "
          "sensor to correct this issue, creating a more permanent and comprehensive hardware solution."),
        S(NASA_L9, "NASA Science (Landsat 9)",
          "Engineers at NASA’s Goddard Space Flight Center in Greenbelt, Maryland, work on the Thermal Infrared "
          "Sensor 2 (TIRS-2) instrument."),
        S(NASA_TIRS, "NASA Science (Landsat)",
          "The Thermal Infrared Sensor (TIRS) measures land surface temperature in two thermal-infrared bands using "
          "principles of quantum physics to detect heat emitted from the Earth’s surface. TIRS is an invaluable tool "
          "for tracking and managing water consumption."),
    ],
    "disagreements": [
        {"field": "spectrum",
         "values": [{"text": "10.6 - 11.19 µm and 11.5 - 12.51 µm", "src": [0, 3]},
                    {"text": "10.6 - 11.2 µm and 11.5 - 12.5 µm", "src": [1]}],
         "show": "10.6 to 11.19 µm and 11.5 to 12.51 µm",
         "why": ("USGS and NASA's Landsat 8 and 9 pages give the band edges to two decimals; NASA's TIRS instrument "
                 "page rounds them to one.")},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/tirs"],
}

# ------------------------------------------------------------------ ETM+
etm = {
    "id": "etm-plus", "acronym": "ETM+", "name": "Enhanced Thematic Mapper Plus",
    "satellites": ["landsat-7"],
    "type": "multispectral imager with a thermal band",
    "measures": ("Sunlight reflected by land and water in visible to shortwave-infrared light, plus heat given off, "
                 "in eight bands, one of them a sharper panchromatic band."),
    "spectrum": {"kind": "optical and infrared", "bands": 8, "range": [0.45, 12.50], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "8 bands from 0.45 to 12.50 µm, including a panchromatic band and a thermal band",
                 "src": [0]},
    "ground_detail": {"best": 15, "typical": 30, "unit": "m",
                      "text": "15 m panchromatic, 30 m visible to shortwave infrared, 60 m thermal", "src": [0]},
    "swath": {"km": 185, "text": "185 km", "src": [1, 2]},
    "revisit": {"text": ("every 16 days until April 2022, when it left its standard orbit; with Landsat 8 "
                         "alongside, a place was seen every 8 days"),
                "scope": "one satellite", "src": [3, 9]},
    "per_satellite": [
        {"satellites": ["landsat-7"],
         "note": ("Its scan line corrector failed on 31 May 2003, so every image after that has gaps. "
                  "Science imaging stopped on 19 January 2024."),
         "src": [4, 5]},
    ],
    "infer": ("Land cover and change: forest loss, farmland, city growth, water and ice, in images that match the "
              "earlier and later Landsat cameras. After its scan line corrector failed in 2003, its images have striped "
              "gaps, so scenes are often combined to fill them."),
    "sources": [
        S(USGS_L7, "USGS Landsat Missions",
          "The ETM+ contains eight spectral bands, including a pan and thermal band: Band 1 Blue (0.45 - 0.52 µm) 30 m "
          "... Band 6 Thermal (10.40 - 12.50 µm) 60 m Low Gain / High Gain Band 7 Mid-Infrared (2.08 - 2.35 µm) 30 m "
          "Band 8 Panchromatic (PAN) (0.52 - 0.90 µm) 15 m Ground Sampling Interval (pixel size): 30 m reflective, "
          "60 m thermal"),
        S(NASA_ETM, "NASA Science (Landsat)",
          "As the spacecraft moved forward along its track, the Scan Mirror Assembly (SMA) moved back and forth "
          "collecting solar energy, creating the 185-kilometer swath."),
        S(L7_HB, "USGS (Landsat 7 Data Users Handbook, LSDS-1927)",
          "The SMA provides the cross-track scanning motion to develop a 185 km-wide scene swath."),
        S(L7_HB, "USGS (Landsat 7 Data Users Handbook, LSDS-1927)",
          "The initial 16-day Earth repeat coverage cycle for Landsat 7, known as the swath pattern of the satellite, "
          "was discontinued in April 2022."),
        S(USGS_L7, "USGS Landsat Missions",
          "On May 31, 2003, the Scan Line Corrector (SLC), which compensated for the forward motion of the satellite, "
          "failed. Subsequent efforts to recover the SLC were not successful, and the failure was permanent."),
        S(USGS_L7, "USGS Landsat Missions",
          "To retain the health and safety of the batteries, science imaging was suspended on January 19, 2024."),
        S(USGS_L7, "USGS Landsat Missions",
          "Since June 2003, the sensor has acquired and delivered data with gaps caused by the Scan Line Corrector "
          "(SLC) failure."),
        S(NASA_ETM, "NASA Science (Landsat)",
          "ETM+ captured data in eight spectral bands. Seven of these bands mirrored those collected by the Thematic "
          "Mapper (TM), covering visible, near-infrared, shortwave-infrared, and thermal-infrared wavelengths."),
        S(USGS_L7, "USGS Landsat Missions",
          "Has a 16-day repeat cycle with an equatorial crossing time: 10:00 a.m. (+/- 15 minutes)"),
        S(NASA_L8, "NASA Science (Landsat 8)",
          "It joined Landsat 7, doubling the frequency of observations from every 16 days to every 8 days."),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/etm_plus"],
}

# ------------------------------------------------------------------ TM
tm = {
    "id": "tm", "acronym": "TM", "name": "Thematic Mapper",
    "satellites": ["landsat-4", "landsat-5"],
    "type": "multispectral imager with a thermal band",
    "measures": ("Sunlight reflected by land and water in visible to shortwave-infrared light, plus heat given off, "
                 "in seven bands."),
    "spectrum": {"kind": "optical and infrared", "bands": 7, "range": [0.45, 12.50], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "7 bands from 0.45 to 12.50 µm, including a thermal band", "src": [0, 1]},
    "ground_detail": {"best": 30, "typical": 30, "unit": "m",
                      "text": "30 m; 120 m in the thermal band", "src": [0, 1]},
    "swath": {"km": 185, "text": "185 km", "src": [1, 6]},
    "revisit": {"text": "every 16 days", "scope": "one satellite", "src": [2]},
    "per_satellite": [
        {"satellites": ["landsat-4"],
         "note": "Its sensors collected data until late 1993.",
         "src": [5]},
        {"satellites": ["landsat-5"],
         "note": "Its TM failed in November 2011; very few images were taken from then until May 2012.",
         "src": [2, 4]},
    ],
    "infer": ("Land cover and how it changed from 1982 to 2012: forest clearing, farmland, cities, wetlands and burn "
              "scars. Its thermal band gives a coarse view of surface temperature. Its images match the later Landsat "
              "cameras closely enough to build long records of change."),
    "sources": [
        S(USGS_L5, "USGS Landsat Missions",
          "Seven spectral bands, including a thermal band: Band 1 Visible Blue (0.45 - 0.52 µm) 30 m ... "
          "Band 6 Thermal (10.40 - 12.50 µm) 120 m Band 7 Mid-Infrared (2.08 - 2.35 µm) 30 m "
          "Ground Sampling Interval (pixel size): 30 m reflective, 120 m thermal"),
        S(USGS_L4, "USGS Landsat Missions",
          "Band 7 Mid-Infrared (IR) (2.08 - 2.35 µm) 30 m Ground Sampling Interval (pixel size): 30 m reflective, "
          "120 m thermal Swath width: 185 km (115 miles)"),
        S(EROS_TM, "USGS EROS",
          "The Landsat Thematic Mapper (TM) sensor was carried onboard Landsats 4 and 5 from July 1982 to May 2012 "
          "with a 16-day repeat cycle, referenced to the Worldwide Reference System-2. Very few images were acquired "
          "from November 2011 to May 2012."),
        S(EROS_TM, "USGS EROS",
          "The approximate scene size is 170 km north-south by 183 km east-west (106 mi by 114 mi)."),
        S(USGS_L5, "USGS Landsat Missions",
          "After the TM sensor failed in November 2011, the MSS instrument was brought back online."),
        S(USGS_L4, "USGS Landsat Missions",
          "The sensors onboard the satellite collected data until late 1993, and the satellite was decommissioned on "
          "June 15, 2001."),
        S(S2, "ESA / Copernicus (SentiWiki)",
          "The swath width of Sentinel-2 is 290 km. In comparison, the swath width of Landsat 5 TM and Landsat 7 "
          "ETM+ is 185 km, and the swath width of SPOT-5 is 120 km."),
    ],
    "disagreements": [
        {"field": "swath",
         "values": [{"text": "185 km swath", "src": [1, 6]}, {"text": "183 km east-west scene width", "src": [3]}],
         "show": "185 km",
         "why": ("USGS gives 185 km as the swath width; 183 km is the approximate east-west width of a standard "
                 "processed scene, not the swath.")},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/tm"],
}

# ------------------------------------------------------------------ MSS
mss = {
    "id": "mss", "acronym": "MSS", "name": "Multispectral Scanner",
    "satellites": ["landsat-4", "landsat-5"],
    "type": "multispectral scanner",
    "measures": "Sunlight reflected by land and water in four broad bands of green, red and near-infrared light.",
    "spectrum": {"kind": "optical", "bands": 4, "range": [0.5, 1.1], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "4 bands from 0.5 to 1.1 µm: green, red and near-infrared", "src": [0, 5]},
    "ground_detail": {"best": 57, "typical": 79, "unit": "m",
                      "text": "pixels of 57 x 79 m, about 80 m detail; archive products are resampled to 60 m",
                      "src": [0, 1]},
    "swath": {"km": 185, "text": "185 km", "src": [0]},
    "revisit": {"text": "every 16 days", "scope": "one satellite", "src": [2]},
    "per_satellite": [
        {"satellites": ["landsat-4"],
         "note": "Its sensors collected data until late 1993.",
         "src": [4]},
        {"satellites": ["landsat-5"],
         "note": ("Acquisitions over the United States stopped in 1992 and worldwide in 1999. It was switched back on "
                  "after the TM failed, and collected over 15,000 scenes from June 2012 to January 2013."),
         "src": [3]},
    ],
    "infer": ("Images from this scanner, flown on Landsat 1 to 5, make a land record going back to 1972: forests, "
              "farmland, cities, lakes and ice. Its four broad bands and coarse pixels show large patterns, not fine "
              "detail."),
    "sources": [
        S(USGS_L4, "USGS Landsat Missions",
          "Four spectral bands: Band 1 Visible Green (0.5 to 0.6 µm) Band 2 Visible Red(0.6 to 0.7 µm) "
          "Band 3 Near-Infrared (0.7 to 0.8 µm) Band 4 Near-Infrared (0.8 to 1.1 µm) Data: 100 kHz digital "
          "Six detectors for each reflective band provided six scan lines on each active scan "
          "Ground Sampling Interval (pixel size): 57 x 79 m Swath width: 185 km (115 miles)"),
        S(EROS_MSS, "USGS EROS",
          "Landsat 1-5 Multispectral Scanner (MSS) Collection 2 Level-1 80-meter multispectral data. Delivered data "
          "processed to 60-meter pixel size. (1972-2013)"),
        S(EROS_MSS, "USGS EROS",
          "Landsats 1, 2 and 3 had an 18-day revisit cycle on the Worldwide Reference System-1. Landsats 4 and 5 "
          "maintained a 16-day revisit cycle, and followed the Worldwide Reference System-2."),
        S(USGS_L5, "USGS Landsat Missions",
          "MSS data acquisitions over the United States ceased in 1992 and global acquisitions ended in 1999. After "
          "the TM sensor failed in November 2011, the MSS instrument was brought back online. From June 2012 until "
          "January 2013, over 15,000 MSS scenes were collected."),
        S(USGS_L4, "USGS Landsat Missions",
          "The sensors onboard the satellite collected data until late 1993, and the satellite was decommissioned on "
          "June 15, 2001."),
        S(USGS_L5, "USGS Landsat Missions",
          "Four spectral bands (identical to Landsat 1 and 2): Band 1 Visible Green (0.5 to 0.6 µm) ... "
          "Band 4 Near-Infrared (0.8 to 1.1 µm) Six detectors for each spectral band provided six scan lines on each "
          "active scan Ground Sampling Interval (pixel size): 57 x 79 m"),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/mss"],
}

# ------------------------------------------------------------------ Sentinel-2 MSI
S2_TABLE_AB = ("Table 3: Spectral information and associated Signal to Noise ratio (SNR) per band for S2A and S2B ... "
               "1 442.7 21 442.3 20 ... 12 2202.4 180 2185.7 181")
S2_TABLE_C = ("Table 4: Spectral information and associated Signal to Noise ratio (SNR) per band for S2C ... "
              "1 444.2 20 ... 12 2191.3 181")
msi = {
    "id": "msi-s2", "acronym": "MSI", "name": "MultiSpectral Instrument",
    "satellites": ["sentinel-2a", "sentinel-2b", "sentinel-2c"],
    "type": "multispectral imager",
    "measures": "Sunlight reflected by land, coast and water, in visible, near-infrared and shortwave-infrared colours.",
    "spectrum": {"kind": "optical", "bands": 13, "range": [443, 2190], "unit": "nm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "13 bands, from 443 nm (violet-blue) to 2190 nm (shortwave infrared)",
                 "src": [0, 1]},
    "ground_detail": {"best": 10, "typical": 20, "unit": "m",
                      "text": "10 m in four bands, 20 m in six, 60 m in three", "src": [0]},
    "swath": {"km": 290, "text": "290 km", "src": [0]},
    "revisit": {"text": ("every 10 days for one satellite; every 5 days at the equator with two satellites "
                         "working together"),
                "scope": "constellation", "src": [2, 3]},
    "per_satellite": [
        {"satellites": ["sentinel-2a"], "note": "Band centres run from 442.7 nm (B1) to 2202.4 nm (B12).",
         "src": [4]},
        {"satellites": ["sentinel-2b"], "note": "Band centres run from 442.3 nm (B1) to 2185.7 nm (B12).",
         "src": [4]},
        {"satellites": ["sentinel-2c"], "note": "Band centres run from 444.2 nm (B1) to 2191.3 nm (B12).",
         "src": [5]},
        {"satellites": ["sentinel-2a", "sentinel-2c"],
         "note": ("Sentinel-2C took Sentinel-2A's place in the working pair on 21 January 2025. Sentinel-2A now flies "
                  "an extension campaign 36° from Sentinel-2B, adding views over Europe and over tropical Africa and "
                  "South America."),
         "src": [6, 7]},
    ],
    "infer": ("Land cover and how it changes: crops, forest loss, new buildings, flooded fields, burnt ground. Ratios "
              "of its red-edge and near-infrared bands track how green and dense plants are. Cloud blocks it, so a "
              "place may go weeks without a clear view."),
    "sources": [
        S(S2, "ESA / Copernicus (SentiWiki)",
          "the optical Multi-Spectral Instrument (MSI) that samples 13 spectral bands: four bands at 10 m, six bands "
          "at 20 m and three bands at 60 m spatial resolution. The orbital swath width is 290 km."),
        S(S2, "ESA / Copernicus (SentiWiki)",
          "B11 (1610 nm) and B12 (2190 nm) 60 metre spatial resolution: Figure 16: Sentinel-2 60 m spatial "
          "resolution bands: B1 (443 nm), B9 (940 nm) and B10 (1375 nm)"),
        S(S2, "ESA / Copernicus (SentiWiki)",
          "The revisit frequency of each single Sentinel-2 satellite is 10 days and the nominal constellation "
          "operations configuration revisit is 5 days."),
        S(S2, "ESA / Copernicus (SentiWiki)",
          "The full mission specification of the twin satellites flying in the same orbit but phased at 180°, is "
          "designed to give a high revisit frequency of 5 days at the Equator."),
        S(S2, "ESA / Copernicus (SentiWiki)", S2_TABLE_AB),
        S(S2, "ESA / Copernicus (SentiWiki)", S2_TABLE_C),
        S(S2, "ESA / Copernicus (SentiWiki)",
          "Sentinel-2C has replaced Sentinel-2A in operation on January 21st, 2025, as announced here, and "
          "Sentinel-2D will succeed Sentinel-2B."),
        S(S2, "ESA / Copernicus (SentiWiki)",
          "During the extension campaign, Sentinel-2A is located 36° away from Sentinel-2B ... In addition, the "
          "Sentinel-2 extension campaign complements the nominal constellation operations, enhancing the revisit "
          "frequency over Europe and tropical regions of Africa and South America, frequently impacted by high "
          "cloud cover"),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/msi_sentinel_2a"],
}

# ------------------------------------------------------------------ PROBA-V Vegetation
vgt = {
    "id": "vegetation-probav", "acronym": "VGT", "name": "Vegetation instrument (PROBA-V)",
    "satellites": ["proba-v"],
    "type": "wide-swath multispectral imager",
    "measures": ("Sunlight reflected by plants, soil and water in four bands (blue, red, near-infrared and shortwave "
                 "infrared), across a strip wide enough to cover most land every one or two days."),
    "spectrum": {"kind": "optical", "bands": 4, "range": [447, 1650], "unit": "nm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "4 bands from 447 to 1650 nm: blue, red, near-infrared and shortwave infrared",
                 "src": [0]},
    "ground_detail": {"best": 100, "typical": 333, "unit": "m",
                      "text": ("100 m at nadir in the blue, red and near-infrared bands and 200 m in the shortwave "
                               "infrared, coarser toward the swath edges; products at 100 m, 333 m and 1 km"),
                      "src": [0, 4]},
    "swath": {"km": 2285, "text": "2,285 km", "src": [0]},
    "revisit": {"text": ("daily between 35° and 75° north and between 35° and 56° south; every two days between "
                         "35° north and 35° south"),
                "scope": "one satellite", "src": [1]},
    "per_satellite": [
        {"satellites": ["proba-v"],
         "note": ("Its operational mission ended on 30 June 2020; an experimental phase with fewer acquisitions "
                  "followed until 31 October 2021."),
         "src": [3]},
    ],
    "infer": ("How green plants are across whole continents, day after day: crop condition, drought, forest and land "
              "cover maps. It continued the SPOT Vegetation record and bridged it to Sentinel-3. Its pixels are "
              "coarse, and cloud blocks the view."),
    "sources": [
        S(ESA_VGT, "ESA Earth Online",
          "The main PROBA-V payload is the Vegetation sensor (VGT): a multispectral pushbroom spectrometer with four "
          "spectral bands and a very large swath of 2285 km to guarantee daily coverage above 35° latitude. Sensor "
          "Parameters | Swath Width | 2285 km | Spectral Bands | 447-493 nm (blue), 610-690 nm (red) 777-893 nm (NIR), "
          "1570-1650 nm SWIR | Ground Sample Distance | VNIR: 100 m at nadir, 360 m at edge of swath SWIR: 200 m at "
          "nadir, 600 m at edge of swath"),
        S(ESA_PV_DESC, "ESA Earth Online",
          "is an ESA EO mission providing global coverage, with latitudes 35-75°N and 35-56°S covered daily, and "
          "between 35°N and 35°S covered every two days."),
        S(ESA_PV_DESC, "ESA Earth Online",
          "PROBA-V operates on a sun-synchronous near polar Earth orbit at about 820 km guaranteeing the required "
          "swath of 2,250 km with an instrument field of view of 102 degrees, compatible with the geographical "
          "coverage."),
        S(ESA_PV, "ESA Earth Online",
          "ESA's PROBA-V operational mission ended on 30 June 2020, due to suboptimal illumination for the instruments "
          "and the availability of Sentinel-3 data. But PROBA-V continued in an experimental phase from 1 July 2020 "
          "until 31 October 2021."),
        S(TERRASCOPE_PV, "VITO (Terrascope, PROBA-V data products)",
          "PROBA-V S1 TOA 100 m COG - Collection 2 PROBA-V S1 TOA 333 m COG - Collection 2 PROBA-V S1 TOA 1 km COG - "
          "Collection 2"),
        S(PV_PAPER, "Dierckx et al. 2014, Int. J. Remote Sensing 35:7 (VITO and ESA mission team), DOI 10.1080/01431161.2014.883097",
          "Geometric specifications; HR denotes the 1/3 km product. Geometric specifications 102.4° and 2295 km",
          kind="paper"),
        S(ESA_PV, "ESA Earth Online",
          "This mission is extending the data set of the long-established Vegetation instrument, flown as a secondary "
          "payload aboard France's SPOT 4 and SPOT 5 satellites launched in 1998 and 2002 respectively, and serving as "
          "a bridge with Copernicus Sentinel-3."),
        S(ESA_PV_OBJ, "ESA Earth Online",
          "Spatial resolution: 1 km mandatory, improved Ground Sampling Distance (GSD) is highly desirable: 300 m "
          "(VNIR bands), 600 m (SWIR band)."),
    ],
    "disagreements": [
        {"field": "swath",
         "values": [{"text": "2,285 km", "src": [0]},
                    {"text": "2,250 km (the required swath)", "src": [2]},
                    {"text": "2295 km (geometric specification)", "src": [5]}],
         "show": "2,285 km",
         "why": ("ESA's instrument page gives 2,285 km as the swath width. ESA's mission description gives 2,250 km as "
                 "the swath the orbit and field of view were required to guarantee, and the mission team's 2014 paper "
                 "lists 2295 km in its geometric specifications. All three put it at about 2,300 km.")},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/vegetation_proba_v",
                 "https://database.eohandbook.com/database/missionsummary.aspx?missionID=737"],
}

# ------------------------------------------------------------------ Hyperion
EO1_DAR_Q = ("The EO-1 Extended Mission is chartered to collect and distribute ALI multispectral and Hyperion "
             "hyperspectral products in response to Data Acquisition Requests (DARs).")
EO1_POINT_Q = ("The EO-1 team could point the instruments at any specific location and gather images every two to "
               "five days of a particular spot, which was very useful for scientists as well as disaster relief "
               "managers trying to stay informed of rapidly changing events.")
EO1_END_Q = ("All EO-1; ALI and Hyperion data will cease to be populated in the archive by the end of February 2017")
hyperion = {
    "id": "hyperion", "acronym": "Hyperion", "name": "Hyperion hyperspectral imager",
    "satellites": ["eo-1"],
    "type": "hyperspectral imager",
    "measures": ("Sunlight reflected by the ground, split into 220 narrow, adjacent channels from visible to "
                 "shortwave-infrared light."),
    "spectrum": {"kind": "optical", "bands": 220, "range": [0.357, 2.576], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "220 channels from 0.357 to 2.576 µm, each 10 nm wide", "src": [0]},
    "ground_detail": {"best": 30, "typical": 30, "unit": "m", "text": "30 m", "src": [0, 1]},
    "swath": {"km": 7.7, "text": "7.7 km", "src": [0, 1]},
    "revisit": {"text": ("on request: pointed at a chosen spot, it could image it every 2 to 5 days; its orbit "
                         "repeated every 16 days"),
                "scope": "on request", "src": [3, 4, 5]},
    "per_satellite": [
        {"satellites": ["eo-1"],
         "note": "Normal imaging ended in January 2017; its last data reached the archive by the end of February 2017.",
         "src": [6]},
    ],
    "infer": ("Which minerals are at the surface, what kinds of plants grow there and how vigorous they are, and "
              "volcanic activity, from the full spectrum of each pixel. Each image covers a narrow strip and was "
              "taken only on request, so there is no regular global record."),
    "sources": [
        S(EROS_HYP, "USGS EROS",
          "Hyperion (Digital Object Identifier (DOI) number: /10.5066/P9JXHMO2) collects 220 unique spectral channels "
          "ranging from 0.357 to 2.576 micrometers with a 10-nm bandwidth. The instrument operates in a pushbroom "
          "fashion, with a spatial resolution of 30 meters for all bands. The standard scene width is 7.7 kilometers."),
        S(EROS_EO1_SENSORS, "USGS EROS",
          "Hyperion is a grating imaging spectrometer having a 30 meter ground sample distance over a 7.7 kilometer "
          "swath. It provides 10nm (sampling interval) contiguous bands of the solar reflected spectrum from "
          "400-2500nm."),
        S(EROS_EO1_SENSORS, "USGS EROS",
          "The Hyperion provides a high resolution hyperspectral imager capable of resolving 220 spectral bands (from "
          "0.4 to 2.5 µm) with a 30-meter resolution. The instrument can image a 7.5 km by 100 km land area per image"),
        S(EROS_EO1, "USGS EROS", EO1_DAR_Q),
        S(NASA_EO1_END, "NASA", EO1_POINT_Q),
        S(CEOS_EO1, "CEOS EO Handbook", "Repeat Cycle 16 days", kind="ceos"),
        S(EROS_EO1, "USGS EROS",
          "Effective January 6th, 2017, Earth Observing-1 (EO-1) will no longer accept Data Acquisition Requests "
          "(DAR) submissions due to an end in normal imaging operations. " + EO1_END_Q),
        S(NASA_EO1_END, "NASA",
          "These data allow scientists to identify specific minerals, track vegetation type and vigor of forests and "
          "monitor volcanic activity."),
    ],
    "disagreements": [
        {"field": "swath",
         "values": [{"text": "7.7 km", "src": [0, 1]}, {"text": "7.5 km by 100 km per image", "src": [2]}],
         "show": "7.7 km",
         "why": ("Two USGS pages give 7.7 km as the swath and standard scene width; the 7.5 km figure appears once, "
                 "in a description of the area covered by one image.")},
        {"field": "spectrum",
         "values": [{"text": "220 channels from 0.357 to 2.576 µm", "src": [0]},
                    {"text": "220 bands from 0.4 to 2.5 µm", "src": [2]}],
         "show": "220 channels from 0.357 to 2.576 µm",
         "why": ("The archive page gives the full range of the delivered channels; the instrument page rounds it to "
                 "the nominal 0.4 to 2.5 µm.")},
    ],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/hyperion"],
}

# ------------------------------------------------------------------ ALI
ali = {
    "id": "ali", "acronym": "ALI", "name": "Advanced Land Imager",
    "satellites": ["eo-1"],
    "type": "multispectral imager",
    "measures": ("Sunlight reflected by land and water in ten bands from visible to shortwave-infrared light, one of "
                 "them a sharper panchromatic band."),
    "spectrum": {"kind": "optical", "bands": 10, "range": [0.433, 2.35], "unit": "µm",
                 "radar_band": None, "centre_frequency": None, "frequency_unit": None,
                 "wavelength": None, "wavelength_unit": None,
                 "text": "10 bands from 0.433 to 2.35 µm, including a panchromatic band", "src": [0, 1]},
    "ground_detail": {"best": 10, "typical": 30, "unit": "m",
                      "text": "10 m panchromatic, 30 m in the other nine bands", "src": [0]},
    "swath": {"km": 37, "text": "37 km", "src": [2]},
    "revisit": {"text": ("on request: pointed at a chosen spot, it could image it every 2 to 5 days; its orbit "
                         "repeated every 16 days"),
                "scope": "on request", "src": [3, 4, 5]},
    "per_satellite": [
        {"satellites": ["eo-1"],
         "note": "Normal imaging ended in January 2017; its last data reached the archive by the end of February 2017.",
         "src": [6]},
    ],
    "infer": ("Land cover in Landsat-like colours, with a sharper 10 m panchromatic band. It tested the push-broom "
              "design later used for the camera on Landsat 8. Images exist only where users asked for them."),
    "sources": [
        S(EROS_ALI, "USGS EROS",
          "The EO-1 Advanced Land Imager (ALI) has ten spectral bands: nine multispectral bands (30-meter resolution) "
          "and one panchromatic band (10-meter resolution). These bands cover the visible to short-wave infrared "
          "spectrum, mimicking Landsat-7 ETM+ bands for technology comparison."),
        S(EROS_ALI, "USGS EROS",
          "| Pan | 0.48 - 0.69 | 10 | MS - 1' | 0.433 - 0.453 | 30 ... | MS - 7 | 2.08 - 2.35 | 30"),
        S(EROS_EO1_SENSORS, "USGS EROS",
          "The EO-1 ALI consists of a 15° Wide Field Telescope (WFT) and partially populated focal plane occupying "
          "1/5th of the field-of-view, giving a ground swath width of 37 km."),
        S(EROS_EO1, "USGS EROS", EO1_DAR_Q),
        S(NASA_EO1_END, "NASA", EO1_POINT_Q),
        S(CEOS_EO1, "CEOS EO Handbook", "Repeat Cycle 16 days", kind="ceos"),
        S(EROS_EO1, "USGS EROS",
          "Effective January 6th, 2017, Earth Observing-1 (EO-1) will no longer accept Data Acquisition Requests "
          "(DAR) submissions due to an end in normal imaging operations. " + EO1_END_Q),
        S(NASA_EO1_END, "NASA",
          "The ALI’s instrument design and onboard technology directly shaped the design of the Operational Land "
          "Imager (OLI) on Landsat 8, currently in orbit."),
        S(EROS_ALI, "USGS EROS",
          "The standard scene width is 37 kilometers."),
    ],
    "disagreements": [],
    "unverified": [],
    "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/ali"],
}

part = {
    "batch": "LAND1A",
    "satellites_owned": ["landsat-4", "landsat-5", "landsat-7", "landsat-8", "landsat-9",
                         "sentinel-2a", "sentinel-2b", "sentinel-2c", "proba-v", "eo-1"],
    "instruments": [oli, tirs, etm, tm, mss, msi, vgt, hyperion, ali],
    "by_satellite": {
        "landsat-4": ["tm", "mss"],
        "landsat-5": ["tm", "mss"],
        "landsat-7": ["etm-plus"],
        "landsat-8": ["oli", "tirs"],
        "landsat-9": ["oli", "tirs"],
        "sentinel-2a": ["msi-s2"],
        "sentinel-2b": ["msi-s2"],
        "sentinel-2c": ["msi-s2"],
        "proba-v": ["vegetation-probav"],
        "eo-1": ["hyperion", "ali"],
    },
    "also_carries": {
        "proba-v": ["Energetic Particle Telescope (EPT) radiation monitor",
                    "SATRAM radiation monitor",
                    "ADS-B receiver for aircraft position signals",
                    "X-band transmitter with a GaN amplifier (technology test)",
                    "HERMOD fibre-optic connection test"],
        "eo-1": ["LEISA Atmospheric Corrector (LAC) imaging spectrometer"],
    },
    "inventory_contradictions": [
        {"satellite": "landsat-4", "field": "swath_km (and swath_km of its TM and MSS sensor entries)",
         "inventory_says": "183",
         "source_says": "185 km for both TM and MSS",
         "url": USGS_L4,
         "quote": ("Ground Sampling Interval (pixel size): 57 x 79 m Swath width: 185 km (115 miles) ... "
                   "Ground Sampling Interval (pixel size): 30 m reflective, 120 m thermal Swath width: 185 km (115 miles)")},
        {"satellite": "landsat-5", "field": "swath_km (and swath_km of its TM and MSS sensor entries)",
         "inventory_says": "183",
         "source_says": "185 km for the Landsat 5 TM",
         "url": S2,
         "quote": ("The swath width of Sentinel-2 is 290 km. In comparison, the swath width of Landsat 5 TM and "
                   "Landsat 7 ETM+ is 185 km, and the swath width of SPOT-5 is 120 km.")},
        {"satellite": "proba-v", "field": "swath_km (and swath_km of its Vegetation sensor entry)",
         "inventory_says": "2250",
         "source_says": "2285 km on ESA's Vegetation instrument page",
         "url": ESA_VGT,
         "quote": ("The main PROBA-V payload is the Vegetation sensor (VGT): a multispectral pushbroom spectrometer "
                   "with four spectral bands and a very large swath of 2285 km to guarantee daily coverage above 35° "
                   "latitude.")},
    ],
    "notes": (
        "1) Landsat 4/5 swath: the inventory's 183 km matches USGS EROS's approximate scene width (170 x 183 km), "
        "not the swath; USGS's Landsat 4 page gives 185 km for TM and MSS. "
        "2) PROBA-V swath: three ESA-side figures exist: 2,250 km (ESA mission description, 'required swath', also "
        "'2250 km field of view' on the ESA mission page), 2285 km (ESA instrument page), 2295 km (Dierckx et al. "
        "2014 geometric specification). The record shows 2,285 km; if the orchestrator prefers the inventory's 2,250 km, "
        "swap swath.km/text to source index 2 and drop that contradiction. "
        "3) PROBA-V band centres: the inventory gives 0.464/0.655/0.837/1.603 um; the mission team's 2014 paper gives "
        "specified centres 463/655/845/1600 nm (Table 2). Not listed as a contradiction because the inventory values "
        "may be measured centres; not checked further. "
        "4) EO-1 by_satellite order follows the assignment (Hyperion first); NASA calls validating ALI 'EO-1's most "
        "important technology goal', so ALI-first is also defensible. "
        "5) MSS ground_detail best/typical = 57/79 m is the pixel sampling (57 x 79 m), not two modes. "
        "6) OLI band 9 edges: USGS and NASA Landsat 8/9 pages give 1.36-1.38 um; NASA's OLI page (and a USGS FAQ "
        "snippet on the Landsat 9 page) give 1.360-1.390 um. Recorded as a disagreement; range shown is unaffected. "
        "7) Not checked: the inventory's '2-3 days at mid-latitudes' for Sentinel-2B/2C (not on the SentiWiki "
        "s2-mission page) and '8 days with Landsat 5' for Landsat 7 (NASA's Landsat 8 page supports 8 days with "
        "Landsat 8). Landsat 8 TIRS also had a scan-mirror encoder anomaly (2014-2016) that was not researched. "
        "8) The web-search budget ran out late in the work; the EO-1 and PROBA-V records rest on pages found before "
        "that (USGS EROS, NASA, ESA, VITO Terrascope, CEOS mission pages). "
        "9) The ETM+ revisit text mentions the 8-day revisit with Landsat 8 but keeps scope 'one satellite' because "
        "the record covers only Landsat 7."),
}

if __name__ == "__main__":
    extra = sys.argv[1] if len(sys.argv) > 1 else None
    if extra:
        part.update(json.load(open(extra)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(part, f, ensure_ascii=False, indent=1)
    print("wrote", OUT)
