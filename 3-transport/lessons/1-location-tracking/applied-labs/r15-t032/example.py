"""Local inclusive rectangular teaching geofence with independent comparison (R15-T032).

Classifies local (latitude, longitude) decimal-degree records against an
inclusive rectangular teaching geofence: latitude in [10, 20], longitude in [70, 80].

IMPORTANT: This rectangular lat/lon fixture is a simplified teaching example and
is NOT a spherical-distance (great-circle/Haversine) or ellipsoidal model.
"""

from __future__ import annotations

import json
import math
from numbers import Real
from typing import Any, Sequence

LAT_MIN, LAT_MAX = 10.0, 20.0
LON_MIN, LON_MAX = 70.0, 80.0

# Identical local fixture + explicit expected-result table for comparison.
EXPECTED_TABLE: list[dict[str, Any]] = [
    {"label": "interior_point", "latitude": 15, "longitude": 75, "expected": "inside"},
    {"label": "boundary_sw_corner", "latitude": 10, "longitude": 70, "expected": "inside"},
    {"label": "boundary_ne_corner", "latitude": 20, "longitude": 80, "expected": "inside"},
    {"label": "outside_north", "latitude": 21, "longitude": 75, "expected": "outside"},
    {"label": "outside_west", "latitude": 15, "longitude": 69, "expected": "outside"},
    {"label": "invalid_latitude_high", "latitude": 100, "longitude": 75, "expected": "rejected"},
    {"label": "invalid_longitude_low", "latitude": 15, "longitude": -181, "expected": "rejected"},
]


def _validate_coordinate(value: Any, name: str, low: float, high: float) -> float:
    """Validate that a coordinate is a finite real number within [low, high]."""
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(
            f"Invalid {name} {value!r}: expected a real number, got {type(value).__name__}."
        )
    numeric = float(value)
    if not math.isfinite(numeric):
        raise ValueError(f"Invalid {name} {value!r}: must be finite.")
    if numeric < low or numeric > high:
        raise ValueError(
            f"Invalid {name} {numeric}: must be within [{low}, {high}]."
        )
    return numeric


def classify_geofence_direct(latitude: Any, longitude: Any) -> str:
    """Direct inclusive rectangular geofence classification.

    Returns 'inside' if latitude in [10, 20] and longitude in [70, 80],
    'outside' otherwise. Raises ValueError for invalid coordinates.
    Note: Rectangular lat/lon box only; NOT a spherical-distance model.
    """
    lat = _validate_coordinate(latitude, "latitude", -90.0, 90.0)
    lon = _validate_coordinate(longitude, "longitude", -180.0, 180.0)

    if LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX:
        return "inside"
    return "outside"


def classify_geofence_midpoint(latitude: Any, longitude: Any) -> str:
    """Independent midpoint-offset calculation on the same [10, 20] x [70, 80] box.

    Uses center (15, 75) and half-widths (5, 5) to cross-check direct bounds.
    """
    lat = _validate_coordinate(latitude, "latitude", -90.0, 90.0)
    lon = _validate_coordinate(longitude, "longitude", -180.0, 180.0)

    center_lat = (LAT_MIN + LAT_MAX) / 2.0
    center_lon = (LON_MIN + LON_MAX) / 2.0
    half_lat = (LAT_MAX - LAT_MIN) / 2.0
    half_lon = (LON_MAX - LON_MIN) / 2.0

    if abs(lat - center_lat) <= half_lat and abs(lon - center_lon) <= half_lon:
        return "inside"
    return "outside"


def _safe_classify(fn: Any, latitude: Any, longitude: Any) -> tuple[str, str | None]:
    """Run a classifier and map ValueError to ('rejected', error_message)."""
    try:
        return fn(latitude, longitude), None
    except ValueError as exc:
        return "rejected", str(exc)


def compare_approaches(
    records: Sequence[dict[str, Any]] = EXPECTED_TABLE,
) -> dict[str, Any]:
    """Compare direct bounds, midpoint calculation, and expected-result table."""
    comparisons: list[dict[str, Any]] = []
    all_agree = True
    matches_expected_table = True

    for row in records:
        lat = row["latitude"]
        lon = row["longitude"]
        direct_status, direct_err = _safe_classify(classify_geofence_direct, lat, lon)
        midpoint_status, midpoint_err = _safe_classify(classify_geofence_midpoint, lat, lon)

        agree = direct_status == midpoint_status
        all_agree = all_agree and agree

        expected = row.get("expected")
        table_match = (direct_status == expected) if expected is not None else True
        matches_expected_table = matches_expected_table and table_match

        entry: dict[str, Any] = {
            "label": row.get("label"),
            "latitude": lat,
            "longitude": lon,
            "direct": direct_status,
            "independent_midpoint": midpoint_status,
            "expected": expected,
            "approaches_agree": agree,
            "matches_expected": table_match,
        }
        if direct_err or midpoint_err:
            entry["error"] = direct_err or midpoint_err
        comparisons.append(entry)

    return {
        "simulation": True,
        "model_note": (
            "Inclusive rectangular teaching geofence lat [10, 20], lon [70, 80]; "
            "NOT a spherical-distance model."
        ),
        "all_agree": all_agree,
        "matches_expected_table": matches_expected_table,
        "comparisons": comparisons,
    }


if __name__ == "__main__":
    print(json.dumps(compare_approaches(), indent=2))
