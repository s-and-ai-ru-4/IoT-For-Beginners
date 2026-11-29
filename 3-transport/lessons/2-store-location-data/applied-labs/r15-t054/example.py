"""Geofence classification with intermediate state trace and invariants.

NOTE: This inclusive latitude/longitude rectangle ([10, 20] x [70, 80]) is a
teaching geofence and is NOT a spherical-distance model.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple, Union

Number = Union[int, float]

LAT_MIN, LAT_MAX = 10.0, 20.0
LON_MIN, LON_MAX = 70.0, 80.0


def _is_valid_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def classify_point(lat: Number, lon: Number) -> str:
    """Classify a single (lat, lon) pair against the inclusive teaching rectangle."""
    if not _is_valid_number(lat) or not _is_valid_number(lon):
        return "rejected"
    if lat < -90.0 or lat > 90.0 or lon < -180.0 or lon > 180.0:
        return "rejected"
    if LAT_MIN <= lat <= LAT_MAX and LON_MIN <= lon <= LON_MAX:
        return "inside"
    return "outside"


def process_with_trace(
    records: Sequence[Tuple[Number, Number]],
) -> Tuple[List[str], List[Dict[str, object]], Dict[str, int]]:
    """Process coordinate records and emit (classifications, trace, final_counts)."""
    counts: Dict[str, int] = {"inside": 0, "outside": 0, "rejected": 0}
    classifications: List[str] = []
    trace: List[Dict[str, object]] = []

    for step, record in enumerate(records):
        lat, lon = record
        status = classify_point(lat, lon)
        counts[status] += 1
        classifications.append(status)
        trace.append(
            {
                "step": step,
                "record": record,
                "status": status,
                "counts": dict(counts),
            }
        )

    return classifications, trace, dict(counts)


if __name__ == "__main__":
    fixture = [(15, 75), (10, 70), (21, 75), (100, 75)]
    classifications, trace, summary = process_with_trace(fixture)
    print("Classifications:", classifications)
    print("Summary:", summary)
    for entry in trace:
        print("Trace:", entry)
