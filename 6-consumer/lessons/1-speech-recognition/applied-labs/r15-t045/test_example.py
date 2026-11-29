"""Unit tests for the R15-T045 offline sensor-message validation adapter."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    MOCK_LIMITATIONS,
    SAMPLE_FIXTURE,
    deterministic_local_adapter,
    process_messages,
)


class TestSensorMessageValidation(unittest.TestCase):
    """Normal, boundary, and failure tests for process_messages."""

    def test_orders_out_of_order_timestamps_for_same_device(self) -> None:
        """Messages for A at times 2 then 1 are returned in order 1, 2."""
        messages = [
            '{"device_id": "A", "timestamp": 2, "reading": 22.0}',
            '{"device_id": "A", "timestamp": 1, "reading": 19.5}',
        ]
        result = process_messages(messages)

        self.assertEqual([m["timestamp"] for m in result["accepted"]], [1, 2])
        self.assertEqual([m["reading"] for m in result["accepted"]], [19.5, 22.0])
        self.assertEqual(result["rejected"], [])
        self.assertEqual(result["adapter_response"]["mode"], "simulation")
        self.assertEqual(result["adapter_response"]["timestamps"], [1, 2])

    def test_rejects_duplicate_device_timestamp_pair(self) -> None:
        """A duplicate A/1 message is rejected and reported."""
        messages = [
            '{"device_id": "A", "timestamp": 1, "reading": 10.0}',
            '{"device_id": "A", "timestamp": 1, "reading": 99.0}',
        ]
        result = process_messages(messages)

        self.assertEqual(len(result["accepted"]), 1)
        self.assertEqual(result["accepted"][0]["reading"], 10.0)
        self.assertEqual(len(result["rejected"]), 1)
        self.assertIn("A/1", result["rejected"][0]["reason"])

    def test_allows_same_timestamp_for_different_devices(self) -> None:
        """Boundary: distinct devices sharing a timestamp are not duplicates."""
        messages = [
            '{"device_id": "B", "timestamp": 1, "reading": 5}',
            '{"device_id": "A", "timestamp": 1, "reading": 6}',
        ]
        result = process_messages(messages)

        self.assertEqual(len(result["accepted"]), 2)
        self.assertEqual(result["rejected"], [])

    def test_empty_input_returns_empty_lists(self) -> None:
        """Boundary: empty input yields no accepted or rejected messages."""
        result = process_messages([])

        self.assertEqual(result["accepted"], [])
        self.assertEqual(result["rejected"], [])
        self.assertEqual(result["adapter_response"]["delivered_count"], 0)

    def test_rejects_string_reading(self) -> None:
        """Failure: a string reading is rejected."""
        messages = ['{"device_id": "A", "timestamp": 1, "reading": "not-a-number"}']
        result = process_messages(messages)

        self.assertEqual(result["accepted"], [])
        self.assertEqual(len(result["rejected"]), 1)
        self.assertIn("reading", result["rejected"][0]["reason"])

    def test_rejects_boolean_and_non_finite_numbers(self) -> None:
        """Failure: booleans and NaN/Inf are rejected as non-numeric."""
        messages = [
            '{"device_id": "A", "timestamp": 1, "reading": true}',
            '{"device_id": "A", "timestamp": false, "reading": 1.0}',
            {"device_id": "A", "timestamp": 2, "reading": float("nan")},
        ]
        result = process_messages(messages)

        self.assertEqual(result["accepted"], [])
        self.assertEqual(len(result["rejected"]), 3)

    def test_rejects_malformed_json_and_missing_fields(self) -> None:
        """Failure: malformed JSON, non-object JSON, and missing fields are rejected."""
        messages = [
            "{bad json",
            "[1, 2, 3]",
            '{"timestamp": 1, "reading": 4.2}',
            '{"device_id": " ", "timestamp": 1, "reading": 4.2}',
        ]
        result = process_messages(messages)

        self.assertEqual(result["accepted"], [])
        self.assertEqual(len(result["rejected"]), 4)

    def test_callable_adapter_receives_ordered_messages(self) -> None:
        """Custom callable adapter is invoked with ordered accepted messages."""
        captured: list[list[dict]] = []

        def custom_adapter(accepted: list[dict]) -> dict:
            captured.append(accepted)
            return {"mode": "custom", "count": len(accepted)}

        result = process_messages(SAMPLE_FIXTURE, service_adapter=custom_adapter)

        self.assertEqual(len(captured), 1)
        self.assertEqual([m["timestamp"] for m in captured[0]], [1, 2])
        self.assertEqual(result["adapter_response"], {"mode": "custom", "count": 2})
        self.assertEqual(len(result["rejected"]), 2)

    def test_mock_limitations_documented(self) -> None:
        """Verify mock adapter limitations are explicitly identified."""
        self.assertIn("does NOT establish", MOCK_LIMITATIONS)
        self.assertEqual(deterministic_local_adapter([])["mode"], "simulation")

    def test_cli_invocation_in_fresh_process(self) -> None:
        """Verify example.py runs cleanly in a fresh Python process."""
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        output = json.loads(proc.stdout)
        self.assertEqual([m["timestamp"] for m in output["accepted"]], [1, 2])
        self.assertEqual(len(output["rejected"]), 2)


if __name__ == "__main__":
    unittest.main()
