"""JSON adapters for BestFlow forecasting endpoints."""
from datetime import datetime
from math import isfinite

from bestflow.modules.patient_flow.model import forecast_patient_flow
from bestflow.modules.workforce.model import forecast_workforce_demand


_PATIENT_EVENT_TYPES = {"admission", "transfer", "discharge"}


def _time(value):
    """Parse an ISO-8601 timestamp that includes an explicit UTC offset."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("timestamp must be ISO-8601 text")
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("timestamp must be valid ISO-8601 text") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("timestamp must include a UTC offset")
    return parsed


def _finite_number(value):
    if type(value) not in (int, float):
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


def _document(document, *, row_fields, endpoint):
    if (
        not isinstance(document, dict)
        or set(document) != {"as_of", "horizon_hours", "history"}
        or not isinstance(document["history"], list)
    ):
        raise ValueError(
            f"{endpoint} request must contain as_of, horizon_hours and history array"
        )

    rows = []
    for index, row in enumerate(document["history"]):
        if not isinstance(row, dict) or set(row) != set(row_fields):
            fields = ", ".join(row_fields)
            raise ValueError(
                f"history[{index}] must contain exactly: {fields}"
            )
        rows.append(row)
    return _time(document["as_of"]), document["horizon_hours"], rows


def patient_forecast(document):
    as_of, horizon, rows = _document(
        document,
        row_fields=("timestamp", "event_type", "count"),
        endpoint="Patient flow forecast",
    )
    history = []
    for index, row in enumerate(rows):
        # Validate before grouping: an unhashable event_type (e.g. a JSON
        # array) must be a client error, never an internal TypeError / HTTP 500.
        kind = row["event_type"]
        if not isinstance(kind, str) or kind not in _PATIENT_EVENT_TYPES:
            raise ValueError(
                f"history[{index}].event_type must be admission, transfer, or discharge"
            )
        count = row["count"]
        if not _finite_number(count) or count < 0:
            raise ValueError(
                f"history[{index}].count must be a finite non-negative number"
            )
        history.append({
            "timestamp": _time(row["timestamp"]),
            "event_type": kind,
            "count": count,
        })
    return forecast_patient_flow(
        history, as_of=as_of, horizon_hours=horizon
    ).to_dict()


def workforce_forecast(document):
    as_of, horizon, rows = _document(
        document,
        row_fields=("timestamp", "role", "required_headcount"),
        endpoint="Workforce forecast",
    )
    history = []
    for index, row in enumerate(rows):
        role = row["role"]
        if not isinstance(role, str) or not role.strip():
            raise ValueError(f"history[{index}].role must be a non-empty string")
        count = row["required_headcount"]
        if (
            not _finite_number(count)
            or count < 0
        ):
            raise ValueError(
                f"history[{index}].required_headcount must be a finite non-negative number"
            )
        history.append({
            "timestamp": _time(row["timestamp"]),
            "role": role,
            "required_headcount": count,
        })
    return forecast_workforce_demand(
        history, as_of=as_of, horizon_hours=horizon
    ).to_dict()
