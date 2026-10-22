"""The end of Jakarta's 3-in-1 carpool rule, April 2016: Hanna, Kreindler and Olken's delays rerun from their data (M-D).

    python3 pipeline/carpool2016.py     # reads data/raw/hanna2017/, writes data/records/carpool2016.json

Data: Harvard Dataverse doi:10.7910/DVN/48U7GP, CC0 1.0 (Google Maps travel times queried every 10 minutes).
This follows the authors' own Stata code (code/coding/coding_appended.do, code/analysis/table_1_s2.do):
- live queries of phase 1 (query_version 0), segments marked used_in_analysis, redundant segments dropped;
- the first afternoon (31 March before 16:30) and 9 May dropped; weekdays only, up to 4 May (Ascension after);
- minutes and metres summed per road, direction, date and 10-minute slot; delay = minutes per kilometre;
- after the rule ended: dates after 4 April 2016;
- morning peak 7:00-9:59, evening peak 16:30-18:59 (the rule's hours).
Reported two ways: plain means before and after, and as the authors report it, the before mean plus the coefficient of
"after" in a regression of delay on after and direction.

This replication was first run during the research of 20 October 2026, before the case's spec; it is a replication,
not one of the spec's checks. Published (Science 357:89-93): 2.1 -> 3.1 min/km in the morning, 2.8 -> 5.3 in the evening.
"""
import csv
import json
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

import numpy as np

CASE = Path(__file__).resolve().parents[1]
ROOT = CASE / "data" / "raw" / "hanna2017" / "unz" / "submission_final"
OUT = CASE / "data" / "records"
PUBLISHED = {"morning": (2.1, 3.1), "evening": (2.8, 5.3)}
WINDOWS = {"morning": (7.0, 9.99), "evening": (16.5, 18.99)}
LIFTED_AFTER = date(2016, 4, 4)


def clean(s: str) -> str:
    return s.strip().strip('"').strip()


def main() -> None:
    meta = {}
    with open(ROOT / "data" / "query_metadata.csv", newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if clean(r["query_version"]) == "0":
                meta[int(clean(r["odid"]))] = r
    raw = []
    with open(ROOT / "data" / "raw" / "combined_v0_live.csv", newline="", encoding="utf-8") as f:
        rd = csv.reader(f)
        head = [clean(h) for h in next(rd)]
        ix = {h: i for i, h in enumerate(head)}
        for r in rd:
            try:
                t = datetime.strptime(clean(r[ix["dep_time_local"]]), "%d %b %Y %H:%M:%S")
                raw.append((int(clean(r[ix["odid"]])), t, float(clean(r[ix["duration_in_traffic_bg"]])),
                            float(clean(r[ix["distance_bg"]]))))
            except (ValueError, IndexError):
                continue
    # the distance of a segment is the mode of what Google returned for it (authors: bys odid: egen dist = mode())
    dists = defaultdict(Counter)
    for odid, _, _, d in raw:
        dists[odid][d] += 1
    dist = {o: c.most_common(1)[0][0] for o, c in dists.items()}
    cells = defaultdict(lambda: [0.0, 0.0])
    for odid, t, dur_s, _ in raw:
        m = meta.get(odid)
        if not m or clean(m["redundant"]) == "1" or clean(m["used_in_analysis"]).lower() != "yes":
            continue
        hff = round((t.hour + t.minute / 60) * 6) / 6
        if hff == 24:
            hff = 24 - 1 / 6
        d = t.date()
        if (d == date(2016, 3, 31) and hff < 16.5) or d == date(2016, 5, 9) or d > date(2016, 5, 4) or d.weekday() > 4:
            continue
        road = "sudirman" if clean(m["former3in1"]) == "1" else "rasuna" if clean(m["rasuna"]) == "1" else \
            "tentara" if clean(m["tentara"]) == "1" else None
        if road is None:
            continue
        key = (road, int(clean(m["south_to_north"]) or 0), d, hff)
        cells[key][0] += dur_s / 60
        cells[key][1] += dist[odid]
    out = {"source": "Hanna, Kreindler & Olken (2017), Science 357:89-93; data doi:10.7910/DVN/48U7GP (CC0 1.0)",
           "published": PUBLISHED, "roads": {}}
    for road in ("sudirman", "rasuna", "tentara"):
        res = {}
        for name, (a, b) in WINDOWS.items():
            obs = [(k[1], k[2] > LIFTED_AFTER, v[0] / (v[1] / 1000)) for k, v in cells.items()
                   if k[0] == road and a <= k[3] <= b and v[1] > 0]
            if not obs:
                continue
            north = np.array([o[0] for o in obs], float)
            after = np.array([o[1] for o in obs], float)
            delay = np.array([o[2] for o in obs], float)
            before_mean = float(delay[after == 0].mean())
            after_mean = float(delay[after == 1].mean())
            X = np.column_stack([np.ones_like(delay), after, north])
            coef = np.linalg.lstsq(X, delay, rcond=None)[0]
            res[name] = {"before_min_per_km": round(before_mean, 3), "after_min_per_km": round(after_mean, 3),
                         "after_as_authors_report": round(before_mean + float(coef[1]), 3),
                         "n_before": int((after == 0).sum()), "n_after": int((after == 1).sum())}
        out["roads"][road] = res
    s = out["roads"]["sudirman"]
    out["matches_published_within_0.2"] = all(
        abs(s[w]["before_min_per_km"] - PUBLISHED[w][0]) <= 0.2 and abs(s[w]["after_as_authors_report"] - PUBLISHED[w][1]) <= 0.2
        for w in WINDOWS)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "carpool2016.json").write_text(json.dumps(out, indent=1))
    for w in WINDOWS:
        print(f"Sudirman {w}: {s[w]['before_min_per_km']} -> {s[w]['after_min_per_km']} (plain), "
              f"{s[w]['after_as_authors_report']} (authors' form); published {PUBLISHED[w][0]} -> {PUBLISHED[w][1]}")
    r = out["roads"]["rasuna"]
    print(f"Rasuna Said (never restricted) evening: {r['evening']['before_min_per_km']} -> {r['evening']['after_min_per_km']}")
    print(f"matches the published figures within 0.2 min/km: {out['matches_published_within_0.2']}")


if __name__ == "__main__":
    main()
