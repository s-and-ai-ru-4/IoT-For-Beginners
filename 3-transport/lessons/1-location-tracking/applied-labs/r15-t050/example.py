"""Scenario assessment geofence classifier supporting inclusive/exclusive boundaries.

NOTE: This rectangular latitude/longitude geofence ([10, 20] x [70, 80]) is a
teaching geofence and is NOT a spherical-distance model.
"""

from __future__ import annotations

from typing import Union

Number = Union[int, float]

LAT_MIN, LAT_MAX = 10.0, 20.0
LON_MIN, LON_MAX = 70.0, 80.0


def _is_valid_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def classify_coordinate(lat: Number, lon: Number, *, inclusive: bool = True) -> str:
    """Classify a coordinate against the teaching geofence rectangle.

    - Invalid coordinates (non-numeric, bool, lat not in [-90, 90], lon not in [-180, 180])
      are 'rejected'.
    - Valid coordinates inside the rectangle are 'inside'; otherwise 'outside'.
    - This rectangle is NOT a spherical-distance model.
    """
    if not _is_valid_number(lat) or not _is_valid_number(lon):
        return "rejected"
    if lat < -90.0 or lat > 90.0 or lon < -180.0 or lon > 180.0:
        return "rejected"

    if inclusive:
        in_lat = LAT_MIN <= lat <= LAT_MAX
        in_lon = LON_MIN <= lon <= LON_MAX
    else:
        in_lat = LAT_MIN < lat < LAT_MAX
        in_lon = LON_MIN < lon < LON_MAX

    return "inside" if (in_lat and in_lon) else "outside"


if __name__ == "__main__":
    for pt in [(15, 75), (10, 70), (21, 75), (100, 75)]:
        print(pt, "->", classify_coordinate(*pt, inclusive=True))
