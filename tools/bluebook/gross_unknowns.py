"""Extract one year's rows from a saved copy of Patrick Gross's list of Blue Book unexplained cases
(https://ufology.patrickgross.org/htm/blulst.htm). Cross-check only: case number, date, place.

usage: python -I tools/bluebook/gross_unknowns.py <saved blulst.htm> <year> <out.tsv>
"""
import html
import re
import sys


def main():
    src, year, out = sys.argv[1], sys.argv[2], sys.argv[3]
    t = open(src, encoding="utf-8", errors="replace").read()
    rows, cur = [], None
    for line in t.splitlines():
        m = re.search(r'<th colspan="3">(\d{4})</th>', line)
        if m:
            cur = m.group(1)
            continue
        m = re.search(r"<tr><th>(\d+)</th><td>(.*?)</td><td>(.*?)</td></tr>", line)
        if m and cur == year:
            place = html.unescape(re.sub(r"<[^>]+>", "", m.group(3))).strip()
            rows.append((m.group(1), html.unescape(m.group(2)).strip(), place))
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write("file_no\tdate_as_written\tplace\n")
        for r in rows:
            f.write("\t".join(r) + "\n")
    print(len(rows), "rows for", year)


if __name__ == "__main__":
    main()
