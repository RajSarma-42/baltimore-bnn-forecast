# Bayesian LSTM temperature forecasts at Baltimore BSEC weather stations

A Bayesian LSTM (TensorFlow Probability) forecasts air temperature 1, 3, 6 and 12 hours ahead from the previous 24 hourly readings, with a 95% uncertainty interval. This repo holds the prediction pipeline, the error analysis, and an interactive map/heatmap page.

**Interactive page:** `docs/index.html` (enable GitHub Pages on `/docs` to host it).

## Results (40 stations with the most test sequences, Jan–Jun 2026, °C)

| Horizon | MAE | Mean 95% interval width | Coverage (target 95%) |
|---|---|---|---|
| 1 h | 0.63 | 2.80 | 90.4% |
| 3 h | 1.47 | 5.45 | 85.8% |
| 6 h | 2.44 | 8.27 | 83.1% |
| 12 h | 3.71 | 14.59 | 88.7% |

Main findings (details in `results/pattern_*.csv`):
- Skill over a "no-change" forecast rises steadily from January to June at every horizon.
- Extreme cold (below about -8 °C) is the biggest failure: predictions never go below about -7.2 °C, because the training data never got that cold.
- HAN, CLV, BMW and GKF are consistently the worst stations, mostly because their sites are more volatile; BUGS and GBWM are consistently best.
- Errors peak around sunrise (7-9 am); the model under-predicts the size of temperature changes.

## Repo layout

```
src/        prediction + analysis scripts (run from the repo root)
  bnn.py              rebuilds the architecture and loads the saved weights
  run_predictions.py  100 Monte-Carlo passes -> predictions table, 95% intervals
  analyze.py          per-station / per-month metrics, bootstrap CIs
  check.py            recomputes MAE to verify against the original notebook results
  build_an.py, an_month.py, an_station.py   seasonal / station / time-of-day patterns
model/      saved model (weights are loaded via bnn.py; keras_metadata.pb is corrupt, so the architecture is rebuilt in code)
results/    metrics and pattern CSVs, predictions_table_40.csv.gz
map/        template + builders for the interactive page (street detail from mapbaltimore + Census TIGER/Line)
docs/       index.html (built page) and screenshots
data/raw/   Stations-Locations.csv (committed); test arrays go here but are not committed
dev/        ad-hoc test and screenshot scripts from development
```

## Data

Not in git (size/privacy). Put these in `data/raw/`:
`x_testing.npz`, `y_testing.npz`, `test_sequence_metadata.pkl` (208,742 test sequences, 60 stations, sequence ends 2026-01-02 to 2026-06-30; model trained on 2023 data).
Large intermediates (`raw_predictions.npz`, the full predictions CSV) are regenerated into `data/derived/`.

## Reproduce

```bash
pip install -r requirements.txt
python src/run_predictions.py     # ~ writes data/derived/predictions_table_all60.csv
python src/check.py               # MAE sanity check
python src/analyze.py             # results/station_metrics_40.csv etc.
python src/build_an.py && python src/an_month.py && python src/an_station.py
python map/build_page.py          # rebuild docs/index.html
```

## Method summary

- Model: LSTM 64 -> LSTM 32 -> DenseVariational (8 units) -> four IndependentNormal heads (1/3/6/12 h).
- Prediction = mean of the means over 100 stochastic passes; total variance = mean(variances) + variance(means); interval = 2.5/97.5 percentiles of 10 normal draws per pass.
- Metrics: MAE, interval width, coverage; day-block bootstrap CIs; skill = 1 - MAE / persistence MAE.
