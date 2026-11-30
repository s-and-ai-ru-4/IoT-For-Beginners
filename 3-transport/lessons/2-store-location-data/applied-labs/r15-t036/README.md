# R15-T036: rectangular geofence

Run from the repository root with Python 3:

```sh
python3 3-transport/lessons/2-store-location-data/applied-labs/r15-t036/example.py
python3 -m unittest discover -s 3-transport/lessons/2-store-location-data/applied-labs/r15-t036 -p "test_*.py"
```

The fixture classifies `(latitude, longitude)` records against inclusive latitude `[10, 20]` and longitude `[70, 80]` bounds: `(15, 75)` is inside, `(10, 70)` is inside, and `(21, 75)` is outside. Latitude `100` and invalid coordinate types are rejected. This is a local rectangular teaching fixture, not a spherical-distance calculation, geospatial database, or live tracker. It illustrates coordinate order and inclusive bounds; Python 3 standard library only.
