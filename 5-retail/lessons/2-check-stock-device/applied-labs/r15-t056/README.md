# R15-T056: Sensor-Message Validation (Worked Example with Checks)

- **Student:** Aden Malik (`2601010009`)
- **Lesson:** [Check stock from an IoT device](../../README.md)

## Scope and Limitations

This local Python 3 standard-library example simulates stock-device telemetry validation (`device_id`, `timestamp`, numeric `reading`), timestamp ordering, and `(device_id, timestamp)` deduplication. It uses small local JSON fixtures and makes no claims about real camera hardware, Azure IoT Hub, or trained object-detector performance.

## Worked Input-to-Output Explanation

Input fixture (`WORKED_FIXTURE` in `example.py`):
1. `{"device_id": "A", "timestamp": 2, "reading": 14}` -> valid; staged.
2. `{"device_id": "A", "timestamp": 1, "reading": 12}` -> valid; staged.
3. `{"device_id": "A", "timestamp": 1, "reading": 12}` -> duplicate `(A, 1)`; recorded in `duplicates`.
4. `{"device_id": "A", "timestamp": 3, "reading": "bad"}` -> string `reading`; recorded in `rejected`.

After sorting accepted messages by `timestamp`, `accepted` returns `A` at timestamp `1` then `2`.

## Invocation

```bash
python3 5-retail/lessons/2-check-stock-device/applied-labs/r15-t056/example.py
python3 -m unittest discover -s 5-retail/lessons/2-check-stock-device/applied-labs/r15-t056 -p "test_*.py"
```
