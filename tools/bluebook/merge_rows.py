"""Merge two readings of the Air Force's typed Blue Book case listing for one year.

Inputs (tab-separated, written by the transcription step, see tools/bluebook/README.md):
  rows.tsv       reading of the clean scan (Black Vault "Complete Case Listing"): page section year month day
                 location observer evaluation remark
  nara_rows.tsv  reading of NARA's 1976 T1206 roll 1 copy: page heading section file_no day location evaluation
                 remark (the handwritten Blue Book file numbers)
  gross.tsv      optional cross-check, output of gross_unknowns.py (file_no, date, place of cases left unexplained)

Rows are aligned month by month in listing order (difflib on day + location). Output merged.tsv: every reading-1
row with the matched NARA row (file number, agreement flags) and, for UNIDENTIFIED rows, the Gross match.

usage: python -I tools/bluebook/merge_rows.py rows.tsv nara_rows.tsv gross.tsv merged.tsv report.txt
"""
import csv
import difflib
import re
import sys
from collections import defaultdict

MONTHS = {m: i for i, m in enumerate(
    ["JANUARY", "FEBRUARY", "MARCH", "APRIL", "MAY", "JUNE", "JULY", "AUGUST", "SEPTEMBER", "OCTOBER",
     "NOVEMBER", "DECEMBER"], 1)}
UNID = re.compile(r"UNI\w*DENTIFIED")
MON3 = {k[:3]: v for k, v in MONTHS.items()}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))
    # short rows (trailing empty fields dropped by the writer) are padded with ''
    return [{k: (v or "").strip() for k, v in r.items() if k is not None} for r in rows]


def heading_month(h):
    h = (h or "").upper()
    for name, i in MONTHS.items():
        if name in h:
            return i
    return None


def firstday(d):
    m = re.match(r"\s*(\d{1,2})", d or "")
    return m.group(1) if m else ""


def key(r):
    return firstday(r.get("day")) + "|" + norm(r.get("location"))[:10]


def main():
    rows_p, nara_p, gross_p, out_p, rep_p = sys.argv[1:6]
    a_rows = read(rows_p)
    n_rows = read(nara_p)
    g_rows = read(gross_p) if gross_p != "-" else []
    by_month_a, by_month_n = defaultdict(list), defaultdict(list)
    for i, r in enumerate(a_rows):
        r["_i"] = i
        by_month_a[int(r["month"])].append(r)
    for r in n_rows:
        m = heading_month(r.get("heading"))
        if m:
            by_month_n[m].append(r)
    report = []
    for m in sorted(set(by_month_a) | set(by_month_n)):
        A, N = by_month_a.get(m, []), by_month_n.get(m, [])
        matched = 0
        # global best match within the month: place similarity, same day, same section, nearby position in the list
        cand = []
        for i, a in enumerate(A):
            for j, n in enumerate(N):
                s = difflib.SequenceMatcher(None, norm(a["location"]), norm(n.get("location"))).ratio()
                if s < 0.6:
                    continue
                if firstday(a["day"]) != firstday(n.get("day")):
                    s -= 0.15
                if a.get("section") != n.get("section"):
                    s -= 0.1
                s -= 0.1 * min(1.0, abs(i / max(len(A), 1) - j / max(len(N), 1)) * 10)
                if s >= 0.7:
                    cand.append((s, i, j))
        cand.sort(reverse=True)
        used_a, used_n, pairs = set(), set(), []
        for s, i, j in cand:
            if i in used_a or j in used_n:
                continue
            used_a.add(i)
            used_n.add(j)
            pairs.append((A[i], N[j]))
        for i, a in enumerate(A):
            if i not in used_a:
                a["align"] = "only_in_scan_reading"
        leftover_n = [n for j, n in enumerate(N) if j not in used_n]
        for n in leftover_n:
            report.append(f"month {m}: NARA row not aligned: p{n.get('page')} {n.get('file_no')} {n.get('day')} {n.get('location')}")
        for a, n in pairs:
            a["day_agrees"] = str(firstday(a["day"]) == firstday(n.get("day")))
            a["loc_agrees"] = str(difflib.SequenceMatcher(None, norm(a["location"]), norm(n.get("location"))).ratio() > 0.8)
            a["eval_agrees"] = str(norm(a["evaluation"]) == norm(n.get("evaluation")))
            a["nara_location"] = n.get("location", "")
            a["nara_evaluation"] = n.get("evaluation", "")
            a["nara_page"] = n.get("page", "")
            a["nara_section"] = n.get("section", "")
            # a file number is kept only when the two readings agree on the row (day and place)
            try:
                near = abs(int(firstday(a["day"])) - int(firstday(n.get("day")))) <= 5
            except ValueError:
                near = False
            if a["loc_agrees"] == "True" and (a["day_agrees"] == "True" or near):
                a["file_no"] = n.get("file_no", "")
            else:
                a["file_no_unconfirmed"] = n.get("file_no", "")
            matched += 1
            # the clean scan shows no day (blank or faded cell) but NARA's copy of the same line does
            if not re.match(r"\s*\d{1,2}(?!\d)", a["day"]) and re.match(r"\s*\d{1,2}(?!\d)", n.get("day", "")) \
                    and a["loc_agrees"] == "True":
                a["day"], a["day_from"] = n["day"], "nara"
        report.append(f"month {m}: scan rows {len(A)}, NARA rows {len(N)}, aligned {matched}")
    # Gross unexplained list: matched to scan rows by date and place only (independent of the NARA reading)
    used = set()
    for g in g_rows:
        mm = re.match(r"([A-Za-z]{3})\w*\s+(\d{1,2})", g["date_as_written"])
        if not mm:
            report.append(f"gross row unmatched (no date): {g}")
            continue
        mon, day = MON3.get(mm.group(1).upper()), mm.group(2)
        cands = [a for a in a_rows if int(a["month"]) == mon and firstday(a["day"]) == day and not a.get("gross_file_no")]
        best = max(cands, key=lambda a: difflib.SequenceMatcher(None, norm(a["location"]), norm(g["place"])).ratio()
                   + (0.05 if UNID.search(a["evaluation"].upper()) else 0), default=None)
        if best is not None and difflib.SequenceMatcher(None, norm(best["location"]), norm(g["place"])).ratio() >= 0.7:
            best["gross_file_no"], best["gross_place"] = g["file_no"], g["place"]
            used.add(g["file_no"])
        else:
            report.append(f"gross row unmatched: {g['file_no']} {g['date_as_written']} {g['place']}")
    # Counted file numbers: case rows in listing order between two Gross anchors whose numbers differ by exactly the
    # number of case rows between them get the numbers in between (origin computed).
    case_rows = [a for a in a_rows if a["section"] == "case"]
    anchors = [(i, int(a["gross_file_no"])) for i, a in enumerate(case_rows)
               if re.fullmatch(r"\d+", a.get("gross_file_no") or "") and a["gross_file_no"] != "0000"]
    consistent = 0
    for (i1, n1), (i2, n2) in zip(anchors, anchors[1:]):
        if n2 - n1 == i2 - i1:
            consistent += 1
            for k in range(i1, i2 + 1):
                case_rows[k]["file_no_counted"] = str(n1 + (k - i1))
    for a in case_rows:
        c, n = a.get("file_no_counted", ""), a.get("file_no", "") or a.get("file_no_unconfirmed", "")
        if c and n == c:
            a["file_no_final"], a["file_no_basis"] = c, "counted_and_read"
        elif c:
            a["file_no_final"], a["file_no_basis"] = c, "counted"
        elif a.get("file_no") and re.fullmatch(r"\d{1,5}", a["file_no"]):
            a["file_no_final"], a["file_no_basis"] = a["file_no"], "read_only"
    report.append(f"Gross anchors: {len(anchors)}; consistent anchor pairs: {consistent} of {max(len(anchors) - 1, 0)}; "
                  f"counted numbers: {sum(1 for a in case_rows if a.get('file_no_counted'))}; "
                  f"counted and NARA reading agree: {sum(1 for a in case_rows if a.get('file_no_basis') == 'counted_and_read')}; "
                  f"counted but NARA reading differs: {sum(1 for a in case_rows if a.get('file_no_basis') == 'counted' and (a.get('file_no') or a.get('file_no_unconfirmed')))}; "
                  f"read only: {sum(1 for a in case_rows if a.get('file_no_basis') == 'read_only')}")
    # NARA-only list pages (not in the clean scan): rows with a file number become rows of their own
    nara_only_pages = set(sys.argv[6].split(",")) if len(sys.argv) > 6 else set()
    for n in n_rows:
        if n.get("page") in nara_only_pages and re.fullmatch(r"\d{3,5}", n.get("file_no") or "")                 and not (n.get("location") or "").lower().startswith("weather"):
            m = heading_month(n.get("heading")) or 7
            a_rows.append({"page": "", "section": "case", "year": a_rows[0]["year"] if a_rows else "1952", "month": str(m), "day": n.get("day", ""),
                           "location": n.get("location", ""), "observer": "", "evaluation": "", "remark": "",
                           "_i": len(a_rows), "reading": "nara_only", "nara_page": n["page"], "file_no": n["file_no"],
                           "file_no_final": n["file_no"], "file_no_basis": "read_only"})
    for g in g_rows:
        if g["file_no"] not in used:
            for a in a_rows:
                if a.get("reading") == "nara_only" and a["file_no"] == g["file_no"]:
                    a["gross_file_no"], a["gross_place"] = g["file_no"], g["place"]
                    used.add(g["file_no"])
    report.append(f"NARA-only rows added: {sum(1 for a in a_rows if a.get('reading') == 'nara_only')}")
    unid = [a for a in a_rows if UNID.search(a["evaluation"].upper())]
    report.append(f"UNIDENTIFIED rows in scan reading: {len(unid)}; with a Gross match: "
                  f"{sum(1 for a in unid if a.get('gross_file_no'))}; Gross rows matched: {len(used)} of {len(g_rows)}")
    other = [a for a in a_rows if a.get("gross_file_no") and not UNID.search(a["evaluation"].upper())]
    for a in other:
        report.append(f"Gross lists as unexplained but scan reading says {a['evaluation']!r}: {a.get('file_no')} "
                      f"{a['month']}/{a['day']} {a['location']}")
    cols = list(a_rows[0].keys())
    for extra in ["file_no", "file_no_unconfirmed", "nara_page", "nara_section", "day_agrees", "loc_agrees", "eval_agrees", "nara_location",
                  "nara_evaluation", "align", "gross_file_no", "gross_place", "file_no_counted", "file_no_final", "file_no_basis", "reading", "day_from"]:
        if extra not in cols:
            cols.append(extra)
    cols.remove("_i")
    with open(out_p, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, cols, delimiter="\t", extrasaction="ignore", quoting=csv.QUOTE_NONE, escapechar="\\")
        w.writeheader()
        for a in a_rows:
            w.writerow({c: a.get(c, "") for c in cols})
    with open(rep_p, "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")
    print("\n".join(r for r in report if r.startswith(("month", "UNIDENTIFIED", "Gross anchors", "NARA-only")) and "not aligned" not in r))


if __name__ == "__main__":
    main()
