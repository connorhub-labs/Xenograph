"""Astronomy context for the Draguignan / Trans-en-Provence reports of 1972-1974 (evt-draguignan-area-sightings-1972-1974).

France kept CET (UTC+1) all year until summer time returned in 1976, so every time here is CET.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).

Observer points are set by hand and approximate (good to 1-2 km; the sources give no exact sites):
  - Draguignan town centre: 43.536 N, 6.464 E, 180 m (10 Feb and 2 Mar 1974 reports).
  - 5 km south of Draguignan near Les Nourradons: 43.495 N, 6.460 E, 200 m (25 Jan 1972).
  - Trans-en-Provence / Valbourges: 43.503 N, 6.487 E, 150 m (19 Dec 1973, Le Peical 1974, late Feb 1974).
  - Figanieres: 43.569 N, 6.497 E, 370 m (26 Nov 1973).
Altitudes are geometric (no refraction); the terrain horizon (hills on every side) is not modelled.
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
CET = timezone(timedelta(hours=1))

BODIES = [("Sun", "sun"), ("Moon", "moon"), ("Venus", "venus"), ("Mars", "mars"),
          ("Jupiter", "jupiter barycenter"), ("Saturn", "saturn barycenter")]

SITES = {
    "draguignan": (43.536, 6.464, 180),
    "nourradons_s": (43.495, 6.460, 200),
    "trans": (43.503, 6.487, 150),
    "figanieres": (43.569, 6.497, 370),
}


def table(title, site, start, end, step_min):
    lat, lon, elev = SITES[site]
    print(f"# {title} ({site} {lat} N {lon} E)")
    obs = eph["earth"] + wgs84.latlon(lat, lon, elevation_m=elev)
    print("local_time_cet," + ",".join(f"{n}_alt,{n}_az" for n, _ in BODIES))
    t = start
    while t <= end:
        tt = ts.from_datetime(t)
        cells = []
        for _, key in BODIES:
            alt, az, _ = obs.at(tt).observe(eph[key]).apparent().altaz()
            cells.append(f"{alt.degrees:.1f},{az.degrees:.0f}")
        print(t.strftime("%Y-%m-%d %H:%M") + "," + ",".join(cells))
        t += timedelta(minutes=step_min)
    mid = ts.from_datetime(start)
    print(f"Moon illuminated at {start.strftime('%H:%M')}: {almanac.fraction_illuminated(eph, 'moon', mid) * 100:.0f}%")


def sun_events(site, day):
    lat, lon, elev = SITES[site]
    topos = wgs84.latlon(lat, lon, elevation_m=elev)
    t0 = ts.from_datetime(datetime(day.year, day.month, day.day, 0, 0, tzinfo=CET))
    t1 = ts.from_datetime(datetime(day.year, day.month, day.day, 23, 59, tzinfo=CET))
    f = almanac.dark_twilight_day(eph, topos)
    times, events = almanac.find_discrete(t0, t1, f)
    names = {0: "night", 1: "astronomical twilight", 2: "nautical twilight", 3: "civil twilight", 4: "day"}
    prev = f(t0).item()
    for t, e in zip(times, events):
        print(f"  {day:%Y-%m-%d} {t.astimezone(CET):%H:%M} CET {names[prev]} -> {names[int(e)]}")
        prev = int(e)


def main():
    table("25 Jan 1972, 5 km S of Draguignan, 20:50-21:50", "nourradons_s",
          datetime(1972, 1, 25, 20, 50, tzinfo=CET), datetime(1972, 1, 25, 21, 50, tzinfo=CET), 30)
    table("26 Nov 1973, Figanieres, 18:15-18:30", "figanieres",
          datetime(1973, 11, 26, 18, 0, tzinfo=CET), datetime(1973, 11, 26, 18, 30, tzinfo=CET), 15)
    sun_events("figanieres", datetime(1973, 11, 26))
    table("19 Dec 1973, Valbourges, 20:45", "trans",
          datetime(1973, 12, 19, 20, 45, tzinfo=CET), datetime(1973, 12, 19, 20, 45, tzinfo=CET), 15)
    table("10 Feb 1974, Draguignan, 17:45-18:15", "draguignan",
          datetime(1974, 2, 10, 17, 45, tzinfo=CET), datetime(1974, 2, 10, 18, 15, tzinfo=CET), 15)
    sun_events("draguignan", datetime(1974, 2, 10))
    for d in range(20, 29):
        table(f"{d} Feb 1974, Trans, 22:00", "trans",
              datetime(1974, 2, d, 22, 0, tzinfo=CET), datetime(1974, 2, d, 22, 0, tzinfo=CET), 15)
    table("2 Mar 1974, Draguignan, 06:00-08:30", "draguignan",
          datetime(1974, 3, 2, 6, 0, tzinfo=CET), datetime(1974, 3, 2, 8, 30, tzinfo=CET), 30)
    sun_events("draguignan", datetime(1974, 3, 2))


if __name__ == "__main__":
    main()
