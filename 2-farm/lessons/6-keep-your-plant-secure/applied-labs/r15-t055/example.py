"""Telemetry JSON validation, deduplication, and timestamp ordering (baseline + refactor)."""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def process_messages_baseline(raw_messages: Sequence[str]) -> Dict[str, Any]:
    """Baseline single-function implementation of message validation, dedup, and ordering."""
    accepted: List[Dict[str, Any]] = []
    rejected: List[Dict[str, Any]] = []
    duplicates: List[Tuple[str, Any]] = []
    seen: Set[Tuple[str, Any]] = set()

    for raw in raw_messages:
        try:
            msg = json.loads(raw)
        except (TypeError, json.JSONDecodeError):
            rejected.append({"raw": raw, "reason": "invalid_json"})
            continue

        if not isinstance(msg, dict):
            rejected.append({"raw": raw, "reason": "not_an_object"})
            continue

        device_id = msg.get("device_id")
        timestamp = msg.get("timestamp")
        reading = msg.get("reading")

        if not isinstance(device_id, str) or not device_id:
            rejected.append({"raw": raw, "reason": "invalid_device_id"})
            continue
        if not _is_number(timestamp):
            rejected.append({"raw": raw, "reason": "invalid_timestamp"})
            continue
        if not _is_number(reading):
            rejected.append({"raw": raw, "reason": "non_numeric_reading"})
            continue

        key = (device_id, timestamp)
        if key in seen:
            duplicates.append(key)
            rejected.append({"raw": raw, "reason": "duplicate_device_timestamp"})
            continue

        seen.add(key)
        accepted.append(
            {
                "device_id": device_id,
                "timestamp": timestamp,
                "reading": reading,
            }
        )

    accepted.sort(key=lambda item: (item["timestamp"], item["device_id"]))
    return {"accepted": accepted, "duplicates": duplicates, "rejected": rejected}


def validate_message(raw: str) -> Tuple[Optional[Dict[str, Any]], Optional[str]]:
    """Extracted validation responsibility: parse JSON and verify required fields."""
    try:
        msg = json.loads(raw)
    except (TypeError, json.JSONDecodeError):
        return None, "invalid_json"

    if not isinstance(msg, dict):
        return None, "not_an_object"

    device_id = msg.get("device_id")
    timestamp = msg.get("timestamp")
    reading = msg.get("reading")

    if not isinstance(device_id, str) or not device_id:
        return None, "invalid_device_id"
    if not _is_number(timestamp):
        return None, "invalid_timestamp"
    if not _is_number(reading):
        return None, "non_numeric_reading"

    return {"device_id": device_id, "timestamp": timestamp, "reading": reading}, None


def process_messages_refactored(raw_messages: Sequence[str]) -> Dict[str, Any]:
    """Refactored implementation delegating per-message validation to validate_message."""
    accepted: List[Dict[str, Any]] = []
    rejected: List[Dict[str, Any]] = []
    duplicates: List[Tuple[str, Any]] = []
    seen: Set[Tuple[str, Any]] = set()

    for raw in raw_messages:
        parsed, error = validate_message(raw)
        if error is not None or parsed is None:
            rejected.append({"raw": raw, "reason": error})
            continue

        key = (parsed["device_id"], parsed["timestamp"])
        if key in seen:
            duplicates.append(key)
            rejected.append({"raw": raw, "reason": "duplicate_device_timestamp"})
            continue

        seen.add(key)
        accepted.append(parsed)

    accepted.sort(key=lambda item: (item["timestamp"], item["device_id"]))
    return {"accepted": accepted, "duplicates": duplicates, "rejected": rejected}


if __name__ == "__main__":
    sample_fixture = [
        '{"device_id": "A", "timestamp": 2, "reading": 410}',
        '{"device_id": "A", "timestamp": 1, "reading": 405}',
        '{"device_id": "A", "timestamp": 1, "reading": 405}',
        '{"device_id": "A", "timestamp": 3, "reading": "420"}',
    ]
    print(process_messages_refactored(sample_fixture))
