"""Astronomy context for the Kelly-Hopkinsville reports, night of 21-22 August 1955 (CST = UTC-6).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Observer site set by hand: about 8 miles north of Hopkinsville on US 41 near Kelly, Christian County, Kentucky
(36.98N 87.47W, within a few miles). Altitudes are geometric (no refraction). Prints Sun and Moon rise/set and
twilight times, the Moon's phase, and Sun/Moon/planet positions at the times named in the sources (7 p.m. to 4 a.m.).
The 1955 sources do not say whether the clock times are standard or daylight time; the Madisonville Messenger's sky box
for 22 August (sunset 6:34 p.m., moonset 8:37 p.m.) can be compared with the CST values printed here.
"""
import os
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield import almanac
from skyfield.api import load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
CST = timezone(timedelta(hours=-6))
LAT, LON = 36.98, -87.47
MADISONVILLE = (37.33, -87.50)
TIMES = [(21, 19, 0), (21, 19, 30), (21, 20, 0), (21, 21, 0), (21, 22, 30), (21, 23, 0), (22, 0, 0), (22, 2, 0),
         (22, 3, 0), (22, 3, 30)]
BODIES = [("Sun", "sun"), ("Moon", "moon"), ("Venus", "venus"), ("Mars", "mars"), ("Jupiter", "jupiter barycenter"),
          ("Saturn", "saturn barycenter")]


def t_cst(d, h, m):
    return ts.from_datetime(datetime(1955, 8, d, h, m, tzinfo=CST))


def events(label, f, t0, t1):
    tt, yy = almanac.find_discrete(t0, t1, f)
    for ti, y in zip(tt, yy):
        print(label, int(y), ti.astimezone(CST).strftime("%d %H:%M CST"))


def main():
    earth = eph["earth"]
    site = wgs84.latlon(LAT, LON)
    obs = earth + site
    t0, t1 = t_cst(21, 12, 0), t_cst(22, 12, 0)
    events("Sun rise(1)/set(0)", almanac.sunrise_sunset(eph, site), t0, t1)
    events("Twilight level (0 night .. 4 day)", almanac.dark_twilight_day(eph, site), t0, t1)
    events("Moon rise(1)/set(0)", almanac.risings_and_settings(eph, eph["moon"], site), t0, t1)
    mv = wgs84.latlon(*MADISONVILLE)
    t2, t3 = t_cst(22, 12, 0), t_cst(23, 0, 0)
    events("Madisonville 22 Aug sun rise/set", almanac.sunrise_sunset(eph, mv), t2, t3)
    events("Madisonville 22 Aug moon rise/set", almanac.risings_and_settings(eph, eph["moon"], mv), t2, t3)
    t = t_cst(21, 19, 30)
    print("Moon fraction illuminated 21 Aug 19:30 CST", round(float(almanac.fraction_illuminated(eph, "moon", t)), 3))
    print("Moon phase angle (deg, 0 new, 90 first quarter)",
          round(float(almanac.moon_phase(eph, t).degrees), 1))
    for d, h, m in TIMES:
        t = t_cst(d, h, m)
        row = [f"{d} Aug {h:02d}:{m:02d} CST"]
        for label, key in BODIES:
            alt, az, _ = obs.at(t).observe(eph[key]).apparent().altaz()
            row.append(f"{label} {alt.degrees:5.1f}/{az.degrees:5.1f}")
        print("  " + " | ".join(row))


if __name__ == "__main__":
    main()
