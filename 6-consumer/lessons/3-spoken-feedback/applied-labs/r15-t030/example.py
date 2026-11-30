"""Local security-scenario rubric and scenario assessment for spoken feedback (R15-T030).

Defines three fictional scenarios tied to 6-consumer/lessons/3-spoken-feedback,
a structural rubric checker, and three applied assessment questions with
executable checks using the Python 3 standard library only.

Note: Human review judges explanation quality; this checker verifies only the
stated structural rubric on local simulated fixtures.
"""

from __future__ import annotations

import json
import re
from typing import Any, Mapping, Sequence

REQUIRED_FIELDS: tuple[str, ...] = ("asset", "threat", "control", "residual_risk")

# Small transparent domain-keyword mapping for structural threat-control alignment.
THREAT_CONTROL_KEYWORDS: dict[str, set[str]] = {
    "ssml": {"ssml", "xml", "escape", "sanitize", "allowlist", "tag", "markup"},
    "xml": {"ssml", "xml", "escape", "sanitize", "allowlist", "tag", "markup"},
    "injection": {"ssml", "xml", "escape", "sanitize", "allowlist", "validate", "encode"},
    "timer": {"timer", "rest", "endpoint", "auth", "token", "rate", "bound", "hmac"},
    "rest": {"rest", "endpoint", "auth", "token", "bearer", "hmac", "rate"},
    "endpoint": {"endpoint", "rest", "auth", "token", "bearer", "hmac", "rate"},
    "voice": {"voice", "liveness", "biometric", "mfa", "pin", "spoof", "challenge", "passphrase"},
    "cloning": {"voice", "liveness", "biometric", "mfa", "pin", "spoof", "challenge", "passphrase"},
    "impersonation": {"voice", "liveness", "biometric", "mfa", "pin", "spoof", "challenge", "passphrase"},
    "spoof": {"voice", "liveness", "biometric", "mfa", "pin", "spoof", "challenge", "passphrase"},
}

STOPWORDS: set[str] = {
    "with", "from", "that", "this", "before", "after", "into", "over", "only",
    "user", "system", "device", "data", "risk", "high", "medium", "low",
}

SCENARIOS: list[dict[str, str]] = [
    {
        "id": "spoken-feedback-ssml-complete",
        "asset": "Smart speaker SSML text-to-speech pipeline and timer confirmation audio",
        "threat": "SSML injection alters spoken timer feedback or inserts deceptive pauses",
        "control": "XML-escape user-supplied timer labels and validate SSML tags against an allowlist",
        "residual_risk": "Low: validated SSML blocks tag injection, though locale text ambiguity still needs review",
    },
    {
        "id": "timer-endpoint-missing-asset",
        "asset": "",
        "threat": "Unauthenticated REST endpoint call triggers or cancels the device timer",
        "control": "Require a scoped bearer token and validate timer duration bounds on the REST endpoint",
        "residual_risk": "Medium: stolen tokens remain valid until rotation",
    },
    {
        "id": "voice-impersonation-unrelated-control",
        "asset": "Voice-triggered smart assistant account and spoken confirmation flow",
        "threat": "Voice cloning and deepfake impersonation spoof the user identity",
        "control": "Enforce TLS 1.3 on static weather icon image downloads",
        "residual_risk": "High: transport security for icon downloads does not mitigate voice impersonation",
    },
]


def _tokenize(text: str) -> set[str]:
    """Extract lowercase alphanumeric tokens of length >= 3."""
    return {tok for tok in re.findall(r"[a-z0-9]+", text.lower()) if len(tok) >= 3}


def _control_matches_threat(threat: str, control: str) -> tuple[bool, list[str]]:
    """Check whether control text shares domain terms with the named threat."""
    threat_tokens = _tokenize(threat)
    control_tokens = _tokenize(control)

    expected_terms: set[str] = set()
    for token in threat_tokens:
        if token in THREAT_CONTROL_KEYWORDS:
            expected_terms.update(THREAT_CONTROL_KEYWORDS[token])

    matched = sorted(control_tokens & expected_terms)
    if matched:
        return True, matched

    fallback_overlap = sorted((threat_tokens & control_tokens) - STOPWORDS)
    return bool(fallback_overlap), fallback_overlap


def evaluate_scenario(
    scenario: Mapping[str, Any],
    unrelated_policy: str = "review",
) -> dict[str, Any]:
    """Evaluate one fictional scenario against the structural rubric.

    unrelated_policy controls how an internally inconsistent (unrelated) control
    is categorized: 'review' (default, escalates to human review) or 'fail'.
    """
    if unrelated_policy not in {"review", "fail"}:
        raise ValueError(
            f"Unsupported unrelated_policy {unrelated_policy!r}: expected 'review' or 'fail'."
        )
    if not isinstance(scenario, Mapping):
        return {
            "id": None,
            "status": "fail",
            "missing_fields": list(REQUIRED_FIELDS),
            "matched_terms": [],
            "reason": "Scenario must be a mapping/object.",
            "human_review_required": True,
        }

    scenario_id = scenario.get("id")
    missing_fields = [
        field
        for field in REQUIRED_FIELDS
        if not isinstance(scenario.get(field), str) or not scenario[field].strip()
    ]
    if missing_fields:
        return {
            "id": scenario_id,
            "status": "fail",
            "missing_fields": missing_fields,
            "matched_terms": [],
            "reason": f"Missing or empty required field(s): {', '.join(missing_fields)}.",
            "human_review_required": True,
        }

    aligned, matched_terms = _control_matches_threat(
        scenario["threat"], scenario["control"]
    )
    if not aligned:
        return {
            "id": scenario_id,
            "status": unrelated_policy,
            "missing_fields": [],
            "matched_terms": [],
            "reason": (
                "Control appears unrelated to the named threat; "
                "flagged for human review."
                if unrelated_policy == "review"
                else "Control appears unrelated to the named threat (strict fail policy)."
            ),
            "human_review_required": True,
        }

    return {
        "id": scenario_id,
        "status": "pass",
        "missing_fields": [],
        "matched_terms": matched_terms,
        "reason": (
            "All required fields present and control aligns structurally with threat; "
            "human review still judges explanation quality."
        ),
        "human_review_required": False,
    }


def evaluate_all(
    scenarios: Sequence[Mapping[str, Any]] = SCENARIOS,
    unrelated_policy: str = "review",
) -> dict[str, Any]:
    """Evaluate a list of scenarios and summarize status counts."""
    results = [
        evaluate_scenario(item, unrelated_policy=unrelated_policy)
        for item in scenarios
    ]
    counts = {"pass": 0, "fail": 0, "review": 0}
    for res in results:
        counts[res["status"]] += 1
    return {"results": results, "counts": counts}


def check_applied_questions() -> list[dict[str, Any]]:
    """Return and verify the three applied scenario-assessment questions."""
    q1_result = evaluate_scenario(SCENARIOS[0])
    q2_result = evaluate_scenario(SCENARIOS[1])
    q3_review = evaluate_scenario(SCENARIOS[2], unrelated_policy="review")
    q3_fail = evaluate_scenario(SCENARIOS[2], unrelated_policy="fail")

    return [
        {
            "id": "Q1-predict-output",
            "question": "Predict the rubric status for scenario 'spoken-feedback-ssml-complete'.",
            "expected": "pass",
            "actual": q1_result["status"],
            "passed": q1_result["status"] == "pass",
            "rationale": (
                "All four fields (asset, threat, control, residual_risk) are non-empty "
                "and the control terms (xml, ssml, allowlist) match the SSML injection threat."
            ),
        },
        {
            "id": "Q2-diagnose-failure",
            "question": "Diagnose why scenario 'timer-endpoint-missing-asset' fails the rubric.",
            "expected": ["fail", ["asset"]],
            "actual": [q2_result["status"], q2_result["missing_fields"]],
            "passed": q2_result["status"] == "fail" and q2_result["missing_fields"] == ["asset"],
            "rationale": (
                "The 'asset' field is empty, so structural validation fails immediately "
                "even though threat, control, and residual_risk are populated."
            ),
        },
        {
            "id": "Q3-boundary-policy",
            "question": (
                "Choose the boundary policy ('review' vs 'fail') when an unrelated control "
                "is submitted in 'voice-impersonation-unrelated-control'."
            ),
            "expected": "review",
            "actual": q3_review["status"],
            "strict_policy_actual": q3_fail["status"],
            "passed": q3_review["status"] == "review" and q3_fail["status"] == "fail",
            "rationale": (
                "Flagging unrelated controls as 'review' is preferred over auto-failing because "
                "the keyword table is a shallow structural heuristic; human reviewers must judge "
                "whether an unfamiliar phrasing still mitigates the threat."
            ),
        },
    ]


def run_demo() -> dict[str, Any]:
    """Run the local scenario rubric evaluation and applied questions."""
    return {
        "simulation": True,
        "note": "Structural rubric check only; human review judges explanation quality.",
        "evaluation": evaluate_all(SCENARIOS),
        "applied_questions": check_applied_questions(),
    }


if __name__ == "__main__":
    print(json.dumps(run_demo(), indent=2))
