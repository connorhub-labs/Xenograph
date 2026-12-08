"""Sun position for O'Hare International Airport (Park Ridge, Ill.), evening of 29 June 1952.

The 1952 Air Force records give times in CDST (Central Daylight Saving Time, UTC-5).
Pure Python, no dependencies: the NOAA general solar position algorithm (Meeus-based, about 0.1 deg here),
with the NOAA approximation for atmospheric refraction. Skyfield was not usable on the machine that ran this.
Site: about 41.98 N, 87.90 W, set by hand for the airfield (the file says only 'on the flight line').
"""
import math
from datetime import datetime, timedelta

LAT, LON = 41.98, -87.90
UTC_OFFSET = -5  # CDST


def sun_altaz(t_utc):
    y, m = t_utc.year, t_utc.month
    d = t_utc.day + (t_utc.hour + t_utc.minute / 60) / 24
    if m <= 2:
        y, m = y - 1, m + 12
    a = y // 100
    b = 2 - a + a // 4
    jd = int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + b - 1524.5
    T = (jd - 2451545.0) / 36525
    L0 = (280.46646 + T * (36000.76983 + 0.0003032 * T)) % 360
    M = math.radians(357.52911 + T * (35999.05029 - 0.0001537 * T))
    e = 0.016708634 - T * (0.000042037 + 0.0000001267 * T)
    C = (math.sin(M) * (1.914602 - T * (0.004817 + 0.000014 * T)) + math.sin(2 * M) * (0.019993 - 0.000101 * T)
         + math.sin(3 * M) * 0.000289)
    omega = math.radians(125.04 - 1934.136 * T)
    lam = math.radians(L0 + C - 0.00569 - 0.00478 * math.sin(omega))
    eps0 = 23 + (26 + (21.448 - T * (46.815 + T * (0.00059 - T * 0.001813))) / 60) / 60
    eps = math.radians(eps0 + 0.00256 * math.cos(omega))
    decl = math.asin(math.sin(eps) * math.sin(lam))
    yv = math.tan(eps / 2) ** 2
    L0r = math.radians(L0)
    eqt = 4 * math.degrees(yv * math.sin(2 * L0r) - 2 * e * math.sin(M) + 4 * e * yv * math.sin(M) * math.cos(2 * L0r)
                           - 0.5 * yv * yv * math.sin(4 * L0r) - 1.25 * e * e * math.sin(2 * M))
    tst = t_utc.hour * 60 + t_utc.minute + eqt + 4 * LON
    ha = math.radians(tst / 4 - 180)
    lat = math.radians(LAT)
    el = 90 - math.degrees(math.acos(math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(ha)))
    az = (math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(lat) - math.tan(decl) * math.cos(lat))) + 180) % 360
    if el > -0.575:
        te = math.tan(math.radians(el))
        r = (58.1 / te - 0.07 / te ** 3 + 0.000086 / te ** 5) if el > 5 else \
            1735 + el * (-518.2 + el * (103.4 + el * (-12.79 + el * 0.711)))
        el += r / 3600
    return el, az


def main():
    print("time_CDT,sun_alt_refracted,sun_az")
    for h, m in [(17, 45), (18, 0), (18, 15), (18, 30)]:
        t = datetime(1952, 6, 29, h, m) - timedelta(hours=UTC_OFFSET)
        el, az = sun_altaz(t)
        print(f"{h:02d}:{m:02d},{el:.1f},{az:.0f}")
    # sunset: upper limb at the horizon with standard refraction = centre at -0.833 deg geometric (~ -0.27 refracted here)
    t = datetime(1952, 6, 29, 19, 0) - timedelta(hours=UTC_OFFSET)
    while sun_altaz(t)[0] > 0.0:
        t += timedelta(minutes=1)
    print("sun reaches refracted altitude 0 (about sunset) at", (t + timedelta(hours=UTC_OFFSET)).strftime("%H:%M"), "CDT")


if __name__ == "__main__":
    main()
