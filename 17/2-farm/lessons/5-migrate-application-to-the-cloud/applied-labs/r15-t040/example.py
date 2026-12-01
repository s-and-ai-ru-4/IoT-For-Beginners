"""Local server-launch configuration validator with secret redaction.

Simulated teaching fixture for Lesson 5 (Migrate Application Logic to the Cloud).
This module validates a launch configuration record:
- Requires 'command' (string, non-empty)
- Requires 'args' (list of strings, not a single string)
- Requires 'env' (dict with explicitly named keys, values redacted in output)
- Produces a redacted summary WITHOUT launching the process

Disclaimer:
    This is a local teaching simulation. It does NOT launch processes,
    connect to cloud services, or model Azure Functions runtime behavior.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Any


class ValidationStatus(Enum):
    """Result of configuration validation."""

    VALID = "valid"
    MISSING_COMMAND = "missing_command"
    INVALID_ARGS_TYPE = "invalid_args_type"
    MISSING_ENV_KEYS = "missing_env_keys"
    INVALID_ENV_TYPE = "invalid_env_type"


@dataclass(frozen=True)
class LaunchConfig:
    """A launch configuration record."""

    label: str
    command: str | None
    args: Any  # Expected: list[str]
    env: Any   # Expected: dict[str, str]


@dataclass(frozen=True)
class ValidationResult:
    """Result of validating a launch configuration."""

    label: str
    status: ValidationStatus
    redacted_summary: str | None = None
    error_detail: str | None = None


# Required environment keys (simulating lesson's local.settings.json keys)
REQUIRED_ENV_KEYS = ("IOT_HUB_CONNECTION_STRING", "REGISTRY_MANAGER_CONNECTION_STRING", "AzureWebJobsStorage")

MODEL_DISCLAIMER = (
    "Simulation notice: This launch-configuration validator is a simplified local "
    "teaching example. It does NOT launch processes, connect to cloud services, "
    "or model Azure Functions runtime behavior."
)

# Default fixture demonstrating the contract
DEFAULT_FIXTURES: tuple[LaunchConfig, ...] = (
    # Valid configuration
    LaunchConfig(
        label="valid_config",
        command="func",
        args=["start", "--verbose"],
        env={
            "IOT_HUB_CONNECTION_STRING": "Endpoint=sb://myhub.servicebus.windows.net/;SharedAccessKeyName=iothubowner;SharedAccessKey=secret123",
            "REGISTRY_MANAGER_CONNECTION_STRING": "HostName=myhub.azure-devices.net;SharedAccessKeyName=service;SharedAccessKey=secret456",
            "AzureWebJobsStorage": "UseDevelopmentStorage=true",
        },
    ),
    # Missing command
    LaunchConfig(
        label="missing_command",
        command=None,
        args=["start"],
        env={
            "IOT_HUB_CONNECTION_STRING": "Endpoint=sb://...",
            "REGISTRY_MANAGER_CONNECTION_STRING": "HostName=...",
            "AzureWebJobsStorage": "UseDevelopmentStorage=true",
        },
    ),
    # Args as single string (should be array)
    LaunchConfig(
        label="args_as_string",
        command="func",
        args="start --verbose",  # Wrong type: string instead of list
        env={
            "IOT_HUB_CONNECTION_STRING": "Endpoint=sb://...",
            "REGISTRY_MANAGER_CONNECTION_STRING": "HostName=...",
            "AzureWebJobsStorage": "UseDevelopmentStorage=true",
        },
    ),
    # Missing required env key
    LaunchConfig(
        label="missing_env_key",
        command="func",
        args=["start"],
        env={
            "IOT_HUB_CONNECTION_STRING": "Endpoint=sb://...",
            # REGISTRY_MANAGER_CONNECTION_STRING missing
            "AzureWebJobsStorage": "UseDevelopmentStorage=true",
        },
    ),
    # Env as wrong type
    LaunchConfig(
        label="env_as_string",
        command="func",
        args=["start"],
        env="not-a-dict",  # Wrong type
    ),
    # Empty command string
    LaunchConfig(
        label="empty_command",
        command="",
        args=["start"],
        env={
            "IOT_HUB_CONNECTION_STRING": "Endpoint=sb://...",
            "REGISTRY_MANAGER_CONNECTION_STRING": "HostName=...",
            "AzureWebJobsStorage": "UseDevelopmentStorage=true",
        },
    ),
    # Empty args list
    LaunchConfig(
        label="empty_args",
        command="func",
        args=[],
        env={
            "IOT_HUB_CONNECTION_STRING": "Endpoint=sb://...",
            "REGISTRY_MANAGER_CONNECTION_STRING": "HostName=...",
            "AzureWebJobsStorage": "UseDevelopmentStorage=true",
        },
    ),
    # Extra env keys allowed (only required ones checked)
    LaunchConfig(
        label="extra_env_keys",
        command="func",
        args=["start", "--port", "7071"],
        env={
            "IOT_HUB_CONNECTION_STRING": "Endpoint=sb://...",
            "REGISTRY_MANAGER_CONNECTION_STRING": "HostName=...",
            "AzureWebJobsStorage": "UseDevelopmentStorage=true",
            "EXTRA_SETTING": "some-value",
        },
    ),
)


def validate_config(config: LaunchConfig) -> ValidationResult:
    """Validate a launch configuration.

    Returns ValidationResult with status and redacted summary (if valid).
    Does NOT launch the process.
    """
    # Check command
    if not config.command or not isinstance(config.command, str) or not config.command.strip():
        return ValidationResult(
            label=config.label,
            status=ValidationStatus.MISSING_COMMAND,
            error_detail="Missing or empty 'command' (must be non-empty string)",
        )

    # Check args: must be list of strings
    if not isinstance(config.args, list):
        return ValidationResult(
            label=config.label,
            status=ValidationStatus.INVALID_ARGS_TYPE,
            error_detail="'args' must be a list of strings, not a single string",
        )
    if not all(isinstance(arg, str) for arg in config.args):
        return ValidationResult(
            label=config.label,
            status=ValidationStatus.INVALID_ARGS_TYPE,
            error_detail="All items in 'args' must be strings",
        )

    # Check env: must be dict
    if not isinstance(config.env, dict):
        return ValidationResult(
            label=config.label,
            status=ValidationStatus.INVALID_ENV_TYPE,
            error_detail="'env' must be a dictionary",
        )

    # Check required env keys
    missing_keys = [key for key in REQUIRED_ENV_KEYS if key not in config.env]
    if missing_keys:
        return ValidationResult(
            label=config.label,
            status=ValidationStatus.MISSING_ENV_KEYS,
            error_detail=f"Missing required env keys: {', '.join(missing_keys)}",
        )

    # All valid - produce redacted summary (no process launch)
    redacted_env = {}
    for key, value in config.env.items():
        if key in REQUIRED_ENV_KEYS:
            # Redact connection strings: show only prefix and length
            if "SharedAccessKey=" in value or "AccountKey=" in value:
                # Find the key part and redact it
                if "SharedAccessKey=" in value:
                    prefix = value.split("SharedAccessKey=")[0]
                    redacted_env[key] = f"{prefix}SharedAccessKey=***REDACTED***"
                elif "AccountKey=" in value:
                    prefix = value.split("AccountKey=")[0]
                    redacted_env[key] = f"{prefix}AccountKey=***REDACTED***"
                else:
                    redacted_env[key] = "***REDACTED***"
            elif value == "UseDevelopmentStorage=true":
                redacted_env[key] = value  # This is not a secret
            else:
                redacted_env[key] = "***REDACTED***"
        else:
            redacted_env[key] = "***REDACTED***"

    summary = {
        "command": config.command,
        "args": config.args,
        "env": redacted_env,
        "note": "Redacted summary only; process NOT launched",
    }

    return ValidationResult(
        label=config.label,
        status=ValidationStatus.VALID,
        redacted_summary=json.dumps(summary, indent=2),
        error_detail=None,
    )


def run_validation(configs: tuple[LaunchConfig, ...]) -> list[ValidationResult]:
    """Run validation on all configurations."""
    return [validate_config(c) for c in configs]


def format_report(results: list[ValidationResult]) -> str:
    """Render a deterministic text summary."""
    lines = [
        MODEL_DISCLAIMER,
        "",
        "=== VALIDATION RESULTS ===",
        f"{'Label':<20} {'Status':<22} {'Detail / Redacted Summary'}",
        "-" * 100,
    ]
    for r in results:
        if r.status == ValidationStatus.VALID:
            # Multi-line summary
            lines.append(f"{r.label:<20} {r.status.value:<22} (redacted summary below)")
            for line in r.redacted_summary.split("\n"):
                lines.append(f"{'':<42} {line}")
        else:
            lines.append(f"{r.label:<20} {r.status.value:<22} {r.error_detail}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run local launch-configuration validator with redaction."
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON results.",
    )
    args = parser.parse_args(argv)

    results = run_validation(DEFAULT_FIXTURES)

    if args.json:
        payload = {
            "disclaimer": MODEL_DISCLAIMER,
            "required_env_keys": list(REQUIRED_ENV_KEYS),
            "results": [
                {
                    "label": r.label,
                    "status": r.status.value,
                    "redacted_summary": json.loads(r.redacted_summary) if r.redacted_summary else None,
                    "error_detail": r.error_detail,
                }
                for r in results
            ],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_report(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())