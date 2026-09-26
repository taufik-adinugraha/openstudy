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
    {"id": "B1a", "date": "2026-09-26", "before": "the reference-disc check's second run",
     "choice": ("Bug fix, disclosed. B1 read GEDTM30 as 'stored x10' because the v1.2 30 m COG carries a 0.1 scale "
                "tag. Its values are metres: raw values at four points agree with Copernicus GLO-30 within 1-9 m "
                "(Dago 866.6 vs 864.4; Depok 75.2 vs 84.1; Banyumanik 216.6 vs 217.5; Nui Cam 471.2 vs 479.2). "
                "The first run therefore reported heights and slope gradients one tenth of their true size. Land "
                "cover, the farmland-majority rule and the >= 0 m condition were unaffected; the < 20 deg slope "
                "condition and the high-ground flag were not. The scale is set to 1 and every disc is re-checked "
                "under B1 unchanged. The first run's output is kept as data/discs_run1_scale_bug.json."),
     "why": "A reading error in the terrain source, found from the first run's heights before any processing."},
    {"id": "B2", "date": "2026-09-26", "before": "chain confirmation, the LiCSAR fetch and the first HyP3 submission",
     "choice": (
         "Chain rule (PROCESSING comment), as carried out: (1) 'one LiCSAR frame covers the site's bbox' = the bbox "
         "rectangle lies inside the frame's metadata/<frame>-poly.txt polygon; (2) 'last interferogram' = the latest "
         "second date in the frame's interferograms/ listing; (3) 'GACOS for >= 90% of its epochs in HISTORY' = of the "
         "epochs that the stack would invert (dates of pairs with both dates in HISTORY and a temporal baseline >= 12 "
         "days), the share whose epochs/<date> stub lists <date>.sltd.geo.tif; the share over every HISTORY epoch in "
         "epochs/ is recorded beside. The result is written to data/chains.json per site and track; a difference from "
         "SITES[...]['chain'] is recorded there, not changed in config. "
         "LiCSAR fetch: a pair is fetched only if both dates lie in HISTORY and it is >= 12 days long (PROCESSING's "
         "pair rule, applied before download rather than in step 11; step 11 still runs with minbtemp 11). The window "
         "is the CLIP_PAD_DEG processing clip (common.clip_box), read by HTTP range requests from CEDA "
         "(geo.unw.tif, geo.cc.tif; GACOS epochs/<date>.sltd.geo.tif; metadata E, N, U, hgt, baselines, metadata.txt) "
         "on LiCSAR's own pixel grid, not resampled; LiCSBAS step 02 runs with -n 1 (no further multilooking). A pair "
         "whose unw or cc cannot be read after retries is listed in fetch_missing.txt and not replaced. "
         "HyP3 stacks: bursts = every IW VV burst whose footprint intersects the processing clip on the track "
         "(ASF burst search), fixed per track from the dates in the window; a date enters the stack only if every one "
         "of those bursts exists on it (dates missing a burst are listed, not patched). Network as PROCESSING: each "
         "date with its 3 nearest earlier dates on the track >= 12 days before it, inside the stack's window. Each "
         "HyP3 job is one pair, named 'sinking-<site>-<track>'. A HyP3-HISTORY track's monitor stack is the same "
         "network continued past 2025-12-31 (pairs with both dates >= 2024-01-01 are shared, not re-run); a LiCSAR "
         "track's monitor stack is the network over 2024-01-01..today. When credits cannot cover every stack in a "
         "month, whole stacks are submitted in this order: phase-1 HISTORY stacks (Bangkok 62D, 172A; HCMC 18D, 128A; "
         "Manila 142A), then phase-1 monitor stacks (Jakarta 98A, 47D; Semarang-Demak 127A, 76D; Manila 32D), then "
         "phase 2; a stack is never split across months unless it alone exceeds a month's credits, in which case it "
         "is submitted date-ordered from its start and the rest follows next month."),
     "why": ("Config states the chain rule, pair rule, bursts and network in words; these are the operational readings, "
             "fixed before any listing is used for processing. The submission order follows the brief's priorities "
             "(phase 1 first) and keeps each stack whole so no inversion runs on half a network.")},
    {"id": "B3", "date": "2026-09-26", "before": "the first LiCSBAS run",
     "choice": (
         "LiCSBAS invocation at a145e6c (licsbas_run.py): step 02 -n 1 --n_para 2; step 03 -g GACOS --n_para 2 (no "
         "--fillhole); step 11 -c 0.05 -u 0.3 --minbtemp 11; step 12 -l 1.5 --n_para 2, no --nullify, no --ref_approx; "
         "step 13 --inv_alg LS --gamma 1e-4 --mem_size 400 --n_para 2; step 14 --mem_size 400; step 15 -c 0.05 -u 1.5 "
         "-v 100 -T 1 -g 10 -s 5 -i 50 -l 5 -r 2 --noautoadjust; no step 16. Settings config does not fix and that do "
         "not change any number: step 14's patch size (400 MB instead of its 4,000 MB default, for the VM's memory), "
         "--nopngs in steps 12 and 13 (preview images only), one BLAS thread per process, nice 10. Step 13's "
         "--n_unw_r_thre stays at its default (1 for C-band). LiCSBAS's own reference (12ref.txt, chosen by step 12) "
         "is used only as the inversion's intermediate reference, as the software requires; no product of this case is "
         "published or scored against it: every series is re-referenced by REFERENCE_RULE afterwards (config: 'never "
         "used'). Storage, no effect on results: after step 03 the uncorrected GEOCml1/*.unw copies are deleted "
         "(coherence kept); after step 15 every per-pair file (GEOC/<pair>/*.tif, GEOCml1*/<pair>/*) is deleted and "
         "TS_GEOCml1GACOS/ plus the geometry files (E, N, U, hgt, EQA.dem_par, slc.mli.par, baselines) are kept. "
         "Everything deleted can be fetched again from LiCSAR (no expiry) and rebuilt by steps 02-03; HyP3 products, "
         "which expire, are kept clipped."),
     "why": "The VM has about 1.2 GB for this case; everything that changes a result is config's, unchanged."},
    {"id": "B4", "date": "2026-09-26", "before": "the first HyP3 submission",
     "choice": (
         "Amends B2's monthly rule before any job is submitted. The HyP3 plan (data/hyp3_plan.json, 26 Sep) prices "
         "phase 1 at 33,420 credits: every phase-1 clip touches 5-14 bursts, so each pair costs 5 or 10 credits "
         "(INSAR_ISCE_MULTI_BURST, 20x4), within the data report's 10,000-60,000 estimate. Stacks are submitted in "
         "B2's order with STRICT priority: when a month's remaining credits do not cover the next stack, its pairs are "
         "submitted in order of secondary date until the credits run out, and the rest opens the next month. No stack "
         "is inverted before all its pairs have succeeded. Credits are read from HyP3 (GET /user) before every batch "
         "and never exceeded; no credits are bought. Job name 'sinking-<site>-<track>', apply_water_mask false, looks "
         "20x4, reference = the earlier date."),
     "why": ("B2's whole-stack rule would spend September's expiring credits on a phase-2 stack and push both HCMC "
             "history stacks to December; splitting costs nothing because nothing is inverted until a stack is "
             "complete, and HyP3 products are downloaded and clipped within their 14 days either way.")},
]
