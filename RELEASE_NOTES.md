# v0.76.0

One book read in full and folded into an existing event, one stub compiled into a worked encounter, and a new Books and media section. Counts are from the event records and the generated blocks after merging.

- **Kitei, *The Phoenix Lights*, revised edition 2010 (`fullentry-kitei`).** Document `doc-kitei-2010-phoenix-lights-revised` and a source write-up ([docs/sources/kitei-2010-phoenix-lights.md](docs/sources/kitei-2010-phoenix-lights.md)). Adds 25 lead documents, 9 attributed analyses (the author's four arguments and five opinions known through the book), 4 reports (and details on 5 others), 10 people entries and 13 stubs. `evt-phoenix-lights-1997` now has 18 reports, 80 documents, 55 people entries, 33 analyses, 1 context record, 27 source conflicts (all open) and 14 open questions. **Not done:** the book was read once from reader screenshots and the notes were not checked again against the page; it shows no printed page numbers; the lead documents were not read; the five reported opinions are `secondary_only`; the 2004 edition was not read; the stubs are not compiled.
- **'Go Fast' infrared video, January 2015 (`gofast2015`).** `evt-gofast-roosevelt-2015-01` (`in_progress`; stub promoted, ID kept), with a write-up and a narrative: 2 reports, 36 documents, 12 people entries, 13 analyses, 1 link, 8 source conflicts (all open), 7 open questions. Adds 12 documents and one stub (`evt-pacific-northwest-f15-2017-10`). **Not done:** the video was not viewed; Graves's 2023 written statement was not re-read; Elizondo's book is read only through The Daily Grail; the 2015 e-mail is `sought` and the original recording `known_unlocated`; no context records.
- **Books and media section (`mediasection`).** Documents gain an optional `medium` (new vocabulary `schema/vocab/medium.yaml`) and `availability.depth`. A generated list is in [docs/books-and-media.md](docs/books-and-media.md), on the website at `/media/` and as `/data/media.json`: 283 works listed, of which 7 are marked read in full; 172 footage and recording documents are counted but not listed. **Not done:** a listing does not mean a work was read; the depth column says how far each one was.

Changes made while merging:

- `evt-gimbal-2015-01-21` was compiled in v0.75.0 after the Go Fast branch started. The compiled record is kept, and `evt-gofast-roosevelt-2015-01` is added to its `referenced_by`.
- The Gimbal and Go Fast write-ups and the note on `lnk-roosevelt-workups-2014-2015` no longer call Gimbal or Go Fast a stub or say Gimbal has no report record. Two `part_of_wave` links now cover the Theodore Roosevelt work-ups (that one, over reports, and `lnk-gimbal-roosevelt-workups-2014-2015`, over events).
- Seven film documents were given a `medium`.
- One line of the Go Fast write-up now says the original recording is "no longer available" (AARO), matching the document record.

Known and not changed: some earlier write-ups of hearings, briefings and releases still call the Gimbal or Go Fast events stubs.
