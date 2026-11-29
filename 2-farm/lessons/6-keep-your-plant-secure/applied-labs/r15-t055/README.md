# R15-T055: Refactor the Teaching Example

## How this example illustrates the lesson
In [6-keep-your-plant-secure](../../README.md), securing IoT telemetry requires rejecting malformed, spoofed, or replayed messages before downstream processing. This lab implements a local JSON telemetry validator, deduplicator, and timestamp sorter, then extracts message validation into a dedicated `validate_message` helper while proving identical behaviour before and after refactoring.

## Contract
- Validate JSON messages containing `device_id` (non-empty string), `timestamp` (numeric, non-bool), and `reading` (numeric, non-bool).
- Order accepted messages by `timestamp`.
- Reject and report duplicate `(device_id, timestamp)` pairs.
- Fixture behaviour:
  - Device `A` at times `2` then `1` is returned in order `[1, 2]`.
  - Duplicate `("A", 1)` is reported in `duplicates`.
  - String reading `"420"` is rejected with `non_numeric_reading`.

## Where simplifications stop
- **No cryptography or X.509 authentication:** Uses structural JSON checks and in-memory `(device_id, timestamp)` deduplication; does not verify TLS, X.509 certificates, or Azure IoT Hub keys.

## Run
```sh
python3 -m unittest discover -s 2-farm/lessons/6-keep-your-plant-secure/applied-labs/r15-t055 -p "test_*.py"
```
