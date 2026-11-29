# R15-T049: security-scenario rubric (failure and recovery example)

## Scope
Three fictional security scenarios for running a fruit detector on an edge device, each encoded as `asset`, `threat`, `control` and `residual_risk`, and a small rubric checker.

Lesson section: Run your fruit detector on the edge (`4-manufacturing/lessons/3-run-fruit-detector-edge`).

## What the checker does and does not do
The checker verifies only a **structural** rubric:

| Outcome | Meaning |
|---------|---------|
| `pass` | All four fields present, residual risk states low, medium or high, and the control is related to the named threat category |
| `fail` | A field is missing or empty, residual risk states no level, or the input is not an object |
| `review` | Structurally complete, but the control does not address the named threat, or the threat is not recognised. A human must decide. |

A `pass` does **not** mean the security reasoning is good. Human review judges the explanation; the checker only verifies the stated structure. The threat/control relationship is a small keyword table in `example.py`, a simplification that a human reviewer should overrule when it is wrong.

## The three scenarios
1. **model file tampering**: complete, consistent, `pass`.
2. **missing asset**: no asset stated, `fail`.
3. **unrelated control**: control (higher camera resolution) does not address unauthorised network access, `review`.

## Failure and recovery
`check_all` never raises. For the input `[missing-asset scenario, "not a scenario", complete scenario]` it reports `fail` with the reason `missing or empty field: asset`, reports `fail` with `scenario is not an object`, then reports `pass` for the next valid input. The error is explained and checking continues.

## Files
- `example.py`: rubric checker, three scenarios and the recovery demonstration.
- `test_example.py`: scenario, failure, recovery and fresh-process tests.
- `demo_wrong.py`: a deliberately wrong expected status, outside the `test_*.py` pattern, showing a wrong result fails with a non-zero exit.

## Prerequisites
Python 3 standard library and a local checkout. No device, model download, GPU, paid provider, credentials or network is needed.

## Run
From the repository root:

    python3 -m unittest discover -s 4-manufacturing/lessons/3-run-fruit-detector-edge/applied-labs/r15-t049 -p "test_*.py"

Print the results:

    python3 4-manufacturing/lessons/3-run-fruit-detector-edge/applied-labs/r15-t049/example.py

## Limitations
The scenarios are fictional and the data is local. This example does not establish real device security, real attacker behaviour, cloud service behaviour or trained-model performance, and it makes no claim about them.
