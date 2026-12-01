# R15-T059: Sensor-Message Validation (Scenario Assessment)

- **Student:** Aden Malik (`2601010009`)
- **Lesson:** [Connect your device to the Internet](../../README.md)

## Scope and Limitations

This local Python 3 standard-library example simulates JSON telemetry validation (`device_id`, `timestamp`, numeric `reading`), timestamp ordering, and `(device_id, timestamp)` deduplication. It makes no claims about real MQTT brokers, network latency, or physical IoT hardware.

## Applied Assessment Questions

1. **Predict an output:** Given `A` at timestamps `2` then `1`, what order does `accepted` return?
   - **Answer & Rationale:** `[1, 2]`, because `process_messages` sorts accepted records by `(timestamp, device_id)`.
   - **Executable check:** `test_q1_predict_output_ordering` in `test_example.py`.
2. **Diagnose a failure:** Why does `{"device_id": "A", "timestamp": 3, "reading": "23.0"}` fail while the second `A/1` goes to `duplicates`?
   - **Answer & Rationale:** `"23.0"` is a string (`str`), which fails `_is_finite_number`, whereas the second `A/1` is structurally valid but collides in `seen`.
   - **Executable check:** `test_q2_diagnose_failure_string_reading_and_duplicate` in `test_example.py`.
3. **Choose a boundary policy:** Should boolean `reading: true` be coerced to `1` or rejected?
   - **Answer & Rationale:** Rejected, because `bool` is a subclass of `int` in Python and coercing booleans masks type errors in sensor payloads.
   - **Executable check:** `test_q3_boundary_policy_bool_rejected` in `test_example.py`.

## Invocation

```bash
python3 1-getting-started/lessons/4-connect-internet/applied-labs/r15-t059/example.py
python3 -m unittest discover -s 1-getting-started/lessons/4-connect-internet/applied-labs/r15-t059 -p "test_*.py"
```
