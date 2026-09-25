"""The daily live job: Java's 2026/27 rains, called early, logged once, scored later (G-R10).

Run once a day from cron on the research VM. Each run:
  1. reads every 5-day CHIRPS v3 field over the Java box from 1 August 2026 to today: the FINAL
     field where CHC has published it, else the PRELIMINARY one, else nothing (finals are re-read
     every run because CHC revises them);
  2. averages them per regency exactly as series.py does (paddy weights, area fallback), builds
     BMKG's dasarian and applies BMKG's rule with onset.bmkg, as phase A did for the season;
  3. appends to data/live/first_calls.csv every regency whose onset is called for the FIRST time
     on rain that includes preliminary fields (status onset_provisional), with the call time; a
     regency already in the log is never touched again (decision D16 in checks.py);
  4. writes data/live/java_now.json (the season's state, for the dashboard) and the fields it read
     (data/live/java_pentads_<year>.npz), and commits the log to the branch live/riceasean of the
     repository on the research server with git plumbing (the checked-out branch is not touched).
     The commits carry git's timestamps; they live on the research server, not on a public host.
     So that a reader can check the log later, each run records the branch's latest commit hash and
     the CSV's SHA-256 in java_now.json, and every published page carries both values as they were
     at publishing time.
score() compares each call with the onset on final fields only; checks.py (G-R10) uses it.

    uv run python pipeline/live.py            # the daily run
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import tempfile
import time

import numpy as np
import pandas as pd
import requests

from chirps_pentad import read_pentad
from config import CHIRPS_PENTAD, CHIRPS_PENTAD_PRELIM, DATA, GDAL, REGIONS, REPO, ROOT, UA

OUT = DATA / "live"
LOG = OUT / "first_calls.csv"
SEASON = 2026                                   # Java 2026/27: the search starts 1 August 2026
BRANCH = "refs/heads/live/riceasean"
COLUMNS = ["unit_id", "regency", "province", "called_onset", "called_at", "final_through", "prelim_through",
           "prelim_pentads_used", "at_first_run", "job_sha"]


def pentad_end(y: int, m: int, p: int) -> dt.date:
    """CHIRPS pentads: days 1-5, 6-10, 11-15, 16-20, 21-25, 26 to the month's end."""
    if p < 6:
        return dt.date(y, m, 5 * p)
    return dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)


def pentads_to_now(today: dt.date) -> list[tuple[int, int, int]]:
    out, y, m = [], SEASON, 8
    while dt.date(y, m, 1) <= today:
        for p in range(1, 7):
            if pentad_end(y, m, p) < today:
                out.append((y, m, p))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def prelim_listing() -> set:
    html = requests.get(CHIRPS_PENTAD_PRELIM, headers=UA, timeout=120).text
    return {(int(y), int(m), int(p)) for y, m, p in re.findall(r"chirps-v3\.0\.(\d{4})\.(\d{2})\.(\d)\.tif", html)}


def fetch(today: dt.date) -> tuple[dict, dict]:
    """{year: (cube 72 x rows x cols, source per pentad)} and a fetch record."""
    os.environ.update(GDAL)
    box = {"java": REGIONS["java"]["box"]}
    listing = prelim_listing()
    cubes, src, meta0 = {}, {}, None
    rec = {"final": [], "prelim": [], "missing": []}
    for y, m, p in pentads_to_now(today):
        g, meta, err = read_pentad(CHIRPS_PENTAD.format(y=y, m=m, p=p), box)
        kind = "final"
        if err and (y, m, p) in listing:
            g, meta, err = read_pentad(f"{CHIRPS_PENTAD_PRELIM}chirps-v3.0.{y}.{m:02d}.{p}.tif", box)
            kind = "prelim"
        tag = f"{y}.{m:02d}.{p}"
        if err:
            rec["missing"].append(tag)
            continue
        meta0 = meta0 or meta["java"]
        if y not in cubes:
            cubes[y] = np.full((72, meta0["rows"], meta0["cols"]), np.nan, "float32")
            src[y] = np.array([""] * 72, dtype=object)
        if g["java"].shape != cubes[y].shape[1:]:
            raise SystemExit(f"{tag}: grid {g['java'].shape} differs from {cubes[y].shape[1:]}")
        cubes[y][(m - 1) * 6 + (p - 1)] = g["java"]
        src[y][(m - 1) * 6 + (p - 1)] = kind
        rec[kind].append(tag)
    rec["grid"] = meta0
    return {y: (cubes[y], src[y]) for y in cubes}, rec


def check_grid(meta: dict) -> None:
    """The live grid must be el-nino-rice's (the one the weights were built on)."""
    log = json.loads((REPO / "cases" / "el-nino-rice" / "data" / "chirps_pentad" / "log.json").read_text())
    ref = next(v["meta"] for v in log.values() if isinstance(v, dict) and v.get("meta"))
    for k in ("rows", "cols"):
        if int(ref[k]) != int(meta[k]):
            raise SystemExit(f"live grid {meta} is not el-nino-rice's {ref}")


def regency_das(cubes: dict, final_only: bool = False) -> pd.DataFrame:
    from series import dasarian, reduce, weights

    ids, rows, cols, w1, w2 = weights("java")
    parts = []
    for y, (cube, src) in sorted(cubes.items()):
        c = cube.copy()
        if final_only:
            c[src != "final"] = np.nan
        a, b = reduce(c, rows, cols, w1, w2)
        n, u = a.shape
        idx = pd.DataFrame({"year": y, "month": np.arange(72) // 6 + 1, "pentad": np.arange(72) % 6 + 1,
                            "source": np.where(src == "final", "final", "prelim")})
        d = idx.loc[idx.index.repeat(u)].reset_index(drop=True)
        d["unit_id"] = np.tile(ids, n)
        d["mm"], d["mm_area"], d["region"] = a.ravel(), b.ravel(), "java"
        parts.append(d.dropna(subset=["mm"]))
    return dasarian(pd.concat(parts, ignore_index=True))


def onsets(das: pd.DataFrame) -> pd.DataFrame:
    from onset import bmkg

    return bmkg("java", das, [SEASON])


def read_calls() -> pd.DataFrame:
    if not LOG.exists():
        return pd.DataFrame(columns=COLUMNS)
    return pd.read_csv(LOG, dtype=str)


def job_sha() -> str:
    return hashlib.sha256((ROOT / "pipeline" / "live.py").read_bytes()).hexdigest()[:12]


def last_day(src: dict, kind: str) -> str | None:
    last = None
    for y, s in src.items():
        for i, k in enumerate(s):
            if k == kind:
                d = pentad_end(y, i // 6 + 1, i % 6 + 1)
                last = max(last, d) if last else d
    return str(last) if last else None


def commit_log(message: str) -> str | None:
    """Commit data/live/first_calls.csv to BRANCH without touching the working tree or index."""
    if not (REPO / ".git").exists():
        return None                                 # not a checkout (a test copy): nothing to commit to
    rel = str(LOG.relative_to(REPO))
    git = ["git", "-C", str(REPO)]

    def run(args, env=None, inp=None):
        return subprocess.run(git + args, capture_output=True, text=True, check=True, env=env, input=inp).stdout.strip()

    blob = run(["hash-object", "-w", str(LOG)])
    try:
        parent = run(["rev-parse", "--verify", "-q", BRANCH])
    except subprocess.CalledProcessError:
        parent = None
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(tmp, "index"))
        if parent:
            run(["read-tree", parent], env=env)
        run(["update-index", "--add", "--cacheinfo", f"100644,{blob},{rel}"], env=env)
        tree = run(["write-tree"], env=env)
    if parent and run(["rev-parse", f"{parent}^{{tree}}"]) == tree:
        return None
    env = dict(os.environ, GIT_AUTHOR_NAME="rice-asean live job", GIT_AUTHOR_EMAIL="live@openstudy.id",
               GIT_COMMITTER_NAME="rice-asean live job", GIT_COMMITTER_EMAIL="live@openstudy.id")
    commit = run(["commit-tree", tree] + (["-p", parent] if parent else []) + ["-m", message], env=env)
    run(["update-ref", BRANCH, commit] + ([parent] if parent else []))
    return commit


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    today = dt.datetime.now(dt.timezone.utc).date()
    cubes, rec = fetch(today)
    check_grid(rec["grid"])
    src = {y: s for y, (_, s) in cubes.items()}
    np.savez_compressed(OUT / f"java_pentads_{SEASON}.npz", **{f"rain_{y}": c for y, (c, _) in cubes.items()},
                        **{f"source_{y}": s.astype(str) for y, s in src.items()})
    das = regency_das(cubes)
    on = onsets(das)
    summ = pd.read_parquet(DATA / "unit_summary.parquet").set_index("unit_id")
    calls = read_calls()
    first_run = not LOG.exists()
    known = set(calls["unit_id"]) if len(calls) else set()
    final_through, prelim_through = last_day(src, "final"), last_day(src, "prelim")
    new = []
    for r in on.itertuples():
        if r.status == "onset_provisional" and r.unit_id not in known:
            new.append({"unit_id": r.unit_id, "regency": summ.loc[r.unit_id, "name"],
                        "province": summ.loc[r.unit_id, "province"], "called_onset": str(r.onset_date),
                        "called_at": now, "final_through": final_through, "prelim_through": prelim_through,
                        "prelim_pentads_used": len(rec["prelim"]), "at_first_run": first_run, "job_sha": job_sha()})
    if new or first_run:
        pd.concat([calls, pd.DataFrame(new, columns=COLUMNS)], ignore_index=True)[COLUMNS].to_csv(LOG, index=False)
    status = on["status"].value_counts().to_dict()
    state = {"run": now, "season": f"{SEASON}/{str(SEASON + 1)[2:]}", "final_through": final_through,
             "prelim_through": prelim_through, "pentads": {k: len(v) for k, v in rec.items() if isinstance(v, list)},
             "prelim_pentads": rec["prelim"], "status": status, "regencies": int(len(on)),
             "calls_logged": int(len(calls) + len(new)), "new_calls": len(new),
             "units": [{"unit_id": r.unit_id, "status": r.status,
                        "onset": str(getattr(r, "onset_date", None)) if isinstance(getattr(r, "onset_date", None), dt.date)
                        else None} for r in on.itertuples()],
             "rule": "BMKG: a dasarian with >= 50 mm and the next two >= 50 mm; paddy-weighted regency means",
             "job_sha": job_sha()}
    (OUT / "java_now.json").write_text(json.dumps(state, indent=1, default=str))
    with open(OUT / "runs.jsonl", "a") as f:
        f.write(json.dumps({k: state[k] for k in ("run", "final_through", "prelim_through", "status",
                                                   "calls_logged", "new_calls", "job_sha")}, default=str) + "\n")
    c = commit_log(f"rice-asean live: {len(new)} new first calls ({now}; final to {final_through}, "
                   f"preliminary to {prelim_through})")
    state["log_commit"] = branch_head()
    state["log_sha256"] = hashlib.sha256(LOG.read_bytes()).hexdigest() if LOG.exists() else None
    (OUT / "java_now.json").write_text(json.dumps(state, indent=1, default=str))
    print(f"  {now}: {status}; {len(new)} new calls; log commit {c or 'unchanged'}")


def branch_head() -> str | None:
    """The latest commit of the log's branch on this server's repository."""
    try:
        return subprocess.run(["git", "-C", str(REPO), "rev-parse", "--verify", "-q", BRANCH], capture_output=True,
                              text=True, check=True).stdout.strip() or None
    except (subprocess.CalledProcessError, FileNotFoundError):
        return None


# ── scoring (G-R10) ─────────────────────────────────────────────────────────────────────
def score(calls: pd.DataFrame) -> pd.DataFrame:
    """Each logged call against the onset on FINAL fields only (decision D16)."""
    if not len(calls):
        return pd.DataFrame()
    z = np.load(OUT / f"java_pentads_{SEASON}.npz", allow_pickle=True)
    years = sorted({int(k.split("_")[1]) for k in z.files if k.startswith("rain_")})
    cubes = {y: (z[f"rain_{y}"], z[f"source_{y}"].astype(object)) for y in years}
    fin = onsets(regency_das(cubes, final_only=True)).set_index("unit_id")
    if "onset_date" not in fin.columns:
        fin["onset_date"] = None
    final_through = last_day({y: s for y, (_, s) in cubes.items()}, "final")
    ft = dt.date.fromisoformat(final_through) if final_through else None
    rows = []
    for r in calls.itertuples():
        called = dt.date.fromisoformat(r.called_onset)
        covered = ft is not None and ft >= called + dt.timedelta(days=30)
        f = fin.loc[r.unit_id] if r.unit_id in fin.index else None
        st = f["status"] if f is not None else None
        diff, within, scorable = None, None, False
        if covered and st == "onset":
            diff = (f["onset_date"] - called).days
            within, scorable = abs(diff) <= 10, True
        elif covered and st in ("not_yet", "censored"):
            # the final onset is later than every start final data can already judge
            judged = ft - dt.timedelta(days=30)
            if st == "censored" or (judged - called).days > 10:
                within, scorable = False, True
        rows.append({"unit_id": r.unit_id, "called_onset": r.called_onset, "final_status": st,
                     "final_onset": str(f["onset_date"]) if st == "onset" else None, "diff_days": diff,
                     "within": within, "scorable": scorable})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    main()
