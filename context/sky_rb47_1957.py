"""Astronomy context for the RB-47 case, 17 July 1957 (Mississippi, Louisiana, Texas, Oklahoma).

All times in UTC (Z), as in the 1957 wing summary. Requirements: python3, skyfield, skyfield-data.
Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421); star positions from Hipparcos-based
J2000 coordinates entered by hand (Vega, Rigel). Positions are hand-set points near the plane's reported places;
the plane's track is itself disputed (Klass 1971, Sparks 1998). Altitudes are geometric (no refraction); the
'sunrise at altitude' line uses the geometric dip of the horizon for the stated height.
Prints Sun and Moon altitude/azimuth, Moon illumination, and Vega/Rigel positions at the reported times,
plus geometric sunrise on the ground at Dallas and at 34,500 ft and 20,000 ft over Fort Worth.
"""
import math
import os
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield import almanac
from skyfield.api import Star, load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
UTC = timezone.utc
FT = 0.3048

VEGA = Star(ra_hours=(18, 36, 56.3), dec_degrees=(38, 47, 1))
RIGEL = Star(ra_hours=(5, 14, 32.3), dec_degrees=(-8, 12, 6))

# (label, lat, lon, height ft, (hour, minute) UTC)
POINTS = [
    ("1010Z near Winnsboro, La. (32-00N 91-28W, data sheet)", 32.0, -91.467, 34500, (10, 10)),
    ("1039Z east Texas, near Palestine (hand-set)", 31.76, -95.63, 34500, (10, 39)),
    ("1050Z 10 NM NW of Fort Worth (wing summary)", 32.86, -97.47, 34500, (10, 50)),
    ("1058Z west of Fort Worth (hand-set)", 32.80, -97.70, 20000, (10, 58)),
    ("1140Z abeam Oklahoma City (hand-set)", 35.47, -97.52, 20000, (11, 40)),
]


def altaz(obs, t, body):
    alt, az, _ = obs.at(t).observe(body).apparent().altaz()
    return alt.degrees, az.degrees


def main():
    for label, lat, lon, hft, (h, m) in POINTS:
        topo = wgs84.latlon(lat, lon, elevation_m=hft * FT)
        obs = eph["earth"] + topo
        t = ts.from_datetime(datetime(1957, 7, 17, h, m, tzinfo=UTC))
        sa, sz = altaz(obs, t, eph["sun"])
        ma, mz = altaz(obs, t, eph["moon"])
        va, vz = altaz(obs, t, VEGA)
        ra, rz = altaz(obs, t, RIGEL)
        il = almanac.fraction_illuminated(eph, "moon", t) * 100
        dip = math.degrees(math.acos(6371000 / (6371000 + hft * FT)))
        print(f"{label}: sun {sa:.1f}/{sz:.0f}  moon {ma:.1f}/{mz:.0f} ({il:.0f}% lit)  vega {va:.1f}/{vz:.0f}  rigel {ra:.1f}/{rz:.0f}  horizon dip {dip:.1f}")
    # sunrise (geometric upper limb not modelled; centre of Sun at -dip)
    for label, lat, lon, hft in [("Dallas ground", 32.78, -96.80, 450), ("Fort Worth 34,500 ft", 32.75, -97.33, 34500), ("Fort Worth 20,000 ft", 32.75, -97.33, 20000)]:
        topo = wgs84.latlon(lat, lon, elevation_m=hft * FT)
        obs = eph["earth"] + topo
        dip = math.degrees(math.acos(6371000 / (6371000 + hft * FT))) if hft > 1000 else 0.0
        t0 = datetime(1957, 7, 17, 10, 0, tzinfo=UTC)
        for k in range(0, 120):
            tt = ts.from_datetime(t0 + timedelta(minutes=k))
            if altaz(obs, tt, eph["sun"])[0] >= -dip:
                print(f"geometric sunrise {label}: {(t0 + timedelta(minutes=k)).strftime('%H:%MZ')} (Sun centre at -{dip:.1f} deg)")
                break


if __name__ == "__main__":
    main()
