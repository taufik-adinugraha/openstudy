"""D-T4 rail: the /transit/ hand-encoded frequency timetable, updated to September 2026.

    python3 -I acc_rail.py        # reads the fresh Overpass rail relations, writes data/acc/gtfs/rail_handencoded_2026-09.zip

What changed from cases/transit-equity/pipeline/gtfs_rail.py (the spec allows exactly these updates):
  - LRT Jakarta runs Kelapa Gading -> Manggarai (11 stations, OSM relation 10693160) at the official 15-minute
    headway, 05:30-20:00 (Dishub DKI, 25 Sep 2026); after 20:00 only Kelapa Gading -> Velodrome (old value kept).
  - KRL headways re-read from KAI Commuter's statements on its 2025 timetable (GAPEKA 2025, from 1 Feb 2025):
    Bogor line 5 min at peak, Bekasi line 7 min, Serpong line 10 min, Cikarang-Kampung Bandan via Pasar Senen every
    30 min (VP Corporate Secretary Joni Martinus, detikNews, 8 Feb 2025); Nambo-Depok every 70 min (Bisnis.com,
    31 Jan 2025, KAI Commuter's figures). Where no 2025 source was found the /transit/ value is kept and marked.
  - One relation per service pattern is named explicitly (the old builder took "the relation with most stations",
    which now picks the Cikarang loop's whole racket and mangles it).
Unchanged: average commercial speeds from /transit/ (except LRT Jakarta, whose new end-to-end time is 28 minutes),
run times spread by inter-station distance, no separate dwell, peak 05:00-09:00 and 16:00-20:00.
Every headway is written to rail_sources_2026-09.json with its source.
"""
from __future__ import annotations

import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import acc_common as C  # noqa: E402

DETIK_2025 = ("KAI Commuter VP Corporate Secretary Joni Martinus on GAPEKA 2025, detikNews 8 Feb 2025, "
              "https://news.detik.com/berita/d-7768649/icw-protes-krl-lama-buntut-gapeka-2025-kci-kami-evaluasi-dan-"
              "terima-saran")
BISNIS_2025 = ("Bisnis.com 31 Jan 2025 (KAI Commuter figures for GAPEKA 2025), "
               "https://ekonomi.bisnis.com/read/20250131/98/1835662/gapeka-2025-perjalanan-krl-ditambah-waktu-tunggu-"
               "makin-singkat (read through the Internet Archive)")
DISHUB_2026 = ("Dishub DKI, 25 Sep 2026, https://dishub.jakarta.go.id/sejak-diresmikan-lrt-jakarta-kelapa-gading-"
               "manggarai-layani-100-343-penumpang/")
JAWAPOS_2026 = ("Governor Pramono Anung via JawaPos: Pegangsaan Dua (Kelapa Gading)-Manggarai about 28 minutes, "
                "https://www.jawapos.com/jabodetabek/2607140215/jalur-baru-lrt-jakarta-diresmikan-agustus-2026-"
                "pegangsaan-dua-manggarai-cuma-28-menit")
TRANSIT_2026_08 = "kept from /transit/ (cases/transit-equity/pipeline/config.py, read 2026-08-30): no 2025-26 source found"

PEAK = [("05:00:00", "09:00:00"), ("16:00:00", "20:00:00")]
OFF = [("09:00:00", "16:00:00"), ("20:00:00", "23:30:00")]

# key -> line definition. pattern: (relation id, first station index, last station index inclusive or None,
#                                    [(start, end, headway_min, source), ...])
LINES = {
    "mrt_north_south": dict(
        name="MRT North-South line", operator="MRT Jakarta", route_type=1, speed_kmh=31.0,
        speed_source="/transit/: 15.7 km Lebak Bulus-Bundaran HI in under 30 min (jakartamrt.co.id)",
        patterns=[(9677669, 0, None, [(s, e, 5, "/transit/: jakartamrt.co.id jadwal (5 min peak)") for s, e in PEAK]
                   + [(s, e, 10, "/transit/: jakartamrt.co.id jadwal (10 min off-peak)") for s, e in OFF])]),
    "lrt_jabodebek": dict(
        name="LRT Jabodebek, Cibubur line", operator="KAI LRT Jabodebek", route_type=0, speed_kmh=32.0,
        speed_source="/transit/: ~24 km Harjamukti-Dukuh Atas in ~45 min (lrtjabodebek.kai.id)",
        patterns=[(16036440, 0, None, [(s, e, 4.5, TRANSIT_2026_08) for s, e in PEAK]
                   + [(s, e, 6.5, TRANSIT_2026_08) for s, e in OFF])]),
    "lrt_jabodebek_bekasi": dict(
        name="LRT Jabodebek, Bekasi line", operator="KAI LRT Jabodebek", route_type=0, speed_kmh=32.0,
        speed_source="/transit/ (as the Cibubur line)",
        patterns=[(16079479, 0, None, [(s, e, 4.5, TRANSIT_2026_08) for s, e in PEAK]
                   + [(s, e, 6.5, TRANSIT_2026_08) for s, e in OFF])]),
    "lrt_jakarta": dict(
        name="LRT Jakarta (Kelapa Gading-Manggarai)", operator="LRT Jakarta", route_type=0, speed_kmh=None,
        end_to_end_min=28, speed_source=JAWAPOS_2026,
        patterns=[(10693160, 0, None, [("05:30:00", "20:00:00", 15, DISHUB_2026 + ": 'beroperasi pukul 05.30-20.00 WIB "
                                        "dengan headway 15 menit'")]),
                  (10693160, 0, 5, [("20:00:00", "23:00:00", 10, DISHUB_2026 + " (Kelapa Gading-Velodrome after 20:00); "
                                     "headway " + TRANSIT_2026_08)])]),
    "krl_bogor": dict(
        name="KRL Bogor line", operator="KAI Commuter", route_type=2, speed_kmh=36.0,
        speed_source="/transit/ (54.8 km Bogor-Jakarta Kota); KAI Commuter's 2025 figure is 85 min, see notes",
        patterns=[(16877210, 0, None, [(s, e, 5, DETIK_2025 + ": 'Di lintas Bogor, headway pada jam sibuk adalah 5 "
                                        "menit'") for s, e in PEAK] + [(s, e, 10, TRANSIT_2026_08) for s, e in OFF]),
                  # Nambo branch shuttle: Depok (index 19) .. Nambo (22) of relation 16877211
                  (16877211, 19, None, [(s, e, 70, BISNIS_2025 + ": 'relasi Nambo - Depok menjadi 1 jam 10 menit'")
                                        for s, e in PEAK + OFF])]),
    "krl_cikarang": dict(
        name="KRL Cikarang loop line", operator="KAI Commuter", route_type=2, speed_kmh=36.0,
        speed_source="/transit/",
        patterns=[(15097497, 0, None, [(s, e, 7, DETIK_2025 + ": 'lintas Bekasi selama 7 menit'") for s, e in PEAK]
                   + [(s, e, 15, TRANSIT_2026_08) for s, e in OFF]),
                  # via Pasar Senen: Cikarang (0) .. Kampung Bandan (18) of relation 2922163
                  (2922163, 0, 18, [(s, e, 30, DETIK_2025 + ": 'Headway perjalanan Commuter Line menuju Kampung "
                                     "Bandan via Stasiun Pasar Senen adalah 30 menit sekali'") for s, e in PEAK + OFF])]),
    "krl_rangkasbitung": dict(
        name="KRL Rangkasbitung line", operator="KAI Commuter", route_type=2, speed_kmh=40.0,
        speed_source="/transit/ (KAI Commuter's 2025 Rangkasbitung-Tanah Abang is 98 min, see notes)",
        patterns=[(15094546, 0, None, [(s, e, 12, TRANSIT_2026_08 + " (whole line)") for s, e in PEAK]
                   + [(s, e, 20, TRANSIT_2026_08) for s, e in OFF]),
                  # Tanah Abang (0) .. Serpong (7): a 60-min short pattern makes the Serpong section 10 min at peak
                  (15094546, 0, 7, [(s, e, 60, DETIK_2025 + ": 'lintas Serpong memiliki headway 10 menit' -> "
                                     "1/12 + 1/60 = 1/10 on Tanah Abang-Serpong") for s, e in PEAK])]),
    "krl_tangerang": dict(
        name="KRL Tangerang line", operator="KAI Commuter", route_type=2, speed_kmh=32.0, speed_source="/transit/",
        patterns=[(17193463, 0, None, [(s, e, 20, TRANSIT_2026_08) for s, e in PEAK]
                   + [(s, e, 30, TRANSIT_2026_08) for s, e in OFF])]),
    "krl_tanjung_priok": dict(
        name="KRL Tanjung Priok line", operator="KAI Commuter", route_type=2, speed_kmh=32.0, speed_source="/transit/",
        patterns=[(2922237, 0, None, [(s, e, 30, TRANSIT_2026_08) for s, e in PEAK]
                   + [(s, e, 60, TRANSIT_2026_08) for s, e in OFF])]),
}


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9 ]", " ", (s or "").lower()).strip()


def relation_stops(data: dict) -> dict:
    nodes = {e["id"]: e for e in data["elements"] if e["type"] == "node"}
    out = {}
    for rel in (e for e in data["elements"] if e["type"] == "relation"):
        stops = []
        for m in rel.get("members", []):
            if m["type"] != "node" or m["ref"] not in nodes:
                continue
            nd = nodes[m["ref"]]
            nm = nd.get("tags", {}).get("name")
            if not nm:
                continue
            stops.append({"name": nm, "lat": nd["lat"], "lon": nd["lon"], "osm_node": nd["id"]})
        out[rel["id"]] = {"name": rel.get("tags", {}).get("name", ""), "stops": stops}
    return out


def hhmmss(t: int) -> str:
    return f"{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}"


def main() -> None:
    data = json.loads(C.RAIL_OVERPASS.read_text())
    rels = relation_stops(data)
    files = {
        "agency.txt": ["agency_id,agency_name,agency_url,agency_timezone"],
        "stops.txt": ["stop_id,stop_name,stop_lat,stop_lon"],
        "routes.txt": ["route_id,agency_id,route_short_name,route_long_name,route_type"],
        "trips.txt": ["route_id,service_id,trip_id,trip_headsign,direction_id"],
        "stop_times.txt": ["trip_id,arrival_time,departure_time,stop_id,stop_sequence,shape_dist_traveled"],
        "frequencies.txt": ["trip_id,start_time,end_time,headway_secs,exact_times"],
        "calendar.txt": ["service_id,monday,tuesday,wednesday,thursday,friday,saturday,sunday,start_date,end_date",
                         "WEEKDAY,1,1,1,1,1,1,1,20250101,20271231"],
    }
    agencies = {}
    stop_ids = {}          # (line, osm node) -> stop_id ; one stop per station per line
    sources = {}
    for key, L in LINES.items():
        aid = re.sub(r"[^A-Za-z0-9]", "", L["operator"])
        if aid not in agencies:
            agencies[aid] = L["operator"]
            files["agency.txt"].append(f'{aid},"{L["operator"]}",https://example.invalid,Asia/Jakarta')
        rid = f"rail_{key}"
        files["routes.txt"].append(f'{rid},{aid},"{key}","{L["name"]}",{L["route_type"]}')
        speed = L["speed_kmh"]
        if speed is None:                              # LRT Jakarta: speed from the published end-to-end time
            st = rels[L["patterns"][0][0]]["stops"]
            length = sum(float(C.haversine_m(a["lat"], a["lon"], b["lat"], b["lon"])) for a, b in zip(st, st[1:]))
            speed = length / 1000 / (L["end_to_end_min"] / 60)
        mps = speed * 1000 / 3600
        line_src = {"name": L["name"], "operator": L["operator"], "route_type": L["route_type"],
                    "avg_commercial_kmh": round(speed, 2), "speed_source": L["speed_source"], "patterns": []}
        for pi, (rel_id, i0, i1, windows) in enumerate(L["patterns"]):
            rel = rels[rel_id]
            st = rel["stops"][i0:(None if i1 is None else i1 + 1)]
            for s in st:
                k = (key, s["osm_node"])
                if k not in stop_ids:
                    sid = f"{rid}_{len(stop_ids)}"
                    stop_ids[k] = sid
                    files["stops.txt"].append(f'{sid},"{s["name"].replace(chr(34), "")}",{s["lat"]:.6f},{s["lon"]:.6f}')
            for direction in (0, 1):
                seq = st if direction == 0 else list(reversed(st))
                tid = f"{rid}_p{pi}_d{direction}"
                files["trips.txt"].append(f'{rid},WEEKDAY,{tid},"{seq[-1]["name"]}",{direction}')
                t, dist = 6 * 3600, 0.0
                for i, s in enumerate(seq):
                    if i:
                        d = float(C.haversine_m(seq[i - 1]["lat"], seq[i - 1]["lon"], s["lat"], s["lon"]))
                        dist += d
                        t += max(60, int(round(d / mps)))
                    files["stop_times.txt"].append(
                        f"{tid},{hhmmss(t)},{hhmmss(t)},{stop_ids[(key, s['osm_node'])]},{i + 1},{dist:.1f}")
                for (a, b, hw, _src) in windows:
                    files["frequencies.txt"].append(f"{tid},{a},{b},{int(round(hw * 60))},0")
            line_src["patterns"].append({
                "osm_relation": rel_id, "osm_relation_name": rel["name"], "from": st[0]["name"], "to": st[-1]["name"],
                "stations": len(st), "length_km": round(sum(float(C.haversine_m(a["lat"], a["lon"], b["lat"], b["lon"]))
                                                            for a, b in zip(st, st[1:])) / 1000, 2),
                "headways": [{"from": a, "to": b, "headway_min": hw, "source": src} for a, b, hw, src in windows]})
        sources[key] = line_src
    C.RAIL_GTFS.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(C.RAIL_GTFS, "w", zipfile.ZIP_DEFLATED) as z:
        for name, rows in files.items():
            z.writestr(name, "\n".join(rows) + "\n")
    meta = {
        "built_utc": C.utc_now(),
        "note": ("Hand-encoded frequency GTFS (no operator publishes one): /transit/'s timetable updated to September "
                 "2026 as D-T4 says. Stations and their order come from OpenStreetMap route relations (ODbL) read "
                 "through Overpass on 2026-10-22; run times spread the line's average commercial speed over "
                 "great-circle distances between stations."),
        "overpass_file": C.RAIL_OVERPASS.name,
        "overpass_timestamp": data.get("osm3s", {}).get("timestamp_osm_base"),
        "not_encoded": ["Soekarno-Hatta airport line (not in the /transit/ timetable)",
                        "KRL Walahar (Cikarang-Purwakarta, outside the study box)",
                        "Kalayang airport people-mover"],
        "lines": sources,
    }
    C.write_json(C.RAIL_GTFS.with_name("rail_sources_2026-09.json"), meta)
    C.log("rail GTFS", C.RAIL_GTFS, f"{len(LINES)} lines, {len(stop_ids)} line-stations,",
          f"{len(files['trips.txt']) - 1} trips")
    for k, v in sources.items():
        C.log(f"  {k}: {v['avg_commercial_kmh']} km/h;",
              "; ".join(f"{p['from']}->{p['to']} ({p['stations']} st, {p['length_km']} km) "
                        + "/".join(str(h['headway_min']) for h in p['headways']) for p in v["patterns"]))


if __name__ == "__main__":
    main()
