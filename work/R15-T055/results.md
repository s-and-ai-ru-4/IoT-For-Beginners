# R15-T055 Verification Record

- **Python version:** `Python 3.14.6`
- **Branch:** `R15-T055` (branched from `student/2601010022`)
- **Check command:**
  ```sh
  python3 -m unittest discover -s 2-farm/lessons/6-keep-your-plant-secure/applied-labs/r15-t055 -p "test_*.py"
  ```

## Inputs & Expected vs Actual Results

- **Fixture:**
  1. `{"device_id": "A", "timestamp": 2, "reading": 410}`
  2. `{"device_id": "A", "timestamp": 1, "reading": 405}`
  3. `{"device_id": "A", "timestamp": 1, "reading": 405}` (duplicate)
  4. `{"device_id": "A", "timestamp": 3, "reading": "420"}` (string reading)
- **Expected:** accepted timestamps `[1, 2]`, duplicates `[('A', 1)]`, rejected reasons `['duplicate_device_timestamp', 'non_numeric_reading']`, baseline == refactored.
- **Actual:** exact match on all assertions.

## Passing Test Run
```text
Ran 3 tests in 0.000s

OK
```

## Deliberately Wrong Expected Value Proof (Scratch Copy)
In a scratch copy (`scratch/r15-t055/test_example.py`), expected timestamps `[1, 2]` were changed to `[2, 1]`:
```text
FAIL: test_ordering_duplicate_reporting_and_string_rejection (test_example.TestMessageValidationRefactor.test_ordering_duplicate_reporting_and_string_rejection)
AssertionError: Lists differ: [1, 2] != [2, 1]
Ran 3 tests in 0.000s
FAILED (failures=1)
EXIT_CODE=1
```
