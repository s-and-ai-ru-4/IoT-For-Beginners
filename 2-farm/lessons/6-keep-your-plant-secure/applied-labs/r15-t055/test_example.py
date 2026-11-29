"""Unit tests for R15-T055 baseline and refactored message processor."""

import unittest

from example import (
    process_messages_baseline,
    process_messages_refactored,
    validate_message,
)


class TestMessageValidationRefactor(unittest.TestCase):
    def setUp(self):
        self.fixture = [
            '{"device_id": "A", "timestamp": 2, "reading": 410}',
            '{"device_id": "A", "timestamp": 1, "reading": 405}',
            '{"device_id": "A", "timestamp": 1, "reading": 405}',
            '{"device_id": "A", "timestamp": 3, "reading": "420"}',
        ]

    def test_ordering_duplicate_reporting_and_string_rejection(self):
        result = process_messages_refactored(self.fixture)
        self.assertEqual(
            [m["timestamp"] for m in result["accepted"]],
            [1, 2],
        )
        self.assertEqual(result["duplicates"], [("A", 1)])
        reasons = [r["reason"] for r in result["rejected"]]
        self.assertEqual(
            reasons,
            ["duplicate_device_timestamp", "non_numeric_reading"],
        )

    def test_baseline_and_refactored_identical_on_fixture(self):
        before = process_messages_baseline(self.fixture)
        after = process_messages_refactored(self.fixture)
        self.assertEqual(before, after)

    def test_validate_message_rejects_malformed_and_string_reading(self):
        parsed, err = validate_message("{bad json")
        self.assertIsNone(parsed)
        self.assertEqual(err, "invalid_json")

        parsed2, err2 = validate_message('{"device_id": "A", "timestamp": 1, "reading": "10"}')
        self.assertIsNone(parsed2)
        self.assertEqual(err2, "non_numeric_reading")


if __name__ == "__main__":
    unittest.main()
