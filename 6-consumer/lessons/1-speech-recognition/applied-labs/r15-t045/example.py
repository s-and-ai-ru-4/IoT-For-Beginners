"""Offline sensor-message validation and deterministic local service adapter.

Illustrates message schema validation, identity/deduplication, timestamp
ordering, and malformed-payload rejection behind a callable external service
interface for lesson 6-consumer/lessons/1-speech-recognition.
"""

from __future__ import annotations

import json
import math
from typing import Any, Callable, Mapping, Sequence

ServiceAdapter = Callable[[list[dict[str, Any]]], dict[str, Any]]

MOCK_LIMITATIONS = (
    "The deterministic local adapter simulates downstream delivery in-memory "
    "and does NOT establish real cloud service behavior such as network "
    "latency, TLS/API-key authentication, Azure Speech/IoT Hub throttling, "
    "cross-batch persistent deduplication, or distributed clock skew."
)


def _is_valid_number(value: Any) -> bool:
    """Return True if value is a finite int or float (excluding bool)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return math.isfinite(float(value))


def deterministic_local_adapter(
    accepted_messages: list[dict[str, Any]],
) -> dict[str, Any]:
    """Deterministic local adapter simulating an external consumer service."""
    return {
        "mode": "simulation",
        "delivered_count": len(accepted_messages),
        "timestamps": [msg["timestamp"] for msg in accepted_messages],
    }


def _parse_payload(raw_item: str | Mapping[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
    """Parse a raw JSON string or mapping into a dict payload."""
    if isinstance(raw_item, str):
        try:
            parsed = json.loads(raw_item)
        except json.JSONDecodeError as exc:
            return None, f"malformed JSON: {exc.msg}"
    elif isinstance(raw_item, Mapping):
        parsed = dict(raw_item)
    else:
        return None, f"unsupported payload type: {type(raw_item).__name__}"

    if not isinstance(parsed, dict):
        return None, "payload must be a JSON object"
    return parsed, None


def _validate_fields(payload: dict[str, Any]) -> str | None:
    """Validate required fields and types on a parsed message payload."""
    device_id = payload.get("device_id")
    if not isinstance(device_id, str) or not device_id.strip():
        return "invalid or missing device_id"

    if "timestamp" not in payload or not _is_valid_number(payload["timestamp"]):
        return "invalid or missing numeric timestamp"

    if "reading" not in payload or not _is_valid_number(payload["reading"]):
        return "invalid or missing numeric reading"

    return None


def process_messages(
    raw_messages: Sequence[str | Mapping[str, Any]],
    service_adapter: ServiceAdapter | None = None,
) -> dict[str, Any]:
    """Validate, deduplicate, and order sensor messages, then invoke adapter."""
    adapter = service_adapter if service_adapter is not None else deterministic_local_adapter
    seen_keys: set[tuple[str, float]] = set()
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []

    for index, raw_item in enumerate(raw_messages):
        payload, parse_error = _parse_payload(raw_item)
        if parse_error is not None or payload is None:
            rejected.append({"index": index, "raw": raw_item, "reason": parse_error})
            continue

        field_error = _validate_fields(payload)
        if field_error is not None:
            rejected.append({"index": index, "raw": raw_item, "reason": field_error})
            continue

        dedup_key = (payload["device_id"], float(payload["timestamp"]))
        if dedup_key in seen_keys:
            rejected.append(
                {
                    "index": index,
                    "raw": raw_item,
                    "reason": f"duplicate device_id/timestamp pair: {payload['device_id']}/{payload['timestamp']}",
                }
            )
            continue

        seen_keys.add(dedup_key)
        accepted.append(
            {
                "device_id": payload["device_id"],
                "timestamp": payload["timestamp"],
                "reading": payload["reading"],
            }
        )

    ordered = sorted(accepted, key=lambda msg: msg["timestamp"])
    adapter_response = adapter(ordered)

    return {
        "accepted": ordered,
        "rejected": rejected,
        "adapter_response": adapter_response,
    }


SAMPLE_FIXTURE = [
    '{"device_id": "A", "timestamp": 2, "reading": 21.5}',
    '{"device_id": "A", "timestamp": 1, "reading": 20.0}',
    '{"device_id": "A", "timestamp": 1, "reading": 20.0}',
    '{"device_id": "A", "timestamp": 3, "reading": "bad"}',
]


def main() -> None:
    """Run the offline validation example against the built-in local fixture."""
    result = process_messages(SAMPLE_FIXTURE)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
