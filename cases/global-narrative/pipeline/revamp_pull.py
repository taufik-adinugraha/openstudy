"""VM step 3, the GKG pull (spec "Operations: data, once", On the VM 3; "The day sample"; "What the pull keeps").

    python3 -I pipeline/revamp_pull.py            (resumable at the file and at the day; logs ~/logs/narrative/pull.log)

Days, month by month in calendar order:
- the regular sample at the rate k the timing run fixed: the month's days in key order (draw gkg-day); a day is
  complete when at least 92 of the 96 files of each feed are listed, downloaded and match their MD5, and it is not an
  outage day of the event record (I-2). A day that cannot be complete (too few files listed, or an outage day) is
  replaced without a download; a downloaded day that is incomplete is replaced by the next day in its month's order.
  A month whose first 7 ordered days are all incomplete is missing and listed;
- the 30 peak days of Q2-a and the five milestone windows with their 7 baseline days each, pulled whole, never
  replaced. A day in more than one set is pulled once.
Each file: downloaded (at most four at once), checked against the MD5, filtered, staged; a failed file is tried twice
more after a pause, then recorded as missing. When a month's days are all pulled, each day is written in calendar
order: within the day the first record of a URL (by record id) counts, and a URL already counted on an earlier pulled
day is not counted again; then the day's article table, country counts and totals are written and its staging tables
deleted (raw files never touch the disk).

Stops: free disk under 3 GB pauses the pull until space returns; the rate never changes mid-run (k comes from
timing.json only); past 40 hours of pulling, in all sessions together, the pull stops and lists the days not pulled
(data/revamp/gkg/unpulled_days.json) for an amendment (exit 3).
"""
from __future__ import annotations

import json
import shutil
import sys
import time
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_gkg as g  # noqa: E402
import revamp_outlets as ro  # noqa: E402

STATE = g.GKG_DIR / "pull_state.json"
DAYS = g.GKG_DIR / "days"
URLS = g.GKG_DIR / "urls"                       # month_<YYYY-MM>.npy: sorted URL hashes of a written month
TABLES = ("articles", "counts", "totals")
MIN_FILES, MAX_HOURS, MIN_FREE_GB, WORKERS = 92, 40.0, 3.0, 4
FIRST_N_FOR_MISSING = 7


class Stop(Exception):
    pass


# ── the plan ────────────────────────────────────────────────────────────────────────────────────────────────────
def listed(ml) -> dict[tuple[str, str], int]:
    """(day, feed) -> how many of the 96 stamped GKG files the master list names."""
    s = ml[(ml["kind"] == "gkg") & ml["ts"].str[8:].isin(g.STAMPS)]
    return s.groupby(["day", "feed"]).size().to_dict()


def fixed_days(pull: dict) -> dict[str, list[str]]:
    """day -> roles, for the peak days and the milestone windows and baselines."""
    roles = defaultdict(list)
    for d in pull["peak_days"]:
        roles[d].append("peak")
    for name, ds in pull["milestones"].items():
        for d in ds:
            roles[d].append(name)
    return roles


def files_ok(day: str) -> dict[str, int]:
    recs = g.records(day)
    out = {"en": 0, "tr": 0}
    for (feed, ts), r in recs.items():
        if r["status"] == "ok" and ts[8:] in g.STAMPS:
            out[feed] += 1
    return out


# ── writing a day ───────────────────────────────────────────────────────────────────────────────────────────────
def is_member(h, arr):
    import numpy as np
    if len(arr) == 0:
        return np.zeros(len(h), dtype=bool)
    idx = np.searchsorted(arr, h)
    idx[idx == len(arr)] = len(arr) - 1
    return arr[idx] == h


def earlier_urls(month: str):
    """Sorted URL-hash arrays of every month already written (memory-mapped)."""
    import numpy as np
    for p in sorted(URLS.glob("month_*.npy")):
        if p.stem[6:] < month:
            yield np.load(p, mmap_mode="r")


def write_day(day: str, roles: list[str], month_seen: list, info: dict) -> None:
    """Dedup, the day's tables and its record; month_seen holds the URL hashes of the month's earlier days."""
    import numpy as np
    import pandas as pd
    import pyarrow.parquet as pq
    folder = g.STAGE / day
    parts = []
    for p in sorted(folder.glob("*.parquet")):
        t = pq.read_table(p).to_pandas()
        t.insert(0, "feed", p.name.split("-", 1)[0])
        parts.append(t)
    df = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["feed", *g.ALL_COLS, *g.KEPT_COLS])
    n_raw = len(df)
    df = df.sort_values(["rid_ts", "rid_t", "rid_n"], kind="stable")
    df = df.drop_duplicates("url_hash", keep="first")
    n_within = n_raw - len(df)
    h = df["url_hash"].to_numpy(dtype="int64")
    seen = np.zeros(len(h), dtype=bool)
    for arr in earlier_urls(day[:7]):
        seen |= is_member(h, arr)
    for arr in month_seen:
        seen |= is_member(h, arr)
    df = df[~seen]
    n_cross = int(seen.sum())
    day_d = date.fromisoformat(day)
    df.insert(0, "day", day_d)
    # totals: articles, and the tone of those with a word count above 0
    tone_ok = df["tone"].notna() & (df["wc"].fillna(0) > 0)
    tot = df.assign(n_tone=tone_ok.astype("int64"), tone_sum=df["tone"].where(tone_ok, 0.0)).groupby(
        ["day", "host", "feed", "lang"], as_index=False, dropna=False).agg(
        articles=("url_hash", "size"), n_tone=("n_tone", "sum"), tone_sum=("tone_sum", "sum"))
    # country counts under R1 and R3
    base = df[["day", "host", "feed", "lang"]]
    c1 = base.join(df["r1"]).explode("r1").dropna(subset=["r1"]).groupby(
        ["day", "host", "feed", "lang", "r1"], dropna=False).size().rename("r1_articles")
    c3 = base.join(df["r3"]).explode("r3").dropna(subset=["r3"]).groupby(
        ["day", "host", "feed", "lang", "r3"], dropna=False).size().rename("r3_articles")
    c1.index = c1.index.set_names("country", level=4)
    c3.index = c3.index.set_names("country", level=4)
    cnt = pd.concat([c1, c3], axis=1).fillna(0).astype("int64").reset_index()
    arts = df[df["kept"]].drop(columns=["kept"])
    for name, t in (("articles", arts), ("counts", cnt), ("totals", tot)):
        out = g.GKG_DIR / name / f"{day}.parquet"
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_suffix(".tmp")
        t.to_parquet(tmp, index=False)
        tmp.replace(out)
    np.save(URLS / f"day_{day}.npy", np.sort(df["url_hash"].to_numpy(dtype="int64")))
    month_seen.append(np.load(URLS / f"day_{day}.npy"))
    rec = {"day": day, "roles": roles, **info, "records_staged": n_raw, "within_day_duplicates": n_within,
           "earlier_day_duplicates": n_cross, "articles": len(df), "written_utc": rc.utc_now()}
    rc.write_json(DAYS / f"{day}.json", rec)
    if folder.exists():
        shutil.rmtree(folder)


def close_month(month: str) -> None:
    """Merge the month's day arrays into one sorted run, used by every later month."""
    import numpy as np
    parts = sorted(URLS.glob(f"day_{month}-*.npy"))
    arr = np.sort(np.concatenate([np.load(p) for p in parts])) if parts else np.zeros(0, dtype="int64")
    np.save(URLS / f"month_{month}.npy", arr)
    for p in parts:
        p.unlink()


# ── the run ─────────────────────────────────────────────────────────────────────────────────────────────────────
def main() -> int:
    import pandas as pd
    rc.setup_log("pull")
    rc.log("step 3, the GKG pull")
    if not rc.not_before_run_start():
        return rc.NOT_YET
    ro.check_inputs()
    timing = rc.read_json(rc.OUT / "timing.json") or {}
    k = timing.get("k")
    if k not in (1, 2, 3):
        raise SystemExit("timing.json sets no rate k: run step 1 first (or it stopped for an amendment)")
    pull = rc.read_json(rc.OUT / "pull_list.json")
    if not pull or len(pull.get("peak_days", [])) == 0:
        raise SystemExit("pull_list.json has no peak days: run step 2 first")
    tot = pd.read_parquet(rc.OUT / "events" / "daily_totals.parquet")
    outage = {d.isoformat() if hasattr(d, "isoformat") else str(d)[:10]: bool(o)
              for d, o in zip(tot["day"], tot["outage"])}
    plan_id = json.dumps({"k": k, "peaks": pull["peak_days"], "milestones": pull["milestones"]}, sort_keys=True)
    state = rc.read_json(STATE) or {"k": k, "plan": plan_id, "sessions": [], "months_done": [], "months": {},
                                    "started_utc": rc.utc_now()}
    if state["k"] != k or state["plan"] != plan_id:
        raise SystemExit("the rate or the plan differs from the one this pull started with; the rate never changes "
                         "mid-run (decision 3)")
    for d in (DAYS, URLS):
        d.mkdir(parents=True, exist_ok=True)
    used = sum(s.get("seconds", 0.0) for s in state["sessions"])      # every earlier session, crashed ones too
    session = {"start_utc": rc.utc_now(), "seconds": 0.0}
    state["sessions"].append(session)
    t_session = time.time()
    left = MAX_HOURS * 3600 - used
    deadline = t_session + left

    def save_state():
        session["seconds"] = time.time() - t_session
        state["pulled_seconds"] = used + session["seconds"]
        rc.write_json(STATE, state)

    with rc.heavy_lock():
        ml = g.master_lists()
        n_listed = listed(ml)
        roles_fixed = fixed_days(pull)
        try:
            if left <= 0:
                raise Stop()
            for (y, m) in rc.MONTHS:
                month = f"{y:04d}-{m:02d}"
                if month in state["months_done"]:
                    continue
                mrec = state["months"].setdefault(month, {"regular": [], "incomplete": [], "missing": False,
                                                          "short": False})
                order = g.month_order(y, m)
                fixed = sorted(d for d in roles_fixed if d.startswith(month))

                def can_be_complete(d: str) -> str | None:
                    if outage.get(d, False):
                        return "an outage day of the event record"
                    if min(n_listed.get((d, "en"), 0), n_listed.get((d, "tr"), 0)) < MIN_FILES:
                        return "fewer than 92 files listed in a feed"
                    return None

                def is_complete(d: str) -> bool:
                    ok = files_ok(d)
                    return min(ok["en"], ok["tr"]) >= MIN_FILES and not outage.get(d, False)

                # the fixed days first, with the first k candidates of the regular sample
                complete = [d for d in mrec["regular"]]
                tried = {d for d in mrec["regular"]} | {x["day"] for x in mrec["incomplete"]}
                i = 0
                pull_now = list(fixed)
                while True:
                    batch = []
                    while len(complete) + len(batch) < k and i < len(order):
                        d = order[i]
                        if not complete and i >= FIRST_N_FOR_MISSING:
                            break
                        i += 1
                        if d in tried:
                            continue
                        why = can_be_complete(d)
                        if why:
                            mrec["incomplete"].append({"day": d, "rank": order.index(d) + 1, "why": why})
                            tried.add(d)
                            continue
                        batch.append(d)
                    jobs = [j for d in sorted(set(batch + pull_now)) for j in g.jobs_for(ml, d)]
                    pull_now = []
                    if jobs:
                        res = g.pull_files(jobs, workers=WORKERS, pause_below_gb=MIN_FREE_GB, deadline=deadline)
                        save_state()
                        if res["stopped"]:
                            raise Stop()
                    for d in batch:
                        tried.add(d)
                        if is_complete(d):
                            complete.append(d)
                        else:
                            ok = files_ok(d)
                            mrec["incomplete"].append({"day": d, "rank": order.index(d) + 1,
                                                       "why": f"files ok: en {ok['en']}, tr {ok['tr']}"})
                    mrec["regular"] = sorted(complete, key=order.index)
                    save_state()
                    if len(complete) >= k or i >= len(order):
                        break
                    if not complete and i >= FIRST_N_FOR_MISSING and not batch:
                        break
                if not complete:
                    mrec["missing"] = True
                elif len(complete) < k:
                    mrec["short"] = True
                # write the month's pulled days in calendar order
                pulled = sorted(set(mrec["regular"]) | set(fixed) |
                                {x["day"] for x in mrec["incomplete"] if x["why"].startswith("files ok")})
                month_seen: list = []
                for d in pulled:
                    if g.day_finished(d):
                        import numpy as np
                        p = URLS / f"day_{d}.npy"
                        if p.exists():
                            month_seen.append(np.load(p))
                        continue
                    ok = files_ok(d)
                    roles = ([f"regular rank {order.index(d) + 1}"] if d in mrec["regular"] else []) + \
                        roles_fixed.get(d, []) + (["incomplete regular day"] if d not in mrec["regular"]
                                                  and d not in roles_fixed else [])
                    info = {"files_listed": {f: n_listed.get((d, f), 0) for f in ("en", "tr")}, "files_ok": ok,
                            "complete": min(ok["en"], ok["tr"]) >= MIN_FILES and not outage.get(d, False),
                            "outage": outage.get(d, False)}
                    write_day(d, roles, month_seen, info)
                close_month(month)
                # the file record lists every file of a day that could never be complete, as listed, not pulled
                for x in mrec["incomplete"]:
                    d = x["day"]
                    if x["why"].startswith("files ok") or d in roles_fixed:
                        continue
                    have = g.records(d)
                    for j in g.jobs_for(ml, d):
                        if (j["feed"], j["ts"]) not in have:
                            g.append_record({**{k2: j[k2] for k2 in ("day", "feed", "ts", "url", "size", "md5")},
                                             "status": "not pulled", "reason": x["why"], "attempts": 0,
                                             "bytes": 0})
                for left_over in sorted(g.STAGE.glob(f"{month}-*")):   # staged files of days never written
                    rc.log(f"  removing the staging of {left_over.name}, a day not in the sample")
                    shutil.rmtree(left_over)
                state["months_done"].append(month)
                save_state()
                rc.log(f"  {month}: regular {len(mrec['regular'])}/{k}, incomplete {len(mrec['incomplete'])}, "
                       f"fixed days {len(fixed)}; {state['pulled_seconds'] / 3600:.2f} h of pulling")
        except Stop:
            save_state()
            done = set(state["months_done"])
            unpulled = {"stopped_utc": rc.utc_now(), "hours": state["pulled_seconds"] / 3600,
                        "months_not_finished": [f"{y:04d}-{m:02d}" for (y, m) in rc.MONTHS
                                                if f"{y:04d}-{m:02d}" not in done],
                        "fixed_days_not_written": sorted(d for d in roles_fixed if not g.day_finished(d)),
                        "rule": "spec: if the pull passes 40 hours, it stops, and the days not pulled are listed in "
                                "an amendment before any check is scored"}
            rc.write_json(g.GKG_DIR / "unpulled_days.json", unpulled)
            rc.log(f"STOP: the pull passed {MAX_HOURS:.0f} hours; days not pulled listed in gkg/unpulled_days.json")
            return rc.STOP
    save_state()
    by_year = defaultdict(lambda: {"replaced": 0, "missing_months": [], "short_months": []})
    for month, mrec in state["months"].items():
        y = month[:4]
        by_year[y]["replaced"] += len(mrec["incomplete"])
        if mrec["missing"]:
            by_year[y]["missing_months"].append(month)
        if mrec["short"]:
            by_year[y]["short_months"].append(month)
    fixed_incomplete = sorted(d for d in roles_fixed if not (rc.read_json(DAYS / f"{d}.json") or {}).get("complete"))
    state.update(finished_utc=rc.utc_now(), by_year=by_year, fixed_days_incomplete=fixed_incomplete,
                 code_md5=rc.code_hashes(), inputs=ro.input_fingerprints())
    rc.write_json(STATE, state)
    if len(state["months_done"]) == len(rc.MONTHS):        # the URL hashes only served the de-duplication
        shutil.rmtree(URLS)
        rc.log("  the URL-hash runs are deleted (the pull is complete)")
    rc.log(f"  pull finished: {len(state['months_done'])} months, {state['pulled_seconds'] / 3600:.1f} h of pulling, "
           f"{sum(v['replaced'] for v in by_year.values())} regular days replaced, "
           f"{sum(len(v['missing_months']) for v in by_year.values())} months missing")
    return rc.OK


if __name__ == "__main__":
    rc.main_guard(main)
