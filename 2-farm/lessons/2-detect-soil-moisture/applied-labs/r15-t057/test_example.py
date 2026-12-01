"""Regression and boundary tests for R15-T057 soil-moisture hysteresis."""

import unittest

from example import run_evaluation_experiment, simulate_watering


class TestSoilMoistureHysteresis(unittest.TestCase):
    def test_contract_sequence(self) -> None:
        self.assertEqual(
            simulate_watering([700, 250, 400, 650]),
            ["off", "on", "on", "off"],
        )

    def test_boundary_thresholds_retain_state(self) -> None:
        self.assertEqual(simulate_watering([300, 600], initial_state="off"), ["off", "off"])
        self.assertEqual(simulate_watering([300, 600], initial_state="on"), ["on", "on"])
        self.assertEqual(simulate_watering([0, 1023]), ["on", "off"])

    def test_out_of_range_and_non_int_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulate_watering([-1])
        with self.assertRaises(ValueError):
            simulate_watering([1024])
        with self.assertRaises(ValueError):
            simulate_watering([True])  # type: ignore[list-item]

    def test_three_config_evaluation(self) -> None:
        exp = run_evaluation_experiment()
        self.assertEqual(len(exp["comparisons"]), 3)
        by_name = {item["config"]: item for item in exp["comparisons"]}
        self.assertGreaterEqual(by_name["narrow_band"]["transitions"], by_name["wide_band"]["transitions"])


if __name__ == "__main__":
    unittest.main()
