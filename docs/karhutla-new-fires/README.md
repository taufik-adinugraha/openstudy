# New versus continuing fires in the fire-haze forecast

Source of the new-fire figures in the ASTIF karhutla proposal (results section, 4 October 2026).

- `split.py` splits the first version's held-out one-day forecasts into three kinds of next-day fire, by what was detected in the week before:
  - continuing: fire in the same 0.25° square;
  - spreading in: fire only in one of its 8 neighbours;
  - isolated new: no fire in the square or its neighbours.
- Inputs: `cases/fire-haze/data/risk_oof.parquet` (the 400,000-row held-out sample for 2016–2018), `risk_anchors.parquet` (2015 and 2019) and the yearly panels for `fire_7d` and `nbr_fire_7d`. The `persist_hit` flag agreed with `fire_7d > 0` on every row.
- Run on the research VM on 4 October 2026 with `uv run --no-project --with pandas --with pyarrow --with scikit-learn python split.py`.
- `split_results.json` holds the output.
