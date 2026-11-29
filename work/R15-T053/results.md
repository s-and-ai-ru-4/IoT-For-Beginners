# R15-T053 Verification Record

- **Python version:** `Python 3.14.6`
- **Branch:** `R15-T053` (branched from `student/2601010022`)
- **Check command:**
  ```sh
  python3 -m unittest discover -s 3-transport/lessons/3-visualize-location-data/applied-labs/r15-t053 -p "test_*.py"
  ```

## Inputs & Expected vs Actual Results

| Input `(lat, lon)` | Expected | Actual | Status |
| :--- | :--- | :--- | :--- |
| `(15, 75)` | `inside` | `inside` | PASS |
| `(10, 70)` | `inside` | `inside` | PASS |
| `(21, 75)` | `outside` | `outside` | PASS |
| `(100, 75)` | `rejected` | `rejected` | PASS |
| Custom callable stub `(15, 75)` | `stubbed` | `stubbed` | PASS |

## Passing Test Run
```text
Ran 3 tests in 0.000s

OK
```

## Deliberately Wrong Expected Value Proof (Scratch Copy)
In a scratch copy (`scratch/r15-t053/test_example.py`), `"outside"` was changed to `"inside"`:
```text
FAIL: test_contract_fixture_classifications (test_example.TestOfflineServiceAdapter.test_contract_fixture_classifications)
AssertionError: Lists differ: ['inside', 'inside', 'outside', 'rejected'] != ['inside', 'inside', 'inside', 'rejected']
Ran 3 tests in 0.000s
FAILED (failures=1)
EXIT_CODE=1
```
