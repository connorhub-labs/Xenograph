"""Low-precision Sun and Venus positions (Schlyter's orbital elements), standard library only."""
from math import sin, cos, atan2, asin, sqrt, radians as r, degrees as deg

LAT, LON = 47.185, -122.293


def kepler(M, e):
    E = M + e * sin(M) * (1 + e * cos(M))
    for _ in range(8):
        E -= (E - e * sin(E) - M) / (1 - e * cos(E))
    return E


def orbit(N, i, w, a, e, M):
    E = kepler(r(M % 360), e)
    xv, yv = a * (cos(E) - e), a * sqrt(1 - e * e) * sin(E)
    v, d = atan2(yv, xv), sqrt(xv * xv + yv * yv)
    N, i, l = r(N), r(i), v + r(w)
    return (d * (cos(N) * cos(l) - sin(N) * sin(l) * cos(i)),
            d * (sin(N) * cos(l) + cos(N) * sin(l) * cos(i)),
            d * sin(l) * sin(i))


def altaz(x, y, z, d, ut):
    ob = r(23.4393 - 3.563e-7 * d)
    xe, ye, ze = x, y * cos(ob) - z * sin(ob), y * sin(ob) + z * cos(ob)
    ra, dec = atan2(ye, xe), atan2(ze, sqrt(xe * xe + ye * ye))
    ls = (282.9404 + 4.70935e-5 * d) + (356.0470 + 0.9856002585 * d)
    lst = ls + 180 + ut * 15 + LON
    ha = r(lst % 360) - ra
    alt = asin(sin(r(LAT)) * sin(dec) + cos(r(LAT)) * cos(dec) * cos(ha))
    az = atan2(sin(ha), cos(ha) * sin(r(LAT)) - (sin(dec) / cos(dec)) * cos(r(LAT)))
    return deg(alt), (deg(az) + 180) % 360


# 2003-06-09 00:00 UT is 17:00 PDT on 8 June; day number counts from 1999-12-31 00:00 UT
base = 367 * 2003 - 7 * (2003 + (6 + 9) // 12) // 4 + 275 * 6 // 9 + 9 - 730530
for label, hours in (("16:45", -0.25), ("17:00", 0.0), ("17:15", 0.25)):
    d = base + hours / 24
    ut = hours % 24
    sx, sy, sz = orbit(0, 0, 282.9404 + 4.70935e-5 * d, 1.0, 0.016709 - 1.151e-9 * d, 356.0470 + 0.9856002585 * d)
    vx, vy, vz = orbit(76.6799 + 2.46590e-5 * d, 3.3946 + 2.75e-8 * d, 54.8910 + 1.38374e-5 * d, 0.723330,
                       0.006773 - 1.302e-9 * d, 48.0052 + 1.6021302244 * d)
    g = (sx + vx, sy + vy, sz + vz)
    norm = lambda p: sqrt(sum(c * c for c in p))
    elong = deg(atan2(0, 1))
    from math import acos
    elong = deg(acos(sum(a * b for a, b in zip((sx, sy, sz), g)) / norm((sx, sy, sz)) / norm(g)))
    print(label, "sun alt/az %.1f %.1f" % altaz(sx, sy, sz, d, ut), "venus alt/az %.1f %.1f" % altaz(*g, d, ut),
          "elongation %.1f" % elong)
