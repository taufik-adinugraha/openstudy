"""The edition check (spec "Products"): before any value is read, does a listed code change scope between HS
editions inside the years a check reads it? If so the run stops for an amendment.

    python3 -I pipeline/tr_editions.py        (data/checks/_editions.json; exits non-zero on a stop)

"A check reads a code only in years whose HS edition has it with the same scope ... A run that finds a listed code
changed in the years it reads stops for an amendment before any value is read."

BPS records follow Indonesia's tariff book (BTKI) in force: BTKI 2007 (HS 2007) to 2011, BTKI 2012 (HS 2012) from
1 January 2012, BTKI 2017 (HS 2017) from 2017 (1 April 2017 as recalled, not confirmed; no listed code changes between
HS 2012 and HS 2017, so nothing below depends on that date), BTKI 2022 (HS 2022) from 1 April 2022 (PMK 26/PMK.010/
2022; Hukumonline, Stabilitas). A year in which two editions applied counts under both.

A scope change is any link in UNSD's correlation table between consecutive editions that joins a subheading inside a
listed code to one outside it (either direction). BACI's HS92 and HS12 files are CEPII's conversions to one edition,
so the check concerns BPS's records only.

ACCEPTED below may list changes the lead has accepted in a dated amendment; it is empty at the freeze.
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402

EDITION_FROM = {"HS2007": (2007, 1), "HS2012": (2012, 1), "HS2017": (2017, 4), "HS2022": (2022, 4)}
STEPS = (("HS2007", "HS2012", "hs2012_hs2007"), ("HS2012", "HS2017", "hs2017_hs2012"),
         ("HS2017", "HS2022", "hs2022_hs2017"))

# What each check reads from BPS's records: (codes, years). Decisive reads stop the run; reported ones are flagged and
# their records then keep to the years of the decisive window's edition.
READS = {
    "TR-4a": {"decisive": [(tc.NICKEL_ORE + tc.NICKEL_CHAIN, (2017, 2018, 2019, 2023, 2024, 2025))],
              "reported": [(tc.NICKEL_ORE + tc.NICKEL_CHAIN, (2013, 2014, 2015))]},
    "TR-4b": {"decisive": [(tc.NICKEL_CHAIN, tc.TR4B["years"]),
                           (tuple(c for v in tc.SMELTER_INPUTS.values() for c in v), tc.TR4B["years"]),
                           (tc.NICKEL_ORE, tc.TR4B["ore_years"])],
              "reported": [(tc.NICKEL_ORE, (tc.TR4B["ore_2013"],))]},
    "TR-4c": {"decisive": [(tc.BATTERY + tc.NICKEL_CHAIN + tc.CELLS, tc.TR4C["years"])],
              "reported": [(tc.BATTERY + tc.MATTE + tc.NICKEL_CHAIN + tc.CELLS, (2019, 2020, 2021))]},
    "TR-6a": {"decisive": [(tuple(c for v in tc.FOOD.values() for c in v), tc.TR6A["years"] + tc.TR6A["extend"])],
              "reported": []},
    "TR-7a": {"decisive": [(tc.NICKEL_ORE + tc.NICKEL_CHAIN + tc.COAL + tc.PALM, tuple(range(2009, 2027)))],
              "reported": []},
    "TR-2c": {"decisive": [(tuple(tc.TR2C["diesel_parents"]) + (tc.TR2C["rice_parent"], tc.TR2C["corn_parent"]),
                            (2023, 2024, 2025, 2026))], "reported": []},
    "TR-3a": {"decisive": [], "reported": [((tc.CPO, tc.OTHER_PALM), (2019, 2020, 2021, 2022, 2023))]},
    "TR-M3": {"decisive": [(tc.CLOTHING + tc.FIBRES + tc.FOOTWEAR, (2017, 2018, 2019, 2022, 2023, 2024))],
              "reported": []},
    "TR-M4": {"decisive": [(tc.FOOD["rice"], tuple(range(2006, 2026)))], "reported": []},
}
ACCEPTED: dict[tuple[str, str], str] = {     # (check, "old->new") -> amendment reference; empty at the freeze
    ("TR-4b", "HS2017->HS2022"): "spec Amendment 1, 29 October 2026: 8549 took the scrap of 8545, not the electrodes",
    ("TR-4c", "HS2017->HS2022"): "spec Amendment 1, 29 October 2026: 8549 took the scrap of 8507.60, not the cells",
}


def editions_in(years) -> list[str]:
    eds = set()
    for y in years:
        for ed, (fy, fm) in EDITION_FROM.items():
            nxt = [v for k, v in EDITION_FROM.items() if v > (fy, fm)]
            end = min(nxt) if nxt else (9999, 1)
            # the edition applied in some month of year y
            if (fy, fm) <= (y, 12) and end > (y, 1):
                eds.add(ed)
    return sorted(eds, key=lambda e: EDITION_FROM[e])


def load_links() -> dict[str, list[dict]]:
    out = {}
    for _, _, name in STEPS:
        p = tc.INPUTS / "hs_editions" / f"{name}.csv"
        out[name] = list(csv.DictReader(open(p))) if p.exists() else None
    return out


def crossings(prefixes, links) -> list[dict]:
    pre = tuple(prefixes)
    return [r for r in links if r["new"].startswith(pre) != r["old"].startswith(pre)]


def check(links: dict | None = None) -> dict:
    links = links or load_links()
    findings, flags, missing = [], [], []
    for cid, reads in READS.items():
        for kind in ("decisive", "reported"):
            for codes, years in reads[kind]:
                eds = editions_in(years)
                for old, new, name in STEPS:
                    if old in eds and new in eds:
                        if links.get(name) is None:
                            missing.append(name)
                            continue
                        cross = crossings(codes, links[name])
                        if cross:
                            pre = sorted({c for c in codes for r in cross
                                          if r["new"].startswith(c) or r["old"].startswith(c)})
                            item = {"check": cid, "kind": kind, "change": f"{old}->{new}", "codes": pre,
                                    "years_read": list(years), "links": [(r["new"], r["old"], r["relationship"])
                                                                         for r in cross][:40],
                                    "accepted_by": ACCEPTED.get((cid, f"{old}->{new}"))}
                            (findings if kind == "decisive" else flags).append(item)
    stop = [f for f in findings if not f["accepted_by"]]
    rec = {"rule": "A check reads a code only in years whose HS edition has it with the same scope; a run that finds "
                   "a listed code changed in the years it reads stops for an amendment before any value is read.",
           "edition_from": EDITION_FROM, "decisive_changes": findings, "reported_changes": flags,
           "missing_tables": sorted(set(missing)), "stop": bool(stop or missing), "computed_utc": tc.utc_now(),
           "code_md5": tc.code_hashes(), "inputs": tc.inputs_identity("hs_editions")}
    tc.write_json(tc.CHECKS / "_editions.json", rec)
    return rec


if __name__ == "__main__":
    r = check()
    for f in r["decisive_changes"]:
        tc.log(f"  {f['check']}: {f['change']} changes {f['codes']} (years {f['years_read'][0]}-{f['years_read'][-1]})"
               f"{'; accepted: ' + f['accepted_by'] if f['accepted_by'] else ''}")
    for f in r["reported_changes"]:
        tc.log(f"  (reported read) {f['check']}: {f['change']} changes {f['codes']}")
    if r["missing_tables"]:
        tc.log(f"  correlation tables missing: {r['missing_tables']}")
    if r["stop"]:
        raise tc.StopForAmendment("listed codes change scope between HS editions inside the years read: " +
                                  "; ".join(f"{f['check']} {f['change']} {f['codes']}" for f in r["decisive_changes"]
                                            if not f["accepted_by"]))
    tc.log("  editions: no listed code changes scope inside the years read")
