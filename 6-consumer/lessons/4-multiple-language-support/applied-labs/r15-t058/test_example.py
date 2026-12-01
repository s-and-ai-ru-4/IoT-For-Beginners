"""Tests for R15-T058 security-scenario rubric checker."""

import unittest

from example import FICTIONAL_SCENARIOS, check_scenario, run_failure_and_recovery_demo


class TestSecurityScenarioRubric(unittest.TestCase):
    def test_complete_scenario_passes(self) -> None:
        res = check_scenario(FICTIONAL_SCENARIOS[0])
        self.assertEqual(res["status"], "pass")
        self.assertEqual(res["errors"], [])

    def test_missing_asset_fails(self) -> None:
        res = check_scenario(FICTIONAL_SCENARIOS[1])
        self.assertEqual(res["status"], "fail")
        self.assertTrue(any("asset" in err for err in res["errors"]))

    def test_unrelated_control_flagged_for_review(self) -> None:
        res = check_scenario(FICTIONAL_SCENARIOS[2])
        self.assertEqual(res["status"], "flag_for_review")
        self.assertTrue(len(res["flags"]) > 0)

    def test_failure_and_recovery_sequence(self) -> None:
        demo = run_failure_and_recovery_demo()
        self.assertEqual(demo["failure_case"]["result"]["status"], "fail")
        self.assertEqual(demo["recovery_case"]["result"]["status"], "pass")


if __name__ == "__main__":
    unittest.main()
