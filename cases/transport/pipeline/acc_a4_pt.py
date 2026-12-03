"""A4: public transport door to door, an ojek ride counted as its fare in minutes as well as its time (spec, A4).

    python3 -I acc_a4_pt.py            # data/acc/a4/pt_buses20.parquet

A3's buses20 set-up and routing calls (acc_a3_pt.py), longest ride 3 km and wait 5 minutes. Only the choice differs:
each ride's minutes are its time plus fare / (the home city's minimum wage / 173) x 60 (the low end of KP 667/2022's
band, over the ride's road km). The stop and the way (WW, OW, WO, OO) with the least total are kept; the time recorded is
the real time of that way. Variants in one routing: the wage (main), half, twice, and no weight on the fare ("fastest",
which must give A3's main case again). The bus or train fare has no part in the choice.
"""
from __future__ import annotations

import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_a3_fares as A3F  # noqa: E402
import acc_a3_pt as P  # noqa: E402
import acc_common as C  # noqa: E402

LIM, WAIT = C.OJEK_MAX_KM, C.OJEK_WAIT_MIN


def fare_min(km: np.ndarray, vot_rp_h: np.ndarray, weight) -> np.ndarray:
    """A ride's fare as minutes at `weight` x the value of an hour (None: no weight)."""
    if weight is None:
        return np.zeros(len(km))
    return A3F.ojek_fare(km, C.OJEK_FARE_SCORED) / (vot_rp_h * weight) * 60.0


def real_minutes(g: pd.DataFrame, fare_o: pd.Series, fare_d: pd.Series) -> np.ndarray:
    """The real time of the way chosen: the generalised total less the fare-minutes of the rides it uses.
    g: how, pt_min (generalised), key_o, key_d (trip, stop). fare_o, fare_d: fare-minutes by (trip_id, uid)."""
    o = np.isin(g.how.values, ["ow", "oo"])
    d = np.isin(g.how.values, ["wo", "oo"])
    fo, fd = np.zeros(len(g)), np.zeros(len(g))
    if o.any():
        fo[o] = fare_o.reindex(pd.MultiIndex.from_arrays([g.trip_id.values[o], g.stop_o.values[o]])).values
    if d.any():
        fd[d] = fare_d.reindex(pd.MultiIndex.from_arrays([g.trip_id.values[d], g.stop_d.values[d]])).values
    return g.pt_min.values - fo - fd


def run() -> None:
    P.configure()
    tn = P.network("buses20")
    trips = pd.read_parquet(C.A3_WORK / "trips_a.parquet")
    legs = pd.read_parquet(C.A3_WORK / "ojek_legs.parquet")
    stops = pd.read_parquet(C.A3_WORK / "ojek_stops.parquet")
    vot = trips.set_index("trip_id").home.map(C.WAGE_2026) / C.HOURS_PER_MONTH
    assert vot.notna().all()
    parts = C.A4_WORK / "pt_parts_buses20"
    parts.mkdir(parents=True, exist_ok=True)
    log = {"network": "buses20", "variants": C.A4_VARIANTS, "longest_ride_km": LIM, "wait_min": WAIT, "hours": {}}
    with ThreadPoolExecutor(max_workers=P.THREADS) as pool:
        for hour in sorted(int(h) for h in trips.hour.unique()):
            part = parts / f"h{hour:02d}.parquet"
            if part.exists():
                continue
            t0 = time.time()
            th = trips[trips.hour == hour].reset_index(drop=True)
            L = P.hour_layout(th, legs, stops, LIM)
            dest = P.snapped(tn, L["dest_ids"], L["dest_lon"], L["dest_lat"])
            col = pd.Series(np.arange(len(dest)), index=dest.id.values)
            none_col = len(dest)
            d_col = col.reindex("d|" + pd.Series(L["tid"])).fillna(none_col).astype(np.int64).values
            e_col = col.reindex([f"s|{u}" for u in L["eg"].uid.values]).fillna(none_col).astype(np.int64).values
            e_km = L["eg"].km.values.astype(np.float64)
            e_uid = L["eg"].uid.values.astype(np.int64)
            e_real = L["eg"].ride_min.values.astype(np.float64)
            e_vot = vot.reindex(L["eg"].trip_id.values).values
            ac = L["ac"]
            ac_vot = vot.reindex(ac.trip_id.values).values
            V = {}
            for name, wt in C.A4_VARIANTS.items():
                V[name] = {"best": P.Best(len(th), [("v", LIM, WAIT)]), "e_ride": e_real + fare_min(e_km, e_vot, wt),
                           "a_ride": ac.ride_min.values.astype(np.float64) + fare_min(ac.km.values, ac_vot, wt)}
            wreq = P.walk_task(tn, dest)
            o = P.snapped(tn, "o|" + th.trip_id, th.o_lon.values, th.o_lat.values)
            o_pos = pd.Series(np.arange(len(th)), index="o|" + th.trip_id).reindex(o.id.values).values
            ww = np.full(len(th), np.nan)
            req = P.task(tn, dest, hour, 0)
            for i, (R, Wk) in zip(o_pos, P.with_walk(tn, req, wreq, list(o.geometry), pool)):
                ww[i] = np.r_[R, np.nan][d_col[i]]
                T = np.r_[P.transit_part(R, Wk), np.inf]
                for v in V.values():
                    P.from_home(v["best"], T, int(i), L["e_off"], e_col, v["e_ride"], e_km, e_uid)
            t_a = time.time() - t0
            offset = int(round(WAIT + (float(np.median(ac.ride_min)) if len(ac) else 0.0)))
            ac = ac.reset_index(drop=True)
            groups = {u: g.index.values for u, g in ac.groupby("uid")}
            su = np.array(sorted(groups), dtype=np.int64)
            sg = P.snapped(tn, [f"s|{u}" for u in su], stops.lon.values[su], stops.lat.values[su])
            s_ok = np.array([int(x[2:]) for x in sg.id.values], dtype=np.int64)
            req_s = P.task(tn, dest, hour, offset)
            for u, (R, Wk) in zip(s_ok, P.with_walk(tn, req_s, wreq, list(sg.geometry.values), pool)):
                g = groups[int(u)]
                T = np.r_[P.transit_part(R, Wk), np.inf]
                for v in V.values():
                    P.from_stop(v["best"], T, int(u), ac.t.values[g].astype(np.int64), v["a_ride"][g],
                                ac.km.values[g].astype(np.float64), d_col, L["e_off"], e_col, v["e_ride"], e_km, e_uid)
            out = pd.DataFrame({"trip_id": th.trip_id, "hour": hour, "ww_min": ww})
            for name, wt in C.A4_VARIANTS.items():
                c = P.choose(ww, V[name]["best"], "v")
                c["trip_id"] = th.trip_id.values
                fo = pd.Series(fare_min(ac.km.values, vot.reindex(ac.trip_id.values).values, wt),
                               index=pd.MultiIndex.from_arrays([ac.trip_id.values, ac.uid.values]))
                fd = pd.Series(fare_min(e_km, e_vot, wt),
                               index=pd.MultiIndex.from_arrays([L["eg"].trip_id.values, e_uid]))
                c["gen_min"] = c.pt_min
                c["pt_min"] = real_minutes(c, fo, fd)
                out = pd.concat([out, c.drop(columns=["trip_id", "ow_min", "wo_min", "oo_min"]).add_prefix(f"{name}_")],
                                axis=1)
            out.to_parquet(part, index=False)
            log["hours"][hour] = {"trips": len(th), "destinations": len(dest), "stop_origins": int(len(s_ok)),
                                  "stop_window_offset_min": offset, "seconds_home": round(t_a),
                                  "seconds_total": round(time.time() - t0)}
            C.log(f"a4 buses20 {hour}:00: {len(th)} trips, {len(s_ok)} stop origins, {time.time() - t0:.0f} s")
    res = pd.concat([pd.read_parquet(p) for p in sorted(parts.glob("h*.parquet"))], ignore_index=True)
    res.to_parquet(C.A4_WORK / "pt_buses20.parquet", index=False)
    C.write_json(C.A4_WORK / "pt_buses20_log.json", {**log, "computed_utc": C.utc_now()})
    C.log(f"a4 pt_buses20: {len(res)} trips")


if __name__ == "__main__":
    run()
