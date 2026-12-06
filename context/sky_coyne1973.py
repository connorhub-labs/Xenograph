"""Astronomy context for the Coyne helicopter event: the sky near Mansfield, Ohio, at 23:05 EDT on 18 October 1973.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are EDT (UTC-4): Ohio kept daylight time in 1973 until 28 October. Altitudes are geometric (no refraction).
Site: near the Charles Mill reservoir, east-south-east of Mansfield Airport (where the Army form and the ground witnesses put it).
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
EDT = timezone(timedelta(hours=-4))
LAT, LON = 40.75, -82.38
topo = wgs84.latlon(LAT, LON)
obs = eph["earth"] + topo
BODIES = {"Moon": eph["moon"], "Venus": eph["venus"], "Mars": eph["mars"], "Jupiter": eph["jupiter barycenter"], "Saturn": eph["saturn barycenter"]}


def mags(t):
    from skyfield.magnitudelib import planetary_magnitude
    return {n: round(float(planetary_magnitude(eph["earth"].at(t).observe(eph[k]))), 1) for n, k in (("Mars", "mars"), ("Jupiter", "jupiter barycenter"))}


def main():
    for hh, mm in ((23, 0), (23, 5), (23, 10)):
        dt = datetime(1973, 10, 18, hh, mm, tzinfo=EDT)
        t = ts.from_datetime(dt)
        print(dt.strftime("%H:%M"))
        for name, body in BODIES.items():
            alt, az, _ = obs.at(t).observe(body).apparent().altaz()
            print(f"  {name}: alt {alt.degrees:.1f} az {az.degrees:.1f}")
        print(f"  Moon {almanac.fraction_illuminated(eph, 'moon', t) * 100:.0f}% lit")
        print("  magnitudes", mags(t))
    t0 = ts.from_datetime(datetime(1973, 10, 18, 12, 0, tzinfo=EDT))
    t1 = ts.from_datetime(datetime(1973, 10, 19, 12, 0, tzinfo=EDT))
    tt, yy = almanac.find_risings(obs, eph["moon"], t0, t1)
    print("moonrise:", [x.astimezone(EDT).strftime("%d %H:%M") for x in tt])
    tt, yy = almanac.find_discrete(t0, t1, almanac.moon_phases(eph))
    print("phase events:", [(x.astimezone(EDT).strftime("%d %H:%M"), int(y)) for x, y in zip(tt, yy)])
    tt, yy = almanac.find_discrete(ts.from_datetime(datetime(1973, 10, 10, tzinfo=EDT)), ts.from_datetime(datetime(1973, 10, 30, tzinfo=EDT)), almanac.moon_phases(eph))
    print("phases Oct 1973 (0 new,1 FQ,2 full,3 LQ):", [(x.astimezone(EDT).strftime("%d %H:%M"), int(y)) for x, y in zip(tt, yy)])
    tt, yy = almanac.find_discrete(t0, t1, almanac.dark_twilight_day(eph, topo))
    print("twilight changes (0 dark .. 4 day):", [(x.astimezone(EDT).strftime("%d %H:%M"), int(y)) for x, y in zip(tt, yy)])


if __name__ == "__main__":
    main()
