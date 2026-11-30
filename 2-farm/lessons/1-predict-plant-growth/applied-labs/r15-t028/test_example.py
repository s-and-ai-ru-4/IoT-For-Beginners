"""Unit tests for the R15-T028 Growing Degree Days (GDD) applied lab."""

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
    DEFAULT_BASE_TEMP_C,
    NORMAL_FIXTURE,
    RECOVERY_FIXTURE,
    accumulate_gdd,
    daily_gdd,
)


class GrowingDegreeDaysTests(unittest.TestCase):
    """Verify normal GDD calculation, boundaries, validation errors, and recovery."""

    def test_normal_fixture_contributions_and_total(self) -> None:
        result = accumulate_gdd(NORMAL_FIXTURE, base=DEFAULT_BASE_TEMP_C)
        self.assertEqual(result["contributions"], [2.0, 6.0, 0.0])
        self.assertEqual(result["total_gdd"], 8.0)
        self.assertEqual(result["errors"], [])

    def test_boundary_equal_min_max_and_below_base(self) -> None:
        self.assertEqual(daily_gdd(10, 10, base=10), 0.0)
        self.assertEqual(daily_gdd(14, 14, base=10), 4.0)
        self.assertEqual(daily_gdd(-4, 2, base=10), 0.0)

    def test_reject_minimum_greater_than_maximum(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            daily_gdd(16, 8, base=10)
        self.assertIn("minimum", str(ctx.exception))
        self.assertIn("exceeds maximum", str(ctx.exception))

    def test_invalid_and_missing_data_then_recovery_on_next_valid_input(self) -> None:
        records = list(RECOVERY_FIXTURE) + [
            {"day": "2026-05-05", "minimum": "warm", "maximum": 20},
            {"day": "2026-05-06", "minimum": 10},
            {"day": "2026-05-07", "minimum": 14, "maximum": 18},
        ]
        result = accumulate_gdd(records, base=10)

        self.assertEqual(len(result["errors"]), 4)
        self.assertIn("exceeds maximum", result["errors"][0]["error"])
        self.assertIn("Missing maximum", result["errors"][1]["error"])
        self.assertIn("expected a real number", result["errors"][2]["error"])
        self.assertIn("Missing required field 'maximum'", result["errors"][3]["error"])

        # Valid records before and after invalid inputs still accumulate cleanly.
        self.assertEqual(result["contributions"], [2.0, 6.0, 6.0])
        self.assertEqual(result["total_gdd"], 14.0)
        self.assertEqual(result["accepted"][-1]["day"], "2026-05-07")

    def test_fresh_process_execution(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(completed.stdout)
        self.assertTrue(payload["simulation"])
        self.assertEqual(payload["normal"]["contributions"], [2.0, 6.0, 0.0])
        self.assertEqual(payload["normal"]["total_gdd"], 8.0)
        self.assertEqual(payload["failure_and_recovery"]["contributions"], [2.0, 6.0])
        self.assertEqual(payload["failure_and_recovery"]["total_gdd"], 8.0)
        self.assertEqual(len(payload["failure_and_recovery"]["errors"]), 2)


if __name__ == "__main__":
    unittest.main()
