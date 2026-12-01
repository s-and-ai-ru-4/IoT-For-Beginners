"""Unit tests for the local plant watering hysteresis example."""

from pathlib import Path
import subprocess
import sys
import unittest

LAB_DIR = Path(__file__).resolve().parent
if str(LAB_DIR) not in sys.path:
    sys.path.insert(0, str(LAB_DIR))

import example  # noqa: E402


class PlantWateringTests(unittest.TestCase):
    """Covers normal, boundary, invalid-input, sequence, and failure paths."""

    def test_disclaimer_states_simplified_simulation(self) -> None:
        disclaimer_lower = example.MODEL_DISCLAIMER.lower()
        self.assertIn("simplified local teaching example", disclaimer_lower)
        self.assertIn("not model", disclaimer_lower)

    def test_below_low_threshold_turns_on(self) -> None:
        self.assertEqual(example.process_reading(250, "off"), ("on", None))
        self.assertEqual(example.process_reading(0, "off"), ("on", None))
        self.assertEqual(example.process_reading(299, "off"), ("on", None))

    def test_above_high_threshold_turns_off(self) -> None:
        self.assertEqual(example.process_reading(650, "on"), ("off", None))
        self.assertEqual(example.process_reading(1023, "on"), ("off", None))
        self.assertEqual(example.process_reading(601, "on"), ("off", None))

    def test_inclusive_boundary_low_300_retains_state(self) -> None:
        # 300 is NOT below 300, so it retains previous state
        self.assertEqual(example.process_reading(300, "on"), ("on", None))
        self.assertEqual(example.process_reading(300, "off"), ("off", None))

    def test_inclusive_boundary_high_600_retains_state(self) -> None:
        # 600 is NOT above 600, so it retains previous state
        self.assertEqual(example.process_reading(600, "on"), ("on", None))
        self.assertEqual(example.process_reading(600, "off"), ("off", None))

    def test_mid_range_retains_state(self) -> None:
        for val in (300, 400, 450, 500, 600):
            with self.subTest(value=val):
                self.assertEqual(example.process_reading(val, "on"), ("on", None))
                self.assertEqual(example.process_reading(val, "off"), ("off", None))

    def test_invalid_negative_rejected(self) -> None:
        for bad in (-1, -5, -100):
            with self.subTest(value=bad):
                state, reason = example.process_reading(bad, "off")
                self.assertEqual(state, "rejected")
                self.assertIsNotNone(reason)
                self.assertIn("out of valid range", reason)

    def test_invalid_above_max_rejected(self) -> None:
        for bad in (1024, 1025, 2000):
            with self.subTest(value=bad):
                state, reason = example.process_reading(bad, "on")
                self.assertEqual(state, "rejected")
                self.assertIsNotNone(reason)
                self.assertIn("out of valid range", reason)

    def test_boolean_rejected(self) -> None:
        state, reason = example.process_reading(True, "off")
        self.assertEqual(state, "rejected")
        self.assertIn("boolean", reason.lower())

    def test_float_rejected(self) -> None:
        state, reason = example.process_reading(300.5, "off")
        self.assertEqual(state, "rejected")
        self.assertIn("integer", reason.lower())

    def test_sequence_matches_expected_outputs(self) -> None:
        steps = example.run_sequence(example.DEFAULT_FIXTURES)
        by_label = {step.label: step for step in steps}
        for label, expected in example.EXPECTED_OUTPUTS.items():
            with self.subTest(label=label):
                self.assertEqual(
                    by_label[label].output_state,
                    expected,
                    f"For {label}: expected {expected}, got {by_label[label].output_state}",
                )

    def test_core_requirement_700_250_400_650(self) -> None:
        """Starting off, readings [700,250,400,650] produce [off,on,on,off]."""
        core_fixtures = (
            example.MoistureReading("r1", 700),
            example.MoistureReading("r2", 250),
            example.MoistureReading("r3", 400),
            example.MoistureReading("r4", 650),
        )
        steps = example.run_sequence(core_fixtures)
        outputs = [s.output_state for s in steps]
        self.assertEqual(outputs, ["off", "on", "on", "off"])

    def test_boundary_300_600_retain_previous(self) -> None:
        """300 and 600 retain the previous state."""
        # Start with on, then 300 should retain on
        steps = example.run_sequence(
            [example.MoistureReading("start", 250), example.MoistureReading("b300", 300)]
        )
        self.assertEqual(steps[0].output_state, "on")
        self.assertEqual(steps[1].output_state, "on")

        # Start with off, then 600 should retain off
        steps = example.run_sequence(
            [example.MoistureReading("start", 700), example.MoistureReading("b600", 600)]
        )
        self.assertEqual(steps[0].output_state, "off")
        self.assertEqual(steps[1].output_state, "off")

    def test_rejected_readings_do_not_change_state(self) -> None:
        """Invalid readings are rejected and state is retained."""
        fixtures = (
            example.MoistureReading("start", 250),  # on
            example.MoistureReading("bad", -1),     # rejected
            example.MoistureReading("after", 400),  # should still be on
        )
        steps = example.run_sequence(fixtures)
        self.assertEqual(steps[0].output_state, "on")
        self.assertEqual(steps[1].output_state, "rejected")
        self.assertEqual(steps[2].output_state, "on")
        self.assertEqual(steps[2].previous_state, "on")

    def test_deliberate_wrong_result_fails(self) -> None:
        """A deliberately wrong expected table makes verification fail."""
        wrong_table = dict(example.EXPECTED_OUTPUTS)
        wrong_table["below_low"] = "off"  # 250 should be "on", not "off"
        steps = example.run_sequence(example.DEFAULT_FIXTURES)
        by_label = {step.label: step for step in steps}
        self.assertNotEqual(by_label["below_low"].output_state, wrong_table["below_low"])

    def test_cli_runs_cleanly_in_fresh_process(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(LAB_DIR / "example.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        self.assertIn("Simulation notice", proc.stdout)
        self.assertIn("LOW=300", proc.stdout)
        self.assertIn("HIGH=600", proc.stdout)
        self.assertIn("start_high", proc.stdout)
        self.assertIn("below_low", proc.stdout)
        self.assertIn("invalid_negative", proc.stdout)
        self.assertIn("rejected", proc.stdout)


if __name__ == "__main__":
    unittest.main()