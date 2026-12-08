# v0.83.0

2 build branches merged. 5 events compiled from their stubs; the website has new navigation and search.

- **`stubbatch1`.** Five stubs compiled, each with a write-up and a narrative (counts are the event record's members):
  - Tunguska, 30 June 1908: 5 reports, 19 documents, 15 people, 10 analyses; 4 open conflicts, 5 open questions. 8 documents are not read directly (6 second-hand, 2 not located).
  - Venice and Mestre, August 1936: 1 report, 15 documents, 9 people, 7 analyses; 3 open conflicts, 5 open questions. 4 documents are not read directly (2 second-hand, 1 not located, 1 located but unread).
  - Apollo 17, 1972: 5 reports, 19 documents, 7 people, 12 analyses; 4 open conflicts, 6 open questions. 4 documents are not read directly (3 located but unread, 1 second-hand).
  - Morocco, 18-19 September 1976: 2 reports, 11 documents, 11 people, 8 analyses; 5 open conflicts, 6 open questions. 2 documents are not read directly (1 located but unread, 1 second-hand).
  - STS-80, 1996: 2 reports, 11 documents, 7 people, 6 analyses; 4 open conflicts, 6 open questions. 3 documents are located but unread.
- **`sitenav`.** Header search box and one main menu on every page, breadcrumbs, an events hub (by decade, country and A to Z, stubs apart), Government, Method and Data pages, a sticky table of contents with previous / next links on event pages, and hiding of categories that have no compiled event. Search is now a Pagefind full-text index with filters. It replaces the v0.82.0 search page; the v0.82.0 API (including `search.json`), structured data, sitemaps, `robots.txt` and `llms-full.txt` stay.

No fold-in branches in this release.

Checks run for the release: `validate/validate.py` gave 0 errors (6 warnings). The site was built without the Pagefind index, because Pagefind could not be installed on the release machine; `site/check_site.py` on that build reported only the two missing index files. The search index and the search itself were not run before the push; the deploy workflow builds the index and runs the checks before publishing.

These notes were written from the merged records and commit messages; the sources behind them were not re-read for the release.
