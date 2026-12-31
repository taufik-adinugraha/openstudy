"""Shared paths, draws, logging and records for the news-attention revamp (spec/revamp-2026-10.md, frozen in d48ae16).

Every number below that decides a result is copied from the spec; nothing here may change after a result is seen
(changes go under the spec's Amendments first). The VM steps (revamp_timing, revamp_archive, revamp_pull,
revamp_wikifiles, revamp_model) log to ~/logs/narrative/ and take ~/locks/heavy.lock for heavy work; the laptop steps
log to data/revamp/logs/. Derived tables go to data/revamp/ (git-ignored), check records to data/checks/. Anything that
is already a result (F_ev, the loud-day ranking, model scores) goes to data/revamp/unread/, which no one opens until
the checks are scored.
"""
from __future__ import annotations

import contextlib
import csv
import fcntl
import hashlib
import json
import math
import os
import sys
import time
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

CASE = Path(__file__).resolve().parents[1]
REPO = CASE.parents[1]
PIPELINE = CASE / "pipeline"
SPEC = CASE / "spec" / "revamp-2026-10.md"
EVENTS_CSV = CASE / "spec" / "events-2026-10.csv"
MILESTONES_CSV = CASE / "spec" / "milestones-2026-10.csv"
DATA = CASE / "data"
OUT = DATA / "revamp"                            # derived tables, never results
UNREAD = OUT / "unread"                          # results nobody reads before scoring
INPUTS = OUT / "inputs"                          # small fetched inputs, each with a manifest
CHECKS = DATA / "checks"
OLD_ARCHIVE = DATA / "old_archive"               # the old case's data, restored on the VM only, deleted after the run
VM_LOGS = Path.home() / "logs" / "narrative"
LAPTOP_LOGS = OUT / "logs"
HEAVY_LOCK = Path.home() / "locks" / "heavy.lock"
BUCKET_OLD = "cases/global-narrative/data"       # gs://raw-data-open-study/<this>/ (spec: "What came before")
BUCKET_NEW = "cases/global-narrative/data/revamp-2026-10"

SEED = 20261029
N_BOOT = 2000
UA = "openstudy.id research (non-commercial)"   # spec "Polite access" and "Coders"
# Wikimedia's User-Agent policy asks for contact information; without it a client counts as "unidentified" (10
# requests a minute) instead of a compliant bot (200 a minute). The spec's descriptor, with the site as contact.
UA_WIKIMEDIA = "openstudy.id research (non-commercial; https://openstudy.id)"
WIKIMEDIA_HOSTS = ("wikidata.org", "wikipedia.org", "wikimedia.org", "wmcloud.org", "wmflabs.org", "mediawiki.org")
WIKIMEDIA_MIN_INTERVAL = 0.35                    # seconds between requests: under 200 a minute

# exit codes shared by the steps and the runners
OK, ERROR, STOP, NOT_YET = 0, 1, 3, 4

# ── window, periods (spec "Window, periods and draws") ──────────────────────────────────────────────────────────
WINDOW_START = date(2017, 1, 1)
WINDOW_END = date(2026, 10, 31)
RUN_EARLIEST = date(2026, 11, 1)                 # "The run starts no earlier than 1 November 2026."
EARLY = (date(2017, 1, 1), date(2019, 12, 31))
LATE = (date(2024, 1, 1), date(2026, 10, 31))
HALVES = ((date(2017, 1, 1), date(2021, 12, 31)), (date(2022, 1, 1), date(2026, 10, 31)))
TITLES_FROM = date(2019, 9, 22)                  # <PAGE_TITLE> from 22 September 2019
GDELT3 = date(2020, 11, 16)                      # I-7
TRANSLINGUAL2 = date(2022, 1, 13)                # I-7, C-I2


def days(a: date, b: date) -> list[date]:
    """Every day from a to b, both included."""
    return [a + timedelta(n) for n in range((b - a).days + 1)]


WINDOW_DAYS = days(WINDOW_START, WINDOW_END)
assert len(WINDOW_DAYS) == 3591
MONTHS = [(y, m) for y in range(2017, 2027) for m in range(1, 13) if (y, m) <= (2026, 10)]
assert len(MONTHS) == 118
# the readers' window: September 2025 to August 2026 without November 2025
READERS_MONTHS = [(2025, 9), (2025, 10)] + [(2025, 12)] + [(2026, m) for m in range(1, 9)]
assert len(READERS_MONTHS) == 11


def month_days(y: int, m: int) -> list[date]:
    first = date(y, m, 1)
    nxt = date(y + (m == 12), m % 12 + 1, 1)
    return days(first, nxt - timedelta(1))


READERS_DAYS = [d for ym in READERS_MONTHS for d in month_days(*ym)]
assert len(READERS_DAYS) == 335

# ── countries (spec "The comparison panel and the neighbours"), FIPS 10-4 as GDELT writes them ──────────────────
INDONESIA = "ID"
SIZE_PEERS = ("PK", "NI", "BR", "BG", "RS", "ET", "MX")
ECONOMY_PEERS = ("MX", "AS", "SP", "SA", "NL")
ASEAN_PEERS = ("RP", "VM", "TH", "MY")
SHOWN_ONLY = ("US", "CH", "IN")
PANEL = tuple(dict.fromkeys(SIZE_PEERS + ECONOMY_PEERS + ASEAN_PEERS))
assert len(PANEL) == 15
NEIGHBOURS_FIPS = ("BX", "CB", "LA", "MY", "BM", "RP", "SN", "TH", "VM", "TT", "AS", "NZ", "PP")
NEIGHBOURS_ISO = ("BN", "KH", "LA", "MY", "MM", "PH", "SG", "TH", "VN", "TL", "AU", "NZ", "PG")
# Q9-b's groups (spec "Groups for Q9-b")
BRICS_GROUP = ("BR", "RS", "IN", "CH", "SF", "EG", "ET", "IR", "AE")
BRICS_APART = ("SA",)
BRICS_NAMES = ("Brazil", "Russia", "India", "China", "South Africa", "Egypt", "Ethiopia", "Iran",
               "United Arab Emirates", "Indonesia")
EU27 = ("AU", "BE", "BU", "HR", "CY", "EZ", "DA", "EN", "FI", "FR", "GM", "GR", "HU", "EI", "IT", "LG", "LH", "LU",
        "MT", "NL", "PL", "PO", "RO", "LO", "SI", "SP", "SW")
assert len(EU27) == 27
NICKEL_GROUP = ("CH",) + EU27

# ── Wikipedia and Wikidata (spec "Wikipedia and Wikidata") ──────────────────────────────────────────────────────
HOME_EDITIONS = ("id", "jv", "map-bms", "su", "bug", "bjn", "ace", "min", "gor", "ban", "mad", "nia", "btm", "bbc",
                 "bew", "kge")
NEIGHBOUR_LANGS = ("ms", "tet")
UNPUBLISHED = ("Afghanistan", "Belarus", "China", "Cuba", "Eritrea", "Hong Kong", "Iran", "Macao", "Myanmar",
               "North Korea", "Russia", "Saudi Arabia", "Syria", "Turkmenistan", "Vietnam", "Venezuela")
# "each checked at the run against the English label given"
READER_QIDS = {"Q3125978": "Bali", "Q4648": "Bali", "Q252": "Indonesia", "Q843": "Pakistan", "Q1033": "Nigeria",
               "Q155": "Brazil", "Q902": "Bangladesh", "Q159": "Russia", "Q115": "Ethiopia", "Q96": "Mexico",
               "Q408": "Australia", "Q29": "Spain", "Q851": "Saudi Arabia", "Q55": "the Netherlands",
               "Q928": "the Philippines", "Q881": "Vietnam", "Q869": "Thailand", "Q833": "Malaysia",
               "Q30": "the United States", "Q148": "China", "Q668": "India"}
COUNTRY_QIDS = tuple(q for q in READER_QIDS if q not in ("Q3125978", "Q4648"))
BALI_QIDS = ("Q3125978", "Q4648")
# K-2's classes, in the spec's order of categories; "Each ID is checked against its English label at the run"
K2_CLASSES = {
    "disasters and accidents": {"Q3839081": "disaster", "Q8065": "natural disaster", "Q7944": "earthquake",
                                "Q8070": "tsunami", "Q7692360": "volcanic eruption", "Q744913": "aviation accident"},
    "crime, terror and conflict": {"Q2223653": "terrorist attack", "Q198": "war", "Q178561": "battle"},
    "sport": {"Q349": "sport"},
    "people": {"Q5": "human"},
    "history and politics": {"Q3024240": "historical country", "Q13418847": "historical event",
                             "Q7278": "political party"},
    "culture, food and language": {"Q2095": "food", "Q34770": "language", "Q41710": "ethnic group",
                                   "Q9174": "religion", "Q17537576": "creative work"},
    "companies and organisations": {"Q43229": "organization"},
    "places and nature": {"Q2221906": "geographic location", "Q618123": "geographical feature",
                          "Q56061": "administrative territorial entity", "Q486972": "human settlement",
                          "Q16521": "taxon"},
}


# ── draws (spec: "Seed 20261029, for every draw") ───────────────────────────────────────────────────────────────
def ascii_item(item) -> str:
    """The item as ASCII text. Dates, hosts in punycode and Wikidata IDs are ASCII already; a URL or host with other
    characters has each of them percent-encoded from UTF-8 (the IRI-to-URI mapping of RFC 3987, section 3.1)."""
    s = str(item)
    if s.isascii():
        return s
    return quote(s, safe="".join(chr(c) for c in range(33, 127)))


def key(draw: str, item) -> str:
    """The SHA-256 hex digest of the ASCII text 20261029|<draw>|<item>."""
    return hashlib.sha256(f"{SEED}|{draw}|{ascii_item(item)}".encode("ascii")).hexdigest()


def ordered(draw: str, items) -> list:
    """Items in ascending key order: a smaller draw is always the start of a larger one."""
    return sorted(items, key=lambda it: key(draw, it))


def first(draw: str, items, n: int) -> list:
    return ordered(draw, items)[:n]


# ── spec files ──────────────────────────────────────────────────────────────────────────────────────────────────
def read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def iso(s: str) -> date:
    return date.fromisoformat(s)


def milestone_windows() -> dict[str, tuple[date, date]]:
    """C9-a's five pulled milestone windows (N5, N7, B3, C4, C6), from the frozen milestones file."""
    rows = {r["id"]: r for r in read_csv(MILESTONES_CSV)}
    out = {i: (iso(rows[i]["window_start_utc"]), iso(rows[i]["window_end_utc"]))
           for i in ("N5", "N7", "B3", "C4", "C6")}
    # the spec's Definitions name the same days; a difference means the file and the text disagree
    assert out == {"N5": (date(2020, 1, 1), date(2020, 1, 3)), "N7": (date(2022, 11, 30), date(2022, 12, 2)),
                   "B3": (date(2025, 1, 6), date(2025, 1, 8)), "C4": (date(2019, 8, 26), date(2019, 8, 28)),
                   "C6": (date(2022, 1, 17), date(2022, 1, 20))}, out
    return out


def baseline_days(mid: str, first_day: date) -> list[date]:
    """The first 7 by key (draw baseline-<id>) of the 28 days from 35 to 8 days before the window's first day."""
    pool = days(first_day - timedelta(35), first_day - timedelta(8))
    assert len(pool) == 28
    return sorted(first(f"baseline-{mid}", [d.isoformat() for d in pool], 7))


def milestone_pull_days() -> dict[str, list[str]]:
    out = {}
    for mid, (a, b) in milestone_windows().items():
        out[mid] = [d.isoformat() for d in days(a, b)]
        out[f"baseline-{mid}"] = baseline_days(mid, a)
    return out


# ── logging, records ────────────────────────────────────────────────────────────────────────────────────────────
_LOG_FILE: Path | None = None


def setup_log(step: str, where: str = "vm") -> Path:
    """Every line goes to stdout and to ~/logs/narrative/<step>.log (VM) or data/revamp/logs/<step>.log (laptop)."""
    global _LOG_FILE
    folder = VM_LOGS if where == "vm" else LAPTOP_LOGS
    folder.mkdir(parents=True, exist_ok=True)
    _LOG_FILE = folder / f"{step}.log"
    return _LOG_FILE


def log(*a) -> None:
    line = " ".join([datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")] + [str(x) for x in a])
    print(line, flush=True)
    if _LOG_FILE is not None:
        with open(_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def utc_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_utc() -> date:
    return datetime.now(timezone.utc).date()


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
    """MD5 of this case's revamp code and of the two old files it reuses unchanged."""
    files = sorted(PIPELINE.glob("revamp_*")) + [PIPELINE / "events.py", PIPELINE / "attribution.py"]
    return {f"cases/global-narrative/pipeline/{p.name}": md5_file(p) for p in files if p.is_file()}


def _clean(o):
    """Strict JSON: numpy scalars to Python, NaN and infinities to null, dates to ISO text."""
    if isinstance(o, dict):
        return {str(k): _clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple, set)):
        return [_clean(v) for v in o]
    if isinstance(o, (date, datetime)):
        return o.isoformat()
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
    return json.loads(path.read_text()) if path.exists() else default


def add_to_manifest(folder: Path, name: str, url: str, fetched: str, **extra) -> dict:
    """One entry per file in <folder>/manifest.json: where it came from, when, its size and SHA-256."""
    p = folder / name
    entry = {"file": name, "url": url, "fetched_utc": fetched, "bytes": p.stat().st_size, "sha256": sha256_file(p),
             **extra}
    man = read_json(folder / "manifest.json", {"files": {}})
    man["files"][name] = entry
    write_json(folder / "manifest.json", man)
    return entry


# ── environment (keys are read, never printed) ──────────────────────────────────────────────────────────────────
def env_value(name: str) -> str:
    v = os.environ.get(name, "")
    env = REPO / ".env"
    if not v and env.exists():
        for line in env.read_text().splitlines():
            if line.startswith(f"{name}="):
                v = line.split("=", 1)[1].strip().strip("'\"")
    return v


# ── the VM's shared lock for heavy work ─────────────────────────────────────────────────────────────────────────
@contextlib.contextmanager
def heavy_lock():
    HEAVY_LOCK.parent.mkdir(parents=True, exist_ok=True)
    with open(HEAVY_LOCK, "w") as fh:
        log(f"waiting for {HEAVY_LOCK}")
        fcntl.flock(fh, fcntl.LOCK_EX)
        log("heavy lock held")
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)
            log("heavy lock released")


def not_before_run_start() -> bool:
    """The run starts no earlier than 1 November 2026 (UTC)."""
    if today_utc() < RUN_EARLIEST:
        log(f"refused: today (UTC) is before {RUN_EARLIEST}, the spec's earliest start")
        return False
    return True


def free_gb(path: Path = DATA) -> float:
    st = os.statvfs(path)
    return st.f_bavail * st.f_frsize / 1e9


def sleep(s: float) -> None:
    time.sleep(s)


def main_guard(fn) -> None:
    """Run a step's main(); an exception exits with ERROR after logging it."""
    try:
        sys.exit(fn())
    except SystemExit:
        raise
    except BaseException as e:  # noqa: BLE001 — the runner needs a code, the log needs the cause
        import traceback
        log(f"ERROR {type(e).__name__}: {e}")
        for line in traceback.format_exc().splitlines():
            log("  " + line)
        sys.exit(ERROR)
