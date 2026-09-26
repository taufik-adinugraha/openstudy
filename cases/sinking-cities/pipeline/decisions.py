"""Builder decisions for cases/sinking-cities: choices config.py leaves open, each dated and committed
BEFORE the step it affects. Nothing here changes a threshold, a pass mark or a processing parameter
fixed in config.py; where config fixes something, this file only says how it is carried out.

Each entry: id, date (UTC), before (the step it must precede), choice, why.
"""

DECISIONS = [
    {"id": "B1", "date": "2026-09-26", "before": "reference-disc check (orchestrator decision 5)",
     "choice": (
         "Disc cells: analysis cells of the global GRID_DEG grid (edges at integer multiples of 0.001 deg, the "
         "jakarta-sinking convention) whose centres lie within REF_DISC_KM (haversine) of the disc centre; a tie "
         "disc is centred on its station (GNSS_COORDS). Land cover: Impact Observatory annual LULC v02, 2020, 10 m "
         "(s3://io-10m-annual-lulc/<UTM zone><MGRS band>_2020.tif); each 10 m pixel is assigned to the analysis "
         "cell holding its centre; a cell's class is its most frequent pixel class (ties go to the lower class "
         "code). Elevation: GEDTM30 v1.2 30 m terrain height (s3.opengeohub.org, EGM2008, stored x10), pixels "
         "assigned to cells the same way; slope in degrees from central differences on the 30 m grid. "
         "A STABLE cell is one whose class is trees (2), built area (7), bare ground (8) or rangeland (11), i.e. "
         "not water (1), flooded vegetation (4), crops (5), snow/ice (9), clouds (10) or no data (0); whose "
         "median GEDTM30 height is >= 0 m (land above sea level); and whose median GEDTM30 slope is < 20 deg "
         "(steeper ground risks radar layover and foreshortening). "
         "A disc FAILS if (a) more than half of its cells have a class in FARMLAND_CLASSES (water, flooded "
         "vegetation, crops: 'a majority of water or cropland'), or (b) it holds fewer than REF_MIN_CELLS (20) "
         "stable cells; otherwise it passes. The disc's median height, relief (p90 - p10) and median slope are "
         "reported beside, with a flag when a disc named for hills, uplands, a ridge, a rim or a terrace has "
         "relief under 10 m and a median height under 10 m (the named high ground may be missed); the flag "
         "decides nothing. require_site's spacing rules are run for every site. No velocity, coherence or "
         "interferogram is read."),
     "why": ("Config fixes the failure conditions (decision 5) but not how a cell is classed or what makes a cell "
             "'stable'. Cell-majority classing is config's own FARMLAND_CLASSES rule. The height and slope "
             "conditions are the only use of elevation, and they are fixed here before any disc is read.")},
]
