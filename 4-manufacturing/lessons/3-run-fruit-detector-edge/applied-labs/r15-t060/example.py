"""Local edge-detector security-scenario rubric with expected-table comparison (R15-T060).

Tied to 4-manufacturing/lessons/3-run-fruit-detector-edge (fictional scenarios only).
Human review judges the explanation; this checker verifies only the structural rubric.
"""

from __future__ import annotations

import json
from typing import Any

REQUIRED_FIELDS = ("asset", "threat", "control", "residual-risk")

THREAT_CONTROL_KEYWORDS: dict[str, tuple[str, ...]] = {
    "container_tampering": ("sign", "digest", "verify", "immutable", "registry"),
    "model_theft": ("encrypt", "access", "permission", "acl", "key"),
    "unauthenticated_endpoint": ("auth", "token", "tls", "mtls", "firewall"),
}


def check_scenario_direct(scenario: dict[str, Any]) -> str:
    """Direct rubric checker returning 'pass', 'flag_for_review', or 'fail'."""
    for field in REQUIRED_FIELDS:
        val = scenario.get(field)
        if not isinstance(val, str) or not val.strip():
            return "fail"

    threat_type = str(scenario.get("threat_type", "")).strip()
    control_text = scenario["control"].lower()
    if threat_type in THREAT_CONTROL_KEYWORDS:
        if not any(kw in control_text for kw in THREAT_CONTROL_KEYWORDS[threat_type]):
            return "flag_for_review"

    return "pass"


FICTIONAL_SCENARIOS: list[dict[str, Any]] = [
    {
        "id": "E1-complete",
        "asset": "Edge fruit-detector container image",
        "threat": "Container image tampering before deployment",
        "threat_type": "container_tampering",
        "control": "Verify signed image digest from private registry",
        "residual-risk": "Low if signing keys remain protected",
    },
    {
        "id": "E2-missing-asset",
        "asset": "",
        "threat": "Model weights theft from edge device",
        "threat_type": "model_theft",
        "control": "Encrypt model volume and restrict host ACL",
        "residual-risk": "Low if root access is restricted",
    },
    {
        "id": "E3-unrelated-control",
        "asset": "Local HTTP prediction endpoint on port 80",
        "threat": "Unauthenticated requests to edge inference API",
        "threat_type": "unauthenticated_endpoint",
        "control": "Paint the factory conveyor belt yellow",
        "residual-risk": "High; endpoint remains unauthenticated",
    },
]

EXPECTED_RESULT_TABLE: dict[str, str] = {
    "E1-complete": "pass",
    "E2-missing-asset": "fail",
    "E3-unrelated-control": "flag_for_review",
}


def compare_direct_vs_table() -> list[dict[str, Any]]:
    """Compare direct rubric checker against the explicit expected-result table."""
    rows: list[dict[str, Any]] = []
    for scenario in FICTIONAL_SCENARIOS:
        sid = scenario["id"]
        direct = check_scenario_direct(scenario)
        expected = EXPECTED_RESULT_TABLE[sid]
        rows.append(
            {
                "id": sid,
                "direct": direct,
                "expected_table": expected,
                "match": direct == expected,
            }
        )
    return rows


if __name__ == "__main__":
    print(json.dumps(compare_direct_vs_table(), indent=2))
