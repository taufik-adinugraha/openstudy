"""The opening picture for the GDP cross-check: Indonesia's ports, seen through ship tracking.

Presentation only. It decides nothing, feeds no check and sits outside the freeze. freeze.py
fingerprints `pipeline/*.py` (not recursive), the Makefile, the README and pyproject.toml, so this
file lives in pipeline/presentation/ and its make target lives in GNUmakefile, which includes the
frozen Makefile unchanged. Putting either into a fingerprinted file would move the digest, and
validate.py would then refuse to publish until the checks ran again under a new freeze.

Reads (never writes) the frozen inputs:
  data/indicators/portwatch.parquet        IMF PortWatch daily rows, one per port per day
  data/indicators/portwatch_ports.parquet  PortWatch ports database: names and coordinates
  data/official/gdp_growth_q.parquet       BPS var 104, through checks.read(), the reader that
                                           export_web.so_far() uses
and one presentation input it downloads once:
  data/raw/naturalearth/ne_50m_admin_0_countries_v5.1.2.geojson   Natural Earth, public domain

Writes:
  web/public/data/hero/frames.json   loaded by the page after it opens: ports, the weekly cargo
                                     matrix (uint16, base64), national weekly totals, coastlines and
                                     official quarterly growth
  web/src/data/hero.json             imported at build time: the text summary, the tables, the
                                     legend values and the sources
  openstudy/public/tiles/gdp.svg     the home-page card, coarsened from the same weeks

Weeks run Monday to Sunday; only weeks with all seven days in the data are kept, so the last week
shown is the latest complete one. A dot's area is the port's cargo that week: PortWatch's `import`
plus `export` (tonnes, all five ship types, estimated from the change in each ship's draught at the
port call). PortWatch fills the cargo fields for every port on every day, so no dot falls back to
port calls. Ports with calls but no cargo estimate in any week are drawn as position marks only,
and the record names them.

    uv run python pipeline/presentation/hero.py        (make hero; research VM only)
"""

from __future__ import annotations

import base64
import hashlib
import importlib.util
import json
import math
import sys
import time
from importlib.machinery import SourceFileLoader
from pathlib import Path

import numpy as np
import pandas as pd
import requests

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import checks as CK  # noqa: E402  (var 104 reader, as in export_web.so_far)
from config import DATA, PORTWATCH, ROOT  # noqa: E402
from export_web import TOTAL_ITEM  # noqa: E402

REPO = ROOT.parents[1]
IND = DATA / "indicators"
OUT_PUBLIC = ROOT / "web" / "public" / "data" / "hero"
OUT_SRC = ROOT / "web" / "src" / "data" / "hero.json"
TILE = REPO / "openstudy" / "public" / "tiles" / "gdp.svg"

NE_VERSION = "v5.1.2"
NE_URL = (f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/{NE_VERSION}"
          "/geojson/ne_50m_admin_0_countries.geojson")
NE_FILE = DATA / "raw" / "naturalearth" / f"ne_50m_admin_0_countries_{NE_VERSION}.geojson"
UA = {"User-Agent": "openstudy-research"}

INDEX_BASE = 100          # the index: the average week of the first year = 100
N_TOP = 5                 # ports labelled on the map
N_TABLE = 20              # ports in the yearly table
COAST_TOL_DEG = 0.015     # Douglas-Peucker tolerance for the page's coastlines (~0.35 px at 1,100 px)
MIN_RING_DEG = 0.04       # rings smaller than this across are below a pixel on the page
Q = 100                   # coordinates stored in hundredths of a degree
TILE_BLOCK = 8            # weeks per frame in the home-page card
TILE_RMAX = 15.0          # card pixels, the largest port-block
MA_WEEKS = 13             # the timeline's thick lines: trailing average of the latest 13 weeks (a quarter)

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def _load(name: str, rel: str):
    """Import a repository module by path (the house pattern in openstudy/tools/make_tiles.py)."""
    spec = importlib.util.spec_from_loader(name, SourceFileLoader(name, str(REPO / rel)))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


TILES = _load("make_tiles", "openstudy/tools/make_tiles.py")   # project, thin, path_d, simplify


# ------------------------------------------------------------------ inputs
def natural_earth() -> dict:
    if not NE_FILE.exists():
        NE_FILE.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(4):
            try:
                r = requests.get(NE_URL, headers=UA, timeout=180)
                r.raise_for_status()
                NE_FILE.write_bytes(r.content)
                break
            except requests.RequestException:
                time.sleep(10 * (attempt + 1))
        else:
            raise SystemExit(f"Natural Earth download failed: {NE_URL}")
    return json.loads(NE_FILE.read_text())


def rings_of(feat: dict) -> list:
    return TILES.rings_from_geojson(feat)


def gdp_quarters(first_year: int) -> list[dict]:
    g = CK.read(CK.OFF, "gdp_growth_q")
    g = g[(g["item_label_n"] == TOTAL_ITEM) & g["period_label_n"].isin(CK.QUARTERS)
          & g["cat_label"].str.contains("(y-on-y)", regex=False)]
    g = g.assign(q=g["period_label_n"].map(CK.QUARTERS), year=g["year"].astype(int))
    g = g[g["year"] >= first_year].sort_values(["year", "q"])
    if g.duplicated(["year", "q"]).any():
        raise SystemExit("var 104: more than one whole-economy y-on-y value for a quarter")
    return [{"period": f"{int(r.year)} Q{int(r.q)}", "year": int(r.year), "q": int(r.q),
             "yoy": round(float(r.value), 2)} for r in g.itertuples()]


# ------------------------------------------------------------------ geometry
def clip(ring: list, x0: float, y0: float, x1: float, y1: float) -> list:
    """Sutherland-Hodgman against a rectangle; neighbours are clipped outside the visible frame."""
    pts = ring[:-1] if ring and ring[0] == ring[-1] else list(ring)

    def cut(pts, inside, meet):
        out = []
        for i, cur in enumerate(pts):
            prev = pts[i - 1]
            if inside(cur):
                if not inside(prev):
                    out.append(meet(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(meet(prev, cur))
        return out

    def at_x(a, b, x):
        t = (x - a[0]) / (b[0] - a[0])
        return [x, a[1] + t * (b[1] - a[1])]

    def at_y(a, b, y):
        t = (y - a[1]) / (b[1] - a[1])
        return [a[0] + t * (b[0] - a[0]), y]

    for inside, meet in ((lambda p: p[0] >= x0, lambda a, b: at_x(a, b, x0)),
                         (lambda p: p[0] <= x1, lambda a, b: at_x(a, b, x1)),
                         (lambda p: p[1] >= y0, lambda a, b: at_y(a, b, y0)),
                         (lambda p: p[1] <= y1, lambda a, b: at_y(a, b, y1))):
        pts = cut(pts, inside, meet)
        if len(pts) < 3:
            return []
    return pts + [pts[0]]


def encode(ring: list) -> list[int]:
    """Hundredths of a degree, first point absolute, then deltas; repeated points dropped."""
    out, px, py = [], 0, 0
    for lon, lat in ring:
        x, y = round(lon * Q), round(lat * Q)
        if out and x == px and y == py:
            continue
        out += [x - px, y - py]
        px, py = x, y
    return out if len(out) >= 6 else []


def coast(rings: list, box=None) -> list:
    keep = []
    for r in rings:
        if len(r) < 4:
            continue
        if box:
            r = clip(r, *box)
            if not r:
                continue
        xs, ys = [p[0] for p in r], [p[1] for p in r]
        if max(max(xs) - min(xs), max(ys) - min(ys)) < MIN_RING_DEG:
            continue
        s = TILES.simplify(r, COAST_TOL_DEG, COAST_TOL_DEG)
        e = encode(s) if len(s) >= 4 else []
        if e:
            keep.append(e)
    return keep


# ------------------------------------------------------------------ helpers
def week_label(start: pd.Timestamp) -> str:
    end = start + pd.Timedelta(days=6)
    if start.year != end.year:
        return f"{start.day} {MONTHS[start.month - 1]} {start.year} – {end.day} {MONTHS[end.month - 1]} {end.year}"
    if start.month != end.month:
        return f"{start.day} {MONTHS[start.month - 1]} – {end.day} {MONTHS[end.month - 1]} {end.year}"
    return f"{start.day}–{end.day} {MONTHS[end.month - 1]} {end.year}"


def day_label(d: pd.Timestamp) -> str:
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def nice_legend(vmax: float) -> list[int]:
    """Reference circles for the legend: 1-2-5 steps between a tenth and three quarters of the largest week."""
    cands = [m * 10 ** k for k in range(3, 9) for m in (1, 2, 5)]
    pick = [c for c in cands if 0.1 * vmax <= c <= 0.75 * vmax]
    return pick[-3:]


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ------------------------------------------------------------------ main
def main() -> None:
    ports = pd.read_parquet(IND / "portwatch_ports.parquet", columns=["portid", "portname", "lat", "lon"])
    d = pd.read_parquet(IND / "portwatch.parquet", columns=["date", "portid", "portcalls", "import", "export"])
    d["date"] = pd.to_datetime(d["date"].astype(str).str[:10])
    d["cargo"] = d["import"].astype("int64") + d["export"].astype("int64")
    if d[["portcalls", "import", "export"]].isna().any().any():
        raise SystemExit("PortWatch rows with missing calls or cargo: decide the fallback before drawing")
    first, last = d["date"].min(), d["date"].max()
    n_ports = d["portid"].nunique()
    per_day = d.groupby("date")["portid"].nunique()
    all_days = pd.date_range(first, last, freq="D")
    if len(per_day) != len(all_days) or (per_day != n_ports).any():
        raise SystemExit("PortWatch days are not complete for every port; weeks would mix coverage")

    # complete Monday-Sunday weeks inside the record
    wk0 = first + pd.Timedelta(days=(7 - first.weekday()) % 7)
    wk_end = last - pd.Timedelta(days=(last.weekday() + 1) % 7)
    n_weeks = ((wk_end - wk0).days + 1) // 7
    w = d[(d["date"] >= wk0) & (d["date"] <= wk_end)].copy()
    w["wi"] = (w["date"] - wk0).dt.days // 7

    # ports ordered by cargo in the latest complete calendar year
    days_in_year = d.groupby(d["date"].dt.year)["date"].nunique()
    full_years = [int(y) for y, n in days_in_year.items()
                  if n == (366 if pd.Timestamp(year=int(y), month=12, day=31).dayofyear == 366 else 365)]
    latest_year = max(full_years)
    yearly = d.groupby([d["date"].dt.year.rename("year"), "portid"])["cargo"].sum().unstack(fill_value=0)
    order = yearly.loc[latest_year].sort_values(ascending=False, kind="stable").index.tolist()
    ports = ports.set_index("portid").loc[order].reset_index()
    if ports[["lat", "lon"]].isna().any().any():
        raise SystemExit("a PortWatch port has no coordinates")

    cargo = (w.groupby(["wi", "portid"])["cargo"].sum().unstack(fill_value=0)
             .reindex(index=range(n_weeks), columns=order, fill_value=0))
    calls_pp = (w.groupby(["wi", "portid"])["portcalls"].sum().unstack(fill_value=0)
                .reindex(index=range(n_weeks), columns=order, fill_value=0))
    M = cargo.to_numpy(dtype=np.int64)
    vmax = int(M.max())
    scale = max(1, math.ceil(vmax / 65535))
    Mq = np.rint(M / scale).astype("<u2")
    no_cargo = [ports.loc[i, "portname"] for i, pid in enumerate(order)
                if calls_pp[pid].sum() > 0 and cargo[pid].sum() == 0]
    silent = [ports.loc[i, "portname"] for i, pid in enumerate(order) if calls_pp[pid].sum() == 0]

    nat = w.groupby("wi")[["cargo", "portcalls"]].sum().reindex(range(n_weeks))
    week_starts = [wk0 + pd.Timedelta(days=7 * i) for i in range(n_weeks)]
    base_year = int(first.year)
    in_base = [i for i, s in enumerate(week_starts) if s.year == base_year]
    base_cargo = float(nat["cargo"].iloc[in_base].mean())
    base_calls = float(nat["portcalls"].iloc[in_base].mean())
    idx_cargo = (nat["cargo"] / base_cargo * INDEX_BASE).round(1)
    idx_calls = (nat["portcalls"] / base_calls * INDEX_BASE).round(1)
    ma = lambda col, b: (nat[col].rolling(MA_WEEKS).mean() / b * INDEX_BASE).round(1)
    ma_cargo, ma_calls = ma("cargo", base_cargo), ma("portcalls", base_calls)
    nan_none = lambda sr: [None if pd.isna(v) else float(v) for v in sr]

    # monthly national totals, complete months only
    mon = d.groupby(d["date"].dt.to_period("M")).agg(calls=("portcalls", "sum"), cargo=("cargo", "sum"),
                                                     days=("date", "nunique"))
    mon = mon[mon["days"] == [p.days_in_month for p in mon.index]]
    months = [{"month": f"{MONTHS[p.month - 1]} {p.year}", "ym": str(p), "calls": int(r.calls),
               "cargo_t": int(r.cargo)} for p, r in mon.iterrows()]

    # yearly cargo, the largest ports and all ports; the last year is partial if the record ends early
    years = sorted(int(y) for y in yearly.index)
    partial = [y for y in years if y not in full_years]
    table = {"years": years, "partial": {str(y): {"through": day_label(last)} for y in partial},
             "all": {str(y): int(yearly.loc[y].sum()) for y in years},
             "ports": [{"name": ports.loc[i, "portname"], "rank": i + 1,
                        "cargo_t": {str(y): int(yearly.loc[y, pid]) for y in years}}
                       for i, pid in enumerate(order[:N_TABLE])]}

    gdp = gdp_quarters(base_year)

    # coastlines: Indonesia, and its neighbours clipped just outside the frame
    ne = natural_earth()
    feats = ne["features"]
    idn = [f for f in feats if f["properties"].get("ADM0_A3") == "IDN"]
    if len(idn) != 1:
        raise SystemExit("Natural Earth: expected one Indonesia feature")
    idn_rings = rings_of(idn[0])
    xs = [p[0] for r in idn_rings for p in r] + ports["lon"].tolist()
    ys = [p[1] for r in idn_rings for p in r] + ports["lat"].tolist()
    pad_x, pad_y = 0.9, 0.4        # a little of Malaysia, Timor-Leste and Papua New Guinea at the edges
    bbox = [round(min(xs) - pad_x, 2), round(min(ys) - pad_y, 2), round(max(xs) + pad_x, 2), round(max(ys) + pad_y, 2)]
    outer = (bbox[0] - 1, bbox[1] - 1, bbox[2] + 1, bbox[3] + 1)
    near_feats = []
    for f in feats:
        if f is idn[0]:
            continue
        rs = rings_of(f)
        fx = [p[0] for r in rs for p in r]
        fy = [p[1] for r in rs for p in r]
        if fx and min(fx) <= outer[2] and max(fx) >= outer[0] and min(fy) <= outer[3] and max(fy) >= outer[1]:
            near_feats.append(f)
    land_idn = coast(idn_rings)
    land_near = [e for f in near_feats for e in coast(rings_of(f), outer)]

    top = list(range(N_TOP))
    legend_t = nice_legend(vmax)
    latest = n_weeks - 1
    lat_q = next((g for g in gdp if (g["year"], g["q"]) == (week_starts[latest].year,
                                                           (week_starts[latest].month - 1) // 3 + 1)), None)

    frames = {
        "v": 1,
        "weeks": {"first": str(wk0.date()), "n": n_weeks, "days": 7},
        "ports": {"id": order, "name": ports["portname"].tolist(),
                  "lon": [round(float(v), 3) for v in ports["lon"]], "lat": [round(float(v), 3) for v in ports["lat"]]},
        "top": top,
        "cargo": {"dtype": "uint16le", "scale_t": scale, "shape": [n_weeks, len(order)],
                  "b64": base64.b64encode(Mq.tobytes()).decode()},
        "vmax_t": vmax,
        "national": {"cargo_t": [int(v) for v in nat["cargo"]], "calls": [int(v) for v in nat["portcalls"]],
                     "idx_cargo": [float(v) for v in idx_cargo], "idx_calls": [float(v) for v in idx_calls],
                     "ma_weeks": MA_WEEKS, "ma_cargo": nan_none(ma_cargo), "ma_calls": nan_none(ma_calls)},
        "base": {"year": base_year, "value": INDEX_BASE},
        "gdp": gdp,
        "legend_t": legend_t,
        "land": {"q": Q, "bbox": bbox, "idn": land_idn, "near": land_near},
    }

    gq = sorted(gdp, key=lambda g: g["yoy"])
    hero = {
        "what": ("IMF PortWatch daily port calls and estimated cargo (import plus export, tonnes, all ship types) "
                 "at every Indonesian port in its database, summed to complete Monday-to-Sunday weeks."),
        "cargo_field": "import + export",
        "fallback_to_calls": False,
        "ports_without_cargo": no_cargo, "ports_without_calls": silent,
        "n_ports": len(order), "n_weeks": n_weeks, "bbox": bbox, "ma_weeks": MA_WEEKS,
        "first_day": str(first.date()), "last_day": str(last.date()), "last_day_label": day_label(last),
        "first_week": {"start": str(wk0.date()), "label": week_label(wk0)},
        "latest_week": {"start": str(week_starts[latest].date()), "label": week_label(week_starts[latest]),
                        "cargo_t": int(nat["cargo"].iloc[latest]), "calls": int(nat["portcalls"].iloc[latest]),
                        "idx_cargo": float(idx_cargo.iloc[latest]), "idx_calls": float(idx_calls.iloc[latest]),
                        "quarter": f"{week_starts[latest].year} Q{(week_starts[latest].month - 1) // 3 + 1}",
                        "quarter_gdp": lat_q["yoy"] if lat_q else None},
        "base": {"year": base_year, "value": INDEX_BASE, "cargo_t": round(base_cargo), "calls": round(base_calls)},
        "vmax_t": vmax, "scale_t": scale, "legend_t": legend_t,
        "latest_year": latest_year,
        "top": [{"name": ports.loc[i, "portname"], "cargo_t": int(yearly.loc[latest_year, order[i]])}
                for i in top],
        "gdp": {"first": gdp[0]["period"], "last": gdp[-1]["period"], "n": len(gdp),
                "min": gq[0], "max": gq[-1], "latest": gdp[-1]},
        "table": table, "months": months,
        "sources": [
            {"id": "portwatch-daily", "name": "IMF PortWatch, Daily Ports Data",
             "url": "https://portwatch.imf.org/datasets/83b1bbc7b3354c5fb1f40673bb8f852e_0/about",
             "what": "Daily port calls and estimated import and export tonnes for every Indonesian port in "
                     "PortWatch, from 2019; summed here to weeks, months and years for the opening map. "
                     "Recommended citation: “Sources: UN Global Platform; IMF PortWatch (portwatch.imf.org).”",
             "endpoint": PORTWATCH["daily"]},
            {"id": "portwatch-ports", "name": "IMF PortWatch, Ports database",
             "url": "https://portwatch.imf.org/datasets/acc668d199d1472abaaf2467133d4ca4_0/about",
             "what": "Port names and coordinates for the opening map.", "endpoint": PORTWATCH["ports"]},
            {"id": "imf-terms", "name": "IMF, Copyright and Usage (effective 11 October 2024), “The Use of IMF Data”",
             "url": "https://www.imf.org/en/about/copyright-and-terms",
             "what": "The terms PortWatch's datasets point to: data may be reused with attribution to the IMF, and a "
                     "material transformation must be stated. Here the daily rows are summed to weeks, months and "
                     f"years, and on the map each port's weekly cargo is rounded to steps of {scale} tonnes."},
            {"id": "naturalearth", "name": f"Natural Earth, 1:50m Cultural Vectors, Admin 0 – Countries ({NE_VERSION})",
             "url": "https://www.naturalearthdata.com/",
             "what": "Coastlines for the opening map. Public domain "
                     "(https://www.naturalearthdata.com/about/terms-of-use/). Made with Natural Earth.",
             "endpoint": NE_URL},
        ],
        "inputs": {"portwatch.parquet": sha256(IND / "portwatch.parquet"),
                   "portwatch_ports.parquet": sha256(IND / "portwatch_ports.parquet"),
                   NE_FILE.name: sha256(NE_FILE)},
        "made": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }

    OUT_PUBLIC.mkdir(parents=True, exist_ok=True)
    fp = OUT_PUBLIC / "frames.json"
    fp.write_text(json.dumps(frames, separators=(",", ":"), ensure_ascii=False))
    OUT_SRC.write_text(json.dumps(hero, indent=1, ensure_ascii=False) + "\n")
    tile = build_tile(idn_rings, near_feats, ports, M, n_weeks)
    TILE.write_text(tile)

    kb = lambda p: p.stat().st_size / 1024
    print(f"  {len(order)} ports, {n_weeks} weeks {week_label(wk0)} to {week_label(week_starts[latest])}; "
          f"largest port-week {vmax:,} t, step {scale} t")
    print(f"  coastlines: {len(land_idn)} Indonesian rings, {len(land_near)} neighbouring; bbox {bbox}")
    print(f"  top {N_TOP} by {latest_year} cargo: "
          + ", ".join(f"{t['name']} {t['cargo_t'] / 1e6:.2f} Mt" for t in hero["top"]))
    print(f"  no cargo in any week: {no_cargo}; no calls: {silent}")
    print(f"  wrote {fp.relative_to(REPO)} {kb(fp):.0f} KB, {OUT_SRC.relative_to(REPO)} {kb(OUT_SRC):.0f} KB, "
          f"{TILE.relative_to(REPO)} {kb(TILE):.0f} KB")


# ------------------------------------------------------------------ home-page card
def build_tile(idn_rings: list, near_feats: list, ports: pd.DataFrame, M: np.ndarray, n_weeks: int) -> str:
    """Ports pulsing with their cargo, in eight-week steps, over the dark case ground.

    Same construction as the tiles make_tiles.py draws: literal colours so the file stands alone,
    ONE @keyframes rule reading per-element custom properties (--k0 ... --kN, each port's own
    sequence), glow and core sharing one <defs> group through two <use>, and a reduced-motion
    still at the latest step. Each dot sits at the origin of its own translated group, so a CSS
    scale grows it about its centre. The loop holds on the latest step before it starts again.
    """
    W, H = TILES.W, TILES.H
    xs = [p[0] for r in idn_rings for p in r]
    ys = [p[1] for r in idn_rings for p in r]
    to_px, ppd = TILES.project((min(xs), min(ys), max(xs), max(ys)))
    tol_m = (0.45 / ppd) * 111_320.0
    land = TILES.path_d(TILES.thin(idn_rings, tol_m), to_px)

    x0, y0 = min(xs), min(ys)
    x1, y1 = max(xs), max(ys)
    box = (x0 - 3, y0 - 6, x1 + 3, y1 + 6)
    near = []
    for f in near_feats:
        rs = [c for r in rings_of(f) for c in [clip(r, *box)] if c]
        dd = TILES.path_d(TILES.thin(rs, tol_m), to_px) if rs else ""
        if dd:
            near.append(dd)

    n_blocks = n_weeks // TILE_BLOCK
    start = n_weeks - n_blocks * TILE_BLOCK           # drop the oldest weeks so the last block ends at the latest
    B = M[start:].reshape(n_blocks, TILE_BLOCK, -1).mean(axis=1)    # blocks x ports, mean weekly tonnes
    bmax = float(B.max())
    dots, still = [], []
    for j in range(B.shape[1]):
        col = B[:, j]
        peak = float(col.max())
        r = TILE_RMAX * math.sqrt(peak / bmax) if peak > 0 else 0.0
        x, y = to_px(float(ports.loc[j, "lon"]), float(ports.loc[j, "lat"]))
        if r < 0.9:
            still.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="0.7"/>')
            continue
        k = [math.sqrt(v / peak) for v in col]
        sty = "".join(f"--k{i}:{v:.2f};" for i, v in enumerate(k))
        dots.append(f'<g transform="translate({x:.1f} {y:.1f})"><circle class="p" r="{r:.2f}" style="{sty}"/></g>')
    hold = 0.94
    frames = "\n  ".join(f"{hold * i / (n_blocks - 1) * 100:.3f}% {{ transform: scale(var(--k{i})); }}"
                         for i in range(n_blocks)) + f"\n  100% {{ transform: scale(var(--k{n_blocks - 1})); }}"
    dur = round(n_blocks * 0.24, 1)
    css = f"""/* Built by cases/gdp-crosscheck/pipeline/presentation/hero.py from the case's IMF PortWatch
   frames; colours are literal (the case's dark tokens) so the file stands alone. Each dot is one
   Indonesian port; its area follows the port's own cargo, averaged over {TILE_BLOCK}-week steps from
   the oldest complete step to the latest week, then holds on the latest step and loops. Area is
   relative to the largest port-step on the card, not a scale in tonnes; the page has the tonnes. */
.p {{ fill: #E7E9EF; fill-opacity: 0.7; stroke: #E7E9EF; stroke-width: 0.6; transform: scale(var(--k{n_blocks - 1}));
      animation: pw-weeks {dur}s linear infinite; }}
.glow {{ filter: url(#pw-bloom); opacity: 1; }}
.bar {{ fill: #737B8E; transform-origin: 0 0; animation: pw-bar {dur}s linear infinite; }}
@keyframes pw-weeks {{
  {frames}
}}
@keyframes pw-bar {{
  0% {{ transform: scaleX(0); }}
  {hold * 100:.0f}% {{ transform: scaleX(1); }}
  100% {{ transform: scaleX(1); }}
}}
@media (prefers-reduced-motion: reduce) {{
  .p {{ animation: none; transform: scale(var(--k{n_blocks - 1})); }}
  .bar {{ animation: none; transform: scaleX(1); }}
}}"""
    near_paths = "".join(f'<path d="{p}"/>' for p in near)
    return f"""<svg viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
<style type="text/css">/* <![CDATA[ */
{css}
/* ]]> */</style>
<defs>
  <filter id="pw-bloom" x="-80%" y="-80%" width="260%" height="260%">
    <feGaussianBlur stdDeviation="3.6"/>
  </filter>
  <g id="pw-ports">
    {"".join(dots)}
  </g>
</defs>
<rect width="{W}" height="{H}" fill="#0D1017"/>
<g fill="#151A24">{near_paths}</g>
<path d="{land}" fill="#2A3242" stroke="#4A5468" stroke-width="0.35"/>
<g fill="#9AA1B2" fill-opacity="0.6">{"".join(still)}</g>
<g class="glow"><use href="#pw-ports"/></g>
<use href="#pw-ports"/>
<rect x="0" y="{H - 2}" width="{W}" height="2" fill="#151A24"/>
<rect class="bar" x="0" y="{H - 2}" width="{W}" height="2"/>
</svg>
"""


if __name__ == "__main__":
    main()
