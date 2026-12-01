"""Local soil-moisture hysteresis controller and evaluation experiment (R15-T057).

Simulates integer moisture readings in 0..1023 with hysteresis thresholds.
"""

from __future__ import annotations

import json
from typing import Any


def simulate_watering(
    readings: list[int],
    low_threshold: int = 300,
    high_threshold: int = 600,
    initial_state: str = "off",
) -> list[str]:
    """Simulate watering state ('on'/'off') for integer moisture readings in 0..1023.

    - Switches 'on' when reading < low_threshold.
    - Switches 'off' when reading > high_threshold.
    - Retains previous state when low_threshold <= reading <= high_threshold.
    - Raises ValueError for non-integer, boolean, or out-of-range (<0 or >1023) readings.
    """
    if initial_state not in ("on", "off"):
        raise ValueError("initial_state must be 'on' or 'off'")
    if low_threshold >= high_threshold:
        raise ValueError("low_threshold must be strictly less than high_threshold")

    state = initial_state
    states: list[str] = []
    for reading in readings:
        if isinstance(reading, bool) or not isinstance(reading, int):
            raise ValueError(f"reading must be an integer, got {type(reading).__name__}")
        if reading < 0 or reading > 1023:
            raise ValueError(f"reading {reading} outside valid range 0..1023")

        if reading < low_threshold:
            state = "on"
        elif reading > high_threshold:
            state = "off"
        states.append(state)
    return states


def count_transitions(states: list[str], initial_state: str = "off") -> int:
    """Count state transitions relative to initial_state."""
    transitions = 0
    prev = initial_state
    for s in states:
        if s != prev:
            transitions += 1
        prev = s
    return transitions


def run_evaluation_experiment() -> dict[str, Any]:
    """Compare three controlled hysteresis configurations on the same local sequence."""
    sequence = [700, 250, 400, 550, 350, 650]
    configs = [
        {"name": "narrow_band", "low": 400, "high": 500},
        {"name": "default_band", "low": 300, "high": 600},
        {"name": "wide_band", "low": 200, "high": 700},
    ]
    results = []
    for cfg in configs:
        states = simulate_watering(sequence, low_threshold=cfg["low"], high_threshold=cfg["high"])
        results.append(
            {
                "config": cfg["name"],
                "low_threshold": cfg["low"],
                "high_threshold": cfg["high"],
                "states": states,
                "transitions": count_transitions(states),
                "on_steps": sum(1 for s in states if s == "on"),
            }
        )
    return {
        "contract_sample": simulate_watering([700, 250, 400, 650]),
        "experiment_sequence": sequence,
        "comparisons": results,
    }


if __name__ == "__main__":
    print(json.dumps(run_evaluation_experiment(), indent=2))
