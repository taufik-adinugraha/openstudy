"""Sinking Cities and Deltas (cases/sinking-cities, slug sinking, base /sinking): the pre-registration.

An open, satellite-only ground-motion monitor for twelve ASEAN cities and deltas (Sentinel-1 InSAR;
COMET LiCSAR for history, ASF HyP3 for our own processing, NISAR as a second sensor). Background and
sources: docs/sinking-cities-data.md (the data report, 26 Sep 2026). Nothing is processed yet: this file
is committed BEFORE any interferogram is inverted and before any velocity is estimated or compared.
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
REPO = ROOT.parents[1]

# ══ ORCHESTRATOR DECISIONS (2026-09-26, before commit) ════════════════════════════════════════════
# The merged draft below left eleven choices open; they are settled here and bind the builder.
#  1. Earthdata access EXISTS (token to 2026-10-28; HyP3 approved, 8,000 credits). The data report gets a
#     dated correction; the owner renews the token before it expires.
#  2. Tropospheric correction of HyP3 stacks: the encoded 90% GACOS rule stands. The GACOS request service
#     is not used (it needs requests under the owner's e-mail); changing that is a dated amendment made
#     before any processing.
#  3. Mekong reference: the An Giang hills as encoded. If no disc there holds >= REF_MIN_CELLS valid
#     cells, no absolute Mekong rate is published (relative field only). No deposit is used as a reference.
#  4. Jakarta R1 = Depok (encoded); Monas is R2, and the disclosure about Monas stays.
#  5. Reference-disc coordinates stand as encoded. Before any processing the builder checks each disc
#     against land cover (Impact Observatory 2020) and elevation (GEDTM30) only, never against any velocity
#     map; a disc that fails (water/cropland majority, or fewer than REF_MIN_CELLS stable cells) is replaced
#     by a dated amendment made before processing. Phnom Penh's discs are named the same way before phase 2.
#  6. Short pairs: only pairs shorter than 12 days are dropped (encoded).
#  7. R-1 (the Jakarta groundwater-zone comparison) stays registered, descriptive, neutral wording.
#  8. jakarta-sinking's gate G-C3 is run under its own spec from the same LiCSBAS download and recorded in
#     that case, not here.
#  9. No exposure figures (people, buildings, industrial land on sinking ground) appear on any page until
#     a dated amendment adds an exposure check, written before any exposure number is computed.
# 10. GNSS supplied later by partners (InaCORS, VNGEONET, PAGeNet or others) enters G-S3 as a separate dated
#     clause under the same pass marks; it never replaces or re-selects the stations named below.
# 11. Only phase-1 sites decide a check. Phase-2 sites are measured and shown, clause by clause, deciding nothing.

# ══ THE PRE-REGISTRATION: sites, definitions, checks and pass marks ══════════════════════════════
# For cases/sinking-cities/pipeline/config.py (slug sinking, base /sinking). Merged 2026-09-26 from two
# independent drafts (method-first, risk-first) by an adversarial reviewer. The orchestrator commits it
# under the owner's standing instruction ("you set pass marks and commit them before comparisons; I
# review later; changes after results are dated amendments") BEFORE any interferogram is inverted and
# before any velocity is estimated, mapped or compared. Nothing below may change after a result; a
# change is a dated amendment recorded in the check's record and on the pages. Bug fixes are disclosed
# the same way.
#
# Question: how fast is the ground sinking under twelve ASEAN cities and deltas, is it speeding up or
# slowing down, can an open satellite-only monitor keep that measurement current every 12 days, and
# where can it not?
#
# How this case could fool itself, and the check that exposes each risk:
#   decorrelated land    paddy, orchards and ponds leave only built-up cells ............. G-S1
#   reference point      a relative field's level is set where it is referenced ......... G-S2
#   thin validation      GNSS is missing, co-located, or ends in 2021 at most sites ....... G-S3
#   one look direction   a one-geometry vertical assumes no horizontal motion ............ G-S4 (a)
#   Sentinel-1B gap      tracks were thin or broken from 2022 to April 2025 ............... G-S4 (b)
#   processing chain     LiCSAR and HyP3 differ in unwrapping, DEM and multilooking ...... G-S5
#   shared inputs        the deposits use the same Sentinel-1 scenes: replication only ... G-S6
#   AI that smooths      a learned correction can remove real sinking with the noise ..... G-S7, G-S8
#   false acceleration   fleet changes and thin years look like rate changes ............. G-S9
#   proxy drivers        no pumping data: drivers may only restate "urban" ............... G-S10
#   one satellite        since 28 June 2026 most tracks rest on Sentinel-1D alone ........ G-S11, G-S12
#
# Measurement only. No check, page or figure says what any government should do. Where our numbers
# differ from an agency's or a published study's, both numbers are given with their period, reference
# and resolution, and no verdict on either.
#
# Background: docs/sinking-cities-data.md (the data report, 26 Sep 2026). The earlier case
# cases/jakarta-sinking holds the deposited Jakarta field and its gates; its G-C3 is scored under its
# own spec, not here.

import math

SEED = 20260926

# ── access (checked 2026-09-26) ─────────────────────────────────────────────────────────────────
# COMET LiCSAR: no account, Open Government Licence v3.0; cite Lazecky & Maghsoudi 2022 (dataset) and
#   Lazecky et al. 2020, Remote Sensing 12:2430 (method); "contains modified Copernicus Sentinel data".
# NASA Earthdata: ACCESS EXISTS. EARTHDATA_TOKEN is in the repo .env (JWT issued 2026-08-29 13:46 UTC,
#   expires 2026-10-28 13:46 UTC; only these two claims were decoded). ASF HyP3 GET /user on
#   2026-09-26: application_status APPROVED, remaining_credits 8000, no job submitted. The same login
#   gives Sentinel-1 SLC downloads, NISAR GUNW (from mid-June 2026) and ARIA GUNW. HyP3 jobs are
#   publicly visible and their links expire after 14 days (data report, section 3). The data report's
#   "register an account" advice (Summary, sections 3 and 11) predates this check.
# LiCSBAS: GPL-3.0, commit a145e6c (2026-07-17) at cases/jakarta-sinking/tools/LiCSBAS.

# ── periods ─────────────────────────────────────────────────────────────────────────────────────
HISTORY = ("2017-01-01", "2025-12-31")      # whole years; 128A and 26A start Mar 2017; ends before 1D (2026-04-21)
DENSE_ERA = ("2017-01-01", "2021-12-22")    # Sentinel-1A + 1B; 1B's last scene at our sites 2021-12-22
ONE_SAT_ERA = ("2022-01-01", "2025-04-12")  # after 1B, before 1C's first scene (2025-04-13)
MONITOR_STACK_START = "2024-01-01"          # every track's HyP3 monitor stack starts here (G-S5 (b), UPDATE_RULE)
MONITOR_START = "2026-01-01"                # updates are scored from the day the monitor goes live, logged
NISAR_WINDOW = ("2026-07-01", "2027-06-30")
FLEET_DATES = {"s1b_last": "2021-12-22", "s1c_first": "2025-04-13", "s1d_first": "2026-04-21",
               "s1a_last": "2026-06-28"}    # at our sites (report section 3); rice-asean uses 2026-06-30 for 1A
THIN_YEAR_SCENES = 20                        # a track-year with fewer scenes is thin
GAP_YEAR_SCENES = 6                          # a track-year with fewer scenes is a gap year
PHASE1 = ("jakarta", "semarang_demak", "hcmc", "mekong", "bangkok", "manila")
PHASE2 = ("pekalongan", "surabaya", "bandung", "hanoi", "phnom_penh", "yangon")

# ── grids and masks ─────────────────────────────────────────────────────────────────────────────
GRID_DEG = 0.001          # analysis cell (~110 m), EPSG:4326, the jakarta-sinking grid; HyP3 80 m averaged into it
CMP_DEG = 0.005           # comparison cell (~550 m) = median of its valid analysis cells, if >= 20% are valid
CMP_MIN_VALID = 0.20
BUILT_MIN_FRAC = 0.20     # built-up cell: GHSL GHS-BUILT-S R2023A E2020 3 arcsec (CC BY 4.0), built surface >= 20%
                          # of the cell after area-weighted resampling; fixed at 2020 for every window
FARMLAND_CLASSES = {"water": 1, "flooded_vegetation": 4, "crops": 5}   # Impact Observatory 10 m 2020, cell majority
REF_DISC_KM = 1.0
REF_MIN_CELLS = 20
DISC_MIN_STATION_KM = 3.0 # a stable disc's centre must lie >= 3 km from every named station with a usable record
DISC_MIN_PAIR_KM = 5.0    # a site's discs must lie >= 5 km apart, or G-S2 compares a place with itself
COLOCATED_KM = 1.0        # stations closer than this are one location (NGL DataHoldings positions)
STATION_RADIUS_M = 250    # InSAR at a station = median of valid analysis cells within 250 m
STATION_MIN_CELLS = 5
CLIP_PAD_DEG = 0.02       # processing clip = smallest box holding the bbox, every disc and every named station, padded

# ── processing (fixed; nothing here is tuned on a result) ───────────────────────────────────────
# Chain per track: LiCSAR + LiCSBAS if (1) one LiCSAR frame covers the site's bbox, (2) its last
# interferogram is on or after 2025-12-31, and (3) GACOS (sltd.geo.tif) exists for >= 90% of its
# epochs in HISTORY; otherwise ASF HyP3 + MintPy for the whole HISTORY. One chain per track, never
# spliced. SITES[...]["chain"] is the rule's expected result; the builder confirms it from the frame
# listings before processing and records any difference. Two tracks of one geometry: the one with more
# scenes in HISTORY is used, the other shown beside. The monitor (UPDATE_RULE) runs HyP3 on every track.
PROCESSING = {
    "pairs": "every chain drops pairs shorter than 12 days (6- and 7-day pairs); 12-day pairs are kept",
    "licsbas": {
        "commit": "a145e6c",
        "steps": ("02 from clipped windows by HTTP range reads (own fetcher, LiCSBAS folder layout)",
                  "03 GACOS (LiCSAR sltd.geo.tif); LiCSBAS removes interferograms without GACOS",
                  "11", "12", "13", "14", "15"),
        "step11": {"c": 0.05, "u": 0.3, "minbtemp_days": 11},     # defaults; minbtemp 11 drops pairs <= 11 days
        "step12": {"loop_thre_rad": 1.5, "nullify": False},       # default; --nullify only inside G-S8
        "step13": {"inv_alg": "LS", "gamma": 1e-4, "mem_size_mb": 400, "n_para": 2},
        "step15": {"c": 0.05, "u": 1.5, "v": 100, "T": 1, "g": 10, "s": 5, "i": 50, "l": 5, "r": 2,
                   "noautoadjust": True},                         # the C-band defaults, auto-adjust off
        "step16": None,                                           # no spatial filter, no deramp
        "reference": "LiCSBAS's automatic reference (13ref.txt / step 120) is never used; see REFERENCE_RULE",
    },
    "hyp3": {"job": "INSAR_ISCE_MULTI_BURST", "looks": "20x4 (80 m)", "apply_water_mask": False,
             "bursts": "every burst intersecting the processing clip",
             "network": "each date paired with its 3 nearest earlier dates on the track that are >= 12 days before it"},
    "mintpy": {"troposphericDelay": "GACOS if LiCSAR's per-date GACOS exists for >= 90% of the stack's epochs on "
                                    "that track (resampled from LiCSAR's geometry); epochs without it are then "
                                    "dropped; below 90% no epoch is corrected and the stack is flagged",
               "deramp": "no", "topographicResidual": "no", "minTempCoh": 0.70,
               "unwrapError": "no; interferograms whose loop-closure RMS exceeds 1.5 rad are dropped by LiCSBAS "
                              "step 12's rule applied to the HyP3 stack, so both chains drop bad pairs alike",
               "reference": "see REFERENCE_RULE"},
    "nisar": "GUNW (L-band) from ASF, inverted with MintPy as above, no GACOS; the product's ionosphere layer "
             "applied where it exists, epochs without it counted",
}

# ── common definitions (every check uses these unless it says otherwise) ────────────────────────
# velocity     per analysis cell, least squares on the displacement series inside the window, t in
#              decimal years, mm/yr. Window >= 3 years: c + v t + annual + semi-annual, >= 40 dates.
#              2-3 years: c + v t + annual, >= 30 dates. 1-2 years: c + v t + annual, >= 20 dates.
#              Sign: vertical negative = sinking; LOS positive = towards the satellite.
# gap years    a track with a gap year inside a window does not enter that window's two-geometry
#              vertical; the other geometry's one-look vertical is used. Both with a gap year: the
#              geometry with more dates in the window, flagged "network break".
# vertical     both geometries valid in the window and neither with a gap year: solve [E_a U_a; E_d U_d]
#              [v_e; v_u] = [v_a; v_d] with each stack's LOS unit vector (LiCSAR E/U files; HyP3 look
#              vectors), north ignored. Otherwise one-look vertical v_u = v_los / U, labelled "one-look
#              vertical (assumes no horizontal motion)" on every map, table and figure that uses it. A
#              window's site-rate field = its decomposed vertical where it exists, one-look elsewhere, by
#              the gap-year rule applied to that window; with no window named, HISTORY's.
# valid cell   passes its chain's masks (PROCESSING), is on land (Natural Earth 10 m coastline) and
#              meets the window rule.
# site rate    over the site's built-up valid cells of the HISTORY site-rate field: the median vertical
#              velocity (labelled with its reference), p10 (the fastest-sinking tenth), the
#              reference-free contrast p10 - median, and the share of built-up land sinking faster than
#              10 mm/yr relative to the reference. Published only if the site's G-S1 share is >= 0.40;
#              otherwise "not enough coverage" with the share.
# records      every site and clause result is recorded as "<check>/<site or clause>" with its own
#              status by OUTCOME_STATUS and shown on that site's page; a check-level result never
#              replaces a site line.
# AGG          check-level rule for per-site checks: n = phase-1 sites testable for the check. Agrees if
#              at least n - 1 sites agree and none disagrees; disagrees if 2 or more disagree; else
#              inconclusive; not testable if n < 3 (pending if the missing sites only wait for data).
# phases       only phase-1 sites decide a check. Phase-2 sites are scored by the same site rule when
#              processed and recorded as a separate phase-2 line under the same id; never pooled.
# outcome      agrees -> pass, disagrees -> fail, inconclusive or not testable -> disclosed, waiting for
#              data -> pending.
VELOCITY_MIN = {"3y": 40, "2y": 30, "1y": 20}     # dates a window needs, by length tier

REFERENCE_RULE = (
    "Each site names its reference discs (radius 1 km) in SITES['reference'], in order; R1 is primary. A disc "
    "is ('stable', name, lon, lat), assumed vertical rate A = 0, or ('tie', station), centred on the station, "
    "with A = that station's GNSS vertical rate by GNSS_RATE_RULE over the same window as the velocity it "
    "references (a tie station that does not cover the window makes that window unreferenced for the site). "
    "After inversion every date of the displacement series is shifted so that the median over the disc's "
    "valid cells equals A times the time since the window start. A disc with fewer than 20 valid cells is "
    "dropped and the next becomes primary. If all are dropped the site is 'unreferenced': only offset-free "
    "statistics are scored for it and no absolute rate is published. Every stable disc lies >= 3 km from every "
    "named station with a usable record and >= 5 km from the site's other discs (require_site enforces both). "
    "Discs were placed from geology, land cover and station positions; no velocity or coherence map of this "
    "case was seen. Disclosed: the drafter knew the Jakarta deposit reads +0.16 cm/yr at Monas and that Kota "
    "Semarang's deposit median is +0.01 cm/yr, so Monas is not R1."
)
GNSS_RATE_RULE = (
    "Daily positions (east, north, up) over the window: NGL IGS20 tenv3 (saved with its download date), or "
    "Susilo et al. 2023's daily *_clean_Noff1site.rneu (IGb14; to 2021-12-31) for the Susilo stations. Least "
    "squares of offset + trend + annual + semi-annual per component, with an offset at each epoch in NGL's "
    "steps file (NGL series only); one pass drops residuals beyond 5 x MAD and refits. A window is usable if "
    "the station's first and last solutions inside it are >= 2.5 years apart and it holds >= 250 daily "
    "solutions. Co-located stations (< 1 km apart) are one location whose rate is the member with the most "
    "solutions in the window; the others are shown beside. IGS20 and IGb14 are not transformed; stated beside."
)

# ── the sites ───────────────────────────────────────────────────────────────────────────────────
# bbox = (west, south, east, north); a site = the land cells of its bbox. GNSS roles:
#   validate      scored in G-S3 (if its window is usable and it is not inside a reference disc)
#   tie           defines a reference disc; enters G-S3 as the pivot, never scored itself
#   beside_only   the site's only usable station: compared beside, decides nothing (no second location)
#   monument_risk may record compaction of its own monument: compared beside, decides nothing
#   short         < 2.5 years inside HISTORY (NGL DataHoldings spans); not scored
#   outside       record ends before 2017
# pub_mm = the published or MIDAS vertical rate as the data report gives it (context only; no check uses it).
SITES = {
    "jakarta": {
        "name": "Jakarta", "country": "Indonesia", "iso3": "IDN", "phase": 1,
        "bbox": (106.55, -6.55, 107.15, -5.95),                 # the jakarta-sinking BBOX
        "tracks": {"98A": 288, "47D": 198},                      # IW SLC scenes Jan 2017 - Sep 2026
        "licsar": {"98A": "098A_09673_121312", "47D": "047D_09652_111009"},
        "chain": {"98A": "licsar", "47D": "licsar"},
        "thin_years": {"47D": (2023,)}, "gap_years": {"47D": (2024,)},
        "gnss": {"CJKT": {"src": "susilo2023", "span": ("2010", "2021"), "pub_mm": -6.4, "role": "validate"},
                 "CTGR": {"src": "susilo2023", "span": ("2010", "2021"), "pub_mm": -2.9, "role": "validate",
                          "note": "Tangerang"},
                 "CBTU": {"src": "susilo2023", "span": ("2010", "2021"), "pub_mm": -0.5, "role": "validate",
                          "note": "Bekasi regency, about 25 km east; not Jakarta"}},
        "reference": (("stable", "Depok, UI campus (Pleistocene fan)", 106.830, -6.365),
                      ("stable", "Monas, central Jakarta", 106.827, -6.175)),
        # draft's third disc (Serpong-BSD, 106.665, -6.300) dropped: 1.0 km from CTGR
        "deposit_primary": "ohenhen2026_java",
        "deposits_beside": ("tay2022", "ohenhen2026_delta:ciliwung", "shirzaei2024"),
        "note": "no GNSS after 2021; the HISTORY vertical is one-look from 98A because 47D has a gap year (2024)",
    },
    "semarang_demak": {
        "name": "Semarang-Demak", "country": "Indonesia", "iso3": "IDN", "phase": 1,
        "bbox": (110.25, -7.10, 110.75, -6.80),
        "tracks": {"127A": 417, "76D": 258},
        "licsar": {"127A": "127A_09749_121312", "76D": "076D_09725_121107"},
        "chain": {"127A": "licsar", "76D": "licsar"},
        "thin_years": {"127A": (2022, 2023)}, "gap_years": {},
        "gnss": {"CSEM": {"src": "susilo2023", "span": ("2010", "2021"), "pub_mm": -0.8, "role": "beside_only",
                          "note": "outside the subsidence bowl; the only station; nothing in Demak"}},
        "reference": (("stable", "Banyumanik uplands", 110.420, -7.065),
                      ("stable", "Gunungpati uplands", 110.370, -7.080),
                      ("stable", "Candisari hills", 110.430, -7.010)),
        "deposit_primary": "ohenhen2026_java", "deposits_beside": (),
    },
    "hcmc": {
        "name": "Ho Chi Minh City", "country": "Viet Nam", "iso3": "VNM", "phase": 1,
        "bbox": (106.45, 10.60, 106.95, 11.00),
        "tracks": {"128A": 288, "18D": 462},
        "licsar": {"128A": None, "18D": "018D_07883_141413"},    # 018D stopped May 2025; 128A not processed
        "chain": {"128A": "hyp3", "18D": "hyp3"},
        "thin_years": {}, "gap_years": {},
        "gnss": {"HCMC": {"src": "ngl", "span": ("2016-04-20", "2019-12-11"), "pub_mm": 1.6, "role": "beside_only",
                          "note": "the three other stations each run less than 1 year"}},
        "reference": (("stable", "Thu Duc terrace", 106.770, 10.850),
                      ("stable", "Hoc Mon terrace", 106.595, 10.885)),
        # draft's Tan Son Nhat disc (106.660, 10.815) dropped: 2.7 km from station HCMC
        "deposit_primary": "dinh_hcmc",
        "deposits_beside": ("tay2022", "ohenhen2026_delta:mekong", "shirzaei2024"),
        "note": "published figures differ by reference frame and area (Tay -16.2 relative median; Shirzaei and "
                "Oelsmann near zero, see DISCLOSED); this case's rate is relative to its discs and says so",
    },
    "mekong": {
        "name": "Mekong Delta (Can Tho - Ca Mau)", "country": "Viet Nam", "iso3": "VNM", "phase": 1,
        "bbox": (104.75, 8.55, 106.35, 10.35),                  # the report's ~1.6 x 1.8 degree region
        "tracks": {"26A": 314, "18D": 445},
        "licsar": {"26A": None, "18D": "018D_07883_141413"},     # reaches 9.81 N only; stopped May 2025
        "chain": {"26A": "hyp3", "18D": "hyp3"},
        "thin_years": {}, "gap_years": {},
        "gnss": {"CTHO": {"src": "ngl", "span": ("2017-06-11", "2021-06-30"), "pub_mm": -53.0, "role": "monument_risk"},
                 "HGAN": {"src": "ngl", "span": ("2018-09-01", "2019-12-14"), "pub_mm": -21.0, "role": "short"},
                 "CMAU": {"src": "ngl", "span": ("2018-09-01", "2019-12-25"), "pub_mm": None, "role": "short"}},
        # no bedrock in the delta: the discs sit on An Giang's hills, 120-150 km from Ca Mau (VERIFY the
        # coordinates on a map before commit; 105.25 E may be Nui Sap rather than Ba The)
        "reference": (("stable", "Ba The / Nui Sap hills, Thoai Son", 105.250, 10.260),
                      ("stable", "Nui Cam, That Son hills", 104.990, 10.500),
                      ("stable", "Hon Dat hills", 104.920, 10.190)),
        "deposit_primary": "ohenhen2026_delta:mekong",
        "deposits_beside": ("dorr2024_mekong", "dorr2026_pilot"),
        "note": "a rate of built-up land, not of the delta: paddy and ponds decorrelate at C-band. A relative "
                "field cannot see sinking shared by the whole region including its reference hills",
    },
    "bangkok": {
        "name": "Bangkok", "country": "Thailand", "iso3": "THA", "phase": 1,
        "bbox": (100.25, 13.45, 100.95, 14.10),
        "tracks": {"172A": 278, "62D": 392},
        "licsar": {"172A": "172A_07686_131012", "62D": "062D_07629_131313"},   # stopped May 2025 / Dec 2024
        "chain": {"172A": "hyp3", "62D": "hyp3"},
        "thin_years": {}, "gap_years": {},
        "gnss": {"CUSV": {"src": "ngl", "span": ("2008-05-26", "2026-09-05"), "pub_mm": -4.1, "role": "tie"},
                 "CUUT": {"src": "ngl", "span": ("2015-10-27", "2022-05-08"), "pub_mm": -4.5, "role": "tie",
                          "note": "co-located with CUSV (same position in DataHoldings): one location, not scored"},
                 "SPK3": {"src": "ngl", "span": ("2017-07-23", "2021-08-19"), "pub_mm": -1.3, "role": "validate",
                          "note": "Samut Prakan, about 20 km south"},
                 "KMIT": {"src": "ngl", "span": ("2024-04-02", "2026-07-16"), "pub_mm": None, "role": "short"}},
        # 94% of the Chao Phraya delta sinks faster than 5 mm/yr (Ohenhen 2026, Nature): no stable disc in
        # the basin, so the level is tied to the longest station
        "reference": (("tie", "CUSV"),),
        "deposit_primary": "ohenhen2026_delta:chaoPhraya",
        "deposits_beside": ("tay2022", "shirzaei2024"),
    },
    "manila": {
        "name": "Metro Manila + Bulacan-Pampanga", "country": "Philippines", "iso3": "PHL", "phase": 1,
        "bbox": (120.45, 14.35, 121.20, 15.20),
        "tracks": {"142A": 202, "32D": 322},
        "licsar": {"142A": ("142A_07606_131313", "142A_07411_111313"), "32D": "032D_07536_111313"},
        "chain": {"142A": "hyp3 (two frames; builder confirms)", "32D": "licsar"},
        "thin_years": {}, "gap_years": {"142A": (2022, 2023, 2024)},
        "gnss": {"PIMO": {"src": "ngl", "span": ("1999-03-15", "2026-09-05"), "pub_mm": -0.7, "role": "tie"},
                 "PTAG": {"src": "ngl", "span": ("2011-01-01", "2026-09-05"), "pub_mm": 2.3, "role": "validate",
                          "note": "PTAG, PTGG and PLU1 are co-located (within 60 m): one location"},
                 "PTGG": {"src": "ngl", "span": ("2015-03-25", "2026-09-05"), "pub_mm": None, "role": "validate",
                          "note": "report: near 0"},
                 "PLU1": {"src": "ngl", "span": ("2016-05-08", "2026-09-05"), "pub_mm": None, "role": "validate",
                          "note": "report: near 0"},
                 "PSRF": {"src": "ngl", "span": ("2014-09-07", "2025-09-13"), "pub_mm": -10.2, "role": "validate",
                          "note": "Bulacan; 666 solutions in all (sparse)"},
                 "PFLO": {"src": "ngl", "span": ("2008-10-05", "2025-09-13"), "pub_mm": 0.9, "role": "validate",
                          "note": "Pampanga; 774 solutions in all (sparse)"}},
        "reference": (("tie", "PIMO"),
                      ("stable", "Antipolo uplands", 121.175, 14.590)),
        # draft's Guadalupe disc (121.030, 14.555) dropped: 2.5 km from the PTAG location
        "deposit_primary": "tay2022", "deposits_beside": (),
        "note": "no deposited field for Bulacan-Pampanga; G-S6 covers Tay's Manila extent only. The HISTORY "
                "vertical is one-look from 32D because 142A has gap years (2022-2024)",
    },
    "pekalongan": {
        "name": "Pekalongan", "country": "Indonesia", "iso3": "IDN", "phase": 2,
        "bbox": (109.50, -7.00, 109.80, -6.80),
        "tracks": {"25A": 236, "76D": 258},
        "licsar": {"25A": "025A_09718_120810", "76D": "076D_09725_121107"},
        "chain": {"25A": "licsar", "76D": "licsar"},
        "thin_years": {"25A": (2022,)}, "gap_years": {},
        "gnss": {"CPKL": {"src": "susilo2023", "span": ("2010", "2021"), "pub_mm": -107.0, "role": "monument_risk"}},
        "reference": (("stable", "southern foothills, Kajen", 109.600, -7.040),
                      ("stable", "southern foothills, Karanganyar", 109.690, -7.050),
                      ("stable", "southern foothills, west", 109.520, -7.020)),
        "deposit_primary": "ohenhen2026_java", "deposits_beside": (),
    },
    "surabaya": {
        "name": "Surabaya-Sidoarjo", "country": "Indonesia", "iso3": "IDN", "phase": 2,
        "bbox": (112.55, -7.60, 112.90, -7.15),
        "tracks": {"54A": 270, "3D": 191},
        "licsar": {"54A": "054A_09773_111213", "3D": "003D_09757_111111"},
        "chain": {"54A": "licsar", "3D": "licsar"},
        "thin_years": {"3D": (2022, 2024)}, "gap_years": {"3D": (2023,)},
        "gnss": {"CSBY": {"src": "ngl", "span": ("2013-09-08", "2026-09-05"), "pub_mm": -0.9, "role": "beside_only",
                          "note": "Susilo gives -2.2"}},
        "reference": (("stable", "western hills, Lakarsantri", 112.640, -7.300),
                      ("stable", "Gresik hills, Kebomas", 112.620, -7.170),
                      ("stable", "Menganti ridge", 112.590, -7.290)),
        "deposit_primary": "ohenhen2026_java", "deposits_beside": ("ohenhen2026_delta:brantas",),
        "note": "published rates for Surabaya differ widely (Chaussard 2013, Ohenhen 2026, Sidiq 2025); stated as numbers",
    },
    "bandung": {
        "name": "Bandung", "country": "Indonesia", "iso3": "IDN", "phase": 2,
        "bbox": (107.45, -7.10, 107.80, -6.85),
        "tracks": {"98A": 290, "149D": 263},
        "licsar": {"98A": "098A_09673_121312", "149D": "149D_09700_081210"},
        "chain": {"98A": "licsar", "149D": "licsar"},
        "thin_years": {}, "gap_years": {},
        "gnss": {"ITB1": {"src": "ngl", "span": ("2007-11-28", "2011-03-10"), "pub_mm": -7.1, "role": "outside"},
                 "CLBG": {"src": "ngl", "span": ("2008-11-19", "2010-01-03"), "pub_mm": None, "role": "outside"}},
        "reference": (("stable", "Dago uplands", 107.625, -6.865),
                      ("stable", "Cimahi northern uplands", 107.540, -6.860),
                      ("stable", "Cileunyi-Jatinangor rim", 107.760, -6.930)),
        "deposit_primary": "ohenhen2026_java", "deposits_beside": ("achmad2026_bandung",),
    },
    "hanoi": {
        "name": "Hanoi", "country": "Viet Nam", "iso3": "VNM", "phase": 2,
        "bbox": (105.65, 20.85, 106.05, 21.20),
        "tracks": {"128A": 280, "91D": 290},
        "licsar": {"128A": "128A_06962_131311", "91D": "091D_06853_131313"},   # 128A sparse, stopped Mar 2023
        "chain": {"128A": "hyp3", "91D": "licsar"},
        "thin_years": {}, "gap_years": {},
        "gnss": {"JNAV": {"src": "ngl", "span": ("2014-01-07", "2026-09-05"), "pub_mm": 0.2, "role": "tie"},
                 "HN_0": {"src": "ngl", "span": ("2016-05-10", "2019-09-30"), "pub_mm": -29.9, "role": "validate"},
                 "HNOI": {"src": "ngl", "span": ("2019-11-12", "2021-06-27"), "pub_mm": -7.5, "role": "short"},
                 "HUMG": {"src": "ngl", "span": ("2024-01-01", "2026-09-05"), "pub_mm": -2.3, "role": "short"}},
        "reference": (("tie", "JNAV"),
                      ("stable", "Soc Son hills", 105.850, 21.260),
                      ("stable", "Chuong My hills", 105.690, 20.880)),
        "deposit_primary": None, "deposits_beside": (),
        "note": "no open velocity grid; Ohenhen 2026's Red River grid stops at 20.84 N",
    },
    "phnom_penh": {
        "name": "Phnom Penh", "country": "Cambodia", "iso3": "KHM", "phase": 2,
        "bbox": (104.75, 11.40, 105.10, 11.75),
        "tracks": {"26A": 426, "18D": 462, "91D": 368},
        "licsar": {"26A": None, "18D": "018D_07883_141413", "91D": "091D_07853_131313"},
        "chain": {"26A": "hyp3", "18D": "hyp3"},    # 91D fails the GACOS rule; 18D has more scenes
        "thin_years": {}, "gap_years": {},
        "gnss": {"PENH": {"src": "ngl", "span": ("1998-11-19", "2009-10-10"), "pub_mm": None, "role": "outside"},
                 "GR25": {"src": "ngl", "span": ("2017-04-27", "2017-07-27"), "pub_mm": None, "role": "short"}},
        "reference": (),   # NOT YET NAMED: fix from geology before this site is processed (require_site refuses)
        "deposit_primary": "ohenhen2026_delta:mekong", "deposits_beside": (),
        "note": "no dedicated study found; whether Ohenhen's Mekong grid has valid cells here is not known",
    },
    "yangon": {
        "name": "Yangon", "country": "Myanmar", "iso3": "MMR", "phase": 2,
        "bbox": (95.95, 16.70, 96.35, 17.10),
        "tracks": {"143A": 422, "33D": 311},
        "licsar": {"143A": "143A_07274_171614", "33D": "033D_07310_141216"},   # 143A stopped Feb 2024
        "chain": {"143A": "hyp3", "33D": "licsar"},
        "thin_years": {}, "gap_years": {"33D": (2017,)},
        "gnss": {"YANG": {"src": "ngl", "span": ("2024-09-08", "2025-09-13"), "pub_mm": None, "role": "short"},
                 "NGYA": {"src": "ngl", "span": ("2019-09-15", "2019-09-21"), "pub_mm": None, "role": "short"}},
        "reference": (("stable", "Shwedagon ridge", 96.149, 16.798),
                      ("stable", "Mingaladon ridge", 96.135, 16.905)),
        # draft's Hlaing disc (96.135, 16.830) dropped: 3.9 km from Shwedagon
        "deposit_primary": "ohenhen2026_delta:irrawaddy",
        "deposits_beside": ("tay2022", "shirzaei2024"),
    },
}

# ══ DATED AMENDMENTS (each replaces an entry above; the original stays in `was`) ═══════════════════
# Applied to SITES at import, so every script sees the amended value. Each was made before the step in
# `before`. The four reference-area entries follow orchestrator decision 5: discs that failed the land-cover check
# (decisions.B1/B1a) are replaced by candidates chosen from land cover and terrain only; no velocity, coherence or
# interferogram of this case was seen for any of these sites. Candidates and their cell counts: data/disc_proposals.json.
# The chain entry of 2026-11-24 is decisions.B7, approved by the owner; it was made after Semarang-Demak's registered
# history gave up and after its 2024-2026 HyP3 rates were seen, as B7 discloses.
AMENDMENTS = [
    {"date": "2026-09-26", "site": "mekong", "field": "reference",
     "before": "any Mekong Delta interferogram was processed",
     "was": SITES["mekong"]["reference"],
     "now": (("stable", "Ba The hill, Oc Eo", 105.150, 10.250),
             ("stable", "Nui Cam, That Son hills", 104.990, 10.500),
             ("stable", "Hon Me hill, Hon Dat", 104.890, 10.110)),
     "why": ("Two reference areas failed the land-cover check: the first was 80% cropland with a median height of 2 m "
             "(its coordinates missed the hill it was named for), the third 69% cropland. Each is replaced by the "
             "nearest named granite hill that passes: Ba The at Oc Eo (190 stable cells, 2% cropland, 118 m of "
             "relief) and Hon Me at Hon Dat (175 stable cells, 16% cropland, 117 m). Nui Cam passed and stays.")},
    {"date": "2026-09-26", "site": "pekalongan", "field": "reference",
     "before": "any Pekalongan interferogram was processed",
     "was": SITES["pekalongan"]["reference"],
     "now": (("stable", "southern foothills, Rogoselo", 109.640, -7.040),
             ("stable", "southern foothills, Karanganyar", 109.690, -7.050),
             ("stable", "southern foothills, Kesesi", 109.505, -7.040)),
     "why": ("Two reference areas failed the land-cover check (71% and 82% cropland). They are replaced by foothill "
             "areas on the same southern slope that pass: Rogoselo (238 stable cells, 7% cropland; 5.6 km from the "
             "Karanganyar area, above the 5 km floor) and Kesesi (256 stable cells, no cropland). Karanganyar "
             "passed and stays.")},
    {"date": "2026-09-26", "site": "hanoi", "field": "reference",
     "before": "any Hanoi interferogram was processed",
     "was": SITES["hanoi"]["reference"],
     "now": (("tie", "JNAV"),
             ("stable", "Soc Son hills", 105.850, 21.260),
             ("stable", "Luong Son foothills, Lien Son", 105.620, 20.830)),
     "why": ("The Chuong My area failed the land-cover check (90% cropland or water). It is replaced by the foothills "
             "at Lien Son, 3.8 km outside the site's box at the edge of the Luong Son hills (238 of 272 cells stable, "
             "12% cropland, 23 m of relief). Candidates inside the city were passed over: flat built-up ground in "
             "Hanoi is what the case measures, not a stable reference.")},
    {"date": "2026-09-26", "site": "phnom_penh", "field": "reference",
     "before": "any Phnom Penh interferogram was processed (a phase-2 site; it decides no check)",
     "was": SITES["phnom_penh"]["reference"],
     "now": (("stable", "Ponsang upland, Prek Pnov", 104.760, 11.650),
             ("stable", "Chaom Chau terrace, Pou Senchey", 104.825, 11.535),
             ("stable", "Phnom Tamao hills, Bati", 104.790, 11.315)),
     "why": ("The site had no reference areas. These three pass the land-cover check (249, 256 and 256 of 256 cells "
             "stable; checked with decisions.B1 on 2026-09-26, results not in data/disc_proposals.json). "
             "The Phnom Tamao hills are bedrock 9.5 km south of the site's box. The Chaom Chau area is built-up "
             "terrace ground, the weakest of the three: if it moves, the check that compares reference areas with "
             "each other (G-S2) shows it.")},
    {"date": "2026-11-24", "site": "semarang_demak", "field": "chain",
     "before": "any HyP3 HISTORY pair was ordered for Semarang-Demak",
     "was": SITES["semarang_demak"]["chain"],
     "now": {"127A": "hyp3", "76D": "hyp3"},
     "why": ("decisions.B7, approved by the owner on 2026-11-24. The registered LiCSAR + LiCSBAS history gave up on both "
             "tracks: LiCSBAS's final masking step kept 1 of 114,991 pixels on 127A and 1 of 134,972 on 76D under the "
             "fixed settings. The 2017-2025 history is measured again through HyP3 + MintPy, the route Pekalongan 76D "
             "takes; the registered result stays in the record and every check line scored on it stays, with the new "
             "chain's result beside it.")},
]
for _a in AMENDMENTS:
    SITES[_a["site"]][_a["field"]] = _a["now"]

# 2026-10-28, amends PROCESSING["mintpy"]["unwrapError"] for HyP3 stacks (decisions.B6a), made after the first
# Semarang-Demak loop check and before any MintPy inversion: a loop's misclosure counts only pixels whose HyP3
# coherence is at least this in all three pairs. MintPy's default coherence cut (networkInversion.maskThreshold).
HYP3_LOOP_MIN_COH = 0.4

# 2026-10-28, amends PROCESSING["mintpy"] for HyP3 stacks (decisions.B6b), made after Surabaya's ascending stack showed
# steps along two burst seams and before any seam was removed or any rate combined across two geometries: one rate
# offset per radar burst is measured across the burst seams and removed (burst_seams.py).
BURST_SEAMS = {"bin_m": 160, "half_window_m": 4000, "search_step_m": 80, "min_bins_side": 5, "min_px_bin": 20}

# 2026-11-24, amends G-S5's LiCSAR + LiCSBAS side (decisions.B8), made after the first run of it was seen (Jakarta 98A:
# every pixel masked) and before the second: G-S5's runs without weather correction keep LiCSBAS step 03's blank pixels
# (either date's GACOS map without a value, or a phase of zero) and subtract no delay (gs5_gacosmask.py).
GS5_KEEP_GACOS_MASK = True

# Station positions (lon, lat): NGL DataHoldings.txt (server copy of 25 Sep 2026) and the Susilo 2023
# files. Positions, spans and solution counts only; no position series was read.
GNSS_COORDS = {
    "CJKT": (106.8845, -6.1101), "CTGR": (106.6638, -6.2908), "CBTU": (107.0964, -6.3083),
    "CSEM": (110.3769, -6.9873), "CPKL": (109.6694, -6.8870), "CSBY": (112.7244, -7.3343),
    "HCMC": (106.6828, 10.8063), "CTHO": (105.7144, 10.0988), "HGAN": (105.5257, 9.6624), "CMAU": (105.1337, 9.1578),
    "CUSV": (100.5339, 13.7359), "CUUT": (100.5339, 13.7360), "SPK3": (100.5766, 13.5537), "KMIT": (100.7724, 13.7278),
    "PIMO": (121.0777, 14.6357), "PTAG": (121.0408, 14.5354), "PTGG": (121.0413, 14.5354), "PLU1": (121.0407, 14.5354),
    "PSRF": (120.9276, 14.9819), "PFLO": (120.4994, 14.9829),
    "JNAV": (105.8439, 21.0046), "HN_0": (105.7674, 20.9628), "HNOI": (105.7240, 20.9576), "HUMG": (105.7735, 21.0718),
    "ITB1": (107.6120, -6.8915), "CLBG": (107.6156, -6.8244), "PENH": (104.9176, 11.5738), "GR25": (104.8858, 11.5170),
    "YANG": (96.1239, 16.9737), "NGYA": (96.1239, 16.9737),
}

# ── deposits: comparators only ──────────────────────────────────────────────────────────────────
# No deposit is ever an input to this case's processing: not to masks, reference choice, AI training,
# tuning or early stopping. Share-alike data (Dorr 2024) never enter a published layer.
DEPOSITS = {
    "ohenhen2026_java": {"cite": "Ohenhen et al. 2026, Sci. Adv. 12(15):eaec0172",
                         "data": "Zenodo 15786357 (doi:10.5281/zenodo.15786356), Java_VLM_EW.csv", "licence": "CC BY 4.0",
                         "period": ("2017-01-01", "2023-12-31"), "quantity": "vertical_decomposed",
                         "frame": "IGS14 via 10 GNSS stations", "form": "points ~75 m; duplicate coordinates averaged; cm/yr"},
    "ohenhen2026_delta": {"cite": "Ohenhen et al. 2026, Nature 649:894", "data": "Zenodo 18092985", "licence": "CC BY 4.0",
                          "period": ("2014-01-01", "2023-12-31"), "quantity": "vertical_decomposed",
                          "frame": "IGS14 (Irrawaddy not tied to GNSS)", "form": "1 km grids",
                          "grids": {"mekong": "mekong_vlm.tif", "chaoPhraya": "chaoPhraya_vlm.tif",
                                    "irrawaddy": "irrawaddy_vlm.tif", "ciliwung": "ciliwung_vlm.tif",
                                    "brantas": "brantas_vlm.tif"}},
    "tay2022": {"cite": "Tay et al. 2022, Nat. Sustain. 5:1049", "data": "DR-NTU doi:10.21979/N9/GPVX0F",
                "licence": "CC BY-NC 4.0", "period": ("2014-10-01", "2020-04-30"),
                "quantity": "vertical_one_track",   # the dataset README: LOS projected to the vertical, one track
                "frame": "relative to a reference point, linear phase deramping",
                "tracks": {"jakarta": "98A", "bangkok": "62D", "hcmc": "18D", "manila": "32D", "yangon": "33D"}},
    "dinh_hcmc": {"cite": "Ho Tong Minh / Dinh", "data": "Zenodo 5497723", "licence": "CC BY 4.0",
                  "period": ("2014-01-01", "2020-12-31"), "quantity": "vertical_decomposed", "form": "50 m grid (and east-west)"},
    "dorr2024_mekong": {"cite": "Dorr, Schenk & Hinz 2024, IEEE JSTARS", "data": "KIT RADAR4KIT doi:10.35097/YYpQiWnfZaqMVybS",
                        "licence": "CC BY-NC-SA 4.0", "period": ("2017-01-01", "2022-12-31"), "use": "comparator only"},
    "dorr2026_pilot": {"cite": "Dorr 2026 Mekong pilot site", "data": "Zenodo 18800032", "licence": "CC BY 4.0",
                       "form": "levelling, extensometer, wells (points)"},
    "achmad2026_bandung": {"cite": "Achmad et al. 2026 (no paper linked)", "data": "doi:10.5281/zenodo.22275256",
                           "licence": "CC BY-NC 4.0", "period": ("2018-01-01", "2024-12-31"), "form": "MintPy velocity"},
    "shirzaei2024": {"cite": "Shirzaei et al. 2024", "data": "doi:10.7294/25864435", "licence": "CC0",
                     "period": None, "form": "points, IGS14; period not stated, so beside only"},
}
BESIDE_ONLY = ("oelsmann2026 (coastal segments, not maps)", "zenodo19456870 (Jakarta raster 2016-2024; method unclear)",
               "davydzenka2024 (machine-learning prediction, ~1 km)", "herrera-garcia2021 (susceptibility classes)",
               "ohenhen2026 Table S2 (district statistics, R-4)")

# ── the 12-day update (fixed here; G-S12 scores it) ─────────────────────────────────────────────
UPDATE_RULE = {
    "trigger": "each new Sentinel-1 scene on a site's tracks, found by a daily ASF search on the research VM; the "
               "date the search first lists it is logged as its appearance date",
    "pairs": "the new date with its 3 nearest earlier dates >= 12 days before it, HyP3 settings in PROCESSING",
    "inversion": "MintPy over the trailing 24 months of the track's HyP3 stack, reference by REFERENCE_RULE",
    "issued": "per cell, displacement at the new date and the 12-month LOS velocity ending on it; per site, the "
              "median and p10 of the 12-month one-look vertical over built-up valid cells; committed with a timestamp",
    "deadline_days": 7,
    "revision": "180 days after the new date, the same 12-month window re-estimated by the same method from every "
                "interferogram then available",
}

# ── held out from every learned step (never used to train, tune, choose or stop one) ────────────
AI_HELDOUT_ORBITS = (98, 62, 32, 91)          # whole relative orbits: one date's weather crosses neighbouring frames
AI_HELDOUT_FRAMES = ("098A_09673_121312",     # Jakarta: CJKT, CTGR, CBTU (to 2021)
                     "062D_07629_131313",     # Bangkok: CUSV/CUUT (tie), SPK3
                     "032D_07536_111313",     # Manila: PIMO (tie), PTAG location, PSRF, PFLO
                     "091D_06853_131313")     # Hanoi: JNAV (tie), HN_0
AI_HELDOUT_STATIONS = ("CJKT", "CTGR", "CBTU", "CUSV", "CUUT", "SPK3", "PIMO", "PTAG", "PTGG", "PLU1",
                       "PSRF", "PFLO", "JNAV", "HN_0")

# ── driver attribution inputs (G-S10) ───────────────────────────────────────────────────────────
DRIVER_FEATURES = {
    "null": ("terrain_elev_gedtm30_median", "terrain_relief_gedtm30_p90_p10_1km",   # GEDTM30 terrain, not GLO-30
             "coast_km_naturalearth10m", "built_frac_ghsl_2020"),                     # setting and urban density
    "drivers": ("bldg_volume_2016", "bldg_volume_change_2016_2023",                   # Open Buildings 2.5D Temporal
                "io_built_gain_2017_2023", "io_crops_to_built_2017_2023",             # Impact Observatory 10 m
                "io_flooded_veg_to_built_2017_2023", "io_water_to_built_2017_2023",
                "osm_industrial_share_1km",                                            # OSM landuse=industrial (ODbL)
                "pop_density_worldpop_2020"),                                          # WorldPop R2025A
}
# No public, comparable groundwater-use layer exists for any phase-1 country (data report, section 6).
# Groundwater enters only through proxies, and the pages say so. Groundwater-rule areas are NOT a
# feature: they are country- or province-wide (a location identifier), missing for Viet Nam, and
# Jakarta's ban (1 Aug 2023) postdates most of the target window.
DRIVER_LGBM = {"objective": "regression", "n_estimators": 400, "learning_rate": 0.05, "num_leaves": 15,
               "min_data_in_leaf": 50, "feature_fraction": 0.8, "bagging_fraction": 0.8, "bagging_freq": 1,
               "lambda_l2": 1.0, "seed": SEED, "deterministic": True, "num_threads": 2, "verbose": -1}

# ── the checks, with pass marks ─────────────────────────────────────────────────────────────────
GATES = [
    {"id": "G-S1", "name": "Built-up land is measured; farmland is reported, not assumed",
     "threshold": {
         "agree_share": 0.60,     # a site rate should rest on most of the built-up land it describes
         "disagree_share": 0.40,  # below this the map has more gaps than measurements; the rate is withheld
         "built_min_frac": 0.20,  # judgement: keeps urban fabric, drops paddy (GHSL 2020)
     },
     "rule": "per phase-1 site, the share of its built-up land cells holding a valid HISTORY vertical rate "
             "(decomposed or one-look). A site agrees if >= 0.60, disagrees if < 0.40, else inconclusive. "
             "Check-level: AGG. Beside, deciding nothing: the valid share of Impact Observatory 2020 crops, flooded "
             "vegetation and water cells and of all land, per site (for the Mekong always printed next to its "
             "built-up share), and the share with a decomposed rate. No rate is stated for land that is not "
             "covered; the Mekong's rate is labelled a rate of built-up land."},

    {"id": "G-S2", "name": "The site rate does not hinge on the reference point",
     "threshold": {
         "agree_mm": 2.0,         # keeps the reference's share well under G-S3's 5 mm/yr vertical tolerance
         "disagree_mm": 5.0,      # at G-S3's tolerance the reference alone could decide a GNSS comparison
         "min_disc_cells": 20,    # fewer and one cell's noise moves the disc median
         "min_discs": 2,          # a spread needs two references
     },
     "rule": "on the HISTORY site-rate field, for every pair (Ri, Rj) of the site's discs that hold >= 20 valid "
             "cells: D_ij = |(median v in Ri - median v in Rj) - (A_i - A_j)|, A = each disc's assumed rate "
             "(REFERENCE_RULE). D_ij is how far every rate at the site moves if the map is re-referenced from one "
             "disc to the other. A site agrees if max D_ij <= 2.0 mm/yr; disagrees if max D_ij > 5.0; else "
             "inconclusive; not testable with fewer than 2 valid discs. Check-level: AGG. The published median "
             "uses R1 and prints max D_ij beside it."},

    {"id": "G-S3", "name": "InSAR agrees with GNSS where two or more GNSS locations exist",
     "threshold": {
         "agree_los_mm": 4.0,        # the Jakarta case's 5.0 mm/yr vertical tolerance x cos 37 deg (mid-swath)
         "disagree_los_mm": 8.0,     # twice the agree line leaves an inconclusive band
         "min_window_years": 2.5,    # shortest span over which an annual cycle stops biasing a rate (Blewitt & Lavallee 2002)
         "min_daily": 250,           # keeps the sparse Bulacan and Pampanga stations (666 and 774 solutions in all)
         "radius_m": 250,            # the Jakarta case's station neighbourhood
         "min_cells": 5,             # of about 16 analysis cells inside 250 m
         "min_locations": 2,         # a differential test needs a second location (the tie counts)
         "site_agree_share": 0.667,  # two thirds of a site's station-track comparisons, and none disagreeing
         "site_disagree_share": 0.334,  # more than a third disagreeing
     },
     "rule": "per phase-1 site and per track of its HISTORY chain. Locations: named stations with role validate "
             "or tie, merged when < 1 km apart (GNSS_RATE_RULE). Scored locations: validate stations with a usable "
             "window that do not fall inside any reference disc. Window per location and track: the station's "
             "solutions intersected with the track's epochs and HISTORY, cut to the longest stretch with no gap "
             "year on the track. InSAR: the LOS rate (median of valid analysis cells within 250 m, >= 5 cells) "
             "refitted on that window by the velocity definition. GNSS: east, north and up rates by GNSS_RATE_RULE "
             "on the same window, projected on the track's LOS unit vector at the station. e = InSAR - GNSS. "
             "Differential: d_i = e_i - mean of e_j over the site's other locations on that track (a tie location "
             "enters the mean, never scored), which removes the reference level and the plate motion common to "
             "the site. A station-track agrees if |d_i| <= 4.0 mm/yr, disagrees if > 8.0, else inconclusive. A "
             "site is testable with >= 2 locations of which >= 1 is scored. It agrees if at least two thirds of "
             "its station-track comparisons agree and none disagrees; disagrees if more than one third disagree; "
             "else inconclusive. Check-level: AGG (expected testable: Jakarta 2017-2021, Bangkok, Manila). Beside, "
             "deciding nothing: the absolute comparison of the site-rate vertical with GNSS up (tolerance max(5.0, "
             "0.15 x |GNSS|) mm/yr); the published whole-record rates; single-location sites (CSEM, HCMC, CSBY) and "
             "monument_risk stations (CTHO, CPKL) by the absolute comparison, each labelled with what it measures "
             "(a GNSS monument may compact; InSAR on piled buildings misses shallow compaction, Minderhoud, "
             "Shirzaei & Teatini 2025). After 2021 no Java site has independent validation, and the pages say so."},

    {"id": "G-S4", "name": "The two viewing directions agree, in the dense years and the one-satellite years",
     "threshold": {
         "agree_mad_mm": 5.0,        # typical cell differs by less than the vertical GNSS tolerance
         "disagree_mad_mm": 10.0,    # twice that tolerance
         "agree_r": 0.70,            # the Jakarta case's pixelwise mark (GATE_INSAR_CORR)
         "disagree_r": 0.40,         # judgement: below this the patterns do not correspond
         "min_range_mm": 10.0,       # below this contrast r measures noise; MAD alone decides
         "min_cells": 200,           # comparison cells; fewer and one bowl decides r
         "worsen_agree_mm": 2.0,     # sparse sampling may add less than half the vertical tolerance
         "worsen_disagree_mm": 5.0,  # sparse sampling adding the whole tolerance
         "min_whole_years": 2,       # shortest window the velocity tiers allow for this comparison
     },
     "rule": "(a) dense years: the longest run of whole calendar years in 2017-2021 with no gap year on either "
             "track (the window ends 2021-12-22). Per site, each geometry's HISTORY-chain stack refitted on the "
             "window, turned into a one-look vertical, both referenced to the same primary disc, aggregated to "
             "CMP_DEG over built-up comparison cells valid in both. MAD = median |asc - desc|; r = Pearson; range "
             "= p90 - p10 of (asc + desc) / 2. Agrees if MAD <= 5.0 AND (r >= 0.70 OR range < 10); disagrees if MAD "
             "> 10.0 OR (range >= 10 AND r < 0.40); else inconclusive; not testable under 2 whole years or 200 "
             "common cells. (b) one-satellite years: W = the longest run of whole calendar years inside 2022-2024 "
             "with no gap year on either track, extended to 2025-04-12 if it holds 2024; baseline Bw = the same "
             "number of whole years ending 2021-12-31; MAD computed in W and Bw by (a)'s cell rule. Agrees if MAD_W "
             "<= 5.0 AND MAD_W - MAD_Bw <= 2.0; disagrees if MAD_W > 10.0 OR MAD_W - MAD_Bw > 5.0; else "
             "inconclusive; not testable if W is under 2 whole years. Thin years stay in W: that is what is "
             "tested. A site agrees if every testable clause agrees; disagrees if any disagrees; else "
             "inconclusive. Check-level: AGG. Where a site disagrees, every one-look vertical at that site is "
             "published with 'the no-horizontal-motion assumption failed G-S4 here'. Beside: the decomposed "
             "east-west rate (R-3)."},

    {"id": "G-S5", "name": "Two processing chains agree on the same scenes",
     "threshold": {
         "agree_mad_mm": 3.0,        # a chain switch should move a cell less than a reference switch may (G-S2)
         "disagree_mad_mm": 6.0,     # twice that
         "agree_r": 0.80,            # stricter than across geometries (0.70): the inputs are identical
         "disagree_r": 0.50,         # judgement
         "min_range_mm": 10.0,       # as G-S4
         "min_cells": 200,           # as G-S4
         "window_months": 24,        # the monitor's own inversion length (UPDATE_RULE); keeps the HyP3 cost small
     },
     "rule": "same track, same 24 months, the same acquisition dates in both (their intersection), LiCSAR + "
             "LiCSBAS against HyP3 + MintPy (PROCESSING), LOS velocity, no tropospheric correction in either "
             "chain, both referenced to the site's primary disc, CMP_DEG built-up cells valid in both. Clauses "
             "(phase 1): (a) each track whose LiCSAR frame stopped before 2025-12-31, over the 24 months ending at "
             "its last interferogram: 018D at HCMC, 018D at the Mekong north of 9.81 N, 062D and 172A at Bangkok; "
             "(b) each track whose HISTORY is LiCSAR, over 2024-01-01..2025-12-31 (HyP3 is the monitor chain): 98A "
             "and 47D at Jakarta, 127A and 76D at Semarang-Demak, 32D at Manila; a gap year inside the window makes "
             "a clause not testable (47D). A clause agrees if MAD <= 3.0 AND (r >= 0.80 OR range < 10); disagrees "
             "if MAD > 6.0 OR (range >= 10 AND r < 0.50); else inconclusive; pending until its HyP3 stack exists. "
             "The check agrees if every testable clause agrees; disagrees if any disagrees; else inconclusive (a "
             "splice is only as good as its worst track). Neither chain is called right; where a clause disagrees, "
             "the monitor's link to that track's history is published with the measured offset map."},

    {"id": "G-S6", "name": "Our fields replicate the deposited ones (same scenes, different processing)",
     "threshold": {
         "agree_r": 0.70,            # the Jakarta case's G-C3 mark (GATE_INSAR_CORR), fixed before any own run
         "disagree_r": 0.50,         # leaves an inconclusive band
         "agree_p10_mm": 10.0,       # the Jakarta case's G-C3 hotspot mark (GATE_INSAR_HOTSPOT_CM 1.0)
         "disagree_p10_mm": 20.0,    # twice that
         "min_range_mm": 10.0,       # below this contrast in the deposit, RMS replaces r
         "agree_rms_mm": 5.0,        # the vertical GNSS tolerance
         "disagree_rms_mm": 10.0,    # twice that
         "min_overlap_years": 3.0,   # a 3-year window is the velocity definition's full tier
         "min_cells_cmp": 200,       # fewer and one hotspot decides r
         "min_cells_1km": 100,       # the same on the 1 km delta grids
     },
     "rule": "per phase-1 site, its deposit_primary against our velocity over the overlap of the deposit's period "
             "with 2017-01-01 onwards (Ohenhen Java and delta grids 2017-01-01..2023-12-31; Dinh 2017-01-01.."
             "2020-12-31; Tay 2017-01-01..2020-04-30), in the deposit's quantity: vertical_decomposed against our "
             "site-rate field; vertical_one_track against our one-look vertical from the deposit's track. Cells: "
             "the deposit's own grid where coarser than CMP_DEG (the 1 km grids; a 1 km cell needs >= 20% of its "
             "analysis cells valid), else CMP_DEG; point deposits by the median of their points per cell after "
             "averaging duplicate coordinates; built-up cells only. The offset is removed first: the median of "
             "(ours - deposit) over common cells; for Tay (relative, deramped) a best-fit plane of (ours - deposit) "
             "instead. r = Pearson; dp10 = |p10 ours - p10 deposit| after the offset. A site agrees if r >= 0.70 AND "
             "dp10 <= 10 mm/yr; disagrees if r < 0.50 OR dp10 > 20; where the deposit's p90 - p10 over common cells "
             "is under 10 mm/yr, the RMS difference (<= 5 agrees, > 10 disagrees) replaces r. Not testable: overlap "
             "under 3.0 years, or fewer than 200 common cells (100 on 1 km grids). Check-level: AGG. Beside, deciding "
             "nothing: every deposits_beside entry by the same statistics, Table S2 (R-4), and Dorr 2024 (comparator "
             "only). Every page calls this replication with the same satellite scenes, not independent validation; "
             "a difference is stated as a number with both sides' period, frame and resolution."},

    {"id": "G-S7", "name": "The learned atmosphere correction beats GACOS alone, without eating the signal",
     "threshold": {
         "agree_ratio": 0.90,        # judgement: a smaller gain could come from frame and season alone
         "disagree_ratio": 1.00,     # no gain at all
         "agree_frames_lower": 3,    # of 4 held-out frames
         "disagree_frames_higher": 2,  # a model worse on half the frames does not generalise
         "bowls_per_frame": 20,      # enough injected bowls for a stable median
         "bowl_sigma_km": 1.5,       # the size of a city subsidence bowl on a 110 m grid
         "bowl_peak_mm_los": -40.0,  # within the rates the report lists for these cities
         "bowl_agree_frac": 0.10,    # the bowl must survive within 10%
         "bowl_disagree_frac": 0.20, # losing more than a fifth of a bowl is eating signal
         "sar_day_pm": 1,            # GNSS averaged over the SAR day +- 1 day
     },
     "rule": "the four AI_HELDOUT_FRAMES, DENSE_ERA dates with GACOS (others dropped from both versions). Two "
             "versions of each frame's LiCSBAS series, identical except for the correction: GACOS alone (the plain "
             "method) and GACOS + the learned correction (trained on no frame of AI_HELDOUT_ORBITS, no station of "
             "AI_HELDOUT_STATIONS and no deposit). (i) GNSS misfit: at each scored location of the frame (G-S3's "
             "rule; tie locations excluded) with GNSS on those dates, InSAR LOS displacement (median of valid cells "
             "within 250 m, minus the primary disc) and GNSS east/north/up projected on the LOS vector (mean of the "
             "SAR day +- 1 day); a mean and linear trend removed from each; misfit = RMS of their difference over "
             "common dates. Frame misfit = median over locations; pooled = mean over frames. (ii) Signal: 20 "
             "Gaussian bowls per frame (sigma 1.5 km, peak -40 mm/yr LOS; centres at random built-up valid cells >= 5 "
             "km apart and >= 5 km from any station or disc; SEED) added to every interferogram before correction as "
             "rate x time span; recovered peak = velocity at the centre with injection minus without. Agrees if "
             "pooled misfit (learned) <= 0.90 x pooled misfit (GACOS alone) AND the learned one is lower in >= 3 of 4 "
             "frames AND its median recovered peak is within 10% of 40 mm/yr; disagrees if pooled (learned) >= pooled "
             "(GACOS alone) OR it is higher in >= 2 frames OR its median recovered peak is off by more than 20%; else "
             "inconclusive; pending until the model exists. Guard: if the learned version turns any G-S3 "
             "station-track from agrees to disagrees, the outcome is at best inconclusive. Unless it agrees, the "
             "monitor and pages use GACOS alone; if it disagrees, the loss is published with its numbers. Beside: the "
             "residual noise (median over dates of the spatial SD of each cell's residual from its own trend + "
             "annual fit) and GACOS alone's recovered peak."},

    {"id": "G-S8", "name": "The learned unwrapping-error detector beats LiCSBAS loop closure",
     "threshold": {
         "inject_share": 0.05,       # 1 in 20 interferograms: errors stay rare, as in real stacks
         "patch_radius_km": [1, 4],  # from a few pixels' error to a district
         "cycles": [-2, -1, 1, 2],   # whole-cycle errors of either sign
         "detect_pixel_share": 0.5,  # a patch counts as found when most of it is flagged
         "agree_gain": 0.10,         # judgement: the smallest recall gain worth a model to maintain
         "disagree_gain": 0.0,       # no gain
         "agree_fa_ratio": 1.25,     # recall may not be bought with more than a quarter more false flags
         "disagree_fa_ratio": 1.50,  # half again as many false flags
     },
     "rule": "the four AI_HELDOUT_FRAMES, DENSE_ERA interferograms that belong to at least one loop. An injected copy "
             "(SEED): in 5% of the interferograms one disc-shaped patch (radius uniform 1-4 km, centred on a random "
             "valid pixel, valid pixels only) shifted by k x 2 pi, k drawn from {-2, -1, +1, +2}. Plain method: "
             "LiCSBAS step 12 with --nullify at the pinned commit (per-pixel loop closure beyond pi, its default). "
             "Learned: its flag threshold set on training frames only, so that its flag rate there equals the plain "
             "method's on the same un-injected interferograms. A patch is detected if >= 50% of its valid pixels are "
             "flagged; recall = detected / injected; FA = flagged (interferogram, pixel) pairs outside injected "
             "patches / valid pairs outside them, on the injected copy. Agrees if pooled recall (learned) - recall "
             "(plain) >= 0.10 AND the learned recall is not lower in any frame AND FA (learned) <= 1.25 x FA (plain); "
             "disagrees if the pooled gain is <= 0 OR FA (learned) > 1.50 x FA (plain); else inconclusive; pending "
             "until the model exists. Beside: recall in interferograms outside every loop (loop closure cannot see "
             "them) and the interferogram-level comparison with 12bad_ifg. Unless it agrees, loop closure is used; "
             "if it disagrees, the loss is published."},

    {"id": "G-S9", "name": "Rate changes are detected, are not sampling artefacts, and match the documented cases",
     "threshold": {
         "dv_mm_los": 10.0,          # about 12 mm/yr vertical: a change the pages would report
         "fa_target": 0.05,          # conventional operating point, set on training-frame negatives
         "agree_recall": 0.80,       # conventional operating point
         "disagree_recall": 0.60,    # misses two in five
         "agree_fa_max": 0.075,      # held-out false alarms may drift half again above target
         "disagree_fa": 0.10,        # double the target
         "ai_recall_gain": 0.05,     # judgement: the smallest gain worth replacing the plain detector
         "ai_fa_slack": 0.01,        # the AI may not buy recall with false alarms
         "min_segment_years": 2,     # a rate needs two years on each side of a break
         "quiet_mm": 3.0,            # noise cells: |v| < 3 mm/yr, so real accelerations rarely enter as negatives
         "cells_per_frame": 20000,   # enough synthetic cells for recall to +-0.01
         "min_cells_frame": 2000,    # fewer quiet cells and the frame is not used for (a)
         "sampling_window_days": 90, # a break this close to a sampling change is suspect
         "agree_cluster_ratio": 1.5, # allows chance clustering
         "disagree_cluster_ratio": 2.0,  # breaks twice as likely at sampling changes: reading the satellites
         "real_fast_mm": -10.0,      # the cells whose change matters: sinking faster than 10 mm/yr
         "real_min_cells": 100,      # fewer and one neighbourhood decides
         "accel_agree_dv_mm": -2.0,  # an acceleration of at least 2 mm/yr over the window
         "accel_disagree_dv_mm": 2.0,    # a slowing of at least 2 mm/yr where acceleration is documented
         "steady_agree_dv_mm": -2.0, # linear or slowing: not accelerating by more than 2 mm/yr
         "steady_disagree_dv_mm": -5.0,  # a 5 mm/yr acceleration where linear or slowing is documented
         "ci": 0.95, "block_dates": 5, "draws": 2000,   # moving-block bootstrap of the real-data fit
     },
     "rule": "plain detector: per cell and track, the LOS displacement series fitted with one segment and with two "
             "linear segments (plus annual terms), the break searched over monthly dates >= 2 years from either end; "
             "statistic = the F ratio of two segments against one; flagged if F exceeds a threshold set on "
             "training-frame negatives to a false-alarm rate of 0.05. Synthetic set, held-out frames only: up to "
             "20,000 built-up valid cells per frame with |HISTORY v| < 3 mm/yr (SEED); noise = each series minus its "
             "own linear + annual fit; half get v0 t + dv max(0, t - tb) added (v0 uniform -30..0 mm/yr, tb uniform "
             "over dates >= 2 years from either end of the frame's series, dv in {-20, -10, -5, +5, +10, +20} mm/yr "
             "LOS, equal shares), half get v0 t only. (a) Detection, plain detector: agrees if recall at |dv| = 10 is "
             ">= 0.80 with held-out false-alarm rate <= 0.075; disagrees if recall < 0.60 OR the false-alarm rate > "
             "0.10; else inconclusive. (b) AI against plain, recorded as its own clause: agrees if AI recall at |dv| "
             "= 10 >= plain + 0.05 with a false-alarm rate no more than 0.01 above plain's AND the AI also meets (a)'s "
             "and (c)'s agree marks; disagrees if AI recall <= plain's; else inconclusive; pending until the model "
             "exists. The AI detector replaces the plain one only if (b) agrees; otherwise the loss is published. "
             "(c) Sampling artefacts, real data, every phase-1 site and track, HISTORY, plain detector: ratio = "
             "(share of flagged cells whose break lies within 90 days of a sampling change: 2021-12-22 or the first "
             "or last day of a thin or gap year on that track) / (share of searchable break dates lying in those "
             "windows). Agrees if <= 1.5; disagrees if > 2.0; else inconclusive. (d) Documented cases (Ohenhen 2026, "
             "same scenes: consistency, not independent proof), 2017-01-01..2023-12-31, geoBoundaries gbOpen IDN "
             "ADM2 polygons clipped to the site bbox: in each district, built-up valid cells whose site-rate velocity over "
             "the window is <= -10 mm/yr (>= 100, else not testable); their median one-look vertical series from the "
             "geometry with more dates in the window, fitted with c + v t + (a/2) t^2 + annual + semi-annual; dv = a "
             "x 7 years (the change in rate across the window); 95% interval from a moving-block bootstrap of the "
             "residuals (blocks of 5 dates, 2,000 draws, SEED). Kota Semarang (accelerating per Ohenhen): agrees if "
             "dv <= -2 mm/yr and the interval excludes 0; disagrees if dv >= +2 and the interval excludes 0. Jakarta "
             "Utara, Jakarta Barat, Demak (linear or slowing per Ohenhen): agrees if dv >= -2; disagrees if dv <= -5 "
             "and the interval excludes 0. Else inconclusive. (d) agrees if every district agrees; disagrees if any "
             "disagrees. Phase 2 adds Kota Pekalongan (accelerating), Kota Surabaya and Sidoarjo (linear or slowing). "
             "The check agrees if (a), (c) and (d) all agree; disagrees if any of them disagrees; else inconclusive. "
             "A difference from Ohenhen's classification is stated with both periods and methods, no verdict. The "
             "monitor publishes a detected break within 90 days of a sampling change only if the other geometry "
             "flags the same cell with a break within 180 days."},

    {"id": "G-S10", "name": "Drivers learned in five cities predict the sixth better than setting and density alone",
     "threshold": {
         "agree_positive": 4,        # skill above zero in at least 4 of 6 left-out sites
         "agree_median_skill": 0.10, # air-asean asked 0.15 of a physics baseline; every driver here is a proxy
         "disagree_median_skill": 0.0,   # no skill
         "disagree_positive_max": 2, # skill above zero in 2 or fewer sites
         "min_cells": 200,           # comparison cells a left-out site needs
         "min_sites": 5,             # leave-one-out needs most of the six
     },
     "rule": "cells: CMP_DEG, mean built-up fraction >= 0.20, valid site-rate vertical over 2017-01-01..2023-12-31 "
             "(the years the building and land-cover layers cover). Leave one phase-1 site out at a time: "
             "DRIVER_LGBM fitted on the other five with DRIVER_FEATURES['null'] (null model) and with null + "
             "drivers (driver model), each training site weighted equally; no coordinates, site or country as "
             "features; both predict the left-out site. Observed and each prediction are centred on their own "
             "median over the left-out site's cells (reference levels differ between sites); skill = 1 - "
             "RMSE(driver) / RMSE(null). Agrees if skill > 0 in >= 4 left-out sites AND the median skill >= 0.10; "
             "disagrees if the median skill <= 0 OR skill > 0 in <= 2 sites; else inconclusive. A site with fewer "
             "than 200 cells is not testable; the check is not testable with fewer than 5 testable sites. Beside, "
             "deciding nothing: the Spearman rho gain per site and Davydzenka 2024 scored the same way. Importances "
             "are published only if this check agrees, and are never called causes; pages say 'goes with'."},

    {"id": "G-S11", "name": "NISAR agrees with Sentinel-1, so the monitor has a second sensor",
     "threshold": {
         "agree_mad_mm": 6.0,        # twelve-month rates are noisier than multi-year ones: looser than G-S4
         "disagree_mad_mm": 12.0,    # twice that
         "agree_r": 0.60,            # L-band and C-band see different scatterers
         "disagree_r": 0.30,         # judgement
         "min_range_mm": 10.0,       # as G-S4
         "min_dates": 20,            # the 1-2 year velocity tier
         "min_cells": 200,           # as G-S4
     },
     "rule": "window NISAR_WINDOW. NISAR GUNW and Sentinel-1 (the HyP3 monitor chain only) each inverted with MintPy "
             "(PROCESSING), each fitted with trend + annual; vertical decomposed from each sensor's own ascending and "
             "descending tracks where both have >= 20 dates, else one-look (flagged); both referenced to the site's "
             "primary disc; CMP_DEG built-up cells valid in both. MAD = median |NISAR - S1|; r; range as G-S4. A site "
             "agrees if MAD <= 6.0 AND (r >= 0.60 OR range < 10); disagrees if MAD > 12.0 OR (range >= 10 AND r < "
             "0.30); else inconclusive; pending until the window's last GUNW is available (not before 2027-07-15). "
             "Check-level: AGG. Beside (R-2): NISAR's valid share over crops, flooded vegetation and water divided by "
             "Sentinel-1's, same window, the Mekong first."},

    {"id": "G-S12", "name": "12-day updates are on time and hold up when re-estimated",
     "threshold": {
         "agree_median_rev_mm": 3.0,     # below G-S3's vertical tolerance
         "agree_p90_rev_mm": 8.0,        # the noisier edges and the newest, least-connected dates
         "disagree_median_rev_mm": 6.0,  # twice the agree line
         "disagree_p90_rev_mm": 16.0,    # twice the agree line
         "on_time_days": 7,              # a weekly cadence on one satellite and HyP3's queue (judgement)
         "agree_on_time": 0.90,          # judgement
         "disagree_on_time": 0.75,       # one update in four late
         "recheck_days": 180,            # every issued date by then has its full set of later pairs
         "min_updates": 12,              # about five months of 12-day updates per site
     },
     "rule": "UPDATE_RULE fixes the update; the issue log is committed. For each update and built-up valid cell, "
             "revision = |issued 12-month LOS velocity - the same window re-estimated 180 days later|. Per site: "
             "R_med = median over scored updates of the median revision over cells; R_p90 = median over scored "
             "updates of the 90th percentile over cells; on-time = updates committed within 7 days of their scene's "
             "appearance date / scenes that appeared. Scored updates: the first 12 or more after the site's monitor "
             "goes live whose 180-day re-estimate exists. A site agrees if R_med <= 3.0 AND R_p90 <= 8.0 AND on-time "
             ">= 0.90; disagrees if R_med > 6.0 OR R_p90 > 16.0 OR on-time < 0.75; else inconclusive; pending until "
             "12 updates are scored. Check-level: AGG. Beside: the revision of the issued site median and p10."},
]
OUTCOME_STATUS = {"agrees": "pass", "disagrees": "fail", "inconclusive": "disclosed", "not_testable": "disclosed",
                  "pending": "pending"}

# Declared before any result, so no builder decides them later.
NOT_TESTABLE_DECLARED = {
    "G-S2": {"bangkok": "one tie disc; no stable ground in the basin",
             "phnom_penh": "discs not named yet (phase 2)"},
    "G-S3": {"semarang_demak": "one location (CSEM), outside the bowl",
             "hcmc": "one location (HCMC 2016-2019)",
             "mekong": "CTHO monument_risk; HGAN, CMAU short",
             "pekalongan": "CPKL monument_risk only", "surabaya": "one location (CSBY)",
             "bandung": "nothing since 2011", "phnom_penh": "no usable station", "yangon": "no usable station"},
    "G-S4 (b)": {"manila": "142A gap years 2022-2024", "surabaya": "3D gap year 2023 leaves no 2 whole years"},
    "G-S5": {"jakarta 47D": "gap year 2024 inside 2024-2025"},
    "G-S6": {"hanoi": "no open grid (phase 2)", "manila (Bulacan-Pampanga)": "no deposit; Tay covers Manila only"},
}
# Decided later by the stated rule, not by judgement: PSRF and PFLO (>= 250 solutions in a >= 2.5-year
# window?), Phnom Penh in G-S6 (>= 100 valid 1 km cells in Ohenhen's Mekong grid?), Manila 142A's chain,
# each disc's 20-cell rule.

# Registered descriptive results: defined now so they cannot be shaped later; they decide nothing.
REGISTERED_DESCRIPTIVE = {
    "R-1 Jakarta groundwater-free zone": "cells inside the Pergub DKI 93/2021 zone (digitised from the scanned "
        "map and committed before any velocity is read) against mainland DKI cells outside it: one-look vertical "
        "from 98A, mean rate 2023-08-01..2025-12-31 minus 2021-03-01..2023-07-31, the difference of the two "
        "differences, with a moving-block bootstrap interval. Stated as a measured change in rate after a date, "
        "with no verdict on the rule.",
    "R-2 L-band gain": "G-S11's farmland ratio.",
    "R-3 east-west motion": "the decomposed east-west rate over DENSE_ERA and the cells where it exceeds 5 mm/yr.",
    "R-4 Table S2": "our district mean and median against Ohenhen Table S2 for the nine districts in the data report.",
}

# ── seen before the checks were written (disclosed) ─────────────────────────────────────────────
DISCLOSED = (
    "the data report docs/sinking-cities-data.md (26 Sep 2026) in full: LiCSAR frames, interferogram counts, stop "
    "dates and gaps; Sentinel-1 scene counts per track and year; fleet dates; ASF counts of NISAR GUNW (e.g. 15 at "
    "Jakarta, 28 at Can Tho) and ARIA GUNW (5,305 at Manila); the GNSS station lists with published or MIDAS "
    "rates (e.g. CTHO -53.0, CPKL -107.0, CUSV -4.1, PSRF -10.2, JNAV +0.2, HN_0 -29.9 mm/yr); every deposit's "
    "headline figures (Ohenhen Table S2 for nine districts; Tay medians HCMC -16.2, Jakarta -4.4, Manila -1.7 "
    "mm/yr; Shirzaei IGS14 means and 0.135th percentiles; Oelsmann coastal means; 94% of the Chao Phraya and 51% of "
    "the Mekong delta faster than 5 mm/yr; Dinh's 80 mm/yr maximum; Dorr's > 70 mm/yr; Sulapas's Bulacan 10.9 "
    "cm/yr; Copernicus EMS 0-20 mm/yr on farmland and 20-50 on built-up land); its literature (Ohenhen's "
    "acceleration findings; Minderhoud 2025 on shallow compaction)",
    "that the report gives Shirzaei's HCMC mean as -0.3 mm/yr in its table and +1.3 in its text; unresolved",
    "the jakarta-sinking results (README; review.json of 2026-08-31): G-C1 hotspots (Muara Baru -4.15 / -4.92 "
    "cm/yr; Monas +0.16), G-C2 deposit against GNSS (CJKT -4.6 vs -6.4, CTGR -1.4 vs -2.9, CBTU +1.9 vs -0.5 "
    "mm/yr), G-C4 pass, G-C5 fail (rho 0.16), 49% raw coverage of the deposit's grid, review test B (deposit "
    "minus GNSS +1.78 +- 0.51 mm/yr on whole records, -0.03 +- 0.89 on 2017+ windows), test A (CJKT -8.58 -> "
    "-3.77 mm/yr; 3 of 3 west-Java stations slowed, 12 of 17 others sped up; CPKL -104.7 -> -117.5), test H "
    "(Table S2 reproduced within about 0.03 cm/yr), and that G-C3 is still deferred",
    "that the Jakarta and Semarang discs were placed knowing the deposit reads +0.16 cm/yr at Monas and Kota "
    "Semarang's deposit median is +0.01 cm/yr; Monas was therefore moved to R2",
    "station positions, spans and solution counts from NGL DataHoldings.txt (25 Sep 2026 copy) and the 20 Susilo "
    "stations' positions in review.json; they show CUUT co-located with CUSV and PTAG, PTGG, PLU1 co-located. No "
    "position series was read",
    "the Tay 2022 dataset README (velocities are LOS projected to the vertical, relative to a reference point, "
    "with linear phase deramping); no Tay value was read",
    "the LiCSBAS source at commit a145e6c for its default thresholds (steps 11-15)",
    "the research VM's test read (26 Sep): 10 Jakarta 098A pairs fetched as clipped windows; bytes, time and "
    "memory only; no inversion, no velocity; files deleted",
    "the HyP3 account status (GET /user, 26 Sep): APPROVED, 8,000 credits remaining, no job submitted; no "
    "Sentinel-1 or NISAR file downloaded by this case; HyP3 jobs are public, so every request is visible before "
    "its result",
    "no interferogram, coherence map or velocity from this case was looked at before these checks were written",
)


def _km(a: tuple, b: tuple) -> float:
    lon1, lat1, lon2, lat2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(h))


def require_gates() -> None:
    """Refuse to process or score anything until the pass marks are fixed (they are, above)."""
    missing = [g["id"] for g in GATES if not g.get("threshold")]
    if not GATES or missing:
        raise SystemExit(f"pass marks not fixed for {missing or 'any check'}")


def require_site(key: str) -> None:
    """Refuse to process a site whose reference discs break REFERENCE_RULE's placement rules."""
    site = SITES[key]
    if not site["reference"]:
        raise SystemExit(f"{key}: reference discs not named; name them from geology before any processing")
    usable = [s for s, g in site["gnss"].items() if g["role"] in ("validate", "tie", "beside_only", "monument_risk")]
    lacking = [s for s in usable if not GNSS_COORDS.get(s)]
    if lacking:
        raise SystemExit(f"{key}: no position for {lacking}; fill GNSS_COORDS from NGL DataHoldings first")
    centres = []
    for disc in site["reference"]:
        if disc[0] == "tie":
            if site["gnss"].get(disc[1], {}).get("role") != "tie":
                raise SystemExit(f"{key}: tie disc {disc[1]} is not a station with role 'tie'")
            centres.append((disc[1], GNSS_COORDS[disc[1]]))
            continue
        _, name, lon, lat = disc
        for s in usable:
            if site["gnss"][s]["role"] != "tie" and _km((lon, lat), GNSS_COORDS[s]) < DISC_MIN_STATION_KM:
                raise SystemExit(f"{key}: disc '{name}' lies within {DISC_MIN_STATION_KM} km of station {s}")
        centres.append((name, (lon, lat)))
    for i, (n1, c1) in enumerate(centres):
        for n2, c2 in centres[i + 1:]:
            if _km(c1, c2) < DISC_MIN_PAIR_KM:
                raise SystemExit(f"{key}: discs '{n1}' and '{n2}' lie within {DISC_MIN_PAIR_KM} km")
