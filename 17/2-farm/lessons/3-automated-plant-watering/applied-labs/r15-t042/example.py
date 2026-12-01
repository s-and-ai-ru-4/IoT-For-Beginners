"""Local automated plant watering state machine.

Simulated teaching fixture for Lesson 3 (Automated Plant Watering).
This module implements a simple hysteresis controller:
- Watering turns ON when moisture reading drops BELOW 300
- Watering turns OFF when moisture reading rises ABOVE 600
- Readings in [300, 600] retain the previous actuator state
- Readings outside 0..1023 are rejected as invalid

Disclaimer:
    This is a local integer-state teaching simulation with fixed thresholds
    (LOW=300, HIGH=600, valid range=[0, 1023]). It does NOT model sensor
    noise, debouncing, pump priming delays, or real-world soil dynamics.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from typing import Iterable


LOW_THRESHOLD = 300
HIGH_THRESHOLD = 600
VALID_MIN = 0
VALID_MAX = 1023

MODEL_DISCLAIMER = (
    "Simulation notice: This integer hysteresis fixture "
    f"(LOW={LOW_THRESHOLD}, HIGH={HIGH_THRESHOLD}, valid=[{VALID_MIN}, {VALID_MAX}]) "
    "is a simplified local teaching example and does NOT model "
    "sensor noise, debouncing, pump delays, or real-world soil dynamics."
)


@dataclass(frozen=True)
class MoistureReading:
    """A single integer moisture reading with an optional label."""

    label: str
    value: int


@dataclass(frozen=True)
class WateringStep:
    """Result of processing one moisture reading."""

    label: str
    input_value: int
    output_state: str  # "on" | "off" | "rejected"
    previous_state: str
    reason: str | None = None


DEFAULT_FIXTURES: tuple[MoistureReading, ...] = (
    MoistureReading(label="start_high", value=700),
    MoistureReading(label="below_low", value=250),
    MoistureReading(label="mid_range", value=400),
    MoistureReading(label="above_high", value=650),
    MoistureReading(label="boundary_low", value=300),
    MoistureReading(label="boundary_high", value=600),
    MoistureReading(label="valid_min", value=0),
    MoistureReading(label="valid_max", value=1023),
    MoistureReading(label="invalid_negative", value=-1),
    MoistureReading(label="invalid_above", value=1024),
)

# Expected outputs for the DEFAULT_FIXTURES sequence starting from "off"
# Sequence: 700(off) -> 250(on) -> 400(on) -> 650(off) -> 300(off, retain) -> 600(off, retain) -> 0(on) -> 1023(off) -> -1(rejected) -> 1024(rejected)
EXPECTED_OUTPUTS: dict[str, str] = {
    "start_high": "off",
    "below_low": "on",
    "mid_range": "on",
    "above_high": "off",
    "boundary_low": "off",   # 300 retains previous state (off from above_high)
    "boundary_high": "off",  # 600 retains previous state (off)
    "valid_min": "on",       # 0 < 300, turns on
    "valid_max": "off",      # 1023 > 600, turns off
    "invalid_negative": "rejected",
    "invalid_above": "rejected",
}


def validate_reading(value: int) -> int:
    """Validate that value is an integer in [0, 1023]."""
    if isinstance(value, bool):
        raise ValueError("Reading must be an integer, not a boolean.")
    if not isinstance(value, int):
        raise ValueError(f"Reading must be an integer, got {type(value).__name__}.")
    if value < VALID_MIN or value > VALID_MAX:
        raise ValueError(
            f"Reading {value} out of valid range [{VALID_MIN}, {VALID_MAX}]."
        )
    return value


def process_reading(
    reading: int,
    current_state: str,
) -> tuple[str, str | None]:
    """Process one moisture reading, returning (new_state, reason_if_rejected)."""
    try:
        validated = validate_reading(reading)
    except ValueError as exc:
        return "rejected", str(exc)

    if validated < LOW_THRESHOLD:
        return "on", None
    if validated > HIGH_THRESHOLD:
        return "off", None
    # In hysteresis band [300, 600]: retain previous state
    return current_state, None


def run_sequence(
    readings: Iterable[MoistureReading],
    initial_state: str = "off",
) -> list[WateringStep]:
    """Run the watering state machine over a sequence of readings."""
    steps: list[WateringStep] = []
    state = initial_state
    for reading in readings:
        new_state, reason = process_reading(reading.value, state)
        steps.append(
            WateringStep(
                label=reading.label,
                input_value=reading.value,
                output_state=new_state,
                previous_state=state,
                reason=reason,
            )
        )
        if new_state != "rejected":
            state = new_state
    return steps


def format_report(steps: list[WateringStep]) -> str:
    """Render a deterministic text summary of the watering sequence."""
    lines = [
        MODEL_DISCLAIMER,
        f"Thresholds: LOW={LOW_THRESHOLD} (turn ON), HIGH={HIGH_THRESHOLD} (turn OFF)",
        f"Valid range: [{VALID_MIN}, {VALID_MAX}]",
        f"Initial state: off",
        "",
        f"{'Label':<18} {'Input':<8} {'Prev':<6} {'Output':<8} {'Note'}",
        "-" * 64,
    ]
    for step in steps:
        note = step.reason if step.reason else ""
        lines.append(
            f"{step.label:<18} {step.input_value:<8} {step.previous_state:<6} "
            f"{step.output_state:<8} {note}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run local plant watering hysteresis simulation."
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON results.",
    )
    args = parser.parse_args(argv)

    steps = run_sequence(DEFAULT_FIXTURES)

    if args.json:
        payload = {
            "disclaimer": MODEL_DISCLAIMER,
            "thresholds": {"low": LOW_THRESHOLD, "high": HIGH_THRESHOLD},
            "valid_range": [VALID_MIN, VALID_MAX],
            "initial_state": "off",
            "results": [
                {
                    "label": step.label,
                    "input": step.input_value,
                    "previous_state": step.previous_state,
                    "output_state": step.output_state,
                    "reason": step.reason,
                }
                for step in steps
            ],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_report(steps))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())