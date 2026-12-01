# R15-T060: Security-Scenario Rubric (Compare Two Approaches)

- **Student:** Aden Malik (`2601010009`)
- **Lesson:** [Run your fruit detector on the edge](../../README.md)

## Scope and Limitations

This local Python 3 standard-library example defines three fictional edge-deployment scenarios (`asset`, `threat`, `control`, `residual-risk`) and compares the direct rubric checker (`check_scenario_direct`) against an explicit expected-result table (`EXPECTED_RESULT_TABLE`) on identical inputs. Human review judges the explanation; the checker only verifies the structural rubric and makes no claims about real edge hardware or trained-model performance.

## Invocation

```bash
python3 4-manufacturing/lessons/3-run-fruit-detector-edge/applied-labs/r15-t060/example.py
python3 -m unittest discover -s 4-manufacturing/lessons/3-run-fruit-detector-edge/applied-labs/r15-t060 -p "test_*.py"
```
