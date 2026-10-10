FINAL = "https://assets.science.nasa.gov/content/dam/science/missions/calipso/CALIPSO-Final-Report-NASA_TP%E2%80%932026000771.pdf"

CONTRA = [
    {"satellite": "calipso", "field": "stopped",
     "inventory_says": "2023-06-30",
     "source_says": "the backup laser that made the lidar measurements was switched off on 21 June 2023, and payload operations ended on 1 July 2023",
     "url": FINAL,
     "quote": "The backup laser continued to produce valuable measurements until the end of the science phase when it was deactivated on 21 June 2023. ... The payload operations ended on 1 July 2023 and all systems were powered off."},
    {"satellite": "calipso", "field": "swath_km (and the CALIOP sensor's swath_km)",
     "inventory_says": "0.07 (the lidar spot size entered as a swath)",
     "source_says": "the lidar has a zero-width swath: it records a single line",
     "url": FINAL,
     "quote": "active sensors such as CALIPSO and CloudSat have a zero-width swath."},
    {"satellite": "aeolus", "field": "stopped",
     "inventory_says": "2023-07-05",
     "source_says": "retired on 30 April 2023; re-entered the atmosphere on 28 July 2023",
     "url": "https://earth.esa.int/eogateway/missions/aeolus",
     "quote": "Aeolus, was launched into space on 22 August 2018 and was retired on 30 April 2023. ... It re-entered Earth’s atmosphere successfully on 28 July at around 19:00 UTC above Antarctica. ... data acquired during the End of Life phase before Aeolus' re-entry in July 2023."},
    {"satellite": "aeolus", "field": "swath_km and sensors[0].notes (15 m ground footprint)",
     "inventory_says": "0.015 km; '15 m ground footprint' (from OSCAR)",
     "source_says": "the laser footprint is around 8 m on the ground, along one slanted line (not a swath)",
     "url": "https://arxiv.org/pdf/2310.08616",
     "quote": "Thus, the footprint of the laser beam is around 8 m on the Earth’s surface from a satellite altitude of 320 km and an off-nadir angle of 37.7°, resulting in a range of 414 km."},
    {"satellite": "icesat", "field": "swath_km (and the GLAS sensor's swath_km)",
     "inventory_says": "0.07 (the spot size entered as a swath)",
     "source_says": "spots 70 m across spaced at 170 m intervals along one line; a line of spots, not a strip",
     "url": "https://icesat.gsfc.nasa.gov/icesat/glas.php",
     "quote": "Laser pulses at 40 times per second will illuminate spots (footprints) 70 meters in diameter, spaced at 170-meter intervals along Earth's surface."},
    {"satellite": "earthcare", "field": "sensors[ATLID].resolution_m",
     "inventory_says": "300 (CEOS, marked TBC)",
     "source_says": "ESA's key-parameter table: along-track sampling interval 285 m (2 shots accumulated on board); receiver footprint 30 m or less",
     "url": "https://earth.esa.int/eogateway/instruments/atlid",
     "quote": "Operating Wavelength | 354.8 nm ... Receiver Footprint Diameter | ≤ 30 m ... Along Track Sampling Interval | 285 m (2 shots accumulated onboard)"},
]

NOTES = (
    "Web search budget ran out part-way (shared 200-call limit); the remaining facts came from agency URLs already known or linked from pages read. "
    "CALIPSO end date: three NASA sources differ. Final report: laser off 21 June 2023, payload off 1 July 2023, platform passivated 15 December 2023; "
    "NASA Science mission page and Earthdata: science operations concluded 1 August 2023. Inventory 2023-06-30 matches none; 21 June 2023 is the last lidar science data. "
    "CALIOP spot spacing: inventory resolution_m 335 follows the final report; NASA Earthdata and the data products use 333 m (page shows 333 m). "
    "ICESat: inventory launch 2003-01-13 is UTC; NSIDC and CEOS give 12 January 2003 (US local time) - not a real conflict. Inventory's 33-day sub-cycle not confirmed by a primary source (8-day and 91-day phases are). "
    "ICESat-2: inventory altitude ~480 km; NASA specs page and NSIDC say ~500 km (nominal). Inventory sensors give no wavelength: ATLAS is 532 nm. "
    "GEDI: inventory sensors give no wavelength: 1064 nm. LP DAAC lists data 2019-04-04 to 2023-03-16 and 2024-04-26 onward (released to 2025-07-10 so far). "
    "CEOS lists the GEDI instrument as 'No longer operational' though its mission entry says 'Operational (extended)', EOL Jan 2031. "
    "CEOS ATLAS entry ('6 spots 15 m in diameter separated by 1.5 cm along track') is wrong on spacing (NASA: 0.7 m). CEOS ALADIN entry repeats pre-launch requirements (200 km profiles, 50 km averaging). "
    "GEDI specs page has a typo, 'beam divergence of 56 mrad' (surely microradians); not quoted. "
    "ALADIN laser footprint (~8 m) comes from a 2024 Optica paper by ESA/DLR staff with the Pierre Auger Collaboration, cited via its arXiv copy."
)
