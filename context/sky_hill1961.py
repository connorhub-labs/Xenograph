"""Astronomy context for the Hill event (U.S. Route 3, New Hampshire, night of 19-20 Sep 1961).

Computes Moon, Jupiter and Saturn altitude/azimuth, the Moon-Jupiter separation, Moon
illumination and moonset at two points on the route: Groveton (where the 1961-65 Webb
reports place the first sighting) and Indian Head, Lincoln (near the stopping place and
NH historical marker 224).

Requirements: python3, skyfield, skyfield-data (pip install skyfield skyfield-data).
Ephemeris: JPL DE421 bundled with skyfield_data (override with XENOGRAPH_DE421).
Times are EDT (UTC-4). Altitudes are geometric (no refraction) and ignore terrain;
rise/set times include standard refraction over a flat horizon.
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
earth, moon = eph['earth'], eph['moon']
jup, sat = eph['jupiter barycenter'], eph['saturn barycenter']
EDT = timezone(timedelta(hours=-4))
SITES = {'Groveton': (44.598, -71.511), 'Indian Head, Lincoln': (44.0855, -71.6841)}


def dirn(az):
    return ['N', 'NNE', 'NE', 'ENE', 'E', 'ESE', 'SE', 'SSE', 'S', 'SSW', 'SW', 'WSW',
            'W', 'WNW', 'NW', 'NNW'][int((az + 11.25) % 360 // 22.5)]


def main():
    day = datetime(1961, 9, 19, 18, 0, tzinfo=EDT)
    t0, t1 = ts.from_datetime(day), ts.from_datetime(day + timedelta(hours=14))
    for name, (lat, lon) in SITES.items():
        place = wgs84.latlon(lat, lon)
        obs = earth + place
        t, y = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, moon, place))
        print(name, 'moon', [(('rise' if yy else 'set'), tt.astimezone(EDT).strftime('%d %H:%M')) for tt, yy in zip(t, y)])
        t, y = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, jup, place))
        print(name, 'jupiter', [(('rise' if yy else 'set'), tt.astimezone(EDT).strftime('%d %H:%M')) for tt, yy in zip(t, y)])
        t, y = almanac.find_discrete(t0, t1, almanac.risings_and_settings(eph, sat, place))
        print(name, 'saturn', [(('rise' if yy else 'set'), tt.astimezone(EDT).strftime('%d %H:%M')) for tt, yy in zip(t, y)])
        for hh in [22, 23, 24, 25, 26]:
            tt = ts.from_datetime(day.replace(hour=0) + timedelta(hours=hh))
            row = []
            for n, b in (('Moon', moon), ('Jupiter', jup), ('Saturn', sat)):
                alt, az, _ = obs.at(tt).observe(b).apparent().altaz()
                row.append(f"{n} alt {alt.degrees:5.1f} az {az.degrees:5.1f} ({dirn(az.degrees)})")
            m = obs.at(tt).observe(moon).apparent()
            j = obs.at(tt).observe(jup).apparent()
            s = obs.at(tt).observe(sat).apparent()
            ill = almanac.fraction_illuminated(eph, 'moon', tt)
            print(f"  {hh % 24:02d}:00 EDT | " + ' ; '.join(row)
                  + f" | Moon-Jupiter {m.separation_from(j).degrees:.1f} deg, Moon-Saturn {m.separation_from(s).degrees:.1f} deg, Moon {ill*100:.0f}% lit")
    ph = almanac.moon_phase(eph, ts.from_datetime(datetime(1961, 9, 20, 0, 0, tzinfo=EDT))).degrees
    t, y = almanac.find_discrete(ts.utc(1961, 9, 1), ts.utc(1961, 9, 30), almanac.moon_phases(eph))
    print('phase angle at 00:00 EDT', round(ph, 1), [(almanac.MOON_PHASES[yy], tt.utc_strftime('%d %H:%MZ')) for tt, yy in zip(t, y)])


if __name__ == '__main__':
    main()
