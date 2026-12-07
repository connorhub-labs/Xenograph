"""Astronomy context for the Belgian wave: Eupen/Gileppe evening of 29 November 1989 (CET = UTC+1) and the
Ramillies/Thorembais night of 30-31 March 1990 (CEST = UTC+2; Belgium went to summer time on 25 March 1990).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).

Observer points are set by hand and approximate:
  - Kortenbach viewpoint near Membach, where the Eupen gendarmes watched the light over the Gileppe tower:
    50.6408 N, 5.9972 E, 240 m (the coordinates Patrick Gross uses for his own Venus table).
  - Gileppe dam tower, the reference the gendarmes gave: about 50.590 N, 5.967 E (set by hand from the dam's
    position; good to a few hundred metres). The script prints the azimuth from the viewpoint to it.
  - Ramillies (home of the gendarme who called Glons): about 50.635 N, 4.905 E, 140 m.
Altitudes are geometric (no refraction).
"""
import math
import os
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield import almanac
from skyfield.api import load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
CET = timezone(timedelta(hours=1))
CEST = timezone(timedelta(hours=2))


def bearing(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


def table(title, lat, lon, elev, start, end, step_min, bodies):
    print(f"# {title}")
    obs = eph["earth"] + wgs84.latlon(lat, lon, elevation_m=elev)
    print("local_time," + ",".join(f"{n}_alt,{n}_az" for n, _ in bodies))
    t = start
    while t <= end:
        tt = ts.from_datetime(t)
        cells = []
        for _, key in bodies:
            alt, az, _ = obs.at(tt).observe(eph[key]).apparent().altaz()
            cells.append(f"{alt.degrees:.1f},{az.degrees:.0f}")
        print(t.strftime("%Y-%m-%d %H:%M") + "," + ",".join(cells))
        t += timedelta(minutes=step_min)


def main():
    vp = (50.6408, 5.9972)
    tower = (50.590, 5.967)
    print(f"Azimuth Kortenbach viewpoint -> Gileppe tower: {bearing(*vp, *tower):.0f} deg")
    table("Kortenbach viewpoint, 29 Nov 1989 (CET)", vp[0], vp[1], 240,
          datetime(1989, 11, 29, 17, 0, tzinfo=CET), datetime(1989, 11, 29, 20, 0, tzinfo=CET), 15,
          [("Venus", "venus"), ("Saturn", "saturn barycenter"), ("Moon", "moon"), ("Sun", "sun")])
    obs = eph["earth"] + wgs84.latlon(vp[0], vp[1], elevation_m=240)
    f = almanac.risings_and_settings(eph, eph["venus"], wgs84.latlon(vp[0], vp[1], elevation_m=240))
    t, y = almanac.find_discrete(ts.from_datetime(datetime(1989, 11, 29, 12, 0, tzinfo=CET)),
                                 ts.from_datetime(datetime(1989, 11, 29, 23, 0, tzinfo=CET)), f)
    for ti, yi in zip(t, y):
        print("Venus", "rise" if yi else "set", ti.astimezone(CET).strftime("%H:%M CET"))
    tt = ts.from_datetime(datetime(1989, 11, 29, 18, 30, tzinfo=CET))
    print(f"Moon illuminated 29 Nov 18:30 CET: {almanac.fraction_illuminated(eph, 'moon', tt) * 100:.0f}%")
    table("Ramillies, 30-31 Mar 1990 (CEST)", 50.635, 4.905, 140,
          datetime(1990, 3, 30, 22, 30, tzinfo=CEST), datetime(1990, 3, 31, 1, 30, tzinfo=CEST), 30,
          [("Moon", "moon"), ("Jupiter", "jupiter barycenter"), ("Venus", "venus"), ("Mars", "mars"),
           ("Saturn", "saturn barycenter")])
    tt = ts.from_datetime(datetime(1990, 3, 31, 0, 0, tzinfo=CEST))
    print(f"Moon illuminated 31 Mar 00:00 CEST: {almanac.fraction_illuminated(eph, 'moon', tt) * 100:.0f}%")


if __name__ == "__main__":
    main()
