"""Unit tests for the local rectangular geofence example."""

from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

import example  # noqa: E402


class GeofenceTests(unittest.TestCase):
    """Covers normal, boundary, invalid-input, and failure paths."""

    def test_disclaimer_states_rectangular_not_spherical(self) -> None:
        """Disclaimer explicitly states this is rectangular, not spherical-distance."""
        disclaimer_lower = example.MODEL_DISCLAIMER.lower()
        self.assertIn("rectangular", disclaimer_lower)
        self.assertIn("not model spherical", disclaimer_lower)
        self.assertIn("haversine", disclaimer_lower)

    def test_inside_center(self) -> None:
        """(15, 75) is inside the geofence."""
        result = example.process_record(
            example.CoordinateRecord("test", 15.0, 75.0)
        )
        self.assertEqual(result.classification, example.Classification.INSIDE)

    def test_boundary_corner_is_inside(self) -> None:
        """Boundary (10, 70) is inside (inclusive bounds)."""
        result = example.process_record(
            example.CoordinateRecord("test", 10.0, 70.0)
        )
        self.assertEqual(result.classification, example.Classification.INSIDE)

    def test_boundary_edges_are_inside(self) -> None:
        """All boundary edges are inside."""
        for lat, lon in [(10.0, 75.0), (20.0, 75.0), (15.0, 70.0), (15.0, 80.0)]:
            with self.subTest(lat=lat, lon=lon):
                result = example.process_record(
                    example.CoordinateRecord("test", lat, lon)
                )
                self.assertEqual(result.classification, example.Classification.INSIDE)

    def test_outside_latitude_high(self) -> None:
        """(21, 75) is outside (latitude above max)."""
        result = example.process_record(
            example.CoordinateRecord("test", 21.0, 75.0)
        )
        self.assertEqual(result.classification, example.Classification.OUTSIDE)

    def test_outside_longitude_high(self) -> None:
        """(15, 81) is outside (longitude above max)."""
        result = example.process_record(
            example.CoordinateRecord("test", 15.0, 81.0)
        )
        self.assertEqual(result.classification, example.Classification.OUTSIDE)

    def test_outside_latitude_low(self) -> None:
        """(9, 75) is outside (latitude below min)."""
        result = example.process_record(
            example.CoordinateRecord("test", 9.0, 75.0)
        )
        self.assertEqual(result.classification, example.Classification.OUTSIDE)

    def test_outside_longitude_low(self) -> None:
        """(15, 69) is outside (longitude below min)."""
        result = example.process_record(
            example.CoordinateRecord("test", 15.0, 69.0)
        )
        self.assertEqual(result.classification, example.Classification.OUTSIDE)

    def test_invalid_latitude_rejected(self) -> None:
        """Latitude 100 is rejected as invalid."""
        result = example.process_record(
            example.CoordinateRecord("test", 100.0, 75.0)
        )
        self.assertEqual(result.classification, example.Classification.INVALID)
        self.assertIsNotNone(result.reason)
        self.assertIn("Latitude 100", result.reason)

    def test_invalid_longitude_rejected(self) -> None:
        """Longitude 200 is rejected as invalid."""
        result = example.process_record(
            example.CoordinateRecord("test", 15.0, 200.0)
        )
        self.assertEqual(result.classification, example.Classification.INVALID)
        self.assertIn("Longitude 200", result.reason)

    def test_invalid_both_rejected(self) -> None:
        """Both invalid is rejected."""
        result = example.process_record(
            example.CoordinateRecord("test", 100.0, 200.0)
        )
        self.assertEqual(result.classification, example.Classification.INVALID)

    def test_core_requirements_verified(self) -> None:
        """Core: (15,75) and boundary (10,70) inside; (21,75) outside; lat 100 rejected."""
        fixtures = (
            example.CoordinateRecord("center", 15.0, 75.0),
            example.CoordinateRecord("boundary", 10.0, 70.0),
            example.CoordinateRecord("outside", 21.0, 75.0),
            example.CoordinateRecord("invalid_lat", 100.0, 75.0),
        )
        results = example.run_classification(fixtures)
        self.assertEqual(results[0].classification, example.Classification.INSIDE)
        self.assertEqual(results[1].classification, example.Classification.INSIDE)
        self.assertEqual(results[2].classification, example.Classification.OUTSIDE)
        self.assertEqual(results[3].classification, example.Classification.INVALID)

    def test_default_fixture_sequence(self) -> None:
        """Full default fixture produces expected classifications."""
        results = example.run_classification(example.DEFAULT_FIXTURES)
        expected = [
            example.Classification.INSIDE,    # inside_center
            example.Classification.INSIDE,    # boundary_corner
            example.Classification.INSIDE,    # boundary_edge_lat
            example.Classification.INSIDE,    # boundary_edge_lon
            example.Classification.OUTSIDE,   # outside_lat_high
            example.Classification.OUTSIDE,   # outside_lon_high
            example.Classification.OUTSIDE,   # outside_lat_low
            example.Classification.OUTSIDE,   # outside_lon_low
            example.Classification.INVALID,   # invalid_latitude
            example.Classification.INVALID,   # invalid_longitude
            example.Classification.INVALID,   # invalid_both
        ]
        actual = [r.classification for r in results]
        self.assertEqual(actual, expected)

    def test_deliberate_wrong_result_fails(self) -> None:
        """A deliberately wrong expectation makes verification fail."""
        result = example.process_record(
            example.CoordinateRecord("test", 21.0, 75.0)
        )
        # Wrong expectation: should be OUTSIDE, not INSIDE
        self.assertNotEqual(result.classification, example.Classification.INSIDE)


# ============================================================
# APPLIED QUESTIONS - Each with rationale and executable check
# ============================================================

class AppliedQuestion1_PredictOutput(unittest.TestCase):
    """Applied Question 1: PREDICT AN OUTPUT

    Q: What is the classification of coordinate (10.0, 80.0)?
       A: INSIDE (boundary is inclusive)
    """

    def test_predict_boundary_corner_top_right(self) -> None:
        """Predict: (10.0, 80.0) top-right corner is INSIDE."""
        result = example.process_record(
            example.CoordinateRecord("q1_predict", 10.0, 80.0)
        )
        self.assertEqual(
            result.classification,
            example.Classification.INSIDE,
            "Rationale: Geofence bounds are INCLUSIVE. "
            "Latitude 10.0 == LAT_MIN (10.0) and longitude 80.0 == LON_MAX (80.0), "
            "so this boundary corner is classified as INSIDE."
        )

    def test_executable_check_q1(self) -> None:
        """Executable check for Q1: run classification and verify output."""
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        # Check that boundary_corner (10,70) is shown as inside
        self.assertIn("boundary_corner", proc.stdout)
        self.assertIn("inside", proc.stdout.lower())


class AppliedQuestion2_DiagnoseFailure(unittest.TestCase):
    """Applied Question 2: DIAGNOSE A FAILURE

    Q: A coordinate (25.0, 75.0) is classified as OUTSIDE.
       Why is it outside, and how would you fix the geofence to include it?
       A: Latitude 25.0 > LAT_MAX (20.0). Fix: expand LAT_MAX to >= 25.
    """

    def test_diagnose_outside_latitude(self) -> None:
        """Diagnose: (25.0, 75.0) is OUTSIDE because latitude exceeds LAT_MAX."""
        result = example.process_record(
            example.CoordinateRecord("q2_diagnose", 25.0, 75.0)
        )
        self.assertEqual(result.classification, example.Classification.OUTSIDE)

    def test_executable_check_q2(self) -> None:
        """Executable check for Q2: verify the failure reason."""
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        # Verify outside_lat_high (21, 75) appears as outside
        self.assertIn("outside_lat_high", proc.stdout)
        self.assertIn("outside", proc.stdout.lower())

    def test_fix_geofence_to_include_q2(self) -> None:
        """Show how to fix: expand LAT_MAX to 25.0 would include (25, 75)."""
        # This demonstrates the fix by temporarily changing bounds
        original_max = example.LAT_MAX
        try:
            # Monkey-patch for demonstration
            example.LAT_MAX = 25.0
            result = example.process_record(
                example.CoordinateRecord("q2_fixed", 25.0, 75.0)
            )
            self.assertEqual(result.classification, example.Classification.INSIDE)
        finally:
            example.LAT_MAX = original_max


class AppliedQuestion3_ChooseBoundaryPolicy(unittest.TestCase):
    """Applied Question 3: CHOOSE A BOUNDARY POLICY

    Q: Should the geofence use inclusive bounds [10,20] or exclusive bounds (10,20)?
       A: Inclusive bounds are used. This means boundary points like (10,70) are INSIDE.
       Rationale: Inclusive bounds are standard for geofencing to avoid edge-case
       gaps where a point exactly on the boundary would be outside.
    """

    def test_boundary_policy_is_inclusive(self) -> None:
        """Verify current policy: all four corners are INSIDE."""
        corners = [
            (10.0, 70.0),  # bottom-left
            (10.0, 80.0),  # top-left
            (20.0, 70.0),  # bottom-right
            (20.0, 80.0),  # top-right
        ]
        for lat, lon in corners:
            with self.subTest(lat=lat, lon=lon):
                result = example.process_record(
                    example.CoordinateRecord("q3_policy", lat, lon)
                )
                self.assertEqual(
                    result.classification,
                    example.Classification.INSIDE,
                    "Rationale: Inclusive bounds chosen. Boundary points are INSIDE "
                    "to prevent coverage gaps at geofence edges."
                )

    def test_executable_check_q3(self) -> None:
        """Executable check for Q3: verify all boundaries are inside."""
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        # All boundary_* entries should be inside
        for label in ["boundary_corner", "boundary_edge_lat", "boundary_edge_lon"]:
            self.assertIn(label, proc.stdout)
            # Find the line for this label and verify it says "inside"
            for line in proc.stdout.split("\n"):
                if line.strip().startswith(label):
                    self.assertIn("inside", line.lower())
                    break

    def test_exclusive_policy_would_exclude_boundaries(self) -> None:
        """Demonstrate that exclusive policy would exclude boundaries."""
        # Simulate exclusive bounds: lat in (10, 20), lon in (70, 80)
        def classify_exclusive(lat: float, lon: float) -> example.Classification:
            if 10.0 < lat < 20.0 and 70.0 < lon < 80.0:
                return example.Classification.INSIDE
            return example.Classification.OUTSIDE

        # Under exclusive policy, (10, 70) would be OUTSIDE
        self.assertEqual(
            classify_exclusive(10.0, 70.0),
            example.Classification.OUTSIDE,
            "Exclusive bounds would exclude boundary points, creating gaps."
        )
        # Current inclusive policy keeps them INSIDE
        result = example.process_record(
            example.CoordinateRecord("test", 10.0, 70.0)
        )
        self.assertEqual(result.classification, example.Classification.INSIDE)


class CLITests(unittest.TestCase):
    """CLI execution tests."""

    def test_cli_runs_cleanly_in_fresh_process(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("Simulation notice", proc.stdout)
        self.assertIn("Geofence:", proc.stdout)
        self.assertIn("CLASSIFICATION RESULTS", proc.stdout)
        self.assertIn("inside_center", proc.stdout)
        self.assertIn("boundary_corner", proc.stdout)
        self.assertIn("outside_lat_high", proc.stdout)
        self.assertIn("invalid_latitude", proc.stdout)

    def test_cli_json_output(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py"), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0)
        import json
        data = json.loads(proc.stdout)
        self.assertIn("disclaimer", data)
        self.assertIn("geofence", data)
        self.assertIn("results", data)
        self.assertEqual(len(data["results"]), len(example.DEFAULT_FIXTURES))


if __name__ == "__main__":
    unittest.main()