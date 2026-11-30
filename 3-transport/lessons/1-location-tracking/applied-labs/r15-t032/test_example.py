"""Unit tests for the R15-T032 rectangular geofence and approach comparison."""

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
    EXPECTED_TABLE,
    classify_geofence_direct,
    classify_geofence_midpoint,
    compare_approaches,
)


class GeofenceComparisonTests(unittest.TestCase):
    """Verify normal, boundary, rejection, approach agreement, and fresh-process CLI."""

    def test_required_cases_inside_boundary_outside_and_rejected(self) -> None:
        self.assertEqual(classify_geofence_direct(15, 75), "inside")
        self.assertEqual(classify_geofence_direct(10, 70), "inside")
        self.assertEqual(classify_geofence_direct(21, 75), "outside")
        with self.assertRaises(ValueError) as ctx:
            classify_geofence_direct(100, 75)
        self.assertIn("latitude", str(ctx.exception))

    def test_all_four_boundaries_inclusive_and_just_outside(self) -> None:
        for lat, lon in [(10, 70), (10, 80), (20, 70), (20, 80)]:
            self.assertEqual(classify_geofence_direct(lat, lon), "inside")
        for lat, lon in [(9.999, 75), (20.001, 75), (15, 69.999), (15, 80.001)]:
            self.assertEqual(classify_geofence_direct(lat, lon), "outside")

    def test_reject_invalid_coordinates_and_non_numeric_values(self) -> None:
        for bad_lat, bad_lon in [(-91, 75), (15, 181), (True, 75), ("15", 75), (float("nan"), 75)]:
            with self.assertRaises(ValueError):
                classify_geofence_direct(bad_lat, bad_lon)
            with self.assertRaises(ValueError):
                classify_geofence_midpoint(bad_lat, bad_lon)

    def test_direct_matches_independent_midpoint_and_expected_table(self) -> None:
        report = compare_approaches(EXPECTED_TABLE)
        self.assertTrue(report["all_agree"])
        self.assertTrue(report["matches_expected_table"])
        by_label = {item["label"]: item for item in report["comparisons"]}
        self.assertEqual(by_label["interior_point"]["direct"], "inside")
        self.assertEqual(by_label["boundary_sw_corner"]["direct"], "inside")
        self.assertEqual(by_label["outside_north"]["direct"], "outside")
        self.assertEqual(by_label["invalid_latitude_high"]["direct"], "rejected")

    def test_fresh_process_execution(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(completed.stdout)
        self.assertTrue(payload["simulation"])
        self.assertIn("NOT a spherical-distance model", payload["model_note"])
        self.assertTrue(payload["all_agree"])
        self.assertTrue(payload["matches_expected_table"])


if __name__ == "__main__":
    unittest.main()
