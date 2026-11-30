# R15-T037: local launch configuration validation

Run from the repository root with Python 3:

```sh
python3 2-farm/lessons/5-migrate-application-to-the-cloud/applied-labs/r15-t037/example.py
python3 -m unittest discover -s 2-farm/lessons/5-migrate-application-to-the-cloud/applied-labs/r15-t037 -p "test_*.py"
```

Three fixtures compare a minimal valid configuration, a valid configuration with three arguments and two named environment keys, and an invalid single-string argument value. The metric is contract correctness plus argument/environment-key counts, not runtime or model accuracy. The valid output keeps command and argument boundaries, names keys, and replaces every environment value with `<redacted>`. No subprocess is launched. This local simulation illustrates configuration boundaries and secret handling only; it does not establish cloud deployment behavior. Python 3 standard library only.
