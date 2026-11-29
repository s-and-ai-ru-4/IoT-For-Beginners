# R15-T047: sensor-message validation (worked example with checks)

## Scope
A local example that validates JSON sensor messages (`device_id`, `timestamp`, numeric `reading`), orders accepted messages by timestamp and rejects duplicate device/timestamp pairs. The worked example below is executed as a regression test, so this explanation and the test cannot drift apart.

## Worked example: input to output
Four messages arrive in this order:

| # | Input | Outcome |
|---|-------|---------|
| 1 | `{"device_id": "A", "timestamp": 2, "reading": 20.5}` | accepted A/2 |
| 2 | `{"device_id": "A", "timestamp": 1, "reading": 19.0}` | accepted A/1 |
| 3 | `{"device_id": "A", "timestamp": 1, "reading": 19.0}` | rejected: duplicate A/1 |
| 4 | `{"device_id": "B", "timestamp": 3, "reading": "hot"}` | rejected: reading must be numeric |

Final result: accepted messages are returned ordered by timestamp, so A at times 2 then 1 comes back as 1, 2. The duplicate `A/1` is reported once, and the string reading is rejected.

## Files
- `example.py`: validation, ordering, duplicate detection and the `explain` trace.
- `test_example.py`: regression test for the exact worked example (including a fresh-process run), plus boundary and failure tests.
- `demo_wrong.py`: a deliberately wrong expectation, outside the `test_*.py` pattern, showing a wrong result fails with a non-zero exit.

## Prerequisites
Python 3 standard library and a local checkout. No device, model download, GPU, paid provider, credentials or network is needed.

## Run
From the repository root:

    python3 -m unittest discover -s 4-manufacturing/lessons/2-check-fruit-from-device/applied-labs/r15-t047 -p "test_*.py"

Print the worked example:

    python3 4-manufacturing/lessons/2-check-fruit-from-device/applied-labs/r15-t047/example.py

## Limitations
All inputs are small local simulated fixtures. This example does not establish real device behaviour, timing, network failures, cloud service behaviour or trained-model performance, and it makes no claim about them. It does not run fruit-quality inference.
