"""Context for Ariel School, Ruwa, 16 September 1994 (and the evening of 14 September): synoptic observations at Harare
airport (WMO 67775, FVHA), about 20 km west-south-west of the school.

Requirements: python3 (standard library only). Data: NOAA NCEI Global Hourly (ISD) and Global Summary of the Day,
fetched from the NCEI access service. Times in the data are UTC; Central Africa Time is UTC+2.
ISD fields: TMP/DEW in tenths of deg C; WND = direction, quality, type, speed (tenths of m/s); VIS in m; GA1 = cloud
cover (oktas), base height (m); MW1 05 = haze.
"""
import csv
import io
import urllib.request

HOURLY = ("https://www.ncei.noaa.gov/access/services/data/v1?dataset=global-hourly&stations=67775099999"
          "&startDate={s}&endDate={e}&format=csv&dataTypes=TMP,DEW,WND,VIS,CIG,GA1,MW1")
GSOD = "https://www.ncei.noaa.gov/data/global-summary-of-the-day/access/1994/67775099999.csv"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "xenograph-context/1.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8")


def show_hourly(s, e):
    for row in csv.DictReader(io.StringIO(get(HOURLY.format(s=s, e=e)))):
        tmp = row["TMP"].split(",")[0]
        dew = row["DEW"].split(",")[0]
        wnd = row["WND"].split(",")
        ga1 = (row.get("GA1") or "").split(",")
        print(row["DATE"], "UTC",
              "T", None if tmp.startswith("+9999") else int(tmp) / 10,
              "Td", None if dew.startswith("+9999") else int(dew) / 10,
              "wind", wnd[0], "deg", int(wnd[3]) / 10, "m/s",
              "vis_m", int(row["VIS"].split(",")[0]),
              "cloud_oktas", ga1[0] if ga1 else None, "base_m", ga1[2] if len(ga1) > 2 else None,
              "MW1", row.get("MW1"))


def main():
    show_hourly("1994-09-16T00:00:00", "1994-09-16T23:59:59")
    show_hourly("1994-09-14T12:00:00", "1994-09-14T23:59:59")
    for row in csv.DictReader(io.StringIO(get(GSOD))):
        if row["DATE"] in ("1994-09-14", "1994-09-15", "1994-09-16", "1994-09-17"):
            f2c = lambda f: round((float(f) - 32) * 5 / 9, 1)
            print(row["DATE"], "max_c", f2c(row["MAX"]), "min_c", f2c(row["MIN"]), "mean_c", f2c(row["TEMP"]),
                  "prcp_in", row["PRCP"], "visib_mi", row["VISIB"], "wdsp_kt", row["WDSP"])


if __name__ == "__main__":
    main()
