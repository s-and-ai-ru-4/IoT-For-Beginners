"""Regression tests for R15-T056 sensor-message validation."""

import json
import unittest

from example import WORKED_FIXTURE, run_worked_example, validate_and_order_messages


class TestSensorMessageValidation(unittest.TestCase):
    def test_worked_example_regression(self) -> None:
        result = run_worked_example()
        self.assertEqual(
            result["accepted"],
            [
                {"device_id": "A", "timestamp": 1, "reading": 12},
                {"device_id": "A", "timestamp": 2, "reading": 14},
            ],
        )
        self.assertEqual(len(result["duplicates"]), 1)
        self.assertEqual(result["duplicates"][0]["device_id"], "A")
        self.assertEqual(result["duplicates"][0]["timestamp"], 1)
        self.assertEqual(len(result["rejected"]), 1)
        self.assertIn("reading", result["rejected"][0]["reason"])

    def test_empty_input_boundary(self) -> None:
        result = validate_and_order_messages([])
        self.assertEqual(result, {"accepted": [], "duplicates": [], "rejected": []})

    def test_malformed_json_and_bool_rejected(self) -> None:
        result = validate_and_order_messages(
            [
                "{not-json",
                json.dumps({"device_id": "B", "timestamp": 1, "reading": True}),
                json.dumps({"device_id": "", "timestamp": 1, "reading": 5}),
            ]
        )
        self.assertEqual(result["accepted"], [])
        self.assertEqual(len(result["rejected"]), 3)


if __name__ == "__main__":
    unittest.main()
