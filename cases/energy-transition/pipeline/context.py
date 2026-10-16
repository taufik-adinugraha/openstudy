"""Facts from outside the study, set beside its measurements on the plain page: where Indonesia's nickel goes, which
electric cars Indonesians bought, and which of those cars have batteries with no nickel in them. Each figure is
quoted from its source, with the link, here and nowhere else; the shares the page prints are worked out below from
the quoted figures, so the page types none (ops/gates typed). No check rests on them, and they are outside the freeze.

Battery chemistry is counted only where a source below says it, and only the 20 best-selling models are listed, so
the share of cars with nickel-free batteries is a floor: a brand's count covers its best-sellers alone, and models the
sources do not cover are counted as not checked, never as nickel.

Writes web/src/data/context.json.

    python3 pipeline/context.py
"""

from __future__ import annotations

import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "web" / "src" / "data" / "context.json"

SOURCES = [
    {"id": "crea-nickel", "name": "CREA (Moezbar and Hasan), Indonesia's nickel: Aimed at EVs but still parked in stainless "
     "steel, 16 April 2026", "url": "https://energyandcleanair.org/publication/indonesias-nickel-aimed-at-evs-but-still-parked-in-stainless-steel/",
     "what": "Where Indonesia's nickel went in 2025", "terms": "Cited"},
    {"id": "ev-sales", "name": "KatadataOTO, the 20 best-selling electric cars in Indonesia in 2025 by wholesales, 14 January "
     "2026, from Gaikindo's figures", "url": "https://auto.katadata.co.id/car/wholesales-20-best-selling-electric-cars-in-indonesia-2025-byd-dominates-22945",
     "what": "Electric cars sold in Indonesia in 2025 and 2024, and the 20 best-selling models of 2025", "terms": "Cited"},
    {"id": "byd-blade", "name": "CnEVPost, BYD's blade battery now used in all of its all-electric models, 19 July 2021",
     "url": "https://cnevpost.com/2021/07/19/byds-blade-battery-now-used-in-all-of-its-all-electric-models/",
     "what": "BYD's electric cars run on its Blade battery, a lithium iron phosphate (LFP) battery", "terms": "Cited"},
    {"id": "wuling-lfp", "name": "detikOto, Disinggung Gibran, ini mobil listrik pengguna baterai LFP, 22 January 2024",
     "url": "https://oto.detik.com/mobil-listrik/d-7153685/disinggung-gibran-ini-mobil-listrik-pengguna-baterai-lfp",
     "what": "Wuling's Air ev and BinguoEV run on LFP batteries", "terms": "Cited"},
    {"id": "lfp", "name": "Climate Home News (Joe Lo), Cobalt and nickel-free electric car batteries boom in “good news” "
     "for rainforests, 29 May 2025, citing the IEA", "url": "https://www.climatechangenews.com/2025/05/29/cobalt-and-nickel-free-evs-car-batteries-boom-in-good-news-for-rainforests/",
     "what": "LFP batteries hold no nickel or cobalt; nearly half of the world's electric cars had them in 2024", "terms": "Cited"},
    {"id": "epa-no2", "name": "US Environmental Protection Agency, Basic information about NO2",
     "url": "https://www.epa.gov/no2-pollution/basic-information-about-no2",
     "what": "What breathing NO2 does to people", "terms": "US government publication; cited"},
]

# CREA's brief, in its own words.
NICKEL = {"year": 2025, "stainless_pct": 83, "battery_pct": 17, "source": "crea-nickel",
          "quote": "the vast majority (83%) of Indonesiaʼs nickel production was absorbed by the stainless steel sector "
                   "in 2025, with only 17% going to the EV battery supply chain"}

# Gaikindo's wholesales as KatadataOTO lists them: the year's total, the year before's, and the 20 best-selling models
# in the source's order (it lists the Jaecoo J5 EV after the Omoda E5 although it sold more; the order is kept).
EV_YEAR, EV_TOTAL, EV_TOTAL_BEFORE = 2025, 103915, 43188
EV_MODELS = [("BYD", "Atto 1", 22582), ("BYD", "M6", 10682), ("BYD", "Sealion 7", 8402), ("Denza", "D9", 7474),
             ("Chery", "J6", 6070), ("VinFast", "VF e34", 5974), ("Wuling", "BinguoEV", 4213), ("Wuling", "Air ev", 3894),
             ("VinFast", "VF 5", 3106), ("Aion", "V", 3087), ("BYD", "Atto 3", 2991), ("Wuling", "Cloud EV", 2312),
             ("Geely", "EX5", 2240), ("Aion", "Hyptec HT", 1914), ("VinFast", "VF 3", 1772), ("Wuling", "Darion EV", 1706),
             ("Chery", "Omoda E5", 1404), ("Jaecoo", "J5 EV", 1663), ("BYD", "Seal", 1195), ("Aion", "UT", 1087)]

# Nickel-free (LFP) batteries, only where a source says so: every BYD-brand electric car, and two of Wuling's.
LFP_BRANDS = {"BYD": "byd-blade"}
LFP_MODELS = {("Wuling", "BinguoEV"): "wuling-lfp", ("Wuling", "Air ev"): "wuling-lfp"}

# LFP batteries in the world's electric cars, as the article reports the IEA's figures.
LFP_WORLD = {"year": 2024, "words": "nearly half", "source": "lfp",
             "quote": "Lithium iron phosphate batteries do not contain cobalt and nickel"}

# What NO2 does to people who breathe it, in the EPA's words.
NO2_HEALTH = {"source": "epa-no2", "quote": [
    "Breathing air with a high concentration of NO2 can irritate airways in the human respiratory system.",
    "Such exposures over short periods can aggravate respiratory diseases, particularly asthma",
    "Longer exposures to elevated concentrations of NO2 may contribute to the development of asthma"]}


def lfp_source(brand: str, model: str) -> str | None:
    return LFP_MODELS.get((brand, model)) or LFP_BRANDS.get(brand)


def main() -> None:
    models = [{"brand": b, "model": m, "units": u, "lfp_source": lfp_source(b, m)} for b, m, u in EV_MODELS]
    assert sum(r["units"] for r in models) < EV_TOTAL, "the 20 best-sellers cannot outsell the whole market"
    lfp = [r for r in models if r["lfp_source"]]
    byd = [r for r in models if r["brand"] == "BYD"]
    wuling_lfp = [r for r in lfp if r["brand"] == "Wuling"]
    best = max(models, key=lambda r: r["units"])
    n_lfp, n_byd, n_wuling = (sum(r["units"] for r in x) for x in (lfp, byd, wuling_lfp))
    out = {
        "nickel": NICKEL,
        "ev": {
            "year": EV_YEAR, "total": EV_TOTAL, "total_before": EV_TOTAL_BEFORE, "growth": EV_TOTAL / EV_TOTAL_BEFORE,
            "source": "ev-sales", "models": models,
            "best": {"brand": best["brand"], "model": best["model"], "units": best["units"], "share": best["units"] / EV_TOTAL},
            "byd": {"n_models": len(byd), "units": n_byd, "share": n_byd / EV_TOTAL},
            "wuling_lfp": {"models": [r["model"] for r in wuling_lfp], "units": n_wuling, "share": n_wuling / EV_TOTAL},
            "lfp_known": {"units": n_lfp, "share": n_lfp / EV_TOTAL},
            "not_checked": {"units": EV_TOTAL - n_lfp, "share": (EV_TOTAL - n_lfp) / EV_TOTAL},
        },
        "lfp_world": LFP_WORLD,
        "no2_health": NO2_HEALTH,
        "sources": SOURCES,
    }
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"  wrote {OUT.name}: {n_lfp:,} of {EV_TOTAL:,} electric cars sold in {EV_YEAR} have batteries known to hold "
          f"no nickel ({n_lfp / EV_TOTAL:.1%}); BYD {n_byd:,} ({n_byd / EV_TOTAL:.1%}); best-seller {best['brand']} "
          f"{best['model']} {best['units']:,}")


if __name__ == "__main__":
    main()
