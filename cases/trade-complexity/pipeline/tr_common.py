"""Shared constants and helpers for the trade revamp (spec/revamp-2026-10.md, frozen in ca6dbbf).

Every number below that decides a result is copied from the spec; nothing here may change after a result is seen
(changes go under the spec's Amendments first, dated, with a reason).

Where things live:
- data/revamp/raw/       downloads as they came (BPS WebAPI JSON, BPS annual books, concordances, BACI zips on the VM)
- data/revamp/inputs/    small tidy inputs parsed from those downloads or from the research archive, each with a
                         manifest (source, fetch time, sha256, licence); never results
- data/revamp/derived/   BACI slices and complexity tables made on the VM (sufficient statistics, never results)
- data/checks/<id>.json  one record per check or measurement: inputs, versions, code hashes and result
- data/research-2026-10-28/  the research's saved sources (laptop; backup bucket research/trade/2026-10-28)

The laptop prepares data/revamp/inputs/ (it holds the BPS key); the research VM restores BACI, builds the derived
tables and runs every check (run_trade_revamp.sh). No module prints a value that answers a question.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
DATA = CASE / "data"
REV = DATA / "revamp"
RAW = REV / "raw"
INPUTS = REV / "inputs"
DERIVED = REV / "derived"
CHECKS = DATA / "checks"
RESEARCH = DATA / "research-2026-10-28"
SPEC = "cases/trade-complexity/spec/revamp-2026-10.md (frozen in ca6dbbf, with its dated amendments)"
SEED = 360                                    # the old case's layout seed (Indonesia's ISO numeric)

BUCKET = "raw-data-open-study"
BUCKET_OLD = f"{BUCKET}/cases/trade-complexity/data"   # the old case's data (BACI HS92 zip, population, codes)
BACI_HS92_ZIP = "BACI_HS92_V202601.zip"
BACI_HS92_BYTES = 2_417_732_497              # the bucket's copy and CEPII's file have this size (checked 2026-10-29)
BACI_HS12_ZIP = "BACI_HS12_V202601.zip"
BACI_HS12_URL = "https://www.cepii.fr/DATA_DOWNLOAD/baci/data/BACI_HS12_V202601.zip"
BACI_HS12_BYTES = 1_267_950_839               # CEPII Content-Length, 2026-10-29
BACI_LICENCE = "Etalab Open Licence 2.0 (CEPII BACI, release 202601)"

# ── partners (spec: "Records") ───────────────────────────────────────────────────────────────────────────────
BACI_IDN, BACI_CHN, BACI_MYS = 360, 156, 458
BACI_TWN = 490                                # "Other Asia, nes": Taiwan, as in the old case (D-P3)
ASEAN9 = ("BRN", "KHM", "LAO", "MYS", "MMR", "PHL", "SGP", "THA", "VNM")   # the nine other members
TR1B_PARTNERS = {"China": ("CHN",), "Japan": ("JPN",), "United States": ("USA",), "ASEAN": ASEAN9}
PEERS = ("VNM", "THA", "MYS", "PHL")          # TR-5a's four peers

# ── products (spec: "Products"); codes are prefixes of HS6/HS8 strings ────────────────────────────────────────
MIGAS = ("2709", "2710", "2711")
NICKEL_ORE = ("2604",)
NICKEL_CHAIN = ("720260", "75", "283324", "7218", "7219", "7220", "7221", "7222", "7223")
BATTERY = ("750120", "283324", "7502", "850760")
MATTE = ("750110",)
CELLS = ("850760",)
SMELTER_INPUTS = {"coal": ("2701",), "coke": ("2704",), "chromium ore": ("2610",), "graphite electrodes": ("8545",),
                  "sulphur": ("2503",), "sulphuric acid": ("2807",), "limestone and lime": ("2521", "2522"),
                  "nickel ore": ("2604",)}
COAL = ("2701", "2702")
PALM = ("1511", "1513")
CPO, OTHER_PALM = "151110", "151190"
FOOD = {"soybeans": ("1201",), "corn": ("1005",), "sugar": ("1701",), "beef": ("0201", "0202"), "rice": ("1006",)}
CLOTHING = ("61", "62")
FIBRES = tuple(f"{c}" for c in range(50, 61))
FOOTWEAR = ("64",)

# ── TR-1a stages (BEC Rev.4 via WITS H0->BE; spec: "Stages of processing") ──────────────────────────────────────
BEC_RAW = ("111", "112", "21", "31")
BEC_PROCESSED = ("121", "22", "322", "42", "53")
BEC_FINISHED = ("122", "321", "41", "51", "521", "522", "61", "62", "63")
TR1A = dict(before=(2000, 2002), after=(2022, 2024), toward=10.0, raw=-10.0, none=5.0,
            bec5_before=(2012, 2014), bec5_after=(2022, 2024))

# ── TR-1b, TR-1c ─────────────────────────────────────────────────────────────────────────────────────────────
TR1B = dict(export_years=tuple(range(2002, 2025)), import_years=tuple(range(2017, 2025)),
            chapter_release_years=(2015, 2020, 2024), top=5, tol_pts=2.0, n_pairs=115, pass_pairs=104)
TR1C = dict(years=(2022, 2023, 2024), share=2.0 / 3.0)

# ── TR-2a: ESDM year-end biodiesel figures, million kL, as the spec lists them (fuel-food.md 3.2) ───────────────
BIODIESEL_MKL = {2017: 2.75, 2018: 3.75, 2019: 6.39, 2020: 8.46, 2022: 10.45, 2023: 12.2, 2024: 13.15, 2025: 14.2}
TR2A = dict(steps=(2018, 2019, 2020, 2023, 2025), half=0.5, replaced=4, some=2)
TR2B = dict(years=tuple(range(2009, 2026)), mostly=12)
TR2C = dict(diesel_from=(2026, 7), diesel_min_months=3, base_years=(2023, 2024), rice_year=2025, corn_year=2025,
            share=0.05, diesel_parents=("271019", "271020"), rice_parent="100630", corn_parent="100590",
            diesel_words=("gas oil", "gasoil", "diesel"), rice_exclude_words=("glutinous", "fragrant", "parboiled"),
            # the 2022 tariff book lists these under its fragrant-rice subheading, as its next line, "Other fragrant
            # rice", shows; BPS's flattened descriptions drop that subheading (spec Amendment 1)
            rice_fragrant_varieties=("hom mali", "basmati", "malys"),
            diesel_statement="«mulai tahun ini, 1 Juli 2026 kita tidak lagi mengimpor solar dari luar negeri» "
                             "(President Prabowo, state address, 14 August 2026)",
            rice_statement="«Kenaikan produksi tersebut menghasilkan surplus beras sebesar 3,52 juta ton, sehingga Indonesia "
                           "tidak melakukan impor beras konsumsi sepanjang tahun 2025.» (the President's press bureau, "
                           "BPMI Setpres, release of 7 January 2026; spec Amendment 8)")

# ── TR-3a, TR-3b ─────────────────────────────────────────────────────────────────────────────────────────────
TR3A = dict(before=(2008, 2010), after=(2012, 2014), idn_min=15.0, beyond=10.0, malaysia=-10.0, none=5.0)
TR3B = dict(base={2024: (29.535, 23.859), 2025: (32.343, 24.772)}, biodiesel_2025=12.704, year=2026,
            fell=-3.0, abroad=3.0, none=1.0, biodiesel_rise=1.5)

# ── TR-4a..TR-4c ─────────────────────────────────────────────────────────────────────────────────────────────
USGS_NI_T = {2017: 355_000, 2018: 606_000, 2019: 853_000, 2023: 2_030_000, 2024: 2_310_000, 2025: 2_600_000}
# Reported only (TR-4a's "old case's 2013-15 base"): the editions saved in the research archive.
USGS_NI_T_OLD_BASE = {2013: (440_000, "USGS MCS 2015"), 2014: (240_000, "USGS MCS 2015, estimate"),
                      2015: (129_600, "USGS Minerals Yearbook 2019, Indonesia")}
TR4A = dict(before=(2017, 2019), after=(2023, 2025), volume=2.0 / 3.0, price=1.0 / 3.0, old_base=(2013, 2015))
# 2023-2025, the years ESDM's ore figure counts every smelter (spec Amendment 2; the frozen window was 2021-2025)
TR4B = dict(years=(2023, 2024, 2025), ore_years=(2017, 2018, 2019), ore_2013=2013, mark=3.3, floor=1.0,
            lakin_2024_mt=176.080)
TR4C = dict(years=(2022, 2023, 2024, 2025), share=0.20, series_from=2019)

# ── TR-5a ────────────────────────────────────────────────────────────────────────────────────────────────────
TR5A = dict(gate_years=tuple(range(2012, 2025)), gate_pts=3.0, first=2012, last=2024, rose=3.0, fell=-3.0,
            windows=((2011, 2013), (2022, 2024)), wdi="TX.VAL.MANF.ZS.UN")

# ── TR-6a ────────────────────────────────────────────────────────────────────────────────────────────────────
TR6A = dict(years=(2020, 2021, 2022), extend=(2023, 2024, 2025), tol_pts=3.0)

# ── TR-7a, TR-7b ─────────────────────────────────────────────────────────────────────────────────────────────
TR7A = dict(first_q=(2010, 1), lag=4, nw_lags=4, mark=0.10, min_quarters=40, seki_row=13)
TR7B = dict(provinces=("Sulawesi Tengah", "Sulawesi Tenggara", "Maluku Utara"), years=(2014, 2025),
            rise=100_000, factor=2.0)

# ── complexity (spec: "Product complexity"; the old case's definitions, unchanged) ──────────────────────────────
MIN_POPULATION = 1_000_000
MIN_TRADE_KUSD = 1_000_000                    # US$1 billion of trade (exports + imports) in the year; BACI v is kUSD
MACHINERY = ("84", "85", "87", "90")
RAW_CHAPTERS = tuple(f"{c:02d}" for c in range(1, 28))
PHI = 0.55
TR8A = dict(absent=(2007, 2008, 2009), absent_rca=0.5, present=(2022, 2023, 2024), present_rca=1.0, pci_year=2024,
            spread=5, chapters_out=("25", "26", "72", "73", "74", "75", "76", "78", "79", "80", "81"),
            headings_out=("2818", "2825", "2833", "7106", "7107", "7108", "7109", "7110", "7111", "7112"),
            density_windows=((2013, 2015), (2022, 2024)))
TR8B = dict(windows={"HS92 2020-2022": ("HS92", (2020, 2022)), "HS92 2022-2024": ("HS92", (2022, 2024)),
                     "HS12 2022-2024": ("HS12", (2022, 2024))}, top=50, stable=0.60, unstable=0.40, also_top=100)

# ── prices ───────────────────────────────────────────────────────────────────────────────────────────────────
MUV_BASE_YEAR = 2010


# ════════════════════════════════════════════════════════════════════════════════════════════════════════════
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


def md5_file(p: Path) -> str:
    h = hashlib.md5()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def code_hashes() -> dict:
    here = Path(__file__).resolve().parent
    return {f"cases/trade-complexity/pipeline/{p.name}": md5_file(p) for p in sorted(here.glob("tr_*.py"))}


def _clean(o):
    """Strict JSON: numpy scalars to Python, NaN and infinities to null."""
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)):
        return [_clean(v) for v in o]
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


def read_json(path: Path):
    return json.loads(Path(path).read_text())


def manifest(folder: Path, **fields) -> dict:
    """Write folder/manifest.json: what, source, licence, fetch time, and every file's bytes and sha256."""
    files = {}
    for p in sorted(folder.rglob("*")):
        if p.is_file() and p.name != "manifest.json" and not p.name.endswith((".tmp", ".part")):
            files[str(p.relative_to(folder))] = {"bytes": p.stat().st_size, "sha256": sha256_file(p)}
    m = {**fields, "files": files, "written": utc_now()}
    write_json(folder / "manifest.json", m)
    return m


def source_ref(p: Path) -> dict:
    """Identity of a saved source file (for manifests): repo-relative path, bytes, sha256."""
    p = Path(p)
    try:
        rel = str(p.resolve().relative_to(REPO))
    except ValueError:
        rel = str(p)
    return {"path": rel, "bytes": p.stat().st_size, "sha256": sha256_file(p)}


def bps_key() -> str:
    """The BPS WebAPI key, read from the repo's .env and never printed or written anywhere."""
    k = os.environ.get("BPS_API_KEY", "")
    env = REPO / ".env"
    if not k and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith("BPS_API_KEY="):
                k = line.split("=", 1)[1].strip().strip("'\"")
    if not k:
        raise SystemExit("BPS_API_KEY is not set (repo .env)")
    return k


def has_prefix(code: str, prefixes) -> bool:
    code = str(code)
    return any(code.startswith(p) for p in prefixes)


def inputs_identity(*names: str) -> list[dict]:
    """The manifests of the named input folders under data/revamp/inputs (or raw), as each check record cites them."""
    out = []
    for n in names:
        for base in (INPUTS, RAW, DERIVED):
            m = base / n / "manifest.json"
            if m.exists():
                j = read_json(m)
                j.pop("files", None)
                out.append({"folder": str((base / n).relative_to(CASE)), **j})
                break
        else:
            out.append({"folder": n, "missing": True})
    return out


def versions() -> dict:
    from importlib import metadata
    out = {"python": sys.version.split()[0]}
    for pkg in ("pandas", "numpy", "pyarrow", "duckdb", "ecomplexity", "networkx", "scipy", "statsmodels",
                "scikit-learn"):
        try:
            out[pkg] = metadata.version(pkg)
        except metadata.PackageNotFoundError:
            pass
    return out


def record(cid: str, what: str, rule: str, status: str, inputs: list | None = None, **kw) -> dict:
    """Write data/checks/<cid>.json and log only the outcome label."""
    rec = {"id": cid, "what": what, "rule": rule, "status": status, **kw, "spec": SPEC, "inputs": inputs or [],
           "code_md5": code_hashes(), "versions": versions(), "computed_utc": utc_now()}
    write_json(CHECKS / f"{cid}.json", rec)
    log(f"{cid}: {status}")
    return rec


class StopForAmendment(SystemExit):
    """A spec stop rule fired: the run stops before any value is read, and the lead writes a dated amendment."""

    def __init__(self, why: str):
        write_json(CHECKS / "_STOP.json", {"stopped_utc": utc_now(), "why": why, "spec": SPEC})
        print(f"STOP for an amendment: {why}", file=sys.stderr, flush=True)
        super().__init__(3)                     # run_trade_revamp.sh reads exit status 3 as the spec's stop
