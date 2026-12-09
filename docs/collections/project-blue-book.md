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
| Documents | 31 | 27 located, 3 verified_ocr, 1 secondary_only |
| Events | 33 | 23 stubs, 10 compiled |
| Analyses | 4513 | 1 different authors |
| Reports | 5248 |  |
| Conflicts | 0 |  |
| Open questions | 4 |  |
| Timeline entries | 0 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## Sources the light records rest on

| Record | What it is | How it was read |
|---|---|---|
| `doc-usaf-bb-case-listing-1947-1958` | The Air Force's typed case listing (date, location, observer, evaluation), clean scan from The Black Vault's "From the Desks of Project Blue Book" papers | Page images, transcribed by a model (Claude Haiku), spot-checked on the images |
| `doc-nara-1976-t1206-roll-1-index` | NARA's 1976 roll 1 index: the roll table and a copy of the same listing with observer names blacked out and file numbers written in the margin | Page images; the margin numbers transcribed by a model and checked as below |
| `doc-nara-t1206-roll-09` ... `-17` | The microfilm rolls holding the 1952 case files | Pointers only |
| `doc-nara-t1206-roll-17` ... `-20` | The microfilm rolls holding the 1953 case files (roll 17 also holds late 1952) | Pointers only |
| `doc-nara-t1206-roll-20` ... `-22` | The microfilm rolls holding the 1954 case files (roll 20 also holds late 1953, roll 22 early 1955) | Pointers only |
| `doc-nara-t1206-roll-22` ... `-24` | The microfilm rolls holding the 1955 case files (roll 22 also holds late 1954, roll 24 early 1956) | Pointers only |
| `doc-nara-t1206-roll-24` ... `-27` | The microfilm rolls holding the 1956 case files (roll 24 also holds late 1955, roll 27 early 1957) | Pointers only |
| `doc-nara-t1206-roll-27` ... `-31` | The microfilm rolls holding the 1957 case files (roll 27 also holds late 1956, roll 31 early 1958) | Pointers only |
| `doc-usaf-bb-sightings-statistics-1947-1969` | Air Force yearly lists and tables, including a 1953 list of unidentified cases | PDF pp. 18-20 only, page images; cross-check |
| `doc-patrickgross-2015-bluebook-unknowns-list` | A secondary list of the cases Blue Book left unexplained (case number, date, place) | Cross-check only |

Source mix for this collection so far: official (the listing, NARA's index, the fact sheet) and one secondary
compilation (Gross). The UFO-research side (NICAP, APRO, CUFOS catalogues, Brad Sparks's catalogue of Blue Book
unknowns) and the skeptic literature are not yet linked case by case; they come in when a case is promoted to an event.

## 1949

- **Entries.** The listing has 346 case entries for 1949 (PDF pp. 10-23, January to December) and, besides them, 5
  "additional reported sightings (not cases)": the two January lines (a fireball schedule and a newspaper clipping, one
  file number between them in NARA's copy) and three in June. NARA's copy also has two handwritten not-case lines that
  the clean scan lacks (Las Cruces, 20 August, and Hollywood, November, marked "INFO"); they are added from that copy
  alone. In all, 352 light reports and 275 evaluation analyses. The 71 case entries with no evaluation are mostly those
  marked "no cards" (58) or "case missing" (6).
- **Coverage.** The Air Force's yearly count for 1949 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 186 reports and 22
  unidentified. The listing has more case entries than that count (346, or 186% of it), so for this year the count and
  the listing do not measure the same thing; the difference is not explained here (`oq-bb-listing-vs-official-count`
  covers the same question for 1952). The file numbers run from 272 to 618 on rolls 4-7.
- **Evaluations as written** (case entries): astronomical 86, aircraft 65, "Other (...)" 49, balloon 31, insufficient
  data 20, unidentified 13, two numbered evaluations 10, "probable" other 1, none 71.
- **Unidentified.** 13 entries are evaluated "unidentified", nine fewer than the fact sheet's 22. Eleven are on the Gross
  list of cases left unexplained; the other two (Dillon, Montana, 3 April, marked "case missing", and Merced,
  California, 4 April) are not. The Gross list has 11 entries for the year, so it is no check on the other nine of the
  22.
- **File numbers.** 343 reports carry a Blue Book file number. 74 were read in NARA's margin and agree with a count
  between two numbered cases on the Gross list, 18 rest on that count alone, and 251 on the margin reading alone (they
  may be off by one entry). On NARA's page for 20-30 April the margin is cut off at the page edge and only the first two
  digits show, so those 16 numbers (352-367) are counted from the neighbouring pages and two Gross numbers. The
  unnumbered NARA lines are left without one.
- **Days.** NARA's copy has no date column on its September page and several days in June are blotted, so only the clean
  scan gives them; three smudged days in the scan are taken from NARA's copy and the records say so.
- **Privacy.** Names in the observer column were not transcribed; 247 records say "a named private observer".

Entries that match existing stubs, with the evaluation in the listing: Arroyo (typed "Arrey"), New Mexico, 24 April,
unidentified (`evt-arrey-new-mexico-1949-04-24`); Catalina Island, 28 April, insufficient data
(`evt-catalina-island-1949-04-28`); Glendale, California, 17 June, aircraft (`evt-california-1949-06-17`, matched by date
and state only); Las Cruces, 20 August, a not-case line with no evaluation (`evt-las-cruces-new-mexico-1949-08-20`). The
Longview, Washington stub is dated 8 July; the listing has Longview on 3 July (balloon), so the two are not linked.

Entries without an event that stand out: unidentified entries at Killeen Base, Camp Hood, Texas
(17-18 March) and Fort Bliss (5 May); two unidentified entries at Tucson on 28 April and 9 May; Southern Oregon,
27 May, and Mount Hood, Oregon, 30 July, unidentified; Mountain Home, Idaho, 24 July, unidentified; Moses Lake AFB, 21
May, with radar and visual lines both "aircraft"; Delta, California, 4 April, a physical specimen evaluated as a
ballast ring from a balloon; and Lebec, California, 5 September, with photographs and two numbered evaluations.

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

## 1953

- **Entries.** The listing has 536 entries under its 1953 headings (PDF pp. 81-97): 48 marked "(INFO)" (items such as
  bulletin or newsletter notes, nearly all without an evaluation) and 488 others. Three entries that run over two place
  names are one record each. There is no "not cases" list for the year. In all, 536 light reports and 490 evaluation
  analyses. NARA's copy also has four handwritten additions under July that are not in the Black Vault scan; they are
  not added yet.
- **Coverage.** The Air Force's yearly count for 1953 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 509 reports and 42
  unidentified. The 488 entries not marked INFO are about 96% of 509. The file numbers read for the year run
  from 2312 to 2851, and 520 reports carry one: 153 were read in NARA's margin and agree with a count between two
  numbered cases on the Gross list, 367 rest on the margin reading alone and may be off by one entry.
- **Evaluations as written** (the 488 entries not marked INFO): astronomical 156, insufficient data 78, balloon 75,
  aircraft 68, "Other (...)" 50, includes unidentified 42, two or more other evaluations 14, other wording 4, none 1.
- **Unidentified.** 42 entries have "unidentified" as the evaluation or as one of several, the same number as the
  fact sheet gives. The Air Force's separate
  1953 unidentified list (`doc-usaf-bb-sightings-statistics-1947-1969`, pp. 19-20) has 40: it lacks California Area
  (20 August) and Hassleholm, Sweden (17 December). 30 of the 42 are matched to the Gross list
  (`oq-bb-1953-unidentified-lists`).
- **Days.** Where the clean scan shows no legible day and NARA's copy does, the day is taken from NARA's copy and the
  record says so.
- **Privacy.** Names in the observer column were not transcribed; 300 records say "a named private observer".

Entries that match existing events or stubs, with the evaluation in the listing: Larson AFB / Moses Lake, 8 January,
unidentified (`evt-moses-lake-washington-1953-01-08`); Yuma, 4 February, unidentified (`evt-yuma-arizona-1953-02-04`);
Rosalia, 6 February, balloon (`evt-rosalia-washington-1953-02-06`); Catalina, 16 November, astronomical (Jupiter)
(`evt-catalina-island-1953-11-16`); Agoura, 16 December, "Other (LENTICULAR CLOUD)" (`evt-california-1953-12-16`);
Hassleholm, 17 December, unidentified (`evt-sweden-1953-12-17`).

Entries without an event that stand out: Albany, Georgia, 28 January (visual and radar lines with different
evaluations, one unidentified); Port Austin, 17 February (the same pattern); Rapid City, 5-6 August (astronomical and
anomalous propagation, while the statistics pages mark a Bismarck case of 5 August unidentified); and an
information-only line "KINROSS INCIDENT" dated 23 November.

## 1954

- **Entries.** The listing has 540 entries under its 1954 headings (PDF pp. 98-112): 523 case entries, of which 41 are
  marked "(INFO)" and 482 are not, and 17 "additional reported sightings (not cases)". In all, 540 light reports and
  483 evaluation analyses (the INFO entries have no evaluation; of the not-case entries one has).
- **Coverage.** The Air Force's yearly count for 1954 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 487 reports and 46
  unidentified. The 482 case entries not marked INFO are about 99% of 487.
- **Evaluations as written** (those 482 entries): astronomical 134, insufficient data 100, aircraft 79, balloon 62,
  "Other (...)" 53, includes unidentified 46, two or more other evaluations 7, other wording 1.
- **Unidentified.** 46 entries have "unidentified" as the evaluation or as one of several, the same number as the fact
  sheet gives. 41 are matched to the Gross list by date and place. For Chicago and Texarkana the listing has 8 April
  and 8 June where Gross has 9, so those two are not linked.
- **File numbers.** 482 reports carry a Blue Book file number, from 2852 to 3376, on rolls 20-22
  (`doc-nara-t1206-roll-20` to `-22`): 233 were read in NARA's margin and agree with a count between two numbered cases
  on the Gross list, 21 rest on that count alone, 228 on the margin reading alone (these may be off by one entry). The
  margin writes 2867 and 2868 twice each. Many September numbers are hidden by the binding.
- **Days.** Where the clean scan shows no legible day and NARA's copy does, the day is taken from NARA's copy and the
  record says so. Date cells that give only a month or a year are kept to the month of their heading.
- **Privacy.** Names in the observer column or beside information entries were not transcribed; 269 records say "a
  named private observer".

Entries that match existing stubs, with the evaluation in the listing: Boston, 1 June, balloon
(`evt-boston-massachusetts-1954-06-01`); Cape Province, South Africa, 7 December, unidentified, marked "case missing"
(`evt-upington-south-africa-1954-12-07`; the listing names no town, so the match is by date and province). The listing
also has a Campinas, Brazil not-case entry dated 20 December, six days after the date in
`evt-campinas-brazil-1954-12-14`; the two are not linked.

Entries without an event that stand out: three unidentified entries at Nouasseur, French Morocco (5 and 12 March, 13
October; the first has radar and air-visual lines with three different evaluations); Butler, Missouri, unidentified on
4 and 5 September; Athens, Georgia, 26 April, and Kingfisher, Oklahoma, 15-17 October, both unidentified; and
Sylacauga, Alabama, 30 November, evaluated "Astro (METEOR)".

## 1955

- **Entries.** The 1955 headings of the listing (PDF pp. 113-130) give 527 records: 491 case entries and 36 "additional
  reported sightings (not cases)". Sixteen entries typed over two to four place lines under one file number or brace are
  one record each. In all, 527 light reports and 501 evaluation analyses (491 for the case entries, 10 for not-case
  entries that carry a wording). Six not-case entries on PDF p. 123 have no printed heading and are filed under August,
  the month written by hand on the page.
- **Coverage.** The Air Force's yearly count for 1955 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 545 reports and 24
  unidentified. The 491 case entries are about 90% of 545 (527 entries with the not-case ones, about 97%).
- **Evaluations as written** (case entries): aircraft 114, astronomical 113, insufficient data 93, balloon 82,
  "Other (...)" 61, unidentified 20, two or more evaluations 8.
- **Unidentified.** 20 entries are evaluated "unidentified", four fewer than the fact sheet's 24
  (`oq-bb-1955-unidentified-lists`). All 20 are on the Gross list; for Iceland in August the day is unreadable in the
  listing, and the match rests on the place and the file number 3699.
- **File numbers.** 479 reports carry a Blue Book file number, from 3381 to 3896, on rolls 22-24
  (`doc-nara-t1206-roll-22` to `-24`): 89 were read in NARA's margin and agree with a count between two numbered cases
  on the Gross list, 366 rest on the margin reading alone (these may be off by one entry), and in 24 October numbers a
  mark on the film hides the second digit, which is supplied from the page's number range. Not-case entries carry none.
- **Not added.** NARA's copy has handwritten and struck-out lines that are not in the clean scan (among them lines
  under March, May and October). They have no light record yet.
- **Privacy.** Names in the observer column or beside entries were not transcribed; 376 records say "a named private
  observer" or mark the observer's name as left out.

Entries that match existing events or stubs, with the evaluation in the listing: Avalon, Catalina Island, 15 March,
"Astro (METEOR)" (`evt-catalina-island-1955-03-15`, `evt-california-1955-03-15`). Hopkinsville, Kentucky, 21-22 August,
is listed under the sightings that were not cases, marked "FOLDER", with no evaluation
(`evt-kelly-hopkinsville-kentucky-1955-08-21` records what other sources say Blue Book's card reads). The listing has an
undated November entry for Hungary, "Insufficient Data"; it is not linked to `evt-hungary-1955`.

Entries without an event that stand out, all unidentified: Cochise, New Mexico, 1 January ("case missing") and 1
February (typed "Chochise"); Miramar NAS, California, 2 February; Keflavik Airport, Iceland (typed "Keflavic"), 4 May;
Arlington, Virginia, 23 August; and Washington, D.C., 7 September.

## 1956

- **Entries.** 791 records: 638 case entries and 153 "additional reported sightings (not cases)". In all, 791 light
  reports and 619 evaluation analyses (618 for case entries, 1 for a not-case entry).
- **Two copies.** The Black Vault scan has no pages for 20 July to 12 September 1956. The 243 entries for those weeks
  (190 of them cases) are read from NARA's copy of the listing alone (PDF pp. 148-154, a second model, Claude Sonnet),
  and their records cite that copy. The other 548 come from the scan, with NARA's copy used for file numbers.
- **Faded pages.** The film is badly faded for 10-18 August (PDF p. 151) and in part for 1-9 August. Only what could be
  read is recorded; places, days and evaluations that could not are marked as not legible. Entries read from this film
  are less secure than the rest.
- **Coverage.** The Air Force's yearly count for 1956 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 670 reports and 14
  unidentified. The 638 case entries are about 95% of 670.
- **Evaluations as written** (case entries): astronomical 208, aircraft 130, insufficient data 121, balloon 85,
  "Other (...)" 55, unidentified 11, two or more evaluations 6, other wording 2, none or not legible 20.
- **Unidentified.** 11 entries are typed "unidentified" (`oq-bb-1956-unidentified-lists`). Ten of them are on the Gross
  list. The eleventh, Wheelus AB, Libya, 18 October, is struck through in NARA's copy with a handwritten "Other (...)"
  above it. The Gross list also has file 4270, near Quartzsite, Arizona, whose evaluation cannot be read on the film.
- **File numbers.** 611 reports carry a Blue Book file number, from 3901 to 4578, on rolls 24-27
  (`doc-nara-t1206-roll-24` to `-27`): 9 were read in NARA's margin and agree with a count between two numbered cases on
  the Gross list, the rest rest on the margin reading alone and may be off by one entry. Not-case entries carry none.
- **Privacy.** Names in the observer column or beside entries were not transcribed; 466 records mark the observer's
  name as left out.

Entries that match existing stubs, with the evaluation in the listing: Bentwaters and Lakenheath, England, from 13
August, two lines, anomalous propagation and "Astro (MARS)" (`evt-lakenheath-bentwaters-1956-08-13`; faded entry,
`bluebook-1956-08-13-bentwaters-lakenheath-england`); Fontana, 21 August, "Aircraft" (`evt-california-1956-08-21`);
Fontana and La Jolla, 22 August, "Aircraft" (`evt-california-1956-08-22`); Guam, 31 December, unidentified
(`evt-guam-1956-12-31`). The listing has an Itazuke, Japan, entry for 17 December; it is not linked to
`evt-japan-1956-12-17`, which places its report near Ube.

Entries without an event that stand out: Goose Bay, Labrador, 12 February (radar and air-visual), Houston, 19 February
(civilian pilot), Dallas, 4 September, Juniata, Pennsylvania, 27 August, and Charleston AFB, 30 November, all
unidentified.

## 1957

- **Entries.** The listing has 1,160 entries under its 1957 headings (PDF pp. 147-178): 987 case entries and 173
  "additional reported sightings (not cases)". In all, 1,160 light reports and 986 evaluation analyses (the not-case
  entries and one case entry have no evaluation). November has 357 of the case entries.
- **Coverage.** The Air Force's yearly count for 1957 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 1,006 reports and 14
  unidentified. The 987 case entries are about 98% of 1,006.
- **Evaluations as written** (case entries): astronomical 326, aircraft 210, insufficient data 191, balloon 113,
  "Other (...)" 110, two or more evaluations 19, unidentified 14, other wording 3, none 1.
- **Unidentified.** 14 entries, the same number as the fact sheet, and all 14 match the Gross list by file number, date
  and place: Ringgold, Louisiana (25 April); Milan, Italy (12 June); Longmont, Colorado (27 July); Cleveland, Ohio and
  Oldsmar, Florida (29 July); Kadena AFB, Okinawa (20 September); Seattle (8 October); Boerne, Texas and Radium Springs,
  New Mexico (6 November); Merrick, New York (8 November); Robins AFB, Georgia (26 November); New Orleans (30 November);
  Col Anahuac, Mexico (13 December); Fruita, Colorado (17 December).
- **File numbers.** 964 case reports carry a Blue Book file number, from 4580 to 5586, on rolls 27-31: 34 were read in
  NARA's margin and agree with a count between two numbered cases on the Gross list, 2 rest on that count alone, 928 on
  the margin reading alone (these may be off by one entry). The margin writes 4643 twice. Not-case lists carry one
  number for a whole group, which is not copied to the records.
- **Days.** The clean scan hides or cuts a number of date cells; where NARA's copy shows the day, it is taken from there
  and the record says so (76 records). Entries with no usable day are dated to the month of their heading.
- **Not added.** NARA's copy has handwritten not-case additions (for example Calhoun, Georgia, 15 November) that are not
  in the Black Vault scan.
- **Privacy.** Names in the observer column were not transcribed; 662 records say "a named private observer".

Entries that match existing events or stubs, with the evaluation in the listing: Levelland, 2-3 November, "Other (BALL
LIGHTNING)" (`evt-levelland-texas-1957-11-02`); White Sands, 3 November, "Astro (MOON/VENUS)"
(`evt-white-sands-1957-11-03`); Kearney, 5 November, "Other (HOAX)" (`evt-kearney-nebraska-1957-11-05`); Teheran, 23
October, "Other (CONTRAILS)" (`evt-iran-1957-10-23`); and a not-case line for Ubatuba Beach in early September
(`evt-brazil-magnesium-fragments`). The Dallas-Fort Worth entry of 17 July, observer "Military (Vis & RADAR)", evaluated
"Aircraft", is taken to belong to the RB-47 case (`evt-rb47-1957-07-17`) on date, place and observer category; its case
file has not been compared.

Close but not linked, because the date or detail differs: Edwards AFB, 2 May, "Balloon (PHOTO)" (the stub
`evt-edwards-afb-california-1957-05-03` has 3 May); Scotia, Nebraska, 5 November (the stub has 3 November); and a
not-case line for Amarillo on 3 November (the stub has 2 November).

Entries without an event that stand out: the 14 unidentified above; radar and visual entries with two evaluations, such
as Montauk and Benson (20 September), Mildenhall, England (19 October) and Parkersburg, West Virginia (11 December); a
single entry for 21 reports across the United States on 6 November, evaluated "Astro (AURORA)". The November entries
have not been reviewed case by case.
