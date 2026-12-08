# v0.90.0

1 build branch merged. No new worked events.

- **`privsweep`.** Public wording cleanup: local file paths, machine names, account and phone mentions and workflow words in `data/`, `docs/`, `DESIGN.md` and one script under `context/` are reworded. 3551 data records and 107 files under `docs/` changed; no record files were added or deleted. 2723 location `identifier` values holding local paths were removed, and in 68 records the list of locations is shorter because duplicate local-copy entries were merged. No location URL was removed. `build/tidy.py` now reports such details in `data/` and `docs/`, and `validate/validate.py` counts each report as an error.

Not done yet: bare folder labels such as "text in extracted text" remain in the location or reading notes of several hundred document records, and a few notes still name a source list or folder kept outside the repository. The new check does not report these. Earlier commits and tags keep the previous wording.

No sources were added or re-read for this release.
