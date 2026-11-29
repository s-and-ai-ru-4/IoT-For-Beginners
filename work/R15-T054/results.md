# R15-T054 Verification Record

- **Python version:** `Python 3.14.6`
- **Branch:** `R15-T054` (branched from `student/2601010022`)
- **Check command:**
  ```sh
  python3 -m unittest discover -s 3-transport/lessons/2-store-location-data/applied-labs/r15-t054 -p "test_*.py"
  ```

## Inputs & Expected vs Actual Results

- **Fixture:** `[(15, 75), (10, 70), (21, 75), (100, 75)]`
- **Expected classifications:** `['inside', 'inside', 'outside', 'rejected']`
- **Actual classifications:** `['inside', 'inside', 'outside', 'rejected']`
- **Expected summary:** `{'inside': 2, 'outside': 1, 'rejected': 1}`
- **Actual summary:** `{'inside': 2, 'outside': 1, 'rejected': 1}`
- **Trace invariants:** Verified `len(trace) == 4`, running counts sum to `step + 1` at each step, and `summary == trace[-1]["counts"]`.

## Passing Test Run
```text
Ran 3 tests in 0.000s

OK
```

## Deliberately Wrong Expected Value Proof (Scratch Copy)
In a scratch copy (`scratch/r15-t054/test_example.py`), `"inside": 2` was changed to `"inside": 3`:
```text
FAIL: test_contract_classifications (test_example.TestGeofenceTraceInvariants.test_contract_classifications)
AssertionError: {'inside': 2, 'outside': 1, 'rejected': 1} != {'inside': 3, 'outside': 1, 'rejected': 1}
Ran 3 tests in 0.000s
FAILED (failures=1)
EXIT_CODE=1
```
