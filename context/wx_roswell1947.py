"""Weather context for the Roswell 1947 event: thunder days at Roswell and Albuquerque, 10 Jun - 10 Jul 1947.

Usage: python3 context/wx_roswell1947.py [download_dir]
Data: NOAA ISD global-hourly (public domain), https://noaa-global-hourly-pds.s3.amazonaws.com/1947/<station>.csv
Times in the data are UTC; MST = UTC-7.
"""
import csv, os, sys, urllib.request

STATIONS = {"72268023009": "Roswell AAF", "72365023050": "Albuquerque"}
THUNDER = {"17", "29", "91", "92", "93", "94", "95", "96", "97", "98", "99"}


def main(d):
    os.makedirs(d, exist_ok=True)
    for sid, name in STATIONS.items():
        p = os.path.join(d, f"{sid}-1947.csv")
        if not os.path.exists(p):
            urllib.request.urlretrieve(f"https://noaa-global-hourly-pds.s3.amazonaws.com/1947/{sid}.csv", p)
        hits = {}
        for r in csv.DictReader(open(p)):
            day = r["DATE"][:10]
            if not ("1947-06-10" <= day <= "1947-07-10"):
                continue
            codes = [r.get(k, "").split(",")[0] for k in ("MW1", "MW2", "MW3", "AW1", "AW2")]
            if any(c in THUNDER for c in codes):
                hits.setdefault(day, []).append(r["DATE"][11:16] + "Z")
        print(f"== {name}: thunder reported on", ", ".join(f"{k} ({' '.join(v)})" for k, v in sorted(hits.items())))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "wx_downloads")
