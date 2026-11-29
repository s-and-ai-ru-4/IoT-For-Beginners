"""R15-T048: sensor-message validation, evaluation experiment.

Compares three controlled input sizes. Correctness is exact and
deterministic; the observed trade-off is wall-clock time.

SIMULATION: all messages are generated locally. No device, model, cloud
service or network is used. Timings describe this validator on this machine
only and say nothing about real-world model accuracy or service behaviour.
"""
import json
import sys
import time

REQUIRED = ("device_id", "timestamp", "reading")
SIZES = (10, 100, 1000)


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_message(raw):
    try:
        msg = json.loads(raw)
    except json.JSONDecodeError:
        return None, "malformed JSON"
    if not isinstance(msg, dict):
        return None, "message is not an object"
    missing = [f for f in REQUIRED if f not in msg]
    if missing:
        return None, "missing field: " + missing[0]
    if not isinstance(msg["device_id"], str) or not msg["device_id"]:
        return None, "device_id must be a non-empty string"
    if not _is_number(msg["timestamp"]):
        return None, "timestamp must be numeric"
    if not _is_number(msg["reading"]):
        return None, "reading must be numeric"
    return msg, None


def process(raws):
    accepted, errors, seen = [], [], set()
    for raw in raws:
        msg, err = validate_message(raw)
        if err:
            errors.append(err)
            continue
        key = (msg["device_id"], msg["timestamp"])
        if key in seen:
            errors.append("duplicate %s/%s" % key)
            continue
        seen.add(key)
        accepted.append(msg)
    accepted.sort(key=lambda m: m["timestamp"])
    return accepted, errors


def make_fixture(n):
    """Deterministic fixture of n messages, no randomness.

    Timestamps are generated in descending order so sorting must reorder them.
    Layout (n >= 4): n-2 valid unique messages, 1 duplicate of the first
    message, 1 message with a string reading.
    """
    unique = n - 2
    raws = []
    for i in range(unique):
        ts = unique - i
        raws.append(json.dumps({"device_id": "A", "timestamp": ts, "reading": float(i)}))
    raws.append(raws[0])
    raws.append(json.dumps({"device_id": "B", "timestamp": 1, "reading": "hot"}))
    return raws


def expected_counts(n):
    return {"accepted": n - 2, "duplicates": 1, "string_readings": 1}


def evaluate(size, repeats=5):
    raws = make_fixture(size)
    best = None
    for _ in range(repeats):
        start = time.perf_counter()
        accepted, errors = process(raws)
        elapsed = time.perf_counter() - start
        best = elapsed if best is None else min(best, elapsed)
    stamps = [m["timestamp"] for m in accepted]
    return {
        "size": size,
        "accepted": len(accepted),
        "duplicates": sum(1 for e in errors if e.startswith("duplicate")),
        "string_readings": sum(1 for e in errors if e == "reading must be numeric"),
        "sorted_ascending": stamps == sorted(stamps),
        "best_seconds": best,
    }


def run_experiment(sizes=SIZES):
    results = [evaluate(n) for n in sizes]
    base = results[0]["best_seconds"]
    for r in results:
        r["slowdown_vs_smallest"] = r["best_seconds"] / base if base else None
    return results


if __name__ == "__main__":
    out = {
        "python": sys.version.split()[0],
        "note": "timings are machine-specific and not asserted by the tests",
        "results": run_experiment(),
    }
    print(json.dumps(out, indent=2))
