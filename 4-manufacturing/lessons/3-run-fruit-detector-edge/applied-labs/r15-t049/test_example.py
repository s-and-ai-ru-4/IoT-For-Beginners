import json
import os
import subprocess
import sys
import unittest

from example import RECOVERY_INPUT, REQUIRED, SCENARIOS, check_all, check_scenario

HERE = os.path.dirname(os.path.abspath(__file__))


class TestScenarios(unittest.TestCase):
    def test_complete_scenario_passes(self):
        self.assertEqual(check_scenario(SCENARIOS[0])["status"], "pass")

    def test_scenario_without_asset_fails(self):
        result = check_scenario(SCENARIOS[1])
        self.assertEqual(result["status"], "fail")
        self.assertIn("missing or empty field: asset", result["reasons"])

    def test_unrelated_control_is_flagged_for_review(self):
        result = check_scenario(SCENARIOS[2])
        self.assertEqual(result["status"], "review")
        self.assertNotIn(result["status"], ("pass", "fail"))

    def test_each_missing_field_fails_and_names_the_field(self):
        for field in REQUIRED:
            with self.subTest(field=field):
                broken = dict(SCENARIOS[0])
                broken[field] = ""
                result = check_scenario(broken)
                self.assertEqual(result["status"], "fail")
                self.assertIn("missing or empty field: " + field, result["reasons"])

    def test_residual_risk_without_level_fails(self):
        broken = dict(SCENARIOS[0], residual_risk="unknown")
        self.assertEqual(check_scenario(broken)["status"], "fail")

    def test_unrecognised_threat_is_flagged_for_review(self):
        odd = dict(SCENARIOS[0], threat="solar flare hits the device")
        self.assertEqual(check_scenario(odd)["status"], "review")


class TestFailureAndRecovery(unittest.TestCase):
    def test_recovery_after_invalid_input(self):
        results = check_all(RECOVERY_INPUT)
        self.assertEqual([r["status"] for r in results], ["fail", "fail", "pass"])
        self.assertTrue(results[0]["reasons"])
        self.assertEqual(results[2]["name"], "model file tampering")

    def test_non_object_input_is_reported_not_raised(self):
        for bad in ("text", 42, None, [1, 2]):
            with self.subTest(bad=bad):
                self.assertEqual(check_scenario(bad)["status"], "fail")

    def test_empty_input(self):
        self.assertEqual(check_all([]), [])


class TestFreshProcess(unittest.TestCase):
    def test_exact_example_runs_in_fresh_process(self):
        result = subprocess.run(
            [sys.executable, os.path.join(HERE, "example.py")],
            capture_output=True, text=True, check=True,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        out = json.loads(result.stdout)
        self.assertEqual([r["status"] for r in out["scenario_results"]],
                         ["pass", "fail", "review"])
        self.assertEqual([r["status"] for r in out["recovery_results"]],
                         ["fail", "fail", "pass"])


if __name__ == "__main__":
    unittest.main()
