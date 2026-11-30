"""Unit tests for the R15-T030 security-scenario rubric assessment lab."""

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
    SCENARIOS,
    check_applied_questions,
    evaluate_all,
    evaluate_scenario,
)


class SecurityScenarioRubricTests(unittest.TestCase):
    """Verify structural rubric verdicts, boundary policy, applied questions, and CLI."""

    def test_three_fictional_scenarios_pass_fail_and_review(self) -> None:
        summary = evaluate_all(SCENARIOS)
        statuses = {item["id"]: item["status"] for item in summary["results"]}
        self.assertEqual(statuses["spoken-feedback-ssml-complete"], "pass")
        self.assertEqual(statuses["timer-endpoint-missing-asset"], "fail")
        self.assertEqual(statuses["voice-impersonation-unrelated-control"], "review")
        self.assertEqual(summary["counts"], {"pass": 1, "fail": 1, "review": 1})

    def test_missing_asset_reports_asset_field(self) -> None:
        result = evaluate_scenario(SCENARIOS[1])
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["missing_fields"], ["asset"])
        self.assertIn("asset", result["reason"])

    def test_boundary_unrelated_policy_review_vs_fail_and_invalid_policy(self) -> None:
        self.assertEqual(
            evaluate_scenario(SCENARIOS[2], unrelated_policy="review")["status"],
            "review",
        )
        self.assertEqual(
            evaluate_scenario(SCENARIOS[2], unrelated_policy="fail")["status"],
            "fail",
        )
        with self.assertRaises(ValueError):
            evaluate_scenario(SCENARIOS[2], unrelated_policy="ignore")

    def test_failure_non_mapping_and_whitespace_fields(self) -> None:
        self.assertEqual(evaluate_scenario("not-a-dict")["status"], "fail")
        blank_risk = {
            "id": "blank-risk",
            "asset": "Speaker",
            "threat": "SSML injection",
            "control": "Escape XML tags",
            "residual_risk": "   ",
        }
        res = evaluate_scenario(blank_risk)
        self.assertEqual(res["status"], "fail")
        self.assertEqual(res["missing_fields"], ["residual_risk"])

    def test_three_applied_questions_executable_checks(self) -> None:
        questions = check_applied_questions()
        self.assertEqual(len(questions), 3)
        for item in questions:
            self.assertTrue(item["passed"], msg=f"{item['id']} failed: {item}")

    def test_fresh_process_execution(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(completed.stdout)
        self.assertTrue(payload["simulation"])
        self.assertEqual(
            payload["evaluation"]["counts"], {"pass": 1, "fail": 1, "review": 1}
        )
        self.assertTrue(all(q["passed"] for q in payload["applied_questions"]))


if __name__ == "__main__":
    unittest.main()
