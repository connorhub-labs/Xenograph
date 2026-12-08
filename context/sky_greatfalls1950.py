"""Context for the Great Falls (Mariana) film, August 1950: the Sun and Moon from the ball park.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are Mountain Standard Time (UTC-7), the zone of the 1950 OSI report ('Between 1125 and 1130 Mountain Standard
Time'). The sources disagree on the date (15 August in the 1950 report and press; '5th or 15th' in the January 1953
statement), so both candidate dates are computed.
Site: the Condon Report's coordinates for Great Falls, 47 deg 30' N, 111 deg 18' W (Case 47); the ball park (Legion Park)
lies in the north-west of the city, so the site is uncertain by about a mile; elevation 3,312 ft (Baker 1968).
Altitudes are geometric (no refraction).
"""
import os
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield.api import load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
MST = timezone(timedelta(hours=-7))
LAT, LON, ELEV_M = 47.5, -(111 + 18 / 60), 1009


def altaz(obs, body, dt):
    a = obs.at(ts.from_datetime(dt)).observe(eph[body]).apparent().altaz()
    return round(float(a[0].degrees), 1), round(float(a[1].degrees), 1)


def main():
    topo = wgs84.latlon(LAT, LON, elevation_m=ELEV_M)
    obs = eph["earth"] + topo
    for day in (5, 15):
        for hh, mm in ((11, 25), (11, 30)):
            dt = datetime(1950, 8, day, hh, mm, tzinfo=MST)
            t = ts.from_datetime(dt)
            frac = obs.at(t).observe(eph["moon"]).apparent().fraction_illuminated(eph["sun"])
            print(f"{day} Aug {hh:02d}:{mm:02d} MST sun alt/az", altaz(obs, "sun", dt),
                  "moon alt/az", altaz(obs, "moon", dt), "moon illuminated", round(float(frac), 2))


if __name__ == "__main__":
    main()
