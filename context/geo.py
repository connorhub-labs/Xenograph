"""Great-circle distances and initial bearings between sites in the
Dexter-Hillsdale 1966 event (haversine, mean Earth radius 3958.8 mi).

Requirements: python3 (stdlib only). Output feeds data/context/geography/.
Coordinates marked "approx" are approximate (+/-2 mi).
"""
from math import radians, sin, cos, atan2, sqrt, degrees

P = {'Dexter (Mannor farm, approx)': (42.38, -83.95), 'Hillsdale College': (41.935, -84.635),
     'Milan': (42.0853, -83.6822), 'Lima Twp (approx)': (42.26, -83.96),
     'Willow Run Airport': (42.237, -83.530), 'Selfridge AFB (station)': (42.608, -82.818),
     'Fort Custer (approx)': (42.32, -85.25), 'Western Lake Erie (off Monroe, approx)': (41.90, -83.25)}


def d(a, b):
    la1, lo1 = map(radians, a)
    la2, lo2 = map(radians, b)
    R = 3958.8
    h = sin((la2 - la1) / 2) ** 2 + cos(la1) * cos(la2) * sin((lo2 - lo1) / 2) ** 2
    dist = 2 * R * atan2(sqrt(h), sqrt(1 - h))
    brg = (degrees(atan2(sin(lo2 - lo1) * cos(la2),
                         cos(la1) * sin(la2) - sin(la1) * cos(la2) * cos(lo2 - lo1))) + 360) % 360
    return dist, brg


pairs = [('Dexter (Mannor farm, approx)', 'Hillsdale College'), ('Dexter (Mannor farm, approx)', 'Willow Run Airport'),
         ('Dexter (Mannor farm, approx)', 'Selfridge AFB (station)'), ('Hillsdale College', 'Selfridge AFB (station)'),
         ('Milan', 'Selfridge AFB (station)'), ('Milan', 'Willow Run Airport'), ('Milan', 'Fort Custer (approx)'),
         ('Lima Twp (approx)', 'Selfridge AFB (station)'), ('Selfridge AFB (station)', 'Western Lake Erie (off Monroe, approx)'),
         ('Lima Twp (approx)', 'Western Lake Erie (off Monroe, approx)')]

if __name__ == '__main__':
    for a, b in pairs:
        x, y = d(P[a], P[b])
        print(f"{a} -> {b}: {x:.0f} mi, bearing {y:.0f} deg")
