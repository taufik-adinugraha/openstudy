import json, os, sys
N = sys.argv[1]
OUT = sys.argv[2]
recs = []
for f in ("recs_korea_japan.json", "recs_china.json", "recs_india_russia.json"):
    recs += json.load(open(os.path.join(N, f), encoding="utf-8"))
order = ["ahi", "ami", "gems", "goci-ii", "mi-coms", "goci", "agri", "giirs", "ghi", "s-vissr",
         "insat-imager", "msu-gs", "msu-gsm", "lmi", "insat-sounder"]
byid = {r["id"]: r for r in recs}
recs = [byid[i] for i in order]
owned = ["himawari-9", "himawari-8", "geo-kompsat-2a", "gems-on-geo-kompsat-2b", "goci-ii-on-geo-kompsat-2b",
         "coms-1", "fy-4a", "fy-4b", "fy-4c", "fy-2g", "fy-2h", "insat-3d", "insat-3dr", "insat-3ds",
         "elektro-l-no-2", "elektro-l-no-4", "arktika-m-no-1", "arktika-m-no-2"]
by_sat = {
    "himawari-9": ["ahi"], "himawari-8": ["ahi"], "geo-kompsat-2a": ["ami"],
    "gems-on-geo-kompsat-2b": ["gems"], "goci-ii-on-geo-kompsat-2b": ["goci-ii"],
    "coms-1": ["mi-coms", "goci"],
    "fy-4a": ["agri", "giirs", "lmi"], "fy-4b": ["agri", "giirs", "ghi"], "fy-4c": ["agri", "giirs", "lmi"],
    "fy-2g": ["s-vissr"], "fy-2h": ["s-vissr"],
    "insat-3d": ["insat-imager", "insat-sounder"], "insat-3dr": ["insat-imager", "insat-sounder"],
    "insat-3ds": ["insat-imager", "insat-sounder"],
    "elektro-l-no-2": ["msu-gs"], "elektro-l-no-4": ["msu-gs"],
    "arktika-m-no-1": ["msu-gsm"], "arktika-m-no-2": ["msu-gsm"],
}
also = {
    "himawari-9": ["DCP data relay for ground data-collection platforms"],
    "himawari-8": ["DCP data relay for ground data-collection platforms"],
    "geo-kompsat-2a": ["KSEM space-weather monitor (particle detector, magnetometer, charging monitor)"],
    "gems-on-geo-kompsat-2b": ["GOCI-II ocean-colour imager on the same satellite (its own entry)"],
    "goci-ii-on-geo-kompsat-2b": ["GEMS spectrometer on the same satellite (its own entry)"],
    "coms-1": ["Ka-band communications payload"],
    "fy-4a": ["SEMP space-environment monitoring package"],
    "fy-4b": ["SEMP space-environment monitoring package"],
    "fy-4c": ["SUVI solar extreme-ultraviolet imager", "MUSI ionosphere ultraviolet imager",
              "SXUS solar X-ray and extreme-ultraviolet flux meter"],
    "fy-2g": ["SEM space-environment monitor"], "fy-2h": ["SEM space-environment monitor"],
    "insat-3d": ["data relay transponder", "satellite-aided search and rescue transponder"],
    "insat-3dr": ["data relay transponder", "satellite-aided search and rescue transponder"],
    "insat-3ds": ["data relay transponder", "satellite-aided search and rescue transponder"],
    "elektro-l-no-2": ["GGAK-E space-weather package", "data collection and COSPAS-SARSAT relay"],
    "elektro-l-no-4": ["GGAK-E space-weather package", "data collection and COSPAS-SARSAT relay"],
    "arktika-m-no-1": ["GGAK-VE space-weather package", "data collection and COSPAS-SARSAT relay"],
    "arktika-m-no-2": ["GGAK-VE space-weather package", "data collection and COSPAS-SARSAT relay"],
}
C = json.load(open(os.path.join(N, "contradictions.json"), encoding="utf-8"))
notes = open(os.path.join(N, "notes.txt"), encoding="utf-8").read().strip()
part = {"batch": "GEO2", "satellites_owned": owned, "instruments": recs, "by_satellite": by_sat,
        "also_carries": also, "inventory_contradictions": C, "notes": notes}
json.dump(part, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("wrote", OUT, len(recs), "instruments")
