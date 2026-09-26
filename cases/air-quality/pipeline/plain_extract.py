#!/usr/bin/env python3
"""Everything the plain-language page needs about the monitoring network, in one record.

WHAT THIS EMITS
    web/src/data/plain.json        inlined at build; the map, the strip, every figure
    web/public/data/plain-forecast.json   fetched only when a reader opens the forecast
                                          figure — one station's held-out 24 h trace

WHY THE NETWORK IS THE SUBJECT
    The technical dashboard leads with the forecast, which is the right lead for someone
    who came to operate a forecast. For a person asking "how bad is the air near me", the
    forecast is not the answer and cannot become one: 24 registrations exist in the
    Jabodetabek box, 16 are distinct addresses, 11 instruments ever returned an hour, and
    in the last month of the record exactly one returned 44 hours out of 703. G-E4 — three
    stations at 80% completeness over the trailing 90 days — is failed by every station,
    and the case's own decision 2 publishes that as the finding rather than the caveat.
    So this record is built around coverage in space and in time, and the forecast enters
    as the second act, with its two failures attached.

WHAT IS COMPUTED HERE, AND WHY HERE
    Rule A5 rejects arithmetic in the page template, so every figure the prose prints is
    finished in this file, including the rounded display forms. That includes:

      * the address roll-up. Registrations are grouped to three decimal places of latitude
        and longitude (~110 m), the same grouping article.py uses, so the page's 16
        markers reconcile with the dashboard's `addresses` block. Six registrations share
        one address in South Jakarta and none of the six ever reported.
      * a month-by-month coverage field. A 36 x 40 lattice of 0.025-degree squares
        (~2.8 km) is laid over the study box and, for each of the 44 months, the distance
        from every square's centre to the nearest address that returned an hour that month
        is reduced to a half-the-box figure, a maximum and three shares. The page recomputes
        the same distances at runtime to colour the squares; the same equirectangular
        formula is used in both places so the map and the sentence agree.
      * per-address monthly hours and mean level, from replicate.py's co-location series,
        which is the only record in the case carrying a per-instrument monthly history.

    COMPLETENESS IS COUNTED AGAINST THE CALENDAR, NOT AGAINST THE SENSOR.
    replicate.py's `panel.coverage.n_80` divides observed hours by the number of rows the
    station has in the feature grid, and features.py builds that grid per station from its
    own first observation to its own last. A sensor that switches on for the last five
    days of a month and reports every hour therefore scores 100% for that month. In
    2026-03 one station returned 36 hours and is counted at 80%-plus. Eleven of the 44
    months differ between the two definitions. Nothing downstream of the gate is wrong —
    G-E4 uses `completeness_90d`, which is calendar-based and zero for every station — but
    a plain-language page cannot print "complete" for 36 hours out of 744. So every
    completeness figure here divides by the hours in the calendar month, with the final
    month cut at the vintage, and the pipeline's per-span version is not republished.

WHAT IS LEFT OUT, AND WHY
    * The airshed rose (wind direction against level) and the fire series. Both are
      strong and both belong to a different question than "is anyone measuring here".
      Splitting the reader's attention across two arguments would cost the one this page
      is for. They stay on the dashboard.
    * The meteorology series in live.json. It is issue-time input, not a finding.
    * The 49-feature importance table. The finding it supports — that the model leans on
      station identity and the sensor's own recent history rather than on weather — is
      carried as three named drivers and a verdict, not as a table of scores.
    * Per-hour observations. 213 station-months of monthly aggregates answer every
      question this page asks; the hourly record is 30 MB and would answer none of them
      better.

    python3 cases/air-quality/pipeline/plain_extract.py
"""

from __future__ import annotations

import calendar
import datetime as dt
import json
import math
import pathlib

import config  # neutral station labels (config.PUBLIC_LABELS)

CASE = pathlib.Path(__file__).resolve().parent.parent
DATA = CASE / "data"
PUB = CASE / "web/public/data"
SRC = CASE / "web/src/data"
OUT = SRC / "plain.json"
FCAST = PUB / "plain-forecast.json"

# The lattice. 0.025 deg is ~2.8 km here, which is finer than the spacing of any two
# instruments that ever reported and coarse enough that 1,440 squares fit in a page
# without the browser repainting a second's worth of work on every slider step.
STEP = 0.025
M_PER_DEG_LAT = 110.574          # km
M_PER_DEG_LON = 111.320          # km at the equator, cos-corrected below

# Distance bands the field is drawn in, in km. The top band is open-ended.
KM_BANDS = [2.5, 5, 10, 20, 40]
# How far a monthly mean sits above the WHO 2021 daily guideline, in multiples of it.
WHO_GUIDELINE = 15
LEVEL_BANDS = [15, 30, 45, 60]
# Share-of-the-month bands for the completeness view.
FULL_BANDS = [0.1, 0.5, 0.8]


def km_between(lat_a: float, lon_a: float, lat_b: float, lon_b: float) -> float:
    """Equirectangular, cos-corrected at the midpoint. Over 100 km at 6 degrees south the
    error against a geodesic is under a tenth of a percent, far below the 2.8 km lattice."""
    mid = math.radians((lat_a + lat_b) / 2.0)
    dx = (lon_a - lon_b) * M_PER_DEG_LON * math.cos(mid)
    dy = (lat_a - lat_b) * M_PER_DEG_LAT
    return math.hypot(dx, dy)


def pct(x: float, dp: int = 0) -> float:
    """A percentage rounded HERE, so the page prints a field and not a calculation."""
    q = round(float(x) * 100, dp)
    return int(q) if dp == 0 else q


def month_hours(ym: str, vintage: dt.datetime) -> int:
    """Hours in this calendar month, cut at the vintage for the month still filling."""
    y, m = (int(p) for p in ym.split("-"))
    last_day = calendar.monthrange(y, m)[1]
    start = dt.datetime(y, m, 1)
    end = dt.datetime(y, m, last_day, 23)
    if end <= vintage:
        return last_day * 24
    return int((vintage - start).total_seconds() // 3600) + 1


def add_months(ym: str, k: int) -> str:
    y, m = (int(p) for p in ym.split("-"))
    t = (y * 12 + (m - 1)) + k
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


def main() -> int:
    stats = json.loads((DATA / "stats.json").read_text())
    rep = json.loads((DATA / "replication.json").read_text())
    net = json.loads((PUB / "network.json").read_text())
    back = json.loads((PUB / "backtest.json").read_text())

    vintage_txt = str(stats["vintage"]["ground_last_utc"])[:19]
    vintage = dt.datetime.fromisoformat(vintage_txt)
    bbox = [float(v) for v in net["bbox"]]
    lo0, la0, lo1, la1 = bbox

    # ── addresses ────────────────────────────────────────────────────────────────
    # An OpenAQ "location" is a registration, not an instrument and not a place. Six of
    # them are the same rooftop in South Jakarta. Grouping to 3 dp reproduces article.py's
    # `addresses` block, so the plain page's marker count and the dashboard's agree.
    # stats.json's copy of the inventory is the superset — network.json drops p95 — so the
    # roll-up reads that and takes only the box from the web export.
    registrations = stats["network"]["stations"]
    groups: dict[tuple[float, float], dict] = {}
    for s in registrations:
        key = (round(float(s["lat"]), 3), round(float(s["lon"]), 3))
        g = groups.setdefault(key, {
            "lat": key[0], "lon": key[1], "regs": [], "providers": [],
        })
        g["regs"].append(s)
        if s["provider"] not in g["providers"]:
            g["providers"].append(s["provider"])

    # ── per-instrument monthly history ───────────────────────────────────────────
    series = rep["colocation"]["series"]           # location_id -> {name, provider, monthly}
    months = sorted({m["ym"] for v in series.values() for m in v["monthly"]})
    # The record must be a continuous axis or a slider lies about the gaps in it.
    full_months = [months[0]]
    while full_months[-1] != months[-1]:
        full_months.append(add_months(full_months[-1], 1))
    months = full_months
    m_index = {ym: i for i, ym in enumerate(months)}
    hours_possible = [month_hours(ym, vintage) for ym in months]

    by_loc = {int(k): v for k, v in series.items()}

    addresses = []
    for key, g in groups.items():
        ids = [int(s["location_id"]) for s in g["regs"]]
        # hours[i] / level[i] describe this address in month i: the hours the best-
        # reporting instrument here returned, and the mean it read over them. Where two
        # instruments share the address (one pair does, 43 m apart) the fuller record is
        # the one drawn, and the divergence between them is told in the prose instead of
        # being averaged away into a single dot.
        # who[i] indexes names[] — WHICH registration here reported in month i. The address
        # label is the longest record at the spot, and at the one shared address that is
        # the instrument that died: naming the survivor after its dead neighbour would be
        # the exact misattribution this page is about.
        hours = [0] * len(months)
        level: list[float | None] = [None] * len(months)
        n_inst = [0] * len(months)
        who: list[int | None] = [None] * len(months)
        reg_names = [s["name"].strip() for s in g["regs"]]
        for slot, lid in enumerate(ids):
            v = by_loc.get(lid)
            if not v:
                continue
            for rec in v["monthly"]:
                i = m_index.get(rec["ym"])
                if i is None or not rec["n"]:
                    continue
                n_inst[i] += 1
                if rec["n"] > hours[i]:
                    hours[i] = int(rec["n"])
                    level[i] = round(float(rec["mean"]), 1)
                    who[i] = slot
        ever = [s for s in g["regs"] if (s.get("n_hours") or 0) > 0]
        live = [s for s in g["regs"] if s.get("status") == "live"]
        reported = [i for i, h in enumerate(hours) if h]
        stale_days = [s["days_stale"] for s in g["regs"] if s.get("days_stale") is not None]
        # The name a reader will recognise: the registration here with the longest record,
        # falling back to the first if none of them ever reported.
        best = max(g["regs"], key=lambda s: (s.get("n_hours") or 0))
        addresses.append({
            "id": f"a{len(addresses):02d}",
            "lat": g["lat"], "lon": g["lon"],
            "name": best["name"].strip(),
            "names": reg_names,
            "reg_providers": [s["provider"] for s in g["regs"]],
            "reg_hours": [int(s.get("n_hours") or 0) for s in g["regs"]],
            "reg_stale": [s.get("days_stale") for s in g["regs"]],
            "providers": g["providers"],
            "n_reg": len(g["regs"]),
            "n_ever": len(ever),
            "n_live": len(live),
            "days_stale": min(stale_days) if stale_days else None,
            # the date itself, so the page can print it rather than a count of days that
            # is only true on the day the inventory was taken
            "last_date": max((str(s["last_utc"])[:10] for s in g["regs"] if s.get("last_utc")),
                             default=None),
            "hours_total": sum(int(s.get("n_hours") or 0) for s in g["regs"]),
            "mean_pm25": (round(sum(float(s["mean_pm25"]) * (s.get("n_hours") or 0)
                                    for s in ever)
                                / sum((s.get("n_hours") or 0) for s in ever), 1)
                          if ever else None),
            "p95_pm25": (round(max(float(s["p95_pm25"]) for s in ever), 1) if ever else None),
            "first_ym": months[reported[0]] if reported else None,
            "last_ym": months[reported[-1]] if reported else None,
            "n_months": len(reported),
            "hours": hours,
            "level": level,
            "n_inst": n_inst,
            "who": who,
        })
    # Draw order and row order: the addresses still alive first, then by how recently they
    # spoke. The matrix then reads as a staircase rather than as scattered confetti.
    addresses.sort(key=lambda a: (-(m_index[a["last_ym"]] if a["last_ym"] else -1),
                                  -a["hours_total"]))
    for i, a in enumerate(addresses):
        a["id"] = f"a{i:02d}"

    # ── the coverage field, month by month ───────────────────────────────────────
    nx = int(round((lo1 - lo0) / STEP))
    ny = int(round((la1 - la0) / STEP))
    centres = [(la0 + (j + 0.5) * STEP, lo0 + (i + 0.5) * STEP)
               for j in range(ny) for i in range(nx)]

    def field(active: list[dict]) -> dict | None:
        if not active:
            return None
        d = sorted(min(km_between(clat, clon, a["lat"], a["lon"]) for a in active)
                   for clat, clon in centres)
        n = len(d)

        def share_within(t: float) -> float:
            lo, hi = 0, n
            while lo < hi:                      # bisect_right without the import
                mid = (lo + hi) // 2
                if d[mid] <= t:
                    lo = mid + 1
                else:
                    hi = mid
            return lo / n
        return {
            "half_km": round(d[n // 2], 1),
            "max_km": round(d[-1], 1),
            "within5_pct": pct(share_within(5.0)),
            "within10_pct": pct(share_within(10.0)),
            "within20_pct": pct(share_within(20.0)),
        }

    month_rows = []
    for i, ym in enumerate(months):
        active = [a for a in addresses if a["hours"][i]]
        full = [a for a in addresses if a["hours"][i] / hours_possible[i] >= 0.8]
        # station_hours is a SUM over reporting addresses and can exceed the hours in the
        # month; `expected` is what those same addresses could have sent. Dividing the sum
        # by one month's hours — the obvious mistake — reads 949 of 744 for August 2023.
        obs = sum(a["hours"][i] for a in addresses)
        lead = max(active, key=lambda a: a["hours"][i]) if active else None
        f = field(active) or {}
        month_rows.append({
            "ym": ym,
            "n_report": len(active),
            "n_full": len(full),
            "n_inst": sum(a["n_inst"][i] for a in addresses),
            "station_hours": obs,
            "expected": len(active) * hours_possible[i],
            "hours_possible": hours_possible[i],
            "share_pct": pct(obs / (len(active) * hours_possible[i])) if active else 0,
            "best_hours": lead["hours"][i] if lead else 0,
            "best_name": lead["names"][lead["who"][i]] if lead else None,
            **f,
        })

    latest = month_rows[-1]
    peak = max(month_rows, key=lambda r: (r["n_report"], r["n_full"]))
    paper = field(addresses)                    # every address, working or not
    ever_addr = [a for a in addresses if a["n_ever"]]
    ever_field = field(ever_addr)

    # ── the survivor ─────────────────────────────────────────────────────────────
    # Not the address, the instrument. Two registrations share the address 43 m apart and
    # the one with the longer record is the one that died in June 2025; the page must name
    # the one that is actually still sending.
    alive = max(registrations, key=lambda s: (s["status"] == "live",
                                              int(s.get("n_hours") or 0)))
    alive_addr = next(a for a in addresses
                      if round(float(alive["lat"]), 3) == a["lat"]
                      and round(float(alive["lon"]), 3) == a["lon"])
    survivor = {
        "name": alive["name"].strip(),
        "provider": alive["provider"],
        "address_id": alive_addr["id"],
        "address_name": alive_addr["name"],
        "days_stale": alive["days_stale"],
        "hours_total": int(alive["n_hours"] or 0),
        "hours_last_month": alive_addr["hours"][-1],
        "hours_possible": hours_possible[-1],
        "share_pct": pct(alive_addr["hours"][-1] / hours_possible[-1]),
        "last90_pct": pct(alive.get("completeness_90d") or 0.0),
        "mean_pm25": alive["mean_pm25"],
    }

    lat_span = round((max(a["lat"] for a in ever_addr) - min(a["lat"] for a in ever_addr))
                     * M_PER_DEG_LAT, 0)
    lon_span = round((max(a["lon"] for a in ever_addr) - min(a["lon"] for a in ever_addr))
                     * M_PER_DEG_LON * math.cos(math.radians((la0 + la1) / 2)), 0)
    box_km_x = round((lo1 - lo0) * M_PER_DEG_LON * math.cos(math.radians((la0 + la1) / 2)), 0)
    box_km_y = round((la1 - la0) * M_PER_DEG_LAT, 0)

    # ── observed levels ──────────────────────────────────────────────────────────
    obs = stats["observed"]
    thr = rep["thresholds"]
    prov = rep["providers"]
    colo = rep["colocation"]["pairs"][0]
    diurnal = obs["diurnal"]
    worst_hour = max(diurnal, key=lambda r: r["pm25"])
    best_hour = min(diurnal, key=lambda r: r["pm25"])
    worst_month = max(obs["monthly"], key=lambda r: r["pm25"])
    best_month = min(obs["monthly"], key=lambda r: r["pm25"])

    # ── the forecast, and the two things it cannot do ────────────────────────────
    h24 = next(e for e in stats["model"]["eval"] if e["horizon_h"] == 24)
    echo24 = next(h for h in rep["horizons"] if h["horizon_h"] == 24)
    best_base = min((b for b in echo24["baselines"]), key=lambda b: b["mae"])
    boot = rep["bootstrap24"]
    ladder = rep["episodes"]["ladder"]
    ceiling = next(c for c in rep["episodes"]["ceiling"] if c["horizon_h"] == 24)
    drivers = [d["feature"] for d in stats["model"]["top_drivers"][:8]]

    # The registered gate names carry statistician's words — one of them is literally
    # "Episode recall" — and rule A3 forbids those in the prose. So each gate is restated
    # here as the question it actually asks, and the page renders the restatement. The id
    # travels with it so a reader can match the row to the dashboard.
    GATE_PLAIN = {
        "G-E1": "Does the day-ahead forecast beat simply repeating the last reading?",
        "G-E2": "Does it beat that at every lead time, from one hour to three days?",
        "G-E3": "Does it warn about more than half of the hours that turn out unhealthy?",
        "G-E4": "Are at least three sensors returning four fifths of their hours, "
                "over three months?",
        "G-E5": "Does the band the forecast draws around itself hold as many readings "
                "as it claims?",
        "G-E6": "Is the forecast driven by the weather, rather than by the sensor's "
                "own recent history?",
    }
    gates = [{"id": g["id"], "plain": GATE_PLAIN[g["id"]], "status": g["status"]}
             for g in stats["gates"]]

    MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July",
                   "August", "September", "October", "November", "December"]
    no_full = [r["ym"] for r in month_rows if not r["n_full"]]
    alone = [r["ym"] for r in month_rows if r["n_report"] == 1]
    three_plus = [r["ym"] for r in month_rows if r["n_report"] >= 3]

    # The starkest month where the two definitions of "complete" disagree: the sensor is
    # counted at four fifths of its own switched-on hours and at a rounding error of the
    # calendar's. Picked by the widest gap rather than named by hand, so the page's example
    # follows the data if the record moves.
    span_full = {c["ym"]: c["n_80"] for c in rep["panel"]["coverage"]}
    trap_ym, trap = None, -1.0
    for i, ym in enumerate(months):
        if not span_full.get(ym) or month_rows[i]["n_full"]:
            continue
        gap = 1.0 - month_rows[i]["best_hours"] / hours_possible[i]
        if gap > trap:
            trap, trap_ym = gap, ym
    ti = m_index[trap_ym] if trap_ym else -1
    trap_rec = {
        "ym": months[ti],
        "hours": month_rows[ti]["best_hours"],
        "hours_possible": hours_possible[ti],
        "share_pct": pct(month_rows[ti]["best_hours"] / hours_possible[ti]),
        "name": month_rows[ti]["best_name"],
    }

    out = {
        "generated_utc": stats["generated_utc"],
        "vintage": {
            "ground_first": str(stats["vintage"]["ground_first_utc"])[:10],
            "ground_last": str(stats["vintage"]["ground_last_utc"])[:10],
            "cut": str(stats["vintage"]["era5_split_cut_utc"])[:10],
        },
        "bbox": bbox,
        "grid": {"step": STEP, "nx": nx, "ny": ny, "n": nx * ny,
                 "cell_km": round(STEP * M_PER_DEG_LAT, 1),
                 "box_km_x": box_km_x, "box_km_y": box_km_y},
        "km_bands": KM_BANDS,
        "level_bands": LEVEL_BANDS,
        "full_bands": FULL_BANDS,
        "who_guideline": WHO_GUIDELINE,

        "network": {
            "n_registered": len(registrations),
            "n_addresses": len(addresses),
            "n_ever": sum(a["n_ever"] for a in addresses),
            "n_never": sum(a["n_reg"] - a["n_ever"] for a in addresses),
            "n_addr_ever": len(ever_addr),
            "n_addr_never": len(addresses) - len(ever_addr),
            # Of the addresses that ever spoke, how many have since gone quiet. The panel
            # the forecast was scored on is made almost entirely of these.
            "n_addr_gone": sum(1 for a in ever_addr if not a["hours"][-1]),
            "n_live": stats["network"]["n_live"],
            "n_stale": stats["network"]["n_stale"],
            "n_silent": stats["network"]["n_silent"],
            "n_modelled": stats["network"]["n_modelled"],
            # The crowded rooftop: most registrations at one address, and how many of them
            # ever returned an hour.
            "crowded": max(({"n_reg": a["n_reg"], "n_ever": a["n_ever"], "name": a["name"]}
                            for a in addresses), key=lambda r: r["n_reg"]),
            "gate_e4_stations": 0,
            "gate_e4_threshold": 3,
            # The register marks two as live; one of the two has never returned an hour to
            # this record. Published so the plain page can reconcile "2 live" with "one
            # sensor reporting" instead of appearing to contradict the dashboard.
            "n_live_no_record": sum(
                1 for s in registrations
                if s["status"] == "live" and not (s.get("n_hours") or 0)),
        },
        "coverage": {
            "paper": paper,                     # every address on the register
            "ever": ever_field,                 # addresses that ever returned an hour
            "now": {k: latest[k] for k in ("half_km", "max_km", "within5_pct",
                                           "within10_pct", "within20_pct") if k in latest},
            "sensor_span_km_x": lon_span,
            "sensor_span_km_y": lat_span,
        },
        "months": months,
        "hours_possible": hours_possible,
        "month_rows": month_rows,
        "addresses": addresses,
        "peak": {"ym": peak["ym"], "n_report": peak["n_report"],
                 "n_inst": peak["n_inst"], "n_full": peak["n_full"],
                 "station_hours": peak["station_hours"], "share_pct": peak["share_pct"],
                 "half_km": peak.get("half_km"),
                 "within10_pct": peak.get("within10_pct")},
        "latest": {"ym": latest["ym"], "n_report": latest["n_report"],
                   "n_full": latest["n_full"], "station_hours": latest["station_hours"],
                   "hours_possible": latest["hours_possible"],
                   "best_name": latest["best_name"],
                   "best_hours": latest["best_hours"],
                   "share_pct": latest["share_pct"],
                   "half_km": latest.get("half_km"),
                   "max_km": latest.get("max_km")},
        "survivor": survivor,
        "spans": {
            "n_months": len(months),
            "n_months_no_full": len(no_full),
            "n_months_alone": len(alone),
            "last_ym_three_plus": three_plus[-1] if three_plus else None,
            "first_ym": months[0], "last_ym": months[-1],
        },
        "completeness_trap": trap_rec,

        "observed": {
            "mean": obs["mean_pm25"],
            "p95": obs["p95_pm25"],
            "days_over_guideline_pct": pct(thr["days_over_who15"], 1),
            "days_over_unhealthy_pct": pct(thr["days_over_ep"], 1),
            "n_days": thr["n_days"],
            "unhealthy_threshold": thr["episode_threshold"],
            "station_mean_min": round(thr["station_mean_min"], 1),
            "station_mean_max": round(thr["station_mean_max"], 1),
            "worst_hour": worst_hour, "best_hour": best_hour,
            "worst_hour_label": f"{worst_hour['hour']:02d}:00",
            "best_hour_label": f"{best_hour['hour']:02d}:00",
            "worst_month": worst_month, "best_month": best_month,
            "worst_month_name": MONTH_NAMES[worst_month["month"] - 1],
            "best_month_name": MONTH_NAMES[best_month["month"] - 1],
            "diurnal": diurnal,
            "monthly": obs["monthly"],
            "reference_mean": round(prov["reference_mean"], 1),
            "consumer_mean": round(prov["consumer_mean"], 1),
            "consumer_over_reference_pct": pct(
                prov["consumer_mean"] / prov["reference_mean"] - 1),
            "colocation": {"m": colo["m"], "hours": colo["n"],
                           "typical_gap": round(colo["mae"], 2),
                           "a_name": colo["a_name"], "b_name": colo["b_name"],
                           "a_mean": round(colo["a_mean"], 1),
                           "b_mean": round(colo["b_mean"], 1),
                           # The last month the pair overlapped, which is where the page's
                           # sharpest sentence comes from: the survivor read 9.9 and its
                           # neighbour 63.0 over the same hours, and then the neighbour
                           # stopped. Nothing left in the box can check the survivor.
                           "last_shared": {
                               "ym": colo["monthly"][-1]["ym"],
                               "hours": colo["monthly"][-1]["n"],
                               "a_mean": round(colo["monthly"][-1]["a"], 1),
                               "b_mean": round(colo["monthly"][-1]["b"], 1)}},
        },

        "forecast": {
            "horizon_h": 24,
            "typical_miss": round(h24["model_mae"], 2),
            "persist_miss": round(h24["persistence_mae"], 2),
            "skill_persist_pct": pct(h24["skill_mae_vs_persistence"], 1),
            "best_base_name": best_base["name"],
            "best_base_spec": best_base["spec"],
            "best_base_miss": round(best_base["mae"], 2),
            "skill_best_pct": pct(echo24["skill_vs_best"], 1),
            "skill_best_lo_pct": pct(boot["b_roll24"]["lo"], 1),
            "skill_best_hi_pct": pct(boot["b_roll24"]["hi"], 1),
            "gate_threshold_pct": 15,
            "band_nominal_pct": 80,
            "band_actual_per_100": pct(h24["pi80_coverage"]),
            "unhealthy_caught_per_100": pct(h24["model_episode_recall"]),
            "unhealthy_needed_per_100": 50,
            "unhealthy_hours": h24["episode_n_obs"],
            "ladder": [{"threshold": r["threshold"], "label": r["label"],
                        "n_observed": r["n_observed"], "n_predicted": r["n_predicted"],
                        "caught_per_100": pct(r["recall"])} for r in ladder],
            "highest_predicted": round(ceiling["pred_max"], 1),
            "highest_observed": round(ceiling["obs_max"], 1),
            "drivers": drivers,
            "driver_words": {
                "station_idx": "which sensor it is",
                "pm25": "the sensor's newest reading",
                "doy_cos": "the time of year",
                "pm25_lag24": "the same hour yesterday",
                "pm25_roll6": "the last six hours' average",
                "pm25_lag48": "the same hour two days ago",
                "fire_region_3d": "fires upwind over three days",
                "doy": "the day of the year",
            },
            "unseen": {
                "name": rep["unseen"]["fresh"][0]["name"],
                "skill_pct": pct(rep["unseen"]["fresh"][0]["skill_persist"], 1),
                "seen_skill_pct": pct(rep["unseen"]["seen_mean_skill"], 1),
            },
            "trace_url": "data/plain-forecast.json",
        },
        "gates": gates,
        "gates_passed": stats["gates_passed"],
        "gates_total": stats["gates_total"],
    }
    OUT.write_text(json.dumps(config.scrub_labels(out), separators=(",", ":"), ensure_ascii=False) + "\n")

    # ── optional payload: one station's held-out 24 h trace ──────────────────────
    # Not downsampled. The whole point of this figure is the spikes the forecast never
    # reaches, and every thinning rule that keeps the file small also shaves the spikes.
    # Parallel arrays with an hour offset instead of 2,963 ISO timestamps: same series,
    # a fifth of the bytes.
    rows = back["rows"]
    t0 = dt.datetime.fromisoformat(rows[0]["t"])
    trace = {
        "station": back["station_name"],
        "horizon_h": back["horizon_h"],
        "start_utc": rows[0]["t"],
        "end_utc": rows[-1]["t"],
        "n": len(rows),
        "unhealthy_threshold": thr["episode_threshold"],
        "h": [int((dt.datetime.fromisoformat(r["t"]) - t0).total_seconds() // 3600)
              for r in rows],
        "y": [None if r["y"] is None else round(float(r["y"]), 1) for r in rows],
        "p": [None if r["p"] is None else round(float(r["p"]), 1) for r in rows],
        "lo": [None if r["lo"] is None else round(float(r["lo"]), 1) for r in rows],
        "hi": [None if r["hi"] is None else round(float(r["hi"]), 1) for r in rows],
    }
    ys = [v for v in trace["y"] if v is not None]
    ps = [v for v in trace["p"] if v is not None]
    trace["obs_max"] = max(ys)
    trace["pred_max"] = max(ps)
    trace["n_unhealthy"] = sum(1 for v in ys if v >= thr["episode_threshold"])
    trace["n_very_unhealthy"] = sum(1 for v in ys if v >= 125.5)
    trace["n_pred_very_unhealthy"] = sum(1 for v in ps if v >= 125.5)
    trace["inside_band_per_100"] = pct(
        sum(1 for i in range(len(rows))
            if trace["y"][i] is not None and trace["lo"][i] is not None
            and trace["lo"][i] <= trace["y"][i] <= trace["hi"][i]) / len(ys))
    FCAST.write_text(json.dumps(trace, separators=(",", ":")) + "\n")

    print(f"[plain] {len(addresses)} addresses from {len(registrations)} registrations; "
          f"{out['network']['n_ever']} instruments ever reported")
    print(f"[plain] {len(months)} months {months[0]}..{months[-1]}; "
          f"peak {peak['ym']} at {peak['n_report']} addresses, "
          f"latest {latest['ym']} at {latest['n_report']} "
          f"({latest['best_hours']} of {latest['hours_possible']} h)")
    print(f"[plain] lattice {nx}x{ny} = {nx * ny} squares of {STEP} deg "
          f"({out['grid']['cell_km']} km) over {box_km_x:.0f} x {box_km_y:.0f} km")
    print(f"[plain] half the box is further than: register {paper['half_km']} km, "
          f"ever-reported {ever_field['half_km']} km, "
          f"{latest['ym']} {latest.get('half_km')} km")
    print(f"[plain] {OUT.relative_to(CASE)}  {OUT.stat().st_size / 1024:.0f} KB  "
          f"(inlined at build)")
    print(f"[plain] {FCAST.relative_to(CASE)}  {FCAST.stat().st_size / 1024:.0f} KB  "
          f"(fetched on demand)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
