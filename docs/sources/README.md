# Source write-ups

This folder holds write-ups of single sources: a book, film, broadcast, video or podcast the archive has read (or
watched, or heard) in full, or analysed as a whole. Most sources are only cited for a page or a passage, and their
document record is enough. A write-up is for a work that has had a full read.

The [Books and media](../books-and-media.md) section (and [/media/](https://xenograph.org/media/) on the
website) links each listed work to its write-up automatically.

## Adding a write-up

1. Make sure the work has a document record in `data/documents/` with the right `kind` (`book`, `film`, ...) and,
   for anything other than a book, a `medium` from [schema/vocab/medium.yaml](../../schema/vocab/medium.yaml).
2. Record the reading in the document's `availability` block: status `verified` (or `verified_ocr` for an OCR text
   or machine transcript), `checked_on`, notes saying which edition or copy was read, and `depth: read_in_full`.
3. Write `docs/sources/<slug>.md`, where `<slug>` is the document ID without `doc-` (e.g.
   `docs/sources/kitei-2004-phoenix-lights-book.md`). Put this line near the top, naming the document:

   ```
   <!-- xenograph:source doc-kitei-2004-phoenix-lights-book -->
   ```

   A write-up covering two works (a book and its film) can carry two such lines.
4. Run `python build/tidy.py` (the Books and media list picks up the link), `python validate/validate.py` (0 errors)
   and `python site/check_site.py`.

## What goes in a write-up

- **What the work is:** author or maker, edition or cut read, length, where the copy came from (pointers only: never
  copy the work or long passages into the repository).
- **What it says,** chapter by chapter or segment by segment, in our own words, with page numbers or timestamps.
  Quotes short and rare.
- **What it relies on:** the documents, witnesses and other works it cites, linked by record ID in backticks.
- **Where it agrees or disagrees with other sources,** pointing to the event conflicts (`cf-...`) it bears on, and
  what it adds that is not found elsewhere.
- **Claims and analyses it puts forward:** each new argument is an attributed analysis record (`ana-...`) or a
  version on a claim record, not a verdict in the write-up.

The same neutral wording rules apply as everywhere else ([AGENTS.md](../../AGENTS.md) section 2): describe what the
work says and attribute it; the archive does not rate works or rank them.
