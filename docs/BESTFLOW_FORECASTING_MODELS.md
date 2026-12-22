# BestFlow Forecasting Models

## Shared hourly forecasting engine
The dependency-free forecasting engine compares two transparent baselines:
- `seasonal_naive_24`: repeats the value from the same hour on the previous day.
- `moving_average_24`: uses the trailing 24-hour mean.

At least 48 consecutive hourly observations are required. The final chronological block (6–24 observations) is held out for model selection. MAE is calculated for both candidates; the lower-error model is selected, with a deterministic tie-break. Forecasts are recursive point estimates for 1–168 hours. Values are constrained to non-negative numbers. No random split, future leakage, external library, or trained opaque model is used.

## Patient Flow forecast
`POST /api/v1/patient-flow/forecast`

Body contains `as_of`, `horizon_hours`, and `history`. Each history row contains `timestamp` (ISO-8601 with offset), `event_type` (admission, transfer, discharge), and non-negative `count`. Each event type must have a complete consecutive hourly series and all types must cover the same window. Output is a predicted `ModuleResult` with per-type forecasts, total event volume by hour, selected model and holdout MAE.

## Workforce demand forecast
`POST /api/v1/workforce/forecast`

Body contains `as_of`, `horizon_hours`, and `history`. Each row contains `timestamp`, `role`, and non-negative `required_headcount`. Every role must cover the same consecutive hourly window. Output is a predicted `ModuleResult` with role-level and aggregate required-headcount forecasts.

## Validation and limitations
The API rejects missing/gapped hours, naive/future timestamps, invalid event types, short histories and unsupported horizons. Results are point forecasts without calibrated prediction intervals. A single holdout is not proof of generalization; compare against live baselines, monitor drift and evaluate across multiple rolling origins before operational reliance. Patient Flow forecasts operational event volumes only. Workforce forecasts aggregate demand only: they do not assign people, optimize rosters, or establish safe staffing. These models are prototypes and require local data validation, governance and human review.
