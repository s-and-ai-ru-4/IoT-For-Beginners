"""Unit tests for the R15-T033 binary classification evaluation and state trace."""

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
    NO_POSITIVE_PRED_Y_PRED,
    NO_POSITIVE_PRED_Y_TRUE,
    NORMAL_Y_PRED,
    NORMAL_Y_TRUE,
    check_trace_invariants,
    evaluate_binary_classifier,
)


class ClassificationEvaluationTests(unittest.TestCase):
    """Verify confusion matrix, zero-denominator policy, state trace invariants, and CLI."""

    def test_normal_fixture_confusion_matrix_and_metrics(self) -> None:
        result = evaluate_binary_classifier(NORMAL_Y_TRUE, NORMAL_Y_PRED)
        self.assertEqual(
            result["confusion_matrix"],
            {"tp": 1, "fn": 1, "fp": 1, "tn": 1},
        )
        self.assertEqual(result["precision"], 0.5)
        self.assertEqual(result["recall"], 0.5)
        self.assertEqual(
            result["zero_denominator_triggered"],
            {"precision": False, "recall": False},
        )
        self.assertTrue(check_trace_invariants(result))

    def test_boundary_no_positive_predictions_and_no_actual_positives(self) -> None:
        no_pos_pred = evaluate_binary_classifier(
            NO_POSITIVE_PRED_Y_TRUE, NO_POSITIVE_PRED_Y_PRED
        )
        self.assertEqual(
            no_pos_pred["confusion_matrix"],
            {"tp": 0, "fn": 2, "fp": 0, "tn": 2},
        )
        self.assertEqual(no_pos_pred["precision"], 0.0)
        self.assertEqual(no_pos_pred["recall"], 0.0)
        self.assertTrue(no_pos_pred["zero_denominator_triggered"]["precision"])
        self.assertFalse(no_pos_pred["zero_denominator_triggered"]["recall"])
        self.assertTrue(check_trace_invariants(no_pos_pred))

        no_actual_pos = evaluate_binary_classifier([0, 0], [1, 0])
        self.assertEqual(no_actual_pos["precision"], 0.0)
        self.assertEqual(no_actual_pos["recall"], 0.0)
        self.assertTrue(no_actual_pos["zero_denominator_triggered"]["recall"])
        self.assertTrue(check_trace_invariants(no_actual_pos))

    def test_intermediate_trace_steps_and_broken_invariant_detection(self) -> None:
        result = evaluate_binary_classifier(NORMAL_Y_TRUE, NORMAL_Y_PRED)
        self.assertEqual(
            [step["outcome"] for step in result["trace"]],
            ["TP", "FN", "FP", "TN"],
        )
        self.assertEqual(
            [sum(step["counts"].values()) for step in result["trace"]],
            [1, 2, 3, 4],
        )
        self.assertEqual(result["trace"][-1]["counts"], result["confusion_matrix"])

        corrupted = json.loads(json.dumps(result))
        corrupted["confusion_matrix"]["tp"] = 2
        self.assertFalse(check_trace_invariants(corrupted))

    def test_failure_invalid_labels_empty_and_length_mismatch(self) -> None:
        with self.assertRaises(ValueError):
            evaluate_binary_classifier([], [])
        with self.assertRaises(ValueError):
            evaluate_binary_classifier([1, 0], [1])
        with self.assertRaises(ValueError):
            evaluate_binary_classifier([1, 2], [1, 0])
        with self.assertRaises(ValueError):
            evaluate_binary_classifier([True, False], [1, 0])

    def test_fresh_process_execution(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(completed.stdout)
        self.assertTrue(payload["simulation"])
        self.assertTrue(payload["normal_invariants_hold"])
        self.assertTrue(payload["no_positive_predictions_invariants_hold"])
        self.assertEqual(payload["normal"]["precision"], 0.5)
        self.assertEqual(payload["no_positive_predictions"]["precision"], 0.0)


if __name__ == "__main__":
    unittest.main()
