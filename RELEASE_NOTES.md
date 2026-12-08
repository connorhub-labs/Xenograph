# v0.84.0

6 build branches merged: three new topic hubs, one newspaper fold-in, and four stubs compiled into worked events. Counts below are the members of each record after the merge.

- **`hub-crashretrievals`.** New topic hub on crash-retrieval accounts, with a write-up: 28 events (10 of them stubs), 16 claims (7 new), 59 documents, 60 people, 95 analyses; 22 listed gaps. Of the 59 documents, 15 are not located, 12 are located but unread and 6 are known second-hand.
- **`npfold7`.** Second batch of newspaper pages folded into six events (Battle of Los Angeles, Coyne, Walton, JAL 1628, Kecksburg, O'Hare 2006): documents, report details, analyses, conflicts, drift rows and write-up additions. After removing the duplicates described below it adds 35 documents, 7 analyses and 2 stubs. All 19 ProQuest articles in the archive copy are cited. The JAL 628 stub also gained a newspaper reference.
- **`hub-mj12`.** New topic hub on MJ-12, with a write-up: 4 claims, 18 analyses, 47 documents, 34 people, 3 events (1 stub); 18 listed gaps. Of the 47 documents, 21 are located but unread, 8 are not located and 1 is known second-hand.
- **`hub-alientech`.** New topic hub on alien technology and reverse-engineering accounts, with a write-up: 17 events (4 stubs), 13 claims (3 new), 79 documents, 50 people, 44 analyses; 20 listed gaps. Of the 79 documents, 16 are located but unread, 8 are not located and 3 are known second-hand.
- **`p-jal1628`.** JAL 628, 11 January 1987, compiled from its stub, with write-up and narrative: 2 reports, 14 documents, 11 people, 4 analyses; 9 open conflicts, 8 open questions. UPI's story is located but unread and the Japanese press has not been searched. Three of the 14 documents are newspaper items from the fold-ins; they are listed as members, but the write-up, narrative, timeline and conflicts have not been revised against them.
- **`stubbatch3`.** Three stubs compiled, each with a write-up and a narrative, and one stub merged away:
  - House Armed Services Tactical Air and Land Forces subcommittee hearing, 1 May 2025: 4 documents, 11 people, 1 analysis, 13 attributed statements; 2 open conflicts, 4 open questions.
  - Night-vision 'triangles' off the U.S. West Coast, 2019: 2 reports, 10 documents, 5 people, 6 analyses; 3 open conflicts, 5 open questions.
  - Federal agents' sightings, western United States, October 2023: 8 reports, 25 documents (9 located but unread), 7 people, 3 analyses; 6 open conflicts, 6 open questions.
  - The Australia Cessna 1978 stub is merged into the Valentich event.

**Duplicates folded at merge.** Branches built in parallel (and one built beside v0.82.0's `npfold6`) had recorded some items twice. The first ID in each pair is kept, with the facts and refs of both:

- `doc-latimes-1942-02-28-questions-answered` (also had `...-letters-questions-answered`)
- `doc-azrepublic-1975-11-12-many-in-area-doubt` (`...-ufo-incident-many-in-area-think`)
- `doc-azrepublic-1975-11-12-snowflake-ufo-rider` (`...-ufo-traveler-phone-booth`, another edition's headline)
- `ana-gillette-1942-02-28-ball-lightning` (`...-globular-cloud`); the wording was rechecked on the article image
- `ana-wagman-1965-geminid-meteor` (`...-geminid-fireball`)
- `ana-flake-1975-walton-engineered` (`ana-sanford-flake-1975-walton-family-arranged`)
- `evt-western-us-fireball-reports-1965-12-09` (stub `evt-humboldt-county-california-fireball-1965-12-09`)
- `doc-debrief-2023-06-05-retrieved-non-human-craft` (`...-grusch-non-human-craft`); recorded as read through a page-fetch summary
- `anon:grusch-2023-jonathan-grey` (`anon:debrief-2023-jonathan-grey`)

**Not settled.** `doc-newsnation-2025-01-18-barber-special` and `doc-newsnation-2025-01-barber-skywatcher` may be the same broadcast; both are kept because the second has no air date. The duplicate search was done by hand on the overlapping subjects, not across the whole archive.

**Fold-in citation check (`npfold7`).** The job's own result file could not be read from the release session, so the check used the downloaded sources: every page image in the six events' newspaper folders that carries an image ID (56, from both newspaper batches) and all 19 ProQuest articles are cited by a document record.

Checks run for the release: `validate/validate.py` gave 0 errors (6 warnings). The site was built without the Pagefind index, because Pagefind is not installed on the release machine; `site/check_site.py` on that build reported only the two missing index files. The search index and the search itself were not run before the push; the deploy workflow builds the index and runs the checks before publishing.

These notes were written from the merged records and commit messages. Apart from the one article image named above, the sources behind them were not re-read for the release.
