# low-precision ephemeris (P. Schlyter's method), site: Eastlake, Ohio
from math import sin, cos, asin, acos, atan2, sqrt, hypot, radians as r, degrees as dg, pi


def kep(M, e):
    E = r(M) + e * sin(r(M)) * (1 + e * cos(r(M)))
    for _ in range(10):
        E -= (E - e * sin(E) - r(M)) / (1 - e * cos(E))
    return E


def helio(N, i, w, a, e, M):
    E = kep(M, e)
    xv = a * (cos(E) - e)
    yv = a * sqrt(1 - e * e) * sin(E)
    v = atan2(yv, xv)
    R = hypot(xv, yv)
    N = r(N)
    i = r(i)
    lon = v + r(w)
    return (R * (cos(N) * cos(lon) - sin(N) * sin(lon) * cos(i)),
            R * (sin(N) * cos(lon) + cos(N) * sin(lon) * cos(i)),
            R * sin(lon) * sin(i))


def run(day, ut, lat=41.66, lon=-81.45):
    y, m = 1988, 3
    d = 367 * y - 7 * (y + (m + 9) // 12) // 4 + 275 * m // 9 + day - 730530 + ut / 24
    ecl = r(23.4393 - 3.563e-7 * d)
    ws = 282.9404 + 4.70935e-5 * d
    es = 0.016709 - 1.151e-9 * d
    Ms = (356.047 + 0.9856002585 * d) % 360
    E = kep(Ms, es)
    xv = cos(E) - es
    yv = sqrt(1 - es * es) * sin(E)
    ls = (dg(atan2(yv, xv)) + ws) % 360
    rs = hypot(xv, yv)
    xs, ys = rs * cos(r(ls)), rs * sin(r(ls))
    lst = (Ms + ws + 180 + ut * 15 + lon) % 360

    def altaz(x, yy, z):
        ye = yy * cos(ecl) - z * sin(ecl)
        ze = yy * sin(ecl) + z * cos(ecl)
        ra = atan2(ye, x)
        dec = atan2(ze, hypot(x, ye))
        H = r(lst) - ra
        la = r(lat)
        alt = asin(sin(la) * sin(dec) + cos(la) * cos(dec) * cos(H))
        az = atan2(sin(H), cos(H) * sin(la) - sin(dec) / cos(dec) * cos(la)) + pi
        return dg(alt), dg(az) % 360, ra, dec

    out = {'Sun': altaz(xs, ys, 0)}
    els = {
        'Venus': (76.6799 + 2.46590e-5 * d, 3.3946 + 2.75e-8 * d, 54.8910 + 1.38374e-5 * d, 0.723330,
                  0.006773 - 1.302e-9 * d, 48.0052 + 1.6021302244 * d),
        'Jupiter': (100.4542 + 2.76854e-5 * d, 1.3030 - 1.557e-7 * d, 273.8777 + 1.64505e-5 * d, 5.20256,
                    0.048498 + 4.469e-9 * d, 19.8950 + 0.0830853001 * d),
    }
    for n, (N, i, w, a, e, M) in els.items():
        x, yy, z = helio(N, i, w, a, e, M % 360)
        out[n] = altaz(x + xs, yy + ys, z)
    N = 125.1228 - 0.0529538083 * d
    w = 318.0634 + 0.1643573223 * d
    M = (115.3654 + 13.0649929509 * d) % 360
    x, yy, z = helio(N, 5.1454, w, 60.2666, 0.0549, M)
    mlon = dg(atan2(yy, x))
    mlat = dg(atan2(z, hypot(x, yy)))
    rm = sqrt(x * x + yy * yy + z * z)
    Lm = N + w + M
    D = Lm - (Ms + ws)
    F = Lm - N

    def s(a):
        return sin(r(a))

    mlon += (-1.274 * s(M - 2 * D) + 0.658 * s(2 * D) - 0.186 * s(Ms) - 0.059 * s(2 * M - 2 * D)
             - 0.057 * s(M - 2 * D + Ms) + 0.053 * s(M + 2 * D) + 0.046 * s(2 * D - Ms) + 0.041 * s(M - Ms)
             - 0.035 * s(D) - 0.031 * s(M + Ms))
    mlat += (-0.173 * s(F - 2 * D) - 0.055 * s(M - F - 2 * D) - 0.046 * s(M + F - 2 * D) + 0.033 * s(F + 2 * D))
    cl = cos(r(mlat))
    mm = altaz(rm * cos(r(mlon)) * cl, rm * sin(r(mlon)) * cl, rm * sin(r(mlat)))
    alt = mm[0] - dg(asin(1 / rm)) * cos(r(mm[0]))
    out['Moon'] = (alt,) + mm[1:]
    print(f"Mar {day} UT {ut:.2f} (EST {(ut - 5) % 24:.2f}) moon elongation {(mlon - ls) % 360:.0f}")
    for n, o in out.items():
        print(f"  {n:8s} alt {o[0]:6.1f} az {o[1]:6.1f}")
    a, b = out['Venus'], out['Jupiter']
    sep = acos(sin(a[3]) * sin(b[3]) + cos(a[3]) * cos(b[3]) * cos(a[2] - b[2]))
    print('  Venus-Jupiter sep', round(dg(sep), 1))


for ut in (23.5, 25.0, 27.0, 27.5):
    run(4, ut)
run(5, 23.5)
