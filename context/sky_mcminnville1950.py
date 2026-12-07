"""Context for the McMinnville (Trent) photographs, 11 May 1950: the Sun as seen from the Trent farm.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are Pacific Standard Time (UTC-8), the zone the 1950 press and the Condon Report give ('7:45 p.m. PST',
'standard time'). Whether McMinnville clocks kept summer time in May 1950 is not settled by the sources read; the
evening times are therefore also reported one hour earlier in PST (the reading if a stated time was daylight time).
Site: the Condon Report's coordinates for the farm, 45 deg 06' 15" N, 123 deg 19' 50" W, elevation 210 ft.
Altitudes are geometric (no refraction); 'sunset' is the upper limb at the sea-level horizon with standard refraction
(-0.833 deg), ignoring the hills to the west.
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
LAT, LON, ELEV_M = 45 + 6 / 60 + 15 / 3600, -(123 + 19 / 60 + 50 / 3600), 64


def altaz(obs, dt):
    a = obs.at(ts.from_datetime(dt)).observe(eph["sun"]).apparent().altaz()
    return round(float(a[0].degrees), 1), round(float(a[1].degrees), 1)


def main():
    topo = wgs84.latlon(LAT, LON, elevation_m=ELEV_M)
    obs = eph["earth"] + topo
    day0 = ts.from_datetime(datetime(1950, 5, 11, 0, 0, tzinfo=PST))
    day1 = ts.from_datetime(datetime(1950, 5, 12, 0, 0, tzinfo=PST))
    f = almanac.sunrise_sunset(eph, topo)
    times, events = almanac.find_discrete(day0, day1, f)
    for t, e in zip(times, events):
        print("sunrise" if e else "sunset", t.astimezone(PST).strftime("%H:%M"), "PST")
    for hh, mm in ((19, 30), (19, 45), (18, 30), (18, 45)):
        dt = datetime(1950, 5, 11, hh, mm, tzinfo=PST)
        print(f"{hh:02d}:{mm:02d} PST alt/az", altaz(obs, dt))
    # morning: when is the Sun due east (azimuth 90)?
    best = None
    for minute in range(4 * 60 + 30, 10 * 60):
        dt = datetime(1950, 5, 11, minute // 60, minute % 60, tzinfo=PST)
        alt, az = altaz(obs, dt)
        if best is None or abs(az - 90) < abs(best[2] - 90):
            best = (dt, alt, az)
    print("sun due east at", best[0].strftime("%H:%M"), "PST alt/az", best[1], best[2])
    for hh, mm in ((7, 20), (7, 23), (10, 0)):
        print(f"{hh:02d}:{mm:02d} PST alt/az", altaz(obs, datetime(1950, 5, 11, hh, mm, tzinfo=PST)))


if __name__ == "__main__":
    main()
