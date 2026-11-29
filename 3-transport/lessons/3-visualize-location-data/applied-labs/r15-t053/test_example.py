"""Unit tests for R15-T053 offline geofence service adapter."""

import unittest

from example import classify_coordinates, mock_geofence_service


class TestOfflineServiceAdapter(unittest.TestCase):
    def test_contract_fixture_classifications(self):
        fixture = [
            (15, 75),   # inside
            (10, 70),   # boundary inside
            (21, 75),   # outside
            (100, 75),  # invalid latitude -> rejected
        ]
        results = classify_coordinates(fixture, service=mock_geofence_service)
        statuses = [r["status"] for r in results]
        self.assertEqual(statuses, ["inside", "inside", "outside", "rejected"])

    def test_inclusive_rectangle_boundaries_and_invalid_lon(self):
        self.assertEqual(mock_geofence_service(20, 80), "inside")
        self.assertEqual(mock_geofence_service(9.999, 75), "outside")
        self.assertEqual(mock_geofence_service(15, 80.001), "outside")
        self.assertEqual(mock_geofence_service(15, 181), "rejected")
        self.assertEqual(mock_geofence_service("15", 75), "rejected")

    def test_callable_interface_accepts_custom_stub(self):
        calls = []

        def recording_stub(lat, lon):
            calls.append((lat, lon))
            return "stubbed"

        out = classify_coordinates([(15, 75)], service=recording_stub)
        self.assertEqual(calls, [(15, 75)])
        self.assertEqual(out, [{"lat": 15, "lon": 75, "status": "stubbed"}])


if __name__ == "__main__":
    unittest.main()
