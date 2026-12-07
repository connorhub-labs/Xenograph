"""Context for the bright object seen over southern Africa on the evening of 14 September 1994: the ground track of the
SL-16 (Zenit-2) rocket body 1994-053B (NORAD 23219) from the Cosmos 2290 launch of 26 August 1994.

Requirements: python3, skyfield (with sgp4). No ephemeris file needed.
Inputs: the two-line element set for 23219 with epoch 94257.75288299 (14 Sep 1994, 18:04 UTC), as printed by Gideon Reid
(2023) from space-track.org; catalogue facts (launch 1994-08-26, decay 1994-09-14, last perigee/apogee 113/120 km) from the
CelesTrak SATCAT. SGP4 is not accurate for an object in its last hour before re-entry: the track is indicative only, and
along-track timing can be off by minutes.
Prints the sub-satellite point every minute 18:30-19:15 UTC (20:30-21:15 CAT) and the closest approach to Harare.
"""
import math

from skyfield.api import EarthSatellite, load, wgs84

L1 = "1 23219U 94053B   94257.75288299  .37353504 +79040-5 +12375-3 0   9991"
L2 = "2 23219 064.8275 117.7743 0005857 359.2076 000.9109 16.58759904003138"
HARARE = (-17.83, 31.05)


def gc_km(lat1, lon1, lat2, lon2):
    p1, p2, dl = math.radians(lat1), math.radians(lat2), math.radians(lon2 - lon1)
    c = math.sin(p1) * math.sin(p2) + math.cos(p1) * math.cos(p2) * math.cos(dl)
    return 6371.0 * math.acos(max(-1.0, min(1.0, c)))


def main():
    ts = load.timescale(builtin=True)
    sat = EarthSatellite(L1, L2, "SL-16 R/B 23219", ts)
    print("epoch", sat.epoch.utc_strftime("%Y-%m-%d %H:%M:%S"), "UTC")
    best = None
    for minute in range(18 * 60 + 30, 19 * 60 + 16):
        t = ts.utc(1994, 9, 14, minute // 60, minute % 60)
        sp = wgs84.subpoint_of(sat.at(t))
        h = wgs84.height_of(sat.at(t)).km
        lat, lon = sp.latitude.degrees, sp.longitude.degrees
        d = gc_km(lat, lon, *HARARE)
        print(t.utc_strftime("%H:%M"), "UTC", round(lat, 2), round(lon, 2), "h_km", round(h, 1), "dist_harare_km", round(d))
        if best is None or d < best[1]:
            best = (t.utc_strftime("%H:%M"), d, lat, lon, h)
    print("closest to Harare:", best[0], "UTC", round(best[1]), "km", round(best[2], 2), round(best[3], 2),
          "h_km", round(best[4], 1))


if __name__ == "__main__":
    main()
