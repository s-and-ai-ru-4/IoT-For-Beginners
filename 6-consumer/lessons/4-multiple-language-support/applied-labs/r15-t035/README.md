# R15-T035: translation security scenario rubric

Run from the repository root with Python 3:

```sh
python3 6-consumer/lessons/4-multiple-language-support/applied-labs/r15-t035/example.py
python3 -m unittest discover -s 6-consumer/lessons/4-multiple-language-support/applied-labs/r15-t035 -p "test_*.py"
```

The local fixture contains three fictional cases tied to the lesson's translation service, application translation, and AI translation sections. Each has an asset, threat, control, and residual risk; the checker requires a `threat_id` and a `mitigates` link. A complete case passes, a missing asset fails, and a control linked to another threat adds a human-review flag. This is a structural teaching rubric only: it cannot judge control quality, translation accuracy, or real service security. The extracted required-field check is tested against the original baseline on the same fixtures. Python 3 standard library only.
