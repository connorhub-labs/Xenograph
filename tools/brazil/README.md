# Brazil dossier light records

Builds light reports from the Air Force UFO dossiers at the Arquivo Nacional (collection `col-brazil-arquivo-nacional-ovni`).
Rules: AGENTS.md. Source datasheet: `data/sources/brazil.yaml`.

1. Scans are downloaded from the archive's file server (`.../BR_DFANBSB_ARX/0/0/<code>/..._d0001de0001.pdf`, no login) in
   parts of about 300 pages; the PDF text layer is extracted with PyMuPDF.
Dossiers from ARX.0.0.710 on are mostly image-only forms with no text layer: they are rendered to images and
transcribed from them, and the date, place and state of every form are checked a second time on the image
(`--images` makes the generator say so).

2. A model reads each dossier (text first, page image where the OCR is unclear) into rows of 17 tab-separated columns:
   `code, pages, doc_type, outlet_or_author_role, obs_date, obs_time, place, state, observer_type, seen, duration, radar,
   photo, official_assessment, assessor, quality, notes`. Names of private people are never written; a page that is not
   a sighting gets `not_a_sighting` in `notes`.
3. `python tools/brazil/generate.py <rows_dir> <repo_root> <pages.tsv> --extractor <model>@<date>` writes one document per
   dossier, one report per Brazilian occurrence (`data/reports/brazil/<year>/`), one analysis per quoted assessment, and
   adds them to the collection's members. It skips foreign cases and multi-place summaries, and never overwrites a file.
4. `python build/tidy.py`, `python validate/validate.py` (0 errors), `python site/check_site.py`.

Done so far: ARX.0.0.60-177, 178-182, 185-195, 197, 264-690, 709 (in part only) (183-184 are the Pará register, 196 has no scan, 245-263 are the 1986 night),
3-5, 7-11, 198-244 (those without event documents), 710-741, 744-888 (712, 742 and 743 returned HTTP 404) and 889-932
(933-940 returned HTTP 404). A row whose notes start `duplicate_of: <report id>;` makes a document but no report.
When one dossier holds several rows, give the extra rows a suffix on the code (`0280-2`) so report IDs stay unique.

`generate_images.py <rows_dir>` takes the same 17 columns for rows read from the page images (`_pages.tsv` in the same
folder); its records are marked `verified`.
