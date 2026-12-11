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
    # A table row may be split over several lines, so match over the whole text, not line by line.
    pat = r'<th colspan="3">(\d{4})</th>|<tr>\s*<th>(\d+)</th>\s*<td>(.*?)</td>\s*<td>(.*?)</td>'
    for m in re.finditer(pat, t, re.S):
        if m.group(1):
            cur = m.group(1)
        elif cur == year:
            place = " ".join(html.unescape(re.sub(r"<[^>]+>", "", m.group(4))).split())
            rows.append((m.group(2), html.unescape(m.group(3)).strip(), place))
    with open(out, "w", encoding="utf-8", newline="") as f:
        f.write("file_no\tdate_as_written\tplace\n")
        for r in rows:
            f.write("\t".join(r) + "\n")
    print(len(rows), "rows for", year)


if __name__ == "__main__":
    main()
