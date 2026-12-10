# v0.100.0

18 build branches merged. New write-ups: 14.

- **`bb1961`.** Project Blue Book 1961 case listing: 720 light reports, 573 Air Force evaluation analyses, 2 new documents; write-up section.
- **`bb1962`.** 1962: 622 light reports, 468 evaluation analyses, 3 new documents; write-up section.
- **`bb1963`.** 1963: 621 light reports, 394 evaluation analyses, 3 new documents; write-up section.
- **`bb1964`.** 1964: 790 light reports, 538 evaluation analyses, 4 new documents; write-up section.
- **`bb1965`.** 1965: 1,164 light reports, 873 evaluation analyses, 6 new documents; write-up section.
- **`bb1966`.** 1966: 1,262 light reports, 1,079 evaluation analyses, 9 new documents; write-up section.
- **`bb1967`.** 1967: 1,214 light reports, 938 evaluation analyses, 10 new documents; write-up section.
- **`bb1968`.** 1968: 502 light reports, 373 evaluation analyses, 4 new documents; write-up section.
- **`bb1969`.** 1969: 163 light reports, 142 evaluation analyses, 3 new documents; write-up section.
- **`brazil-fullread4`.** Arquivo Nacional dossiers ARX.0.0.370-482: 142 light reports, 113 document records, 11 analyses.
- **`brazil-fullread5`.** ARX.0.0.483-618: 144 light reports, 136 document records, 3 analyses.
- **`stubbatch32`.** Five stubs expanded and marked `in_progress`: Gulf of Aden (4 September 2020), Persian Gulf (16 September 2020), Gulf region (2 October 2020), Arabian Sea (15 October 2020), Persian Gulf (2 November 2020). Event members: 6 reports, 18 documents, 12 analyses.
- **`stubbatch33`.** Four events expanded, with write-ups: East China Sea (9 June 2021), Iraq (6 May 2022), Syria (30 May and 31 July 2022). Event members: 5 reports, 19 documents, 10 analyses.
- **`stubbatch34`.** Five stubs compiled and marked `in_progress`: Iraq (1 December 2022), Syria (21 February 2023), East China Sea (2023), Indo-Pacific (2023), Gulf of Oman (7 June 2024). Event members: 6 reports, 15 documents, 12 analyses. The duplicate stub `evt-gulf-of-oman-2024` was merged into `evt-gulf-of-oman-2023`.
- **`siteschema`.** Event fact-box fields (`case_types`, `duration`, `witnesses_summary`, `objects_summary`, `explanation_families`) and `family` on analyses, with schema, two vocabularies, validator checks, bad fixtures, three dataset tables and a how-to; first 23 events filled.
- **`sitetag1`, `sitetag2`, `sitetag3`.** Fact-box fields on further events. With `siteschema`, 199 of 494 events carry `case_types`, 177 carry explanation families, and 1,352 analyses name a family.

Merge fixes made for this release:

- NARA 1976 roll table page citations on the T1206 roll records 61-84 were checked on the page images: rolls 61-80 are on PDF p. 6 and 81-84 on p. 7.
- "Deluth" on rolls 65 and 68 and "Sahanna" on roll 63 follow the index's own spelling.
- `pages_read` on the two later case-listing documents now covers the years their light records rest on.
- Eight analyses had received two `family` values from the tag branches; each now has one, so no family is left empty. An analysis that sits on two events with different family lists is grouped on one of them only.

Fold-in citation check (Blue Book and Brazil branches, taken from the merged changes): every document record added is cited by another record or listed by its collection. 11 dossier records from `brazil-fullread4` and 7 from `brazil-fullread5` are listed by their collection but cited by no other record. The branches' own lists of sources consulted were not available for this check.

Not done yet:

- The Brazil and Blue Book light records are catalog-level entries, not worked events.
- The ten events from `stubbatch32` and `stubbatch34` are `in_progress`.
- 295 events have no fact-box `case_types`.
- `schema/vocab/light.yaml` has a second `beam` definition with no `id` line, so one definition overrides the other (present before this release).
- `pages_read` on `doc-nara-1976-t1206-roll-1-index` does not list the NARA listing pages for every year of the light records.

The sources behind these changes were not re-read for the release, apart from the roll table pages above.
