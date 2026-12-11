# v0.101.0

11 build branches merged on top of v0.100.0. New event write-ups: none. Counts below are what this release adds to v0.100.0.

- **`brazil-fullread7`.** Arquivo Nacional dossiers from ARX.0.0.710 to 888 (712, 742 and 743 returned HTTP 404): 174 light reports, 175 document records, 4 analyses.
- **`siteui`.** First of six parts of a website redesign: new header and footer, reader wording with titles in place of record IDs in links, summary blocks on case, document, report and explanation pages, reworked home page and search, shorter collection pages. The site check now looks for the AI links in the footer, and a link to a private person's page may read as their label.
- **`npfoldc4`.** Newspaper pages folded into existing events: 71 document records, 13 analyses, 6 reports, 16 people and 21 new event stubs; 17 existing reports and 20 existing events changed.
- **`brazil-fullread8`.** Dossiers ARX.0.0.889-932, 3-5, 7-11, and light records for those in 198-244 that had no document record: 90 document records, 74 light reports, 5 analyses.
- **`bb1955gap`.** Project Blue Book 1955: four handwritten entries found only in NARA's copy of the listing, 1 analysis, and open questions on the count difference.
- **`bb1966gap`.** Gap check of the 1966 case listing against NARA's copy: 5 light reports and 3 analyses beyond v0.100.0, revised write-up section and open question.
- **`bb1956gap`.** Project Blue Book 1956 gap check: file numbers compared with the monthly tally, 1 document record added and 2 updated, open question on the missing count.
- **`brazil-fullread6`.** Dossiers ARX.0.0.619-690 and part of 709: 68 light reports, 73 document records.
- **`artcatch1`.** Periodical, magazine and book records read or searched for: 39 document records moved to a verified status (28 read in full, 11 pages checked), search notes added to others, 13 analyses added and 12 changed, with related changes to events, reports, claims and topics.
- **`bb1967gap`.** Gap check of the 1967 case listing: 2 handwritten entries from NARA's copy, with 2 light reports and 2 analyses beyond v0.100.0.
- **`bb1967gap2`.** 1967 file numbers 11246-12190 compared with the official monthly tally; 1967 open questions updated.

Merge fix made for this release: the Alexander 2019 analysis of the Falcon Lake case was re-read in `artcatch1` and no longer states an allergic-reaction explanation, so its `family: allergy` tag and the matching explanation family on the event, added in v0.100.0, were removed.

Fold-in citation check (`npfoldc4`, `artcatch1`, taken from the merged changes): every document record added or changed is cited by a record other than a collection. The branches' own lists of sources consulted were not available for this check.

Not done yet:

- The Brazil and Blue Book light records are catalog-level entries, not worked events.
- The 21 new events from `npfoldc4` are stubs.
- Brazil dossiers ARX.0.0.691-708 are not in this release, and 709 was read only in part.
- The official yearly counts for 1955, 1956, 1966 and 1967 differ from the case listing; these remain open questions.
- The other five parts of the website redesign are not in this release.
- Items listed as not done in v0.100.0 about the `in_progress` events, events without fact-box `case_types` and the duplicate `beam` definition were not addressed.

The sources behind these changes were not re-read for the release.
