"""Write light Blue Book report records (one per listed case) and one Air Force evaluation analysis per case, from
merged.tsv (merge_rows.py). Also writes the T1206 roll documents it points at, if missing, and refreshes the year's
members in data/collections/project-blue-book.yaml.

usage: python -I tools/bluebook/generate.py <merged.tsv> <year> <repo root> [--extractor claude-haiku-5-5@2026-12-08]

Rules kept here (AGENTS.md):
- Reports say what the listing says (date, place, observer category, remarks). No evaluation in the report.
- The evaluation is an analysis authored by the U.S. Air Force, Project Blue Book, with the wording kept in
  evaluation_as_written. Our own text glosses it without verdict words.
- Observer names in the listing are never carried: the transcription already writes [name]; any row whose
  observer still looks like a name is treated the same way.
- Values read by a model from page images carry origin: extracted, extractor and verification: verified_ocr.
"""
import csv
import datetime
import os
import re
import sys
import unicodedata

import yaml

LISTING = "doc-usaf-bb-case-listing-1947-1958"
NARA_INDEX = "doc-nara-1976-t1206-roll-1-index"
COLLECTION = "col-project-blue-book"
STATS = "doc-usaf-bb-sightings-statistics-1947-1969"
TODAY = datetime.date.today().isoformat()
MONTH_NAMES = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
               "November", "December"]
BANNED = [r"\bdebunk\w*", r"\bhoax\w*", r"\bexplained\b", r"\bcrackpot\w*", r"\bkooks?\b", r"\banti-?gravity\b",
          r"\bcraft\b", r"\bevasive\b", r"\bgenuine\b", r"\bcredible\b", r"\bsolved\b", r"\bspaceships?\b",
          r"\bspacecraft\b", r"\bships?\b", r"\bvehicles?\b", r"\baliens?\b", r"\bextraterrestrial\w*\b",
          r"\bmisidentif\w*", r"\bintelligent\w*\b", r"\bpropulsion\b", r"\bcase closed\b"]
MILITARY_WORDS = r"\b(milit\w*|mil|navy|naval|army|marine|marines|usaf|usn|usmc|af|afb|air force|coast guard|rcaf|raf|" \
                 r"ground observer corps|goc|sac|adc|atic|osi|wing|squadron|sqdn|group)\b"
PILOT_WORDS = r"\b(pilot|pilots|airline|airlines|air lines|pan am|pan american|twa|united|american|capital|" \
              r"northwest|eastern|western|braniff|delta|continental|crew)\b"
LAW_WORDS = r"\b(police|sheriff|patrolman|state patrol|trooper|deputy)\b"
OFFICIAL_WORDS = r"\b(caa|cab|weather bureau|government|state department|fbi|cia)\b"
CIVILIAN_WORDS = r"\b(civilian|civ|civilians)\b"


def lint_ok(s):
    return not any(re.search(rx, s or "", re.I) for rx in BANNED)


def prose_place(loc):
    """A place name for our own sentences and titles: stray quote marks (transcription artefacts) removed, so they do
    not unbalance quotation on pages that list many records."""
    return re.sub(r"[\"“”]", "", loc or "").strip()


def slugify(s, words=5, maxlen=40):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode()
    s = re.sub(r"\(.*?\)", " ", s)
    parts = [p for p in re.split(r"[^a-z0-9]+", s.lower()) if p]
    out = ""
    for p in parts[:words]:
        if len(out) + len(p) + 1 > maxlen:
            break
        out = f"{out}-{p}" if out else p
    return out or "unknown-place"


def firstday(d):
    m = re.match(r"\s*(\d{1,2})\b", d or "")
    # a date cell can hold years ("54-56"): only 1-31 is a day of the month
    return int(m.group(1)) if m and 1 <= int(m.group(1)) <= 31 else None


def parse_coords(loc):
    m = re.search(r"(\d{1,2})[.,o](\d{1,2})\s*([NS])\s*[-,]?\s*(\d{1,3})[.,o](\d{1,2})\s*([EW])", loc or "")
    if not m:
        return None
    lat = int(m.group(1)) + int(m.group(2)) / 60.0
    lon = int(m.group(4)) + int(m.group(5)) / 60.0
    if m.group(3) == "S":
        lat = -lat
    if m.group(6) == "W":
        lon = -lon
    if abs(lat) > 90 or abs(lon) > 180:
        return None
    return round(lat, 3), round(lon, 3)


def looks_like_name(obs):
    """True when an observer cell that should have been anonymised still looks like a surname."""
    o = re.sub(r"\(.*?\)", "", obs or "").strip()
    if not o or "[name]" in o:
        return False
    if re.search(MILITARY_WORDS + "|" + PILOT_WORDS + "|" + LAW_WORDS + "|" + OFFICIAL_WORDS + "|" + CIVILIAN_WORDS
                 + r"|\b(multiple|multi|various|several|unknown|newspaper|press|digest|magazine|letter|report|"
                 r"merint|cirvis|radar|photo|ltr|letter|bulletin|message|newsclipping|clipping|ground|air|stated|reported|scientist|meteor|inc|co|corp|company|laboratory|lab|rsch|research|university|observatory|club|"
                 r"station|tower|crew|personnel|staff|family|students|employees|wire|news|times|journal|"
                 r"fsia|wx|official|visual|boys|eskimo|witnesses|miners|residents|observers|ship|boac|"
                 r"photos|pilots|medical|doctor|msg|mulit|uscg|usgg|dept)\b",
                 o, re.I):
        return False
    return bool(re.fullmatch(r"[A-Z][a-zA-Z'\-]+(,?\s*(&|and)?\s*[A-Z][a-zA-Z'\-]+){0,3}", o))


def observer_kind(obs):
    o = (obs or "").lower()
    kinds = []
    if re.search(MILITARY_WORDS, o):
        kinds.append("military")
    if re.search(PILOT_WORDS, o):
        kinds.append("pilot")
    if re.search(LAW_WORDS, o):
        kinds.append("law_enforcement")
    if re.search(OFFICIAL_WORDS, o):
        kinds.append("official")
    if re.search(CIVILIAN_WORDS, o):
        kinds.append("civilian")
    return kinds or ["not_stated"]


def gloss(ev):
    """Our own neutral wording for an evaluation (the as-written text stays in evaluation_as_written)."""
    e = ev.upper()
    parts = [p.strip() for p in re.split(r"\|", e) if p.strip()]
    if len(parts) > 1:
        return "two or more evaluations, " + ("numbered in the listing" if re.match(r"1\.", parts[0])
                                              else "one for each observer line in the listing")
    if re.search(r"UNI\w*DENTIFIED", e) or "UNKNOWN" in e:
        return "unidentified"
    if "INSUFFICIENT" in e:
        return "insufficient data to evaluate"
    if e.startswith("ASTRO"):
        if "METEOR" in e or "FIREBALL" in e or "BOLIDE" in e:
            return "an astronomical source (a meteor)"
        if "MOON" in e:
            return "an astronomical source (the Moon)"
        return "an astronomical source (star, planet or similar)"
    if "STROBE" in e and "JET" in e:
        return "a strobe light on a jet plane"
    if "HELICOPTER" in e:
        return "a helicopter"
    if "BALLOON" in e:
        return "a balloon"
    if "AIRCRAFT" in e or e.startswith("A/C"):
        return "a plane"
    if "SATELLITE" in e:
        return "a satellite"
    if "MISSILE" in e or "ROCKET" in e:
        return "a missile or rocket"
    if "PSYCHOLOGICAL" in e:
        return "a psychological cause"
    if "INFORMATION ONLY" in e or "INFO ONLY" in e:
        return "information only"
    if e.startswith("OTHER"):
        return "another stated cause (named in the listing)"
    return "the evaluation shown in the listing"


def kind_for(ev):
    e = ev.upper()
    if re.search(r"UNI\w*DENTIFIED", e) and "|" not in e:
        return "other"
    if "INSUFFICIENT" in e and "|" not in e:
        return "data_quality"
    return "identification_hypothesis"


def roll_for(file_no, rolls):
    try:
        n = int(re.sub(r"[AB]$", "", file_no))
    except (TypeError, ValueError):
        return None
    hits = [r for r in rolls if int(r["file_first"]) <= n <= int(r["file_last"])]
    return hits[0]["roll"] if hits else None


def q(s):
    return s


def main():
    global LISTING
    merged, year, root = sys.argv[1], sys.argv[2], sys.argv[3]
    if int(year) >= 1966:  # the clean scan is split by period: 1947-1958, 1959-1965, 1966-1969
        LISTING = "doc-usaf-bb-case-listing-1966-1969"
    elif int(year) >= 1959:
        LISTING = "doc-usaf-bb-case-listing-1959-1965"
    extractor = "claude-haiku-5-5@2026-12-08"
    if "--extractor" in sys.argv:
        extractor = sys.argv[sys.argv.index("--extractor") + 1]
    with open(merged, encoding="utf-8", newline="") as f:
        rows = [{k: (v or "").strip() for k, v in r.items() if k is not None}
                for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE, escapechar="\\")]
    with open(os.path.join(root, "tools", "bluebook", "t1206_rolls.tsv"), encoding="utf-8") as f:
        rolls = list(csv.DictReader(f, delimiter="\t"))
    rep_dir = os.path.join(root, "data", "reports", "bluebook", year)
    ana_dir = os.path.join(root, "data", "analyses", year)
    doc_dir = os.path.join(root, "data", "documents", "undated")
    os.makedirs(rep_dir, exist_ok=True)
    os.makedirs(ana_dir, exist_ok=True)
    existing_ids = set()
    for d in (rep_dir,):
        for fn in os.listdir(d):
            existing_ids.add(fn[:-5])
    # hand-built reports already in the archive for this year (never overwritten)
    hand_built = {i for i in existing_ids
                  if not open(os.path.join(rep_dir, i + ".yaml"), encoding="utf-8").read().count("tools/bluebook/generate.py")}
    # rows that already have a hand-built report: tools/bluebook/existing_reports.tsv (file_no -> report id)
    existing_map = {}
    ex_path = os.path.join(root, "tools", "bluebook", "existing_reports.tsv")
    if os.path.exists(ex_path):
        with open(ex_path, encoding="utf-8") as f:
            for x in csv.DictReader(f, delimiter="\t"):
                existing_map[x["file_no"]] = x["report_id"]
    for r in rows:
        if (r.get("file_no") or "").strip() in existing_map:
            r["existing_report"] = existing_map[r["file_no"].strip()]
    used, rep_ids, ana_ids, rolls_used = set(hand_built), [], [], set()
    stats = {"rows": 0, "case": 0, "not_case": 0, "with_file_no": 0, "names_removed": 0, "no_day": 0}
    page_row = {}
    default_extractor = extractor
    for r in rows:
        extractor = r.get("extractor") or default_extractor
        stats["rows"] += 1
        stats[r["section"]] = stats.get(r["section"], 0) + 1
        month = int(r["month"])
        day = firstday(r["day"])
        page_row[r["page"]] = page_row.get(r["page"], 0) + 1
        rowno = r.get("entry") or page_row[r["page"]]  # entry: position given by hand
        loc = (r["location"] or "").strip()
        base = f"bluebook-{year}-{month:02d}-{day:02d}-{slugify(loc)}" if day else f"bluebook-{year}-{month:02d}-{slugify(loc)}"
        rid, k = base, 2
        if r.get("existing_report"):
            rid = r["existing_report"]
        else:
            while rid in used:
                rid, k = f"{base}-{k}", k + 1
        used.add(rid)
        heading = f"{MONTH_NAMES[month - 1]} {year}"
        nara_only = r.get("reading") == "nara_only"
        # pages the clean scan lacks: the whole entry is read from NARA's copy of the listing
        nara_hand = r.get("reading") == "nara_handwritten"  # added by hand on NARA's copy, not typed in the clean scan
        # (merged.tsv rows with reading nara_handwritten also need nara_page and file_no_final)
        nara_list = r.get("reading") == "nara_listing" or nara_hand
        # an entry written by hand on NARA's copy, absent from the typed listing
        nara_added = r.get("reading") == "nara_added"
        src = NARA_INDEX if nara_only or nara_list or nara_added else LISTING
        flags = [x.strip() for x in (r.get("remark") or "").split(";")]
        bad_day, bad_loc, bad_ev = (f"illegible: {k}" in flags for k in ("day", "location", "evaluation"))
        no_day_words = "day not legible" if bad_day else "no day printed"
        if nara_added:
            pages = f"PDF p. {r['nara_page']}, {heading} list (additional reported sightings, not cases), handwritten line"
        elif nara_only:
            pages = f"PDF p. {r['nara_page']}, list 'Washington D.C. and surrounding area, Nov/Dec 49 - July 52', file {r['file_no']}"
        else:
            pages = f"PDF p. {r['nara_page'] if nara_list else r['page']}, {heading} list" + (" (additional reported sightings, not cases)" if r["section"] == "not_case" else "") + (", line handwritten onto the page" if r.get("handwritten") else f", entry {rowno}")
        if nara_hand:
            pages = f"PDF p. {r['nara_page']}, {heading} list, handwritten line at the foot of the case list"
        file_no = (r.get("file_no_final") or "").strip()
        hand = bool(r.get("handwritten"))  # a line written by hand on NARA's copy, not in the typed listing
        if hand:
            pages = f"PDF p. {r['nara_page']}, {heading} list, handwritten line" + (f" numbered {file_no}" if file_no else "") + (
                " (additional reported sightings, not cases)" if r["section"] == "not_case" else "")
        basis = r.get("file_no_basis") or ""
        BASIS_NOTE = {"partly_read": "File number only partly legible in NARA's margin (or beside no legible line); taken from the sequence of numbered entries, which the legible digits agree with.",
"counted_and_read": "File number read in NARA's margin and confirmed by counting case entries between two numbered cases in the Gross list.",
                      "counted": "File number counted from two numbered cases in the Gross list (the NARA margin was read differently or not at all; check the page).",
                      "streak": "File number read in NARA's margin except the second digit, hidden by a mark on the film and supplied from the range of numbers on that page; not otherwise cross-checked.",
                      "read_only":"File number as read in NARA's margin by a model; not cross-checked, may be off by one entry.",
                      "faded": "File number read in NARA's margin beside a faded line, matched to this entry by its position; not cross-checked.",
                      "hidden_digit": "File number read in NARA's margin except the third digit, which is not legible; it is supplied from the numbers that follow.",
                      "century": "NARA's margin writes 85.. for the November 1963 entries, repeating August's numbers. The number given here is 86.. (computed): October's entries end in the 86.. range and December's continue it.",
                      "margin_reread": "File number read in NARA's margin on an enlarged page image by a model, in sequence with its neighbours.",
                      "repeated": "NARA's margin writes the numbers 7275 to 7277 twice (to six entries); read on an enlarged page image by a model.",
                      "suffix_a": "NARA's margin writes this number with the suffix a (a second entry has it with b).",
                      "suffix_b": "NARA's margin writes this number with the suffix b (an earlier entry has it with a).",
                      "reread": "File number read again in NARA's margin at higher resolution; it follows the run of numbers on the page.",
                      "image_checked": "File number read in NARA's margin and re-checked on the page image in sequence with its neighbors.",
                      "shadow": "File number read in NARA's margin with the first digit hidden by the binder shadow; 234 is otherwise unused in the 1948 run, and the separately foldered Godman entry (136) is numbered out of sequence in the same way.",
                      "read_zoom": "File number read on an enlarged crop of NARA's margin by a model; not cross-checked."}
        file_ok = bool(re.fullmatch(r"\d{1,5}[AB]?", file_no))
        obs = (r.get("observer") or "").strip()
        named = "[name]" in obs or looks_like_name(obs)
        if named:
            stats["names_removed"] += 1
        obs_clean = re.sub(r"\[name\]", "a named private observer", obs) if "[name]" in obs else obs
        if named and "[name]" not in obs:
            obs_clean = "a named private observer" + (" " + " ".join(re.findall(r"\(.*?\)", obs)) if "(" in obs else "")
        remarks = [x.strip() for x in (r.get("remark") or "").split(";") if x.strip()]
        info = any(x.upper() == "INFO" for x in remarks)
        ev = (r.get("evaluation") or "").strip()
        vo = {"origin": "extracted", "extractor": extractor, "ref": src, "pages": pages, "verification": "verified_ocr"}

        # ---------------------------------------------------------------- report
        if day:
            start = {"as_written": f"{r['day']} (under the heading for {heading})", "value": f"{year}-{month:02d}-{day:02d}",
                     "precision": "day" if re.fullmatch(r"\s*\d{1,2}\s*", r["day"]) else "range", "status": "known", **vo}
            if start["precision"] == "range":
                start["note"] = "The listing gives more than one day; value is the first."
            if r.get("day_from") == "nara":
                start["ref"], start["pages"] = NARA_INDEX, f"PDF p. {r['nara_page']}"
                start["note"] = ("No day is legible beside this entry in the clean scan; the day is read from NARA's copy "
                                 "of the same listing.")
        else:
            stats["no_day"] += 1
            printed = (r.get("day") or "").strip()
            start = {"as_written": f"{printed or no_day_words} (entry under the heading for {heading})", "value": f"{year}-{month:02d}",
                     "precision": "month", "status": "known", **vo}
        location = {"as_written": loc, "status": "known" if loc else "not_stated", "origin": "extracted", "ref": src,
                    "note": f"Read from the page image by {extractor} ({pages})."}
        if bad_loc:
            location["status"] = "known" if loc else "unknown"
            location["note"] += " Part or all of the place is not legible on the copy read."
        if loc.count('"') % 2 == 1:
            location["as_written"] = loc.replace('"', "")
            location["note"] += " The listing types an unmatched quotation mark in this place name; it is left out here."
        c = parse_coords(loc)
        if c:
            location.update({"lat": c[0], "lon": c[1], "precision": "region"})
            location["note"] += " Coordinates as given in the listing (taken as degrees and minutes), converted by script."
            location["geocoder"] = "tools/bluebook/generate.py (degrees-minutes conversion)"
        if not loc:
            location.pop("as_written")
        kinds = observer_kind(obs_clean if not named else re.sub("a named private observer", "", obs_clean))
        multiple = re.search(r"\b(multiple|multi|various|several)\b", obs, re.I)
        count = {"status": "not_stated", "note": "The listing gives an observer category, not a number."}
        if multiple:
            count = {"as_written": re.search(r"\b(multiple|multi|various|several)\b", obs, re.I).group(0), "value": 2,
                     "precision": "lower_bound", "status": "known", **vo,
                     "note": "The listing says more than one observer; 2 is a lower bound, not a count."}
        report = {
            "id": rid, "record_type": "report", "source": "bluebook",
            "source_ref": {"document": src, "pages": pages, "also": [], "note":
                           (("Light record from a line handwritten onto NARA's copy of Blue Book's case listing (index only; the line is not on the Black Vault scan consulted). The case file itself was not opened. " if r.get("handwritten") else
                             "Light record from NARA's copy of Blue Book's case listing (index only; "
                             + (r.get("nara_why") or ("the Black Vault scan consulted has no pages for 20 July to 12 September 1956"
                                if year == "1956" else "the entry is not in the Black Vault scan consulted"))
                             + "). The case file itself was not opened. ")
                            + BASIS_NOTE.get(basis, "")
                            if nara_list and not nara_hand else
                            "Light record from a line added by hand to NARA's copy of Blue Book's case listing (index only); the Black Vault scan of the typed listing does not have it. The case file itself was not opened. "
                            + BASIS_NOTE.get(basis, "") if nara_hand else
                            "Light record from the Washington-area list in NARA's copy of the Blue Book listing (index only; this list is not in the Black Vault scan). The case file itself was not opened."
                            if nara_only else
                            "Light record from a line written by hand on NARA's copy of Blue Book's case listing; it is not typed in the Black Vault scan."
                            if nara_added else "Light record from Blue Book's own case listing (index only). The case file itself was not opened.")},
            "category": "not_stated",
            "observed": {"start": start},
            "location": location,
            "witnesses": {"count": count, "kind": kinds},
            "summary": "",
            "privacy": {"names_removed": bool(named)},
            "record_meta": {"created": TODAY, "created_by": "xenograph (claude), bb-pilot", "extractor": extractor,
                            "derived_from": "tools/bluebook/generate.py from a transcription of the case listing (index only)"},
        }
        if hand:
            report["source_ref"]["note"] = ("Light record from a line written by hand on NARA's copy of Blue Book's case "
                                            "listing; the typed listing consulted does not have it. The case file itself "
                                            "was not opened. " + BASIS_NOTE.get(basis, ""))
        if r.get("nara_page") and not nara_only and not nara_list and not nara_added:
            item = f"file {file_no}" if file_ok else "file number not read"
            report["source_ref"]["also"].append({"ref": NARA_INDEX, "pages": f"PDF p. {r['nara_page']}", "item": item,
                                                 "note": "NARA's copy of the same listing, with the Blue Book file number written in the margin. " + BASIS_NOTE.get(basis, ""),
                                                 "verification": "verified_ocr"})
        if file_ok:
            stats["with_file_no"] += 1
            roll = roll_for(file_no, rolls)
            if roll:
                rolls_used.add(roll)
                report["source_ref"]["also"].append({"ref": f"doc-nara-t1206-roll-{int(roll):02d}", "item": f"file {file_no}",
                                                     "note": "Case file on this microfilm roll, by file number (roll table in the 1976 index). Not opened. " + BASIS_NOTE.get(basis, "")})
        if r.get("gross_file_no"):
            report["source_ref"]["also"].append({"ref": "doc-patrickgross-2015-bluebook-unknowns-list",
                                                 "item": f"{r['gross_file_no']} {r.get('gross_place', '')}".strip(),
                                                 "note": "Listed among the cases Blue Book left unexplained (cross-check).",
                                                 "verification": "secondary_only"})
        if not report["source_ref"]["also"]:
            del report["source_ref"]["also"]
        if r.get("handwritten"):
            report["source_ref"]["note"] = ("Light record from an entry handwritten into NARA's copy of the Blue Book listing; it is not "
                                            "in the Black Vault scan. The case file itself was not opened. " + BASIS_NOTE.get(basis, ""))
        details = []
        if r.get("handwritten"):
            details.append({"text": "The entry is handwritten on NARA's copy of the listing, with no evaluation of its own written beside it.",
                            "origin": "extracted", "ref": src, "pages": pages, "verification": "verified_ocr"})
        if r.get("nara_note") == "missing":
            details.append({"text": "NARA's copy of the listing has a handwritten note beside this entry saying that the case is missing.",
                            "origin": "extracted", "ref": NARA_INDEX, "pages": f"PDF p. {r['nara_page']}", "verification": "verified_ocr"})
        if obs:
            if nara_list:
                obs_clean = obs_clean.replace("a named private observer", "a private observer (name blacked out on this copy)")
            det = {"text": f"Observer column: {obs_clean}." if lint_ok(obs_clean) else "Observer column: a source named in the listing (as written).",
                   "origin": "extracted", "ref": src, "pages": pages,
                   "verification": "verified_ocr"}
            if not named:
                det["as_written"] = obs
            details.append(det)
        for rm in remarks:
            if rm.upper() in ("CASE MISSING", "CARDS MISSING"):
                details.append({"text": f"The listing marks this entry '{rm.upper()}'.", "as_written": rm.upper(),
                                "origin": "extracted", "ref": src, "pages": pages, "verification": "verified_ocr"})
        if info:
            stats["info"] = stats.get("info", 0) + 1
            details.append({"text": "The listing marks this entry '(INFO)' (information only).", "as_written": "INFO",
                            "origin": "extracted", "ref": src, "pages": pages, "verification": "verified_ocr"})
        if bad_ev:
            details.append({"text": "The evaluation cell is wholly or partly illegible on the copy read.",
                            "origin": "extracted", "ref": src, "pages": pages, "verification": "verified_ocr"})
        if r["section"] == "not_case":
            details.append({"text": "Listed under additional reported sightings that Blue Book did not count as cases.",
                            "origin": "extracted", "ref": src, "pages": pages, "verification": "verified_ocr"})
        if nara_hand:
            details.append({"text": "The entry, including its evaluation, is written by hand on NARA's copy of the listing; the observer column is blacked out there.",
                            "origin": "extracted", "ref": src, "pages": pages, "verification": "verified_ocr"})
        if details:
            report["details"] = details
        sensors = []
        if re.search(r"radar", obs, re.I):
            sensors.append({"kind": "radar", "status": "known", "detail": "The observer column marks radar.",
                            "refs": [{"ref": src, "pages": pages, "verification": "verified_ocr"}]})
        if re.search(r"photo", obs, re.I):
            sensors.append({"kind": "photo", "status": "known", "detail": "The observer column marks a photograph.",
                            "refs": [{"ref": src, "pages": pages, "verification": "verified_ocr"}]})
        if re.search(r"film|movie", obs, re.I):
            sensors.append({"kind": "video", "status": "known", "detail": "The observer column marks film.",
                            "refs": [{"ref": src, "pages": pages, "verification": "verified_ocr"}]})
        if sensors:
            report["sensors"] = sensors
        when = f"{day} {MONTH_NAMES[month - 1]} {year}" if day else f"{MONTH_NAMES[month - 1]} {year} ({no_day_words})"
        place = prose_place(loc) if loc and lint_ok(loc) else "a place not legible on the copy read" if bad_loc else "a place given in the listing"
        kind_word = "an additional reported sighting (not a case)" if r["section"] == "not_case" else "an entry marked information only" if info else "a case"
        report["summary"] = (f"Index-only record. Blue Book's case listing has {kind_word} dated {when} at {place}"
                             + (f", Blue Book file {file_no}" if file_ok else "") + ". The listing gives no description of what was seen;"
                             
                             + (" the Air Force evaluation is kept as a separate analysis." if ev else
                                " and its evaluation is not legible on the copy read." if bad_ev else
                                " and no evaluation for this entry."))
        if named:
            report["privacy"]["note"] = "The listing names a private observer; the name is left out."
        if r.get("existing_report"):
            pass   # hand-built report kept as it is; only the analysis below is added
        else:
            with open(os.path.join(rep_dir, rid + ".yaml"), "w", encoding="utf-8", newline="\n") as f:
                yaml.safe_dump(report, f, sort_keys=False, allow_unicode=True, width=120)
        rep_ids.append(rid)

        # ---------------------------------------------------------------- analysis (Air Force evaluation)
        if not ev:
            continue
        aid = "ana-" + rid + "-af-evaluation"
        title_place = f" at {prose_place(loc)}" if loc and lint_ok(loc) else ""
        ana = {
            "id": aid, "record_type": "analysis", "kind": kind_for(ev),
            "title": f"Project Blue Book evaluation in its case listing: {when}{title_place}",
            "about": [rid],
            "author": {"type": "organization", "name": "U.S. Air Force, Project Blue Book"},
            "date": {"status": "not_stated", "note": "The case listing is undated; the evaluation date is on the record card, not read."},
            "method": "Blue Book's case evaluation as entered in its typed case listing. The reasoning is in the case file, which was not read.",
            "evidence_docs": [src],
            "evaluation_as_written": ev,
            "points": [{"claim": f"Blue Book's case listing evaluates this entry as {gloss(ev)}.", "as_written": ev,
                        "evidence": [{"ref": src, "pages": pages, "verification": "verified_ocr"}],
                        "bearing": "supports", "verification": "verified_ocr"}],
            "limitations": "Index entry only: the listing gives the evaluation without reasons, and it was read by a model from page images.",
            "verification": "verified_ocr",
            "record_meta": {"created": TODAY, "created_by": "xenograph (claude), bb-pilot", "extractor": extractor,
                            "derived_from": "tools/bluebook/generate.py from a transcription of the case listing"},
        }
        if r.get("struck"):
            ana["points"].append({"claim": r["struck"],
                                  "evidence": [{"ref": NARA_INDEX, "pages": f"PDF p. {r['nara_page']}",
                                                "verification": "verified_ocr"}],
                                  "bearing": "complicates", "verification": "verified_ocr"})
            if NARA_INDEX not in ana["evidence_docs"]:
                ana["evidence_docs"].append(NARA_INDEX)
        if r.get("gross_file_no"):
            ana["points"].append({"claim": "A later list of the cases Blue Book left unexplained includes this file.",
                                  "evidence": [{"ref": "doc-patrickgross-2015-bluebook-unknowns-list",
                                                "item": r["gross_file_no"], "verification": "secondary_only"}],
                                  "bearing": "supports" if re.search(r"UNI\w*DENTIFIED", ev.upper()) else "complicates",
                                  "verification": "secondary_only"})
            ana["evidence_docs"].append("doc-patrickgross-2015-bluebook-unknowns-list")
        if r.get("af_unid_list"):
            ana["points"].append({"claim": "The Air Force's separate typed list of the year's unidentified cases includes this case.",
                                  "evidence": [{"ref": STATS, "pages": f"PDF p. {r['af_unid_list']}", "verification": "verified_ocr"}],
                                  "bearing": "supports" if re.search(r"UNI\w*DENTIFIED", ev.upper()) else "complicates",
                                  "verification": "verified_ocr"})
            ana["evidence_docs"].append(STATS)
        with open(os.path.join(ana_dir, aid + ".yaml"), "w", encoding="utf-8", newline="\n") as f:
            yaml.safe_dump(ana, f, sort_keys=False, allow_unicode=True, width=120)
        ana_ids.append(aid)

    # ---------------------------------------------------------------- roll documents
    for roll in sorted(rolls_used, key=int):
        r = next(x for x in rolls if x["roll"] == roll)
        did = f"doc-nara-t1206-roll-{int(roll):02d}"
        path = os.path.join(doc_dir, did + ".yaml")
        if os.path.exists(path):
            continue
        doc = {"id": did, "record_type": "document",
               "title": f"Project Blue Book case files, microfilm T1206 roll {roll}: files {r['file_first']}-{r['file_last']}",
               "title_status": "descriptive", "kind": "case_file",
               "author": {"type": "organization", "name": "U.S. Air Force, Project Blue Book"},
               "date": {"as_written": f"{r['date_first']} - {r['date_last']}", "status": "known", "value": None,
                        "origin": "source_text", "ref": NARA_INDEX, "pages": "PDF pp. 3-5 (roll table)", "verification": "verified_ocr",
                        "note": "Dates of the sightings on the roll, not of the filming."},
               "holder": "NARA", "license": "public_domain",
               "summary": (f"Roll {roll} of NARA microfilm publication T1206 (Project Blue Book, case files of individual "
                           f"sightings): file numbers {r['file_first']}-{r['file_last']}, sightings dated {r['date_first']} to "
                           f"{r['date_last']}, from {r['location_first']} to {r['location_last']}, per the 1976 roll table."),
               "availability": {"status": "located", "checked_by": "xenograph (claude), bb-pilot", "checked_on": TODAY,
                                "access": "open",
                                "locations": [{"holder": "NARA (microfilm T1206; digitized in the catalog series NAID 595466)",
                                               "identifier": f"T1206, roll {roll}"},
                                              {"holder": "Fold3 (Project Blue Book - UFO Investigations)", "url": "https://www.fold3.com/title/461/project-blue-book-ufo-investigations",
                                               "form": "page images, browse by year and month"}],
                                "notes": "Pointer only: the roll was not opened. Case files on it are cited by Blue Book file number.",
                                "next_step": "Open individual case files when a case is promoted to a full event."},
               "record_meta": {"created": TODAY, "created_by": "xenograph (claude), bb-pilot",
                               "derived_from": "tools/bluebook/t1206_rolls.tsv (roll table, 1976 index)"}}
        doc["date"].pop("value")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            yaml.safe_dump(doc, f, sort_keys=False, allow_unicode=True, width=120)

    # ---------------------------------------------------------------- collection members
    cpath = os.path.join(root, "data", "collections", "project-blue-book.yaml")
    col = yaml.safe_load(open(cpath, encoding="utf-8"))
    mem = col.setdefault("members", {})
    pre_r, pre_a = f"bluebook-{year}-", f"ana-bluebook-{year}-"
    mem["reports"] = sorted({x for x in mem.get("reports") or [] if not x.startswith(pre_r)} | set(rep_ids) | hand_built)
    mem["analyses"] = sorted({x for x in mem.get("analyses") or [] if not (x.startswith(pre_a) and x.endswith("-af-evaluation"))} | set(ana_ids))
    docs = set(mem.get("documents") or []) | {LISTING, NARA_INDEX, "doc-patrickgross-2015-bluebook-unknowns-list"} | \
        {f"doc-nara-t1206-roll-{int(x):02d}" for x in rolls_used}
    mem["documents"] = sorted(docs)
    with open(cpath, "w", encoding="utf-8", newline="\n") as f:
        yaml.safe_dump(col, f, sort_keys=False, allow_unicode=True, width=120)
    stats.update({"reports": len(rep_ids), "analyses": len(ana_ids), "rolls": sorted(rolls_used, key=int)})
    print(stats)


if __name__ == "__main__":
    main()
