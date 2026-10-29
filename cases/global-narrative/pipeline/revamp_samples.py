"""Laptop step 2, after the pull (spec "On the laptop" 2): the outlet audit's frame, then the title sample and the
coders' samples, each drawn by key (seed 20261029). Reads the pulled tables; prints no attention, tone or class figure.

    python3 -I pipeline/revamp_samples.py audit        the outlets to audit (C5-2) -> samples/audit.parquet
    python3 -I pipeline/revamp_samples.py titles       the title sample (85,000) and SM-1's headlines
    python3 -I pipeline/revamp_samples.py coders       Q3-a, Q9-v, Q2-c and W-8's frames
    python3 -I pipeline/revamp_samples.py w7           W-7 (b)'s frame (after the country files: it reads views)

The audited outlet list is data/revamp/audit/audited_list.csv, one row per outlet: outlet (a host, a site, or a host
with a path prefix), kind (host | site | prefix), fips (empty when the audit found none), owner, newsroom_country,
evidence_url, read_on, decided (coders | owner). Until it exists, the starting outlet rule applies; the title sample
and the coders' samples refuse to run before it exists ("The sample is drawn after the outlet audit").

Frames keep reserves beyond the sample size, in the same key order, so that a dropped item can be replaced by the next.
Outputs: data/revamp/samples/<name>.parquet (column `order` is the key order) and data/revamp/titles/ for the VM.
"""
from __future__ import annotations

import csv
import heapq
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_gkg as g  # noqa: E402
import revamp_outlets as ro  # noqa: E402

SAMPLES = rc.OUT / "samples"
TITLES = rc.OUT / "titles"
AUDIT = rc.OUT / "audit"
AUDITED = AUDIT / "audited_list.csv"
STRATA = {"S1": 400, "S2": 300, "S3": 150, "S4-foreign": 75, "S4-domestic": 75}
TITLE_MONTHS = [(y, m) for (y, m) in rc.MONTHS if (y, m) >= (2019, 10)]
assert len(TITLE_MONTHS) == 85
RESERVE = 3                                       # frames keep three times the sample size, in key order
TOPICS = {"nickel": "NICKEL", "brics": "BRICS", "capital": "CAPITAL"}


# ── the pulled tables ───────────────────────────────────────────────────────────────────────────────────────────
def day_records() -> dict[str, dict]:
    import json
    return {p.stem: json.loads(p.read_text()) for p in sorted((g.GKG_DIR / "days").glob("*.json"))}


def regular_days(recs: dict | None = None) -> list[str]:
    """The regular sample: the complete days chosen as regular days (spec 'The day sample')."""
    recs = recs or day_records()
    return sorted(d for d, r in recs.items() if r.get("complete") and any(x.startswith("regular rank")
                                                                          for x in r.get("roles", [])))


def articles(day: str, cols: list[str]):
    import pandas as pd
    p = g.GKG_DIR / "articles" / f"{day}.parquet"
    return pd.read_parquet(p, columns=cols) if p.exists() else pd.DataFrame(columns=cols)


def resolver(audited: bool = True) -> ro.Resolver:
    """The audited outlet rule (the audited list replaces the starting list's entries where it names an outlet)."""
    sites, hosts, prefixes = ro.starting_entries()
    if audited:
        if not AUDITED.exists():
            raise SystemExit("the outlet audit is not finished (data/revamp/audit/audited_list.csv): the samples are "
                             "drawn after it")
        with open(AUDITED, newline="", encoding="utf-8") as fh:
            for r in csv.DictReader(fh):
                c = r["fips"].strip() or None
                if r["kind"] == "prefix":
                    h, _, p = r["outlet"].partition("/")
                    prefixes[(h, "/" + p.rstrip("/"))] = c
                elif r["kind"] == "host":
                    hosts[ro.norm_host(r["outlet"])] = c
                else:
                    sites[r["outlet"].lower()] = c
    return ro.Resolver(sites, hosts, prefixes, ro.load_lookup(), ro.load_tld_fips(), ro.load_psl())


def with_country(df, res: ro.Resolver):
    """Outlet and outlet country for each article (the path matters for prefix outlets)."""
    paths = df["url"].map(ro.path_of)
    df = df.assign(outlet=[res.outlet(h, p) for h, p in zip(df["host"], paths)],
                   country=[res.outlet_country(h, p)[0] for h, p in zip(df["host"], paths)])
    return df


class TopN:
    """The n items with the smallest keys under one draw, kept while the rows stream past (a bounded max-heap)."""

    def __init__(self, draw: str, n: int):
        self.draw, self.n, self.heap, self.items = draw, n, [], set()

    def add(self, item: str, payload: dict) -> None:
        """An item met twice (an article in two strata, say) is one item: its key is the same both times."""
        if item in self.items:
            return
        k = rc.key(self.draw, item)
        if len(self.heap) < self.n:
            heapq.heappush(self.heap, (_neg(k), item, payload))
            self.items.add(item)
        elif k < _neg(self.heap[0][0]):
            _, out, _ = heapq.heapreplace(self.heap, (_neg(k), item, payload))
            self.items.discard(out)
            self.items.add(item)

    def result(self) -> list[tuple[str, str, dict]]:
        """(key, item, payload) in ascending key order."""
        return sorted(((_neg(nk), item, p) for nk, item, p in self.heap), key=lambda x: x[0])


def first_by_key(rows, draw: str, n: int) -> list:
    t = TopN(draw, n)
    for item, payload in rows:
        t.add(item, payload)
    return t.result()


def _neg(k: str) -> str:
    """Each hex digit d becomes 15 - d: this reverses the order of equal-length keys, so a min-heap of these is a
    max-heap of the keys (and applying it twice gives the key back)."""
    return k.translate(_FLIP)


_FLIP = str.maketrans("0123456789abcdef", "fedcba9876543210")


def save_frame(name: str, rows: list[dict]) -> None:
    import pandas as pd
    SAMPLES.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df.insert(0, "order", range(1, len(df) + 1))
    df.to_parquet(SAMPLES / f"{name}.parquet", index=False)
    rc.log(f"  frame {name}: {len(df)} items in key order")


# ── the outlet audit's frame ────────────────────────────────────────────────────────────────────────────────────
def audit() -> None:
    """Spec C5-2: every outlet that carries at least 1% of the articles on either side of either language pair, or
    at least 1% of the foreign articles counted for Indonesia (R1) in any year; sides by the starting outlet rule,
    under R1 and, since C-I3 may move the pairs to R3, under R3 too. Article counts and host names only."""
    import pandas as pd
    res = resolver(audited=False)
    sides = defaultdict(lambda: defaultdict(int))
    for day in regular_days():
        a = articles(day, ["url", "host", "lang", "r1", "r3"])
        if a.empty:
            continue
        a = with_country(a, res)
        has_c = a["country"].notna()
        foreign, domestic = has_c & (a["country"] != rc.INDONESIA), a["country"] == rc.INDONESIA
        for rule in ("r1", "r3"):
            idn = a[rule].map(lambda xs: rc.INDONESIA in list(xs))
            for name, mask in ((f"en-foreign-{rule}", foreign & idn & (a["lang"] == "eng")),
                               (f"en-domestic-{rule}", domestic & idn & (a["lang"] == "eng")),
                               (f"id-foreign-{rule}", foreign & idn & (a["lang"] == "ind")),
                               (f"id-domestic-{rule}", domestic & idn & (a["lang"] == "ind"))):
                for o, n in a.loc[mask, "outlet"].value_counts().items():
                    sides[name][o] += int(n)
        idn1 = a["r1"].map(lambda xs: rc.INDONESIA in list(xs))
        for o, n in a.loc[foreign & idn1, "outlet"].value_counts().items():
            sides[f"foreign-r1-{day[:4]}"][o] += int(n)
    reasons = defaultdict(list)
    for name, counts in sides.items():
        tot = sum(counts.values())
        for o, n in counts.items():
            if tot and n / tot >= 0.01:
                reasons[o].append(name)
    rows = [{"host": o, "reasons": ";".join(sorted(r))} for o, r in sorted(reasons.items())]
    AUDIT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(AUDIT / "outlets_to_audit.parquet", index=False)
    save_frame("audit", rows)
    rc.write_json(AUDIT / "outlets_to_audit.json", {"outlets": len(rows), "rule": audit.__doc__,
                                                    "written_utc": rc.utc_now()})


# ── the title sample ────────────────────────────────────────────────────────────────────────────────────────────
def titles() -> None:
    """Spec 'The title sample': for each of the 85 months from October 2019, from the titled articles of that month's
    regular-sample days, first by key (draw titles-<stratum>-<YYYY-MM>); 'counted' means R3, and each title says
    whether it passes R1. A stratum with fewer titles takes all it has; nothing is reassigned."""
    import pandas as pd
    res = resolver(audited=True)
    panel = set(rc.PANEL)
    reg = regular_days()
    out = []
    for (y, m) in TITLE_MONTHS:
        month = f"{y:04d}-{m:02d}"
        pools: dict[str, list] = defaultdict(list)
        for day in (d for d in reg if d.startswith(month)):
            a = articles(day, ["url", "host", "lang", "title", "r1", "r3", "day", "tone", "wc"])
            a = a[a["title"].notna() & (a["title"].str.strip() != "")]
            if a.empty:
                continue
            a = with_country(a, res)
            for r in a.to_dict("records"):
                c, r1, r3 = r["country"], set(r["r1"]), set(r["r3"])
                if c is None:
                    continue
                foreign = c != rc.INDONESIA
                cases = []
                if foreign and rc.INDONESIA in r3:
                    cases.append(("S1", rc.INDONESIA in r1))
                if foreign and rc.INDONESIA not in r3 and (r3 & (panel - {c})):
                    cases.append(("S2", rc.INDONESIA not in r1 and bool(r1 & (panel - {c}))))
                if not foreign and r["lang"] == "eng" and rc.INDONESIA in r3:
                    cases.append(("S3", rc.INDONESIA in r1))
                if r["lang"] == "ind" and rc.INDONESIA in r3:
                    cases.append(("S4-foreign" if foreign else "S4-domestic", rc.INDONESIA in r1))
                for s, r1_pass in cases:
                    pools[s].append((r["url"], {**r, "r1_pass": r1_pass, "stratum": s, "month": month}))
        for s, n in STRATA.items():
            draw = f"titles-{s.split('-')[0]}-{month}"
            for k, url, payload in first_by_key(pools.get(s, []), draw, n):
                out.append({**{x: payload[x] for x in ("stratum", "month", "day", "url", "host", "outlet",
                                                       "country", "lang", "title", "r1_pass", "tone", "wc")},
                            "key": k, "headline": g.strip_tail(payload["title"])})
    df = pd.DataFrame(out)
    df.insert(0, "id", [ro_id(u) for u in df["url"]])
    TITLES.mkdir(parents=True, exist_ok=True)
    df.to_parquet(TITLES / "title_sample_full.parquet", index=False)
    # all the VM needs: one row per title (an article in both S1 and S4 is scored once)
    df.drop_duplicates("id")[["id", "headline"]].to_parquet(TITLES / "title_sample.parquet", index=False)
    by = df.groupby("stratum").size().to_dict()
    rc.write_json(TITLES / "title_sample.json", {"titles": len(df), "by_stratum": by, "written_utc": rc.utc_now(),
                                                 "rule": titles.__doc__})
    rc.log(f"  title sample: {len(df):,} titles {by}")
    # SM-1: 300 English and 300 Indonesian headlines from the title sample (draws sm1-en, sm1-id)
    sm = []
    for lang, draw in (("eng", "sm1-en"), ("ind", "sm1-id")):
        pool = [(r["url"], r) for r in df[df["lang"] == lang].to_dict("records")]
        rows = [{**p, "key": k} for k, _, p in first_by_key(pool, draw, 300 * RESERVE)]
        save_frame(draw, rows)
        sm += rows[:300]
    pd.DataFrame(sm)[["id", "headline"]].to_parquet(TITLES / "sm1_items.parquet", index=False)


def ro_id(url: str) -> str:
    import hashlib
    return hashlib.sha256(url.encode("utf-8")).hexdigest()[:16]


# ── the coders' samples ─────────────────────────────────────────────────────────────────────────────────────────
def coders() -> None:
    """Spec 'Coders', the samples table: Q3-a (600 foreign counted for Indonesia under R1; 300 from all articles of
    Indonesian outlets), Q9-v (100 foreign topic articles per topic, all pulled days), Q2-c (10 foreign articles
    counted for Indonesia, R1, per peak day), W-8 (50 a year of foreign articles that find Bali); regular sample unless
    said otherwise. Frames keep three times the size for replacements."""
    res = resolver(audited=True)
    recs = day_records()
    reg = set(regular_days(recs))
    pull = rc.read_json(rc.OUT / "pull_list.json")
    peaks = set(pull["peak_days"])
    tops = {name: TopN(name, n * RESERVE) for name, n in (("q3a-foreign", 600), ("q3a-domestic", 300),
                                                         ("q9v-nickel", 100), ("q9v-brics", 100),
                                                         ("q9v-capital", 100))}
    tops.update({f"q2c-{d}": TopN(f"q2c-{d}", 10 * RESERVE) for d in pull["peak_days"]})
    tops.update({f"w8-{y}": TopN(f"w8-{y}", 50 * RESERVE) for y in range(2017, 2027)})
    cols = ["url", "host", "lang", "title", "r1", "r3", "day", "bali", "nickel", "brics", "capital"]
    for day in sorted(recs):
        a = articles(day, cols)
        if a.empty:
            continue
        a = with_country(a, res)
        is_reg = day in reg
        for r in a.to_dict("records"):
            c = r["country"]
            if c is None:
                continue
            foreign, r1, r3 = c != rc.INDONESIA, set(r["r1"]), set(r["r3"])
            base = {x: r[x] for x in ("url", "host", "outlet", "country", "lang", "title", "day")}
            if is_reg and foreign and rc.INDONESIA in r1:
                tops["q3a-foreign"].add(r["url"], base)
            if is_reg and not foreign:
                tops["q3a-domestic"].add(r["url"], base)
            if foreign and rc.INDONESIA in r3:
                for t in ("nickel", "brics", "capital"):
                    if r[t]:
                        tops[f"q9v-{t}"].add(r["url"], {**base, "topic": TOPICS[t]})
            if is_reg and foreign and r["bali"]:
                tops[f"w8-{day[:4]}"].add(r["url"], base)
            if day in peaks and foreign and rc.INDONESIA in r1:
                tops[f"q2c-{day}"].add(r["url"], base)
    for name in ("q3a-foreign", "q3a-domestic", "q9v-nickel", "q9v-brics", "q9v-capital"):
        save_frame(name, [{**p, "key": k} for k, _, p in tops[name].result()])
    save_frame("q2c", [{**p, "key": k, "draw": f"q2c-{d}"} for d in pull["peak_days"]
                       for k, _, p in tops[f"q2c-{d}"].result()])
    save_frame("w8", [{**p, "key": k, "draw": f"w8-{y}"} for y in range(2017, 2027)
                      for k, _, p in tops[f"w8-{y}"].result()])


def w7() -> None:
    """W-7 (b): 100 of the universe's 1,000 items with most foreign views (the country files, every published
    country except Indonesia), first by key (draw w7); each with its most-read edition for T4's text."""
    import pandas as pd
    uni = set(pd.read_parquet(rc.OUT / "universe" / "universe.parquet")["qid"])
    views = defaultdict(float)
    by_site = defaultdict(lambda: defaultdict(float))
    for p in sorted((rc.OUT / "wikifiles" / "rows").glob("*.parquet")):
        t = pd.read_parquet(p, columns=["cc", "project", "qid", "count"])
        t = t[t["qid"].isin(uni)]
        for q, v in t.loc[t["cc"] != rc.INDONESIA].groupby("qid")["count"].sum().items():
            views[q] += v
        for (q, proj), v in t.groupby(["qid", "project"])["count"].sum().items():
            by_site[q][proj] += v
    top = sorted(views, key=lambda q: (-views[q], int(q[1:])))[:1000]
    frame = first_by_key([(q, {"qid": q}) for q in top], "w7", 1000)
    rows = []
    for k, q, p in frame:
        best = max(by_site[q].items(), key=lambda x: x[1])[0] if by_site[q] else None
        rows.append({"qid": q, "key": k, "most_read_site": best.replace(".wikipedia", "wiki").replace("-", "_")
                     if best else None})
    save_frame("w7", rows)


def main() -> int:
    rc.setup_log("samples", where="laptop")
    step = (sys.argv[1:] or [""])[0]
    {"audit": audit, "titles": titles, "coders": coders, "w7": w7}[step]()
    return rc.OK


if __name__ == "__main__":
    rc.main_guard(main)
