"""Astronomy context for the Hudson Valley sightings: 17 and 24 March 1983, 24 July and 20 August 1984.

Eastern time: EST (UTC-5) in March 1983 (daylight time began 24 April 1983); EDT (UTC-4) in July-August 1984.
Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Sites are town centres set by hand. Altitudes are geometric (no refraction).
Prints twilight, Moon rise/set and phase, and the altitude/azimuth of the Moon and bright planets at the reported times.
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
EST = timezone(timedelta(hours=-5))
EDT = timezone(timedelta(hours=-4))

SITES = {
    "Brewster": (41.40, -73.62, 150, EST),
    "Yorktown Heights": (41.27, -73.78, 150, EST),
    "Indian Point (Buchanan)": (41.27, -73.95, 20, EDT),
    "Mahopac": (41.37, -73.73, 200, EDT),
}
CASES = [
    ("Brewster", (1983, 3, 17), [(20, 40), (21, 0)]),
    ("Yorktown Heights", (1983, 3, 24), [(20, 45), (21, 30)]),
    ("Indian Point (Buchanan)", (1984, 7, 24), [(22, 30)]),
    ("Mahopac", (1984, 8, 20), [(21, 0)]),
]
BODIES = [("moon", "moon"), ("venus", "venus"), ("mars", "mars"), ("jupiter", "jupiter barycenter"),
          ("saturn", "saturn barycenter")]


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
        print(f"== {site} {y}-{mo:02d}-{d:02d} twilight transitions (local, state after): "
              f"{[(fmt(t, tz), int(e)) for t, e in zip(tt, ev)]}")
        tt, ev = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, eph["moon"], topo))
        print("   moon rise(1)/set(0):", [(fmt(t, tz), int(e)) for t, e in zip(tt, ev)])
        for h, m in times:
            t = ts.from_datetime(datetime(y, mo, d, h, m, tzinfo=tz))
            sun_alt = obs.at(t).observe(eph["sun"]).apparent().altaz()[0].degrees
            illum = almanac.fraction_illuminated(eph, "moon", t) * 100
            parts = []
            for name, key in BODIES:
                alt, az, _ = obs.at(t).observe(eph[key]).apparent().altaz()
                parts.append(f"{name} {alt.degrees:.0f}/{az.degrees:.0f}")
            print(f"   {h:02d}:{m:02d} sun_alt {sun_alt:.1f} moon_illum {illum:.0f}%  alt/az: " + ", ".join(parts))


if __name__ == "__main__":
    main()
