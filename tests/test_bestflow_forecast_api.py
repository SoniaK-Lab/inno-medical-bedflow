import io
import json
import unittest
from datetime import datetime, timedelta, timezone
from bestflow.api import create_app

class ForecastApiTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()

    def request(self, path, payload):
        body = json.dumps(payload).encode()
        env = {"REQUEST_METHOD":"POST","PATH_INFO":path,"CONTENT_TYPE":"application/json",
               "CONTENT_LENGTH":str(len(body)),"wsgi.input":io.BytesIO(body)}
        captured = {}
        def start(status, headers): captured["status"] = status
        captured["body"] = json.loads(b"".join(self.app(env,start)))
        return captured

    def test_non_finite_request_is_rejected(self):
        for number in (float("nan"), float("inf"), float("-inf")):
            response = self.request("/api/v1/patient-flow/forecast", {"history": [number]})
            self.assertEqual(response["status"], "400 Bad Request")
            self.assertIn("finite", response["body"]["message"])

    def test_patient_forecast_endpoint(self):
        start = datetime(2026,12,1,tzinfo=timezone.utc)
        history = [{"timestamp":(start+timedelta(hours=i)).isoformat(),"event_type":"admission","count":i%24+2} for i in range(72)]
        result = self.request("/api/v1/patient-flow/forecast",{"as_of":(start+timedelta(hours=71)).isoformat(),"horizon_hours":6,"history":history})
        self.assertEqual(result["status"],"200 OK")
        self.assertEqual(result["body"]["result_type"],"predicted")

    def test_workforce_forecast_endpoint(self):
        start = datetime(2026,12,1,tzinfo=timezone.utc)
        history = [{"timestamp":(start+timedelta(hours=i)).isoformat(),"role":"nurse","required_headcount":i%24+4} for i in range(72)]
        result = self.request("/api/v1/workforce/forecast",{"as_of":(start+timedelta(hours=71)).isoformat(),"horizon_hours":6,"history":history})
        self.assertEqual(result["status"],"200 OK")
        self.assertEqual(result["body"]["module"],"workforce_demand_forecast")

    def test_malformed_patient_event_type_is_a_client_error(self):
        start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        history = [
            {"timestamp": (start + timedelta(hours=i)).isoformat(),
             "event_type": "admission", "count": 3}
            for i in range(72)
        ]
        history[0]["event_type"] = ["admission"]
        result = self.request("/api/v1/patient-flow/forecast", {
            "as_of": (start + timedelta(hours=71)).isoformat(),
            "horizon_hours": 6,
            "history": history,
        })
        self.assertEqual(result["status"], "400 Bad Request")
        self.assertEqual(result["body"]["error"], "invalid_request")
        self.assertIn("event_type", result["body"]["message"])

    def test_invalid_workforce_forecast_role_and_count_are_client_errors(self):
        start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        history = [
            {"timestamp": (start + timedelta(hours=i)).isoformat(),
             "role": "nurse", "required_headcount": 4}
            for i in range(72)
        ]
        history[0]["role"] = {"name": "nurse"}
        result = self.request("/api/v1/workforce/forecast", {
            "as_of": (start + timedelta(hours=71)).isoformat(),
            "horizon_hours": 6,
            "history": history,
        })
        self.assertEqual(result["status"], "400 Bad Request")
        self.assertIn("role", result["body"]["message"])

        history[0]["role"] = "nurse"
        history[0]["required_headcount"] = True
        result = self.request("/api/v1/workforce/forecast", {
            "as_of": (start + timedelta(hours=71)).isoformat(),
            "horizon_hours": 6,
            "history": history,
        })
        self.assertEqual(result["status"], "400 Bad Request")
        self.assertIn("required_headcount", result["body"]["message"])

    def test_forecast_rejects_stale_latest_observation(self):
        start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        history = [
            {"timestamp": (start + timedelta(hours=i)).isoformat(),
             "event_type": "admission", "count": 3}
            for i in range(72)
        ]
        result = self.request("/api/v1/patient-flow/forecast", {
            "as_of": (start + timedelta(hours=73)).isoformat(),
            "horizon_hours": 6,
            "history": history,
        })
        self.assertEqual(result["status"], "400 Bad Request")
        self.assertIn("less than one hour", result["body"]["message"])

    def test_aggregate_patient_forecast_overflow_is_rejected(self):
        start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        history = []
        for i in range(72):
            timestamp = (start + timedelta(hours=i)).isoformat()
            history.extend([
                {"timestamp": timestamp, "event_type": "admission", "count": 1e308},
                {"timestamp": timestamp, "event_type": "transfer", "count": 1e308},
            ])
        result = self.request("/api/v1/patient-flow/forecast", {
            "as_of": (start + timedelta(hours=71)).isoformat(),
            "horizon_hours": 6,
            "history": history,
        })
        self.assertEqual(result["status"], "400 Bad Request")
        self.assertIn("numeric range", result["body"]["message"])

    def test_non_finite_empirical_band_is_rejected(self):
        start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        history = [
            {"timestamp": (start + timedelta(hours=i)).isoformat(),
             "event_type": "admission", "count": 1e308}
            for i in range(49)
        ]
        # A single large rolling-origin residual makes the upper error band
        # unrepresentable for this extreme (but finite) input series.
        history[-1]["count"] = 0.0
        result = self.request("/api/v1/patient-flow/forecast", {
            "as_of": (start + timedelta(hours=48)).isoformat(),
            "horizon_hours": 1,
            "history": history,
        })
        self.assertEqual(result["status"], "400 Bad Request")
        self.assertIn("numeric range", result["body"]["message"])

    def test_oversized_integer_forecast_value_is_rejected(self):
        start = datetime(2026, 12, 1, tzinfo=timezone.utc)
        history = [
            {"timestamp": (start + timedelta(hours=i)).isoformat(),
             "event_type": "admission", "count": 4}
            for i in range(72)
        ]
        history[0]["count"] = 10 ** 400
        result = self.request("/api/v1/patient-flow/forecast", {
            "as_of": (start + timedelta(hours=71)).isoformat(),
            "horizon_hours": 1,
            "history": history,
        })
        self.assertEqual(result["status"], "400 Bad Request")
        self.assertIn("finite non-negative", result["body"]["message"])

if __name__ == "__main__":
    unittest.main()
