"""Moon position for Tenafly, New Jersey, evening of 5 May 1952 (10:45 p.m. EDT = 02:45 UTC on 6 May).

Pure Python, no dependencies: Meeus' low-precision lunar series (Astronomical Algorithms ch. 47, main terms only,
about 0.3 deg), converted to altitude/azimuth. Site about 40.92 N, 73.96 W (set by hand on Tenafly). Geometric altitude.
"""
import math
from datetime import datetime, timedelta

LAT, LON = 40.92, -73.96
UTC_OFFSET = -4  # EDT


def jd(t):
    y, m = t.year, t.month
    d = t.day + (t.hour + t.minute / 60) / 24
    if m <= 2:
        y, m = y - 1, m + 12
    a = y // 100
    return int(365.25 * (y + 4716)) + int(30.6001 * (m + 1)) + d + 2 - a + a // 4 - 1524.5


def sun_lon(T):
    L0 = 280.46646 + 36000.76983 * T
    M = math.radians(357.52911 + 35999.05029 * T)
    return (L0 + 1.914602 * math.sin(M) + 0.019993 * math.sin(2 * M)) % 360


def moon(t_utc):
    T = (jd(t_utc) - 2451545.0) / 36525
    Lp = 218.3164477 + 481267.88123421 * T
    D = math.radians(297.8501921 + 445267.1114034 * T)
    M = math.radians(357.5291092 + 35999.0502909 * T)
    Mp = math.radians(134.9633964 + 477198.8675055 * T)
    F = math.radians(93.2720950 + 483202.0175233 * T)
    lon = Lp + (6.288774 * math.sin(Mp) + 1.274027 * math.sin(2 * D - Mp) + 0.658314 * math.sin(2 * D)
                + 0.213618 * math.sin(2 * Mp) - 0.185116 * math.sin(M) - 0.114332 * math.sin(2 * F)
                + 0.058793 * math.sin(2 * D - 2 * Mp) + 0.057066 * math.sin(2 * D - M - Mp)
                + 0.053322 * math.sin(2 * D + Mp) + 0.045758 * math.sin(2 * D - M))
    lat = (5.128122 * math.sin(F) + 0.280602 * math.sin(Mp + F) + 0.277693 * math.sin(Mp - F)
           + 0.173237 * math.sin(2 * D - F))
    eps = math.radians(23.4393 - 0.0130042 * T)
    l, b = math.radians(lon), math.radians(lat)
    ra = math.atan2(math.sin(l) * math.cos(eps) - math.tan(b) * math.sin(eps), math.cos(l))
    dec = math.asin(math.sin(b) * math.cos(eps) + math.cos(b) * math.sin(eps) * math.sin(l))
    gmst = (280.46061837 + 360.98564736629 * (jd(t_utc) - 2451545.0)) % 360
    ha = math.radians(gmst + LON) - ra
    la = math.radians(LAT)
    alt = math.degrees(math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha)))
    az = (math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(la) - math.tan(dec) * math.cos(la))) + 180) % 360
    elong = (lon - sun_lon(T)) % 360
    illum = (1 - math.cos(math.radians(elong))) / 2
    return alt, az, elong, illum


def main():
    print("time_EDT,moon_alt,moon_az,elongation,illuminated")
    for h, mi in [(21, 15), (22, 0), (22, 45), (23, 0), (23, 30)]:
        t = datetime(1952, 5, 5, h, mi) - timedelta(hours=UTC_OFFSET)
        a, z, e, i = moon(t)
        print(f"{h:02d}:{mi:02d},{a:.1f},{z:.0f},{e:.0f},{i:.2f}")
    t = datetime(1952, 5, 5, 22, 45) - timedelta(hours=UTC_OFFSET)
    while moon(t)[0] > 0:
        t += timedelta(minutes=5)
    print("moon sets (geometric) about", (t + timedelta(hours=UTC_OFFSET)).strftime("%H:%M"), "EDT")


if __name__ == "__main__":
    main()
