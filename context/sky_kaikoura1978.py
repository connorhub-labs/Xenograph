"""Astronomy context for the Kaikoura lights, New Zealand, December 1978.

Computes Venus, Jupiter and Saturn rise times and positions for the nights of 20/21 and 30/31 December 1978
(and 2/3 January 1979, the TV1 filming at the Clarence River), as seen from the Kaikoura coast and Christchurch.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are NZDT (UTC+13): New Zealand daylight time was in force from 29 October 1978 to 4 March 1979.
Rise times: Skyfield almanac with standard refraction (-0.8333 deg for the upper limb at sea level). "At 13,000 ft"
adds the geometric dip of the horizon for an observer 3,960 m up (about 2.0 deg), with the same refraction allowance:
a rough figure, since refraction near the horizon from an aircraft depends on the actual temperature profile.
Altitudes and azimuths listed for set times are apparent (with standard refraction); azimuths are true, not magnetic
(magnetic declination at Kaikoura in 1978 was roughly 21-22 deg east, an approximate value not computed here).
Sites (approximate, +/- 2 km): Kaikoura -42.40, 173.68; Clarence River mouth -42.17, 173.93; Christchurch airport
-43.49, 172.53; Woodbourne (Blenheim) -41.52, 173.87.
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
NZDT = timezone(timedelta(hours=13))
SITES = {"Kaikoura": (-42.40, 173.68), "Clarence River mouth": (-42.17, 173.93), "Christchurch airport": (-43.49, 172.53),
         "Woodbourne": (-41.52, 173.87)}
BODIES = {"Venus": eph["venus"], "Jupiter": eph["jupiter barycenter"], "Saturn": eph["saturn barycenter"]}
DIP_13000 = math.degrees(math.sqrt(2 * 3962 / 6371000.0))


def rise(body, site, d0, horizon=-0.8333):
    lat, lon = SITES[site]
    topos = wgs84.latlon(lat, lon)
    t0 = ts.from_datetime(d0)
    t1 = ts.from_datetime(d0 + timedelta(hours=12))
    f = almanac.risings_and_settings(eph, BODIES[body], topos, horizon_degrees=horizon)
    tt, yy = almanac.find_discrete(t0, t1, f)
    return [(t.astimezone(NZDT).strftime("%H:%M"), "rise" if y else "set") for t, y in zip(tt, yy)]


def pos(body, site, dt):
    lat, lon = SITES[site]
    obs = eph["earth"] + wgs84.latlon(lat, lon)
    a = obs.at(ts.from_datetime(dt)).observe(BODIES[body]).apparent()
    alt, az, _ = a.altaz()
    return alt.degrees, az.degrees


def main():
    nights = [datetime(1978, 12, 20, 21, 0, tzinfo=NZDT), datetime(1978, 12, 30, 21, 0, tzinfo=NZDT), datetime(1979, 1, 2, 21, 0, tzinfo=NZDT)]
    for d0 in nights:
        print("night of", d0.strftime("%d %b %Y"))
        for site in SITES:
            for b in BODIES:
                print(f"  {site:22s} {b:8s} sea level: {rise(b, site, d0)}  at 13,000 ft: {rise(b, site, d0, -0.8333 - DIP_13000)}")
    print("dip of horizon at 13,000 ft: %.2f deg" % DIP_13000)
    checks = [(datetime(1978, 12, 20, 23, 50, tzinfo=NZDT), "Woodbourne"), (datetime(1978, 12, 21, 3, 28, tzinfo=NZDT), "Kaikoura"),
              (datetime(1978, 12, 21, 3, 58, tzinfo=NZDT), "Kaikoura"), (datetime(1978, 12, 21, 4, 0, tzinfo=NZDT), "Christchurch airport"),
              (datetime(1978, 12, 31, 0, 12, tzinfo=NZDT), "Kaikoura"), (datetime(1978, 12, 31, 0, 30, tzinfo=NZDT), "Kaikoura"),
              (datetime(1978, 12, 31, 2, 20, tzinfo=NZDT), "Christchurch airport"), (datetime(1978, 12, 31, 2, 30, tzinfo=NZDT), "Christchurch airport"),
              (datetime(1978, 12, 31, 2, 51, tzinfo=NZDT), "Clarence River mouth"), (datetime(1978, 12, 31, 3, 0, tzinfo=NZDT), "Clarence River mouth")]
    for dt, site in checks:
        s = ", ".join("%s alt %.1f az %.1f" % ((b,) + pos(b, site, dt)) for b in BODIES)
        print(dt.strftime("%d %b %H:%M NZDT"), site, "->", s)


if __name__ == "__main__":
    main()
