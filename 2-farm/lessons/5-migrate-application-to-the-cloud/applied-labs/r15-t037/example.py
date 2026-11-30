"""Validate a launch record without launching it (R15-T037)."""

import json
import re

ENV_KEY = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def validate_config(config):
    errors = []
    command = config.get("command")
    args = config.get("args")
    env = config.get("env")
    if not isinstance(command, str) or not command.strip():
        errors.append("command must be a non-empty string")
    if not isinstance(args, list) or any(not isinstance(arg, str) for arg in args):
        errors.append("args must be an array of strings")
    if not isinstance(env, dict) or any(not isinstance(key, str) or not ENV_KEY.fullmatch(key)
                                         for key in env):
        errors.append("env must be a mapping with explicitly named environment keys")
    if errors:
        return {"ok": False, "errors": errors}
    return {"ok": True, "summary": {"command": command, "args": list(args),
                                      "environment_keys": sorted(env),
                                      "environment_values": {key: "<redacted>" for key in sorted(env)}}}


CONFIGURATIONS = [
    {"name": "minimal", "config": {"command": "python3", "args": ["app.py"], "env": {}}},
    {"name": "with_named_keys", "config": {"command": "python3", "args": ["app.py", "--port", "8080"],
                                                 "env": {"API_TOKEN": "sample-secret", "MODE": "demo"}}},
    {"name": "invalid_argument_string", "config": {"command": "python3", "args": "app.py", "env": {}}},
]


def compare_configurations():
    """Compare outcomes and record sizes; this measures contract fields, not speed."""
    rows = []
    for item in CONFIGURATIONS:
        result = validate_config(item["config"])
        rows.append({"name": item["name"], "ok": result["ok"],
                     "argument_count": len(item["config"].get("args", []))
                     if isinstance(item["config"].get("args"), list) else None,
                     "environment_key_count": len(item["config"].get("env", {}))
                     if isinstance(item["config"].get("env"), dict) else None,
                     "errors": result.get("errors", [])})
    return rows


if __name__ == "__main__":
    print(json.dumps({"configurations": [
        {"name": item["name"], **validate_config(item["config"])} for item in CONFIGURATIONS
    ], "comparison": compare_configurations()}, indent=2))
