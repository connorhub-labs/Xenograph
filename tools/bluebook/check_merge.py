"""Summarise a merged.tsv (merge_rows.py output): confirmed file numbers, agreement between the two readings,
agreement with the Gross case numbers, duplicate file numbers.

usage: python -I tools/bluebook/check_merge.py merged.tsv
"""
import collections
import csv
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
rows = [{k: (v or "") for k, v in r.items() if k} for r in csv.DictReader(
    open(sys.argv[1], encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\")]
ok = [r for r in rows if re.fullmatch(r"\d{3,5}", r["file_no"])]
print("rows", len(rows), "case rows", sum(r["section"] == "case" for r in rows))
print("confirmed file_no", len(ok), "(case rows:", sum(r["section"] == "case" for r in ok), ") unconfirmed",
      sum(1 for r in rows if r.get("file_no_unconfirmed")), "not aligned", sum(1 for r in rows if r.get("align")))
g = [r for r in rows if r.get("gross_file_no")]
by_file = [r for r in g if not r.get("gross_match")]
dp = [r for r in g if r.get("gross_match") == "date_place"]
print("gross matched", len(g), "by file number", len(by_file), "by date+place", len(dp))
import difflib  # noqa: E402
MON = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
gross_dates = {}
if len(sys.argv) > 2 and not sys.argv[2].startswith("--"):
    for x in csv.DictReader(open(sys.argv[2], encoding="utf-8"), delimiter="\t"):
        gross_dates[x["file_no"]] = x["date_as_written"]
bad_place = []
for r in by_file:
    s = difflib.SequenceMatcher(None, re.sub(r"[^a-z]", "", r["location"].lower()),
                                re.sub(r"[^a-z]", "", r["gross_place"].lower())).ratio()
    gd = gross_dates.get(r["gross_file_no"], "")
    m = re.match(r"([A-Z][a-z]{2})\w*\s+(\d+)", gd)
    date_ok = bool(m) and MON.get(m.group(1)) == int(r["month"]) and m.group(2) == re.sub(r"\D.*", "", r["day"])
    if s < 0.6 or (gd and not date_ok):
        bad_place.append((r, s, gd))
print("Gross-by-number matches where place or date disagree:", len(bad_place), "of", len(by_file))
for r, s, gd in bad_place[:15]:
    print("   ", r["month"], r["day"], r["location"][:30], "| Gross", r["gross_file_no"], gd, r["gross_place"][:30], round(s, 2))
dis = [r for r in dp if r["file_no"] and r["file_no"] != r["gross_file_no"]]
print("date+place matches whose NARA file number differs from Gross:", len(dis))
for r in dis[:20]:
    print("  ", r["month"], r["day"], r["location"][:32], "| NARA", r["file_no"], "| Gross", r["gross_file_no"], r["gross_place"][:30])
print("evaluation readings agree:", dict(collections.Counter(r.get("eval_agrees") or "n/a" for r in rows)))
print("day readings agree:", dict(collections.Counter(r.get("day_agrees") or "n/a" for r in rows)))
c = collections.Counter(r["file_no"] for r in ok)
print("duplicate file numbers:", [k for k, v in c.items() if v > 1])
if "--evals" in sys.argv:
    import random
    random.seed(1)
    bad = [r for r in rows if r.get("eval_agrees") == "False"]
    for r in random.sample(bad, min(25, len(bad))):
        print("  p", r["page"], r["month"], r["day"], r["location"][:22], "|", r["evaluation"], "|", r["nara_evaluation"])
nums = sorted(int(r["file_no"]) for r in ok)
print("file number range", nums[0], nums[-1])
