"""Local MQTT/telemetry message validation with scenario assessment (R15-T059).

Simulates validating JSON messages with device_id, timestamp, and numeric reading,
ordering accepted messages by timestamp, and rejecting duplicate (device_id, timestamp).
"""

from __future__ import annotations

import json
import math
from typing import Any


def _is_finite_number(value: Any) -> bool:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(float(value))


def process_messages(raw_messages: list[str | dict[str, Any]]) -> dict[str, Any]:
    """Validate, deduplicate by (device_id, timestamp), and sort by timestamp."""
    accepted: list[dict[str, Any]] = []
    duplicates: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen: set[tuple[str, float]] = set()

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
            rejected.append({"index": idx, "reason": "message must be JSON string or dict"})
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
        if not _is_finite_number(timestamp):
            rejected.append({"index": idx, "reason": "timestamp must be a finite number"})
            continue
        if not _is_finite_number(reading):
            rejected.append({"index": idx, "reason": "reading must be a finite number"})
            continue

        key = (device_id, float(timestamp))
        if key in seen:
            duplicates.append(
                {
                    "index": idx,
                    "device_id": device_id,
                    "timestamp": timestamp,
                    "reason": f"duplicate {device_id}/{timestamp}",
                }
            )
            continue

        seen.add(key)
        accepted.append({"device_id": device_id, "timestamp": timestamp, "reading": reading})

    accepted.sort(key=lambda item: (item["timestamp"], item["device_id"]))
    return {"accepted": accepted, "duplicates": duplicates, "rejected": rejected}


ASSESSMENT_FIXTURE: list[str] = [
    '{"device_id": "A", "timestamp": 2, "reading": 22.5}',
    '{"device_id": "A", "timestamp": 1, "reading": 21.0}',
    '{"device_id": "A", "timestamp": 1, "reading": 21.0}',
    '{"device_id": "A", "timestamp": 3, "reading": "23.0"}',
]


if __name__ == "__main__":
    print(json.dumps(process_messages(ASSESSMENT_FIXTURE), indent=2))
