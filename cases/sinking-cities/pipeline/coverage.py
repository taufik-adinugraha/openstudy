"""Coverage record: data/coverage.json, per site and track, read before any comparison is made.

Scenes per year (ASF, IW SLC over the site, 2017 to today), gap and thin years by config's thresholds, chain
used, LiCSAR last date, GACOS share, the valid built-up share of each HISTORY velocity field (once a field
exists), reference-disc validity, GNSS windows and HyP3 credits. Nothing here compares a velocity with GNSS, a
deposit, another chain or another geometry.
"""

from __future__ import annotations

import datetime as dt
import json
from collections import Counter

import asf_search as asf

import config
from common import utcnow, write_json

D = config.DATA
STOPPED = {"mekong": "a reference area failed the land-cover check (R1, R3); replacements proposed",
           "pekalongan": "a reference area failed the land-cover check (R1, R3); replacements proposed",
           "hanoi": "a reference area failed the land-cover check (R3); replacement proposed",
           "phnom_penh": "no reference areas named yet; proposals made"}
TODAY = dt.date.today()


def load(name: str, default=None):
    p = D / name
    return json.loads(p.read_text()) if p.exists() else default


def scene_dates(site: str, track: str) -> list[str]:
    w, s, e, n = config.SITES[site]["bbox"]
    pt = f"POINT({(w + e) / 2} {(s + n) / 2})"
    res = asf.search(platform=asf.PLATFORM.SENTINEL1, processingLevel=asf.PRODUCT_TYPE.SLC,
                     beamMode=asf.BEAMMODE.IW, relativeOrbit=int(track[:-1]), intersectsWith=pt,
                     start="2017-01-01T00:00:00Z", end=f"{TODAY.isoformat()}T23:59:59Z")
    return sorted({r.properties["startTime"][:10] for r in res})


def gnss_windows(site: str, man: dict) -> dict:
    out = {}
    h0, h1 = (float(config.HISTORY[0][:4]), float(config.HISTORY[1][:4]) + 1.0)
    for st, g in config.SITES[site]["gnss"].items():
        m = (man or {}).get("stations", {}).get(st)
        rec = {"role": g["role"], "src": g["src"], "saved": bool(m and (m.get("bytes") or 0) > 0)}
        if m and g["src"] == "ngl" and (config.DATA / "gnss" / "ngl" / f"{st}.tenv3").exists():
            yrs = []
            for ln in (config.DATA / "gnss" / "ngl" / f"{st}.tenv3").read_text().splitlines()[1:]:
                p = ln.split()
                if len(p) > 3:
                    yrs.append(float(p[2]))
            inh = [y for y in yrs if h0 <= y < h1]
            rec.update({"record": [yrs[0], yrs[-1]] if yrs else None, "solutions": len(yrs),
                        "history_window": [inh[0], inh[-1]] if inh else None, "history_solutions": len(inh),
                        "history_years": round(inh[-1] - inh[0], 2) if inh else 0.0})
        elif m and g["src"] != "ngl":
            f = config.DATA / "gnss" / "susilo" / f"{st}_clean_Noff1site.rneu"
            yrs = []
            if f.exists():
                for ln in f.read_text(errors="replace").splitlines():
                    p = ln.split()
                    if p and not ln.startswith("#"):
                        try:
                            yrs.append(float(p[1]))          # YEARMODY YEAR.DCML NORTH EAST VERT ...
                        except (ValueError, IndexError):
                            pass
            yrs = [y for y in yrs if y]
            inh = [y for y in yrs if h0 <= y < h1]
            rec.update({"record": [yrs[0], yrs[-1]] if yrs else None, "solutions": len(yrs),
                        "history_window": [inh[0], inh[-1]] if inh else None, "history_solutions": len(inh),
                        "history_years": round(inh[-1] - inh[0], 2) if inh else 0.0})
        if "history_years" in rec:
            rec["usable_by_rule"] = rec["history_years"] >= 2.5 and rec["history_solutions"] >= 250
        out[st] = rec
    return out


def main() -> None:
    chains = (load("chains.json") or {}).get("sites", {})
    discs = (load("discs.json") or {}).get("sites", {})
    plan = load("hyp3_plan_v2.json") or load("hyp3_plan.json") or {"stacks": []}
    gman = load("gnss/manifest.json") or {}
    jobs = [json.loads(ln) for ln in (D / "hyp3_jobs.jsonl").read_text().splitlines()] if (D / "hyp3_jobs.jsonl").exists() else []
    fetched = [json.loads(ln) for ln in (D / "hyp3" / "fetched.jsonl").read_text().splitlines()] if (D / "hyp3" / "fetched.jsonl").exists() else []
    velo = load("velocity_coverage.json") or {}
    gshare = load("hyp3_gacos_share.json") or {}
    props = (load("disc_proposals.json") or {}).get("proposals", {})
    states: dict = {}
    try:
        import os
        from collections import Counter
        from common import load_env
        load_env()
        from hyp3_sdk import HyP3
        h = HyP3(token=os.environ["EARTHDATA_TOKEN"])
        for nm in sorted({j["name"] for j in jobs}):
            states[nm] = dict(Counter(j.status_code for j in h.find_jobs(name=nm)))
    except Exception as e:  # noqa: BLE001 (the record is still written without live states)
        states = {"error": str(e)[:200]}
    stacks = {(s["site"], s["track"]): s for s in plan["stacks"]}
    out = {"written": utcnow(), "history": config.HISTORY, "thin_year_scenes": config.THIN_YEAR_SCENES,
           "gap_year_scenes": config.GAP_YEAR_SCENES,
           "note": ("Scenes per year are Sentinel-1 IW SLC acquisition dates over the site centre (ASF search). A "
                    "track-year below the gap mark is a gap year, below the thin mark a thin year. Velocity-field "
                    "shares are filled in only for stacks that have been inverted."),
           "hyp3_credits": {"used": sum(j["credits"] for j in jobs), "jobs": len(jobs),
                            "fetched": sum(1 for f in fetched if f.get("status") == "fetched"),
                            "failed": sum(1 for f in fetched if f.get("status") == "failed"),
                            "planned_total": plan.get("total_credits")},
           "sites": {}}
    for key, site in config.SITES.items():
        srec = {"name": site["name"], "phase": site["phase"], "status": "stopped" if key in STOPPED else "active",
                "stopped_because": STOPPED.get(key), "discs": [], "tracks": {}}
        for d in discs.get(key, {}).get("discs", []):
            srec["discs"].append({k: d.get(k) for k in ("id", "kind", "name", "lon", "lat", "status", "stable_cells",
                                                         "n_cells", "farmland_share", "height_median_m",
                                                         "relief_p90_p10_m", "fail_reasons")})
        srec["gnss"] = gnss_windows(key, gman) if key not in STOPPED else "not fetched (site stopped)"
        srec["disc_proposals"] = {k.split("/")[1]: [{kk: c.get(kk) for kk in ("lon", "lat", "status", "stable_cells",
                                                                            "farmland_share", "height_median_m",
                                                                            "relief_p90_p10_m", "place")}
                                                     for c in v["candidates"][:4]]
                                  for k, v in props.items() if k.split("/")[0] == key} or None
        for trk in site["tracks"]:
            dates = scene_dates(key, trk)
            per = Counter(d[:4] for d in dates)
            years = [str(y) for y in range(2017, TODAY.year + 1)]
            per_year = {y: per.get(y, 0) for y in years}
            full = [y for y in years if int(y) < TODAY.year]
            ch = chains.get(key, {}).get(trk, {})
            fr = next((f for f in ch.get("frames", []) if f["frame"] == ch.get("frame_used")), None)
            st = stacks.get((key, trk))
            tj = [j for j in jobs if j["site"] == key and j["track"] == trk]
            trec = {
                "scenes_per_year": per_year,
                "gap_years": [y for y in full if per_year[y] < config.GAP_YEAR_SCENES],
                "thin_years": [y for y in full if config.GAP_YEAR_SCENES <= per_year[y] < config.THIN_YEAR_SCENES],
                "gap_years_in_config": list(site.get("gap_years", {}).get(trk, ())),
                "thin_years_in_config": list(site.get("thin_years", {}).get(trk, ())),
                "chain": ch.get("chain"), "chain_expected_in_config": site["chain"].get(trk),
                "chain_reasons": ch.get("reasons"),
                "licsar_frames": [{k: f.get(k) for k in ("frame", "covers_bbox", "last_interferogram",
                                                         "gacos_share_stack_epochs", "n_pairs_history_ge12d",
                                                         "stack_epochs")} for f in ch.get("frames", [])],
                "licsar_last_date": (fr or {}).get("last_interferogram") or max(
                    [f.get("last_interferogram") or "" for f in ch.get("frames", [])] or [""]) or None,
                "gacos_share": (fr or {}).get("gacos_share_stack_epochs") if ch.get("chain") == "licsar"
                               else gshare.get(f"{key}/{trk}", {}).get("share"),
                "gacos_share_basis": ("LiCSAR frame, dates of the 2017-2025 stack" if ch.get("chain") == "licsar" else
                                      "HyP3 stack's 2017-2025 dates with a LiCSAR GACOS map from a frame covering the site"),
                "hyp3": None if not st else {"kind": st["kind"], "bursts": st["n_bursts"],
                                             "credits_per_pair": st["credits_per_pair"], "pairs_planned": st["n_pairs"],
                                             "credits_planned": st["credits"], "pairs_submitted": len(tj),
                                             "credits_used": sum(j["credits"] for j in tj),
                                             "dates_missing_a_burst": len(st["dates_partial"]),
                                             "job_states": states.get(f"sinking-{key.replace('_', '-')}-{trk}")},
                "velocity_field": velo.get(f"{key}/{trk}"),
            }
            srec["tracks"][trk] = trec
            print(key, trk, trec["chain"], per_year, "gap", trec["gap_years"], "thin", trec["thin_years"], flush=True)
        out["sites"][key] = srec
        write_json(D / "coverage.json", out)
    write_json(D / "coverage.json", out)


if __name__ == "__main__":
    main()
