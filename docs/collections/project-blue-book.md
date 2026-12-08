# Project Blue Book (with Sign and Grudge): case files of individual sightings

`col-project-blue-book` · Records: `data/collections/project-blue-book.yaml` · Pipeline: [tools/bluebook](../../tools/bluebook/README.md)

The U.S. Air Force's UFO case files, June 1947 to December 1969, held by the National Archives on 94 rolls of microfilm
publication T1206. The Air Force's own fact sheet counts 12,618 sightings, 701 of them left unidentified
(`doc-usaf-ufo-fact-sheet-attachment-2`).

Xenograph adds every case as a **light record**, one year at a time: a report with the date, place and observer
category from Blue Book's own typed case listing, an index-only summary, and pointers to the listing, to NARA's copy
of it (with the Blue Book file number) and to the microfilm roll that holds the case file. The Air Force evaluation is
not part of the report: it is a separate analysis authored by the U.S. Air Force, Project Blue Book, with the wording
kept as written. A light record says what the index says, nothing more; the case file itself has not been opened. Cases
that deserve more get a full event, which then lists the light record among its reports.

<!-- xenograph:counts col-project-blue-book -->
| Kind | Count | Breakdown |
|---|---|---|
| Releases | 0 |  |
| Documents | 12 | 9 located, 2 verified_ocr, 1 secondary_only |
| Events | 12 | 8 stubs, 4 compiled |
| Analyses | 1159 | 1 different authors |
| Reports | 1342 |  |
| Conflicts | 0 |  |
| Open questions | 1 |  |
| Timeline entries | 0 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## Sources the light records rest on

| Record | What it is | How it was read |
|---|---|---|
| `doc-usaf-bb-case-listing-1947-1958` | The Air Force's typed case listing (date, location, observer, evaluation), clean scan from The Black Vault's "From the Desks of Project Blue Book" papers | Page images, transcribed by a model (Claude Haiku), spot-checked on the images |
| `doc-nara-1976-t1206-roll-1-index` | NARA's 1976 roll 1 index: the roll table and a copy of the same listing with observer names blacked out and file numbers written in the margin | Page images; the margin numbers transcribed by a model and checked as below |
| `doc-nara-t1206-roll-09` ... `-17` | The microfilm rolls holding the 1952 case files | Pointers only |
| `doc-patrickgross-2015-bluebook-unknowns-list` | A secondary list of the cases Blue Book left unexplained (case number, date, place) | Cross-check only |

Source mix for this collection so far: official (the listing, NARA's index, the fact sheet) and one secondary
compilation (Gross). The UFO-research side (NICAP, APRO, CUFOS catalogues, Brad Sparks's catalogue of Blue Book
unknowns) and the skeptic literature are not yet linked case by case; they come in when a case is promoted to an event.

## 1952

1952 was the pilot year and the busiest year Blue Book had.

- **Entries.** The listing has 1,227 case entries for 1952 and 88 "additional reported sightings (not cases)". NARA's
  copy adds a separate list, "Washington D.C. and surrounding area, Nov/Dec 49 - July 52", whose 27 numbered 1952
  entries are not in the Black Vault scan; they are added from the NARA copy alone, without evaluations. In all, 1,342
  light reports (one of them the existing hand-built O'Hare report, `bluebook-1952-06-29-ohare`) and 1,159 evaluation
  analyses (entries with no evaluation in the listing, mostly those marked "cards missing", have none).
- **Coverage.** The Air Force's yearly count for 1952 is 1,501 reports and 303 unidentified. The 1,254 case entries are
  83.5% of 1,501 (89.4% with the not-case entries). The file numbers run from about 1032 to 2310, so the listing and the
  files agree with each other; the gap to 1,501 is open (`oq-bb-listing-vs-official-count`).
- **Evaluations as written in the listing** (case entries): balloon 246, insufficient data 223, unidentified 209,
  astronomical 194, aircraft 168, "Other (...)" 94, other wording 12, two numbered evaluations 6, none 102. The
  listing's 209 unidentified are fewer than the 303 of the 1952 count; 199 of them are on the Gross list of cases left
  unexplained.
- **File numbers.** 1,216 light reports carry a Blue Book file number and roll pointer. 540 were read in NARA's margin
  and agree with a count of case entries between two numbered cases on the Gross list; 147 rest on that count alone
  (the margin was read differently); 529 rest on the margin reading alone and may be off by one entry. Each record
  says which.
- **Privacy.** The observer column names private people in 724 entries. Those names were never transcribed: the
  records say "a named private observer".

Cases from 1952 that already have events (and whose listing entries are matched in the collection): Washington, D.C.,
July 1952 (`evt-washington-dc-1952-07`), Tremonton (`evt-tremonton-film-1952-07-02`), Flatwoods
(`evt-flatwoods-west-virginia-1952-09-12`), O'Hare (`evt-ohare-tower-sighting-1951`), and the stubs for Newport News,
Haneda, Yaak, Bellefontaine, Presque Isle, Odessa, Catalina Island and Barra da Tijuca.
