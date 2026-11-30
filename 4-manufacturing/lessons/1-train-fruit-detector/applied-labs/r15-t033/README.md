# R15-T033: Classification Evaluation — Invariant and State Trace

## How this example illustrates the lesson

In [Train a fruit quality detector](../../README.md), a binary classifier distinguishes positive fruit quality tags (e.g., `ripe = 1`) from negative tags (`unripe = 0`), recommends balanced classes, and reports *Precision* and *Recall* during evaluation.

This local example models binary evaluation over aligned `(y_true, y_pred)` sequences, records an explicit intermediate state trace at each sample, and makes the zero-denominator policy explicit:

- **Normal balanced fixture (`y_true = [1, 1, 0, 0]`, `y_pred = [1, 0, 1, 0]`):** produces `TP = 1`, `FN = 1`, `FP = 1`, `TN = 1`, `precision = 0.5`, and `recall = 0.5`.
- **Zero-denominator policy:** when `TP + FP == 0` (no positive predictions, e.g., `y_true = [1, 0, 1, 0]`, `y_pred = [0, 0, 0, 0]`), `precision` is defined as `0.0` (rather than failing with `ZeroDivisionError`), and `zero_denominator_triggered["precision"]` records `True`. Likewise, when `TP + FN == 0`, `recall` returns `0.0`.

## Intermediate state trace and invariants

`evaluate_binary_classifier` records a `trace` entry after every index `k` (`0 <= k < n`) containing `(y_true, y_pred)`, the cell outcome (`TP`, `FN`, `FP`, `TN`), `processed = k + 1`, and a snapshot of cumulative `counts`. `check_trace_invariants` verifies that:

1. `len(trace) == len(y_true) == len(y_pred)`.
2. At every step `k`, `tp + fn + fp + tn == k + 1`, with exactly one cell increasing by `1`.
3. `trace[-1]["counts"]` equals the final `confusion_matrix`.
4. `tp + fn` equals the count of `1`s in `y_true`, `tp + fp` equals the count of `1`s in `y_pred`, and `precision`/`recall` match the final counts under the zero-denominator policy.

## Where simplifications stop

- **Local simulated label fixtures only:** evaluates small hardcoded `{0, 1}` lists in Python 3 standard library without fruit images, Custom Vision APIs, GPUs, or probability-threshold sweeps (AP / PR curves).
- **No model-quality claims:** passing these checks verifies confusion-matrix arithmetic, trace invariants, and the zero-denominator policy only—not trained fruit-detector accuracy or real hardware behavior.

## Prerequisites and invocation

Requires **Python 3** (standard library only). Run from the repository root:

```sh
python3 4-manufacturing/lessons/1-train-fruit-detector/applied-labs/r15-t033/example.py
python3 -m unittest discover -s 4-manufacturing/lessons/1-train-fruit-detector/applied-labs/r15-t033 -p "test_*.py"
```

Expected unit-test result: `5` tests discovered and passing (`OK`, exit code `0`). An intentional wrong assertion fails with a non-zero exit code.
