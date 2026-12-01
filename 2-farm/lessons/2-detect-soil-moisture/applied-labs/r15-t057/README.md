# R15-T057: Moisture-Control Hysteresis (Evaluation Experiment)

- **Student:** Aden Malik (`2601010009`)
- **Lesson:** [Detect soil moisture](../../README.md)

## Scope and Limitations

This local Python 3 standard-library simulation models integer moisture readings in `0..1023` with hysteresis (`< 300` -> `on`, `> 600` -> `off`, `300..600` -> retain state). It makes no claims about real capacitive moisture sensors, pump hardware, or crop-yield accuracy.

## Evaluation Experiment

`run_evaluation_experiment()` compares three controlled hysteresis band widths (`narrow_band` 400/500, `default_band` 300/600, `wide_band` 200/700) on `[700, 250, 400, 550, 350, 650]` using transition count and `on_steps`. Wider bands reduce actuator chattering (fewer transitions) at the cost of slower response to moderate moisture changes.

## Invocation

```bash
python3 2-farm/lessons/2-detect-soil-moisture/applied-labs/r15-t057/example.py
python3 -m unittest discover -s 2-farm/lessons/2-detect-soil-moisture/applied-labs/r15-t057 -p "test_*.py"
```
