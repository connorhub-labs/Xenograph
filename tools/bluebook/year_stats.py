"""Counts for one year's light records (for the collection write-up and result notes).

usage: python -I tools/bluebook/year_stats.py <merged.tsv>
"""
import collections
import csv
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
rows = [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(
    open(sys.argv[1], encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\")]


def bucket(ev):
    e = ev.upper()
    if not e:
        return "no evaluation in the listing"
    if "|" in e or re.search(r"\b1\.", e):
        return "two or more evaluations"
    if re.search(r"UNI\w*DENTIFIED|UNKNOWN", e):
        return "UNIDENTIFIED"
    if "INSUFFICIENT" in e:
        return "INSUFFICIENT DATA"
    if e.startswith("ASTRO") or "ASTRONOMICAL" in e:
        return "Astro (meteor, star, planet...)"
    if "BALLOON" in e:
        return "BALLOON"
    if "AIRCRAFT" in e:
        return "AIRCRAFT"
    if e.startswith("OTHER"):
        return "Other (...)"
    return "other wording"


for section in ("case", "not_case"):
    sub = [r for r in rows if r["section"] == section]
    print(f"== {section}: {len(sub)} rows")
    for k, v in collections.Counter(bucket(r["evaluation"]) for r in sub).most_common():
        print(f"  {k}: {v}")
case = [r for r in rows if r["section"] == "case"]
print("case rows by month:", dict(sorted(collections.Counter(int(r["month"]) for r in case).items())))
print("case rows marked CASE/CARDS MISSING:", sum(1 for r in case if re.search(r"MISSING", r.get("remark", ""), re.I)))
print("file number basis:", dict(collections.Counter(r.get("file_no_basis") or "none" for r in case)))
print("NARA-only rows:", sum(1 for r in rows if r.get("reading") == "nara_only"))
