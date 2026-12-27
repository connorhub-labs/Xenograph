import math
from datetime import datetime, timedelta, timezone
d2r = math.pi / 180


def jd(dt):
    return dt.timestamp() / 86400 + 2440587.5


def moon(J):
    T = (J - 2451545.0) / 36525
    Lp = 218.3164477 + 481267.88123421 * T
    D = 297.8501921 + 445267.1114034 * T
    M = 357.5291092 + 35999.0502909 * T
    Mp = 134.9633964 + 477198.8675055 * T
    F = 93.2720950 + 483202.0175233 * T
    r = lambda x: x * d2r
    lon = (Lp + 6.289 * math.sin(r(Mp)) + 1.274 * math.sin(r(2 * D - Mp)) + 0.658 * math.sin(r(2 * D))
           + 0.214 * math.sin(r(2 * Mp)) - 0.186 * math.sin(r(M)) - 0.114 * math.sin(r(2 * F))
           + 0.059 * math.sin(r(2 * D - 2 * Mp)) + 0.057 * math.sin(r(2 * D - M - Mp)) + 0.053 * math.sin(r(2 * D + Mp))
           + 0.046 * math.sin(r(2 * D - M)) - 0.041 * math.sin(r(M - Mp)) - 0.035 * math.sin(r(D)) - 0.030 * math.sin(r(M + Mp)))
    lat = (5.128 * math.sin(r(F)) + 0.281 * math.sin(r(Mp + F)) + 0.278 * math.sin(r(Mp - F))
           + 0.173 * math.sin(r(2 * D - F)) + 0.055 * math.sin(r(2 * D - Mp + F)) + 0.046 * math.sin(r(2 * D - Mp - F))
           + 0.033 * math.sin(r(2 * D + F)))
    eps = r(23.439291 - 0.0130042 * T)
    l, b = r(lon), r(lat)
    ra = math.atan2(math.sin(l) * math.cos(eps) - math.tan(b) * math.sin(eps), math.cos(l))
    dec = math.asin(math.sin(b) * math.cos(eps) + math.cos(b) * math.sin(eps) * math.sin(l))
    Ls = 280.46646 + 36000.76983 * T + 1.9146 * math.sin(r(M))
    return ra, dec, (lon - Ls) % 360


def alt(J, lat, lon):
    ra, dec, el = moon(J)
    gst = (280.46061837 + 360.98564736629 * (J - 2451545.0)) % 360
    H = (gst + lon) * d2r - ra
    phi = lat * d2r
    a = math.asin(math.sin(phi) * math.sin(dec) + math.cos(phi) * math.cos(dec) * math.cos(H))
    a -= 0.9507 * d2r * math.cos(a)
    return a / d2r, el


for name, lat, lon in [('Umvuma', -19.28, 30.5), ('Fort Victoria', -20.07, 30.83), ('Beitbridge', -22.22, 30.0)]:
    print(name)
    base = datetime(1974, 5, 30, 16, 0, tzinfo=timezone.utc)
    prev = None
    for m in range(0, 16 * 60):
        t = base + timedelta(minutes=m)
        a, el = alt(jd(t), lat, lon)
        if prev is not None and prev > -0.833 >= a:
            print(' moonset', (t + timedelta(hours=2)).strftime('%H:%M'), 'local; elong', round(el, 1))
        prev = a
    for h, mi in [(2, 30), (4, 30), (7, 0)]:
        t = (datetime(1974, 5, 31, h, mi) - timedelta(hours=2)).replace(tzinfo=timezone.utc)
        print(' ', h, mi, round(alt(jd(t), lat, lon)[0], 1))
    a, el = alt(jd(datetime(1974, 5, 31, 0, 0, tzinfo=timezone.utc)), lat, lon)
    print(' illum pct', round((1 - math.cos(el * d2r)) / 2 * 100))
