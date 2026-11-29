"""R15-T049: security-scenario rubric, failure and recovery example.

SIMULATION: the scenarios are fictional and the checker only verifies a
stated STRUCTURAL rubric. It does not judge whether an explanation is good;
that is left to human review. No device, model, cloud service or network is
used, so nothing here proves real-device or real-service security.
"""
import json
import sys

REQUIRED = ("asset", "threat", "control", "residual_risk")
LEVELS = ("low", "medium", "high")

# Rubric: which control wording is considered related to which threat wording.
THREAT_CONTROLS = {
    "tamper": ("checksum", "signature", "read-only", "integrity"),
    "network": ("firewall", "authentication", "password", "disable"),
    "privacy": ("encrypt", "access control", "delete", "local"),
}


def _text(value):
    return value.strip() if isinstance(value, str) else ""


def check_scenario(scenario):
    """Return {"status": "pass" | "fail" | "review", "reasons": [...]}.

    fail   : structurally incomplete or inconsistent
    review : structurally complete but the control does not address the
             named threat, so a human must look at it
    pass   : complete and consistent
    """
    if not isinstance(scenario, dict):
        return {"status": "fail", "reasons": ["scenario is not an object"]}

    reasons = [
        "missing or empty field: " + field
        for field in REQUIRED
        if not _text(scenario.get(field))
    ]
    if reasons:
        return {"status": "fail", "reasons": reasons}

    if not any(level in scenario["residual_risk"].lower() for level in LEVELS):
        return {"status": "fail",
                "reasons": ["residual_risk must state low, medium or high"]}

    threat = scenario["threat"].lower()
    control = scenario["control"].lower()
    category = next((key for key in THREAT_CONTROLS if key in threat), None)
    if category is None:
        return {"status": "review",
                "reasons": ["threat is not recognised by the rubric"]}
    if not any(word in control for word in THREAT_CONTROLS[category]):
        return {"status": "review",
                "reasons": ["control does not address threat category '%s'" % category]}
    return {"status": "pass", "reasons": []}


def check_all(items):
    """Check every item. Never raises: a bad item is reported and the next
    item is still checked, which is the recovery behaviour."""
    results = []
    for index, item in enumerate(items):
        name = item.get("name", "") if isinstance(item, dict) else ""
        results.append({"index": index, "name": name, **check_scenario(item)})
    return results


SCENARIOS = [
    {   # complete and consistent -> pass
        "name": "model file tampering",
        "asset": "fruit-quality model file stored on the edge device",
        "threat": "tampering: the model file is replaced with a malicious one",
        "control": "verify a checksum of the model file before loading it",
        "residual_risk": "low: an attacker with root access could still alter the checker",
    },
    {   # no asset -> fail
        "name": "missing asset",
        "asset": "",
        "threat": "unauthorised network access to the device",
        "control": "enable a firewall and require authentication",
        "residual_risk": "medium: weak passwords may still be chosen",
    },
    {   # control unrelated to the named threat -> review
        "name": "unrelated control",
        "asset": "camera images of fruit on the edge device",
        "threat": "unauthorised network access to the device",
        "control": "increase the camera resolution",
        "residual_risk": "high: network access is still open",
    },
]

# Failure and recovery input: an invalid item, a non-object, then a valid one.
RECOVERY_INPUT = [SCENARIOS[1], "not a scenario", SCENARIOS[0]]

if __name__ == "__main__":
    print(json.dumps({
        "python": sys.version.split()[0],
        "note": "structural rubric only; human review judges the explanation",
        "scenario_results": check_all(SCENARIOS),
        "recovery_results": check_all(RECOVERY_INPUT),
    }, indent=2))
