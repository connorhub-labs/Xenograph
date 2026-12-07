"""Weather context for the Westall sighting, Wednesday 6 April 1966 (morning recess, about 10:15-11:00 AEST).

Usage: python3 context/wx_westall1966.py <download_dir>
Data (NOAA, public domain), fetched into <download_dir> if missing:
  ISD raw:  https://www.ncei.noaa.gov/pub/data/noaa/1966/<usaf>-99999-1966.gz  (Laverton 948650, Essendon 948640,
            Melbourne Regional Office 948680)
  IGRA v2:  https://www.ncei.noaa.gov/data/integrated-global-radiosonde-archive/access/data-por/<id>-data.txt.zip
            (Laverton RAAF ASM00094865, Mildura ASM00094693)
Times in the data are UTC; AEST = UTC+10 (Victoria kept no summer time in 1966).

Prints: (1) surface observations 5 Apr 18Z - 6 Apr 06Z; (2) the Laverton and Mildura soundings for 4-6 April;
(3) a simple drift track of the Laverton sounding balloon released near 23Z on 5 April (09:00 AEST 6 April),
assuming a constant ascent rate and that the balloon moves with the wind reported at each level of its own sounding.
"""
import gzip, io, math, os, sys, urllib.request, zipfile

ISD = {"948650": "Laverton RAAF", "948640": "Essendon", "948680": "Melbourne Regional Office"}
IGRA = {"ASM00094865": "Laverton RAAF", "ASM00094693": "Mildura"}
LAVERTON = (-37.8564, 144.7567)
WESTALL = (-37.941, 145.134)  # Westall High School / The Grange area (Wikipedia coordinates, rounded)
MILDURA = (-34.2358, 142.0867)


def get(url, path):
    if not os.path.exists(path):
        urllib.request.urlretrieve(url, path)
    return path


def dist_bearing(a, b):
    R = 6371.0
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    d = 2 * R * math.asin(math.sqrt(math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2))
    y = math.sin(lo2 - lo1) * math.cos(la2)
    x = math.cos(la1) * math.sin(la2) - math.sin(la1) * math.cos(la2) * math.cos(lo2 - lo1)
    return d, (math.degrees(math.atan2(y, x)) + 360) % 360


def isd(d):
    for usaf, name in ISD.items():
        p = get(f"https://www.ncei.noaa.gov/pub/data/noaa/1966/{usaf}-99999-1966.gz", os.path.join(d, f"isd-{usaf}-99999-1966.gz"))
        print(f"== ISD {usaf} {name} (UTC; wind dir deg/speed m/s; vis m; temp/dew C; extra groups)")
        for line in gzip.open(p, "rt", errors="replace"):
            ymd, hm = line[15:23], line[23:27]
            stamp = ymd + hm
            if not ("196604051800" <= stamp <= "196604060600"):
                continue
            wdir, wspd = line[60:63], line[65:69]
            vis, t, dp = line[78:84], line[87:92], line[93:98]
            fmt = lambda v, s=10: "-" if v.strip("+-9") == "" else f"{int(v) / s:g}"
            extra = []
            for tag, n in (("GF1", 23), ("MW1", 3), ("AY1", 5), ("GA1", 13)):
                i = line.find(tag, 105)
                if i > 0:
                    extra.append(line[i:i + 3 + n])
            print(f"{ymd[6:8]} {hm}Z  wind {wdir if wdir != '999' else '-'}/{fmt(wspd)}  vis {vis.lstrip('0') or '0'}"
                  f"  T {fmt(t)}  Td {fmt(dp)}  {' '.join(extra)}")


def igra_soundings(d, sid):
    p = get(f"https://www.ncei.noaa.gov/data/integrated-global-radiosonde-archive/access/data-por/{sid}-data.txt.zip",
            os.path.join(d, f"igra2-{sid}-data.txt.zip"))
    z = zipfile.ZipFile(p)
    out, cur = [], None
    with z.open(z.namelist()[0]) as fh:
        for raw in io.TextIOWrapper(fh, errors="replace"):
            if raw.startswith("#"):
                y, m, dd, hh = raw[13:17], raw[18:20], raw[21:23], raw[24:26]
                key = f"{y}{m}{dd}{hh}"
                cur = None
                if "1966040400" <= key <= "1966040712":
                    cur = {"key": key, "reltime": raw[27:31], "levels": []}
                    out.append(cur)
                continue
            if cur is None:
                continue
            num = lambda a, b: None if raw[a:b].strip() in ("", "-9999", "-8888") else int(raw[a:b])
            cur["levels"].append({"etime": raw[3:8].strip(), "p": num(9, 15), "z": num(16, 21), "t": num(22, 27),
                                  "wdir": num(40, 45), "wspd": num(46, 51)})
    return out


def show(snd, name):
    for s in snd:
        print(f"== IGRA {name} {s['key'][:8]} {s['key'][8:]}Z (release {s['reltime']}Z)")
        for lv in s["levels"]:
            if lv["wdir"] is None and lv["t"] is None:
                continue
            p = f"{lv['p'] / 100:g} hPa" if lv["p"] else "-"
            zz = f"{lv['z']} m" if lv["z"] is not None else "-"
            t = f"{lv['t'] / 10:g} C" if lv["t"] is not None else "-"
            w = f"{lv['wdir']}/{lv['wspd'] / 10:g}" if lv["wdir"] is not None and lv["wspd"] is not None else "-"
            print(f"   {p:>10} {zz:>8} {t:>8}  wind {w}")


def drift(snd, start, ascent_ms=5.0):
    """Integrate horizontal drift through the levels that carry both height and wind (piecewise-constant wind)."""
    lv = [l for l in snd["levels"] if l["z"] is not None and l["wdir"] is not None and l["wspd"] is not None]
    lv.sort(key=lambda l: l["z"])
    x = y = 0.0  # km east, km north
    t = 0.0
    rows = []
    for a, b in zip(lv, lv[1:]):
        dz = b["z"] - a["z"]
        if dz <= 0:
            continue
        dt = dz / ascent_ms
        spd = (a["wspd"] + b["wspd"]) / 20.0  # m/s mean of the two levels
        # mean direction via vectors (wind blows FROM wdir; balloon moves toward wdir+180)
        u = -sum(l["wspd"] / 10 * math.sin(math.radians(l["wdir"])) for l in (a, b)) / 2
        v = -sum(l["wspd"] / 10 * math.cos(math.radians(l["wdir"])) for l in (a, b)) / 2
        x += u * dt / 1000
        y += v * dt / 1000
        t += dt
        lat = start[0] + y / 111.2
        lon = start[1] + x / (111.2 * math.cos(math.radians(start[0])))
        dW, bW = dist_bearing((lat, lon), WESTALL)
        rows.append((b["z"], t / 60, lat, lon, math.hypot(x, y), dW))
    return rows


def main(d):
    os.makedirs(d, exist_ok=True)
    isd(d)
    lav = igra_soundings(d, "ASM00094865")
    mil = igra_soundings(d, "ASM00094693")
    show(lav, "Laverton RAAF")
    show(mil, "Mildura")
    print("== Laverton-Westall", "%.1f km, bearing %.0f" % dist_bearing(LAVERTON, WESTALL))
    print("== Mildura-Westall", "%.1f km, bearing %.0f" % dist_bearing(MILDURA, WESTALL))
    for s in lav:
        if s["key"] in ("1966040523", "1966040600", "1966040522"):
            for rate in (5.0, 4.0, 6.0):
                rows = drift(s, LAVERTON, rate)
                print(f"== drift of the {s['key']}Z Laverton sounding, ascent {rate} m/s "
                      "(top height m, minutes, lat, lon, km from Laverton, km from Westall)")
                for r in rows:
                    print("   %6d %6.1f %8.3f %8.3f %6.1f %6.1f" % r)
                closest = min(rows, key=lambda r: r[5]) if rows else None
                if closest:
                    print("   closest to Westall: %.1f km at %d m after %.0f min" % (closest[5], closest[0], closest[1]))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "wx_downloads")
