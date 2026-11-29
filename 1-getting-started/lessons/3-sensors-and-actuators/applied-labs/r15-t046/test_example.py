import unittest

from example import FIXTURE, process_baseline, process_refactored

IMPLEMENTATIONS = (process_baseline, process_refactored)

CASES = {
    "normal": FIXTURE,
    "empty": [],
    "single": ['{"device_id":"A","timestamp":1,"reading":1}'],
    "same_time_other_device": [
        '{"device_id":"A","timestamp":1,"reading":1}',
        '{"device_id":"B","timestamp":1,"reading":1}',
    ],
    "bad_payloads": [
        "not json",
        '{"device_id":"A"}',
        '{"device_id":"A","timestamp":1,"reading":true}',
        "[1, 2]",
    ],
}


class TestContract(unittest.TestCase):
    def test_order_duplicate_and_string_reading(self):
        for fn in IMPLEMENTATIONS:
            with self.subTest(fn=fn.__name__):
                ok, bad = fn(FIXTURE)
                self.assertEqual([m["timestamp"] for m in ok], [1, 2])
                self.assertIn("duplicate A/1", bad)
                self.assertIn("reading must be numeric", bad)

    def test_boundary_empty(self):
        for fn in IMPLEMENTATIONS:
            with self.subTest(fn=fn.__name__):
                self.assertEqual(fn([]), ([], []))

    def test_boundary_same_time_different_device(self):
        for fn in IMPLEMENTATIONS:
            with self.subTest(fn=fn.__name__):
                ok, bad = fn(CASES["same_time_other_device"])
                self.assertEqual(len(ok), 2)
                self.assertEqual(bad, [])

    def test_failure_payloads(self):
        for fn in IMPLEMENTATIONS:
            with self.subTest(fn=fn.__name__):
                ok, bad = fn(CASES["bad_payloads"])
                self.assertEqual(ok, [])
                self.assertEqual(len(bad), 4)


class TestBeforeAfterEquivalence(unittest.TestCase):
    def test_refactor_matches_baseline_on_every_fixture(self):
        for name, raws in CASES.items():
            with self.subTest(case=name):
                self.assertEqual(process_baseline(raws), process_refactored(raws))


if __name__ == "__main__":
    unittest.main()
