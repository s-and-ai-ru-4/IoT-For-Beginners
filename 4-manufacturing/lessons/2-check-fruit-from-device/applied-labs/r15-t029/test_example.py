"""Unit tests for the R15-T029 sensor-message validation evaluation experiment."""

from __future__ import annotations

import json
import pathlib
import subprocess
import sys
import unittest

LAB_DIR = pathlib.Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

from example import (  # noqa: E402
    CONTRACT_FIXTURE,
    EXPERIMENT_SIZES,
    build_synthetic_batch,
    run_experiment,
    validate_and_order_messages,
)


class SensorMessageValidationTests(unittest.TestCase):
    """Verify schema contract, ordering, boundaries, errors, and experiment invariants."""

    def test_contract_ordering_duplicate_and_string_reading(self) -> None:
        result = validate_and_order_messages(CONTRACT_FIXTURE)
        self.assertEqual(
            [item["timestamp"] for item in result["accepted"]],
            [1, 2, 3],
        )
        self.assertEqual(
            [item["reading"] for item in result["accepted"]],
            [0.85, 0.92, 0.94],
        )
        self.assertEqual(
            [err["category"] for err in result["errors"]],
            ["duplicate_pair", "invalid_reading"],
        )

    def test_boundary_different_devices_same_timestamp_and_numeric_edge_values(self) -> None:
        messages = [
            '{"device_id": "B", "timestamp": 0, "reading": 0}',
            '{"device_id": "A", "timestamp": 0, "reading": -1.5}',
        ]
        result = validate_and_order_messages(messages)
        self.assertEqual(result["errors"], [])
        self.assertEqual(
            [(m["device_id"], m["timestamp"]) for m in result["accepted"]],
            [("A", 0), ("B", 0)],
        )

    def test_failure_malformed_json_missing_fields_bool_and_non_finite(self) -> None:
        bad_messages = [
            "{not-json",
            "[]",
            '{"timestamp": 1, "reading": 0.5}',
            '{"device_id": " ", "timestamp": 1, "reading": 0.5}',
            '{"device_id": "A", "reading": 0.5}',
            '{"device_id": "A", "timestamp": true, "reading": 0.5}',
            '{"device_id": "A", "timestamp": 1, "reading": false}',
            '{"device_id": "A", "timestamp": 1, "reading": "ripe"}',
        ]
        result = validate_and_order_messages(bad_messages)
        self.assertEqual(result["accepted"], [])
        self.assertEqual(len(result["errors"]), len(bad_messages))

    def test_controlled_experiment_three_sizes_correctness_invariants(self) -> None:
        summary = run_experiment(EXPERIMENT_SIZES, repeats=3)
        self.assertEqual([row["input_size"] for row in summary], [10, 100, 1000])
        for row in summary:
            size = row["input_size"]
            self.assertEqual(row["accepted_count"], int(size * 0.7))
            self.assertEqual(row["duplicate_count"], int(size * 0.2))
            self.assertEqual(row["invalid_reading_count"], int(size * 0.1))
            self.assertEqual(row["error_count"], int(size * 0.3))
            self.assertEqual(row["acceptance_rate"], 0.7)
            self.assertTrue(row["ordered_and_unique"])

    def test_invalid_experiment_size_rejected(self) -> None:
        with self.assertRaises(ValueError):
            build_synthetic_batch(7)

    def test_fresh_process_execution(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(completed.stdout)
        self.assertTrue(payload["simulation"])
        self.assertEqual(
            [m["timestamp"] for m in payload["contract_example"]["accepted"]],
            [1, 2, 3],
        )
        self.assertEqual(len(payload["experiment"]), 3)


if __name__ == "__main__":
    unittest.main()
