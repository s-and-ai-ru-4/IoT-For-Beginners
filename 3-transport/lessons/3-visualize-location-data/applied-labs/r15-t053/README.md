# R15-T053: Offline Service Adapter

## How this example illustrates the lesson
In [3-visualize-location-data](../../README.md), client code fetches stored GPS data and calls a cloud mapping service (Azure Maps). To test classification logic deterministically offline, this lab places the external dependency behind a callable interface (`GeofenceService = Callable[[Number, Number], str]`) and supplies a local mock adapter (`mock_geofence_service`).

## Contract
- **Inclusive rectangular teaching geofence:** latitude `[10, 20]`, longitude `[70, 80]`.
- `(15, 75)` -> `inside`
- `(10, 70)` -> `inside` (inclusive boundary)
- `(21, 75)` -> `outside`
- `(100, 75)` -> `rejected` (latitude outside valid `[-90, 90]` range)
- **Model disclaimer:** This inclusive rectangle is **NOT** a spherical-distance model.

## What the mock does NOT establish
The deterministic local mock adapter (`mock_geofence_service`) does **not** verify real cloud service behaviour, including:
- Network latency, timeouts, retries, or HTTP error codes
- Azure Maps subscription-key authentication or CORS configuration
- Cloud storage blob listing/parsing or GeoJSON rendering in a browser
- Geodesic / spherical-distance geofencing on a curved Earth

## Run
```sh
python3 -m unittest discover -s 3-transport/lessons/3-visualize-location-data/applied-labs/r15-t053 -p "test_*.py"
```
