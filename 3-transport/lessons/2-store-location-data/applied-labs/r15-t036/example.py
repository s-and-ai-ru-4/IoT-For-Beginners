"""Inclusive rectangular geofence example for R15-T036."""

import math
from numbers import Real

LATITUDE_BOUNDS = (10.0, 20.0)
LONGITUDE_BOUNDS = (70.0, 80.0)
RECORDS = [
    {"id": "center", "latitude": 15, "longitude": 75},
    {"id": "edge", "latitude": 10, "longitude": 70},
    {"id": "outside", "latitude": 21, "longitude": 75},
]


def classify(record):
    """Return inside for coordinates within inclusive teaching bounds."""
    latitude, longitude = record.get("latitude"), record.get("longitude")
    for name, value, bounds in (("latitude", latitude, (-90, 90)),
                                ("longitude", longitude, (-180, 180))):
        if isinstance(value, bool) or not isinstance(value, Real):
            raise ValueError(f"{name} must be numeric")
        if not math.isfinite(float(value)) or not bounds[0] <= value <= bounds[1]:
            raise ValueError(f"{name} must be within {bounds[0]}..{bounds[1]}")
    inside = (LATITUDE_BOUNDS[0] <= latitude <= LATITUDE_BOUNDS[1]
              and LONGITUDE_BOUNDS[0] <= longitude <= LONGITUDE_BOUNDS[1])
    return {"id": record.get("id"), "latitude": latitude,
            "longitude": longitude, "inside": inside}


if __name__ == "__main__":
    print([classify(record) for record in RECORDS])
