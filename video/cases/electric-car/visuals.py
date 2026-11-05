"""Data for the pictures, read from files, never typed: the EPA's city test as a speed trace, the 27 twins, and each province's
coal added and the chart rows the page shows."""
import json
from pathlib import Path


def build(video_dir, assets_dir, F, cfg):
    root = Path(video_dir).resolve().parents[2] / "cases/energy-transition"
    E = json.loads((root / "web/src/data/efficiency.json").read_text())
    C = json.loads((root / "web/src/data/car.json").read_text())
    X = json.loads((root / "web/src/data/context.json").read_text())
    H = json.loads((root / "web/src/data/hero.json").read_text())
    SM = json.loads((root / "web/src/data/summary.json").read_text())
    trace = [float(l.split("\t")[1]) * 1.609344 for l in (root / "data/raw/efficiency/epa/uddscol.txt").read_text().splitlines()[2:] if l.strip()]
    nb = {c["code"]: c for c in X["neighbours"]["countries"]}
    return {"typical": {"grid": E["chain"]["typical"]["grid_less"], "coal": E["chain"]["typical"]["coal_less"]}, 
        "twins": [{"name": f"{t['make']} {t['model']}", "year": t["year"], "ev": t["ev_kwh"], "pet": t["petrol_kwh"], "x": t["ratio"]} for t in E["twins"]],
        "trace": [round(v, 1) for v in trace[::3]],          # km/h, every 3 seconds
        "trace_s": 3,
        "wheels": {g: {k: {"wheels": E["wheels"][g][k]["wheels_share"]["median"], "drag": E["wheels"][g][k]["drag_share"]["median"]} for k in ("city", "highway")} for g in ("petrol", "electric")},
        "home": C["home"], "house": C["house"], "va_rows": [["450 VA", C["home"]["va450_m"]], ["900 VA", C["home"]["va900_m"]], ["1,300 VA", C["home"]["va1300_m"]], ["2,200 VA", C["home"]["va2200_m"]], ["Larger", C["house"]["above2200_m"]]],
        "night": C["night"], "solar": {k: C["solar"][k] for k in ("hours_from", "hours_to")},
        "nb": {"vnm": [nb["VNM"]["sun_wind_first"], nb["VNM"]["sun_wind_latest"]], "idn": [nb["IDN"]["sun_wind_first"], nb["IDN"]["sun_wind_latest"]], "first": X["neighbours"]["first"], "latest": X["neighbours"]["latest"]},
        "ev_share": X["ev"]["lfp_known"]["share"],
        "nb_years": json.loads((Path(video_dir).resolve() / "data/owid-sun-wind.json").read_text())["percent_of_electricity"],
        "parks": [{k: m.get(k) for k in ("id", "short", "name", "lon", "lat", "excess_2019", "excess_2025")} for m in H["markers"] if m.get("kind") == "park"],
        "coal_prov": [{"name": r["name"], "mw": r["added_shown"]} for r in SM["lead"]["numbers"]["coal_added_by_province"][:2]],
        "clean_gw": SM["lead"]["numbers"]["renewable_added_mw"] / 1000,
        "street": {k: C["street"][k] for k in ("no2_sunday_ratio", "no2_ci", "pm25_sunday_fall", "pm25_lo", "pm25_hi")},
    }
