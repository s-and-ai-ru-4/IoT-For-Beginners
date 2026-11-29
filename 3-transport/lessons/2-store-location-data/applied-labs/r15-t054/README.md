# R15-T054: Invariant and State Trace

## How this example illustrates the lesson
In [2-store-location-data](../../README.md), serverless code processes incoming GPS telemetry before storing it. When debugging or auditing a stream of location events, recording an intermediate state trace after each event lets you verify invariants between the processing steps and the final stored summary.

## Contract
- **Inclusive rectangular teaching geofence:** latitude `[10, 20]`, longitude `[70, 80]`.
- `(15, 75)` -> `inside`, `(10, 70)` -> `inside`, `(21, 75)` -> `outside`, `(100, 75)` -> `rejected`.
- **Model disclaimer:** This inclusive rectangle is **NOT** a spherical-distance model.

## Trace & Invariants Verified
1. Every input record appears once in order in `trace`.
2. At every step `k`, `inside + outside + rejected == k + 1`.
3. `classifications == [entry["status"] for entry in trace]` and `summary == trace[-1]["counts"]`.

## Where simplifications stop
- Operates on an in-memory Python sequence; does not connect to Azure IoT Hub, Azure Functions, or Azure Blob Storage.

## Run
```sh
python3 -m unittest discover -s 3-transport/lessons/2-store-location-data/applied-labs/r15-t054 -p "test_*.py"
```
