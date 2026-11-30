import copy
import unittest

from example import SCENARIOS, evaluate_baseline, evaluate_scenario


class ScenarioRubricTests(unittest.TestCase):
    def test_complete_scenarios_pass(self):
        self.assertEqual(len(SCENARIOS), 3)
        for scenario in SCENARIOS:
            with self.subTest(section=scenario["section"]):
                self.assertEqual(evaluate_scenario(scenario), {"ok": True, "errors": [], "review": []})

    def test_missing_asset_fails(self):
        scenario = copy.deepcopy(SCENARIOS[0])
        del scenario["asset"]
        self.assertFalse(evaluate_scenario(scenario)["ok"])
        self.assertIn("missing or empty asset", evaluate_scenario(scenario)["errors"])

    def test_unrelated_control_is_flagged_for_review(self):
        scenario = copy.deepcopy(SCENARIOS[0])
        scenario["mitigates"] = ["different-threat"]
        result = evaluate_scenario(scenario)
        self.assertTrue(result["ok"])
        self.assertEqual(len(result["review"]), 1)

    def test_extracted_checker_matches_baseline_fixture_contract(self):
        fixtures = [*SCENARIOS, {**SCENARIOS[0], "asset": ""},
                    {**SCENARIOS[1], "mitigates": ["other"]}]
        for fixture in fixtures:
            with self.subTest(fixture=fixture["section"]):
                self.assertEqual(evaluate_scenario(fixture), evaluate_baseline(fixture))


if __name__ == "__main__":
    unittest.main()
