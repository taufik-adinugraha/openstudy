"""Laptop step 2's instrument checks, after the outlet audit (spec "On the laptop" 2): I-8, C-I3 and C5-2.

    python3 -I pipeline/revamp_instruments.py i8|ci3|c52|all       (data/checks/<ID>.json)

- I-8: the share of all articles (regular sample, by year) whose outlet has a country, under the audited rule, from
  the totals table (by host; a path-prefix outlet shares its host's row, and the named ones share its country too).
  "Covered": at least 90% in every year; "a gap" otherwise.
- C-I3: for each comparison with a domestic side (Q4's yardstick 2 and the English pair share theirs: Indonesian
  outlets' English-language articles counted for Indonesia; the Indonesian pair: Indonesian outlets'
  Indonesian-language articles counted for Indonesia), among the domestic articles counted under R3, the share that
  also pass R1, pooled over the side (regular sample). "R1 kept": at least half; "R3 used": under half. Read as
  written: the side before wire copy is removed (the check names no wire rule).
- C5-2: over the audited outlets' articles on the four sides of the two language pairs (foreign and domestic,
  English and Indonesian, counted for Indonesia, under the audited rule), the share for which GDELT's lookup (with the
  country-domain rule where it has no entry) gives the audited country. "GDELT agrees with the audit": at least 95%;
  otherwise "GDELT disagrees".
A check whose inputs are missing is undecidable and says why.
"""
from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import revamp_common as rc  # noqa: E402
import revamp_gkg as g  # noqa: E402
import revamp_outlets as ro  # noqa: E402
import revamp_samples as smp  # noqa: E402

SPEC_REF = "cases/global-narrative/spec/revamp-2026-10.md (d48ae16 with its dated amendments)"


def record(cid: str, what: str, rule: str, status: str, **kw) -> dict:
    rec = {"id": cid, "what": what, "rule": rule, "status": status, **kw, "spec": SPEC_REF,
           "inputs": ro.input_fingerprints(), "code_md5": rc.code_hashes(), "computed_utc": rc.utc_now()}
    rc.write_json(rc.CHECKS / f"{cid}.json", rec)
    rc.log(f"{cid}: {status}")
    return rec


def i8() -> dict:
    import pandas as pd
    res = smp.resolver(audited=True)
    by_year: dict[str, list[float]] = defaultdict(lambda: [0.0, 0.0])
    days = smp.regular_days()
    if not days:
        return record("I-8", "How much of the archive has an outlet country?", "", "undecidable: no regular day")
    for day in days:
        t = pd.read_parquet(g.GKG_DIR / "totals" / f"{day}.parquet", columns=["host", "articles"])
        t = t.groupby("host", as_index=False)["articles"].sum()
        has = t["host"].map(lambda h: res.outlet_country(h)[0] is not None)
        by_year[day[:4]][0] += float(t.loc[has, "articles"].sum())
        by_year[day[:4]][1] += float(t["articles"].sum())
    shares = {y: (a / n if n else None) for y, (a, n) in sorted(by_year.items())}
    covered = all(s is not None and s >= 0.90 for s in shares.values())
    return record("I-8", "How much of the archive has an outlet country?",
                  "the share of all articles (regular sample, by year) whose outlet has a country; covered: at least "
                  "90% in every year", "covered" if covered else "a gap",
                  shares_by_year=shares, years_under_90=[y for y, s in shares.items() if s is None or s < 0.90])


def _sides(lang: str, res) -> tuple[dict, dict]:
    """For one language over the regular sample: the domestic side's R3 and R1 counts (C-I3), and per (side, outlet)
    the number of articles counted for Indonesia under either rule (C5-2)."""
    dom = {"r3": 0, "r3_and_r1": 0, "r1": 0}
    per_outlet: dict[tuple[str, str], int] = defaultdict(int)
    for day in smp.regular_days():
        a = smp.articles(day, ["url", "host", "lang", "r1", "r3"])
        a = a[a["lang"] == lang]
        if a.empty:
            continue
        a = smp.with_country(a, res)
        for r in a.to_dict("records"):
            c = r["country"]
            if c is None:
                continue
            r1, r3 = rc.INDONESIA in set(r["r1"]), rc.INDONESIA in set(r["r3"])
            side = "domestic" if c == rc.INDONESIA else "foreign"
            if side == "domestic":
                dom["r3"] += r3
                dom["r3_and_r1"] += r3 and r1
                dom["r1"] += r1
            if r1 or r3:
                per_outlet[(side, r["outlet"])] += 1
    return dom, per_outlet


def ci3() -> dict:
    res = smp.resolver(audited=True)
    out = {}
    for name, lang in (("English pair and Q4's yardstick 2", "eng"), ("Indonesian pair", "ind")):
        dom, _ = _sides(lang, res)
        share = dom["r3_and_r1"] / dom["r3"] if dom["r3"] else None
        out[name] = {"domestic_r3": dom["r3"], "of_which_r1": dom["r3_and_r1"], "share": share,
                     "outcome": None if share is None else ("R1 kept" if share >= 0.5 else "R3 used")}
    status = "; ".join(f"{k}: {v['outcome'] or 'undecidable (no domestic article)'}" for k, v in out.items())
    return record("C-I3", "Does R1 thin the domestic side?",
                  "among the domestic articles counted for Indonesia under R3, the share that also pass R1, pooled "
                  "over the side; at least half: R1 kept; under half: that comparison uses R3 on both sides",
                  status, comparisons=out)


def c52() -> dict:
    if not smp.AUDITED.exists():
        return record("C5-2", "Outlet countries audited", "", "undecidable: the audit is not finished")
    audited = {}
    with open(smp.AUDITED, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            audited[r["outlet"].lower()] = r["fips"].strip() or None
    res = smp.resolver(audited=True)
    lookup, tld, psl = ro.load_lookup(), ro.load_tld_fips(), ro.load_psl()
    # GDELT's own answer: the lookup (host, else site), else the country-domain rule; no starting or audited list
    gdelt = ro.Resolver({}, {}, {}, lookup, tld, psl)
    agree = total = 0
    rows = []
    for lang in ("eng", "ind"):
        _, per_outlet = _sides(lang, res)
        for (side, outlet), n in per_outlet.items():
            host = outlet.split("/", 1)[0]
            site = psl.site(host)
            key = outlet if outlet in audited else host if host in audited else site if site in audited else None
            if key is None:
                continue
            g_c = gdelt.outlet_country(host)[0]
            ok = g_c == audited[key]
            agree += n if ok else 0
            total += n
            rows.append({"language": lang, "side": side, "outlet": outlet, "articles": n, "audited": audited[key],
                         "gdelt": g_c, "agrees": ok})
    share = agree / total if total else None
    status = ("undecidable: no audited outlet on the four sides" if share is None else
              "GDELT agrees with the audit" if share >= 0.95 else "GDELT disagrees")
    return record("C5-2", "Outlet countries audited",
                  "over the audited outlets' articles on the four sides of the two pairs: the share for which "
                  "GDELT's lookup (with the domain rule where it has no entry) gives the audited country; at least "
                  "95%: GDELT agrees", status, share=share, articles=total, outlets=rows)


def main() -> int:
    rc.setup_log("instruments", where="laptop")
    step = (sys.argv[1:] or ["all"])[0]
    for f in ([i8, ci3, c52] if step == "all" else [{"i8": i8, "ci3": ci3, "c52": c52}[step]]):
        f()
    return rc.OK


if __name__ == "__main__":
    rc.main_guard(main)
