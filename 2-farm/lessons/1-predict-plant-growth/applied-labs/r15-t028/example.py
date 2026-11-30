"""Local Growing Degree Days (GDD) calculation with failure and recovery (R15-T028).

Simulates daily GDD computation locally using small in-memory fixtures and the
Python 3 standard library only. Does not connect to real sensors, MQTT brokers,
or cloud services.
"""

from __future__ import annotations

import json
import math
from numbers import Real
from typing import Any, Mapping, Sequence

DEFAULT_BASE_TEMP_C = 10.0

NORMAL_FIXTURE: list[tuple[float, float]] = [
    (8, 16),
    (12, 20),
    (2, 8),
]

RECOVERY_FIXTURE: list[dict[str, Any]] = [
    {"day": "2026-05-01", "minimum": 8, "maximum": 16},
    {"day": "2026-05-02", "minimum": 18, "maximum": 12},
    {"day": "2026-05-03", "minimum": 10, "maximum": None},
    {"day": "2026-05-04", "minimum": 12, "maximum": 20},
]


def _validate_temperature(value: Any, label: str) -> float:
    """Validate that a temperature or base value is a finite real number."""
    if value is None:
        raise ValueError(f"Missing {label} temperature value.")
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(
            f"Invalid {label} temperature {value!r}: expected a real number, "
            f"got {type(value).__name__}."
        )
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"Invalid {label} temperature {value!r}: must be finite.")
    return numeric


def _extract_min_max(record: Any) -> tuple[float, float, Any]:
    """Parse a daily record from a mapping or 2-element sequence."""
    if isinstance(record, Mapping):
        if "minimum" not in record:
            raise ValueError("Missing required field 'minimum'.")
        if "maximum" not in record:
            raise ValueError("Missing required field 'maximum'.")
        minimum = _validate_temperature(record["minimum"], "minimum")
        maximum = _validate_temperature(record["maximum"], "maximum")
        return minimum, maximum, record.get("day")

    if isinstance(record, (tuple, list)):
        if len(record) != 2:
            raise ValueError(
                f"Expected a (minimum, maximum) pair of length 2, got length {len(record)}."
            )
        minimum = _validate_temperature(record[0], "minimum")
        maximum = _validate_temperature(record[1], "maximum")
        return minimum, maximum, None

    raise ValueError(
        f"Unsupported record type {type(record).__name__}: expected mapping or (minimum, maximum) pair."
    )


def daily_gdd(
    minimum: float,
    maximum: float,
    base: float = DEFAULT_BASE_TEMP_C,
) -> float:
    """Compute max(0, (minimum + maximum) / 2 - base) for one day in Celsius.

    Raises ValueError if inputs are non-numeric, non-finite, or minimum > maximum.
    """
    t_min = _validate_temperature(minimum, "minimum")
    t_max = _validate_temperature(maximum, "maximum")
    t_base = _validate_temperature(base, "base")

    if t_min > t_max:
        raise ValueError(
            f"Invalid temperature range: minimum ({t_min}) exceeds maximum ({t_max})."
        )

    return max(0.0, (t_min + t_max) / 2.0 - t_base)


def accumulate_gdd(
    records: Sequence[Any],
    base: float = DEFAULT_BASE_TEMP_C,
) -> dict[str, Any]:
    """Accumulate daily GDD over records, recording invalid entries and recovering on valid ones."""
    t_base = _validate_temperature(base, "base")
    accepted: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    total_gdd = 0.0

    for index, record in enumerate(records):
        try:
            t_min, t_max, day = _extract_min_max(record)
            gdd = daily_gdd(t_min, t_max, base=t_base)
        except ValueError as exc:
            entry: dict[str, Any] = {
                "index": index,
                "record": record,
                "error": str(exc),
            }
            errors.append(entry)
            continue

        total_gdd += gdd
        accepted_entry: dict[str, Any] = {
            "index": index,
            "minimum": t_min,
            "maximum": t_max,
            "gdd": gdd,
            "cumulative_gdd": total_gdd,
        }
        if day is not None:
            accepted_entry["day"] = day
        accepted.append(accepted_entry)

    return {
        "base_c": t_base,
        "accepted": accepted,
        "contributions": [item["gdd"] for item in accepted],
        "total_gdd": total_gdd,
        "errors": errors,
    }


def run_demo() -> dict[str, Any]:
    """Run the documented normal and failure-and-recovery local scenarios."""
    return {
        "simulation": True,
        "normal": accumulate_gdd(NORMAL_FIXTURE, base=DEFAULT_BASE_TEMP_C),
        "failure_and_recovery": accumulate_gdd(
            RECOVERY_FIXTURE, base=DEFAULT_BASE_TEMP_C
        ),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
