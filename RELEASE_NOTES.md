# v0.86.0

6 build branches merged: 25 stubs compiled into worked events (24 encounters and 1 hearing), 20 new stubs, and small fixes from a read-through of the last two releases. Event counts below are the members of each record after the merge. Every compiled event has a write-up and a narrative. "Unread" means a document that is located, not located, sought or known second-hand.

- **`stubbatch9`.** Five encounters compiled; 20 reports, 36 analyses, 41 documents, 20 people. 6 new stubs (Gemini 11 and 12, Cape Kamenny 1967, three 1967 crescent evenings in the southern USSR).
  - Apollo 11, 1969: 3 reports, 14 documents (4 unread), 10 people, 11 analyses; 4 conflicts, 4 open questions.
  - Apollo 12, 1969: 5 reports, 16 documents (7 unread), 7 people, 9 analyses; 4 conflicts, 5 open questions.
  - Gemini 4, 1965: 3 reports, 8 documents (1 unread), 7 people, 7 analyses; 4 conflicts, 5 open questions.
  - Kislovodsk, 8 August 1967: 1 report, 7 documents (2 unread), 4 people, 4 analyses; 3 conflicts, 5 open questions.
  - Ladakh and neighbouring areas, 1968: 8 reports, 10 documents (1 unread), 5 people, 5 analyses; 6 conflicts, 6 open questions.
- **`stubbatch12`.** Five encounters compiled; 16 reports, 13 analyses, 15 documents, 11 people.
  - Phoenix amber lights, January-March 1997: 5 reports, 7 documents (1 unread), 4 people, 4 analyses; 2 conflicts, 3 open questions.
  - Phoenix amber lights, January 1998: 2 reports, 7 documents (2 unread), 3 people, 4 analyses; 2 conflicts, 3 open questions.
  - North Phoenix red lights, April 2008: 6 reports, 10 documents, 12 people, 5 analyses; 2 conflicts, 4 open questions.
  - Flying Tigers 73 near Anchorage, 1985: 1 report, 1 document, 1 person, no analyses; 3 open questions. This record rests on a single document.
  - Lake Huron shoot-down, February 2023: 3 reports, 16 documents (4 unread), 4 people, 8 analyses; 4 conflicts, 4 open questions.
- **`stubbatch10`.** Five encounters compiled; 14 reports, 20 analyses, 16 documents, 12 people. 11 new stubs for missions the sources mention (Gemini 11 and 12 are shared with `stubbatch9`).
  - Gemini 7, 1965: 3 reports, 11 documents (4 unread), 7 people, 6 analyses; 4 conflicts, 5 open questions.
  - Gemini 5, 1965: 4 reports, 8 documents (1 unread), 6 people, 4 analyses; 2 conflicts, 5 open questions.
  - Gemini 9, 1966: 1 report, 5 documents, 4 people, 2 analyses; 3 conflicts, 4 open questions. Sources are short and thin.
  - Mercury-Atlas 8, 1962: 4 reports, 6 documents (2 unread), 5 people, 5 analyses; 3 conflicts, 4 open questions.
  - Mercury-Redstone 4, 1961: 2 reports, 4 documents (1 unread), 2 people, 3 analyses; 1 conflict, 4 open questions.
- **`stubbatch13`.** Five encounters compiled; 7 reports, 13 analyses, 20 documents, 9 people, 2 context facts. 3 new stubs (Petrozavodsk 1977, Derzhavinsk 1979, Pereslavl-Zalessky 1990).
  - Tajik Air over Kazakhstan, 1994: 1 report, 6 documents, 3 people, 5 analyses, 1 context fact; 3 conflicts, 4 open questions.
  - Sary Shagan range, 1973: 1 report, 7 documents, 2 people, 2 analyses; 2 conflicts, 4 open questions.
  - Papua New Guinea, 1985: 2 reports, 4 documents (2 unread), 2 people, 2 analyses; 2 conflicts, 4 open questions.
  - Harare airport, 2008: 1 report, 4 documents, 1 person, 2 analyses; 1 conflict, 4 open questions.
  - Kapustin Yar, 1989: 2 reports, 6 documents (1 unread), 3 people, 2 analyses, 1 context fact; 3 conflicts, 4 open questions.
- **`coldread84`.** Small fixes: five proceedings now link their write-ups; internal working notes removed from public text; out-of-date "stub" labels and missing-hub entries removed from topic hubs; the JAL 1628 write-up now says 19 open conflicts and lists the one that was missing from its table.
- **`stubbatch11`.** Five events compiled; 26 reports, 35 analyses, 67 documents, 62 people. 2 new stubs (Crab Island 1977, a Mexican Air Force infrared video of 2004).
  - Colares reports, 1977-1978: 8 reports, 23 documents (10 unread), 15 people, 6 analyses; 3 conflicts, 3 open questions.
  - Operação Prato, 1977: 4 reports, 21 documents (5 unread), 10 people, 6 analyses; 6 conflicts, 4 open questions.
  - Brazil's "official UFO night", 1986: 8 reports, 19 documents (7 unread), 16 people, 8 analyses; 7 conflicts, 5 open questions.
  - Bariloche airliner approach, 1995: 6 reports, 15 documents (3 unread), 16 people, 7 analyses; 5 conflicts, 5 open questions.
  - Mexican Chamber of Deputies hearing, 12 September 2023 (a proceeding; it keeps its earlier ID `evt-mexico-2003-09-12`): 10 documents, 14 people, 8 analyses; 2 conflicts, 4 open questions.

**Settled at merge.**

- `evt-gemini-11-1966` and `evt-gemini-12-1966` had been created by two branches. Each stub now carries both sets of sources. Gemini 11 keeps the two dates (12 and 13 September) as conflicting.
- Two stubs for the Petrozavodsk sighting of 1977 are now one, `evt-petrozavodsk-1977-09-20`, with both sources.
- `doc-hynek-vallee-1975-edge-of-reality` and `person:scott-waring` had been created twice; each is now one record.

The duplicate search covered merge collisions and the titles of the new events, not the whole archive.

**Fold-in citation check.** None of these six branches is a fold-in of newspaper pages or other supplied sources, so there was none to run.

Checks run for the release: `build/tidy.py` and `validate/validate.py` (0 errors; 7 warnings, all about collection documents that no listed event holds). The site was built without the Pagefind index, because Pagefind is not installed on the release machine, and `site/check_site.py` on that build (12,942 pages) reported only the two missing index files. The search index and search itself were not run before the push; the deploy workflow builds the index and runs the checks before publishing.

These notes were written from the merged records and commit messages. The sources behind them were not re-read for the release.
