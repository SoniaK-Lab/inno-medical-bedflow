"""Forecast aggregate hourly staffing requirements by role."""
from datetime import datetime, timedelta
from math import isfinite

from bestflow.core.contracts import ModuleResult, ModuleStatus
from bestflow.models import forecast_hourly_series


def _finite_non_negative(value):
    if type(value) not in (int, float) or value < 0:
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


def forecast_workforce_demand(history, *, as_of: datetime, horizon_hours=24):
    if not isinstance(as_of, datetime) or as_of.tzinfo is None or as_of.utcoffset() is None:
        raise ValueError("as_of must be timezone-aware")

    grouped = {}
    for index, row in enumerate(history):
        if not isinstance(row, dict) or not {"timestamp", "role", "required_headcount"}.issubset(row):
            raise ValueError(f"history[{index}] requires timestamp, role, and required_headcount")

        role = row["role"]
        if not isinstance(role, str) or not role.strip():
            raise ValueError("role must be a non-empty string")

        stamp = row["timestamp"]
        if not isinstance(stamp, datetime) or stamp.tzinfo is None or stamp.utcoffset() is None:
            raise ValueError("History timestamps must be datetime values with a UTC offset")
        if stamp > as_of:
            raise ValueError("History timestamps must not be future-dated")

        required = row["required_headcount"]
        if not _finite_non_negative(required):
            raise ValueError("required_headcount must be a finite non-negative number")

        key = role.strip().casefold()
        grouped.setdefault(key, []).append({
            "timestamp": stamp,
            "required_headcount": required,
        })

    if not grouped:
        raise ValueError("history must not be empty")

    forecasts, window = {}, None
    for role, points in sorted(grouped.items()):
        points.sort(key=lambda point: point["timestamp"])
        stamps = [point["timestamp"] for point in points]
        if any(b - a != timedelta(hours=1) for a, b in zip(stamps, stamps[1:])):
            raise ValueError(f"{role} history must contain consecutive hourly buckets")
        if as_of - stamps[-1] >= timedelta(hours=1):
            raise ValueError("Latest hourly observation must be less than one hour before as_of")
        bounds = (stamps[0], stamps[-1])
        if window is not None and bounds != window:
            raise ValueError("All roles must cover the same hourly window")
        window = bounds
        forecasts[role] = forecast_hourly_series(
            [point["required_headcount"] for point in points],
            horizon=horizon_hours,
        )

    timestamps = [
        (window[1] + timedelta(hours=index + 1)).isoformat()
        for index in range(horizon_hours)
    ]
    total_required = []
    for index in range(horizon_hours):
        value = sum(forecasts[role]["forecast"][index] for role in forecasts)
        if not isfinite(value):
            raise ValueError("Aggregate workforce forecast exceeds the supported numeric range")
        total_required.append(round(value, 2))

    payload = {
        "timestamps": timestamps,
        "role_demand_forecasts": forecasts,
        "total_required_headcount_by_hour": total_required,
    }
    limits = (
        "Forecasts represent aggregate required headcount, not individual employee assignments.",
        "History must represent approved operational demand, not actual staff present.",
        "Not a safe-staffing recommendation; credentials, acuity, labor rules and fatigue are not modeled.",
        "Empirical one-step error bands are not calibrated multi-step prediction intervals.",
        "Requires complete consecutive hourly history; monitor error and recalibrate with governance.",
    )
    return ModuleResult.create(
        module="workforce_demand_forecast",
        payload=payload,
        result_type="predicted",
        data_as_of=window[1].isoformat(),
        data_quality=ModuleStatus.OK,
        limitations=limits,
    )
