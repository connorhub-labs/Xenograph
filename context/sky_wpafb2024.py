"""Astronomy context for Wright-Patterson AFB, Ohio, nights of 11, 13 and 16 December 2024 (EST = UTC-5).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Site: the Wright-Patterson airfield (about 39.826 N, 84.048 W, 250 m), set by hand from the airfield layout; the NOTAMs
of 14 Dec 2024 centre the closed area at 39 49 N 84 02 W, a few km away, which changes nothing at this precision.
Altitudes are geometric (no refraction).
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
LAT, LON, ELEV = 39.826, -84.048, 250
BODIES = [("moon", "moon"), ("jupiter", "jupiter barycenter"), ("venus", "venus"), ("mars", "mars"), ("saturn", "saturn barycenter")]
TIMES = [(11, 23, 40), (13, 22, 10), (13, 22, 30), (16, 21, 45), (16, 22, 40), (16, 23, 40), (17, 0, 10)]


def main():
    site = wgs84.latlon(LAT, LON, elevation_m=ELEV)
    obs = eph["earth"] + site
    print("time_EST," + ",".join(f"{n}_alt,{n}_az" for n, _ in BODIES) + ",moon_illum")
    for d, h, m in TIMES:
        t = ts.from_datetime(datetime(2024, 12, d, h, m, tzinfo=EST))
        cells = []
        for _, key in BODIES:
            alt, az, _ = obs.at(t).observe(eph[key]).apparent().altaz()
            cells.append(f"{alt.degrees:.1f},{az.degrees:.0f}")
        illum = float(almanac.fraction_illuminated(eph, "moon", t))
        print(f"2024-12-{d:02d} {h:02d}:{m:02d}," + ",".join(cells) + f",{illum:.2f}")
    t0 = ts.from_datetime(datetime(2024, 12, 11, 12, 0, tzinfo=EST))
    t1 = ts.from_datetime(datetime(2024, 12, 17, 12, 0, tzinfo=EST))
    f = almanac.risings_and_settings(eph, eph["moon"], site)
    times, events = almanac.find_discrete(t0, t1, f)
    for t, e in zip(times, events):
        print("moonrise" if e else "moonset", t.astimezone(EST).strftime("%Y-%m-%d %H:%M"))
    times, phases = almanac.find_discrete(t0, t1, almanac.moon_phases(eph))
    for t, p in zip(times, phases):
        print(almanac.MOON_PHASES[int(p)], t.astimezone(EST).strftime("%Y-%m-%d %H:%M"))


if __name__ == "__main__":
    main()
