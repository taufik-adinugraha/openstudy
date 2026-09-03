"""Render two per-regency columns the case's JSON exports omit, so the pure-stdlib
plain_extract.py can read them without pandas: the shrunk Ramadan coefficient
(index_monthly.parquet) and the gas-flare share of light (flares_regency.parquet).
Run on the box that has the case venv:
    ./.venv/bin/python pipeline/plain_sidecar.py
"""
import pandas as pd, json, pathlib
B = pathlib.Path('/home/ubuntu/demo-lab/cases/nightlights-pulse/data')
i = pd.read_parquet(B/'index_monthly.parquet')
r = i[i['level'] == 'regency'].drop_duplicates('region_id').set_index('region_id')
f = pd.read_parquet(B/'flares_regency.parquet')
latest = max(y for y in f['year'].unique() if len(y) == 4)
fl = f[f['year'] == latest].drop_duplicates('region_id').set_index('region_id')
out = {}
for rid in r.index:
    out[rid] = {
        'ram': None if not pd.notna(r.at[rid, 'ramadan_beta']) else round(float(r.at[rid, 'ramadan_beta']), 4),
        'npk': round(float(r.at[rid, 'n_px_peak']), 1),
        'flare': round(float(fl.at[rid, 'share']), 4) if rid in fl.index else 0.0,
        'sites': int(fl.at[rid, 'n_sites']) if rid in fl.index else 0,
    }
doc = {'flare_year': latest, 'source': 'index_monthly.parquet (ramadan_beta, n_px_peak) + flares_regency.parquet (share, n_sites)', 'regions': out}
p = B/'plain_sidecar.json'
p.write_text(json.dumps(doc, separators=(',', ':')) + '\n')
nz = sum(1 for v in out.values() if v['flare'] > 0)
print(f"[sidecar] {len(out)} regions, flare year {latest}, {nz} with any flare light, {p.stat().st_size/1024:.0f} KB")
