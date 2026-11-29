import unittest

from example import FIXTURE, process_refactored


class TestDeliberatelyWrong(unittest.TestCase):
    def test_wrong_expected_order(self):
        ok, _ = process_refactored(FIXTURE)
        # Wrong on purpose: the correct order is [1, 2].
        self.assertEqual([m["timestamp"] for m in ok], [2, 1])


if __name__ == "__main__":
    unittest.main()
