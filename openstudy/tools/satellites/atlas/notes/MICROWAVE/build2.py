"""Second set of MICROWAVE records (imported by build.py)."""


def records(S, spec, rec):
    ED_AMSRE = "https://www.earthdata.nasa.gov/data/instruments/amsr-e"
    STAR_AMSRE = "https://www.star.nesdis.noaa.gov/mirs/amsre.php"
    EORC_AQUA = "https://www.eorc.jaxa.jp/AMSR/satellite/aqua_en.html"
    NSIDC_AMSRE = "https://nsidc.org/data/amsre"
    amsre = rec(
        id="amsr-e", acronym="AMSR-E", name="Advanced Microwave Scanning Radiometer for EOS",
        satellites=["amsr-e", "aqua"],
        type="microwave radiometer (imager)",
        measures="Microwave energy given off by the sea, land, ice and atmosphere, at six frequencies from 6.9 to 89 GHz, collected by a 1.6 m spinning dish.",
        spectrum=spec("microwave", "12 channels at six frequencies from 6.925 to 89.0 GHz", [0, 1], bands=12, rng=[6.925, 89.0], unit="GHz"),
        ground_detail={"best": "3.5 x 5.9", "typical": None, "unit": "km",
                       "text": "3.5 x 5.9 km at 89.0 GHz to 43 x 75 km at 6.925 GHz", "src": [1]},
        swath={"km": 1450, "text": "1,450 km (data are kept across 1,620 km)", "src": [2]},
        revisit={"text": "every 1 to 2 days", "scope": "one satellite", "src": [3]},
        per_satellite=[{"satellites": ["amsr-e", "aqua"], "note": "Stopped on 4 October 2011; the Aqua satellite kept operating.", "src": [4]}],
        infer="Sea surface temperature through cloud, sea-ice concentration, snow, soil moisture, rain, water vapour and ocean wind speed, from 2002 to 2011. With AMSR2 it forms a long polar record that cloud and winter darkness do not interrupt. Footprints range from a few kilometres to tens of kilometres.",
        sources=[
            S(ED_AMSRE, "NASA Earthdata", "agency",
              "The Advanced Microwave Scanning Radiometer for EOS (AMSR-E) is a 12-channel, six-frequency passive-microwave radiometer aboard NASA’s Aqua satellite designed to study Earth’s water cycle and precipitation rate, cloud water, water vapor, sea surface winds, sea surface temperature, ice, snow, and soil moisture."),
            S(STAR_AMSRE, "NOAA NESDIS STAR (MiRS), table from the NASA Aqua project", "agency",
              "| Center Frequency (GHz) | 6.925 | 10.65 | 18.7 | 23.8 | 36.5 | 89.0 A | 89.0 B ... | IFOV (km) | 43×75 | 29×51 | 16×27 | 18×32 | 8.2×14.4 | 3.7×6.5 | 3.5×5.9 ... | Swath Width (km) | Approximately 1450"),
            S(EORC_AQUA, "JAXA EORC", "agency",
              "| Swath width | Nominal 1450km, effective 1620km The performance guarantee range is ±61° scanning angle (1450km). The product contains data for a scanning angle of ±75° (1620km)."),
            S(ED_AMSRE, "NASA Earthdata", "agency",
              "Spatial 5.4 km at 89.0 GHz to 74 × 43 km at 6.9 GHz Spectral 6 bands: 6.9 to 89 GHz with 0.3 to 1.1 K radiometric sensitivity Temporal 1-2 days"),
            S(STAR_AMSRE, "NOAA NESDIS STAR (MiRS)", "agency",
              "The Aqua satellite is still operating, but AMSR-E failed on 4 October 2011."),
            S(STAR_AMSRE, "NOAA NESDIS STAR (MiRS)", "agency",
              "Major modifications include scaling down the antenna size (from 2.0m to 1.6m) due to the limitation of the fairing size, employing a deployable antenna system, and removing the 50GHz channels."),
            S(NSIDC_AMSRE, "NSIDC DAAC (NASA)", "agency",
              "Types of data include daily, weekly, and monthly Level-1A, Level-2A, Level-2B, and Level-3 data products spanning June 2002 through early October 2011."),
            S(NSIDC_AMSRE, "NSIDC DAAC (NASA)", "agency",
              "AMSR-E flew onboard NASA's Aqua satellite, which launched on May 2, 2002, and ceased operations on December 4, 2011."),
            S(NSIDC_AMSRE, "NSIDC DAAC (NASA)", "agency",
              "All AMSR sensors were designed to operate in all kinds of weather, in daylight and nighttime conditions. As a result, the AMSR-related data collections at the NSIDC DAAC provide a continual data record of polar observations, uninterrupted by clouds or months of polar darkness, from 2002 to present."),
        ],
        disagreements=[
            {"field": "ground_detail", "values": [{"text": "3.5 x 5.9 km at 89.0 GHz", "src": [1]}, {"text": "5.4 km at 89.0 GHz", "src": [3]}],
             "show": "3.5 x 5.9 km at 89.0 GHz",
             "why": "NOAA STAR reproduces the NASA Aqua project's channel table, which gives each channel's footprint along and across track; NASA Earthdata gives one rounded figure."},
            {"field": "per_satellite", "values": [{"text": "failed on 4 October 2011", "src": [4]}, {"text": "ceased operations on December 4, 2011", "src": [7]}],
             "show": "4 October 2011",
             "why": "NOAA STAR, JAXA and NSIDC's own data range (to early October 2011) agree on October 2011; the December date on the NSIDC page is given for Aqua, which in fact kept operating."},
        ],
        pointers=["https://space.oscar.wmo.int/instruments/view/amsr_e"],
    )

    B = "https://www.esa.int/Applications/Observing_the_Earth/Meteorological_missions/Arctic_Weather_Satellite"
    mwr = rec(
        id="mwr-aws", acronym="MWR", name="Microwave Radiometer (Arctic Weather Satellite)",
        satellites=["arctic-weather-satellite"],
        type="microwave sounder",
        measures="Microwave energy from the atmosphere in 19 channels from 50 to 325 GHz, from which temperature and humidity at different heights are worked out.",
        spectrum=spec("microwave", "19 channels from 50 to 325 GHz", [0, 1], bands=19, rng=[50, 325], unit="GHz"),
        ground_detail={"best": 10, "typical": None, "unit": "km",
                       "text": "10 km or less for the humidity channels; 20 km or less at 89 GHz; 40 km or less for the temperature channels",
                       "src": [2]},
        swath=None, revisit=None,
        infer="Temperature and humidity at different heights, in all weather, for weather forecasts around the globe and especially over the Arctic. Its 325 GHz channels add information on ice in clouds. It is a single demonstrator; a planned constellation of such satellites would give many more passes each day.",
        sources=[
            S(B + "/The_instrument", "ESA", "agency",
              "The Arctic Weather satellite carries a cross-track scanning microwave radiometer, consisting of a rotating antenna focusing the incoming radiation onto four feedhorns (one for each group of channels) and four receivers, covering the frequency range 50–325 GHz."),
            S(B + "/The_instrument", "ESA", "agency",
              "The instrument has 19 channels and the key performances are shown in the table below."),
            S(B + "/The_instrument", "ESA", "agency",
              "| Channel | Frequency (GHz) | Bandwidth (MHz) | Noise Equivalent Delta Temperature (K) | Footprint (km) | Utilisation | 11 | 50.3 | 180 | <0.6 | ≤ 40 | Temperature sounding ... | 21 | 89 | 4000 | <0.3 | ≤ 20 | Window and Cloud detection | 31 | 165.5 | 2800 | <0.6 | ≤ 10 | Window/humidity sounding ... | 44 | 325.15±6.6 | 2800 | <1 | ≤ 10 | Humidity sounding/cloud detection"),
            S(B + "/Introducing_the_Arctic_Weather_Satellite", "ESA", "agency",
              "The satellite, which weighs just 125 kg, carries a 19-channel cross-track scanning microwave radiometer that yields high-resolution vertical profiles of atmospheric temperature and humidity in all weather conditions – not just over the Arctic, but around the world."),
            S(B + "/ESA_s_Arctic_Weather_Satellite_hailed_as_excellent", "ESA", "agency",
              "Its microwave radiometer includes a groundbreaking 325 GHz sounding channel, a frequency never before used for operational weather prediction. The images above indicate the added value of this channel. Assessments also confirm its potential for new cloud-ice measurements"),
            S(B + "/Arctic_Weather_Satellite_s_first_images_capture_Storm_Boris", "ESA", "agency",
              "As a demonstrator, the Arctic Weather Satellite is just a single satellite in polar orbit and covers the Arctic in a similar way to MetOp. However, the potential future constellation would dramatically increase the number of daily observations"),
        ],
        unverified=[{"field": "swath", "why": "no ESA or EUMETSAT page that could be read gives the swath width"},
                    {"field": "revisit", "why": "ESA pages give no figure for how often the single satellite covers a place"}],
        pointers=["https://space.oscar.wmo.int/instruments/view/mwr_aws"],
    )

    SPORT = "https://weather.ndc.nasa.gov/tropics/"
    MITLL = "https://www.ll.mit.edu/r-d/projects/tropics"
    MITLL2 = "https://tropics.ll.mit.edu/"
    BLOG = "https://www.nasa.gov/blogs/smallsatellites/2025/11/25/nasas-tropics-completes-storm-studying-mission/"
    tropics = rec(
        id="tropics-radiometer", acronym="TROPICS radiometer", name="TROPICS microwave radiometer",
        satellites=["tropics-03", "tropics-05", "tropics-06", "tropics-07", "tropics-pathfinder"],
        type="microwave sounder (miniature, on CubeSats)",
        measures="Microwave energy from the atmosphere in 12 channels from 90 to 205 GHz, giving temperature, humidity, rain and cloud ice inside storms.",
        spectrum=spec("microwave", "12 channels from 90 to 205 GHz: seven near 118.75 GHz for temperature, 3 near 183 GHz for water vapour, a single channel near 90 GHz for rain and one at 205 GHz for cloud ice",
                      [2, 3], bands=12, rng=[90, 205], unit="GHz"),
        ground_detail={"best": 17, "typical": 27, "unit": "km",
                       "text": "around 17 km for moisture and rain and 27 km for temperature, directly below the satellite", "src": [0]},
        swath={"km": 2000, "text": "about 2,000 km", "src": [0]},
        revisit={"text": "a median of 60 minutes over the tropics, with four satellites", "scope": "constellation", "src": [1, 0]},
        per_satellite=[{"satellites": ["tropics-03", "tropics-05"], "note": "The last two satellites in service; they returned their final data on 12 November 2025.", "src": [4]}],
        infer="How the temperature, moisture and rain inside tropical storms change from hour to hour, which helps forecast how fast storms strengthen. Forecasters at the US National Hurricane Center and the Joint Typhoon Warning Center used the data. Its footprints of about 17 to 27 km show a storm's structure, not small-scale detail.",
        sources=[
            S(SPORT, "NASA SPoRT (Marshall Space Flight Center)", "agency",
              "TROPICS is comprised of four 3U cubesats, each hosting a 12-channel passive microwave radiometer. TROPICS provides imagery near 91 and 205 GHz, temperature soundings near 118 GHz, and moisture soundings near 183 GHz. Spatial resolution at nadir is around 27 km for temperature and 17 km for moisture and precipitation, with a swath width of approximately 2000 km."),
            S(SPORT, "NASA SPoRT (Marshall Space Flight Center)", "agency",
              "with spatial resolution comparable to current operational passive microwave sounders but with unprecedented temporal resolution (median revisit time of 60 minutes)"),
            S(MITLL, "MIT Lincoln Laboratory (TROPICS mission team)", "agency",
              "The TROPICS instrument measures these emissions at different heights throughout the atmosphere, corresponding to 12 RF channels between 90 gigahertz and 205 gigahertz."),
            S(MITLL2, "MIT Lincoln Laboratory (TROPICS mission team)", "agency",
              "Each CubeSat will host a high-performance radiometer scanning across the satellite track at 30 RPM to provide temperature profiles using seven channels near the 118.75 GHz oxygen absorption line, water vapor profiles using 3 channels near the 183 GHz water vapor absorption line, imagery in a single channel near 90 GHz for precipitation measurements, and a single channel at 205 GHz for cloud ice measurements."),
            S(BLOG, "NASA", "agency",
              "November 25, 2025 ... A NASA mission that studied the interior of hurricanes collected its final data on Nov. 12, as the last two CubeSats in its fleet were powered down prior to re-entering Earth’s atmosphere."),
            S(BLOG, "NASA", "agency",
              "While other satellites could make similar observations of a storm every six to 12 hours, the four CubeSats of the TROPICS mission together collected data about once an hour, providing more insights into the evolution of tropical cyclones and helping to improve forecasts."),
            S(BLOG, "NASA", "agency",
              "The data collected by TROPICS were used by forecasters at the National Hurricane Center and the Joint Typhoon Warning Center to improve their forecasts."),
        ],
        disagreements=[],
        pointers=[],
    )

    PODAAC = "https://podaac.jpl.nasa.gov/COWVR-TEMPEST"
    RSS_C = "https://www.remss.com/missions/cowvr/"
    RSS_PUB = "Remote Sensing Systems (NASA-funded data producer)"
    cowvr = rec(
        id="cowvr", acronym="COWVR", name="Compact Ocean Wind Vector Radiometer",
        satellites=["cowvr"],
        type="microwave radiometer (polarimetric, on the space station)",
        measures="Microwave energy given off by the sea surface and atmosphere at three frequencies (18.7, 23.8 and 33.9 GHz), each in six polarisations, which reveals wind direction as well as speed.",
        spectrum=spec("microwave", "18 channels: 18.7, 23.8 and 33.9 GHz, six polarisations each", [0], bands=18, rng=[18.7, 33.9], unit="GHz"),
        ground_detail={"best": 13, "typical": 30, "unit": "km", "text": "13 to 30 km; wind products at 30 km", "src": [1]},
        swath=None, revisit=None,
        infer="Ocean wind speed and direction, water vapour, cloud water and rain over the sea. Because the space station's orbit drifts through the hours of the day, it shows how these change from morning to night. Its forward and backward looks at the same patch of sea are what give the wind direction.",
        sources=[
            S(PODAAC, "NASA PO.DAAC", "agency",
              "COWVR performs conical imaging at three frequencies (18.7, 23.8, and 33.9 GHz) with six full polarizations for each frequency, providing a total of eighteen channels."),
            S(PODAAC, "NASA PO.DAAC", "agency",
              "| Wind vector (speed and direction) | 30 km ... | Brightness temperature | 13-30 km"),
            S(RSS_C, RSS_PUB, "agency",
              "COWVR’s unique feature is that it also provides wind direction by virtue of its 2-look design (ocean areas are viewed from both the forward and aft directions) and its fully polarimetric channel set."),
            S(RSS_C, RSS_PUB, "agency",
              "The ISS orbit is not sun-synchronous, but rather precesses throughout local solar time, similar to TMI and GMI. The COWVR retrievals of wind speed, water vapor, cloud water, and rain rate are very similar to those we post for AMSR-2 and GMI."),
            S(RSS_C, RSS_PUB, "agency",
              "AMSR-2 and GMI do have wider swathes and thereby provide more extensive coverage. However, COWVR's inclined orbit gives measurements over the diurnal cycle"),
            S(RSS_C, RSS_PUB, "agency",
              "Designed and built at NASA’s Jet Propulsion Laboratory (JPL) in Southern California, COWVR launched on December 21, 2021 to the International Space Station (ISS), and started recording data on January 8, 2022."),
        ],
        unverified=[{"field": "swath", "why": "no NASA or JPL page that could be read gives the swath width"},
                    {"field": "revisit", "why": "no agency page gives a revisit figure; the space station's orbit drifts through local time"}],
        pointers=["https://space.oscar.wmo.int/instruments/view/cowvr"],
    )

    ED_P = "https://www.earthdata.nasa.gov/data/platforms/space-based-platforms/prefire"
    SSEC = "https://prefire.ssec.wisc.edu/instrument/"
    NASA_P1 = "https://www.nasa.gov/missions/prefire/nasa-mission-gets-its-first-snapshot-of-polar-heat-emissions/"
    NASA_P2 = "https://www.nasa.gov/blogs/smallsatellites/2025/08/15/nasas-prefire-cubesat-mission-extended/"
    tirs = rec(
        id="tirs-prefire", acronym="TIRS", name="Thermal InfraRed Spectrometer (PREFIRE)",
        satellites=["prefire-1", "prefire-2"],
        type="thermal and far-infrared spectrometer",
        measures="Heat given off by the Earth's surface and atmosphere, split into 64 channels, including far-infrared wavelengths beyond 15 µm that had never been measured systematically.",
        spectrum=spec("infrared", "64 channels from 5 to 54 µm, spaced about 0.84 µm apart", [0], bands=64, rng=[5, 54], unit="µm"),
        ground_detail={"best": 11.8, "typical": 11.8, "unit": "km", "text": "11.8 km across track at launch, in 8 separate pixels", "src": [0]},
        swath=None,
        revisit={"text": "the two satellites pass over the same spots in the Arctic and Antarctic within hours of each other", "scope": "constellation", "src": [4]},
        per_satellite=[{"satellites": ["prefire-1", "prefire-2"], "note": "NASA extended the mission to operate through at least September 2026.", "src": [6]}],
        infer="How much heat the Arctic and Antarctic lose to space at far-infrared wavelengths, and how water vapour and clouds hold it back. This helps explain sea-ice loss, ice-sheet melt and the warming of the Arctic. Its pixels are about 12 km across with gaps between them, so it samples an area rather than mapping it fully.",
        sources=[
            S(ED_P, "NASA Earthdata (ASDC)", "agency",
              "There are two TIRS-PREFIRE instruments, one on each CubeSat, with the following specifications: ... 64 channels x 8 pixels ... Spectral sampling | approximately 0.84 μm, from 5-54 μm ... Spatial coverage | 8 separated pixels, 11.8 km (at launch) cross-track surface footprint, multiple surface footprint overlaps along-track"),
            S(ED_P, "NASA Earthdata (ASDC)", "agency",
              "TIRS-PREFIRE is a grating spectrometer with a slit projection on the ground that is aligned cross-track to the satellite motion - a so-called \"push broom\" configuration."),
            S(ED_P, "NASA Earthdata (ASDC)", "agency",
              "Nearly 60% of Arctic emission occurs at wavelengths > 15 μm, far infrared (FIR), that have never been systematically measured."),
            S(SSEC, "University of Wisconsin-Madison SSEC (PREFIRE mission team)", "agency",
              "| Thermopile array | 64 channels x 8 pixels | Spectral sampling | approximately 0.84 µm, from 3-54 µm | Spatial coverage | 8 separated pixels, 11.8 km cross-track surface footprint (at launch), multiple surface footprint overlaps along-track"),
            S(NASA_P1, "NASA", "agency",
              "The two PREFIRE CubeSats are in asynchronous, near-polar orbits, which means they pass over the same spots in the Arctic and Antarctic within hours of each other, collecting the same kind of data."),
            S(NASA_P1, "NASA", "agency",
              "This includes how atmospheric water vapor and clouds influence the amount of heat that escapes Earth."),
            S(NASA_P2, "NASA", "agency",
              "The twin cube satellites will operate through at least September 2026, expanding focus from the poles to the whole planet to improve modelling and weather forecasts."),
            S("https://science.nasa.gov/mission/prefire/", "NASA Science", "agency",
              "A mission designed for a pair of tiny satellites to measure a little-studied portion of the radiant energy emitted by Earth, for clues about sea ice loss, ice-sheet melting, and a warming Arctic"),
        ],
        disagreements=[{"field": "spectrum", "values": [{"text": "5 to 54 µm", "src": [0]}, {"text": "3 to 54 µm", "src": [3]}],
                        "show": "5 to 54 µm",
                        "why": "NASA's Earthdata page, which documents the released data, gives 5 to 54 µm; the science team's instrument page gives 3 to 54 µm."}],
        unverified=[{"field": "swath", "why": "the ASDC user guide that gives the swath could not be found and read; NASA pages give only the 11.8 km cross-track footprint of 8 separate pixels"}],
        pointers=[],
    )

    NCEI = "https://www.ncei.noaa.gov/products/dmsp-operational-linescan-system"
    NCEI2 = "https://www.ncei.noaa.gov/products/defense-meteorological-satellite-program"
    ols = rec(
        id="ols", acronym="OLS", name="Operational Linescan System",
        satellites=["dmsp-f13", "dmsp-f14", "dmsp-f15", "dmsp-f16", "dmsp-f17", "dmsp-f18"],
        type="visible and infrared imager, with a low-light night sensor",
        measures="Sunlight and moonlight reflected by clouds and the ground, faint light at night from cities, fires and aurora, and heat given off by the surface and clouds.",
        spectrum=spec("optical and infrared", "a visible telescope (0.40–1.10 µm), a thermal infrared telescope (10.0–13.4 µm) and a low-light photomultiplier (0.47–0.95 µm) used at night",
                      [2, 5], rng=[0.40, 13.4], unit="µm"),
        ground_detail={"best": 0.55, "typical": 2.7, "unit": "km", "text": "0.55 km in fine mode; 2.7 km in smooth (global) mode", "src": [1]},
        swath={"km": 3000, "text": "3,000 km", "src": [0, 7]},
        revisit={"text": "global coverage twice per day", "scope": "one satellite", "src": [7]},
        infer="Cloud cover and cloud-top temperature for military weather analysis, by day and by night. At night its low-light sensor recorded city lights, fires, gas flares and the aurora, and its nighttime-lights record has been used to map built-up land and estimate economic activity.",
        sources=[
            S(NCEI, "NOAA NCEI", "agency",
              "The visible and infrared (OLS) sensors collect images globally across a 3000 km swath, twice per day."),
            S(NCEI, "NOAA NCEI", "agency",
              "A telescope pixel is 0.55 km at high resolution (fine mode) and 2.7 km at low resolution(smooth mode)."),
            S(NCEI, "NOAA NCEI", "agency",
              "The OLS instrument consists of two telescopes and a photomultiplier tube (PMT). The visible telescope is sensitive to radiation from 0.40 - 1.10 um (0.58 - 0.91 um FWHM) and 10-3 - 10-5 Watts per cm2 per steradian. The infrared telescope is sensitive to radiation from 10.0 - 13.4 um (10.3 - 12.9 um FWHM) and 190 to 310 Kelvins. The PMT is sensitive to radiation from 0.47 - 0.95 um (0.51 - 0.86 um FWHM) at 10-5 - 10-9 Watts per cm2 per steradian."),
            S(NCEI, "NOAA NCEI", "agency",
              "OLS imagery is the primary input to the Air Force Weather Agency’s (AFWA) cloud analysis program. In addition, nighttime imagery records the aurora [Snyder et al., 1973], city lights [Akasofu et al., 1975], manmade and natural fires [Cahoon et al., 1993], and natural gas flaring [Croft, 1975]"),
            S(NCEI, "NOAA NCEI", "agency",
              "While the derived nighttime lights products have migrated, NOAA continues to hold the historic archives of the underlying DMSP Operational Linescan System (OLS) data (09/1992-06/2025)."),
            S(NCEI, "NOAA NCEI", "agency",
              "Telescope pixel values are replaced by Photo Multiplier Tube (PMT) values at night."),
            S(NCEI, "NOAA NCEI", "agency",
              "As of Fall 2019, the Nighttime Lights datasets and derived socioeconomic products (including Annual Global Nighttime Lights, Impervious Surfaces, and Economic Estimates) have transitioned to the academic sector and are no longer hosted by NCEI."),
            S(NCEI2, "NOAA NCEI", "agency",
              "The visible and infrared Operational Linescan System (OLS) sensors collect images across a 3000km swath, providing global coverage twice per day."),
        ],
        pointers=["https://space.oscar.wmo.int/instruments/view/ols"],
    )
    return [amsre, mwr, tropics, cowvr, tirs, ols]
