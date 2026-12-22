import os
import tempfile
import unittest

from inno_medical_bedflow import sensitivity


class TestSensitivity(unittest.TestCase):
    def _rows(self, n=56):
        return [{
            "study_day": day,
            "mean_concurrent_occupied_rooms": float(10 + (day % 5)),
            "peak_concurrent_occupied_rooms": float(12 + (day % 7)),
        } for day in range(1, n + 1)]

    def test_compares_requested_windows_and_horizons(self):
        configs = (
            {"initial_train": 21, "horizon": 3, "step": 3},
            {"initial_train": 28, "horizon": 7, "step": 7},
        )
        report = sensitivity.evaluate_sensitivity(self._rows(), configs)
        self.assertEqual(len(report["results"]), 16)
        self.assertEqual([x["origin_count"] for x in report["results"][:8]], [11] * 8)
        self.assertEqual([x["origin_count"] for x in report["results"][8:]], [4] * 8)

    def test_ses_alpha_values_are_training_selected_and_valid(self):
        report = sensitivity.evaluate_sensitivity(
            self._rows(),
            ({"initial_train": 28, "horizon": 7, "step": 7},),
        )
        ses_rows = [r for r in report["results"] if r["strategy"] == "simple_exponential_smoothing"]
        self.assertEqual(len(ses_rows), 2)
        for row in ses_rows:
            self.assertTrue(row["ses_alpha_values"])
            self.assertTrue(set(row["ses_alpha_values"]).issubset(set(sensitivity.baseline.SES_ALPHAS)))

    def test_writes_json_and_csv(self):
        report = sensitivity.evaluate_sensitivity(
            self._rows(),
            ({"initial_train": 28, "horizon": 7, "step": 7},),
        )
        with tempfile.TemporaryDirectory() as output:
            sensitivity.write_sensitivity(report, output)
            self.assertTrue(os.path.isfile(os.path.join(output, "sensitivity_report.json")))
            self.assertTrue(os.path.isfile(os.path.join(output, "sensitivity_summary.csv")))


if __name__ == "__main__":
    unittest.main()
