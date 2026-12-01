"""Unit tests for the local rectangular geofence comparison example."""

from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

import example  # noqa: E402


class RectangularGeofenceTests(unittest.TestCase):
    """Covers normal, boundary, invalid-input, comparison, and failure paths."""

    def test_disclaimer_states_non_spherical_model(self) -> None:
        disclaimer_lower = example.MODEL_DISCLAIMER.lower()
        self.assertIn("not a spherical-distance model", disclaimer_lower)

    def test_inside_point_15_75(self) -> None:
        self.assertEqual(example.classify_direct(15, 75), "inside")
        self.assertEqual(example.classify_independent(15, 75), "inside")

    def test_inclusive_boundary_10_70(self) -> None:
        for lat, lon in ((10, 70), (20, 80), (10, 80), (20, 70)):
            with self.subTest(lat=lat, lon=lon):
                self.assertEqual(example.classify_direct(lat, lon), "inside")
                self.assertEqual(example.classify_independent(lat, lon), "inside")

    def test_outside_point_21_75(self) -> None:
        for lat, lon in ((21, 75), (9.99, 75), (15, 69.99), (15, 80.01)):
            with self.subTest(lat=lat, lon=lon):
                self.assertEqual(example.classify_direct(lat, lon), "outside")
                self.assertEqual(example.classify_independent(lat, lon), "outside")

    def test_invalid_latitude_100_is_rejected(self) -> None:
        for bad_lat, bad_lon in (
            (100, 75),
            (-91, 75),
            (15, 181),
            (float("nan"), 75),
            (True, 75),
        ):
            with self.subTest(lat=bad_lat, lon=bad_lon):
                with self.assertRaises(ValueError):
                    example.classify_direct(bad_lat, bad_lon)
                with self.assertRaises(ValueError):
                    example.classify_independent(bad_lat, bad_lon)

    def test_compare_approaches_agrees_with_expected_table(self) -> None:
        rows = example.compare_approaches(
            example.DEFAULT_FIXTURES,
            example.EXPECTED_RESULTS_TABLE,
        )
        self.assertEqual(len(rows), len(example.DEFAULT_FIXTURES))
        example.verify_comparison(rows)
        by_label = {row.label: row for row in rows}
        self.assertEqual(by_label["interior_center"].direct_result, "inside")
        self.assertEqual(by_label["boundary_sw"].direct_result, "inside")
        self.assertEqual(by_label["outside_north"].direct_result, "outside")
        self.assertEqual(by_label["invalid_lat_100"].direct_result, "rejected")

    def test_deliberate_wrong_result_fails_verification(self) -> None:
        wrong_table = dict(example.EXPECTED_RESULTS_TABLE)
        wrong_table["outside_north"] = "inside"
        rows = example.compare_approaches(example.DEFAULT_FIXTURES, wrong_table)
        with self.assertRaises(AssertionError):
            example.verify_comparison(rows)

        # Also verify an incorrect classifier diverges and raises AssertionError.
        rows_mismatch = example.compare_approaches(
            [example.CoordinateRecord("outside_north", 21.0, 75.0)],
            independent_fn=lambda _lat, _lon: "inside",
        )
        with self.assertRaises(AssertionError):
            example.verify_comparison(rows_mismatch)

    def test_cli_runs_cleanly_in_fresh_process(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("NOT a spherical-distance model", proc.stdout)
        self.assertIn("(15.0, 75.0)", proc.stdout)
        self.assertIn("(10.0, 70.0)", proc.stdout)
        self.assertIn("(21.0, 75.0)", proc.stdout)
        self.assertIn("(100.0, 75.0)", proc.stdout)


if __name__ == "__main__":
    unittest.main()
