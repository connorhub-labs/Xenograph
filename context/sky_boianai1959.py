"""Astronomy context for Boianai, Territory of Papua, evenings of 26-28 June 1959 (local time UTC+10).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).

Observer point: Boianai mission station, 10 deg 02 min S, 149 deg 53 min E (the position given in the US Air Attache
report of 21 Jan 1960; Cruttwell's 1960 report gives 10 deg 01.5 min S, 149 deg 53 min E). Sea level. Altitudes are
geometric (no refraction). Places around Goodenough Bay (Giwa, Baniara, Dogura) are within about 30 km, which changes
planet altitudes and azimuths by well under half a degree, so the same table serves them.

Giwa position for the bearing check: 9 deg 41 min S, 149 deg 48 min E, as given (approximately) in the transcription of
Cruttwell's report; treat the resulting bearing as good to several degrees.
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
PNG = timezone(timedelta(hours=10))
LAT, LON = -(10 + 2 / 60), 149 + 53 / 60
GIWA = (-(9 + 41 / 60), 149 + 48 / 60)
BODIES = [("Venus", "venus"), ("Jupiter", "jupiter barycenter"), ("Saturn", "saturn barycenter"),
          ("Mars", "mars"), ("Mercury", "mercury"), ("Moon", "moon"), ("Sun", "sun")]


def bearing(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dl = math.radians(lon2 - lon1)
    x = math.sin(dl) * math.cos(p2)
    y = math.cos(p1) * math.sin(p2) - math.sin(p1) * math.cos(p2) * math.cos(dl)
    return (math.degrees(math.atan2(x, y)) + 360) % 360


def events(day):
    place = wgs84.latlon(LAT, LON)
    t0 = ts.from_datetime(datetime(1959, 6, day, 12, 0, tzinfo=PNG))
    t1 = ts.from_datetime(datetime(1959, 6, day + 1, 6, 0, tzinfo=PNG))
    out = []
    for name, key in [("Sun", "sun"), ("Venus", "venus"), ("Moon", "moon"), ("Jupiter", "jupiter barycenter"),
                      ("Saturn", "saturn barycenter"), ("Mars", "mars")]:
        f = almanac.risings_and_settings(eph, eph[key], place)
        t, y = almanac.find_discrete(t0, t1, f)
        for ti, yi in zip(t, y):
            out.append((ti.astimezone(PNG), f"{name} {'rise' if yi else 'set'}"))
    f = almanac.dark_twilight_day(eph, place)
    t, y = almanac.find_discrete(t0, t1, f)
    names = {0: "dark (astronomical twilight ends/begins)", 1: "astronomical twilight", 2: "nautical twilight",
             3: "civil twilight", 4: "day"}
    for ti, yi in zip(t, y):
        out.append((ti.astimezone(PNG), f"twilight state -> {names[int(yi)]}"))
    for when, what in sorted(out):
        print(f"  {when:%Y-%m-%d %H:%M} {what}")


def table(day, start_h, start_m, end_h, end_m, step):
    obs = eph["earth"] + wgs84.latlon(LAT, LON)
    print("local_time," + ",".join(f"{n}_alt,{n}_az" for n, _ in BODIES))
    t = datetime(1959, 6, day, start_h, start_m, tzinfo=PNG)
    end = datetime(1959, 6, day, end_h, end_m, tzinfo=PNG)
    while t <= end:
        tt = ts.from_datetime(t)
        cells = []
        for _, key in BODIES:
            alt, az, _ = obs.at(tt).observe(eph[key]).apparent().altaz()
            cells.append(f"{alt.degrees:.1f},{az.degrees:.0f}")
        print(t.strftime("%Y-%m-%d %H:%M") + "," + ",".join(cells))
        t += timedelta(minutes=step)


def magnitudes():
    from skyfield.magnitudelib import planetary_magnitude
    tt = ts.from_datetime(datetime(1959, 6, 26, 19, 0, tzinfo=PNG))
    earth = eph["earth"]
    for name, key in [("Venus", "venus"), ("Jupiter", "jupiter barycenter"), ("Saturn", "saturn barycenter"),
                      ("Mars", "mars"), ("Mercury", "mercury")]:
        try:
            m = planetary_magnitude(earth.at(tt).observe(eph[key]))
            print(f"  {name} magnitude 26 June 19:00: {float(m):.1f}")
        except Exception as e:  # magnitude model unavailable for this body/version
            print(f"  {name} magnitude: not computed ({e})")
    from skyfield.api import load as _load  # noqa: F401
    e = earth.at(tt)
    s, v = e.observe(eph["sun"]).apparent(), e.observe(eph["venus"]).apparent()
    print(f"  Venus elongation from the Sun 26 June 19:00: {s.separation_from(v).degrees:.1f} deg")
    print(f"  Venus illuminated fraction: {almanac.fraction_illuminated(eph, 'venus', tt) * 100:.0f}%")


def moon_21june():
    obs = eph["earth"] + wgs84.latlon(LAT, LON)
    tt = ts.from_datetime(datetime(1959, 6, 21, 1, 0, tzinfo=PNG))
    alt, az, _ = obs.at(tt).observe(eph["moon"]).apparent().altaz()
    pct = almanac.fraction_illuminated(eph, "moon", tt) * 100
    print(f"# 21 June 1959 01:00 (Stephen Gill Moi's sighting): Moon alt {alt.degrees:.1f} az {az.degrees:.0f}, "
          f"{pct:.0f}% lit")


def main():
    print(f"Azimuth Boianai -> Giwa (approximate positions): {bearing(LAT, LON, *GIWA):.0f} deg")
    print("# Planet brightness")
    magnitudes()
    moon_21june()
    for day in (26, 27, 28):
        print(f"# Rise/set and twilight, Boianai, {day} June 1959 (UTC+10)")
        events(day)
        tt = ts.from_datetime(datetime(1959, 6, day, 19, 0, tzinfo=PNG))
        print(f"  Moon illuminated at 19:00: {almanac.fraction_illuminated(eph, 'moon', tt) * 100:.0f}%")
        print(f"# Positions, Boianai, {day} June 1959")
        table(day, 18, 0, 23, 30, 15)


if __name__ == "__main__":
    main()
