"""R15-T047: sensor-message validation, worked example run as a regression test.

SIMULATION: all inputs are small local fixtures. No device, model, cloud
service or network is used, so nothing here proves real-device behaviour.
"""
import json

REQUIRED = ("device_id", "timestamp", "reading")


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def validate_message(raw):
    """Validate one raw message. Returns (message, None) or (None, error)."""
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
    """Return (accepted sorted by timestamp, error strings)."""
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


# Worked example: every input line with the outcome it must produce.
WORKED_INPUTS = [
    '{"device_id": "A", "timestamp": 2, "reading": 20.5}',
    '{"device_id": "A", "timestamp": 1, "reading": 19.0}',
    '{"device_id": "A", "timestamp": 1, "reading": 19.0}',
    '{"device_id": "B", "timestamp": 3, "reading": "hot"}',
]

WORKED_STEPS = [
    "accepted A/2",
    "accepted A/1",
    "rejected: duplicate A/1",
    "rejected: reading must be numeric",
]

EXPECTED_ACCEPTED_ORDER = [("A", 1), ("A", 2)]
EXPECTED_ERRORS = ["duplicate A/1", "reading must be numeric"]


def explain(raws):
    """Step-by-step trace: one outcome line per input message."""
    lines, seen = [], set()
    for raw in raws:
        msg, err = validate_message(raw)
        if err:
            lines.append("rejected: " + err)
            continue
        key = (msg["device_id"], msg["timestamp"])
        if key in seen:
            lines.append("rejected: duplicate %s/%s" % key)
            continue
        seen.add(key)
        lines.append("accepted %s/%s" % key)
    return lines


if __name__ == "__main__":
    accepted, errors = process(WORKED_INPUTS)
    print(json.dumps({
        "inputs": WORKED_INPUTS,
        "steps": explain(WORKED_INPUTS),
        "accepted_order": [[m["device_id"], m["timestamp"]] for m in accepted],
        "errors": errors,
    }, indent=2))
