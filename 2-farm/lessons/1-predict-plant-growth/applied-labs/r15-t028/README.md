# R15-T028: Growing Degree Days (GDD) — Failure and Recovery Example

## How this example illustrates the lesson

In [Predict plant growth with IoT](../../README.md), temperature is measured in degrees Celsius (°C), compared against a crop's base threshold (`T_base`, such as `10°C` for corn/maize and strawberries), and aggregated daily using:

```text
GDD = max(0, (T_min + T_max) / 2 - T_base)
```

Each valid day's GDD is added to a running total to estimate crop progress toward maturity.

This local example models that daily aggregation step using small in-memory fixtures (simulated daily `(minimum, maximum)` summaries):

- **Normal fixture (`base = 10` °C):** days `(8, 16)`, `(12, 20)`, `(2, 8)` contribute `2.0`, `6.0`, `0.0` GDD and accumulate to `8.0`.
- **Boundary behavior:** when `(minimum + maximum) / 2 <= base` (for example `(2, 8)` or `(10, 10)` at `base = 10`), daily GDD is clamped to `0.0` because temperatures at or below the base threshold produce no growth.
- **Failure and recovery:** `daily_gdd` rejects `minimum > maximum` (`ValueError`), and `accumulate_gdd` catches validation errors per record (inverted bounds `(18, 12)`, missing `maximum: None`, missing keys, or non-numeric strings), records an explanatory error message, skips the corrupted record without altering the running sum, and recovers on the next valid input (`(12, 20)` -> `+6.0`, cumulative total `8.0`).

## Where simplifications stop

- **Simulated local inputs only:** operates on hardcoded Python tuples/dictionaries rather than real IoT temperature sensors, MQTT brokers, or `temperature.csv` telemetry logs.
- **Simplified GDD formula:** does not apply upper-temperature cutoffs (e.g., `T_max > 30°C`), pre-averaging `T_min` clamping, or Fahrenheit conversions (`GDD^F`).
- **Pre-summarized daily bounds:** assumes daily `(minimum, maximum)` values in °C are already computed; it does not handle raw timestamped streams, missing-day interpolation, sensor drift, or real hardware/cloud behavior.

## Prerequisites and invocation

Requires **Python 3** (standard library only). Run from the repository root:

```sh
python3 2-farm/lessons/1-predict-plant-growth/applied-labs/r15-t028/example.py
python3 -m unittest discover -s 2-farm/lessons/1-predict-plant-growth/applied-labs/r15-t028 -p "test_*.py"
```

Expected unit-test result: `5` tests discovered and passing (`OK`, exit code `0`). An intentional wrong assertion fails with a non-zero exit code.
