"""Astronomy context for the Los Angeles alarm of 24-25 February 1942 (Pacific War Time = UTC-7).

War Time (one hour ahead of standard time) began nationally on 9 February 1942, so Pacific War Time is UTC-7.
Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Observer site set by hand on downtown Los Angeles (34.05 N, 118.25 W); Santa Monica differs by under a minute.
Altitudes are geometric (no refraction); rise/set times use skyfield's standard refraction.
Prints Moon rise/set, phase and illumination, the Sun's rise, and Moon/planet positions at the clock times the
records use (02:25 blackout, 03:06 first fire reported, 03:16 barrage start, 04:14 last fire, 07:21 all clear).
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
PWT = timezone(timedelta(hours=-7))
LAT, LON = 34.05, -118.25


def main():
    site = wgs84.latlon(LAT, LON)
    obs = eph["earth"] + site
    t0 = ts.from_datetime(datetime(1942, 2, 24, 12, 0, tzinfo=PWT))
    t1 = ts.from_datetime(datetime(1942, 2, 25, 12, 0, tzinfo=PWT))
    for body, name in ((eph["moon"], "Moon"), (eph["sun"], "Sun")):
        t, y = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, body, site))
        for ti, yi in zip(t, y):
            print(name, "rise" if yi else "set", ti.astimezone(PWT).strftime("%Y-%m-%d %H:%M PWT"))
    f = almanac.dark_twilight_day(eph, site)
    times, events = almanac.find_discrete(t0, t1, f)
    names = {4: "day", 3: "civil twilight", 2: "nautical twilight", 1: "astronomical twilight", 0: "night"}
    for t, e in zip(times, events):
        print(t.astimezone(PWT).strftime("%Y-%m-%d %H:%M PWT"), "->", names[int(e)])
    bodies = {"Moon": eph["moon"], "Venus": eph["venus"], "Mars": eph["mars"],
              "Jupiter": eph["jupiter barycenter"], "Saturn": eph["saturn barycenter"]}
    for d, h, m in ((24, 19, 18), (24, 22, 23), (25, 1, 0), (25, 2, 25), (25, 3, 6), (25, 3, 16), (25, 4, 14), (25, 7, 21)):
        t = ts.from_datetime(datetime(1942, 2, d, h, m, tzinfo=PWT))
        parts = []
        for n, b in bodies.items():
            alt, az, _ = obs.at(t).observe(b).apparent().altaz()
            parts.append(f"{n} alt {alt.degrees:5.1f} az {az.degrees:5.1f}")
        frac = almanac.fraction_illuminated(eph, "moon", t)
        print(f"Feb {d} {h:02d}:{m:02d} PWT: " + " | ".join(parts) + f" | Moon illum {frac:.2f}")
    tp, yp = almanac.find_discrete(ts.from_datetime(datetime(1942, 2, 1, tzinfo=PWT)),
                                   ts.from_datetime(datetime(1942, 3, 10, tzinfo=PWT)), almanac.moon_phases(eph))
    for ti, yi in zip(tp, yp):
        print(almanac.MOON_PHASES[yi], ti.astimezone(PWT).strftime("%Y-%m-%d %H:%M PWT"))


if __name__ == "__main__":
    main()
