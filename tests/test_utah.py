import os
import tempfile
import unittest
from datetime import time
from openpyxl import Workbook
from inno_medical_bedflow import utah


class TestUtahIngestion(unittest.TestCase):
    def _workbook(self, rows):
        temp = tempfile.NamedTemporaryFile(suffix=".xlsx", delete=False)
        temp.close()
        wb = Workbook()
        ws = wb.active
        ws.append(["RoomAlias", "StudyDay", "start_dt_1", "end_dt_1", "PatID_1",
                   "start_dt_2", "end_dt_2", "PatID_2",
                   "start_dt_3", "end_dt_3", "PatID_3"])
        for row in rows:
            ws.append(row)
        wb.save(temp.name)
        wb.close()
        self.addCleanup(lambda: os.path.exists(temp.name) and os.unlink(temp.name))
        return temp.name

    def test_extracts_occupied_interval_and_skips_empty_room_alias(self):
        path = self._workbook([
            ["R-01", 1, time(8, 0), time(12, 30), "PAT-123UU",
             None, None, None, None, None, None],
            ["R-02", 1, time(0, 0), time(23, 59), "PAT-912UU",
             None, None, None, None, None, None],
        ])
        intervals, report = utah.read_intervals(path)
        self.assertEqual(len(intervals), 1)
        self.assertEqual(intervals[0]["duration_minutes"], 270)
        self.assertEqual(report["empty_room_intervals_skipped"], 1)
        self.assertFalse(report["capacity_inferred"])
        self.assertFalse(report["ward_mapping_available"])

    def test_rejects_invalid_or_incomplete_interval(self):
        path = self._workbook([
            ["R-01", 1, time(13, 0), time(12, 0), "PAT-123UU",
             None, None, None, None, None, None],
            ["R-02", 2, time(8, 0), None, "PAT-124UU",
             None, None, None, None, None, None],
        ])
        intervals, report = utah.read_intervals(path)
        self.assertEqual(intervals, [])
        self.assertEqual(len(report["invalid_intervals"]), 2)
        self.assertEqual(report["quality_status"], "review_required")

    def test_prepare_writes_csv_and_json_report(self):
        path = self._workbook([
            ["R-01", 3, time(9, 0), time(10, 0), "PAT-123UU",
             None, None, None, None, None, None],
        ])
        with tempfile.TemporaryDirectory() as out:
            report = utah.prepare(path, out)
            self.assertTrue(os.path.exists(os.path.join(out, "room_intervals.csv")))
            self.assertTrue(os.path.exists(os.path.join(out, "ingestion_report.json")))
            self.assertEqual(report["intervals_exported"], 1)


if __name__ == "__main__":
    unittest.main()
