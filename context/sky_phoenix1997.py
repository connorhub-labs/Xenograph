"""Astronomy context for the Phoenix Lights, evening of 13 March 1997 (MST = UTC-7; Arizona keeps no DST).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Observer sites are city centres set by hand: Prescott, Phoenix (downtown) and Tucson. Altitudes are geometric (no
refraction). Comet Hale-Bopp (C/1995 O1) is not in DE421: with --horizons the script also asks the JPL Horizons API
for its topocentric azimuth/elevation from Phoenix (network needed); otherwise it prints the values fetched on
2026-12-06 (constants below).
"""
import math
import os
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield import almanac
from skyfield.api import load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
MST = timezone(timedelta(hours=-7))

SITES = [("Prescott", 34.54, -112.47, 1640), ("Phoenix", 33.45, -112.07, 340), ("Tucson", 32.22, -110.97, 730)]
TIMES = [(19, 30), (20, 0), (20, 30), (21, 0), (21, 30), (22, 0), (22, 30)]
BODIES = [("Sun", "sun"), ("Moon", "moon"), ("Venus", "venus"), ("Mars", "mars"), ("Jupiter", "jupiter barycenter"),
          ("Saturn", "saturn barycenter")]

# JPL Horizons, Hale-Bopp from Phoenix (-112.07, 33.45, 0.34 km), airless apparent, fetched 2026-12-06.
HALE_BOPP_PHOENIX = [("19:30", 317.1, 7.2), ("20:00", 320.8, 3.1), ("20:30", 324.8, -0.7), ("21:00", 329.2, -4.1)]


def horizons_hale_bopp():
    q = {"format": "text", "COMMAND": "'DES=C/1995 O1;CAP;'", "OBJ_DATA": "'NO'", "MAKE_EPHEM": "'YES'",
         "EPHEM_TYPE": "'OBSERVER'", "CENTER": "'coord@399'", "COORD_TYPE": "'GEODETIC'",
         "SITE_COORD": "'-112.07,33.45,0.34'", "START_TIME": "'1997-03-14 02:30'", "STOP_TIME": "'1997-03-14 04:00'",
         "STEP_SIZE": "'30m'", "QUANTITIES": "'4'", "APPARENT": "'AIRLESS'"}
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q)
    text = urllib.request.urlopen(url, timeout=60).read().decode()
    rows = text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    return [r.strip() for r in rows]


def main():
    print("site,time_MST," + ",".join(f"{n}_alt,{n}_az" for n, _ in BODIES))
    for name, lat, lon, elev in SITES:
        obs = eph["earth"] + wgs84.latlon(lat, lon, elevation_m=elev)
        for h, m in TIMES:
            t = ts.from_datetime(datetime(1997, 3, 13, h, m, tzinfo=MST))
            cells = []
            for _, key in BODIES:
                alt, az, _ = obs.at(t).observe(eph[key]).apparent().altaz()
                cells.append(f"{alt.degrees:.1f},{az.degrees:.0f}")
            print(f"{name},{h:02d}:{m:02d}," + ",".join(cells))
    phx = wgs84.latlon(33.45, -112.07, elevation_m=340)
    t0 = ts.from_datetime(datetime(1997, 3, 13, 12, 0, tzinfo=MST))
    t1 = ts.from_datetime(datetime(1997, 3, 14, 12, 0, tzinfo=MST))
    f = almanac.sunrise_sunset(eph, phx)
    for t, up in zip(*almanac.find_discrete(t0, t1, f)):
        print(("Sunrise" if up else "Sunset") + " Phoenix: " + t.astimezone(MST).strftime("%Y-%m-%d %H:%M MST"))
    f = almanac.dark_twilight_day(eph, phx)
    for t, k in zip(*almanac.find_discrete(t0, t1, f)):
        print("Phoenix twilight state " + str(k) + " from " + t.astimezone(MST).strftime("%H:%M MST"))
    f = almanac.risings_and_settings(eph, eph["moon"], phx)
    for t, up in zip(*almanac.find_discrete(t0, t1, f)):
        print(("Moonrise" if up else "Moonset") + " Phoenix: " + t.astimezone(MST).strftime("%Y-%m-%d %H:%M MST"))
    t = ts.from_datetime(datetime(1997, 3, 13, 21, 0, tzinfo=MST))
    print(f"Moon illuminated at 21:00 MST: {almanac.fraction_illuminated(eph, 'moon', t) * 100:.0f}%")
    if "--horizons" in sys.argv:
        for row in horizons_hale_bopp():
            print("Hale-Bopp (Horizons, UT): " + row)
    else:
        for hm, az, alt in HALE_BOPP_PHOENIX:
            print(f"Hale-Bopp from Phoenix {hm} MST: alt {alt:.1f}, az {az:.0f} (JPL Horizons, fetched 2026-12-06)")


if __name__ == "__main__":
    main()
