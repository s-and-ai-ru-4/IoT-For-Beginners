"""Local sensor-message validation, ordering, and deduplication (R15-T056).

Simulates stock-device telemetry ingestion using small local JSON fixtures.
"""

from __future__ import annotations

import json
import math
from typing import Any


def _is_valid_number(value: Any) -> bool:
    """Return True if value is a finite int or float (excluding bool)."""
    if isinstance(value, bool):
        return False
    if not isinstance(value, (int, float)):
        return False
    return math.isfinite(float(value))


def validate_and_order_messages(raw_messages: list[str | dict[str, Any]]) -> dict[str, Any]:
    """Validate JSON messages, deduplicate by (device_id, timestamp), and sort by timestamp.

    Each message must be a JSON object (or dict) with:
    - device_id: non-empty string
    - timestamp: finite integer or float (not bool)
    - reading: finite integer or float (not bool)

    Returns a dict with:
    - accepted: list of validated dicts ordered by (timestamp, device_id)
    - duplicates: list of dicts describing rejected duplicate (device_id, timestamp) pairs
    - rejected: list of dicts describing malformed or invalid messages
    """
    accepted: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, float]] = set()

    for idx, raw in enumerate(raw_messages):
        if isinstance(raw, str):
            try:
                msg = json.loads(raw)
            except json.JSONDecodeError as exc:
                rejected.append({"index": idx, "reason": f"invalid JSON: {exc.msg}"})
                continue
        elif isinstance(raw, dict):
            msg = dict(raw)
        else:
            rejected.append({"index": idx, "reason": "message must be a JSON object or dict"})
            continue

        if not isinstance(msg, dict):
            rejected.append({"index": idx, "reason": "JSON payload must be an object"})
            continue

        device_id = msg.get("device_id")
        timestamp = msg.get("timestamp")
        reading = msg.get("reading")

        if not isinstance(device_id, str) or not device_id.strip():
            rejected.append({"index": idx, "reason": "device_id must be a non-empty string"})
            continue
        if not _is_valid_number(timestamp):
            rejected.append({"index": idx, "reason": "timestamp must be a finite number"})
            continue
        if not _is_valid_number(reading):
            rejected.append({"index": idx, "reason": "reading must be a finite number"})
            continue

        key = (device_id, float(timestamp))
        if key in seen_keys:
            duplicates.append(
                {
                    "index": idx,
                    "device_id": device_id,
                    "timestamp": timestamp,
                    "reason": f"duplicate device/timestamp pair {device_id}/{timestamp}",
                }
            )
            continue

        seen_keys.add(key)
        accepted.append(
            {
                "device_id": device_id,
                "timestamp": timestamp,
                "reading": reading,
            }
        )

    accepted.sort(key=lambda item: (item["timestamp"], item["device_id"]))
    return {
        "accepted": accepted,
        "duplicates": duplicates,
        "rejected": rejected,
    }


WORKED_FIXTURE: list[str] = [
    '{"device_id": "A", "timestamp": 2, "reading": 14}',
    '{"device_id": "A", "timestamp": 1, "reading": 12}',
    '{"device_id": "A", "timestamp": 1, "reading": 12}',
    '{"device_id": "A", "timestamp": 3, "reading": "bad"}',
]


def run_worked_example() -> dict[str, Any]:
    """Execute the worked input-to-output example."""
    return validate_and_order_messages(WORKED_FIXTURE)


if __name__ == "__main__":
    print(json.dumps(run_worked_example(), indent=2))
