"""Kemendesa's Indeks Desa 2025: each desa's score for street lighting (item 159) and electricity service
(item 166), for check R-5 and the village view.

The open API (`/api/v1/rekomendasi/rumusan-pokok`, no key) serves one row per desa and item, 1,000 rows a
page; every page is kept as served in data/raw/kemendesa/. Desa carry Kemendagri codes (10 digits); their
first four digits are the Kemendagri regency, which BPS's code bridge (regions.kemendagri_codes, Kemendagri
2025 codes) turns into a BPS regency code (definition D11). Kelurahan are not in Indeks Desa.

    uv run python pipeline/ingest_village.py [indeks_desa]

Output, data/village/indeks_desa_2025.parquet: kode_desa (Kemendagri, str), regency_code (BPS), item_id, score
(1-5; empty where the API gives none), text (the answer as served).
"""

from __future__ import annotations

import json
import sys

import pandas as pd

import config
import regions
import util

API = config.INDEKS_DESA["api"]
YEAR = config.INDEKS_DESA["year"]
ITEMS = config.INDEKS_DESA["items"]          # {'street_lighting': 159, 'electricity_service': 166}
PER_PAGE = 1000


def _item_rows(item: int, max_pages: int | None) -> tuple[list[dict], dict]:
    rows, page, meta = [], 1, {}
    while True:
        dest = config.RAW / "kemendesa" / f"indeks_desa_{YEAR}" / f"item_{item}" / f"page_{page:03d}.json"
        j = util.get_json(API, dest,
                          params={"tahun": YEAR, "id_pertanyaan": item, "per_page": PER_PAGE, "page": page})
        if "data" not in j or "last_page" not in j:
            raise SystemExit(f"Indeks Desa item {item} page {page}: unexpected answer {str(j)[:200]}")
        rows += j["data"]
        meta = {"total": j["total"], "last_page": j["last_page"], "pages_read": page}
        if page >= j["last_page"] or (max_pages and page >= max_pages):
            return rows, meta
        page += 1


def load_indeks_desa(max_pages: int | None = None) -> None:
    """Every page of items 159 and 166 (max_pages limits it, for a test; the record then says 'partial')."""
    bridge = regions.kemendagri_codes()
    frames, rec = [], {"api": API, "year": YEAR, "bridge_period": regions.VILLAGE_PERIOD, "items": {}}
    for name, item in ITEMS.items():
        raw, meta = _item_rows(item, max_pages)
        complete = meta["pages_read"] >= meta["last_page"]
        bad = [r for r in raw if r.get("id_pertanyaan") != item or r.get("tahun") != YEAR]
        if bad:
            raise SystemExit(f"Indeks Desa item {item}: {len(bad)} rows of another item or year, e.g. {bad[0]}")
        df = pd.DataFrame({"kode_desa": [str(r["kodedesa"]).zfill(10) for r in raw],
                           "record_id": [r.get("idrumusan") for r in raw],
                           "item_id": item,
                           "score": pd.to_numeric([r.get("skor") for r in raw], errors="coerce"),
                           "text": [(r.get("hasil") or "").strip() for r in raw]})
        if complete and len(df) != meta["total"]:
            raise SystemExit(f"Indeks Desa item {item}: {len(df):,} rows read, the API reports {meta['total']:,}")
        # The source holds two records for a few desa (75 for item 159 on 9 October 2026): the later record (higher
        # record id) is kept and every pair is listed, with whether its scores differ (amendment A6)
        dup = df[df["kode_desa"].duplicated(keep=False)].sort_values(["kode_desa", "record_id"])
        pairs = [{"kode_desa": k, "scores": g["score"].tolist(), "differ": g["score"].nunique(dropna=False) > 1}
                 for k, g in dup.groupby("kode_desa")]
        if len(pairs) > 0.01 * len(df):
            raise SystemExit(f"Indeks Desa item {item}: {len(pairs)} desa appear more than once; too many to settle")
        df = df.sort_values("record_id").drop_duplicates("kode_desa", keep="last").drop(columns="record_id")
        if not df["kode_desa"].str.fullmatch(r"\d{10}").all():
            raise SystemExit(f"Indeks Desa item {item}: codes that are not 10 digits")
        # a score outside the 1-5 scale (seen: 111 with 'Tidak Teridentifikasi') is not a score: kept as missing,
        # listed; many would mean the scale changed
        odd = df["score"].notna() & ~df["score"].between(1, 5)
        odd_values = df.loc[odd, ["kode_desa", "score", "text"]].values.tolist()
        if odd.mean() > 0.01:
            raise SystemExit(f"Indeks Desa item {item}: {int(odd.sum())} scores outside 1-5, e.g. {odd_values[:3]}")
        df.loc[odd, "score"] = float("nan")
        kab = df["kode_desa"].str[:2] + "." + df["kode_desa"].str[2:4]
        df.insert(1, "regency_code", kab.map(bridge))
        unmatched = kab[df["regency_code"].isna()].value_counts().to_dict()
        answers = (df.groupby(["score", "text"], dropna=False).size().sort_values(ascending=False)
                   .reset_index().head(12).values.tolist())
        rec["items"][name] = {
            "item_id": item, "complete": complete, **meta, "desa": int(len(df)),
            "desa_with_two_records": pairs, "pairs_whose_scores_differ": sum(p["differ"] for p in pairs),
            "desa_matched": int(df["regency_code"].notna().sum()),
            "regencies_matched": int(df["regency_code"].nunique()),
            "kemendagri_regencies_unmatched": unmatched,
            "without_score": int(df["score"].isna().sum()),
            "scores_outside_1_5_set_missing": odd_values,
            "scores": {str(k): int(v) for k, v in df["score"].value_counts(dropna=False).sort_index().items()},
            "commonest_score_and_answer": [[None if pd.isna(s) else s, t, int(n)] for s, t, n in answers]}
        frames.append(df)
        part = "" if complete else f" (partial: {meta['pages_read']} of {meta['last_page']} pages)"
        print(f"  [indeks_desa] item {item} ({name}): {len(df):,} desa{part}; "
              f"matched to a BPS regency {rec['items'][name]['desa_matched']:,} desa in "
              f"{rec['items'][name]['regencies_matched']} regencies; unmatched Kemendagri regencies {unmatched}; "
              f"scores {rec['items'][name]['scores']}")
    o = config.DATA / "village"
    o.mkdir(parents=True, exist_ok=True)
    pd.concat(frames, ignore_index=True)[["kode_desa", "regency_code", "item_id", "score", "text"]].to_parquet(
        o / f"indeks_desa_{YEAR}.parquet", index=False)
    (o / f"indeks_desa_{YEAR}_checks.json").write_text(json.dumps(rec, indent=1, default=str))


STEPS = {"indeks_desa": load_indeks_desa}

if __name__ == "__main__":
    for step in (sys.argv[1:] or list(STEPS)):
        STEPS[step]()
