# R15-T029: Sensor-Message Validation — Evaluation Experiment

## How this example illustrates the lesson

In [Check fruit quality from an IoT device](../../README.md), an IoT device captures images and submits inspection calls to a published classifier endpoint, tracking iterations and device outputs. When inspection readings or telemetry messages are collected across devices for monitoring or retraining, receivers must enforce a strict payload contract:

- Required fields: non-empty string `device_id`, finite numeric `timestamp`, and finite numeric `reading`.
- Ordering: accepted messages are sorted by `(timestamp, device_id)` even if delivered out of order (for example, `A` at time `2` then `1` is returned in order `1, 2`).
- Deduplication & rejection: duplicate `(device_id, timestamp)` pairs (such as a second `A/1`) and non-numeric readings (such as `"ripe"`) are rejected and reported with a structured error category.

## Controlled evaluation experiment (3 input sizes)

The experiment compares three controlled locally generated batch sizes—`10`, `100`, and `1000` JSON messages—each constructed with an identical 70% valid (out-of-order), 20% duplicate `(device_id, timestamp)`, and 10% string-reading mix:

- **Correctness metrics (asserted in tests):** `accepted_count` (`7`, `70`, `700`), `duplicate_count` (`2`, `20`, `200`), `invalid_reading_count` (`1`, `10`, `100`), `acceptance_rate` (`0.7`), and `ordered_and_unique` (`True`).
- **Trade-off metric (observed, machine-dependent):** `best_of_5_ms` and `relative_time_vs_smallest`. Correctness remains identical across all three sizes, while validation and `O(n log n)` timestamp-sorting runtime grows with input size.

## Where simplifications stop

- **Simulated JSON fixtures only:** uses locally generated JSON strings and the Python 3 standard library without camera hardware, Custom Vision APIs, network brokers, or databases.
- **No model-accuracy claims:** numeric `reading` values are synthetic; passing contract validation verifies schema, deduplication, and ordering only, not fruit-classification accuracy or cloud endpoint latency.
- **Machine-dependent timings:** unit tests assert exact correctness metrics and never assert on wall-clock timings.

## Prerequisites and invocation

Requires **Python 3** (standard library only). Run from the repository root:

```sh
python3 4-manufacturing/lessons/2-check-fruit-from-device/applied-labs/r15-t029/example.py
python3 -m unittest discover -s 4-manufacturing/lessons/2-check-fruit-from-device/applied-labs/r15-t029 -p "test_*.py"
```

Expected unit-test result: `6` tests discovered and passing (`OK`, exit code `0`). An intentional wrong assertion fails with a non-zero exit code.
