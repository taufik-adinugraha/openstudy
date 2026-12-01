"""M-B, M-C, M-E with W-4, W-5, T-5, T-6, T-9, and the finder table.

    python3 -I acc_measures.py

Reads data/acc/ (trips, r5py times and itineraries, road routes) and writes:
  data/checks/T-5.json, T-6.json, T-9.json
  data/measurements/M-B.json, M-C.json, M-E.json, W.json (W-3 from M-A.json, W-4, W-5), finder.json

Choices made before any result was seen (each also written into the notes of the files it affects):
  * Door to door. Public transport: r5py's median over the one-minute departures of the trip's hour (walk included).
    Motorbike: in-vehicle time / k + 5 min at each end (k = 1.25). Car: in-vehicle time + 10 min at each end.
  * Weights. A trip of pair (home, work) stands for Table 2's commuters on that pair / 50. W-4 and W-5 are shares of
    those commuter-weighted trips; the unweighted share of the 6,700 trips is reported beside them.
  * A trip with no public-transport time (no stop within the 1.5 km walk at either end, or over 240 min) counts as
    public transport NOT within 1.5x of the motorbike (W-4) and NOT at most its cost (W-5).
  * Modes for T-5, T-6, T-9. BPS 2023 does not split private vehicles into motorbikes and cars, so each home city's
    2023 private and public shares (Table 27, main mode going) are used, the private share split by that city's
    2019 motorbike:car ratio (BPS 2019 Table 27). Walking/cycling and "other" (1.5% together) are left out and the
    remaining shares renormalised. A trip's public-transport share is dropped where the model has no
    public-transport time (and, for T-6, no fare); the dropped weight is reported.
  * Fares (A1): TransJakarta Rp 3,500 per 180 minutes (Rp 2,000 before 07:00), Mikrotrans free; MRT by Pergub 34/2019's
    station table; LRT Jakarta Rp 5,000; the JakLingko cap of Rp 10,000 within 180 min over TransJakarta, MRT and LRT
    Jakarta; KRL Rp 3,000 + Rp 1,000 per started 10 km beyond 25 km (consecutive KRL legs are one journey); LRT
    Jabodebek Rp 5,000 + Rp 700 per km after the first (whole km, rounded), capped at Rp 20,000 if boarded in the
    weekday peak (06:00-08:59, 16:00-19:59), else Rp 10,000. The legs come from acc_fares.py: the least
    expected-time itinerary on the same timetables, leaving hh:30 in the trip's hour (r5py's own itinerary planner was
    too slow here). Royaltrans and other premium TransJakarta routes are charged Rp 3,500 as A1's
    single TransJakarta fare says; trips that use them are counted. The daily cost is twice the one-way fare.
  * Motorbike and car daily cost = 2 x route km / km per litre x Rp 10,000 (Pertalite) + one day's parking at work
    (A1 main: Rp 10,000 motorbike, Rp 25,000 car) + 2 x tolls (cars). Ojek: KP 667/2022 zone II, both ends of the band,
    over the motorbike route.
  * M-E: delay = in-vehicle time at the trip's hour - free-flow in-vehicle time (the ends cancel); the World Bank-style
    variant counts only in-vehicle time beyond 1.25 x free flow. Value of an hour = the home city's 2026 minimum wage
    / 173; variant: the mean of BPS 2023 Table 52's income-band midpoints for private-vehicle commuters (the open
    "Rp 5 million or more" band at Rp 5 million, a floor). Extra fuel = delay x 0.24 L/h (motorbike) or 1.0 L/h (car) x
    Rp 10,000. A year = 250 days x 2 trips.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

# Written into T-5, T-6 and T-9: these files come from the second run.
A2_NOTE = ("A2 (28 Oct 2026): the second run, after the first failed T-5 and T-6. Trips drawn to BPS 2023 Table 15's "
           "distance bands, hours from all of Table 19. The first run is in data/checks/first-run-2026-10-22/.")
BANDS_T = [("<30", 0, 30), ("30-59", 30, 60), ("60-89", 60, 90), ("90-119", 90, 120), ("120+", 120, 1e9)]


# ------------------------------------------------------------------------------------------------ fares ------------
def rail_stop_names() -> dict:
    import zipfile
    import io
    with zipfile.ZipFile(C.RAIL_GTFS) as z:
        s = pd.read_csv(io.BytesIO(z.read("stops.txt")), dtype=str)
    return dict(zip(s.stop_id, s.stop_name))


def mrt_index(name: str):
    nm = (name or "").lower()
    for i, st in enumerate(C.MRT_STATIONS):
        if nm.startswith(st.lower()):
            return i
    return None


def classify(route_id: str, mikro: set, royal: set) -> str:
    r = str(route_id).split(":")[-1]
    if r.startswith("rail_krl"):
        return "krl"
    if r.startswith("rail_mrt"):
        return "mrt"
    if r == "rail_lrt_jakarta":
        return "lrt_jakarta"
    if r.startswith("rail_lrt_jabodebek"):
        return "lrt_jabodebek"
    if r.startswith("a3bus_"):                           # A3: Bodetabek's four bus services (acc_a3_buses.py)
        return "bodetabek_bus"
    if r in mikro:
        return "mikrotrans"
    return "royaltrans" if r in royal else "transjakarta"


def krl_fare(km: float) -> int:
    return 3000 + 1000 * math.ceil(max(0.0, km - 25) / 10)


def lrtb_fare(km: float, board_min: float) -> int:
    peak = any(a <= board_min <= b for a, b in C.LRT_JABODEBEK["peak_windows"])
    cap = C.LRT_JABODEBEK["cap_peak"] if peak else C.LRT_JABODEBEK["cap_offpeak"]
    return int(min(cap, C.LRT_JABODEBEK["base"] + C.LRT_JABODEBEK["per_km_after_first"] * max(0, round(km) - 1)))


def fare_of_legs(legs: pd.DataFrame, mikro, royal, names, bus_fares: dict | None = None) -> tuple[float, str, bool]:
    """One-way fare of one itinerary (legs in travel order), by A1's rules.

    A3: a Bodetabek bus (bus_fares: route_id -> Rp) charges its fare at each boarding, outside the JakLingko cap."""
    integ = []                    # (boarding minute, Rp) under the JakLingko cap
    runs = []                     # KRL and LRT Jabodebek journeys
    systems = []
    tj_start, prev, run = None, None, None
    used_royal = False
    buses = 0.0
    for leg in legs.itertuples(index=False):
        rid = leg.route_id
        if "WALK" in str(leg.transport_mode).upper() or not isinstance(rid, str) or not rid:
            continue                                     # a walk between two legs of one paid system keeps the run
        s = classify(rid, mikro, royal)
        t = pd.Timestamp(leg.departure_time)
        tmin = t.hour * 60 + t.minute
        km = float(leg.distance) / 1000 if leg.distance is not None and np.isfinite(leg.distance) else 0.0
        if s in ("krl", "lrt_jabodebek", "lrt_jakarta") and prev == s and run is not None:
            run["km"] += km                              # transfer inside the same paid system
            continue
        systems.append(s)
        run = None
        if s in ("krl", "lrt_jabodebek"):
            run = {"s": s, "km": km, "t": tmin}
            runs.append(run)
        elif s == "lrt_jakarta":
            run = {"s": s, "km": km}
            integ.append((tmin, C.LRT_JAKARTA_FARE))
        elif s == "mrt":
            a = mrt_index(names.get(str(leg.start_stop_id).split(":")[-1], ""))
            b = mrt_index(names.get(str(leg.end_stop_id).split(":")[-1], ""))
            if a is None or b is None:
                systems[-1] = "mrt?"
                integ.append((tmin, 14000))
            else:
                integ.append((tmin, C.MRT_FARE_K[a][b] * 1000))
        elif s in ("transjakarta", "royaltrans"):
            used_royal |= s == "royaltrans"
            if tj_start is None or tmin - tj_start > C.JAKLINGKO_CAP["minutes"]:
                tj_start = tmin
                integ.append((tmin, C.TJ_FARE_BEFORE_7 if tmin < 7 * 60 else C.TJ_FARE))
        elif s == "bodetabek_bus":
            if bus_fares is None or str(rid).split(":")[-1] not in bus_fares:
                raise ValueError(f"no fare for Bodetabek bus route {rid}")
            buses += bus_fares[str(rid).split(":")[-1]]
        prev = s
    other = sum(krl_fare(r["km"]) if r["s"] == "krl" else lrtb_fare(r["km"], r["t"]) for r in runs)
    total_int, w0, acc = 0.0, None, 0.0
    for tmin, f in integ:
        if w0 is None or tmin - w0 > C.JAKLINGKO_CAP["minutes"]:
            total_int += min(acc, C.JAKLINGKO_CAP["rp"])
            w0, acc = tmin, 0.0
        acc += f
    total_int += min(acc, C.JAKLINGKO_CAP["rp"])
    return float(total_int + other + buses), ("+".join(systems) if systems else "walk"), used_royal


# --------------------------------------------------------------------------------------------- helpers -------------
def wshare(mask, w) -> float:
    w = np.asarray(w, dtype=float)
    return float(100 * w[np.asarray(mask)].sum() / w.sum()) if w.sum() > 0 else float("nan")


def wquant(x, w, qs):
    x, w = np.asarray(x, float), np.asarray(w, float)
    o = np.argsort(x)
    x, w = x[o], w[o]
    c = np.cumsum(w) / w.sum()
    return {f"p{int(q * 100)}": float(x[min(np.searchsorted(c, q), len(x) - 1)]) for q in qs}


def word(pct: float, what: str) -> str:
    if pct >= 50:
        return f"competitive on {what}"
    if pct >= 20:
        return f"competitive on {what} for some trips"
    return f"not competitive on {what}"


def mode_weights() -> pd.DataFrame:
    t27 = C.komuter_rows(27)
    t19 = json.loads((C.KOMUTER.parent / "2019" / "table_27.json").read_text())
    r19 = {r["label"]: r for r in t19["rows"]}
    rows = []
    for c in C.CITIES13:
        p, u = float(t27[c]["private"]), float(t27[c]["public"])
        car = float(r19[c]["car"]) / (float(r19[c]["car"]) + float(r19[c]["motorbike"]))
        s = p + u
        rows.append({"home": c, "w_mb": p * (1 - car) / s, "w_car": p * car / s, "w_pt": u / s, "car_share_of_private": car,
                     "private_share_2023": p / float(t27[c]["total"]), "dropped_active_other":
                     (float(t27[c]["active"]) + float(t27[c]["other"])) / float(t27[c]["total"])})
    return pd.DataFrame(rows)


def daily_costs(km_mb, km_car, toll, kmpl_mb=35.0, kmpl_car=9.8, park_mb=10000, park_car=25000, price_car=10000):
    mb = 2 * km_mb / kmpl_mb * C.FUEL_RP_PER_L["pertalite"] + park_mb
    car = 2 * km_car / kmpl_car * price_car + park_car + 2 * toll
    return mb, car


def ojek_one_way(km, end: int) -> np.ndarray:
    return C.OJEK["first_4km"][end] + np.maximum(0, np.asarray(km) - 4) * C.OJEK["per_km"][end]


def inputs_common() -> list:
    rail = json.loads(C.RAIL_GTFS.with_name("rail_sources_2026-09.json").read_text())
    return [
        {"dataset": "BPS, Statistik Komuter Jabodetabek 2023 (Tables 1, 2, 19, 20, 27, 35, 52)", "url": C.URLS["bps_komuter_2023"],
         "version": "released 28 Mar 2024, survey Oct 2023", "retrieved": "2026-10-20 (transcribed in data/komuter/2023)"},
        {"dataset": "BPS, Statistik Komuter Jabodetabek 2019, Table 27 (motorbike:car split)", "version": "2019 edition",
         "url": "https://www.bps.go.id/id/publication/2019/12/04/eab87d14d99459f4016bb057/statistik-komuter-jabodetabek-2019.html"},
        {"dataset": "TransJakarta GTFS (no licence stated; computed from, never republished)", "url": C.URLS["transjakarta_gtfs"],
         "version": "Last-Modified 27 Jul 2026", "retrieved": "2026-10-22"},
        {"dataset": "Rail timetable, hand-encoded, September 2026 (acc_rail.py)", "version": rail["overpass_timestamp"],
         "url": C.URLS["overpass"]},
        {"dataset": "OpenStreetMap, Geofabrik Java extract clipped to the /transit/ box (ODbL)", "url": C.URLS["osm_java"],
         "version": "data to 2026-10-20T20:23:47Z", "retrieved": "2026-10-22"},
        {"dataset": "TomTom Traffic Index 2025, Jakarta (credit: TomTom Traffic Index, TomTom International BV)",
         "url": C.URLS["tomtom"], "version": "2025 data, published 20 Jan 2026", "retrieved": "2026-10-20"},
        {"dataset": "WorldPop R2025A constrained 100 m (origins)", "url": C.URLS["worldpop"], "version": "R2025A v1"},
        {"dataset": "GHS-BUILT-S NRES E2020 R2023A (destinations, jobs proxy)", "url": C.URLS["ghs_nres"], "version": "R2023A V1-0"},
        {"dataset": "Amendment A1 inputs (fares, fuel, parking, tolls, wages)", "url": "docs/transport/research/cost-inputs.md",
         "version": "checked 20 Oct 2026"},
        {"dataset": "r5py / R5 routing engine", "version": "r5py 1.1.7, R5 v7.5.1-r5py", "url": "https://r5py.readthedocs.io"},
    ]


# ------------------------------------------------------------------------------------------------ main -------------
def main() -> None:
    now = C.utc_now()
    a = pd.read_parquet(C.WORK / "trips_a.parquet")
    pt = pd.read_parquet(C.WORK / "pt_a_main.parquet")
    rd = pd.read_parquet(C.WORK / "roads_a.parquet")
    fa = pd.read_parquet(C.WORK / "fares_a.parquet")
    d = a.merge(pt, on="trip_id", how="left").merge(rd, on="trip_id", how="left").merge(fa, on="trip_id", how="left")
    p12 = C.WORK / "pt_a_mikro12.parquet"
    if p12.exists():
        d = d.merge(pd.read_parquet(p12).rename(columns={"pt_min": "pt_min_mikro12"}), on="trip_id", how="left")
    k = C.K_MOTORBIKE
    d["mb_min"] = d.mb_hour_inveh_min / k + 2 * C.END_MIN["motorbike"]
    d["car_min"] = d.car_hour_inveh_min + 2 * C.END_MIN["car"]
    d["ratio"] = d.pt_min / d.mb_min
    d["pt_ok"] = d.pt_min.notna()
    d["fare_ok"] = d.fare_rp.notna()
    d["pt_daily"] = 2 * d.fare_rp
    d["mb_daily"], d["car_daily"] = daily_costs(d.mb_hour_km, d.car_hour_km, d.car_hour_toll_rp)
    w = d.weight.values

    # ---------------- W-4 ----------------
    comp = d.pt_ok & (d.pt_min <= 1.5 * d.mb_min)
    w4 = wshare(comp, w)
    sens_k = {}
    for kk in (C.K_RANGE[0], C.K_RANGE[1]):
        mbk = d.mb_hour_inveh_min / kk + 2 * C.END_MIN["motorbike"]
        sens_k[f"k={kk}"] = round(wshare(d.pt_ok & (d.pt_min <= 1.5 * mbk), w), 2)
    sens_m12 = (round(wshare(d.pt_min_mikro12.notna() & (d.pt_min_mikro12 <= 1.5 * d.mb_min), w), 2)
                if "pt_min_mikro12" in d else None)
    ratio_known = d.ratio[d.pt_ok]
    dist_ratio = wquant(ratio_known, d.weight[d.pt_ok], [0.1, 0.25, 0.5, 0.75, 0.9])
    edges = [0, 1.0, 1.5, 2.0, 3.0, 1e9]
    hist = {}
    for lo, hi in zip(edges[:-1], edges[1:]):
        hist[f"{lo}-{hi if hi < 1e8 else 'inf'}"] = round(wshare(d.pt_ok & (d.ratio >= lo) & (d.ratio < hi), w), 2)
    hist["no public-transport route"] = round(wshare(~d.pt_ok, w), 2)
    home_jak = d.home.isin(C.JAKARTA)

    # ---------------- W-5 ----------------
    known = ~(d.pt_ok & ~d.fare_ok)                  # trips whose PT cost is unknown although a time exists
    cheap = d.pt_ok & d.fare_ok & (d.pt_daily <= d.mb_daily)
    w5 = wshare(cheap[known], d.weight[known])
    sens_cost = {}
    for lab, kw in {"parking_low": dict(park_mb=5000), "parking_high": dict(park_mb=18000), "parking_free": dict(park_mb=0),
                    "km_per_l_28": dict(kmpl_mb=28.0), "km_per_l_41.4": dict(kmpl_mb=41.4)}.items():
        mbv, _ = daily_costs(d.mb_hour_km, d.car_hour_km, d.car_hour_toll_rp, **kw)
        sens_cost[lab] = round(wshare((d.pt_ok & d.fare_ok & (d.pt_daily <= mbv))[known], d.weight[known]), 2)

    # ---------------- T-5 / T-6 ----------------
    mw = mode_weights()
    d = d.merge(mw[["home", "w_mb", "w_car", "w_pt"]], on="home", how="left")
    base = d.weight.values
    parts_t = [(d.mb_min.values, base * d.w_mb.values), (d.car_min.values, base * d.w_car.values),
               (d.pt_min.values, np.where(d.pt_ok, base * d.w_pt.values, 0.0))]
    dropped_t = float((base * d.w_pt.values)[~d.pt_ok.values].sum() / (base * (d.w_mb + d.w_car + d.w_pt)).sum())
    tt = np.concatenate([p[0] for p in parts_t])
    tw = np.concatenate([p[1] for p in parts_t])
    ok = np.isfinite(tt) & (tw > 0)
    tt, tw = tt[ok], tw[ok]
    t20 = C.komuter_rows(20)["Jabodetabek"]
    bps_t = {b: 100 * float(t20[b]) / float(t20["total"]) for b, _, _ in BANDS_T}
    mod_t = {b: 100 * float(tw[(tt >= lo) & (tt < hi)].sum() / tw.sum()) for b, lo, hi in BANDS_T}
    diff_t = {b: mod_t[b] - bps_t[b] for b in bps_t}
    t5_pass = all(abs(v) <= 7.0 for v in diff_t.values())

    parts_c = [(d.mb_daily.values, base * d.w_mb.values), (d.car_daily.values, base * d.w_car.values),
               (d.pt_daily.values, np.where(d.pt_ok & d.fare_ok, base * d.w_pt.values, 0.0))]
    dropped_c = float((base * d.w_pt.values)[~(d.pt_ok & d.fare_ok).values].sum() / (base * (d.w_mb + d.w_car + d.w_pt)).sum())
    cc = np.concatenate([p[0] for p in parts_c])
    cw = np.concatenate([p[1] for p in parts_c])
    ok = np.isfinite(cc) & (cw > 0)
    cc, cw = cc[ok], cw[ok]
    t35 = C.komuter_rows(35)["Jabodetabek"]
    bps_ge25 = 100 * float(t35["25000+"]) / float(t35["total"])
    bps_lt10 = 100 * (float(t35["<5000"]) + float(t35["5000-9999"])) / float(t35["total"])
    mod_ge25 = 100 * float(cw[cc >= 25000].sum() / cw.sum())
    mod_lt10 = 100 * float(cw[cc < 10000].sum() / cw.sum())
    t6_pass = abs(mod_ge25 - bps_ge25) <= 5.0 and abs(mod_lt10 - bps_lt10) <= 5.0
    bands_c = [("<5000", 0, 5000), ("5000-9999", 5000, 10000), ("10000-14999", 10000, 15000),
               ("15000-24999", 15000, 25000), ("25000+", 25000, 1e12)]
    mod_c_bands = {b: round(100 * float(cw[(cc >= lo) & (cc < hi)].sum() / cw.sum()), 2) for b, lo, hi in bands_c}

    def t6_shares(**kw):
        """T-6's two shares with A1's declared parking variants (A2: reported beside the main values, not judged)."""
        mbv, carv = daily_costs(d.mb_hour_km, d.car_hour_km, d.car_hour_toll_rp, **kw)
        parts = [(np.asarray(mbv), base * d.w_mb.values), (np.asarray(carv), base * d.w_car.values),
                 (d.pt_daily.values, np.where(d.pt_ok & d.fare_ok, base * d.w_pt.values, 0.0))]
        cv = np.concatenate([q[0] for q in parts])
        wv = np.concatenate([q[1] for q in parts])
        keep = np.isfinite(cv) & (wv > 0)
        cv, wv = cv[keep], wv[keep]
        return {"share_ge_25000_pct": round(100 * float(wv[cv >= 25000].sum() / wv.sum()), 2),
                "share_lt_10000_pct": round(100 * float(wv[cv < 10000].sum() / wv.sum()), 2)}
    t6_variants = {"parking_low: Rp 5,000 motorbike, Rp 15,000 car": t6_shares(park_mb=5000, park_car=15000),
                   "parking_free: staff parking, zero": t6_shares(park_mb=0, park_car=0)}
    bps_c_bands = {b: round(100 * float(t35[b]) / float(t35["total"]), 2) for b, _, _ in bands_c}

    # ---------------- M-E / T-9 ----------------
    wage = d.home.map(C.WAGE_2026).values
    vot = wage / C.HOURS_PER_MONTH
    t52 = {r["label"]: r for r in C.komuter(52)["rows"]}["Kendaraan Pribadi"]
    mids = {"<1m": 0.5e6, "1m-2m": 1.5e6, "2m-3m": 2.5e6, "3m-4m": 3.5e6, "4m-5m": 4.5e6, "5m+": 5.0e6}
    vot_income = sum(float(t52[b]) * m for b, m in mids.items()) / float(t52["total"]) / C.HOURS_PER_MONTH
    yr = C.WORK_DAYS * C.TRIPS_PER_DAY
    me = {}
    for mode in ("mb", "car"):
        kk = k if mode == "mb" else 1.0
        dh = (d[f"{mode}_hour_inveh_min"] - d[f"{mode}_ff_inveh_min"]).clip(lower=0) / kk / 60
        dwb = (d[f"{mode}_hour_inveh_min"] - C.WB_THRESHOLD * d[f"{mode}_ff_inveh_min"]).clip(lower=0) / kk / 60
        lph = C.QUEUE_L_PER_H["motorbike" if mode == "mb" else "car"]
        fuel = lph * C.FUEL_RP_PER_L["pertalite"]
        me[mode] = {"delay_h": dh.values, "delay_wb_h": dwb.values,
                    "annual_min_wage": (dh * (vot + fuel) * yr).values,
                    "annual_time_only": (dh * vot * yr).values,
                    "annual_income_band": (dh * (vot_income + fuel) * yr).values,
                    "annual_wb": (dwb * (vot + fuel) * yr).values}
    wmb, wcar = base * d.w_mb.values, base * d.w_car.values
    okm = np.isfinite(me["mb"]["annual_min_wage"]) & np.isfinite(me["car"]["annual_min_wage"])

    def per_driver(key):
        num = (wmb * me["mb"][key] + wcar * me["car"][key])[okm].sum()
        return float(num / (wmb + wcar)[okm].sum())

    t9 = per_driver("annual_min_wage")
    t9_pass = 2e6 <= t9 <= 10e6
    private_commuters = float(C.komuter_rows(27)["Jabodetabek"]["private"])
    region = {key: per_driver(key) * private_commuters for key in
              ("annual_min_wage", "annual_time_only", "annual_income_band", "annual_wb")}
    mw2 = d[["home"]].merge(mw[["home", "private_share_2023", "car_share_of_private"]], on="home", how="left")
    priv = base * mw2.private_share_2023.values
    csh = mw2.car_share_of_private.values
    region_pairs = {key: float((priv * ((1 - csh) * me["mb"][key] + csh * me["car"][key]))[okm].sum())
                    for key in ("annual_min_wage", "annual_time_only", "annual_income_band", "annual_wb")}
    region_pairs_commuters = float(priv[okm].sum())

    # ---------------- write checks ----------------
    inp = inputs_common()
    notes_common = __doc__.split("Choices made before any result was seen")[1]
    C.write_json(C.CHECKS / "T-5.json", {
        "id": "T-5", "status": "pass" if t5_pass else "fail", "amendment": A2_NOTE,
        "value": {b: round(v, 2) for b, v in mod_t.items()}, "ci": None,
        "pass_mark": "Each of the five time bands within 7 points of BPS",
        "bps_2023_table20_pct": {b: round(v, 2) for b, v in bps_t.items()},
        "difference_points": {b: round(v, 2) for b, v in diff_t.items()},
        "largest_gap_points": round(max(abs(v) for v in diff_t.values()), 2),
        "public_transport_weight_dropped_pct": round(100 * dropped_t, 2),
        "inputs": inp, "computed_utc": now,
        "notes": ("Modelled one-way door-to-door times of the 6,700 trips of M-B (a), each weighted by its pair's "
                  "commuters / 50 and split across motorbike, car and public transport by the home city's BPS shares "
                  "(2023 Table 27, private split by 2019 Table 27). Motorbike k = 1.25, not tuned. Departure hour per "
                  "trip from all six columns of Table 19 (amendment A2). " + notes_common)})
    C.write_json(C.CHECKS / "T-6.json", {
        "id": "T-6", "status": "pass" if t6_pass else "fail", "amendment": A2_NOTE,
        "value": {"share_ge_25000_pct": round(mod_ge25, 2), "share_lt_10000_pct": round(mod_lt10, 2)}, "ci": None,
        "pass_mark": ("The share at Rp 25,000 or more within 5 points of 28.6%, and the share under Rp 10,000 within "
                      "5 points of 22.9%"),
        "bps_2023_table35_pct": {"share_ge_25000_pct": round(bps_ge25, 2), "share_lt_10000_pct": round(bps_lt10, 2)},
        "difference_points": {"ge_25000": round(mod_ge25 - bps_ge25, 2), "lt_10000": round(mod_lt10 - bps_lt10, 2)},
        "bands_model_pct": mod_c_bands, "bands_bps_pct": bps_c_bands,
        "parking_variants_not_judged": t6_variants,
        "public_transport_weight_dropped_pct": round(100 * dropped_c, 2),
        "inputs": inp, "computed_utc": now,
        "notes": ("Modelled daily round-trip costs (A1 main values: Pertalite Rp 10,000/L, 35 km/L motorbike, 9.8 km/L "
                  "car, parking Rp 10,000 / Rp 25,000 a day, tolls by A1), same weights as T-5. " + notes_common)})
    C.write_json(C.CHECKS / "T-9.json", {
        "id": "T-9", "status": "pass" if t9_pass else "fail", "amendment": A2_NOTE, "value": round(t9), "ci": None, "unit": "Rp a year, 2026 prices",
        "pass_mark": "Between Rp 2 million and Rp 10 million a year, in 2026 prices",
        "by_mode": {"motorbike": round(float(np.average(me["mb"]["annual_min_wage"][okm], weights=wmb[okm]))),
                    "car": round(float(np.average(me["car"]["annual_min_wage"][okm], weights=wcar[okm])))},
        "time_only": round(per_driver("annual_time_only")),
        "delay_hours_a_year": {"motorbike": round(float(np.average(me["mb"]["delay_h"][okm], weights=wmb[okm])) * yr, 1),
                               "car": round(float(np.average(me["car"]["delay_h"][okm], weights=wcar[okm])) * yr, 1)},
        "inputs": inp, "computed_utc": now,
        "notes": ("Mean over commuters who ride or drive (motorbike and car trips of M-B (a), weighted as in T-5) of "
                  "the yearly jam cost: delay (in-vehicle time at the trip's hour minus free-flow time) x the home "
                  "city's 2026 minimum wage / 173 + extra fuel at the queue rate, x 2 trips x 250 days. "
                  + notes_common)})

    # ---------------- measurements ----------------
    C.write_json(C.MEAS / "M-B.json", {
        "id": "M-B", "trips": int(len(d)), "pairs": int(d.pair.nunique()),
        "commuters_represented": float(d.weight.sum()),
        "public_transport_route_found_pct_weighted": round(wshare(d.pt_ok, w), 2),
        "public_transport_route_found_pct_unweighted": round(100 * float(d.pt_ok.mean()), 2),
        "door_to_door_min_weighted_median": {
            "public_transport": wquant(d.pt_min[d.pt_ok], d.weight[d.pt_ok], [0.5])["p50"],
            "motorbike": wquant(d.mb_min, d.weight, [0.5])["p50"], "car": wquant(d.car_min, d.weight, [0.5])["p50"]},
        "ratio_pt_over_motorbike_quantiles_routable": {kq: round(v, 2) for kq, v in dist_ratio.items()},
        "ratio_pt_over_motorbike_shares_pct": hist,
        "by_home_area_pt_within_1_5x_pct": {"Jakarta": round(wshare(comp[home_jak], d.weight[home_jak]), 2),
                                            "Bodetabek": round(wshare(comp[~home_jak], d.weight[~home_jak]), 2)},
        "sensitivity_W4_pct": {**sens_k, "mikrotrans_12min": sens_m12},
        "computed_utc": now, "inputs": inp,
        "notes": notes_common})
    C.write_json(C.MEAS / "M-C.json", {
        "id": "M-C", "daily_cost_rp_weighted_median": {
            "public_transport": wquant(d.pt_daily[d.pt_ok & d.fare_ok], d.weight[d.pt_ok & d.fare_ok], [0.5])["p50"],
            "motorbike": wquant(d.mb_daily, d.weight, [0.5])["p50"], "car": wquant(d.car_daily, d.weight, [0.5])["p50"],
            "ojek_low": wquant(2 * ojek_one_way(d.mb_hour_km, 0), d.weight, [0.5])["p50"],
            "ojek_high": wquant(2 * ojek_one_way(d.mb_hour_km, 1), d.weight, [0.5])["p50"]},
        "fare_found_pct_of_routable": round(100 * float((d.pt_ok & d.fare_ok).sum() / max(d.pt_ok.sum(), 1)), 2),
        "trips_using_royaltrans": int(d.royaltrans.fillna(False).sum()),
        "systems_used_top": d.systems.value_counts().head(15).to_dict(),
        "car_tolls_rp_weighted_mean": round(float(np.average(d.car_hour_toll_rp.fillna(0), weights=d.weight))),
        "car_variants_daily_rp_weighted_median": {
            lab: wquant(daily_costs(d.mb_hour_km, d.car_hour_km, d.car_hour_toll_rp, **kw)[1], d.weight, [0.5])["p50"]
            for lab, kw in {"pertamax_15950": dict(price_car=C.FUEL_RP_PER_L["pertamax"]),
                            "parking_low_15000": dict(park_car=15000), "parking_high_37000": dict(park_car=37000),
                            "parking_free": dict(park_car=0), "km_per_l_8.0": dict(kmpl_car=8.0),
                            "km_per_l_12.3": dict(kmpl_car=12.3)}.items()},
        "ownership_variant": "not computed: amendment A1 fixes no purchase or tax values",
        "sensitivity_W5_pct": sens_cost,
        "computed_utc": now, "inputs": inp, "notes": notes_common})
    C.write_json(C.MEAS / "M-E.json", {
        "id": "M-E", "per_commuter_who_rides_or_drives_rp_a_year": {
            "minimum_wage": round(t9), "time_only_minimum_wage": round(per_driver("annual_time_only")),
            "income_band_variant": round(per_driver("annual_income_band")),
            "world_bank_style_beyond_1_25x": round(per_driver("annual_wb"))},
        "car_queue_fuel_range_rp_a_year_per_car_commuter": {
            f"{lph}_l_per_h": round(float(np.average(
                (me["car"]["delay_h"] * (vot + lph * C.FUEL_RP_PER_L["pertalite"]) * yr)[okm], weights=wcar[okm])))
            for lph in (C.QUEUE_L_PER_H_RANGE["car"][0], C.QUEUE_L_PER_H["car"], C.QUEUE_L_PER_H_RANGE["car"][1])},
        "region_floor_rp_a_year": {k2: round(v) for k2, v in region.items()},
        "region_floor_basis": ("per-commuter mean x the 3,488,571 commuters whose main mode is a private vehicle "
                               "(BPS 2023 Table 27); public-transport and walking commuters add nothing (a floor)"),
        "modelled_pairs_only_rp_a_year": {k2: round(v) for k2, v in region_pairs.items()},
        "modelled_pairs_private_commuters": round(region_pairs_commuters),
        "value_of_an_hour": {"minimum_wage_rp_by_home": {c: round(C.WAGE_2026[c] / C.HOURS_PER_MONTH) for c in C.CITIES13},
                             "income_band_variant_rp": round(vot_income)},
        "computed_utc": now, "inputs": inp, "notes": notes_common})

    # ---------------- W ----------------
    ma = json.loads((C.MEAS / "M-A.json").read_text())
    t5s, t6s = ("pass" if t5_pass else "fail"), ("pass" if t6_pass else "fail")
    W = {
        "W-3": ma["W-3"],
        "W-4": {"share_pct": round(w4, 2), "wording": word(w4, "time"), "share_unweighted_pct": round(wshare(comp, np.ones(len(d))), 2),
                "ratio_distribution": {"quantiles_routable": dist_ratio, "shares_pct": hist},
                "t5_status": t5s, "note": None if t5_pass else "T-5 failed: the time model did not reproduce BPS's time bands"},
        "W-5": {"share_pct": round(w5, 2), "wording": word(w5, "cost"),
                "share_unweighted_pct": round(wshare(cheap[known], np.ones(int(known.sum()))), 2),
                "trips_without_a_fare_left_out": int((~known).sum()),
                "t6_status": t6s, "note": None if t6_pass else "T-6 failed: the cost model did not reproduce BPS's cost bands"},
        "headline_parts": {"reach_jakarta": ma["W-3"]["Jakarta"]["wording"], "reach_bodetabek": ma["W-3"]["Bodetabek"]["wording"],
                           "time": word(w4, "time"), "cost": word(w5, "cost")},
        "computed_utc": now,
        "notes": ("W-3 from M-A (500 m walk of a frequent stop). W-4: share of commuter-weighted M-B (a) trips on which "
                  "public transport takes at most 1.5x the motorbike's door-to-door time; no-route trips count as not "
                  "competitive. W-5: share of the same trips on which its daily cost is at most the motorbike's. "
                  + notes_common)}
    C.write_json(C.MEAS / "W.json", W)
    d.drop(columns=[c for c in d.columns if c.startswith("car_ff_toll_roads")], errors="ignore").to_parquet(
        C.WORK / "trips_a_results.parquet", index=False)
    C.log("W-4", round(w4, 2), word(w4, "time"), "| W-5", round(w5, 2), word(w5, "cost"))
    C.log("T-5", t5s, {b: round(v, 1) for b, v in mod_t.items()}, "BPS", {b: round(v, 1) for b, v in bps_t.items()})
    C.log("T-6", t6s, round(mod_ge25, 1), round(mod_lt10, 1), "BPS", round(bps_ge25, 1), round(bps_lt10, 1))
    C.log("T-9", "pass" if t9_pass else "fail", round(t9))
    finder()


def finder() -> None:
    nb = pd.read_parquet(C.WORK / "trips_b_origins.parquet")
    jc = pd.read_parquet(C.WORK / "job_centres.parquet")
    ptb = pd.read_parquet(C.WORK / "pt_b_main.parquet")
    rb = pd.read_parquet(C.WORK / "roads_b.parquet")
    fb = pd.read_parquet(C.WORK / "fares_b.parquet")
    key = ["adm4_pcode", "centre"]
    h = C.FINDER_HOUR
    f = nb[["adm4_pcode", "city"]].merge(jc[["centre"]], how="cross")
    f = f.merge(ptb[ptb.hour == h][key + ["pt_min"]], on=key, how="left")
    f = f.merge(fb[fb.hour == h][key + ["fare_rp"]], on=key, how="left")
    for mode in ("mb", "car"):
        r = rb[(rb["mode"] == mode) & (rb.regime == str(h))][key + ["inveh_min", "km", "toll_rp"]]
        r = r.rename(columns={"inveh_min": f"{mode}_inveh", "km": f"{mode}_km", "toll_rp": f"{mode}_toll"})
        f = f.merge(r, on=key, how="left")
    k = C.K_MOTORBIKE
    pt_min = f.pt_min.astype(float).values
    mb_min = f.mb_inveh.astype(float).values / k + 2 * C.END_MIN["motorbike"]
    car_min = f.car_inveh.astype(float).values + 2 * C.END_MIN["car"]
    mb_km, car_km = f.mb_km.astype(float).values, f.car_km.astype(float).values
    toll, fare = f.car_toll.astype(float).values, f.fare_rp.astype(float).values
    mb_daily, car_daily = daily_costs(mb_km, car_km, toll)
    oj_lo, oj_hi = 2 * ojek_one_way(mb_km, 0), 2 * ojek_one_way(mb_km, 1)

    def r0(x, n=0):
        return [None if not np.isfinite(v) else round(float(v), n) for v in x]
    cols = [f.adm4_pcode.tolist(), f.centre.tolist(), r0(pt_min), r0(mb_min), r0(car_min), r0(2 * fare), r0(mb_daily),
            r0(car_daily), r0(oj_lo), r0(oj_hi), r0(mb_km, 1), r0(car_km, 1), r0(2 * toll)]
    rows = [list(t) for t in zip(*cols)]
    nbo = nb[["adm4_pcode", "adm4_name", "adm3_name", "city", "o_lon", "o_lat", "pop_worldpop"]].copy()
    nbo["o_lon"], nbo["o_lat"] = nbo.o_lon.round(5), nbo.o_lat.round(5)
    ok_pt = np.isfinite(pt_min)
    C.write_json(C.MEAS / "finder.json", {
        "what": "M-B (b) and M-C for the finder: from every neighbourhood's population-weighted centre to eight job centres",
        "columns": ["adm4_pcode", "centre", "pt_min", "motorbike_min", "car_min", "pt_daily_rp", "motorbike_daily_rp",
                    "car_daily_rp", "ojek_daily_rp_low", "ojek_daily_rp_high", "motorbike_km", "car_km",
                    "car_tolls_daily_rp"],
        "rows": rows,
        "neighbourhoods": nbo.rename(columns={"o_lon": "lon", "o_lat": "lat"}).to_dict("records"),
        "job_centres": jc.rename(columns={"d_lon": "lon", "d_lat": "lat"}).to_dict("records"),
        "summary": {"rows": len(rows), "with_public_transport_route": int(ok_pt.sum()),
                    "pt_within_1_5x_motorbike_pct_of_rows": round(100 * float((ok_pt & (pt_min <= 1.5 * mb_min)).mean()), 2)},
        "notes": ("Times door to door, one way, leaving 07:00-08:00 (D-T7's departure window). "
                  "Public transport: r5py median over the hour's one-minute departures (walk <= 1.5 km to the first "
                  "stop); null = no route within the limits. Motorbike k = 1.25, 5 min at each end; car 10 min at each "
                  "end. Daily costs: two trips plus one day's parking (A1 main values); ojek at both ends of the KP "
                  "667/2022 zone II band; car tolls are for two trips. Kepulauan Seribu left out (no road link). "
                  "Neighbourhoods are COD-AB ADM4 kelurahan/desa (CC BY-IGO); job centres from OSM Nominatim (ODbL), "
                  "fixed by amendment A1. Road speeds from the TomTom Traffic Index, TomTom International BV."),
        "computed_utc": C.utc_now()})
    C.log("finder rows", len(rows), "with a public-transport route", int(ok_pt.sum()))


if __name__ == "__main__":
    main()
