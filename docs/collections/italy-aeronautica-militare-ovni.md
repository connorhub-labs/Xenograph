# Italy's Air Force OVNI files (Aeronautica Militare, Reparto Generale Sicurezza)

This is a collection (`col-italy-aeronautica-militare-ovni`): the case lists of unidentified flying objects ("Oggetti Volanti Non Identificati", O.V.N.I.) that the Italian Air Force publishes on its website, 1972 to 2026. Being in the collection is not a finding about a case. The remark the Air Force prints under each case ("RISCONTRI"), whether it says the case was catalogued as an OVNI or names a likely cause, is kept as an attributed analysis, never as the record's verdict. Ingest method: source datasheet `italy` (`data/sources/italy.yaml`). Narrative: [italy-aeronautica-militare-ovni-narrative.md](italy-aeronautica-militare-ovni-narrative.md).

<!-- xenograph:counts col-italy-aeronautica-militare-ovni -->
| Kind | Count | Breakdown |
|---|---|---|
| Releases | 4 | 33 files in the publisher's counts |
| Documents | 39 | 37 verified, 1 verified_ocr, 1 known_unlocated |
| Events | 0 |  |
| Analyses | 42 | 1 different authors |
| Reports | 42 |  |
| Conflicts | 2 | 2 open |
| Open questions | 3 |  |
| Timeline entries | 10 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. What is in it

The Air Force's OVNI page links 31 PDFs and a reporting form, all under `https://www.aeronautica.difesa.it/wp-content/uploads/`. The live site did not answer from outside Italy when this survey was made (connections timed out), so every file was read in the Wayback Machine's raw copy (`https://web.archive.org/web/2026id_/<address>`), which is the same file. The files carry no archive reference beyond their file name. All are born-digital tables made in Word (no scans), in Italian, one table ("scheda") per case with the same columns: number in the month, place and date, local time, shape, colour, speed, direction of motion, height, weather, who reported it, and the remark. Pages that are not cases are title pages, month-by-month count tables, an end page ("FINE REGISTRAZIONE") and, in a few later files, pages of photographs. Counts below are of the cases visible on the page images; the text layer was used only to find them.

| File (record) | Address (after `/wp-content/uploads/`) | Years | PDF pages | Cases | Kind of page | Share of case pages |
|---|---|---|---|---|---|---|
| Archive 1972-1990 (`doc-am-ovni-archivio-1972-1990`) | `2023/05/Archivio_OVNI_periodo1972-1990.pdf` | 1972-1990 | 227 | 208 | one case per page; 19 year title pages (images, no text layer) | 92% |
| Archive 1991-2000 (`doc-am-ovni-archivio-1991-2000`) | `2023/05/Archivio_OVNI_periodo1991-2000.pdf` | 1991-2000 | 122 | 112 | one case per page; 10 year title pages | 92% |
| Statistics 1972-1990 (`doc-am-ovni-statistiche-1972-1990`) | `2023/05/INT.Dperiodo1972-1990.pdf` | 1972-1990 | 3 | 0 | bar chart by year, table by region and year (total 208) | 0% |
| Statistics 1991-2000 (`doc-am-ovni-statistiche-1991-2000`) | `2023/05/INT.Dperiodo1991-2000.pdf` | 1991-2000 | 3 | 0 | pie chart by region, bar chart and table by year (total 112) | 0% |
| 2001 (`doc-am-ovni-2001`) | `2022/11/Avvistamenti_2001.pdf` | 2001 | 10 | 12 | title, month table, 1-2 cases per page | 80% |
| 2002 (`doc-am-ovni-2002`) | `2022/11/Avvistamenti_2002.pdf` | 2002 | 6 | 6 | same layout | 70% |
| 2003 (`doc-am-ovni-2003`) | `2022/11/Avvistamenti_2003.pdf` | 2003 | 6 | 5 | same | 65% |
| 2004 (`doc-am-ovni-2004`) | `2022/11/Avvistamenti_2004.pdf` | 2004 | 4 | 2 | same | 50% |
| 2005 (`doc-am-ovni-2005`) | `2022/11/Avvistamenti_2005.pdf` | 2005 | 5 | 4 | same | 60% |
| 2006 (`doc-am-ovni-2006`) | `2022/11/Avvistamenti_2006.pdf` | 2006 | 4 | 3 | same | 50% |
| 2007 (`doc-am-ovni-2007`) | `2022/11/Avvistamenti_2007.pdf` | 2007 | 5 | 3 | same | 60% |
| 2008 (`doc-am-ovni-2008`) | `2024/10/Avvistamenti_2008_.pdf` | 2008 | 10 | 9 | same, plus one page of two photographs (p. 4) | 70% |
| 2008, first version (`doc-am-ovni-2008-first-version`) | `2022/11/Avvistamenti_2008.pdf` | 2008 | 9 | 9 | the same cases without the photo page; replaced in October 2024 | (not read) |
| 2009 (`doc-am-ovni-2009`) | `2022/11/Avvistamenti_2009.pdf` | 2009 | 14 | 12 | one case per page | 85% |
| 2010 (`doc-am-ovni-2010`) | `2022/11/OVNI-2010.pdf` | 2010 | 30 | 27 | one case per page; hidden text of other cases in the text layer | 90% |
| 2011 (`doc-am-ovni-2011`) | `2022/11/OVNI-2011.pdf` | 2011 | 20 | 17 | same, hidden text | 85% |
| 2012 (`doc-am-ovni-2012`) | `2022/11/OVNI-2012.pdf` | 2012 | 13 | 10 | same, hidden text | 75% |
| 2013 (`doc-am-ovni-2013`) | `2022/11/OVNI-2013.pdf` | 2013 | 10 | 7 | same, hidden text | 70% |
| 2014 (`doc-am-ovni-2014`) | `2022/11/OVNI-2014.pdf` | 2014 | 11 | 8 | one case per page | 75% |
| 2015 (`doc-am-ovni-2015`) | `2022/11/OVNI-2015.pdf` | 2015 | 4 | 2 | same | 50% |
| 2016 (`doc-am-ovni-2016`) | `2022/11/OVNI-2016.pdf` | 2016 | 6 | 4 | same | 65% |
| 2017 (`doc-am-ovni-2017`) | `2022/11/OVNI-2017.pdf` | 2017 | 2 | 0 | title and a month table: "NESSUNA SEGNALAZIONE" every month | 0% |
| 2018 (`doc-am-ovni-2018`) | `2022/11/OVNI2018.pdf` | 2018 | 7 | 5 | one case per page | 70% |
| 2019 (`doc-am-ovni-2019`) | `2022/11/OVNI_2019_202001.pdf` | 2019 | 7 | 6 | same | 85% |
| 2020 (`doc-am-ovni-2020`) | `2022/11/ALLEGATO-D.pdf` | 2020 | 3 | 2 | same | 65% |
| 2021 (`doc-am-ovni-2021`) | `2022/11/OVNI_202112.pdf` | 2021 | 12 | 11 | same | 90% |
| 2022 (`doc-am-ovni-2022`) | `2023/07/INTERCALARE-SEGNALAZIONI-2022_-DICEMBRE.pdf` | 2022 | 13 | 12 | same | 90% |
| 2023 (`doc-am-ovni-2023`) | `2024/03/AVVISTAMENTI_OVNI_LAST-2023-1.pdf` | 2023 | 4 | 3 | same | 75% |
| 2024 (`doc-am-ovni-2024`) | `2025/02/OVNI_AVVISTAMENTI_022024.pdf` | 2024 | 5 | 4 | same | 80% |
| 2025 (`doc-am-ovni-2025`) | `2026/01/AVVISTAMENTI-2025.pdf` | 2025 | 5 | 4 | same | 80% |
| 2026 (`doc-am-ovni-2026`) | `2026/10/AVVISTAMENTO-2026.pdf` | 2026 (to May) | 4 | 3 | same | 75% |
| 2026, June version (`doc-am-ovni-2026-06-version`) | `2026/06/OVNI_AVVISTAMENTI_202606.pdf` | 2026 (April-May) | 3 | 2 | earlier state of the 2026 list; no longer linked | (not read) |
| Reporting form (`doc-am-ovni-modulo`) | `2022/11/ModuloUFO.pdf` | form in use 2015 on | 5 | 0 | "Relazione su avvistamento di oggetto volante non identificato", to be handed to the Carabinieri | 0% |

Total: about 501 cases (208 + 112 + 181 in the yearly lists), against "445+" in an earlier count.

## 2. Releases

<!-- xenograph:releases col-italy-aeronautica-militare-ovni -->
### HTML-2002: Yearly lists on the old Air Force site (2002-2005 captures), 2002-12-30

HTML pages csma/rgs/OVNI2001.asp to OVNI2005.asp, captured by the Wayback Machine from December 2002 to October 2005; the 2001 page has the case columns but no remark column. The date is the earliest capture found.

- **Records listed (files and documents about the release):** 1 (1 verified)

### PDF-2014: PDF lists 2001-2013 (made March 2014), then a list each year to 2021, 2014-03-13 (22 files in the publisher's count)

The PDFs of the 2001-2013 lists carry creation dates of 13-19 March 2014; the 2014-2021 lists were made between March 2015 and April 2022. The site's earlier addresses (RGS_UFO folder, 2011-2018 captures) gave way in November 2022 to the present upload folder 2022/11. Dates from the PDF metadata. The count is of files.

- The 2017 list records no report in any month. (`doc-am-ovni-2017`)
- From 2018 some remarks name a likely cause and still class the case as OVNI, for example the re-entry of a Soyuz rocket stage in March 2018. (`doc-am-ovni-2018`)

- **Records listed (files and documents about the release):** 22 (22 verified)

### ARCHIVE-2023-05: Archive files 1972-1990 and 1991-2000 with statistics (May 2023), 2023-05-11 (4 files in the publisher's count)

In January 2023 the English page said the data before 2001 were being reorganised for publication; the two archive files and their statistics sheets were made on 11 May 2023 (PDF metadata) and placed in the upload folder 2023/05.

- 208 cases for 1972-1990, 69 of them in 1978, and 112 for 1991-2000, counted by region and year. (`doc-am-ovni-statistiche-1972-1990`, `doc-am-ovni-statistiche-1991-2000`)
- Remarks on the 1972-2000 cases mostly say the case was catalogued as OVNI on review of the archive data; some say the inquiries at the time found a likely cause, such as a bright star. (`doc-am-ovni-archivio-1972-1990`)

- **Records listed (files and documents about the release):** 5 (5 verified)

### ANNUAL-2023: Lists 2022-2026 and a revised 2008 list (July 2023 to October 2026), 2023-07-17 (7 files in the publisher's count)

The 2022 list (made July 2023), 2023 (March 2024), a revised 2008 list with a photo page (October 2024), 2024 (February 2025), 2025 (January 2026) and the 2026 list in two states (June and October 2026). Dates from the PDF metadata and upload folders.

- **Records listed (files and documents about the release):** 8 (8 verified)

### Next release

Not published as of 2026-12-25, when the publisher was last checked. The collection is treated as ongoing: The Air Force's page invites reports and says each case is published once checked; the 2026 list was updated in June and again in October 2026.

- **Pace so far:** A yearly list, usually posted early in the following year; the current year's list is updated during the year.
- **Next expected:** not announced (No date is announced; the 2025 list was made in January 2026.)
- **How a new release is caught:** Check the OVNI page (or its Wayback captures, since the site may refuse foreign addresses) for a new wp-content/uploads link every month or two, and replace doc-am-ovni-2026 when the 2026 list grows.
- **Sources:** `doc-am-ovni-web-page`, `doc-am-ovni-2026`

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:releases -->

## 3. Events in the archive that draw on these files

None yet. The Italian events already in the archive are all older than the first case in these files (August 1972): `evt-magenta-1933`, `evt-mestre-venice-1936`, `evt-italy-1950-03-28` (stub), `evt-italy-1952-08-27`, `evt-florence-1954` and `evt-milan-italy-1957-06-12`. The archive file's case of 6 November 1990 (airline crews on the Ancona-Bolzano route, "oggetti sferici") falls the day after the evening of 5 November 1990 discussed in `evt-raf-tornado-1990-11-05`, whose open questions mention Italy; it has not been compared with that event.

## 4. Reading method

Batches of about 40 cases are read on the page images; the PDF text layer is used only to help spell names and numbers, and in the 2010-2013 lists it also holds hidden text of other cases, so the image always wins. One light report is made per case; a case printed in two files (the two versions of the 2008 and 2026 lists) makes one report citing both. Each report's ID carries the ISO date, a place slug, a file key and the PDF page (`italy-1972-08-16-cervia-a72-p002`), with a letter added for a second case on the same page. The remark under each case ("RISCONTRI") becomes an attributed analysis of the Air Force (`ana-italy-...`): kind `other` when it says the case was catalogued as an OVNI, `identification_hypothesis` when it names a likely cause. The tables name no private person. The source datasheet `italy` summarises the method.

A trial read 47 pages from two periods: the archive file's 1972-1977 cases (PDF pp. 1-27, 21 cases) and the whole 2001 and 2008 lists (21 cases), making 42 reports and 42 remark analyses. A second check of every case against the page images found no error in dates, places, numbers of witnesses or the numbers in the summaries, and four smaller faults (a misprinted word not copied as printed, a height called "not given" that the card calls "imprecisata", and two unclear Italian phrases given a definite meaning), all corrected.

## 5. Source mix

Official: the Air Force's page, its 31 PDFs and an earlier HTML list. UFO-research and proponent: one article of the Centro Ufologico Nazionale (`doc-cun-barone-ufo-autorita-italia`) and a private scan of 1980s Air Force papers (`doc-archiveorg-2024-04-09-dossier-ufo-am`); the work of other Italian groups (CISU, its journals) on these lists is not yet recorded. Press: none yet (the May 2023 release and the yearly lists were reported in the Italian press, not searched here). Skeptic and academic: none found yet. The press, skeptic and academic sides are missing, and the research side is thin.
