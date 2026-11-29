import unittest

from example import evaluate


class TestDeliberatelyWrong(unittest.TestCase):
    def test_wrong_expected_accepted_count(self):
        r = evaluate(100, repeats=1)
        # Wrong on purpose: 100 messages give 98 accepted, not 100.
        self.assertEqual(r["accepted"], 100)


if __name__ == "__main__":
    unittest.main()
