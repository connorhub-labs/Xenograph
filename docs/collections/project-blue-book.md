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
| Documents | 39 | 34 located, 4 verified_ocr, 1 secondary_only |
| Events | 38 | 23 stubs, 15 compiled |
| Analyses | 5738 | 1 different authors |
| Reports | 6790 |  |
| Conflicts | 0 |  |
| Open questions | 6 |  |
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
| `doc-nara-t1206-roll-31` ... `-34` | The microfilm rolls holding the 1958 case files (roll 31 also holds late 1957, roll 34 early 1959) | Pointers only |
| `doc-usaf-bb-case-listing-1959-1965` | The same typed listing for 1959 to 1965 | Page images, transcribed by a model, spot-checked on the images |
| `doc-nara-t1206-roll-47` ... `-49` | The microfilm rolls holding the 1963 case files (roll 47 also holds late 1962, roll 49 early 1964) | Pointers only |
| `doc-usaf-bb-sightings-statistics-1947-1969` | Air Force yearly lists and tables, including a 1953 list of unidentified cases | PDF pp. 18-20 only, page images; cross-check |
| `doc-patrickgross-2015-bluebook-unknowns-list` | A secondary list of the cases Blue Book left unexplained (case number, date, place) | Cross-check only |

Source mix for this collection so far: official (the listing, NARA's index, the fact sheet) and one secondary
compilation (Gross). The UFO-research side (NICAP, APRO, CUFOS catalogues, Brad Sparks's catalogue of Blue Book
unknowns) and the skeptic literature are not yet linked case by case; they come in when a case is promoted to an event.

## 1947

- **Entries.** The listing has 104 case entries for 1947 (PDF pp. 2-4: June, July, and August to December on one
  page); it has no "not cases" list for the year. Three are information-only (the "Madeline Merchant File (INFO)" line,
  Condon, Oregon, typed "Info Only", and Oakland, California, with a handwritten "(INFO ONLY)" and no typed
  evaluation). 104 light reports and 98 evaluation analyses; six entries carry no evaluation (three Newfoundland
  folder entries, Morristown, Oakland and the "File" line).
- **Coverage.** The Air Force's yearly count for 1947 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 122 reports and 12
  unidentified. The 104 case entries are about 85% of 122 (101 without the three information-only entries, about 83%).
  NARA's copy numbers the entries 1 to 107 with the note "no file 24", so the gap to 122 is not a gap in the file
  numbers; it is open (`oq-bb-listing-vs-official-count` asks the same of 1952).
- **Evaluations as written:** "Other (...)" 25, astronomical 22, insufficient data 20, balloon 13, unidentified 9,
  aircraft 6, birds 2, "Info Only" 1, none 6. The 9 unidentified are fewer than the 12 of the fact sheet; all 9 are on
  the Gross list of cases left unexplained, which has 9 for 1947 (`oq-bb-1947-unidentified-lists`).
- **File numbers.** 95 light reports carry a Blue Book file number and a roll pointer (rolls 1 and 2). 35 were read in
  NARA's margin and agree with a count of case entries between two numbered cases on the Gross list; 60 rest on the
  margin reading alone and may be off by one entry (one of them, Montgomery, Alabama, with a day that differs, below). The
  margin of the June entries is partly hidden by the film edge, so eight June entries carry no file number. The
  margin also shows an entry with no separate number (the second of the Nova Scotia and Newfoundland lines).
- **Where NARA's copy differs.** The typed June line for Montgomery, Alabama, reads day 20; NARA's copy has a handwritten
  28 and an arrow moving the line to after Illinois, where file 15 sits. The record keeps the typed day. Handwritten
  additions with no typed counterpart (St. Louis, Missouri, 11 August, file 78, "None"; an entry in early December
  that cannot be read, file 103; Nairobi, East Africa, file 70) are not added as light records. The August
  evaluation for Weaver, South Dakota is typed "UNIDENTIFIED", struck through, with "Birds" written beside it; the
  record gives "Birds".
- **Privacy.** Names in the observer column were not transcribed; 75 records say "a named private observer".

Entries that match existing events: Mt. Ranier, Washington, 24 June (Kenneth Arnold), evaluated "Other (MIRAGE)"
(`evt-arnold-mount-rainier-1947-06`); Maury Island, Washington, "Late June", "Other (HOAX)"
(`evt-maury-island-1947-06-21`); Hungary, June, case missing, insufficient data (`evt-hungary-silver-balls-1947-06`);
Portland, Oregon, 4 July, three entries "Insufficient Data" and one area entry "Other (Chaff)"
(`evt-portland-oregon-1947-07-04`). The unidentified entries are Portland, Oregon (24 June), South Brookville, Maine
(3 July), Emmett, Idaho (4 July), Fairfield-Suisun AFB (6 July), Muroc AFB (8 July), Hamilton Field (29 July),
Oswego, Oregon (3 September), Dodgeville, Wisconsin (October) and Phoenix (14 October). There is no entry for
Roswell in the listing.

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

## 1958

- **Entries.** The listing has 720 entries under its 1958 headings (PDF pp. 179-199): 617 case entries and 103
  "additional reported sightings (not cases)". In all, 720 light reports and 617 evaluation analyses (the not-case
  entries carry no evaluation). The scan has one page for each of May, June, November and December; August and
  September have two or three. The December page is the last of the 1947-1958 listing.
- **Coverage.** The Air Force's yearly count for 1958 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 627 reports and 10
  unidentified. The 617 case entries are about 98% of 627 (720 entries with the not-case ones, about 115%).
- **Evaluations as written** (case entries): astronomical 224, insufficient data 111, aircraft 102, "Other (...)" 86,
  balloon 55, satellite 18 (13 name Sputnik III), unidentified 11, two or more evaluations 8, other wording 2
  (`Anode`, `Magnetometer`).
- **Unidentified.** 11 entries are typed "unidentified" in the clean scan; the fact sheet gives 10. One of the 11, Panama
  Canal Zone, 9-11 March, is amended in NARA's copy: "Insufficient Data" is entered as the first evaluation, a second
  line is struck through, and some handwriting is not legible. Without it the count is 10
  (`oq-bb-1958-unidentified-lists`). Ten of the 11 are on the Gross list of cases left unexplained: Healdsburg,
  California (14 March), Lynchburg, Virginia (14 April), Bohol Island, Philippines (9 May), Pueblo, Colorado (14 June), Fort
  Bragg, North Carolina (20 June), Warren, Michigan (17 August), Wheelus AFB, Tripoli (1 September), Stroudsburg,
  Pennsylvania (2 October), Lock Raven Dam, Maryland (27 October) and Minot, North Dakota (3 November). The Gross list's
  eleventh 1958 line, Corsica, Pennsylvania ("Mar 26 or 27", file 6317), has a file number that falls in 1959 and is not in
  the 1958 listing.
- **File numbers.** 605 case reports carry a Blue Book file number, from 5588 to 6219, on rolls 31-34
  (`doc-nara-t1206-roll-31` to `-34`): 84 were read in NARA's margin and agree with a count between two numbered cases
  on the Gross list, 3 rest on that count alone, 518 on the margin reading alone (these may be off by one entry). 33
  January numbers (5588-5620) are legible only on an enlarged crop; the margin writes the December entry for the East
  Coast of the U.S., 13-14 December, as 6219 between 6204 and 6205, and Lock Raven Dam as 6148 after 6137. Twelve case
  entries have none (a mark on the film, a faded margin or a hidden digit). Not-case lists carry one number for a whole group, which is
  not copied to the records.
- **Days.** The clean scan gives a day for 597 of the 617 case entries; for three more (and for Alsea, Oregon, 10 March, whose first digit is lost) it is taken from NARA's copy. Date cells that hold a
  month word, a season, or a mark that is not a number ("DR13", "?0") leave the entry dated to its month.
- **Not added.** NARA's copy has handwritten additions to the not-case lists (and struck typed lines) that are not in the
  clean scan; they have no light record.
- **Privacy.** Names in the observer column were not transcribed; 384 records say "a named private observer".

Entries that match existing events, with the evaluation in the listing: Trinidad Island, 16 January, observer column
"(PHOTOS)", "Other (HOAX)", file 5634 (`evt-trindade-island-1958-01-16`; the event has its own record-card document
and the Air Force's wording is the listing's, not a finding here).

Entries without an event that stand out: the ten unidentified above, several with radar or air-visual lines; Sheffield Lake,
Ohio, 21 September, evaluated "Other (LIGHT REFLECTION)"; the Panama Canal Zone entry; Wheelus AFB, Tripoli (1
September, unidentified); 17 Uruguay entries from an observer group (CIOVI); and a run of
Sputnik III entries from July to October.

## 1959

- **Entries.** The listing has 449 entries under its 1959 headings (PDF pp. 2-14 of the 1959-1965 listing,
  `doc-usaf-bb-case-listing-1959-1965`): 390 case entries and 59 "additional reported sightings (not cases)". In all, 449
  light reports and 391 evaluation analyses (the not-case entries carry no evaluation; one extra analysis covers an entry
  with two evaluation lines). Three entries run over two typed lines (Brookville and Indianapolis, 8 January; Eagle
  Springs and Plymouth, North Carolina, 10 January; Loring AFB, 22-23 October) and are one record each; NARA's copy
  gives two further lines under Loring, Maine, no file number of their own ("SEE LORING").
- **Coverage.** The Air Force's yearly count for 1959 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 390 reports and 12
  unidentified. The listing has 390 case entries, the same number (100%); 449 with the not-case ones.
- **Evaluations as written** (case entries): astronomical 141, "Other (...)" 72, insufficient data 67, aircraft 63,
  balloon 32, unidentified 12, two or more evaluations 2, other wording 1.
- **Unidentified.** 12 entries are typed "unidentified", the same number as the fact sheet: Corsica, Pennsylvania (26 or 27
  March), Edmonton, Alberta (18 June), Patuxent River, Maryland (30 June), Irondequoit, New York (25 July; the
  evaluation is blacked out in NARA's copy), Goose AFB, Labrador (10 August), Gills Rock, Wisconsin and Bunker Hill AFB,
  Indiana (both 13 September), Telephone Ridge, Oregon (October, no day printed), the Philippines (4 October), Lincoln,
  Nebraska (6 October), Plainville, Kansas (19 October) and south of Crystal Springs, Mississippi (18 November). All 12
  are on the Gross list of cases left unexplained (file numbers 6317 to 6600); the Gross list's Corsica line, which the
  1958 section notes, belongs here.
- **File numbers.** 369 case and not-case reports carry a Blue Book file number, from 6221 to 6617, on rolls 35-37
  (`doc-nara-t1206-roll-35` to `-37`): 61 were read in NARA's margin and agree with a count between two numbered cases on
  the Gross list, 1 rests on that count alone, 307 on the margin reading alone (these may be off by one entry). Twenty-one
  entries have none: in February the numbers overwrite the typed dates and several last digits are blotted, and the
  Coburn, Virginia entry is written "6287a&b" ("separate folder"), which is not copied as a number. Not-case lists carry
  one number for a whole group, which is not copied to the records.
- **Days.** The clean scan gives a day for all but the entries whose date cell holds a month word or two months
  ("Jun/Jul", "Oct"); 28 reports are dated to their month. Where the two readings of a day differ (11 entries), the clean
  scan was checked on the image: for Meridian, Mississippi it reads 16 June, NARA's margin copy 15.
- **Privacy.** Names in the observer column were not transcribed; 251 records say "a named private observer".

Entries that match existing events: New Guinea, June or July, astronomical ("Astro (BODIES)"), file 6411, is the listing
line for the Boianai sighting (`evt-boianai-new-guinea-1959-06-26`, the light record is not yet linked to the event).

Entries without an event that stand out: the twelve unidentified above; the two Coburn,
Virginia entries (February, "Other (MISINTERPRETATION)", and August, "Other (HOAX)", each marked as a separate folder in
NARA's copy); Elko, Nevada, 12 October (photo and visual lines, evaluated "Other (HOAX)" and "Psychological Causes");
Frick Park, Pittsburgh, 15 September (a physical specimen noted, "Other (HOAX)"); and a Toledo, Ohio entry of mid-
September evaluated "Other (FILM FLAW)".

## 1963

- **Entries.** The listing has 621 entries under its 1963 headings (PDF pp. 76-94 of the 1959-1965 listing,
  `doc-usaf-bb-case-listing-1959-1965`): 394 case entries and 227 "additional reported sightings (not cases)", mostly
  news clippings. In all, 621 light reports and 394 evaluation analyses (the not-case entries carry no evaluation).
- **Coverage.** The Air Force's yearly count for 1963 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 399 reports and 14
  unidentified. The 394 case entries are about 99% of 399.
- **Evaluations as written** (case entries): astronomical 84, satellite 79, aircraft 72, insufficient data 58,
  "Other (...)" 56, balloon 27, unidentified 14, two or more evaluations 4.
- **Unidentified.** 14 entries are typed "unidentified", the same number as the fact sheet: New Plymouth, New Zealand
  (18 May), Pequannock, New Jersey (22 May), Middletown, New York (June, no day printed), the Indian Ocean (15 June),
  Glen Ellyn, Illinois (1 July), Warrenville, Illinois (11 August), St. Galen, Switzerland (13-14 August), Susanville,
  California (14 September), Vandalia, Ohio (15 September), Bedford, Ohio (4 October), Meridian, Idaho (23 October),
  Cupar Fife, Scotland (24 October), McMinnville, Oregon (11 December) and the Pacific at 40.00 N 175.54 W
  (16 December). All 14 are on the Gross list of cases left unexplained (file numbers 8360 to 8654).
- **File numbers.** 385 case reports carry a Blue Book file number, on rolls 47-49 (`doc-nara-t1206-roll-47` to
  `-49`): 47 were read in NARA's margin and agree with a count between two numbered cases on the Gross list, 309 rest on
  the margin reading alone (these may be off by one entry), 2 were read beside a faded line, 4 have one digit supplied
  from the numbers that follow, and 23 November numbers are computed. For November, NARA's margin writes 85.. and
  repeats August's numbers; October ends and December begins in the 86.. range, so the records give 86.. and say so.
- **Days.** Where the clean scan shows no day, or only part of one, and NARA's copy does, the day is taken from NARA's
  copy and the record says so. 42 reports are dated to their month.
- **Privacy.** Names in the observer column were not transcribed; 304 records say "a named private observer".

One entry matches an existing event: Conde, Bahia, Brazil, 8 November, evaluated "Other (HOAX)"
(`evt-bahia-brazil-1963-11`, which holds the broadcast item and the diplomatic and press accounts; the evaluation is the
listing's wording, not a finding here).

Entries without an event that stand out: the 14 unidentified above; Fairfield, Illinois, 5-7 August (a folder with four
numbered evaluations); Oxford, Maine, 4 September, "Other (HOLE IN GROUND)"; Fairfield, Illinois, 29 October,
"Other (ROCK)"; and France, 6-7 December, a radar and physical specimen entry evaluated "Other (RADAR REFLECTOR)".
