"""Context for the McMinnville, Oregon observation of 11 December 1963: Sun, Moon, Venus and Jupiter as seen from the town.

Requirements: python3, skyfield, skyfield-data (JPL DE421). Times are Pacific Standard Time (UTC-8).
Site: about 45.21 N, 123.20 W, 50 m (centre of McMinnville; the witness's house is not located in the sources).
Altitudes are geometric (no refraction); sunrise is the upper limb with standard refraction (-0.833 deg).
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
PST = timezone(timedelta(hours=-8))
LAT, LON, ELEV_M = 45.21, -123.20, 50


def altaz(obs, name, dt):
    a = obs.at(ts.from_datetime(dt)).observe(eph[name]).apparent().altaz()
    return round(float(a[0].degrees), 1), round(float(a[1].degrees), 1)


def main():
    topo = wgs84.latlon(LAT, LON, elevation_m=ELEV_M)
    obs = eph["earth"] + topo
    d0 = ts.from_datetime(datetime(1963, 12, 11, 0, 0, tzinfo=PST))
    d1 = ts.from_datetime(datetime(1963, 12, 12, 0, 0, tzinfo=PST))
    times, events = almanac.find_discrete(d0, d1, almanac.sunrise_sunset(eph, topo))
    for t, e in zip(times, events):
        print("sunrise" if e else "sunset", t.astimezone(PST).strftime("%H:%M"), "PST")
    for hh, mm in ((7, 0), (7, 30), (8, 0)):
        dt = datetime(1963, 12, 11, hh, mm, tzinfo=PST)
        for n, k in (("sun", "sun"), ("moon", "moon"), ("venus", "venus barycenter"), ("jupiter", "jupiter barycenter")):
            print(f"{hh:02d}:{mm:02d} PST {n} alt/az", altaz(obs, k, dt))
    ph = almanac.moon_phase(eph, ts.from_datetime(datetime(1963, 12, 11, 7, 0, tzinfo=PST)))
    print("moon phase angle deg", round(float(ph.degrees), 1))


if __name__ == "__main__":
    main()
