"""Offline service adapter for rectangular geofence coordinate classification.

NOTE: This inclusive latitude/longitude rectangle ([10, 20] x [70, 80]) is a
teaching geofence and is NOT a spherical-distance model.
"""

from __future__ import annotations

from typing import Callable, Dict, Iterable, List, Tuple, Union

Number = Union[int, float]
GeofenceService = Callable[[Number, Number], str]

LAT_MIN, LAT_MAX = 10.0, 20.0
LON_MIN, LON_MAX = 70.0, 80.0


def _is_valid_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def mock_geofence_service(lat: Number, lon: Number) -> str:
    """Deterministic local mock adapter simulating a location classification service.

    Returns 'inside', 'outside', or 'rejected'.
    This inclusive rectangle is NOT a spherical-distance model.
    """
    if not _is_valid_number(lat) or not _is_valid_number(lon):
        return "rejected"
    if lat < -90.0 or lat > 90.0 or lon < -180.0 or lon > 180.0:
        return "rejected"
    if LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX:
        return "inside"
    return "outside"


def classify_coordinates(
    records: Iterable[Tuple[Number, Number]],
    service: GeofenceService = mock_geofence_service,
) -> List[Dict[str, object]]:
    """Classify coordinate records via the injected callable service interface."""
    results: List[Dict[str, object]] = []
    for lat, lon in records:
        status = service(lat, lon)
        results.append({"lat": lat, "lon": lon, "status": status})
    return results


if __name__ == "__main__":
    fixture = [(15, 75), (10, 70), (21, 75), (100, 75)]
    for item in classify_coordinates(fixture):
        print(item)
