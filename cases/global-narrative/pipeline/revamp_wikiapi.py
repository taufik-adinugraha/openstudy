"""Laptop step 4: the per-article API series (spec "On the laptop" 4; B-1, K-1 (b), W-1, W-2, W-3, W-5).

    python3 -I pipeline/revamp_wikiapi.py bali          Bali's and Indonesia's articles and redirects (B-1, W-1..W-3)
    python3 -I pipeline/revamp_wikiapi.py control       W-5's 50 control articles (English Wikipedia)
    python3 -I pipeline/revamp_wikiapi.py candidates    K-1 (b)'s candidates, their articles and redirects
    python3 -I pipeline/revamp_wikiapi.py k1b           K-1 (b)'s monthly user views, titles and redirects
    python3 -I pipeline/revamp_wikiapi.py top50 <file>  W-1 and W-2's series for K-1 (b)'s top 50 (a JSON list of
                                                        QIDs, written when K-1 (b) is scored)

The API is wikimedia.org/api/rest_v1/metrics/pageviews/per-article/<project>/all-access/<agent>/<title>/<granularity>/
<start>/<end>, asked for whole months only: 1 September 2025 to 31 August 2026 (November 2025 is dropped when
scoring, not here). Agents: user (every series), automated and all-agents (W-2), daily user (W-1). Every Wikipedia
edition is asked, home editions too, so that W-4 can move an edition without a second pull. Polite access: the
User-Agent with contact information, at most three requests at once, under 200 a minute (spec "Polite access").
A 404 means no views (the API omits zeros) and is kept as such. Each answer is appended to
data/revamp/wikiapi/series.jsonl; a request already answered is never asked again. Nothing here adds up a view.
"""
from __future__ import annotations

import json
import sys
import threading
import time
from pathlib import Path
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402

API = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/{project}/all-access/{agent}/{title}/"
       "{gran}/{start}/{end}")
START, END_MONTHLY, END_DAILY = "2025090100", "2026083100", "2026083100"
DIR = rc.OUT / "wikiapi"
STORE = DIR / "series.jsonl"
_lock = threading.Lock()
_pace = threading.Lock()
_last = [0.0]


def project_of(dbname: str, wps: dict) -> str:
    """'idwiki' -> 'id.wikipedia' (the API's project), from the site matrix's URL."""
    return wps[dbname].split("//", 1)[1].replace(".org", "")


def done_keys() -> set[tuple]:
    out = set()
    if STORE.exists():
        for line in STORE.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                if r["status"] != "failed":               # a failed request is asked again on the next run
                    out.add((r["project"], r["title"], r["agent"], r["gran"]))
    return out


def fetch(job: tuple, session) -> dict:
    project, title, agent, gran = job
    url = API.format(project=project, agent=agent, title=quote(title.replace(" ", "_"), safe=""), gran=gran,
                     start=START, end=END_MONTHLY if gran == "monthly" else END_DAILY)
    for attempt in range(8):
        with _pace:
            wait = rc.WIKIMEDIA_MIN_INTERVAL - (time.time() - _last[0])
            if wait > 0:
                time.sleep(wait)
            _last[0] = time.time()
        try:
            r = session.get(url, timeout=60)
        except Exception:  # noqa: BLE001 — a network error waits and tries again
            time.sleep(5 * (attempt + 1))
            continue
        if r.status_code == 200:
            items = [(i["timestamp"][:8], i["views"]) for i in r.json().get("items", [])]
            return {"project": project, "title": title, "agent": agent, "gran": gran, "status": 200, "items": items}
        if r.status_code == 404:
            return {"project": project, "title": title, "agent": agent, "gran": gran, "status": 404, "items": []}
        try:
            wait = float(r.headers.get("Retry-After", 0))
        except ValueError:
            wait = 0
        time.sleep(max(wait, min(5 * 2 ** attempt, 300)))
    return {"project": project, "title": title, "agent": agent, "gran": gran, "status": "failed", "items": []}


def run(jobs: list[tuple]) -> None:
    import requests
    from concurrent.futures import ThreadPoolExecutor
    DIR.mkdir(parents=True, exist_ok=True)
    done = done_keys()
    todo = sorted({j for j in jobs if j not in done})
    rc.log(f"  {len(jobs):,} series asked for, {len(todo):,} still to fetch")
    local = threading.local()

    def one(job):
        s = getattr(local, "s", None)
        if s is None:
            s = local.s = requests.Session()
            s.headers.update({"User-Agent": rc.UA_WIKIMEDIA})
        rec = fetch(job, s)
        with _lock:
            with open(STORE, "a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
        return rec["status"]

    failed = 0
    with ThreadPoolExecutor(max_workers=3) as ex:
        for n, st in enumerate(ex.map(one, todo), start=1):
            failed += st == "failed"
            if n % 1000 == 0:
                rc.log(f"    {n:,} of {len(todo):,} fetched ({failed} failed)")
    rc.log(f"  done; {failed} failed (rerun to ask them again: a failed answer is not stored as done)")


def _titles_of(rows: list[dict]) -> list[tuple[str, str]]:
    """(dbname, title) for every article and every redirect to it (disambiguation pages never count)."""
    out = []
    for r in rows:
        if r.get("disambiguation"):
            continue
        out.append((r["site"], r["title"]))
        out += [(r["site"], x["title"]) for x in r.get("redirects", [])]
    return out


def bali() -> None:
    import revamp_prep as rp
    wps = rp.wikipedias()
    red = rc.read_json(rc.OUT / "wiki" / "redirects_bali_indonesia.json")
    if not red:
        raise SystemExit("fetch the redirect lists first (revamp_prep.py redirects)")
    titles = _titles_of(red["articles"])
    arts = {(r["site"], r["title"]) for r in red["articles"] if not r.get("disambiguation")}
    jobs = []
    for site, t in titles:
        p = project_of(site, wps)
        jobs += [(p, t, "user", "monthly"), (p, t, "automated", "monthly"), (p, t, "all-agents", "monthly"),
                 (p, t, "user", "daily")]
    rc.log(f"  Bali and Indonesia: {len(arts)} articles, {len(titles) - len(arts)} redirects")
    run(jobs)


def control() -> None:
    w5 = rc.read_json(rc.OUT / "wiki" / "w5_control.json")
    if not w5:
        raise SystemExit("freeze W-5's control set first (revamp_prep.py w5)")
    run([("en.wikipedia", c["title"].replace("_", " "), "user", "monthly") for c in w5["control"]])


def candidates() -> None:
    """K-1 (b)'s candidates: the top 500 universe items by the country files' views from every published country
    except Indonesia, with the top 500 by the files' views from Indonesia in Wikipedias outside H; then the redirects
    of each candidate's articles, fetched once (MediaWiki API, prop=redirects)."""
    import pandas as pd
    import revamp_prep as rp
    uni = set(pd.read_parquet(rc.OUT / "universe" / "universe.parquet")["qid"])
    home = {f"{h}.wikipedia" for h in rc.HOME_EDITIONS}
    abroad, from_id = {}, {}
    for p in sorted((rc.OUT / "wikifiles" / "rows").glob("*.parquet")):
        t = pd.read_parquet(p, columns=["cc", "project", "qid", "count"])
        t = t[t["qid"].isin(uni)]
        for q, v in t[t["cc"] != rc.INDONESIA].groupby("qid")["count"].sum().items():
            abroad[q] = abroad.get(q, 0.0) + v
        m = (t["cc"] == rc.INDONESIA) & ~t["project"].isin(home)
        for q, v in t[m].groupby("qid")["count"].sum().items():
            from_id[q] = from_id.get(q, 0.0) + v
    top_a = sorted(abroad, key=lambda q: (-abroad[q], int(q[1:])))[:500]
    top_i = sorted(from_id, key=lambda q: (-from_id[q], int(q[1:])))[:500]
    cand = sorted(set(top_a) | set(top_i), key=lambda q: int(q[1:]))
    sl = pd.read_parquet(rc.OUT / "universe" / "universe_sitelinks.parquet")
    sl = sl[sl["qid"].isin(cand)]
    wps = rp.wikipedias()
    rows = []
    for site, grp in sl.groupby("site"):
        titles = grp["title"].tolist()
        api = wps[site] + "/w/api.php"
        for i in range(0, len(titles), 50):
            batch = titles[i:i + 50]
            params = {"action": "query", "format": "json", "formatversion": 2, "prop": "redirects|pageprops",
                      "ppprop": "disambiguation", "titles": "|".join(batch), "rdlimit": "max",
                      "rdprop": "pageid|title"}
            pages = {}
            while True:
                j = rp.get(api, params=params, timeout=60).json()
                for pg in j.get("query", {}).get("pages", []):
                    e = pages.setdefault(pg["title"], {"redirects": [], "disambiguation": False})
                    e["redirects"] += [{"title": x["title"], "ns": x.get("ns")} for x in pg.get("redirects", [])]
                    e["disambiguation"] |= "disambiguation" in (pg.get("pageprops") or {})
                if "continue" not in j:
                    break
                params.update(j["continue"])
            norm = {t: t for t in batch}
            for q, t in zip(grp["qid"].iloc[i:i + 50], batch):
                e = pages.get(norm[t], pages.get(t.replace("_", " "), {"redirects": [], "disambiguation": False}))
                rows.append({"qid": q, "site": site, "title": t, **e})
    rc.write_json(DIR / "k1b_candidates.json", {"written_utc": rc.utc_now(), "candidates": cand,
                                                "rule": candidates.__doc__, "articles": rows})
    rc.log(f"  K-1 (b): {len(cand)} candidates, {len(rows)} articles, "
           f"{sum(len(r['redirects']) for r in rows):,} redirects")


def k1b() -> None:
    import revamp_prep as rp
    wps = rp.wikipedias()
    c = rc.read_json(DIR / "k1b_candidates.json")
    if not c:
        raise SystemExit("run `candidates` first")
    jobs = [(project_of(s, wps), t, "user", "monthly") for s, t in _titles_of(c["articles"])]
    run(jobs)


def top50(path: str) -> None:
    import revamp_prep as rp
    wps = rp.wikipedias()
    qids = set(json.loads(Path(path).read_text()))
    c = rc.read_json(DIR / "k1b_candidates.json")
    rows = [r for r in c["articles"] if r["qid"] in qids]
    jobs = []
    for s, t in _titles_of(rows):
        p = project_of(s, wps)
        jobs += [(p, t, "automated", "monthly"), (p, t, "all-agents", "monthly"), (p, t, "user", "daily")]
    run(jobs)


def main() -> int:
    rc.setup_log("wikiapi", where="laptop")
    a = sys.argv[1:]
    step = a[0] if a else ""
    if step == "top50":
        top50(a[1])
    else:
        {"bali": bali, "control": control, "candidates": candidates, "k1b": k1b}[step]()
    return rc.OK


if __name__ == "__main__":
    rc.main_guard(main)
