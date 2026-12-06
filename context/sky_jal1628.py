"""Astronomy context for JAL 1628 over Alaska, evening of 17 November 1986 (AST = UTC-9).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Positions along the route are approximate, set by hand from the FAA record: the POTAT intersection (67 deg 56' N,
141 W, per the captain's statement), Fort Yukon, 'five miles north of Fairbanks VOR' at 0235Z (transcript), and
'75 miles north of Talkeetna' at the end (captain's statement). The observer is placed at 35,000 ft (10.67 km), the
altitude the controllers and the captain give for the first part. Altitudes are geometric (no refraction). From
35,000 ft the sea-level horizon lies about 3.3 deg below the horizontal, so a body at 0-10 deg altitude appears at
or slightly above the plane's own level.

Relative bearings use the great-circle track to the next route point (negative = left of the nose; -30 is about
11 o'clock, -90 is 9 o'clock). The 360-degree turn near Fairbanks is not modelled.
"""
import math
import os
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield import almanac
from skyfield.api import load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
AST = timezone(timedelta(hours=-9))
ELEV_M = 10668

ROUTE = [  # (AST hour, minute), label, lat, lon
    ((17, 10), "near POTAT intersection", 67.93, -141.0),
    ((17, 20), "approaching Fort Yukon", 66.9, -144.4),
    ((17, 26), "south-west of Fort Yukon", 66.2, -145.9),
    ((17, 35), "5 mi north of Fairbanks", 64.89, -147.70),
    ((17, 45), "south-west of Fairbanks", 64.2, -148.6),
    ((17, 53), "about 75 mi north of Talkeetna", 63.4, -149.6),
]
BODIES = [("Jupiter", "jupiter barycenter"), ("Mars", "mars"), ("Moon", "moon"), ("Sun", "sun")]


def bearing(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


def main():
    print("time_AST,place,lat,lon," + ",".join(f"{n}_alt,{n}_az" for n, _ in BODIES) + ",track_deg,Jupiter_rel_deg,Mars_rel_deg")
    for i, ((h, m), label, lat, lon) in enumerate(ROUTE):
        a, b = (ROUTE[i], ROUTE[i + 1]) if i + 1 < len(ROUTE) else (ROUTE[i - 1], ROUTE[i])
        trk = bearing(a[2], a[3], b[2], b[3])
        obs = eph["earth"] + wgs84.latlon(lat, lon, elevation_m=ELEV_M)
        t = ts.from_datetime(datetime(1986, 11, 17, h, m, tzinfo=AST))
        cells, rel = [], []
        for name, key in BODIES:
            alt, az, _ = obs.at(t).observe(eph[key]).apparent().altaz()
            cells.append(f"{alt.degrees:.1f},{az.degrees:.0f}")
            if name in ("Jupiter", "Mars"):
                rel.append(f"{(az.degrees - trk + 540) % 360 - 180:.0f}")
        print(f"{h:02d}:{m:02d},{label},{lat},{lon}," + ",".join(cells) + f",{trk:.0f}," + ",".join(rel))
    t = ts.from_datetime(datetime(1986, 11, 17, 17, 30, tzinfo=AST))
    e = eph["earth"].at(t)
    sep = e.observe(eph["jupiter barycenter"]).apparent().separation_from(e.observe(eph["mars"]).apparent()).degrees
    print(f"Jupiter-Mars separation at 17:30 AST: {sep:.1f} deg")
    print(f"Moon illuminated at 17:30 AST: {almanac.fraction_illuminated(eph, 'moon', t) * 100:.0f}%")


if __name__ == "__main__":
    main()
