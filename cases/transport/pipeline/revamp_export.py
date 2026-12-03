"""Export the case's records for its one main page and its article (web/src/data/revamp/*.json), and the two small
files the site's tools read (web/src/data/summary.json for the check tally and typed-figure gate).

    python3 pipeline/revamp_export.py

Everything here is read from the records the pipelines wrote (data/measurements, data/checks, data/records,
data/komuter) or from the spec (each check's pass mark and its "why this mark"); nothing is typed and nothing is
computed beyond sums, shares and monthly means of what the records hold. What leaves the laptop:
  - aggregates only from the TransJakarta timetable and Satu Data Jakarta (neither states a licence): shares, medians,
    bands and monthly means; no stop, route, trip or road row;
  - BPS tables as published (reuse with attribution);
  - TomTom's published index values, credited "TomTom Traffic Index, TomTom International BV";
  - the verified outside facts (data/records/context.json), each with its source.
The finder's records (data/measurements/finder.json) are not exported: the owner's rule keeps the "your trip" finder
off unless T-5 and T-6 pass, and both failed.
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from statistics import mean

CASE = Path(__file__).resolve().parents[1]
DATA = CASE / "data"
REC, MEAS, CHK, KOM = DATA / "records", DATA / "measurements", DATA / "checks", DATA / "komuter"
# the time and cost models' result is the fourth run's (amendment A4, 3 Dec 2026); the other three are kept on record
FOURTH = CHK / "fourth-run-2026-12-03"
RUN_CHECKS = ("T-5", "T-6", "T-9")
WEB = CASE / "web" / "src" / "data"
OUT = WEB / "revamp"
SPEC = CASE / "spec" / "plan-2026-10.md"

CITIES = ["Jakarta Selatan", "Jakarta Timur", "Jakarta Pusat", "Jakarta Barat", "Jakarta Utara", "Bogor", "Bekasi",
          "Kota Bogor", "Kota Bekasi", "Kota Depok", "Tangerang", "Kota Tangerang", "Kota Tangerang Selatan"]
# how a reader knows each BPS unit; the regencies (kabupaten) and cities (kota) of the same name are told apart
SAY = {"Jakarta Selatan": "South Jakarta", "Jakarta Timur": "East Jakarta", "Jakarta Pusat": "Central Jakarta",
       "Jakarta Barat": "West Jakarta", "Jakarta Utara": "North Jakarta", "Bogor": "Bogor regency",
       "Bekasi": "Bekasi regency", "Kota Bogor": "Bogor city", "Kota Bekasi": "Bekasi city", "Kota Depok": "Depok",
       "Tangerang": "Tangerang regency", "Kota Tangerang": "Tangerang city", "Kota Tangerang Selatan": "South Tangerang"}
JAKARTA = CITIES[:5]


def load(p: Path):
    return json.loads(p.read_text()) if p.exists() else None


def write(name: str, obj) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")))


def r(x, d=4):
    return None if x is None else round(x, d)


# ── the spec's checks table: pass mark and why, read, not typed ─────────────────────────────────────────────────────
def spec_checks() -> dict:
    out = {}
    for ln in SPEC.read_text().splitlines():
        m = re.match(r"\|\s*(T-\d+)\s*\|(.*)\|(.*)\|(.*)\|\s*$", ln)
        if m:
            out[m.group(1)] = {"what": m.group(2).strip(), "pass_mark": m.group(3).strip(), "why": m.group(4).strip()}
    return out


# ── BPS commuter survey tables ─────────────────────────────────────────────────────────────────────────────────────
def komuter() -> dict:
    def table(year: int, t: int):
        d = load(KOM / str(year) / f"table_{t}.json")
        return d

    def by_label(d, cols=None, first_block=True):
        rows = d["rows"]
        if first_block:            # a table printed in blocks (by sex) repeats its labels: keep the block named "total"
            seen, keep = {}, []
            for row in rows:
                seen.setdefault(row["label"], []).append(row)
            rows = [v[-1] for v in seen.values()]   # the last block is both sexes together
        cols = cols or d["columns"]
        return {row["label"]: {c: row.get(c) for c in cols} for row in rows}

    out = {"source": None, "url": None, "released": "28 March 2024", "survey": "October 2023", "tables": {}}
    t1 = table(2023, 1)
    out["source"], out["url"] = t1["source"], t1["url"]
    for t in (1, 15, 19, 20, 25, 26, 27, 29, 33, 35, 62):
        d = table(2023, t)
        out["tables"][str(t)] = {"what": d["what"], "pages": d["pages"], "columns": d["columns"], "rows": by_label(d)}
    d28 = table(2023, 28)
    out["tables"]["28"] = {"what": d28["what"], "pages": d28["pages"], "columns": d28["columns"],
                           "rows": {row["label"]: {c: row.get(c) for c in d28["columns"]} for row in d28["rows"]}}
    d31 = table(2023, 31)
    out["tables"]["31"] = {"what": d31["what"], "pages": d31["pages"], "columns": d31["columns"], "rows": by_label(d31)}
    d70 = table(2023, 70)
    out["tables"]["70"] = {"what": d70["what"], "pages": d70["pages"], "columns": d70["columns"], "rows": by_label(d70)}
    d19_27 = table(2019, 27)
    out["y2019_modes"] = {"what": d19_27["what"], "pages": d19_27["pages"], "columns": d19_27["columns"],
                          "source": d19_27["source"], "url": d19_27["url"],
                          "total": next(row for row in d19_27["rows"] if row["label"] == "Jabodetabek")}
    out["cities"] = [{"bps": c, "say": SAY[c], "jakarta": c in JAKARTA} for c in CITIES]
    return out


# ── the opening picture: who crosses a city line, from where to where, and when they leave home (BPS 2023) ─────────
# The counts are BPS's Tables 1, 2, 19, 27 and 70 as transcribed (T-1 checks Table 2); the map is the record that
# pipeline/hero_map.py writes from OCHA's boundaries and GHS-POP. A moving dot on the picture stands for DOT people: a
# drawing choice, not a finding, and the page says so.
DOT = 2500


def _hour(h: int) -> str:
    return "midnight" if h in (0, 24) else "noon" if h == 12 else f"{h} am" if h < 12 else f"{h - 12} pm"


def band_say(key: str) -> str:
    """Table 19's columns said as a reader would: "06:00-06:59" -> "6 to 7 am", "00:00-05:59" -> "before 6 am"."""
    a, b = key.split("-")
    h0, h1 = int(a[:2]), int(b[:2]) + 1
    if h0 == 0:
        return f"before {_hour(h1)}"
    if h1 >= 24:
        return f"{_hour(h0)} or later"
    if (h0 < 12) == (h1 < 12) and h1 != 12:
        return f"{h0 if h0 <= 12 else h0 - 12} to {_hour(h1)}"
    return f"{_hour(h0)} to {_hour(h1)}"


def band_short(key: str) -> str:
    """The same, short enough to sit under a column: "before 6", "6–7", "9–noon", "later"."""
    a, b = key.split("-")
    h0, h1 = int(a[:2]), int(b[:2]) + 1
    if h0 == 0:
        return f"before {h1}"
    if h1 >= 24:
        return "later"
    return f"{h0}–{'noon' if h1 == 12 else h1 if h1 < 12 else h1 - 12}"


def band_until(key: str) -> str:
    """The hour by which a column's commuters have left home: "7 am", "noon", "midnight"."""
    return _hour(int(key.split("-")[1][:2]) + 1)


def flows() -> dict | None:
    mp = load(REC / "commute_map.json")
    if not mp:
        return None
    tabs = {t: load(KOM / "2023" / f"table_{t}.json") for t in (1, 2, 19, 27, 70)}
    rows = {t: {} for t in tabs}
    for t, d in tabs.items():
        for row in d["rows"]:                  # a table printed in blocks by sex: keep the block for both sexes
            if row.get("section", "") in ("", "all"):
                rows[t].setdefault(row["label"], row)
    R1, R2, R19, R27 = rows[1], rows[2], rows[19], rows[27]
    bands = [c for c in tabs[19]["columns"] if c != "total"]
    geo = {u["bps"]: u for u in mp["units"]}
    idx = {c: i for i, c in enumerate(CITIES)}
    pairs = [[idx[a], idx[b], int(R2[a][b])] for a in CITIES for b in CITIES if a != b and R2[a][b] > 0]
    units = []
    for c in CITIES:
        out_ = sum(R2[c][b] for b in CITIES if b != c) + R2[c]["Luar Jabodetabek"]
        if out_ != R1[c]["commuters"] or out_ != R19[c]["total"] or out_ != R27[c]["total"]:
            raise SystemExit(f"{c}: Table 2's commuters ({out_:.0f}) disagree with Tables 1, 19 or 27")
        g = geo[c]
        units.append({"bps": c, "say": SAY[c], "jakarta": c in JAKARTA, "x": g["x"], "y": g["y"], "dir": g["dir"], "d": g["d"],
                      "out": int(out_), "in": int(sum(R2[a][c] for a in CITIES if a != c)),
                      "outside": int(R2[c]["Luar Jabodetabek"]),
                      "leave": [int(R19[c][k]) for k in bands],
                      "modes": {k: int(R27[c][k]) for k in ("private", "public", "active", "other")}})
    into = int(sum(R2[a][b] for a in CITIES if a not in JAKARTA for b in JAKARTA))
    t70 = rows[70]["Jumlah"]
    if into != t70["total"]:
        raise SystemExit(f"into Jakarta from Bodetabek: Table 2 gives {into}, Table 70 {t70['total']:.0f}")
    top = max(pairs, key=lambda p: p[2])
    tot = R1["Jabodetabek"]
    return {"source": tabs[2]["source"], "url": tabs[2]["url"], "survey": "October 2023",
            "pages": {str(t): tabs[t]["pages"] for t in tabs},
            "dot": DOT,
            "frame": {k: mp["frame"][k] for k in ("w", "h")}, "beyond": mp["beyond"], "hub": idx[mp["hub"]],
            "units": units, "pairs": pairs,
            "bands": [{"key": k, "say": band_say(k), "short": band_short(k), "until": band_until(k),
                       "total": int(R19["Jabodetabek"][k])} for k in bands],
            "modes": {k: int(R27["Jabodetabek"][k]) for k in ("private", "public", "active", "other")},
            "totals": {"commuters": int(tot["commuters"]), "residents_5plus": int(tot["total"]),
                       "into_jakarta_from_bodetabek": into,
                       "to_jakarta": int(sum(R2[a][b] for a in CITIES for b in JAKARTA if a != b)),
                       "outside": int(R2["Jabodetabek"]["Luar Jabodetabek"]),
                       "on_the_lines": int(sum(p[2] for p in pairs))},
            "largest": top,
            "credits": mp["sources"]}


# ── riders (W-1) ───────────────────────────────────────────────────────────────────────────────────────────────────
def riders(W: dict) -> dict:
    nat, dki, books = load(REC / "riders_bps.json"), load(REC / "riders_dki.json"), load(REC / "riders_books.json")
    krl = nat["lines"]["krl_jabodetabek"]
    out = {"w1": W["W-1"],
           "krl_monthly": [[k, v] for k, v in sorted(krl["months"].items())],
           "krl_yearly": {y: v["riders"] for y, v in krl["years"].items()},
           "bps_source": {"title": nat["source"]["title"], "url": nat["source"]["url"], "licence": nat["source"]["licence"]},
           "dki_monthly": {k: [[m, v] for m, v in sorted(dki["lines"][k]["months"].items())] for k in dki["lines"]},
           "dki_source": dki["source"],
           "yearbooks": {y: {k: b[k] for k in ("title", "released", "url", "licence")} for y, b in books["books"].items()},
           "yearbook_checks": {k: {"riders": v.get("riders"), "table": v.get("table")} for k, v in books["checks"].items()}}
    return out


# ── access (W-3, T-3, T-4) ─────────────────────────────────────────────────────────────────────────────────────────
def access(W: dict) -> dict:
    ma = load(MEAS / "M-A.json")
    t3, t4 = load(CHK / "T-3.json"), load(CHK / "T-4.json")
    areas = ["Jakarta", "Bodetabek", "Jabodetabek"] + CITIES + ["Kepulauan Seribu"]
    name = {"Bogor": "Bogor", "Bekasi": "Bekasi", "Tangerang": "Tangerang"}
    rows = []
    for a in areas:
        g, c = ma["main_grid_worldpop"].get(a), ma["check_grid_ghspop"].get(a)
        if g:
            rows.append({"area": a, "say": SAY.get(a, a), "population": round(g["population"]),
                         "w500": g["within_500m_pct"], "w1k": g["within_1km_pct"],
                         "check_w500": c and c["within_500m_pct"], "check_w1k": c and c["within_1km_pct"]})
    # how many TransJakarta stops were tested for frequency at all: the stops served only by Mikrotrans minibuses carry
    # a placeholder headway, so they are set aside, not found infrequent (counts only; no stop row leaves the laptop)
    ss = (load(DATA / "acc" / "stops_summary.json") or {}).get("transjakarta") or {}
    stops = {k: ss.get(k) for k in ("stops_served", "mikrotrans_only_stops", "frequent_stops", "brt_stops")}
    return {"w3": W["W-3"], "rows": rows, "frequent": ma["frequent"], "frequent_stops": ma["frequent_stops"],
            "transjakarta_stops": stops, "service_date": ma["service_date"],
            "t3": {k: t3[k] for k in ("status", "value", "pass_mark", "unit", "check_grid_ghspop", "stops_counted")},
            "t4": {k: t4[k] for k in ("status", "value", "pass_mark", "unit", "check_grid_ghspop", "by_area_worldpop", "stations_and_stops")},
            "inputs": [{k: i.get(k) for k in ("dataset", "url", "version")} for i in ma["inputs"]]}


# ── time and cost (W-4, W-5, T-5, T-6) ────────────────────────────────────────────────────────────────────────────
def model_rules(mc: dict) -> dict:
    """The model's fixed inputs a reader needs beside its answers, read from the measurement's own notes: the main
    parking price per working day (amendment A1), the longest walk to a stop and the longest trip searched."""
    n = mc.get("notes") or ""
    park = re.search(r"A1 main: Rp ([\d,]+) motorbike, Rp ([\d,]+) car", n)
    walk = re.search(r"no stop within the ([\d.]+) km walk at either end, or over (\d+) min", n)
    num = lambda x: int(x.replace(",", ""))  # noqa: E731
    return {"parking_main_rp_per_day": {"motorbike": num(park.group(1)), "car": num(park.group(2))} if park else None,
            "max_walk_km": float(walk.group(1)) if walk else None,
            "max_trip_min": int(walk.group(2)) if walk else None,
            **cost_cases()}


def cost_cases() -> dict:
    """The parking price a day and the fuel economy of every case the cost model computed, for both vehicles
    (acc_common.py, amendment A1): the Explore dashboard's cost tool names the prices behind each case it shows."""
    try:
        import acc_common as C
        return {"parking_variants_rp_per_day": {veh: dict(v) for veh, v in C.PARKING_RP_PER_DAY.items()},
                "km_per_l": {veh: dict(v) for veh, v in C.KM_PER_L.items()}}
    except Exception:
        return {"parking_variants_rp_per_day": None, "km_per_l": None}


def model_result(W: dict) -> dict:
    """W-4 and W-5 of the fourth run (amendment A4), in the shape the page reads (W.json's own). The median and the spread
    of the ratio are over the trips with a route, as before. page.json: figures derived from the same run's saved trips
    (acc_a4_page.py), none of them judged."""
    w, pg = load(FOURTH / "W.json"), load(FOURTH / "page.json")
    note = lambda t: f"{t} failed: the model did not reproduce BPS's bands"  # noqa: E731
    w4 = {k: w["W-4"][k] for k in ("share_pct", "wording", "share_unweighted_pct", "t5_status")}
    return {"W-4": {**w4, "ratio_distribution": {"quantiles_routable": pg["W4_quantiles_routable"],
                                                 "shares_pct": w["W-4"]["ratio_shares_pct"]},
                    "note": None if w4["t5_status"] == "pass" else note("T-5")},
            "W-5": {**w["W-5"], "note": None if w["W-5"]["t6_status"] == "pass" else note("T-6")}}


def timecost(W: dict) -> dict:
    mb, mc = load(MEAS / "M-B.json"), load(MEAS / "M-C.json")
    f4b, f4c, pg, sens = load(FOURTH / "M-B.json"), load(FOURTH / "M-C.json"), load(FOURTH / "page.json"), load(FOURTH / "sensitivities.json")
    t5, t6 = load(FOURTH / "T-5.json"), load(FOURTH / "T-6.json")
    pick = lambda d, ks: {k: d.get(k) for k in ks}  # noqa: E731
    cases = sens["cases"]
    mbx = pick(mb, ("trips", "pairs", "commuters_represented"))
    mbx.update({"public_transport_route_found_pct_weighted": f4b["public_transport_route_found_pct_weighted"],
                "door_to_door_min_weighted_median": pg["door_to_door_min_weighted_median"],
                "ratio_pt_over_motorbike_quantiles_routable": {k: round(v, 2) for k, v in pg["W4_quantiles_routable"].items()},
                "ratio_pt_over_motorbike_shares_pct": f4b["ratio_pt_over_motorbike_shares_pct"],
                "by_home_area_pt_within_1_5x_pct": f4b["by_home_area_pt_within_1_5x_pct"],
                "no_route_by_home_area_pct": pg["no_route_by_home_area_pct"],
                "how_trips_are_made_pct_weighted": f4b["how_trips_are_made_pct_weighted"],
                "an_ojek_of_routable_pct": pg["an_ojek_of_routable_pct"],
                "within_1_5x_of_routable_pct": pg["W4_within_1_5x_of_routable_pct"],
                "sensitivity_W4_pct": pg["sensitivity_W4_pct"]})
    # the road-only figures (motorbike, car, ojek all the way, tolls) are the second run's: A3 and A4 change only how a
    # trip is made by public transport, and the fourth run's T-9 gives the second's value again
    med = dict(mc["daily_cost_rp_weighted_median"])
    med["public_transport"] = pg["daily_cost_pt_rp_weighted_median"]
    mcx = {"daily_cost_rp_weighted_median": med, "fare_found_pct_of_routable": pg["fare_found_pct_of_routable"],
           "trips_paying_an_ojek_pct_weighted": f4c["trips_paying_an_ojek_pct_weighted"],
           **pick(mc, ("car_tolls_rp_weighted_mean", "car_variants_daily_rp_weighted_median", "ownership_variant")),
           "sensitivity_W5_pct": pg["sensitivity_W5_pct"], "cost_no_more_of_routable_with_fare_pct": pg["W5_of_routable_with_fare_pct"]}
    ways = {k: {"w4": cases[k]["W-4"]["share_pct"], "w4_wording": cases[k]["W-4"]["wording"],
                "w5": cases[k]["W-5"]["share_pct"], "w5_wording": cases[k]["W-5"]["wording"],
                "route_found_pct": cases[k]["route_found_pct_weighted"]} for k in ("half", "twice", "fastest", "walk_only")}
    r = model_result(W)
    return {"w4": r["W-4"], "w5": r["W-5"], "mb": mbx, "mc": mcx, "ways": ways,
            "t5": pick(t5, ("status", "value", "pass_mark", "bps_2023_table20_pct", "difference_points", "largest_gap_points",
                            "public_transport_weight_dropped_pct")),
            "rules": {**model_rules(mc), **ojek_rules()},
            "t6": pick(t6, ("status", "value", "pass_mark", "bps_2023_table35_pct", "difference_points", "bands_model_pct",
                            "bands_bps_pct", "parking_variants_not_judged"))}


def ojek_rules() -> dict:
    """The ojek ride's settings (amendments A3 and A4), from the code that ran."""
    import acc_common as C
    return {"ojek_max_km": C.OJEK_MAX_KM, "ojek_wait_min": C.OJEK_WAIT_MIN, "bodetabek_bus_services": len(C.BUS_SERVICES),
            "bus_service_names": list(C.BUS_SERVICES)}


# ── the jams (TomTom, Dishub, the carpool replication) and what they cost (M-E, T-9) ─────────────────────────────────
def jams() -> dict:
    tt = load(REC / "tomtom_2025.json")
    keep = lambda d: {k: d[k] for k in ("base", "am", "pm") if k in d}  # noqa: E731
    cur = {area: {cls: keep(v) for cls, v in tt["current"][area].items()} for area in tt["current"]}
    prev = {area: {cls: {"base": v["base"]} for cls, v in tt["previous"][area].items()} for area in tt["previous"]}
    order = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
    week = {}
    for area in ("center", "metro"):
        wh = tt["current"][area]["all"]["weekHour"]
        cell = {(w["time"].split("-")[0], int(w["time"].split("-")[1])): w for w in wh}
        week[area] = [[d, h, cell[(d, h)]["c"], cell[(d, h)]["v"]] for d in order for h in range(24) if (d, h) in cell]
    sp = load(REC / "speeds_dishub.json")
    rows = sp["series"]["corridors_2019"]["rows"]
    by = defaultdict(lambda: defaultdict(list))
    for row in rows:
        if row.get("kmh"):
            by[row["month"]][row["time"]].append(row["kmh"])
    d19 = [[m, r(mean(v["pagi"]), 2) if v.get("pagi") else None, r(mean(v["sore"]), 2) if v.get("sore") else None]
           for m, v in sorted(by.items())]
    t7 = load(CHK / "T-7.json")
    cp = load(REC / "carpool2016.json")
    return {"tomtom": {"credit": tt["credit"], "url": tt["url"], "edition": tt["edition"], "fields": tt["fields"],
                       "current": cur, "previous": prev, "week": week},
            "dishub_2019": {"credit": sp["credit"], "method_note": sp["method_note"],
                            "url": sp["series"]["corridors_2019"]["url"], "monthly_mean_kmh": d19,
                            "corridors": len({row["corridor"] for row in rows})},
            "t7": {k: t7.get(k) for k in ("pairs", "evening_slower", "share", "mark", "pass", "mean_morning_kmh", "mean_evening_kmh")},
            "carpool": {"source": cp["source"], "published": cp["published"], "sudirman": cp["roads"]["sudirman"],
                        "matches": cp["matches_published_within_0.2"]}}


def jamcost() -> dict:
    me, t9 = load(MEAS / "M-E.json"), load(CHK / "T-9.json")   # road times only: the fourth run's T-9 is the same
    assert t9["value"] == load(FOURTH / "T-9.json")["value"], "T-9 differs between the runs"
    yr = re.search(r"x (\d+) trips x (\d+) days", t9.get("notes") or "")
    wy = re.search(r"home city's (\d{4}) minimum wage", me.get("notes") or "")
    return {"me": {k: me.get(k) for k in ("per_commuter_who_rides_or_drives_rp_a_year", "region_floor_rp_a_year",
                                            "region_floor_basis", "car_queue_fuel_range_rp_a_year_per_car_commuter",
                                            "value_of_an_hour")},
            "t9": {k: t9.get(k) for k in ("status", "value", "unit", "pass_mark", "by_mode", "time_only", "delay_hours_a_year")},
            # the year the delay is counted over (the check's own note): trips a day and working days
            "year": {"trips_a_day": int(yr.group(1)), "working_days": int(yr.group(2))} if yr else None,
            # the year of the minimum wages an hour is valued at (the measurement's own note)
            "wage_year": int(wy.group(1)) if wy else None,
            # the model's own inputs behind M-E, for the jam calculator of the Explore dashboard: the fuel a queued
            # hour burns, the fuel's price and the working hours a monthly wage is divided by (acc_common.py)
            "inputs": jam_inputs()}


def jam_inputs() -> dict | None:
    try:
        import acc_common as C
        return {"queue_l_per_h": dict(C.QUEUE_L_PER_H), "fuel_rp_per_l": C.FUEL_RP_PER_L["pertalite"],
                "hours_per_month": C.HOURS_PER_MONTH}
    except Exception:
        return None


# ── the air (T-10..T-13, M-F) ──────────────────────────────────────────────────────────────────────────────────────
def air() -> dict:
    t10, t11, t12, t13 = (load(CHK / f"T-{i}.json") for i in (10, 11, 12, 13))
    mf = load(MEAS / "M-F.json")
    days = sorted(x["date"] for x in mf["daily"])
    pm = sorted(x["date"] for x in mf["pm25_daily"])
    per10 = {y: {"ratio": v.get("ratio"), "ci": v.get("ci"), "H": v.get("H"), "valid_event_days": len(v.get("valid_event_days") or [])}
             for y, v in t10["per_year"].items()}
    ctl10 = {y: {"ratio": v.get("ratio"), "ci": v.get("ci")} for y, v in t10["control_box"]["per_year"].items()}
    apart = {y: {"ratio": v.get("ratio"), "ci": v.get("ci"), "skipped": v.get("skipped"),
                 "valid_event_days": len(v.get("valid_event_days") or [])} for y, v in t10["reported_apart"].items()}
    cal_note = next((n for n in t11.get("notes") or [] if n.startswith("Calibration")), "")
    cm = re.search(r"\((\d+) data sets.*?in (\d+) of \d+ \(T-10 pooled\), (\d+) of \d+ \(T-11\), (\d+) of \d+ \(T-13 NO2\) and "
                   r"(\d+) of \d+ \(T-13 PM2\.5\)\. For T-10 and T-11 the bounds came out about (\d+)% and (\d+)% narrower", cal_note, re.S)
    calibration = ({"data_sets": int(cm.group(1)), "held": {"t10": int(cm.group(2)), "t11": int(cm.group(3)),
                                                         "t13_no2": int(cm.group(4)), "t13_pm25": int(cm.group(5))},
                    "narrower_pct": {"t10": int(cm.group(6)), "t11": int(cm.group(7))}} if cm else None)
    return {"window": {"no2_first": days[0], "no2_last": days[-1], "pm25_first": pm[0], "pm25_last": pm[-1]},
            # the intervals' test on synthetic data with a known effect, from the checks' own note
            "calibration": calibration, "sunday_fit_days_median": (t11.get("regression") or {}).get("n_fit_days_median"),
            "t10": {"status": t10["status"], "pooled": t10["pooled"], "criteria": t10["criteria"], "per_year": per10,
                    "control_pooled": t10["control_box"]["pooled"], "control_per_year": ctl10, "apart": apart,
                    "pass_mark": t10["pass_mark"], "box": t10["control_box"]["box_lon_lat"]},
            "t11": {k: t11.get(k) for k in ("status", "value", "ci", "pass_mark", "n_sundays", "by_year_descriptive")}
                   | {"control": {k: t11["control_box_descriptive"][k] for k in ("ratio", "ci", "n_sundays")}},
            "t12": {"status": t12["status"], "value": t12["value"], "pass_mark": t12["pass_mark"],
                    "sunday": t12["parts"]["sunday"], "lebaran_event_days_with_pm25": t12["parts"]["lebaran"]["event_days_with_pm25"]},
            "t13": {"status": t13["status"], "criteria": t13["criteria"], "pass_mark": t13["pass_mark"],
                    "no2": {k: t13["no2"][k] for k in ("ratio", "ci", "n_days_2020", "n_days_2019")},
                    "pm25": {k: t13["pm25"][k] for k in ("ratio", "ci", "n_days_2020", "n_days_2019")},
                    "control": {k: t13["control_box_descriptive"][k] for k in ("ratio", "ci")}}}


# ── the checks list ────────────────────────────────────────────────────────────────────────────────────────────────
def checks(spec: dict) -> dict:
    out = {}
    for i in range(1, 14):
        cid = f"T-{i}"
        rec = load((FOURTH if cid in RUN_CHECKS else CHK) / f"{cid}.json")
        sp = spec.get(cid, {})
        if cid == "T-8":
            out[cid] = {"status": "retired", **sp}
            continue
        if rec is None:
            out[cid] = {"status": "pending", **sp}
            continue
        status = rec.get("status") or ("pass" if rec.get("pass") else "fail")
        value = rec.get("value", rec.get("share"))          # T-7's record names its value "share"
        out[cid] = {"status": status, "value": value, "ci": rec.get("ci"), **sp}
    out["T-1"]["parts"] = {"row_sums": load(CHK / "T-1_part1.json") and True, "second_transcription_largest_difference_points":
                           (load(CHK / "T-1_part2.json") or {}).get("largest_difference_points")}
    return out


# ── the four runs of the time and cost models (the plan's amendments ask the article to state all) ────────────────
def runs() -> dict:
    fr = CHK / "first-run-2026-10-22"
    if not fr.exists():
        return {}
    pick = lambda d, ks: {k: d.get(k) for k in ks}  # noqa: E731
    t5, t6, t9 = (load(fr / f"T-{i}.json") for i in (5, 6, 9))
    w, mb, me = load(fr / "W.json"), load(fr / "M-B.json"), load(fr / "M-E.json")
    tm = load(DATA / "acc" / "trips_meta.json") or {}
    jab = (tm.get("distance_fit") or {}).get("Jabodetabek", {})
    def one(folder):
        r5, r6, r9, rw = (load(CHK / folder / f"{k}.json") for k in ("T-5", "T-6", "T-9", "W"))
        if not r5:
            return None
        return {"computed_utc": r5.get("computed_utc"), "t5": pick(r5, ("status", "value", "difference_points")),
                "t5_gap": max(abs(v) for v in r5["difference_points"].values()),
                "t6": pick(r6, ("status", "value", "difference_points")), "t9": pick(r9, ("status", "value")),
                "w4": rw["W-4"].get("share_pct"), "w5": rw["W-5"].get("share_pct")}
    rep = load(FOURTH / "reproduction_check.json")
    return {"all": {"first": one("first-run-2026-10-22"), "second": one("second-run-2026-10-28"),
                    "third": one("third-run-2026-12-01"), "fourth": one(FOURTH.name)},
            "reproduction": {k: rep[k] for k in ("trips_with_a_route_differ", "abs_difference_min", "W-4", "W-5")},
            "first": {"computed_utc": t5.get("computed_utc"), "t5": pick(t5, ("status", "value", "difference_points")),
                      "t6": pick(t6, ("status", "value", "difference_points")), "t9": pick(t9, ("status", "value")),
                      "w4": w["W-4"].get("share_pct"), "w5": w["W-5"].get("share_pct"),
                      "medians": mb.get("door_to_door_min_weighted_median"), "floor": me.get("region_floor_rp_a_year")},
            "second_draw": {"pairs": tm.get("pairs"), "trips": tm.get("trips"), "detour": tm.get("detour"),
                            "hour_shares": tm.get("hour_shares"), "coverage_pct": tm.get("coverage_pct"),
                            "jabodetabek_fit": pick(jab, ("fitted_pct", "bps_pct", "drawn_pct", "largest_gap_points"))}}


def window(riders_: dict, air_: dict) -> dict:
    first = riders_["krl_monthly"][0][0]
    lasts = [riders_["krl_monthly"][-1][0], air_["window"]["no2_last"][:7]]
    return {"from": first, "to": max(lasts), "no2_last": air_["window"]["no2_last"]}


def main() -> None:
    W = load(MEAS / "W.json")
    W.update(model_result(W))        # W-4 and W-5 are the fourth run's
    assert W["W-4"]["wording"] == W["headline_parts"]["time"] and W["W-5"]["wording"] == W["headline_parts"]["cost"], "the headline's words"
    spec = spec_checks()
    ctx = load(REC / "context.json")
    rd = riders(W)
    ar = air()
    files = {
        "w.json": {k: W[k] for k in ("W-1", "W-2", "W-3", "W-4", "W-5", "headline_parts")},
        "commute.json": komuter(),
        "riders.json": rd,
        "share.json": {"w2": W["W-2"]},
        "access.json": access(W),
        "timecost.json": timecost(W),
        "jams.json": jams(),
        "jamcost.json": jamcost(),
        "air.json": ar,
        "checks.json": checks(spec),
        "runs.json": runs(),
        "flows.json": flows() or {},
        # the facts as the page cites them: no working notes, no review trail
        "context.json": {"facts": [{k: f.get(k) for k in ("id", "chapter", "claim", "values", "unit", "as_of", "source", "url", "page")}
                                   for f in ctx["facts"]]},
        "meta.json": {"question": "Is public transport winning in Greater Jakarta?", "window": window(rd, ar),
                      "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")},
    }
    for name, obj in files.items():
        write(name, obj)
    # the check tally and the key figures, for the site's tools (ops/gates reads "checks"; T-8 was retired before any
    # result, so it is not a check)
    ck = files["checks.json"]
    summary = {"question": files["meta.json"]["question"],
               "checks": {k: {"status": v["status"]} for k, v in ck.items() if v["status"] in ("pass", "fail", "pending")},
               "figures": {"W-1": {k: W["W-1"].get(k) for k in ("ratio", "total_2019", "total_2025", "boardings_per_day_2025")},
                           "W-2": {k: W["W-2"].get(k) for k in ("latest_pct", "start_pct", "path_pct_at_latest_year", "points_from_path")},
                           "W-3": W["W-3"], "W-4": {k: W["W-4"].get(k) for k in ("share_pct", "share_unweighted_pct")},
                           "W-5": {k: W["W-5"].get(k) for k in ("share_pct", "share_unweighted_pct")},
                           "checks": {k: {"value": v.get("value")} for k, v in ck.items() if not isinstance(v.get("value"), (dict, list))}},
               "generated_utc": files["meta.json"]["generated_utc"]}
    (WEB / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1))
    sizes = {n: (OUT / n).stat().st_size for n in files}
    print("exported:", ", ".join(f"{n} {s / 1024:.0f} KB" for n, s in sizes.items()))


if __name__ == "__main__":
    main()
