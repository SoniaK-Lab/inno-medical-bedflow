import unittest
from inno_medical_bedflow import baseline


class TestUtahBaseline(unittest.TestCase):
    def _rows(self, n=42):
        return [{
            "study_day": day,
            "mean_concurrent_occupied_rooms": float(day),
            "peak_concurrent_occupied_rooms": float(day + 2),
        } for day in range(1, n + 1)]

    def test_rolling_origin_forecasts_have_no_future_leakage(self):
        rows = self._rows()
        first = baseline.rolling_origin_backtest(rows, initial_train=28, horizon=7, step=7)
        changed_future = [dict(row) for row in rows]
        for row in changed_future[28:]:
            row["mean_concurrent_occupied_rooms"] += 1000
            row["peak_concurrent_occupied_rooms"] += 1000
        second = baseline.rolling_origin_backtest(changed_future, initial_train=28, horizon=7, step=7)
        first_predictions = [r["predicted"] for r in first["forecasts"] if r["origin_study_day"] == 28]
        second_predictions = [r["predicted"] for r in second["forecasts"] if r["origin_study_day"] == 28]
        self.assertEqual(first_predictions, second_predictions)

    def test_lag7_and_persistence_baselines(self):
        report = baseline.rolling_origin_backtest(self._rows(), initial_train=28, horizon=7, step=7)
        row = next(r for r in report["forecasts"]
                   if r["target"] == "mean_concurrent_occupied_rooms"
                   and r["strategy"] == "lag_7" and r["origin_study_day"] == 28)
        self.assertEqual(row["predicted"], 22.0)
        self.assertEqual(report["origin_count"], 2)
        self.assertEqual(len(report["summary"]), 6)

    def test_missing_study_days_are_not_imputed(self):
        rows = self._rows()
        rows.pop(10)
        with self.assertRaisesRegex(ValueError, "consecutive"):
            baseline.rolling_origin_backtest(rows)

    def test_rejects_short_series(self):
        with self.assertRaisesRegex(ValueError, "not enough"):
            baseline.rolling_origin_backtest(self._rows(30))


if __name__ == "__main__":
    unittest.main()
