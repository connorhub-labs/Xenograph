"""Context for the Tremonton film, 2 July 1952: the Sun as seen from near Tremonton, Utah.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are Mountain Standard Time (UTC-7): the 1952 letter gives '1110', the 1956 interview '11 A.M., Mountain Standard
Time', and the Air Force asked the Naval Observatory for the Sun at 1810Z (= 11:10 MST).
Site: an approximate point about 7 miles from Tremonton along the highway to the north-west (the film letter says
'about seven miles north of Tremonton on U.S. Highway No. 30S'); the exact spot is not known, so the point carries
an uncertainty of several miles, which changes the Sun's position by well under a degree.
Altitudes are apparent (standard refraction).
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
LAT, LON, ELEV_M = 41.79, -112.24, 1340


def altaz(obs, dt):
    a = obs.at(ts.from_datetime(dt)).observe(eph["sun"]).apparent().altaz("standard")
    return round(float(a[0].degrees), 1), round(float(a[1].degrees), 1)


def main():
    obs = eph["earth"] + wgs84.latlon(LAT, LON, elevation_m=ELEV_M)
    for hh, mm in ((10, 45), (11, 0), (11, 10), (11, 30)):
        dt = datetime(1952, 7, 2, hh, mm, tzinfo=MST)
        print(f"{hh:02d}:{mm:02d} MST alt/az", altaz(obs, dt))
    # the same instant from Tremonton itself, to show how little the site matters
    obs2 = eph["earth"] + wgs84.latlon(41.71, -112.17, elevation_m=1310)
    print("11:10 MST from Tremonton alt/az", altaz(obs2, datetime(1952, 7, 2, 11, 10, tzinfo=MST)))


if __name__ == "__main__":
    main()
