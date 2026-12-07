# Area 51 (Groom Lake): topic hub

The record is `top-area-51` (`data/topics/area-51.yaml`); where this page and the records differ, the records win.
This hub lists what the archive holds on Area 51 as UFO literature uses it, and what it does not have yet.

<!-- xenograph:counts top-area-51 -->
| Kind | Count | Breakdown |
|---|---|---|
| Events | 9 | 1 encounters, 8 proceedings |
| Claims | 6 | 2 testimony_claim, 2 allegation, 1 identification, 1 theory |
| Documents | 45 | 30 verified, 10 located, 3 known_unlocated, 1 verified_ocr, 1 secondary_only |
| People | 20 |  |
| Collections | 0 |  |
| Analyses | 2 |  |
| Gaps (not in the archive yet) | 19 | 7 document, 3 event, 3 topic, 2 source_hunt, 2 claim, 1 analysis, 1 collection |
| Timeline entries | 30 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## What the topic covers

Area 51 is the map name for the test site at Groom Lake, Nevada, chosen in April 1955 to test the U-2
(`doc-cia-1992-u2-oxcart-history`, pp. 56-57). In UFO literature the name stands for two different stories, both
recorded here as claims with their versions and the arguments on each side:

| Claim | Kind | First found | Record |
|---|---|---|---|
| Spy-plane flights from the site produced many 1950s-60s UFO reports | identification | CIA history, 1992 | `clm-area-51-overflights-ufo-reports` |
| Alien technology or bodies are held and copied there | theory | Lear statement, 1987 (site not checked) | `clm-area-51-alien-technology` |
| Bob Lazar's account of work on alien discs at S-4 | testimony claim | KLAS-TV, 15 May 1989 | `clm-lazar-s4-account` |
| Element 115 as the fuel of those discs | testimony claim | KLAS account, 1989 | `clm-lazar-element-115` |
| The 2017 search of Lazar's business was about element 115 | allegation | Corbell film, 2018 | `clm-lazar-2017-search-element-115` |
| Hazardous waste was burned in open pits at the site | allegation | lawsuits filed 1994 | `clm-groom-lake-burn-pits` |

## Where the official record answers or bears on the claims

- The CIA's own history (1992, released in fuller form 2013) is the source of the spy-plane claim. Gerald Haines
  repeated it in 1997 (`ana-haines-1997-cia-role`). Mark Rodeghier (`ana-rodeghier-cia-u2-claim`), Patrick Gross
  (`ana-gross-2001-u2-counts`) and Stanton Friedman (`ana-friedman-2013-u2-explanation`) disputed it.
- At the 1997 "Case Closed" briefing, Col. John Haynes deflected questions about Area 51
  (`evt-usaf-case-closed-briefing-1997-06-24`). In 2024 AARO reported no empirical evidence of reverse-engineering
  programs (`ana-aaro-2024-hrr-vol1-findings`). The report does not name Lazar, S-4 or Area 51.
- The workers' lawsuits ended on the state secrets privilege and a presidential exemption (`doc-fr-1995-10-10-pd-95-45`,
  `doc-ca9-1998-01-08-kasza-v-browner`). Neither ruling addresses whether the burning took place.
- Element 115 was first made in 2003 and named moscovium in 2016 (`doc-physicstoday-2004-04-01-dubna-livermore`,
  `doc-iupac-2016-11-30-element-names`).

These answers are attributed in each claim's `status_notes`; the archive adds no verdict of its own.

## Culture

The 2019 KLAS retrospective (`doc-klas-2019-05-16-lazar-stampede`) follows Lazar's account into Rachel's tourist
trade and the Extraterrestrial Highway, dedicated in April 1996 (`doc-lvsun-1996-04-19-rural-highway`, not read).
Storm Area 51 (2019) is in the topic timeline. The Air Force statement is `doc-militarytimes-2019-07-17-storming-area-51`.
Turnout and arrests on 20-21 September are in `doc-abc7-ap-2019-09-20-area-51-gate` and
`doc-abc7-ap-2019-09-21-storm-area-51-winds-down`. The archive has no record type for a cultural event yet (see gaps).

## Not in the archive yet

The topic's `gaps` list is the work queue: `select kind, label, note from topic_gaps where topic_id = 'top-area-51'`.
