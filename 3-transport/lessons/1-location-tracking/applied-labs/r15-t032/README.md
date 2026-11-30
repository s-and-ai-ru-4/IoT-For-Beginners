# R15-T032: Geofence Membership — Compare Two Approaches

## How this example illustrates the lesson

In [Location tracking](../../README.md), coordinates are ordered as `(latitude, longitude)` in decimal degrees, where Earth latitudes span `[-90, 90]` and longitudes span `[-180, 180]`. A logistics system often checks whether a vehicle's reported GPS position falls inside a target delivery zone.

This local example models an inclusive rectangular teaching geofence covering `latitude [10, 20]` and `longitude [70, 80]`:

- `(15, 75)` is `inside` (interior point).
- `(10, 70)` and `(20, 80)` are `inside` (inclusive boundary corners).
- `(21, 75)` and `(15, 69)` are `outside`.
- Invalid coordinates such as latitude `100` or longitude `-181` are `rejected` (`ValueError`).

## Comparison of two approaches on identical inputs

`compare_approaches()` runs two independent calculations and cross-checks both against an explicit expected-result table (`EXPECTED_TABLE`) on the exact same 7 coordinate records:

1. **Direct interval check (`classify_geofence_direct`):** checks `10 <= lat <= 20` and `70 <= lon <= 80` after validating `lat in [-90, 90]` and `lon in [-180, 180]`.
2. **Independent midpoint-offset check (`classify_geofence_midpoint`):** checks `abs(lat - 15) <= 5` and `abs(lon - 75) <= 5` after the same range validation.
3. **Explicit expected-result table:** records the precomputed contract label (`inside`, `outside`, `rejected`) for each fixture coordinate.

Both implementations agree (`all_agree: True`) and match the expected-result table (`matches_expected_table: True`) on all 7 inputs.

## Where simplifications stop

- **Not a spherical-distance model:** this inclusive lat/lon rectangle is **not** a spherical-distance (great-circle / Haversine) or ellipsoidal (WGS84) model; degree-width east-west shrinks with `cos(latitude)` away from the equator, and antimeridian wraparound at `±180°` is not modeled.
- **Local simulated coordinates only:** operates on small hardcoded `(latitude, longitude)` records rather than UART/NMEA GPS sentences, real GPS hardware, cellular networks, or cloud mapping services.

## Prerequisites and invocation

Requires **Python 3** (standard library only). Run from the repository root:

```sh
python3 3-transport/lessons/1-location-tracking/applied-labs/r15-t032/example.py
python3 -m unittest discover -s 3-transport/lessons/1-location-tracking/applied-labs/r15-t032 -p "test_*.py"
```

Expected unit-test result: `5` tests discovered and passing (`OK`, exit code `0`). An intentional wrong assertion fails with a non-zero exit code.
