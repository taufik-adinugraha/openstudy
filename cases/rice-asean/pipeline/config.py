"""Rice Season Watch (cases/rice-asean, slug riceasean): paths, scope and sources.

Question: when do the rains start for Southeast Asia's rice, and does planting follow?

PHASE A IS DATA ONLY. This file fixes where things are, which places and units the case covers,
which sources it reads and how the rains' start is MEASURED under each country's rule. It holds
no check and no pass mark: those are written by the orchestrator in GATES below (and in
definitions.py) and committed before phase B computes any comparison. Nothing in phase A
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

# ── the checks: written by the orchestrator before phase B ───────────────────────────
GATES: list[dict] = []
DISCLOSED: tuple[str, ...] = ()
