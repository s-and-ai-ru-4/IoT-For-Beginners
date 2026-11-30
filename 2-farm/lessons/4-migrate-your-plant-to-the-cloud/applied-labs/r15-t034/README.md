# R15-T034: offline image-batch contract

Run from the repository root with Python 3:

```sh
python3 2-farm/lessons/4-migrate-your-plant-to-the-cloud/applied-labs/r15-t034/example.py
python3 -m unittest discover -s 2-farm/lessons/4-migrate-your-plant-to-the-cloud/applied-labs/r15-t034 -p "test_*.py"
```

The synthetic input `[[[0, 255], [128, 64]]]` has shape `(1, 2, 2)` and normalizes to `[[[0.0, 1.0], [0.5019607843137255, 0.25098039215686274]]]`. The callable `offline_adapter` is a deterministic mock that reports the received shape. It does not establish network behavior, authentication, provider-side preprocessing, inference, or model quality. It illustrates the lesson’s device-to-cloud handoff only at the local input-contract boundary. No dependency beyond the Python 3 standard library is required.
