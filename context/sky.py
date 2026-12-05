"""Astronomy context checks for the Dexter-Hillsdale 1966 event.

Computes Sun/Moon/planet altitude and azimuth, sunrise/sunset and Moon
illumination for the sites and times used in data/context/astronomy/.

Requirements: python3, skyfield, skyfield-data (pip install skyfield skyfield-data).

Ephemeris path assumption: the JPL DE421 kernel is loaded from the copy bundled
with the `skyfield_data` package (<site-packages>/skyfield_data/data/de421.bsp).
The original run (4-5 Dec 2026) used the absolute path
/usr/local/lib/python3.13/site-packages/skyfield_data/data/de421.bsp in the archive copy;
set XENOGRAPH_DE421 to point at another copy if needed.

Site coordinates for the Mannor farm and Lima Twp. are approximate (+/-2 mi).
Times are EST (UTC-5). Altitudes are geometric (no refraction); rise/set times
include standard refraction (skyfield almanac default).
"""
import os
from datetime import datetime, timedelta, timezone

import skyfield_data
from skyfield import almanac
from skyfield.api import load, wgs84
from skyfield.jpllib import SpiceKernel

DE421 = os.environ.get(
    "XENOGRAPH_DE421",
    os.path.join(os.path.dirname(skyfield_data.__file__), "data", "de421.bsp"),
)

ts = load.timescale(builtin=True)
eph = SpiceKernel(DE421)
earth, sun, moon = eph['earth'], eph['sun'], eph['moon']
bodies = {'Moon': moon, 'Venus': eph['venus'], 'Mars': eph['mars'],
          'Jupiter': eph['jupiter barycenter'], 'Saturn': eph['saturn barycenter'], 'Sun': sun}
EST = timezone(timedelta(hours=-5))
sites = {'Milan': (42.0853, -83.6822),
         'Dexter(Mannor farm, approx)': (42.38, -83.95),
         'Hillsdale College': (41.935, -84.635),
         'Lima Twp (Waters/Lima Center, approx)': (42.26, -83.96)}


def dirn(az):
    return ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW',
            'W', 'WNW', 'NW', 'NNW'][int((az + 11.25) % 360 // 22.5)]


def sky(site, dt):
    lat, lon = sites[site]
    obs = earth + wgs84.latlon(lat, lon)
    t = ts.from_datetime(dt)
    out = []
    for n, b in bodies.items():
        alt, az, _ = obs.at(t).observe(b).apparent().altaz()
        if alt.degrees > -2:
            out.append(f"{n} alt {alt.degrees:5.1f} az {az.degrees:5.1f} ({dirn(az.degrees)})")
    ill = almanac.fraction_illuminated(eph, 'moon', t)
    return out, ill


def sunrise_set(site, day):
    lat, lon = sites[site]
    loc = wgs84.latlon(lat, lon)
    t0 = ts.from_datetime(datetime(day.year, day.month, day.day, 0, 0, tzinfo=EST))
    t1 = ts.from_datetime(datetime(day.year, day.month, day.day, 23, 59, tzinfo=EST))
    f = almanac.sunrise_sunset(eph, loc)
    t, y = almanac.find_discrete(t0, t1, f)
    return [(('rise' if yy else 'set'), tt.astimezone(EST).strftime('%H:%M')) for tt, yy in zip(t, y)]


def moonphase(day):
    t = ts.from_datetime(datetime(day.year, day.month, day.day, 12, tzinfo=EST))
    return almanac.moon_phase(eph, t).degrees


checks = [('Milan', datetime(1966, 3, 16, tzinfo=EST), [3, 4, 5, 6, 'rise-30']),
          ('Milan', datetime(1966, 3, 17, tzinfo=EST), [3, 4, 4.42, 5, 6, 'rise-30', 'rise-10']),
          ('Lima Twp (Waters/Lima Center, approx)', datetime(1966, 3, 14, tzinfo=EST), [3.83, 4.5, 5.5, 6.25]),
          ('Dexter(Mannor farm, approx)', datetime(1966, 3, 20, tzinfo=EST), [20.5, 21.5, 22.5]),
          ('Hillsdale College', datetime(1966, 3, 21, tzinfo=EST), [21, 22.53, 23.5, 24.5])]

if __name__ == '__main__':
    for site, day, hours in checks:
        rs = sunrise_set(site, day)
        print(f"\n== {site} {day.date()}  sun {rs}  moon phase angle at noon {moonphase(day):.0f} deg (0=new,180=full)")
        rise = [x for k, x in rs if k == 'rise']
        for h in hours:
            if isinstance(h, str):
                hh, mm = map(int, rise[0].split(':'))
                dt = datetime(day.year, day.month, day.day, hh, mm, tzinfo=EST) - timedelta(minutes=int(h.split('-')[1]))
            else:
                dt = day + timedelta(hours=h)
            o, ill = sky(site, dt)
            print(f"  {dt.strftime('%m-%d %H:%M')} EST  moon {ill*100:.0f}% lit | " + ' ; '.join(o))
