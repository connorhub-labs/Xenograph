"""Astronomy context for the Valentich event: sunset, twilight, Moon, and Venus, Mars, Mercury and Antares on the
evening of 21 October 1978, seen from Cape Otway, Victoria.

Requirements: python3, skyfield, skyfield-data. Ephemeris: JPL DE421 from skyfield_data (override with XENOGRAPH_DE421).
Times are AEST (UTC+10): the Department of Transport papers give EST, and the Flight Service transcript's GMT times
are ten hours behind. Victoria's daylight time began later that month. Site: Cape Otway lighthouse (-38.857, 143.511),
sea level; a second line gives the same objects from 1,370 m (4,500 ft) about 15 km south of the cape, roughly where
the pilot would have been a few minutes after reporting Cape Otway (his position is not known). Altitudes are
geometric (no refraction). Antares is taken from the Hipparcos position (RA 16h29m24.46s, Dec -26d25m55.2s, J2000).
"""
import os
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield import almanac
from skyfield.api import Star, load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get("XENOGRAPH_DE421", os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"))
ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
AEST = timezone(timedelta(hours=10))
OTWAY = wgs84.latlon(-38.857, 143.511)
OFFSHORE = wgs84.latlon(-38.99, 143.55, elevation_m=1370)
ANTARES = Star(ra_hours=(16, 29, 24.46), dec_degrees=(-26, 25, 55.2))
BODIES = [("Venus", eph["venus"]), ("Mars", eph["mars"]), ("Mercury", eph["mercury"]), ("Antares", ANTARES),
          ("Moon", eph["moon"])]


def main():
    t0 = ts.from_datetime(datetime(1978, 10, 21, 12, 0, tzinfo=AEST))
    t1 = ts.from_datetime(datetime(1978, 10, 22, 2, 0, tzinfo=AEST))
    tt, yy = almanac.find_discrete(t0, t1, almanac.sunrise_sunset(eph, OTWAY))
    print("sun:", [(x.astimezone(AEST).strftime("%H:%M"), int(y)) for x, y in zip(tt, yy)])
    tt, yy = almanac.find_discrete(t0, t1, almanac.dark_twilight_day(eph, OTWAY))
    print("twilight changes (0 dark .. 4 day):", [(x.astimezone(AEST).strftime("%H:%M"), int(y)) for x, y in zip(tt, yy)])
    tt, yy = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, eph["moon"], OTWAY))
    print("moon rise(1)/set(0):", [(x.astimezone(AEST).strftime("%H:%M"), int(y)) for x, y in zip(tt, yy)])
    for name, body in BODIES[:4]:
        tt, yy = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, body, OTWAY))
        print(f"{name} rise(1)/set(0):", [(x.astimezone(AEST).strftime("%H:%M"), int(y)) for x, y in zip(tt, yy)])
    for label, site in (("Cape Otway, sea level", OTWAY), ("15 km south, 4,500 ft", OFFSHORE)):
        obs = eph["earth"] + site
        for h, m in ((19, 0), (19, 6), (19, 12)):
            t = ts.from_datetime(datetime(1978, 10, 21, h, m, tzinfo=AEST))
            sun_alt, sun_az, _ = obs.at(t).observe(eph["sun"]).apparent().altaz()
            parts = [f"Sun alt {sun_alt.degrees:.1f} az {sun_az.degrees:.0f}"]
            for name, body in BODIES:
                alt, az, _ = obs.at(t).observe(body).apparent().altaz()
                parts.append(f"{name} alt {alt.degrees:.1f} az {az.degrees:.0f}")
            print(f"{label} {h:02d}:{m:02d}: " + "; ".join(parts))
    t = ts.from_datetime(datetime(1978, 10, 21, 19, 6, tzinfo=AEST))
    print(f"Moon {almanac.fraction_illuminated(eph, 'moon', t) * 100:.0f}% lit")
    e = eph["earth"].at(t)
    for a, b in (("Venus", "Mars"), ("Venus", "Mercury"), ("Mars", "Mercury")):
        sep = e.observe(eph[a.lower()]).separation_from(e.observe(eph[b.lower()]))
        print(f"separation {a}-{b}: {sep.degrees:.1f} deg")
    for a in ("Venus", "Mars", "Mercury"):
        sep = e.observe(eph[a.lower()]).separation_from(e.observe(ANTARES))
        print(f"separation {a}-Antares: {sep.degrees:.1f} deg")
    print("apparent magnitudes (skyfield):")
    from skyfield.magnitudelib import planetary_magnitude
    for a in ("venus", "mars", "mercury"):
        try:
            print(a, round(float(planetary_magnitude(e.observe(eph[a]))), 1))
        except Exception as ex:   # magnitudes need the barycentre-free planet; report failures honestly
            print(a, "magnitude not computed:", ex)


if __name__ == "__main__":
    main()
