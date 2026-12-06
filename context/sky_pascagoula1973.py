"""Astronomy context for the Pascagoula 1973 event: sunset, twilight and the Moon on the evening of 11 October 1973.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are CDT (UTC-5): daylight time ran until 28 October 1973. Site: the west bank of the Pascagoula River at the
U.S. 90 bridge (the 2019 marker gives 30.3713, -88.5610). Altitudes are geometric (no refraction).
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
CDT = timezone(timedelta(hours=-5))
LAT, LON = 30.371, -88.561
site = wgs84.latlon(LAT, LON)
obs = eph["earth"] + site


def main():
    t0 = ts.from_datetime(datetime(1973, 10, 11, 12, 0, tzinfo=CDT))
    t1 = ts.from_datetime(datetime(1973, 10, 12, 2, 0, tzinfo=CDT))
    tt, yy = almanac.find_discrete(t0, t1, almanac.sunrise_sunset(eph, site))
    print("sun:", [(x.astimezone(CDT).strftime("%H:%M"), int(y)) for x, y in zip(tt, yy)])
    tt, yy = almanac.find_discrete(t0, t1, almanac.dark_twilight_day(eph, site))
    print("twilight changes (0 dark .. 4 day):", [(x.astimezone(CDT).strftime("%H:%M"), int(y)) for x, y in zip(tt, yy)])
    tt, yy = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, eph["moon"], site))
    print("moon rise(1)/set(0):", [(x.astimezone(CDT).strftime("%H:%M"), int(y)) for x, y in zip(tt, yy)])
    for h, m in ((18, 0), (19, 0), (20, 0), (21, 0)):
        t = ts.from_datetime(datetime(1973, 10, 11, h, m, tzinfo=CDT))
        alt, az, _ = obs.at(t).observe(eph["moon"]).apparent().altaz()
        print(f"{h:02d}:{m:02d} Moon alt {alt.degrees:.1f} az {az.degrees:.1f}, {almanac.fraction_illuminated(eph, 'moon', t) * 100:.0f}% lit")


if __name__ == "__main__":
    main()
