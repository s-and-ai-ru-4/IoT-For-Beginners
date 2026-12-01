"""Local rectangular geofence classifier for GPS coordinates.

Simulated teaching fixture for Lesson 2 (Store Location Data).
This module classifies coordinates against an inclusive rectangular geofence:
- Latitude range: [10, 20] (inclusive)
- Longitude range: [70, 80] (inclusive)
- Coordinates outside valid lat [-90, 90] or lon [-180, 180] are rejected
- Boundary points (10, 70), (10, 80), (20, 70), (20, 80) are INSIDE

Disclaimer:
    This is a local teaching simulation using a rectangular (Cartesian) fixture.
    It does NOT model spherical-distance geofencing, Haversine formula,
    real GPS accuracy, or production geospatial systems.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass
from enum import Enum
from typing import Any


class Classification(Enum):
    """Result of geofence classification."""

    INSIDE = "inside"
    OUTSIDE = "outside"
    INVALID = "invalid"


@dataclass(frozen=True)
class CoordinateRecord:
    """A single coordinate record with optional label."""

    label: str
    latitude: float
    longitude: float


@dataclass(frozen=True)
class ClassificationResult:
    """Result of classifying one coordinate."""

    label: str
    latitude: float
    longitude: float
    classification: Classification
    reason: str | None = None


# Geofence bounds (inclusive)
LAT_MIN = 10.0
LAT_MAX = 20.0
LON_MIN = 70.0
LON_MAX = 80.0

# Valid GPS coordinate ranges
VALID_LAT_MIN = -90.0
VALID_LAT_MAX = 90.0
VALID_LON_MIN = -180.0
VALID_LON_MAX = 180.0

MODEL_DISCLAIMER = (
    "Simulation notice: This rectangular geofence fixture "
    f"(lat=[{LAT_MIN}, {LAT_MAX}], lon=[{LON_MIN}, {LON_MAX}]) "
    "is a simplified local teaching example using Cartesian bounds. "
    "It does NOT model spherical-distance geofencing, Haversine formula, "
    "real GPS accuracy, or production geospatial systems."
)

# Default fixture demonstrating the contract
DEFAULT_FIXTURES: tuple[CoordinateRecord, ...] = (
    CoordinateRecord(label="inside_center", latitude=15.0, longitude=75.0),
    CoordinateRecord(label="boundary_corner", latitude=10.0, longitude=70.0),
    CoordinateRecord(label="boundary_edge_lat", latitude=10.0, longitude=75.0),
    CoordinateRecord(label="boundary_edge_lon", latitude=15.0, longitude=70.0),
    CoordinateRecord(label="outside_lat_high", latitude=21.0, longitude=75.0),
    CoordinateRecord(label="outside_lon_high", latitude=15.0, longitude=81.0),
    CoordinateRecord(label="outside_lat_low", latitude=9.0, longitude=75.0),
    CoordinateRecord(label="outside_lon_low", latitude=15.0, longitude=69.0),
    CoordinateRecord(label="invalid_latitude", latitude=100.0, longitude=75.0),
    CoordinateRecord(label="invalid_longitude", latitude=15.0, longitude=200.0),
    CoordinateRecord(label="invalid_both", latitude=100.0, longitude=200.0),
)


def validate_coordinate(latitude: float, longitude: float) -> str | None:
    """Validate coordinate is within valid GPS ranges.

    Returns error message if invalid, None if valid.
    """
    if not isinstance(latitude, (int, float)) or not isinstance(longitude, (int, float)):
        return "Coordinates must be numeric"
    if latitude < VALID_LAT_MIN or latitude > VALID_LAT_MAX:
        return f"Latitude {latitude} out of valid range [{VALID_LAT_MIN}, {VALID_LAT_MAX}]"
    if longitude < VALID_LON_MIN or longitude > VALID_LON_MAX:
        return f"Longitude {longitude} out of valid range [{VALID_LON_MIN}, {VALID_LON_MAX}]"
    return None


def classify_coordinate(latitude: float, longitude: float) -> Classification:
    """Classify coordinate against rectangular geofence (inclusive bounds).

    Assumes coordinate has been validated.
    """
    if LAT_MIN <= latitude <= LAT_MAX and LON_MIN <= longitude <= LON_MAX:
        return Classification.INSIDE
    return Classification.OUTSIDE


def process_record(record: CoordinateRecord) -> ClassificationResult:
    """Process a single coordinate record."""
    error = validate_coordinate(record.latitude, record.longitude)
    if error:
        return ClassificationResult(
            label=record.label,
            latitude=record.latitude,
            longitude=record.longitude,
            classification=Classification.INVALID,
            reason=error,
        )

    classification = classify_coordinate(record.latitude, record.longitude)
    return ClassificationResult(
        label=record.label,
        latitude=record.latitude,
        longitude=record.longitude,
        classification=classification,
        reason=None,
    )


def run_classification(
    records: tuple[CoordinateRecord, ...],
) -> list[ClassificationResult]:
    """Run classification on all records."""
    return [process_record(r) for r in records]


def format_report(results: list[ClassificationResult]) -> str:
    """Render a deterministic text summary."""
    lines = [
        MODEL_DISCLAIMER,
        "",
        f"Geofence: lat in [{LAT_MIN}, {LAT_MAX}], lon in [{LON_MIN}, {LON_MAX}] (inclusive)",
        f"Valid GPS: lat in [{VALID_LAT_MIN}, {VALID_LAT_MAX}], lon in [{VALID_LON_MIN}, {VALID_LON_MAX}]",
        "",
        "=== CLASSIFICATION RESULTS ===",
        f"{'Label':<20} {'Lat':<8} {'Lon':<8} {'Result':<10} {'Reason'}",
        "-" * 80,
    ]
    for r in results:
        reason = r.reason if r.reason else ""
        lines.append(
            f"{r.label:<20} {r.latitude:<8} {r.longitude:<8} {r.classification.value:<10} {reason}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run local rectangular geofence classification."
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON results.",
    )
    args = parser.parse_args(argv)

    results = run_classification(DEFAULT_FIXTURES)

    if args.json:
        payload = {
            "disclaimer": MODEL_DISCLAIMER,
            "geofence": {
                "lat_min": LAT_MIN,
                "lat_max": LAT_MAX,
                "lon_min": LON_MIN,
                "lon_max": LON_MAX,
                "bounds_inclusive": True,
            },
            "valid_gps_range": {
                "lat_min": VALID_LAT_MIN,
                "lat_max": VALID_LAT_MAX,
                "lon_min": VALID_LON_MIN,
                "lon_max": VALID_LON_MAX,
            },
            "results": [
                {
                    "label": r.label,
                    "latitude": r.latitude,
                    "longitude": r.longitude,
                    "classification": r.classification.value,
                    "reason": r.reason,
                }
                for r in results
            ],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_report(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())