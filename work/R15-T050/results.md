# R15-T050 Verification Record

- **Python version:** `Python 3.14.6`
- **Branch:** `R15-T050` (branched from `student/2601010022`)
- **Check command:**
  ```sh
  python3 -m unittest discover -s 3-transport/lessons/1-location-tracking/applied-labs/r15-t050 -p "test_*.py"
  ```

## Inputs & Expected vs Actual Results

| Case | Input | Expected | Actual | Status |
| :--- | :--- | :--- | :--- | :--- |
| Interior | `(15, 75)` | `inside` | `inside` | PASS |
| Boundary (inclusive) | `(10, 70), inclusive=True` | `inside` | `inside` | PASS |
| Boundary (exclusive) | `(10, 70), inclusive=False` | `outside` | `outside` | PASS |
| Outside | `(21, 75)` | `outside` | `outside` | PASS |
| Invalid latitude | `(100, 75)` | `rejected` | `rejected` | PASS |

## Passing Test Run
```text
Ran 4 tests in 0.000s

OK
```

## Deliberately Wrong Expected Value Proof (Scratch Copy)
In a scratch copy (`scratch/r15-t050/test_example.py`), `classify_coordinate(100, 75)` expected `"rejected"` was changed to `"outside"`:
```text
FAIL: test_contract_four_cases
AssertionError: 'rejected' != 'outside'
FAIL: test_q2_diagnose_invalid_latitude_failure
AssertionError: 'rejected' != 'outside'
Ran 4 tests in 0.000s
FAILED (failures=2)
EXIT_CODE=1
```
