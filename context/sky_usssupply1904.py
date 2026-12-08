"""Context for the USS Supply sighting, 28 February 1904: the Sun and Moon as seen from the Supply's reported position,
the time of sunrise there, the distance and bearing from San Francisco, and what the Monthly Weather Review's
Greenwich figure would mean.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).

Position: 35 deg 58 min N, 128 deg 36 min W (Schofield's paragraph 1, Monthly Weather Review, March 1904, p. 115);
the article's dateline position (36 deg 20 min N, 127 deg 36 min W) is also run.
On-board time: the sources give 6:10 a.m. without saying which time the Supply kept. The run assumes local mean time at
the reported longitude (UTC - 8 h 34.4 min) and also shows local apparent time and Pacific standard time (UTC-8) as
alternatives. Altitudes are geometric (no refraction); sunrise uses skyfield's standard refraction.
"""
import os
from datetime import datetime, timedelta, timezone
from math import asin, atan2, cos, degrees, radians, sin, sqrt

import skyfield_data
from skyfield import almanac
from skyfield.api import load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
OBS = (35 + 58 / 60, -(128 + 36 / 60))
DATELINE = (36 + 20 / 60, -(127 + 36 / 60))
SF = (37.807, -122.475)  # Golden Gate, rounded


def gc(a, b):
    la1, lo1, la2, lo2 = map(radians, (*a, *b))
    d = 2 * 3958.76 * asin(sqrt(sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2))
    brg = degrees(atan2(sin(lo2 - lo1) * cos(la2), cos(la1) * sin(la2) - sin(la1) * cos(la2) * cos(lo2 - lo1))) % 360
    return d, brg


def dirn(az):
    return ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW',
            'W', 'WNW', 'NW', 'NNW'][int((az + 11.25) % 360 // 22.5)]


def main():
    lmt_offset = timedelta(hours=OBS[1] / 15)  # negative
    t_lmt = datetime(1904, 2, 28, 6, 10, tzinfo=timezone.utc) - lmt_offset
    print(f"6:10 local mean time at {OBS[1]:.3f} = {t_lmt:%Y-%m-%d %H:%M} UTC (offset {lmt_offset.total_seconds() / 60:.1f} min)")
    # equation of time from the Sun's hour angle at that instant
    obs = eph["earth"] + wgs84.latlon(*OBS)
    t = ts.from_datetime(t_lmt)
    ha, _, _ = obs.at(t).observe(eph["sun"]).apparent().hadec()
    eot = (ha.hours + 12) % 24 - 6 - 10 / 60  # apparent solar time minus mean time, hours
    print(f"apparent minus mean solar time: {eot * 60:.1f} min")
    t_pst = datetime(1904, 2, 28, 6, 10, tzinfo=timezone(timedelta(hours=-8)))
    t_lat = t_lmt - timedelta(hours=eot)
    for label, dt in (("local mean time", t_lmt), ("local apparent time", t_lat), ("UTC-8", t_pst)):
        tt = ts.from_datetime(dt)
        for name, body in (("Sun", eph["sun"]), ("Moon", eph["moon"])):
            alt, az, _ = obs.at(tt).observe(body).apparent().altaz()
            print(f"  6:10 {label:20s} {name}: alt {alt.degrees:6.1f} az {az.degrees:5.1f} ({dirn(az.degrees)})")
        print(f"  Moon illuminated: {almanac.fraction_illuminated(eph, 'moon', tt) * 100:.0f}%")
    t0 = ts.utc(1904, 2, 28, 10)
    t1 = ts.utc(1904, 2, 28, 20)
    f = almanac.sunrise_sunset(eph, wgs84.latlon(*OBS))
    times, events = almanac.find_discrete(t0, t1, f)
    for ti, ev in zip(times, events):
        u = ti.utc_datetime()
        print(f"sun{'rise' if ev else 'set'} {u:%H:%M} UTC = {(u + lmt_offset):%H:%M} local mean time")
    # what UTC 03:12 would be
    for g in ((3, 12), (15, 12)):
        u = datetime(1904, 2, 28, *g, tzinfo=timezone.utc)
        print(f"GMT {g[0]:02d}:{g[1]:02d} = {(u + lmt_offset):%H:%M} local mean time at the position")
    for name, p in (("paragraph-1 position", OBS), ("dateline position", DATELINE)):
        d, b = gc(SF, p)
        print(f"Golden Gate -> {name}: {d:.0f} statute mi ({d / 1.15078:.0f} nmi), bearing {b:.0f} ({dirn(b)})")
    d, b = gc(OBS, DATELINE)
    print(f"paragraph-1 position -> dateline position: {d:.0f} statute mi, bearing {b:.0f}")


if __name__ == "__main__":
    main()
