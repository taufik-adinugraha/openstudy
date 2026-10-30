"""Ground records: NEA hourly PM2.5 and 24-hour PSI, AERONET daily AOD, the 2019 Palangka Raya network, Singapore's
weekly polyclinic series and holidays (spec "Ground data", "Health records", G-1, Q4-2, Q6).

Parsers turn the raw files (data/raw/) into plain Python tables; the day rules are the spec's. Nothing here is run
on real data before the order of scoring.

Readings applied here:
- an NEA hour belongs to the Singapore (UTC+8) day of its time stamp, as product steps do (spec "Products": a step
  belongs to the local day its time stamp falls in); NEA's stamps end their hour;
- the same region and time stamp given twice (the history file repeats four stamps) is read as their mean;
- the v1 API's October days come without the 00:00 stamp (a date= call returns 01:00-23:00), so each has at most
  23 hours; the 18-hour rule applies unchanged.
"""
from __future__ import annotations

import csv
import json
import math
import re
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path

import hh_common as c

REGIONS = ("north", "south", "east", "west", "central")


def _num(v):
    if v is None:
        return math.nan
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if s in ("", "-", "NA", "na", "null", "None"):
        return math.nan
    try:
        return float(s)
    except ValueError:
        return math.nan


def nea_ts(s: str) -> datetime:
    """NEA's local time stamps: 'd/m/yyyy H:MM', and one row written 'yyyy-mm-dd HHH:MM:SS' (hour '010')."""
    s = s.strip()
    m = re.fullmatch(r"(\d{1,2})/(\d{1,2})/(\d{4}) (\d{1,2}):(\d{2})", s)
    if m:
        d, mo, y, h, mi = map(int, m.groups())
        return datetime(y, mo, d, h, mi)
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})[ T](\d{1,3}):(\d{2})(?::(\d{2}))?(?:[+-]\d{2}:\d{2})?", s)
    if m:
        y, mo, d, h, mi = map(int, m.groups()[:5])
        return datetime(y, mo, d, h, mi)
    raise ValueError(f"unknown NEA time stamp {s!r}")


def hourly_from_csv(path: Path, time_col: str) -> dict[datetime, dict[str, float]]:
    acc: dict = defaultdict(lambda: defaultdict(list))
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            t = nea_ts(r[time_col])
            for reg in REGIONS:
                v = _num(r.get(reg))
                if math.isfinite(v):
                    acc[t][reg].append(v)
    return {t: {reg: sum(v) / len(v) for reg, v in regs.items()} for t, regs in acc.items()}


def hourly_from_v1(folder: Path, reading: str) -> dict[datetime, dict[str, float]]:
    """reading: 'pm25_one_hourly' (pm25 endpoint) or 'psi_twenty_four_hourly' (psi endpoint)."""
    acc: dict = defaultdict(lambda: defaultdict(list))
    for p in sorted(folder.glob("*.json")):
        if p.name == "manifest.json":
            continue
        j = json.loads(p.read_text())
        for it in j.get("items") or []:
            t = nea_ts(it["timestamp"][:19])
            for reg, v in ((it.get("readings") or {}).get(reading) or {}).items():
                if reg in REGIONS and math.isfinite(_num(v)):
                    acc[t][reg].append(_num(v))
    return {t: {reg: sum(v) / len(v) for reg, v in regs.items()} for t, regs in acc.items()}


def merge_hourly(*tables: dict) -> dict:
    """Later tables fill stamps the earlier ones lack (history first, then the v1 October days)."""
    out: dict = {}
    for tb in tables:
        for t, regs in tb.items():
            out.setdefault(t, regs)
    return out


def nea_daily(hourly: dict[datetime, dict[str, float]]) -> dict[date, dict]:
    """Singapore's daily PM2.5: an hour is the mean of the regions reporting, valid with >= 3 of 5; a day is valid
    with >= 18 valid hours, its value the mean of its valid hours."""
    per: dict = defaultdict(list)
    for t, regs in hourly.items():
        if len(regs) >= c.NEA_MIN_REGIONS:
            per[t.date()].append(sum(regs.values()) / len(regs))
    return {d: {"pm25": sum(v) / len(v) if len(v) >= c.MONITOR_MIN_HOURS else math.nan, "valid_hours": len(v),
                "valid": len(v) >= c.MONITOR_MIN_HOURS} for d, v in sorted(per.items())}


def psi_haze_days(hourly_psi: dict[datetime, dict[str, float]]) -> set[date]:
    """A PSI haze day: any hourly reading of the 24-hour PSI above 100 in any region (the rule the Straits Times
    used)."""
    return {t.date() for t, regs in hourly_psi.items() if any(v > c.PSI_HAZE for v in regs.values())}


def psi_max_by_day(hourly_psi: dict) -> dict[date, float]:
    out: dict = defaultdict(lambda: -math.inf)
    for t, regs in hourly_psi.items():
        if regs:
            out[t.date()] = max(out[t.date()], max(regs.values()))
    return dict(out)


# ── AERONET (UTC days, as published) ─────────────────────────────────────────────────────────────────────────
def aeronet_daily(path: Path, col: str = "AOD_500nm") -> dict[date, float]:
    lines = Path(path).read_text(errors="replace").splitlines()
    h = next(i for i, l in enumerate(lines) if l.startswith("AERONET_Site"))
    head = lines[h].split(",")
    dc, ac = head.index("Date(dd:mm:yyyy)"), head.index(col)
    out = {}
    for l in lines[h + 1:]:
        x = l.split(",")
        if len(x) <= ac:
            continue
        v = _num(x[ac])
        out[datetime.strptime(x[dc], "%d:%m:%Y").date()] = v if v > -900 else math.nan
    return out


def aeronet_days_with_value(daily: dict[date, float], year: int) -> int:
    return sum(1 for d, v in daily.items() if c.in_window(d) and d.year == year and math.isfinite(v))


# ── the 2019 Palangka Raya network ───────────────────────────────────────────────────────────────────────────
def pky_network(path: Path, rule: dict) -> dict:
    """City-wide daily PM2.5 (mean of sensor-days with >= 18 valid hours) and each day's highest sensor-hour.
    rule (pending amendment 'PKY network PM2.5'): {'scale', 'channels', 'min_per_hour'}. Days are Palangka Raya's
    local days (WIB, UTC+7); the file's stamps are UTC."""
    hours: dict = defaultdict(list)                  # (sensor, local hour) -> readings
    with open(path, newline="", encoding="utf-8", errors="replace") as f:
        for r in csv.DictReader(f):
            vals = [_num(r.get(ch)) for ch in rule["channels"]]
            vals = [v for v in vals if math.isfinite(v)]
            if not vals:
                continue
            t = datetime.strptime(r["date"][:19], "%Y-%m-%dT%H:%M:%S") + timedelta(hours=7)
            hours[(r["sensorid"], t.replace(minute=0, second=0))].append(rule["scale"] * sum(vals) / len(vals))
    sd: dict = defaultdict(list)                     # (sensor, day) -> valid hourly means
    for (s, h), v in hours.items():
        if len(v) >= rule["min_per_hour"]:
            sd[(s, h.date())].append(sum(v) / len(v))
    city: dict = defaultdict(list)
    peak: dict = defaultdict(lambda: -math.inf)
    for (s, d), hv in sd.items():
        peak[d] = max(peak[d], max(hv))
        if len(hv) >= c.MONITOR_MIN_HOURS:
            city[d].append(sum(hv) / len(hv))
    return {d: {"pm25": sum(v) / len(v), "sensor_days": len(v), "max_sensor_hour": peak[d]}
            for d, v in sorted(city.items())}


# ── Singapore's weekly polyclinic series and holidays ───────────────────────────────────────────────────────
POLY_LABELS = {"Acute Upper Respiratory Tract infections": "urti", "Acute Diarrhoea": "diarrhoea",
               "Chickenpox": "chickenpox", "Acute Conjunctivitis": "conjunctivitis", "HFMD": "hfmd"}


def polyclinic(path: Path) -> dict[tuple[int, int], dict[str, float]]:
    """(epi year, week) -> {illness: average daily attendances}."""
    out: dict = defaultdict(dict)
    with open(path, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            y, w = r["epi_week"].split("-W")
            lab = POLY_LABELS.get(r["disease"].strip())
            if lab:
                out[(int(y), int(w))][lab] = _num(r["no._of_cases"])
    return dict(out)


def holidays_mon_sat(holidays: set[date], year: int, week: int) -> int:
    """Public holidays falling Monday to Saturday in the epi week (Q4-2's covariate)."""
    return sum(1 for d in c.epi_week_days(year, week) if d in holidays and d.weekday() <= 5)
