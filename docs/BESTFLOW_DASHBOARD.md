# BestFlow emergency dashboard

## Local run

From the repository root, run:

```powershell
$env:PYTHONPATH = "src"
python -c "from wsgiref.simple_server import make_server; from bestflow.api import create_app; make_server('127.0.0.1', 8000, create_app()).serve_forever()"
```

Open http://127.0.0.1:8000/dashboard. The dashboard is served by the same WSGI application and calls the versioned emergency summary endpoint on the same origin. It has no third-party JavaScript dependencies.

## Included interaction

- Load a clearly labelled synthetic example using timestamps relative to the current time.
- Edit or paste a minimized JSON event batch.
- Submit the batch to the descriptive emergency analytics endpoint.
- View visit volume, open visits at the observation cutoff, mean wait to assessment, mean completed length of stay, assessed/completed counts, and hourly arrival counts.
- Inspect result provenance and limitations.

## Safety boundary

The page is a local development interface, not an authenticated hospital dashboard. Do not enter direct identifiers, clinical notes, or patient-level sensitive information. The API does not provide authentication, authorization, audit logging, or live HIS/EHR connectivity. Do not expose it on a shared network. All sample records are synthetic; no hospital performance or patient outcome is represented.
