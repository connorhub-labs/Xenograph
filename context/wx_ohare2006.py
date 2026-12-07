"""Weather context for O'Hare International Airport, afternoon of 7 November 2006 (CST = UTC-6).

Usage: python context/wx_ohare2006.py [download_dir]
Data (public domain, NOAA observations served by the Iowa Environmental Mesonet):
  - ORD ASOS routine and special METARs:
    https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=ORD&data=metar&year1=2006&month1=11&day1=7&year2=2006&month2=11&day2=8&tz=Etc/UTC&format=onlycomma
  - Radiosonde profiles for 00Z 8 Nov 2006 (18:00 CST 7 Nov) at Lincoln IL (KILX) and Davenport IA (KDVN):
    https://mesonet.agron.iastate.edu/json/raob.py?ts=200611080000&station=KILX
Prints the METARs from 19:00Z to 00:00Z (13:00-18:00 CST) and, for each sounding, the levels below 5 km with the
height (m MSL) where the temperature first falls below 0 C.
"""
import csv, io, json, os, sys, urllib.request

UA = {"User-Agent": "xenograph-context-script"}
ASOS = ("https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?station=ORD&data=metar&year1=2006&month1=11&day1=7"
        "&year2=2006&month2=11&day2=8&tz=Etc%2FUTC&format=onlycomma&missing=M&trace=T&direct=no"
        "&report_type=3&report_type=4")
RAOB = "https://mesonet.agron.iastate.edu/json/raob.py?ts=200611080000&station={}"


def get(url, path):
    if not os.path.exists(path):
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
            open(path, "wb").write(r.read())
    return open(path, "rb").read().decode("utf-8")


def main(d):
    os.makedirs(d, exist_ok=True)
    rows = csv.DictReader(io.StringIO(get(ASOS, os.path.join(d, "ord_asos_20061107.csv"))))
    print("== ORD METARs, 7 Nov 2006, 19:00-24:00 UTC (CST = UTC-6)")
    for r in rows:
        if "2006-11-07 19:00" <= r["valid"] <= "2006-11-08 00:00":
            print(r["valid"], r["metar"])
    for st in ("KILX", "KDVN"):
        prof = json.loads(get(RAOB.format(st), os.path.join(d, f"raob_{st}_2006110800.json")))["profiles"][0]
        print(f"== {st} sounding {prof['valid']}")
        freezing = None
        for lev in prof["profile"]:
            z, t, td = lev["hght"], lev["tmpc"], lev["dwpc"]
            if z is None or z > 5000 or t is None:
                continue
            print(f"  {lev['pres']:7.1f} hPa {z:6.0f} m  T={t:5.1f}  Td={td}")
            if freezing is None and t < 0:
                freezing = z
        print(f"  first level below 0 C: {freezing} m MSL")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "wx_downloads")
