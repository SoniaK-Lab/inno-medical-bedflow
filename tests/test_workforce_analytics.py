import unittest
from datetime import datetime, timezone, timedelta
from bestflow.modules.workforce import ShiftAssignment, analyze_staffing_coverage
UTC = timezone.utc
BASE = datetime(2026, 12, 22, 8, tzinfo=UTC)
class WorkforceCoverageTests(unittest.TestCase):
    def test_aggregates_role_coverage(self):
        rows = [ShiftAssignment("s1", "nurse", BASE, BASE + timedelta(hours=8), 5, 4), ShiftAssignment("s2", "doctor", BASE, BASE + timedelta(hours=8), 2, 2)]
        result = analyze_staffing_coverage(rows, as_of=BASE).to_dict()["payload"]
        self.assertEqual(result["understaffed_shift_count"], 1)
        self.assertEqual(result["overall_coverage_percent"], 85.71)
        self.assertEqual(result["role_coverage"]["nurse"]["coverage_percent"], 80.0)
    def test_rejects_invalid_shift_and_counts(self):
        with self.assertRaises(ValueError): analyze_staffing_coverage([ShiftAssignment("s1", "nurse", BASE, BASE, 2, 1)], as_of=BASE)
        with self.assertRaises(ValueError): analyze_staffing_coverage([ShiftAssignment("s1", "nurse", BASE, BASE + timedelta(hours=1), -1, 1)], as_of=BASE)
        with self.assertRaises(ValueError): analyze_staffing_coverage([ShiftAssignment("s1", "nurse", BASE, BASE + timedelta(hours=1), 2, 1), ShiftAssignment("s1", "nurse", BASE, BASE + timedelta(hours=1), 2, 1)], as_of=BASE)
if __name__ == "__main__": unittest.main()
