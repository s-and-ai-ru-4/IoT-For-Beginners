"""Local IoT message validator with ordering and deduplication.

Simulated teaching fixture for Lesson 1 (Introduction to IoT).
This module validates JSON messages with device_id, timestamp, and numeric reading:
- Accepts messages with valid schema: {"device_id": str, "timestamp": int, "reading": int|float}
- Orders accepted messages by timestamp (ascending)
- Rejects duplicate (device_id, timestamp) pairs
- Rejects non-numeric readings
- Records intermediate state after each processing step

Disclaimer:
    This is a local teaching simulation. It does NOT model network latency,
    real device protocols, cloud ingestion pipelines, or production IoT systems.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class RawMessage:
    """A raw input message before validation."""

    label: str
    payload: dict[str, Any]


@dataclass(frozen=True)
class ValidatedMessage:
    """A message that passed validation."""

    device_id: str
    timestamp: int
    reading: float


@dataclass(frozen=True)
class Rejection:
    """A rejected message with reason."""

    label: str
    reason: str


@dataclass
class ProcessingState:
    """Intermediate state after processing each message."""

    step: int
    accepted: list[ValidatedMessage] = field(default_factory=list)
    rejected: list[Rejection] = field(default_factory=list)
    seen_keys: set[tuple[str, int]] = field(default_factory=set)

    def snapshot(self) -> dict:
        """Return a serializable snapshot of current state."""
        return {
            "step": self.step,
            "accepted_count": len(self.accepted),
            "rejected_count": len(self.rejected),
            "seen_keys": sorted(f"{d}/{t}" for d, t in self.seen_keys),
            "accepted_order": [f"{m.device_id}/{m.timestamp}" for m in self.accepted],
        }


MODEL_DISCLAIMER = (
    "Simulation notice: This JSON message validator is a simplified local teaching "
    "example. It does NOT model network latency, real device protocols, cloud "
    "ingestion pipelines, or production IoT systems."
)

# Default fixture demonstrating the contract
DEFAULT_FIXTURES: tuple[RawMessage, ...] = (
    RawMessage(label="A_t2", payload={"device_id": "A", "timestamp": 2, "reading": 10.5}),
    RawMessage(label="A_t1", payload={"device_id": "A", "timestamp": 1, "reading": 20.0}),
    RawMessage(label="A_t1_dup", payload={"device_id": "A", "timestamp": 1, "reading": 30.0}),
    RawMessage(label="B_t3", payload={"device_id": "B", "timestamp": 3, "reading": 5.0}),
    RawMessage(label="C_bad_reading", payload={"device_id": "C", "timestamp": 1, "reading": "not-a-number"}),
    RawMessage(label="D_missing_field", payload={"device_id": "D", "timestamp": 2}),
    RawMessage(label="E_t1", payload={"device_id": "E", "timestamp": 1, "reading": 100}),
)


def validate_message(payload: dict[str, Any]) -> tuple[ValidatedMessage | None, str | None]:
    """Validate a single message payload.

    Returns (ValidatedMessage, None) on success, (None, reason) on failure.
    """
    # Check required fields
    for field_name in ("device_id", "timestamp", "reading"):
        if field_name not in payload:
            return None, f"Missing required field: {field_name}"

    device_id = payload["device_id"]
    timestamp = payload["timestamp"]
    reading = payload["reading"]

    # Check types
    if not isinstance(device_id, str):
        return None, f"device_id must be string, got {type(device_id).__name__}"
    if not isinstance(timestamp, int):
        return None, f"timestamp must be integer, got {type(timestamp).__name__}"
    if isinstance(reading, bool) or not isinstance(reading, (int, float)):
        return None, f"reading must be numeric, got {type(reading).__name__}"

    return ValidatedMessage(device_id=device_id, timestamp=timestamp, reading=float(reading)), None


def process_messages(
    messages: tuple[RawMessage, ...],
) -> tuple[list[ValidatedMessage], list[Rejection], list[ProcessingState]]:
    """Process messages in order, returning final accepted, rejected, and all intermediate states."""
    state = ProcessingState(step=0)
    states = [state.snapshot()]  # Initial state (step 0)

    for i, raw in enumerate(messages, start=1):
        validated, reason = validate_message(raw.payload)

        if validated is None:
            # Rejected
            state.rejected.append(Rejection(label=raw.label, reason=reason))
        else:
            # Check duplicate
            key = (validated.device_id, validated.timestamp)
            if key in state.seen_keys:
                state.rejected.append(
                    Rejection(label=raw.label, reason=f"Duplicate device/timestamp: {key[0]}/{key[1]}")
                )
            else:
                state.accepted.append(validated)
                state.seen_keys.add(key)

        # Update step and record snapshot
        state.step = i
        states.append(state.snapshot())

    # Sort accepted by timestamp
    state.accepted.sort(key=lambda m: m.timestamp)

    # Final state already recorded
    return state.accepted, state.rejected, states


def format_report(
    accepted: list[ValidatedMessage],
    rejected: list[Rejection],
    states: list[ProcessingState],
) -> str:
    """Render a deterministic text summary."""
    lines = [
        MODEL_DISCLAIMER,
        "",
        "=== FINAL ACCEPTED (ordered by timestamp) ===",
        f"{'device_id':<10} {'timestamp':<10} {'reading'}",
        "-" * 40,
    ]
    for m in accepted:
        lines.append(f"{m.device_id:<10} {m.timestamp:<10} {m.reading}")

    lines.extend([
        "",
        "=== REJECTED ===",
        f"{'label':<15} {'reason'}",
        "-" * 60,
    ])
    for r in rejected:
        lines.append(f"{r.label:<15} {r.reason}")

    lines.extend([
        "",
        "=== INTERMEDIATE STATES (invariant trace) ===",
    ])
    for snap in states:
        lines.append(
            f"Step {snap['step']:2d}: accepted={snap['accepted_count']}, "
            f"rejected={snap['rejected_count']}, "
            f"seen={snap['seen_keys']}, "
            f"order={snap['accepted_order']}"
        )

    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run local IoT message validator simulation."
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON results.",
    )
    args = parser.parse_args(argv)

    accepted, rejected, states = process_messages(DEFAULT_FIXTURES)

    if args.json:
        payload = {
            "disclaimer": MODEL_DISCLAIMER,
            "accepted": [
                {"device_id": m.device_id, "timestamp": m.timestamp, "reading": m.reading}
                for m in accepted
            ],
            "rejected": [
                {"label": r.label, "reason": r.reason} for r in rejected
            ],
            "states": states,
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_report(accepted, rejected, states))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())