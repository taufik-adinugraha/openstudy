"""Data for the transport video's pictures (vk build runs build() and merges its dict into V.D). Everything is read from the
study's records, never typed:

- D.asof: "Made <month year> · data <from> to <to>": made = the folder's last commit month (untracked: today); the data window
  is the study's own (cases/transport/web/src/data/revamp/meta.json window: January 2006 to October 2026).
- D.map: the thirteen cities and regencies of BPS's commuter survey as shapes for the relief world (geoBoundaries ADM2,
  CC BY 3.0 IGO, the same file the study's map uses), in the drawing units of the video's region box (region/region.json):
  x = (lon - west) x 1000, y = (north - lat) x 1000. Codes are BPS's names ("Jakarta Selatan", "Kota Bogor" ...).
- D.units: each unit's name as the page says it, whether it is in Jakarta, its commuters out and in, how they leave and
  travel (flows.json), and the point where its people live (data/records/commute_map.json, GHS-POP weighted).
- D.flows: the commuter flows between the units (BPS 2023, Table 2) with their two points, largest first.
- assets/pics/moto-wheels.png (stage C): a motorbike's two wheels seen side-on, the cut-out laid beside each motorbike.
- assets/pics/pop-glow.png: where people live, as the lights of the map before dawn (GHS-POP 2025, 1 km cells, as the study
  summed them; CC BY 4.0), laid on the region's box (the relief's "t-bm" night texture).
- D.region: the region's credit (EOX Sentinel-2 cloudless 2016, CC BY 4.0) and box.
- D.week (stage B2): TomTom's typical week in the city centre, hour by hour (jams.json tomtom.week.center): [day 0-6 from
  Monday, hour, % extra travel time, km/h].
- D.rail: the study's own rail timetable (data/acc/gtfs/rail_handencoded_2026-09.zip): every line station [lon, lat] and each
  line's stations in order (the first trip of each route), for the map of a stop within a walk.
- D.rail.freq (stage C): the stretches between two frequent stations of one line, by the study's own rule (access.json "frequent":
  a headway of 10 minutes or less in every minute 07:00-09:00 on one route and direction, the rates of all its patterns summed,
  as cases/transport/pipeline/acc_stops.py does); its frequent stations must be the record's count (rail_line_stations).
- D.boxes: the air test's box over the plants west of Jakarta (air.json t10.box: west, south, east, north).
- D.endCredits, D.bpsNotice: the sources the video shows, and BPS's notice for its API as the page has it (index.astro BPS_NOTICE).
"""
import csv
import datetime
import io
import json
import re
import zipfile
import math
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
GB_NAME = {"Jakarta Selatan": "Kota Jakarta Selatan", "Jakarta Timur": "Kota Jakarta Timur", "Jakarta Pusat": "Kota Jakarta Pusat",
           "Jakarta Barat": "Kota Jakarta Barat", "Jakarta Utara": "Kota Jakarta Utara", "Bogor": "Bogor", "Bekasi": "Bekasi",
           "Kota Bogor": "Kota Bogor", "Kota Bekasi": "Kota Bekasi", "Kota Depok": "Kota Depok", "Tangerang": "Tangerang",
           "Kota Tangerang": "Kota Tangerang", "Kota Tangerang Selatan": "Kota Tangerang Selatan"}


def rings(geom):
    if geom["type"] == "Polygon":
        return geom["coordinates"]
    return [r for poly in geom["coordinates"] for r in poly]


def build(video_dir, assets, F, cfg):
    here = Path(video_dir).resolve()
    root = here.parents[2]
    rv = root / "cases/transport/web/src/data/revamp"
    rd = lambda p: json.loads(Path(p).read_text())
    meta, flows = rd(rv / "meta.json"), rd(rv / "flows.json")
    cmap = rd(root / "cases/transport/data/records/commute_map.json")
    region = rd(here / "region" / "region.json")
    W, S, E, N = region["box"]

    # ── the as-of line ──
    try:
        made = subprocess.run(["git", "log", "-1", "--format=%cs", "--", "."], cwd=here, capture_output=True, text=True, timeout=10).stdout.strip()[:7]
    except (OSError, subprocess.SubprocessError):
        made = ""
    asof = {"made": made or datetime.date.today().isoformat()[:7], "data_from": meta["window"]["from"], "data_to": meta["window"]["to"]}

    # ── the thirteen units ──
    pts = {u["bps"]: u for u in cmap["units"]}
    units = []
    for u in flows["units"]:
        p = pts[u["bps"]]
        units.append({"code": u["bps"], "say": u["say"], "jakarta": u["jakarta"], "lon": p["lon"], "lat": p["lat"], "out": u["out"],
                      "in": u["in"], "leave": u["leave"], "modes": u["modes"]})
    assert len(units) == F["n_units"] == 13

    # ── their shapes, in the region's drawing units (1000 a degree) ──
    gb = rd(root / "cases/transport/data/raw/boundary/geoBoundaries-IDN-ADM2_simplified.geojson")
    byname = {f["properties"]["shapeName"]: f for f in gb["features"]}
    K = 1000.0
    vb = [0, 0, round((E - W) * K, 1), round((N - S) * K, 1)]
    provs = []
    for u in units:
        f = byname[GB_NAME[u["code"]]]
        d = ""
        for ring in rings(f["geometry"]):
            xy = [((lon - W) * K, (N - lat) * K) for lon, lat in ring]
            d += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in xy) + "Z"
        provs.append({"code": u["code"], "d": d})

    # ── the flows between them, largest first, each with its two points ──
    idx = {i: u for i, u in enumerate(units)}
    pairs = sorted(flows["pairs"], key=lambda p: -p[2])
    fl = [{"from": idx[a]["code"], "to": idx[b]["code"], "n": n, "lon0": idx[a]["lon"], "lat0": idx[a]["lat"], "lon1": idx[b]["lon"],
           "lat1": idx[b]["lat"]} for a, b, n in pairs]
    assert fl[0]["n"] == F["largest_n"] and idx[pairs[0][0]]["say"] == F["largest_from"] and idx[pairs[0][1]]["say"] == F["largest_to"]

    # ── where people live, as light: the study's 1 km GHS-POP cells splatted on the region's box ──
    g = rd(root / "cases/transport/data/raw/ghspop/cells_1km_ghspop2025.json")
    PW, PH = 2000, int(round(2000 * (N - S) / (E - W)))
    # each 1 km cell becomes points of light scattered inside it, one for every 600 people (a seeded scatter, the same every
    # build), each a small soft dot; a faint wide glow under the densest parts. Lights, not a wash: rural cells stay dark
    rng = np.random.default_rng(7)
    dots = np.zeros((PH, PW), dtype=np.float32)
    cw, ch = 0.0095 / (E - W) * PW, 0.0091 / (N - S) * PH                    # one 1 km cell, in pixels
    for lon, lat, pop in zip(g["lon"], g["lat"], g["pop"]):
        n = int(pop // 600)
        if n <= 0:
            continue
        x = (lon - W) / (E - W) * PW + (rng.random(n) - 0.5) * cw
        y = (N - lat) / (N - S) * PH + (rng.random(n) - 0.5) * ch
        ok = (x >= 0) & (x < PW) & (y >= 0) & (y < PH)
        np.add.at(dots, (y[ok].astype(int), x[ok].astype(int)), 0.55 + 0.45 * rng.random(int(ok.sum())))
    d8 = Image.fromarray((np.clip(dots, 0, 1) * 255).astype(np.uint8), "L")
    core = np.asarray(d8.filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255
    glow = np.asarray(d8.filter(ImageFilter.GaussianBlur(7))).astype(np.float32) / 255
    a = np.clip(1.6 * core + 1.1 * glow, 0, 0.85)
    rgba = np.zeros((PH, PW, 4), dtype=np.uint8)
    rgba[..., 0], rgba[..., 1], rgba[..., 2] = 255, 205, 140                  # warm window light
    rgba[..., 3] = (a * 255).astype(np.uint8)
    pics = assets / "pics"
    pics.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, "RGBA").save(pics / "pop-glow.png", optimize=True)
    (here / "assets-3d").mkdir(exist_ok=True)
    # the motorbike's two wheels seen side-on (stage C follow-up: the kit's boxes read as square blocks): a dark tyre with a lighter
    # rim, a light hub with five spokes and a bright cap, on a clear ground; laid as a cut-out beside each motorbike (scenes: veh()).
    # The picture spans the motorbike from x -0.32 to 0.34 and y 0 to 0.21 (its units), 1,000 px a unit, drawn 4x and reduced
    wheels = Image.new("RGBA", (2640, 840), (0, 0, 0, 0))
    dw = ImageDraw.Draw(wheels)
    for cx in (110, 550):
        X, Y, R = cx * 4, 120 * 4, 90 * 4
        circ = lambda r, fill: dw.ellipse((X - r, Y - r, X + r, Y + r), fill=fill)
        circ(R, (22, 26, 32, 255)); circ(R - 14, (34, 40, 49, 255)); circ(R - 20, (20, 24, 30, 255))      # the tyre, its tread edge
        circ(int(R * 0.64), (104, 114, 128, 255)); circ(int(R * 0.52), (150, 160, 173, 255))             # the rim, the hub
        for k in range(5):
            a = math.radians(90 + 72 * k)
            dw.line((X, Y, X + R * 0.5 * math.cos(a), Y - R * 0.5 * math.sin(a)), fill=(104, 114, 128, 255), width=30)
        circ(int(R * 0.15), (212, 220, 228, 255))                                                        # the cap
    wheels.resize((660, 210), Image.LANCZOS).save(pics / "moto-wheels.png", optimize=True)
    # the cost lamp's lit half (stage C follow-up: its glow alone made a dark disc with a teal sliver and a bright dot): the riders
    # lamp's own lit lens as the video renders it (sampled from it, close.3: from near-white at the centre to the fill's teal at the
    # rim), on the right half of the disc only, centred on the lens; the left half clear, so the cut-out leaves it dark
    stops = [(0.0, (178, 231, 237)), (0.17, (145, 218, 228)), (0.34, (69, 181, 200)), (0.52, (0, 131, 160)), (0.69, (0, 97, 131)),
             (0.86, (0, 72, 108)), (1.0, (0, 71, 107))]
    N = 512
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    rr = np.hypot(xx - (N - 1) / 2, yy - (N - 1) / 2) / (N / 2 - 2)
    half = np.zeros((N, N, 4), np.uint8)
    for ch in range(3):
        half[..., ch] = np.interp(np.clip(rr, 0, 1), [s[0] for s in stops], [s[1][ch] for s in stops]).astype(np.uint8)
    half[..., 3] = ((rr <= 1.0) & (xx >= N / 2)).astype(np.uint8) * 255
    Image.fromarray(half, "RGBA").save(pics / "lamp-half.png", optimize=True)
    (here / "assets-3d" / "textures.json").write_text(json.dumps({"t-bm": "assets/pics/pop-glow.png", "t-wheels": "assets/pics/moto-wheels.png",
                                                                 "t-lamphalf": "assets/pics/lamp-half.png"}, indent=1) + "\n")

    # ── stage B2: the week of the jams, the rail stations and lines, the plants' box, the end credits ──
    DAYS = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY", "SUNDAY"]
    jams = rd(rv / "jams.json")
    week = sorted([[DAYS.index(d), h, c, v] for d, h, c, v in jams["tomtom"]["week"]["center"]])
    assert len(week) == 168
    with zipfile.ZipFile(root / "cases/transport/data/acc/gtfs/rail_handencoded_2026-09.zip") as z:
        rows = lambda n: list(csv.DictReader(io.TextIOWrapper(z.open(n), "utf-8-sig")))
        stops = {r["stop_id"]: (float(r["stop_lon"]), float(r["stop_lat"])) for r in rows("stops.txt")}
        trips = rows("trips.txt")
        st = rows("stop_times.txt")
        freqs = rows("frequencies.txt")
    first = {}
    for t in trips:
        first.setdefault(t["route_id"], t["trip_id"])
    lines = []
    for rid, tid in first.items():
        seq = sorted((int(r["stop_sequence"]), r["stop_id"]) for r in st if r["trip_id"] == tid)
        lines.append({"route": rid, "pts": [list(stops[sid]) for _, sid in seq]})
    # the frequent stretches: for each route, direction and station, the vehicles a second in each minute of 07:00-09:00 summed over
    # its patterns; frequent where the worst minute's headway is at most the rule's (as the study's acc_stops.py)
    acc = rd(rv / "access.json")
    hmax = int(re.search(r"headway <= (\d+) min", acc["frequent"]).group(1)) * 60
    secs = lambda s: int(s[:2]) * 3600 + int(s[3:5]) * 60 + int(s[6:8])
    m0, m1 = 7 * 60, 9 * 60
    rate = {}
    for f in freqs:
        a, b, hw = secs(f["start_time"]) // 60, secs(f["end_time"]) // 60, int(float(f["headway_secs"]))
        lo, hi = max(a, m0), min(b, m1)
        if hi > lo and hw > 0:
            arr = rate.setdefault(f["trip_id"], [0.0] * (m1 - m0))
            for m in range(lo, hi):
                arr[m - m0] += 1.0 / hw
    trip_of = {t["trip_id"]: (t["route_id"], t["direction_id"]) for t in trips}
    tot = {}
    for r in {(x["trip_id"], x["stop_id"]) for x in st}:
        key = trip_of[r[0]] + (r[1],)
        acc_r = tot.setdefault(key, [0.0] * (m1 - m0))
        for i, v in enumerate(rate.get(r[0], [])):
            acc_r[i] += v
    fst = {k[2] for k, v in tot.items() if min(v) > 0 and 1.0 / min(v) <= hmax + 1e-6}
    assert len(fst) == acc["frequent_stops"]["rail_line_stations"], (len(fst), acc["frequent_stops"])
    fseg = set()
    for t in trips:
        seq = [sid for _, sid in sorted((int(r["stop_sequence"]), r["stop_id"]) for r in st if r["trip_id"] == t["trip_id"])]
        for a, b in zip(seq, seq[1:]):
            if a in fst and b in fst:
                fseg.add(tuple(sorted((stops[a], stops[b]))))
    freq_segs = [[p[0], p[1], q[0], q[1]] for p, q in sorted(fseg)]
    page = (root / "cases/transport/web/src/pages/index.astro").read_text()
    notice = re.search(r'const BPS_NOTICE = "([^"]+)"', page).group(1)
    air = rd(rv / "air.json")
    end = ("Data: BPS, Statistik Komuter Jabodetabek 2023 and 2019, and BPS's rail riders (BPS WebAPI) · Jakarta's transport agency "
           "(Dinas Perhubungan DKI Jakarta), LKIP 2025 · TransJakarta, KAI Commuter, MRT Jakarta, LRT Jakarta, LRT Jabodebek, Railink · "
           "OpenStreetMap contributors (ODbL) · WorldPop and GHSL (CC BY 4.0) · TomTom Traffic Index 2025, TomTom International BV · "
           "Contains modified Copernicus Sentinel data (Sentinel-5P TROPOMI, via NASA GES DISC) · ERA5, Copernicus Climate Change "
           "Service · US Embassy fine dust via OpenAQ · JICA · ITB · geoBoundaries · EOxCloudless 2016 · ETOPO 2022 · "
           "the study's model and checks: openstudy.id/transport")
    return {"week": week, "rail": {"stations": sorted({tuple(v) for v in stops.values()}), "lines": lines, "freq": freq_segs, "freqStations": len(fst)},
            "boxes": {"plants": air["t10"]["box"]}, "endCredits": end, "bpsNotice": notice,
            "asof": asof, "map": {"vb": vb, "provinces": provs}, "units": units, "flows": fl,
            "region": {"box": region["box"], "credit": region["credit"]},
            "credits": {"bps": "BPS, commuter survey of October 2023",
                        "map": "Map: geoBoundaries (CC BY 3.0 IGO) · EOxCloudless 2016, Copernicus Sentinel data (CC BY 4.0) · "
                               "lights where people live: GHS-POP 2025"}}
