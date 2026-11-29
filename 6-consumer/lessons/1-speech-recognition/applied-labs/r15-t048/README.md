# R15-T048: sensor-message validation (evaluation experiment)

## Scope
A local experiment that runs the sensor-message validator (`device_id`, `timestamp`, numeric `reading`; accepted messages ordered by timestamp; duplicate device/timestamp pairs rejected) on three controlled input sizes: 10, 100 and 1000 messages.

## What is measured
- **Correctness (exact, asserted by tests):** accepted count, duplicate count, string-reading rejections, and that accepted messages are ordered by timestamp. Each generated fixture contains `n - 2` unique messages in descending timestamp order, one duplicate and one string reading, so the expected counts are `n - 2`, 1 and 1.
- **Trade-off (observed, not asserted):** best-of-5 wall-clock time per size and the slowdown relative to the smallest size. Timings vary between machines and runs, so the tests never assert on them. See `work/R15-T048/experiment-results.json` for the values from one run.

## Observed trade-off
Correctness is identical at all three sizes. Processing time grows with input size, as expected for validating every message and then sorting the accepted ones. The experiment shows how this simple validator scales on one machine; it is not a benchmark.

## Files
- `example.py`: validator, deterministic fixture generator and experiment runner.
- `test_example.py`: contract, boundary, failure and experiment-correctness tests, including a fresh-process run.
- `demo_wrong.py`: a deliberately wrong expected count, outside the `test_*.py` pattern, showing a wrong result fails with a non-zero exit.

## Prerequisites
Python 3 standard library and a local checkout. No device, model download, GPU, paid provider, credentials or network is needed.

## Run
From the repository root:

    python3 -m unittest discover -s 6-consumer/lessons/1-speech-recognition/applied-labs/r15-t048 -p "test_*.py"

Print the experiment:

    python3 6-consumer/lessons/1-speech-recognition/applied-labs/r15-t048/example.py

## Limitations
All messages are small locally generated simulated fixtures. The timings describe this validator on one machine only. This experiment makes no claim about real-world speech-recognition model accuracy, real device behaviour, network failures or cloud service behaviour.
