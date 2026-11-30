import unittest

from example import CONFIGURATIONS, compare_configurations, validate_config


class LaunchConfigTests(unittest.TestCase):
    def test_missing_command_fails(self):
        result = validate_config({"args": [], "env": {}})
        self.assertFalse(result["ok"])
        self.assertIn("command must be a non-empty string", result["errors"])

    def test_string_instead_of_argument_array_fails(self):
        result = validate_config({"command": "python3", "args": "app.py", "env": {}})
        self.assertFalse(result["ok"])
        self.assertIn("args must be an array of strings", result["errors"])

    def test_valid_record_is_redacted_and_not_executed(self):
        result = validate_config(CONFIGURATIONS[1]["config"])
        self.assertTrue(result["ok"])
        self.assertEqual(result["summary"]["environment_keys"], ["API_TOKEN", "MODE"])
        self.assertEqual(result["summary"]["environment_values"],
                         {"API_TOKEN": "<redacted>", "MODE": "<redacted>"})
        self.assertNotIn("sample-secret", repr(result))

    def test_three_case_contract_comparison(self):
        rows = compare_configurations()
        self.assertEqual(len(rows), 3)
        self.assertEqual([row["ok"] for row in rows], [True, True, False])
        self.assertEqual([row["argument_count"] for row in rows], [1, 3, None])


if __name__ == "__main__":
    unittest.main()
