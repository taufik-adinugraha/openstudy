"""HyP3 plan: bursts, dates, pairs and credits per stack (config PROCESSING['hyp3'], decision B2).

Uses the ASF burst search (anonymous) and HyP3's public cost table. Submits nothing. Writes
data/hyp3_plan.json with every pair's reference and secondary burst granules, so the submitter only reads it.

    python hyp3_plan.py                     # every stack -> data/hyp3_plan_v2.json (rewrites it)
    python hyp3_plan.py semarang-history    # draft decision B7: Semarang-Demak's 2017-2025 history by HyP3,
                                            # its two stacks only -> data/hyp3_plan_semarang_history.json
"""

from __future__ import annotations

import datetime as dt
import json
from collections import defaultdict

import asf_search as asf
import requests
from shapely.geometry import box

import config
from common import clip_box, utcnow, write_json

OUT = config.DATA / "hyp3_plan_v2.json"   # v1 (26 Sep, before the burst-group rule) is data/hyp3_plan.json
TODAY = dt.date(2026, 9, 26)
STOPPED: dict = {}    # the four stopped sites resumed after the dated amendment of 2026-09-26


def stacks() -> list[dict]:
    """Every HyP3 stack the chain rule and the monitor call for, in B2's submission order."""
    chains = json.loads((config.DATA / "chains.json").read_text())["sites"]
    hist, mon1, p2 = [], [], []
    for key, site in config.SITES.items():
        if key in STOPPED:
            continue
        for trk in site["tracks"]:
            ch = chains.get(key, {}).get(trk, {}).get("chain")
            if ch is None:
                ch = "hyp3" if str(site["chain"].get(trk, "")).startswith("hyp3") else "licsar"
            beside = trk not in site["chain"]          # a second track of one geometry: shown beside, ordered last
            if ch == "hyp3" and beside:
                p2.append({"site": key, "track": trk, "kind": "history+monitor (beside)", "start": config.HISTORY[0],
                           "end": TODAY.isoformat()})
            elif ch == "hyp3":
                (hist if site["phase"] == 1 else p2).append(
                    {"site": key, "track": trk, "kind": "history+monitor", "start": config.HISTORY[0],
                     "end": TODAY.isoformat()})
            else:
                (mon1 if site["phase"] == 1 else p2).append(
                    {"site": key, "track": trk, "kind": "monitor", "start": config.MONITOR_STACK_START,
                     "end": TODAY.isoformat()})
    order = {("bangkok", "62D"): 0, ("bangkok", "172A"): 1, ("hcmc", "18D"): 2, ("hcmc", "128A"): 3,
             ("manila", "142A"): 4, ("mekong", "18D"): 4.1, ("mekong", "26A"): 4.2,      # decision B4c
             ("jakarta", "98A"): 5, ("jakarta", "47D"): 6,
             ("semarang_demak", "127A"): 7, ("semarang_demak", "76D"): 8, ("manila", "32D"): 9}
    allst = hist + mon1 + p2
    allst.sort(key=lambda s: (order.get((s["site"], s["track"]), 100), "beside" in s["kind"],
                              config.SITES[s["site"]]["phase"], s["site"], s["track"]))
    return allst


def burst_search(clip, track: str, start: str, end: str) -> list:
    rel = int(track[:-1])
    fd = asf.FLIGHT_DIRECTION.ASCENDING if track.endswith("A") else asf.FLIGHT_DIRECTION.DESCENDING
    res = asf.search(dataset=asf.DATASET.SLC_BURST, intersectsWith=box(*clip).wkt, relativeOrbit=rel,
                     flightDirection=fd, polarization=asf.POLARIZATION.VV, beamMode=asf.BEAMMODE.IW,
                     start=f"{start}T00:00:00Z", end=f"{end}T23:59:59Z")
    return [r.properties for r in res]


def network(dates: list[str], n: int = 3, min_days: int = 12) -> list[tuple[str, str]]:
    ds = sorted(dates)
    dd = [dt.date.fromisoformat(d) for d in ds]
    pairs = []
    for j, d in enumerate(dd):
        earlier = [i for i in range(j) if (d - dd[i]).days >= min_days]
        for i in sorted(earlier, key=lambda i: (d - dd[i]).days)[:n]:
            pairs.append((ds[i], ds[j]))
    return pairs


def contiguous(ids: list[str]) -> bool:
    """fullBurstID 'TTT_NNNNNN_IWk': per swath the burst numbers must run without a hole; swaths adjacent."""
    by_sw = defaultdict(list)
    for b in ids:
        _, num, sw = b.split("_")
        by_sw[sw].append(int(num))
    ok = all(sorted(v) == list(range(min(v), max(v) + 1)) for v in by_sw.values())
    sws = sorted(int(s[-1]) for s in by_sw)
    return ok and sws == list(range(sws[0], sws[-1] + 1))


def valid_group(ids: list[str]) -> list[str]:
    """Smallest burst group containing ids that HyP3's burst2safe accepts: per swath a contiguous run, and for
    adjacent swaths first and last burst numbers within 1 of each other (burst2safe 2.0.3 check_group_validity).
    Ranges are only widened, to a fixed point."""
    trk = ids[0].split("_")[0]
    rng = {}
    for b in ids:
        _, num, sw = b.split("_")
        lo, hi = rng.get(sw, (int(num), int(num)))
        rng[sw] = (min(lo, int(num)), max(hi, int(num)))
    sws = sorted(rng)
    sws = [f"IW{k}" for k in range(int(sws[0][-1]), int(sws[-1][-1]) + 1)]
    for sw in sws:                                  # a swath between two used swaths joins the group
        if sw not in rng:
            nb = [rng[x] for x in rng]
            rng[sw] = (min(a for a, _ in nb), max(b for _, b in nb))
    changed = True
    while changed:
        changed = False
        for a, b in zip(sws, sws[1:]):
            (sa, ea), (sb, eb) = rng[a], rng[b]
            if sa - sb > 1:
                sa = sb + 1
            elif sb - sa > 1:
                sb = sa + 1
            if ea < eb - 1:
                ea = eb - 1
            elif eb < ea - 1:
                eb = ea - 1
            if (sa, ea) != rng[a] or (sb, eb) != rng[b]:
                rng[a], rng[b] = (sa, ea), (sb, eb)
                changed = True
    return sorted(f"{trk}_{n:06d}_{sw}" for sw in sws for n in range(rng[sw][0], rng[sw][1] + 1))


def cost_table() -> dict:
    """HyP3's live price list: credits per pair by burst count, INSAR_ISCE_MULTI_BURST at 20x4 looks."""
    cost = requests.get("https://hyp3-api.asf.alaska.edu/costs", timeout=60).json()["INSAR_ISCE_MULTI_BURST"]
    return cost["cost_table"]["20x4"]


def plan_stack(st: dict, table: dict) -> dict:
    """One stack: its valid burst group, the dates holding every burst of it, the network and the price. Moved out of
    main() unchanged on 2026-11-24, so that the Semarang-Demak history plan (draft decision B7) runs the same code."""
    clip = clip_box(st["site"])
    print(f"[plan] {st['site']} {st['track']} {st['kind']} {st['start']}..{st['end']} clip={clip}", flush=True)
    props = burst_search(clip, st["track"], st["start"], st["end"])
    by_date: dict = defaultdict(dict)
    for p in props:
        d = p["startTime"][:10]
        fb = p["burst"]["fullBurstID"]
        by_date[d][fb] = p["sceneName"]
    touch = sorted({fb for v in by_date.values() for fb in v})
    ids = valid_group(touch) if touch else []
    extra = sorted(set(ids) - set(touch))
    if extra:                                   # bursts added to make the group valid do not touch the clip
        res = asf.search(dataset=asf.DATASET.SLC_BURST, fullBurstID=extra, polarization=asf.POLARIZATION.VV,
                         start=f"{st['start']}T00:00:00Z", end=f"{st['end']}T23:59:59Z")
        for r in res:
            p = r.properties
            by_date[p["startTime"][:10]][p["burst"]["fullBurstID"]] = p["sceneName"]
    full = sorted(d for d, v in by_date.items() if set(v) >= set(ids))
    partial = {d: sorted(set(ids) - set(v)) for d, v in by_date.items() if not set(v) >= set(ids)}
    pairs = network(full)
    nb = len(ids)
    cpp = table.get(str(nb)) if nb <= 15 else None
    hist_end = config.HISTORY[1]
    rec = dict(st, clip=clip, burst_ids=ids, bursts_touching_clip=touch, bursts_added_for_validity=extra,
               n_bursts=nb, contiguous=contiguous(ids) if ids else False,
               credits_per_pair=cpp, dates_all=len(by_date), dates_full=len(full),
               dates_partial=partial, dates_per_year={},
               n_pairs=len(pairs), credits=None if cpp is None else cpp * len(pairs))
    for d in full:
        rec["dates_per_year"][d[:4]] = rec["dates_per_year"].get(d[:4], 0) + 1
    if st["kind"] == "history+monitor":
        rec["n_pairs_history"] = sum(1 for a, b in pairs if b <= hist_end)
        rec["n_pairs_monitor_extension"] = sum(1 for a, b in pairs if b > hist_end)
    rec["pairs"] = [{"ref_date": a, "sec_date": b,
                     "reference": [by_date[a][fb] for fb in ids], "secondary": [by_date[b][fb] for fb in ids]}
                    for a, b in pairs]
    print(f"   bursts={nb} contiguous={rec['contiguous']} dates={len(by_date)} full={len(full)} "
          f"pairs={len(pairs)} credits/pair={cpp} credits={rec['credits']} per_year={rec['dates_per_year']}",
          flush=True)
    return rec


def main() -> None:
    table = cost_table()
    out = {"written": utcnow(), "rule": "config PROCESSING['hyp3'] via decisions.B2", "job": "INSAR_ISCE_MULTI_BURST",
           "looks": "20x4", "apply_water_mask": False, "cost_table_20x4": table, "stopped_sites": STOPPED,
           "stacks": []}
    for st in stacks():
        out["stacks"].append(plan_stack(st, table))
        write_json(OUT, out)
    tot = sum(s["credits"] or 0 for s in out["stacks"])
    out["total_credits"] = tot
    out["credits_by_phase"] = {ph: sum(s["credits"] or 0 for s in out["stacks"] if config.SITES[s["site"]]["phase"] == ph)
                               for ph in (1, 2)}
    out["not_orderable_as_one_job"] = [f"{s['site']}/{s['track']} ({s['n_bursts']} bursts)" for s in out["stacks"]
                                       if s["credits_per_pair"] is None]
    out["schedule"] = schedule(out)
    write_json(OUT, out)
    print(f"[plan] total credits {tot}; by phase {out['credits_by_phase']}; "
          f"not orderable: {out['not_orderable_as_one_job']}")
    for m in out["schedule"]:
        print(f"   {m['month']}: {m['credits']} credits  " + "; ".join(f"{k} {v}" for k, v in m["orders"].items()))


def schedule(plan: dict, first_month: str = "2026-10", per_month: int = 8000) -> list[dict]:
    """Month-by-month orders under decisions B4, B4a and B4b: failed orders once more at the head of the next
    month, then stacks in strict priority, a stack split by secondary date when a month's credits run out.
    Stacks whose pairs exceed HyP3's 15-burst limit are left out (not orderable as one job)."""
    jobs = [json.loads(ln) for ln in (config.DATA / "hyp3_jobs.jsonl").read_text().splitlines()] \
        if (config.DATA / "hyp3_jobs.jsonl").exists() else []
    fet = config.DATA / "hyp3" / "fetched.jsonl"
    failed = {json.loads(ln)["job_id"] for ln in fet.read_text().splitlines()
              if json.loads(ln).get("status") == "failed"} if fet.exists() else set()
    tried: dict = {}
    for j in jobs:
        k = (j["site"], j["track"], j["ref_date"], j["sec_date"])
        tried.setdefault(k, []).append(j["job_id"] in failed)
    queue = []
    for st in plan["stacks"]:
        cpp = st["credits_per_pair"]
        if cpp is None:
            continue
        for p in sorted(st["pairs"], key=lambda p: (p["sec_date"], p["ref_date"])):
            k = (st["site"], st["track"], p["ref_date"], p["sec_date"])
            t = tried.get(k, [])
            if not t:
                queue.append((1, f"{st['site']}/{st['track']}", cpp))
            elif all(t) and len(t) < 2:
                queue.append((0, f"{st['site']}/{st['track']} again", cpp))       # B4a: once more, first
    queue.sort(key=lambda q: q[0])                                               # stable: priority order kept
    months, y, m, i = [], int(first_month[:4]), int(first_month[5:]), 0
    while i < len(queue):
        left, orders = per_month, {}
        while i < len(queue) and queue[i][2] <= left:
            orders[queue[i][1]] = orders.get(queue[i][1], 0) + queue[i][2]
            left -= queue[i][2]
            i += 1
        months.append({"month": f"{y}-{m:02d}", "credits": per_month - left, "orders": orders})
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return months


OUT_B7 = config.DATA / "hyp3_plan_semarang_history.json"
B7_STACKS = (("semarang_demak", "127A"), ("semarang_demak", "76D"))     # B2's order: ascending first


def semarang_history() -> None:
    """Draft decision B7 (2026-11-24): Semarang-Demak's 2017-2025 history by HyP3 + MintPy, the route Pekalongan 76D's
    history takes. Plans its two stacks only, by plan_stack (B2, B4b), as history+monitor stacks from HISTORY's first
    day to TODAY, like Pekalongan 76D's in hyp3_plan_v2.json, and writes them to their own file; hyp3_plan_v2.json is
    not touched. Every pair already ordered (the same site, track, reference date and secondary date in
    data/hyp3_jobs.jsonl) is marked, so hyp3_submit.py --plan orders only the others. Submits nothing."""
    table = cost_table()
    jobs = [json.loads(ln) for ln in (config.DATA / "hyp3_jobs.jsonl").read_text().splitlines()] \
        if (config.DATA / "hyp3_jobs.jsonl").exists() else []
    fet = config.DATA / "hyp3" / "fetched.jsonl"
    status = {d["job_id"]: d["status"] for d in map(json.loads, fet.read_text().splitlines())} if fet.exists() else {}
    v2f = config.DATA / "hyp3_plan_v2.json"
    v2 = json.loads(v2f.read_text())["stacks"] if v2f.exists() else []
    out = {"written": utcnow(), "decision": "B7",
           "awaiting_approval": "draft decision B7: the owner approves the price and the amendment text before any "
                                "pair is ordered (hyp3_submit.py refuses --submit while B7 is in decisions.DRAFTS)",
           "rule": "decisions.B7 (draft) with B2, B4, B4a and B4b, as Pekalongan 76D's history+monitor stack",
           "job": "INSAR_ISCE_MULTI_BURST", "looks": "20x4", "apply_water_mask": False, "cost_table_20x4": table,
           "today": TODAY.isoformat(), "ordered_from": "data/hyp3_jobs.jsonl", "stacks": []}
    for site, trk in B7_STACKS:
        st = {"site": site, "track": trk, "kind": "history+monitor", "start": config.HISTORY[0],
              "end": TODAY.isoformat()}
        rec = plan_stack(st, table)
        mine = [j for j in jobs if (j["site"], j["track"]) == (site, trk)]
        by_pair: dict = defaultdict(list)
        for j in mine:
            by_pair[(j["ref_date"], j["sec_date"])].append(j["job_id"])
        for p in rec["pairs"]:
            ids = by_pair.get((p["ref_date"], p["sec_date"]), [])
            p["ordered"] = bool(ids)
            if ids:
                p["job_ids"] = ids
                p["job_status"] = [status.get(i, "not fetched") for i in ids]
        new = [p for p in rec["pairs"] if not p["ordered"]]
        cpp = rec["credits_per_pair"]
        planned = {(p["ref_date"], p["sec_date"]) for p in rec["pairs"]}
        rec.update(n_pairs_ordered_before=rec["n_pairs"] - len(new), n_pairs_new=len(new),
                   n_pairs_new_history=sum(p["sec_date"] <= config.HISTORY[1] for p in new),
                   n_pairs_new_after_history=sum(p["sec_date"] > config.HISTORY[1] for p in new),
                   credits_new=None if cpp is None else cpp * len(new),
                   ordered_pairs_not_in_this_plan=sorted(f"{a}_{b}" for a, b in by_pair if (a, b) not in planned))
        mon = next((s for s in v2 if (s["site"], s["track"]) == (site, trk)), None)
        if mon:                                  # what the ordered pairs were ordered with (plan v2's stack)
            vp = {(p["ref_date"], p["sec_date"]): p for p in mon["pairs"]}
            both = [p for p in rec["pairs"] if (p["ref_date"], p["sec_date"]) in vp]
            rec["plan_v2_stack"] = {
                "kind": mon["kind"], "start": mon["start"], "end": mon["end"], "n_pairs": mon["n_pairs"],
                "same_burst_group": mon["burst_ids"] == rec["burst_ids"],
                "pairs_in_both_plans": len(both),
                "pairs_in_both_with_same_granules": sum(
                    vp[(p["ref_date"], p["sec_date"])]["reference"] == p["reference"]
                    and vp[(p["ref_date"], p["sec_date"])]["secondary"] == p["secondary"] for p in both)}
        out["stacks"].append(rec)
        write_json(OUT_B7, out)
        print(f"   ordered before {rec['n_pairs_ordered_before']}, new {len(new)} (history {rec['n_pairs_new_history']}, "
              f"after 2025 {rec['n_pairs_new_after_history']}), credits for the new pairs {rec['credits_new']}; "
              f"ordered but not in this plan {len(rec['ordered_pairs_not_in_this_plan'])}; "
              f"plan v2: {rec.get('plan_v2_stack')}", flush=True)
    out["total_pairs_new"] = sum(s["n_pairs_new"] for s in out["stacks"])
    out["total_credits_new"] = sum(s["credits_new"] or 0 for s in out["stacks"])
    write_json(OUT_B7, out)
    print(f"[plan] {OUT_B7.name}: {out['total_pairs_new']} new pairs, {out['total_credits_new']} credits")


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["semarang-history"]:
        semarang_history()
    elif not sys.argv[1:]:
        main()
    else:
        raise SystemExit(__doc__)
