# v0.102.0

24 build branches merged on top of v0.101.0. New event write-ups: none. Counts below are what this release adds to v0.101.0.

Newspaper pages, topic hub and website:

- **`npfoldc5`.** Newspaper pages folded into existing events: 24 document records added and 3 changed, 4 analyses, 2 reports, 2 people and 2 new event stubs.
- **`npfoldc6`.** Newspaper pages folded into existing events: 28 document records added and 5 changed, 2 analyses, 1 report added and 3 changed, and 1 new event stub.
- **`hub-bluebook`.** New topic hub on Project Blue Book (`top-project-blue-book`) with a write-up, 2 claims added and 4 changed, 19 document records, 4 analyses and 8 people.
- **`sitefacts` and `sitebrowse`.** Parts two and three of the website redesign: browse by year and country, a Blue Book hub with year and case pages, event fact boxes, key documents, explanation camps and kind-of-case pages. `sitebrowse` came in with `sitefacts`.

Project Blue Book gap checks (each year's case listing compared with NARA's copy and the official count). Together they add a net 47 light reports and 31 Air Force evaluation analyses:

- **`bb1947gap`.** Three handwritten entries as light reports, comparison with Don Berliner's list, open question on the count.
- **`bb1948gap`.** The handwritten Columbus entry, corrected file numbers, updated open question.
- **`bb1949gap`.** File numbers 272-618 reconciled, open question on the missing unidentified cases.
- **`bb1950gap`.** Three reports and 2 analyses added, file numbers completed, month-by-month reconciliation.
- **`bb1951gap`.** Eight handwritten entries and 6 analyses added, month table, open question.
- **`bb1952gap`.** Twelve entries recovered from NARA's copy, 18 analyses added including evaluations on the Washington-area list, file-number run accounted for.
- **`bb1953gap`.** Four handwritten July entries, margin file numbers, count compared.
- **`bb1954gap`.** The handwritten Amarillo entry, a cross-check number corrected, the four-case difference recorded.
- **`bb1957gap`.** One handwritten not-case line, file-number table, open question on the count of 1,006.
- **`bb1958gap`.** The Black Sea entry recovered, September file numbers corrected, the 9-report difference compared by month.
- **`bb1959gap`.** File numbers 6220-6617 reconciled, open question on what the Air Force counted.
- **`bb1960gap`.** A 14th unidentified case, file numbers corrected and added, the handwritten Emmett entry, month-by-month reconciliation.
- **`bb1961gap`.** 574 case entries against the official 591; 564 case reports carry a file number. The 17 fewer are documented, not identified.
- **`bb1962gap`.** Listing compared with the official count; open question updated. No new reports.
- **`bb1963gap`.** File numbers added; open question on 394 case entries against 399. No new reports.
- **`bb1964gap`.** One entry found only on NARA's copy (Dayton, 14 August), number run 8661-9214, open question on the 23 fewer.
- **`bb1965gap`.** The Oak Park case and three not-case lines added; six continuation lines joined to their parent entries; number table and open question.
- **`bb1968gap`.** Twelve handwritten lines from NARA's copy; file numbers accounted for.
- **`bb1969gap`.** Cross-check on the Crittenden case, number run accounted for, open question updated. No new reports.

IDs changed in `bb1965gap`: joining continuation lines removed these report IDs that v0.101.0 had: `bluebook-1965-08-winnemucca-afs-tonopah-afs-nev`, `bluebook-1965-09-alhambra-california`, `bluebook-1965-09-cyprus-california`, `bluebook-1965-09-e-setauket-new-york`, `bluebook-1965-09-los-angeles-california` and `bluebook-1965-09-tustin-california`. Three others were renamed to include the second place (Fallon, 31 August; Los Angeles, 9 September; Northport, September), together with their evaluation analyses.

Merge fixes made for this release:

- Parallel branches had made separate document records for the same web page (Don Berliner's list, NICAP copy). The four new ones were folded into `doc-nicap-berliner-bluebook-unknowns-list`, which now lists all the parts read.
- The collection record's yearly figures for 1952, 1954, 1958 and 1965 were set to those in the write-ups.

Fold-in citation check (`npfoldc5`, `npfoldc6`, taken from the merged changes): all 52 document records added are referred to by other records; 12 of them only as event members. The branches' own lists of sources consulted were not available for this check.

Not done yet:

- The Blue Book light records are index-level entries, not worked events. Case files were not opened.
- The differences between the case listings and the official counts remain open questions.
- The 3 new events are stubs.
- Some yearly figures in the collection record still differ from the record files (for example 1966, as in v0.101.0, and the 1952 count of reports with a file number).
- The remaining three parts of the website redesign are not in this release.
- Items listed as not done in earlier releases about the Brazil dossiers were not addressed.

The sources behind these changes were not re-read for the release.
