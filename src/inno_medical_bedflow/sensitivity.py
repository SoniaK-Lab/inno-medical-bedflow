"""Sensitivity checks and lead-time error breakdowns for Utah room-occupancy forecasts."""
import csv
import json
import math
import os

from . import baseline

CONFIGURATIONS = (
    {"initial_train": 21, "horizon": 3, "step": 3},
    {"initial_train": 21, "horizon": 7, "step": 7},
    {"initial_train": 28, "horizon": 7, "step": 7},
    {"initial_train": 35, "horizon": 7, "step": 7},
    {"initial_train": 21, "horizon": 14, "step": 7},
)


def summarize_by_horizon(records):
    """Aggregate errors separately for each forecast lead (1 = next StudyDay)."""
    groups = {}
    for record in records:
        key = (record["target"], record["strategy"], int(record["horizon"]))
        groups.setdefault(key, []).append(record)
    results = []
    for (target, strategy, horizon), subset in sorted(groups.items()):
        errors = [float(row["predicted"]) - float(row["actual"]) for row in subset]
        results.append({
            "target": target,
            "strategy": strategy,
            "horizon": horizon,
            "n_forecasts": len(subset),
            "mae": round(sum(abs(error) for error in errors) / len(errors), 6),
            "rmse": round(math.sqrt(sum(error * error for error in errors) / len(errors)), 6),
            "bias": round(sum(errors) / len(errors), 6),
        })
    return results


def evaluate_sensitivity(rows, configurations=CONFIGURATIONS):
    """Compare configurations and preserve lead-time-specific error metrics."""
    results = []
    horizon_results = []
    for config in configurations:
        report = baseline.rolling_origin_backtest(
            rows,
            initial_train=config["initial_train"],
            horizon=config["horizon"],
            step=config["step"],
        )
        ses_alpha_by_target = {}
        for target in baseline.TARGETS:
            ses_alpha_by_target[target] = sorted({
                round(record["ses_alpha"], 2)
                for record in report["forecasts"]
                if record["target"] == target
                and record["strategy"] == "simple_exponential_smoothing"
            })
        for metric in report["summary"]:
            results.append({
                "initial_train_days": config["initial_train"],
                "horizon_days": config["horizon"],
                "step_days": config["step"],
                "origin_count": report["origin_count"],
                **metric,
                "ses_alpha_values": (
                    ses_alpha_by_target[metric["target"]]
                    if metric["strategy"] == "simple_exponential_smoothing" else []
                ),
            })
        for metric in summarize_by_horizon(report["forecasts"]):
            horizon_results.append({
                "initial_train_days": config["initial_train"],
                "horizon_days": config["horizon"],
                "step_days": config["step"],
                "origin_count": report["origin_count"],
                **metric,
            })
    return {
        "method": "configuration sensitivity using expanding-window rolling-origin backtests",
        "study_day_count": len(rows),
        "configurations": [dict(c) for c in configurations],
        "results": results,
        "horizon_results": horizon_results,
        "interpretation_limits": [
            "Different configurations evaluate different forecast origins and horizons; scores are not directly interchangeable.",
            "Horizon 1 is the next observed StudyDay after each origin; it is not a calendar-day label.",
            "Bias is mean(predicted - actual): positive means over-forecasting and negative means under-forecasting.",
            "Only the observed Utah room-occupancy sample is evaluated; no ward or staffed-bed capacity is available.",
            "The number of origins is small and the study-relative day index is not a calendar date.",
            "SES alpha values are selected within each training window by chronological inner validation; no future test rows are used.",
        ],
    }


def write_sensitivity(report, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, "sensitivity_report.json"), "w", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2, ensure_ascii=False)
    fields = [
        "initial_train_days", "horizon_days", "step_days", "origin_count",
        "target", "strategy", "n_forecasts", "mae", "rmse", "ses_alpha_values",
    ]
    with open(os.path.join(output_dir, "sensitivity_summary.csv"), "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        for row in report["results"]:
            output = dict(row)
            output["ses_alpha_values"] = ";".join(str(v) for v in row["ses_alpha_values"])
            writer.writerow(output)
    horizon_fields = [
        "initial_train_days", "horizon_days", "step_days", "origin_count",
        "target", "strategy", "horizon", "n_forecasts", "mae", "rmse", "bias",
    ]
    with open(os.path.join(output_dir, "sensitivity_horizon_summary.csv"), "w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=horizon_fields)
        writer.writeheader()
        writer.writerows(report["horizon_results"])
