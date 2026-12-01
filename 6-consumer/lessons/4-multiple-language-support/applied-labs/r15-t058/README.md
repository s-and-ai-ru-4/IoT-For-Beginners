# R15-T058: Security-Scenario Rubric (Failure and Recovery Example)

- **Student:** Aden Malik (`2601010009`)
- **Lesson:** [Support multiple languages](../../README.md)

## Scope and Limitations

This local Python 3 standard-library example defines three fictional scenarios tied to multi-language IoT speech translation and checks structural completeness (`asset`, `threat`, `control`, `residual-risk`) plus keyword-level threat/control alignment. Human review judges the explanation; the checker only verifies the structural rubric and makes no claims about real cloud services or speech-model accuracy.

## Failure and Recovery

1. **Invalid/missing-data case (`S2-missing-asset`):** Empty `asset` fails with `"missing or empty required field: asset"`.
2. **Recovery (`S1-complete`):** The next valid scenario with all four fields and a key-management control passes (`status: "pass"`).
3. **Consistency flag (`S3-unrelated-control`):** A control unrelated to `eavesdropping` is flagged (`status: "flag_for_review"`).

## Invocation

```bash
python3 6-consumer/lessons/4-multiple-language-support/applied-labs/r15-t058/example.py
python3 -m unittest discover -s 6-consumer/lessons/4-multiple-language-support/applied-labs/r15-t058 -p "test_*.py"
```
