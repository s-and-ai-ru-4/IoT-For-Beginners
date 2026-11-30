"""Validate and order local JSON sensor messages (R15-T038)."""

import json
import math
from numbers import Real

MESSAGES = [
    '{"device_id":"A","timestamp":2,"reading":22.5}',
    '{"device_id":"A","timestamp":1,"reading":21.5}',
    '{"device_id":"A","timestamp":1,"reading":99}',
    '{"device_id":"A","timestamp":3,"reading":"wet"}',
    '{"device_id":"A","timestamp":3,"reading":23.0}',
]


def process_messages(messages):
    accepted = []
    errors = []
    seen = set()
    for index, raw in enumerate(messages):
        try:
            message = json.loads(raw) if isinstance(raw, str) else raw
        except (json.JSONDecodeError, TypeError):
            errors.append({"index": index, "error": "invalid JSON"})
            continue
        if not isinstance(message, dict):
            errors.append({"index": index, "error": "message must be a JSON object"})
            continue
        device_id, timestamp, reading = (message.get("device_id"),
                                         message.get("timestamp"), message.get("reading"))
        if not isinstance(device_id, str) or not device_id.strip():
            errors.append({"index": index, "error": "device_id must be a non-empty string"})
            continue
        if isinstance(timestamp, bool) or not isinstance(timestamp, Real) or not math.isfinite(float(timestamp)):
            errors.append({"index": index, "error": "timestamp must be a finite number"})
            continue
        if isinstance(reading, bool) or not isinstance(reading, Real) or not math.isfinite(float(reading)):
            errors.append({"index": index, "error": "reading must be a finite number"})
            continue
        key = (device_id, timestamp)
        if key in seen:
            errors.append({"index": index, "error": "duplicate device_id/timestamp pair"})
            continue
        seen.add(key)
        accepted.append({"device_id": device_id, "timestamp": timestamp, "reading": reading})
    accepted.sort(key=lambda message: (message["timestamp"], message["device_id"]))
    return {"accepted": accepted, "errors": errors}


if __name__ == "__main__":
    print(json.dumps(process_messages(MESSAGES), indent=2))
