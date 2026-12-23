"""Forecast hourly patient movement event volumes."""
from datetime import datetime, timedelta
from math import isfinite

from bestflow.core.contracts import ModuleResult, ModuleStatus
from bestflow.models import forecast_hourly_series

_EVENT_TYPES = {"admission", "transfer", "discharge"}


def _finite_non_negative(value):
    if type(value) not in (int, float) or value < 0:
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


def forecast_patient_flow(history, *, as_of: datetime, horizon_hours=24):
    if not isinstance(as_of, datetime) or as_of.tzinfo is None or as_of.utcoffset() is None:
        raise ValueError("as_of must be timezone-aware")

    grouped = {}
    for index, row in enumerate(history):
        if not isinstance(row, dict) or not {"timestamp", "event_type", "count"}.issubset(row):
            raise ValueError(f"history[{index}] requires timestamp, event_type, and count")

        kind = row["event_type"]
        if not isinstance(kind, str) or kind not in _EVENT_TYPES:
            raise ValueError("event_type must be admission, transfer, or discharge")

        stamp = row["timestamp"]
        if not isinstance(stamp, datetime) or stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError("History timestamps must be datetime values with a UTC offset")
        if stamp > as_of:
            raise ValueError("History timestamps must not be future-dated")

        count = row["count"]
        if not _finite_non_negative(count):
            raise ValueError("Patient-flow counts must be finite non-negative numbers")
        grouped.setdefault(kind, []).append({"timestamp": stamp, "count": count})

    if not grouped:
        raise ValueError("history must not be empty")

    forecasts, window = {}, None
    for kind, points in sorted(grouped.items()):
        points.sort(key=lambda point: point["timestamp"])
        stamps = [point["timestamp"] for point in points]
        if any(b - a != timedelta(hours=1) for a, b in zip(stamps, stamps[1:])):
            raise ValueError(f"{kind} history must contain consecutive hourly buckets")
        if as_of - stamps[-1] >= timedelta(hours=1):
            raise ValueError("Latest hourly observation must be less than one hour before as_of")
        bounds = (stamps[0], stamps[-1])
        if window is not None and bounds != window:
            raise ValueError("All event types must cover the same hourly window")
        window = bounds
        forecasts[kind] = forecast_hourly_series(
            [point["count"] for point in points], horizon=horizon_hours
        )

    timestamps = [
        (window[1] + timedelta(hours=index + 1)).isoformat()
        for index in range(horizon_hours)
    ]
    total_forecast = []
    for index in range(horizon_hours):
        value = sum(forecasts[kind]["forecast"][index] for kind in forecasts)
        if not isfinite(value):
            raise ValueError("Aggregate patient-flow forecast exceeds the supported numeric range")
        total_forecast.append(round(value, 3))

    payload = {
        "timestamps": timestamps,
        "event_forecasts": forecasts,
        "total_forecast_by_hour": total_forecast,
    }
    limits = (
        "Operational event-volume forecast only; no clinical prediction or patient-level recommendation.",
        "Requires complete consecutive hourly counts for each event type.",
        "Empirical one-step error bands are not calibrated multi-step prediction intervals.",
        "Selection compares simple baselines using rolling-origin validation; monitor drift.",
    )
    return ModuleResult.create(
        module="patient_flow_forecast",
        payload=payload,
        result_type="predicted",
        data_as_of=window[1].isoformat(),
        data_quality=ModuleStatus.OK,
        limitations=limits,
    )
