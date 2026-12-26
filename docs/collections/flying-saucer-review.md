# Flying Saucer Review (London, 1955 onward)

Flying Saucer Review (FSR) is a private British magazine about UFOs, founded in London in 1955. It is a magazine, not an
official file: its reports are the accounts and opinions of their writers and editors. Record: `col-flying-saucer-review`
(source datasheet `flying-saucer-review`). Narrative, editors and reception:
[flying-saucer-review-narrative.md](flying-saucer-review-narrative.md).

Being in this collection says only that an article appeared in the magazine. Views on the magazine are attributed
analyses, side by side.

<!-- xenograph:counts col-flying-saucer-review -->
<!-- /xenograph:counts -->

## 1. What it is

The scans are published by IAPSOP, an online archive of spiritualist and occult periodicals
(`doc-iapsop-flying-saucer-review-index`): 240 PDF files from vol. 1 no. 1 (Spring 1955) to vol. 51 no. 3 (Autumn 2006),
each with an OCR text layer, about 7 to 10 MB each. The magazine is presumed still in copyright. This archive cites the
issues, summarises articles in its own words and links to the scans; it copies no scans, page images or text.

The collection's "releases" are this archive's grouping of the issues by editor (section 4): a magazine has no releases
in the sense of a government file release. The collection format fits otherwise: `kind: other`, the publisher is a
private company, `members.events` are the existing events whose records cite an FSR article, and `members.documents` are
the article records.

**Source mix.** Proponent and UFO-research: the issues themselves, the IAPSOP catalogue entry, the UFO-Sverige lexicon.
Critical: Rogerson in Magonia. Reference: two Encyclopedia of Occultism and Parapsychology entries. Official: none (a
private magazine). Academic: none found. The critical and academic sides are thin.

## 2. The issues on IAPSOP

ISSUE_TABLE

## 3. Case index method

The magazine is read issue by issue. For each issue:

1. **Fetch** one PDF at a time from IAPSOP (at least five seconds between files), check the page count with `pdfinfo`
   (its Title metadata is often copied from another issue and should be ignored), and extract the text layer with
   `pdftotext -layout`. Page images (`pdftoppm`) are read wherever the text layer is unclear.
2. **Page numbers.** Each citation gives the printed page and the PDF page. Where the scan kept the page numbers, the
   offset between them is read off the pages (vol. 4 no. 1, 1958: printed = PDF - 2; vol. 14 no. 1, 1968: printed =
   PDF - 1). Where the edges were cropped (vol. 16 no. 5, 1970; vol. 18 no. 3, 1972), the printed pages are worked out
   from the contents list (printed = PDF - 1 in both) and marked as derived.
3. **List every case.** One row per sighting or encounter at a date and place, also for a sentence-long mention: local
   date, the date as printed, time, place, country, a one-line summary of what was reported (appearance and reported
   behaviour, no witness names), article title, author, printed and PDF pages, and how the issue treats it:
   - `first_hand`: the writer, or an investigator the article names, talked to the witnesses or visited the site, or the
     witness signs the account;
   - `translation`: translated or abridged from a named foreign source;
   - `press`: a retelling of newspaper or wire reports;
   - `passing`: a sentence or two, a list entry or a back-reference.
   A column says whether the article treats the case in substance. Theory with no dated case, adverts and book reviews
   that add no case are skipped. A line that cannot be read stays unread; nothing is guessed.
4. **Match** each row to the archive's events and reports by date (the local date within two days) and place.
   **Exact**: same date window and same locality, and the record describes the same sighting. **Possible**: same date
   window and the same region, or a month-only date with the same place, or a wave event whose places include it.
   **None**: anything else. A match by place name alone, with the date outside the window, is not a match.
5. **Records.** Each article that treats a case in substance becomes a document record (`kind: magazine_article`, id
   `doc-fsr-<yyyy>-<mm>-<author>-<slug>`, `part_of` the issue, printed pages, own-words summary, `verified_ocr` when read
   in the text layer). Where an existing event matches exactly and the article adds something (an investigation, a
   translation, a date or detail the event lacks), the document is added to that event's sources. No event is created
   from the magazine alone; unmatched cases go on a list of candidates for a full write-up.
6. **Second check.** Every row is checked again against the page (date, place, author, pages) and the errors counted
   before they are corrected.

Witnesses named in the magazine stay unnamed here unless the archive already names them for that case. Authors, editors
and officials acting in their role are named.

## 4. The issues grouped by editor

<!-- xenograph:releases col-flying-saucer-review -->
<!-- /xenograph:releases -->

## 5. Trial: four issues read case by case

TRIAL_SECTION

## 6. Still open

- Mastheads: when each editor's name first and last appears (`oq-fsr-editors-mastheads`).
- Missing numbers and the supplements and special issues not on IAPSOP (`oq-fsr-missing-issues`).
- Four doubtful IAPSOP labels (`oq-fsr-doubtful-labels`).
- The 236 issues not yet read case by case.
