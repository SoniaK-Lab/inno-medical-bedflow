"""Small WSGI API for BestFlow's versioned module contracts.

This adapter deliberately uses only the Python standard library. Put an
identity-aware reverse proxy in front of it before any shared deployment.
"""
import json
from pathlib import Path
from datetime import datetime
from typing import Any, Callable

from bestflow.modules.emergency.analytics import EmergencyVisit, analyze_emergency_flow

_MAX_BODY_BYTES = 1_000_000


def _json_response(start_response: Callable[..., Any], status: str, payload: dict[str, Any]):
    body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    start_response(status, [("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))), ("Cache-Control", "no-store"),
        ("X-Content-Type-Options", "nosniff")])
    return [body]


def _parse_timestamp(value: Any, field: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty ISO-8601 timestamp")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"{field} must be a valid ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError(f"{field} must include a UTC offset")
    return parsed


def _emergency_summary(document: Any) -> dict[str, Any]:
    if not isinstance(document, dict) or set(document) != {"as_of", "visits"}:
        raise ValueError("Request must be an object containing only as_of and visits")
    raw_visits = document["visits"]
    if not isinstance(raw_visits, list):
        raise ValueError("visits must be a JSON array")
    visits = []
    allowed = {"visit_id", "arrived_at", "assessment_started_at", "departed_at"}
    for index, row in enumerate(raw_visits):
        if not isinstance(row, dict) or not set(row).issubset(allowed):
            raise ValueError(f"visits[{index}] has an invalid shape")
        if "visit_id" not in row or "arrived_at" not in row:
            raise ValueError(f"visits[{index}] requires visit_id and arrived_at")
        if not isinstance(row["visit_id"], str) or not row["visit_id"].strip() or len(row["visit_id"]) > 128:
            raise ValueError(f"visits[{index}].visit_id must be a non-empty string of at most 128 characters")
        visits.append(EmergencyVisit(visit_id=row["visit_id"],
            arrived_at=_parse_timestamp(row["arrived_at"], f"visits[{index}].arrived_at"),
            assessment_started_at=(_parse_timestamp(row["assessment_started_at"], f"visits[{index}].assessment_started_at") if row.get("assessment_started_at") is not None else None),
            departed_at=(_parse_timestamp(row["departed_at"], f"visits[{index}].departed_at") if row.get("departed_at") is not None else None)))
    result = analyze_emergency_flow(visits, as_of=_parse_timestamp(document["as_of"], "as_of"))
    return result.to_dict()


def create_app():
    """Return a WSGI callable; no patient-level identifiers are returned."""
    def app(environ, start_response):
        method = environ.get("REQUEST_METHOD", "GET").upper()
        path = environ.get("PATH_INFO", "/")
        if path in {"/", "/dashboard"}:
            if method != "GET":
                return _json_response(start_response, "405 Method Not Allowed", {"error": "method_not_allowed"})
            dashboard = Path(__file__).resolve().parents[3] / "frontend" / "index.html"
            try:
                body = dashboard.read_bytes()
            except OSError:
                return _json_response(start_response, "404 Not Found", {"error": "dashboard_not_found"})
            start_response("200 OK", [("Content-Type", "text/html; charset=utf-8"),
                ("Content-Length", str(len(body))), ("Cache-Control", "no-store"),
                ("X-Content-Type-Options", "nosniff")])
            return [body]
        if path == "/health":
            if method != "GET":
                return _json_response(start_response, "405 Method Not Allowed", {"error": "method_not_allowed"})
            return _json_response(start_response, "200 OK", {"status": "ok", "service": "bestflow-api"})
        if path == "/api/v1/modules":
            if method != "GET":
                return _json_response(start_response, "405 Method Not Allowed", {"error": "method_not_allowed"})
            return _json_response(start_response, "200 OK", {"modules": ["emergency_flow"]})
        if path != "/api/v1/emergency/summary":
            return _json_response(start_response, "404 Not Found", {"error": "not_found"})
        if method != "POST":
            return _json_response(start_response, "405 Method Not Allowed", {"error": "method_not_allowed"})
        if environ.get("CONTENT_TYPE", "").split(";", 1)[0].strip().lower() != "application/json":
            return _json_response(start_response, "415 Unsupported Media Type", {"error": "content_type_must_be_application_json"})
        try:
            length_text = environ.get("CONTENT_LENGTH", "")
            length = int(length_text) if length_text else 0
            if length <= 0:
                raise ValueError("A non-empty JSON request body is required")
            if length > _MAX_BODY_BYTES:
                return _json_response(start_response, "413 Content Too Large", {"error": "request_too_large"})
            document = json.loads(environ["wsgi.input"].read(length).decode("utf-8"))
            result = _emergency_summary(document)
        except (ValueError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            return _json_response(start_response, "400 Bad Request", {"error": "invalid_request", "message": str(exc)})
        except Exception:
            return _json_response(start_response, "500 Internal Server Error", {"error": "internal_error"})
        return _json_response(start_response, "200 OK", result)
    return app
