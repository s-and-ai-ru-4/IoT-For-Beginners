import unittest

from example import WORKED_INPUTS, process


class TestDeliberatelyWrong(unittest.TestCase):
    def test_wrong_expected_order(self):
        accepted, _ = process(WORKED_INPUTS)
        order = [(m["device_id"], m["timestamp"]) for m in accepted]
        # Wrong on purpose: the correct order is [("A", 1), ("A", 2)].
        self.assertEqual(order, [("A", 2), ("A", 1)])


if __name__ == "__main__":
    unittest.main()
