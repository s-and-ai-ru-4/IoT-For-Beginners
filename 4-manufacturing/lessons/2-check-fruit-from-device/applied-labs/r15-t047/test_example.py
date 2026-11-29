import json
import os
import subprocess
import sys
import unittest

from example import (
    EXPECTED_ACCEPTED_ORDER,
    EXPECTED_ERRORS,
    WORKED_INPUTS,
    WORKED_STEPS,
    explain,
    process,
)

HERE = os.path.dirname(os.path.abspath(__file__))


class TestWorkedExampleRegression(unittest.TestCase):
    def test_worked_steps_match_documented_trace(self):
        self.assertEqual(explain(WORKED_INPUTS), WORKED_STEPS)

    def test_worked_output_order_and_errors(self):
        accepted, errors = process(WORKED_INPUTS)
        order = [(m["device_id"], m["timestamp"]) for m in accepted]
        self.assertEqual(order, EXPECTED_ACCEPTED_ORDER)
        self.assertEqual(errors, EXPECTED_ERRORS)

    def test_exact_example_runs_in_fresh_process(self):
        result = subprocess.run(
            [sys.executable, os.path.join(HERE, "example.py")],
            capture_output=True, text=True, check=True,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        out = json.loads(result.stdout)
        self.assertEqual(out["steps"], WORKED_STEPS)
        self.assertEqual(out["accepted_order"], [["A", 1], ["A", 2]])
        self.assertEqual(out["errors"], EXPECTED_ERRORS)


class TestBoundaryAndFailure(unittest.TestCase):
    def test_empty_input(self):
        self.assertEqual(process([]), ([], []))

    def test_single_message(self):
        ok, bad = process(['{"device_id":"A","timestamp":1,"reading":1}'])
        self.assertEqual(len(ok), 1)
        self.assertEqual(bad, [])

    def test_same_timestamp_different_device_is_not_duplicate(self):
        ok, bad = process([
            '{"device_id":"A","timestamp":1,"reading":1}',
            '{"device_id":"B","timestamp":1,"reading":1}',
        ])
        self.assertEqual(len(ok), 2)
        self.assertEqual(bad, [])

    def test_bad_payloads_all_rejected(self):
        ok, bad = process([
            "not json",
            '{"device_id":"A"}',
            '{"device_id":"A","timestamp":1,"reading":true}',
            "[1, 2]",
        ])
        self.assertEqual(ok, [])
        self.assertEqual(len(bad), 4)


if __name__ == "__main__":
    unittest.main()
