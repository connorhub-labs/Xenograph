"""Astronomy context for the Damon, Texas, report of 3 September 1965 (CST = UTC-6; Texas kept standard time in 1965).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Observer site set by hand: Highway 36 about two to three miles south-east of Damon, Brazoria County, Texas
(29.26N 95.71W, within about 3 miles), where McCoy's statement places the first sighting. Altitudes are geometric
(no refraction). Prints Moon rise/set, the Moon's phase, and Moon, Antares and planet positions between 22:30 and
00:30 CST, for comparison with the Blue Book planet sheet (Moon 225 az / 10 elev at 2300; Antares on the horizon at
240 az after a 20-minute correction) and with the deputies' bright moon and shadow.
"""
import os
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield import almanac
from skyfield.api import Star, load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
CST = timezone(timedelta(hours=-6))
LAT, LON = 29.26, -95.71
# Antares (alpha Scorpii), J2000 position from the Hipparcos catalogue (HIP 80763), proper motion ignored.
ANTARES = Star(ra_hours=(16, 29, 24.46), dec_degrees=(-26, 25, 55.2))
TIMES = [(3, 22, 30), (3, 22, 40), (3, 23, 0), (3, 23, 15), (3, 23, 30), (4, 0, 0), (4, 0, 30)]
BODIES = [("Moon", "moon"), ("Antares", None), ("Jupiter", "jupiter barycenter"), ("Saturn", "saturn barycenter"),
          ("Mars", "mars"), ("Venus", "venus")]


def t_cst(d, h, m):
    return ts.from_datetime(datetime(1965, 9, d, h, m, tzinfo=CST))


def events(label, f, t0, t1):
    tt, yy = almanac.find_discrete(t0, t1, f)
    for ti, y in zip(tt, yy):
        print(label, int(y), ti.astimezone(CST).strftime("%d %H:%M CST"))


def main():
    earth = eph["earth"]
    site = wgs84.latlon(LAT, LON)
    obs = earth + site
    t0, t1 = t_cst(3, 12, 0), t_cst(4, 12, 0)
    events("Sun rise(1)/set(0)", almanac.sunrise_sunset(eph, site), t0, t1)
    events("Moon rise(1)/set(0)", almanac.risings_and_settings(eph, eph["moon"], site), t0, t1)
    events("Antares rise(1)/set(0)", almanac.risings_and_settings(eph, ANTARES, site), t0, t1)
    t = t_cst(3, 23, 0)
    print("Moon fraction illuminated 3 Sep 23:00 CST", round(float(almanac.fraction_illuminated(eph, "moon", t)), 3))
    print("Moon phase angle (deg, 0 new, 90 first quarter, 180 full)", round(float(almanac.moon_phase(eph, t).degrees), 1))
    for d, h, m in TIMES:
        t = t_cst(d, h, m)
        row = [f"{d} Sep {h:02d}:{m:02d} CST"]
        for label, key in BODIES:
            target = ANTARES if key is None else eph[key]
            alt, az, _ = obs.at(t).observe(target).apparent().altaz()
            row.append(f"{label} {alt.degrees:5.1f}/{az.degrees:5.1f}")
        print("  " + " | ".join(row))


if __name__ == "__main__":
    main()
