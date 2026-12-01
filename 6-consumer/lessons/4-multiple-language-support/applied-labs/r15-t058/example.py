"""Local security-scenario rubric checker with failure and recovery (R15-T058).

Tied to 6-consumer/lessons/4-multiple-language-support (fictional scenarios only).
Human review judges the explanation; this checker verifies only the structural rubric.
"""

from __future__ import annotations

import json
from typing import Any

REQUIRED_FIELDS = ("asset", "threat", "control", "residual-risk")

THREAT_CONTROL_KEYWORDS: dict[str, tuple[str, ...]] = {
    "api_key_leak": ("key", "secret", "vault", "redact", "rotate", "env"),
    "eavesdropping": ("tls", "encrypt", "https", "certificate"),
    "prompt_injection": ("sanitize", "validate", "allowlist", "escape"),
}


def check_scenario(scenario: dict[str, Any]) -> dict[str, Any]:
    """Validate a single security scenario against the structural rubric.

    Returns a dict with:
    - status: 'pass', 'flag_for_review', or 'fail'
    - errors: list of missing/invalid field messages
    - flags: list of consistency warnings
    """
    errors: list[str] = []
    flags: list[str] = []

    for field in REQUIRED_FIELDS:
        val = scenario.get(field)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"missing or empty required field: {field}")

    if errors:
        return {"status": "fail", "errors": errors, "flags": flags}

    threat_type = str(scenario.get("threat_type", "")).strip()
    control_text = scenario["control"].lower()
    if threat_type in THREAT_CONTROL_KEYWORDS:
        keywords = THREAT_CONTROL_KEYWORDS[threat_type]
        if not any(kw in control_text for kw in keywords):
            flags.append(
                f"control appears unrelated to threat '{threat_type}'; flagged for human review"
            )

    status = "flag_for_review" if flags else "pass"
    return {"status": status, "errors": errors, "flags": flags}


FICTIONAL_SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "S1-complete",
        "asset": "Translator API subscription key on smart speaker",
        "threat": "API key leak via hardcoded config",
        "threat_type": "api_key_leak",
        "control": "Store key in environment variables and rotate regularly",
        "residual-risk": "Low if host environment is access-controlled",
    },
    {
        "id": "S2-missing-asset",
        "asset": "",
        "threat": "Eavesdropping on translated audio stream",
        "threat_type": "eavesdropping",
        "control": "Enforce TLS encryption for all speech endpoints",
        "residual-risk": "Low; metadata sizes remain visible",
    },
    {
        "id": "S3-unrelated-control",
        "asset": "Translated user utterance payload",
        "threat": "Eavesdropping on unencrypted network traffic",
        "threat_type": "eavesdropping",
        "control": "Use a 4-space indentation style in Python files",
        "residual-risk": "High; traffic remains unencrypted",
    },
]


def run_failure_and_recovery_demo() -> dict[str, Any]:
    """Demonstrate failure on missing asset, then recovery on the next valid scenario."""
    missing_asset_result = check_scenario(FICTIONAL_SCENARIOS[1])
    recovered_result = check_scenario(FICTIONAL_SCENARIOS[0])
    flagged_result = check_scenario(FICTIONAL_SCENARIOS[2])
    return {
        "failure_case": {"scenario": FICTIONAL_SCENARIOS[1]["id"], "result": missing_asset_result},
        "recovery_case": {"scenario": FICTIONAL_SCENARIOS[0]["id"], "result": recovered_result},
        "flagged_case": {"scenario": FICTIONAL_SCENARIOS[2]["id"], "result": flagged_result},
    }


if __name__ == "__main__":
    print(json.dumps(run_failure_and_recovery_demo(), indent=2))
