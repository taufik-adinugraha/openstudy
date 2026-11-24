"""Choices the pre-registration (config.py) leaves open, each dated and committed BEFORE the step it affects.
Nothing here changes a threshold, a pass mark or a processing parameter fixed in config.py, except an entry that
says it amends the pre-registration (B6a); such an entry is dated, approved by the owner, and paired with a
dated value in config.py's amendment section.

Fields: id (a key, never shown as a bare code), date (UTC), amends (the id it replaces, if any), before (the
step it precedes, as a reader phrase), choice and why (reader sentences, fit for a page), internal (operational
notes with file and code names; never exported to a page).

Wording pass 2026-09-26: choice/why were rewritten as reader sentences and the operational detail moved to
'internal', with no change of substance; the earlier wording is in git history (commits a1d5c42..0abae3e).
"""

DECISIONS = [
    {"id": "B1", "date": "2026-09-26", "before": "the reference areas were checked",
     "choice": (
         "Each reference area is the set of 0.001-degree grid cells (about 110 m) whose centres lie within 1 km of its "
         "centre; an area tied to a GNSS station is centred on the station. Each cell takes the most common class of "
         "the Impact Observatory 2020 land-cover map (10 m) inside it; a tie goes to the lower class number. Heights "
         "and slopes come from the GEDTM30 terrain model (30 m). A cell counts as stable if its class is trees, built "
         "area, bare ground or rangeland, its median terrain height is at or above sea level, and its median slope is "
         "under 20 degrees, because steeper ground distorts the radar image. An area fails if more than half of its "
         "cells are water, flooded vegetation or crops, or if it holds fewer than 20 stable cells. Its median height, "
         "relief and slope are reported beside it. An area named for hills, uplands, a ridge, a rim or a terrace is "
         "flagged when its relief and its median height are both under 10 m, a sign that the named high ground was "
         "missed; the flag decides nothing. The check uses land cover and terrain only: no ground-motion map, "
         "coherence map or interferogram was looked at."),
     "why": ("The pre-registration fixed when an area fails but not how a cell is classed or what makes it stable. "
             "These rules were written down before any area was checked."),
     "internal": ("discs.py check_disc; IO LULC v02 s3://io-10m-annual-lulc/<zone><band>_2020.tif; GEDTM30 v1.2 "
                  "s3.opengeohub.org; cells on the global GRID_DEG lattice (edges at multiples of 0.001); stable "
                  "classes 2, 7, 8, 11; fail = FARMLAND_CLASSES majority or < REF_MIN_CELLS stable; require_site "
                  "spacing run for every site. Output data/discs.json.")},

    {"id": "B1a", "date": "2026-09-26", "before": "the reference areas were checked a second time",
     "choice": (
         "Correction. The first check read the terrain model's heights at one tenth of their size, because the file "
         "carries a scale factor of 0.1 that its values do not use. The values are metres: at four test points they "
         "agree with the Copernicus GLO-30 elevation model within 1 to 9 m (Dago 866.6 m against 864.4 m, Depok 75.2 "
         "against 84.1, Banyumanik 216.6 against 217.5, Nui Cam 471.2 against 479.2). The error changed the reported "
         "heights, the slope condition and the high-ground flag. It did not change the land cover, the farmland rule "
         "or the sea-level condition. Every area was checked again under the same rules, and the first result is kept."),
     "why": "The implausible heights of the first check showed the error before any radar data were processed.",
     "internal": "GEDTM30_SCALE 0.1 -> 1.0 in common.py; first output kept as data/discs_run1_scale_bug.json."},

    {"id": "B2", "date": "2026-09-26",
     "before": "each track's processing route was confirmed and any radar data were downloaded or ordered",
     "choice": (
         "The pre-registration sends a track through LiCSAR and LiCSBAS if one LiCSAR frame covers the site, the "
         "frame's interferograms reach 31 December 2025, and GACOS weather corrections exist for at least 90% of its "
         "dates; otherwise through ASF HyP3 and MintPy. These conditions are read as follows. The site's box must lie "
         "inside the frame's published outline. The frame's latest interferogram must end on or after that date. The "
         "90% share is counted over the dates the 2017-2025 inversion would use (pairs of at least 12 days with both "
         "dates inside 2017-2025); the share over all of the frame's 2017-2025 dates is reported beside it. "
         "From LiCSAR, only the part of each file that covers the site's processing area is downloaded, on LiCSAR's own "
         "grid, for pairs of at least 12 days inside 2017-2025; LiCSBAS still drops pairs of 11 days or less itself. "
         "For HyP3, a track's stack uses every radar burst that touches the processing area, and a date enters only if "
         "all those bursts were acquired on it. Each date is paired with its three nearest earlier dates at least 12 "
         "days before it. Each order is one pair, named after the site and the track. A track processed by HyP3 for "
         "2017-2025 continues the same network after 2025 for the 12-day monitor; a LiCSAR track gets its own HyP3 "
         "monitor stack from 1 January 2024. Stacks are ordered by priority: the 2017-2025 stacks of Bangkok (tracks "
         "62D and 172A), Ho Chi Minh City (18D and 128A) and Manila (142A); then the monitor stacks of Jakarta (98A and "
         "47D), Semarang-Demak (127A and 76D) and Manila (32D); then the other six sites. When a month's free "
         "processing credits cannot cover every stack, whole stacks are ordered in that sequence, and a stack is split "
         "across months only if it alone costs more than a month's credits."),
     "why": ("The pre-registration states these rules in words. This is how each was carried out, fixed before any "
             "frame listing or burst list was used."),
     "internal": ("chains.py (data/chains.json: -poly.txt containment, last second date in interferograms/, sltd.geo.tif "
                  "in epochs/<date> stubs); licsar_fetch.py (CLIP_PAD_DEG clip, CEDA range reads, GEOC/GACOS layout, "
                  "fetch_missing.txt); hyp3_plan.py (ASF SLC-BURST search, VV, full-burst dates only, network "
                  "n=3 >= 12 d; data/hyp3_plan.json); job name sinking-<site>-<track>.")},

    {"id": "B3", "date": "2026-09-26", "before": "the first LiCSBAS inversion",
     "choice": (
         "LiCSBAS (version a145e6c) runs its preparation, weather-correction, quality-check, loop-closure, inversion, "
         "velocity-error and masking steps with the settings the pre-registration fixes, and no spatial filter. Where "
         "the pre-registration leaves a setting open, it is chosen so that no number changes: smaller memory blocks in "
         "the velocity-error step, no preview images, one maths thread per process. The threshold on how many "
         "interferograms a pixel needs stays at LiCSBAS's C-band default. LiCSBAS picks its own reference point to run "
         "the inversion. Nothing is measured or shown against that point, because every series is re-referenced "
         "afterwards to the case's named reference areas."),
     "why": ("Every setting that can change a result is fixed by the pre-registration; the open ones only keep the "
             "run within the memory available."),
     "internal": ("licsbas_run.py: 02 -n 1 --n_para 2; 03 -g GACOS --n_para 2 (no --fillhole); 11 -c 0.05 -u 0.3 "
                  "--minbtemp 11; 12 -l 1.5 --n_para 2 --nopngs [2026-09-26, before any step finished: --n_para 1 in "
                  "02, 03 and 12 after step 02 measured 1.1 GB with two workers; 13 keeps config's n_para 2] (no --nullify, no --ref_approx); 13 --inv_alg LS "
                  "--gamma 1e-4 --mem_size 400 --n_para 2 --nopngs; 14 --mem_size 400; 15 -c 0.05 -u 1.5 -v 100 -T 1 "
                  "-g 10 -s 5 -i 50 -l 5 -r 2 --noautoadjust; no 16; OMP/BLAS 1 thread; nice 10. Storage: after 03 "
                  "delete GEOCml1/*.unw (cc kept); after 15 delete per-pair files in GEOC, GEOCml1, GEOCml1GACOS; keep "
                  "TS_GEOCml1GACOS and geometry. LiCSAR files can be fetched again; HyP3 products are kept clipped.")},

    {"id": "B4", "date": "2026-09-26", "amends": "B2", "before": "any HyP3 order was placed",
     "choice": (
         "Priced from their burst counts, the 2017-2025 and monitor stacks of the first six sites cost 33,420 HyP3 "
         "credits. Each processing area touches 5 to 14 bursts, so each pair costs 5 or 10 credits at 80 m, within the "
         "data report's estimate of 10,000 to 60,000. The free allowance is 8,000 credits a month. Stacks are now "
         "ordered strictly by the priority above: when a month's credits run out part-way through a stack, its "
         "remaining pairs, in date order, open the next month. No stack is inverted until all its pairs are processed. "
         "Credits are checked before every order and never exceeded, and none are bought."),
     "why": ("Ordering whole stacks only would have spent September's credits, which do not carry over, on one of the "
             "other six sites and delayed both Ho Chi Minh City stacks to December. Splitting a stack across months "
             "changes no result, because nothing is inverted until the stack is complete and every product is "
             "downloaded within its 14 days."),
     "internal": ("hyp3_submit.py: GET /user before each batch of 50; INSAR_ISCE_MULTI_BURST looks 20x4, "
                  "apply_water_mask false, reference = earlier date; jobs logged in data/hyp3_jobs.jsonl.")},

    {"id": "B5", "date": "2026-09-26", "before": "any velocity was estimated",
     "choice": (
         "Velocities are fitted cell by cell as the pre-registration defines them: over 2017-2025, an offset, a linear "
         "rate, an annual and a semi-annual term, with at least 40 dates. A cell is valid if it passes its processing "
         "chain's own quality mask (LiCSBAS's final masking step, or MintPy's temporal-coherence threshold of 0.70) and "
         "lies on land in the Natural Earth 1:10m land polygons. LiCSAR's pixels are already 0.001 degree but sit "
         "0.00022 degree off the analysis grid, so each pixel is assigned to the analysis cell that holds its centre; "
         "HyP3's 80 m cells are averaged into the analysis cell that holds their centres. Each series is shifted so "
         "that the median over its primary reference area follows that area's assumed rate. For an area tied to a GNSS "
         "station, the station's vertical rate is turned into a line-of-sight rate by multiplying it by the median "
         "upward component of the look direction over the area, the same no-horizontal-motion assumption the one-look "
         "vertical makes. Built-up land for coverage shares is GHSL 2020 built surface of at least 20% of a cell, after "
         "area-weighted averaging onto the analysis grid. Velocity fields are kept as files; no check is scored."),
     "why": ("The pre-registration defines the velocity, the valid cell and the reference rule, but not how each "
             "chain's grid meets the analysis grid or how a vertical GNSS rate references a line-of-sight series."),
     "internal": ("velocity.py; LiCSBAS inputs TS_GEOCml1GACOS/cum.h5 (cum mm, positive towards the satellite; "
                  "imdates; corner/post lat lon) and results/mask; LOS unit vectors from GEOCml1GACOS/{E,N,U}.geo; "
                  "outputs data/velocity/<site>_<track>_*.tif and data/velocity_coverage.json.")},

    {"id": "B6", "date": "2026-09-26", "before": "any MintPy inversion",
     "choice": (
         "HyP3 stacks are inverted with MintPy using the settings the pre-registration fixes: no unwrapping-error "
         "correction, no ramp removal, no topographic-residual correction, a temporal-coherence threshold of 0.70. "
         "Pairs that fail LiCSBAS's loop-closure rule (a loop misclosure of 1.5 rad or more, in no good loop) are left "
         "out. The 2017-2025 inversion uses only pairs with both dates inside 2017-2025. MintPy's remaining settings stay "
         "at their defaults: inverse-variance weights from coherence, and its own automatic reference point, which only "
         "serves the inversion; every series is re-referenced to the case's reference areas afterwards. The GACOS rule "
         "is counted over the stack's 2017-2025 dates: a date has GACOS if a LiCSAR frame on the same track that covers "
         "the whole site has a GACOS delay map for it. On 26 September the shares were: Ho Chi Minh City 18D 96% (399 "
         "of 416 dates), Bangkok 62D 86% (316 of 366), Yangon 143A 82%, Yangon 33D 78%, and none for Bangkok 172A, Ho "
         "Chi Minh City 128A and Manila 142A, whose tracks have no LiCSAR frame covering the site. Only Ho Chi Minh City "
         "18D is therefore corrected, with its 17 dates without GACOS dropped; the other stacks are not corrected and are "
         "flagged. Where it applies, the correction is LiCSAR's slant delay for each date, resampled bilinearly onto the "
         "HyP3 grid and subtracted from the inverted series relative to its first date. This equals LiCSBAS's "
         "correction of each pair before inversion, because a delay that belongs to single dates passes through the "
         "inversion unchanged."),
     "why": ("The pre-registration fixes the MintPy corrections, the threshold and the 90% GACOS rule, but not how the "
             "share is counted, the settings it leaves at MintPy defaults, or how a LiCSAR delay map is applied to a "
             "HyP3 stack."),
     "internal": ("hyp3_mintpy.py (to come): smallbaselineApp with mintpy.load.processor hyp3, compression lzf, "
                  "network.excludeDate12 from 12bad_ifg.txt (hyp3_loops.py) and out-of-window pairs, "
                  "unwrapError.method no, troposphericDelay.method no, deramp no, topographicResidual no, "
                  "networkInversion.minTempCoh 0.7; shares in data/hyp3_gacos_share.json.")},

    {"id": "B3a", "date": "2026-09-26", "amends": "B3", "before": "the second LiCSBAS inversion",
     "choice": (
         "Storage only; no number changes. LiCSBAS's preparation and weather-correction steps now run over batches of "
         "250 pairs. After each batch its preview images, its downloaded LiCSAR files and its uncorrected copies are "
         "deleted, so only the corrected phase and the coherence of every pair are kept until the inversion is done. "
         "Both steps treat each pair on its own and skip pairs already done, so the result equals one run over all "
         "pairs. After a MintPy inversion the interferogram stack file is deleted; the clipped HyP3 products it was "
         "built from are kept."),
     "why": ("The first frame needed about 5 MB per pair while it was processed; the largest frame would not have fit, "
             "and the HyP3 products, which expire after 14 days, need the space first."),
     "internal": ("licsbas_run.run_0203_batched (GEOC_batch symlinks, run_stats batched_0203.pairs_done); "
                  "hyp3_mintpy deletes inputs/ifgramStack.h5 after invert_network; queue waits for disk "
                  "reserved for pending HyP3 downloads (disk_guard.py).")},

    {"id": "B4a", "date": "2026-09-26", "amends": "B4", "before": "any HyP3 order was placed again",
     "choice": (
         "Some HyP3 orders fail for reasons outside the case: on 26 September, 38 of the first Bangkok orders failed "
         "because ASF's burst service answered 'service unavailable', and HyP3 did not return their credits. A failed "
         "order is placed once more, unchanged, at the head of the next month's orders. A pair that fails twice is "
         "listed and left out, as an unreadable LiCSAR pair is. A stack is inverted once every pair has either been "
         "processed or failed twice."),
     "why": ("Without a rule for failed orders a stack could never count as complete; one retry recovers passing "
             "service errors without letting failures crowd out the next month's stacks."),
     "internal": "hyp3_submit.py --retry-failed; hyp3_mintpy completeness = planned pairs minus pairs with >= 2 failed jobs."},

    {"id": "B4b", "date": "2026-09-26", "amends": "B2", "before": "any HyP3 order after the first month's",
     "choice": (
         "HyP3 accepts a multi-burst order only if its bursts form a valid group: in each swath an unbroken run, and "
         "in neighbouring swaths first and last bursts that differ by at most one. The pre-registration asks for every "
         "burst that touches the processing area; that set is now widened to the smallest valid group that contains "
         "it, and the cost follows the larger group. Disclosed: the first month's 457 orders for Bangkok's ascending "
         "track 172A used the touching bursts only, which do not form a valid group; HyP3 accepted and charged them "
         "(2,285 credits) and every one failed without a product. Their pairs are ordered again with the valid group "
         "(14 bursts, 10 credits a pair)."),
     "why": ("The burst rule was checked against the service's own validity test only after the orders failed; the "
             "valid group is the closest set to the pre-registered one that the service can process."),
     "internal": ("hyp3_plan.valid_group (burst2safe 2.0.3 Safe.check_group_validity); plan v2 in data/hyp3_plan_v2.json; "
                  "hyp3_submit reads v2; retries of 172A use v2 granule lists.")},

    {"id": "B3b", "date": "2026-09-26", "amends": "B3", "before": "LiCSBAS's loop-closure step was run on a whole frame",
     "choice": (
         "Memory only; no number changes. LiCSBAS's loop-closure step, at the pinned version, builds three arrays of "
         "pixels by pixels by interferograms, 1.65 GB for the Jakarta ascending frame, more than the memory the "
         "research computer can spare. The step now runs unchanged, with those three arrays kept in files on disk "
         "rather than in memory. On a 150-pair part of the Jakarta ascending frame, all 27 result files of the step "
         "were byte-for-byte identical with and without this change."),
     "why": "Without it the step cannot run on this computer; the check shows it changes nothing but memory.",
     "internal": ("licsbas12_lowmem.py (numpy.zeros/full for 3-D arrays over 5e7 cells -> Fortran-order np.memmap in "
                  "<frame>/cubes, removed at exit); equivalence test in data/licsbas/_s12test (TSa plain vs TSb wrapped: "
                  "0 of 27 non-png files differ; peaks 614 MB and 581 MB on the subset).")},

    {"id": "B4c", "date": "2026-09-26", "amends": "B2", "before": "the HyP3 plan was priced with the four resumed sites",
     "choice": (
         "After their reference areas were replaced, the Mekong Delta, Pekalongan, Hanoi and Phnom Penh join the HyP3 "
         "plan. The Mekong Delta is a first-phase site, so its two 2017-2025 stacks (descending track 18D, then "
         "ascending 26A) join the other first-phase 2017-2025 stacks, after Manila's and before the first-phase "
         "monitor stacks; Ho Chi Minh City keeps its place. The other three sites' stacks join the second-phase group. "
         "A second track of one viewing direction, shown beside the main one (Phnom Penh's descending track 91D), is "
         "ordered last. Every stack uses the smallest valid burst group containing the bursts that touch its "
         "processing area. A stack whose group exceeds 15 bursts, HyP3's limit for one order, is priced as not "
         "orderable and left out of the schedule until a dated amendment says how to split it."),
     "why": ("Earlier rules named the stacks of the sites that were active then; this places the resumed sites by the "
             "same principle, first-phase 2017-2025 stacks first, without moving any stack already scheduled."),
     "internal": "hyp3_plan.py order 4.1/4.2 for mekong 18D/26A; beside = track not in SITES[site]['chain']; schedule() simulates months."},

    {"id": "B2a", "date": "2026-10-20", "amends": "B2",
     "before": "the second Semarang-Demak inversion on the descending track, and any later LiCSAR frame",
     "choice": (
         "A few interferograms of a LiCSAR frame lie on a slightly different pixel grid from the rest of the frame: "
         "shifted by about half a pixel (55 m) and with pixels 0.04% larger. LiCSBAS cannot read pairs of different "
         "sizes together, so the first runs skipped them: 90 of the Semarang-Demak descending track's 1,176 pairs (8%), "
         "mostly after 2022, and 49 of Jakarta's descending track's 888. From now on such a pair is resampled once onto "
         "the frame's own grid, by bilinear interpolation, before LiCSBAS reads it (in all 90 Semarang-Demak pairs only the "
         "phase file was off the grid; the coherence file already lay on it), but "
         "only if its grid is within one and a half pixels of the frame's and its pixels within 1% of the frame's size; "
         "otherwise it is skipped as before. Every resampled pair is listed in the run's record with its old grid. The "
         "result is judged by the same pass marks as any other. This replaces the words 'on LiCSAR's own grid' in B2 "
         "for these pairs only. A frame already inverted keeps its first result; running it again would be a new "
         "dated choice. This choice was made after the first Semarang-Demak descending inversion had failed its "
         "masking step (every pixel had more than 10 gaps in its network), so that first run is kept in the record "
         "and the second is reported beside it, never in its place."),
     "why": ("Skipping them throws away radar data that exist, in the years the study's check of changing rates needs "
             "most. A shift of half a pixel moves the ground by 55 m, half of one 110 m cell."),
     "internal": ("licsbas_run.py regrid_pairs (gdal.Warp bilinear, outputBounds and size from GEOC/<frame>.geo.hgt.tif, "
                  "dtype and no-data kept; stats batched_0203.regridded lists each pair's old size, origin, pixel); "
                  "redo_skipped.py (licsar_fetch.py --pairs; keeps run_stats.run1.json and TS_GEOCml1GACOS.run1); "
                  "the skip stop in licsbas_run.py is judged over all pairs (20%), a batch over 60%.")},

    {"id": "B6a", "date": "2026-10-28", "amends": "B6",
     "before": "any HyP3 stack was inverted with MintPy",
     "choice": (
         "This amends the pre-registration's loop-closure rule for HyP3 stacks. HyP3 unwraps every pixel, including "
         "the sea and waterlogged ground where the radar signal is lost; LiCSAR leaves such pixels blank before "
         "unwrapping (46% of the Semarang-Demak ascending frame in 2024-25). Applied to HyP3 as written, the rule "
         "therefore measured mostly noise: on Semarang-Demak's ascending track it judged all 208 loops bad and would "
         "have dropped 259 of 288 pairs, and on the descending track all 193 loops were bad. From now on, for HyP3 "
         "stacks only, a loop's misclosure is measured over the pixels whose coherence is at least 0.4 in all three of "
         "its pairs. The 1.5 rad limit and the rest of the rule are unchanged, and the same cut applies to every HyP3 "
         "stack. 0.4 is MintPy's own default for leaving out low-coherence pixels, taken as an outside standard. "
         "Before it was chosen, Semarang-Demak's loops had also been measured over pixels with coherence of at least "
         "0.3 (207 of 208 loops bad on the ascending track) and at least 0.5 (48 of 205 bad on the ascending track, "
         "none of 193 on the descending), but not at 0.4. On coherent pixels the loops close on whole cycles (their "
         "mean misclosure is 0.05 rad), so the HyP3 phase itself is consistent. The track is also noisy in the "
         "other chain: LiCSBAS judged 368 of the 438 loops of LiCSAR's own 2024-25 pairs on the ascending track bad. "
         "No loop of any other site had been looked at and no interferogram had been inverted. The first result, "
         "without the coherence limit, is kept in the record."),
     "why": ("The pre-registration applies the rule to HyP3 so that both processing chains drop bad pairs alike. "
             "Counting pixels that LiCSAR never unwraps defeats that aim: the sea alone decided the result."),
     "internal": ("config.HYP3_LOOP_MIN_COH = 0.4 (MintPy defaults: networkInversion.maskThreshold auto = 0.4); "
                  "hyp3_loops.py reads <pair>_corr.tif beside each unw and sets the loop phase to NaN where the minimum "
                  "of the three coherences is below it; loops.json records min_coh, loops_without_coherent_pixels and "
                  "loop_rms_median. First result kept on the VM as data/hyp3/semarang_demak_127A/{loops,12bad_ifg}"
                  ".unmasked.*; 76D's unmasked figures come from ~/loop_offset.py (same formula). Diagnostics "
                  "~/loop_diag.py, ~/loop_offset.py on the research VM. The owner chose 'Mask at 0.4, declared' on "
                  "2026-10-28 after the first coast MintPy run was stopped at its loop check.")},

    {"id": "B5a", "date": "2026-10-28", "amends": "B5", "before": "any rate was fitted over the newer HyP3 window",
     "choice": (
         "Current rates come from the HyP3 stacks that start on 1 January 2024 and run to the last radar date ordered "
         "(September 2026). They are fitted cell by cell the way the pre-registration defines a velocity for a window "
         "of that length: a window of two to three years fits an offset, a linear rate and an annual term, with at "
         "least 30 dates; a window of three years or more also fits the semi-annual term and needs 40. Everything else "
         "follows the 2017-2025 rates: the same valid-cell rule (MintPy's temporal-coherence threshold of 0.70, on "
         "land), the same averaging of HyP3's 80 m cells into analysis cells, and the same reference rule, with a "
         "GNSS station's rate measured over the same window as the radar rate it anchors. These rates are kept beside "
         "the 2017-2025 rates, never in their place, and this step scores no check."),
     "why": ("The earlier rule fixes how 2017-2025 rates are fitted but not rates over the newer HyP3 window, which "
             "the study needs to say where the coast is sinking fastest now."),
     "internal": ("velocity.py mintpy SITE TRACK monitor: window MONITOR_STACK_START to the last kept date; tier by span "
                  "(fit_rates fits the semi-annual pair only when span >= 3); outputs data/velocity/<site>_<track>_"
                  "monitor_{los,vert1,n80m,valid}.tif and data/velocity_coverage.json['<site>/<track>/monitor']; "
                  "a tie station's rate by gnss_rate.rate over (MONITOR_STACK_START, last date).")},

    {"id": "B6b", "date": "2026-10-28", "amends": "B6",
     "before": "any burst seam was removed, any rate was combined across two geometries, or any coast check was scored",
     "choice": (
         "This amends the pre-registration's HyP3 processing, which removes no ramps and corrects nothing between "
         "radar bursts. Each HyP3 interferogram is stitched from radar bursts, and the stitching can leave a constant "
         "offset between neighbouring bursts. From now on, for HyP3 stacks only, one rate offset per burst is measured "
         "and removed after the rates are fitted, before they are averaged into analysis cells. For each pair of "
         "neighbouring bursts, the stack's own rates are taken within 4 km of the stitch on the valid cells, as medians "
         "in 160 m strips across it. The stitch lies inside the two bursts' overlap, from ASF's published burst "
         "outlines for the stack's first date. A straight line with one step is fitted to the strips; the step's "
         "position is searched in 80 m moves inside the overlap and is shared by every seam of the same kind in a "
         "subswath, because the stitching rule is the same for all of them. A seam is measured only if at least five "
         "strips of 20 or more cells lie on each side. The bursts' offsets are then solved together from the measured "
         "steps, each weighted by its precision. The correction leaves the reference area's median rate where the "
         "reference rule put it. A burst that no measured seam links to the reference area's burst is left out of the "
         "field and listed. Before this rule was written, steps had been seen on Surabaya's ascending track only. The "
         "difference between the two geometries' one-look vertical rates jumped by about 12 mm/yr along a straight line "
         "at 7.30 S and by about 6 mm/yr at 7.47-7.49 S, where the descending track alone shows no step. Profiles of the "
         "ascending rate across its burst overlaps then showed jumps of about 5.5 and 7.7 mm/yr in the line of sight, "
         "both about 1.3 km before the middle of the overlap. Semarang-Demak's two geometries had been compared the "
         "same way (steps of at most 7 mm/yr, none along burst lines). No other stack's seams had been measured and no "
         "rate had been combined. The first fields, without the correction, are kept in the record."),
     "why": ("Left in, the steps would pass straight into the vertical rate combined from the two geometries, and into "
             "the site's rates, as straight bands of false sinking or rising about 21 km apart. Each step is measured "
             "from the stack's own rates on either side of the stitch, with a straight line to absorb real slopes, so "
             "nothing is taken from the other geometry and the two stay independent for the comparison between them."),
     "internal": ("config.BURST_SEAMS; burst_seams.py (footprints cached in data/hyp3/<site>_<track>/burst_footprints.json "
                  "from asf_search SLC_BURST by fullBurstID on the first reference date; groups: along-track seams per "
                  "subswath, across-track seams per subswath pair; overlap axes from the minimum rotated rectangle; "
                  "least squares a + b s + c [s > s0]; offsets by weighted least squares anchored on the burst holding "
                  "most reference pixels; reference shift = median removed offset over the reference pixels). "
                  "velocity.py mintpy applies it to the native line-of-sight rate and writes "
                  "data/velocity/<site>_<track>_<window>_seams.json and velocity_coverage.json[...]['burst_seams']; it "
                  "also writes eunit/uunit grids for decompose.py (the pre-registered two-geometry vertical). First fields "
                  "kept in data/velocity/before-B6b/. Diagnostics ~/seam_diag.py, ~/diff_transect.py, ~/vel_transect.py "
                  "on the research VM. The owner chose 'remove the seams, then combine as planned' on 2026-10-28.")},

    {"id": "B7", "date": "2026-11-24", "amends": "B2",
     "before": "any HyP3 HISTORY pair was ordered for Semarang-Demak",
     "choice": (
         "This amends the pre-registration's processing chain for Semarang-Demak. Its chain rule sent both tracks, "
         "ascending 127A and descending 76D, through LiCSAR and LiCSBAS for 2017-2025. Both runs gave up at LiCSBAS's "
         "final masking step under the fixed settings: on the ascending track it kept 1 of 114,991 pixels (at every "
         "pixel more than 50 interferograms belonged to no closed loop), on the descending track 1 of 134,972 (every "
         "pixel had more than 10 gaps in its network, 11 at the fewest), even after the pairs on a shifted grid were "
         "resampled. On 24 November 2026 the owner decided: \"redownload Semarang-Demak history\". Semarang-Demak's "
         "2017-2025 history is therefore measured again through the pre-registration's other chain, ASF HyP3 and "
         "MintPy, the route Pekalongan's descending track already takes. Each track gets one HyP3 stack from 1 "
         "January 2017 to the last radar date the plan lists (September 2026), built by the same burst and pairing "
         "rules as every HyP3 stack and continued past 2025 as a HyP3 history stack is. Pairs already ordered for the "
         "2024-2026 stacks are not ordered again. The stacks are then inverted and turned into rates and a "
         "two-geometry vertical by the HyP3 rules already fixed: the weather-correction rule, the loop check over "
         "coherent pixels and the burst-seam correction. LiCSAR frames on both tracks cover the whole site and hold "
         "weather-delay maps for at least 94% (ascending) and 98% (descending) of the new stacks' 2017-2025 dates, "
         "so, by that rule, these two stacks are corrected and their dates without a map dropped, as the registered "
         "chain was corrected. Nothing else changes: the 2017-2025 window, the network rule, the velocity definition "
         "and its date tiers, the vertical, the reference areas, the checks and their pass marks. Every check line "
         "already scored on the registered chain stays in the record, and the new chain's result is reported beside "
         "it, never in its place. The comparison of the two chains on these two tracks over 2024-2025 is unchanged. "
         "Before this was written, the 2024-2026 HyP3 rates of both tracks had been seen: over the cells both tracks "
         "measured, their one-look vertical had a median of about -30 mm/yr (ascending) and -36 mm/yr (descending), "
         "the fastest 1 km blocks sank about 12 to 13 cm a year, the two tracks agreed closely (correlation 0.98, a "
         "median difference of 5 mm/yr), and a vertical had been combined from them. No Semarang-Demak HyP3 pair "
         "before 2024 had been ordered or looked at."),
     "why": ("Without it Semarang-Demak, a first-phase site, has no 2017-2025 rate: the registered chain kept one pixel "
             "per track. Loosening LiCSBAS's fixed masking limits after they masked everything would tune a setting on "
             "its result. HyP3 and MintPy are the pre-registration's own chain for a track LiCSAR cannot serve, and "
             "they already measure Pekalongan's history on the same descending track. The choice follows a result, "
             "so it is declared, and the first result stays."),
     "internal": (
         "Owner, 2026-11-24, verbatim: 'redownload Semarang-Demak history'. Approved by the owner on "
         "2026-11-24, verbatim 'yes to all': this text, the order of all 1,520 new pairs (7,600 credits: about "
         "6,850 in November, the rest on 1 December, the 38 pairs after 2025 included) and deleting the per-pair "
         "interferogram folders of the failed LiCSBAS runs (Semarang-Demak 127A and 76D, Surabaya 54A; B3's "
         "storage rule, which step 15's failure had skipped) to free disk. Registered result kept as it is: "
         "data/licsbas/semarang_demak_{127A,76D}/ (gaveup.reason, run_stats.json, logs/step15.log 'Kept pixels : "
         "1/114991' with n_ifg_noloop masking 100%, '1/134972' with n_gap 100%; 76D's first run in run_stats.run1.json "
         "and TS_GEOCml1GACOS.run1). Plan: hyp3_plan.py semarang-history -> data/hyp3_plan_semarang_history.json "
         "(plan_stack, main()'s per-stack code moved into a function unchanged; kind history+monitor, HISTORY[0].."
         "TODAY 2026-09-26; burst search of 2026-11-24): 127A 7 bursts, 408 full dates (378 in 2017-2025), 1,218 "
         "pairs, 277 already ordered, 941 new; 76D 7 bursts, 258 dates (236), 768 pairs, 189 ordered, 579 new; 1,520 "
         "new pairs x 5 credits = 7,600 (live cost table, 20x4: 5-12 bursts 5 credits), of which 38 (190 credits) "
         "end after 2025 (the network continued; the history inversion does not use them). Since plan v2 (26 Sep) "
         "ASF has completed 7 dates that then lacked bursts (127A 2025-11-15, 2026-06-20, -06-26; 76D 2026-05-28, "
         "-06-09, -06-21, -06-28) and listed 2 new ones (127A 2026-05-08, -05-15); the burst groups and the granules "
         "of the 466 pairs in both plans are identical, but 17 ordered and fetched monitor pairs (127A 11, 76D 6) are "
         "not in this network: kept on disk, out of the history inversion. hyp3_plan_v2.json is not re-planned. Order: hyp3_submit.py --plan "
         "../data/hyp3_plan_semarang_history.json (B4: stacks in this order, split by secondary date when a month's "
         "credits run out; pairs in hyp3_jobs.jsonl skipped; job names sinking-semarang-demak-<track>, as the "
         "monitor's); --submit was refused while B7 was a draft (decisions.DRAFTS, 31963dad and 48a0765f). "
         "data/chains.json, once the registered-chain runs that read it (gs5_licsbas.py, checks.py) are done: "
         "semarang_demak 127A and "
         "76D: chain 'licsar' -> 'hyp3', add chain_registered 'licsar' and amended_by 'B7', append 'decisions.B7' to "
         "reasons; frame_used and frames stay (the registered history's frame: gs5_licsbas.py's G-S5 (b) input and "
         "disk_guard.frame_gb read them; gs5_licsbas.py refuses a track whose chain is not licsar, so flip only after "
         "its Semarang-Demak fetches). Paired value, config.AMENDMENTS (2026-11-24): SITES['semarang_demak']['chain'] was "
         "{'127A': 'licsar', '76D': 'licsar'}, now {'127A': 'hyp3', '76D': 'hyp3'}. Not to be re-run: chains.py "
         "(it would write the rule's 'licsar' back), coverage.py, hyp3_plan.py main(). Other sites unchanged: their "
         "plans, jobs, products, MintPy runs, velocity files and coverage keys are not touched; Pekalongan 76D shares "
         "the track but has its own job name, folder and plan; no semarang_demak history velocity file or coverage "
         "key exists yet (velocity.py mintpy ... history writes semarang_demak_<track>_history_* and "
         "'semarang_demak/<track>'). Before the history inversion: hyp3_mintpy.py takes its pairs from "
         "hyp3_plan_v2.json and must read this plan instead (as is, it would invert only the 2024-25 monitor pairs "
         "as 'history'); data/hyp3_gacos_share.json has no semarang_demak entry (hyp3_mintpy defaults to 0.0): count "
         "B6's share from LiCSAR's epoch listings (the maps on disk alone give 127A 358/378 = 94.7%, 76D 233/236 = "
         "98.7%) and write B6's correction, which no HyP3 stack has needed before; hyp3_loops.py rewrites "
         "data/hyp3/semarang_demak_<track>/{loops.json,12bad_ifg.txt}, so keep the monitor's copies first. Seen "
         "before writing: data/velocity/before-B6b/semarang_demak_*_monitor_vert1.tif over the 54,151 common cells, "
         "medians -30.1 and -36.0 mm/yr, r 0.977, median |difference| 5.0; fastest 1 km blocks -126 and -130 mm/yr; "
         "the B6b fields and semarang_demak_monitor_vert.tif.")},

    {"id": "B8", "date": "2026-11-24",
     "before": "the second run of the LiCSAR side of the check that the two processing chains agree, and any comparison under it",
     "choice": (
         "This amends the pre-registration's check that the two processing chains agree, which compares them with no "
         "weather correction in either chain. LiCSBAS applies the GACOS weather correction in its third step, and that "
         "step does two things: it subtracts each pair's delay difference, and it leaves blank every pixel where either "
         "date's GACOS map has no value, and every pixel whose unwrapped phase is zero. The first run made for this check "
         "(24 November 2026, Jakarta's ascending track, its 234 pairs of 2024-2025) left that step out entirely, so the "
         "pixels without a GACOS value stayed in. From now on the check's LiCSAR runs keep the step's blank pixels and "
         "subtract no delay. Nothing else changes: the same pairs, the same fixed settings for every other step, the "
         "same comparison and pass marks. The first run stays in the record as the first result."),
     "why": (
         "Without the step, LiCSBAS's loop-closure check judged 183 of the 234 pairs bad, against 67 of the same pairs "
         "when the step ran in the 2017-2025 run. The network that remained fell apart: its largest connected part was "
         "0.99 years and 22 dates long. The final masking step then rejected 282,605 of the 282,606 pixels, so the "
         "check had nothing to compare. About 32% of the area has no GACOS value (the sea and the coast), and LiCSAR "
         "unwraps about 5% of the area there; those pixels, which the step removes, decided the loop check, as amendment "
         "B6a found for the HyP3 chain. A delay that belongs to single dates cancels around a loop, so the delay itself "
         "was not the cause. This choice was made after the first run's result was seen, so it is declared, and the "
         "first result stays."),
     "internal": (
         "Owner, 2026-11-24, verbatim: 'option 2 for G-S5'. First run (option A, the owner's earlier choice: LiCSAR "
         "2024-2025 pairs re-fetched, LiCSBAS 02 and 11-15 without 03): gs5_licsbas.py, data/licsbas/jakarta_98A_gs5/ "
         "{TS_GEOCml1, run_stats.json, logs/step15.log}: step 11 0 of 234 bad; step 12 183 of 234 bad "
         "(TS_GEOCml1/info/12bad_ifg.txt) against 67 of the same 234 in the HISTORY run "
         "(jakarta_98A/TS_GEOCml1GACOS/info/12bad_ifg.txt), all 67 among the 183; 12network_gap_info.txt: gap "
         "20250604-20250803, parts 20240609-20250604 (0.99, 22) and 20250803-20251014 (0.20, 6); step 15: n_unw "
         "(threshold 84) and maxTlen (1 yr) masked 100% each, 'Masked pixels : 282605/282606'. No GACOS value "
         "(jakarta_98A/GEOCml1GACOS/sltd/<date>.sltd.geo, 0 or NaN): 0.321 of the clip, rows 0-296; LiCSAR unwrapped "
         "0.046-0.052 of the clip there (first four 2024 pairs). Semarang-Demak 127A and 76D got the same first run; "
         "their results are in their run_stats.json. Rerun: gs5_gacosmask.py SITE TRACK for jakarta 98A, "
         "semarang_demak 127A and 76D: GEOCml1 -> GEOCml1M with the phase set to NaN where either date's sltd is 0 or "
         "NaN or the phase is 0 (LiCSBAS03op_GACOS lines 516-525 without the subtraction); a pair whose date has no "
         "GACOS map left out, as step 03 leaves it out; LiCSBAS 11-15 at the fixed settings into TS_GEOCml1M; "
         "run_stats_gacosmask.json, logs/gacosmask_step*.log. Scored with checks.py run G-S5 --gs5-ts TS_GEOCml1M "
         "--variant B8 -> data/checks/G-S5.B8.json, beside data/checks/G-S5.json (the first result). Paired value: "
         "config.GS5_KEEP_GACOS_MASK.")},
]

# ══ DRAFTS ═══════════════════════════════════════════════════════════════════════════════════════════
# Entries in the same format, written and committed before the step they precede but NOT in force: the owner approves
# the text (and, for an order, its price) first. An approved draft moves into DECISIONS as approved, with any paired
# value in config.py's amendment section. Nothing is ordered, run or scored under a draft; hyp3_submit.py refuses
# --submit for a plan whose decision is listed here.
DRAFTS: list = []        # B7 (draft from 31963dad) moved into DECISIONS when the owner approved it, 2026-11-24
