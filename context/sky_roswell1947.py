"""Astronomy context for the Roswell 1947 event: the sky over Roswell at 21:50 MST on 2 July 1947 (the Wilmot sighting).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are MST (UTC-7; New Mexico kept no summer time in 1947). Altitudes are geometric (no refraction).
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
MST = timezone(timedelta(hours=-7))
LAT, LON = 33.394, -104.523
obs = eph["earth"] + wgs84.latlon(LAT, LON)
BODIES = {"Moon": eph["moon"], "Venus": eph["venus"], "Mars": eph["mars"], "Jupiter": eph["jupiter barycenter"], "Saturn": eph["saturn barycenter"]}


def main():
    dt = datetime(1947, 7, 2, 21, 50, tzinfo=MST)
    t = ts.from_datetime(dt)
    for name, body in BODIES.items():
        alt, az, _ = obs.at(t).observe(body).apparent().altaz()
        print(f"{name}: alt {alt.degrees:.1f} az {az.degrees:.1f}")
    print(f"Moon {almanac.fraction_illuminated(eph, 'moon', t) * 100:.0f}% lit")
    t0, t1 = ts.from_datetime(dt.replace(hour=0, minute=0)), ts.from_datetime(dt.replace(hour=23, minute=59))
    tt, yy = almanac.find_discrete(t0, t1, almanac.dark_twilight_day(eph, wgs84.latlon(LAT, LON)))
    print("twilight changes (0 dark .. 4 day):", [(x.astimezone(MST).strftime("%H:%M"), int(y)) for x, y in zip(tt, yy)])


if __name__ == "__main__":
    main()
