"""Local binary classification evaluation with state trace and invariants (R15-T033).

Computes confusion matrix (TP, FN, FP, TN), precision, and recall over small
local binary {0, 1} label fixtures using the Python 3 standard library only,
recording intermediate state after each sample and applying an explicit
zero-denominator policy (0.0 when TP + FP == 0 or TP + FN == 0).
"""

from __future__ import annotations

import json
from typing import Any, Sequence

NORMAL_Y_TRUE: list[int] = [1, 1, 0, 0]
NORMAL_Y_PRED: list[int] = [1, 0, 1, 0]

NO_POSITIVE_PRED_Y_TRUE: list[int] = [1, 0, 1, 0]
NO_POSITIVE_PRED_Y_PRED: list[int] = [0, 0, 0, 0]


def _validate_labels(values: Sequence[Any], name: str) -> list[int]:
    """Validate that values is a non-empty sequence of binary 0/1 integers (not bool)."""
    if not isinstance(values, (list, tuple)) or len(values) == 0:
        raise ValueError(f"{name} must be a non-empty list or tuple of 0/1 labels.")
    validated: list[int] = []
    for idx, val in enumerate(values):
        if isinstance(val, bool) or not isinstance(val, int) or val not in (0, 1):
            raise ValueError(
                f"{name}[{idx}] must be integer 0 or 1, got {val!r} ({type(val).__name__})."
            )
        validated.append(val)
    return validated


def _classify_pair(true_label: int, pred_label: int) -> str:
    """Map one (y_true, y_pred) pair to TP, FN, FP, or TN."""
    if true_label == 1 and pred_label == 1:
        return "TP"
    if true_label == 1 and pred_label == 0:
        return "FN"
    if true_label == 0 and pred_label == 1:
        return "FP"
    return "TN"


def evaluate_binary_classifier(
    y_true: Sequence[Any],
    y_pred: Sequence[Any],
) -> dict[str, Any]:
    """Evaluate binary labels step-by-step, recording intermediate counts and metrics.

    Zero-denominator policy:
      - precision = TP / (TP + FP) if (TP + FP) > 0 else 0.0
      - recall    = TP / (TP + FN) if (TP + FN) > 0 else 0.0
    """
    true_labels = _validate_labels(y_true, "y_true")
    pred_labels = _validate_labels(y_pred, "y_pred")
    if len(true_labels) != len(pred_labels):
        raise ValueError(
            f"Length mismatch: y_true has {len(true_labels)} items, "
            f"y_pred has {len(pred_labels)} items."
        )

    counts = {"tp": 0, "fn": 0, "fp": 0, "tn": 0}
    trace: list[dict[str, Any]] = []

    for step, (t_val, p_val) in enumerate(zip(true_labels, pred_labels)):
        outcome = _classify_pair(t_val, p_val)
        counts[outcome.lower()] += 1
        trace.append(
            {
                "step": step,
                "y_true": t_val,
                "y_pred": p_val,
                "outcome": outcome,
                "processed": step + 1,
                "counts": dict(counts),
            }
        )

    pred_positives = counts["tp"] + counts["fp"]
    actual_positives = counts["tp"] + counts["fn"]

    precision_zero_denom = pred_positives == 0
    recall_zero_denom = actual_positives == 0

    precision = 0.0 if precision_zero_denom else counts["tp"] / pred_positives
    recall = 0.0 if recall_zero_denom else counts["tp"] / actual_positives

    return {
        "y_true": true_labels,
        "y_pred": pred_labels,
        "confusion_matrix": dict(counts),
        "precision": precision,
        "recall": recall,
        "zero_denominator_policy": "return 0.0 when denominator is 0",
        "zero_denominator_triggered": {
            "precision": precision_zero_denom,
            "recall": recall_zero_denom,
        },
        "trace": trace,
    }


def check_trace_invariants(result: dict[str, Any]) -> bool:
    """Verify invariants linking intermediate trace states to the final output."""
    y_true = result["y_true"]
    y_pred = result["y_pred"]
    trace = result["trace"]
    cm = result["confusion_matrix"]

    if len(trace) != len(y_true) or len(trace) != len(y_pred):
        return False

    prev_counts = {"tp": 0, "fn": 0, "fp": 0, "tn": 0}
    for idx, entry in enumerate(trace):
        counts = entry["counts"]
        if entry["step"] != idx or entry["processed"] != idx + 1:
            return False
        if sum(counts.values()) != idx + 1:
            return False
        expected_key = _classify_pair(y_true[idx], y_pred[idx]).lower()
        for key in ("tp", "fn", "fp", "tn"):
            delta = 1 if key == expected_key else 0
            if counts[key] != prev_counts[key] + delta:
                return False
        prev_counts = counts

    if trace[-1]["counts"] != cm:
        return False
    if cm["tp"] + cm["fn"] != sum(1 for y in y_true if y == 1):
        return False
    if cm["tp"] + cm["fp"] != sum(1 for y in y_pred if y == 1):
        return False

    pred_pos = cm["tp"] + cm["fp"]
    actual_pos = cm["tp"] + cm["fn"]
    expected_prec = 0.0 if pred_pos == 0 else cm["tp"] / pred_pos
    expected_rec = 0.0 if actual_pos == 0 else cm["tp"] / actual_pos
    return result["precision"] == expected_prec and result["recall"] == expected_rec


def run_demo() -> dict[str, Any]:
    """Run normal and zero-denominator boundary scenarios locally."""
    normal = evaluate_binary_classifier(NORMAL_Y_TRUE, NORMAL_Y_PRED)
    zero_pred = evaluate_binary_classifier(
        NO_POSITIVE_PRED_Y_TRUE, NO_POSITIVE_PRED_Y_PRED
    )
    return {
        "simulation": True,
        "normal": normal,
        "normal_invariants_hold": check_trace_invariants(normal),
        "no_positive_predictions": zero_pred,
        "no_positive_predictions_invariants_hold": check_trace_invariants(zero_pred),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
