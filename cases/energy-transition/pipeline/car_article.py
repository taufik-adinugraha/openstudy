"""The electric-car article's own record: web/src/data/car_article.json.

It holds what the article at /electric-car/article/ prints and no other record holds, and computes no result:
  - the commits that date the car study's plans, code and results, read from git, each checked to resolve;
  - the pass marks and the expected results as the two plans word them, each found word for word in the plan as it stood
    at the commit that froze it;
  - three figures quoted from outside sources, each found word for word in a saved copy of the source.
It refuses to write if a commit does not resolve or a quote is not found. Run from the repo root:
  python3 -I cases/energy-transition/pipeline/car_article.py           # check, then write
  python3 -I cases/energy-transition/pipeline/car_article.py --check   # check only
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CASE = ROOT / "cases" / "energy-transition"
OUT = CASE / "web" / "src" / "data" / "car_article.json"
EV_AIR_SOURCES = ROOT / "docs" / "energy-transition" / "research" / "sources" / "ev-air"
CASE_SOURCES = CASE / "data" / "raw" / "sources"

PROOF_PLAN = "docs/energy-transition/efficiency-proof.md"
AIR_PLAN = "docs/energy-transition/ev-air-plan.md"

# Each commit, what it holds, and one file it must touch (a check that the id names the commit meant).
COMMITS = [
    ("proof-plan", "3f514f39bd22d3aec146126ba7919216d7e349f9", PROOF_PLAN,
     "The energy proof's plan: its data, method, checks and pass marks, before any result was computed"),
    ("proof-amendments", "88ed42335cd40c6c56e9fb988a31158b31eaa720", PROOF_PLAN,
     "Its four amendments, written when the first run stopped at the two checks on the code, before any check result"),
    ("proof-code", "c699a25c5a74bf796fd99dcb9f528bd1919f24de", "cases/energy-transition/pipeline/efficiency.py",
     "The code, the result records, and the plan's section on what was found after the results, committed together"),
    ("proof-later-1", "99af19c7e830700cee7fca3f49dd4a8dbcfe5ea6", "cases/energy-transition/web/src/data/efficiency.json",
     "Two readings added after the results, the Rimac's fuel burned on the grid and the Civic's; no check changed"),
    ("proof-later-2", "573cdd9b9ae38d9c8c6ae9370800a0ebbe3b68de", "cases/energy-transition/web/src/data/car.json",
     "The emission caps also set against the Brio without its petrol's supply chain; the Brio's price"),
    ("proof-later-3", "da3b428735d73731b7d3c11b88b97323ab305266", "cases/energy-transition/web/src/data/car.json",
     "The home battery's price taken per usable kWh"),
    ("air-plan", "60e6d51d3dd42d60636d583ba8dc0aab89a7affa", AIR_PLAN,
     "The air study's plan with its amendment, and its sources, before any number of parts A, B or C was computed"),
    ("air-results", "09c69493a4c93baff4f938a02fdd5db719ec2def", "cases/energy-transition/pipeline/ev_air.py",
     "The air study's code, inputs and results"),
    ("air-later", "9bdda731b1842196f865f518053872e4ff045a65", "cases/energy-transition/pipeline/ev_air_inputs.json",
     "The OECD's range for PM10 added to the air study's inputs; no sum uses it"),
]

# The plans' own words, as frozen: (key, plan, commit, text). Table rows are matched as the plan writes them.
PLAN_TEXT = [
    ("proof.claim", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9",
     "The story's claim being tested (Part two): \"Engines are wasteful. Most of the energy in a litre of petrol leaves as "
     "heat. To move one km, the Honda Brio uses 2.4 megajoules of energy and the Wuling 0.5.\" The second half is the ICCT's; "
     "nothing on the page shows the first half, and a Brio and a Wuling are not the same car."),
    ("proof.mean.E-1", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9",
     "E-1 or E-2 fail: the story's \"far less energy\" is too strong and is rewritten."),
    ("proof.mean.E-3", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9",
     "E-3 fails: \"most of the energy leaves as heat\" comes off the page."),
    ("proof.mean.E-7", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9",
     "E-7(b) fail: the story cannot say coal power beats petrol on energy for a same-size car. It must say the gap comes from "
     "what isn't coal, and from small cars, and the all-coal row in Part two must be read with that in mind. This is the "
     "check most likely to change the story, and it is published either way."),
    ("proof.mean.all", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9",
     "A failed check is published as failed, on the page and in the article."),
    ("air.question", AIR_PLAN, "60e6d51d3dd42d60636d583ba8dc0aab89a7affa",
     "So the plan first works out how big the effect could be, then asks whether the satellite record could see an effect "
     "that size, and only then looks for it."),
    ("air.expected", AIR_PLAN, "60e6d51d3dd42d60636d583ba8dc0aab89a7affa",
     "Expected, written down now: EA-1 fails (too few yet), and EA-2 fails or can't tell. Neither result would mean electric "
     "cars don't help: the Sunday check (T-11) already shows that fewer exhausts mean less NO2."),
    ("air.wording.pass", AIR_PLAN, "60e6d51d3dd42d60636d583ba8dc0aab89a7affa",
     "\"Electric cars are already making Jakarta's air cleaner, as seen from space\": only if EA-1 and EA-2 both pass."),
    ("air.wording.c3", AIR_PLAN, "60e6d51d3dd42d60636d583ba8dc0aab89a7affa",
     "If W is above 100 percent, the result says that electric cars alone could not make a change the satellite could see"),
]

# The energy proof's four amendments, and what its "After the results" section records, as the plan words them:
# (number or key, title, text), checked as "**A<n>. <title>** <text>" and "- **<title>** <text>" in the plan at the commit.
AMEND_COMMIT, AFTER_COMMIT = "88ed42335cd40c6c56e9fb988a31158b31eaa720", "c699a25c5a74bf796fd99dcb9f528bd1919f24de"
AMEND_INTRO = "The run stopped at the two gates, so no check from E-1 to E-7 had been computed when these were written."
AMENDMENTS = [
    (1, "The Leaf gate named the wrong record.",
     "The plan said the code must reproduce Thomas's 94% and 74% \"from the 2012 list\". Reading the paper properly: those two values "
     "use Argonne's own measured energy, paired with the EPA's coefficients, not the EPA list's result. On the EPA list the same car "
     "gives 97% and 82%, because the list's figures for that car are lower than Argonne's. What the code can be held to is the part "
     "that is its own work, the energy at the wheels. New gate: (a) the 2012 Leaf's wheel energy on the city test within 2% of the "
     "paper's 5,762 kJ over the 11.99 km test; (b) on the 2012 and 2013 lists, the median plain petrol share within Thomas's "
     "published ranges for model year 2013, 15.4–20.4% city and 23.8–30.8% highway."),
    (2, "Electric results come from the EPA's lab figures, not the test list's result column.",
     "The unit gate failed: 307 of 365 within 5%, against the 90% required. The list's electric results are not only in two units. "
     "For GM's cars they sit about 1.43 times the lab figure, which is one over the 0.7 the EPA uses to adjust labels, and other "
     "makers differ in other ways. As the plan says, those rows are not used. Instead, an electric car's energy is the `UCity` and "
     "`UHighway` figures in `fe`, which the EPA publishes unadjusted for every model in MPGe, and the test list supplies only its "
     "weight and A, B, C. Where several `fe` versions fit one test name their lab figures must agree within 10%, or the test is left out."),
    (3, "Wider name matching for petrol.",
     "Exact names lost 35% of city tests and nearly every Mercedes, Nissan, Mazda, Genesis and Infiniti. A test now also matches on "
     "make, model family and engine size. If `fe` shows both a plain and a hybrid version at that engine size, the test is left out "
     "as ambiguous. Words in the test's own name (hybrid, HEV, MHEV, PHEV) settle it first. Leftovers are counted and reported."),
    (4, "The heat test (E-6).",
     "Many electric SC03 rows have no result. They, too, can only be read where the same car's city row agrees with the EPA's lab "
     "figure within 5%, which shows that maker reports the lab value. If fewer than 10 configurations qualify, E-6 is recorded as "
     "not testable on these records: not passed, not failed."),
]
AFTER_INTRO = ("Results as first run: E-1, E-2, E-3, E-4, E-7a passed; E-5 failed (electric 79.9% against a mark of 80%); E-6 not "
               "testable (one electric configuration); E-7b failed (1.3% above the Brio).")
AFTER = [
    ("Losses in the wires.", "The plan's 8.3% is ESDM's figure for its 2025 review. Table 6.4.8 gives 8.58% for 2024, the year of "
     "every other input here. Corrected: E-7b moved from 1.3% to 1.6% above the Brio."),
    ("The coal table.", "The story called the coal figure PLN's own plants only. A note on PLN's Table 24 says it covers PLN's, "
     "leased, IPP and project plants, while the kWh are PLN's own. Stated on the page, with a reading on the Java rows alone (31.6%)."),
    ("ESDM's own figure.", "Table 6.4.8 also gives PLN's plants an average thermal efficiency of 23.93% in 2024, method unstated, "
     "below the 28.2% (coal) and 33.0% (gas and oil) used here. Reported as the other end of the range. Neither end is a check."),
    ("The basis of the size-of-a-Brio car.", "The plan's \"the Brio's energy\" doesn't say on whose factor. The code uses the EPA's "
     "8.90 kWh a litre, the basis of the ratio. Now stated on the page, with the fuel count on ESDM's factors for both cars."),
]
AFTER_OUTCOME = "None changed an outcome."

# Pass marks as the plans' tables give them: (id, plan, commit, question, passes if)
PLAN_CHECKS = [
    ("E-1", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9", "Does the electric twin use far less energy?",
     "Median petrol-to-electric ratio at least 3, and every twin at least 2"),
    ("E-2", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9",
     "Is the hungriest electric car on sale still below the thriftiest plain petrol car?",
     "In model year 2026, the highest-use electric car uses less per km than the lowest-use plain petrol car"),
    ("E-3", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9", "Does most of the energy in petrol fail to reach the wheels?",
     "On both city and highway, at least 95% of plain petrol configurations deliver under half. Replication: city median within "
     "14–25%, highway median within 22–35% (Oak Ridge's published ranges, widened for newer cars). A miss on replication is "
     "investigated before anything is written"),
    ("E-4", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9", "Does an electric car deliver most of what it takes from the wall?",
     "City median at least 77% (the US government's \"over 77%\") and highway median at least 65%"),
    ("E-5", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9", "Does traffic hurt petrol and not electric?",
     "At least 90% of plain petrol configurations use more per km in the city than on the highway; at least 80% of electric ones use less"),
    ("E-6", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9", "Does the gap survive heat with the air conditioning on?",
     "On the SC03 test (35°C, 40% humidity, sun lamps, AC on), the median plain petrol car uses at least 2.5 times the median "
     "electric car per km, with both groups limited to the same weight band, and at least 10 electric configurations"),
    ("E-7", PROOF_PLAN, "3f514f39bd22d3aec146126ba7919216d7e349f9",
     "Traced back to the fuel burned in Indonesia, does the electric car still use less?",
     "Fuel burned per 100 km on an all-coal grid at least 10% below the petrol car's own fuel, for (a) the ICCT's Brio and Wuling, "
     "and (b) a same-size electric car, meaning the Brio's energy divided by the E-1 median ratio. Reported for today's grid as well"),
    ("EA-1", AIR_PLAN, "60e6d51d3dd42d60636d583ba8dc0aab89a7affa", "Electric vehicles are now enough to show in Jakarta's air",
     "B-2's upper bound for 2026 is at least C-2"),
    ("EA-2", AIR_PLAN, "60e6d51d3dd42d60636d583ba8dc0aab89a7affa", "Jakarta's NO2 has fallen in step with electric vehicles",
     "Across 2019–2026, the yearly weather-adjusted NO2 (C-1), as a ratio to the control box, falls as the electric share (A-2) "
     "rises: slope below zero with its 95% interval below zero. Not run if fewer than 6 years have 100 valid days"),
]

# Figures quoted from outside sources that no other record holds: (key, saved copy, quotes, values)
QUOTED = [
    ("oecd_pm25", EV_AIR_SOURCES / "oecd-nonexhaust" / "oecd-2020-non-exhaust-particulate-emissions.txt",
     ["Although lightweight EVs emit an estimated 11-13% less PM2.5 than ICEV equivalents, heavier weight EVs emit an "
      "estimated 3-8% more PM2.5"],
     {"light_less_lo": 11, "light_less_hi": 13, "heavy_more_lo": 3, "heavy_more_hi": 8, "page": 9}),
    ("icct_lhv", CASE_SOURCES / "icct-lca-indonesia-2023.txt",
     ["the energy content, as expressed by the lower heating value (LHV, in MJ/L)", "Fossil gasoline Fossil 32.1 19.9 0 73.4"],
     {"petrol_mj_l": 32.1, "table": 8}),
    ("lestari_egu", EV_AIR_SOURCES / "lestari-jakarta-inventory" / "egu23-6686-abstract.html",
     ["The total 2015 emissions of", "were estimated at around 53 kt, 144 kt",
      "The biggest contribution for NOx, CO, BC and NMVOC emissions originated from road transportation sector which "
      "contributed about 57%, 93% and 75%, 96% respectively", "Heavy duty vehicles contribute the most"],
     {"nox_kt": 53, "road_nox_pct": 57, "year": 2015}),
]


def _flat(s: str) -> str:
    for ch in (" ", " ", " ", "​"):
        s = s.replace(ch, " ")
    return re.sub(r"\s+", " ", s).strip()


def _saved(p: Path) -> str | None:
    if not p.exists():
        return None
    raw = p.read_bytes().decode("utf-8", errors="replace")
    if p.suffix in (".html", ".htm"):
        raw = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", raw)
        raw = html.unescape(re.sub(r"(?s)<[^>]+>", " ", raw))
    return _flat(raw)


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True, capture_output=True, text=True).stdout


def build() -> tuple[dict, list[str]]:
    problems: list[str] = []
    commits = []
    for key, full, must, what in COMMITS:
        try:
            kind = _git("cat-file", "-t", full).strip()
        except subprocess.CalledProcessError:
            kind = ""
        if kind != "commit":
            problems.append(f"{key}: {full} does not resolve to a commit")
            continue
        when, = _git("log", "-1", "--format=%cI", full).split()
        files = [f for f in _git("show", "--name-only", "--format=", full).splitlines() if f.strip()]
        case_files = [f for f in files if f.startswith(("cases/energy-transition/", "docs/energy-transition/"))]
        if must not in files:
            problems.append(f"{key}: {full[:8]} does not touch {must}")
        commits.append({"key": key, "id": full[:8], "commit": full, "time": when, "what": what, "files": case_files})

    plans: dict[str, str] = {}

    def plan_at(path: str, commit: str) -> str:
        k = f"{commit}:{path}"
        if k not in plans:
            plans[k] = _flat(_git("show", k))
        return plans[k]

    text = {}
    for key, path, commit, quote in PLAN_TEXT:
        if _flat(quote) not in plan_at(path, commit):
            problems.append(f"{key}: not found word for word in {path} at {commit[:8]}")
        text[key] = quote
    amend = []
    plan_a = plan_at(PROOF_PLAN, AMEND_COMMIT)
    if _flat(AMEND_INTRO) not in plan_a:
        problems.append("the amendments' opening sentence is not in the plan at its commit")
    for n, title, body in AMENDMENTS:
        if _flat(f"**A{n}. {title}** {body}") not in plan_a:
            problems.append(f"amendment {n}: not found word for word in the plan at {AMEND_COMMIT[:8]}")
        amend.append({"n": n, "title": title, "text": body})
    after = []
    plan_r = plan_at(PROOF_PLAN, AFTER_COMMIT)
    for t in (AFTER_INTRO, AFTER_OUTCOME):
        if _flat(t) not in plan_r:
            problems.append(f"after the results: not found word for word: {t[:60]}")
    for title, body in AFTER:
        if _flat(f"- **{title}** {body}") not in plan_r:
            problems.append(f"after the results, {title} not found word for word in the plan at {AFTER_COMMIT[:8]}")
        after.append({"title": title, "text": body})
    checks = []
    for cid, path, commit, question, mark in PLAN_CHECKS:
        row = _flat(f"| {cid} | {question} | {mark} |")
        if row not in plan_at(path, commit):
            problems.append(f"{cid}: its row is not in {path} at {commit[:8]}")
        checks.append({"id": cid, "question": question, "mark": mark, "plan_commit": commit[:8]})

    quoted = {}
    for key, path, quotes, values in QUOTED:
        t = _saved(path)
        if t is None:
            problems.append(f"{key}: no saved copy at {path.relative_to(ROOT)}")
            continue
        for qt in quotes:
            if _flat(qt) not in t:
                problems.append(f"{key}: NOT FOUND word for word: {qt[:90]}")
        quoted[key] = {**values, "quotes": quotes}

    doc = {
        "note": "What the electric-car article prints that no other record holds. Commits are read from git; the plans' words "
                "and the outside figures are checked word for word before this is written. Nothing here is a result.",
        "commits": commits,
        "plan_text": text,
        "plan_checks": checks,
        "amendments": {"commit": AMEND_COMMIT[:8], "intro": AMEND_INTRO, "items": amend},
        "after_results": {"commit": AFTER_COMMIT[:8], "intro": AFTER_INTRO, "items": after, "outcome": AFTER_OUTCOME},
        "quoted": quoted,
    }
    return doc, problems


def main() -> None:
    doc, problems = build()
    for p in problems:
        print("  PROBLEM", p)
    if problems:
        sys.exit("  not written: a commit, a plan's words or a quote failed")
    print(f"  {len(doc['commits'])} commits resolve; {len(doc['plan_text'])} passages and {len(doc['plan_checks'])} pass marks "
          f"found in the plans; {sum(len(v['quotes']) for v in doc['quoted'].values())} outside quotes found")
    if "--check" in sys.argv[1:]:
        return
    OUT.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n")
    print(f"  wrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
