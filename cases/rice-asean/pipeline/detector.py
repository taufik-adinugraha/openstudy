"""The radar planting detector, exactly as registered (config.RADAR_DETECTOR, commit d07f77c).

  per paddy pixel and per relative orbit, the VH gamma0 series in dB (int16 dB x 100 / 100);
  smoothed by a centred running median of 3 acquisitions; a planting event is a trough of the
  smoothed series with prominence >= 4.0 dB (scipy.signal.find_peaks on -VH, prominence=4.0);
  two troughs closer than 60 days keep the deeper; the event's date is the trough's acquisition
  date (flooding and transplanting). Each event stands for one 20 m pixel (0.04 ha).

What the registration leaves open, fixed here before any detection was run (2026-09-25, UTC):
  * a pixel's series is its VALID acquisitions on that orbit, in date order (-32768 = no data is
    dropped, not filled); the running median is taken over that series;
  * the running median's two end points keep their own value (a centred window of 3 has no
    neighbour there; find_peaks never marks an end point, so this only feeds the prominence);
  * prominence is scipy's, over the whole series (wlen=None);
  * "closer than 60 days": two troughs strictly less than 60 days apart. The deeper (lower smoothed
    VH) is kept first, then the next deepest that is at least 60 days from every kept trough, as
    find_peaks' own `distance` works but in days (acquisitions are irregular); equal depth keeps
    the earlier;
  * a pixel with fewer than 3 valid acquisitions has no events.
Nothing here was tuned; there is no parameter that is not config.RADAR_DETECTOR's.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.signal import find_peaks

from config import DATA, RADAR_DETECTOR as RD

NODATA = -32768
CHUNK = 20_000                  # pixels per block: the VM has little memory to spare


def load(pilot: str) -> dict:
    """The pilot's stored radar: VH as int16 dB x 100 [acquisition, pixel] and the acquisition table.
    VV is read only where it is needed (load_vv), to keep memory down."""
    z = np.load(DATA / "radar" / f"{pilot}.npz")
    acq = pd.DataFrame({"date": pd.to_datetime(z["dates"]), "orbit": z["orbit"].astype(int),
                        "orbit_state": z["orbit_state"].astype(str), "platform": z["platform"].astype(str)})
    return {"vh": z["vh_db100"], "acq": acq, "rows": z["rows"], "cols": z["cols"], "pilot": pilot}


def load_vv(pilot: str) -> np.ndarray:
    return np.load(DATA / "radar" / f"{pilot}.npz")["vv_db100"]


def running_median3(x: np.ndarray) -> np.ndarray:
    """Centred running median of 3 along axis 0; the end points keep their own value.
    median(a, b, c) = max(min(a, b), min(max(a, b), c)), exact, without stacking copies."""
    m = x.astype("float64").copy()
    if len(x) >= 3:
        a, b, c = x[:-2], x[1:-1], x[2:]
        m[1:-1] = np.maximum(np.minimum(a, b), np.minimum(np.maximum(a, b), c))
    return m


def keep_separated(idx: np.ndarray, depth: np.ndarray, days: np.ndarray, min_days: float) -> np.ndarray:
    """Deepest first; drop any trough strictly closer than min_days to one already kept."""
    order = sorted(range(len(idx)), key=lambda k: (depth[k], idx[k]))      # lower VH = deeper; ties: earlier
    kept: list[int] = []
    for k in order:
        if all(abs(days[k] - days[j]) >= min_days for j in kept):
            kept.append(k)
    return np.sort(idx[kept])


def events_for(vh: np.ndarray, dates: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    """Detector events over one orbit's stack vh [acquisition, pixel] (int16 dB x 100).

    Returns (pixel index, event date as datetime64[D]) for every event, pixel by pixel."""
    day = (dates.values.astype("datetime64[D]") - np.datetime64("1970-01-01", "D")).astype("int64")
    valid = vh != NODATA
    out_px, out_day = [], []
    full = valid.all(axis=0)
    # pixels with every acquisition valid: the median is vectorised in blocks, the peaks are per pixel
    cols_full = np.flatnonzero(full)
    for c0 in range(0, len(cols_full), CHUNK):
        cols = cols_full[c0:c0 + CHUNK]
        M = running_median3(vh[:, cols].astype("float64") / 100.0)
        for j in range(M.shape[1]):
            _emit(M[:, j], day, cols[j], out_px, out_day)
        del M
    for p in np.flatnonzero(~full):
        ok = valid[:, p]
        if ok.sum() < 3:
            continue
        m = running_median3(vh[ok, p].astype("float64") / 100.0)
        _emit(m, day[ok], p, out_px, out_day)
    px = np.array(out_px, dtype="int64")
    ev = np.array(out_day, dtype="int64").astype("datetime64[D]")
    return px, ev


def _emit(m: np.ndarray, day: np.ndarray, p: int, out_px: list, out_day: list) -> None:
    pk, _ = find_peaks(-m, prominence=RD["prominence_db"])
    if not len(pk):
        return
    if len(pk) > 1:
        pk = keep_separated(pk, m[pk], day[pk], RD["min_separation_days"])
    out_px.extend([p] * len(pk))
    out_day.extend(day[pk].tolist())


def orbit_stack(r: dict, state: str, orbit: int, mask: np.ndarray | None = None):
    """VH stack and dates of one relative orbit (optionally a subset of acquisitions)."""
    sel = (r["acq"]["orbit_state"] == state) & (r["acq"]["orbit"] == orbit)
    if mask is not None:
        sel &= mask
    idx = np.flatnonzero(sel.to_numpy())
    return r["vh"][idx], pd.DatetimeIndex(r["acq"]["date"].iloc[idx])


def monthly_ha(ev: np.ndarray, lag_days: int = 0) -> pd.Series:
    """Detector events summed to calendar months, each event 0.04 ha; dates moved by lag_days."""
    if not len(ev):
        return pd.Series(dtype=float)
    d = pd.to_datetime(ev) + pd.Timedelta(days=lag_days)
    s = pd.Series(RD["pixel_ha"], index=d).groupby(d.to_period("M")).sum()
    return s
