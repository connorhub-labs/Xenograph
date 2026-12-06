"""Astronomy context for the Florence 1954 event (Stadio Comunale, 27 Oct 1954).

Computes Sun, Moon and planet altitude/azimuth, Venus's angle from the Sun,
sunrise/sunset and Moon illumination for the stadium during the afternoon.

Requirements: python3, skyfield, skyfield-data (pip install skyfield skyfield-data).
Ephemeris: JPL DE421 bundled with skyfield_data (override with XENOGRAPH_DE421).

Site: Stadio Comunale (today Stadio Artemio Franchi), 43.7808 N, 11.2822 E.
Times are CET (UTC+1); Italy kept no summer time in 1954.
Altitudes are geometric (no refraction); rise/set times include standard refraction.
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
bodies = {'Sun': sun, 'Moon': moon, 'Venus': eph['venus'], 'Mars': eph['mars'],
          'Jupiter': eph['jupiter barycenter'], 'Saturn': eph['saturn barycenter']}
CET = timezone(timedelta(hours=1))
LAT, LON = 43.7808, 11.2822
obs = earth + wgs84.latlon(LAT, LON)


def dirn(az):
    return ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW',
            'W', 'WNW', 'NW', 'NNW'][int((az + 11.25) % 360 // 22.5)]


def main():
    day = datetime(1954, 10, 27, tzinfo=CET)
    t0, t1 = ts.from_datetime(day), ts.from_datetime(day + timedelta(hours=23, minutes=59))
    t, y = almanac.find_discrete(t0, t1, almanac.sunrise_sunset(eph, wgs84.latlon(LAT, LON)))
    print('sun', [(('rise' if yy else 'set'), tt.astimezone(CET).strftime('%H:%M')) for tt, yy in zip(t, y)])
    t, y = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, moon, wgs84.latlon(LAT, LON)))
    print('moon', [(('rise' if yy else 'set'), tt.astimezone(CET).strftime('%H:%M')) for tt, yy in zip(t, y)])
    for hh, mm in [(14, 0), (14, 20), (14, 40), (15, 0), (15, 30), (16, 0)]:
        tt = ts.from_datetime(day.replace(hour=hh, minute=mm))
        row = []
        for n, b in bodies.items():
            alt, az, _ = obs.at(tt).observe(b).apparent().altaz()
            row.append(f"{n} alt {alt.degrees:5.1f} az {az.degrees:5.1f} ({dirn(az.degrees)})")
        sv = obs.at(tt).observe(sun).apparent()
        vv = obs.at(tt).observe(eph['venus']).apparent()
        mv = obs.at(tt).observe(moon).apparent()
        ill = almanac.fraction_illuminated(eph, 'moon', tt)
        print(f"{hh:02d}:{mm:02d} CET | " + ' ; '.join(row)
              + f" | Venus-Sun {sv.separation_from(vv).degrees:.1f} deg | Moon-Sun {sv.separation_from(mv).degrees:.1f} deg, {ill*100:.0f}% lit")
    ph = almanac.moon_phase(eph, ts.from_datetime(day.replace(hour=12))).degrees
    print(f"moon phase angle at noon {ph:.0f} deg (0=new, 180=full)")


if __name__ == '__main__':
    main()
