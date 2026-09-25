"""Rice Season Watch (cases/rice-asean, slug riceasean): paths, scope and sources.

Question: when do the rains start for Southeast Asia's rice, and does planting follow?

This file fixes where things are, which places and units the case covers, which sources it
reads and how the rains' start is MEASURED under each country's rule. Phase A (data) held no
check; GATES below, the pre-registration, was written by the orchestrator after phase A and
committed before phase B computes any comparison. Nothing in phase A
correlates onset with ENSO, compares radar with official statistics, or scores accuracy.

Background: docs/rice-season-watch-data.md (the verified data landscape, 2026-09-25). The sibling
case cases/el-nino-rice holds Java's onset per regency 1981-2025 (data/onset.parquet), which is
reused here as an input, not recomputed.
"""

from __future__ import annotations

import os
from pathlib import Path

# RICE_ASEAN_ROOT lets a copy of pipeline/ run against the repo's case directory while the VM's
# checkout cannot take a push (another case's uncommitted edit there); unset, it is this case.
ROOT = Path(os.environ.get("RICE_ASEAN_ROOT") or Path(__file__).resolve().parents[1])
DATA = ROOT / "data"
RAW = DATA / "raw"
REPO = ROOT.parents[1]
EL_NINO = REPO / "cases" / "el-nino-rice" / "data"          # Java rain, paddy, regencies, onset
RICE = REPO / "cases" / "rice-security" / "data"             # BPS KSA panels, the CNN weights

# ── the regions (v1) ─────────────────────────────────────────────────────────────────
# Each region is a list of provinces (the level official statistics report at) and its units are
# the districts inside them (the level rain is averaged over). geoBoundaries gbOpen, never GADM;
# the licence of each layer is recorded in data/units.json as geoBoundaries' metadata states it.
#   Viet Nam      ADM2 districts (OCHA ROAP / Government of Viet Nam, 2020, CC BY 3.0 IGO) inside
#                 the 13 PRE-MERGER Mekong Delta provinces (ADM1, Wikipedia/public domain, 2008).
#                 History is kept on pre-merger units; see VN_MERGER for the July 2025 crosswalk.
#   Thailand      ADM2 amphoe (Royal Thai Survey Department / OCHA ROAP, 2019, CC BY 3.0 IGO)
#                 inside the provinces listed (ADM1 from OpenStreetMap, ODbL 1.0).
#   Philippines   geoBoundaries' PHL ADM2 is the PROVINCE, so the district-equivalent unit is ADM3,
#                 the municipality/city (NAMRIA / PSA / OCHA, 2020, CC BY 3.0 IGO).
#   Cambodia      ADM2 srok/khan (Open Development Cambodia, 2014, CC BY 4.0) inside the six
#                 provinces around the Tonle Sap (ADM1 from OpenStreetMap, ODbL 1.0).
#   Indonesia     the el-nino case's Java regencies (BPS codes; the poverty case's adm2), reused.
# A unit belongs to the province its representative point falls in. BOX is the CHIRPS window
# (west, south, east, north); boundaries.py refuses a unit that leaves its box.
REGIONS = {
    "java": {
        "name": "Java", "country": "Indonesia", "iso3": "IDN", "hemisphere": "S",
        "provinces": ("DKI Jakarta", "Jawa Barat", "Jawa Tengah", "DI Yogyakarta", "Jawa Timur", "Banten"),
        "unit_source": "el-nino-rice data/regencies.parquet (BPS kabupaten/kota)",
        "box": (105.0, -9.0, 116.8, -5.7),        # el-nino-rice chirps_pentad.BOX (Java, Madura, Bali)
        "reuse": "el-nino-rice",
    },
    "mekong": {
        "name": "Mekong Delta", "country": "Viet Nam", "iso3": "VNM", "hemisphere": "N",
        "provinces": ("An Giang", "Bạc Liêu", "Bến Tre", "Cà Mau", "Cần Thơ", "Đồng Tháp", "Hậu Giang",
                      "Kiên Giang", "Long An", "Sóc Trăng", "Tiền Giang", "Trà Vinh", "Vĩnh Long"),
        "gb": {"parent": "VNM/ADM1", "unit": "VNM/ADM2"},
        "box": (103.1, 8.3, 107.1, 11.3),       # west edge takes in Phu Quoc's islands (103.19 E)
    },
    "thai_central": {
        "name": "Thai Central Plain", "country": "Thailand", "iso3": "THA", "hemisphere": "N",
        # v1: the lower Chao Phraya plain, from Nakhon Sawan (where the Ping and Nan meet) to the
        # Gulf. The upper plain (Phichit, Phitsanulok, Kamphaeng Phet, Sukhothai) and the Mae Klong
        # and Bang Pakong basins are left out of v1 and can be added as a second ring.
        "provinces": ("Nakhon Sawan Province", "Uthai Thani Province", "Chai Nat Province",
                      "Sing Buri Province", "Ang Thong Province", "Lopburi Province", "Saraburi Province",
                      "Phra Nakhon Si Ayutthaya Province", "Suphan Buri Province", "Pathum Thani Province",
                      "Nonthaburi Province", "Nakhon Pathom Province", "Bangkok", "Nakhon Nayok Province",
                      "Samut Prakan Province", "Samut Sakhon Province"),
        "gb": {"parent": "THA/ADM1", "unit": "THA/ADM2"},
        "box": (98.5, 13.2, 101.7, 16.4),
    },
    "central_luzon": {
        "name": "Central Luzon", "country": "Philippines", "iso3": "PHL", "hemisphere": "N",
        # Region III. Aurora lies east of the Sierra Madre, on the Pacific side, with a different
        # rain regime (PAGASA climate type IV, not I); it is kept and flagged in units.json.
        "provinces": ("Aurora", "Bataan", "Bulacan", "Nueva Ecija", "Pampanga", "Tarlac", "Zambales"),
        "gb": {"parent": "PHL/ADM2", "unit": "PHL/ADM3"},
        "box": (119.5, 14.3, 122.4, 16.7),
        "flag": {"Aurora": "Pacific side of the Sierra Madre; not PAGASA climate type I"},
    },
    "tonle_sap": {
        "name": "Tonle Sap plain", "country": "Cambodia", "iso3": "KHM", "hemisphere": "N",
        "provinces": ("Bantey Meanchey", "Battambang", "Pursat", "Kampong Chhnang", "Kampong Thom", "Siem Reap"),
        "gb": {"parent": "KHM/ADM1", "unit": "KHM/ADM2"},
        "box": (102.2, 11.4, 105.8, 14.5),
    },
}
NEW_REGIONS = tuple(k for k, v in REGIONS.items() if not v.get("reuse"))
GEOBOUNDARIES_API = "https://www.geoboundaries.org/api/current/gbOpen/{iso3}/{level}/"

# Viet Nam's provinces were merged from 63 to 34 on 1 July 2025 (National Assembly Resolution
# 202/2025/QH15 of 12 June 2025), and the district level was abolished the same day (two-tier
# local government: province and commune). Every historical series, the NSO's provincial tables
# included, is on the old provinces; releases after July 2025 use the new ones. The case keeps
# history on the pre-merger provinces and districts and maps forward with this crosswalk (new
# province <- old provinces). Long An went to Tay Ninh, whose old territory is outside the delta,
# so "new Tay Ninh" is not a delta province and its figures cannot be split back.
VN_MERGER = {
    "effective": "2025-07-01",
    "act": "Nghi quyet 202/2025/QH15 (12 June 2025)",
    "new_from_old": {
        "An Giang": ("An Giang", "Kiên Giang"),
        "Cần Thơ": ("Cần Thơ", "Sóc Trăng", "Hậu Giang"),
        "Đồng Tháp": ("Đồng Tháp", "Tiền Giang"),
        "Vĩnh Long": ("Vĩnh Long", "Bến Tre", "Trà Vinh"),
        "Cà Mau": ("Cà Mau", "Bạc Liêu"),
        "Tây Ninh": ("Long An", "Tây Ninh (not in the delta)"),
    },
    "districts": "abolished 2025-07-01; the case's districts are the 2020 ones (geoBoundaries VNM ADM2)",
}

# ── rain ─────────────────────────────────────────────────────────────────────────────
CHIRPS = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0"
CHIRPS_PENTAD = CHIRPS + "/pentads/global/cogs/chirps-v3.0.{y}.{m:02d}.{p}.cog"          # final, COG
CHIRPS_PENTAD_PRELIM = CHIRPS + "/prelim/pentads/global/tifs/"                          # preliminary
# CHIRPS is a pentad product; its daily fields are the pentad total split by another dataset's
# daily ratios. 'rnl' (ERA5 ratios) runs from 1981 and is the one used for history; the
# preliminary daily exists only as 'sat' (IMERG Late ratios), so the season under way is split
# differently from its history. Stated wherever a daily rule is applied.
CHIRPS_DAILY = CHIRPS + "/daily/final/rnl/{y}/chirps-v3.0.rnl.{y}.{m:02d}.{d:02d}.tif"
CHIRPS_DAILY_PRELIM = CHIRPS + "/daily/prelim/sat/{y}/chirps-v3.0.prelim.{y}.{m:02d}.{d:02d}.tif"
CHIRPS_YEARS = (1981, 2026)
CHIRPS_LICENCE = "CC BY 4.0 (Funk et al.; CHIRPS v3.0, Climate Hazards Center, UC Santa Barbara)"
GDAL = {"GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR", "CPL_VSIL_CURL_ALLOWED_EXTENSIONS": ".cog,.tif",
        "GDAL_HTTP_MULTIRANGE": "YES", "GDAL_HTTP_MERGE_CONSECUTIVE_RANGES": "YES",
        "GDAL_HTTP_MAX_RETRY": "5", "GDAL_HTTP_RETRY_DELAY": "4", "VSI_CACHE": "TRUE",
        "VSI_CACHE_SIZE": "67108864", "GDAL_HTTP_TIMEOUT": "90"}

# Paddy weights: NESEA-Rice10, the 2019 annual map (Han et al. 2021, Earth Syst. Sci. Data 13,
# 5969-5986; Zenodo 10.5281/zenodo.5645344, CC BY 4.0), 10 m, EPSG:4326, 5-degree tiles. Pixel
# 1 = rice, 0 = not rice; each tile's own nodata value is excluded, and any other value is
# counted in paddy.json and not treated as rice. Zenodo serves the files to curl's DEFAULT user
# agent; a browser user agent gets 403.
NESEA = {"doi": "10.5281/zenodo.5645344", "record": 5645344, "year": 2019, "res_m": 10,
         "url": "https://zenodo.org/records/5645344/files/{name}?download=1",
         "tiles": {
             "mekong": ("2019Y_5_10N_100_105E.zip", "2019Y_5_10N_105_110E.zip",
                        "2019Y_10_15N_100_105E.zip", "2019Y_10_15N_105_110E.zip"),
             "thai_central": ("2019Y_10_15N_95_100E.zip", "2019Y_10_15N_100_105E.zip",
                              "2019Y_15_20N_95_100E.zip", "2019Y_15_20N_100_105E.zip"),
             "central_luzon": ("2019Y_10_15N_115_120E.zip", "2019Y_10_15N_120_125E.zip",
                               "2019Y_15_20N_115_120E.zip", "2019Y_15_20N_120_125E.zip"),
             "tonle_sap": ("2019Y_10_15N_100_105E.zip", "2019Y_10_15N_105_110E.zip"),
             "karawang_pilot": ("2019Y_5_10S_105_110E.zip",),
         },
         "rice_value": 1, "not_rice_value": 0}
# A unit whose cells hold less mapped paddy than this falls back to area weights (flagged), as
# in el-nino-rice (definitions.MIN_PADDY_CELLS_HA).
MIN_PADDY_CELLS_HA = 500.0
SUPER = 10            # unit polygons burned at 10x the CHIRPS resolution for fractional cell shares

# ── the rains' start: each country's own rule, and BMKG's as the common one ──────────
# A measurement, not a check. Every rule is applied to a unit's paddy-weighted mean rainfall
# (area weights where paddy is too thin), as BMKG applies its rule to a zone's mean. Station-share
# and wind conditions in national rules cannot be applied to one area-mean series; each rule
# below says what was dropped. Sources and exact wording: onset_rules.py (RULES[...]["source"]).
# Search windows: Java's season starts looking on 1 August (el-nino-rice); the northern regions
# on 1 March, the end of the dry season, with no onset by 31 October = censored.
SEARCH_WINDOW = {"S": ("08-01", "03-31"), "N": ("03-01", "10-31")}
COMMON_RULE = "bmkg"
COUNTRY_RULE = {"java": "bmkg", "mekong": "vn_south", "thai_central": "tmd",
                "central_luzon": "pagasa", "tonle_sap": None}      # Cambodia: no published rule found

# ── radar pilot ──────────────────────────────────────────────────────────────────────
# Sentinel-1 RTC (gamma0, terrain-corrected, 10 m) from Microsoft Planetary Computer, anonymous
# SAS token; CC BY 4.0 (Copernicus Sentinel data, processed by Catalyst/Microsoft). Two windows of
# about 10 x 10 km, kept on a fixed 20 m UTM grid, VV and VH, each orbit (direction and relative
# orbit) separately, paddy pixels only (NESEA-Rice10 2019). Sentinel-1A stopped on 2026-06-30;
# since then many passes are Sentinel-1D only.
STAC = "https://planetarycomputer.microsoft.com/api/stac/v1"
S1_COLLECTION = "sentinel-1-rtc"
PILOTS = {
    "karawang": {"name": "Karawang, West Java", "centre": (107.35, -6.25), "epsg": 32748, "region": "java"},
    "an_giang": {"name": "An Giang, Mekong Delta", "centre": (105.25, 10.45), "epsg": 32648, "region": "mekong"},
}
PILOT_HALF_M = 5000          # half-width of the window, metres
PILOT_RES_M = 20
PILOT_START = "2023-01-01"
PILOT_PADDY_MIN = 0.5        # share of a 20 m pixel's 10 m NESEA pixels that must be rice
S1A_END = "2026-06-30"

# ── ENSO ─────────────────────────────────────────────────────────────────────────────
# NOAA CPC made the relative index (RONI) its official ENSO index in February 2026; the classic
# ONI is still published on the updated SST basis. Both are kept, with the fetch date, because
# stored values on the old basis are not comparable with the new.
ENSO = {"oni": "https://www.cpc.ncep.noaa.gov/data/indices/oni.ascii.txt",
        "roni": "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt",
        "nino34_weekly": "https://www.cpc.ncep.noaa.gov/data/indices/wksst9120.for"}

# ── official statistics (ground truth, loaded only) ──────────────────────────────────
# Filled in official.py; each loader writes data/official/<source>.parquet plus a raw copy.
OFFICIAL_YEARS = (2018, 2026)

UA_BARE = {"User-Agent": "curl/8.5.0"}
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) openstudy-research"}

# ── the checks, with pass marks (THE PRE-REGISTRATION) ───────────────────────────────
# Written 2026-09-25 (about 19:30 UTC) by the orchestrator under the owner's standing instruction
# ("you set pass marks and commit them before comparisons; I review later; changes after results
# are dated amendments"). Written after phase A loaded the data and after reading only
# data/coverage.json (what exists per source, unit, orbit and year) and the column layout of each
# official table; before any onset was compared with ENSO, with an agency's dates, with planting,
# harvest or sowing, and before any radar planting date was detected. Nothing below may be changed
# after a result; a change is a dated amendment recorded in the check's record and on the pages.
#
# Scope decision (the phase-A agent asked): the Thai Central Plain stays the lower Chao Phraya
# plain for v1. The upper plain (Phichit, Phitsanulok, Kamphaeng Phet, Sukhothai) is more rain-fed
# and would make the planting check more informative, but adding it now would rebuild units and
# series; it is a second ring for v2, disclosed on the pages.
#
# Common definitions (every check uses these unless it says otherwise)
#   onset version  each country rule is taken in its CELL-SHARE variant ("cells"), the analogue of
#                  the agencies' station-share conditions; BMKG's common rule in its AREA-MEAN
#                  variant, as BMKG applies it to a zone's mean. Viet Nam's rule: criterion 1 OR 2
#                  (criterion None in onset.parquet). The other variants are sensitivities that
#                  decide nothing. Cambodia has no published rule, so the Tonle Sap uses BMKG's.
#   onset day      days from the season's search start (1 March in the north; 1 August in Java).
#                  A censored unit-season counts as the window's last day + 1; undetermined and
#                  not_yet are left out. onset_provisional counts as onset.
#   region onset   the median over the region's units, for a season in which at least half of
#                  the units are dated (onset, provisional or censored).
#   province onset the same median over the units inside one province.
#   seasons        the north: 1981-2025 (2026 is not complete everywhere); Java: 1981/82-2025/26.
#   ENSO           NOAA CPC's relative index RONI (official since 1 February 2026), 3-month
#                  seasons: the north uses DJF ending in the onset year (the winter peak before the
#                  monsoon); Java uses JAS of the season's first year. ONI (current CPC basis) is a
#                  sensitivity that decides nothing.
#   permutation    10,000 shuffles of the seasons, seed 20260925, one-sided in the stated direction.
#   outcome        agrees -> pass, disagrees -> fail, inconclusive or not testable -> disclosed,
#                  waiting for data -> pending.
#
# Radar planting detector (fixed here, before any detection; no tuning afterwards):
#   per paddy pixel and per relative orbit, the VH gamma0 series in dB (int16 dB x 100 / 100);
#   smoothed by a centred running median of 3 acquisitions; a planting event is a trough of the
#   smoothed series with prominence >= 4.0 dB (scipy.signal.find_peaks on -VH, prominence=4.0);
#   two troughs closer than 60 days keep the deeper; the event's date is the trough's acquisition
#   date (flooding and transplanting). Each event stands for one 20 m pixel (0.04 ha).
#   Primary orbit per pilot = the relative orbit with the most acquisitions 2023-01-01..2025-12-31
#   in coverage.json: Karawang ascending 98 (80), An Giang ascending 26 (94).
RADAR_DETECTOR = {"band": "vh", "smooth_median_n": 3, "prominence_db": 4.0, "min_separation_days": 60,
                  "pixel_ha": 0.04, "primary_orbit": {"karawang": ("ascending", 98), "an_giang": ("ascending", 26)},
                  "second_orbit": {"karawang": ("descending", 149), "an_giang": ("descending", 18)}}
CROP_LAG_DAYS = 100          # transplanting to harvest for the 110-120 day varieties grown in both pilots
PERMUTATIONS, SEED = 10_000, 20260925
LUZON_PROVINCES = ("Bataan", "Bulacan", "Nueva Ecija", "Pampanga", "Tarlac", "Zambales")   # Aurora flagged out

GATES = [
    {"id": "G-R1", "name": "The rule matches the agency",
     "threshold": {"agree_median_abs_days": 10, "agree_rho": 0.5, "disagree_median_abs_days": 20,
                   "disagree_rho": 0.2, "min_years": 10},
     "rule": "for each agency whose own declared onset dates can be found for at least 10 years of 1981-2025: "
             "PAGASA (its 1961-2018 onset table in the amended-criteria deck, plus yearly declarations), TMD (yearly "
             "rainy-season announcements for upper Thailand), Viet Nam's Southern Hydro-Meteorological Station "
             "(yearly declarations for Nam Bo). Compare each declared date with the region onset under that "
             "country's rule (Central Luzon, Thai Central Plain, Mekong Delta). A clause agrees if the median "
             "absolute difference is <= 10 days AND the Spearman rho across years is >= 0.5; it disagrees if the "
             "median absolute difference is > 20 days OR rho < 0.2; else inconclusive. An agency with fewer than "
             "10 years found is not testable. The check agrees if every testable clause agrees; disagrees if any "
             "disagrees; else inconclusive; pending if no clause is testable. The agencies declare for a wider "
             "area than the region (all of western Philippines, upper Thailand, Nam Bo); that is stated beside it."},
    {"id": "G-R2", "name": "The rains start later after El Nino",
     "threshold": {"agree_rho": 0.3, "alpha": 0.05, "disagree_rho": 0.0, "regions_agree": 4, "regions_disagree": 2},
     "rule": "in each of the five regions, the Spearman rho across seasons between the region onset (country rule; "
             "BMKG's for the Tonle Sap) and RONI (DJF before the onset in the north, JAS in Java) is >= 0.3 with "
             "one-sided permutation p < 0.05 (agrees; later onset after a warmer Pacific), <= 0.0 (disagrees), else "
             "inconclusive. The check agrees if at least 4 of the 5 regions agree and none disagrees; disagrees if 2 "
             "or more regions disagree; else inconclusive. The share of units with rho >= 0.3 is shown beside it."},
    {"id": "G-R3", "name": "The rule does not decide the answer",
     "threshold": {"same_outcome_regions": 3},
     "rule": "in the three regions with a country rule other than BMKG's (Mekong Delta, Thai Central Plain, Central "
             "Luzon), G-R2's regional outcome is recomputed with BMKG's common rule. Agrees if the outcome is the "
             "same in all three; disagrees if any region flips between agrees and disagrees; else inconclusive. The "
             "median onset difference between the two rules and their rank correlation, per region, are shown."},
    {"id": "G-R4", "name": "Planting follows the rain in Thailand",
     "threshold": {"agree_median_rho": 0.3, "agree_share_positive": 0.7, "disagree_median_rho": 0.1,
                   "min_provinces": 5, "min_years": 15, "min_sd_days": 5},
     "rule": "OAE's monthly shares of major-rice (na pi) planted area, 16 provinces, crop years 1992-2024: a "
             "province-year's planting centre is the share-weighted mean of the months' 15th days, counted from 1 "
             "March. A province is informative if it has >= 15 years and its planting centre varies by >= 5 days "
             "(SD across years); a fixed calendar copied between years is not informative. For each informative "
             "province, Spearman rho across years between planting centre and the province onset (TMD rule). "
             "Agrees if at least 5 provinces are informative, the median rho is >= 0.3 and rho > 0 in at least 70% "
             "of them; disagrees if the median rho is <= 0.1; else inconclusive; not testable if fewer than 5 "
             "provinces are informative."},
    {"id": "G-R5", "name": "The wet-season harvest shifts with the rain in Central Luzon",
     "threshold": {"agree_median_rho": 0.3, "agree_positive_of_6": 5, "disagree_median_rho": 0.1},
     "rule": "PSA palay area harvested, all ecosystems (irrigated + rain-fed), six provinces (Aurora left out: "
             "Pacific side), 1987-2025: the fourth-quarter share = Q4 / (Q3 + Q4). For each province, Spearman rho "
             "across years between that share and the province onset (PAGASA rule): later rain, more of the "
             "wet-season harvest pushed into Q4. Agrees if the median rho is >= 0.3 and rho > 0 in at least 5 of 6 "
             "provinces; disagrees if the median rho is <= 0.1; else inconclusive. Rain-fed only and irrigated "
             "only are shown beside it and decide nothing."},
    {"id": "G-R6", "name": "In the Mekong Delta, sowing does not wait for the rain",
     "threshold": {"min_seasons": 2},
     "rule": "summer-autumn (he thu) seasons with monthly season-to-date sown area from the provincial statistics "
             "office reports: Kien Giang 2024 and 2025 (before the merger), merged An Giang 2026. The date the "
             "cumulative sown area first reaches 50% of the season's largest reported value, by linear "
             "interpolation between month ends (a first report already at >= 50% gives 'on or before' that month "
             "end). Compared with the onset (Viet Nam's rule) over the units of the area the report covers. Agrees "
             "(the calendar is set by irrigation and floods, not by the rain) if the 50% date precedes the onset in "
             "every testable season; disagrees if it falls after the onset in every testable season; else "
             "inconclusive; not testable with fewer than 2 seasons."},
    {"id": "G-R7", "name": "Radar planting dates match the official calendar in the pilots",
     "threshold": {"agree_r": 0.6, "disagree_r": 0.3},
     "rule": "the fixed detector (RADAR_DETECTOR), primary orbit. Karawang: the window's monthly planted hectares "
             "moved forward by 100 days (CROP_LAG_DAYS) and summed to calendar months, against BPS KSA monthly "
             "harvested area for Karawang regency, May 2023 to December 2025; An Giang: the window's monthly "
             "planted hectares against the monthly increments of merged An Giang's season-to-date sown area, all "
             "seasons (a season's first reported cumulative falls in its report month), July 2025 to the last "
             "report. Both series as shares of their own totals over the overlap; Pearson r. A clause agrees if "
             "r >= 0.6, disagrees if r < 0.3, else inconclusive. The check agrees if both clauses agree, disagrees "
             "if either disagrees, else inconclusive. The lag that maximises r (60-150 days) is shown and decides "
             "nothing. The windows are about 10 km across; the official figures cover the whole province."},
    {"id": "G-R8", "name": "A model trained on Java reads cropping intensity in the Mekong",
     "threshold": {"agree_abs": 0.3, "disagree_abs": 0.6},
     "rule": "the rice-security case's CNN, weights unchanged, on the An Giang pilot's paddy cells aggregated to "
             "100 m, primary orbit, with that case's own preprocessing, over the 252 six-day steps ending "
             "2026-08-31 (the pilot's radar fetch is extended back to 2022-01-01 for this). Its mean crops per "
             "year over paddy cells (non-rice 0, single 1, double 2, triple 3) against pre-merger An Giang's "
             "official cropping intensity, NSO sown area (spring + autumn incl. thu dong + winter) / spring, mean "
             "of 2022-2024. Agrees if the gap is <= 0.3 crops a year; disagrees if > 0.6; else inconclusive. The "
             "model was trained on another radar product (stated beside it); that is part of what is tested."},
    {"id": "G-R9", "name": "One satellite is enough to date planting",
     "threshold": {"agree_matched": 0.7, "agree_median_days": 12, "disagree_matched": 0.5, "disagree_median_days": 24,
                   "match_window_days": 30},
     "rule": "in each pilot, Sentinel-1A acquisitions only (a single satellite, 12-day revisit), 2023-01-01 to "
             "2026-06-30: detector events on the primary orbit are matched, pixel by pixel, to the nearest event on "
             "the second orbit (RADAR_DETECTOR) within 30 days. A clause agrees if at least 70% of events match and "
             "the median absolute date difference is <= 12 days; disagrees if fewer than 50% match or the median is "
             "> 24 days; else inconclusive. The check agrees if both pilots agree, disagrees if either disagrees, "
             "else inconclusive. The Sentinel-1D-only months since July 2026 are counted beside it."},
    {"id": "G-R10", "name": "Onsets called early hold up",
     "threshold": {"agree_share": 0.8, "disagree_share": 0.6, "within_days": 10, "min_regencies": 60},
     "rule": "Java 2026/27: the first time a regency's onset is called on rain that includes preliminary CHIRPS, "
             "the called date is logged with the call time (a daily job on the research VM; the log is committed). "
             "When final CHIRPS covers the called date + 30 days, it is compared with the onset on final data. "
             "Agrees if at least 80% of called regencies are within 10 days; disagrees if fewer than 60%; else "
             "inconclusive; pending until at least 60 regencies are scorable (at the latest 30 April 2027)."},
]
OUTCOME_STATUS = {"agrees": "pass", "disagrees": "fail", "inconclusive": "disclosed", "not_testable": "disclosed",
                  "pending": "pending"}

# ── seen before the checks were written (disclosed) ──────────────────────────────────
DISCLOSED = (
    "the el-nino-rice case's Java results: regency onset tracks July-September Nino 3.4 (rho 0.674, PSL ONI); "
    "the 2023/24 harvest came about a week later, short of that case's mark",
    "BMKG's 22 September 2026 outlook (most of Java's rains late), from a reviewer of the el-nino-rice case",
    "the phase-A report: status counts of the onset tables (every unit-season dated under the three country rules; "
    "BMKG's rule censored in about 5% of Thai unit-seasons in 1981-1991), radar acquisitions per orbit, and each "
    "official table's coverage and columns",
    "one line of An Giang's August 2026 report while reading its columns: summer-autumn sown area 503,000 ha, "
    "99.5% of plan",
    "the literature's expectation that El Nino winters delay the next summer monsoon over Indochina and the "
    "Philippines, and delay Java's onset in the same year",
)


def require_gates() -> None:
    """Refuse to run a check until the pass marks are fixed (they are, above)."""
    missing = [g["id"] for g in GATES if not g.get("threshold")]
    if not GATES or missing:
        raise SystemExit(f"pass marks not fixed for {missing or 'any check'}")
