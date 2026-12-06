"""Weather context for the Florence 1954 event (27 Oct 1954).

Prints hourly observations for the nearest stations with 1954 data in the NOAA Integrated Surface
Database (global-hourly CSV), 12:00-16:00 UTC (13:00-17:00 CET), and checks IGRA v2 for radiosonde
ascents on 27-28 Oct 1954 at the two Italian stations with 1954 data.

Usage: python3 context/wx_florence1954.py [download_dir]
Downloads (public domain, NOAA):
  https://noaa-global-hourly-pds.s3.amazonaws.com/1954/<station>.csv
  https://www.ncei.noaa.gov/data/integrated-global-radiosonde-archive/access/data-por/<id>-data.txt.zip
"""
import csv, io, os, sys, urllib.request, zipfile

ISD = {"16121099999": "Genova", "16239099999": "Roma Ciampino", "16080099999": "Milano Linate", "16190099999": "Ancona"}
IGRA = ["ITM00016080", "ITM00016242"]


def fetch(url, path):
    if not os.path.exists(path):
        urllib.request.urlretrieve(url, path)
    return path


def main(d):
    os.makedirs(d, exist_ok=True)
    for sid, name in ISD.items():
        p = fetch(f"https://noaa-global-hourly-pds.s3.amazonaws.com/1954/{sid}.csv", os.path.join(d, sid + ".csv"))
        print(f"== {name} ({sid})")
        for r in csv.DictReader(open(p)):
            if r["DATE"][:13] in {f"1954-10-27T{h:02d}" for h in range(12, 17)}:
                wdir, _, _, wspd, _ = r["WND"].split(",")
                print(f"  {r['DATE'][11:16]} UTC wind {wdir} deg {int(wspd) / 10:.1f} m/s | ceiling {r['CIG'].split(',')[0]} m | "
                      f"vis {int(r['VIS'].split(',')[0]) / 1000:.0f} km | temp {r['TMP'].split(',')[0]} | cloud {r.get('GA1', '')} | wx {r.get('MW1', '')}")
    for s in IGRA:
        p = fetch(f"https://www.ncei.noaa.gov/data/integrated-global-radiosonde-archive/access/data-por/{s}-data.txt.zip",
                  os.path.join(d, s + ".zip"))
        z = zipfile.ZipFile(p)
        hits = [ln for ln in io.TextIOWrapper(z.open(z.namelist()[0])) if ln.startswith("#") and ln.split()[1:3] == ["1954", "10"]
                and ln.split()[3] in ("27", "28")]
        print(f"== IGRA {s}: {len(hits)} ascents on 27-28 Oct 1954")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "wx_downloads")
