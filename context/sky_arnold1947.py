"""Context for the Arnold sighting, 24 June 1947: the Sun as seen from near Mineral, Washington, and the
distance between the summits of Mount Rainier and Mount Adams.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are Pacific Standard Time (UTC-8): Washington kept no summer time in 1947 (tz database America/Los_Angeles;
press accounts of the sighting say 'Pacific Standard time'). The 13:59 run covers the possibility, raised in later
analyses, that Arnold's panel clock was on Mountain time. Altitudes are geometric (no refraction).
Summit coordinates are rounded published values; the observer point is set by hand about 4 mi east of Mineral
on a heading for Yakima (uncertainty several miles).
"""
import os
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield.api import load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
PST = timezone(timedelta(hours=-8))
OBS = (46.73, -122.10)          # about 4 mi east of Mineral, WA
RAINIER = (46.853, -121.760)
ADAMS = (46.2025, -121.4906)
STHELENS = (46.1912, -122.1944)


def gc(a, b):
    """Great-circle distance (statute miles) and initial bearing (deg) from a to b on the WGS84 mean sphere."""
    from math import radians, degrees, sin, cos, atan2, sqrt
    la1, lo1, la2, lo2 = map(radians, (*a, *b))
    d = 2 * 3958.76 * __import__("math").asin(sqrt(sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2))
    brg = degrees(atan2(sin(lo2 - lo1) * cos(la2), cos(la1) * sin(la2) - sin(la1) * cos(la2) * cos(lo2 - lo1))) % 360
    return d, brg


def main():
    obs = eph["earth"] + wgs84.latlon(*OBS, elevation_m=2800)
    for hh, mm in ((14, 59), (13, 59)):
        t = ts.from_datetime(datetime(1947, 6, 24, hh, mm, tzinfo=PST))
        alt, az, _ = obs.at(t).observe(eph["sun"]).apparent().altaz()
        print(f"Sun {hh:02d}:{mm:02d} PST: alt {alt.degrees:.1f} az {az.degrees:.1f}")
    for name, p in (("Rainier", RAINIER), ("Adams", ADAMS), ("St Helens", STHELENS)):
        d, b = gc(OBS, p)
        print(f"observer -> {name}: {d:.1f} mi, bearing {b:.0f}")
    d, b = gc(RAINIER, ADAMS)
    print(f"Rainier summit -> Adams summit: {d:.1f} mi, bearing {b:.0f}")
    for dist in (d, 42.0, 47.0, 50.0):
        print(f"{dist:.1f} mi in 102 s = {dist / 102 * 3600:.0f} mph")


if __name__ == "__main__":
    main()
