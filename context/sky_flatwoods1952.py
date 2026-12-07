"""Astronomy context for Flatwoods, Braxton County, West Virginia, evening of 12 September 1952 (EST = UTC-5).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Observer site set by hand on the village of Flatwoods (38.72 N, 80.65 W). Altitudes are geometric (no refraction).
Prints sunset, the end of civil and nautical twilight, the Moon's phase and position, and the Sun's depression at the
clock times the record mentions (7:00, 7:15 and 7:30 p.m. read as EST, and the same clock times read as EDT).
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
EST = timezone(timedelta(hours=-5))
EDT = timezone(timedelta(hours=-4))
LAT, LON = 38.72, -80.65


def main():
    site = wgs84.latlon(LAT, LON)
    obs = eph["earth"] + site
    t0 = ts.from_datetime(datetime(1952, 9, 12, 12, 0, tzinfo=EST))
    t1 = ts.from_datetime(datetime(1952, 9, 13, 2, 0, tzinfo=EST))
    f = almanac.dark_twilight_day(eph, site)
    times, events = almanac.find_discrete(t0, t1, f)
    names = {4: "day", 3: "civil twilight", 2: "nautical twilight", 1: "astronomical twilight", 0: "night"}
    for t, e in zip(times, events):
        print(t.astimezone(EST).strftime("%H:%M EST"), "->", names[int(e)])
    t, y = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, eph["moon"], site))
    for ti, yi in zip(t, y):
        print("Moon", "rise" if yi else "set", ti.astimezone(EST).strftime("%Y-%m-%d %H:%M EST"))
    for tz, label in ((EST, "EST"), (EDT, "EDT")):
        for h, m in ((19, 0), (19, 15), (19, 30)):
            t = ts.from_datetime(datetime(1952, 9, 12, h, m, tzinfo=tz))
            sun_alt, sun_az, _ = obs.at(t).observe(eph["sun"]).apparent().altaz()
            moon_alt, moon_az, _ = obs.at(t).observe(eph["moon"]).apparent().altaz()
            frac = almanac.fraction_illuminated(eph, "moon", t)
            print(f"{h:02d}:{m:02d} {label}: Sun alt {sun_alt.degrees:5.1f} az {sun_az.degrees:5.1f} | "
                  f"Moon alt {moon_alt.degrees:5.1f} az {moon_az.degrees:5.1f} illum {frac:.2f}")
    tp, yp = almanac.find_discrete(ts.from_datetime(datetime(1952, 9, 1, tzinfo=EST)),
                                   ts.from_datetime(datetime(1952, 9, 30, tzinfo=EST)), almanac.moon_phases(eph))
    for ti, yi in zip(tp, yp):
        print(almanac.MOON_PHASES[yi], ti.astimezone(EST).strftime("%Y-%m-%d %H:%M EST"))


if __name__ == "__main__":
    main()
