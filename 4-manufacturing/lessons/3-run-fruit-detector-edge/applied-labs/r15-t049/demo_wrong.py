import unittest

from example import SCENARIOS, check_scenario


class TestDeliberatelyWrong(unittest.TestCase):
    def test_wrong_expected_status(self):
        # Wrong on purpose: an unrelated control is "review", not "pass".
        self.assertEqual(check_scenario(SCENARIOS[2])["status"], "pass")


if __name__ == "__main__":
    unittest.main()
