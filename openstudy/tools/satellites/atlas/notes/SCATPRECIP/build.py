"""Build parts/SCATPRECIP.json (scratch helper for batch SCATPRECIP)."""
import json
import os

SCR = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad"
READ = "2026-10-10"


def S(url, publisher, kind, quote, via=None):
    d = {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": READ}
    if via:
        d["via"] = via
    return d


def spec(kind, text, src, bands=None, rng=None, unit=None, radar_band=None, cf=None, fu=None,
         wl=None, wlu=None):
    return {"kind": kind, "bands": bands, "range": rng, "unit": unit, "radar_band": radar_band,
            "centre_frequency": cf, "frequency_unit": fu, "wavelength": wl, "wavelength_unit": wlu,
            "text": text, "src": src}


def rec(**k):
    base = {"per_satellite": [], "disagreements": [], "unverified": [], "not_applicable": {},
            "pointers": []}
    base.update(k)
    order = ["id", "acronym", "name", "satellites", "type", "measures", "spectrum", "ground_detail",
             "swath", "revisit", "per_satellite", "infer", "sources", "disagreements", "unverified",
             "not_applicable", "pointers"]
    return {key: base[key] for key in order}


# ---------------------------------------------------------------- shared URLs
NASA_DPR = "https://gpm.nasa.gov/missions/GPM/DPR"
NASA_GMI = "https://gpm.nasa.gov/missions/GPM/GMI"
NASA_CORE = "https://gpm.nasa.gov/missions/GPM/core-observatory"
NASA_BOOST = "https://gpm.nasa.gov/missions/gpm/orbit-boost"
JAXA_DPR = "https://global.jaxa.jp/countdown/f23/overview/dpr_e.html"
JAXA_GMI = "https://global.jaxa.jp/countdown/f23/overview/gmi_e.html"
JAXA_BOOST = "https://www.eorc.jaxa.jp/GPM/en/boost.html"
ED_1CGMI = "https://www.earthdata.nasa.gov/data/catalog/ges-disc-gpm-1cgpmgmi-08"
PETTY = "https://amt.copernicus.org/articles/10/745/2017/amt-10-745-2017.pdf"
CEOS = "https://database.eohandbook.com/database/instrumentsummary.aspx?instrumentID="
NASA_PR = "https://gpm.nasa.gov/missions/trmm/satellite/PR"
NASA_TMI = "https://gpm.nasa.gov/missions/trmm/satellite/TMI"
NASA_TRMM_SAT = "https://gpm.nasa.gov/missions/trmm/satellite"
JAXA_TRMM = "https://www.eorc.jaxa.jp/TRMM/about/outline/outline_e.htm"
AV_SWIM = "https://www.aviso.altimetry.fr/en/missions/current-missions/cfosat/instruments/swim.html"
AV_SCAT = "https://www.aviso.altimetry.fr/en/missions/current-missions/cfosat/instruments/scat.html"
AV_ORBIT = "https://www.aviso.altimetry.fr/en/missions/current-missions/cfosat/orbit.html"
AV_EVOL = "https://www.aviso.altimetry.fr/en/missions/current-missions/cfosat/product-evolutions.html"
NSOAS_CFO = "http://www.nsoas.org.cn/eng/item/207.html"
NSOAS_2A = "http://www.nsoas.org.cn/eng/item/205.html"
NSOAS_2B = "http://www.nsoas.org.cn/eng/item/206.html"
NSOAS_2C = "http://www.nsoas.org.cn/eng/item/253.html"
CNES_CFO = "https://cnes.fr/en/projects/cfosat"
OSTST23 = "https://ostst.aviso.altimetry.fr/fileadmin/user_upload/OSTST2023/Presentations/OPE2023-CFOSAT_Mission_Status.pdf"
KNMI_CFO = "https://scatterometer.knmi.nl/cfosat_25_prod/"
NWPSAF = "https://nwp-saf.eumetsat.int/site/download/documentation/scatterometer/reports/CFOSAT_Windrad_simulation_sensitivity_study_v1.pdf"
MOS3_PAY = "https://www.mosdac.gov.in/oceansat-3-payloads"
MOS3_SC = "https://www.mosdac.gov.in/oceansat-3-spacecraft"
MOS_FLH = "https://www.mosdac.gov.in/docs/OCM_FLH_ATBD.pdf"
MOS_VI = "https://www.mosdac.gov.in/docs/OCM_Vegetation_Indices_ATBD.pdf"
MOS_UPW = "https://www.mosdac.gov.in/docs/SCAT_Upwelling_Index_ATBD.pdf"
MOS_AOD = "https://www.mosdac.gov.in/docs/OCM_AOD_ATBD%20V1_1.pdf"
MOS2_PAY = "https://www.mosdac.gov.in/oceansat-2-payloads"
MOS2_SC = "https://www.mosdac.gov.in/oceansat-2-spacecraft"
MOSS_PAY = "https://www.mosdac.gov.in/scatsat-1-payloads"
PUM_HSCAT = "https://scatterometer.knmi.nl/publications/pdf/osisaf_pum_hscat_oscat_winds.pdf"
PUM_SS1 = "https://scatterometer.knmi.nl/publications/pdf/osisaf_cdop2_ss3_pum_scatsat1_winds.pdf"
KNMI_OS2 = "https://scatterometer.knmi.nl/oscat_50_prod/"
KNMI_SS1 = "https://scatterometer.knmi.nl/scasa_25_prod/"
KNMI_QS = "https://scatterometer.knmi.nl/qscat_prod/"
QS_UG = "https://archive.podaac.earthdata.nasa.gov/podaac-ops-cumulus-docs/quikscat/open/L2B12/docs/qscat_l2b_v4_user_guide_v1.1.pdf"

CORE_ORBIT_Q = ("The GPM Core Observatory orbits Earth at an inclination of 65 degrees, which enables it to cut "
                "across the orbits of other microwave radiometers and sample the latitudes where nearly all "
                "precipitation occurs. A non-sun-synchronous orbit that takes it around Earth roughly 16 times "
                "per day allows it to sample precipitation at different times of the day.")
GPM_REVISIT_TEXT = ("circles Earth roughly 16 times a day in an orbit tilted 65 degrees to the equator, so it "
                    "passes over places at different times of day")
TRMM_ORBIT_Q = ("precipitation that falls within 35 degrees north and 35 degrees south of the equator. ... "
                "Orbit: Circular, non-sun-synchronous, with an inclination of 35 degrees to the Equator, and a "
                "precession period of about 46 days for the orbit nodes with respect to the Sun (affecting the "
                "time of day of sampling at different latitudes).")
TRMM_REVISIT_TEXT = ("covered the tropics and subtropics, up to 35 degrees north and south; the time of day of "
                     "its passes over a place shifted through a cycle of about 46 days")

instruments = []

# ---------------------------------------------------------------- DPR
instruments.append(rec(
    id="dpr", acronym="DPR", name="Dual-frequency Precipitation Radar",
    satellites=["gpm-core-observatory"],
    type="rain radar, Ku-band and Ka-band",
    measures=("Radar echoes from raindrops and snowflakes at each height in the air, on two radar "
              "frequencies, giving a 3-dimensional view of rain and snow."),
    spectrum=spec("radar", "two radars: Ku band at 13.6 GHz and Ka band at 35.5 GHz", [2, 0],
                  radar_band="Ku and Ka", cf=13.6, fu="GHz"),
    ground_detail={"best": 5.48, "typical": None, "unit": "km",
                   "text": ("5.48 km footprint straight below since the orbit was raised in November 2023 "
                            "(5 km before); 250 m resolution in height"),
                   "src": [3, 1]},
    swath={"km": 277.9, "text": "about 278 km since November 2023 (245 km before)", "src": [3, 1]},
    revisit={"text": GPM_REVISIT_TEXT, "scope": "one satellite", "src": [4]},
    infer=("Three-dimensional maps of rain and snow inside storms: how heavy it is and how high it reaches. "
           "Comparing its two frequencies gives the size of raindrops and tells rain from snow, and the Ka-band "
           "radar picks up light rain and snow. Its strip is narrow, so it passes over any one place only "
           "occasionally."),
    sources=[
        S(NASA_DPR, "NASA GPM", "agency",
          "The DPR consists of a Ku-band precipitation radar (KuPR) and a Ka-band precipitation radar (KaPR). "
          "The KuPR, which operates at 13.6 GHz, is an updated version of the highly successful unit flown on the "
          "Tropical Rainfall Measuring Mission (TRMM). The KuPR and the KaPR are co-aligned on the GPM spacecraft "
          "bus such that the 5-km footprint location on the earth is the same. ... Data collected from the KuPR "
          "and KaPR units provide 3-dimensional observations of rain"),
        S(NASA_DPR, "NASA GPM", "agency",
          "Swath Width | 245 kilometers (km) | 245 kilometers (km) as of May 2018 (previously 120km) | Range "
          "Resolution | 250 meters (m) | 250/500 meters (m) | Spatial Resolution | 5 km (Nadir) | 5 km (Nadir)"),
        S(JAXA_DPR, "JAXA", "agency",
          "The Dual-frequency Precipitation Radar (DPR) aboard the GPM core observatory is composed of two "
          "precipitation radars (PRs), the KuPR on the Ku-band (13.6 GHz) and the KaPR on the Ka-band (35.5 GHz.) "
          "The KaPR, whose main purpose is to improve sensitivity, is useful for detecting light rain and snow "
          "that cannot be measured by the KuPR."),
        S(JAXA_BOOST, "JAXA EORC", "agency",
          "the GPM Core Observatory satellite performed two orbit boost maneuvers on Nov. 7 and 8, 2023 that "
          "raised its altitude from 407km to 442km. ... Instrument footprints and swath widths will increase "
          "proportionately with the altitude change. ... | 442km | 5.48km×5.48km | 5.48km×6.05km | 277.9km"),
        S(NASA_CORE, "NASA GPM", "agency", CORE_ORBIT_Q),
        S(CEOS + "774", "CEOS EO Handbook", "ceos",
          "Horizontal resolution: 5 km at nadir Swath 245 km (Ku-band), 125 km (Ka band)"),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "277.9 km since the November 2023 orbit raise", "src": [3]},
                    {"text": "245 km for both radars (Ka band since May 2018, 120 km before)", "src": [1]},
                    {"text": "245 km for the Ku band, 125 km for the Ka band", "src": [5]}],
         "show": "about 278 km since November 2023 (245 km before)",
         "why": ("JAXA's orbit-boost table gives the width after the November 2023 orbit raise (407 to 442 km); "
                 "NASA's instrument page still gives the earlier 245 km, and the CEOS entry predates the May 2018 "
                 "change that widened the Ka-band scan to the full swath.")},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/dpr"],
))

# ---------------------------------------------------------------- GMI
instruments.append(rec(
    id="gmi", acronym="GMI", name="GPM Microwave Imager",
    satellites=["gpm-core-observatory"],
    type="microwave radiometer",
    measures=("Microwave energy given off by the sea, land, rain, ice and water vapour, in 13 channels; heavy "
              "rain, falling ice and snow each leave their own signature."),
    spectrum=spec("microwave", "13 channels from 10.65 to 183.31 GHz", [0, 2], bands=13,
                  rng=[10.65, 183.31], unit="GHz"),
    ground_detail={"best": 4, "typical": None, "unit": "km",
                   "text": ("about 4 x 6 km at 183 GHz up to about 19 x 32 km at 10.65 GHz; footprints grew "
                            "8.8% when the orbit was raised in November 2023"),
                   "src": [3, 6]},
    swath={"km": 885, "text": "885 km", "src": [1]},
    revisit={"text": GPM_REVISIT_TEXT, "scope": "one satellite", "src": [5]},
    infer=("How much rain and snow is falling across a wide strip, over sea and land, day and night. Its "
           "high-frequency channels pick up light rain and falling snow. It is the reference used to calibrate the "
           "other microwave satellites whose data are combined into global rain maps."),
    sources=[
        S(NASA_GMI, "NASA GPM", "agency",
          "The GMI is characterized by thirteen microwave channels ranging in frequency from 10 GHz to 183 GHz. "
          "In addition to carrying channels similar to those on the Tropical Rainfall Measuring Mission (TRMM) "
          "Microwave Imager (TMI), the GMI carries four high frequency, millimeter-wave, channels near 166 GHz "
          "and 183 GHz."),
        S(NASA_GMI, "NASA GPM", "agency",
          "The GPM Microwave Imager (GMI) has a swath 550 miles (885 kilometers) wide, giving it a broad view of "
          "cyclones and other storm systems. The GMI instrument has 13 channels ... The 140 degree GMI swath "
          "represents a swath of 885 km (~550 miles) on the Earth's surface."),
        S(ED_1CGMI, "NASA Earthdata (GES DISC)", "agency",
          "Swath S1 has 9 channels which are similar to TRMM TMI (10V 10H 19V 19H 23V 37V 37H 89V 89H). Swath S2 "
          "has 4 channels similar to AMSU-B (166V 166H 183+/-3V 183+/-8V). ... GMI geometric footprints are: "
          "12x13.4 km (10.65 GHz), 6.0x13.4 km (18.7 GHz), 6.0x13.4 km (23.8 GHz), 6.0x13.4 km (36.5 GHz), "
          "3.0x13.4 km (89 GHz), 3.0x13.4 km (166.5 GHz), 3.0x13.4 km (183.31GHz)."),
        S(PETTY, "Petty and Bennartz, Atmospheric Measurement Techniques 10, 745-758 (2017), doi:10.5194/amt-10-745-2017",
          "paper",
          "(approximately 19 × 32 km at 10.65 GHz for the GMI) and progressively higher-resolution IFOVs with "
          "increasing frequency (about 4 × 6 km at 183 GHz)"),
        S(NASA_CORE, "NASA GPM", "agency",
          "Instrument Swaths: GPM Microwave Imager (GMI): 904 km swath"),
        S(NASA_CORE, "NASA GPM", "agency", CORE_ORBIT_Q),
        S(NASA_BOOST, "NASA GPM", "agency",
          "The GPM Core Observatory (GPM-CO) satellite performed two orbit boost maneuvers on Nov. 7 and 8, 2023 "
          "that raised its altitude from 400km to 435km. ... the observing parameters of data collected by the GPM "
          "Microwave Imager (GMI) and Dual-frequency Precipitation Radar (DPR) instruments changed, including the "
          "footprint sizes and Earth incidence angle (a footprint increase of 8.8% and an incidence angle of 0.4°)"),
        S(CEOS + "773", "CEOS EO Handbook", "ceos", "Swath 800 km (Core Observatory"),
        S(JAXA_GMI, "JAXA", "agency",
          "With those high-frequency bands, the TMI is expected to contribute to the improvement of the estimation "
          "accuracy of light rain and snow, which frequently occur mainly on land and sea in high-latitude areas."),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "885 km", "src": [1]}, {"text": "904 km", "src": [4]}, {"text": "800 km", "src": [7]}],
         "show": "885 km",
         "why": ("NASA's instrument page derives 885 km from the 140-degree scan sector; NASA's observatory page "
                 "gives 904 km without explanation, and the CEOS entry 800 km. The November 2023 orbit raise made "
                 "footprints 8.8% larger, so the strip is now somewhat wider, but no source gives the new width.")},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/gmi_core"],
))

# ---------------------------------------------------------------- TRMM PR
instruments.append(rec(
    id="pr-trmm", acronym="PR", name="TRMM Precipitation Radar",
    satellites=["trmm"],
    type="rain radar, Ku-band",
    measures=("Radar echoes from rain at each height in the air, giving three-dimensional maps of the rain "
              "inside storms."),
    spectrum=spec("radar", "Ku band, 13.8 GHz", [1], radar_band="Ku", cf=13.8, fu="GHz"),
    ground_detail={"best": 4.3, "typical": 5, "unit": "km",
                   "text": ("4.3 km footprint at first, 5 km after the orbit was raised in 2001; 250 m steps "
                            "in height, from the surface up to about 20 km"),
                   "src": [3, 0, 5]},
    swath={"km": 247, "text": "247 km after the 2001 orbit raise (215 km before)", "src": [0, 3, 5]},
    revisit={"text": TRMM_REVISIT_TEXT, "scope": "one satellite", "src": [2]},
    infer=("How heavy rain is at each level in tropical storms, how tall the storms are and the height at which "
           "snow melts into rain. It separated showery from steady rain, which matters for how storms release heat. "
           "It saw only the tropics and subtropics."),
    sources=[
        S(NASA_PR, "NASA GPM (TRMM)", "agency",
          "The Precipitation Radar was the first spaceborne instrument designed to provide three-dimensional maps "
          "of storm structure. These measurements yield invaluable information on the intensity and distribution "
          "of the rain, on the rain type, on the storm depth and on the height at which the snow melts into rain. "
          "... The Precipitation Radar has a horizontal resolution at the ground of about 3.1 miles (five "
          "kilometers) and a swath width of 154 miles (247 kilometers). One of its most important features is its "
          "ability to provide vertical profiles of the rain and snow from the surface up to a height of about 12 "
          "miles (20 kilometers). ... The Precipitation Radar is able to separate out rain echoes for vertical "
          "sample sizes of about 820 feet (250 meters) when looking straight down."),
        S(NASA_TRMM_SAT, "NASA GPM (TRMM)", "agency",
          "The PR, the first of its kind in space, is an electronically scanning radar, operating at 13.8 GHz that "
          "measures the 3-D rainfall distribution over both land and ocean, and define the layer depth of the "
          "precipitation."),
        S(NASA_TRMM_SAT, "NASA GPM (TRMM)", "agency", TRMM_ORBIT_Q),
        S(CEOS + "337", "CEOS EO Handbook", "ceos",
          "Range resolution: 250 m Horizontal resolution: 4.3 km at nadir (post-boost: 5 km) Swath 215 km "
          "(post-boost: 245 km) ... Microwave: 13.796 GHz and 13.802 GHz"),
        S(NASA_TRMM_SAT, "NASA GPM (TRMM)", "agency",
          "Swath Width | 880-km swath | 250-km swath | 830-km swath"),
        S(JAXA_TRMM, "JAXA EORC", "agency", "Altitude | Approx. 350 km (402.5km since August 24, 2001)"),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "247 km", "src": [0]}, {"text": "250 km", "src": [4]},
                    {"text": "245 km after the orbit raise, 215 km before", "src": [3]}],
         "show": "247 km after the 2001 orbit raise (215 km before)",
         "why": ("NASA's PR page gives 247 km for the raised orbit; NASA's TRMM specification table rounds to "
                 "250 km and CEOS gives 245 km. Only CEOS gives the 215 km of the original 350 km orbit.")},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/pr"],
))

# ---------------------------------------------------------------- TMI
instruments.append(rec(
    id="tmi", acronym="TMI", name="TRMM Microwave Imager",
    satellites=["trmm"],
    type="microwave radiometer",
    measures=("Microwave energy given off by the sea, rain, cloud water and water vapour, at five frequencies."),
    spectrum=spec("microwave", "9 channels at five frequencies, from 10.65 to 85.5 GHz", [1, 3], bands=9,
                  rng=[10.65, 85.5], unit="GHz"),
    ground_detail={"best": None, "typical": 11, "unit": "km",
                   "text": "11 km x 8 km at 37 GHz", "src": [2]},
    swath={"km": 878, "text": "878 km", "src": [0]},
    revisit={"text": TRMM_REVISIT_TEXT, "scope": "one satellite", "src": [5]},
    infer=("How much rain falls across a wide strip of the tropics, most reliably over the sea, along with water "
           "vapour and cloud water. Over land the ground glows almost as warmly as rain, so rain shows mainly "
           "through the ice in storm clouds and estimates there are rougher."),
    sources=[
        S(NASA_TMI, "NASA GPM (TRMM)", "agency",
          "By carefully measuring the minute amounts of microwave energy emitted by the Earth and its atmosphere, "
          "TMI is able to quantify the water vapor, the cloud water, and the rainfall intensity in the atmosphere. "
          "... The TMI measures the intensity of radiation at five separate frequencies: 10.7, 19.4, 21.3, 37, "
          "85.5 GHz. ... TMI has a 547 mile (878-kilometer) wide swath on the surface."),
        S(NASA_TRMM_SAT, "NASA GPM (TRMM)", "agency",
          "The TMI (of DMSP SSM/I heritage) is a multichannel passive microwave radiometer operating at five "
          "frequencies: 10.65, 19.35, 37.0, and 85.5 GHz at dual polarization and 22.235 GHz at single "
          "polarization."),
        S(NASA_TRMM_SAT, "NASA GPM (TRMM)", "agency",
          "10.7, 19.3, 21.3, 37.0, and 85.5 GHz (dual-polarized except for 21.3: vertical only) ... Resolution | "
          "11 km X 8 km field of view at 37 GHz ... Swath Width | 880-km swath"),
        S(JAXA_GMI, "JAXA", "agency", "in addition to the TMI’s nine channels"),
        S(CEOS + "414", "CEOS EO Handbook", "ceos",
          "Vertical: 2.5 km approx; Horizontal: 18 km Swath 790 km ... Microwave: 10.7 GHz, 19.4 GHz, 21.3 GHz, "
          "37 GHz, and 85.5 GHz"),
        S(NASA_TRMM_SAT, "NASA GPM (TRMM)", "agency", TRMM_ORBIT_Q),
        S(NASA_TMI, "NASA GPM (TRMM)", "agency",
          "Land is very different from oceans in terms of the emitted microwave radiation, appearing to have about "
          "90 percent of its real temperature. In this case, there is little contrast to observe the \"warm\" "
          "raindrops. ... The high frequency microwaves (85.5 GHz) measured by TMI are strongly scattered by ice "
          "present in many raining clouds."),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "878 km", "src": [0]}, {"text": "880 km", "src": [2]}, {"text": "790 km", "src": [4]}],
         "show": "878 km",
         "why": ("NASA's TMI page gives 878 km and NASA's specification table rounds it to 880 km; CEOS gives "
                 "790 km without saying which orbit it applies to (TRMM was raised from 350 km to about 403 km "
                 "in August 2001, which widened every swath).")},
        {"field": "spectrum",
         "values": [{"text": "water-vapour channel at 21.3 GHz", "src": [0, 2, 4]},
                    {"text": "water-vapour channel at 22.235 GHz", "src": [1]}],
         "show": "21.3 GHz",
         "why": ("Three sources (NASA's TMI page, NASA's specification table and CEOS) give 21.3 GHz; NASA's "
                 "overview paragraph gives 22.235 GHz, the frequency of the water-vapour absorption line itself.")},
        {"field": "ground_detail",
         "values": [{"text": "11 km x 8 km at 37 GHz", "src": [2]}, {"text": "18 km", "src": [4]}],
         "show": "11 km x 8 km at 37 GHz",
         "why": "NASA names the channel the footprint applies to; CEOS gives one number without a channel."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/tmi"],
))

# ---------------------------------------------------------------- SWIM
instruments.append(rec(
    id="swim", acronym="SWIM", name="Surface Waves Investigation and Monitoring",
    satellites=["cfosat"],
    type="wave-measuring radar, Ku-band",
    measures=("Radar echoes from the sea surface, with beams aimed between straight down and 10 degrees off and "
              "turning through a full circle, from which the length, direction and height of ocean waves are "
              "worked out."),
    spectrum=spec("radar", "Ku band, 13.575 GHz; six beams aimed 0 to 10 degrees from straight down", [0, 2],
                  radar_band="Ku", cf=13.575, fu="GHz"),
    ground_detail={"best": 18, "typical": None, "unit": "km",
                   "text": ("footprint about 18 km x 18 km; wave spectra are worked out over cells of 50 x 50 km "
                            "to 70 x 70 km"),
                   "src": [1, 2]},
    swath={"km": 180, "text": "180 km", "src": [1]},
    revisit={"text": ("its orbit repeats every 13 days; the 180 km strip covers the oceans between 80 degrees "
                      "north and 80 degrees south"),
             "scope": "one satellite", "src": [1, 3]},
    per_satellite=[
        {"satellites": ["cfosat"],
         "note": "Since 2 December 2024 the beams cycle through 0, 2 and 10 degrees only, instead of all six angles.",
         "src": [4]},
    ],
    infer=("The direction and length of ocean waves and how their energy is spread, which wave forecasts use. "
           "Straight below the satellite it also gives wave height and wind speed. It resolves waves about 70 to "
           "500 m long, not the shortest ones."),
    sources=[
        S(AV_SWIM, "CNES / AVISO+", "agency",
          "The SWIM instrument is a real-aperture radar (RAR) system at Ku-band (13.575 GHz), pointing at 6 "
          "incidence angles between 0 and 10° (with a step of 2°) with a rotating beam antenna over 360°. The nadir "
          "looking is used in a way similar to other radar-altimeters for estimating wind speed and significant "
          "wave height. The off-nadir looking observations are used to measure the directional ocean wave spectra"),
        S(AV_SWIM, "CNES / AVISO+", "agency",
          "its multiple Ku-band (13.575 GHz) beams illuminating from nadir to 10º incidence and scanning the whole "
          "azimuth angles (0-360º) provide with a 180 km wide swath and a quasi global coverage of the planet "
          "between the latitudes of ±80º. ... For an orbit altitude of 500 km, the footprint is about 18 km x 18 km."),
        S(NSOAS_CFO, "NSOAS", "agency",
          "SWIM (sea surface wave monitoring) | Frequency | 13.575 GHz | Incidence angles (on ground) | "
          "0°-2.43°-4°-6°-8°-10° | Resolution cell | 50x50 km2~ 70x70 km2 ... Wavelength range | 70-500m"),
        S(AV_ORBIT, "CNES / AVISO+", "agency",
          "The CFOSAT orbit is repetitive with a 13-day cycle, sun-synchronous, at an altitude of 520 km and a "
          "inclination of 97.4°."),
        S(AV_EVOL, "CNES / AVISO+", "agency",
          "2024/12/02: SWIM change on the acquisition macrocycle. CFOSAT SWIM instrument changed from the "
          "acquisition macrocycle 0, 2, 4, 6, 8, 10 to 0, 2, 10, 10, 10."),
        S(CEOS + "1644", "CEOS EO Handbook", "ceos", "Resolution 50x50km on 2D spectra Swath 140 km"),
        S(CNES_CFO, "CNES", "agency",
          "SWIM’s six rotating beams enable it to measure wave properties (direction, wavelength, etc.), while SCAT "
          "measures wind intensity and direction."),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "180 km", "src": [1]}, {"text": "140 km", "src": [5]}],
         "show": "180 km",
         "why": "CNES, which built SWIM, gives 180 km twice on its instrument page; the CEOS entry gives 140 km."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/swim"],
))

# ---------------------------------------------------------------- CSCAT
instruments.append(rec(
    id="cscat", acronym="SCAT", name="CFOSAT wind scatterometer (rotating fan-beam)",
    satellites=["cfosat"],
    type="radar scatterometer, Ku-band",
    measures=("Radar echoes from the sea surface, seen from many directions as a fan-shaped beam turns, from "
              "which the speed and direction of the wind just above the sea are worked out."),
    spectrum=spec("radar", "Ku band, 13.256 GHz, in two polarisations (HH and VV)", [1, 0],
                  radar_band="Ku", cf=13.256, fu="GHz"),
    ground_detail={"best": 12.5, "typical": 25, "unit": "km",
                   "text": "wind cells of 25 km x 25 km, or 12.5 km x 12.5 km", "src": [1]},
    swath={"km": 1000, "text": "more than 1,000 km", "src": [1, 4]},
    revisit={"text": "its orbit repeats every 13 days (no winds since December 2022)", "scope": "one satellite",
             "src": [5, 2]},
    per_satellite=[
        {"satellites": ["cfosat"],
         "note": ("Its antenna stopped turning for good on 1 December 2022; its winds had been unreliable or "
                  "unavailable since the summer of 2022."),
         "src": [2, 3]},
    ],
    infer=("Wind speed and direction over the oceans, for weather forecasts and storm warnings. Its antenna "
           "stopped turning in December 2022, so it no longer gives winds."),
    sources=[
        S(AV_SCAT, "CNES / AVISO+", "agency",
          "SCAT is a wind-scatterometer working at Ku-band supplied by the Chinese space agency (CNSA) and "
          "manufactured by the CAS/CSSAR. ... Its rotating fan-beam antenna points at large incidences (18-50°) "
          "with two polarization (HH and VV)."),
        S(NSOAS_CFO, "NSOAS", "agency",
          "SCAT (sea surface wind monitoring) | Center frequency | 13.256GHz | Swath width | >1000km | Resolution "
          "cell | 25km×25km/12.5km×12.5km"),
        S(OSTST23, "CNES (CFOSAT mission status, OSTST 2023)", "agency",
          "After the first signs of problem in antenna rotation during Summer 2022, this rotation definitively "
          "stopped in December 2022 despite all the efforts made by the Chinese Team ... SCAT antenna stop "
          "rotating (2022/12/01): permanent stop"),
        S(KNMI_CFO, "EUMETSAT OSI SAF (KNMI)", "agency",
          "Due to an instrument anomaly the CFOSAT winds are unavailable since 7 September 2022. ... Due to an "
          "instrument anomaly the CFOSAT winds were not available between 7 and 25 August 2022."),
        S(NWPSAF, "EUMETSAT NWP SAF", "agency",
          "The antenna beam sweeps the earth surface similar like the pencil beam, but with a much larger range of "
          "incidence angles from 25 to 47 degree and wide swath of 1000 km."),
        S(AV_ORBIT, "CNES / AVISO+", "agency",
          "The CFOSAT orbit is repetitive with a 13-day cycle, sun-synchronous, at an altitude of 520 km and a "
          "inclination of 97.4°."),
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/cscat"],
))

# ---------------------------------------------------------------- SCAT-3 / OSCAT-3
instruments.append(rec(
    id="oscat-3", acronym="SCAT-3", name="Ku-band Scatterometer (OSCAT-3) on EOS-06",
    satellites=["eos-06"],
    type="radar scatterometer, Ku-band",
    measures=("Radar echoes from the sea surface, seen from several directions by a spinning dish, from which the "
              "speed and direction of the wind just above the sea are worked out."),
    spectrum=spec("radar", ("Ku band, 13.515 GHz (about 13.5 GHz), with a horizontally polarised inner beam and a "
                            "vertically polarised outer beam"), [2, 3, 4],
                  radar_band="Ku", cf=13.515, fu="GHz"),
    ground_detail={"best": 12.5, "typical": 25, "unit": "km",
                   "text": "wind cells of 25 km and 12.5 km; an experimental 5 km mode", "src": [0]},
    swath={"km": 1800, "text": "1,800 km (1,400 km where both beams overlap)", "src": [0, 4]},
    revisit={"text": "every 2 days", "scope": "one satellite", "src": [1]},
    infer=("Wind speed and direction over the oceans, used in weather forecasts, cyclone tracking and monsoon "
           "studies. Heavy rain spoils the wind readings, and it gives no winds over land."),
    sources=[
        S(MOS3_PAY, "ISRO SAC / MOSDAC", "agency",
          "SCAT-3 is an active microwave device designed and developed at ISRO/SAC, Ahmedabad. It is used to "
          "determine ocean surface level wind vectors through estimation of radar backscatter. ... Ku-band, HH/VV "
          "(Swath 1400km), VV (1400-1800km) ... High-resolution mode for ocean surface wind vectors at 12.5 km for "
          "the first time in addition to 25 km. ... Experimental mode of high resolution wind @5km"),
        S(MOS3_SC, "ISRO SAC / MOSDAC", "agency", "Altitude: | 740 km | Inclination: | | Repetitivity: | 2 days"),
        S(CEOS + "1749", "CEOS EO Handbook", "ceos",
          "Resolution 25 km [Best Resolution: 25000m] Swath 1440 km Accuracy Waveband 13.515 GHz"),
        S(MOS_UPW, "ISRO SAC / MOSDAC", "agency",
          "Apart from Ocean Colour Monitor (OCM-3), Oceansat-3 also has Sea Surface Temperature Monitor (SSTM) and "
          "a Ku band (13.5 Ghz) scatterometer, OSCAT-3 for near surface winds over global oceans."),
        S(PUM_HSCAT, "EUMETSAT OSI SAF (KNMI)", "agency",
          "The OSCAT instrument configuration is similar to HSCAT, but the incidence angles are different: 49.5° "
          "for the HH beam and 58.5° for the VV beam. ... All instruments have a swath width of 1800 km"),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "1,400 km with both beams, up to 1,800 km with the outer beam", "src": [0]},
                    {"text": "1,800 km", "src": [4]}, {"text": "1,440 km", "src": [2]}],
         "show": "1,800 km (1,400 km where both beams overlap)",
         "why": ("ISRO's MOSDAC page and the EUMETSAT wind product manual agree on 1,800 km for the full swath; "
                 "the CEOS 1,440 km matches neither beam.")},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/oscat-3"],
))

# ---------------------------------------------------------------- OCM-3
instruments.append(rec(
    id="ocm-3", acronym="OCM-3", name="Ocean Colour Monitor-3",
    satellites=["eos-06"],
    type="multispectral imager (ocean colour)",
    measures=("Sunlight reflected by the sea, coasts and land in 13 narrow colour bands, from violet to "
              "near-infrared."),
    spectrum=spec("optical", "13 bands centred from 412 nm (violet) to 1010 nm (near-infrared)", [0, 2],
                  bands=13, rng=[412, 1010], unit="nm"),
    ground_detail={"best": 360, "typical": None, "unit": "m",
                   "text": "360 m in local-area mode, 1 km in global-area mode", "src": [0, 4]},
    swath={"km": 1440, "text": "1,440 km", "src": [0]},
    revisit={"text": "every 2 days", "scope": "one satellite", "src": [3]},
    infer=("The colour of the sea, which shows how much floating algae (chlorophyll), sediment and dissolved "
           "matter it holds; fishing-zone advisories and algal-bloom watches rely on this. Extra bands help remove "
           "the haze of the air and pick up the glow of chlorophyll. Cloud blocks it."),
    sources=[
        S(MOS_FLH, "ISRO SAC / MOSDAC", "agency",
          "OCM-3 has 13 bands in VNIR (400-1010 nm range) with 1440 km swath for ocean colour monitoring. OCM-3 "
          "will be operated in two modes such as a) Local Area Coverage (LAC) mode, to cater mainly for user’s "
          "real-time requirement of high resolution data (360 m). b) Global Area Coverage (GAC) mode, to cover "
          "the global ocean at regular cycles in low resolution mode (1 km)."),
        S(MOS3_PAY, "ISRO SAC / MOSDAC", "agency",
          "OCM-3 is a 13-band multi-spectral camera operating in the Visible and Near IR spectral range. It has 13 "
          "narrow (10-20 nm) spectral bands. This camera provides an instantaneous geometric field of view of 368 "
          "meter and a swath of ~ 15000 km. ... Local Area Coverage (LAC) mode at 366 m resolution ... Global Area "
          "Coverage (GAC) mode at 1.1 km resolution"),
        S(MOS_VI, "ISRO SAC / MOSDAC", "agency",
          "Ocean Color Monitor 3 (OCM-3) will have 13 spectral bands in the region of 0.407 to 1.020 µm. ... "
          "Central Wavelength Application 412 nm Differentiate yellow substance from chlorophyll ... 1010 nm "
          "Atmospheric correction, aerosol – white foam discrimination"),
        S(MOS3_SC, "ISRO SAC / MOSDAC", "agency", "Altitude: | 740 km | Inclination: | | Repetitivity: | 2 days"),
        S(CEOS + "935", "CEOS EO Handbook", "ceos",
          "Resolution 360m Swath 1400 km [Max Swath: 1400 km] Accuracy Waveband 13 channel"),
        S("https://www.mosdac.gov.in/oceansat-3-objectives", "ISRO SAC / MOSDAC", "agency",
          "To improve the applications, some additional datasets such as Sea Surface Temperature and more number "
          "of bands in Optical region for florescence and in Infrared region for atmospheric corrections are "
          "accommodated."),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "1,440 km", "src": [0]}, {"text": "about 15,000 km", "src": [1]},
                    {"text": "1,400 km", "src": [4]}],
         "show": "1,440 km",
         "why": ("ISRO's own algorithm document gives 1,440 km; the MOSDAC payload page's 15,000 km is "
                 "impossible for a satellite at 740 km and looks like a typing slip, and CEOS gives 1,400 km.")},
        {"field": "ground_detail",
         "values": [{"text": "360 m (local) and 1 km (global)", "src": [0, 4]},
                    {"text": "366 m (local) and 1.1 km (global); 368 m field of view", "src": [1]}],
         "show": "360 m in local-area mode, 1 km in global-area mode",
         "why": ("ISRO's algorithm document and CEOS give 360 m, the size of the product grid; the MOSDAC "
                 "payload page gives 366 m and 368 m for the camera itself.")},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/ocm-3"],
))

# ---------------------------------------------------------------- HSCAT
instruments.append(rec(
    id="hscat", acronym="HSCAT", name="HY-2 Microwave Scatterometer",
    satellites=["hy-2a", "hy-2b", "hy-2c"],
    type="radar scatterometer, Ku-band",
    measures=("Radar echoes from the sea surface, seen from several directions by a spinning dish, from which the "
              "speed and direction of the wind just above the sea are worked out."),
    spectrum=spec("radar", "Ku band, 13.256 GHz, sent and received in horizontal (HH) and vertical (VV) polarisation",
                  [0, 1], radar_band="Ku", cf=13.256, fu="GHz"),
    ground_detail={"best": 25, "typical": None, "unit": "km",
                   "text": "25 km wind cells on HY-2B and HY-2C", "src": [1, 2]},
    swath={"km": 1700, "text": "1,700 km for the outer beam, 1,350 km for the inner beam", "src": [1, 2]},
    revisit={"text": "covers at least 90% of the world's seas every 1 to 2 days", "scope": "one satellite",
             "src": [1, 2]},
    per_satellite=[
        {"satellites": ["hy-2a"],
         "note": ("Launched in 2011, with a ground cell of 50 km or less; the mission's listed end date is "
                  "14 September 2020."),
         "src": [0, 5]},
        {"satellites": ["hy-2b"], "note": "Sun-synchronous orbit, crossing the equator at about 6:00 local time.",
         "src": [3]},
        {"satellites": ["hy-2c"],
         "note": ("Orbit tilted 66 degrees and not sun-synchronous, so it passes at a different time of day from "
                  "one day to the next."),
         "src": [3]},
    ],
    infer=("Wind speed and direction over the oceans, for weather forecasts, storm warnings and sea-state "
           "forecasts. Heavy rain spoils the readings, and it gives no winds over land."),
    sources=[
        S(NSOAS_2A, "NSOAS", "agency",
          "Sensor specification of SM SM is mainly used for global sea surface wind observation. | Frequency | "
          "13.256GHz | Polarization Mode | HH,VV | Ground Track | ≤50km | Swath | H Polarization | ≥1350km | V "
          "Polarization | ≥1700km"),
        S(NSOAS_2B, "NSOAS", "agency",
          "Scatterometer (SCA) as the major payload on the marine dynamic environment satellite has a coverage of "
          "not less than 90% in the global sea area for 1 to 2 days. ... Frequency: 13.256GHz Bandwidth (1dB): 1MHz "
          "Polarization Mode: HH, VV Spatial resolution: 25km Swath width: H Polarization: 1350km; V Polarization: "
          "1700km"),
        S(NSOAS_2C, "NSOAS", "agency",
          "Scatterometer (SCA) as the major payload on the marine dynamic environment satellite has a coverage of "
          "not less than 90% in the global sea area for 1 to 2 days. ... Frequency: 13.256GHz Bandwidth (1dB): 1MHz "
          "Polarization Mode: HH, VV Spatial resolution: 25km Swath width: H Polarization: 1350km; V Polarization: "
          "1700km"),
        S(PUM_HSCAT, "EUMETSAT OSI SAF (KNMI)", "agency",
          "The HY-2B spacecraft was launched on October 25th, 2018 and it is in a sunsynchronous orbit of 980 km "
          "altitude with an inclination of 99.3°. The local time of Equator crossing is about 6:00. ... HY-2C and "
          "HY-2D are in non-sun-synchronous orbits with 66.0° inclination and their equator crossing times are "
          "shifting each day. ... It uses a 1-meter dish antenna rotating at 20 rpm with two “spot” beams of about "
          "25 km × 35 km size on the ground ... The ~1800km-wide swath covers 90% of the ocean surface in 24 hours"),
        S(CEOS + "972", "CEOS EO Handbook", "ceos",
          "Resolution 50 km Swath 1300 km Accuracy 0.5 dB Waveband 13.2515 GHz, HH, VV"),
        S("https://www.aviso.altimetry.fr/en/missions/past-missions/hy-2a.html", "CNES / AVISO+", "agency",
          "| Satellite | HY-2A | Launch on | 15/08/2011 | End Date | 14/09/2020"),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "1,700 km outer beam, 1,350 km inner beam", "src": [1, 2]},
                    {"text": "about 1,800 km", "src": [3]}, {"text": "1,300 km", "src": [4]}],
         "show": "1,700 km for the outer beam, 1,350 km for the inner beam",
         "why": ("NSOAS, which runs the satellites, gives 1,350 km and 1,700 km for HY-2A, HY-2B and HY-2C; the "
                 "EUMETSAT wind product manual rounds the full swath to about 1,800 km, and CEOS gives 1,300 km.")},
        {"field": "revisit",
         "values": [{"text": "at least 90% of the seas every 1 to 2 days", "src": [1, 2]},
                    {"text": "90% of the ocean surface in 24 hours", "src": [3]}],
         "show": "covers at least 90% of the world's seas every 1 to 2 days",
         "why": "NSOAS states the design figure; the EUMETSAT manual gives a rounder figure for the whole family."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/scat_hy_2"],
))

# ---------------------------------------------------------------- SeaWinds
instruments.append(rec(
    id="seawinds", acronym="SeaWinds", name="SeaWinds scatterometer",
    satellites=["quikscat"],
    type="radar scatterometer, Ku-band",
    measures=("Radar echoes from the sea surface, seen from several directions by a spinning dish, from which the "
              "speed and direction of the wind just above the sea were worked out."),
    spectrum=spec("radar", "Ku band, 13.4 GHz", [0, 3], radar_band="Ku", cf=13.4, fu="GHz"),
    ground_detail={"best": 12.5, "typical": 25, "unit": "km",
                   "text": "wind cells of 25 km, and 12.5 km in finer products", "src": [1]},
    swath={"km": 1800, "text": "1,800 km", "src": [0]},
    revisit={"text": "covered 90% of the ice-free ocean every day", "scope": "one satellite", "src": [0]},
    per_satellite=[
        {"satellites": ["quikscat"],
         "note": ("The antenna stopped spinning on 23 November 2009, ending its wind maps after more than 10 years; "
                  "with the antenna fixed, it kept measuring along a narrow 25 km strip to help calibrate other "
                  "scatterometers."),
         "src": [2]},
    ],
    infer=("Daily maps of wind speed and direction over the oceans, used in forecasts and for tracking storms at "
           "sea. Its record of more than 10 years is a reference for ocean winds. Heavy rain spoils the readings."),
    sources=[
        S(QS_UG, "NASA JPL / PO.DAAC (QuikSCAT Level 2B Version 4 user guide)", "agency",
          "SeaWinds instrument uses a rotating dish antenna with two spot beams that conically sweep producing a "
          "circular pattern on the surface. The antenna radiates microwave pulses at a frequency of 13.4 GHz "
          "(Ku-band) across broad regions on Earth’s surface. The instrument collects data over ocean, land, and "
          "ice in a continuous, 1800-kilometer-wide swath centered on the nadir subtrack, making approximately 1.1 "
          "million ocean surface wind measurements and covering 90% of Earth’s ice-free ocean surface each day."),
        S(QS_UG, "NASA JPL / PO.DAAC (QuikSCAT Level 2B Version 4 user guide)", "agency",
          "are grouped into both 25 km and 12.5 km WVC resolution."),
        S(QS_UG, "NASA JPL / PO.DAAC (QuikSCAT Level 2B Version 4 user guide)", "agency",
          "QuikSCAT completed more than 10 years of nominal operation when the SeaWinds antenna ceased rotation on "
          "23 November 2009. ... Although, nominal operations ended in November, 2009 when the antenna stopped "
          "spinning, accurate normalized backscatter along a narrow 25-km wide swath has been until the present. "
          "This nonspinning data set has been used to calibrate other scatterometers including OceanSAT-2, "
          "RapidScat, and ScatSAT."),
        S(CEOS + "427", "CEOS EO Handbook", "ceos",
          "Resolution 25 km Swath 1600 km Accuracy Speed: 2 - 3.5 m/s Direction: 20 deg Waveband Microwave: "
          "13.402 GHz"),
        S(QS_UG, "NASA JPL / PO.DAAC (QuikSCAT Level 2B Version 4 user guide)", "agency",
          "QuikSCAT employs a single 1-meter parabolic antenna dish with twin offset feeds for vertical and "
          "horizontal polarization. The antenna spins at a rate of 18 rpm, scanning two pencil-beam footprint "
          "paths at incidence angles of 46o (H-pol, inner beam) and 54o (V-pol, outer beam)."),
        S(KNMI_QS, "EUMETSAT OSI SAF (KNMI)", "agency",
          "The QuikSCAT nominal mission ended on November 23, 2009 due to problems with the SeaWinds instrument "
          "antenna spinning mechanism."),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "1,800 km", "src": [0]}, {"text": "1,600 km", "src": [3]}],
         "show": "1,800 km",
         "why": "The NASA/JPL user guide for the wind data gives 1,800 km; the CEOS entry gives 1,600 km."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/seawinds"],
))

# ---------------------------------------------------------------- OSCAT (Oceansat-2, SCATSAT-1)
instruments.append(rec(
    id="oscat", acronym="OSCAT", name="Ku-band pencil-beam scatterometer (Oceansat-2 and SCATSAT-1)",
    satellites=["oceansat-2", "scatsat-1"],
    type="radar scatterometer, Ku-band",
    measures=("Radar echoes from the sea surface, seen from several directions by a 1 m dish spinning at 20.5 "
              "turns a minute, from which the speed and direction of the wind just above the sea were worked out."),
    spectrum=spec("radar", "Ku band, 13.515 GHz; horizontally polarised inner beam, vertically polarised outer beam",
                  [0, 1], radar_band="Ku", cf=13.515, fu="GHz"),
    ground_detail={"best": 25, "typical": 50, "unit": "km",
                   "text": "wind cells of 50 km x 50 km on Oceansat-2 and 25 km x 25 km on SCATSAT-1", "src": [0, 1]},
    swath={"km": 1840, "text": "1,840 km for the outer beam, 1,400 km for the inner beam", "src": [0, 1]},
    revisit={"text": "every 2 days", "scope": "one satellite", "src": [0, 1]},
    per_satellite=[
        {"satellites": ["oceansat-2"], "note": "Failed for good on 20 February 2014; 50 km wind cells.",
         "src": [2, 0]},
        {"satellites": ["scatsat-1"], "note": "Failed for good on 28 February 2021; 25 km wind cells.",
         "src": [3, 1]},
    ],
    infer=("Wind speed and direction over the oceans, used in weather forecasts, cyclone tracking and monsoon "
           "studies. Heavy rain spoils the readings, and it gives no winds over land."),
    sources=[
        S(MOS2_PAY, "ISRO SAC / MOSDAC", "agency",
          "The scatterometer system has a 1-m parabolic dish antenna and a dual feed assembly to generate two "
          "pencil beams and is scanned at a rate of 20.5 rpm to cover the entire swath. The Ku-band pencil beam "
          "scatterometer is an active microwave radar operating at 13.515 GHz providing a ground resolution cell of "
          "size 50 x 50 km. ... It covers a continuous swath of 1400 km for inner beam and 1840 km for outer beam "
          "respectively. The inner and outer beams are configured in horizontal and vertical polarization "
          "respectively for both transmit and receive modes. The aim is to provide global ocean coverage and wind "
          "vector retrieval with a revisit time of 2 days."),
        S(MOSS_PAY, "ISRO SAC / MOSDAC", "agency",
          "The Ku-band pencil beam scatterometer is an active microwave radar operating at 13.515 GHz providing a "
          "ground resolution cell of size 25 x 25 km. ... It covers a continuous swath of 1400 km for inner beam "
          "and 1840 km for outer beam respectively. The inner and outer beams are configured in horizontal and "
          "vertical polarization respectively for both transmit and receive modes. The aim is to provide global "
          "ocean coverage and wind vector retrieval with a revisit time of 2 days."),
        S(KNMI_OS2, "EUMETSAT OSI SAF (KNMI)", "agency",
          "All OSCAT services are discontinued following an irrecoverable instrument failure on 20 February 2014."),
        S(KNMI_SS1, "EUMETSAT OSI SAF (KNMI)", "agency",
          "All ScatSat-1 services are discontinued following an irrecoverable instrument failure on 28 February 2021."),
        S(CEOS + "752", "CEOS EO Handbook", "ceos", "Resolution 50 km Swath 1440 km Accuracy Waveband 13.515 GHz"),
        S(PUM_SS1, "EUMETSAT OSI SAF (KNMI)", "agency",
          "The swath width is 1800 km and the swath is composed of 76 25 km size WVCs or 38 50 km size WVCs."),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "1,840 km outer beam, 1,400 km inner beam", "src": [0, 1]},
                    {"text": "1,800 km", "src": [5]}, {"text": "1,440 km", "src": [4]}],
         "show": "1,840 km for the outer beam, 1,400 km for the inner beam",
         "why": ("ISRO's MOSDAC pages give the two beam widths for both satellites; the EUMETSAT wind product grid "
                 "is 1,800 km wide, and the CEOS 1,440 km matches neither beam.")},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/oscat"],
))

# ---------------------------------------------------------------- OCM (Oceansat-2)
instruments.append(rec(
    id="ocm", acronym="OCM", name="Ocean Colour Monitor (Oceansat-2)",
    satellites=["oceansat-2"],
    type="multispectral imager (ocean colour)",
    measures="Sunlight reflected by the sea, coasts and land in 8 colour bands, from violet to near-infrared.",
    spectrum=spec("optical", "8 bands from 402 nm (violet) to 885 nm (near-infrared)", [0, 1], bands=8,
                  rng=[402, 885], unit="nm"),
    ground_detail={"best": 360, "typical": None, "unit": "m",
                   "text": "360 m in local-area mode, 1 km in global-area mode", "src": [1]},
    swath={"km": 1420, "text": "1,420 km", "src": [0]},
    revisit={"text": "every 2 days", "scope": "one satellite", "src": [2]},
    infer=("The colour of the sea, which shows how much floating algae (chlorophyll) and sediment it holds; "
           "India used it to map likely fishing zones and to watch algal blooms. Cloud blocks it."),
    sources=[
        S(MOS2_PAY, "ISRO SAC / MOSDAC", "agency",
          "OCM is an 8-band multi-spectral camera operating in the Visible and Near IR spectral range. This camera "
          "provides an instantaneous geometric field of view of 360 meter and a swath of 1420 km. OCM can be tilted "
          "up to + 20 degree along track."),
        S(MOS_AOD, "ISRO SAC / MOSDAC", "agency",
          "OCM-2 data is available in two spatial resolutions: Local Area Coverage (LAC) of 360 m and Global Area "
          "Coverage (GAC) of 1 km. ... B1: 402 – 422 nm B2: 433 – 453 nm B3: 480 – 500 nm B4: 500 – 520 nm B5: "
          "545 –565 nm B6: 660 – 680 nm B7: 745 – 785 nm B8: 845 – 885 nm"),
        S(MOS2_SC, "ISRO SAC / MOSDAC", "agency", "Repetitivity: | 2 days"),
        S(CEOS + "464", "CEOS EO Handbook", "ceos",
          "Resolution 236 x 360m [Best Resolution: 236m] Swath 1400 km [Max Swath: 1400 km] Accuracy Waveband "
          "VIS - NIR: 0.40 - 0.88 µm (8 channels)"),
        S("https://www.mosdac.gov.in/oceansat-2-introduction", "ISRO SAC / MOSDAC", "agency",
          "The most significant application areas are identification of Potential Fishery Zones (PFZ) using OCM "
          "data & prediction of Monsoon arrival using MSMR data. Experience from OCM data consisted into algorithms "
          "developed for atmospheric correction of the data and retrieval of parameters like Chlorophyll "
          "concentration, total suspended matter (TSM), estimation of primary productivity, detection of algal "
          "blooms."),
    ],
    disagreements=[
        {"field": "swath",
         "values": [{"text": "1,420 km", "src": [0]}, {"text": "1,400 km", "src": [3]}],
         "show": "1,420 km",
         "why": "ISRO's MOSDAC page and its algorithm document give 1,420 km; CEOS rounds to 1,400 km."},
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/ocm_oceansat_2"],
))


# ---------------------------------------------------------------- contradictions with the inventory
HY2A_SM_Q = ("Sensor specification of SM SM is mainly used for global sea surface wind observation. | Frequency | "
             "13.256GHz | Polarization Mode | HH,VV | Ground Track | ≤50km | Swath | H Polarization | ≥1350km | V "
             "Polarization | ≥1700km")
HY2BC_SCA_Q = ("Frequency: 13.256GHz Bandwidth (1dB): 1MHz Polarization Mode: HH, VV Spatial resolution: 25km Swath "
               "width: H Polarization: 1350km; V Polarization: 1700km")
CONTRA = [
    {"satellite": "gpm-core-observatory", "field": "sensors[DPR].bands_or_frequency",
     "inventory_says": "Ku about 13.6 GHz and Ka about 35.55 GHz (OSCAR)",
     "source_says": "Ka band at 35.5 GHz", "url": JAXA_DPR,
     "quote": ("the KuPR on the Ku-band (13.6 GHz) and the KaPR on the Ka-band (35.5 GHz.)")},
    {"satellite": "gpm-core-observatory", "field": "sensors[GMI].bands_or_frequency",
     "inventory_says": "10.65-191 GHz (OSCAR)",
     "source_says": "channels from 10.65 GHz to 183.31 GHz", "url": ED_1CGMI,
     "quote": ("GMI geometric footprints are: 12x13.4 km (10.65 GHz), 6.0x13.4 km (18.7 GHz), 6.0x13.4 km "
               "(23.8 GHz), 6.0x13.4 km (36.5 GHz), 3.0x13.4 km (89 GHz), 3.0x13.4 km (166.5 GHz), 3.0x13.4 km "
               "(183.31GHz).")},
    {"satellite": "gpm-core-observatory", "field": "sensors[GMI].swath_km",
     "inventory_says": "904",
     "source_says": "885 km (NASA's GMI page; NASA's observatory page gives the inventory's figure)", "url": NASA_GMI,
     "quote": "The 140 degree GMI swath represents a swath of 885 km (~550 miles) on the Earth's surface."},
    {"satellite": "hy-2a", "field": "sensors[HSCAT].swath_km",
     "inventory_says": "1300",
     "source_says": "at least 1,350 km (H polarisation) and at least 1,700 km (V polarisation)", "url": NSOAS_2A,
     "quote": HY2A_SM_Q},
    {"satellite": "hy-2b", "field": "swath_km and sensors[HSCAT].swath_km",
     "inventory_says": "1300",
     "source_says": "1,350 km (H polarisation) and 1,700 km (V polarisation)", "url": NSOAS_2B,
     "quote": HY2BC_SCA_Q},
    {"satellite": "hy-2c", "field": "swath_km and sensors[HSCAT].swath_km",
     "inventory_says": "1300",
     "source_says": "1,350 km (H polarisation) and 1,700 km (V polarisation)", "url": NSOAS_2C,
     "quote": HY2BC_SCA_Q},
    {"satellite": "hy-2b", "field": "sensors[MWRI].bands_or_frequency",
     "inventory_says": "6.6-37 GHz",
     "source_says": "lowest channel 6.925 GHz (6.925, 10.7, 18.7, 23.8 and 37.0 GHz)", "url": NSOAS_2B,
     "quote": "Sensor specification of SMR | Frequency(GHz) | 6.925 | 10.7 | 18.7 | 23.8 | 37.0"},
    {"satellite": "hy-2a", "field": "sensors[MWRI].note",
     "inventory_says": "footprints from 80x120 km at 6.6 GHz to 15x22 km at 37 GHz (OSCAR)",
     "source_says": "ground resolution 100 km at 6.6 GHz down to 25 km at 37.0 GHz", "url": NSOAS_2A,
     "quote": ("Frequency(GHz) | 6.6 | 10.7 | 18.7 | 23.8 | 37.0 | Polarization Mode | VH | VH | VH | V | VH | "
               "Swath width(km) | ≥1600 | Ground resolution(km) | 100 | 70 | 40 | 35 | 25")},
    {"satellite": "oceansat-2", "field": "swath_km and sensors[OSCAT].swath_km",
     "inventory_says": "1440",
     "source_says": "1,400 km for the inner beam and 1,840 km for the outer beam", "url": MOS2_PAY,
     "quote": "It covers a continuous swath of 1400 km for inner beam and 1840 km for outer beam respectively."},
    {"satellite": "oceansat-2", "field": "sensors[OSCAT].resolution_m",
     "inventory_says": "25000 (25 km, or 50 km for best quality (OSCAR))",
     "source_says": "ground resolution cell of 50 x 50 km", "url": MOS2_PAY,
     "quote": ("The Ku-band pencil beam scatterometer is an active microwave radar operating at 13.515 GHz "
               "providing a ground resolution cell of size 50 x 50 km.")},
    {"satellite": "eos-06", "field": "swath_km and sensors[SCAT-3].swath_km",
     "inventory_says": "1400",
     "source_says": "1,400 km with both beams, up to 1,800 km with the outer (VV) beam", "url": MOS3_PAY,
     "quote": "Ku-band, HH/VV (Swath 1400km), VV (1400-1800km)"},
    {"satellite": "eos-06", "field": "sensors[OCM-3].resolution_m",
     "inventory_says": "366 (local) / 1,100 (global) (MOSDAC)",
     "source_says": "360 m (local area) and 1 km (global area)", "url": MOS_FLH,
     "quote": ("Local Area Coverage (LAC) mode, to cater mainly for user’s real-time requirement of high resolution "
               "data (360 m). b) Global Area Coverage (GAC) mode, to cover the global ocean at regular cycles in low "
               "resolution mode (1 km).")},
]

NOTES = (
    "All 12 instruments (11 required, 1 optional: cscat) are done. "
    "GPM: JAXA gives the November 2023 orbit raise as 407 to 442 km, NASA's orbit-boost page as 400 to 435 km; "
    "the DPR swath and footprint shown are JAXA's post-boost figures (277.9 km, 5.48 km). No source gives GMI's "
    "post-boost swath; NASA says footprints grew 8.8%. GMI footprint sizes come from Petty and Bennartz (AMT 2017), "
    "a peer-reviewed paper by GPM science-team researchers rather than the instrument builders; the instrument "
    "team's paper (Draper et al. 2015, IEEE JSTARS) is paywalled and NTRS has no file. "
    "TRMM: PR and TMI figures are for the orbit after the August 2001 raise unless stated; NASA's own pages "
    "disagree slightly (PR 247 vs 250 km, TMI 878 vs 880 km). VIRS and CERES are in also_carries (no other batch "
    "owns them); LIS is batch CLOUDRAD's. "
    "CFOSAT SCAT: incidence angles differ by source (AVISO 18-50 deg, CNES OSTST slides 26 to ~50 deg, EUMETSAT "
    "NWP SAF 25-47 deg) and rotation rate (CNES slides 3 rpm, NWP SAF study 3.3 rpm); not shown on the page. Its "
    "end: KNMI says winds unavailable since 7 Sep 2022; CNES says the antenna stopped for good on 1 Dec 2022 "
    "(inventory quotes OSCAR's 2022-11-30). SWIM: since 2 Dec 2024 the beam cycle is 0, 2, 10, 10, 10 deg (AVISO). "
    "NSOAS lists SWIM incidences as 0-2.43-4-6-8-10 deg; AVISO says steps of 2 deg. "
    "HY-2: NSOAS (nsoas.org.cn/eng/item/205, 206, 253) is the agency source; its HY-2A page gives the altimeter "
    "C band as 5.52 GHz while its HY-2B/2C pages give 5.25 GHz (for batch ALTIMETRY). HY-2A scatterometer end "
    "date is not given by any source found; the per-satellite note uses AVISO's mission end date 14 Sep 2020. "
    "HY-2A order puts the altimeter first (as NSOAS lists it); HY-2B/2C put HSCAT first (NSOAS calls the "
    "scatterometer the major payload). "
    "EOS-06: the MOSDAC payload page says OCM-3 swath '~ 15000 km', an obvious slip; the ISRO OCM ATBD gives 1440 km. "
    "MOSDAC 'Repetitivity: 2 days' is used as the revisit for SCAT-3, OCM-3, OSCAT and OCM (it is the orbit's "
    "repeat; the scatterometer pages also say 'revisit time of 2 days'). "
    "OSI SAF/KNMI (EUMETSAT) pages and manuals were counted as agency sources."
)

# ---------------------------------------------------------------- part file
part = {
    "batch": "SCATPRECIP",
    "satellites_owned": ["gpm-core-observatory", "trmm", "cfosat", "eos-06", "hy-2a", "hy-2b", "hy-2c",
                         "quikscat", "scatsat-1", "oceansat-2"],
    "instruments": instruments,
    "by_satellite": {
        "gpm-core-observatory": ["dpr", "gmi"],
        "trmm": ["pr-trmm", "tmi", "lis"],
        "cfosat": ["swim", "cscat"],
        "eos-06": ["oscat-3", "ocm-3"],
        "hy-2a": ["hy-2-altimeter", "hscat"],
        "hy-2b": ["hscat", "hy-2-altimeter"],
        "hy-2c": ["hscat", "hy-2-altimeter"],
        "quikscat": ["seawinds"],
        "scatsat-1": ["oscat"],
        "oceansat-2": ["oscat", "ocm"],
    },
    "also_carries": {
        "trmm": ["VIRS visible and infrared scanner (five channels, 0.63 to 12 µm)",
                 "CERES Earth radiation budget sensor"],
        "eos-06": ["SSTM sea surface temperature monitor (two channels; not working since soon after launch)",
                   "ARGOS data collection system (from CNES)"],
        "hy-2a": ["scanning microwave radiometer (RM: 6.6 to 37 GHz)",
                  "correction microwave radiometer for the altimeter (RC: 18.7, 23.8 and 37 GHz)",
                  "DORIS orbit-tracking receiver", "GPS receiver", "laser retroreflector for laser ranging"],
        "hy-2b": ["scanning microwave radiometer (SMR: 6.925 to 37 GHz)",
                  "correction microwave radiometer for the altimeter (CMR)",
                  "AIS ship-signal receiver", "data collection system for buoys (DCS)"],
        "hy-2c": ["correction microwave radiometer for the altimeter (CMR)",
                  "AIS ship-signal receiver", "data collection system for buoys (DCS)"],
        "oceansat-2": ["ROSA GPS radio-occultation sounder (from the Italian Space Agency)"],
    },
    "inventory_contradictions": CONTRA,
    "notes": NOTES,
}

out = os.path.join(SCR, "parts", "SCATPRECIP.json")
json.dump(part, open(out, "w"), ensure_ascii=False, indent=1)
print("wrote", out, len(instruments), "records")
