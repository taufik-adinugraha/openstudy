"""The technical article's own record: what the article states that the pages' results.json leaves out, written as
web/src/data/article_record.json for web/src/pages/article.astro.

    python3 pipeline/article_record.py --fetch    # save the text of each outside source (needs pymupdf for a PDF)
    python3 pipeline/article_record.py            # write web/src/data/article_record.json

results.json (pipeline/revamp_results.py) carries each check's result to both pages and holds back the records' notes,
inputs and computing times, which are written for us. A paper has to state some of what is in them: which product and
version the fire record and the dryness are made of and the day one hands over to the next, which year each map shows,
when each check was computed, what a second run of a check changed, and how many random pairings the first check's
permutation test drew. This script reads those from data/checks and
data/measurements and writes them as dates, numbers and yes/no values, one field each. It writes no sentence: the
article's words are in article.astro.

Every date is read from a record's own text with a pattern (PATTERNS below). A text that no longer reads as its pattern
expects stops the file being written, as in revamp_results.py: a date is never typed here.

It also holds the article's own two facts from outside the study (OUTSIDE), each quoted word for word from its source.
They are checked the way pipeline/context.py checks the main page's facts, with that script's own functions: the quote
must be in the saved text of the source, and each date the article prints is read out of the quote. A fact that fails,
or whose source has not been saved, is left out, and the article then says nothing in its place.

The one small analysis here is the look at 3 August 2026, the only day of either season with no detection in the
study's record: a separate download of the same near-real-time feed for the land east of the study area
(data/season-2026-scan/east/) is counted day by day. Where those files are not on the machine, the field is left empty.
"""
from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

CASE = Path(__file__).resolve().parents[1]
CHECKS = CASE / "data" / "checks"
MEASURED = CASE / "data" / "measurements"
SCAN = CASE / "data" / "season-2026-scan"
SPEC = CASE / "spec" / "revamp-2026-10.md"
OUT = CASE / "web" / "src" / "data" / "article_record.json"

MONTHS = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november",
          "december"]
MON3 = {m[:3]: i + 1 for i, m in enumerate(MONTHS)}
ISO = r"\d{4}-\d{2}-\d{2}"

# What each text must read as, and what is taken from it. A record's wording may change; when it does, this stops.
PATTERNS = {
    # PR-2, inputs: "VIIRS_SNPP_SP collection 2 to 2026-04-27, VIIRS_SNPP_NRT after"
    "fire_standard_to": rf"VIIRS_SNPP_SP collection 2 to (?P<day>{ISO}), VIIRS_SNPP_NRT after",
    # PR-3, inputs: "... standard processing to 2026-04-27; near-real-time 2026-04-28 to 2026-10-16"
    "fire_nrt_span": rf"standard processing to (?P<std>{ISO}); near-real-time (?P<from>{ISO}) to (?P<to>{ISO})",
    # PR-2, inputs: "... consolidated parts to 2026-06-30, the EWDS intermediate stream from 2026-07-01 (fetched 22 Oct 2026)"
    "dryness_seam": rf"consolidated parts to (?P<to>{ISO}), the EWDS intermediate stream from (?P<from>{ISO}) "
                    r"\(fetched (?P<d>\d{1,2}) (?P<mon>[A-Z][a-z]{2}) (?P<y>\d{4})\)",
    # PR-2, notes: "over June 2026 the two agree exactly"
    "dryness_agree": r"over (?P<month>[A-Z][a-z]+) (?P<y>\d{4}) the two agree exactly",
    # PR-2, notes: the fire-type filter where the product has the field
    "type_rule": r"type 0 where the field exists",
    # TN-1, inputs: "Oil palm 2019, industrial and smallholder (Descals et al. 2021, ...)"
    "palm_map": r"^Oil palm (?P<y>\d{4}), industrial and smallholder",
    # TN-1, inputs: "Oil-palm extent 2016-2021 (Descals et al. 2024, ...)"
    "palm_extent": r"^Oil-palm extent (?P<a>\d{4})-(?P<b>\d{4})",
    # TN-1, inputs, the ministry's layers: "forest estate by function, June 2026, 1:250,000"
    "forest_estate": r"^forest estate by function, (?P<month>[A-Z][a-z]+) (?P<y>\d{4}),",
    "customary_forest": r"^customary forest, (?P<month>[A-Z][a-z]+) (?P<y>\d{4}),",
    # PP-3, inputs: "... canals and roads from July-September 2017 imagery"
    "canal_imagery": r"canals and roads from (?P<m1>[A-Z][a-z]+)-(?P<m2>[A-Z][a-z]+) (?P<y>\d{4}) imagery",
    # PP-3, inputs: "sumatra-261020 and kalimantan-261020 (data of 2026-10-20)"
    "roads_as_of": rf"\(data of (?P<day>{ISO})\)",
    # PP-3, notes: "... every Global Fire Atlas v20260408 fire that started 2012-2025 ..."
    "starts_span": r"fire that started (?P<a>\d{4})-(?P<b>\d{4})",
    # AN-1, notes: "rho = 0.904, one-sided Monte Carlo permutation p = 0.0000 (100,000 random pairings, seed 20261022)"
    "an1_pairings": r"one-sided Monte Carlo permutation p = [\d.]+ \((?P<n>\d{1,3}(?:,\d{3})*) random pairings, seed \d+\)",
}

# The article's facts from outside the study. `read` names the pattern that takes the dates out of the quote itself.
OUTSIDE = [
    {
        "id": "snpp_fire_data_end",
        "source": "NASA FIRMS, 'Transitioning from Suomi NPP VIIRS & OMPS: What FIRMS Users Need to Know', Earthdata blog",
        "url": "https://www.earthdata.nasa.gov/news/blog/transitioning-from-suomi-npp-viirs-omps-what-firms-users-need-know",
        "page": None,
        "quote_kind": "verbatim",
        # one sentence of the notice, in the two pieces either side of a link in it, and the line that dates the notice
        "quotes": [
            "Production and delivery of new FIRMS active fire data, imagery, and other datasets from the Suomi National "
            "Polar-orbiting Partnership",
            "satellite will cease at 13:00 Universal Time (UTC) on November 2, 2026.",
            "FIRMS Team Oct. 27, 2026",
        ],
        "read": {
            "ends": r"will cease at \d{1,2}:00 Universal Time \(UTC\) on (?P<month>[A-Z][a-z]+) (?P<d>\d{1,2}), (?P<y>\d{4})",
            "announced": r"FIRMS Team (?P<month>[A-Z][a-z]+)\.? (?P<d>\d{1,2}), (?P<y>\d{4})",
        },
    },
    {
        "id": "drought_code_400_sumatra_kalimantan",
        "source": "Field et al. 2015, 'Development of a Global Fire Weather Database', Natural Hazards and Earth System "
                  "Sciences 15:1407-1423",
        "url": "https://nhess.copernicus.org/articles/15/1407/2015/nhess-15-1407-2015.pdf",
        "page": "p. 1417",
        "pdf_page": 11,
        "quote_kind": "verbatim",
        "quotes": [
            "Field et al. (2004) estimated that the severe fire episodes in 1994 and 1997 in Sumatra and Kalimantan were "
            "associated with DC greater than DC = 400. During non-El Nino years, and on average, this DC threshold is not "
            "reached and heavy fuels, especially peat, remain too moist to burn.",
        ],
        "read": {"level": r"associated with DC greater than DC = (?P<n>\d+)"},
    },
]

problems: list[str] = []


def load(path: Path) -> dict | None:
    return json.loads(path.read_text()) if path.exists() else None


def read(name: str, text, where: str):
    m = re.search(PATTERNS[name], text or "", re.M)
    if not m:
        problems.append(f"{where}: no longer reads as '{name}' expects: {text!r}")
    return m


def month_iso(month: str, year: str) -> str | None:
    k = month.lower()
    n = MONTHS.index(k) + 1 if k in MONTHS else MON3.get(k[:3])
    return f"{int(year):04d}-{n:02d}" if n else None


def day_iso(month: str, d: str, year: str) -> str | None:
    ym = month_iso(month, year)
    return f"{ym}-{int(d):02d}" if ym else None


def next_day(iso: str) -> str:
    return (date.fromisoformat(iso) + timedelta(days=1)).isoformat()


def find_input(rec: dict, *words: str) -> dict | None:
    """The input of a record whose name (or dataset) holds every word given."""
    for i in rec.get("inputs") or []:
        label = f"{i.get('name', '')} {i.get('dataset', '')}"
        if all(w in label for w in words):
            return i
    problems.append(f"{rec.get('id')}: no input named with {words}")
    return None


def fire_and_dryness(pr2: dict, pr3: dict) -> tuple[dict, dict]:
    fire, dry = {}, {}
    f2, d2, f3 = find_input(pr2, "VIIRS"), find_input(pr2, "CEMS fire historical"), find_input(pr3, "VIIRS")
    notes = " ".join(pr2.get("notes") or [])
    if f2 and f3:
        a, b = read("fire_standard_to", f2.get("version"), "PR-2 fire input"), read("fire_nrt_span", f3.get("version"), "PR-3 fire input")
        if a and b:
            if a["day"] != b["std"] or next_day(a["day"]) != b["from"]:
                problems.append(f"PR-2 and PR-3 give different days for the end of the standard product: {a['day']}, {b['std']}, {b['from']}")
            fire = {"standard_to": a["day"], "near_real_time_from": b["from"], "near_real_time_to": b["to"],
                    # the filter on fire type is applied only where the product carries the field (the record's own note)
                    "type_filter_only_where_field_exists": bool(read("type_rule", notes, "PR-2 notes"))}
    if d2:
        s, g = read("dryness_seam", d2.get("version"), "PR-2 dryness input"), read("dryness_agree", notes, "PR-2 notes")
        if s and g:
            dry = {"consolidated_to": s["to"], "intermediate_from": s["from"], "fetched": day_iso(s["mon"], s["d"], s["y"]),
                   "streams_agree_over": month_iso(g["month"], g["y"])}
            if next_day(s["to"]) != s["from"]:
                problems.append(f"PR-2 dryness input: the two streams do not meet: {s['to']}, {s['from']}")
    # the raw files, where they are on this machine: does each product's file carry a 'type' column?
    def has_type(pattern: str):
        files = sorted(SCAN.glob(pattern))
        if not files:
            return None
        with files[0].open() as fh:
            return "type" in next(csv.reader(fh))
    fire["standard_files_have_type_column"] = has_type("bulk/*.csv")
    fire["near_real_time_files_have_type_column"] = has_type("nrt/*.csv")
    return fire, dry


def maps(tn1: dict, pp3: dict) -> dict:
    out = {}
    palm, extent = find_input(tn1, "Oil palm", "industrial"), find_input(tn1, "Oil-palm extent")
    ministry = find_input(tn1, "Forestry Ministry map service")
    canals, roads = find_input(pp3, "Drainage canals"), find_input(pp3, "OpenStreetMap roads")
    if palm and extent:
        a, b = read("palm_map", palm["name"], "TN-1 oil-palm map"), read("palm_extent", extent["name"], "TN-1 oil-palm extent")
        if a and b:
            out["oil_palm"] = {"map_year": int(a["y"]), "extent_from": int(b["a"]), "extent_to": int(b["b"])}
    if ministry:
        layers = list((ministry.get("layers") or {}).values())
        for key in ("forest_estate", "customary_forest"):
            hit = next((m for m in (re.search(PATTERNS[key], s) for s in layers) if m), None)
            if hit:
                out[key] = month_iso(hit["month"], hit["y"])
            else:
                problems.append(f"TN-1 ministry layers: none reads as '{key}' expects: {layers!r}")
    if canals:
        c = read("canal_imagery", canals.get("version"), "PP-3 canal map")
        if c:
            out["canal_imagery"] = {"from": month_iso(c["m1"], c["y"]), "to": month_iso(c["m2"], c["y"])}
    if roads:
        r = read("roads_as_of", roads.get("version"), "PP-3 roads")
        if r:
            out["roads_as_of"] = r["day"]
    s = read("starts_span", " ".join(pp3.get("notes") or []), "PP-3 notes")
    if s:
        out["fire_starts"] = {"from": int(s["a"]), "to": int(s["b"])}
    period = (tn1.get("value") or {}).get("period") or ""
    m = re.match(r"(\d{4})_(\d{4})_pooled$", period)
    if m:
        out["land_shares"] = {"from": int(m[1]), "to": int(m[2])}
    else:
        problems.append(f"TN-1: its pooled period does not read as two years: {period!r}")
    return out


def permutation_tests(an1: dict) -> dict:
    """The first check's permutation test: how many random pairings it drew (read from its notes) and how many of them
    did as well as the forecast. results.json carries its p only; with p = (k + 1) / (n + 1), k is read back from p and n,
    and must come out a whole number."""
    m = read("an1_pairings", " ".join(an1.get("notes") or []), "AN-1 notes")
    p = an1.get("permutation_p_one_sided")
    if not (m and isinstance(p, (int, float))):
        if m:
            problems.append("AN-1: no permutation_p_one_sided in its record")
        return {}
    n = int(m["n"].replace(",", ""))
    k = p * (n + 1) - 1
    if abs(k - round(k)) > 1e-6 or round(k) < 0:
        problems.append(f"AN-1: its p ({p}) is not (k + 1) / ({n} + 1) for a whole k")
        return {}
    return {"AN-1": {"pairings": n, "as_strong": int(round(k)), "p_one_sided": p}}


def computing_times() -> tuple[dict, dict, dict]:
    """Each record's computing time, the earliest of them, and what a second run of a check left unchanged."""
    times, again = {}, {}
    for p in sorted(CHECKS.glob("*.json")) + sorted(MEASURED.glob("*.json")):
        r = load(p)
        if not isinstance(r, dict) or not isinstance(r.get("computed_utc"), str) or r.get("status") == "not_run":
            continue
        times[p.stem] = r["computed_utc"]
    first = min(times.items(), key=lambda kv: kv[1]) if times else None
    for p in sorted(CHECKS.glob("*.v1.json")):
        cid = p.name[:-len(".v1.json")]
        a, b = load(p), load(CHECKS / f"{cid}.json")
        if not (a and b):
            continue
        changed = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k) and k not in ("computed_utc", "notes"))
        again[cid] = {"first_utc": a.get("computed_utc"), "again_utc": b.get("computed_utc"),
                      "same_status": a.get("status") == b.get("status"), "same_pass_mark": a.get("pass_mark") == b.get("pass_mark"),
                      "same_result": a.get("value") == b.get("value") and a.get("ci") == b.get("ci") and a.get("per_season") == b.get("per_season"),
                      # how many parts of the record differ between the two runs (its notes and computing time apart),
                      # and whether every one of them is a signal reported beside the check, which decides nothing
                      "parts_changed": len(changed), "only_secondary_changed": all(k.startswith("secondary") for k in changed)}
    return ({k: v for k, v in times.items() if not k.endswith(".v1")},
            {"record": first[0].replace(".v1", ""), "utc": first[1]} if first else {}, again)


def eastern_feed() -> dict | None:
    """The same near-real-time feed, downloaded apart for the land east of the study area: which days of its span hold
    no detection at all. None where the files are not on this machine."""
    files = sorted((SCAN / "east").glob("2026-*.csv"))
    if not files:
        return None
    days, lon, versions = {}, [], set()
    for f in files:
        with f.open() as fh:
            for row in csv.DictReader(fh):
                days[row["acq_date"]] = days.get(row["acq_date"], 0) + 1
                lon.append(float(row["longitude"]))
                versions.add(f"{row.get('satellite')}/{row.get('version')}")
    a, b = date.fromisoformat(min(days)), date.fromisoformat(max(days))
    span = [(a + timedelta(days=i)).isoformat() for i in range((b - a).days + 1)]
    return {"from": span[0], "to": span[-1], "days": len(span), "days_with_detections": sum(d in days for d in span),
            "days_without": [d for d in span if d not in days], "west_edge_deg_east": round(min(lon)),
            "one_satellite_one_product": len(versions) == 1 and "NRT" in next(iter(versions))}


def plan_commits() -> list[dict]:
    """The plan file's commits, oldest first, as git gives them: the day and time each was made."""
    try:
        out = subprocess.run(["git", "log", "--follow", "--format=%H %cI", "--", str(SPEC)], cwd=CASE, capture_output=True,
                             text=True, check=True).stdout.split("\n")
    except (OSError, subprocess.CalledProcessError):
        return []
    rows = [ln.split() for ln in out if ln.strip()]
    return [{"commit": h, "at": t} for h, t in reversed(rows)]


def outside_facts() -> tuple[list[dict], list[str]]:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import context as cx                                   # the main page's checker: the same rules for a quoted fact
    if "--fetch" in sys.argv[1:]:
        cx.fetch(OUTSIDE)
    res = cx.check(OUTSIDE)
    good, held = [], []
    for f in OUTSIDE:
        why = list(res[f["id"]]["why"])
        dates = {}
        for name, pat in f["read"].items():
            m = next((m for m in (re.search(pat, q) for q in f["quotes"]) if m), None)
            if not m:
                why.append(f"'{name}' cannot be read from the quotes")
            elif "n" in m.groupdict():
                dates[name] = int(m["n"])
            else:
                dates[name] = day_iso(m["month"], m["d"], m["y"])
        if why or None in dates.values():
            held.append(f"{f['id']}: {'; '.join(why) or 'a date did not read'}")
            continue
        good.append({"id": f["id"], "source": f["source"], "url": f["url"], "page": f["page"], "quotes": f["quotes"], **dates})
    return good, held


def main() -> None:
    need = {"PR-2": CHECKS / "PR-2.json", "PR-3": CHECKS / "PR-3.json", "PP-3": CHECKS / "PP-3.json", "TN-1": MEASURED / "TN-1.json",
            "AN-1": CHECKS / "AN-1.json"}
    recs = {k: load(p) for k, p in need.items()}
    missing = [k for k, r in recs.items() if r is None]
    if missing:
        sys.exit(f"article_record.json not written: no record for {', '.join(missing)} on this machine (data/ is not in git)")
    fire, dry = fire_and_dryness(recs["PR-2"], recs["PR-3"])
    land = maps(recs["TN-1"], recs["PP-3"])
    perm = permutation_tests(recs["AN-1"])
    times, first, again = computing_times()
    facts, held = outside_facts()
    if "--fetch" in sys.argv[1:]:
        print(f"outside sources: {len(facts)} of {len(OUTSIDE)} facts verified after fetching" + (f"; held back: {'; '.join(held)}" if held else ""))
        return
    if problems:
        sys.exit("article_record.json not written:\n  " + "\n  ".join(problems))
    out = {"generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "fire_record": fire, "dryness": dry, "maps": land, "permutation_tests": perm,
           "computed_utc": times, "first_computed": first, "computed_again": again,
           "eastern_feed_2026": eastern_feed(), "plan_commits": plan_commits(),
           "outside": facts, "outside_held_back": [h.split(":")[0] for h in held]}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"article_record.json: fire record standard to {fire.get('standard_to')}, dryness streams meet at {dry.get('intermediate_from')}; "
          f"first computed {first.get('record')} {first.get('utc')}; {len(again)} checks computed twice; "
          f"{len(facts)} of {len(OUTSIDE)} outside facts verified" + (f" (held back: {'; '.join(held)})" if held else ""))


if __name__ == "__main__":
    main()
