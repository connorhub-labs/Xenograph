"""Variant of generate.py for rows read from the page images (not the OCR text).

Make light records from transcribed rows of Brazil SIAN dossiers (fundo BR DFANBSB ARX).

Usage: python tools/brazil/generate.py <folder holding rows_*.tsv and _pages.tsv>

Rows are tab separated, one per sighting (code, code-2, ...), with the columns listed in COLUMNS.
Writes one document per dossier, one report per sighting row, one analysis per quoted official
assessment, and adds their IDs to the collection record.
"""
import csv
import datetime
import glob
import io
import os
import re
import sys
import unicodedata

import yaml

COLUMNS = ("code pages doc_type outlet_or_author_role obs_date obs_time place state observer_type seen duration "
           "radar photo official_assessment assessor quality notes").split()
COLLECTION = "data/collections/brazil-arquivo-nacional-ovni.yaml"
HOLDER = "Arquivo Nacional (Brasília), fundo BR DFANBSB ARX"
READER = "claude-haiku-5-5"
TODAY = datetime.date.today().isoformat()
KINDS = {"questionnaire": "statement", "letter": "letter", "official_letter": "letter", "press_cutting": "newspaper_article",
         "newspaper cutting": "newspaper_article", "magazine": "magazine_article", "newsletter": "newsletter",
         "report": "investigation_report", "flyer": "other"}
# Rows that get no report: retellings of events recorded elsewhere, one-paragraph foreign news digests,
# second copies of a form, and entries with nothing legible. The document record still covers them.
SKIP = set("""0399 0398-14 0400-2 0400-3 0400-4 0400-5 0400-6 0447-9 0447-11 0447-12 0447-13 0447-14 0447-15
0447-17 0447-18 0447-19 0447-20 0451-2 0462 0462-2 0462-3 0462-4 0462-5 0463 0465 0468 0472-2 0472-4 0474-4""".split())
# Assessments that belong to a report other than the one on their own row.
ABOUT = {"0457": ["brazil:0457-2"], "0465": ["brazil-1991-04-11-brasilia-near-papuda-prison-ci-arx-0312"]}
NO_ANALYSIS = set("0373 0398-14 0400-3 0400-4 0447-9 0468".split())


def slug(text, size=30):
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:size].strip("-")


def clean(text):
    """Drop sentences about what was left out, and addresses mentioned only to say they were not used."""
    out = []
    for part in re.split(r"(?<=[.;])\s+", (text or "").strip()):
        if re.search(r"\b(omitted|not recorded|not transcribed|not used as (the )?place)\b", part, re.I):
            part = re.sub(r"\s*\((?:[^()]*\b(?:omitted|not recorded|not transcribed)\b[^()]*)\)", "", part)
            if re.search(r"\b(omitted|not recorded|not transcribed|not used as (the )?place)\b", part, re.I):
                continue
        out.append(part)
    return " ".join(out).strip()


class Dumper(yaml.SafeDumper):
    pass


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        yaml.dump(data, f, Dumper=Dumper, allow_unicode=True, sort_keys=False, width=118)


def obs_date(raw):
    m = re.match(r"(19|20)\d\d(-\d\d(-\d\d)?)?", raw.strip())
    if not m:
        return None, None
    value = m.group(0)
    return value, {10: "day", 7: "month", 4: "year"}[len(value)]


def observer(raw):
    low = raw.lower()
    if low.startswith("mixed"):
        return ["civilian", "military"]
    for kind in ("pilot", "military", "police", "civilian"):
        if low.startswith(kind):
            return ["law_enforcement" if kind == "police" else kind]
    return ["not_stated"]


def blank(value):
    return not value or value.lower().startswith(("none", "not_stated", "not stated", "not applicable"))


def main(folder):
    rows = {}
    for path in sorted(glob.glob(os.path.join(folder, "rows_*.tsv"))):
        with io.open(path, encoding="utf-8-sig") as f:
            lines = f.read().split("\n")
        for line in lines[1:]:
            if not line.strip():
                continue
            cells = line.split("\t")
            if len(cells) != len(COLUMNS):
                sys.exit("%s: %d fields: %s" % (path, len(cells), line[:80]))
            row = dict(zip(COLUMNS, (c.strip() for c in cells)))
            base, n = row["code"], 1
            while row["code"] in rows:
                n += 1
                row["code"] = "%s-%d" % (base[:4], n)
            rows[row["code"]] = row
    pages = {}
    with io.open(os.path.join(folder, "_pages.tsv")) as f:
        for r in csv.DictReader(f, delimiter="\t"):
            pages[r["code"].zfill(4)] = int(r["pages"])

    dossiers = {}
    for code, row in rows.items():
        dossiers.setdefault(code[:4], []).append(row)
    missing = sorted(set(pages) - set(dossiers))
    if missing:
        sys.exit("dossiers with no row: " + " ".join(missing))

    docs, reports, analyses, report_ids = [], [], [], {}
    for num, group in sorted(dossiers.items()):
        n = int(num)
        doc_id = "doc-arx-" + num
        url = ("https://imagem.sian.an.gov.br/acervo/derivadas/BR_DFANBSB_ARX/0/0/%s/"
               "BR_DFANBSB_ARX_0_0_%s_d0001de0001.pdf" % (num, num))
        first = group[0]
        role = re.sub(r"\s*\([^()]*\)", "", first["outlet_or_author_role"]).split(";")[0].strip()
        types = sorted({r["doc_type"].replace("_", " ") for r in group})
        years = sorted({obs_date(r["obs_date"])[0][:4] for r in group if obs_date(r["obs_date"])[0]})
        year = years[-1] if years else None
        if num == "0468":
            role = "dossier copy of a magazine feature on May 1986, with a city council letter"
        doc = {"id": doc_id, "record_type": "document", "title": "ARX.0.0.%d: %s" % (n, role[:110]),
               "title_status": "descriptive", "kind": KINDS.get(first["doc_type"], "other")}
        if year:
            doc["date"] = year
        summary = "Dossier ARX.0.0.%d of the Air Force UFO fundo (%d page%s). Contents: %s." % (
            n, pages[num], "" if pages[num] == 1 else "s", ", ".join(types))
        for r in group:
            if r["seen"] == "none" and "reason:" in r["notes"]:
                summary += " " + clean(r["notes"].split("reason:", 1)[1].strip()).rstrip(".") + "."
        doc.update({"url": url, "holder": HOLDER, "summary": summary, "availability": {
            "status": "verified", "checked_by": "xenograph (claude)", "checked_on": TODAY, "access": "open",
            "depth": "read_in_full", "locations": [{"holder": "Arquivo Nacional (SIAN file server)", "url": url,
                                                    "identifier": "BR DFANBSB ARX.0.0.%d" % n, "form": "PDF scan",
                                                    "retrieved": TODAY}],
            "notes": "Read on the page images; handwriting is partly hard to make out."},
            "record_meta": {"created": TODAY, "created_by": "xenograph (claude), brazil dossier reading"}})
        write("data/documents/%s/%s.yaml" % (year or "undated", doc_id), doc)
        docs.append(doc_id)

        for r in group:
            code = r["code"]
            if r["seen"] in ("none", "") or code in SKIP:
                continue
            value, precision = obs_date(r["obs_date"])
            suffix = "arx-" + code
            place = r["place"] if not blank(r["place"]) else ""
            rid = "brazil-%s-%s-%s" % (value or "undated", slug(re.sub(r"\([^()]*\)", "", place)) or "place-not-stated", suffix)
            report_ids["brazil:" + code] = (rid, value)
            pg = "PDF p. " + r["pages"]
            cite = {"origin": "extracted", "ref": doc_id, "pages": pg, "verification": "verified"}
            paren = r"\s*\([^()]*\)"
            written = " ".join(x for x in (r["obs_date"], re.sub(paren, "", r["obs_time"])) if x not in ("not_stated", "not applicable"))
            start = {"as_written": written or "no date or time given"}
            if value:
                start.update({"value": value, "precision": precision, "status": "known"})
            else:
                start["status"] = "unknown"
            start.update({"origin": "extracted", "extractor": "%s@%s" % (READER, TODAY), "ref": doc_id, "pages": pg,
                          "verification": "verified"})
            if "inferred" in r["obs_date"]:
                start["note"] = "Date inferred by the reader; see the as_written text."
            state = "" if blank(r["state"]) or r["state"].startswith("foreign") else r["state"]
            abroad = r["state"] if r["state"].startswith("foreign") else ""
            where = ", ".join(x for x in (re.sub(paren, "", clean(place)).strip(), state, abroad) if x)
            location = {"as_written": where or "not stated", "status": "known" if where else "not_stated"}
            if where:
                location["precision"] = "city" if place else "region"
            location.update({"origin": "extracted", "ref": doc_id,
                             "note": "Read from the dossier by %s@%s (%s)." % (READER, TODAY, pg)})
            second_hand = r["doc_type"] in ("press_cutting", "magazine", "newsletter", "newspaper cutting")
            kind_text = "Dossier entry: %s, %s." % (r["doc_type"].replace("_", " "),
                                                    clean(r["outlet_or_author_role"]).rstrip("."))
            if second_hand:
                kind_text += " This is a second-hand account in print, not a statement taken from the observer."
            texts = [kind_text]
            if not blank(r["duration"]):
                texts.append("Duration as written: %s." % r["duration"].rstrip("."))
            if r["photo"].lower().startswith("yes"):
                texts.append("A photograph, film or video is mentioned in the dossier entry; none was examined here.")
            if clean(r["notes"]):
                texts.append(clean(r["notes"]))
            rep = {"id": rid, "record_type": "report", "source": "brazil",
                   "source_ref": {"document": doc_id, "pages": pg,
                                  "note": "Light record: one line read from the dossier scan, from the page images."},
                   "category": "not_stated", "observed": {"start": start}, "location": location,
                   "witnesses": {"count": {"status": "not_stated"}, "kind": observer(r["observer_type"])},
                   "summary": r["seen"].rstrip("."),
                   "privacy": {"names_removed": True,
                               "note": "Names and addresses in the dossier are left out."},
                   "record_meta": {"created": TODAY, "created_by": "xenograph (claude), brazil dossier reading",
                                   "extractor": "%s@%s" % (READER, TODAY),
                                   "derived_from": "tools/brazil/generate_images.py from a transcription of the dossier scans"},
                   "details": [dict(text=t, **cite) for t in texts]}
            if r["radar"].lower().startswith("yes"):
                rep["sensors"] = [{"kind": "radar", "status": "known", "detail": "Radar is mentioned in the dossier entry.",
                                   "refs": [{"ref": doc_id, "pages": pg}]}]
            if r["photo"].lower().startswith("yes"):
                rep.setdefault("sensors", []).append({"kind": "photo", "status": "known",
                    "detail": "Photographs, film or video are reported; they are not necessarily in the dossier.",
                    "refs": [{"ref": doc_id, "pages": pg}]})
            write("data/reports/brazil/%s/%s.yaml" % (value[:4] if value else "undated", rid), rep)
            reports.append(rid)

    for code, row in sorted(rows.items()):
        quote = row["official_assessment"]
        if blank(quote) or code in NO_ANALYSIS:
            continue
        targets = ABOUT.get(code, ["brazil:" + code])
        about = []
        for t in targets:
            if t.startswith("brazil:"):
                if t in report_ids:
                    about.append(report_ids[t][0])
            else:
                about.append(t)
        if not about:
            print("assessment without a report:", code, quote[:60])
            continue
        num = code[:4]
        doc_id = "doc-arx-" + num
        value = obs_date(row["obs_date"])[0] or (report_ids.get(targets[0], (None, None))[1])
        aid = "ana-" + (about[0] if about[0].endswith(code) else "brazil-arx-%s-assessment" % code)
        year = value[:4] if value else "undated"
        who = clean(row["assessor"]) if not blank(row["assessor"]) else "Official named in the dossier (rank only or not stated)"
        pg = "PDF p. " + row["pages"]
        ana = {"id": aid, "record_type": "analysis", "kind": "identification_hypothesis",
               "title": "Assessment quoted in ARX.0.0.%d" % int(num), "about": about,
               "author": {"type": "organization", "name": who}, "date": {"status": "not_stated"},
               "method": "A statement or opinion as it appears in the dossier. Its reasoning, where given, is on the cited page.",
               "evidence_docs": [doc_id],
               "points": [{"claim": "As quoted in the dossier, with an English gloss: %s" % quote,
                           "evidence": [{"ref": doc_id, "pages": pg, "verification": "verified"}],
                           "bearing": "neutral", "verification": "verified"}],
               "limitations": "Read from the page images; the speaker's basis is not always stated.",
               "verification": "verified",
               "record_meta": {"created": TODAY, "created_by": "xenograph (claude), brazil dossier reading",
                               "extractor": "%s@%s" % (READER, TODAY),
                               "derived_from": "tools/brazil/generate_images.py from a transcription of the dossier scans"}}
        write("data/analyses/%s/%s.yaml" % (year, aid), ana)
        analyses.append(aid)

    with io.open(COLLECTION, encoding="utf-8") as f:
        text = f.read()
    for key, nxt, ids in (("documents", "reports", docs), ("reports", "events", reports), ("analyses", "people", analyses)):
        head = text.index("\nmembers:\n")
        at = text.index("\n  %s:\n" % nxt, head) + 1
        new = [i for i in ids if "\n    - %s\n" % i not in text]
        text = text[:at] + "".join("    - %s\n" % i for i in new) + text[at:]
    with io.open(COLLECTION, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("documents %d, reports %d, analyses %d" % (len(docs), len(reports), len(analyses)))


if __name__ == "__main__":
    main(sys.argv[1])
