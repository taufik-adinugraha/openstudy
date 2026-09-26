"""Candidate reference discs for the orchestrator: for each failed disc, and for Phnom Penh (none named).

Land cover (Impact Observatory 2020) and terrain (GEDTM30) only, the geology proxy being high ground
(granite and limestone hills in the deltas, uplands and terraces elsewhere). No velocity, coherence or
interferogram is read. Each candidate is re-checked with discs.check_disc (rule B1) and against the spacing
rules. Writes data/disc_proposals.json. PROPOSALS ONLY: nothing here enters config.py.
"""

from __future__ import annotations

import json
import time
import urllib.request

import config
from common import disc_centres, utcnow, write_json
from discs import check_disc, scan

OUT = config.DATA / "disc_proposals.json"

# failed disc -> search region (w, s, e, n) and the least mean disc height that counts as high ground
SEARCH = {
    ("mekong", "R1"): ((105.00, 10.05, 105.45, 10.45), 8.0),
    ("mekong", "R3"): ((104.60, 10.00, 105.05, 10.40), 8.0),
    ("pekalongan", "R1"): ((109.45, -7.15, 109.80, -6.95), 40.0),
    ("pekalongan", "R3"): ((109.45, -7.15, 109.80, -6.95), 40.0),
    ("hanoi", "R3"): ((105.50, 20.75, 105.85, 21.00), 10.0),
    ("phnom_penh", "new"): ((104.55, 11.20, 105.30, 11.95), 10.0),
}


def name_of(lon: float, lat: float) -> str:
    """Reverse geocode for a human name (OSM Nominatim, one request per second, identifying agent)."""
    url = (f"https://nominatim.openstreetmap.org/reverse?format=jsonv2&zoom=14&lat={lat}&lon={lon}"
           "&accept-language=en")
    req = urllib.request.Request(url, headers={"User-Agent": "openstudy-sinking-cities/0.1 (research VM)"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            d = json.load(r)
        time.sleep(1.1)
        return d.get("display_name", "")
    except Exception as e:  # naming is a convenience; never decides anything
        return f"(no name: {e})"


def pick(cands: list[dict], keep_away: list[tuple[float, float]], n: int = 5) -> list[dict]:
    # nearest high ground first (5 km bins from the site bbox), then the most stable cells
    cands = sorted(cands, key=lambda d: (int(d["dist_bbox_km"] // 5), -d["stable_cells_est"]))
    out: list[dict] = []
    for c in cands:
        p = (c["lon"], c["lat"])
        if any(config._km(p, q) < config.DISC_MIN_PAIR_KM for q in keep_away):
            continue
        if any(config._km(p, (o["lon"], o["lat"])) < 3.0 for o in out):
            continue
        out.append(c)
        if len(out) >= n:
            break
    return out


def main() -> None:
    res = {"written": utcnow(), "rule": "decisions.B1 via discs.check_disc; high ground from GEDTM30",
           "note": "proposals for the orchestrator; not committed to config", "proposals": {}}
    checked = json.loads((config.DATA / "discs.json").read_text())
    for (site, rid), (region, min_h) in SEARCH.items():
        passing = []
        if config.SITES[site]["reference"]:
            for d, (kind, nm, lon, lat) in zip(checked["sites"][site]["discs"], disc_centres(site)):
                if d["status"] == "pass":
                    passing.append((lon, lat))
        print(f"[propose] {site} {rid}: scanning {region} (mean height >= {min_h} m)", flush=True)
        cands = scan(site, region, min_h=min_h)
        best = pick(cands, passing, n=8)
        rows = []
        for c in best:
            r = check_disc(c["lon"], c["lat"], "candidate")
            r["place"] = name_of(c["lon"], c["lat"])
            r["dist_bbox_km"] = c["dist_bbox_km"]
            r["dist_to_passing_discs_km"] = [round(config._km((c["lon"], c["lat"]), q), 1) for q in passing]
            rows.append(r)
            print(f"   {c['lon']:.3f} {c['lat']:.3f} {r['status']} stable={r['stable_cells']} "
                  f"farm={r['farmland_share']} h={r['height_median_m']} relief={r['relief_p90_p10_m']} "
                  f"bbox+{c['dist_bbox_km']} km  {r['place'][:90]}", flush=True)
        res["proposals"][f"{site}/{rid}"] = {"region": region, "min_mean_height_m": min_h,
                                             "n_lattice_candidates": len(cands), "candidates": rows}
        write_json(OUT, res)


if __name__ == "__main__":
    main()
