# R15-T052 Verification Record

- **Python version:** `Python 3.14.6`
- **Branch:** `R15-T052` (branched from `student/2601010022`)
- **Check command:**
  ```sh
  python3 -m unittest discover -s 2-farm/lessons/4-migrate-your-plant-to-the-cloud/applied-labs/r15-t052 -p "test_*.py"
  ```

## Inputs & Expected vs Actual Results

| Case | Input | Expected | Actual | Status |
| :--- | :--- | :--- | :--- | :--- |
| Contract fixture | `[[[0, 255], [128, 64]]]` | shape `(1, 2, 2)`, `0 -> 0.0`, `255 -> 1.0`, `128 -> 128/255`, `64 -> 64/255` | shape `(1, 2, 2)`, `[[[0.0, 1.0], [0.5019607843137255, 0.25098039215686274]]]` | PASS |
| Smallest valid | `[[[0]]]`, `[[[255]]]` | shape `(1, 1, 1)`, `[[[0.0]]]`, `[[[1.0]]]` | `[[[0.0]]]`, `[[[1.0]]]` | PASS |
| Just outside boundary | `-1`, `-0.001`, `256`, `255.001` | `ValueError` | `ValueError` raised for all 4 | PASS |
| Invalid shapes/types | `[]`, `[[]]`, `[[[]]]`, jagged, `"128"`, `True` | `ValueError` | `ValueError` raised for all | PASS |

## Passing Test Run
```text
Ran 4 tests in 0.000s

OK
```

## Deliberately Wrong Expected Value Proof (Scratch Copy)
In a scratch copy (`scratch/r15-t052/test_example.py`), `self.assertEqual(out[0][0][1], 1.0)` was changed to `self.assertEqual(out[0][0][1], 0.5)`:
```text
FAIL: test_contract_fixture_preserves_shape_and_maps_endpoints (test_example.TestBatchNormalization.test_contract_fixture_preserves_shape_and_maps_endpoints)
AssertionError: 1.0 != 0.5
Ran 4 tests in 0.001s
FAILED (failures=1)
EXIT_CODE=1
```
