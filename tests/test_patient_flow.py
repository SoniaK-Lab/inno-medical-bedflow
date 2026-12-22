import unittest
from datetime import datetime, timezone, timedelta
from bestflow.modules.patient_flow import MovementEvent, analyze_patient_flow
UTC = timezone.utc
BASE = datetime(2026, 12, 22, 8, tzinfo=UTC)
class PatientFlowTests(unittest.TestCase):
    def test_aggregates_events_and_limits_claims(self):
        rows = [MovementEvent("e1", "p1", "admission", BASE), MovementEvent("e2", "p1", "transfer", BASE + timedelta(minutes=30), "A", "B"), MovementEvent("e3", "p2", "discharge", BASE + timedelta(hours=1))]
        result = analyze_patient_flow(rows, as_of=BASE + timedelta(hours=2)).to_dict()
        self.assertEqual(result["payload"]["admission_count"], 1)
        self.assertEqual(result["payload"]["transfer_count"], 1)
        self.assertEqual(result["payload"]["distinct_patient_refs"], 2)
        self.assertTrue(any("do not represent current census" in x for x in result["limitations"]))
    def test_rejects_duplicate_and_future_events(self):
        row = MovementEvent("e1", "p1", "admission", BASE)
        with self.assertRaises(ValueError): analyze_patient_flow([row, row], as_of=BASE)
        with self.assertRaises(ValueError): analyze_patient_flow([MovementEvent("e2", "p2", "admission", BASE + timedelta(days=1))], as_of=BASE)
    def test_rejects_unknown_event_and_naive_time(self):
        with self.assertRaises(ValueError): analyze_patient_flow([MovementEvent("e1", "p1", "cancel", BASE)], as_of=BASE)
        with self.assertRaises(ValueError): analyze_patient_flow([MovementEvent("e1", "p1", "admission", datetime(2026, 12, 22))], as_of=BASE)
if __name__ == "__main__": unittest.main()
