"""Dependency-free hourly forecasting with chronological model selection."""
from statistics import mean

def _predict(history, model, horizon):
    values = list(history)
    output = []
    for _ in range(horizon):
        estimate = values[-24] if model == "seasonal_naive_24" else mean(values[-24:])
        estimate = max(0.0, estimate)
        output.append(estimate)
        values.append(estimate)
    return output

def forecast_hourly_series(values, *, horizon=24):
    series = list(values)
    if len(series) < 48:
        raise ValueError("At least 48 consecutive hourly observations are required")
    if any(type(v) not in (int, float) or v < 0 for v in series):
        raise ValueError("Hourly observations must be non-negative numbers")
    if type(horizon) is not int or not 1 <= horizon <= 168:
        raise ValueError("horizon must be an integer between 1 and 168")
    holdout = min(24, max(6, len(series) // 4))
    training, validation = series[:-holdout], series[-holdout:]
    candidates = ("seasonal_naive_24", "moving_average_24")
    errors = {}
    for model in candidates:
        estimates = _predict(training, model, holdout)
        errors[model] = round(mean(abs(a-b) for a,b in zip(validation, estimates)), 4)
    selected = min(candidates, key=lambda model: (errors[model], model))
    return {"model": selected, "horizon_hours": horizon,
            "forecast": [round(v, 3) for v in _predict(series, selected, horizon)],
            "validation": {"method": "chronological_holdout",
                "training_observations": len(training), "holdout_observations": holdout,
                "mae_by_model": errors, "selected_model_mae": errors[selected]},
            "observations": len(series)}
