"""Local JSON sensor-message validation and evaluation experiment (R15-T029).

Simulates validating JSON payloads with `device_id`, `timestamp`, and numeric
`reading`, rejecting duplicate (device_id, timestamp) pairs and invalid
messages, ordering accepted messages by timestamp, and comparing three
controlled input sizes (10, 100, 1000 messages) using Python 3 stdlib only.
"""

from __future__ import annotations

import json
import math
import time
from numbers import Real
from typing import Any, Sequence

CONTRACT_FIXTURE: list[str] = [
    '{"device_id": "A", "timestamp": 2, "reading": 0.92}',
    '{"device_id": "A", "timestamp": 1, "reading": 0.85}',
    '{"device_id": "A", "timestamp": 1, "reading": 0.99}',
    '{"device_id": "A", "timestamp": 3, "reading": "ripe"}',
    '{"device_id": "A", "timestamp": 3, "reading": 0.94}',
]

EXPERIMENT_SIZES: tuple[int, ...] = (10, 100, 1000)


def _is_finite_real(value: Any) -> bool:
    """Return True if value is a finite real number and not a bool."""
    return (
        not isinstance(value, bool)
        and isinstance(value, Real)
        and math.isfinite(float(value))
    )


def validate_and_order_messages(messages: Sequence[Any]) -> dict[str, Any]:
    """Validate JSON sensor messages, deduplicate (device_id, timestamp), and sort."""
    accepted: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    seen_pairs: set[tuple[str, float]] = set()
    duplicate_count = 0
    invalid_reading_count = 0

    for index, raw in enumerate(messages):
        if isinstance(raw, str):
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError as exc:
                errors.append(
                    {"index": index, "category": "malformed_json", "error": f"Invalid JSON: {exc.msg}"}
                )
                continue
        elif isinstance(raw, dict):
            payload = raw
        else:
            errors.append(
                {
                    "index": index,
                    "category": "invalid_type",
                    "error": f"Message must be JSON string or object, got {type(raw).__name__}.",
                }
            )
            continue

        if not isinstance(payload, dict):
            errors.append(
                {
                    "index": index,
                    "category": "invalid_payload",
                    "error": "JSON payload must decode to an object.",
                }
            )
            continue

        device_id = payload.get("device_id")
        timestamp = payload.get("timestamp")
        reading = payload.get("reading")

        if not isinstance(device_id, str) or not device_id.strip():
            errors.append(
                {
                    "index": index,
                    "category": "invalid_device_id",
                    "error": "device_id must be a non-empty string.",
                }
            )
            continue

        if not _is_finite_real(timestamp):
            errors.append(
                {
                    "index": index,
                    "category": "invalid_timestamp",
                    "error": "timestamp must be a finite number.",
                }
            )
            continue

        if not _is_finite_real(reading):
            invalid_reading_count += 1
            errors.append(
                {
                    "index": index,
                    "category": "invalid_reading",
                    "error": "reading must be a finite number.",
                }
            )
            continue

        pair_key = (device_id, float(timestamp))
        if pair_key in seen_pairs:
            duplicate_count += 1
            errors.append(
                {
                    "index": index,
                    "category": "duplicate_pair",
                    "error": f"Duplicate (device_id, timestamp) pair: ({device_id}, {timestamp}).",
                }
            )
            continue

        seen_pairs.add(pair_key)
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
        "errors": errors,
        "metrics": {
            "total_input": len(messages),
            "accepted_count": len(accepted),
            "error_count": len(errors),
            "duplicate_count": duplicate_count,
            "invalid_reading_count": invalid_reading_count,
        },
    }


def build_synthetic_batch(size: int) -> list[str]:
    """Generate a deterministic local fixture of `size` messages (must be multiple of 10).

    Per 10 messages: 7 valid out-of-order messages, 2 duplicate pairs, 1 string reading.
    """
    if size <= 0 or size % 10 != 0:
        raise ValueError("size must be a positive multiple of 10.")

    messages: list[str] = []
    blocks = size // 10
    for block in range(blocks):
        base_ts = block * 7
        # 7 valid messages delivered out of order across devices A and B
        valid_offsets = [3, 1, 5, 2, 7, 4, 6]
        for idx, offset in enumerate(valid_offsets):
            device = "A" if idx % 2 == 0 else "B"
            ts = base_ts + offset
            reading = round(0.5 + (offset * 0.05), 2)
            messages.append(
                json.dumps({"device_id": device, "timestamp": ts, "reading": reading})
            )
        # 2 duplicate (device_id, timestamp) pairs matching the first two valid messages
        messages.append(
            json.dumps({"device_id": "A", "timestamp": base_ts + 3, "reading": 0.99})
        )
        messages.append(
            json.dumps({"device_id": "B", "timestamp": base_ts + 1, "reading": 0.99})
        )
        # 1 string reading rejection
        messages.append(
            json.dumps({"device_id": "A", "timestamp": base_ts + 8, "reading": "bad_fruit"})
        )
    return messages


def _is_ordered_and_unique(accepted: Sequence[dict[str, Any]]) -> bool:
    """Verify non-decreasing timestamp ordering and unique (device_id, timestamp) pairs."""
    seen: set[tuple[str, float]] = set()
    prev_ts: float | None = None
    for item in accepted:
        ts = float(item["timestamp"])
        if prev_ts is not None and ts < prev_ts:
            return False
        prev_ts = ts
        key = (item["device_id"], ts)
        if key in seen:
            return False
        seen.add(key)
    return True


def run_experiment(
    sizes: Sequence[int] = EXPERIMENT_SIZES,
    repeats: int = 5,
) -> list[dict[str, Any]]:
    """Compare controlled input sizes on correctness invariants and elapsed runtime."""
    results: list[dict[str, Any]] = []
    baseline_ms: float | None = None

    for size in sizes:
        batch = build_synthetic_batch(size)
        best_seconds = float("inf")
        last_output: dict[str, Any] = {}

        for _ in range(repeats):
            start = time.perf_counter()
            last_output = validate_and_order_messages(batch)
            elapsed = time.perf_counter() - start
            if elapsed < best_seconds:
                best_seconds = elapsed

        elapsed_ms = round(best_seconds * 1000.0, 4)
        if baseline_ms is None:
            baseline_ms = elapsed_ms if elapsed_ms > 0 else 1e-6
        relative_time = round(elapsed_ms / baseline_ms, 2) if baseline_ms > 0 else 1.0

        metrics = last_output["metrics"]
        results.append(
            {
                "input_size": size,
                "accepted_count": metrics["accepted_count"],
                "duplicate_count": metrics["duplicate_count"],
                "invalid_reading_count": metrics["invalid_reading_count"],
                "error_count": metrics["error_count"],
                "acceptance_rate": round(metrics["accepted_count"] / size, 2),
                "ordered_and_unique": _is_ordered_and_unique(last_output["accepted"]),
                "best_of_5_ms": elapsed_ms,
                "relative_time_vs_smallest": relative_time,
            }
        )
    return results


def run_demo() -> dict[str, Any]:
    """Run the contract fixture and the three-size controlled experiment."""
    return {
        "simulation": True,
        "contract_example": validate_and_order_messages(CONTRACT_FIXTURE),
        "experiment": run_experiment(),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
