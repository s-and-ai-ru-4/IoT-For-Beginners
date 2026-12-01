# Applied Lab R15-T043: Rectangular Geofence Comparison

> **Simulation notice:** This local teaching fixture implements an **inclusive rectangular bounding box** (`latitude [10, 20]`, `longitude [70, 80]`). It is **not** a spherical-distance model, does not connect to Azure Maps or IoT Hub, and makes no claims about real GPS hardware or cloud-service latency/behavior.

## How This Connects to Lesson 3.4 (Geofences)

* **Coordinate order:** In [Lesson 3.4](../../README.md#define-a-geofence), GeoJSON `Polygon` coordinates use `[longitude, latitude]` order, whereas telemetry payloads and queries pass `lat` and `lon` explicitly. This fixture stores records as named `(lat, lon)` fields so coordinate order is explicit.
* **Inclusive boundary semantics:** Whereas Azure Maps uses a `searchBuffer` (0–500 m) and signed distance to a polygon edge, this local fixture models a strict inclusive rectangle (`10 <= lat <= 20` and `70 <= lon <= 80`) where edge/corner coordinates such as `(10, 70)` classify as `inside`.
* **Where simplifications stop:** A flat latitude/longitude box ignores Earth curvature, geodesic distance, arbitrary non-axis-aligned polygons, and GPS noise/search buffers covered in the main lesson.

## Prerequisites

* Python 3 standard library only (no external packages, downloads, credentials, or devices).

## Exact Invocation

From the repository root:

```sh
python3 3-transport/lessons/4-geofences/applied-labs/r15-t043/example.py
```

Run the unit tests in a fresh process:

```sh
python3 -m unittest discover -s 3-transport/lessons/4-geofences/applied-labs/r15-t043 -p "test_*.py"
```

## Two Compared Approaches (Identical Inputs)

1. **Direct bounds check (`classify_direct`):** Validates finite WGS84 coordinates (`lat` in `[-90, 90]`, `lon` in `[-180, 180]`) and checks `10 <= lat <= 20` and `70 <= lon <= 80`.
2. **Independent center/half-span check (`classify_independent`) + expected table (`EXPECTED_RESULTS_TABLE`):** Validates coordinates and checks `|lat - 15| <= 5` and `|lon - 75| <= 5`, verifying agreement across both calculations and the explicit expected-result table.

## Fixture & Expected Output

| Label | Input `(lat, lon)` | Direct | Independent | Expected |
| --- | --- | --- | --- | --- |
| `interior_center` | `(15.0, 75.0)` | `inside` | `inside` | `inside` |
| `boundary_sw` | `(10.0, 70.0)` | `inside` | `inside` | `inside` |
| `boundary_ne` | `(20.0, 80.0)` | `inside` | `inside` | `inside` |
| `outside_north` | `(21.0, 75.0)` | `outside` | `outside` | `outside` |
| `outside_west` | `(15.0, 69.5)` | `outside` | `outside` | `outside` |
| `invalid_lat_100` | `(100.0, 75.0)` | `rejected` | `rejected` | `rejected` |
