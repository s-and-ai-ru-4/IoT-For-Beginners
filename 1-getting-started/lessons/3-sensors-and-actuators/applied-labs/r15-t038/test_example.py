import unittest

from example import MESSAGES, process_messages


class SensorMessageTests(unittest.TestCase):
    def test_order_duplicate_bad_reading_and_recovery(self):
        result = process_messages(MESSAGES)
        self.assertEqual([m["timestamp"] for m in result["accepted"]], [1, 2, 3])
        self.assertEqual([m["reading"] for m in result["accepted"]], [21.5, 22.5, 23.0])
        self.assertEqual([e["error"] for e in result["errors"]], [
            "duplicate device_id/timestamp pair", "reading must be a finite number"])
        self.assertEqual(result["accepted"][-1]["timestamp"], 3)  # valid input after rejection recovers

    def test_missing_identity_timestamp_and_malformed_json_are_rejected(self):
        result = process_messages(['{"timestamp":1,"reading":1}',
                                   '{"device_id":"A","reading":1}', '{'])
        self.assertEqual(result["accepted"], [])
        self.assertEqual(len(result["errors"]), 3)

    def test_duplicate_pair_is_device_specific(self):
        result = process_messages([
            '{"device_id":"A","timestamp":1,"reading":1}',
            '{"device_id":"B","timestamp":1,"reading":2}',
        ])
        self.assertEqual(len(result["accepted"]), 2)


if __name__ == "__main__":
    unittest.main()
