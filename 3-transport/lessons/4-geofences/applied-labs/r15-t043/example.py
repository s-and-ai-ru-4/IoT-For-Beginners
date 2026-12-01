"""Local rectangular geofence classification and two-approach comparison.

Simulated teaching fixture for Lesson 3.4 (Geofences).
This module uses an inclusive axis-aligned rectangular bounding box
(latitude in [10, 20], longitude in [70, 80]) on local coordinate records
ordered as (latitude, longitude).

Disclaimer:
    This rectangular fixture is a simplified local teaching simulation and is
    NOT a spherical-distance model (such as Haversine/great-circle distance or
    ellipsoidal GeoJSON polygon checks used by Azure Maps).
"""

from __future__ import annotations

import argparse
from dataclasses import dataclass
import json
import math
from typing import Callable, Iterable


LAT_MIN = 10.0
LAT_MAX = 20.0
LON_MIN = 70.0
LON_MAX = 80.0

MODEL_DISCLAIMER = (
    "Simulation notice: This inclusive rectangular fixture "
    "(latitude [10, 20], longitude [70, 80]) is a flat bounding-box teaching "
    "example and is NOT a spherical-distance model."
)


@dataclass(frozen=True)
class CoordinateRecord:
    """A local GPS coordinate fixture ordered as (latitude, longitude)."""

    label: str
    lat: float
    lon: float


@dataclass(frozen=True)
class ComparisonRow:
    """Side-by-side result of direct vs. independent geofence evaluation."""

    label: str
    lat: float
    lon: float
    direct_result: str
    independent_result: str
    expected_result: str | None
    approaches_agree: bool
    matches_expected: bool | None
    reason: str | None = None


DEFAULT_FIXTURES: tuple[CoordinateRecord, ...] = (
    CoordinateRecord(label="interior_center", lat=15.0, lon=75.0),
    CoordinateRecord(label="boundary_sw", lat=10.0, lon=70.0),
    CoordinateRecord(label="boundary_ne", lat=20.0, lon=80.0),
    CoordinateRecord(label="outside_north", lat=21.0, lon=75.0),
    CoordinateRecord(label="outside_west", lat=15.0, lon=69.5),
    CoordinateRecord(label="invalid_lat_100", lat=100.0, lon=75.0),
)

EXPECTED_RESULTS_TABLE: dict[str, str] = {
    "interior_center": "inside",
    "boundary_sw": "inside",
    "boundary_ne": "inside",
    "outside_north": "outside",
    "outside_west": "outside",
    "invalid_lat_100": "rejected",
}


def validate_coordinate(lat: float, lon: float) -> tuple[float, float]:
    """Validate that (lat, lon) are finite WGS84-range numbers."""
    if isinstance(lat, bool) or isinstance(lon, bool):
        raise ValueError("Latitude and longitude must be numbers, not booleans.")
    if not isinstance(lat, (int, float)) or not isinstance(lon, (int, float)):
        raise ValueError("Latitude and longitude must be numeric.")

    lat_f = float(lat)
    lon_f = float(lon)
    if not (math.isfinite(lat_f) and math.isfinite(lon_f)):
        raise ValueError("Latitude and longitude must be finite numbers.")
    if lat_f < -90.0 or lat_f > 90.0:
        raise ValueError(f"Invalid latitude {lat}: must be within [-90, 90].")
    if lon_f < -180.0 or lon_f > 180.0:
        raise ValueError(f"Invalid longitude {lon}: must be within [-180, 180].")
    return lat_f, lon_f


def classify_direct(
    lat: float,
    lon: float,
    lat_bounds: tuple[float, float] = (LAT_MIN, LAT_MAX),
    lon_bounds: tuple[float, float] = (LON_MIN, LON_MAX),
) -> str:
    """Direct inclusive rectangular bounds check."""
    lat_f, lon_f = validate_coordinate(lat, lon)
    min_lat, max_lat = lat_bounds
    min_lon, max_lon = lon_bounds
    if min_lat <= lat_f <= max_lat and min_lon <= lon_f <= max_lon:
        return "inside"
    return "outside"


def classify_independent(
    lat: float,
    lon: float,
    lat_bounds: tuple[float, float] = (LAT_MIN, LAT_MAX),
    lon_bounds: tuple[float, float] = (LON_MIN, LON_MAX),
) -> str:
    """Independent center-and-half-span calculation for the same rectangle."""
    lat_f, lon_f = validate_coordinate(lat, lon)
    min_lat, max_lat = lat_bounds
    min_lon, max_lon = lon_bounds
    center_lat = (min_lat + max_lat) / 2.0
    half_lat = (max_lat - min_lat) / 2.0
    center_lon = (min_lon + max_lon) / 2.0
    half_lon = (max_lon - min_lon) / 2.0
    if abs(lat_f - center_lat) <= half_lat and abs(lon_f - center_lon) <= half_lon:
        return "inside"
    return "outside"


def _evaluate_record(
    classifier: Callable[[float, float], str],
    record: CoordinateRecord,
) -> tuple[str, str | None]:
    """Classify a record, turning invalid-coordinate ValueErrors into 'rejected'."""
    try:
        return classifier(record.lat, record.lon), None
    except ValueError as exc:
        return "rejected", str(exc)


def compare_approaches(
    records: Iterable[CoordinateRecord] = DEFAULT_FIXTURES,
    expected_table: dict[str, str] | None = None,
    direct_fn: Callable[[float, float], str] = classify_direct,
    independent_fn: Callable[[float, float], str] = classify_independent,
) -> list[ComparisonRow]:
    """Compare direct and independent classifications on identical inputs."""
    rows: list[ComparisonRow] = []
    for record in records:
        direct_res, direct_err = _evaluate_record(direct_fn, record)
        indep_res, indep_err = _evaluate_record(independent_fn, record)
        expected = expected_table.get(record.label) if expected_table is not None else None
        agree = direct_res == indep_res
        matches_expected = (
            (direct_res == expected and indep_res == expected)
            if expected is not None
            else None
        )
        rows.append(
            ComparisonRow(
                label=record.label,
                lat=record.lat,
                lon=record.lon,
                direct_result=direct_res,
                independent_result=indep_res,
                expected_result=expected,
                approaches_agree=agree,
                matches_expected=matches_expected,
                reason=direct_err or indep_err,
            )
        )
    return rows


def verify_comparison(rows: Iterable[ComparisonRow]) -> None:
    """Assert that both approaches agree and match any expected-result table."""
    for row in rows:
        if not row.approaches_agree:
            raise AssertionError(
                f"Approach mismatch for {row.label} ({row.lat}, {row.lon}): "
                f"direct={row.direct_result!r}, independent={row.independent_result!r}"
            )
        if row.matches_expected is False:
            raise AssertionError(
                f"Expected-table mismatch for {row.label} ({row.lat}, {row.lon}): "
                f"got {row.direct_result!r}, expected {row.expected_result!r}"
            )


def format_report(rows: list[ComparisonRow]) -> str:
    """Render a deterministic text summary of the comparison."""
    lines = [
        MODEL_DISCLAIMER,
        f"Inclusive rectangular bounds: lat [{LAT_MIN}, {LAT_MAX}], lon [{LON_MIN}, {LON_MAX}]",
        f"{'Label':<18} {'Input (lat, lon)':<18} {'Direct':<10} {'Indep.':<10} {'Expected':<10} {'Match'}",
        "-" * 78,
    ]
    for row in rows:
        coords = f"({row.lat}, {row.lon})"
        expected_str = row.expected_result if row.expected_result is not None else "-"
        match_ok = row.approaches_agree and (row.matches_expected is not False)
        lines.append(
            f"{row.label:<18} {coords:<18} {row.direct_result:<10} "
            f"{row.independent_result:<10} {expected_str:<10} {match_ok}"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Compare two local rectangular geofence membership approaches."
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output machine-readable JSON comparison results.",
    )
    args = parser.parse_args(argv)

    rows = compare_approaches(DEFAULT_FIXTURES, EXPECTED_RESULTS_TABLE)
    verify_comparison(rows)

    if args.json:
        payload = {
            "disclaimer": MODEL_DISCLAIMER,
            "bounds": {"lat": [LAT_MIN, LAT_MAX], "lon": [LON_MIN, LON_MAX]},
            "results": [
                {
                    "label": row.label,
                    "lat": row.lat,
                    "lon": row.lon,
                    "direct": row.direct_result,
                    "independent": row.independent_result,
                    "expected": row.expected_result,
                    "approaches_agree": row.approaches_agree,
                    "matches_expected": row.matches_expected,
                    "reason": row.reason,
                }
                for row in rows
            ],
        }
        print(json.dumps(payload, indent=2))
    else:
        print(format_report(rows))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
