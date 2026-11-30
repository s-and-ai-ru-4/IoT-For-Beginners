# R15-T030: Security-Scenario Rubric — Scenario Assessment

## How this example illustrates the lesson

In [Set a timer and provide spoken feedback](../../README.md), an IoT device calls a serverless REST endpoint to obtain a timer duration and uses Speech Synthesis Markup Language (SSML) with a speech service to generate spoken confirmation audio—while the lesson also highlights voice-cloning impersonation risks. Because automated checks cannot judge the depth or realism of security reasoning on their own, this example separates:

- **Structural rubric verification (automated):** checks that all four fields (`asset`, `threat`, `control`, `residual_risk`) are non-empty and that the control contains domain terms aligned with the named threat.
- **Explanation quality (human review):** reviewers judge whether the threat model, control effectiveness, and residual risk rationale actually hold in context.

### Fictional lesson-linked scenarios

1. **`spoken-feedback-ssml-complete` (`pass`):** Protects the SSML spoken-feedback pipeline against SSML tag injection via XML escaping and tag allowlisting.
2. **`timer-endpoint-missing-asset` (`fail`):** Leaves `asset` empty on a REST timer-endpoint scenario, failing structural completeness (`missing_fields: ["asset"]`).
3. **`voice-impersonation-unrelated-control` (`review`):** Pairs a voice-cloning impersonation threat with TLS 1.3 for weather icon downloads; flagged for human review because the control does not address voice spoofing.

## Applied Assessment Questions

1. **Q1 — Predict an output:** What rubric verdict does `evaluate_scenario` return for `spoken-feedback-ssml-complete`?
   - **Answer:** `"pass"`.
   - **Rationale:** All four required fields are non-empty and the control keywords (`xml`, `ssml`, `allowlist`) structurally match the SSML injection threat.
   - **Executable check:** `test_three_fictional_scenarios_pass_fail_and_review` and `check_applied_questions()` (`Q1-predict-output`).
2. **Q2 — Diagnose a failure:** Why does `timer-endpoint-missing-asset` fail the structural rubric?
   - **Answer:** Status `"fail"` with `missing_fields == ["asset"]`.
   - **Rationale:** Required-field validation checks every field before threat-control matching; an empty `asset` fails completeness regardless of valid `threat`, `control`, and `residual_risk`.
   - **Executable check:** `test_missing_asset_reports_asset_field` and `check_applied_questions()` (`Q2-diagnose-failure`).
3. **Q3 — Choose a boundary policy:** When a control shares no domain terms with the threat (as in `voice-impersonation-unrelated-control`), should the checker default to `unrelated_policy="review"` or `unrelated_policy="fail"`?
   - **Answer:** `"review"` (recommended default).
   - **Rationale:** A small keyword table is a shallow heuristic that can miss valid controls phrased with unfamiliar synonyms. Escalating to `"review"` flags weak or mismatched controls for human judgment without falsely certifying them as `"pass"` or blindly rejecting legitimate phrasing as `"fail"`.
   - **Executable check:** `test_boundary_unrelated_policy_review_vs_fail_and_invalid_policy` and `check_applied_questions()` (`Q3-boundary-policy`).

## Where simplifications stop

- **Fictional local scenarios only:** no real smart-speaker hardware, serverless REST endpoints, or speech-service API calls are executed.
- **Structural heuristic only:** keyword matching verifies surface alignment, not real-world cryptographic strength, SSML parser safety, or voice-biometric accuracy. Human review remains mandatory for explanation quality.

## Prerequisites and invocation

Requires **Python 3** (standard library only). Run from the repository root:

```sh
python3 6-consumer/lessons/3-spoken-feedback/applied-labs/r15-t030/example.py
python3 -m unittest discover -s 6-consumer/lessons/3-spoken-feedback/applied-labs/r15-t030 -p "test_*.py"
```

Expected unit-test result: `6` tests discovered and passing (`OK`, exit code `0`). An intentional wrong assertion fails with a non-zero exit code.
