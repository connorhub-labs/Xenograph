"""Astronomy context for the Lubbock Lights series, 25 and 30 August 1951.

Lubbock (CST = UTC-6) and Albuquerque (MST = UTC-7); neither city kept daylight saving time in 1951.
Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Sites are city centres set by hand. Altitudes are geometric (no refraction).
Prints sunset, end of civil and astronomical twilight, Moon phase and the Moon's position at the reported times.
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
MST = timezone(timedelta(hours=-7))

SITES = {
    "Lubbock": (33.58, -101.85, 990, CST),
    "Albuquerque": (35.08, -106.62, 1520, MST),
}
CASES = [
    ("Lubbock", (1951, 8, 25), [(21, 10), (21, 20), (22, 20), (23, 30)]),
    ("Albuquerque", (1951, 8, 25), [(19, 20), (21, 58)]),
    ("Lubbock", (1951, 8, 30), [(23, 30)]),
    ("Lubbock", (1951, 9, 1), [(23, 20)]),
]


def fmt(t, tz):
    return t.utc_datetime().astimezone(tz).strftime("%H:%M")


def main():
    for site, (y, mo, d), times in CASES:
        lat, lon, elev, tz = SITES[site]
        topo = wgs84.latlon(lat, lon, elevation_m=elev)
        obs = eph["earth"] + topo
        t0 = ts.from_datetime(datetime(y, mo, d, 12, 0, tzinfo=tz))
        t1 = ts.from_datetime(datetime(y, mo, d, 12, 0, tzinfo=tz) + timedelta(days=1))
        tt, ev = almanac.find_discrete(t0, t1, almanac.dark_twilight_day(eph, topo))
        trans = [(fmt(t, tz), int(e)) for t, e in zip(tt, ev)]
        print(f"== {site} {y}-{mo:02d}-{d:02d}  twilight transitions (local, state after): {trans}")
        tt, ev = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, eph["moon"], topo))
        print("   moon rise(1)/set(0):", [(fmt(t, tz), int(e)) for t, e in zip(tt, ev)])
        for h, m in times:
            t = ts.from_datetime(datetime(y, mo, d, h, m, tzinfo=tz))
            sun_alt = obs.at(t).observe(eph["sun"]).apparent().altaz()[0].degrees
            alt, az, _ = obs.at(t).observe(eph["moon"]).apparent().altaz()
            illum = almanac.fraction_illuminated(eph, "moon", t) * 100
            print(f"   {h:02d}:{m:02d} sun_alt {sun_alt:.1f}  moon_alt {alt.degrees:.1f} az {az.degrees:.0f}  illum {illum:.0f}%")


if __name__ == "__main__":
    main()
