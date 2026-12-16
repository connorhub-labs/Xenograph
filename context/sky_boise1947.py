"""Context for the United Air Lines crew sighting near Emmett, Idaho, 4 July 1947: the Sun (and an approximate Moon
phase) for the departure times the sources give.

Pure Python (no dependencies). Sun position: NOAA solar-position formulas (Meeus-style low-precision series, about 0.01 deg).
The sources give 9:04 p.m. (Idaho Statesman, McDonald) or 8:04 p.m. (Ruppelt); none says whether the clock was Mountain
standard time (UTC-7) or daylight time (UTC-6). Both readings are shown. Observer point: Emmett, Idaho. Altitudes are
geometric (no refraction, no height-of-aircraft dip). Moon: mean synodic phase from the new moon of 2000-01-06 18:14 UTC,
accurate to a few hours, enough for 'a thin crescent' versus 'near full'.
"""
import math
from datetime import datetime, timedelta, timezone

LAT, LON = 43.85, -116.50


def jd(dt):
    return dt.timestamp() / 86400.0 + 2440587.5


def sun_altaz(dt_utc):
    d = jd(dt_utc) - 2451545.0
    L = (280.460 + 0.9856474 * d) % 360
    g = math.radians((357.528 + 0.9856003 * d) % 360)
    lam = math.radians(L + 1.915 * math.sin(g) + 0.020 * math.sin(2 * g))
    eps = math.radians(23.439 - 0.0000004 * d)
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam))
    dec = math.asin(math.sin(eps) * math.sin(lam))
    gmst = (280.46061837 + 360.98564736629 * d) % 360
    h = math.radians((gmst + LON - math.degrees(ra)) % 360)
    lat = math.radians(LAT)
    alt = math.asin(math.sin(lat) * math.sin(dec) + math.cos(lat) * math.cos(dec) * math.cos(h))
    az = math.atan2(-math.sin(h) * math.cos(dec), math.cos(lat) * math.sin(dec) - math.sin(lat) * math.cos(dec) * math.cos(h))
    return math.degrees(alt), math.degrees(az) % 360


def main():
    mst = timezone(timedelta(hours=-7))
    t = datetime(1947, 7, 4, 18, 0, tzinfo=mst)
    prev = sun_altaz(t.astimezone(timezone.utc))[0]
    while t < datetime(1947, 7, 4, 23, 0, tzinfo=mst):
        t2 = t + timedelta(minutes=1)
        a = sun_altaz(t2.astimezone(timezone.utc))[0]
        if prev > -0.833 >= a:
            print("sunset (upper limb, refraction 0.833 deg)", t2.strftime("%H:%M MST"), "=", (t2 + timedelta(hours=1)).strftime("%H:%M if clocks were one hour ahead"))
        if prev > -6 >= a:
            print("civil twilight ends", t2.strftime("%H:%M MST"))
        prev = a
        t = t2
    for h, m in ((19, 4), (20, 4), (20, 12), (21, 4)):
        dt = datetime(1947, 7, 4, h, m, tzinfo=mst)
        alt, az = sun_altaz(dt.astimezone(timezone.utc))
        print(f"{h}:{m:02d} MST (UTC-7): sun alt {alt:.1f} az {az:.0f}")
    new = datetime(2000, 1, 6, 18, 14, tzinfo=timezone.utc)
    syn = 29.530588853
    age = ((jd(datetime(1947, 7, 4, 21, 0, tzinfo=timezone.utc)) - jd(new)) % syn)
    frac = (1 - math.cos(2 * math.pi * age / syn)) / 2
    print(f"moon age about {age:.1f} days, illuminated about {frac:.2f}")


if __name__ == "__main__":
    main()
