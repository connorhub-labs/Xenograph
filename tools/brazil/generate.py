"""Light report records from Brazilian SIAN dossier readings.

usage: python -I tools/brazil/generate.py <rows_dir> <repo_root> <pages.tsv> --extractor <model>@<date>

<rows_dir> holds rows_*.tsv files (17 tab-separated columns, see README.md); <pages.tsv> has code, pages.
Writes one document per dossier (unless one exists), one report per distinct sighting, one analysis per
quoted assessment, and adds them to the collection record. Never overwrites an existing file.
"""
import csv, glob, os, re, sys, collections
import yaml

COL = "col-brazil-arquivo-nacional-ovni"
UF = set("AC AL AP AM BA CE DF ES GO MA MT MS MG PA PB PR PE PI RJ RN RS RO RR SC SP SE TO".split())
URL = ("https://imagem.sian.an.gov.br/acervo/derivadas/BR_DFANBSB_ARX/0/0/%s/"
       "BR_DFANBSB_ARX_0_0_%s_d0001de0001.pdf")
DOCKIND = {"press_cutting": "newspaper_article", "official_report": "investigation_report",
           "letter": "letter", "questionnaire": "statement", "other": "other"}
WKIND = {"civilian": "civilian", "pilot": "pilot", "military": "military", "police": "law_enforcement"}
EXISTING_DOC = {"0060": "doc-anoticia-1969-policiais-pavuna-discos", "0059": "doc-fab-1969-sioani-boletim-arx-0059",
                "0710": "doc-fab-statistics-arx-0710"}
FOREIGN = re.compile(r"USA|Uruguay|Mexico|Uganda|\bPeru\b|Australia|Italy|foreign|Montana|\bVIC\b|\bNSW\b|Montevideo", re.I)
IDENT =re.compile(r"balloon|balão|helicopter|forj|asteroid|avião|airplane|aircraft|hypothesis|boat|planet", re.I)


def slug(s, n=40):
    s = s.lower()
    for a, b in (("ã", "a"), ("á", "a"), ("â", "a"), ("é", "e"), ("ê", "e"), ("í", "i"), ("ó", "o"), ("ô", "o"),
                 ("õ", "o"), ("ú", "u"), ("ç", "c")):
        s = s.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")[:n].strip("-") or "x"


def iso(s):
    m = re.match(r"\s*(\d{4})(?:-(\d{2}))?(?:-(\d{2}))?", s)
    if not m or not (1900 <= int(m.group(1)) <= 2030):
        return None, None
    y, mo, d = m.groups()
    if mo and not 1 <= int(mo) <= 12:
        return y, "year"
    if d and not 1 <= int(d) <= 31:
        return "%s-%s" % (y, mo), "month"
    if d:
        return "%s-%s-%s" % (y, mo, d), "day"
    if mo:
        return "%s-%s" % (y, mo), "month"
    return y, "year"


def main():
    rows_dir, root, pages_tsv = sys.argv[1:4]
    extractor = sys.argv[sys.argv.index("--extractor") + 1]
    today = extractor.split("@")[1]
    # --images: the scans have no text layer, so every row was transcribed from the page images
    images = "--images" in sys.argv
    doc_note = ("Read from the page images (the scan's text layer is missing or does not carry the handwriting). "
                "Dates, places and states were checked a second time on the image; handwriting can still be "
                "misread." if images else
                "Read from the OCR text layer; garbled or unclear passages were checked on the page image.")
    ref_note = ("Light record: one line transcribed from the image of the form." if images else
                "Light record: one line read from the dossier scan. The dossier was read through its "
                "OCR text, with unclear pages checked on the image.")
    limits = ("Transcribed from the page image; the speaker's basis is not always stated." if images else
              "Read from OCR text, with unclear pages checked on the image; "
              "the speaker's basis is not always stated.")
    rows = []
    for f in sorted(glob.glob(os.path.join(rows_dir, "rows_*.tsv"))):
        rows += list(csv.DictReader(open(f, encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE))
    npages = {r["code"]: int(r["pages"]) for r in csv.DictReader(open(pages_tsv), delimiter="\t")}
    meta = {"created": today, "created_by": "xenograph (claude), brazil dossier reading", "extractor": extractor,
            "derived_from": "tools/brazil/generate.py from a transcription of the dossier scans"}
    out = collections.defaultdict(list)
    skipped = []

    def write(rel, obj):
        p = os.path.join(root, rel)
        if os.path.exists(p):
            return False
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            yaml.safe_dump(obj, f, allow_unicode=True, sort_keys=False, width=120)
        return True

    docs = {}
    for r in rows:
        base = r["code"][:4]
        docs.setdefault(base, []).append(r)
    # documents
    for base, rs in sorted(docs.items()):
        if base in EXISTING_DOC:
            continue
        r0 = rs[0]
        d, _ = iso(r0["obs_date"])
        y = d[:4] if d else "undated"
        did = "doc-arx-%s" % base
        n = npages.get(base)
        url = URL % (base, base)
        n_int = int(base)
        kinds = {r["doc_type"] for r in rs}
        title = "ARX.0.0.%d: %s" % (n_int, r0["outlet_or_author_role"][:110].rstrip(" ,;("))
        doc = {
            "id": did, "record_type": "document", "title": title, "title_status": "descriptive",
            "kind": DOCKIND.get(r0["doc_type"], "other"),
            "date": y,
            "url": url, "holder": "Arquivo Nacional (Brasília), fundo BR DFANBSB ARX",
            "summary": "Dossier ARX.0.0.%d of the Air Force UFO fundo (%s pages). Contents: %s." % (
                n_int, n if n else "page count not recorded", ", ".join(sorted(kinds)).replace("_", " ")),
            "availability": {
                "status": "verified_ocr", "checked_by": "xenograph (claude)", "checked_on": today, "access": "open",
                "depth": "read_in_full",
                "locations": [{"holder": "Arquivo Nacional (SIAN file server)", "url": url,
                               "identifier": "BR DFANBSB ARX.0.0.%d" % n_int, "form": "PDF scan", "retrieved": today}],
                "notes": doc_note},
            "record_meta": {"created": today, "created_by": "xenograph (claude), brazil dossier reading"},
        }
        if y == "undated":
            del doc["date"]
        if write("data/documents/%s/%s.yaml" % (y, did), doc):
            out["documents"].append(did)

    nrep = nana = 0
    for r in rows:
        base = r["code"][:4]
        did = EXISTING_DOC.get(base, "doc-arx-%s" % base)
        if "not_a_sighting" in r["notes"] or r["place"].lower().startswith("not applicable"):
            skipped.append((r["code"], "not a sighting"))
            continue
        if r["notes"].startswith("duplicate_of:"):
            skipped.append((r["code"], r["notes"].split(";")[0]))
            continue
        st = r["state"].strip()
        if FOREIGN.search(r["place"] + " " + st) or r["place"].lower().startswith("multiple"):
            skipped.append((r["code"], "outside Brazil or several places: %s %s" % (r["place"], st)))
            continue
        tok = re.findall(r"\b[A-Z]{2}\b", st)
        st = "RJ" if tok and tok[0] == "GB" else (tok[0] if tok and tok[0] in UF else "")
        val, prec = iso(r["obs_date"])
        start = {"as_written": (r["obs_date"] + ((" " + r["obs_time"]) if r["obs_time"] else "")).strip()[:200]}
        if val:
            start.update({"value": val, "precision": prec, "status": "known", "origin": "extracted"})
        else:
            start.update({"status": "unknown", "origin": "extracted"})
        start.update({"extractor": extractor, "ref": did, "pages": "PDF p. " + r["pages"], "verification": "verified_ocr"})
        if "inferred" in r["obs_date"].lower() or "printing" in r["notes"].lower() or "printed" in r["obs_date"].lower():
            start["note"] = "Date inferred or taken from the printing date; see the as_written text."
        rid_date = val or "undated"
        place = r["place"].strip().replace("not_stated", "not stated")
        rid = "brazil-%s-%s-arx-%s" % (rid_date, slug(place, 30), r["code"].lower())
        y = rid_date[:4] if val else "undated"
        kind = WKIND.get(r["observer_type"].strip())
        rep = {
            "id": rid, "record_type": "report", "source": "brazil",
            "source_ref": {"document": did, "pages": "PDF p. " + r["pages"],
                           "note": ref_note},
            "category": "not_stated",
            "observed": {"start": start},
            "location": {"as_written": ("%s, %s" % (place, st)) if st else place,
                         "status": "unknown" if place.lower().startswith(("not stated", "not_stated", "unknown", "illegible")) else "known",
                         "precision": "city",
                         "origin": "extracted", "ref": did,
                         "note": "Read from the dossier by %s (PDF p. %s)." % (extractor, r["pages"])},
            "witnesses": {"count": {"status": "not_stated"}, "kind": [kind or "not_stated"]},
            "summary": r["seen"].strip(),
            "privacy": {"names_removed": True,
                        "note": "Witnesses, officials and reporters are named in the dossier; the names are left out."},
            "record_meta": dict(meta),
        }
        if r["observer_type"].strip() == "multiple":
            rep["witnesses"]["count"] = {"status": "known", "value": 2, "precision": "lower_bound", "origin": "extracted",
                                         "extractor": extractor, "ref": did, "verification": "verified_ocr",
                                         "note": "The dossier describes several observers; the number is not given."}
        sens = []
        if r["radar"].strip() == "yes":
            sens.append({"kind": "radar", "status": "known", "detail": "Radar is mentioned in the dossier entry.",
                         "refs": [{"ref": did, "pages": "PDF p. " + r["pages"], "verification": "verified_ocr"}]})
        if r["photo"].strip() == "yes":
            sens.append({"kind": "photo", "status": "known",
                         "detail": "Photographs are reported; they are not necessarily in the dossier.",
                         "refs": [{"ref": did, "pages": "PDF p. " + r["pages"], "verification": "verified_ocr"}]})
        if sens:
            rep["sensors"] = sens
        details = [{"text": "Dossier entry: %s, %s." % (r["doc_type"].replace("_", " "), r["outlet_or_author_role"][:300]),
                    "origin": "extracted", "ref": did, "pages": "PDF p. " + r["pages"], "verification": "verified_ocr"}]
        if r["duration"].strip() and r["duration"].strip().lower() not in ("not_stated", "unknown"):
            details.append({"text": "Duration as written: %s." % r["duration"].strip()[:200], "origin": "extracted",
                            "ref": did, "pages": "PDF p. " + r["pages"], "verification": "verified_ocr"})
        if r["notes"].strip():
            details.append({"text": r["notes"].strip()[:400], "origin": "extracted", "ref": did,
                            "pages": "PDF p. " + r["pages"], "verification": "verified_ocr"})
        rep["details"] = details
        if write("data/reports/brazil/%s/%s.yaml" % (y, rid), rep):
            out["reports"].append(rid)
            nrep += 1
        oa = r["official_assessment"].strip()
        if oa and oa.lower() != "none":
            q = re.search(r"[\"“]([^\"”]{3,200})[\"”]", oa)
            who = r["assessor"].strip() or "not stated"
            aid = "ana-" + rid
            ana = {
                "id": aid, "record_type": "analysis",
                "kind": "identification_hypothesis" if IDENT.search(oa) else "other",
                "title": "Assessment quoted in ARX.0.0.%d (%s, %s)" % (int(base), place, rid_date),
                "about": [rid],
                "author": {"type": "organization", "name": who[:150]},
                "date": {"status": "not_stated"},
                "method": "A statement or opinion as it appears in the dossier. Its reasoning, where given, is on the cited page.",
                "evidence_docs": [did],
                "points": [{"claim": "As quoted in the dossier (English gloss): " + oa[:400],
                            "evidence": [{"ref": did, "pages": "PDF p. " + r["pages"], "verification": "verified_ocr"}],
                            "bearing": "neutral", "verification": "verified_ocr"}],
                "limitations": limits,
                "verification": "verified_ocr",
                "record_meta": dict(meta),
            }
            if q:
                ana["evaluation_as_written"] = q.group(1)
                ana["points"][0]["as_written"] = q.group(1)
            if write("data/analyses/%s/%s.yaml" % (y, aid), ana):
                out["analyses"].append(aid)
                nana += 1
    # collection members (text insertion keeps the file's formatting)
    cp = os.path.join(root, "data/collections/brazil-arquivo-nacional-ovni.yaml")
    txt = open(cp, encoding="utf-8").read()
    if out["documents"]:
        add = "".join("    - %s\n" % d for d in out["documents"])
        txt = txt.replace("  events:\n", add + "  events:\n", 1) if False else txt
        # insert after the last item of the documents list
        i = txt.index("  documents:\n") + len("  documents:\n")
        j = i
        while txt[j:j + 6] == "    - ":
            j = txt.index("\n", j) + 1
        txt = txt[:j] + add + txt[j:]
    if out["reports"] or out["analyses"]:
        if "\n  reports:\n" in txt:
            i = txt.index("\n  reports:\n") + len("\n  reports:\n")
            j = i
            while txt[j:j + 6] == "    - ":
                j = txt.index("\n", j) + 1
            txt = txt[:j] + "".join("    - %s\n" % d for d in out["reports"]) + txt[j:]
        else:
            txt = txt.replace("\n  events:\n", "\n  reports:\n" + "".join("    - %s\n" % d for d in out["reports"])
                              + "  events:\n", 1)
        if out["analyses"]:
            i = txt.index("\n  analyses:\n") + len("\n  analyses:\n")
            j = i
            while txt[j:j + 6] == "    - ":
                j = txt.index("\n", j) + 1
            txt = txt[:j] + "".join("    - %s\n" % d for d in out["analyses"]) + txt[j:]
    open(cp, "w", encoding="utf-8", newline="\n").write(txt)
    print("documents %d reports %d analyses %d" % (len(out["documents"]), nrep, nana))
    for s in skipped:
        print("SKIP", *s)


main()
