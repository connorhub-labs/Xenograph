"""Astronomy context for evt-carter-georgia-1969: the evening sky over Leary, Georgia.

Dates checked: Monday 6 January 1969 (the date Sheaffer took from Lions Clubs records) and the first and third
Mondays of October 1969 (the form says "Oct 1969"; Sheaffer 1998, via Justus 2020, says the Leary club met on 1st and
3rd Mondays). Times are EST (UTC-5); Georgia kept no daylight time in January, and was on EST again after
26 October 1969 (EDT before that: both are printed for October).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Altitudes are geometric (no refraction); rise/set times use the skyfield almanac default refraction.
Site: Leary town centre, 31.485 N 84.513 W (hand-set; the Lions Club meeting place is not identified).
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
EST = timezone(timedelta(hours=-5))
EDT = timezone(timedelta(hours=-4))
LAT, LON = 31.485, -84.513
topo = wgs84.latlon(LAT, LON)
obs = eph["earth"] + topo
BODIES = {"Moon": eph["moon"], "Venus": eph["venus"], "Mars": eph["mars"], "Jupiter": eph["jupiter barycenter"],
          "Saturn": eph["saturn barycenter"]}


def dirn(az):
    return ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW",
            "W", "WNW", "NW", "NNW"][int((az + 11.25) % 360 // 22.5)]


def at(dt):
    t = ts.from_datetime(dt)
    rows = []
    for name, body in BODIES.items():
        alt, az, _ = obs.at(t).observe(body).apparent().altaz()
        extra = ""
        if name == "Venus":
            extra = f" mag {float(planetary_magnitude(eph['earth'].at(t).observe(body))):.1f}"
        rows.append(f"{name} alt {alt.degrees:5.1f} az {az.degrees:5.1f} ({dirn(az.degrees)}){extra}")
    ill = almanac.fraction_illuminated(eph, "moon", t)
    return rows, ill


def day_events(day, tz):
    t0 = ts.from_datetime(datetime(day.year, day.month, day.day, 12, 0, tzinfo=tz))
    t1 = t0 + 1
    out = {}
    tt, yy = almanac.find_discrete(t0, t1, almanac.sunrise_sunset(eph, topo))
    out["sunset"] = [x.astimezone(tz).strftime("%H:%M") for x, y in zip(tt, yy) if not y][:1]
    tt, yy = almanac.find_discrete(t0, t1, almanac.dark_twilight_day(eph, topo))
    out["twilight (0 dark..4 day)"] = [(x.astimezone(tz).strftime("%H:%M"), int(y)) for x, y in zip(tt, yy)][:4]
    tt, _ = almanac.find_risings(obs, eph["moon"], t0, t1)
    out["moonrise"] = [x.astimezone(tz).strftime("%d %H:%M") for x in tt]
    tt, _ = almanac.find_settings(obs, eph["moon"], t0, t1)
    out["moonset"] = [x.astimezone(tz).strftime("%d %H:%M") for x in tt]
    tt, _ = almanac.find_settings(obs, eph["venus"], t0, t1)
    out["venus set"] = [x.astimezone(tz).strftime("%d %H:%M") for x in tt]
    return out


def main():
    checks = [(datetime(1969, 1, 6, tzinfo=EST), EST, [(18, 44), (19, 0), (19, 15), (19, 30)]),
              (datetime(1969, 10, 6, tzinfo=EDT), EDT, [(19, 15), (20, 15)]),
              (datetime(1969, 10, 20, tzinfo=EDT), EDT, [(19, 15), (20, 15)])]
    for day, tz, times in checks:
        print(f"== {day.date()} ({'EST' if tz is EST else 'EDT'})", day_events(day, tz))
        for hh, mm in times:
            rows, ill = at(datetime(day.year, day.month, day.day, hh, mm, tzinfo=tz))
            print(f"  {hh:02d}:{mm:02d} moon {ill * 100:.0f}% lit | " + " ; ".join(rows))


if __name__ == "__main__":
    main()
