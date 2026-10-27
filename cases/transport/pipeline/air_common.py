"""Shared constants for the transport case's air track (M-F, checks T-10 to T-13).

Everything here is fixed before any NO2, weather or PM2.5 value is read
(spec: cases/transport/spec/plan-2026-10.md, D-T11, M-F, amendment A1).
"""

from __future__ import annotations

import os
from datetime import date, timedelta
from pathlib import Path

CASE_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = CASE_DIR.parents[1]
DATA_DIR = CASE_DIR / "data"
RAW = DATA_DIR / "raw" / "air"            # raw downloads (archived to the bucket when processed)
WORK = DATA_DIR / "work" / "air"          # compact intermediates (derived, not raw)
CHECKS = DATA_DIR / "checks"
MEAS = DATA_DIR / "measurements"


def load_env() -> None:
    """Read the repo-root .env into os.environ without printing anything."""
    env = REPO_ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, _, v = line.partition("=")
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


# ── Satellite collection ────────────────────────────────────────────────
# GES DISC holds one NO2 collection, version 2: the full-mission reprocessing
# (RPRO, processor 2.4.0) followed by the operational stream (OFFL 2.4.0 onwards).
NO2_COLLECTION = "C2089270961-GES_DISC"        # S5P_L2__NO2____HiR version 2
NO2_SHORT = "S5P_L2__NO2____HiR.2"
OPENDAP = "https://opendap.earthdata.nasa.gov/collections/" + NO2_COLLECTION + "/granules/"
QA_MIN = 0.75
COVER_MIN = 0.50

# ── Areas ────────────────────────────────────────────────────────────────
# DKI Jakarta: geoBoundaries gbOpen IDN ADM1 (CC BY 4.0), the mainland part
# (the five administrative cities). The Thousand Islands regency is left out.
GEOB_API = "https://www.geoboundaries.org/api/current/gbOpen/IDN/ADM1/"

# Control box over the Suralaya-Cilegon power plants and industry, fixed before
# any NO2 value was read: lon 105.95-106.15 E, lat 6.05-5.85 S. It holds the
# Suralaya coal plant (about 106.03 E, 5.89 S) with its Jawa 9 and 10 units, the
# Cilegon-Ciwandan industrial estates and Krakatau Steel; it also holds Merak
# ferry port and part of Cilegon city.
CONTROL_BOX = (105.95, -6.05, 106.15, -5.85)    # west, south, east, north

# Subset box for the satellite download: both areas with a margin.
SUBSET_BOX = (105.85, -6.45, 107.05, -5.75)

# ERA5 request area (CDS order N, W, S, E), on the 0.25 degree grid.
ERA5_AREA = [-5.75, 105.75, -6.5, 107.0]

# ── Events (spec D-T11 and amendment A1) ────────────────────────────────
LEBARAN = {
    2019: date(2019, 6, 5),
    2020: date(2020, 5, 24),   # reported apart
    2021: date(2021, 5, 13),   # reported apart
    2022: date(2022, 5, 2),
    2023: date(2023, 4, 22),
    2024: date(2024, 4, 10),
    2025: date(2025, 3, 31),
    2026: date(2026, 3, 21),
}
POOLED_YEARS = [2019, 2022, 2023, 2024, 2025, 2026]
APART_YEARS = [2020, 2021]
EVENT_OFFSETS = range(-1, 4)                                        # H-1 .. H+3
BASELINE_OFFSETS = list(range(-42, -14)) + list(range(15, 43))      # H-42..H-15, H+15..H+42
FIT_HALF_WINDOW = 120                                               # days either side

PSBB = (date(2020, 4, 10), date(2020, 6, 4))          # T-13 window
PSBB_2019 = (date(2019, 4, 10), date(2019, 6, 4))     # the same days of 2019

# While another air download runs (ERA5 file transfer), the TROPOMI workers wait,
# so the track never has more than two transfers at once.
TRANSFER_FLAG = Path.home() / "logs" / "air" / "other_transfer.flag"


def wait_for_transfer_slot() -> None:
    import time
    while TRANSFER_FLAG.exists() and time.time() - TRANSFER_FLAG.stat().st_mtime < 900:
        time.sleep(3)


SEED = 20261020
DRAWS = 2000
BLOCK = 7


def days(a: date, b: date):
    d = a
    while d <= b:
        yield d
        d += timedelta(days=1)


def event_days(year: int) -> list[date]:
    h = LEBARAN[year]
    return [h + timedelta(days=k) for k in EVENT_OFFSETS]


def baseline_days(year: int) -> list[date]:
    h = LEBARAN[year]
    return [h + timedelta(days=k) for k in BASELINE_OFFSETS]


def all_event_windows() -> list[tuple[date, date]]:
    """Every event window named in M-F: Lebaran H-1..H+3 of every year, and the
    2020 restriction window of T-13. Fit sets exclude all of them."""
    out = [(LEBARAN[y] - timedelta(days=1), LEBARAN[y] + timedelta(days=3)) for y in LEBARAN]
    out.append(PSBB)
    return out


def in_event_window(d: date) -> bool:
    return any(a <= d <= b for a, b in all_event_windows())
