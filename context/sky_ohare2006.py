"""Astronomy context for O'Hare International Airport, afternoon of 7 November 2006 (CST = UTC-6).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Site: Concourse C of Terminal 1, O'Hare (about 41.9787 N, 87.9020 W, 200 m), set by hand from the airport layout.
Altitudes are geometric (no refraction); sunset and twilight times use the almanac's standard refraction.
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
LAT, LON, ELEV = 41.9787, -87.9020, 200


def main():
    site = wgs84.latlon(LAT, LON, elevation_m=ELEV)
    obs = eph["earth"] + site
    print("time_CST,sun_alt,sun_az,moon_alt,moon_az")
    for h, m in [(16, 0), (16, 15), (16, 30), (16, 45), (17, 0)]:
        t = ts.from_datetime(datetime(2006, 11, 7, h, m, tzinfo=CST))
        s = obs.at(t).observe(eph["sun"]).apparent().altaz()
        mo = obs.at(t).observe(eph["moon"]).apparent().altaz()
        print(f"{h:02d}:{m:02d},{s[0].degrees:.1f},{s[1].degrees:.0f},{mo[0].degrees:.1f},{mo[1].degrees:.0f}")
    t0 = ts.from_datetime(datetime(2006, 11, 7, 12, 0, tzinfo=CST))
    t1 = ts.from_datetime(datetime(2006, 11, 8, 0, 0, tzinfo=CST))
    times, events = almanac.find_discrete(t0, t1, almanac.sunrise_sunset(eph, site))
    for t, e in zip(times, events):
        print("sunset" if not e else "sunrise", t.astimezone(CST).strftime("%H:%M"))
    times, events = almanac.find_discrete(t0, t1, almanac.dark_twilight_day(eph, site))
    names = {0: "night", 1: "astronomical twilight", 2: "nautical twilight", 3: "civil twilight", 4: "day"}
    for t, e in zip(times, events):
        print("begins", names[int(e)], t.astimezone(CST).strftime("%H:%M"))
    t = ts.from_datetime(datetime(2006, 11, 7, 16, 30, tzinfo=CST))
    print("moon illuminated fraction", round(float(almanac.fraction_illuminated(eph, "moon", t)), 2))


if __name__ == "__main__":
    main()
