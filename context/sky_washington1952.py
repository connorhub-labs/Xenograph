"""Sun position for Washington, D.C., evening of 12 September 1952 (no third-party packages).

Uses the NOAA low-precision solar position equations (accurate to a few hundredths of a degree for this purpose).
Site: 38.90 N, 77.04 W (central Washington). Altitudes are geometric (no refraction). Times are printed as EST (UTC-5)
and EDT (UTC-4). The Moon is not computed here; see ctx-astro-1952-09-12-flatwoods for the same evening.
"""
import math
from datetime import datetime, timedelta, timezone

LAT, LON = 38.90, -77.04


def sun_alt(dt_utc):
    jd = dt_utc.timestamp() / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0
    l0 = (280.46646 + t * (36000.76983 + t * 0.0003032)) % 360
    m = 357.52911 + t * (35999.05029 - 0.0001537 * t)
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    mr = math.radians(m)
    c = (math.sin(mr) * (1.914602 - t * (0.004817 + 0.000014 * t)) + math.sin(2 * mr) * (0.019993 - 0.000101 * t)
         + math.sin(3 * mr) * 0.000289)
    true_long = l0 + c
    omega = 125.04 - 1934.136 * t
    lam = true_long - 0.00569 - 0.00478 * math.sin(math.radians(omega))
    eps0 = 23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60
    eps = eps0 + 0.00256 * math.cos(math.radians(omega))
    decl = math.asin(math.sin(math.radians(eps)) * math.sin(math.radians(lam)))
    y = math.tan(math.radians(eps / 2)) ** 2
    l0r = math.radians(l0)
    eqt = 4 * math.degrees(y * math.sin(2 * l0r) - 2 * e * math.sin(mr) + 4 * e * y * math.sin(mr) * math.cos(2 * l0r)
                           - 0.5 * y * y * math.sin(4 * l0r) - 1.25 * e * e * math.sin(2 * mr))
    minutes = dt_utc.hour * 60 + dt_utc.minute + dt_utc.second / 60
    tst = (minutes + eqt + 4 * LON) % 1440
    ha = math.radians(tst / 4 - 180)
    lat = math.radians(LAT)
    cosz = math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(ha)
    return 90 - math.degrees(math.acos(cosz))


def find(target, start, end):
    """Time (UTC) when the Sun altitude crosses target between start and end (descending)."""
    lo, hi = start, end
    for _ in range(40):
        mid = lo + (hi - lo) / 2
        if sun_alt(mid) > target:
            lo = mid
        else:
            hi = mid
    return lo


def rows():
    out = []
    for tz, label in ((timezone(timedelta(hours=-4)), "EDT"), (timezone(timedelta(hours=-5)), "EST")):
        for h, m in ((19, 0), (19, 30), (20, 0), (20, 10), (20, 30)):
            dt = datetime(1952, 9, 12, h, m, tzinfo=tz)
            out.append((f"{h:02d}:{m:02d} {label}", round(sun_alt(dt.astimezone(timezone.utc)), 1)))
    return out


def main():
    s = datetime(1952, 9, 12, 21, 0, tzinfo=timezone.utc)
    e = datetime(1952, 9, 13, 4, 0, tzinfo=timezone.utc)
    edt = timezone(timedelta(hours=-4))
    for name, alt in (("sunset (geometric)", 0), ("civil twilight ends", -6), ("nautical twilight ends", -12)):
        print(name, find(alt, s, e).astimezone(edt).strftime("%H:%M EDT"))
    for lab, a in rows():
        print(lab, a)


if __name__ == "__main__":
    main()
