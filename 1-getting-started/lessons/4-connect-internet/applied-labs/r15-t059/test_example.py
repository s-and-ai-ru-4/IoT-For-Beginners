"""Executable checks for R15-T059 scenario assessment questions."""

import unittest

from example import ASSESSMENT_FIXTURE, process_messages


class TestScenarioAssessment(unittest.TestCase):
    def test_q1_predict_output_ordering(self) -> None:
        """Q1 (Predict output): A at times 2 then 1 returns in order 1, 2."""
        res = process_messages(ASSESSMENT_FIXTURE)
        self.assertEqual([m["timestamp"] for m in res["accepted"]], [1, 2])

    def test_q2_diagnose_failure_string_reading_and_duplicate(self) -> None:
        """Q2 (Diagnose failure): duplicate A/1 is reported and string reading is rejected."""
        res = process_messages(ASSESSMENT_FIXTURE)
        self.assertEqual(len(res["duplicates"]), 1)
        self.assertEqual(res["duplicates"][0]["device_id"], "A")
        self.assertEqual(res["duplicates"][0]["timestamp"], 1)
        self.assertEqual(len(res["rejected"]), 1)
        self.assertIn("reading", res["rejected"][0]["reason"])

    def test_q3_boundary_policy_bool_rejected(self) -> None:
        """Q3 (Boundary policy): boolean reading is rejected rather than coerced to 0/1."""
        res = process_messages(['{"device_id": "A", "timestamp": 1, "reading": true}'])
        self.assertEqual(res["accepted"], [])
        self.assertEqual(len(res["rejected"]), 1)


if __name__ == "__main__":
    unittest.main()
