"""Astronomy context near the Kessel VOR/DME (ESL), West Virginia, evening of 21 April 2022 (EDT = UTC-4).

The FAA Mandatory Occurrence Report ZDC-M-2022/04/21-0001 gives 22 April 2022 01:52 UTC and puts the jet at FL450,
3 miles south-west of ESL. ESL: 39.2255 N, 78.9895 W (AirNav, navaid data published 26 November 2026). The site used
here is 3 nautical miles from ESL on a bearing of 225 deg (true), at 13,716 m (45,000 ft) and at the surface.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Altitudes are geometric (no refraction). The "shadow height" is the height straight above the site below which the
Earth hides the Sun: R * (1/cos(d) - 1) for a sea-level Earth of radius R and solar depression d (no refraction, no
atmosphere), measured from the site's own height outward along the local vertical.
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
EDT = timezone(timedelta(hours=-4))
UTC = timezone.utc
ESL_LAT, ESL_LON = 39.2254928, -78.9895000
R_EARTH_KM = 6371.0


def offset(lat, lon, dist_nm, bearing_deg):
    d = dist_nm * 1.852 / R_EARTH_KM
    b = math.radians(bearing_deg)
    la1, lo1 = math.radians(lat), math.radians(lon)
    la2 = math.asin(math.sin(la1) * math.cos(d) + math.cos(la1) * math.sin(d) * math.cos(b))
    lo2 = lo1 + math.atan2(math.sin(b) * math.sin(d) * math.cos(la1), math.cos(d) - math.sin(la1) * math.sin(la2))
    return math.degrees(la2), math.degrees(lo2)


def main():
    lat, lon = offset(ESL_LAT, ESL_LON, 3, 225)
    print(f"site {lat:.4f} N {lon:.4f} E")
    for label, elev in (("FL450", 13716), ("surface", 600)):
        site = wgs84.latlon(lat, lon, elevation_m=elev)
        obs = eph["earth"] + site
        print(f"-- {label}")
        print("time_UTC,time_EDT,sun_alt,sun_az,shadow_height_km,moon_alt,moon_az")
        for h, m in [(1, 30), (1, 45), (1, 52), (2, 0), (2, 15)]:
            t = ts.from_datetime(datetime(2022, 4, 22, h, m, tzinfo=UTC))
            s = obs.at(t).observe(eph["sun"]).apparent().altaz()
            mo = obs.at(t).observe(eph["moon"]).apparent().altaz()
            dep = -s[0].degrees
            shadow = (R_EARTH_KM + elev / 1000) * (1 / math.cos(math.radians(dep)) - 1) if dep > 0 else 0.0
            le = t.utc_datetime().astimezone(EDT).strftime("%H:%M")
            print(f"{h:02d}:{m:02d},{le},{s[0].degrees:.1f},{s[1].degrees:.0f},{shadow:.0f},{mo[0].degrees:.1f},{mo[1].degrees:.0f}")
    site = wgs84.latlon(lat, lon, elevation_m=600)
    t0 = ts.from_datetime(datetime(2022, 4, 21, 18, 0, tzinfo=EDT))
    t1 = ts.from_datetime(datetime(2022, 4, 22, 2, 0, tzinfo=EDT))
    times, events = almanac.find_discrete(t0, t1, almanac.sunrise_sunset(eph, site))
    for t, e in zip(times, events):
        print("surface", "sunset" if not e else "sunrise", t.astimezone(EDT).strftime("%H:%M EDT"))
    times, events = almanac.find_discrete(t0, t1, almanac.dark_twilight_day(eph, site))
    names = {0: "night", 1: "astronomical twilight", 2: "nautical twilight", 3: "civil twilight", 4: "day"}
    for t, e in zip(times, events):
        print("surface begins", names[int(e)], t.astimezone(EDT).strftime("%H:%M EDT"))
    t = ts.from_datetime(datetime(2022, 4, 22, 1, 52, tzinfo=UTC))
    print("moon illuminated fraction", round(float(almanac.fraction_illuminated(eph, "moon", t)), 2))
    # Lowest sunlit elevation looking toward the Sun's azimuth, for objects at given heights, at 01:52 UTC from FL450.
    s = (eph["earth"] + wgs84.latlon(lat, lon, elevation_m=13716)).at(t).observe(eph["sun"]).apparent().altaz()
    dep = math.radians(-s[0].degrees)
    for h_km in (310, 420, 540):
        print(f"object height {h_km} km: sunlit toward az {s[1].degrees:.0f} up to elevation",
              f"{max_lit_elevation(dep, 13.716, h_km):.0f} deg; overhead lit: {lit(dep, 13.716, h_km, 90)}")


def ray_point(hs, h, e_deg):
    """Point (2D, Earth centre at origin, site on +y axis) where a ray from the site at elevation e reaches height h."""
    R = R_EARTH_KM
    e = math.radians(e_deg)
    sy = R + hs
    v = (math.cos(e), math.sin(e))
    # |S + k v| = R + h  ->  k^2 + 2 k (S.v) + |S|^2 - (R+h)^2 = 0
    b = sy * v[1]
    c = sy * sy - (R + h) ** 2
    k = -b + math.sqrt(b * b - c)
    return (k * v[0], sy + k * v[1])


def lit(dep, hs, h, e_deg):
    """True if the point at height h along the ray toward the Sun's azimuth (elevation e) is sunlit."""
    x, y = ray_point(hs, h, e_deg)
    # Sun direction: horizontal toward +x at the site, depressed by dep below the local horizon.
    u = (math.cos(dep), -math.sin(dep))
    d = x * u[0] + y * u[1]
    if d > 0:
        return True
    px, py = x - d * u[0], y - d * u[1]
    return math.hypot(px, py) > R_EARTH_KM


def max_lit_elevation(dep, hs, h):
    best = -1.0
    for tenth in range(0, 901):
        if lit(dep, hs, h, tenth / 10):
            best = tenth / 10
        else:
            break
    return best


if __name__ == "__main__":
    main()
