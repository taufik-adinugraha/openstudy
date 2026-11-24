"""Submit HyP3 INSAR_ISCE_MULTI_BURST jobs from data/hyp3_plan_v2.json under decision B4 (strict priority,
split by secondary date, never above the credits HyP3 reports). Dry run by default.

    python hyp3_submit.py            # print the schedule this month's credits allow
    python hyp3_submit.py --submit   # submit it; records every job in data/hyp3_jobs.jsonl
    python hyp3_submit.py --plan ../data/hyp3_plan_semarang_history.json
                                     # the same from another plan file (draft decision B7's); a pair already in
                                     # data/hyp3_jobs.jsonl is never ordered again. A plan whose decision is still in
                                     # decisions.DRAFTS is a dry run only: --submit refuses it.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import config
import decisions
from common import load_env, utcnow, write_json

PLAN = config.DATA / "hyp3_plan_v2.json"   # decision B4b: valid burst groups
JOBS = config.DATA / "hyp3_jobs.jsonl"
BATCH = 50


def submitted() -> set:
    if not JOBS.exists():
        return set()
    return {(j["site"], j["track"], j["ref_date"], j["sec_date"]) for j in map(json.loads, JOBS.read_text().splitlines())}


def schedule(plan: dict, credits: int, done: set) -> tuple[list, dict]:
    todo, per_stack, left = [], {}, credits
    for st in plan["stacks"]:
        cpp = st["credits_per_pair"]
        pairs = sorted((p for p in st["pairs"] if (st["site"], st["track"], p["ref_date"], p["sec_date"]) not in done),
                       key=lambda p: (p["sec_date"], p["ref_date"]))
        n = min(len(pairs), left // cpp) if cpp else 0
        per_stack[f"{st['site']}/{st['track']}"] = {"kind": st["kind"], "pairs_total": st["n_pairs"],
                                                   "already_submitted": st["n_pairs"] - len(pairs),
                                                   "submit_now": n, "credits_now": n * (cpp or 0),
                                                   "left_after": len(pairs) - n,
                                                   "credits_left_after": (len(pairs) - n) * (cpp or 0)}
        todo += [(st, p) for p in pairs[:n]]
        left -= n * (cpp or 0)
    return todo, per_stack


def retry(hyp3, do_submit: bool, only: list | None = None, limit: int | None = None, plan_path: Path = PLAN) -> None:
    """Resubmit, unchanged, every recorded pair none of whose jobs succeeded or is still queued or running; with
    `only` (site/track,...) just those stacks, and with `limit` at most that many pairs (a first test)."""
    recs = [json.loads(ln) for ln in JOBS.read_text().splitlines()]
    if only:
        recs = [r for r in recs if f"{r['site']}/{r['track']}" in only]
    by_pair: dict = {}
    for r in recs:
        by_pair.setdefault((r["site"], r["track"], r["ref_date"], r["sec_date"]), []).append(r)
    status = {}
    for nm in sorted({r["name"] for r in recs}):
        for j in hyp3.find_jobs(name=nm):
            status[j.job_id] = (j, j.status_code)
    plan = json.loads(plan_path.read_text())
    pairs = {(st["site"], st["track"], p["ref_date"], p["sec_date"]): (st, p) for st in plan["stacks"] for p in st["pairs"]}
    failed = [k for k, rs in by_pair.items() if all(status.get(r["job_id"], (None, "?"))[1] == "FAILED" for r in rs)]
    todo = [k for k in failed if k in pairs and len(by_pair[k]) < 2]      # B4a: one more order only
    if limit is not None:
        todo = todo[:limit]
    gone = [k for k in failed if k not in pairs]
    if gone:
        print(f"{len(gone)} failed pairs are not in the current plan (a date lacks a burst of the valid group): "
              f"listed, not ordered: {gone[:10]}")
    credits = int(hyp3.check_credits())
    need = sum(pairs[k][0]["credits_per_pair"] for k in todo)
    print(f"failed pairs {len(todo)} need {need} credits; {credits} available")
    if not do_submit:
        return
    with open(JOBS, "a") as log:
        for k in todo:
            st, p = pairs[k]
            if st["credits_per_pair"] > int(hyp3.check_credits()):
                print("stop: credits exhausted")
                break
            job = hyp3.prepare_insar_isce_multi_burst_job(reference=p["reference"], secondary=p["secondary"],
                                                          name=f"sinking-{st['site'].replace('_', '-')}-{st['track']}",
                                                          apply_water_mask=False, looks="20x4")
            b = hyp3.submit_prepared_jobs([job])
            log.write(json.dumps({"job_id": b.jobs[0].job_id, "name": b.jobs[0].name, "site": st["site"],
                                  "track": st["track"], "ref_date": p["ref_date"], "sec_date": p["sec_date"],
                                  "credits": st["credits_per_pair"], "submitted": utcnow(), "retry_of_failed": True}) + "\n")
            log.flush()
    print(f"credits after: {hyp3.check_credits()}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--submit", action="store_true")
    ap.add_argument("--limit", type=int, default=None, help="submit at most this many jobs (a first test)")
    ap.add_argument("--stacks", default=None,
                    help="only these stacks, in this order, as site/track,...; B4's plan order otherwise "
                         "(2026-10-28: the owner chose the Java coast stacks ahead of the plan's order)")
    ap.add_argument("--retry-failed", action="store_true",
                    help="resubmit pairs whose every job failed (e.g. ASF burst service errors), within credits")
    ap.add_argument("--plan", default=None,
                    help="plan file to order from instead of data/hyp3_plan_v2.json (2026-11-24: draft decision B7's "
                         "data/hyp3_plan_semarang_history.json)")
    a = ap.parse_args()
    plan_path = Path(a.plan).resolve() if a.plan else PLAN
    plan = json.loads(plan_path.read_text())
    drafts = {d["id"] for d in getattr(decisions, "DRAFTS", [])}
    if a.submit and plan.get("decision") in drafts:
        raise SystemExit(f"{plan_path.name} orders under decision {plan['decision']}, still a draft awaiting the owner's "
                         f"approval (decisions.DRAFTS): dry run only, nothing submitted")
    tag = "" if plan_path == PLAN else f"_{plan_path.stem}"
    load_env()
    from hyp3_sdk import HyP3
    hyp3 = HyP3(token=os.environ["EARTHDATA_TOKEN"])
    if a.retry_failed:
        retry(hyp3, a.submit, a.stacks.split(",") if a.stacks else None, a.limit, plan_path)
        return
    credits = int(hyp3.check_credits())
    if a.stacks:
        by = {f"{st['site']}/{st['track']}": st for st in plan["stacks"]}
        want = a.stacks.split(",")
        missing = [w for w in want if w not in by]
        if missing:
            raise SystemExit(f"not in the plan: {missing}")
        plan["stacks"] = [by[w] for w in want]
    done = submitted()
    todo, per = schedule(plan, credits, done)
    summary = {"written": utcnow(), "plan": plan_path.name, "credits_before": credits, "jobs_now": len(todo),
               "credits_now": sum(st["credits_per_pair"] for st, _ in todo), "per_stack": per,
               "jobs_after": sum(v["left_after"] for v in per.values()),
               "credits_after": sum(v["credits_left_after"] for v in per.values())}
    for k, v in per.items():
        print(f"{k:24s} {v['kind']:16s} pairs {v['pairs_total']:5d} done {v['already_submitted']:5d} "
              f"now {v['submit_now']:5d} ({v['credits_now']:5d} cr)  after: {v['left_after']:5d} pairs, "
              f"{v['credits_left_after']:5d} cr")
    print(f"credits {credits}; this run {summary['jobs_now']} jobs, {summary['credits_now']} credits; left for a later "
          f"month {summary['jobs_after']} jobs, {summary['credits_after']} credits")
    write_json(config.DATA / (f"hyp3_submit_last{tag}.json" if a.submit else f"hyp3_submit_dryrun{tag}.json"), summary)
    if not a.submit:
        return
    if a.limit is not None:
        todo = todo[:a.limit]
    with open(JOBS, "a") as log:
        for i in range(0, len(todo), BATCH):
            chunk = todo[i:i + BATCH]
            need = sum(st["credits_per_pair"] for st, _ in chunk)
            have = int(hyp3.check_credits())
            if need > have:
                print(f"stop: batch needs {need}, {have} credits left")
                break
            prepared = [hyp3.prepare_insar_isce_multi_burst_job(reference=p["reference"], secondary=p["secondary"],
                                                                 name=f"sinking-{st['site'].replace('_', '-')}-{st['track']}",
                                                                 apply_water_mask=False, looks="20x4")
                        for st, p in chunk]
            batch = hyp3.submit_prepared_jobs(prepared)
            for job, (st, p) in zip(batch.jobs, chunk):
                log.write(json.dumps({"job_id": job.job_id, "name": job.name, "site": st["site"], "track": st["track"],
                                      "ref_date": p["ref_date"], "sec_date": p["sec_date"],
                                      "credits": st["credits_per_pair"], "submitted": utcnow()}) + "\n")
            log.flush()
            print(f"   submitted {i + len(chunk)}/{len(todo)}", flush=True)
    print(f"credits after: {hyp3.check_credits()}")


if __name__ == "__main__":
    main()
