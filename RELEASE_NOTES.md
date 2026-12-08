# v0.92.0

5 build branches merged. 20 new worked events.

- **`stubbatch15`.** Five event stubs expanded into worked events, each with a write-up and narrative.
  - Backyard orbs, northeastern United States, July 2025 (`evt-northeastern-orbs-2025`): 3 reports, 9 documents (0 of them not yet read), 2 person records, 3 analyses.
  - Cattle and other animal mutilation reports, 1970s (`evt-animal-mutilations-1970s`): 5 reports, 17 documents (5 of them not yet read), 9 person records, 11 analyses.
  - Apollo 16 crew observations and film, 1972 (`evt-apollo-16-1972`): 4 reports, 14 documents (3 of them not yet read), 8 person records, 8 analyses.
  - Apollo 14 crew observations, 1971 (`evt-apollo-14-1971`): 2 reports, 10 documents (2 of them not yet read), 5 person records, 6 analyses.
  - Archaeological dig at the Roswell debris field, 2002 (`evt-roswell-dig-2002`): 3 reports, 24 documents (7 of them not yet read), 8 person records, 9 analyses.
- **`stubbatch16`.** Five event stubs expanded into worked events, each with a write-up and narrative.
  - "AFSOC Kabul UAP Jul 2017" infrared video (`evt-kabul-2017-07`): 1 report, 4 documents (1 of them not yet read), 1 person record, 3 analyses.
  - Dark triangle over Bagram, Afghanistan, June 2002 (`evt-afghanistan-airborne-triangle-2002`): 1 report, 5 documents (1 of them not yet read), 3 person records, 4 analyses.
  - South Johnstone, Queensland, 5 November 1971 (`evt-south-johnstone-1971-11-05`): 1 report, 5 documents (3 of them not yet read), 4 person records, 2 analyses.
  - Les Nourradons, near Draguignan, 1971 (`evt-les-nourradons-1971`): 2 reports, 7 documents (1 of them not yet read), 6 person records, 4 analyses.
  - Le Malmont, Draguignan, 19 October 1973 (`evt-draguignan-malmont-1973`): 3 reports, 15 documents (3 of them not yet read), 11 person records, 4 analyses.
- **`privguard`.** No new events or sources. `validate/validate.py` now runs a privacy check (`validate/privacy.py`, with patterns and an allowlist as data files) that treats private details in records and public text as errors; it takes over the check that `build/tidy.py` made before. Documents, events, reports and analyses accept an `internal_notes` field, which the build leaves out of the website, API, SQLite and Parquet (the YAML itself stays public). 546 records changed. The optional private-names check was not run for this release (no names file was set).
- **`stubbatch6`.** Five event stubs expanded into worked events, each with a write-up and narrative. The record for DOW-UAP-PR117 (`doc-pursue-dow-uap-pr117`) says that its published description page was read and the video was not viewed; PR118 to PR122 say the same, although their availability status reads `verified`.
  - Drone over the Newport News naval yard (Fengyun Shi case), January 2024 (`evt-newport-news-yard-drone-2024-01`): 1 report, 13 documents (0 of them not yet read), 2 person records, 3 analyses.
  - USS Jackson, warning area W-291, 15 February 2023 (`evt-uss-jackson-2023-02-15`): 2 reports, 6 documents (0 of them not yet read), 2 person records, 4 analyses.
  - Drones over the Nevada National Security Site, October 2023 (`evt-nevada-nnss-drones-2023-10`): 1 report, 7 documents (1 of them not yet read), 1 person record, 1 analysis.
  - Colorado Springs object, February 2022 (`evt-colorado-springs-2022-02`): 4 reports, 10 documents (1 of them not yet read), 4 person records, 3 analyses.
  - Gulf of Oman encounter, 8 September 2021 (`evt-gulf-of-oman-2021-09-08`): 2 reports, 12 documents (0 of them not yet read), 2 person records, 4 analyses.
- **`stubbatch7`.** Five event stubs expanded into worked events, each with a write-up and narrative.
  - Britain and Ireland, New Year's Eve 1978 (`evt-uk-new-years-eve-1978-12-31`): 4 reports, 9 documents (0 of them not yet read), 8 person records, 6 analyses.
  - Northern-tier SAC bases and Falconbridge, October-November 1975 (`evt-sac-bases-1975-11`): 7 reports, 13 documents (1 of them not yet read), 14 person records, 7 analyses.
  - Loss of Lightning XS894 off Flamborough Head, 8 September 1970 (`evt-lightning-f6-crash-1970-09-08`): 2 reports, 14 documents (3 of them not yet read), 6 person records, 6 analyses.
  - Bear Point and Smithville, Nova Scotia, 25 November 1970 (`evt-bear-point-nova-scotia-1970-11-25`): 2 reports, 4 documents (2 of them not yet read), 5 person records, 1 analysis.
  - Navy report off Virginia: about 100 airborne objects and two surface systems, 2024-2025 (`evt-virginia-coast-navy-2025`): 1 report, 7 documents (0 of them not yet read), 2 person records, 3 analyses.

"Not yet read" counts member documents whose availability is `located`, `known_unlocated` or `sought`; documents counted as read may have been read only in part (see each record's `availability`).

Citation check: none of the merged branches is a fold-in to an existing write-up. In `stubbatch15`, `stubbatch16`, `stubbatch6` and `stubbatch7`, every added or changed document record is named by at least one other record under `data/`.

These notes were assembled from the merged records and commit messages; the sources behind them were not re-read for the release.
