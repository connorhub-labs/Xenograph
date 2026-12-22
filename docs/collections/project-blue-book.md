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
| Documents | 93 | 84 located, 5 verified_ocr, 3 verified, 1 secondary_only |
| Events | 55 | 6 stubs, 49 compiled |
| Analyses | 12124 | 3 different authors |
| Reports | 14917 |  |
| Conflicts | 0 |  |
| Open questions | 32 |  |
| Timeline entries | 0 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## Sources the light records rest on

| Record | What it is | How it was read |
|---|---|---|
| `doc-usaf-bb-case-listing-1947-1958` | The Air Force's typed case listing (date, location, observer, evaluation), clean scan from The Black Vault's "From the Desks of Project Blue Book" papers | Page images, transcribed by a model (Claude Haiku), spot-checked on the images |
| `doc-nara-1976-t1206-roll-1-index` | NARA's 1976 roll 1 index: the roll table and a copy of the same listing with observer names blacked out and file numbers written in the margin | Page images; the margin numbers transcribed by a model and checked as below |
| `doc-usaf-bb-case-listing-1959-1965` | The same typed listing for 1959 to 1965 | Page images, transcribed by a model, spot-checked on the images |
| `doc-usaf-bb-case-listing-1966-1969` | The same listing for 1966 to 1969 | Page images, transcribed by a model (Claude Haiku), spot-checked on the images |
| `doc-nara-t1206-roll-07`, `-08` | The microfilm rolls holding the 1950 case files (files 619-858) | Pointers only |
| `doc-nicap-berliner-bluebook-unknowns-list` | A UFO researcher's catalogue of unidentified cases | 1952 date and place headings only; cross-check |
| `doc-nara-t1206-roll-09` ... `-17` | The microfilm rolls holding the 1952 case files | Pointers only |
| `doc-nara-t1206-roll-17` ... `-20` | The microfilm rolls holding the 1953 case files (roll 17 also holds late 1952) | Pointers only |
| `doc-nara-t1206-roll-20` ... `-22` | The microfilm rolls holding the 1954 case files (roll 20 also holds late 1953, roll 22 early 1955) | Pointers only |
| `doc-nara-t1206-roll-22` ... `-24` | The microfilm rolls holding the 1955 case files (roll 22 also holds late 1954, roll 24 early 1956) | Pointers only |
| `doc-nara-t1206-roll-24` ... `-27` | The microfilm rolls holding the 1956 case files (roll 24 also holds late 1955, roll 27 early 1957) | Pointers only |
| `doc-nara-t1206-roll-27` ... `-31` | The microfilm rolls holding the 1957 case files (roll 27 also holds late 1956, roll 31 early 1958) | Pointers only |
| `doc-nara-t1206-roll-31` ... `-34` | The microfilm rolls holding the 1958 case files (roll 31 also holds late 1957, roll 34 early 1959) | Pointers only |
| `doc-nara-t1206-roll-41` ... `-44` | The microfilm rolls holding the 1961 case files | Pointers only |
| `doc-nara-t1206-roll-44` ... `-47` | The microfilm rolls holding the 1962 case files (rolls 44 and 47 also hold late 1961 and early 1963) | Pointers only |
| `doc-nara-t1206-roll-47` ... `-49` | The microfilm rolls holding the 1963 case files (roll 47 also holds late 1962, roll 49 early 1964) | Pointers only |
| `doc-nara-t1206-roll-49` ... `-53` | The microfilm rolls holding the 1964 case files (roll 49 also holds late 1963, roll 53 early 1965) | Pointers only |
| `doc-nara-t1206-roll-59` ... `-67` | The microfilm rolls holding the 1966 case files (roll 59 also holds late 1965) | Pointers only |
| `doc-nara-t1206-roll-68` ... `-77` | The microfilm rolls holding the 1967 case files (roll 77 also holds early 1968) | Pointers only |
| `doc-nara-t1206-roll-78` ... `-82` | With roll 77, the microfilm rolls holding the 1968 case files (roll 82 also holds early 1969) | Pointers only |
| `doc-nara-t1206-roll-82` ... `-84` | The microfilm rolls holding the 1969 case files (roll 82 also holds late 1968) | Pointers only |
| `doc-usaf-bb-sightings-statistics-1947-1969` | Air Force yearly lists and tables, including a 1953 list of unidentified cases | PDF pp. 18-20 only, page images; cross-check |
| `doc-patrickgross-2015-bluebook-unknowns-list` | A secondary list of the cases Blue Book left unexplained (case number, date, place) | Cross-check only |

Source mix for this collection so far: official (the listing, NARA's index, the fact sheet) and one secondary
compilation (Gross). The UFO-research side (NICAP, APRO, CUFOS catalogues, Brad Sparks's catalogue of Blue Book
unknowns) and the skeptic literature are not yet linked case by case; they come in when a case is promoted to an event.

## 1947

- **Entries.** The listing has 104 case entries for 1947 (PDF pp. 2-4: June, July, and August to December on one
  page); it has no "not cases" list for the year. Three are information-only (the "Madeline Merchant File (INFO)" line,
  Condon, Oregon, typed "Info Only", and Oakland, California, with a handwritten "(INFO ONLY)" and no typed
  evaluation). 104 typed entries and 98 evaluation analyses; six entries carry no evaluation (three Newfoundland
  folder entries, Morristown, Oakland and the "File" line).
- **Coverage.** The Air Force's yearly count for 1947 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 122 reports and 12
  unidentified. With three handwritten entries that are only on NARA's copy (below), 107 entries are known, about 88% of
  122 (104 without the three information-only entries, about 85%). NARA's margin numbers run 1 to 107 with the note "no
  file 24"; no entry numbered 108 was found before the 1948 numbering starts at 109. The other 15 cannot be identified
  from the listing (`oq-bb-1947-listing-vs-official-count`). No official monthly figure for 1947 was available.
- **Evaluations as written** (104 typed entries): "Other (...)" 25, astronomical 22, insufficient data 20, balloon 13,
  unidentified 9, aircraft 6, birds 2, "Info Only" 1, none 6. The three handwritten entries carry no evaluation (one reads
  "None"). The 9 unidentified are fewer than the 12 of the fact sheet; all 9 are on the Gross list, which has 9 for 1947.
  Don Berliner's compilation (`doc-nicap-berliner-bluebook-unknowns-list`) has ten for 1947, including 9 July (Meridian, Idaho) and
  10 July (Harmon Field, Newfoundland), which the listing evaluates "Balloon" and "Astro (Meteor)", and not the 24 June
  Portland entry (`oq-bb-1947-unidentified-lists`).
- **File numbers.** 95 light reports carry a Blue Book file number and a roll pointer (rolls 1 and 2). 35 were read in
  NARA's margin and agree with a count of case entries between two numbered cases on the Gross list; 60 rest on the
  margin reading alone and may be off by one entry (one of them, Montgomery, Alabama, with a day that differs, below). The
  margin of the June entries is partly hidden by the film edge, so eight June entries carry no file number. The
  margin also shows an entry with no separate number (the second of the Nova Scotia and Newfoundland lines).
- **Where NARA's copy differs.** The typed June line for Montgomery, Alabama, reads day 20; NARA's copy has a handwritten
  28 and an arrow moving the line to after Illinois, where file 15 sits. The record keeps the typed day. Handwritten
  additions with no typed counterpart (St. Louis, Missouri, 11 August, file 78, "None"; a December entry
  that cannot be read, file 103; Nairobi, East Africa, file 70) have light records with no evaluation analysis. The August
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

## 1948

- **Entries.** The listing has 172 entries under its 1948 headings (PDF pp. 5-9, in five date blocks), all typed as
  cases; there is no "not cases" list. They include information-only lines, news-clipping lines, rows with no place
  printed and a seven-line "Kirtland AFB, New Mexico fireball folder (December 1948)" block. From July the listing also
  prints an incident number; it is kept in the transcription but is not the file number. NARA's copy has one handwritten
  addition at the foot of the July-August page (Columbus, South Carolina, file 202, day 5, month not stated) that is not
  in the clean scan; it has its own light record, without an evaluation because that cell is not legible. In all, 173
  light reports and 155 evaluation analyses.
- **Coverage.** The Air Force's yearly count for 1948 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 156 reports and 7
  unidentified. The 173 entries are 111% of 156, so this year the listing holds more entries than the count. Which
  entries the count left out is not known (`oq-bb-1948-listing-vs-official-count`). The Condon Report's monthly table
  starts in 1950, so there is no official 1948 month-by-month figure to compare. Entries by listing heading: January 15,
  February 6, March 8, April 11, May 10, June 8, July 28, August 10, September 7, October 25, November 19, December 25,
  and the handwritten Columbus line (month not stated).
- **Evaluations as written** (172 entries): astronomical 58, "Other (...)" 29, balloon 21, "A/C" (aircraft) 20,
  insufficient data 19, none printed 17, unidentified 7, two numbered evaluations 1.
- **Unidentified.** The listing's 7 unidentified entries equal the fact sheet's 7, and all 7 are on both the Gross list
  and the Berliner list of cases left unexplained: Holloman AFB (5 April), Indianapolis (29 and 31 July), Marion,
  Virginia (July-August), San Pablo (23 September), Kyushu, Japan (15 October) and Fairfield-Suisun AFB (3 December).
- **File numbers.** Every number from 109 to 271 appears on NARA's copy (1947 ends at 107, 1949 starts at 272). 169
  light reports carry one (T1206 rolls 2 and 3), the seven Kirtland fireball entries sharing 271. Godman (136) and
  Fargo, 1 October (234) are numbered out of date order; both are marked as folders. Four entries have no number:
  Antarctic, Longmont, San Acacia Dam and a December line with no date or place. Number 108 is written on no line seen;
  it may belong to the Antarctic entry, which comes first in 1948 and is marked not in folder (inference). The
  September-October page is smudged at the margin, so its hundreds digit is inferred. The November and December numbers
  were re-checked on the page image, which moved 21 records up by one and removed the number from the blank December
  line. Each record says how its number was read.
- **Days.** Days were compared between the clean scan and NARA's copy on every page; six differ (Rouen and Smyrna print
  no day in the scan, Belmont's printed day is unclear, and Antarctic, Warren and a "1 Nov" line show only a year or
  month word) and the scan's printed value is kept. One day the transcription got wrong (Fargo, 24 October) was corrected from the images.
- **Privacy.** Names in the observer column were not transcribed; 106 records say "a named private observer".

Entries that match existing events: Godman, Kentucky, 7 January, balloon (`evt-mantell-kentucky-1948-01-07`);
Alabama, 24 July, typed "Fireball" (`evt-montgomery-alabama-1948-07-24`); Fargo, 1 October, "1. Balloon, 2. Astro
(Jupiter)" (`evt-fargo-gorman-1948-10-01`); Dayton-Indianapolis, 14 October (`evt-dayton-indianapolis-1948-10-14`); Kyushu, 15 October, unidentified
(`evt-fukuoka-japan-1948-10-15`); the Kirtland fireball folder (`evt-sandia-base-1948`, `evt-aztec-new-mexico-1948`).
Unidentified entries with no event yet: Holloman AFB, the two Indianapolis entries, Marion, San Pablo and
Fairfield-Suisun.

## 1949

- **Entries.** The listing has 346 case entries for 1949 (PDF pp. 10-23, January to December) and, besides them, 5
  "additional reported sightings (not cases)": the two January lines (a fireball schedule and a newspaper clipping, one
  file number between them in NARA's copy) and three in June. NARA's copy also has two handwritten not-case lines that
  the clean scan lacks (Las Cruces, 20 August, and Hollywood, November, marked "INFO"); they are added from that copy
  alone. In all, 352 light reports and 275 evaluation analyses. The 71 case entries with no evaluation are mostly those
  marked "no cards" (58) or "case missing" (6).
- **Coverage.** The Air Force's yearly count for 1949 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 186 reports and 22
  unidentified. The listing has more case entries than that count (346, or 186% of it), so for this year the count and
  the listing do not appear to measure the same thing. One 12 August entry is struck through by hand in NARA's copy, 58
  entries are typed "no cards" or "cards missing" and 9 are marked "case missing" (3 of them by hand in NARA's copy
  only). Leaving all of these out would still give 278 entries, 92 more than the count, so the difference is not
  explained (`oq-bb-1949-listing-vs-official-count`). A month-by-month comparison is not possible: the Condon Report's
  monthly table of reports received starts in January 1950.
- **File numbers accounted for.** The numbers run from 272 to 618 on rolls 4-7 (1948 ends at 271, 1950 starts at 619).
  All 347 are on an entry: 341 case entries and 6 numbers on "not cases" lines (287, 450-452, 536, 618). Five further case
  entries have no number (Rogue River, Bend, 24 May; West Newport Beach, 12 August; Payerne, 13 October; Dayton, 23
  October; Garden City, 24 October). There are no unused or suffixed numbers.

| 1949 | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Year |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Case entries | 15 | 13 | 27 | 40 | 43 | 40 | 48 | 36 | 24 | 31 | 13 | 16 | 346 |
| Evaluated unidentified | 2 | 0 | 1 | 4 | 4 | 0 | 2 | 0 | 0 | 0 | 0 | 0 | 13 |
| No evaluation | 2 | 2 | 0 | 0 | 1 | 0 | 0 | 1 | 14 | 29 | 9 | 13 | 71 |
- **Evaluations as written** (case entries): astronomical 86, aircraft 65, "Other (...)" 49, balloon 31, insufficient
  data 20, unidentified 13, two numbered evaluations 10, "probable" other 1, none 71.
- **Unidentified.** 13 entries are evaluated "unidentified", nine fewer than the fact sheet's 22. Eleven are on the Gross
  list of cases left unexplained; the other two (Dillon, Montana, 3 April, marked "case missing", and Merced,
  California, 4 April) are not. Don Berliner's list for the Fund for UFO Research
  (`doc-nicap-berliner-bluebook-unknowns-list`) has 13 entries for 1949, the same sightings as the listing's 13. Neither
  list, the clean scan or NARA's handwriting points to the other nine of the 22.
- **File numbers.** 343 reports carry a Blue Book file number. 74 were read in NARA's margin and agree with a count
  between two numbered cases on the Gross list, 18 rest on that count alone, and 251 on the margin reading alone (they
  may be off by one entry). On NARA's page for 20-30 April the margin is cut off at the page edge and only the first two
  digits show, so those 16 numbers (352-367) are counted from the neighbouring pages and two Gross numbers. The
  unnumbered NARA lines are left without one.
- **Days.** NARA's copy has no date column on its September page and several days in June are blotted, so only the clean
  scan gives them; three smudged days in the scan are taken from NARA's copy and the records say so.
- **Privacy.** Names in the observer column were not transcribed; 247 records say "a named private observer".

Entries that match existing events or stubs, with the evaluation in the listing: Arroyo (the place is Arrey), New Mexico, 24 April,
unidentified (`evt-arrey-new-mexico-1949-04-24`, now compiled); Catalina Island, 28 April, insufficient data
(`evt-catalina-island-1949-04-28`); Glendale, California, 17 June, aircraft (`evt-california-1949-06-17`, matched by date
and state only); Las Cruces, 20 August, a not-case line with no evaluation (`evt-las-cruces-new-mexico-1949-08-20`). The
Longview, Washington stub is dated 8 July; the listing has Longview on 3 July (balloon), so the two are not linked.

Entries without an event that stand out: unidentified entries at Killeen Base, Camp Hood, Texas
(17-18 March) and Fort Bliss (5 May); two unidentified entries at Tucson on 28 April and 9 May; Southern Oregon,
27 May, and Mount Hood, Oregon, 30 July, unidentified; Mountain Home, Idaho, 24 July, unidentified; Moses Lake AFB, 21
May, with radar and visual lines both "aircraft"; Delta, California, 4 April, a physical specimen evaluated as a
ballast ring from a balloon; and Lebec, California, 5 September, with photographs and two numbered evaluations.

## 1950

- **Entries.** The listing has 244 case entries under its 1950 headings (PDF pp. 24-29 of the clean scan): 27 marked
  information only (newspaper clippings, bulletin items, nearly all without an evaluation) and 217 others. It also has
  11 "additional reported sightings (not cases)" for March. NARA's copy adds two handwritten lines that are not on the
  clean scan: Birmingham, 17 March (file 699, a not-case line), and London, Ontario, summer 1950 (file 729B, no observer or
  evaluation). In all, 256 light reports and 214 evaluation analyses. Entries printed under one brace (Knoxville radar and
  visual entries of 12-16 October, three observers at Wright-Patterson AFB on 8 March, two at Pope AFB on 15 October) are
  one record each with numbered evaluations.
- **Handwritten insertions.** Two lines written between typed rows have their own margin number on NARA's copy and are now
  records: Camp Carson, Colorado, spring 1950 (file 648, "Insufficient Da", cut off at the page edge) and Kirtland AFB, 18
  March (file 667, "Balloon"). Reading each as a separate entry, not a note on the row beside it, rests on that number.
- **Coverage.** The Air Force's yearly count for 1950 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 210 reports and 27
  unidentified. The 217 entries not marked information only are about 103% of 210. Every file number from 619 to 859 is on
  NARA's copy, with 729A, 729B, 803A and 849A; 1949 ends at 618 and 1951 starts at 860. 252 reports carry a number: 82 were
  read in NARA's margin and agree with a count between two numbered cases on the Gross list, 136 rest on the margin reading
  alone and may be off by one entry, and 34 were read on enlarged crops of the page images. Four information-only entries
  have no readable number of their own (two April lines with overwritten numbers, Montrose and Keating Summit).
- **Month by month.** The Condon Report's table of reports Blue Book received each month (Sect. V, ch. 2, Table 1) also
  totals 210. The listing's entries not marked information only, then the margin-number count described in
  `oq-bb-1950-listing-vs-official-count`, compare with it as follows. That count rule is inferred, not stated by the Air Force.

| Month | Listing entries | Margin-number count | Condon Table 1 |
|---|---|---|---|
| Jan | 16 | 15 | 15 |
| Feb | 18 | 13 | 13 |
| Mar | 43 | 40 | 41 |
| Apr | 17 | 17 | 17 |
| May | 8 | 8 | 8 |
| Jun | 11 | 9 | 9 |
| Jul | 21 | 21 | 21 |
| Aug | 21 | 21 | 21 |
| Sep | 19 | 19 | 19 |
| Oct | 13 | 17 | 17 |
| Nov | 14 | 14 | 14 |
| Dec | 16 | 16 | 15 |
| Total | 217 | 210 | 210 |

- **Evaluations as written** (the 217 entries not marked information only): astronomical 63, aircraft 41, "Other (...)" 29,
  includes unidentified 27, insufficient data 27, balloon (or birds) 24, other wording 3, none 3.
- **Unidentified.** 27 entries have "unidentified" as the evaluation or as one of several, the same number as the fact
  sheet gives. All 26 cases on the Gross list are matched (24 by file number; Bermuda, 24 August, and Knoxville, 12-16
  October, by hand). The one not on that list is Teaticket, Massachusetts, 5 February (file 635). One entry is typed
  "UNIDENTIFIE D" in the listing.
- **Days.** 25 entries print no day; one handwritten line has its day (6 January) read from the clean scan. Where NARA's
  copy and the scan differ on a day, the scan is used.
- **Privacy.** Names in the observer column were not transcribed; 193 records say "a named private observer".

Entries that match existing events: Great Falls, 15 August, "A/C" in the listing with a "folder" note, handwritten in
NARA's copy as held in a separate folder (`evt-montana-film-1950`); McMinnville, 11 May, an "Info" entry
(`evt-mcminnville-oregon-1950-05-11`). Existing 1950 events with no matching listing entry by date and place:
Farmington (17 March), Flagstaff (20 May), Goshen (27 April), El Indio (6 December).

Entries that stand out: Knoxville, 12-16 October (a radar entry and four visual entries, one unidentified); Kit Carson,
Colorado, 20 September (unidentified); Roswell, New Mexico, 17 September (aircraft); the 1-3 March Knoxville radar entry
with ground returns and aircraft.

## 1951

- **Entries.** The listing and NARA's copy give 178 entries for 1951: 170 typed or handwritten lines on PDF pp. 30-34,
  three more handwritten December lines on p. 34 that NARA's copy shows struck through (Hanover, Phoenix and Robinson,
  Illinois), and five handwritten lines that only NARA's copy has (Los Alamos, 12 January; Holloman, 16 February; Rodeo,
  19 February; Pine Bluff, March; Ernest Harmon AFB, 19-24 December). Eleven are marked information only. There is no
  "not cases" list for the year. In all, 178 light reports and 174 evaluation analyses (four entries have no evaluation).
- **File numbers.** The year runs from 860 to 1031 (1950 ends at 859, 1952 starts at 1032). Of those 172 numbers, 170
  are on entries; 909 is noted in the margin as not used and 978 does not appear. 170 reports carry a number and a roll
  pointer (rolls 8 and 9): 57 were read in NARA's margin and agree with a count between two numbered Gross cases, and
  113 rest on the margin reading alone and may be off by one entry. Eight entries have no number, among them Lubbock, 25
  August, whose number is overwritten. The clean scan and NARA's copy disagree on a few days (Sioux City, Marion, Goose
  AFB and others); NARA's reading is used where the scan has none.
- **Coverage.** The Air Force's yearly count for 1951 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 169 reports and 22
  unidentified, and Table 1 of the Condon report (Sect. V, ch. 2; reports received each month) also adds to 169.
  Without the 11 information-only lines and the struck Robinson line there are 166:

| Month | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Counted here | 24 | 15 | 13 | 6 | 6 | 6 | 10 | 18 | 15 | 24 | 16 | 13 |
| Condon table | 25 | 18 | 13 | 6 | 5 | 6 | 10 | 18 | 16 | 24 | 16 | 12 |

  The difference of three is not explained, and no missing item can be named (`oq-bb-1951-listing-vs-official-count`).
  NARA's separate Washington-area list has no 1951 entries.
- **Evaluations as written:** astronomical 37, insufficient data 36, "Other (...)" 29, aircraft and other wording 25,
  balloon 24, unidentified 21, two numbered evaluations 2 (one of them "1. UNIDENTIFIED | 2. Balloon"), none 4.
- **Unidentified.** 22 entries have "unidentified" as the evaluation or as one of several, the same number as the fact
  sheet gives. All 21 cases on the Gross list for 1951 correspond to entries here (18 by file number; Gross dates Andrews
  AFB, 18 November, and Mankato, 24 November, in December and gives 925 for Niagara Falls where NARA's margin reads 928;
  Goose AFB differs by a day). The 22nd is Chinnampo, 10 March. Berliner's list has 23: these 22 and Artesia, New Mexico,
  16 January, which the listing marks case missing and evaluates as insufficient data.
- **Privacy.** The observer column names private people in about 80 entries; the names were never transcribed.

The 1953 official row (509 reports, 42 unidentified; the 490 entries not marked INFO are about 96%) is read from the
saved fact sheet and is no longer a gap.

Entries that stand out (none has an event or stub yet): Fort Monmouth, New Jersey, 10-11 September (a radar entry with
two numbered evaluations, balloon and anomalous propagation); Niagara Falls, 31 May, and Albuquerque, 25 August
(folder entry), both "unidentified"; the "Project Twinkle" entries at Los Alamos, Albuquerque, Holloman and Corona
(cards missing); and the 26 February pair at Durban and Ladd AFB, both "unidentified".

## 1952

1952 was the pilot year and the busiest year Blue Book had.

- **Entries.** There are 1,263 case entries and 91 entries for reported sightings not counted as cases: 1,354 light
  reports (one of them the existing hand-built O'Hare report, `bluebook-1952-06-29-ohare`) and 1,177 evaluation
  analyses. Most come from the typed listing (1,227 case entries and 88 not-case lines in the Black Vault scan). NARA's
  copy adds a "Washington D.C. and surrounding area" list (30 lines, 3 of them without a file number) and a few lines
  that the scan lacks: Springfield and vicinity (23-24 July), Iran (25 July, information only), Port Huron (29 July,
  typed), Lorain, Ohio (6 August), a case off Greenland at 77N (29 August, "unidentified"), the Canal Zone
  (25 November) and three not-case lines (Little Fort, British Columbia; Moulay Bouselham; Skylight Mountain,
  Arkansas). The Washington list types evaluations beside 14 of its lines; they are carried as analyses.
- **Coverage.** The Air Force's yearly count for 1952 is 1,501 reports and 303 unidentified. The case entries are
  84% of 1,501 (90% with the not-case entries). Three lines of the Washington list (files 1660, 1661, 1662) point at
  files that also have a line in the main listing, so the distinct count is a little lower.
- **File numbers.** The margin numbers run from 1032 to 2310 and every one is accounted for (one of 2101 and 2102 has no
  legible entry), so the 238 short cannot be tied to unused numbers. It is not explained
  (`oq-bb-1952-listing-vs-official-count`).
- **By month**, against the Condon Report's table of reports received (`doc-condon-1968-scientific-study-ufos`, Sec. V
  ch. 2, Table 1; the months add to 1,503, the printed total is 1,501):

| Month | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Case entries | 14 | 18 | 23 | 84 | 71 | 129 | 407 | 242 | 114 | 58 | 53 | 50 |
| Received | 15 | 17 | 23 | 82 | 79 | 148 | 536 | 326 | 124 | 61 | 50 | 42 |

- **Evaluations as written.** 214 entries are "unidentified" (one is a second line for file 1661), 89 fewer than 303.
  The Gross list and the Berliner catalogue (`doc-nicap-berliner-bluebook-unknowns-list`) each give 208 for 1952.
- **Privacy.** The observer column names private people in hundreds of entries. Those names were never transcribed: the
  records say "a named private observer".

Cases from 1952 that already have events (and whose listing entries are matched in the collection): Washington, D.C.,
July 1952 (`evt-washington-dc-1952-07`), Tremonton (`evt-tremonton-film-1952-07-02`), Flatwoods
(`evt-flatwoods-west-virginia-1952-09-12`), O'Hare (`evt-ohare-tower-sighting-1951`), and the stubs for Newport News,
Haneda, Yaak, Bellefontaine, Presque Isle, Odessa, Catalina Island and Barra da Tijuca.

## 1953

- **Entries.** The listing has 536 entries under its 1953 headings (PDF pp. 81-97), and NARA's copy adds four
  handwritten ones under July that are not in the Black Vault scan (files 2613, 2628, 2635 and 2655; none has an
  evaluation, and 2635 and 2655 are marked information only). Of the 540, 50 are marked "(INFO)" (items such as
  bulletin or newsletter notes, nearly all without an evaluation) and 490 are others. Three entries that run over two
  place names are one record each. There is no "not cases" list for the year. In all, 540 light reports and 490
  evaluation analyses.
- **Coverage.** The Air Force's yearly count for 1953 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 509 reports and 42
  unidentified. The 490 entries not marked INFO are about 96% of 509.
- **File numbers.** The year's numbers run from 2311 to 2851 (1952 ends at 2310; 1954 follows). 537 reports carry one.
  Three entries have none of their own (the Cherry Point and Nevada information lines, and Stockton, bracketed with
  Pittsburg under 2425). The other four numbers are 2788 (marked "NO 2788" in the margin), 2828 (skipped), and 2698 and
  2699, written below the August list beside blacked-out marks with no date, place or evaluation; no record is made for
  those two. 153 numbers were read in NARA's margin and agree with a count between two numbered cases on the Gross
  list; the others rest on the margin reading alone and may be off by one entry (2791 is overwritten and read from its
  place in the run).
- **By month.** Condon Report Table 1 (Sect. V ch. 2, reports received per month; its months add to 508, its total
  reads 509) against the entries not marked INFO:

  | Month | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Condon Table 1 | 67 | 91 | 70 | 24 | 25 | 32 | 41 | 35 | 22 | 37 | 35 | 29 |
  | Our entries, not INFO | 63 | 85 | 66 | 23 | 25 | 31 | 40 | 35 | 21 | 37 | 35 | 29 |
  | Our entries, INFO | 2 | 5 | 2 | 1 | 1 | 1 | 3 | 7 | 6 | 7 | 10 | 5 |

  The shortfall is not explained. The short months hold most of the entries with two or more evaluations, so the Air
  Force may have counted some of those more than once (an inference; the figures do not match exactly)
  (`oq-bb-1953-listing-vs-official-count`).
- **Evaluations as written** (the 490 entries not marked INFO): astronomical 156, insufficient data 78, balloon 75,
  aircraft 68, "Other (...)" 50, includes unidentified 42, two or more other evaluations 14, other wording 4, none 3.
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
  marked "(INFO)" and 482 are not, and 17 "additional reported sightings (not cases)". NARA's copy adds one handwritten
  case line that the typed copy lacks (Amarillo, Texas, 30 June, file 3081, no evaluation). In all, 541 light reports and
  483 evaluation analyses (the INFO entries have no evaluation; of the not-case entries one has).
- **Coverage.** The Air Force's yearly count for 1954 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 487 reports and 46
  unidentified. The 483 case entries not marked INFO are about 99% of 487. The remaining four are not identified
  (`oq-bb-1954-listing-vs-official-count`).
- **By month** (our case entries not marked INFO / reports received per month in Table 1 of Section V, chapter 2 of the
  Condon Report, `doc-condon-1968-scientific-study-ufos`): January 34/36, February 21/20, March 30/34, April 33/34,
  May 35/34, June 55/51, July 60/60, August 43/43, September 47/48, October 50/51, November 46/46, December 29/30. The
  two count different things, so the monthly differences do not identify missing entries.
- **File numbers by month** (NARA margin): January 2852-2892 (2867 and 2868 each written twice), February 2893-2918,
  2919 not used on either page, March 2920-2950, April 2951-2985, May 2986-3024, June 3025-3081, July 3082-3144, August
  3145-3192, September 3193-3240 (one A-suffix, 3225b), October 3241-3290 with not-case entries 3291-3298, November
  3299-3342 and 3346 (3343-3345 and 3347 not seen), December 3348-3376 with not-case entries 3377-3380. Seven lines
  carry no number of their own. The November not-case entries are on a page of NARA's copy that was not filmed or not
  in the copy consulted, so their numbers are not known.
- **Evaluations as written** (those 482 entries): astronomical 134, insufficient data 100, aircraft 79, balloon 62,
  "Other (...)" 53, includes unidentified 46, two or more other evaluations 7, other wording 1.
- **Unidentified.** 46 entries have "unidentified" as the evaluation or as one of several, the same number as the fact
  sheet gives. 41 are matched to the Gross list by date and place. For Chicago and Texarkana the listing has 8 April
  and 8 June where Gross has 9, so those two are not linked. Don Berliner's list of unexplained cases (NICAP web copy,
  http://www.nicap.org/bluebook/unknowns.htm) has 46 entries for 1954 that correspond to the listing's 46 by date and
  place (for the 11 August Pacific Ocean entry it names Yoron Jima).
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

- **Entries.** The 1955 headings of the listing (PDF pp. 113-130) and four entries found only as handwritten lines in
  NARA's copy (PDF pp. 127, 134 and 137: files 3576, 3836, 3837 and 3842) give 531 records: 493 case entries and 38
  "additional reported sightings (not cases)". Sixteen entries typed over two to four place lines under one file number
  or brace are one record each. In all, 531 light reports and 502 evaluation analyses (492 for the case entries, 10 for
  not-case entries that carry a wording). Six not-case entries on PDF p. 123 have no printed heading and are filed under
  August, the month written by hand on the page.
- **Coverage.** The Air Force's yearly count for 1955 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 545 reports and 24
  unidentified. The 493 case entries are about 90% of 545 (531 entries with the not-case ones, about 97%). The
  difference is not explained (`oq-bb-1955-listing-vs-official-count`).
- **By month** (listing by month of sighting; the official figure is reports received each month, Condon Report Table 1,
  whose printed months add to 540, not 545):

  | Month | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Sum |
  |---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
  | Case entries | 30 | 31 | 40 | 32 | 54 | 39 | 61 | 53 | 50 | 49 | 29 | 25 | 493 |
  | With not-case | 33 | 35 | 47 | 34 | 56 | 42 | 62 | 59 | 52 | 54 | 30 | 27 | 531 |
  | Official | 30 | 34 | 41 | 33 | 54 | 48 | 63 | 68 | 57 | 55 | 32 | 25 | 540 |

- **Evaluations as written** (case entries): aircraft 114, astronomical 113, insufficient data 93, balloon 82,
  "Other (...)" 61, unidentified 20, two or more evaluations 8; the handwritten line for file 3836 reads "meteor" and
  the one for 3837 has none.
- **Unidentified.** 20 entries are evaluated "unidentified", four fewer than the fact sheet's 24
  (`oq-bb-1955-unidentified-lists`). All 20 are on the Gross list; for Iceland in August the day is unreadable in the
  listing, and the match rests on the place and the file number 3699.
- **File numbers.** 483 reports carry a Blue Book file number, from 3381 to 3898, on rolls 22-24
  (`doc-nara-t1206-roll-22` to `-24`): 89 were read in NARA's margin and agree with a count between two numbered cases
  on the Gross list, 370 rest on the margin reading alone (these may be off by one entry), and in 24 October numbers a
  mark on the film hides the second digit, which is supplied from the page's number range. Typed not-case entries carry
  none. The year's numbers run to 3900; 3732-3734 and 3737 are on no filmed page that was found.
- **Not added.** NARA's struck-out lines under March repeat entries typed on the not-case pages, and its handwritten
  copies of three October not-case lines (files 3838-3840; one dates Medicine Bow Peak 4 November where the typed line
  has 6 October) were not entered twice.
- **Privacy.** Names in the observer column or beside entries were not transcribed; 376 records say "a named private
  observer" or mark the observer's name as left out.

Entries that match existing events or stubs, with the evaluation in the listing: Avalon, Catalina Island, 15 March,
"Astro (METEOR)" (`evt-california-1955-03-15`). Hopkinsville, Kentucky, 21-22 August,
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
  unidentified. The 638 case entries are about 95% of 670, which leaves 32. The 670 equals the 1956 row of the Condon
  Report's Table 1 (`doc-condon-1968-scientific-study-ufos`, Sect. V ch. 2), which counts reports *received* each month
  from Air Force bases and the public. That is a different unit from a dated case entry.
- **File numbers, 3901 to 4579.** All 679 are accounted for on NARA's copy (PDF pp. 140-160; January 1957 opens with
  4580 on p. 161).

| What | Numbers | Case entries |
|---|---|---|
| Case entries with a plain number | 637 | 637 |
| Not-case entries numbered one by one: 3940-3949, 3990-4000, 4039-4044 | 27 | 0 |
| Blocks of "additional reported sightings (not cases)", one number a block | 15 | 0 |
| 4038b (Honolulu, 5 March), the first not-case entry of March | suffix | 0 |
| Cadillac, Michigan, July, no number and no day (p. 148) | none | 1 |
| Total | 679 | 638 |

  The not-case blocks are 4078, 4120, 4163, 4201, 4237, 4278, 4320, 4360, 4395, 4433, 4462, 4487, 4518, 4544 and 4579.
  The margin numbers were checked by eye on the page images; the 1957 listing starts at 4580.
- **Month by month.**

| 1956 | Case entries | Official (received) | Official minus entries | Not-case entries |
|---|---|---|---|---|
| January | 39 | 43 | 4 | 10 |
| February | 40 | 46 | 6 | 11 |
| March | 38 | 44 | 6 | 7 |
| April | 33 | 39 | 6 | 12 |
| May | 41 | 46 | 5 | 6 |
| June | 42 | 43 | 1 | 6 |
| July | 73 | 72 | -1 | 15 |
| August | 120 | 123 | 3 | 28 |
| September | 71 | 71 | 0 | 24 |
| October | 52 | 53 | 1 | 11 |
| November | 55 | 56 | 1 | 17 |
| December | 34 | 34 | 0 | 6 |
| Year | 638 | 670 | 32 | 153 |

- **Still unmatched.** June to December differ by one or three at most; 27 of the 32 fall in January to May. Adding the
  not-case entries overshoots those months, and counting numbered evaluations or the "ten reports" style notes does not
  reproduce them either. A late or early receipt date could move a report between months, which is an inference only.
  No single missing entry can be named from the listing. See `oq-bb-1956-listing-vs-official-count`.
- **Evaluations as written** (case entries): astronomical 208, aircraft 130, insufficient data 121, balloon 85,
  "Other (...)" 55, unidentified 11, two or more evaluations 6, other wording 2, none or not legible 20.
- **Unidentified.** 11 entries are typed "unidentified" (`oq-bb-1956-unidentified-lists`). Ten of them are on the Gross
  list. The eleventh, Wheelus AB, Libya, 18 October, is struck through in NARA's copy with a handwritten "Other (...)"
  above it. The Gross list also has file 4270, near Quartzsite, Arizona, whose evaluation cannot be read on the film (a
  grey block about as long as the word "UNIDENTIFIED", which is an inference, not a reading). Berliner's list
  (`doc-nicap-berliner-bluebook-unknowns-list`) gives the same 11 for 1956 as the Gross list. Listing and lists together
  name 12; the other two of the official 14 were not found.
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

- **Entries.** The listing has 1,161 entries for 1957 (PDF pp. 147-178, and one handwritten line on NARA's copy): 987
  case entries and 174 "additional reported sightings (not cases)". In all, 1,161 light reports and 986 evaluation
  analyses (the not-case entries and one case entry have no evaluation). November has 357 of the case entries.
- **Coverage.** The Air Force's yearly count for 1957 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 1,006 reports and 14
  unidentified. The 987 case entries are about 98% of 1,006, which leaves 19. The Condon Report's Table 1
  (`doc-condon-1968-scientific-study-ufos`, Sect. V ch. 2) gives the same 1,006 as reports *received* each month
  (`oq-bb-1957-listing-vs-official-count`).
- **File numbers, 4580 to 5587.** All 1,008 have a place on NARA's copy (PDF pp. 161-190). December 1956 ends with
  4579 (p. 160 of the same copy) and January 1958 starts with 5588 (p. 191).

| What | Numbers | Case entries |
|---|---|---|
| Case entries with one number each (below: eleven with a margin that is hard to read or out of order) | 978 | 978 |
| One entry with two numbers: Edwards AFB, 2 May (4715 and 4750) | 2 | 1 |
| One entry with a range: Minot, 30 November (5443 to 5444) | 2 | 1 |
| Case entries with no number of their own | 0 | 7 |
| Lists of sightings that were not cases, one number each | 26 | 0 |
| Total | 1,008 | 987 |

  The 26 not-case list numbers are 4608, 4636, 4674, 4713, 4749, 4785, 4821, 4857, 4895, 4927, 4955, 4986, 5027,
  5063, 5089, 5119, 5215, 5261, 5304, 5354, 5404, 5451, 5488, 5526, 5555 and 5587. The seven entries without a number
  are East Nassau, New York (February, bracketed as one case with the entry before), USSR, 8 March (noted "Not in
  File"), Red Oak, Georgia (October, one number bracketed with the previous row), Mindanao, 28 October (noted
  missing), Brazil (November) and two at Kirtland AFB, 4 November (the last three marked "case missing"). The ten
  numbers hard to read, placed by their neighbors, are 4755, 4851, 4877, 4878, 4879, 4884, 5120, 5168, 5506 and 5522.
  The eleventh: the margin writes 4643 beside Blaisdell, North Dakota, where 4637 would fall, and again further down
  that page; taking the first as 4637 is an inference.
- **Month by month.** "Numbers" counts every file number of the month, not-case list numbers included; a month is
  taken to start at the first number under its heading.

| Month | Official | Case entries | Official minus entries | Numbers | Official minus numbers |
|---|---|---|---|---|---|
| January | 27 | 28 | -1 | 29 | -2 |
| February | 29 | 28 | 1 | 28 | 1 |
| March | 39 | 38 | 1 | 38 | 1 |
| April | 39 | 38 | 1 | 39 | 0 |
| May | 38 | 36 | 2 | 38 | 0 |
| June | 35 | 33 | 2 | 34 | 1 |
| July | 70 | 70 | 0 | 72 | -2 |
| August | 70 | 68 | 2 | 70 | 0 |
| September | 59 | 57 | 2 | 59 | 0 |
| October | 103 | 102 | 1 | 103 | 0 |
| November | 361 | 357 | 4 | 362 | -1 |
| December | 136 | 132 | 4 | 136 | 0 |
| Year | 1,006 | 987 | 19 | 1,008 | -2 |

- **The shortfall of 19.** No missing case can be named: the number run shows no case without an entry. The closeness
  of the official months to the number counts suggests that the official figure counts file numbers, including those
  of the not-case lists. This is an inference, not a documented counting rule, and it does not match to the unit.
- **Evaluations as written** (case entries): astronomical 326, aircraft 210, insufficient data 191, balloon 113,
  "Other (...)" 110, two or more evaluations 19, unidentified 14, other wording 3, none 1.
- **Unidentified.** 14 entries, the same number as the fact sheet, and all 14 match the Gross list by file number, date
  and place: Ringgold, Louisiana (25 April); Milan, Italy (12 June); Longmont, Colorado (27 July); Cleveland, Ohio and
  Oldsmar, Florida (29 July); Kadena AFB, Okinawa (20 September); Seattle (8 October); Boerne, Texas and Radium Springs,
  New Mexico (6 November); Merrick, New York (8 November); Robins AFB, Georgia (26 November); New Orleans (30 November);
  Col Anahuac, Mexico (13 December); Fruita, Colorado (17 December).
- **File numbers on the records.** 964 case reports carry a Blue Book file number, from 4580 to 5586, on rolls 27-31:
  34 were read in NARA's margin and agree with a count between two numbered cases on the Gross list, 2 rest on that
  count alone, 928 on the margin reading alone (these may be off by one entry). Not-case lists carry one number for a
  whole group, which is not copied to the records.
- **Days.** The clean scan hides or cuts a number of date cells; where NARA's copy shows the day, it is taken from there
  and the record says so (76 records). Entries with no usable day are dated to the month of their heading.
- **Handwritten on NARA's copy only.** A not-case line for Calhoun, Georgia, 15 November, is not in the Black Vault
  scan (`bluebook-1957-11-15-calhoun-georgia`). A handwritten line under 6 November (number 5215: Massachusetts,
  California, New Jersey, Canada, Indiana, "Sputnik") appears to sum up a typed not-case list that the scan has entry
  by entry, and has no record of its own.
- **Privacy.** Names in the observer column were not transcribed; 662 records say "a named private observer".

Entries that match existing events or stubs, with the evaluation in the listing: Levelland, 2-3 November, "Other (BALL
LIGHTNING)" (`evt-levelland-texas-1957-11-02`); White Sands, 3 November, "Astro (MOON/VENUS)"
(`evt-new-mexico-1957-11-13`); Kearney, 5 November, "Other (HOAX)" (`evt-kearney-nebraska-1957-11-05`); Teheran, 23
October, "Other (CONTRAILS)" (`evt-iran-1957-10-23`); and a not-case line for Ubatuba Beach in early September
(`evt-brazil-magnesium-fragments`). The Dallas-Fort Worth entry of 17 July, observer "Military (Vis & RADAR)", evaluated
"Aircraft", is taken to belong to the RB-47 case (`evt-rb47-1957-07-17`) on date, place and observer category; its case
file has not been compared.

Linked despite a one-day date difference: Edwards AFB, 2 May, "Balloon (PHOTO)", taken to belong to `evt-edwards-afb-california-1957-05-03` (McDonald dates it 3 May; see `cf-edwards57-date`).

Linked despite a two-day date difference: Scotia, Nebraska, 5 November, evaluated "Other (UNRELIABLE REPORT)", taken to belong to `evt-scotia-nebraska-1957-11-03` (see `cf-scotia57-date`).

Close but not linked, because the date or detail differs: a
not-case line for Amarillo on 3 November (the stub has 2 November).

Entries without an event that stand out: the 14 unidentified above; radar and visual entries with two evaluations, such
as Montauk and Benson (20 September), Mildenhall, England (19 October) and Parkersburg, West Virginia (11 December); a
single entry for 21 reports across the United States on 6 November, evaluated "Astro (AURORA)". The November entries
have not been reviewed case by case.

## 1958

- **Entries.** The listing has 721 entries under its 1958 headings (PDF pp. 179-199): 618 case entries and 103
  "additional reported sightings (not cases)". In all, 721 light reports and 618 evaluation analyses (the not-case
  entries carry no evaluation). The scan has one page for each of May, June, November and December; August and
  September have two or three. The December page is the last of the 1947-1958 listing. One case entry is typed under
  1-13 October 1958 with a date cell of 13-31 March 1959 (Black Sea, Turkey, "Other (CHAFF)").
- **Coverage.** The Air Force's yearly count for 1958 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 627 reports and 10
  unidentified. The 618 case entries are 9 fewer (721 entries with the not-case ones).
- **The difference of 9.** Condon Report Table 1 (printed p. 861) gives reports received per month. In eight months
  the case entries equal the table's figure (January 61, May 40, June 36, July 63, August 84, October 63, November 33,
  December 37). The other four are short by the number of extra numbered evaluation lines in that month: February 38 of
  41 (three entries with two), March 46 of 47 (the Panama entry), April 56 of 57 (Ottawa, Ohio), September 61 of 65 (San
  Antonio, Montana and the Dakotas, Darwood, Andrews AFB). This points to the official figure counting such lines as
  reports; no source read here says so. Two limits: the page prints 53 for October, but the row only reaches its own
  total of 627 with 63; and the September match needs the Montana entry (three evaluations) to count twice. No missing
  case can be named (`oq-bb-1958-listing-vs-official-count`). The same rule closes March and May 1959, but July 1959
  has 2 case entries more than the table.
- **Evaluations as written** (case entries): astronomical 224, insufficient data 111, aircraft 102, "Other (...)" 87,
  balloon 55, satellite 18 (13 name Sputnik III), unidentified 11, two or more evaluations 8, other wording 2
  (`Anode`, `Magnetometer`).
- **Unidentified.** 11 entries are typed "unidentified" in the clean scan; the fact sheet gives 10. One of the 11, Panama
  Canal Zone, 9-11 March, is amended in NARA's copy: "Insufficient Data" is entered as the first evaluation, a second
  line is struck through, and some handwriting is not legible. Without it the count is 10
  (`oq-bb-1958-unidentified-lists`). Don
  Berliner's list (`doc-nicap-berliner-bluebook-unknowns-list`) has ten 1958 entries, the other ten. Ten of the 11 are also on
  the Gross list of cases left unexplained: Healdsburg, California (14 March), Lynchburg, Virginia (14 April), Bohol Island, Philippines (9 May), Pueblo, Colorado (14 June), Fort
  Bragg, North Carolina (20 June), Warren, Michigan (17 August), Wheelus AFB, Tripoli (1 September), Stroudsburg,
  Pennsylvania (2 October), Lock Raven Dam, Maryland (27 October) and Minot, North Dakota (3 November). The Gross list's
  eleventh 1958 line, Corsica, Pennsylvania ("Mar 26 or 27", file 6317), has a file number that falls in 1959 and is not in
  the 1958 listing.
- **File numbers.** The year's run is 5588 to 6219, on rolls 31-34 (`doc-nara-t1206-roll-31` to `-34`); 1957 ends with
  a not-case group at 5587, and 6220 stands beside the first line of the January 1959 page. Of the 632 numbers, 604 are
  on case reports, 18 more are one number each for a whole not-case list (a nineteenth, 5835, is shared with a case),
  and 10 have no entry beside them: 5872, 5909 (struck through), 5919, 5950, 5959, 6081, 6083, 6084, 6183 and 6218.
  Several of these fall where a neighbouring entry's number is overwritten or cut off. Fourteen case reports carry no
  number. Most numbers rest on the margin reading alone and may be off by one entry; 33 January numbers (5588-5620) are
  legible only on an enlarged crop; the margin writes the December entry for the East Coast of the U.S. as 6219 between
  6204 and 6205, and Lock Raven Dam as 6148 after 6137. Not-case numbers are not copied to the records.
- **Days.** The clean scan gives a day for 597 of the 618 case entries; for three more (and for Alsea, Oregon, 10 March, whose first digit is lost) it is taken from NARA's copy. Date cells that hold a
  month word, a season, or a mark that is not a number ("DR13", "?0") leave the entry dated to its month. The Black Sea entry
  keeps both its date cell and its page heading, as a conflicting value.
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
  unidentified. The listing has 390 case lines, the same number; 449 with the not-case ones. The Condon Report's Table 1
  (`doc-condon-1968-scientific-study-ufos`, Sect. V ch. 2), which counts reports *received* each month, also sums to 390.
- **By month** (case lines / Table 1): January 34/34, February 33/33, March 33/34, April 26/26, May 28/29, June 34/34,
  July 42/40, August 37/37, September 40/40, October 47/47, November 26/26, December 10/10. The March, May and July
  differences are not explained.
- **File numbers, 6220 to 6617.** 1958 ends at 6219 and January 1960 opens with 6618. The 398 numbers are 387 on
  numbered case lines, 10 on not-case groups (6254, 6320, 6347, 6376, 6410, 6455, 6532, 6557, 6606, 6617) and one unused
  (6434, marked "no 6434" on NARA's copy). Three case lines have no number of their own (the second Antigo and Madison,
  Wisconsin line, marked "one case" by hand, and two lines under Loring, Maine), so the match of 390 with 390 holds line
  for line; counted by number it is 387, or 390 with the letter parts of Coburn (6287a&b) and Duluth (6321a,b,c). The
  Air Force's counting unit is not stated (`oq-bb-1959-listing-vs-official-count`). No handwritten entry absent from the
  typed listing was seen on NARA's pages 209-221.
- **Evaluations as written** (case entries): astronomical 141, "Other (...)" 72, insufficient data 67, aircraft 63,
  balloon 32, unidentified 12, two or more evaluations 2, other wording 1.
- **Unidentified.** 12 entries are typed "unidentified", the same number as the fact sheet: Corsica, Pennsylvania (26 or 27
  March), Edmonton, Alberta (18 June), Patuxent River, Maryland (30 June), Irondequoit, New York (25 July; the
  evaluation is blacked out in NARA's copy), Goose AFB, Labrador (10 August), Gills Rock, Wisconsin and Bunker Hill AFB,
  Indiana (both 13 September), Telephone Ridge, Oregon (October, no day printed), the Philippines (4 October), Lincoln,
  Nebraska (6 October), Plainville, Kansas (19 October) and south of Crystal Springs, Mississippi (18 November). All 12
  are on the Gross and Berliner lists of cases left unexplained (file numbers 6317 to 6600); the Gross list's Corsica line, which the
  1958 section notes, belongs here.
- **File numbers.** 370 case and not-case reports carry a Blue Book file number, from 6221 to 6617, on rolls 35-37
  (`doc-nara-t1206-roll-35` to `-37`): 61 were read in NARA's margin and agree with a count between two numbered cases on
  the Gross list, 3 rest on a count alone, 306 on the margin reading alone (these may be off by one entry). Twenty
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

## 1960

- **Entries.** 681 light reports and 552 evaluation analyses: 552 case entries and 129 "additional reported sightings
  (not cases)", which carry no evaluation. 680 are typed under the listing's 1960 headings (PDF pp. 15-34 of the
  1959-1965 part, `doc-usaf-bb-case-listing-1959-1965`); one, Emmett, Idaho (June-July), is written by hand on NARA's
  copy only.
- **Coverage.** The Air Force's yearly count for 1960 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 557 reports and 14
  unidentified. The 552 case entries are 99% of 557. The Condon Report's table of reports received by month
  (`doc-condon-1968-scientific-study-ufos`, Sect. V ch. 2, Table 1) also totals 557:

| 1960 | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Case entries | 23 | 23 | 25 | 39 | 40 | 45 | 59 | 60 | 105 | 52 | 31 | 50 | 552 |
| Condon Table 1 | 23 | 23 | 25 | 39 | 40 | 44 | 59 | 60 | 106 | 54 | 33 | 51 | 557 |
| Difference | 0 | 0 | 0 | 0 | 0 | +1 | 0 | 0 | -1 | -2 | -2 | -1 | -5 |

  Seven months agree exactly. The shortfall of September-December is not explained: no further line is typed or
  written on NARA's copy of these pages, and no 1960 entry was found under the December 1959 or January 1961 headings
  of that copy (their case entries, 10 and 47, equal the Condon table's figures). Eight entries carry two evaluations
  and may have been counted differently; that does not fit June, and nothing read says so
  (`oq-bb-1960-listing-vs-official-count`).
- **Evaluations as written** (case entries): astronomical 229, insufficient data 105, "Other (...)" 83, aircraft 61,
  satellite 31 (ten name Echo I), balloon 22, unidentified 13, two evaluations 8. The Air Force's table by category
  (`doc-usaf-bb-sightings-statistics-1947-1969`, PDF p. 65) gives astronomical 235, aircraft 66, balloon 22,
  insufficient data 105, other 94, satellite 21, unidentified 14; its categories are not the listing's wording.
- **Unidentified.** The Air Force's separate 1960 list (statistics PDF p. 35) has 14 cases, all with a record here:
  Rome, New York (27 February), Dubuque, Iowa (4 March), Indianapolis, Indiana (23 March), Dalton, Massachusetts (25
  March), La Camp, Louisiana (12 April), Richards-Gebaur AB, Missouri (17 April), Shelby, Montana (25 April), St Louis,
  Missouri (19-21 July), Wichita, Kansas (23 August), Crete, Illinois (29 August), Ridgecrest, California (10
  September), Mount Kisco, New York (5 October), Chula Vista, California (27 November) and a place south of Kyushu,
  Japan (29 November). The case listing types 13 of them "unidentified" (the same 13 as on the Gross list); it types
  Dalton, file 6684, "Other (ICE)", and the separate list notes an ice fall of unknown source. The Gross list gives
  file 6691 for Indianapolis; NARA's margin gives 6681, which follows 6680 (Hawaiian Islands, 22 March), the first case
  the roll table puts on roll 38.
- **File numbers.** 549 case reports carry a Blue Book file number, on rolls 37-41 (`doc-nara-t1206-roll-37` to
  `-41`). The run from 6618 to 7188 is accounted for: 549 case entries, 19 numbers each given to a month's or
  half-month's not-case list (not copied to those records), and three used by no line (6716; 7066, marked "NO 7066";
  7122). Three case entries have no number (Sea of Japan, 22 January; Saratoga Springs, 12 April, blotted; Mexico, 18
  September). 50 numbers were read in the margin and agree with a count between two numbered cases on the Gross list,
  23 were read again at higher resolution, and 476 rest on the first margin reading alone (these may be off by one
  entry). Red Bluff (6909) and Hartford (6977) are written out of listing order. December 1959 ends at 6617 and January
  1961 starts at 7189.
- **Days.** The clean scan gives a day for most entries; 21 typed entries and the handwritten one have only a month
  word (or a season) in the date cell and are dated to the month. Where the two readings of a day differed they were
  checked on the page images (pp. 15, 16, 30, 32, 33): the clean-scan reading was right in all but two cases (one
  not-case day, and 21 January, which is read from NARA's copy).
- **Privacy.** Names in the observer column were not transcribed.

Entries that match existing events, with the evaluation in the listing: Hollywood, California, 5-6 February (a not-case
entry with "NICAP Report" as source, so no Air Force evaluation; `evt-hollywood-california-1960-02-05`) and Red Bluff
Area, California, 12-20 August, "Other (INVERSION)", file 6909 (`evt-red-bluff-california-1960`; the Air Force wording
is the listing's, not a finding here).

Entries without an event that stand out: the 14 unidentified above; Ridgecrest, California, 10 September (a handwritten
"film (photos)" note in NARA's copy); Guam, 29 September, whose first of two evaluations is "Other (ANOMALOUS PROP)";
Sweetwater, South Carolina, 12 October, and Hendersonville, Kentucky, 17 November, both with a physical specimen noted
in the observer or evaluation column; and the run of Echo I satellite entries.

## 1961

- **Entries.** The listing has 720 entries under its 1961 headings (PDF pp. 35-56 of the 1959-1965 part,
  `doc-usaf-bb-case-listing-1959-1965`): 573 case entries and 147 "additional reported sightings (not cases)". NARA's copy
  adds one entry handwritten between two typed lines (Westboro, Massachusetts, 18 June, file 7462, no evaluation of its
  own). In all, 721 light reports (574 case entries) and 573 evaluation analyses (the not-case entries and the
  handwritten entry carry no evaluation). Each month has two pages except April, November and December (one each) and
  July (three: the not-case table runs onto a page of its own). NARA's copy splits some months differently (October is
  1-14 and 16-31 there).
- **Coverage.** The Air Force's yearly count for 1961 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 591 reports and 13
  unidentified. The 574 case entries are about 97% of 591 (721 entries with the not-case ones, about 122%). The 17 fewer
  are not identified (`oq-bb-1961-listing-vs-official-count`).
- **By month.** The Condon Report's Table 1 (`doc-condon-1968-scientific-study-ufos`, Sect. V ch. 2) counts reports
  *received* each month; our columns count sightings, so the two are not the same measure.

| 1961 | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Year |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Case entries | 47 | 58 | 46 | 31 | 57 | 45 | 69 | 62 | 59 | 40 | 40 | 20 | 574 |
| Reports received (Condon Table 1) | 47 | 61 | 49 | 31 | 60 | 45 | 71 | 63 | 62 | 41 | 40 | 21 | 591 |
| Difference | 0 | -3 | -3 | 0 | -3 | 0 | -2 | -1 | -3 | -1 | 0 | -1 | -17 |
- **Evaluations as written** (case entries): astronomical 196, insufficient data 115, aircraft 70, satellite 70, "Other
  (...)" 64, balloon 34, two numbered evaluations 11 (none containing "unidentified"), unidentified 11, two numbered
  evaluations one of which is "unidentified" 2.
- **Unidentified.** 13 case entries have "unidentified" as the evaluation or as one of two, the same number as the fact
  sheet gives. Eleven are plain: Bark River, Michigan (27 February), 35.50N 125.40W in the Pacific (24 April), Tyndall AFB,
  Florida (22 May), Miyako Jima, Japan (2 June), Copemish, Michigan (7 July), Springfield, Ohio (11 July), Houston, Texas
  (20 July, an airline observer with ground radar), Kansas City, Kansas (12 August), Oldtown, Florida (21 November),
  Sioux City, Iowa (23 November) and Washington, D.C. (13 December). Two carry it as a second evaluation: Kemah, Texas
  ("Spring": spider web, then unidentified) and N of Tonopah, Nevada (24 September: Jupiter, then unidentified). The Gross
  list has 12 for the year; all 12 are matched to the listing, Tonopah is the one it lacks. A NICAP web copy of Don
  Berliner's list of unexplained cases, consulted for 1961, has the same 12 and notes the Kemah case file as missing.
- **File numbers.** 564 case reports carry a Blue Book file number (rolls 41-44 of the microfilm,
  `doc-nara-t1206-roll-41` to `-44`). NARA's margin runs from 7189 to 7769 and every number is accounted for: 559 numbers
  go to case entries (7237 also to a bracket of not-case entries), 20 only to not-case brackets, and 7569 and 7719 are
  noted as unused. The margin writes 7275 to 7277 twice and gives 7498 and 7499 suffixes a and b. Ten case entries have
  no number (31 July Fundamori and nine marked as missing); a tenth marked entry, Las Vegas, 6 August, has number 7565.
  The twelve numbers on the Gross list agree with the margin. A second reading on enlarged page images supplied 58
  numbers that the first reading could not make out, among them the whole 16-28 February page.
- **Days.** The clean scan gives a legible day for most entries. Where a date cell is smudged ("2?", "1?") the day is
  taken from NARA's copy and the record says so (eight entries), and 36 reports have no day printed and are dated to
  their month. The days of a sample of five pages (April, July, August, plus the two read earlier) were compared with
  the page images and agree.
- **Privacy.** Names in the observer column were not transcribed; 333 records say "a named private observer".

Entries that match existing events, with the evaluation in the listing: Lincoln, New Hampshire, 20 September, two
evaluations both "Insufficient Data", file 7641 (`evt-hill-new-hampshire-1961-09-19`; the entry is the listing's wording
and not a finding about that event); North Concord AFS, Vermont, 19 September, "Balloon", file 7640
(`evt-north-concord-vermont-1961-09-19`); Salt Lake City, 2 October, "Astro (SUN DOG)", file 7666
(`evt-salt-lake-city-utah-1961-10-03`). The Admiralty Bay (Antarctica) event of 16 March has no entry in the listing.

Entries without an event that stand out: the thirteen unidentified above; Temple, Texas, with three entries (June, 19 June and
28 June, the last "Other (INCONSISTENT DATA)"); RAF Upper Heyford, England, 10 March, "Astro (MARS)" then "Other (WEATHER
RETURNS)"; 70 "Satellite" evaluations; and many mid-Pacific coordinate entries from military observers.

## 1962

- **Entries.** The listing has 622 entries under its 1962 headings (PDF pp. 57-75 of the 1959-1965 listing,
  `doc-usaf-bb-case-listing-1959-1965`): 468 case entries and 154 "additional reported sightings (not cases)". Two of the
  case entries, Mackenzie Bay (31 March) and Sheffield, England (March), are written by hand on NARA's copy and are not
  on the scan. In all, 622 light reports and 468 evaluation analyses (the not-case entries carry no evaluation).
- **Coverage.** The Air Force's yearly count for 1962 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 474 reports and 15
  unidentified. The 468 case entries are about 99% of 474.
- **By month.** The Condon Report's Table 1 (`doc-condon-1968-scientific-study-ufos`, Sect. V ch. 2) counts reports
  received each month:

| 1962 | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Year |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Case entries in the listing | 26 | 24 | 23 | 48 | 44 | 31 | 65 | 51 | 56 | 43 | 34 | 23 | 468 |
| Reports received (Condon Table 1) | 26 | 24 | 21 | 48 | 44 | 36 | 65 | 52 | 57 | 44 | 34 | 23 | 474 |

- **The difference.** NARA's file numbers run from 7770 (the first 1962 entry; 7769 is the December 1961 not-case group)
  to 8252 (the December 1962 not-case group; January 1963 begins at 8253) with no gap: 464 on case entries and 19 on
  not-case groups. Four case entries have no number of their own. Two of them, Westfield (26 March) and Palmer (27 March),
  repeat the day and place of May cases 7930 and 7931, and March without them matches Table 1; reading them as second
  typings of the May cases is an inference, and their records are kept. The listing would then hold 466 cases, 8 short.
  Typed second evaluations account for as many as 5 in June (Columbus, Georgia has four; Beloit and Richmond two each)
  and 1 in August (Liberal) if each was counted as a report, which is also an inference (April's West Manchester entry
  has two and April already agrees, unless the Eureka line is left out). One report in September and one in October have
  no such lead (`oq-bb-1962-listing-vs-official-count`). No January 1963 or December 1961 page of NARA's copy carries a
  1962 case.
- **Evaluations as written** (case entries): astronomical 132, insufficient data 92, satellite 77, aircraft 67, "Other
  (...)" 62, balloon 18, unidentified 16, two or more evaluations 4.
- **Unidentified.** 16 entries have "unidentified" as the evaluation or as one of two (`oq-bb-1962-unidentified-lists`).
  The 15 that carry a file number match the Gross list of cases left unexplained: Kotzebue, Alaska (25 February), Salem,
  New York (1 March), Ramstein AFB, Germany and Naperville, Illinois (26 March), Wurtland, Kentucky (4 April),
  Westfield, Massachusetts (26 May), Palmer, Alaska (27 May), Indianapolis (21 June), Richmond, Virginia (30 June-1 July,
  also "Satellite"), Metuchen, New Jersey (19 July), Ocean Springs, Mississippi (30 July), Bermuda (18 August; Gross
  gives the 19th), off Biloxi, Mississippi (21 September), Farmington, Utah (23 October) and Tampa, Florida (17 November).
  The sixteenth is the March line for Westfield with no file number; without it the count is the fact sheet's 15. Berliner's
  list (`doc-nicap-berliner-bluebook-unknowns-list`) puts Westfield under 26 March with the note "May 26?", gives Bayhead,
  New Jersey for 19 July where the listing has Metuchen, and has no Palmer entry.
- **File numbers.** 464 case reports carry a Blue Book file number, from 7770 to 8251, on rolls 44-47
  (`doc-nara-t1206-roll-44` to `-47`): 39 were read in NARA's margin and agree with a count between two numbered cases
  on the Gross list, 425 rest on the margin reading alone (these may be off by one entry). Four have none: the March
  Westfield and Palmer lines (not numbered on the page), Eureka, Utah (19 April, its number repeats one in May) and a
  USSR entry of May marked missing. Not-case lists carry one number for a whole group, which is not copied to the records.
- **Days.** Where the clean scan shows no legible day and NARA's copy does, the day is taken from NARA's copy and the
  record says so; this includes Lynn, Massachusetts (17 January) and Kirksville, Missouri (22 January), where a mark
  covers part of the number.
- **Privacy.** Names in the observer column were not transcribed; the records say "a named private observer".

Entries without an event that stand out: the fifteen numbered unidentified above; the West Manchester, Ohio entry of
April ("Other (ROCK)" and "Other (HOAX)"); and the Eureka, Utah entry of 19 April, "Astro (METEOR)", marked on NARA's
copy as kept in a separate folder. The Mercury MA-8 flight's observations of 3 October are separate records and no line
of this listing is linked to them.

## 1963

- **Entries.** The listing has 621 entries under its 1963 headings (PDF pp. 76-94 of the 1959-1965 listing,
  `doc-usaf-bb-case-listing-1959-1965`): 394 case entries and 227 "additional reported sightings (not cases)", mostly
  news clippings. In all, 621 light reports and 394 evaluation analyses (the not-case entries carry no evaluation).
- **Coverage.** The Air Force's yearly count for 1963 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 399 reports and 14
  unidentified. The 394 case entries are about 99% of 399. NARA's file numbers for the year run from 8253 to 8660 with
  no case number left over, and no handwritten-only case entry is on NARA's pages, so the five-report difference cannot be
  tied to particular cases (`oq-bb-1963-listing-vs-official-count`). By month, against the Condon report's table of reports
  received (`doc-condon-1968-scientific-study-ufos`, Sect. V ch. 2, Table 1; its months sum to 398):

  | | J | F | M | A | M | J | J | A | S | O | N | D |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Table 1 | 17 | 17 | 30 | 26 | 23 | 64 | 43 | 52 | 43 | 39 | 22 | 22 |
  | Case entries | 17 | 17 | 30 | 26 | 23 | 61 | 44 | 49 | 42 | 39 | 23 | 23 |
- **Evaluations as written** (case entries): astronomical 84, satellite 79, aircraft 72, insufficient data 58,
  "Other (...)" 56, balloon 27, unidentified 14, two or more evaluations 4.
- **Unidentified.** 14 entries are typed "unidentified", the same number as the fact sheet: New Plymouth, New Zealand
  (18 May), Pequannock, New Jersey (22 May), Middletown, New York (June, no day printed), the Indian Ocean (15 June),
  Glen Ellyn, Illinois (1 July), Warrenville, Illinois (11 August), St. Galen, Switzerland (13-14 August), Susanville,
  California (14 September), Vandalia, Ohio (15 September), Bedford, Ohio (4 October), Meridian, Idaho (23 October),
  Cupar Fife, Scotland (24 October), McMinnville, Oregon (11 December) and the Pacific at 40.00 N 175.54 W
  (16 December). All 14 are on the Gross list of cases left unexplained (file numbers 8360 to 8654); the four 1963 entries found on the
  Berliner list (Pequannock, the Indian Ocean, Middletown, Glen Ellyn) are among them.
- **File numbers.** All 394 case reports carry a Blue Book file number, on rolls 47-49 (`doc-nara-t1206-roll-47` to
  `-49`): 47 were read in NARA's margin and agree with a count between two numbered cases on the Gross list, 318 rest on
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

## 1964

- **Entries.** The listing has 792 entries under its 1964 headings (one of them only in NARA's copy) (PDF pp. 95-120 of the 1959-1965 listing,
  `doc-usaf-bb-case-listing-1959-1965`): 539 case entries and 253 "additional reported sightings (not cases)". One
  not-case page (p. 109) prints its heading without the year and is read as 18-27 July 1964 from its place in the list.
  In all, 792 records (791 light reports and the hand-built Socorro report) and 539 evaluation analyses; the not-case
  entries carry no evaluation.
- **Coverage.** The Air Force's yearly count for 1964 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 562 reports and 19
  unidentified. The 539 case entries are about 96% of 562, 23 fewer (see below).
- **Evaluations as written** (case entries): satellite 137, astronomical 107, insufficient data 94, "Other (...)" 79,
  aircraft 60, two or more evaluations 25, unidentified 19, balloon 18.
- **Unidentified.** 19 entries are typed "unidentified", the same number as the fact sheet: Monticello, Wisconsin (3
  April); Homer, New York (11 April); Socorro, New Mexico (24 April); Chicago (9 May); Mount Vernon, Virginia (18 May);
  Cambridge, Massachusetts, and Pleasantview, Pennsylvania (26 May); Toledo, Ohio (13 June); south of Houghton Lake,
  Michigan (16 July); Clinton, Iowa, and Littleton, Illinois (20 July); Norwich, New York, and Denver (27 July); Wake
  Island (10 August); New York City and Yosemite Park (15 August); 200 miles east of Dover, Atlantic (18 August); Cedar
  Grove, New Jersey (10 September); Menomonee Falls, Wisconsin (14 November); and a Pacific position, 34.55N 164.05E (19
  November). All 19 are on the Gross list of cases left unexplained. That list has a twentieth 1964 line (Asheville,
  North Carolina, 9 May, file 8787), which the listing evaluates "Other (MISINTERPRETATION OF CONVENTIONAL OBJECTS)".
- **File numbers.** 537 case reports carry a Blue Book file number, from 8661 to 9213, on rolls 49-53: 328 were read in
  NARA's margin (not cross-checked, may be off by one entry), 67 were read and agree with a count between two numbered
  cases on the Gross list, 3 rest on that count alone, and 139 are only partly legible on the film or sit beside an
  illegible line and are taken from the sequence of entries, which the legible digits agree with. Two case entries have
  none (Miami, 15 March; Abidjan, 23 June). Socorro is numbered 8766, out of date order, as are a few other entries
  kept in separate folders. Not-case lists carry one number for a whole group, which is not copied to the records.
- **Faded pages.** NARA's copy is badly faded for 1-17 July and has a dark margin for May and for October to December.
  The records' dates, places and evaluations for those weeks come from the clean scan.
- **Days.** Date cells that hold a month word, a "DR" mark or a faded digit leave the entry dated to its month.
- **Privacy.** Names in the observer column were not transcribed; reports say "a named private observer".

Entries that match existing events, with the evaluation in the listing: Socorro, 24 April, unidentified
(`evt-socorro-new-mexico-1964-04-24`); La Madera, 26 April, "Other (FIRE IN DUMP)"
(`evt-la-madera-new-mexico-1964-04-26`). The entry dated 19 (16-24) November at 18.10N 66.12W, observer "USS GYATT
(RADAR)" and a visual observer, with "(SCOPE PHOTOS)" and "Aircraft" in the evaluation column, matches the date and radar observer
of `rpt-1964-11-19-puerto-rico-usn-pilot-and-gyatt-radar`; the case file has not been compared.

Entries without an event that stand out: the 18 unidentified other than Socorro; entries noting a physical specimen,
such as Dale, Indiana (14 June, "Other (HOAX)"), Westfield, Wisconsin (June, "Other (NATURAL COPPER)") and St. Georges
De Bouce, Quebec (spelled as typed) (15 June, "Other (LIGHTNING ARRESTOR)"); and radar entries such as Fallon AFS, Nevada (17 April,
"Other (RADAR INVERSION)") and Minot AFB (28 April, two evaluations).

### 1964 against the official count

**Number run.** NARA's margin numbers for 1964 run from 8661 (January) to 9214 (the December not-case group); 1963 ends
before them and January 1965 opens at 9215. That is 554 numbers (PDF pp. 301-326 of NARA's copy):

| Numbers | How many | What they are |
|---|---|---|
| carrying one case entry | 535 | includes 8726, 8765 and 9084, each shared with a not-case group by an A or B suffix |
| 8958a and 8958b | 1 | two case entries |
| 8680, 8707, 8797, 8851, 8873, 8891, 8931, 8968, 8997, 9046, 9120, 9148, 9172, 9199, 9214 | 15 | one braced not-case group each |
| 8777 | 1 | skipped: 8776 is followed by 8778 on p. 306, and the clean scan has no entry between those two |
| 8907, 8988 | 2 | written beside the second line of an entry (8907 struck through) |

With the 8958 pair and two entries that have no number (Miami, 15 March; Abidjan, 23 June, which is not on NARA's page
311) this gives the 539 case entries. The numbers 9148, 9172, 9199 and 9214 are partly hidden on the film and are
placed by their position in the sequence. One entry is on NARA's copy only, added by hand: Dayton, Ohio, 14 August,
"Satellite", file 9045 (p. 317). No file number from 1964 was found under the 1963 or 1965 headings.

**By month.** The Condon Report's Table 1 (`doc-condon-1968-scientific-study-ufos`, Section V, chapter 2) counts reports
by the month Blue Book received them. Its 1964 months, as in the text copy consulted, add to 561 against its printed
total of 562.

| | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Sum |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Table 1 (received) | 19 | 26 | 20 | 43 | 83 | 42 | 110 | 85 | 41 | 26 | 51 | 15 | 561 |
| Case entries (by sighting) | 19 | 26 | 19 | 41 | 82 | 39 | 102 | 86 | 36 | 26 | 49 | 14 | 539 |
| Difference | 0 | 0 | 1 | 2 | 1 | 3 | 8 | -1 | 5 | 0 | 2 | 1 | 22 |

**The 23.** The difference from the yearly total (22 by month, plus the one the printed months do not add up to) is not
explained. No missing entry can be named: apart from 8777 no number lacks an entry or a stated use. The two tables count
different things (month received against month of sighting), and the listing's entries with several numbered
evaluations or observers may or may not have been counted more than once; neither is established as the cause.

**Unidentified.** 19 entries against the official 19. Don Berliner's compilation (NICAP web copy; headings read) gives 19
for 1964 at the same places and dates; the Gross list has those and Asheville, 9 May.

## 1965

- **Entries.** The listing has 1,162 entries under its 1965 headings (PDF pp. 121-155 of
  `doc-usaf-bb-case-listing-1959-1965`, with four entries read only on NARA's copy): 870 case entries and 292
  "additional reported sightings (not cases)". In all, 1,162 light reports and 874 evaluation analyses (one case entry
  carries no evaluation and five not-case entries carry one). Entries typed over several place lines are one record.
  NARA's copy adds a numbered sub-list of 43 Houston-area lines under one carried file ("See file 9665"); these are not
  added as separate records.
- **Read only on NARA's copy.** A handwritten case, Oak Park, Illinois, 30 November, file 10113 (PDF p. 359), and three
  typed not-case lines cut off at the foot of the other scan's pages: Elkins, Arkansas, 26 February (p. 329); Ceredo,
  West Virginia, 15 October, and a place in Minnesota whose name is only partly legible (p. 356).
- **Coverage.** The Air Force's yearly count for 1965 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 887 reports and 16
  unidentified. The 870 case entries are 98.1% of 887, leaving a difference of 17 that is not explained
  (`oq-bb-1965-listing-vs-official-count`).

| 1965 | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Case entries in the listing | 44 | 35 | 42 | 35 | 39 | 33 | 129 | 246 | 106 | 69 | 58 | 34 | 870 |
| Reports received (Condon Table 1) | 45 | 35 | 43 | 36 | 41 | 33 | 135 | 262 | 104 | 70 | 55 | 28 | 887 |
| Difference | -1 | 0 | -1 | -1 | -2 | 0 | -6 | -16 | +2 | -1 | +3 | +6 | -17 |

  The table is in the Condon Report (`doc-condon-1968-scientific-study-ufos`, Section V, chapter 2). It counts reports by
  month received, which can differ from the month of the sighting.

**Number run.** NARA's margin runs from 9215 (January) to 10150 (the December not-case group), 936 numbers; the 1964
listing ends at 9214 and 1966 opens at 10151. Where digits are illegible the placing rests on the order of the entries.

| Numbers | Count | What they are |
|---|---|---|
| Case entries with a plain number | 864 | one each |
| 9244, 9260, 9296, 9337, 9375, 9414, 9448, 9479, 9503, 9530, 9579, 9666, 9708, 9751, 9799, 9914, 9949 (as 9949A), 9983, 10020, 10055, 10114, 10150 | 22 | one braced not-case group each |
| 9581-9623 | 43 | lines of the Ellington Air Force Base sub-list (p. 341) |
| 9759, 9763, 9892 | 3 | crossed out beside another number (pp. 348, 353) |
| 9867, 9868, 10022, 10141 | 4 | not seen between their neighbours (pp. 352, 356-357, 360); no line is missing from the typed listing there |

Six further case entries have no plain number of their own: 9411a, 9679A, 9918b and 9949b (suffixes), Watauga, South
Dakota, 30 July (number crossed out, "case missing", p. 339) and Waynesville, Ohio, 3 September ("case missing", p. 353).
This gives the 870 case entries.

**What is missing.**

| Missing | Count | How |
|---|---|---|
| Cases that can be named | 0 | no page, number or entry of the listing points to a particular file |
| Unplaced remainder against the official 887 | 17 | by month received: Aug 16, Jul 6, May 2, Jan, Mar, Apr and Oct 1 each, offset by Dec +6, Nov +3 and Sep +2 |

Whether the official count includes some of the 43 sub-list lines, or files behind the 7 empty numbers, is not known;
the case files on rolls 53-59 were not opened.

- **Evaluations as written** (case entries): astronomical 226, aircraft 194, satellite 139, "Other (...)" 116,
  insufficient data 94, two or more evaluations 44, balloon 34, includes unidentified 16, other wording 6, none 1. In 42
  entries the scan's right edge cuts the wording short; it is kept as far as it can be read.
- **Unidentified.** 16 entries have "unidentified" as the evaluation or as one of several, the same number as the fact
  sheet: Williamsburg, Virginia (23 January), Corvallis, Oregon (4 March), Mt. Airy, Maryland (8 March), Keesler AFB,
  Mississippi (4 April), Oxford, Michigan (7 May), Kiel, Wisconsin (6 July), Castalia, Ohio (25 July), Dallas, Texas and
  Tinley Park, Illinois (4 August), Cherry Creek, New York (19 August), Urbana, Ohio (30 August), Exeter, New Hampshire
  (2-3 September), Damon, Texas (3 September), Chisholm, Minnesota and "Rodio", New Mexico (25 September) and Middletown,
  Ohio (4 November). All 16 are on the Gross list of cases left unexplained, which also has Lone Prairie, Minnesota
  (23 October), typed "Other" in the listing.
- **File numbers.** 638 reports carry a Blue Book file number, from 9215 to 10149, on rolls 53-59
  (`doc-nara-t1206-roll-53` to `-59`): 69 were read in NARA's margin and agree with a count between two numbered cases on
  the Gross list, 569 rest on the margin reading alone (these may be off by one entry). Two pages of NARA's copy are too
  faint to match most of their lines. For Exeter the margin reads 9891 and the Gross list gives 9890.
- **Days.** The clean scan's days were checked on the page images for April, August and November, where NARA's margin
  copy had been read differently. One day (the 9 December fireball line) is taken from NARA's copy.
- **Privacy.** Names in the observer column are not carried; records say "a named private observer".

Entries that match existing events (light records not yet linked): Santa Ana, California, 3 August (photographs,
evaluated "Other (HOAX)"; `evt-santa-ana-california-1965-08-03`); Exeter (`evt-exeter-new-hampshire-1965-09-03`); Damon
(`evt-damon-texas-1965-09-03`); and the 9 December line "Ind, Ohio, Pa, Mich, Canada", evaluated "Astro (METEOR)"
(`evt-kecksburg-pennsylvania-1965-12-09`).

Entries without an event that stand out: the other unidentified entries above, among them Corvallis (a physical specimen
noted), Cherry Creek, and the pair of 25 September; and the "Midwest Flap" folder entries of 31 July to early August.

## 1966

- **Entries.** The listing has 1,267 entries under its 1966 headings (PDF pp. 2-43 of the 1966-1969 listing,
  `doc-usaf-bb-case-listing-1966-1969`, with PDF pp. 361-402 of NARA's copy): 1,070 case entries and 197 "additional
  reported sightings (not cases)". In all, 1,267 light reports and 1,082 evaluation analyses (1,067 for case entries, 15
  for not-case entries). Five of the entries are read from NARA's copy alone: Westerville and Columbus, Ohio (30 May) and
  Central Valley, California (31 May), numbered 10600 to 10602 and cut off the foot of PDF p. 18 of the Air Force scan,
  and two handwritten additions, Century, West Virginia (7 October, no evaluation; 11002) and Stamford, Connecticut (a
  not-case line, 10 September). Two of the year's reports in the archive, Dexter and Hillsdale
  (`bluebook-1966-03-20-dexter`, `bluebook-1966-03-21-hillsdale`), were built by hand from the case file; the listing has
  them only inside one "Michigan Flap" entry of 20-21 March, which has its own light record.
- **Coverage.** The Air Force's yearly count for 1966 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 1,112 reports and 32
  unidentified. The 1,070 case entries are about 96% of 1,112, leaving a difference of 42. The Condon Report's Table 1 of
  reports received each month (`doc-condon-1968-scientific-study-ufos`, Section V, chapter 2) adds up to 1,060 for the
  same year, 10 fewer than the listing holds (`oq-bb-1966-listing-vs-official-count`).

| 1966 | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Case entries in the listing | 39 | 19 | 144 | 142 | 100 | 95 | 97 | 109 | 66 | 129 | 86 | 44 | 1,070 |
| Reports received (Condon Table 1) | 38 | 18 | 158 | 143 | 99 | 92 | 93 | 104 | 67 | 126 | 82 | 40 | 1,060 |
| Difference | +1 | +1 | -14 | -1 | +1 | +3 | +4 | +5 | -1 | +3 | +4 | +4 | +10 |

- **Evaluations as written** (case entries): insufficient data 262, aircraft 250, astronomical 240, satellite 101,
  "Other (...)" 90, two or more evaluations 57, balloon 36, unidentified alone 28, other wording 3, none 3.
- **Unidentified.** 32 entries have "unidentified" as the evaluation or as one part of it, the same number as the fact
  sheet gives: 28 alone, and four with other parts (Weston, Massachusetts, 14-17 January; Sacramento, 29-30 April;
  Presque Isle State Park, Pennsylvania, 31 July, where the full wording is read from NARA's copy; and Southampton, Long
  Island, 30 October). The Gross list of cases left unexplained has 29 entries for 1966; all are matched. Weston,
  Sacramento and Southampton are the three not on it.
- **File numbers.** NARA's margin runs from 10151 to 11245. All of those numbers but one are accounted for: 1,067 case
  entries, 25 groups of not-case entries (one number a group; a further group is numbered 10451B), one handwritten
  "Summary Report" line (11060, PDF p. 396), one crossed-out number (10413, p. 371) and 10951, which was not seen
  between the group numbered 10950 (pp. 390-391) and 10952 (p. 392). Three case entries have no number of their own:
  Temple, Oklahoma ("missing" written beside it), Selfridge Air Force Base, 8 September (number struck, "case missing"),
  and the "Long Island Flap" line (a handwritten pointer to file 11067). Where digits are illegible this rests on the
  order of the entries. In the light records, 928 reports carry a file number, on rolls 59-67
  (`doc-nara-t1206-roll-59` to `-67`): 108 were read in NARA's margin and agree with a count between two numbered cases on
  the Gross list; 820 rest on the margin reading alone and may be off by one entry. In late March the count and the
  margin differ by one after the Temple entry; the margin readings are kept. The Gross list gives Temple as 10270 and
  Texahoma as 10291; the margin gives 10270 to the Portsmouth entry after Temple and 10290 to Texahoma. Which numbering
  is right needs the case files.
- **Privacy.** The observer column names private people; the names are not carried into any record.

Entries that match existing events: the "Michigan Flap" of 20-21 March, evaluated "Marsh Gas"
(`evt-dexter-hillsdale-1966`; the light record is not yet linked to the event), and Willow Grove Naval Air Station, 21 May,
an additional reported sighting with no evaluation (`evt-willow-grove-pennsylvania-1966-05-21`; linked as a member with the caveat that the entry's identity with that sighting is open).

Entries without an event that stand out: Ravenna and Mantua, Ohio, 17 April (three numbered evaluations: a photo defect, a
satellite and Venus); Temple, Oklahoma, 23 March, and Texahoma, Oklahoma, 26 March (both "unidentified"); Presque Isle
State Park, Pennsylvania, 31 July (the listing gives separate lines for lights, ground indentations and a "monster");
and the Long Island entries of late October, among them a Southampton entry on 30 October with different evaluations for
the visual and photograph parts.

## 1967

- **Entries.** The listing has 1,214 typed entries under its 1967 headings (PDF pp. 44-85 of the 1966-1969 listing,
  `doc-usaf-bb-case-listing-1966-1969`): 911 case entries and 303 "additional reported sightings (not cases)". NARA's copy
  (`doc-nara-1976-t1206-roll-1-index`) adds two case entries by hand: Albuquerque, New Mexico, 6 April, file 11623,
  evaluated "Strobe light on jet" (PDF p. 418), and Los Lunas, New Mexico, 9 May, file 11728, "Helicopter" (p. 424).
  In all, 1,216 light reports and 940 evaluation analyses (the not-case entries carry an analysis only where the listing
  prints an identification or remark for them). One Galesburg and Moline, Illinois, entry of 6-11 March is typed once with
  four observer lines and is one record.
- **Coverage.** The Air Force's yearly count for 1967 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 937 reports and 19
  unidentified. The listing and NARA's copy hold 913 case entries, 24 fewer. The 937 equals the 1967 row of the Condon
  Report's Table 1 (`doc-condon-1968-scientific-study-ufos`, Sect. V ch. 2), which counts reports *received* each month
  from Air Force bases and the public. That is a different unit from a dated case entry.
- **File numbers, 11246 to 12190.** All 945 are accounted for (1966 ends at 11245, 1968 begins at 12191; the last pages of
  the 1966 lists and the first of the 1968 lists hold no 1967-dated entry or 1967 number).

| What | Numbers | Case entries |
|---|---|---|
| Case entries with a plain number | 909 | 909 |
| Blocks of "additional reported sightings (not cases)", one number a block | 34 | 0 |
| 11667: given to a second evaluation line, struck, noted "No 11667" (PDF p. 422) | 1 | 0 |
| 11869: not used plain; 11869A is used (p. 429) | 1 | 0 |
| 11867A, 11868A, 11869A (Shreveport, 9 July; Lebanon, Missouri, and Lizelia, 10 July) | suffix | 3 |
| Brazil, Indiana, 9 March, "case missing", unnumbered (p. 412) | none | 1 |
| Total | 945 | 913 |

  The not-case blocks are 11275, 11299, 11321, 11353A, 11389, 11431, 11467, 11468, 11508, 11547, 11588, 11624, 11660,
  11683, 11703, 11737, 11768, 11798, 11819, 11839, 11872, 11893, 11915, 11938, 11960, 11986, 12011, 12033, 12053, 12076,
  12097, 12124, 12154, 12170 and 12190. The margin digit by 11941 (p. 433) is overwritten; the page has as many entries
  as numbers, so it belongs to a case and is not a gap.
- **Month by month.** "By lines" adds one report for each further numbered evaluation (33 in 27 entries) and each further
  Galesburg observer line (3).

| 1967 | Entries | By lines | Official (received) | Official minus entries |
|---|---|---|---|---|
| January | 73 | 75 | 81 | 8 |
| February | 108 | 112 | 115 | 7 |
| March | 153 | 158 | 165 | 12 |
| April | 110 | 114 | 112 | 2 |
| May | 63 | 65 | 63 | 0 |
| June | 68 | 75 | 77 | 9 |
| July | 75 | 79 | 75 | 0 |
| August | 43 | 44 | 44 | 1 |
| September | 70 | 73 | 69 | -1 |
| October | 61 | 64 | 58 | -3 |
| November | 55 | 56 | 54 | -1 |
| December | 34 | 34 | 24 | -10 |
| Year | 913 | 949 | 937 | 24 |

- **Still unmatched.** No counting rule tried reproduces the official months. The 24 is a net difference between two
  tallies (39 more in the official table in some months, 15 fewer in others), and no single missing entry can be named
  from the listing. See `oq-bb-1967-listing-vs-official-count`.
- **Evaluations as written** (case entries): insufficient data 248, aircraft 198, astronomical 147, "Other (...)" 88,
  two or more evaluations 77, balloon 73, satellite 54, includes unidentified 17, other wording 7, none 2, plus the two
  handwritten entries above.
- **Unidentified.** 17 entries have "unidentified" as the evaluation or as one of several, two fewer than the fact sheet.
  16 are on the Gross list of cases left unexplained (all of its 1967 entries); Lake Charles, Louisiana (18 October) is
  not. A second reading of every case page found no other entry with the word. Berliner's list
  (`doc-nicap-berliner-bluebook-unknowns-list`) has 17 for 1967, with Lake Charles and a Galesburg entry of 9 March, which
  the listing carries only inside the 6-11 March Galesburg and Moline entry (probably its second "unidentified" observer
  line). That accounts for 18. One of the 19 was not found in the listing or either list
  (`oq-bb-1967-unidentified-lists`).
- **File numbers.** 801 reports carry a Blue Book file number and roll pointer, from 11247 to 12189, on rolls 68-77
  (`doc-nara-t1206-roll-68` to `-77`): 73 were read in NARA's margin and agree with a count between two numbered cases on
  the Gross list, 2 rest on that count alone, and 726 rest on the margin reading alone (these may be off by one entry).
  Many pages of NARA's copy are faint, so 112 case entries have no number.
- **Reading.** The listing was transcribed by a model from page images; a few pages were checked against the images,
  and evaluations that run off the right edge of a scanned page are marked as partly illegible. Names in the observer
  column were not transcribed. In a second pass the evaluation column of every case page was read again against the
  page images.

Entries that match existing events: Belt, Montana, 24 March, unidentified (file 11551), the truck driver's landing
report discussed in `evt-malmstrom-1967`. The listing has no entry dated for Shag Harbour (October), Falcon Lake (May)
or Government Point (October).

Entries without an event that stand out: the other unidentified entries (Odessa, Delaware; Grand Rapids and Grand Haven,
Michigan; Stoughton and Oxford, Wisconsin; Benton Harbor, Michigan; Galesburg and Moline, Illinois; Onawa and Wapello,
Iowa; New Winchester, Ohio; South Hill, Virginia; Rural Hall, North Carolina; Austin, Texas; Scotch Plains, New Jersey;
Lizelia, Mississippi; Lake Charles, Louisiana); and the radar entries at Tillamook, Oregon (11-13 March) and Vandenberg
AFB, California (6 October, typed "Vandenburg").

## 1968

- **Entries.** The listing has 502 entries under its 1968 headings (PDF pp. 86-106 of the 1966-1969 listing,
  `doc-usaf-bb-case-listing-1966-1969`): 373 case entries and 129 "additional reported sightings (not cases)". NARA's copy
  (`doc-nara-1976-t1206-roll-1-index`) adds twelve lines written by hand: nine in the case tables and three not-case ones.
  In all, 514 light reports (382 case, 132 not-case) and 375 evaluation analyses.
- **Coverage.** The Air Force's yearly count for 1968 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 375 reports and 3
  unidentified. The 373 typed case entries plus the two handwritten ones that carry an evaluation make 375. With the
  seven handwritten lines that carry none, there are 382. That the count left those seven out is an inference from the
  arithmetic, not something a document read here says (`oq-bb-1968-listing-vs-official-count`).
- **Handwritten case lines.** With an evaluation: Wyoming (June, file 12352) and Minot AFB, North Dakota (24 October,
  file 12548, roll 82; the handwritten evaluation is only partly legible). Without one: Albuquerque, New Mexico, or New
  Mexico (files 12251, 12335, 12350A, 12463, 12498A, 12514A) and a line whose place is not legible (12297A). The Minot
  record is a light record only; the case has no event record yet.
- **File numbers.** The year runs from 12191 to 12593 (1967 ends at 12190 and 1969 starts at 12594). Of those 403
  numbers, 378 belong to case entries (one entry carries two), 20 to not-case groups, and 5 have no entry seen: 12272,
  12273, 12547, 12591 and 12592. The five lettered numbers (12253A, 12297A, 12350A, 12498A, 12514A) are extra. The
  November, December and 12298 and 12573 assignments are by position, since those margins are largely unreadable. 320
  case reports carry a file number and roll pointer, on rolls 77-82; all rest on a reading of NARA's margin alone and may
  be off by one entry. The numbers for the 7-31 March page were read from a badly faded frame.
- **Evaluations as written** (case entries): insufficient data 129, "Other (...)" 80, aircraft 46, balloon 39,
  astronomical 39, satellite 25, two or more evaluations 13, unidentified 3, "CONFUSING DATA" 1.
- **Unidentified.** Three, the same number as the fact sheet, all three on the Gross list of cases left unexplained:
  Groveton, Missouri (9 February); Ocala, Florida (15 September); and Newton, Georgia (23 November).
- **File numbers.** 310 case entries carry a Blue Book file number and roll pointer, from 12191 to 12546, on rolls
  77-82. All rest on a reading of NARA's margin alone and may be off by one entry. The numbers on the November and
  December pages of NARA's copy are overprinted and were not used. The 24 numbers for the 7-31 March page were read
  from a darkened rendering of a badly faded frame.
- **Reading.** The listing was transcribed by a model from page images; a few pages were checked against the images.
  Some day digits and some evaluations at the right edge of a scanned page are marked as partly illegible. Names in
  the observer column were not transcribed.

Entries that match existing events: Redlands, California, 4 February, "AIRCRAFT"
(`evt-redlands-california-1968-02-04`; the light record is not yet linked to the event). The listing's case entries show
no Beallsville, Ohio, entry (`evt-beallsville-ohio-1968-03-19`) under that name.

Entries without an event that stand out: the three unidentified above; Eielson AFB, Alaska, 11 July (visual and radar
lines, "Astro (MOON)" and "Other (ANOMALOUS PROPAGATION)"); and the entries with a physical specimen noted at Manden,
North Dakota (17 April) and Southampton, New York (23 July).

## 1969

The project's last year. Blue Book was closed in December 1969.

- **Entries.** The listing has 163 entries under its 1969 headings (PDF pp. 107-118 of
  `doc-usaf-bb-case-listing-1966-1969`, plus three on NARA's copy only): 144 case entries and 19 "additional reported
  sightings (not cases)". In all, 163 light reports and 142 evaluation analyses.
- **Coverage.** The Air Force's yearly count for 1969 (`doc-usaf-ufo-fact-sheet-attachment-2`) is 146 reports and 1
  unidentified. The 144 case entries are about 99% of 146; the other 2 are not accounted for
  (`oq-bb-1969-listing-vs-official-count`). The Condon Report's monthly table does not reach 1969, so no month-by-month
  official figure is compared. Entries by month: January 20, February 23, March 12, April 10, May 10, June 10, July 11,
  August 21, September 8, October 13, November 4, December 2.
- **Number run.** Margin numbers 12594 to 12750 (157): 145 beside case entries (one entry carries two, 12729 and 12730),
  8 bracketing additional reported sightings, and 4 (12745 to 12748) on none of the listing pages read. NARA's August page
  also has a handwritten 12716A for weather maps, which is not a case.
- **Evaluations as written** (case entries): astronomical 35, aircraft 26, "Other (...)" 23, insufficient data 23,
  balloon 22, two or more evaluations 6, satellite 6, unidentified 1, none 2. Many are worded "probable" or "possible".
- **Unidentified.** One entry: Crittenden, Virginia, 17 January (file 12607), which matches the official 1. The Gross
  list used as a cross-check has the same file as its only 1969 case (spelled "Crittendon").
- **File numbers.** 142 reports carry a Blue Book file number and roll pointer, from 12594 to 12750, on rolls 82-84.
  All rest on the margin reading alone (these may be off by one entry); the roll table's first and last places for rolls
  83 and 84 agree with the entries numbered there. NARA's January page is very faint, so its numbers were read on a
  darkened rendering. Two May entries have no legible number.
- **NARA's copy only.** Three case entries are not in the clean scan: Hamburg, New York (February, file 12615); an
  entry dated 25 October at "New Mexico" (file 12739), with no evaluation; and a faint January line (file 12613) of which
  only the number can be read. A handwritten note under the December entries says a Salt Lake City case was forwarded
  to the Air Force historical research agency after the project closed; it has no number and no record here.
- **Reading.** The listing was transcribed by a model from page images; several pages were checked against the images.
  Names in the observer column were not transcribed.

None of the 1969 entries matches an existing event. Entries that stand out: the one unidentified entry (Crittenden,
Virginia); "California and Oregon" (30 June, "Other (MISSILE)"); Kirtland AFB, New Mexico (8 August, meteor); and the 32
entries from Dayton, Kettering and Fairborn, around Wright-Patterson Air Force Base, where Blue Book was based.
