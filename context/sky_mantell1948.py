"""Astronomy context for the Mantell / Godman Field sightings, 7 January 1948 (CST = UTC-6).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Observer sites are set by hand: Godman Field (Fort Knox), the crash area south-west of Franklin, Madisonville and
Nashville (city centres). Altitudes are geometric (no refraction). Prints the Sun, Moon and Venus at the times that
matter in the record, Venus's magnitude and phase, and rise/set times at Godman Field.
"""
import os
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield import almanac
from skyfield.api import load, wgs84
from skyfield.jpllib import SpiceKernel
from skyfield.magnitudelib import planetary_magnitude

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
CST = timezone(timedelta(hours=-6))

SITES = [("Godman Field", 37.907, -85.972), ("Franklin KY (crash area)", 36.72, -86.58),
         ("Madisonville KY", 37.33, -87.50), ("Nashville TN", 36.16, -86.78)]
TIMES = [(13, 15), (13, 45), (14, 0), (14, 30), (14, 45), (15, 0), (15, 15), (15, 30), (15, 50), (16, 45), (17, 30),
         (18, 0), (18, 30), (19, 0)]
BODIES = [("Sun", "sun"), ("Moon", "moon"), ("Venus", "venus")]


def t_cst(h, m):
    return ts.from_datetime(datetime(1948, 1, 7, h, m, tzinfo=CST))


def main():
    earth = eph["earth"]
    for name, lat, lon in SITES:
        obs = earth + wgs84.latlon(lat, lon)
        print(f"== {name} {lat} {lon}")
        for h, m in TIMES:
            t = t_cst(h, m)
            row = [f"{h:02d}:{m:02d} CST"]
            for label, key in BODIES:
                alt, az, _ = obs.at(t).observe(eph[key]).apparent().altaz()
                row.append(f"{label} alt {alt.degrees:5.1f} az {az.degrees:5.1f}")
            sep = obs.at(t).observe(eph["venus"]).apparent().separation_from(obs.at(t).observe(eph["sun"]).apparent())
            row.append(f"Venus-Sun {sep.degrees:4.1f}")
            print("  " + " | ".join(row))
    t = t_cst(15, 0)
    print("Venus magnitude", round(float(planetary_magnitude(earth.at(t).observe(eph["venus"]))), 2))
    print("Venus fraction illuminated", round(float(almanac.fraction_illuminated(eph, "venus", t)), 3))
    godman = wgs84.latlon(37.907, -85.972)
    t0, t1 = t_cst(6, 0), ts.from_datetime(datetime(1948, 1, 8, 6, 0, tzinfo=CST))
    tt, yy = almanac.find_discrete(t0, t1, almanac.sunrise_sunset(eph, godman))
    for ti, y in zip(tt, yy):
        print("Sun", "rise" if y else "set", ti.astimezone(CST).strftime("%H:%M CST"))
    for label, key in (("Moon", "moon"), ("Venus", "venus")):
        tt, yy = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, eph[key], godman))
        for ti, y in zip(tt, yy):
            print(label, "rise" if y else "set", ti.astimezone(CST).strftime("%H:%M CST"))


if __name__ == "__main__":
    main()
