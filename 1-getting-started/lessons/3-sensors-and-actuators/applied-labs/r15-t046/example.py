"""R15-T046: sensor-message validation, baseline then refactor.

SIMULATION: all inputs are small local fixtures. No device, model, cloud
service or network is used, so nothing here proves real-device behaviour.
"""
import json

REQUIRED = ("device_id", "timestamp", "reading")


def _is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def process_baseline(raws):
    """Correct baseline: one function does parse, validate, dedupe, sort."""
    accepted, errors, seen = [], [], set()
    for raw in raws:
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            errors.append("malformed JSON")
            continue
        if not isinstance(msg, dict):
            errors.append("message is not an object")
            continue
        missing = [f for f in REQUIRED if f not in msg]
        if missing:
            errors.append("missing field: " + missing[0])
            continue
        if not isinstance(msg["device_id"], str) or not msg["device_id"]:
            errors.append("device_id must be a non-empty string")
            continue
        if not _is_number(msg["timestamp"]):
            errors.append("timestamp must be numeric")
            continue
        if not _is_number(msg["reading"]):
            errors.append("reading must be numeric")
            continue
        key = (msg["device_id"], msg["timestamp"])
        if key in seen:
            errors.append("duplicate %s/%s" % key)
            continue
        seen.add(key)
        accepted.append(msg)
    accepted.sort(key=lambda m: m["timestamp"])
    return accepted, errors


def validate_message(raw):
    """Extracted responsibility: validate one raw message.

    Returns (message, None) when valid, or (None, error string).
    """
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


def process_refactored(raws):
    """Same contract as process_baseline, validation extracted."""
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


FIXTURE = [
    '{"device_id": "A", "timestamp": 2, "reading": 20.5}',
    '{"device_id": "A", "timestamp": 1, "reading": 19.0}',
    '{"device_id": "A", "timestamp": 1, "reading": 19.0}',
    '{"device_id": "B", "timestamp": 3, "reading": "hot"}',
]

if __name__ == "__main__":
    before = process_baseline(FIXTURE)
    after = process_refactored(FIXTURE)
    print(json.dumps({
        "baseline": {"accepted": before[0], "errors": before[1]},
        "refactored": {"accepted": after[0], "errors": after[1]},
        "equivalent": before == after,
    }, indent=2))
