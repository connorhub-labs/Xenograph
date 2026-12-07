"""Astronomy context for Varginha, Minas Gerais, Brazil, Saturday 20 January 1996.

Local clocks were on Brazilian summer time (UTC-2) that day per the IANA tz database (America/Sao_Paulo; summer time
1995-96 ended 11 Feb 1996); standard time (UTC-3) is printed too in case a source used it.
Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Observer site set by hand on the Jardim Andere district of Varginha (about 21.55 S, 45.44 W, 950 m). Altitudes are geometric.
Prints sunrise/sunset and twilight, and the Sun's altitude and azimuth at the clock times the sources give for the
sighting (14:00, 15:00, 15:20, 15:30) and for the storm (17:00) and the reported evening capture (17:30, 20:00).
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
BRST = timezone(timedelta(hours=-2))
BRT = timezone(timedelta(hours=-3))
LAT, LON, ELEV = -21.55, -45.44, 950


def main():
    site = wgs84.latlon(LAT, LON, elevation_m=ELEV)
    obs = eph["earth"] + site
    t0 = ts.from_datetime(datetime(1996, 1, 20, 0, 0, tzinfo=BRST))
    t1 = ts.from_datetime(datetime(1996, 1, 21, 0, 0, tzinfo=BRST))
    f = almanac.dark_twilight_day(eph, site)
    times, events = almanac.find_discrete(t0, t1, f)
    names = {4: "day", 3: "civil twilight", 2: "nautical twilight", 1: "astronomical twilight", 0: "night"}
    for t, e in zip(times, events):
        print(t.astimezone(BRST).strftime("%H:%M BRST"), "->", names[int(e)])
    t, y = almanac.find_discrete(t0, t1, almanac.sunrise_sunset(eph, site))
    for ti, yi in zip(t, y):
        print("Sun", "rise" if yi else "set", ti.astimezone(BRST).strftime("%H:%M BRST"))
    for tz, label in ((BRST, "BRST"), (BRT, "BRT")):
        for h, m in ((14, 0), (15, 0), (15, 20), (15, 30), (17, 0), (17, 30), (20, 0)):
            t = ts.from_datetime(datetime(1996, 1, 20, h, m, tzinfo=tz))
            alt, az, _ = obs.at(t).observe(eph["sun"]).apparent().altaz()
            print(f"{h:02d}:{m:02d} {label}: Sun alt {alt.degrees:5.1f} az {az.degrees:5.1f}")


if __name__ == "__main__":
    main()
