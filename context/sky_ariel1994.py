"""Context for Ariel School, Ruwa, Zimbabwe, 16 September 1994: the Sun and Moon during morning break, and the Moon on
the evening of 14 September 1994 (the bright object seen across southern Africa).

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are Central Africa Time (UTC+2), the zone Zimbabwe kept in 1994 (no summer time).
Site: the school grounds, 17.8635 S, 31.2911 E (coordinate given on the English Wikipedia article, checked against the
place name Ruwa about 20 km south-east of Harare); elevation about 1,500 m (not surveyed; Harare airport is 1,490 m).
Evening site: Harare city, 17.83 S, 31.05 E.
Altitudes are apparent (standard refraction at the stated elevation is ignored: geometric topocentric values).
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
CAT = timezone(timedelta(hours=2))
SCHOOL = (-17.8635, 31.2911, 1500)
HARARE = (-17.83, 31.05, 1490)


def altaz(obs, body, dt):
    a = obs.at(ts.from_datetime(dt)).observe(eph[body]).apparent().altaz()
    return round(float(a[0].degrees), 1), round(float(a[1].degrees), 1)


def day_events(topo, day):
    t0 = ts.from_datetime(datetime(day.year, day.month, day.day, 0, 0, tzinfo=CAT))
    t1 = ts.from_datetime(datetime(day.year, day.month, day.day, 23, 59, tzinfo=CAT))
    out = []
    times, events = almanac.find_discrete(t0, t1, almanac.sunrise_sunset(eph, topo))
    out += [("sunrise" if e else "sunset", t.astimezone(CAT).strftime("%H:%M")) for t, e in zip(times, events)]
    times, events = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, eph["moon"], topo))
    out += [("moonrise" if e else "moonset", t.astimezone(CAT).strftime("%H:%M")) for t, e in zip(times, events)]
    return out


def main():
    lat, lon, elev = SCHOOL
    topo = wgs84.latlon(lat, lon, elevation_m=elev)
    obs = eph["earth"] + topo
    print("16 Sep 1994 at the school:", day_events(topo, datetime(1994, 9, 16)))
    for hh, mm in ((10, 0), (10, 15), (10, 30)):
        dt = datetime(1994, 9, 16, hh, mm, tzinfo=CAT)
        print(f"{hh:02d}:{mm:02d} CAT sun alt/az", altaz(obs, "sun", dt), "moon alt/az", altaz(obs, "moon", dt))
    t = ts.from_datetime(datetime(1994, 9, 16, 10, 15, tzinfo=CAT))
    print("moon illuminated fraction", round(float(almanac.fraction_illuminated(eph, "moon", t)), 2))

    lat, lon, elev = HARARE
    topo = wgs84.latlon(lat, lon, elevation_m=elev)
    obs = eph["earth"] + topo
    print("14 Sep 1994 at Harare:", day_events(topo, datetime(1994, 9, 14)))
    for hh, mm in ((20, 50), (21, 5)):
        dt = datetime(1994, 9, 14, hh, mm, tzinfo=CAT)
        print(f"{hh:02d}:{mm:02d} CAT sun alt", altaz(obs, "sun", dt)[0], "moon alt/az", altaz(obs, "moon", dt))
    t = ts.from_datetime(datetime(1994, 9, 14, 21, 0, tzinfo=CAT))
    print("moon illuminated fraction 14 Sep 21:00", round(float(almanac.fraction_illuminated(eph, "moon", t)), 2))


if __name__ == "__main__":
    main()
