"""Every check of spec/revamp-2026-10.md, in the spec's order, with its stop rule.

    python3 -I pipeline/tr_run.py            (after tr_baci.py and tr_complexity.py; run_trade_revamp.sh calls it)

Order: the edition check (a listed code that changes scope inside the years read stops the run before any value is
read); TR-1b first ("TR-1b is computed first"), then TR-1a, TR-1c, TR-2a, TR-2b, TR-2c, TR-3a, TR-3b, TR-4a, TR-4b,
TR-4c, TR-5a, TR-5b, TR-6a, TR-7a, TR-7b, TR-8a, TR-8b, and the measurements TR-M1 to TR-M4. A check that cannot be
had says so in its own record ("not run" by its rule); a crash is recorded in data/checks/_run.json and the run goes
on, exiting 1 at the end. Exit 3 is the edition stop.
"""
from __future__ import annotations

import sys
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tr_common as tc  # noqa: E402

PREREQ = ["bps_api_codes", "bps_api_chapters", "bps_books", "bps_partners", "bps_tables", "bps_brs", "concordances",
          "hs_editions", "muv", "wdi", "seki", "heesi", "kementan", "lakin", "usgs", "claims", "tr2c_lines",
          "pinksheet", "sakernas"]


def preflight() -> list[str]:
    missing = [n for n in PREREQ if not (tc.INPUTS / n / "manifest.json").exists()]
    for f in ("baci_hs92/idn.parquet", "baci_hs92/exp6.parquet", "baci_hs12/exp6.parquet", "complexity/hs92.parquet",
              "complexity/hs12.parquet"):
        if not (tc.DERIVED / f).exists():
            missing.append(f"derived/{f}")
    return missing


def main() -> int:
    import tr_editions
    import tr_check_basket as b
    import tr_check_complexity as cx
    import tr_check_food as fd
    import tr_check_fuel as fu
    import tr_check_goods as gd
    import tr_check_metals as mt
    import tr_check_palm as pm
    import tr_check_payoff as po

    miss = preflight()
    if miss:
        tc.log(f"missing before the run: {miss}")
        return 2
    ed = tr_editions.check()
    if ed["stop"]:
        raise tc.StopForAmendment("listed codes change scope between HS editions inside the years read (see "
                                  "data/checks/_editions.json)")
    done, errors = {}, {}

    def go(cid, fn):
        try:
            done[cid] = fn()["status"]
        except tc.StopForAmendment:
            raise
        except Exception as e:                      # recorded, and the run goes on
            errors[cid] = "".join(traceback.format_exception_only(type(e), e)).strip()
            tc.log(f"{cid}: ERROR {errors[cid][:200]}")
            tc.write_json(tc.CHECKS / "_errors" / f"{cid}.txt.json", {"id": cid, "traceback": traceback.format_exc()})

    go("TR-1b", b.run_tr1b)
    tr1b = done.get("TR-1b")
    steps = [("TR-1a", lambda: b.run_tr1a(tr1b)), ("TR-1c", b.run_tr1c), ("TR-2a", fu.run_tr2a),
             ("TR-2b", fu.run_tr2b), ("TR-2c", fu.run_tr2c), ("TR-3a", lambda: pm.run_tr3a(tr1b)),
             ("TR-3b", pm.run_tr3b), ("TR-4a", mt.run_tr4a), ("TR-4b", mt.run_tr4b), ("TR-4c", mt.run_tr4c),
             ("TR-5a", lambda: gd.run_tr5a(tr1b)), ("TR-5b", gd.run_tr5b), ("TR-6a", fd.run_tr6a),
             ("TR-7a", po.run_tr7a), ("TR-7b", po.run_tr7b), ("TR-8a", cx.run_tr8a), ("TR-8b", cx.run_tr8b),
             ("TR-M1", b.run_trm1), ("TR-M2", fu.run_trm2), ("TR-M3", gd.run_trm3), ("TR-M4", fd.run_trm4)]
    for cid, fn in steps:
        go(cid, fn)
    import tr_bps_data as bd
    tc.write_json(tc.CHECKS / "_bps_book_choices.json", {"rule": bd.__doc__.split("- before 2023:")[1].split("- codes")[0]
                                                         .strip(), "choices": bd.CHOICES})
    tc.write_json(tc.CHECKS / "_run.json", {"finished_utc": tc.utc_now(), "statuses": done, "errors": errors,
                                            "spec": tc.SPEC, "code_md5": tc.code_hashes()})
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
