"""Structural rubric for fictional translation security scenarios (R15-T035)."""

REQUIRED_FIELDS = ("asset", "threat", "control", "residual_risk")


def _check_required_fields(scenario):
    """Named responsibility extracted from the baseline rubric checker."""
    errors = [f"missing or empty {key}" for key in REQUIRED_FIELDS
              if not isinstance(scenario.get(key), str) or not scenario[key].strip()]
    return errors


def evaluate_baseline(scenario):
    """Original inline rubric implementation, retained for equivalence checks."""
    errors = []
    for key in REQUIRED_FIELDS:
        if not isinstance(scenario.get(key), str) or not scenario[key].strip():
            errors.append(f"missing or empty {key}")
    threat_id = scenario.get("threat_id")
    mitigates = scenario.get("mitigates", [])
    review = []
    if not isinstance(threat_id, str) or not threat_id.strip():
        errors.append("missing or empty threat_id")
    if not isinstance(mitigates, list):
        errors.append("mitigates must be a list")
    elif threat_id and threat_id not in mitigates:
        review.append("control is not linked to the named threat; human review required")
    return {"ok": not errors, "errors": errors, "review": review}


def evaluate_scenario(scenario):
    """Extracted checker; preserves the baseline result contract."""
    errors = _check_required_fields(scenario)
    threat_id = scenario.get("threat_id")
    mitigates = scenario.get("mitigates", [])
    review = []
    if not isinstance(threat_id, str) or not threat_id.strip():
        errors.append("missing or empty threat_id")
    if not isinstance(mitigates, list):
        errors.append("mitigates must be a list")
    elif threat_id and threat_id not in mitigates:
        review.append("control is not linked to the named threat; human review required")
    return {"ok": not errors, "errors": errors, "review": review}


SCENARIOS = [
    {"section": "translation services", "asset": "fictional phrasebook cache",
     "threat_id": "cache-disclosure", "threat": "private phrases exposed from a shared cache",
     "control": "encrypt each user's cache and restrict access by account",
     "mitigates": ["cache-disclosure"], "residual_risk": "an authorized account may still be compromised"},
    {"section": "application translations", "asset": "fictional menu translation bundle",
     "threat_id": "tampered-label", "threat": "a modified label misleads a user",
     "control": "review and sign translation bundles before release",
     "mitigates": ["tampered-label"], "residual_risk": "a reviewer can approve an incorrect translation"},
    {"section": "AI translation service", "asset": "fictional submitted support message",
     "threat_id": "message-retention", "threat": "a provider retains sensitive message text",
     "control": "remove personal fields before sending and document retention settings",
     "mitigates": ["message-retention"], "residual_risk": "context may still identify the sender"},
]


if __name__ == "__main__":
    for scenario in SCENARIOS:
        print({"section": scenario["section"], **evaluate_scenario(scenario)})
