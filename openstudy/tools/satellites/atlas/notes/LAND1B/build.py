"""Builds SCR/parts/LAND1B.json (scratch builder; run with python3 -I)."""
import json
import os

SCR = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad"
D = "2026-10-10"


def S(url, publisher, quote, kind="agency", via=None):
    s = {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": D}
    if via:
        s["via"] = via
    return s


def spec(kind, text, src, bands=None, rng=None, unit=None, radar_band=None, cf=None, fu=None, wl=None, wlu=None):
    return {"kind": kind, "bands": bands, "range": rng, "unit": unit, "radar_band": radar_band,
            "centre_frequency": cf, "frequency_unit": fu, "wavelength": wl, "wavelength_unit": wlu,
            "text": text, "src": src}


# ---------------------------------------------------------------- shared Sentinel-3 sources
S3M = "https://sentiwiki.copernicus.eu/web/s3-mission"
S3C = "https://sentiwiki.copernicus.eu/web/launch-of-sentinel-3c"
OLCI = "https://sentiwiki.copernicus.eu/web/s3-olci-instrument"
SLSTR = "https://sentiwiki.copernicus.eu/web/s3-slstr-instrument"
ALT = "https://sentiwiki.copernicus.eu/web/s3-altimetry-instruments"
PUB = "ESA / Copernicus (SentiWiki)"

s3c_launch = S(S3M, PUB, "A third satellite, Sentinel-3C, was launched on 15th of September 2026 from Europe's "
               "Spaceport in Kourou, French Guiana, aboard a Vega C launcher, joining Sentinel-3A and -3B in orbit "
               "to ensure continuity of the mission.")
s3c_tandem = S(S3C, PUB, "During the first phase, Sentinel-3C will fly in tandem with Sentinel-3B for approximately "
               "four months as part of the In-Orbit Commissioning (IOC) phase.")
s3c_topo = S(S3C, PUB, "In Q3 2027, the Sentinel-3-C Readiness Checkpoint (S3CRC) is expected to confirm Sentinel-3C "
             "operational readiness, including the availability of fully validated Level-2 products. ... Following the "
             "successful S3CRC, Sentinel-3A will continue operations for an initial six-month period under the TOPO+ "
             "scenario. ... Under the "
             "TOPO+ configuration: S-3A will continue operating the SRAL, MWR and POD instruments to support the "
             "topography mission. Two of the five OLCI cameras will remain operational to provide additional "
             "ocean-colour coverage over daily equatorial observation gaps. SLSTR will be maintained in hot standby, "
             "allowing rapid reactivation if required.")
s3_repeat = S(S3M, PUB, "This satellite orbit provides a 27-day repeat.")

S3C_NOTE = ("Launched on 15 September 2026 and still being commissioned: it first flies in tandem with "
            "Sentinel-3B for about four months while its data are checked and calibrated.")

# ---------------------------------------------------------------- MODIS
modis = {
    "id": "modis", "acronym": "MODIS", "name": "Moderate Resolution Imaging Spectroradiometer",
    "satellites": ["terra", "aqua"],
    "type": "multispectral imager (visible to thermal infrared)",
    "measures": "Sunlight reflected by land, ocean, cloud and haze, and heat given off by them, in 36 bands from visible light to thermal infrared.",
    "spectrum": spec("optical and infrared", "36 bands from 0.4 µm to 14.4 µm (visible to thermal infrared)", [0],
                     bands=36, rng=[0.4, 14.4], unit="µm"),
    "ground_detail": {"best": 250, "typical": 1000, "unit": "m",
                      "text": "250 m in 2 bands, 500 m in 5 bands, 1000 m in the other 29", "src": [0, 1]},
    "swath": {"km": 2330, "text": "2,330 km", "src": [0, 1]},
    "revisit": {"text": "every 1 to 2 days for each satellite; Terra passes in the morning and Aqua in the afternoon",
                "scope": "one satellite", "src": [2]},
    "per_satellite": [
        {"satellites": ["terra"], "note": "Built to cross the equator at 10:30 a.m. heading south; since April 2021 its orbit has drifted to earlier crossing times.", "src": [3, 4]},
        {"satellites": ["aqua"], "note": "Built to cross the equator at 1:30 p.m. heading north; since December 2021 it drifts to later crossing times and lower altitudes.", "src": [3, 5]},
        {"satellites": ["aqua"], "note": "Band 6 (shortwave infrared) has detectors that do not work; snow mapping repairs the band in processing (earlier versions used band 7 instead).", "src": [6]},
    ],
    "infer": "Daily global maps of fires, snow, plant greenness, cloud, haze and sea surface temperature. Its record from two satellites shows how land, ocean and air change over the years. Cloud hides the ground from it.",
    "sources": [
        S("https://modis.gsfc.nasa.gov/about/design.php", "NASA GSFC (MODIS)",
          "The MODIS instrument provides high radiometric sensitivity (12 bit) in 36 spectral bands ranging in wavelength from 0.4 µm to 14.4 µm. ... Two bands are imaged at a nominal resolution of 250 m at nadir, with five bands at 500 m, and the remaining 29 bands at 1 km. A ±55-degree scanning pattern at the EOS orbit of 705 km achieves a 2,330-km swath and provides global coverage every one to two days."),
        S("https://modis.gsfc.nasa.gov/about/specifications.php", "NASA GSFC (MODIS)",
          "Swath Dimensions: 2330 km (cross track) by 10 km (along track at nadir) ... Spatial Resolution: 250 m (bands 1-2), 500 m (bands 3-7), 1000 m (bands 8-36)"),
        S("https://modis.gsfc.nasa.gov/about/", "NASA GSFC (MODIS)",
          "Terra's orbit around the Earth is timed so that it passes from north to south across the equator in the morning, while Aqua passes south to north over the equator in the afternoon. Terra MODIS and Aqua MODIS are viewing the entire Earth's surface every 1 to 2 days, acquiring data in 36 spectral bands, or groups of wavelengths"),
        S("https://modis.gsfc.nasa.gov/about/specifications.php", "NASA GSFC (MODIS)",
          "Orbit: 705 km, 10:30 a.m. descending node (Terra) or 1:30 p.m. ascending node (Aqua), sun-synchronous, near-polar, circular"),
        S("https://misr.jpl.nasa.gov/getData/accessData/", "NASA JPL (MISR)",
          "Terra has completed all mission maneuvers related to maintaining a 10:30 mean local time (MLT) equator crossing, and began drifting to an earlier MLT in April 2021."),
        S("https://science.nasa.gov/mission/aqua/", "NASA Science (Aqua)",
          "Due to fuel limitations, Aqua completed the last of its drag makeup maneuvers in December 2021 and is now in a free-drift mode, slowly descending below the A-Train and drifting to later equatorial crossing times, and lower altitudes."),
        S("https://modis-snow-ice.gsfc.nasa.gov/uploads/C6_MODIS_Snow_User_Guide.pdf", "NASA GSFC (MODIS Snow and Ice)",
          "The QIR restores the Aqua MODIS band 6 to scientifically usable data for the snow algorithm, thus allowing the same algorithm to be used for Terra and Aqua in C6. In C5 Aqua band 7 had been used instead of Aqua band 6 because of the nonfunctional detectors in band 6."),
        S("https://terra.nasa.gov/about/terra-instruments/modis", "NASA (Terra)",
          "With its sweeping 2,330-km-wide viewing swath, MODIS sees every point on our world every 1-2 days in 36 discrete spectral bands."),
    ],
    "disagreements": [], "unverified": [], "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/modis"],
}

# ---------------------------------------------------------------- ASTER
aster = {
    "id": "aster", "acronym": "ASTER", "name": "Advanced Spaceborne Thermal Emission and Reflection Radiometer",
    "satellites": ["terra"],
    "type": "multispectral stereo imager",
    "measures": "Sunlight reflected by land, ice and water in green, red and near-infrared light, with a second, backward-looking view for stereo; until they failed or were switched off, it also recorded shortwave-infrared light and the heat given off by the ground.",
    "spectrum": spec("optical and infrared",
                     "14 bands from 0.52 µm to 11.65 µm as built: bands 1 to 3 visible and near infrared (0.52–0.86 µm; band 3 also looks backward, for stereo), bands 4 to 9 shortwave infrared (1.600–2.430 µm) and bands 10 to 14 thermal infrared (8.125–11.65 µm). Only bands 1 to 3 still work.",
                     [0, 3], bands=14, rng=[0.52, 11.65], unit="µm"),
    "ground_detail": {"best": 15, "typical": 15, "unit": "m",
                      "text": "15 m (bands 1 to 3); the shortwave bands gave 30 m and the thermal bands 90 m while they worked",
                      "src": [0, 1]},
    "swath": {"km": 60, "text": "60 km", "src": [1, 6]},
    "revisit": {"text": "Records scheduled scenes only, an average of 8 minutes of data per orbit. Its ground track was designed to repeat every 16 days (not exactly since Terra was lowered in 2022), and the visible and near-infrared telescope can be tilted sideways to see a site more often.",
                "scope": "on request", "src": [4, 5, 8]},
    "per_satellite": [
        {"satellites": ["terra"], "note": "Shortwave-infrared bands unusable since April 2008; thermal bands permanently off since 16 January 2026; visible and near-infrared imaging resumed on 9 February 2026.", "src": [2, 3]},
    ],
    "infer": "Detailed maps of land cover, volcanoes and other surface features, with pixels of 15 m. Its stereo pairs built a near-global map of land elevation. It has not measured surface heat since January 2026, and cloud blocks it.",
    "sources": [
        S("https://www.earthdata.nasa.gov/data/instruments/aster", "NASA Earthdata",
          "The Advanced Spaceborne Thermal Emission and Reflection Radiometer (ASTER) is the only high spatial resolution instrument aboard the Terra satellite, capturing images of Earth in 14 different wavelengths of the electromagnetic spectrum, from visible to thermal infrared light. ... VNIR (Visible and Near-Infrared) Bands 1, 2, 3N, 3B: 15 meter SWIR (Shortwave Infrared) Bands 4–9: 30 meter TIR (Thermal Infrared) Bands 10–14: 90 meter Band 3 nadir (3N) and band 3 backward-looking (3B) allows capability of creating a Digital Elevation Model when both bands are acquired. Spectral VNIR: 0.52 - 0.86 µm SWIR: 1.600 - 2.430 µm TIR: 8.125 - 11.65 µm"),
        S("https://asterweb.jpl.nasa.gov/characteristics.asp", "NASA JPL (ASTER)",
          "Ground Resolution | 15 m | 30m | 90m ... Swath Width (km) | 60 | 60 | 60"),
        S("https://earthdata.nasa.gov/data/alerts-outages/terra-asters-tir-instrument-permanently-turned-off-vnir-data-collection-resumes", "NASA Earthdata",
          "On January 16, 2026, the ASTER Thermal Infrared (TIR) instrument was permanently turned off due to power limitations on the Terra spacecraft. However, ASTER’s Visible and Near Infrared (VNIR) instrument operations, briefly disrupted during the TIR turn-off process, resumed on February 9, 2026."),
        S("https://www.earthdata.nasa.gov/data/alerts-outages/aster-swir-anomaly", "NASA Earthdata (LP DAAC)",
          "Advanced Spaceborne Thermal Emission and Reflection Radiometer (ASTER) shortwave infrared (SWIR) detectors are no longer functioning due to anomalously high SWIR detector temperatures. ASTER SWIR data acquired since April 2008 are not useable, and show saturation of values and severe striping ... SWIR bands 4-9 unusable. VNIR bands 1-3 and TIR bands 10-14 still usable."),
        S("https://terra.nasa.gov/about/terra-instruments/aster", "NASA (Terra)",
          "Unlike the other instruments aboard Terra, ASTER will not collect data continuously; rather, it collects an average of 8 minutes of data per orbit. All three ASTER telescopes (VNIR, SWIR, and TIR) are pointable in the crosstrack direction."),
        S("https://asterweb.jpl.nasa.gov/content/03_data/04_Documents/aster_user_guide_v2.pdf", "NASA JPL (ASTER User Handbook)",
          "ASTER can acquire data from the VNIR telescope more frequently by pointing. Are ASTER data acquired over every location every 16 days? No, although ASTER can acquire data over the same location every 16 days, its limited duty cycle prevents it from acquiring all locations every 16 days."),
        S("https://asterweb.jpl.nasa.gov/content/03_data/04_Documents/aster_user_guide_v2.pdf", "NASA JPL (ASTER User Handbook)",
          "Each ASTER scene covers an area of 60 x 60 km."),
        S("https://science.nasa.gov/blogs/science-news/2026/02/12/terra-adjusts-instrument-operations-to-extend-mission-life", "NASA Science",
          "The ASTER TIR thermal control system was powered off on Feb. 6, to provide necessary power to continue to operate the remaining Terra instruments. Turning off the TIR thermal control system means that the ASTER TIR subsystem will no longer be recoverable even if power margins improve. ... Data from ASTER has been used to map Earth’s land cover, surface temperatures, reflectivity, elevation, volcanoes, and more. Its stereo camera allowed researchers to create the ASTER Digital Elevation Model, a map of Earth’s topography"),
        S("https://misr.jpl.nasa.gov/getData/accessData/", "NASA JPL (MISR)",
          "Also in late 2022, the Terra orbit altitude will be lowered to 694 km. After constellation exit, MISR science observations will continue, with the major impact being that MISR ground tracks will no longer exactly repeat every 16 days."),
    ],
    "disagreements": [], "unverified": [], "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/aster"],
}

# ---------------------------------------------------------------- MISR
misr = {
    "id": "misr", "acronym": "MISR", "name": "Multi-angle Imaging SpectroRadiometer",
    "satellites": ["terra"],
    "type": "multi-angle imager",
    "measures": "Sunlight reflected by the ground, clouds and particles in the air, seen by nine cameras from straight down to steeply slanted, in blue, green, red and near-infrared light.",
    "spectrum": spec("optical", "4 bands centred at 446, 558, 672 and 867 nm (blue, green, red, near infrared), recorded by each of 9 cameras",
                     [1, 0], bands=4, rng=[446, 867], unit="nm"),
    "ground_detail": {"best": 275, "typical": None, "unit": "m",
                      "text": "275 m in the red band of every camera and in all bands of the straight-down camera; 1.1 km in the other channels in normal operation",
                      "src": [2]},
    "swath": {"km": 400, "text": "about 400 km (the strip all 9 cameras see)", "src": [0, 3]},
    "revisit": {"text": "the whole Earth every 9 days; a given place every 2 to 9 days depending on latitude; daylight only",
                "scope": "one satellite", "src": [0, 3]},
    "per_satellite": [
        {"satellites": ["terra"], "note": "Since Terra was lowered in late 2022, its ground tracks no longer repeat exactly every 16 days; it has also drifted to an earlier morning crossing time.", "src": [6]},
    ],
    "infer": "How much haze, dust and smoke the air holds and what kind of particles they are, from how brightness changes with viewing angle. Cloud types, and the shape and height of clouds and plumes from its stereo views. It works only in daylight.",
    "sources": [
        S("https://misr.jpl.nasa.gov/mission/misr-instrument/", "NASA JPL (MISR)",
          "Global coverage time: | Every 9 days, with repeat coverage between 2 and 9 days depending on latitude | Crosstrack swath width: | About 400 km common overlap of all 9 cameras ... View angles: | 0, 26.1, 45.6, 60.0, and 70.5 degrees | Spectral coverage: | 4 bands (blue, green, red, and near-infrared)"),
        S("https://misr.jpl.nasa.gov/mission/misr-instrument/spectral-coverage/", "NASA JPL (MISR)",
          "In each of the nine MISR cameras, images will be obtained in four spectral bands, i.e. in four different colors, one each for blue, green, red, and near-infrared. The center wavelength of each of these bands is 446, 558, 672, and 867 nanometers respectively."),
        S("https://misr.jpl.nasa.gov/getData/localMode/", "NASA JPL (MISR)",
          "In this configuration all nadir (An) camera data are kept at the higher resolution, and all of the Red channels (Band 3) for the off-nadir cameras are kept at higher resolution (275 meters). The other channels are downsampled by one-quarter, to 1.1 kilometers."),
        S("https://misr.jpl.nasa.gov/mission/misr-instrument/spatial-resolution/", "NASA JPL (MISR)",
          "MISR collects data only on the daylit side of the Earth. During each orbit, MISR obtains a swath of imagery that is about 400 km wide by about 20,000 km long."),
        S("https://terra.nasa.gov/about/terra-instruments/misr", "NASA (Terra)",
          "it views the Earth with cameras pointed at nine different angles. One camera points toward nadir, and the others provide forward and aftward view angles, at the Earth’s surface, of 26.1°, 45.6°, 60.0°, and 70.5°."),
        S("https://misr.jpl.nasa.gov/mission/", "NASA JPL (MISR)",
          "The change in reflection at different view angles affords the means to distinguish different types of atmospheric particles (aerosols), cloud forms, and land surface covers. Combined with stereoscopic techniques, this enables construction of 3-D models and estimation of the total amount of sunlight reflected by Earth's diverse environments."),
        S("https://misr.jpl.nasa.gov/getData/accessData/", "NASA JPL (MISR)",
          "Terra has completed all mission maneuvers related to maintaining a 10:30 mean local time (MLT) equator crossing, and began drifting to an earlier MLT in April 2021. ... Also in late 2022, the Terra orbit altitude will be lowered to 694 km. After constellation exit, MISR science observations will continue, with the major impact being that MISR ground tracks will no longer exactly repeat every 16 days."),
    ],
    "disagreements": [], "unverified": [], "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/misr"],
}

# ---------------------------------------------------------------- AIRS
airs = {
    "id": "airs", "acronym": "AIRS", "name": "Atmospheric Infrared Sounder",
    "satellites": ["aqua"],
    "type": "infrared sounder",
    "measures": "Infrared heat given off by the air, cloud and ground, split into 2378 narrow channels, from which temperature and water vapour are worked out at different heights.",
    "spectrum": spec("infrared", "2378 infrared channels from 3.74 µm to 15.4 µm, plus 4 visible and near-infrared channels",
                     [0, 1], bands=2378, rng=[3.74, 15.4], unit="µm"),
    "ground_detail": {"best": 13.5, "typical": 13.5, "unit": "km",
                      "text": "13.5 km at nadir; profiles in layers about 1 km thick", "src": [0, 1]},
    "swath": {"km": 1650, "text": "1,650 km", "src": [1]},
    "revisit": {"text": "twice a day over nearly the whole globe (an afternoon pass and a night pass)",
                "scope": "one satellite", "src": [2]},
    "per_satellite": [],
    "infer": "Temperature and water vapour at different heights in the air, and cloud properties, twice a day. Trace gases such as ozone, carbon monoxide, carbon dioxide and methane. Thick cloud blocks its view of the air below the cloud top.",
    "sources": [
        S("https://www.earthdata.nasa.gov/data/instruments/airs", "NASA Earthdata",
          "Spatial 13.5 km at nadir Spectral 2378 infrared channels in the 3.74 to 15.4 micron spectral range Temporal 1-2 days Vertical 1 km"),
        S("https://science.nasa.gov/mission/aqua/airs/", "NASA Science (Aqua)",
          "The Atmospheric Infrared Sounder (AIRS) is an advanced sounder containing 2378 infrared channels and four visible/near-infrared channels, aimed at obtaining highly accurate temperature profiles within the atmosphere plus a variety of additional Earth/atmosphere products. ... Swath: | 1650 km | Spatial Resolution: | 13.5 km at horizontal at nadir, 1 km vertical"),
        S("https://www.earthdata.nasa.gov/data/catalog/ges-disc-airicrad-6.7", "NASA Earthdata (GES DISC)",
          "AIRS employs a 49.5 degree crosstrack scanning with a 1.1 degree instantaneous field of view (IFOV) to provide twice daily coverage of essentially the entire globe in a 1:30 PM sun synchronous orbit with the 13.5 x 13.5 km2 spatial resolution at nadir."),
        S("https://airs.jpl.nasa.gov/", "NASA JPL (AIRS)",
          "AIRS uses cutting edge infrared technology to create three-dimensional maps of air and surface temperature, water vapor, and cloud properties. With 2378 spectral channels, AIRS has a spectral resolution more than 100 times greater than previous infrared sounders and provides more accurate information on the vertical profiles of atmospheric temperature and moisture. AIRS can also measure trace greenhouse gases such as ozone, carbon monoxide, carbon dioxide, and methane."),
    ],
    "disagreements": [
        {"field": "revisit",
         "values": [{"text": "twice daily, nearly the whole globe", "src": [2]}, {"text": "1-2 days", "src": [0]}],
         "show": "twice a day over nearly the whole globe",
         "why": "The dataset description derives the coverage from the scan geometry (one daytime and one night-time pass); the instrument summary page gives only a short label, probably for gap-free coverage of every place."},
    ],
    "unverified": [], "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/airs"],
}

# ---------------------------------------------------------------- OLCI
olci = {
    "id": "olci", "acronym": "OLCI", "name": "Ocean and Land Colour Instrument",
    "satellites": ["sentinel-3a", "sentinel-3b", "sentinel-3c"],
    "type": "imaging spectrometer (ocean and land colour)",
    "measures": "Sunlight reflected by ocean, lakes, land and cloud, split into 21 narrow bands from violet to near infrared.",
    "spectrum": spec("optical", "21 bands centred from 400 nm (violet) to 1020 nm (near infrared)", [0, 2],
                     bands=21, rng=[400, 1020], unit="nm"),
    "ground_detail": {"best": 300, "typical": 300, "unit": "m",
                      "text": "about 300 m (full resolution); about 1.2 km in the reduced-resolution product", "src": [0, 3]},
    "swath": {"km": 1270, "text": "1,270 km, tilted 12.6° to the west to avoid sun glint", "src": [1]},
    "revisit": {"text": "with two satellites, under 2 days at the equator; one satellite alone sees land at the equator within 2.2 days; daylight only",
                "scope": "constellation", "src": [4]},
    "per_satellite": [
        {"satellites": ["sentinel-3c"], "note": S3C_NOTE, "src": [6, 7]},
        {"satellites": ["sentinel-3a"], "note": "Once Sentinel-3C takes over (planned for the third quarter of 2027), only two of its five cameras are to keep running, for an initial six months, to fill daily gaps in ocean-colour coverage near the equator.", "src": [8]},
    ],
    "infer": "Ocean and lake colour: chlorophyll, algal blooms and sediment in the water. Plant greenness on land, and water vapour and cloud-top height from its oxygen and water-vapour bands. It needs daylight and a clear sky.",
    "sources": [
        S(S3M, PUB, "An Ocean and Land Colour Instrument (OLCI), based on ENVISAT's Medium Resolution Imaging Spectrometer (MERIS). With 21 bands, compared to 15 bands on MERIS, a design optimised to minimise sun-glint and a resolution of 300 m over all surfaces, OLCI marks a new generation of measurements over the ocean and land."),
        S(S3M, PUB, "The OLCI push-broom instrument swath is 1270 km. The OLCI swath is not centred at nadir (as in the MERIS design) but is tilted 12.6° westwards to mitigate the negative impact of sun-glint contamination."),
        S(OLCI, PUB, "Oa1 | 400 | 15 ... Oa21 | 1020 | 40"),
        S(OLCI, PUB, "This \"native\" acquisition resolution of approximately 300 m is the one used to compute the product grid of Full Resolution (FR) product. A Reduced Resolution (RR) processing mode provides Level-1B data at sampling rates decreased by a factor of four in both spatial dimensions resulting to resolution of approximately 1.2 km."),
        S(S3M, PUB, "The two in-orbit Sentinel-3 satellites enable a short revisit time of less than two days for OLCI and less than one day for SLSTR at the equator. ... Land colour (day only) | One satellite | < 2.2 days | < 1.8 days"),
        S(OLCI, PUB, "Table 2: Technical Characteristics of the Sentinel-3 Ocean and Land Colour Imager Instrument Swath 1 440 km SSI at SSP (km) 300 m"),
        s3c_launch, s3c_tandem, s3c_topo,
        S(OLCI, PUB, "Two additional channels in the O2A absorption line (764.4 and 767.5 nm, in addition to the existing channel at 761.25 nm) are included for improved cloud top pressure (height) with an additional channel at 940 nm in the H2O absorption region, to improve water vapour retrieval. A channel at 673 nm has been added for improved chlorophyll fluorescence measurement."),
    ],
    "disagreements": [
        {"field": "swath",
         "values": [{"text": "1,270 km", "src": [1]}, {"text": "1,440 km", "src": [5]}],
         "show": "1,270 km",
         "why": "The mission page states 1,270 km twice, in the summary and in the coverage section that ties it to the 68.5° field of view; 1,440 km appears only in an engineering-requirements table on the instrument page."},
    ],
    "unverified": [], "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/olci"],
}

# ---------------------------------------------------------------- SLSTR
slstr = {
    "id": "slstr", "acronym": "SLSTR", "name": "Sea and Land Surface Temperature Radiometer",
    "satellites": ["sentinel-3a", "sentinel-3b", "sentinel-3c"],
    "type": "dual-view visible and infrared radiometer",
    "measures": "Heat given off by sea, land, ice and cloud, and the sunlight they reflect, seen both straight down and at a slant so that the effect of the air in between can be removed.",
    "spectrum": spec("optical and infrared", "9 channels from 0.555 µm (green) to 12 µm (thermal infrared), plus 2 channels for fires, near 3.7 µm and 10.8 µm",
                     [0, 1], bands=9, rng=[0.555, 12], unit="µm"),
    "ground_detail": {"best": 0.5, "typical": 1, "unit": "km",
                      "text": "0.5 km for the visible and shortwave-infrared channels, 1 km for the thermal and fire channels", "src": [2]},
    "swath": {"km": 1400, "text": "1,400 km in the single, straight-down view; 740 km where both views overlap", "src": [2, 3]},
    "revisit": {"text": "at the equator, every 1 day with one satellite and every half day with two (single view); every 1.9 days with one and 0.9 days with two (dual view)",
                "scope": "constellation", "src": [4]},
    "per_satellite": [
        {"satellites": ["sentinel-3c"], "note": S3C_NOTE, "src": [6, 7]},
        {"satellites": ["sentinel-3a"], "note": "Once Sentinel-3C takes over (planned for the third quarter of 2027), it is to be kept switched on but idle, ready to restart if needed.", "src": [8]},
    ],
    "infer": "Sea surface temperature accurate to better than 0.3 K, and land surface temperature, for weather services and long climate records. Active fires and the heat they release, and haze in the air. Cloud blocks it.",
    "sources": [
        S(S3M, PUB, "A Sea and Land Surface Temperature Radiometer (SLSTR), based on ENVISAT's Advanced Along Track Scanning Radiometer (AATSR), to determine global Sea Surface Temperatures to an accuracy of better than 0.3 K. The SLSTR improves the along track scanning dual-view technique of AATSR and provides advanced atmospheric correction. SLSTR measures in nine spectral channels and two additional bands."),
        S(SLSTR, PUB, "The instrument design has the same spectral bands as used ATSR-2 and AATSR at wavelengths of 0.555µm (S1), 0.660µm (S2), 0.870µm (S3), 1.6µm (S5), 3.74µm (S7), 10.8µm (S8), and 12µm (S9) ensuring continuity of data, together with two new channels at 1.375µm (S4) and 2.25µm (S6) for improved cloud detection. SLSTR also includes the capability to measure active wildfires, achieved by extending the dynamic range of the 10.8µm channel (F2) and including dedicated detectors at 3.7µm (F1)."),
        S(SLSTR, PUB, "The width of the nominal image swath is 1400 km for the nadir view, and 740 km for the oblique view. ... The TIR detectors (S7-S9, F1, F2) have a resolution of 1km at nadir, and the VIS-SWIR channels (S1-S6) have a resolution of 0.5 km at nadir."),
        S(S3M, PUB, "SLSTR provides data continuity with respect to these previous missions but with a substantial improvement due to its higher swaths (740 km in dual view and 1400 km in single view)."),
        S(SLSTR, PUB, "Increase of the dual view swath width from 500 to 740 km centred on the sub-satellite track to give a mean global coverage revisit time at the equator of 1.9 days (one spacecraft) or 0.9 days (two spacecraft). Enlarged single view swath width of 1470 km providing a mean global coverage revisit time at the equator of 1 day (one spacecraft) or half a day (two spacecraft)."),
        S(SLSTR, PUB, "Swaths Nadir view 1470 km 500 km Dual view 768 km 500 km"),
        s3c_launch, s3c_tandem, s3c_topo,
        S(SLSTR, PUB, "There is also provision of aerosol retrieval and fire radiative power information as additional products."),
    ],
    "disagreements": [
        {"field": "swath",
         "values": [{"text": "1,400 km (nadir view), 740 km (dual view)", "src": [2, 3]},
                    {"text": "1,470 km (nadir view), 768 km (dual view)", "src": [5]}],
         "show": "1,400 km (nadir view), 740 km (dual view)",
         "why": "Both SentiWiki pages give 1,400 km and 740 km in their running text (instrument description and mission coverage section); 1,470 km and 768 km appear in a specification comparison table on the instrument page."},
    ],
    "unverified": [], "not_applicable": {},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/slstr"],
}

# ---------------------------------------------------------------- SRAL
sral = {
    "id": "sral", "acronym": "SRAL", "name": "Sentinel-3 Radar Altimeter",
    "satellites": ["sentinel-3a", "sentinel-3b", "sentinel-3c"],
    "type": "radar altimeter, Ku-band and C-band",
    "measures": "The time a radar pulse takes to bounce back from the surface straight below, which gives the height of the sea, lakes, rivers and ice.",
    "spectrum": spec("radar", "Ku-band at 13.575 GHz for measuring height; C-band at 5.41 GHz to correct for the ionosphere", [0],
                     radar_band="Ku-band (main) and C-band", cf=13.575, fu="GHz"),
    "ground_detail": {"best": 300, "typical": None, "unit": "m",
                      "text": "about 300 m along the track by 1.6 km across in SAR mode; a spot about 15 km wide in conventional mode", "src": [1]},
    "swath": None,
    "revisit": {"text": "not an imager: it repeats the same ground track every 27 days; with two satellites the tracks at the equator are 52 km apart instead of 104 km",
                "scope": "not imaging", "src": [3]},
    "per_satellite": [
        {"satellites": ["sentinel-3a"], "note": "In SAR mode since 12 April 2016; planned to keep measuring heights alongside Sentinel-3B and Sentinel-3C for an initial six months after Sentinel-3C takes over.", "src": [4, 8]},
        {"satellites": ["sentinel-3b"], "note": "In SAR mode since 11 July 2018.", "src": [4]},
        {"satellites": ["sentinel-3c"], "note": S3C_NOTE, "src": [6, 7]},
    ],
    "infer": "Sea level, wave height and wind speed over the ocean. Water levels of lakes and rivers, the height of ice sheets, and how high sea ice floats above the water. It works day and night through cloud, but only along a line under the satellite.",
    "sources": [
        S(ALT, PUB, "The dual-frequency Sentinel-3 Radar ALtimeter (SRAL), an altimeter with delay-Doppler capabilities to improve the along-track resolution compared to conventional Low Resolution Mode (LRM) altimeters. ... The main frequency used for range measurements is the Ku-band (13.575 GHz, bandwidth 320 MHz), while the C-band frequency (5.41 GHz, bandwidth 290 MHz) is used to derive a dual-band ionospheric correction dedicated to ocean measurements."),
        S(ALT, PUB, "Radar footprint diameter (LRM/P-LRM) | ~ 15 km | Along-track footprint (SAR mode) | ~ 300 m | First cell resolution: diameter in LRM/P-LRM, across-track length in SAR | 1.6 km (Ku) / 1.7 km (C)"),
        S(S3M, PUB, "The altimeter instrument (SRAL) does not have a swath like the Sentinel-3 OLCI and SLTSR instruments. Across-track, it receives a single measurement of the range (no image) every time a pulse is emitted."),
        S(S3M, PUB, "This satellite orbit provides a 27-day repeat. ... In a two-satellite configuration, after one complete cycle, the inter-track separation is reduced from 104 km to 52 km at the equator."),
        S(ALT, PUB, "Sentinel-3A is operating on stable SAR mode since 12 April 2016 onwards. Sentinel-3B is operating on stable SAR mode since 11 July 2018 onwards."),
        S(S3M, PUB, "A dual-frequency (Ku and C-band) advanced Synthetic Aperture Radar Altimeter (SRAL), derived from ENVISAT RA-2, CRYOSAT SIRAL and JASON-2/POSEIDON-3, providing measurements at a resolution of approximately 300 m in SAR mode along track."),
        s3c_launch, s3c_tandem, s3c_topo,
        S(ALT, PUB, "Over sea surfaces, the main geophysical parameters estimated are: Sea Surface Height (SSH) Significant Wave Height (SWH) Wind Speed ... one strong asset of radar altimetry is its ability to operate night and day, and whatever the meteorological conditions."),
    ],
    "disagreements": [], "unverified": [],
    "not_applicable": {"swath": "it measures straight down and records a line of heights, not a strip"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/sral"],
}

# ---------------------------------------------------------------- MWR (Sentinel-3)
mwr = {
    "id": "mwr-s3", "acronym": "MWR", "name": "Microwave Radiometer (Sentinel-3)",
    "satellites": ["sentinel-3a", "sentinel-3b", "sentinel-3c"],
    "type": "microwave radiometer",
    "measures": "Microwaves given off by water vapour and cloud water in the air straight below the satellite.",
    "spectrum": spec("microwave", "2 channels: 23.8 GHz (water vapour) and 36.5 GHz (cloud liquid water)", [0, 2],
                     bands=2, rng=[23.8, 36.5], unit="GHz"),
    "ground_detail": {"best": 18.5, "typical": 23.5, "unit": "km",
                      "text": "a footprint 23.5 km wide at 23.8 GHz and 18.5 km wide at 36.5 GHz", "src": [1]},
    "swath": None,
    "revisit": {"text": "not an imager: it follows the altimeter's ground track, which repeats every 27 days, and measures over the whole orbit",
                "scope": "not imaging", "src": [3]},
    "per_satellite": [
        {"satellites": ["sentinel-3c"], "note": S3C_NOTE, "src": [5, 6]},
        {"satellites": ["sentinel-3a"], "note": "Planned to keep working with the altimeter for an initial six months after Sentinel-3C takes over.", "src": [7]},
    ],
    "infer": "How much water vapour and cloud water lie in the air directly below the satellite. Its main use is to correct the altimeter's sea-level heights for the delay that water vapour causes to the radar pulse.",
    "sources": [
        S(ALT, PUB, "The instrument will measure brightness temperature at 23.8 GHz and 36.5 GHz covering a bandwidth of 200 MHz in each channel. The lower frequency channel is mostly sensitive to atmospheric water vapour and the higher frequency channel to cloud liquid water."),
        S(ALT, PUB, "Parameter | Channel 1 | Channel 2 | Center frequency, bandwidth | 23.8 GHz, 200 MHz | 36.5 GHz, 200 MHz ... Antenna footprint diameter (average HPBW) | 23.5 km | 18.5 km"),
        S(ALT, PUB, "The radiometer employs a single offset reflector of 60 cm diameter and two separate feeds for the two channels."),
        S(S3M, PUB, "This satellite orbit provides a 27-day repeat. ... MWR acquires data over the whole orbit"),
        S(ALT, PUB, "A Microwave Radiometer (MWR) instrument, supporting SRAL in correcting the altimeter range for the excess path delay resulting from the presence of water vapour in the troposphere."),
        s3c_launch, s3c_tandem, s3c_topo,
    ],
    "disagreements": [], "unverified": [],
    "not_applicable": {"swath": "it looks straight down beside the altimeter and records a line, not a strip"},
    "pointers": ["https://space.oscar.wmo.int/instruments/view/mwr_sentinel_3"],
}

NOTES = "Not page text. (1) SLSTR band centres in the inventory (S1 0.554, S3 0.868, S5 1.613, S7 3.742, S9 12.02 um) differ from SentiWiki only in the third decimal (0.555, 0.870 or 0.865, 1.6 or 1.610, 3.74, 12); SentiWiki itself varies at that level, so these are not listed as contradictions. (2) SentiWiki's SLSTR dual-view revisit is 1.9 days (one satellite) in the instrument text and the mission text, but '< 1.8 days' in the mission page's Table 3; the record uses the text values. (3) OLCI's operating range is 400 nm to 1 040 nm (SentiWiki); the record gives band centres, 400 to 1020 nm. (4) AIRS: the Level-1C product resamples to 2645 channels; the instrument has 2378, which the page shows. (5) For other batches: Terra's CERES aft unit was turned off 10 Jan 2025 and MOPITT on 9 Apr 2025 (NASA Science, 12 Feb 2026); Aqua's AMSR-E stopped high-quality data in Oct 2011 and was powered off in March 2016, HSB failed Feb 2003 (science.nasa.gov/mission/aqua). (6) Sentinel-3C is listed 'upcoming' in the inventory although it launched on 15 Sep 2026 and is commissioning (tandem with 3B about four months; to become the operational reference after a readiness review in Q3 2027, when 3A moves to a TOPO+ campaign: SRAL/MWR on, two of five OLCI cameras, SLSTR in hot standby). (7) After Terra's 2022 orbit lowering, ground tracks no longer repeat exactly every 16 days (MISR team); the ASTER revisit text says so. (8) The shared web-search budget ran out mid-batch; the remaining look-ups were direct fetches of agency pages."

S3_ORDER = ["olci", "slstr", "sral", "mwr-s3"]
S3_ALSO = ["DORIS, GNSS receiver and laser retro-reflector for precise orbit determination"]

part = {
    "batch": "LAND1B",
    "satellites_owned": ["terra", "aqua", "sentinel-3a", "sentinel-3b", "sentinel-3c"],
    "instruments": [modis, aster, misr, airs, olci, slstr, sral, mwr],
    "by_satellite": {
        "terra": ["modis", "aster", "misr", "ceres"],
        "aqua": ["modis", "airs", "amsu-a", "ceres", "amsr-e"],
        "sentinel-3a": S3_ORDER,
        "sentinel-3b": S3_ORDER,
        "sentinel-3c": S3_ORDER,
    },
    "also_carries": {
        "terra": ["MOPITT carbon monoxide sounder (switched off on 9 April 2025)"],
        "aqua": ["HSB humidity sounder (failed in February 2003)"],
        "sentinel-3a": S3_ALSO, "sentinel-3b": S3_ALSO, "sentinel-3c": S3_ALSO,
    },
    "inventory_contradictions": [],
    "notes": NOTES,
}

if __name__ == "__main__":
    out = os.path.join(SCR, "parts", "LAND1B.json")
    with open(out + ".part", "w", encoding="utf-8") as f:
        json.dump(part, f, ensure_ascii=False, indent=1)
    os.replace(out + ".part", out)
    print("wrote", out)
