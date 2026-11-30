# Verification Evidence — R15-T043

> Simulation notice: This inclusive rectangular fixture (latitude [10, 20], longitude [70, 80]) is a flat bounding-box teaching example and is NOT a spherical-distance model.

> Note: Keep `work/R15-T043/` out of any later upstream PR.

## Tool Versions
- Python: `3.14.7`
- Git: `git version 2.54.0 (Apple Git-157)`
- Platform: `macOS-27.2.1-arm64-arm-64bit-Mach-O`

## Inputs, Expected vs. Actual Results

| Label | Input `(lat, lon)` | Expected | Direct (Actual) | Independent (Actual) | Agree |
| --- | --- | --- | --- | --- | --- |
| `interior_center` | `(15.0, 75.0)` | `inside` | `inside` | `inside` | `True` |
| `boundary_sw` | `(10.0, 70.0)` | `inside` | `inside` | `inside` | `True` |
| `boundary_ne` | `(20.0, 80.0)` | `inside` | `inside` | `inside` | `True` |
| `outside_north` | `(21.0, 75.0)` | `outside` | `outside` | `outside` | `True` |
| `outside_west` | `(15.0, 69.5)` | `outside` | `outside` | `outside` | `True` |
| `invalid_lat_100` | `(100.0, 75.0)` | `rejected` | `rejected` | `rejected` | `True` |

## Check Runs
- `unittest`: `8` tests passed (exit code `0`)
- `example.py --json`: exit code `0`
- Deliberate wrong-result check: exited non-zero as expected (exit code `1`)

```text
test_cli_runs_cleanly_in_fresh_process (test_example.RectangularGeofenceTests.test_cli_runs_cleanly_in_fresh_process) ... ok
test_compare_approaches_agrees_with_expected_table (test_example.RectangularGeofenceTests.test_compare_approaches_agrees_with_expected_table) ... ok
test_deliberate_wrong_result_fails_verification (test_example.RectangularGeofenceTests.test_deliberate_wrong_result_fails_verification) ... ok
test_disclaimer_states_non_spherical_model (test_example.RectangularGeofenceTests.test_disclaimer_states_non_spherical_model) ... ok
test_inclusive_boundary_10_70 (test_example.RectangularGeofenceTests.test_inclusive_boundary_10_70) ... ok
test_inside_point_15_75 (test_example.RectangularGeofenceTests.test_inside_point_15_75) ... ok
test_invalid_latitude_100_is_rejected (test_example.RectangularGeofenceTests.test_invalid_latitude_100_is_rejected) ... ok
test_outside_point_21_75 (test_example.RectangularGeofenceTests.test_outside_point_21_75) ... ok

----------------------------------------------------------------------
Ran 8 tests in 0.029s

OK
```
