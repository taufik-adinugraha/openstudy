"""Data for the trade video's pictures (vk build runs build() and merges its dict into V.D). Everything is read from the
study's records or from reference files on this machine, never typed.

Stage A (1 December 2026) wrote the as-of line; stage B1 (2 December 2026) adds where the economies lie on the Earth.

- D.asof: "Made <month year> · data <from> to <to>": made = the folder's last commit month (untracked: today); the window runs
  from the earliest year the video shows (figures.json wdi_first_year, 1962: the history chapter) to the study's last month
  (cases/trade-complexity/web/src/data/revamp/meta.json window.to: September 2026).
- D.geo: where each economy of the network lies on the real Earth, [lon, lat], for today.5's lanes and for graph.1, where the
  sixty lights rise off the globe before they drift to the layout's places. Each is the place the World Bank's country list
  gives (its capital city's) (cases/global-narrative/data/revamp/worldbank/countries.json, the World Bank API's own file); Taiwan, which that list
  does not hold, is the middle of its largest island in the region's map (video/cases/film/geo/sea_countries.geo.json).
- D.map, D.nickelProv: the relief map's province outlines (the energy case's, in the kit's Indonesia relief box, as the GDP pilot
  drew them) and the three nickel provinces TR-7b sums (its rule names them; the outlines file gives their shapes): each one's
  outline in lon/lat and the middle of its largest ring, where its name stands.
- D.laneEnds: where each partner group's lane ends on the Earth: China, Japan, the United States and South Korea at their capitals
  (the same list); ASEAN at the middle of its nine other members' capitals (the study's own list, pipeline/tr_common.py ASEAN9);
  the European Union at Brussels, its seat. The lanes are drawn as arcs from Jakarta; only their widths are data (figures.json).
"""
import datetime
import json
import re
import subprocess
from pathlib import Path


def build(video_dir, assets, F, cfg):
    here = Path(video_dir).resolve()
    root = here.parents[2]
    meta = json.loads((root / "cases/trade-complexity/web/src/data/revamp/meta.json").read_text())

    # ── the as-of line ──
    try:
        made = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "."], cwd=here, capture_output=True, text=True, timeout=10).stdout.strip()[:7]
    except (OSError, subprocess.SubprocessError):
        made = ""
    # (the line's first year is the earliest year the video shows, the history chapter's 1962 from the World Bank's series, not the
    #  study's own 1995 window; its last month is the study's)
    assert meta["window"]["from"] == F["data_from"] and meta["window"]["to"] == F["data_to"], "the data window differs from figures.json"
    first = min(int(F["data_from"]), int(F["wdi_first_year"]))
    asof = {"made": made or datetime.date.today().isoformat()[:7], "data_from": str(first), "data_to": meta["window"]["to"]}

    # ── where the economies lie: capitals (World Bank list); Taiwan from the region's map ──
    wb = json.loads((root / "cases/global-narrative/data/revamp/worldbank/countries.json").read_text())[1]
    # (the list's place for each country; for Hong Kong and Israel it gives the place without naming a capital city)
    cap = {c["id"]: [float(c["longitude"]), float(c["latitude"])] for c in wb if c.get("longitude") and c.get("latitude")}
    sea = json.loads((root / "video/cases/film/geo/sea_countries.geo.json").read_text())
    tw = next(f for f in sea["features"] if f["properties"].get("iso") == "TWN")["geometry"]
    polys = tw["coordinates"] if tw["type"] == "MultiPolygon" else [tw["coordinates"]]
    ring = max((p[0] for p in polys), key=len)
    cap["TWN"] = [sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)]
    nodes = F["net_nodes"]
    geo = {n["iso3"]: [round(cap[n["iso3"]][0], 3), round(cap[n["iso3"]][1], 3)] for n in nodes}
    assert len(geo) == len(nodes) == F["net_shown"], "an economy of the network has no place on the Earth"

    # ── the lanes' ends ──
    tc = (root / "cases/trade-complexity/pipeline/tr_common.py").read_text()
    asean9 = re.findall(r'"([A-Z]{3})"', re.search(r"ASEAN9 = \(([^)]*)\)", tc).group(1))
    assert len(asean9) == 9
    mid = [sum(cap[c][0] for c in asean9) / 9, sum(cap[c][1] for c in asean9) / 9]
    ends = {"china": cap["CHN"], "asean": mid, "japan": cap["JPN"], "usa": cap["USA"], "eu": cap["BEL"], "korea": cap["KOR"]}
    assert list(ends) == F["lane_keys"], "the lanes' keys differ from figures.json"
    ends = {k: [round(v[0], 3), round(v[1], 3)] for k, v in ends.items()}
    home = [round(cap["IDN"][0], 3), round(cap["IDN"][1], 3)]

    # ── the relief map (ore.2, gain.3): every province's outline for the kit's faint borders and land, as the GDP pilot drew them
    #    (the energy case's outlines, drawn in the same box as the kit's Indonesia relief); and the three nickel provinces the
    #    study sums (TR-7b's rule names them in English; the outlines file names its provinces in English): each one's outline in
    #    lon/lat, for the lines drawn on the relief, and where its name stands (the middle of its largest ring) ──
    shapes = json.loads((root / "cases/energy-transition/web/src/data/province_shapes.json").read_text())
    rbox = shapes["box"]                       # the outlines' box (the kit's Indonesia relief box, checked in the scenes)
    vb = shapes["viewBox"]
    def rings_of(d):
        out = []
        for part in d.split("M")[1:]:
            pts = [tuple(map(float, q.split(","))) for q in part.replace("Z", " ").split() if "," in q]
            if len(pts) >= 3:
                out.append(pts)
        return out
    def lonlat(x, y):
        return [round(rbox[0] + x / vb[2] * (rbox[2] - rbox[0]), 4), round(rbox[3] - y / vb[3] * (rbox[3] - rbox[1]), 4)]
    def area_centre(ring):
        A = cx = cy = 0.0
        for (x0, y0), (x1, y1) in zip(ring, ring[1:] + ring[:1]):
            c = x0 * y1 - x1 * y0; A += c; cx += (x0 + x1) * c; cy += (y0 + y1) * c
        return (cx / (3 * A), cy / (3 * A), abs(A) / 2) if abs(A) > 1e-9 else (ring[0][0], ring[0][1], 0.0)
    rule = json.loads((root / "cases/trade-complexity/data/checks/TR-7b.json").read_text())["rule"]
    names = [n.strip() for n in re.split(r",| and ", F["provinces_say"]) if n.strip()]
    assert len(names) == F["n_provinces"] and all(n in rule for n in names), "the nickel provinces differ from TR-7b's rule"
    byname = {q["name"]: q for q in shapes["provinces"]}
    nick = []
    for n in names:
        q = byname[n]
        rs = rings_of(q["d"])
        big = max(rs, key=lambda r: area_centre(r)[2])
        cx, cy, _ = area_centre(big)
        nick.append({"code": q["code"], "name": n, "at": lonlat(cx, cy), "rings": [[lonlat(x, y) for x, y in r] for r in rs if len(r) >= 6]})
    relief = {"vb": list(vb), "provinces": [{"code": q["code"], "d": q["d"]} for q in shapes["provinces"]]}

    # ── palm.3: Indonesia's and Malaysia's outlines (the region's map), for the countries named over the Earth; the small islands left out ──
    ctry = {}
    for iso, keep in (("IDN", 30), ("MYS", 10)):
        g = next(f for f in sea["features"] if f["properties"].get("iso") == iso)["geometry"]
        ps = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        ctry[iso] = [[[round(x, 3), round(y, 3)] for x, y in r] for r in (p[0] for p in ps) if len(r) >= keep]

    # ── the end card's credits: the study's sources, the history's by name, the pictures' (close.7) ──
    credits = ("Data: " + F["page_bps"] + " (customs records; labour force survey, Sakernas) · CEPII, BACI · World Bank, World Development Indicators · "
               "ESDM, the energy ministry · US Geological Survey, " + F["usgs_est"] + ", nickel · " + F["seki_src"].replace("SEKI table", "SEKI, table") + ". History: "
               + " · ".join(F["history_sources"]) + ". Palm oil: " + F["duty_src"] + " · US Trade Representative, 2014 report on Malaysia. The mark: " + F["kem_who"] + ", as reported by " + F["kem_outlet"] + ", " + F["kem_date"] + ". Pictures: NASA Blue Marble · ETOPO 2022 · province outlines geoBoundaries, "
               "© OpenStreetMap contributors · country outlines Natural Earth.")

    return {"asof": asof, "geo": geo, "laneEnds": ends, "home": home, "map": relief, "nickelProv": nick, "countries": ctry, "endCredits": credits,
            "bpsNotice": F["bps_notice"]}
