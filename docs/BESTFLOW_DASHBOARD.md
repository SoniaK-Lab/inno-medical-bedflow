# BestFlow operations dashboard

## Local run

From the repository root:

```powershell
$env:PYTHONPATH = "src"
python -c "from wsgiref.simple_server import make_server; from bestflow.api import create_app; make_server('127.0.0.1', 8000, create_app()).serve_forever()"
```

Open http://127.0.0.1:8000/dashboard.

## Dashboard sections

- **Executive overview:** cross-module headline indicators.
- **Emergency operations:** visit volume, open visits at cutoff, assessment wait, completed stay, assessed/completed counts and arrivals by hour.
- **Patient flow:** admissions, transfers, discharges, distinct pseudonymous references, event intervals, hourly activity and type/location breakdown.
- **Workforce coverage:** overall time-weighted coverage, required/assigned staff-hours, understaffed shift/role-interval counts and role-level coverage.
- **Predictive operations:** 24-hour patient movement and aggregate workforce demand forecasts, selected baseline and rolling-origin MAE. Hover over a forecast bar to inspect its aggregate empirical error band.
- **Data quality and provenance:** endpoint, result type, quality status, data-as-of timestamp and module limitations.

## Synthetic demo workflow

Select **Load demo data**. The browser generates synthetic, timestamped records and submits them to all five same-origin endpoints:

- `POST /api/v1/emergency/summary`
- `POST /api/v1/patient-flow/summary`
- `POST /api/v1/workforce/coverage`
- `POST /api/v1/patient-flow/forecast`
- `POST /api/v1/workforce/forecast`

Forecast examples contain 336 consecutive hourly observations (14 days) per event type/role and request a 24-hour horizon. This allows the weekly seasonal baseline to be evaluated alongside the daily seasonal-naive and moving-average baselines. All sample records and resulting values are illustrative; they are not actual hospital data. **Refresh** regenerates and recalculates the demo dataset.

## Safety and interpretation

The page is a local development interface, not an authenticated hospital dashboard. Do not enter direct identifiers, clinical notes, or patient-level sensitive information. The API does not provide authentication, authorization, audit logging, or live HIS/EHR connectivity. Do not expose it on a shared network.

Patient movement counts do not represent current census, staffed beds, bed capacity or occupancy. Workforce coverage is based only on supplied aggregate shift assignments; it does not detect individual double-booking, validate competencies, fatigue, labor rules or safe staffing ratios. Forecasts are prototype estimates. Their nominal 90% empirical bands use pooled one-step rolling-origin errors and are not calibrated multi-step prediction intervals or guarantees of coverage. None of the modules provides clinical decisions, triage, patient prioritization, automated rostering or safe-staffing recommendations.
