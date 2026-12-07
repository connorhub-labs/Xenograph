"""Sky context for the Westall sighting, Wednesday 6 April 1966, morning recess (sources give 10:15-11:00 AEST).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are AEST (UTC+10); Victoria kept no summer time in 1966.
Site: Westall High School / The Grange, Clayton South, about 37.941 S, 145.134 E (Wikipedia's coordinates, rounded), ~30 m.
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
AEST = timezone(timedelta(hours=10))
LAT, LON, ELEV_M = -37.941, 145.134, 30


def main():
    topo = wgs84.latlon(LAT, LON, elevation_m=ELEV_M)
    obs = eph["earth"] + topo
    d0 = ts.from_datetime(datetime(1966, 4, 6, 0, 0, tzinfo=AEST))
    d1 = ts.from_datetime(datetime(1966, 4, 7, 0, 0, tzinfo=AEST))
    t, e = almanac.find_discrete(d0, d1, almanac.sunrise_sunset(eph, topo))
    for ti, ei in zip(t, e):
        print("sunrise" if ei else "sunset", ti.astimezone(AEST).strftime("%H:%M"))
    for body in ("moon", "venus barycenter", "jupiter barycenter", "mars"):
        t, e = almanac.find_discrete(d0, d1, almanac.risings_and_settings(eph, eph[body], topo))
        print(body, ", ".join(("rise " if ei else "set ") + ti.astimezone(AEST).strftime("%H:%M") for ti, ei in zip(t, e)))
    tn = ts.from_datetime(datetime(1966, 4, 6, 10, 30, tzinfo=AEST))
    from skyfield.magnitudelib import planetary_magnitude
    print("venus magnitude", round(float(planetary_magnitude(eph["earth"].at(tn).observe(eph["venus barycenter"]))), 1))
    print("moon illuminated %", round(100 * float(almanac.fraction_illuminated(eph, "moon", tn)), 1))
    t, y = almanac.find_discrete(ts.utc(1966, 3, 25), ts.utc(1966, 4, 20), almanac.moon_phases(eph))
    print("phases", [(almanac.MOON_PHASES[yi], ti.astimezone(AEST).strftime("%d %b %H:%M")) for ti, yi in zip(t, y)])
    for hh, mm in ((10, 15), (10, 20), (10, 30), (10, 45), (11, 0)):
        dt = ts.from_datetime(datetime(1966, 4, 6, hh, mm, tzinfo=AEST))
        row = []
        for name, key in (("Sun", "sun"), ("Moon", "moon"), ("Venus", "venus barycenter")):
            alt, az, _ = obs.at(dt).observe(eph[key]).apparent().altaz()
            row.append(f"{name} {alt.degrees:.1f}/{az.degrees:.0f}")
        sun = obs.at(dt).observe(eph["sun"]).apparent()
        ven = obs.at(dt).observe(eph["venus barycenter"]).apparent()
        moon = obs.at(dt).observe(eph["moon"]).apparent()
        print(f"{hh:02d}:{mm:02d} AEST alt/az  " + "  ".join(row),
              f" sep Sun-Venus {sun.separation_from(ven).degrees:.1f}  Sun-Moon {sun.separation_from(moon).degrees:.1f}")


if __name__ == "__main__":
    main()
