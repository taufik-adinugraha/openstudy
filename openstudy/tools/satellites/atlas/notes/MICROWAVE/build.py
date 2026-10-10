"""Builds SCR/parts/MICROWAVE.json (scratch helper for batch MICROWAVE)."""
import json, os, sys

SCR = "/tmp/session/0591c8db-cb22-4ce4-bd33-5932bdb3cd5e/scratchpad"
READ = "2026-10-10"


def S(url, publisher, kind, quote, via=None):
    d = {"url": url, "publisher": publisher, "kind": kind, "quote": quote, "read": READ}
    if via:
        d["via"] = via
    return d


def spec(kind, text, src, bands=None, rng=None, unit=None, radar_band=None, cf=None, fu=None, wl=None, wlu=None):
    return {"kind": kind, "bands": bands, "range": rng, "unit": unit, "radar_band": radar_band,
            "centre_frequency": cf, "frequency_unit": fu, "wavelength": wl, "wavelength_unit": wlu,
            "text": text, "src": src}


def rec(**k):
    base = {"per_satellite": [], "disagreements": [], "unverified": [], "not_applicable": {}, "pointers": []}
    base.update(k)
    order = ["id", "acronym", "name", "satellites", "type", "measures", "spectrum", "ground_detail", "swath",
             "revisit", "per_satellite", "infer", "sources", "disagreements", "unverified", "not_applicable",
             "pointers"]
    return {o: base.get(o) for o in order}


NSIDC_SENS = "https://nsidc.org/sites/default/files/documents/technical-reference/smmr-ssmi-ssmis-sensors.pdf"
STAR_SSMIS = "https://www.star.nesdis.noaa.gov/mirs/ssmis.php"
RSS_SSMI = "https://www.remss.com/missions/ssmi/"
CLASS_DMSP = "https://www.aev.class.noaa.gov/release/data_available/dmsp/index.htm"
GPM_SSMIS = "https://gpm.nasa.gov/data/news/ssmis-data-collection-continue-2026"
RSS_PUB = "Remote Sensing Systems (NASA-funded DMSP/MWI data producer)"

ssmis = rec(
    id="ssmis", acronym="SSMIS", name="Special Sensor Microwave Imager/Sounder",
    satellites=["dmsp-f16", "dmsp-f17", "dmsp-f18"],
    type="microwave imager and sounder",
    measures="Microwave energy given off by the sea, land, ice and atmosphere, in 24 channels: some map the surface, others sense temperature and humidity at different heights in the air.",
    spectrum=spec("microwave", "24 channels from 19 to 183 GHz", [0, 1], bands=24, rng=[19, 183], unit="GHz"),
    ground_detail={"best": "14 x 13", "typical": None, "unit": "km",
                   "text": "from 14 x 13 km (channels at 91.655 GHz and above) to 73 x 47 km (19.35 GHz); the temperature-sounding channels see 38 x 38 km or 75 x 75 km",
                   "src": [1, 2]},
    swath={"km": 1707, "text": "1,707 km", "src": [1]},
    revisit=None,
    per_satellite=[
        {"satellites": ["dmsp-f18"], "note": "Its first 5 temperature-sounding channels are horizontally polarised; on F16 they are vertically polarised.", "src": [3]},
        {"satellites": ["dmsp-f16", "dmsp-f17", "dmsp-f18"], "note": "The US Department of Defense agreed to keep sharing the data until the sensor fails or the programme formally ends, planned for September 2026.", "src": [5]},
    ],
    infer="Rain, water vapour, cloud water and wind speed over the oceans, and where sea ice lies, through cloud and in darkness. Its sounding channels give temperature and humidity at different heights in the air. Footprints tens of kilometres wide show regional patterns, not local detail.",
    sources=[
        S(NSIDC_SENS, "NSIDC (NASA DAAC)", "agency",
          "SSMIS is a 24-channel, passive microwave radiometer designed to obtain a variety of polarized atmospheric temperature, moisture, and land variables under most weather conditions. Channel frequencies range from 19 GHz to 183 GHz."),
        S(STAR_SSMIS, "NOAA NESDIS STAR (MiRS)", "agency",
          "The SSMIS instrument is able to estimate atmospheric temperature, moisture, and surface parameters from data collected at frequencies ranging from 19 to 183 GHz over a swath width of 1707 km."),
        S(STAR_SSMIS, "NOAA NESDIS STAR (MiRS)", "agency",
          "Sampling Interval (km) | Footprint (km) | 1 | 50.3 | 400 | 10 V | 0.4 | 37.5 | 38 x 38 ... | 8 | 150 | 1500 | 200 H | 0.88 | 37.5 | 14 x 13 (imager) ... | 12 | 19.35 | 400 | 75 H | 0.7 | 25 | 73 x 47 ... | 15 | 37 | 1500 | 75 H | 0.5 | 25 | 41 x 31 ... | 17 | 91.655 | 3000 | 100 V | 0.9 | 12.5 | 14 x 13 (imager) | 18 | 91.655 | 3000 | 100 H | 0.9 | 12.5 | 14 x 13 (imager) | 19 | 63.283248±0.285271 | 3 | 0.08 RCP | 2.4 | 75 | 75 x 75"),
        S(STAR_SSMIS, "NOAA NESDIS STAR (MiRS)", "agency",
          "F18 SSMIS Sensor Characteristics (different from F16: first 5 channels are Horizontal)"),
        S(NSIDC_SENS, "NSIDC (NASA DAAC)", "agency",
          "DMSPF18 SSMIS 19, 22, 37, 91 2010/01/29 present 18:03 07:08 1700 km 2009/10/18 DMSPF17 SSMIS 19, 22, 37, 91 2006/11/04 present 18:33 06:20 1700 km"),
        S(GPM_SSMIS, "NASA GPM", "agency",
          "Department of Defense officials have reached an agreement to continue sharing DMSP SSMIS data until the sensor fails, or until the program formally ends (currently planned for September 2026)."),
        S(RSS_SSMI, RSS_PUB, "agency",
          "Ocean measurements we derive from the radiometer observations include Surface Wind Speed, Atmospheric Water Vapor, Cloud Liquid Water, and Rain Rate."),
        S(RSS_SSMI, RSS_PUB, "agency",
          "White areas on the daily map represent regions of ice (greater than 0% sea ice) as determined by the SSM/I or SSMIS instrument."),
    ],
    disagreements=[{"field": "swath", "values": [{"text": "1,707 km", "src": [1]}, {"text": "approximately 1,700 km", "src": [4]}],
                    "show": "1,707 km", "why": "NOAA STAR gives the exact figure; NSIDC's table gives an approximate swath width, rounded."}],
    unverified=[{"field": "revisit", "why": "no NOAA, NASA or NSIDC page read states how often one SSMIS covers a place; only the swath is given"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/ssmis"],
)

ssmi = rec(
    id="ssm-i", acronym="SSM/I", name="Special Sensor Microwave/Imager",
    satellites=["dmsp-f13", "dmsp-f14", "dmsp-f15"],
    type="microwave imager",
    measures="Microwave energy given off by the sea, land, ice and atmosphere, in seven channels at four frequencies.",
    spectrum=spec("microwave", "7 channels at 19.35, 22.235, 37.0 and 85.5 GHz", [0], bands=7, rng=[19.35, 85.5], unit="GHz"),
    ground_detail={"best": "13 x 15", "typical": None, "unit": "km",
                   "text": "13 x 15 km at 85 GHz to 43 x 69 km at 19 GHz", "src": [1]},
    swath={"km": 1400, "text": "1,400 km", "src": [1]},
    revisit={"text": "global coverage every 24 hours", "scope": "one satellite", "src": [1]},
    per_satellite=[
        {"satellites": ["dmsp-f13"], "note": "Data from May 1995 to November 2009.", "src": [2]},
        {"satellites": ["dmsp-f14"], "note": "Data from May 1997 to August 2008.", "src": [2]},
        {"satellites": ["dmsp-f15"], "note": "Data from December 1999; data after August 2006 are not suited to climate studies.", "src": [2]},
    ],
    infer="Daily sea-ice concentration and ice edge at both poles, a record kept since 1987 and continued by later instruments. Over the oceans it gives wind speed, water vapour, cloud water and rain; over land, rain, snow and soil wetness. Footprints tens of kilometres wide show regional patterns only.",
    sources=[
        S(CLASS_DMSP, "NOAA CLASS (NESDIS)", "agency",
          "The SSM/I is a seven-channel, four-frequency, linearly-polarized, passive microwave radiometric system. The SSM/I measures atmospheric, ocean, and terrestrial microwave brightness temperatures at 19.35, 22.235, 37.0, and 85.5 Ghz."),
        S(CLASS_DMSP, "NOAA CLASS (NESDIS)", "agency",
          "The 1,400 km wide conical scan of the SSM/I obtains global coverage every 24 hours. The channel footprint varies with channel energy, position in the scan, along scan or along track direction and altitude of the satellite. The 85 GHz footprint is the smallest at 13 x 15 km and the 19 Ghz footprint is the largest at 43 x 69 km."),
        S(RSS_SSMI, RSS_PUB, "agency",
          "F13 SSM/I | May 1995 | Nov 2009 | F14 SSM/I | May 1997 | Aug 2008 | F15 SSM/I | Dec 1999 | present (do not use after Aug 2006 for climate study)"),
        S(CLASS_DMSP, "NOAA CLASS (NESDIS)", "agency",
          "There are five oceanic parameters: surface wind speed, cloud water content, water vapor content, rainfall intensity and liquid water content. There are four ice parameters: ice concentration, ice age, ice edge and cloud water content over ice. There are eight land parameters: rain intensity, liquid water content, surface moisture, cloud water content, snow water content, surface character, surface temperature and cloud amount."),
        S(RSS_SSMI, RSS_PUB, "agency",
          "This series of instruments has been carried onboard Defense Meteorological Satellite Program (DMSP) satellites since 1987."),
        S(RSS_SSMI, RSS_PUB, "agency",
          "| Band [GHz] | Polarization | Spatial Resolution (3-dB footprint size) [km x km] | 19.35 | V,H | 69 x 43 | 22.235 | V | 50 x 40 | 37.0 | V,H | 37 x 28 | 85.5 | V,H | 15 x 13"),
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/ssm_i"],
)

RSS_MWI = "https://www.remss.com/missions/mwi/"
GSAW = "https://gsaw.org/wp-content/uploads/2022/03/2022-P-042-Capt-William-Bogan-presentation.pdf"
mwi = rec(
    id="mwi-wsf", acronym="MWI", name="Microwave Imager (WSF-M)",
    satellites=["wsf-m1"],
    type="microwave imager (polarimetric)",
    measures="Microwave energy given off by the sea, land, ice and atmosphere, in 17 channels; at 3 of its frequencies it records the full polarisation of the signal, which reveals wind direction over the sea.",
    spectrum=spec("microwave", "17 channels at six frequencies from 10.85 to 89 GHz", [0], bands=17, rng=[10.85, 89], unit="GHz"),
    ground_detail={"best": "15 x 10", "typical": None, "unit": "km",
                   "text": "15 x 10 km at 36.75, 37.3 and 89.0 GHz; 38 x 23 km at 10.85 GHz", "src": [1]},
    swath=None, revisit=None,
    infer="Wind speed and direction over the ocean, tropical cyclone strength, snow depth, soil moisture, and sea-ice concentration and age. It continues the military weather programme's microwave record from the DMSP satellites. Winds cannot be retrieved where it rains.",
    sources=[
        S(RSS_MWI, RSS_PUB, "agency",
          "MWI is a fully polarimetric, conical-scanning, passive microwave radiometer with a 1.8 m antenna. It has 17 channels at six frequencies from 10.85 to 89 GHz. At 10.85, 18.85 and 36.75 GHz, MWI measures the third and fourth Stokes parameters in addition to vertical and horizontal polarization, and these polarimetric measurements are used to retrieve ocean surface vector winds."),
        S(RSS_MWI, RSS_PUB, "agency",
          "| 10.85 | V, H, 3rd, 4th | 38 x 23 | 18.85 | V, H, 3rd, 4th | 23 x 15 | 23.8 | V | 21 x 13 | 36.75 | V, H, 3rd, 4th | 15 x 10 | 37.3 | V, H | 15 x 10 | 89.0 | V, H | 15 x 10"),
        S(RSS_MWI, RSS_PUB, "agency",
          "The Microwave Imager (MWI) is the primary instrument on the first Weather System Follow-on Microwave satellite (WSF-M1), launched on April 11, 2024. WSF-M is the Department of Defense follow-on to the environmental sensing provided by the Defense Meteorological Satellite Program (DMSP) and WindSat."),
        S(GSAW, "US Space Force, Space Systems Command (GSAW 2022 briefing)", "agency",
          "Ocean Surface Vector Winds (OSVW) – Tropical Cyclone Intensity (TCI) – Snow Depth/Snow Water Equivalent (SWE) – Soil Moisture (SM) – Sea Ice Characterization • Sea Ice Age • Sea Ice Concentration • Secondary Payload - Energetic Charged Particles (ECP)"),
        S(RSS_MWI, RSS_PUB, "agency", "Wind vectors are provided only in rain-free conditions."),
    ],
    unverified=[{"field": "swath", "why": "no Space Force, NOAA or NASA page that could be read gives the swath width"},
                {"field": "revisit", "why": "no agency page that could be read states how often it covers a place"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/mwi_wsf_m"],
)

EORC_AMSR2 = "https://suzaku.eorc.jaxa.jp/GCOM_W/w_amsr2/amsr2_body_main.html"
AMSR2_UM = "https://www.eorc.jaxa.jp/AMSR/resources/pdf/amsr2_data_user_guide_v4.pdf"
STAR_AMSR2 = "https://www.star.nesdis.noaa.gov/mirs/amsr2.php"
SATNAVI_GW = "https://satnavi.jaxa.jp/files/project/gosat-gw/en"
JAXA_GCOMW = "https://global.jaxa.jp/projects/sat/gcom_w/"
amsr2 = rec(
    id="amsr2", acronym="AMSR2", name="Advanced Microwave Scanning Radiometer 2",
    satellites=["gcom-w"],
    type="microwave radiometer (imager)",
    measures="Microwave energy given off by the sea, land, ice and atmosphere, at frequencies from 6.9 to 89.0 GHz, each in vertical and horizontal polarisation, collected by a 2 m spinning dish.",
    spectrum=spec("microwave", "16 channels from 6.925 to 89.0 GHz", [1, 2], bands=16, rng=[6.925, 89.0], unit="GHz"),
    ground_detail={"best": "3 x 5", "typical": None, "unit": "km",
                   "text": "3 x 5 km at 89.0 GHz to 35 x 62 km at 6.925 GHz", "src": [1]},
    swath={"km": 1450, "text": "1,450 km", "src": [0]},
    revisit={"text": "more than 99% of the Earth every 2 days, by day and by night", "scope": "one satellite", "src": [3]},
    infer="Sea surface temperature, ocean wind speed, rain, water vapour and cloud water, plus sea-ice concentration, snow depth and soil moisture. It sees through most cloud and works at night. Sea temperature cannot be measured within about 100 km of the coast.",
    sources=[
        S(EORC_AMSR2, "JAXA EORC", "agency",
          "| Scan and rate | Conical scan at 40 rpm | Antenna | Offset parabola with 2.0m dia. | Swath width | 1450km"),
        S(EORC_AMSR2, "JAXA EORC", "agency",
          "| 6.925/7.3 | 350 | V/H | 1.8 | 35 x 62 | 10 | 10.65 | 100 | 1.2 | 24 x 42 | 18.7 | 200 | 0.65 | 14 x 22 | 23.8 | 400 | 0.75 | 15 x 26 | 36.5 | 1000 | 0.35 | 7 x 12 | 89.0 | 3000 | 0.15 | 3 x 5"),
        S(AMSR2_UM, "JAXA (AMSR2 Data Users Manual)", "agency",
          "AMSR2 measures brightness temperatures at 6.9, 7.3, 10.7, 18.7, 23.8, 36.5, and 89.0 GHz frequency channels. Vertically and horizontally polarized measurements are taken at all channels. ... There are two channels in 89 GHz (89 GHz-A and 89 GHz-B). A total of 16 channels are available."),
        S(STAR_AMSR2, "NOAA NESDIS STAR (MiRS)", "agency",
          "The antenna of AMSR2 rotates once per 1.5 seconds and obtains data over a 1450 km swath. This conical scan mechanism enables AMSR2 to acquire a set of daytime and nighttime data with more than 99% coverage of the Earth every 2 days."),
        S(AMSR2_UM, "JAXA (AMSR2 Data Users Manual)", "agency",
          "Table 2. AMSR2 retrieved geophysical parameters Geophysical Parameters Name Total Precipitable Water(TPW) Cloud Liquid Water(CLW) Precipitation(PRC) Sea Surface Temperature(SST) Sea Surface Wind Speed(SSW) Sea Ice Concentration(SIC) Snow Depth(SND) Soil Moisture Content(SMC)"),
        S(SATNAVI_GW, "JAXA (Satellite Navigator, GOSAT-GW)", "agency",
          "| Resolution at 10 GHz | 50 km | 30 km | Distance from coast where observation is possible | Beyond 100 km"),
        S(JAXA_GCOMW, "JAXA", "agency",
          "arc scans the ground surface at a ratio of one turn every 1.5 seconds and observes an area approximately 1,450 kilometers wide in one scan. Using this scanning method, the AMSR2 can observe over 99 percent of the Earth's area in just 2 days. The diameter of the antenna is about 2 meters"),
    ],
    pointers=["https://space.oscar.wmo.int/instruments/view/amsr2"],
)

EORC_GW = "https://www.eorc.jaxa.jp/AMSR/satellite/gosat-gw_en.html"
amsr3 = rec(
    id="amsr3", acronym="AMSR3", name="Advanced Microwave Scanning Radiometer 3",
    satellites=["gosat-gw"],
    type="microwave radiometer (imager)",
    measures="Microwave energy given off by the sea, land, ice and atmosphere, from 6.925 to 183.31 GHz; new channels at 166 and 183 GHz add snowfall and water vapour over land.",
    spectrum=spec("microwave", "from 6.925 to 183.31 GHz, adding 10.25, 165.5 and 183.31 GHz channels to the set flown on AMSR2", [1, 4], rng=[6.925, 183.31], unit="GHz"),
    ground_detail={"best": "3 x 5", "typical": None, "unit": "km",
                   "text": "3 km x 5 km at 89.0 GHz to 33 km x 57 km at 6.925 GHz", "src": [1]},
    swath={"km": 1535, "text": "about 1,535 km", "src": [0]},
    revisit={"text": "the satellite's ground track repeats every 3 days", "scope": "one satellite", "src": [2]},
    infer="Sea surface temperature, ocean wind speed, sea ice, snow depth, soil moisture, rain and water vapour, continuing a record kept by this instrument family since 2002. Its new high-frequency channels add snowfall and water vapour over land. Sea temperature can be measured from about 30 km off the coast.",
    sources=[
        S(EORC_GW, "JAXA EORC", "agency",
          "| Swath width | Approx. 1535 km (nominal) with 666-km altitude and 55.0-degree incident angle"),
        S(EORC_GW, "JAXA EORC", "agency",
          "| 6.925 GHz | 350 MHz | H/V | < 0.34 K | 1.8° | 33 km x 57 km | 8 km | Approx. 55° ... | 10.25 GHz | 500 MHz | H/V | < 0.33 K | 1.2° | 22 km x 38 km | 8 km ... | 89.0 GHz A/B | 3000 MHz | H/V | < 1.20 K | 0.15° | 3 km x 5 km | 4 km ... | 165.5 GHz | 3200 MHz*1 | V | < 1.50 K | Az: 0.23° El: 0.30° | 4 km x 9 km | 8 km ... | 183.31 +/- 3 GHz | 1470 x 2 MHz | V | < 1.50 K | Az: 0.23° El: 0.27° | 4 km x 8 km | 8 km"),
        S(EORC_GW, "JAXA EORC", "agency", "| Revisit period | 3 days (same as GOSAT)"),
        S(EORC_GW, "JAXA EORC", "agency",
          "AMSR3 is equipped with the new 166 GHz and 183 GHz bands, which will improve the accuracy of analysis and enable observations of snowfall and water vapor on land."),
        S(EORC_AMSR2, "JAXA EORC", "agency",
          "| 6.925/7.3 | 350 | V/H | 1.8 | 35 x 62 | 10 | 10.65 | 100 | 1.2 | 24 x 42 | 18.7 | 200 | 0.65 | 14 x 22 | 23.8 | 400 | 0.75 | 15 x 26 | 36.5 | 1000 | 0.35 | 7 x 12 | 89.0 | 3000 | 0.15 | 3 x 5"),
        S(SATNAVI_GW, "JAXA (Satellite Navigator, GOSAT-GW)", "agency",
          "has been \"observing water on Earth\" for over 20 years since 2002. Observations include sea surface temperature, ocean wind speed, soil moisture, snow depth, and sea ice concentration"),
        S(SATNAVI_GW, "JAXA (Satellite Navigator, GOSAT-GW)", "agency",
          "| Resolution at 10 GHz | 50 km | 30 km | Distance from coast where observation is possible | Beyond 100 km ... | Beyond 30 km"),
    ],
    unverified=[{"field": "spectrum.bands", "why": "the JAXA channel table lists the channels but no JAXA page read states the channel count"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/amsr3"],
)

tanso3 = rec(
    id="tanso-3", acronym="TANSO-3", name="Total Anthropogenic and Natural emissions mapping SpectrOmeter-3",
    satellites=["gosat-gw"],
    type="greenhouse-gas spectrometer (grating)",
    measures="The spectrum of light coming up from the Earth, from which the amounts of carbon dioxide (CO2), methane (CH4) and nitrogen dioxide (NO2) in the air are worked out.",
    spectrum=None,
    ground_detail={"best": 3, "typical": 10, "unit": "km", "text": "10 km in wide mode; 3 km in focus mode", "src": [0, 1]},
    swath={"km": 911, "text": "more than 911 km in wide mode; more than 90 km in focus mode", "src": [0]},
    revisit={"text": "in focus mode, about 90 chosen places, each once every three days", "scope": "on request", "src": [2]},
    infer="Where carbon dioxide and methane come from, down to single cities and power plants in focus mode. Nitrogen dioxide, given off with carbon dioxide when fossil fuels burn, helps tell human emissions apart from natural ones.",
    sources=[
        S(EORC_GW, "JAXA EORC", "agency",
          "The wide-area mode enables areal observations with a resolution of 10 km over a swath of more than 911 km, while the precise mode enables detailed observations with a resolution of 3 km over a swath of more than 90 km."),
        S(SATNAVI_GW, "JAXA (Satellite Navigator, GOSAT-GW)", "agency",
          "Wide mode Surface-based observation over 911 km swath with 10 km resolution Focus mode Detailed observation over 90 km swath with 3 km resolution"),
        S(SATNAVI_GW, "JAXA (Satellite Navigator, GOSAT-GW)", "agency",
          "In Focus mode, TANSO-3 will monitor major sources of greenhouse gas emissions, such as urban areas, power plants, and permafrost, by observing around 90 locations once every three days with a swath width of 90 kilometers."),
        S(SATNAVI_GW, "JAXA (Satellite Navigator, GOSAT-GW)", "agency",
          "Since NO2 is emitted together with CO2 when fossil fuels are burned, simultaneously measuring them is expected to help identify the source of anthropogenic CO2 emissions and improve the accuracy of emission estimates."),
        S(EORC_GW, "JAXA EORC", "agency",
          "By replacing the Fourier interferometric spectrometer used in TANSO-FTS-2 with a new diffraction grating spectrometer, TANSO-3 will be able to observe more spatially detailed greenhouse gases such as carbon dioxide (CO2) and methane (CH4). TANSO-3 will also newly observe nitrogen dioxide (NO2)."),
    ],
    unverified=[{"field": "spectrum", "why": "no JAXA, MOE or NIES page that could be read gives TANSO-3's wavelength bands"}],
    pointers=["https://space.oscar.wmo.int/instruments/view/tanso_3"],
)

SMAP_HB = "https://smap.jpl.nasa.gov/system/internal_resources/details/original/178_SMAP_Handbook_FINAL_1_JULY_2014_Web.pdf"
NSIDC_SMAP = "https://nsidc.org/data/smap"
NASA_SMAP = "https://science.nasa.gov/mission/smap/"
smap_rad = rec(
    id="smap-radiometer", acronym="SMAP radiometer", name="SMAP L-band radiometer",
    satellites=["smap"],
    type="microwave radiometer, L-band",
    measures="Microwave energy given off by the land and sea at 1.41 GHz, which changes with how much water is in the top 5 cm of soil, collected by a 6 m spinning mesh dish.",
    spectrum=spec("microwave", "L band, centred at 1.4135 GHz, 24 MHz wide", [1], cf=1.4135, fu="GHz"),
    ground_detail={"best": 40, "typical": 40, "unit": "km", "text": "about 40 km", "src": [0, 2]},
    swath={"km": 1000, "text": "1,000 km", "src": [0]},
    revisit={"text": "near-global coverage every 2 to 3 days; the ground track repeats exactly every 8 days", "scope": "one satellite", "src": [3, 4]},
    infer="How wet the top layer of soil is, worldwide every two to three days, and whether the ground is frozen or thawed. Its maps feed forecasts of floods, droughts and crop yields. Dense forest and mountains limit what it can tell about the soil.",
    sources=[
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency",
          "The reflector rotates about the nadir axis at a stable rate that can be set in the range between 13–14.6 rpm, producing a conically scanning antenna beam with an approximately 40‑km, 3-dB footprint at the surface with an Earth incidence angle of approximately 40º. The conical scanning sweeps out a 1000-km-wide swath with both fore and aft looks for the radiometer."),
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency", "The radiometer uses 24 MHz of bandwidth centered at 1.4135 GHz."),
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency",
          "The radiometer provides “passive” measurements of the microwave emission from the upper soil with a spatial resolution of about 40 km, and is more sensitive to near-surface soil moisture and less sensitive to the effects of surface roughness and vegetation"),
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency",
          "The science orbit altitude has been selected to allow near-global coverage of the Earth to be obtained in 3 days (44 orbits) with an instrument swath of about 1000 km and a ground track that repeats exactly in 8 days (117 orbits)."),
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency",
          "The L-band SAR and radiometer share a 6-m mesh deployable offset-fed reflector antenna that rotates at 13 to 14.6 rpm to provide high spatial resolution with a 1000 km measurement swath that enables global coverage every 2–3 days"),
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency",
          "land surface microwave emission at 1.41 GHz and radar backscatter at a frequency tunable from 1.215 to 1.300 GHz are directly related to surface soil moisture (in the top 5 cm of the soil column)"),
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency",
          "SMAP observations are only available in 1,000-km-wide swaths that cover the Earth with a 2–3 day repeat frequency and contain only limited soil moisture information in regions of dense vegetation or mountainous topography."),
        S(NSIDC_SMAP, "NSIDC DAAC (NASA)", "agency",
          "The orbiting observatory measures surface soil conditions everywhere on Earth every two to three days, distinguishing between ground that is frozen or thawed."),
        S(NSIDC_SMAP, "NSIDC DAAC (NASA)", "agency",
          "Improve crop yield forecasts, plan irrigation, and improve targeting of humanitarian food assistance around the world."),
        S(NASA_SMAP, "NASA Science", "agency", "improve predictions of weather, climate, floods, and droughts"),
    ],
    pointers=[],
)

smap_radar = rec(
    id="smap-radar", acronym="SMAP radar", name="SMAP L-band radar",
    satellites=["smap-radar", "smap"],
    type="imaging radar, L-band",
    measures="Radar echoes from the ground (backscatter), which change with soil wetness and with freezing, sent and received through the same 6 m spinning dish as the radiometer.",
    spectrum=spec("radar", "L band, tunable from 1.215 to 1.300 GHz", [0], radar_band="L", fu="GHz"),
    ground_detail={"best": 3, "typical": 3, "unit": "km",
                   "text": "3 km after synthetic-aperture processing, over 70% of the swath; no high-resolution data in a 200–300 km strip under the satellite",
                   "src": [1, 2]},
    swath={"km": 1000, "text": "about 1,000 km", "src": [1]},
    revisit={"text": "global coverage every 2 to 3 days, shared with the radiometer (April to July 2015 only)", "scope": "one satellite", "src": [3, 4, 5]},
    infer="Whether ground was frozen or thawed, in finer detail than the radiometer, and, combined with it, sharper soil-moisture maps. It returned data only from April to July 2015, when it failed.",
    sources=[
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency",
          "land surface microwave emission at 1.41 GHz and radar backscatter at a frequency tunable from 1.215 to 1.300 GHz are directly related to surface soil moisture (in the top 5 cm of the soil column)"),
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency",
          "Obtain measurements of co- and cross-polarized surface backscatter cross-section consistent with a multi-look data product at 3-km resolution over 70% of the approximately 1000-km scanned instrument swath using synthetic aperture processing"),
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency", "Nadir gap in high-resolution radar data: 200–300 km"),
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency",
          "The L-band SAR and radiometer share a 6-m mesh deployable offset-fed reflector antenna that rotates at 13 to 14.6 rpm to provide high spatial resolution with a 1000 km measurement swath that enables global coverage every 2–3 days"),
        S(NSIDC_SMAP, "NSIDC DAAC (NASA)", "agency",
          "When the SMAP mission began operating in April 2015, the radar and radiometer were integrated as a single observation system"),
        S(NSIDC_SMAP, "NSIDC DAAC (NASA)", "agency",
          "However, in July 2015, the radar failed. Since then, measurements from the mission have solely come from the radiometer."),
        S(SMAP_HB, "NASA JPL (SMAP Handbook)", "agency",
          "Over regions above 45ºN, both AM and PM high-resolution radar data are available to meet the landscape freeze/thaw detection science requirement."),
    ],
    unverified=[{"field": "spectrum.centre_frequency", "why": "NASA's handbook gives a tunable band (1.215 to 1.300 GHz), not a single centre frequency"}],
    pointers=[],
)

ESA_MIRAS = "https://earth.esa.int/eogateway/instruments/miras"
ESA_MIRAS_D = "https://earth.esa.int/eogateway/instruments/miras/description"
ESA_SMOS = "https://earth.esa.int/eogateway/missions/smos"
ESA_SMOS_D = "https://earth.esa.int/eogateway/missions/smos/description"
miras = rec(
    id="miras", acronym="MIRAS", name="Microwave Imaging Radiometer using Aperture Synthesis",
    satellites=["smos"],
    type="microwave radiometer, L-band (interferometric)",
    measures="Microwave energy given off by the land and sea at 1.4 GHz, picked up by 69 small receivers spread along three arms and combined to act like one large antenna.",
    spectrum=spec("microwave", "L band, 1.4 GHz (21 cm wavelength)", [0], cf=1.4, fu="GHz", wl=21, wlu="cm"),
    ground_detail={"best": 35, "typical": None, "unit": "km", "text": "35 km at the centre of the field of view", "src": [3]},
    swath=None,
    revisit={"text": "designed to revisit within 1 to 3 days for soil moisture; the orbit repeats every 149 days, with an 18-day sub-cycle", "scope": "one satellite", "src": [4, 5]},
    infer="Soil moisture over land, the salt content (salinity) of the sea surface, and the thickness of thin sea ice. Its footprints are tens of kilometres across, so it maps regions, not single fields.",
    sources=[
        S(ESA_MIRAS, "ESA Earth Online", "agency",
          "The Microwave Imaging Radiometer using Aperture Synthesis (MIRAS) instrument is a passive microwave 2-D interferometric radiometer (L-Band, 1.4 GHz, 21 cm) onboard the SMOS satellite. It picks up faint microwave emissions from Earth's surface to map levels of soil moisture, sea surface salinity, sea ice thickness and others geophysical variable such as wind speed over ocean and freeze / thaw soil state."),
        S(ESA_MIRAS, "ESA Earth Online", "agency",
          "MIRAS consists of a central structure and three deployable arms. The 69 LICEF (Lightweight Cost-Effective Front-end) receivers are equally distributed over the three arms and the central structure."),
        S(ESA_MIRAS_D, "ESA Earth Online", "agency",
          "The overall antenna structure extends up to 8 metres. By taking advantage of the interferometric technique, the receivers combine to give a spatial resolution similar to that of a filled-aperture antenna with the same overall dimensions."),
        S(ESA_SMOS_D, "ESA Earth Online", "agency", "| Spatial resolution | 35 km at centre of field of view"),
        S(ESA_SMOS_D, "ESA Earth Online", "agency",
          "Soil moisture: Accuracy of 4% volumetric soil moisture; Spatial resolution 35-50 km; Revisit time 1-3 days"),
        S(ESA_SMOS, "ESA Earth Online", "agency", "| Repeat Cycle | 149 days, 18 days sub-cycle"),
        S(ESA_SMOS_D, "ESA Earth Online", "agency", "Sea ice thickness: Estimates up to a maximum value of 50 cm"),
        S(ESA_MIRAS_D, "ESA Earth Online", "agency",
          "A two-dimensional 'measurement image' is taken every 1.2 seconds. As the satellite moves along its orbital path each observed area is seen under various viewing angles."),
    ],
    unverified=[{"field": "swath", "why": "no ESA page that could be read gives the swath width in km"}],
    pointers=[],
)

AQ_BRO = "https://aquarius.oceansciences.org/docs/Aquarius_Mission_Brochure_508_Compliant.pdf"
AQ_SWG = "https://aquarius.oceansciences.org/docs/Aquarius_SAC-D_Science_Writers_Guide.pdf"
AQ_OV = "https://aquarius.oceansciences.org/cgi/overview.htm"
NASA_AQ = "https://science.nasa.gov/mission/aquarius/"
aquarius = rec(
    id="aquarius", acronym="Aquarius", name="Aquarius L-band radiometers and scatterometer",
    satellites=["aquarius-sac-d"],
    type="microwave radiometer, L-band, with a radar scatterometer",
    measures="Microwave energy given off by the sea surface at 1.413 GHz, which changes with how salty the water is, while a 1.26 GHz radar measured the roughness of the waves so it could be corrected for.",
    spectrum=spec("microwave", "radiometers at 1.413 GHz; scatterometer (radar) at 1.26 GHz", [0], cf=1.413, fu="GHz"),
    ground_detail={"best": "76 x 94", "typical": None, "unit": "km",
                   "text": "three beams of 76 x 94 km, 84 x 120 km and 96 x 156 km; salinity maps at 150 km", "src": [0, 3]},
    swath={"km": 390, "text": "390 km", "src": [0, 2]},
    revisit={"text": "complete global coverage every seven days", "scope": "one satellite", "src": [2]},
    infer="Monthly maps of sea-surface salinity, which show where rain, evaporation, river water and melting ice freshen or salt the ocean. Its 150 km resolution shows ocean-wide patterns, not coastal detail. It worked from 2011 to 2015.",
    sources=[
        S(AQ_BRO, "NASA Aquarius mission (brochure)", "agency",
          "Aquarius Sea surface salinity • Integrated 1.413 GHZ polarimetric radiometer • 1.26 GHz radar • 390 km swath 3 beams • 76 x 94 km • 84 x 120 km • 96 x 156 km"),
        S(AQ_BRO, "NASA Aquarius mission (brochure)", "agency",
          "Thus Aquarius has an additional instrument onboard, a radar scatterometer, to measure and correct for the effects caused by ocean waves."),
        S(AQ_SWG, "NASA Aquarius/SAC-D Science Writers' Guide", "agency",
          "The three Aquarius radiometers are aligned with an 8.2-foot(2.5-meter) diameter antenna reflector to generate three fixed beams at different angles relative to the ocean surface. The beams form three “footprints” on the ocean surface aligned across a 242mile (390-kilometer)-wide swath. This provides for complete global coverage every seven days"),
        S(AQ_OV, "NASA Aquarius mission site", "agency",
          "This NASA Earth System Science Pathfinder mission mapped global changes in ocean surface salinity with a resolution of 150 kilometers (93 miles), showing how salinity changes from month to month"),
        S(AQ_OV, "NASA Aquarius mission site", "agency",
          "Salinity variations are driven by precipitation, evaporation, runoff, and ice freezing and melting."),
        S(NASA_AQ, "NASA Science", "agency",
          "The joint U.S./Argentinian Aquarius/Satélite de Aplicaciones Científicas (SAC)-D mission was launched June 10, 2011, and ended on June 8, 2015, when an essential part of the power and attitude control system for the spacecraft stopped operating."),
    ],
    pointers=[],
)

INSTRUMENTS = [ssmis, ssmi, mwi, amsr2, amsr3, tanso3, smap_rad, smap_radar, miras, aquarius]

if os.path.exists(os.path.join(os.path.dirname(__file__), "build2.py")):
    sys.path.insert(0, os.path.dirname(__file__))
    import build2  # noqa
    INSTRUMENTS += build2.records(S, spec, rec)

OWNED = ["dmsp-f13", "dmsp-f14", "dmsp-f15", "dmsp-f16", "dmsp-f17", "dmsp-f18", "wsf-m1", "gcom-w", "gosat-gw",
         "amsr-e", "arctic-weather-satellite", "tropics-03", "tropics-05", "tropics-06", "tropics-07",
         "tropics-pathfinder", "cowvr", "prefire-1", "prefire-2", "smos", "smap", "smap-radar", "aquarius-sac-d"]

ids = {r["id"] for r in INSTRUMENTS}
BY_SAT = {
    "dmsp-f13": ["ssm-i", "ols"], "dmsp-f14": ["ssm-i", "ols"], "dmsp-f15": ["ssm-i", "ols"],
    "dmsp-f16": ["ssmis", "ols"], "dmsp-f17": ["ssmis", "ols"], "dmsp-f18": ["ssmis", "ols"],
    "wsf-m1": ["mwi-wsf"], "gcom-w": ["amsr2"], "gosat-gw": ["amsr3", "tanso-3"], "amsr-e": ["amsr-e"],
    "arctic-weather-satellite": ["mwr-aws"],
    "tropics-03": ["tropics-radiometer"], "tropics-05": ["tropics-radiometer"], "tropics-06": ["tropics-radiometer"],
    "tropics-07": ["tropics-radiometer"], "tropics-pathfinder": ["tropics-radiometer"],
    "cowvr": ["cowvr"], "prefire-1": ["tirs-prefire"], "prefire-2": ["tirs-prefire"], "smos": ["miras"],
    "smap": ["smap-radiometer", "smap-radar"], "smap-radar": ["smap-radar"], "aquarius-sac-d": ["aquarius"],
}
# keep only instruments that have a record in this part
BY_SAT = {s: [i for i in v if i in ids] for s, v in BY_SAT.items()}
BY_SAT = {s: v for s, v in BY_SAT.items() if v}

ALSO = {
    "dmsp-f14": ["SSM/T-2 microwave humidity sounder"],
    "dmsp-f15": ["SSM/T-2 microwave humidity sounder"],
    "dmsp-f16": ["space-weather sensors"], "dmsp-f17": ["space-weather sensors"], "dmsp-f18": ["space-weather sensors"],
    "wsf-m1": ["ECP energetic charged particle sensor (space weather)"],
    "aquarius-sac-d": ["MWR microwave radiometer (CONAE)", "NIRST infrared camera (CONAE)", "HSC high-sensitivity camera (CONAE)",
                       "DCS data collection system (CONAE)", "ROSA GPS radio-occultation sounder (ASI)", "CARMEN-1 (ICARE and SODAD) radiation and debris sensors (CNES)"],
}

CONTRA = []
NOTES = ""
if os.path.exists(os.path.join(os.path.dirname(__file__), "extra.py")):
    import extra  # noqa
    CONTRA = extra.CONTRA
    NOTES = extra.NOTES

out = {"batch": "MICROWAVE", "satellites_owned": OWNED, "instruments": INSTRUMENTS, "by_satellite": BY_SAT,
       "also_carries": ALSO, "inventory_contradictions": CONTRA, "notes": NOTES}
p = os.path.join(SCR, "parts", "MICROWAVE.json")
with open(p + ".tmp", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
os.replace(p + ".tmp", p)
print("wrote", p, len(INSTRUMENTS), "instruments")
