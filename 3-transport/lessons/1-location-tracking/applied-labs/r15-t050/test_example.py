"""Unit tests and executable checks for R15-T050 scenario assessment."""

import unittest

from example import classify_coordinate


class TestScenarioAssessment(unittest.TestCase):
    def test_contract_four_cases(self):
        self.assertEqual(classify_coordinate(15, 75), "inside")
        self.assertEqual(classify_coordinate(10, 70), "inside")
        self.assertEqual(classify_coordinate(21, 75), "outside")
        self.assertEqual(classify_coordinate(100, 75), "rejected")

    def test_q1_predict_boundary_output(self):
        # Q1: Predict output for (10, 70) under inclusive policy -> "inside"
        self.assertEqual(classify_coordinate(10, 70, inclusive=True), "inside")

    def test_q2_diagnose_invalid_latitude_failure(self):
        # Q2: Diagnose why (100, 75) is "rejected" instead of "outside":
        # latitude 100 violates [-90, 90] before geofence bounds are checked.
        self.assertEqual(classify_coordinate(100, 75), "rejected")
        self.assertEqual(classify_coordinate(-91, 75), "rejected")

    def test_q3_choose_boundary_policy_inclusive_vs_exclusive(self):
        # Q3: Exclusive policy treats border (10, 70) as "outside" while
        # interior point (15, 75) remains "inside".
        self.assertEqual(classify_coordinate(10, 70, inclusive=True), "inside")
        self.assertEqual(classify_coordinate(10, 70, inclusive=False), "outside")
        self.assertEqual(classify_coordinate(15, 75, inclusive=False), "inside")


if __name__ == "__main__":
    unittest.main()
