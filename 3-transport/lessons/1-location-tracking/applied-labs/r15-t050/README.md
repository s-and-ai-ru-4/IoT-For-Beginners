# R15-T050: Scenario Assessment

## How this example illustrates the lesson
In [1-location-tracking](../../README.md), GPS coordinates (`lat`, `lon`) are decoded from sensor telemetry to track vehicle locations. This lab applies coordinate validation and rectangular geofence classification (`lat` in `[10, 20]`, `lon` in `[70, 80]`) and pairs three scenario questions with executable `unittest` checks.

## Contract
- Inclusive rectangular teaching geofence: latitude `[10, 20]`, longitude `[70, 80]`.
- `(15, 75)` -> `inside`, `(10, 70)` -> `inside`, `(21, 75)` -> `outside`, `(100, 75)` -> `rejected`.
- **Model disclaimer:** This inclusive rectangle is **NOT** a spherical-distance model.

## Applied Assessment Questions & Rationales

1. **Predict an output:** What does `classify_coordinate(10, 70, inclusive=True)` return?
   - **Answer:** `"inside"`.
   - **Rationale:** Under the inclusive policy (`<=` and `>=`), `10` equals `LAT_MIN` and `70` equals `LON_MIN`, so the corner point satisfies both bounds.
   - **Executable check:** `TestScenarioAssessment.test_q1_predict_boundary_output`.

2. **Diagnose a failure:** Why does `(100, 75)` return `"rejected"` rather than `"outside"`?
   - **Answer:** Latitude `100` is outside the valid Earth latitude range `[-90, 90]`.
   - **Rationale:** Input validation runs before geofence membership, so physically impossible coordinates are rejected instead of being treated as valid `"outside"` positions.
   - **Executable check:** `TestScenarioAssessment.test_q2_diagnose_invalid_latitude_failure`.

3. **Choose a boundary policy (inclusive vs exclusive):** If operations require border points like `(10, 70)` to be treated as `"outside"` (strictly interior geofence), which policy should be used?
   - **Answer:** `inclusive=False` (strict inequalities `<` and `>`).
   - **Rationale:** Switching to `inclusive=False` reclassifies `(10, 70)` as `"outside"` while keeping strictly interior points like `(15, 75)` as `"inside"`.
   - **Executable check:** `TestScenarioAssessment.test_q3_choose_boundary_policy_inclusive_vs_exclusive`.

## Where simplifications stop
- Operates on synthetic `(lat, lon)` tuples in Python; does not read NMEA sentences from GPS hardware, and the rectangle is **not** a spherical-distance model.

## Run
```sh
python3 -m unittest discover -s 3-transport/lessons/1-location-tracking/applied-labs/r15-t050 -p "test_*.py"
```
