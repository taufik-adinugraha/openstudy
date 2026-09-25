"""Stage 1 · the station list.

Every OpenAQ v3 location in the ASEAN box that carries a PM2.5 sensor and reported inside the study
window is placed by its COORDINATES: country and first-level admin unit come from Natural Earth
polygons, never from OpenAQ's country field (it is wrong for several stations: an Air4Thai monitor
tagged "Laos" stands in Nan, Thailand, and two tagged "Malaysia" are Thai).

Kept:
  reference   OpenAQ `isMonitor` = true (government / embassy / SPARTAN / Clean Air Catalyst monitors)
  low-cost    `isMonitor` = false, but only within COLOCATE_M of a reference monitor whose record
              overlaps it in time: these are the co-located pairs a correction is learned from.

Records of one network family closer than DEDUP_M are one physical monitor published twice (the US
embassy posts appear under both "AirNow" and "StateAir <city>"), so they are merged into one station
that lists every OpenAQ location and sensor id behind it.

Outputs: data/stations.parquet, data/stations.json (same content, readable), raw pages under
data/raw/openaq/locations/.
"""

from __future__ import annotations

import argparse
import time
import zoneinfo
from datetime import datetime, timezone

import numpy as np
import pandas as pd

import config
import util
from util import log

RAW = config.RAW_DIR / "openaq" / "locations"
NE_DIR = config.RAW_DIR / "static" / "naturalearth"
OUT_PQ = config.DATA_DIR / "stations.parquet"
OUT_JSON = config.DATA_DIR / "stations.json"

ASEAN = {"TH", "VN", "LA", "KH", "MM", "MY", "SG", "ID", "PH", "BN", "TL"}
DROPPED: list[dict] = []          # stations whose coordinates contradict their network


# ── inventory ───────────────────────────────────────────────────────────────────────────────
def fetch_locations(refresh: bool) -> list[dict]:
    RAW.mkdir(parents=True, exist_ok=True)
    stamp = RAW / "_retrieved.txt"
    fresh = stamp.exists() and (time.time() - stamp.stat().st_mtime) < 86400 and not refresh
    w, s, e, n = config.ASEAN_BBOX
    out, page = [], 1
    while True:
        p = RAW / f"page_{page:03d}.json.gz"
        if fresh and p.exists():
            j = util.read_gz(p)
        else:
            j = util.openaq("/locations", bbox=f"{w},{s},{e},{n}", parameters_id=config.PM25_PARAM_ID,
                            limit=1000, page=page)
            util.write_gz(p, j)
        res = j.get("results", [])
        out.extend(res)
        log(f"  locations page {page}: {len(res)} (found={j.get('meta', {}).get('found')})")
        if len(res) < 1000:
            break
        page += 1
    for stale in RAW.glob("page_*.json.gz"):
        if int(stale.stem.split("_")[1].split(".")[0]) > page:
            stale.unlink()
    stamp.write_text(datetime.now(timezone.utc).isoformat())
    return out


# ── geography ───────────────────────────────────────────────────────────────────────────────
def admin1():
    import geopandas as gpd
    NE_DIR.mkdir(parents=True, exist_ok=True)
    z = NE_DIR / "ne_10m_admin_1_states_provinces.zip"
    if not z.exists():
        r = util.get(config.NE_ADMIN1_URL, timeout=600)
        z.write_bytes(r.content)
    g = gpd.read_file(f"zip://{z}", columns=["name", "name_en", "iso_a2", "adm0_a3", "admin"])
    g = g[g["iso_a2"].isin(ASEAN | {"CN", "IN", "BD", "TW", "HK", "AU", "PG"})].copy()
    return g.to_crs(4326)


def gb_adm0():
    """geoBoundaries gbOpen ADM0 (OSM-derived, full resolution) for the mainland countries whose land
    borders run along rivers that Natural Earth's 10 m polygons draw a few km off."""
    import geopandas as gpd
    frames = []
    for iso3, iso2 in config.GB_ADM0.items():
        dest = NE_DIR.parent / "geoboundaries" / f"{iso3}_ADM0.geojson"
        if not dest.exists():
            meta = util.get(config.GB_API.format(iso3=iso3), timeout=120).json()
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(util.get(meta["gjDownloadURL"], timeout=600).content)
        g = gpd.read_file(dest)[["geometry"]]
        g["iso_a2"] = iso2
        frames.append(g)
    return gpd.GeoDataFrame(pd.concat(frames, ignore_index=True), crs=4326)


def place(df: pd.DataFrame) -> pd.DataFrame:
    """Country and admin-1 from coordinates.

    1. Natural Earth 10 m admin-1, point in polygon (coastal points outside every polygon take the
       nearest one within 25 km).
    2. A point within BORDER_KM of a neighbouring country is re-tested on geoBoundaries ADM0, which
       follows the Mekong and the other river borders far more closely.
    3. A national network's monitor that still lands abroad is either on the border line (within
       BORDER_KM: the network's country wins, flagged "border") or carries a coordinate typo
       (farther: flagged "implausible" and dropped by the caller).
    """
    import geopandas as gpd
    adm = admin1()
    pts = gpd.GeoDataFrame(df[["location_id"]].copy(),
                           geometry=gpd.points_from_xy(df["lon"], df["lat"]), crs=4326)
    j = gpd.sjoin(pts, adm[["name", "iso_a2", "geometry"]], how="left", predicate="within")
    j = j[~j.index.duplicated()]
    miss = j["iso_a2"].isna()
    if miss.any():
        m = pts[miss.values].to_crs(3857)
        near = gpd.sjoin_nearest(m, adm[["name", "iso_a2", "geometry"]].to_crs(3857),
                                 how="left", max_distance=25_000, distance_col="d_m")
        near = near[~near.index.duplicated()]
        j.loc[near.index, "name"] = near["name"].values
        j.loc[near.index, "iso_a2"] = near["iso_a2"].values
    out = df.copy()
    out["country"] = j["iso_a2"].values
    out["admin1"] = j["name"].values
    out["coord_flag"] = None

    # 2. near a border? distance to the nearest polygon of any OTHER country
    by_country = adm.dissolve("iso_a2").to_crs(3857)
    p3857 = pts.to_crs(3857)
    near_border = np.zeros(len(out), dtype=bool)
    for k, (geom, c) in enumerate(zip(p3857.geometry, out["country"])):
        others = by_country[by_country.index != c]
        # 3857 stretches distance by 1/cos(lat); scale it back so the threshold is in ground km
        d = others.distance(geom).min() * np.cos(np.radians(out["lat"].iloc[k])) / 1000
        near_border[k] = d <= config.BORDER_KM
    if near_border.any():
        gb = gb_adm0()
        sub = pts[near_border]
        jj = gpd.sjoin(sub, gb, how="left", predicate="within")
        jj = jj[~jj.index.duplicated()]
        for idx, iso in jj["iso_a2"].items():
            k = out.index.get_loc(idx)
            if isinstance(iso, str) and iso != out["country"].iloc[k]:
                log(f"  border re-test: {out['location_id'].iloc[k]} {str(out['name'].iloc[k])[:34]!r} "
                    f"Natural Earth={out['country'].iloc[k]} -> geoBoundaries={iso}")
                out.iloc[k, out.columns.get_loc("country")] = iso
                out.iloc[k, out.columns.get_loc("coord_flag")] = "border"

    # 3. national networks
    for k in range(len(out)):
        want = config.NATIONAL_NETWORKS.get(out["network"].iloc[k])
        if not want or out["country"].iloc[k] == want:
            continue
        geom = p3857.geometry.iloc[k]
        d = by_country.loc[want].geometry.distance(geom) * np.cos(np.radians(out["lat"].iloc[k])) / 1000
        flag = "border" if d <= config.BORDER_KM else "implausible"
        log(f"  {out['network'].iloc[k]} monitor {out['location_id'].iloc[k]} "
            f"{str(out['name'].iloc[k])[:34]!r} (OpenAQ locality {out['locality'].iloc[k]!r}) lies in "
            f"{out['country'].iloc[k]}, {d:.0f} km from {want}: {flag}")
        out.iloc[k, out.columns.get_loc("coord_flag")] = flag
        if flag == "border":
            out.iloc[k, out.columns.get_loc("country")] = want

    # admin-1 must belong to the (possibly corrected) country: nearest unit of that country
    for k in np.where(out["coord_flag"].eq("border").to_numpy())[0]:
        c = out["country"].iloc[k]
        units = adm[adm["iso_a2"] == c].to_crs(3857)
        dd = units.distance(p3857.geometry.iloc[k])
        out.iloc[k, out.columns.get_loc("admin1")] = units.loc[dd.idxmin(), "name"]
    return out


def assign_city(row) -> str | None:
    if row["country"] == "TH" and row["admin1"] in config.BANGKOK_BMR:
        return "Bangkok"
    for name, (cc, la, lo, rk) in config.METROS.items():
        if row["country"] == cc and util.haversine_km(row["lat"], row["lon"], la, lo) <= rk:
            return name
    return row["admin1"]


# ── build ───────────────────────────────────────────────────────────────────────────────────
def utc_offset_h(tz: str | None, lon: float) -> float:
    try:
        z = zoneinfo.ZoneInfo(tz)
        return datetime(2022, 1, 15, tzinfo=z).utcoffset().total_seconds() / 3600
    except Exception:                                             # noqa: BLE001
        return round(lon / 15 * 2) / 2


def flatten(locs: list[dict]) -> pd.DataFrame:
    rows = []
    for L in locs:
        sens = L.get("sensors") or []
        pm = [s["id"] for s in sens if s["parameter"]["id"] == config.PM25_PARAM_ID]
        no2 = [(s["id"], s["parameter"]["units"]) for s in sens if s["parameter"]["id"] == config.NO2_PARAM_ID]
        if not pm or L.get("isMobile"):
            continue
        prov = (L.get("provider") or {}).get("name") or "unknown"
        rows.append({
            "location_id": L["id"],
            "name": L.get("name"),
            "locality": L.get("locality"),
            "provider": prov,
            "owner": (L.get("owner") or {}).get("name"),
            "network": config.NETWORK_FAMILY.get(prov, prov),
            "is_monitor": bool(L.get("isMonitor")),
            "instruments": "; ".join(i.get("name", "") for i in L.get("instruments") or []),
            "lat": float(L["coordinates"]["latitude"]),
            "lon": float(L["coordinates"]["longitude"]),
            "timezone": L.get("timezone"),
            "country_openaq": (L.get("country") or {}).get("code"),
            "pm25_sensors": pm,
            "no2_sensors": [s for s, _ in no2],
            "no2_units": sorted({u for _, u in no2}),
            "first_utc": (L.get("datetimeFirst") or {}).get("utc"),
            "last_utc": (L.get("datetimeLast") or {}).get("utc"),
        })
    df = pd.DataFrame(rows)
    df["first_utc"] = pd.to_datetime(df["first_utc"], utc=True, format="ISO8601")
    df["last_utc"] = pd.to_datetime(df["last_utc"], utc=True, format="ISO8601")
    return df


def dedup(ref: pd.DataFrame) -> pd.DataFrame:
    """One station per physical monitor: same network family and closer than DEDUP_M."""
    ref = ref.sort_values("last_utc", ascending=False).reset_index(drop=True)
    group = np.full(len(ref), -1)
    for i in range(len(ref)):
        if group[i] >= 0:
            continue
        group[i] = i
        same = (ref["network"] == ref.at[i, "network"]).to_numpy()
        d = util.haversine_km(ref.at[i, "lat"], ref.at[i, "lon"], ref["lat"], ref["lon"]) * 1000
        for k in np.where(same & (d < config.DEDUP_M) & (group < 0))[0]:
            group[k] = i
    ref["group"] = group
    out = []
    for g, part in ref.groupby("group", sort=False):
        head = part.iloc[0].to_dict()                       # the record that reported most recently
        head["member_locations"] = [int(x) for x in part["location_id"]]
        head["member_names"] = [str(x) for x in part["name"]]
        head["pm25_sensors"] = [int(s) for ss in part["pm25_sensors"] for s in ss]
        head["no2_sensors"] = [int(s) for ss in part["no2_sensors"] for s in ss]
        head["no2_units"] = sorted({u for us in part["no2_units"] for u in us})
        head["first_utc"] = part["first_utc"].min()
        head["last_utc"] = part["last_utc"].max()
        out.append(head)
    return pd.DataFrame(out).drop(columns=["group"])


def build(refresh: bool) -> pd.DataFrame:
    locs = fetch_locations(refresh)
    log(f"{len(locs)} PM2.5 locations in the ASEAN box")
    df = flatten(locs)
    start = pd.Timestamp(config.START, tz="UTC")
    end = pd.Timestamp(config.END, tz="UTC") + pd.Timedelta(days=1)
    df = df[df["last_utc"].notna() & (df["last_utc"] >= start) & (df["first_utc"] < end)]
    df = place(df)
    outside = df[~df["country"].isin(ASEAN)]
    df = df[df["country"].isin(ASEAN)].copy()
    log(f"{len(df)} fixed PM2.5 locations in ASEAN reporting inside {config.START}..{config.END} "
        f"({len(outside)} in the box but outside ASEAN dropped)")
    relabel = df[df["country_openaq"] != df["country"]]
    for r in relabel.itertuples():
        log(f"  country from coordinates: {r.location_id} {str(r.name)[:34]!r} OpenAQ={r.country_openaq} -> {r.country} ({r.admin1})")
    bad = df[df["coord_flag"].eq("implausible")]
    DROPPED.clear()
    DROPPED.extend(bad[["location_id", "name", "network", "lat", "lon", "locality", "first_utc", "last_utc"]]
                   .to_dict(orient="records"))
    df = df[~df["coord_flag"].eq("implausible")].copy()

    ref = dedup(df[df["is_monitor"]].copy())
    ref["grade"] = "reference"
    lcs = df[~df["is_monitor"]].copy()
    # a low-cost sensor is kept only beside a reference monitor it overlaps in time
    keep, partner, dist = [], [], []
    for r in lcs.itertuples():
        d = util.haversine_km(r.lat, r.lon, ref["lat"], ref["lon"]) * 1000
        ov = (ref["first_utc"] <= r.last_utc) & (ref["last_utc"] >= r.first_utc)
        d = np.where(ov, d, np.inf)
        k = int(np.argmin(d)) if len(d) else -1
        if k >= 0 and d[k] <= config.COLOCATE_M:
            keep.append(True)
            partner.append(f"L{int(ref.iloc[k]['location_id'])}")
            dist.append(float(d[k]))
        else:
            keep.append(False)
            partner.append(None)
            dist.append(np.nan)
    lcs["partner_station"] = partner
    lcs["partner_m"] = dist
    lcs = lcs[np.array(keep, dtype=bool)].copy()
    lcs["grade"] = "low-cost"
    lcs["member_locations"] = lcs["location_id"].map(lambda x: [int(x)])
    lcs["member_names"] = lcs["name"].map(lambda x: [str(x)])
    log(f"{len(ref)} reference stations (after merging duplicate records), "
        f"{len(lcs)} low-cost sensors within {config.COLOCATE_M} m of one")

    st = pd.concat([ref, lcs], ignore_index=True)
    st["station_id"] = "L" + st["location_id"].astype(int).astype(str)
    if "partner_station" not in st:
        st["partner_station"] = None
    st["utc_offset_h"] = [utc_offset_h(tz, lo) for tz, lo in zip(st["timezone"], st["lon"])]
    st["city"] = st.apply(assign_city, axis=1)
    st["in_train_country"] = st["country"] == config.TRAIN_COUNTRY
    i, j = util.gcf_cell(st["lat"], st["lon"])
    st["gcf_i"], st["gcf_j"] = i, j
    st["gcf_cell"] = [f"{a}_{b}" for a, b in zip(i, j)]
    cols = ["station_id", "location_id", "name", "grade", "network", "provider", "owner", "instruments",
            "lat", "lon", "country", "country_openaq", "admin1", "city", "in_train_country", "timezone",
            "utc_offset_h", "pm25_sensors", "no2_sensors", "no2_units", "member_locations", "member_names",
            "partner_station", "partner_m", "first_utc", "last_utc", "gcf_i", "gcf_j", "gcf_cell", "locality",
            "coord_flag"]
    st = st[cols].sort_values(["country", "city", "grade", "station_id"]).reset_index(drop=True)
    return st


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true", help="refetch the OpenAQ inventory even if < 1 day old")
    a = ap.parse_args()
    st = build(a.refresh)
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    st.to_parquet(OUT_PQ, index=False)
    util.write_json(OUT_JSON, {"retrieved_utc": datetime.now(timezone.utc).isoformat(),
                               "rules": {"colocate_m": config.COLOCATE_M, "dedup_m": config.DEDUP_M,
                                         "border_km": config.BORDER_KM},
                               "dropped_implausible_coordinates": DROPPED,
                               "stations": st.to_dict(orient="records")})
    t = st.groupby(["country", "city", "grade"]).size().rename("n").reset_index()
    for r in t.itertuples():
        log(f"  {r.country} {r.city:<24} {r.grade:<9} {r.n}")
    log(f"wrote {OUT_PQ.name}: {len(st)} stations")


if __name__ == "__main__":
    main()
