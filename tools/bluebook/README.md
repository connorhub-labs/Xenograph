# Blue Book light records: pipeline

Builds one light report per Project Blue Book case (date, place, observer category, index-only summary, pointers to
the listing, NARA's file number and the T1206 roll) and one Air Force evaluation analysis per case, for one year at a
time. 1952 was the pilot (December 2026). Records and rules: AGENTS.md; collection: `data/collections/project-blue-book.yaml`.

## Inputs (not in the repo)

| Input | What | Where it came from |
|---|---|---|
| Clean scan of the Air Force case listing | `doc-usaf-bb-case-listing-1947-1958` (and the 1959-1965, 1966-1969 parts for later years) | The Black Vault, "From the Desks of Project Blue Book: Complete Case Listing" PDFs |
| NARA copy with file numbers and the roll table | `doc-nara-1976-t1206-roll-1-index` | NARA microfilm T1206 roll 1 (1976), copy on ufoscans.com |
| Cross-check of the unidentified cases | `doc-patrickgross-2015-bluebook-unknowns-list` | Saved copy of Patrick Gross's list (case number, date, place) |

The PDFs' text layers are poor OCR (columns run together). Do not parse them: render the page images and transcribe.

## Steps

1. **Render** the year's pages (PyMuPDF): `render.py`-style loop at 110 dpi for the clean scan, 130 dpi for the NARA
   copy (the handwritten numbers are small). Find the pages by grepping the text layer for the month headings.
2. **Transcribe** (model reading page images; Haiku is enough for this typed listing): two prompts kept with the
   pilot job, one per copy. Output `rows.tsv` (clean scan: page, section, year, month, day, location, observer,
   evaluation, remark) and `nara_rows.tsv` (NARA copy: page, heading, section, file_no, day, location, evaluation,
   remark). Observer names are written as `[name]` at transcription time and never stored.
3. **Cross-check list**: `python -I tools/bluebook/gross_unknowns.py <blulst.htm> <year> gross.tsv`.
4. **Merge**: `python -I tools/bluebook/merge_rows.py rows.tsv nara_rows.tsv gross.tsv merged.tsv merge_report.txt`
   aligns the two readings month by month (file numbers, agreement flags) and matches the Gross rows.
5. **Generate**: `python -I tools/bluebook/generate.py merged.tsv <year> . --extractor <model>@<date>` writes
   `data/reports/bluebook/<year>/`, `data/analyses/<year>/ana-bluebook-<year>-...-af-evaluation.yaml`, the roll
   documents (`doc-nara-t1206-roll-NN`) and refreshes the year's members of the collection. It never overwrites a
   hand-built report: map such rows by file number in `existing_reports.tsv`.
6. `python build/tidy.py`, `python validate/validate.py` (0 errors), `python site/check_site.py`.

Notes from 1953:
- Entries marked "(INFO)" stay `section: case` (NARA numbers them) with `INFO` in `remark`; the generator words them as
  information only.
- `merge_rows.py` takes the day from NARA's copy when the clean scan has none (`day_from: nara`).
- One entry typed over two place lines must be joined into one row of `merged.tsv` by hand before generating (look for
  a second line with no file number in NARA's copy).

Notes from 1954:
- A date cell can hold years ("54-56") or a year alone; the generator takes a day only when it is 1-31.
- NARA's copy has a handwritten continuation page for July with no heading: give its rows the month heading in
  `nara_rows.tsv` before merging.
- Faded lines the merge cannot align (but whose file numbers are legible and in order) were matched by hand in
  `merged.tsv`, as `read_only`.

Notes from 1955:
- The count between two Gross numbers breaks where braced entries or numbered not-case lines sit between them. Compare
  it with the margin readings; where they differ, check the page image (in 1955 the margin was right) before generating.
- Join braced groups in `merged.tsv` before generating. Check days that hold a `?` (the generator would take the first
  digit).
- NARA's copy repeats some frames (October and November 1955): drop the second frame from `nara_rows.tsv`.

Notes from 1956:
- The clean scan has no pages for 20 July to 12 September: those NARA pages are transcribed with all columns and
  appended to `merged.tsv` with `reading: nara_listing`, `nara_page`, `file_no_final` and (optionally) `extractor`,
  `struck` (note on a struck-through evaluation) and `remark: illegible: day|location|evaluation`. The generator then
  cites NARA's copy and words what is not legible. Merge only the other NARA pages with the scan reading.
- Faded film pages can be read far better after a gamma darkening of the rendered page.

Notes from 1961:
- NARA's margin looks unreadable on some pages at reading size but can often be read on a 3x to 10x crop.
- An entry handwritten between typed lines on NARA's copy goes into `merged.tsv` with `reading: nara_listing`,
  `handwritten: 1`, `entry` (its position on the page) and `nara_page`.
- `nara_note: missing` records a handwritten "missing" note on NARA's copy. `file_no_basis` can also be `margin_reread`,
  `repeated`, `suffix_a` or `suffix_b`.
Notes from 1965:
- A line with no day, number or evaluation of its own under an entry is a continuation of that entry (a second place of
  a braced group), not a case. Join it in `merged.tsv` before generating.
- Compare each month's case rows between the two copies after merging: NARA's copy can hold a handwritten case, and the
  clean scan can lose the last lines of a page. Add those rows to `merged.tsv` with `reading: nara_listing`.
Notes from the 1960 gap check:
- A number written out of sequence breaks the count between two Gross anchors and shifts the counted numbers. After
  merging, check that the case numbers plus the not-case group numbers fill the year's run, and look at every row where
  the counted and the read number differ.
- A line written by hand on NARA's copy and absent from the scan goes into `merged.tsv` with `reading: nara_added`.
- `af_unid_list: <PDF page>` marks a case on the Air Force's separate yearly unidentified list; the generator adds the
  point to its analysis.
- The generator rewrites `created` dates and reformats the collection file: review the diff and restore what only
  changed that way.
Note from 1951:
- `merge_rows.py` drops a clean-scan line it cannot align with NARA's copy (three handwritten December lines were lost
  that way). Compare the row counts in `merge_report.txt` with `merged.tsv`, and read both margins for handwritten lines.

`t1206_rolls.tsv` is the roll table from the 1976 index (rolls 1-60 so far; rolls 61-94 are on PDF p. 6).

## Light record shape

- Report: `observed.start` (day, or month when no day is printed), `location.as_written` (coordinates converted when
  the listing gives them), `witnesses.kind` from the observer category, `witnesses.count` not stated (lower bound 2
  for "Multiple"), `sensors` for RADAR / PHOTO marks, `details` for the observer column and "case missing" /
  "cards missing", a fixed index-only `summary`. Values: `origin: extracted`, `extractor`, `verification: verified_ocr`.
- Analysis: author U.S. Air Force, Project Blue Book; `evaluation_as_written` verbatim; one point glossing it in
  neutral words; a second point when the Gross list carries the file (bearing `complicates` if the listing does not
  say unidentified).
