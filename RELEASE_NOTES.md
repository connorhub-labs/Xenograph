# v0.85.0

4 build branches merged: 15 stubs compiled into worked events and the first year of Project Blue Book light records. Event counts below are the members of each record after the merge. Every compiled event has a write-up and a narrative.

- **`stubbatch2`.** Five proceedings compiled; 8 new stubs. The branch adds 34 documents, 14 analyses and 28 people.
  - O'Brien committee review of Project Blue Book, 1966: 14 documents, 14 people, 3 analyses, 10 attributed statements; 4 open conflicts, 4 open questions.
  - Ground Saucer Watch FOIA suit against the CIA, 1977-1981: 14 documents, 8 people, 4 analyses, 4 statements; 5 open conflicts, 5 open questions.
  - National Press Club pilots' press conference, 12 November 2007: 14 documents (1 located but unread, 1 not located, 1 known second-hand), 17 people, 6 analyses, 14 statements; 5 open conflicts, 4 open questions.
  - House Homeland Security hearing on unmanned aircraft, 10 December 2024: 4 documents (1 located but unread), 14 people, 4 analyses, 10 statements; 1 open conflict, 4 open questions.
  - House Oversight hearing on drones over military installations, 29 April 2025: 8 documents, 9 people, 7 analyses, 9 statements; 2 open conflicts, 4 open questions.
- **`stubbatch4`.** Five encounters compiled; 6 reports, 13 analyses.
  - Navy F-18 flyby sphere, 2021: 1 report, 14 documents (1 unread), 2 people, 4 analyses; 2 open conflicts, 3 open questions.
  - Vandenberg AFB, 2005: 2 reports, 8 documents (1 not located, 1 sought), 1 person, 2 analyses; 2 open conflicts, 4 open questions.
  - Langley AFB triangle, 2012: 1 report, 7 documents (1 unread), 2 people, 3 analyses; 2 open conflicts, 4 open questions.
  - Eglin AFB, 13 February 2023: 1 report, 5 documents (1 unread), 2 analyses; 3 open questions.
  - Middle East MQ-9 sphere, 2022: 1 report, 14 documents (2 unread), 1 person, 6 analyses; 3 open conflicts, 3 open questions.
- **`stubbatch5`.** Five encounters compiled; 5 new stubs, and one duplicate Iraq stub merged away. The branch adds 8 reports and 13 analyses.
  - Iraq, 20 May 2022: 1 report, 4 documents, 2 analyses; 2 open conflicts, 4 open questions.
  - Senior intelligence official's sightings, late 2025: 3 reports, 42 documents (31 located but unread), 4 people, 4 analyses; 5 open conflicts, 5 open questions.
  - South Asia MQ-9 trail video, 15 January 2023: 1 report, 13 documents (2 unread), 1 person, 3 analyses; 2 open conflicts, 4 open questions.
  - Pantex plant object, September 2015: 1 report, 9 documents, 4 analyses; 3 open conflicts, 5 open questions.
  - Small drone, Langley AFB, July 2017: 2 reports, 5 documents, 1 person, 1 analysis; 2 open conflicts, 3 open questions.
- **`bb-pilot`.** Project Blue Book light records for 1952: 1,341 new reports (1,342 with the existing O'Hare report), 1,159 Air Force evaluation analyses, 11 documents, a collection write-up and the pipeline in `tools/bluebook/`. These are index-only records transcribed from page images of the case listing by a model: no case file was opened, and the listing gives no description of what was seen. Some file numbers rest on a single margin reading and may be off by one entry; each record says which. Other years are not done. The gap between the listing and the Air Force's yearly count for 1952 is open (`oq-bb-listing-vs-official-count`), and the UFO-research and skeptic literature is not yet linked case by case.

**Settled at merge.**

- `person:carlos-gimenez` and `person:john-mcguire` had been created twice; each record now keeps both sources. The role shown is `subcommittee chairman` for Gimenez and `subcommittee member` for McGuire; roles at each hearing stay on the event records.
- `doc-aaro-2024-official-uap-imagery-page` had been created by two branches; the one record carries both readings.
- `doc-west-2022-05-25-great-expectations` is kept for an article also added as `doc-skepticalinquirer-2022-05-great-expectations`.
- The PURSUE write-up's stub list no longer names the merged-away Iraq ID.

The duplicate search covered identical document URLs and merge collisions, not the whole archive.

**Fold-in citation check.** None of these four branches is a fold-in of newspaper pages or other supplied sources, so there was none to run.

Checks run for the release: `build/tidy.py` had nothing left to do and `validate/validate.py` gave 0 errors (7 warnings, all about collection documents that no listed event holds; the new one is Project Blue Book's). The site was built without the Pagefind index (12,418 pages, about 393 MB), because Pagefind is not installed on the release machine; `site/check_site.py` on that build reported only the two missing index files. The search index and search itself were not run before the push; the deploy workflow builds the index and runs the checks before publishing.

`bb-pilot` had been set aside by the release script for a failed site check. That failure did not appear in the check above, and its log was not available to the release session, so its cause is not known.

These notes were written from the merged records, write-ups and commit messages. The sources behind them were not re-read for the release.
