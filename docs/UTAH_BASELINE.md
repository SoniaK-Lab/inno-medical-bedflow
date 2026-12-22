# Utah room-occupancy baseline backtest

This experiment compares three simple forecasting baselines on the observed daily Utah room-occupancy metrics:

- **Persistence:** repeat the latest observed value.
- **Trailing mean (7):** repeat the mean of the latest seven observed days.
- **Lag 7:** repeat the previous seven observations as the next seven values.

## Evaluation protocol

An expanding-window rolling-origin backtest starts with 28 observed study days. At each origin it forecasts the next seven observed days, then advances the origin by seven days. This yields four origins and 28 forecasts per target. Every prediction uses only rows at or before its origin. Missing StudyDay values cause an error; they are never filled or treated as zero.

The lag-7 baseline is only a study-day lag benchmark. StudyDay is not a calendar date, so it must not be described as a verified weekday/weekly seasonal pattern.

## Targets and observed results

Metrics are in units of rooms. Lower MAE/RMSE is better.

| Target | Baseline | Forecasts | MAE | RMSE |
|---|---|---:|---:|---:|
| Mean concurrent occupied rooms | Persistence | 28 | **0.977871** | **1.193423** |
| Mean concurrent occupied rooms | Trailing mean (7) | 28 | 1.574205 | 1.817763 |
| Mean concurrent occupied rooms | Lag 7 | 28 | 1.539982 | 2.048121 |
| Peak concurrent occupied rooms | Persistence | 28 | **1.035714** | **1.401530** |
| Peak concurrent occupied rooms | Trailing mean (7) | 28 | 1.617347 | 1.899248 |
| Peak concurrent occupied rooms | Lag 7 | 28 | 1.821429 | 2.244040 |

On this small backtest, persistence is the strongest of the three baselines for both targets. This is a benchmark result, not evidence that persistence is clinically useful or that a more complex model will generalize.

## Run

```bash
PYTHONPATH=src python -m inno_medical_bedflow backtest-utah
```

Outputs are written to `data/processed/utah_adt/baseline_backtest.json` and `baseline_backtest_summary.csv`.

No bed capacity, ward mapping, utilization percentage, or clinical readiness is inferred. The source contains room occupancy only. This small retrospective benchmark is not clinical or operational validation and does not establish TRL 5.
