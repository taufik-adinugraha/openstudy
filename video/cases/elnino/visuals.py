"""The El Niño video's pictures and data, for the explainer kit (vk build calls build(video_dir, assets_dir, F, cfg); its dict is
merged into V.D). Everything is read from the el-nino-rice case's published records (cases/el-nino-rice/web/src/data/...), the
video's own saved sources (assets-src/), and two shared outline files; nothing is typed. Rebuilt in November 2026 for the fire video's
style: one moving world per chapter on the kit's 3D stage (the real Earth, Indonesia in relief, the studio).

  the sea's warmth   NOAA OISST v2.1 anomalies for the three peak weeks (prep_sst.py makes the pictures; checked here against the
                     weekly index the narration says)
  Java               the case's regency map (map.json, HDX COD-AB, CC BY-IGO), re-drawn in the relief's own box so its shapes light
                     on the 3D map; each regency's usual start and the outlook's date (revamp/regencies.json)
  Indonesia          the provinces (the energy case's province_shapes.json, geoBoundaries ADM1 from OpenStreetMap, ODbL), already
                     drawn in the relief's box: for Java against the rest
  the rest           the case's series: El Niño indices, the 45 seasons, BPS's monthly harvest, prices, imports, terms of trade, the
                     rain-fed provinces, the radar study, the decades' trend

The variable names of the shapes are never reused for anything else (the fire video's map lost its shapes that way).
"""
import datetime
import json
import re
import shutil
from pathlib import Path

from PIL import Image

BOX = (95.0, -11.5, 141.5, 6.5)                 # the relief's box (the kit's "indonesia" region)
VB = (0, 0, 1000.0, 387.1)                      # the equirectangular drawing of that box the relief's map shapes are in
PROV_EN = {"DKI Jakarta": "Jakarta", "Jawa Barat": "West Java", "Jawa Tengah": "Central Java", "DI Yogyakarta": "Yogyakarta",
           "Jawa Timur": "East Java", "Banten": "Banten", "Bali": "Bali"}
WEEKS = {"2026": "assets-src/oisst-2026-10-25-to-31", "2015": "assets-src/oisst-2015-11-15-to-21", "1997": "assets-src/oisst-1997-12-14-to-20"}


def to_relief(d, vb, bbox):
    """A path of the case's map (M x y, then l dx dy ..., z; its own box and viewBox) as absolute points in the relief's drawing."""
    out = []
    for sub in re.findall(r"M[^Mz]*z?", d):
        nums = [float(t) for t in re.findall(r"-?\d+(?:\.\d+)?", sub)]
        x, y = nums[0], nums[1]
        pts = [(x, y)]
        for i in range(2, len(nums) - 1, 2):
            x, y = x + nums[i], y + nums[i + 1]
            pts.append((x, y))
        def P(p):
            lon = bbox[0] + p[0] / vb[2] * (bbox[2] - bbox[0])
            lat = bbox[3] - p[1] / vb[3] * (bbox[3] - bbox[1])
            return (lon - BOX[0]) / (BOX[2] - BOX[0]) * VB[2], (BOX[3] - lat) / (BOX[3] - BOX[1]) * VB[3]
        q = [P(p) for p in pts]
        out.append("M" + "L".join(f"{a:.2f} {b:.2f}" for a, b in q) + "Z")
    return "".join(out)


def centre_of(d):
    """The middle of a relief-drawing path's points, as longitude and latitude."""
    v = [float(t) for t in re.findall(r"-?\d+(?:\.\d+)?", d)]
    xs, ys = v[0::2], v[1::2]
    x, y = sum(xs) / len(xs), sum(ys) / len(ys)
    return round(BOX[0] + x / VB[2] * (BOX[2] - BOX[0]), 3), round(BOX[3] - y / VB[3] * (BOX[3] - BOX[1]), 3)


def build(video_dir, assets, F, cfg):
    here = Path(video_dir).resolve()
    root = here.parents[2]
    case = root / "cases" / "el-nino-rice"
    web = case / "web"
    rd = lambda p: json.loads(Path(p).read_text())
    rv = {k: rd(web / f"src/data/revamp/{k}.json") for k in ("series", "regencies", "checks", "context", "meta")}
    S, C = rv["series"], rv["checks"]
    facts = {f["id"]: f for f in rv["context"]["facts"]}
    mp, summ = rd(web / "src/data/map.json"), rd(web / "src/data/summary.json")
    onset = rd(here / "assets-src" / "onset.json")
    e4 = rd(case / "data/revamp/checks/E-4.json")

    # ── when the data run, from the records (the opening and the end card: "Built <month> · data <from> to <to>") ──
    win = rv["meta"]["window"]
    window = {"from": str(win["from"]), "to": win["to"]}

    # ── the sea's warmth for the three peak weeks (prep_sst.py), each checked against the weekly index the narration says ──
    ew = S["enso_weekly"]
    wk = {y: {p["d"]: p["v"] for p in ew["years"][y]} for y in ("1997", "2015", "2026")}
    want = {"2026": (F["weekly_d"], F["weekly_v"]), "2015": (F["weekly_prev_d"], F["weekly_prev"]),
            "1997": ("1997-12-17", max(wk["1997"].values()))}
    assert wk["1997"]["1997-12-17"] == want["1997"][1], "17 December 1997 is no longer 1997's weekly peak"
    sst = {}
    for y, folder in WEEKS.items():
        meta = rd(here / folder / "sst-anom.json")
        d0, v0 = want[y]
        assert meta["centre"] == d0, f"the {y} picture is not the week the video names ({d0})"
        assert abs(meta["box_mean"] - v0) < 0.45, f"the {y} picture's Niño 3.4 mean ({meta['box_mean']}) is far from the weekly index ({v0})"
        shutil.copyfile(here / folder / "sst-anom.png", assets / f"sst-{y}.png")
        # the same week against the whole tropics' average (20°S to 20°N): the idea behind NOAA's relative index
        shutil.copyfile(here / folder / "sst-rel.png", assets / f"sst-rel-{y}.png")
        sst[y] = {"from": meta["days"][0], "to": meta["days"][-1], "centre": d0, "value": v0, "prelim": "preliminary" in meta["source"],
                  "iod_west": meta["iod_west"], "iod_east": meta["iod_east"], "base": meta["base"],
                  "tropics": meta["tropics_mean"], "rel": meta["rel"]}
    # the relative picture must show what the voice says over it: the Niño 3.4 box the warmest, the box off Sumatra and Java cooler
    # than the tropics' average and than the western box
    r26 = sst["2026"]["rel"]
    assert r26["box"] > 1.5 and r26["iod_east"] < 0 < r26["box"] and r26["iod_east"] < r26["iod_west"], "the relative sea no longer reads as the voice says"
    assert sst["2026"]["tropics"] > sst["1997"]["tropics"] + 0.3, "the whole tropics are no longer clearly warmer in 2026 than in 1997"
    nb = rd(web / "src/data/hero.json")["sst"]["nino34_box"]
    dmi = next(i["version"] for i in e4["inputs"] if "50E" in i.get("version", ""))
    m = re.search(r"(\d+)S:(\d+)N,(\d+)E-(\d+)E minus (\d+)S:(\d+),(\d+)E-(\d+)E", dmi)
    assert m, "the Dipole's definition is no longer recorded with the DMI series"
    q = [int(x) for x in m.groups()]
    iod = {"west": [q[2], -q[0], q[3], q[1]], "east": [q[6], -q[4], q[7], q[5]]}

    # ── the indices: July–September and August–October on NOAA's official (relative) and traditional indices ──
    es = S["enso_seasonal"]
    jas, aso = es["seasons"].index("JAS"), es["seasons"].index("ASO")
    rel = {y: es["relative"][y][jas] for y in ("1997", "2015", "2023", "2026")}
    trad = {y: es["traditional"][y][jas] for y in ("1997", "2015", "2023", "2026")}
    rel_aso = {y: es["relative"][y][aso] for y in ("1997", "2015", "2023", "2026")}
    assert rel["2026"] == F["roni_2026"] and rel["1997"] == F["roni_1997"] and rel_aso["2026"] == F["roni_aso_2026"] and rel_aso["1997"] == F["roni_aso_1997"]

    # ── Java: the case's regencies, re-drawn in the relief's box, with the outlook's dates ──
    regs = []
    for r in mp["regencies"]:
        if r["st"] == "bali":
            continue
        o = r.get("o") or {}
        dd = to_relief(r["d"], mp["viewBox"], mp["bbox"])
        lon, lat = centre_of(dd)
        rg = next((x for x in rv["regencies"]["regencies"] if x["c"] == r["c"]), {})
        regs.append({"c": r["c"], "n": r["n"], "p": PROV_EN.get(r["p"], r["p"]), "d": dd, "st": r["st"], "pm": r.get("pm") or 0,
                     "normal": o.get("normal"), "central": o.get("central"), "later": o.get("later"), "rainfed": rg.get("rainfed"), "lon": lon, "lat": lat})
    live = [r for r in regs if r["st"] == "outlook"]
    by_rg = {x["c"]: x for x in rv["regencies"]["regencies"]}
    for r in live:                                      # the map's dates are the outlook's own
        assert by_rg[r["c"]]["normal"] == r["normal"] and by_rg[r["c"]]["central"] == r["central"], f"{r['n']}: the map's dates differ from the outlook's"
    assert len(live) == F["outlook_regencies"], "the outlook no longer covers the line's regencies"
    order_normal = [r["c"] for r in sorted(live, key=lambda r: (r["normal"], r["c"]))]
    order_central = [r["c"] for r in sorted(live, key=lambda r: (r["central"], r["c"]))]
    typ = sorted(live, key=lambda r: r["normal"])[len(live) // 2]
    assert typ["normal"] == F["typ_normal"], "the typical regency's usual start is no longer the figure the line says"
    ex = onset["example"]
    assert any(r["c"] == ex["code"] and r["n"] == ex["name"] for r in regs), "the example regency is no longer on the map"

    # ── Indonesia's provinces, for Java against the rest ──
    shapes_rec = rd(root / "cases/energy-transition/web/src/data/province_shapes.json")
    assert tuple(shapes_rec["box"]) == BOX and tuple(shapes_rec["viewBox"]) == VB, "the province outlines changed box"
    prov_shapes = [{"code": p["code"], "name": p["name"], "d": p["d"]} for p in shapes_rec["provinces"]]
    prov_centres = {p["code"]: [round(BOX[0] + p["label"][0] / VB[2] * (BOX[2] - BOX[0]), 3), round(BOX[3] - p["label"][1] / VB[3] * (BOX[3] - BOX[1]), 3)]
                    for p in shapes_rec["provinces"]}

    # ── the 45 seasons: July–September warmth on the traditional index against how late Java's rains began ──
    mech = S["mechanism"]
    assert len(mech["seasons"]) == F["seasons"] and abs(mech["slope"] - F["slope"]) < 1e-9
    k1 = C["earlier"]["G-K1"]

    # ── the harvest, month by month (BPS), in millions of tonnes of grain; projected months marked ──
    hm = {p["ym"]: p for p in S["harvest_monthly"]["points"]}
    months, proj = {}, {}
    for y in range(2018, 2027):
        months[str(y)] = [round(hm[f"{y}-{mo:02d}"]["t"] / 1e6, 3) if f"{y}-{mo:02d}" in hm and hm[f"{y}-{mo:02d}"]["t"] else None for mo in range(1, 13)]
        proj[str(y)] = [bool(hm.get(f"{y}-{mo:02d}", {}).get("potential")) for mo in range(1, 13)]
    for y in range(2018, 2027):
        assert abs(months[str(y)][3] / months[str(y)][2] - F[f"apr_mar_{y}"]) < 0.002, f"March/April {y} no longer match the pack"
    assert months["2026"][8] and not proj["2026"][8], "September 2026 is no longer measured in the monthly table"

    # ── prices (BPS wholesale and mill; World Bank at ECB rates), January 2021 to the latest month with both ──
    # (to the month the video quotes, F["price_ym"]: the series now runs a month further, to October 2026, since 19 November 2026)
    pts = [p for p in S["prices"]["points"] if "2021-01" <= p["ym"] <= F["price_ym"]]
    prices = [[p["ym"], p["world"], p["wholesale"]] for p in pts]
    assert prices[-1][1] == F["world_rp"] and prices[-1][2] == F["wholesale_rp"]
    steps = {s["kind"]: s["d"] for s in S["policy_steps"]}
    by_ym = {p["ym"]: p for p in S["prices"]["points"]}
    m1 = F["mill_date"]; m0 = f"{int(m1[:4]) - 1}{m1[4:]}"
    mill = {m0: [by_ym[m0]["mill_premium"], by_ym[m0]["mill_medium"]], m1: [by_ym[m1]["mill_premium"], by_ym[m1]["mill_medium"]]}
    assert mill[m1] == [F["mill_premium"], F["mill_medium"]], "the mill prices in the series no longer match BPS's release"
    assert abs(mill[m1][0] / mill[m0][0] - 1 - F["mill_premium_yoy"] / 100) < 0.001 and abs(mill[m1][1] / mill[m0][1] - 1 - F["mill_medium_yoy"] / 100) < 0.001

    # ── imports by year (BPS), the farmers' terms of trade, the rain-fed provinces ──
    imp = {str(y): round(S["imports"]["total"][str(y)] / 1e6, 2) for y in S["imports"]["years"]}
    assert imp["2023"] == F["imports_2023"] and imp["2024"] == F["imports_2024"]
    ntp = {p["ym"]: p["v"] for p in S["ntp"]}
    ntp24 = [ntp.get(f"2024-{mo:02d}") for mo in range(1, 13)]
    assert ntp24[1] == F["ntp_feb"] and ntp24[4] == F["ntp_may"]
    rf = [[round(p["share"], 3), round(p["change"], 4), p["p"]] for p in S["rainfed"]["provinces"]]
    e3 = C["new"]["E-3_2024"]
    assert len(rf) == e3["n"]

    # ── Java's six provinces against the rest, 2024 against 2023 (BPS, the page's arithmetic) ──
    J = ("jakarta", "west_java", "central_java", "yogyakarta", "east_java", "banten")
    j23, j24 = facts["bps_java_2023"]["values"], facts["bps_java_2024"]["values"]
    java_chg = sum(j24[k] for k in J) / sum(j23[k] for k in J) - 1
    rest_chg = (j24["indonesia"] - sum(j24[k] for k in J)) / (j23["indonesia"] - sum(j23[k] for k in J)) - 1

    # ── the radar study and the clouds ──
    rad = S["radar"]
    cloud = [[b["m"], round(b["usable"] / b["all"], 3)] for b in rad["cloud"]["by_month"]]

    # ── the decades: the start of Java's rains with El Niño and the Dipole taken out, and the trend's range ──
    oj = S["onset_java"]["seasons"]
    assert len(oj) == F["e4_n"] and e4["value"] == F["e4_value"] and e4["ci"][1] == F["e4_ci_hi"]
    dec = {"seasons": [[s["s"], s["adj"]] for s in oj], "value": e4["value"], "ci": e4["ci"],
           "nodip": C["new"]["E-4"]["without_dipole"], "trend": [[p["s"], p["v"]] for p in S["onset_java"]["trend"]]}

    # ── the relief's night lights (NASA Black Marble 2025, as the night-lights video has them), and an empty picture ──
    shutil.copyfile(root / "video/cases/nightlights/assets-src/bm-indonesia-2025.png", assets / "bm-indonesia-2025.png")
    Image.new("RGBA", (4, 4), (0, 0, 0, 0)).save(assets / "none.png")

    ob = summ["outlook"]["beyond"]
    return {
        "window": window,
        "sst": sst, "nino34": [nb["west"], nb["south"], nb["east"], nb["north"]], "iod": iod,
        "enso": {"rel": rel, "trad": trad, "rel_aso": rel_aso, "first": ew["first"],
                 "weekly": {y: [[p["d"], p["v"]] for p in ew["years"][y]] for y in ("1997", "2015", "2026")}},
        "java": {"regs": regs, "order_normal": order_normal, "order_central": order_central, "typ": typ["c"], "typ_name": typ["n"],
                 "source": mp["source"]["name"] + ", " + mp["source"]["licence"]},
        "map": {"vb": list(VB), "provinces": [{"code": r["c"], "d": r["d"]} for r in regs]},
        "provs": {"vb": list(VB), "list": prov_shapes, "centres": prov_centres},
        "onset": onset,
        "mech": {"seasons": [[s["nino"], s["a"], s["s"]] for s in mech["seasons"]], "slope": mech["slope"], "intercept": mech["intercept"],
                 "lit": round(k1["regency_share"] * k1["regencies"]), "of": k1["regencies"]},
        "harvest": {"months": months, "proj": proj, "falls": S["national"]["falls"], "scen": S["national"]["scenarios"]},
        "prices": {"months": prices, "ban": steps["export_ban_india"], "lift": steps["export_ban_india_lifted"], "mill": mill, "mill_prev": m0},
        "imports": imp,
        "ntp24": ntp24,
        "rainfed": {"provinces": rf, "rho": e3["rho"], "ci": e3["ci"]},
        "java_vs_rest": {"java": java_chg, "rest": rest_chg},
        "radar": {"years": rad["years"], "cloud": cloud, "wet": rad["cloud"]["wet_usable"], "dry": rad["cloud"]["dry_usable"]},
        "decades": dec,
        "outlook": {"median": rv["regencies"]["outlook"]["median_days_later"], "by_month": ob["central_by_month"],
                    "rain_through": rv["regencies"]["outlook"]["rain_through"], "score_by": rv["regencies"]["outlook"]["score_by"]},
        "credits": "Sea temperature: NOAA OISST v2.1 (NCEI) · El Niño indices: NOAA CPC (relative and traditional) and NOAA PSL · Indian Ocean "
                   "Dipole: NOAA PSL and Australia's Bureau of Meteorology · rain: CHIRPS (Climate Hazards Center, UC Santa Barbara) · season zones "
                   "and outlooks: BMKG · harvest, prices, imports and farmers' terms of trade: BPS · world rice price: World Bank (CC BY 4.0) at ECB "
                   "rates · rice stock: Bulog, via Investortrust and the National Food Agency; the agriculture minister, via Metro TV · pumps: Ministry of "
                   "Agriculture; the President's staff office, via Kontan · rain-fed fields: Ministry of Agriculture · net buyers: Dartanto (2010), "
                   "from the 2005 national household survey (SUSENAS) · 1997/98: FAO/WFP · radar: RIICE; Copernicus Sentinel data · Earth: NASA Blue Marble · relief: ETOPO 2022 "
                   "(NOAA) · night lights: NASA Black Marble · regency outlines: HDX COD-AB (BPS), CC BY-IGO · province outlines: geoBoundaries, "
                   "© OpenStreetMap contributors, ODbL · Layanan ini menggunakan API Badan Pusat Statistik (BPS)",
    }
