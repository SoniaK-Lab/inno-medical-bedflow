# BestFlow API foundation — v0.1

## Status and deployment boundary

A dependency-free WSGI adapter is available at `bestflow.api:create_app`. It is an API foundation for local development and controlled integration testing, not a production-secured hospital endpoint. No database, authentication provider, authorization policy, audit store, TLS termination, or live HIS/EHR connection is included. Do not expose it to a public or hospital network until those controls are designed, implemented, and reviewed.

## Run locally

From the repository root:

```powershell
$env:PYTHONPATH = "src"
python -c "from wsgiref.simple_server import make_server; from bestflow.api import create_app; make_server('127.0.0.1', 8000, create_app()).serve_forever()"
```

Bind to loopback for local development. The example server is not a production server.

## Endpoints

| GET | `/dashboard` | Same-origin emergency operations dashboard |

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Liveness response |
| GET | `/api/v1/modules` | Lists implemented, research-only, and planned capabilities with status metadata |
| POST | `/api/v1/emergency/summary` | Computes a descriptive summary from a supplied event batch |

### Module catalogue response

`GET /api/v1/modules` preserves the legacy `modules` array of runtime module identifiers and adds a versioned product catalogue:

- `catalog_version`: catalogue schema version.
- `modules`: backward-compatible list of the original runtime module identifiers.
- `capabilities`: detailed records with `id`, `name`, `domain`, `status`, summary, capabilities, endpoints, data sources and limitations.
- `status_definitions`: meaning of each lifecycle status.
- `summary`: counts grouped by status.

The current status values are:

| Status | Meaning |
|---|---|
| `prototype` | A limited runnable prototype exists; local validation is still required. |
| `research_only` | An offline/research path exists and is not an operational hospital service. |
| `planned` | Defined in product architecture or roadmap; no complete runtime module exists. |

Catalogue presence does not imply that an endpoint is available, a research artifact has been installed, or a feature is production-ready. Research endpoints may return HTTP 503 when their local artifacts are absent. The catalogue is descriptive metadata; it does not replace authorization or endpoint-level access controls.

The summary endpoint accepts a JSON object containing exactly `as_of` and `visits`. Timestamps must be ISO-8601 and include a UTC offset. Each visit requires a pseudonymous `visit_id` and `arrived_at`; assessment and departure timestamps are optional. Request bodies are limited to 1 MB. The response follows the shared `ModuleResult` envelope and does not echo visit identifiers.

Example request (synthetic data only):

```json
{
  "as_of": "2026-12-22T12:00:00+00:00",
  "visits": [
    {"visit_id": "synthetic-001", "arrived_at": "2026-12-22T10:00:00+00:00", "assessment_started_at": "2026-12-22T10:25:00+00:00"},
    {"visit_id": "synthetic-002", "arrived_at": "2026-12-22T11:10:00+00:00"}
  ]
}
```

## Safety and limitations

- This endpoint computes observed operational descriptors only. It does not triage, prioritize, diagnose, recommend treatment, or dispatch resources.
- The caller is responsible for sending only authorized, minimized data. Prefer synthetic or pseudonymized identifiers; do not send direct identifiers or clinical notes.
- No authentication or role-based authorization is implemented. A reverse proxy alone is not a substitute for application-level access controls and auditability.
- Errors are returned without stack traces; request validation messages may identify the invalid field but must not contain patient data.
- A successful response is not evidence of clinical validity, operational readiness, or hospital integration.

## Tests

```powershell
$env:PYTHONPATH = "src"
python -m unittest tests.test_bestflow_api -v
```

The tests use synthetic fixtures and the standard-library WSGI test harness.

See [dashboard usage and safety limits](BESTFLOW_DASHBOARD.md) for the browser interface.
