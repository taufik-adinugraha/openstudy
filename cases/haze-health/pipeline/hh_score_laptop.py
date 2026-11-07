"""Pass 1 of the scoring (spec Amendment 2, 7 November 2026): the gates, checks and measures that rest only on data the
laptop list collects, scored before the December pull, in the spec's order among themselves.

    python -I hh_score_laptop.py

- G-1   Ground complete (NEA's valid window days; AERONET's daily values per site and season, files as refreshed on
        7 November 2026 and not refreshed again before the December pass).
- G-7   The school-order register.
- Q4-2  The Singapore clean test on the data.gov.sg years (the week holding 1 April 2014 to the end of 2019); 2019 is
        the only decisive year until the CDA permits its bulletins in writing. Needs data/inputs/sg_public_holidays/
        holidays.json (hh_fetch_laptop.py sg-holidays).
- M-5   Its Singapore part (measured days above 55, 37.5 and 15 for each season); Malaysia and Brunei wait.
- PT-4  Whether Singapore's 24-hour PSI reached 300 in the 2026 window (the other seasons reported beside).

Every other gate, check and measure waits for the December pull and is scored by hh_score.py from step 1, in the
spec's order. data/checks/_pass1.json records what this pass scored and what waits, so the pages can say which is
which. Nothing here prints a value that answers a question; the records hold them.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hh_common as c  # noqa: E402
import hh_gates as g  # noqa: E402
import hh_ground as gr  # noqa: E402
import hh_measures as ms  # noqa: E402
import hh_register as reg  # noqa: E402
import hh_score as S  # noqa: E402
import hh_score_questions as sq  # noqa: E402

PASS1 = ("G-1", "G-7", "Q4-2", "M-5", "PT-4")
AMENDMENT = "spec Amendment 2, 7 November 2026 (scoring in two passes)"
WAITING = "waits for the December pull (decision 13; Amendment 2): scored then, in the spec's order"


def main() -> int:
    c.setup_log("score_pass1")
    nea_d, psi = S.nea_tables()
    nea_in = c.inputs_identity(c.RAW / "nea", c.RAW / "aeronet")
    # G-1
    g1n = g.g1_nea(nea_d)
    g1a = g.g1_aeronet(S.aeronet())
    c.record("G-1", "Ground complete", "NEA >= 80% valid window days; AERONET >= 30 daily values", "see seasons",
             inputs=nea_in, nea=g1n, aeronet=g1a, scoring_pass=1, amendment=AMENDMENT,
             note="AERONET-based results wait for the owner's note to the site PIs; the AERONET files are those "
                  "refreshed on 7 November 2026 and are not refreshed again before the December pass")
    # G-7
    g7 = reg.g7(reg.load(), reg.province_regencies())
    c.record("G-7", "School-order register", ">= 80% of regencies with closed dates for >= 80% of orders, >= 10",
             g7["status"], inputs=c.inputs_identity(c.REGISTER), scoring_pass=1, amendment=AMENDMENT,
             **{k2: v for k2, v in g7.items() if k2 != "status"})
    # Q4-2 (records itself, or records that it waits)
    sq.singapore_clinics()
    rec = c.read_json(c.CHECKS / "Q4-2.json")
    if rec is not None:
        rec["scoring_pass"] = 1
        rec["amendment"] = AMENDMENT
        rec["inputs"] = c.inputs_identity(c.RAW / "nea", c.RAW / "sg_polyclinic", c.INPUTS / "sg_public_holidays")
        rec["decisive_years_now"] = [2019]
        c.write_json(c.CHECKS / "Q4-2.json", rec)
    # M-5, Singapore part
    c.record("M-5", "Across borders", "measured", "measured", inputs=c.inputs_identity(c.RAW / "nea"),
             singapore_measured=ms.m5_singapore(nea_d), malaysia_brunei_models={"waiting": WAITING},
             label="Malaysia and Brunei from models only, WorldPop 2026 people inside their Natural Earth polygons",
             scoring_pass=1, amendment=AMENDMENT)
    # PT-4
    pmax = gr.psi_max_by_day(psi)
    c.record("PT-4", "Singapore's PSI and MOE's closure level", "measured", "measured",
             inputs=c.inputs_identity(c.RAW / "nea"), detail=ms.pt4(pmax),
             by_season={y: ms.pt4(pmax, y) for y in c.SEASONS}, scoring_pass=1, amendment=AMENDMENT)
    scored = [cid for cid in PASS1 if (c.CHECKS / f"{cid}.json").exists()
              and c.read_json(c.CHECKS / f"{cid}.json").get("status") != "waiting for an amendment"]
    waiting = [cid for cid in c.CHECK_ORDER if cid not in scored]
    c.write_json(c.CHECKS / "_pass1.json", {
        "pass": 1, "amendment": AMENDMENT, "computed_utc": c.utc_now(), "scored": scored, "waiting": waiting,
        "waiting_why": WAITING, "partly": {"M-5": "Singapore measured now; Malaysia and Brunei from models in December"},
        "spec": c.SPEC, "code_sha256": c.code_hashes()})
    c.log(f"pass 1 done: scored {scored}; {len(waiting)} wait for December")
    return c.OK


if __name__ == "__main__":
    c.main_guard(main)
