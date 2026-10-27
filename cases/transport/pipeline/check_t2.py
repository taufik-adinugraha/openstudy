"""Check T-2 (spec/plan-2026-10.md): the imported rider counts reproduce what the operators publish. A data gate on the
import, not a finding: BPS takes its figures from the same operators.

    python3 pipeline/check_t2.py     # writes data/checks/T-2.json

Pass marks, as the spec fixes them: KRL 2025 within 0.5% of KAI Commuter's total; MRT 2025 within 3% of MRT Jakarta's;
TransJakarta's first quarter of 2026 equal to Dishub's. The imported counts come from data/records (riders_bps.json,
riders_dki.json); the operators' totals from the verified outside facts (data/records/context.json), never typed here.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
REC = CASE / "data" / "records"
OUT = CASE / "data" / "checks" / "T-2.json"


def fact(facts: dict, fid: str, key: str):
    f = facts.get(fid)
    if f is None:
        raise SystemExit(f"fact {fid} is not among the verified facts; T-2 cannot run")
    return f["values"][key], f["url"]


def main() -> None:
    nat = json.loads((REC / "riders_bps.json").read_text())
    dki = json.loads((REC / "riders_dki.json").read_text())
    facts = {f["id"]: f for f in json.loads((REC / "context.json").read_text())["facts"]}

    krl_bps = nat["lines"]["krl_jabodetabek"]["years"]["2025"]["riders"]
    krl_op, krl_url = fact(facts, "krl_riders_2025_kci", "krl_jabodetabek_2025")
    mrt_bps = nat["lines"]["mrt_jakarta"]["years"]["2025"]["riders"]
    mrt_dki = dki["lines"]["mrt_jakarta"]["years"]["2025"]["riders"]
    mrt_op, mrt_url = fact(facts, "mrt_riders_2025_operator", "riders_2025")
    tj_q1 = sum(dki["lines"]["transjakarta"]["months"][m] for m in ("2026-01", "2026-02", "2026-03"))
    tj_op, tj_url = fact(facts, "transjakarta_riders_q1_2026_dishub", "riders_q1_2026")

    parts = {
        "krl_2025": {"imported": krl_bps, "operator": krl_op, "gap_share": abs(krl_bps - krl_op) / krl_op, "mark": 0.005,
                     "imported_from": "BPS variable 72 (thousands of riders, so the last three digits are rounding)", "operator_source": krl_url},
        "mrt_2025": {"imported": mrt_bps, "operator": mrt_op, "gap_share": abs(mrt_bps - mrt_op) / mrt_op, "mark": 0.03,
                     "imported_from": "BPS variable 72", "also_bps_dki_1318": mrt_dki, "operator_source": mrt_url},
        "transjakarta_q1_2026": {"imported": tj_q1, "operator": tj_op, "gap_share": abs(tj_q1 - tj_op) / tj_op, "mark": 0.0,
                                 "imported_from": "BPS Jakarta variable 1324, January to March 2026", "operator_source": tj_url},
    }
    for p in parts.values():
        p["pass"] = p["gap_share"] <= p["mark"] + 1e-12
        p["gap_share"] = round(p["gap_share"], 6)
    status = "pass" if all(p["pass"] for p in parts.values()) else "fail"
    out = {"id": "T-2", "status": status, "value": {k: v["gap_share"] for k, v in parts.items()}, "ci": None,
           "pass_mark": "KRL 2025 within 0.5% of KAI Commuter's total; MRT 2025 within 3% of MRT Jakarta's; TransJakarta Q1 2026 equal to Dishub's",
           "parts": parts,
           "inputs": ["data/records/riders_bps.json (BPS var 72)", "data/records/riders_dki.json (BPS Jakarta vars 1324, 1318)",
                      "data/records/context.json (verified operator totals)"],
           "notes": "A data gate on the import. The research had already seen these totals agree before the spec, so this is not a finding.",
           "computed_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=1))
    print(f"T-2: {status.upper()}  " + "; ".join(f"{k} gap {v['gap_share']:.4%} (mark {v['mark']:.1%})" for k, v in parts.items()))


if __name__ == "__main__":
    main()
