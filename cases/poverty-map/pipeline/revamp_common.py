"""Shared constants and helpers for the poverty revamp (spec/revamp-2026-10.md, frozen in cb2dc1f).

Every number below that decides a result is copied from the spec; nothing here may change after a result is seen
(changes go under the spec's Amendments first, dated, with a reason). The old pipeline's files (config.py, model.py,
features.py, ...) are not edited; F0 reads the old features file restored from the backup bucket.

Where things live (all under cases/poverty-map/data/, git-ignored):
- revamp/raw/<source>/   downloads as they came (BPS WebAPI JSON, BRS PDFs, PIP responses, FAOSTAT), each folder
                         with a manifest.json giving every file's URL (key-free), access time, bytes and SHA-256
- revamp/inputs/         small tidy tables parsed from those downloads (never results), each with a manifest
- revamp/vm/             Part A and Part B tables made on the research VM (aggregates only)
- checks/<id>.json       one record per check or measurement: inputs, versions, code hashes and outcome
- research-2026-10-29/   the research's saved sources (read, never edited)

Rules kept here, from the spec's "Operations" and the task:
- BPS WebAPI: the descriptive user-agent below, one request at a time, the key read from the repo's .env and never
  printed, logged or kept in a URL (kept URLs carry <BPS_API_KEY>).
- Held-out data are never fetched or read: BPS's March 2026 regency values (WebAPI vars 619 and 621-624 for 2026,
  th 126), the 2026 "Data dan Informasi Kemiskinan Kabupaten/Kota" and the 2026 "Penghitungan dan Analisis
  Kemiskinan Makro". held_out_guard() refuses such a request before it is sent.
- Seed 20261030 for every random step.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
PIPELINE = CASE / "pipeline"
SPEC_FILE = CASE / "spec" / "revamp-2026-10.md"
SITES_CSV = CASE / "spec" / "gentengisasi-sites-2026-10.csv"
SPEC = ("cases/poverty-map/spec/revamp-2026-10.md (frozen in cb2dc1f; Amendment 1 of 30 October 2026 in 5a0b75a)")
AMENDMENT_1 = "Amendment 1, 30 October 2026 (5a0b75a)"
DATA = CASE / "data"
REV = DATA / "revamp"
RAW = REV / "raw"
INPUTS = REV / "inputs"
VMOUT = REV / "vm"
CHECKS = DATA / "checks"
RESEARCH = DATA / "research-2026-10-29"
BOUNDARIES = DATA / "boundaries"

UA = "openstudy.id research (non-commercial; https://openstudy.id)"
BPS_API = "https://webapi.bps.go.id/v1/api/"
BPS_PAUSE_S = 2.0                                  # one request at a time, with a pause between them
PIP_API = "https://api.worldbank.org/pip/v1/"
PIP_VERSION = "20260922_2021_01_02_PROD"           # spec: Vintages
PIP_VERSION_2017 = "20260922_2017_01_02_PROD"      # only for labelling old figures
PIP_REPORTING_LEVEL = "national"                   # spec: "PIP calls use reporting_level=national"

BPS_API_SENTENCE = "Layanan ini menggunakan API Badan Pusat Statistik (BPS)."
BPS_LICENCE = ("BPS terms of use: free use with a citation (title, access date, author, link); WebAPI: "
               "non-commercial, with the sentence «Layanan ini menggunakan API Badan Pusat Statistik (BPS).»")
PIP_LICENCE = "CC BY 4.0 (World Bank Poverty and Inequality Platform)"

# ── held-out data (spec: "Vintages, held-out data and the fallback") ─────────────────────────────────────────────
HELD_OUT_VARS = (619, 621, 622, 623, 624)          # regency P0, number poor, P1, P2, line
HELD_OUT_TH = 126                                  # 2026
HELD_OUT_BOOKS = ("Data dan Informasi Kemiskinan Kabupaten/Kota Tahun 2026",
                  "Penghitungan dan Analisis Kemiskinan Makro di Indonesia Tahun 2026")
FALLBACK_DATE = "2026-12-31"

# ── frozen sources (spec: Vintages) ──────────────────────────────────────────────────────────────────────────
BRS_MAR2026_FROZEN = RESEARCH / "measurement" / "sources" / "brs" / "brs_167857.pdf"
BRS_MAR2026_SHA256 = "6fbc9f3219eee9404799f58f2afe0c327407c7ac34a9b487060a97311f06cae8"
BRS_MAR2026_ID = 167857
BRS_FROZEN_LAST = (2026, "March")                  # BRS No. 80/08/Th. XXIX, 5 August 2026
PIP_CPI_SPEC_READ = RESEARCH / "spec-reads" / "pip_aux_cpi_v20260922.csv"
PIP_CPI_SPEC_READ_SHA_PREFIX = "312437bb"

# ── seeds and draws (spec: "Seeds, intervals and reproducibility") ───────────────────────────────────────────────
SEED = 20261030
N_BOOT = 2000
N_PLACEBO = 1000
LGBM_THREADS = 4

# ── units (spec: "Units and conversions") ────────────────────────────────────────────────────────────────────────
DAYS_PER_MONTH = 365.0 / 12.0                      # monthly x 12 / 365 = per day

# ── rounds and spans ─────────────────────────────────────────────────────────────────────────────────────────────
MARCH = 61                                         # turtahun "Semester 1 (Maret)"
SEPTEMBER = 62                                     # turtahun "Semester 2 (September)"
ANNUAL = 63                                        # turtahun "Tahunan"
PACE_SPANS = ((2011, 2014), (2015, 2019), (2019, 2022), (2022, 2026))

# ── marks, copied from the spec's tables ─────────────────────────────────────────────────────────────────────────
Q1_1 = dict(year=2025, bps_line_rp=609_160, bps_p0=8.47, same=1.5, close=3.0, report_year=2024, report_p0=9.03,
            labels=("Same count at the same line", "Close",
                    "More than 3 points apart: how spending and prices are measured matters near BPS's line"))
Q4_2 = dict(base_year=2015, years=tuple(range(2015, 2026)), similar=(0.67, 1.5), spell=6,
            round_years=(2015, 2019, 2022, 2025), labels=("Holds", "Does not hold"))
Q4_3 = dict(first=(2015, 3), last=(2026, 3), cpi_from=(2015, 4), cpi_to=(2026, 3), band=0.05,
            labels=("Kept its real value", "Rose in real terms", "Fell in real terms"))
Q4_4 = dict(first=2015, last=2026, labels=("The poorest gained at least as much", "The poorest gained less"))
# Amendment 1, item 4: var 207 has only a September column for 2013, so the twelve March years 2014-2025 are used,
# Q5-2's mark reads "in at least 10 of the 12 years", and 2013's September values are shown beside them, marked.
Q5_2 = dict(years=tuple(range(2014, 2026)), need=10, min_years=10, beside=2013,
            labels=("Less often poor", "It changes from year to year"))
Q5_4 = dict(years=tuple(range(2014, 2026)), min_years=10, beside=2013, labels=("The largest group", "Not every year"))
Q5_5 = dict(rho=0.30, within=0.20, min_matched=480, max_median_width=15.0, min_prov_n=8, p0_year=2024,
            labels=("More stunting, also within provinces", "The maps differ"))
Q6_1 = dict(years=(2019, 2022, 2024, 2025), decide_year=2024, bps_band=24.23, tol=4.0, band_mult=1.5,
            labels=("Stands in", "Does not"))
M6_2 = dict(year=2025, mults=(1.1, 1.2))
M6_5 = dict(year=2025, mult=1.2, mark=1.5, labels=("sensitive", "less sensitive than often assumed"))
M4_3 = dict(recent=(2022, 2026), base=(2015, 2019), slowed=0.75, same=1.0,
            labels=("stopped falling", "slowed", "about the same pace", "not slowed"))
M5_4 = dict(years=tuple(range(2014, 2026)), gap=0.5, beside=2013)
M5_5 = dict(years=tuple(range(2015, 2026)), gap=1.0, se=0.09)
Q3_1 = dict(top=51, overlap=12, factor=2.0, max_missing=5,
            labels=("Different places", "Different places, but the count list does not hold twice the poor",
                    "Largely the same places"))
Q3_2 = dict(first=2016, share=0.6, min_years=8,
            labels=("The province explains most of it", "Most in some years, not every year",
                    "Less than most, in every year"))
Q3_3 = dict(first=2016, tol=0.02, labels=("Adds up", "Separate estimates"))
Q7_1 = dict(mark=50.0, labels=("Mostly the poorest 40%", "Not mostly"))
Q7_3_LABELS = ("Yes", "No", "Not public")
T3 = dict(floor_pts=1.0, rel=0.15, noise_mult=2.0, noise_years=tuple(range(2015, 2026)))
Q8_S = dict(r2=0.50, rho=0.70, rmse=4.0, max_missing_share=0.05, delta=0.05, within_rho=0.60, recall=0.60,
            recall_n=103, min_prov_within=5, min_prov_median=8, indicative_r2=0.35, change_noise=3 * 0.41)
Q8_G = dict(min_sites=10, min_houses=20, finish_by="2027-02-28", min_clear=5, placebo=N_PLACEBO, controls=100,
            kec_controls=10, min_kec=3, did_mark=0.5, stress=(0.10, 0.30, 0.60), stress_mark=0.5,
            square_px=14, min_roof_px=20, buffer_m=1000.0, max_sites_per_place=3,
            before=("2025-06-01", "2025-09-30"), after=("2027-06-01", "2027-09-30"),
            second_scoring="2027-03-01")

# BPS's figures that the spec quotes as seen and uses as fixed inputs
BPS_BANDS = {"2024-09": 24.42, "2019": 20.56, "2024": 24.23}
WB_LABELS = [
    {"value": 60.3, "year": 2024, "line": "$6.85", "ppp": "2017 PPP", "vintage": "April 2025"},
    {"value": 68.3, "year": 2024, "line": "$8.30", "ppp": "2021 PPP", "vintage": "June 2025"},
    {"value": 68.1, "year": 2024, "line": "$8.30", "ppp": "2021 PPP", "vintage": "October 2026"},
    {"value": 64.1, "year": 2025, "line": "$8.30", "ppp": "2021 PPP", "vintage": "October 2026", "kind": "actual"},
    {"value": 61.2, "year": 2026, "line": "$8.30", "ppp": "2021 PPP", "vintage": "October 2026", "kind": "estimate"},
]
WB_2025 = {3.00: 3.7, 4.20: 15.5, 8.30: 64.1}     # MPO October 2026, 2025 actual (seen)


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════════
def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def log(*a) -> None:
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def md5_file(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def code_hashes() -> dict:
    """MD5 of this revamp's code and of the old files it reads (config.py for F0's settings, features.py)."""
    files = sorted(PIPELINE.glob("revamp_*")) + [PIPELINE / "config.py", PIPELINE / "features.py"]
    return {f"cases/poverty-map/pipeline/{p.name}": md5_file(p) for p in files if p.is_file()}


def _clean(o):
    """Strict JSON: numpy scalars to Python, NaN and infinities to null."""
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)):
        return [_clean(v) for v in o]
    if isinstance(o, Decimal):
        return float(o)
    if hasattr(o, "item") and not isinstance(o, (str, bytes)):
        try:
            o = o.item()
        except (ValueError, AttributeError):
            pass
    if isinstance(o, float) and not math.isfinite(o):
        return None
    return o


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(_clean(obj), indent=1, allow_nan=False, default=str, ensure_ascii=False))
    os.replace(tmp, path)


def read_json(path: Path, default=None):
    path = Path(path)
    return json.loads(path.read_text()) if path.exists() else default


def rel(p: Path) -> str:
    p = Path(p)
    try:
        return str(p.resolve().relative_to(REPO))
    except ValueError:
        return str(p)


def source_ref(p: Path, **extra) -> dict:
    """Identity of a file a check read: repo-relative path, bytes, SHA-256 and, from its folder's manifest, the URL
    and access time."""
    p = Path(p)
    out = {"path": rel(p), "bytes": p.stat().st_size, "sha256": sha256_file(p)}
    man = read_json(p.parent / "manifest.json", {})
    entry = (man.get("files") or {}).get(p.name)
    if isinstance(entry, dict):
        for k in ("url", "accessed_utc", "what"):
            if k in entry:
                out[k] = entry[k]
    out.update(extra)
    return out


def add_to_manifest(folder: Path, name: str, url: str, accessed: str, **extra) -> dict:
    """One entry per saved file in <folder>/manifest.json: key-free URL, access time, bytes and SHA-256."""
    p = folder / name
    entry = {"file": name, "url": url, "accessed_utc": accessed, "bytes": p.stat().st_size,
             "sha256": sha256_file(p), **extra}
    if "key/" in url and "<BPS_API_KEY>" not in url:
        raise RuntimeError("refusing to keep a URL that may carry the BPS key")
    man = read_json(folder / "manifest.json", {"files": {}})
    man.setdefault("files", {})[name] = entry
    write_json(folder / "manifest.json", man)
    return entry


def round_half_up(x, decimals: int) -> Decimal:
    """BPS prints values rounded half up; Decimal(str(x)) avoids binary float surprises (8.065 -> 8.07)."""
    q = Decimal(1).scaleb(-decimals)
    return Decimal(str(x)).quantize(q, rounding=ROUND_HALF_UP)


def bps_key() -> str:
    """The BPS WebAPI key, from the environment or the repo's .env; never printed or written anywhere."""
    k = os.environ.get("BPS_API_KEY", "")
    env = REPO / ".env"
    if not k and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("BPS_API_KEY="):
                k = line.split("=", 1)[1].strip().strip("'\"")
    if not k:
        raise SystemExit("BPS_API_KEY is not set (repo .env)")
    return k


def held_out_guard(var: int | None = None, th=None, text: str = "") -> None:
    """Refuse, before anything is sent or opened, a request for the held-out data."""
    if var is not None and int(var) in HELD_OUT_VARS:
        ths = [th] if isinstance(th, (int, str)) else list(th or [])
        if not ths:
            raise PermissionError(f"var {var} without a year would return the held-out March 2026 values")
        for t in ths:
            for part in str(t).replace(";", ",").replace(":", ",").split(","):
                if part.strip() and int(part) >= HELD_OUT_TH:
                    raise PermissionError(f"var {var} th {t}: held-out March 2026 regency values")
    low = text.lower()
    for book in HELD_OUT_BOOKS:
        if book.lower() in low or ("2026" in low and ("kabupaten/kota" in low and "data dan informasi kemiskinan"
                                                       in low)) or ("2026" in low and "kemiskinan makro" in low):
            raise PermissionError(f"held-out book: {text[:120]}")


def versions(extra=()) -> dict:
    from importlib import metadata
    out = {"python": sys.version.split()[0]}
    for pkg in ("numpy", "pandas", "scipy", "pyarrow", "lightgbm", "rasterio", "shapely", "geopandas", *extra):
        try:
            out[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            pass
    return out


def record(cid: str, what: str, rule: str, status: str, inputs: list | None = None, **kw) -> dict:
    """Write data/checks/<cid>.json; logs only the id and the outcome label."""
    rec = {"id": cid, "what": what, "rule": rule, "status": status, **kw, "spec": SPEC, "inputs": inputs or [],
           "code_md5": code_hashes(), "versions": versions(), "computed_utc": utc_now()}
    write_json(CHECKS / f"{cid}.json", rec)
    log(f"{cid}: {status}")
    return rec


STOPPED = "Stopped: the spec cannot be followed exactly as written (amendment needed before scoring)"
WAITING = "Waiting"
NOT_RUN = "Not run"


def stop_record(cid: str, what: str, rule: str, problem: str, smallest_fix: str, inputs=None, **kw) -> dict:
    """A check that cannot be computed exactly as the spec writes it: no outcome, the problem and the smallest fix."""
    return record(cid, what, rule, STOPPED, inputs, problem=problem, smallest_fix=smallest_fix, **kw)


def wait_record(cid: str, what: str, rule: str, why: str, **kw) -> dict:
    return record(cid, what, rule, WAITING, why=why, **kw)
