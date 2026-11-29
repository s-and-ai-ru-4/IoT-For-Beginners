import json
import os
import subprocess
import sys
import unittest

from example import SIZES, evaluate, expected_counts, make_fixture, process, run_experiment

HERE = os.path.dirname(os.path.abspath(__file__))


class TestContract(unittest.TestCase):
    def test_order_duplicate_and_string_reading(self):
        raws = [
            '{"device_id":"A","timestamp":2,"reading":1}',
            '{"device_id":"A","timestamp":1,"reading":2}',
            '{"device_id":"A","timestamp":1,"reading":2}',
            '{"device_id":"B","timestamp":3,"reading":"hot"}',
        ]
        ok, bad = process(raws)
        self.assertEqual([m["timestamp"] for m in ok], [1, 2])
        self.assertIn("duplicate A/1", bad)
        self.assertIn("reading must be numeric", bad)


class TestExperimentCorrectness(unittest.TestCase):
    def test_each_size_is_correct(self):
        for n in SIZES:
            with self.subTest(size=n):
                r = evaluate(n, repeats=1)
                exp = expected_counts(n)
                self.assertEqual(r["accepted"], exp["accepted"])
                self.assertEqual(r["duplicates"], exp["duplicates"])
                self.assertEqual(r["string_readings"], exp["string_readings"])
                self.assertTrue(r["sorted_ascending"])

    def test_fixture_is_deterministic(self):
        self.assertEqual(make_fixture(100), make_fixture(100))

    def test_fixture_input_is_unsorted(self):
        stamps = [json.loads(r)["timestamp"] for r in make_fixture(10)[:8]]
        self.assertNotEqual(stamps, sorted(stamps))

    def test_experiment_reports_three_sizes_with_valid_timings(self):
        results = run_experiment()
        self.assertEqual([r["size"] for r in results], list(SIZES))
        for r in results:
            self.assertGreater(r["best_seconds"], 0)

    def test_exact_example_runs_in_fresh_process(self):
        result = subprocess.run(
            [sys.executable, os.path.join(HERE, "example.py")],
            capture_output=True, text=True, check=True,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
        )
        out = json.loads(result.stdout)
        self.assertEqual([r["size"] for r in out["results"]], list(SIZES))
        for r in out["results"]:
            self.assertEqual(r["accepted"], expected_counts(r["size"])["accepted"])


class TestBoundaryAndFailure(unittest.TestCase):
    def test_empty_input(self):
        self.assertEqual(process([]), ([], []))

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
