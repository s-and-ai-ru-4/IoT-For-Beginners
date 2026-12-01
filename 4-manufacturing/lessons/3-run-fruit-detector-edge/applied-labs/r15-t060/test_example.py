"""Tests for R15-T060 security-scenario rubric and expected-table comparison."""

import unittest

from example import (
    EXPECTED_RESULT_TABLE,
    FICTIONAL_SCENARIOS,
    check_scenario_direct,
    compare_direct_vs_table,
)


class TestEdgeSecurityRubric(unittest.TestCase):
    def test_complete_scenario_passes(self) -> None:
        self.assertEqual(check_scenario_direct(FICTIONAL_SCENARIOS[0]), "pass")

    def test_missing_asset_fails(self) -> None:
        self.assertEqual(check_scenario_direct(FICTIONAL_SCENARIOS[1]), "fail")

    def test_unrelated_control_flagged(self) -> None:
        self.assertEqual(check_scenario_direct(FICTIONAL_SCENARIOS[2]), "flag_for_review")

    def test_direct_matches_expected_table(self) -> None:
        rows = compare_direct_vs_table()
        self.assertEqual(len(rows), len(EXPECTED_RESULT_TABLE))
        for row in rows:
            self.assertTrue(row["match"], f"Mismatch for {row['id']}")


if __name__ == "__main__":
    unittest.main()
