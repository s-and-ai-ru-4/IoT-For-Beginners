import unittest

from example import RECORDS, classify


class GeofenceTests(unittest.TestCase):
    def test_center_boundary_and_outside(self):
        results = [classify(record)["inside"] for record in RECORDS]
        self.assertEqual(results, [True, True, False])

    def test_invalid_latitude_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "latitude"):
            classify({"id": "invalid", "latitude": 100, "longitude": 75})

    def test_invalid_longitude_and_non_numeric_values_are_rejected(self):
        for record in ({"latitude": 15, "longitude": 181},
                       {"latitude": "15", "longitude": 75},
                       {"latitude": True, "longitude": 75}):
            with self.subTest(record=record), self.assertRaises(ValueError):
                classify(record)


if __name__ == "__main__":
    unittest.main()
