"""Inventory contradictions and notes for batch MICROWAVE (imported by build.py)."""

BLOG = "https://www.nasa.gov/blogs/smallsatellites/2025/11/25/nasas-tropics-completes-storm-studying-mission/"
BLOG_Q = ("November 25, 2025 ... A NASA mission that studied the interior of hurricanes collected its final data on "
          "Nov. 12, as the last two CubeSats in its fleet were powered down prior to re-entering Earth’s atmosphere.")
SPORT = "https://weather.ndc.nasa.gov/tropics/"
SPORT_Q = ("TROPICS is comprised of four 3U cubesats, each hosting a 12-channel passive microwave radiometer. TROPICS "
           "provides imagery near 91 and 205 GHz, temperature soundings near 118 GHz, and moisture soundings near 183 GHz. "
           "Spatial resolution at nadir is around 27 km for temperature and 17 km for moisture and precipitation, with a "
           "swath width of approximately 2000 km.")
ED_P = "https://www.earthdata.nasa.gov/data/platforms/space-based-platforms/prefire"
ED_P_Q = ("There are two TIRS-PREFIRE instruments, one on each CubeSat, with the following specifications: ... 64 channels x 8 "
          "pixels ... Spectral sampling | approximately 0.84 μm, from 5-54 μm ... Spatial coverage | 8 separated pixels, "
          "11.8 km (at launch) cross-track surface footprint, multiple surface footprint overlaps along-track")

CONTRA = [
    {"satellite": "aquarius-sac-d", "field": "stopped", "inventory_says": "2015-06-07",
     "source_says": "the mission ended on June 8, 2015",
     "url": "https://science.nasa.gov/mission/aquarius/",
     "quote": "The joint U.S./Argentinian Aquarius/Satélite de Aplicaciones Científicas (SAC)-D mission was launched June 10, 2011, and ended on June 8, 2015, when an essential part of the power and attitude control system for the spacecraft stopped operating."},
    {"satellite": "tropics-03", "field": "stopped", "inventory_says": "2025-11-11",
     "source_says": "the last two satellites in service (TROPICS-03 and TROPICS-05) returned their final data on 12 November 2025",
     "url": BLOG, "quote": BLOG_Q},
    {"satellite": "tropics-05", "field": "stopped", "inventory_says": "2025-11-05",
     "source_says": "the last two satellites in service (TROPICS-03 and TROPICS-05) returned their final data on 12 November 2025",
     "url": BLOG, "quote": BLOG_Q},
    {"satellite": "tropics-03", "field": "sensors[0].resolution_m and note (same on tropics-05, -06, -07 and tropics-pathfinder)",
     "inventory_says": "25000; ~25 km for moisture, ~40 km for temperature (CEOS)",
     "source_says": "around 17 km for moisture and precipitation and 27 km for temperature, at nadir",
     "url": SPORT, "quote": SPORT_Q},
    {"satellite": "tropics-03", "field": "sensors[0].bands_or_frequency (same on tropics-05, -06, -07 and tropics-pathfinder)",
     "inventory_says": "90-206 GHz",
     "source_says": "12 channels between 90 and 205 GHz",
     "url": "https://www.ll.mit.edu/r-d/projects/tropics",
     "quote": "The TROPICS instrument measures these emissions at different heights throughout the atmosphere, corresponding to 12 RF channels between 90 gigahertz and 205 gigahertz."},
    {"satellite": "prefire-1", "field": "sensors[0].bands_or_frequency (same on prefire-2)",
     "inventory_says": "4-53 um, 0.86 um sampling (more than 50 spectral bands)",
     "source_says": "64 channels, approximately 0.84 µm spectral sampling, from 5 to 54 µm",
     "url": ED_P, "quote": ED_P_Q},
    {"satellite": "gosat-gw", "field": "sensors[1].resolution_m (TANSO-3)",
     "inventory_says": "10,000 (wide mode) / 1,000-3,000 (focus mode)",
     "source_says": "10 km in wide mode, 3 km in focus mode",
     "url": "https://www.eorc.jaxa.jp/AMSR/satellite/gosat-gw_en.html",
     "quote": "The wide-area mode enables areal observations with a resolution of 10 km over a swath of more than 911 km, while the precise mode enables detailed observations with a resolution of 3 km over a swath of more than 90 km."},
    {"satellite": "smos", "field": "sensors[0].resolution_m",
     "inventory_says": "50 km basic (OSCAR)",
     "source_says": "35 km at the centre of the field of view",
     "url": "https://earth.esa.int/eogateway/missions/smos/description",
     "quote": "| Spatial resolution | 35 km at centre of field of view"},
    {"satellite": "cowvr", "field": "sensors[0].resolution_m",
     "inventory_says": "12-24 km (OSCAR)",
     "source_says": "13 to 30 km for brightness temperatures; 30 km for wind vectors",
     "url": "https://podaac.jpl.nasa.gov/COWVR-TEMPEST",
     "quote": "| Wind vector (speed and direction) | 30 km ... | Brightness temperature | 13-30 km"},
    {"satellite": "amsr-e", "field": "sensors[0].note (footprints)",
     "inventory_says": "footprints from 4x6 km at 89 GHz to 43x75 km at 6.9 GHz (OSCAR)",
     "source_says": "3.5 x 5.9 km and 3.7 x 6.5 km at 89.0 GHz (B and A horns) to 43 x 75 km at 6.925 GHz",
     "url": "https://www.star.nesdis.noaa.gov/mirs/amsre.php",
     "quote": "| Center Frequency (GHz) | 6.925 | 10.65 | 18.7 | 23.8 | 36.5 | 89.0 A | 89.0 B ... | IFOV (km) | 43×75 | 29×51 | 16×27 | 18×32 | 8.2×14.4 | 3.7×6.5 | 3.5×5.9 ... | Swath Width (km) | Approximately 1450"},
    {"satellite": "dmsp-f13", "field": "sensors[OLS].resolution_m (same on dmsp-f14 to dmsp-f18)",
     "inventory_says": "560",
     "source_says": "0.55 km in fine mode, 2.7 km in smooth mode",
     "url": "https://www.ncei.noaa.gov/products/dmsp-operational-linescan-system",
     "quote": "A telescope pixel is 0.55 km at high resolution (fine mode) and 2.7 km at low resolution(smooth mode)."},
]

NOTES = (
    "STATUS TO CHECK: (1) DMSP F16/F17/F18 are 'operating' in the inventory, but NASA GPM (30 July 2025) and NASA Earthdata "
    "(5 Aug 2025) say DoD would share SSMIS data only until the sensor fails or the DMSP programme formally ends, planned for "
    "September 2026; today is 2026-10-10 and I found no agency page confirming whether it ended (web search budget ran out). "
    "NOAA NCEI says its OLS archive covers 09/1992-06/2025. (2) PREFIRE-1/-2: NASA extended operations 'through at least "
    "September 2026'; no later status page read. (3) SMOS: ESA eoGateway still says extension 'until the end of 2025' "
    "(page not updated; ESA stories continue into 2026). (4) COWVR: inventory stop date 2025-07-27 not confirmed by any page "
    "I read; PO.DAAC still says 'potentially extended five years as of 2025'. (5) TROPICS Pathfinder: no agency page read gives "
    "its dates; record lists it because the inventory does. "
    "SOURCE ERRORS FOUND: NSIDC's SMMR/SSM/I/SSMIS sensor summary PDF lists DMSP F15 as carrying SSMIS (1500 km swath); "
    "NOAA CLASS and RSS both say F15 carried SSM/I. NSIDC's AMSR-E collection page says Aqua 'launched on May 2, 2002, and "
    "ceased operations on December 4, 2011' (Aqua launched 4 May 2002 and kept operating; AMSR-E failed 4 Oct 2011); "
    "recorded as a disagreement. RSS's SSM/I page still lists F15 as 'present'. "
    "ALSO_CARRIES: NOAA CLASS lists SSM/T-1 data for F13, F14 and F15 and SSM/T-2 for F14 and F15; the inventory has no "
    "SSM/T-1 for these. The inventory's OSCAR note 'DMSP data other than SSMIS are only available to DoD users' conflicts "
    "with NOAA NCEI, which archived OLS data 1992-2025 and released nighttime-lights products. "
    "OLS swath: NCEI gives 3000 km (rounded); inventory 2960 km (OSCAR) - not listed as a contradiction. "
    "SMAP radar: inventory says 1.26 GHz; NASA's SMAP Handbook gives a tunable band 1.215-1.300 GHz (consistent, no single "
    "centre stated). AMSR3 channel count (inventory 21 channels / 12 frequencies) is not stated on any JAXA page read; the "
    "JAXA table lists 21 channels if counted (11 frequencies, 89 GHz A/B). "
    "RSS (Remote Sensing Systems) pages are marked kind 'agency' as the brief lists them as NASA/NOAA-hosted data-producer "
    "pages; the aquarius.oceansciences.org site is NASA's Aquarius mission site. weather.ndc.nasa.gov is NASA SPoRT (MSFC). "
    "Space Force pages (spaceforce.mil, ssc.spaceforce.mil) return 403 to curl and to WebFetch, so MWI rests on RSS plus a "
    "Space Force briefing PDF (GSAW 2022). The WebSearch budget ran out mid-batch; swaths for MWI, MIRAS, AWS MWR, COWVR and "
    "PREFIRE TIRS may be findable with more searching (inventory values 1870 km AWS, 890 km COWVR, 264 km PREFIRE, 1000 km SMOS)."
)
