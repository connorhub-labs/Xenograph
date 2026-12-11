# Project Blue Book (with Sign and Grudge): topic hub

The record is `top-project-blue-book` (`data/topics/project-blue-book.yaml`); where this page and the records differ, the
records win. This hub covers the US Air Force programme for receiving and evaluating UFO reports, from the 1947 wave
through Project Sign (1948), Project Grudge (1949-1951) and Project Blue Book (1952-1969), to the closure announced on
17 December 1969. Each statement below names the record it comes from. The sightings themselves are not retold here:
they are in the collection `col-project-blue-book` (write-up [docs/collections/project-blue-book.md](../collections/project-blue-book.md))
and in their own events. The archive does not say what the reports were, and it does not rank the Air Force's position
against its critics.

<!-- xenograph:counts top-project-blue-book -->
| Kind | Count | Breakdown |
|---|---|---|
| Events | 30 | 20 encounters, 10 proceedings, 3 stubs |
| Claims | 6 | 4 allegation, 1 testimony_claim, 1 theory |
| Documents | 63 | 24 verified, 19 located, 13 verified_ocr, 6 known_unlocated, 1 secondary_only |
| People | 48 |  |
| Collections | 1 |  |
| Analyses | 24 |  |
| Gaps (not in the archive yet) | 17 | 9 document, 4 source_hunt, 2 analysis, 1 event, 1 other |
| Timeline entries | 22 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## What the topic covers

The hub gathers the programme's origins, leaders and scientific consultant; its reviews (the Robertson panel, the
O'Brien committee, the University of Colorado study and the National Academy of Sciences review); its reporting rules
(AFR 200-2, JANAP 146, AFR 80-17); its statistics and how they were counted; what happened to the files after 1969; and
the arguments about all of this. The arguments are recorded as six claims:

| Claim | Kind | First found | Record |
|---|---|---|---|
| In 1948 Sign staff sent up a Top Secret estimate with an interplanetary conclusion, which Gen. Vandenberg returned and which was later destroyed | testimony claim | Ruppelt's book, 1956 | `clm-project-sign-estimate-of-the-situation` |
| The reports Blue Book left unidentified show nothing beyond present science; poor information accounts for much of the remainder | theory (the Air Force position) | Special Report No. 14, dated 5 May 1955 | `clm-blue-book-unknowns-explainable` |
| Blue Book handled the public side while reports that mattered to national security went through other channels | allegation | Fawcett and Greenwood, *Clear Intent*, 1984 | `clm-blue-book-a-front` |
| The CIA-sponsored Robertson panel (1953) set a policy of reducing public interest that shaped Blue Book afterwards | allegation | CIA reply to Davidson and Keyhoe, 4 Apr 1958 | `clm-robertson-panel-set-ufo-policy` |
| The Colorado study was designed or run to reach a negative conclusion so that Blue Book could close | allegation | *Washington Star*, 1 May 1968 (NICAP) | `clm-condon-study-predetermined` |
| The Air Force holds UFO evidence it does not release | allegation | Keyhoe, *True*, January 1950 | `clm-air-force-withholding-ufo-facts` |

The last four are shared with `top-cover-up-claims`, which treats the wider subject of secrecy; the first two are new
with this hub.

## The programme, 1947-1969

### Origins: 1947, Twining and Project Sign

- **The 1947 wave.** Kenneth Arnold's report of 24 June 1947 near Mount Rainier (`evt-arnold-mount-rainier-1947-06`) was
  followed by a summer of reports. The wave itself has no event record yet; it is a topic gap. The Blue Book listing for
  1947 holds Arnold, Maury Island (`evt-maury-island-1947-06-21`, a stub), Hungary (`evt-hungary-silver-balls-1947-06`)
  and Portland, Oregon (`evt-portland-oregon-1947-07-04`). It has no entry for Roswell (collection write-up, 1947
  section; see `top-roswell`).
- **The Twining memo, 23 September 1947.** Lt. Gen. Nathan Twining of Air Materiel Command sent the commanding general of
  the Army Air Forces (attention Brig. Gen. George Schulgen) his command's opinion on the "flying discs", recommending a
  directive giving a detailed study a priority, a classification and a code name (`doc-twining-1947-09-23-memo`,
  located, read here only in a web summary). This is a different memo from the disputed 1954 Cutler-Twining memo of the
  MJ-12 papers (`top-mj-12`).
- **Project Sign.** A directive of 30 December 1947 over Maj. Gen. L. C. Craigie's name set up the project at Air
  Materiel Command with priority 2A, a restricted classification and the code word SIGN
  (`doc-craigie-1947-12-30-sign-directive`, as printed in the Condon Report's Appendix S; located). Tulien and Swords
  put the start of work in late January 1948 (`doc-tulien-sohp-usaf-ufo-programs-sign`,
  `doc-swords-2000-jufos-project-sign-estimate`; both located). The exact day is not established. Robert R. Sneider
  is named as the officer who led Sign; sources differ on his rank (`person:robert-sneider`).
- **The 1948 cases.** Sign's year included Mantell (`evt-mantell-kentucky-1948-01-07`), Chiles-Whitted at Montgomery,
  Alabama (`evt-montgomery-alabama-1948-07-24`, a stub) and the Gorman light chase at Fargo
  (`evt-fargo-gorman-1948-10-01`, a stub).
- **The Estimate of the Situation.** Ruppelt's 1956 book is the earliest telling found of a thick Top Secret estimate
  concluding that the objects were interplanetary, sent up to Gen. Hoyt Vandenberg, returned for lack of proof and later
  destroyed (`doc-ruppelt-1956-report-on-ufos`). Swords (2000) dates it to September 1948, attributes it to Sneider's
  team and adds Dewey Fournet as a second officer who saw it in 1952. As Swords reports, the Pentagon denied that such a
  document existed, and no copy has been produced. Kevin Randle (2012) questions whether the cases said to underlie it
  carry an interplanetary conclusion. All of this is `clm-project-sign-estimate-of-the-situation`; see the claims section
  below.
- **Sign's report.** Sign's closing technical report, F-TR-2274-IA, is dated February 1949
  (`doc-amc-1949-02-project-sign-report`, located; not read here).

### Project Grudge, 1949-1951

- **The rename.** Ruppelt gives an order of 11 February 1949 renaming Sign as Grudge (`doc-ruppelt-1956-report-on-ufos`,
  ch. 4). Swords places the change about six days after a Pentagon report of 10 December 1948
  (`doc-swords-2000-jufos-project-sign-estimate`). Topics have no conflicts field, so both dates stand as the open question
  `oq-pbb-grudge-rename-date`; neither is preferred.
- **The Grudge report.** The Air Materiel Command report of August 1949 (`doc-amc-1949-08-project-grudge-report`,
  verified on the pages read) is in the archive, as is Grudge's Status Report No. 1 of 30 November 1951
  (`doc-grudge-1951-11-30-status-report-1`). Lt. Jerry Cummings was the officer on Grudge before October 1951
  (`person:jerry-cummings`).
- **Reorganization.** Ruppelt writes that Grudge was reorganized under him on 27 October 1951. Cases of the period
  include McMinnville (`evt-mcminnville-oregon-1950-05-11`) and the Lubbock Lights (`evt-lubbock-lights-1951`).

### Ruppelt's Blue Book and the 1952 wave

- **The start.** The National Archives says Maj. Gen. Charles Cabell ordered Blue Book in March 1952
  (`doc-nara-2019-12-05-blue-book-50th`); the Air Force fact sheet says the project began in 1953
  (`doc-usaf-ufo-fact-sheet-attachment-2`). Both are kept as `cf-bb69-bluebook-start` on the closure event
  (`evt-usaf-blue-book-termination-1969-12-17`), open; the next step there is the 1952 order itself.
- **1952.** The busiest year in the programme's figures (1,501 reports, 303 unidentified, by the fact sheet) included the
  Tremonton film (`evt-tremonton-film-1952-07-02`), the Washington radar and visual sightings of July
  (`evt-washington-dc-1952-07`), Maj. Gen. John Samford's press conference of 29 July
  (`evt-samford-press-conference-1952-07-29`) and Flatwoods (`evt-flatwoods-west-virginia-1952-09-12`). The O'Hare Air
  Police report (`evt-ohare-tower-sighting-1951`) is a 29 June 1952 case later retold as a 1951 tower report.
- **Ruppelt** (`person:edward-ruppelt`) headed the project until August 1953. His book (1956, revised 1960:
  `doc-ruppelt-1956-report-on-ufos`, `doc-ruppelt-1960-report-on-ufos-revised`) is the main insider account of these
  years; his papers as published by Hall and Connors (`doc-hall-connors-2000-ruppelt-summer-of-saucers`) were read in
  part.

### The Robertson panel and the reporting rules, 1953-1954

- **The panel.** A scientific panel convened by the CIA and chaired by H. P. Robertson met on 14-17 January 1953 and
  reviewed Air Force cases (`evt-robertson-panel-1953-01`; Durant's report, `doc-cia-1953-02-16-durant-report-robertson-panel`,
  verified_ocr; `ana-robertson-panel-1953-conclusions`). Ruppelt remembered a panel that recommended a much larger Blue
  Book staffed by experts, which never happened (`ana-ruppelt-1956-robertson-panel-account`). Whether the panel set
  later policy is `clm-robertson-panel-set-ufo-policy`, which records no proponent or critic analyses yet, only
  analyses bearing on it and its status notes.
- **AFR 200-2.** The regulation of 26 August 1953, amended on 2 November 1953 and reissued on 12 August 1954, gave Air
  Defense Command (through the 4602d Air Intelligence Service Squadron) the field investigation, gave the Air Technical
  Intelligence Center the analysis afterwards, and allowed release to the press only of reports positively identified as
  familiar objects (`doc-usaf-afr-200-2-1954-08-12`, located; read only through a web summary). Later editions (1958,
  1959, 1962) are a topic gap.
- **JANAP 146.** The joint reporting instructions covered urgent reports by pilots and mariners
  (`doc-janap-146c-1954-03`, known but not located). What the texts said about penalties has not been read and is not
  stated here.
- **Officers after Ruppelt.** Lt. Robert Olsson (interim, 1953-54), Capt. Charles Hardin (March 1954 to 1956), Capt.
  George Gregory (1956-58), Maj. (later Lt. Col.) Robert Friend (about 1958 to early 1963) and Maj. Hector Quintanilla
  (August 1963 to the end), per NICAP's list relaying Jerome Clark (`doc-nicap-who-was-blue-book-heads`, located;
  `doc-clark-1998-ufo-encyclopedia-blue-book`, not located). The people records do not contradict these dates.

### Special Report No. 14 (1955)

The statistical study of reports through 1952 is dated 5 May 1955 and was released on 25 October 1955
(`doc-atic-1955-05-05-special-report-14`, verified; `evt-usaf-special-report-14-release-1955-10-25`). The release gave 3
percent unknown for January-April 1955. The report puts unknowns at 19.7% of object sightings through 1952, and at 33.3%
of those rated Excellent. Both figures stand as `cf-sr14-unknown-share`; they cover different periods, and the conflict is
recorded because later critics turn on the release quoting only the lower one. Who prepared the study
(`cf-sr14-who-prepared`; later researchers name Battelle) and whether the Air Force meant to release it
(`cf-sr14-release-intent`) are also open on that event. The report's conclusion is the first version found of
`clm-blue-book-unknowns-explainable` (`ana-atic-1955-special-report-14`).

### The later 1950s and the Friend and Quintanilla years

Cases of these years in the archive include Kelly-Hopkinsville (`evt-kelly-hopkinsville-kentucky-1955-08-21`),
Lakenheath-Bentwaters (`evt-lakenheath-bentwaters-1956-08-13`), the RB-47 (`evt-rb47-1957-07-17`), Levelland
(`evt-levelland-texas-1957-11-02`), Socorro (`evt-socorro-new-mexico-1964-04-24`), Exeter and Damon on the same night
(`evt-exeter-new-hampshire-1965-09-03`, `evt-damon-texas-1965-09-03`) and Kecksburg
(`evt-kecksburg-pennsylvania-1965-12-09`, where the Blue Book card records a meteor; see `top-crash-retrievals`).
NICAP under Donald Keyhoe published *The UFO Evidence* in 1964 (`doc-nicap-1964-the-ufo-evidence`, verified) and
charged the Air Force with withholding information (`ana-keyhoe-1955-silence-group`; `clm-air-force-withholding-ufo-facts`).
Robert Friend later told Mark Rodeghier that Blue Book did not cover up spy flights, while concealment of classified
activities reported as UFOs happened on a few occasions (`doc-rodeghier-cia-ufo-history`). Quintanilla's own account
(`doc-quintanilla-1975-air-force-dilemma`) has been read only in part; a full reading is a topic gap.

### 1966: Michigan, the hearing and the O'Brien committee

- **The O'Brien committee.** An ad hoc committee of the Air Force Scientific Advisory Board under Brian O'Brien reviewed
  Blue Book and reported in March 1966, recommending study at universities (`evt-obrien-committee-1966`;
  `doc-usaf-sab-1966-03-obrien-committee-report`, read in full). That event holds four open conflicts, among them
  `cf-obrien-unidentified-percent` (a web transcription reads 67% for 646 of 10,147; the printed hearing and the Condon
  reprint read 6 percent) and `cf-obrien-lebailly-count` (9,267 against 9,265 for the same memorandum). NICAP read the
  report as making admissions (`ana-nicap-1966-05-obrien-report-admissions`).
- **Michigan.** The Dexter and Hillsdale reports of 20-21 March 1966 (`evt-dexter-hillsdale-1966`) were followed on 25
  March by Hynek's press conference, where he offered marsh gas as a possible cause for part of them
  (`evt-hynek-press-conference-1966-03-25`; `ana-hynek-1966-marsh-gas`).
- **The hearing.** The House Armed Services Committee heard Secretary Harold Brown, Hynek and Quintanilla on 5 April 1966
  (`evt-hasc-ufo-hearing-1966-04-05`; `doc-hasc-1966-04-05-hearing`; `ana-hynek-1966-hearing`).
- **AFR 80-17** of 19 September 1966 replaced AFR 200-2 (`doc-usaf-afr-80-17-1966-09-19`, located; the text is also in
  the Condon Report's Appendix B).

### Colorado, the Academy review and closure

- **The Colorado study** under Edward Condon ran from late 1966 (`evt-condon-study-1966-1969`). Its report was delivered
  on 31 October 1968 and made public in January 1969 with the National Academy of Sciences review
  (`evt-condon-report-release-1969-01`; `doc-condon-1968-scientific-study-ufos`; `doc-nas-1969-01-review-colorado-report`).
  Condon concluded that further extensive study probably could not be justified (`ana-condon-1969-conclusions`); the
  Academy panel called the report a very creditable effort (`ana-nas-1969-review`).
- **Between the two,** the House Science and Astronautics Committee held its symposium of 29 July 1968
  (`evt-house-ufo-symposium-1968-07-29`; `ana-hynek-1968-symposium`, `ana-mcdonald-1968-symposium`).
- **Criticism of the study** came from inside it and from outside: Saunders and Harkins
  (`ana-saunders-harkins-1968-condon-went-wrong`), APRO (`ana-apro-1969-condon-critique`), McDonald
  (`ana-mcdonald-1969-science-in-default`) and Sturrock (`ana-sturrock-1974-condon-landmark`). Klass turned the charge
  round, arguing that Condon and Low were the targets of a plot (`ana-klass-1986-condon-victims-of-plot`). These are the
  two sides of `clm-condon-study-predetermined`.
- **Closure.** On 20 October 1969 Brig. Gen. C. H. Bolender approved an Air Staff summary recommending the end of Blue
  Book (`doc-usaf-1969-10-20-bolender-staff-summary`, verified_ocr). On 17 December 1969 Secretary Robert Seamans
  announced it (`evt-usaf-blue-book-termination-1969-12-17`; release 1077-69, `doc-usaf-1969-12-17-release-1077-69`;
  `ana-usaf-1969-blue-book-termination`). Which document gives the effective date in January 1970 is open
  (`oq-pbb-end-date`).

## Hynek's changing view

J. Allen Hynek (`person:j-allen-hynek`) advised Sign, Grudge and Blue Book as an astronomer. The records trace his
published view in steps; several of the documents are only located, so the points that rest on them are unverified.

| Date | What he said or did | Record | Status |
|---|---|---|---|
| 1948 | Screened reports for astronomical causes (his own later account) | `doc-hynek-1966-12-17-saturday-evening-post` | located |
| Apr 1953 | *Journal of the Optical Society of America* paper calling for serious study of the reports | `doc-hynek-1953-04-josa-unusual-aerial-phenomena` | located |
| 25 Mar 1966 | Marsh gas offered for part of the Michigan reports | `ana-hynek-1966-marsh-gas` | verified records |
| 5 Apr 1966 | Testimony to the House Armed Services Committee | `ana-hynek-1966-hearing` | verified |
| 21 Oct 1966 | Letter to *Science*, "UFO's Merit Scientific Study" | `doc-hynek-1966-10-21-science-letter` | known, not located |
| 17 Dec 1966 | *Saturday Evening Post*: identifications offered as possible were carried into summaries as probable; Blue Book was too small for the work | `ana-hynek-1966-12-sep-possible-probable` | unverified |
| 29 Jul 1968 | Statement to the House symposium | `ana-hynek-1968-symposium` | verified |
| 7 Oct 1968 | Letter to Col. Raymond Sleeper criticising Blue Book's statistics, known only by later quotation | `doc-hynek-1968-10-07-letter-sleeper` | secondary only |
| 27 Dec 1969 | AAAS paper "Twenty Years of UFO Reports" | `doc-hynek-1969-12-27-aaas-twenty-years` | located |
| 1972 | *The UFO Experience* | `doc-hynek-1972-ufo-experience` | verified_ocr, in part |
| 1977 | Blue Book was not a scientific effort; a foul-up rather than a cover-up | `ana-hynek-1977-foul-up-not-cover-up` | verified_ocr |

A remark often attributed to him, that Blue Book after Ruppelt was mainly public relations, was not found on any page
read and is not recorded. Who first called Blue Book a public-relations operation is `oq-pbb-public-relations-first`
(and, for the word "front", `oq-cu-front-first` on `clm-blue-book-a-front`).

## The statistics and how they were counted

**The official total.** The Air Force fact sheet gives 12,618 sightings with 701 unidentified
(`doc-usaf-ufo-fact-sheet-attachment-2`). The October 1969 staff summary gives over 13,000 cases; both stand as
`cf-bb69-case-count` on the closure event, open. The fact sheet describes the span as 1948 to 1969, while the National
Archives counts from 1947 (`oq-pbb-programme-start-year`). As a computed observation: the fact sheet's yearly figures as
recorded in the collection's `stats`, 1947 included, add up to exactly 12,618 and 701.

**Earlier counts.** LeBailly's memorandum for the 1966 hearing and the O'Brien report gave 10,147 sightings and 646
unidentified (`evt-obrien-committee-1966`). As a computed comparison only: the fact sheet's yearly figures for 1947-1965
add up to 10,048 and 646. The archive does not say why the totals differ.

**Special Report No. 14.** About a fifth of object sightings through 1952 were unknowns, more among the best-rated
sightings; the 1955 release quoted 3 percent for early 1955 (`cf-sr14-unknown-share`).

**Larger counts from researchers.** Brad Sparks's catalogue lists about 2,200 cases as Blue Book unknowns, against the
Air Force's 701 (`doc-sparks-2026-bluebook-unknowns-catalog`; `ana-sparks-2026-bluebook-unknowns-count`, unverified: his
reasons in the catalogue's introduction have not been read and are a topic gap). Hynek's 1966 point that "possible"
became "probable" bears on the same count (`ana-hynek-1966-12-sep-possible-probable`).

**The archive's own gap check.** Separately from all of these, the collection compares Blue Book's case listing (the
"SIGHTINGS" lists, `doc-usaf-bb-case-listing-1947-1958`, `-1959-1965`, `-1966-1969`) with the fact sheet's yearly
counts. They differ in most years, by a few entries in some and by large margins in others. The comparison is the
archive's own, the differences are left open year by year, and no year's gap is read as a finding about the reports.
The table summarizes it; each year links to its section in the collection write-up, where the matching events and the
evaluations as written are listed.

| Year | Fact sheet: reports / unidentified | Case entries in the listing (share of the count) | Listing entries evaluated "unidentified" | Gap-check result | Events in the archive |
|---|---|---|---|---|---|
| [1947](../collections/project-blue-book.md#1947) | 122 / 12 | 104 (85%) | 9 | NARA's copy numbers entries 1-107 with "no file 24"; which three unidentified are missing is `oq-bb-1947-unidentified-lists`; no Roswell entry | Arnold, Maury Island, Hungary, Portland |
| [1948](../collections/project-blue-book.md#1948) | 156 / 7 | 172 (110%) | 7 | more entries than the count (`oq-bb-1948-listing-vs-official-count`) | Mantell, Chiles-Whitted, Gorman, Sandia, Aztec, Dayton-Indianapolis, Fukuoka |
| [1949](../collections/project-blue-book.md#1949) | 186 / 22 | 346 (186%) | 13 | count and listing do not measure the same thing; unexplained | Arrey, Las Cruces, Catalina Island, California |
| [1950](../collections/project-blue-book.md#1950) | 210 / 27 | 241 (215 not information-only: 102%) | 27 | one entry from NARA's copy only | McMinnville, Montana film |
| [1951](../collections/project-blue-book.md#1951) | 169 / 22 | 170 (within one) | 22 | matches | none matched |
| [1952](../collections/project-blue-book.md#1952) | 1,501 / 303 | 1,254 (83.5%; 27 of them from a NARA-only Washington-area list) | 209 | gap open (`oq-bb-listing-vs-official-count`) | Tremonton, Washington, Flatwoods, O'Hare |
| [1953](../collections/project-blue-book.md#1953) | 509 / 42 | 536 (488 not information-only: 96%) | 42 | the Air Force's separate 1953 unidentified list has 40 (`oq-bb-1953-unidentified-lists`) | Moses Lake, Yuma, Rosalia, Catalina Island, California, Sweden |
| [1954](../collections/project-blue-book.md#1954) | 487 / 46 | 540 (482 not information-only: 99%) | 46 | matches on unidentified | Boston, Upington, Campinas |
| [1955](../collections/project-blue-book.md#1955) | 545 / 24 | 491 (90%) | 20 | four unidentified missing (`oq-bb-1955-unidentified-lists`) | Kelly-Hopkinsville, Catalina Island, California, Hungary |
| [1956](../collections/project-blue-book.md#1956) | 670 / 14 | 638 (95%) | 11 | 243 entries from NARA's copy only; Wheelus entry struck through (`oq-bb-1956-unidentified-lists`) | Lakenheath-Bentwaters, Guam, Japan, California |
| [1957](../collections/project-blue-book.md#1957) | 1,006 / 14 | 987 (98%) | 14 | matches on unidentified | RB-47, Levelland, Kearney, White Sands, Iran, Edwards AFB, Ubatuba fragments |
| [1958](../collections/project-blue-book.md#1958) | 627 / 10 | 617 (98%) | 11 | Panama Canal Zone entry amended (`oq-bb-1958-unidentified-lists`) | Trindade Island |
| [1959](../collections/project-blue-book.md#1959) | 390 / 12 | 390 (100%) | 12 | matches | Boianai |
| [1960](../collections/project-blue-book.md#1960) | 557 / 14 | 552 (99%) | 13 | one unidentified missing (`oq-bb-1960-unidentified-lists`) | Hollywood, Red Bluff |
| [1961](../collections/project-blue-book.md#1961) | 591 / 13 | 573 (97%) | 13 | gap of 18 open (`oq-bb-1961-listing-vs-official-count`) | Hill, North Concord, Salt Lake City |
| [1962](../collections/project-blue-book.md#1962) | 474 / 15 | 468 (99%) | 16 | two entries from NARA's copy only; Westfield has no file number (`oq-bb-1962-unidentified-lists`) | none matched |
| [1963](../collections/project-blue-book.md#1963) | 399 / 14 | 394 (99%) | 14 | matches on unidentified | Bahia |
| [1964](../collections/project-blue-book.md#1964) | 562 / 19 | 538 (96%) | 19 | matches on unidentified | Socorro, La Madera |
| [1965](../collections/project-blue-book.md#1965) | 887 / 16 | 875 (98.6%) | 16 | 42 entries cut at the scan's edge | Exeter, Damon, Kecksburg, Santa Ana |
| [1966](../collections/project-blue-book.md#1966) | 1,112 / 32 | 1,066 (96%) | 32 | some entries stand for many reports (the Michigan and Long Island flaps); not checked | Dexter-Hillsdale, Willow Grove |
| [1967](../collections/project-blue-book.md#1967) | 937 / 19 | 911 (97%) | 17 | 16 of the 17 on the Gross list (`oq-bb-1967-unidentified-lists`) | Malmstrom |
| [1968](../collections/project-blue-book.md#1968) | 375 / 3 | 373 (99.5%) | 3 | matches on unidentified | Beallsville, Redlands |
| [1969](../collections/project-blue-book.md#1969) | 146 / 1 | 144 (99%) | 1 | three entries on NARA's copy only (`oq-bb-1969-listing-vs-official-count`) | none matched |

The fact-sheet column adds up to 12,618 and 701. The events column names the events the collection write-up matches to
entries for that year (by place; the IDs are in each year's section). The collection holds 14,857 light reports and
12,084 Air Force evaluation analyses built from the listings; the light records include not-case and information-only
entries, so they do not add up to the case entries. "Gross list" is Loren Gross's list of cases left unexplained, as the
collection uses it. Private observers named in the listing are not named in the records.

## The files after 1969

- **Maxwell.** Release 1077-69 says the records would go to the Air Force archives at Maxwell AFB
  (`doc-usaf-1969-12-17-release-1077-69`).
- **The National Archives.** NARA received the records in 1975 and opened them in 1976 after personal information was
  removed (`doc-nara-2019-12-05-blue-book-50th`, verified). A NARA staff blog post gives the steps (an offer on 31 March
  1975, custody by 4 September 1975, Air Force screening from October 1975), but it has been seen only in summary and
  is located, not verified (`doc-nara-prologue-2018-04-09-invasion-of-privacy`). When the files moved from
  Wright-Patterson to Maxwell is not recorded.
- **T1206.** NARA's microfilm publication has 94 rolls; roll 1 holds the finding aids and the last rolls the photographs,
  and names were excluded (`doc-nara-blue-book-research-page`; `doc-nara-1976-t1206-roll-1-index`; the case files
  series, `doc-nara-bb-casefiles-catalog`).
- **The Maxwell microfilm.** Researchers mention an unsanitized microfilm made at Maxwell. When it was made, who obtained
  it and when, and how many rolls it has are not verified (`oq-pbb-maxwell-microfilm`, and a topic gap).
- **Later reviews.** An Air Command and Staff College student study of 1974 asked whether Blue Book should be reopened and
  reviewed the Hill case file (`doc-acsc-1974-0450-74-reopen-blue-book`; `evt-hill-new-hampshire-1961-09-19`). The
  AIAA's UFO subcommittee published its appraisal in November 1970 (`doc-aiaa-1970-11-ufo-appraisal`). The Air Force's
  later fact sheet 95-03 (`doc-usaf-1995-06-fact-sheet-95-03`, located) may be the same text as Attachment 2; that has not
  been checked.

## The arguments on each side

The analyses below have the same structure and weight. Each `bearing` is relative to that analysis's own hypothesis.

**The 1948 estimate** (`clm-project-sign-estimate-of-the-situation`).

- *For its existence.* Swords (2000) argues that Sign staff prepared it in September 1948 and that Fournet, as well as
  Ruppelt, saw it; against his own case he records that no copy has been produced and that the Pentagon denied it
  (`ana-swords-2000-estimate-existed`, unverified).
- *Bearing on it.* Randle (2012) questions whether the cases named as its basis carry an interplanetary conclusion; he
  does not deny it existed (`ana-randle-2012-estimate-cases`, unverified, filed under other analyses).
- *Official answer.* The Pentagon's denial is known only as Swords reports it (status note).

Whether the estimate existed as described is `cf-estimate-existence` on the claim. The compiler leans to neither; the next
step is a surviving copy or a contemporaneous reference in Record Group 341 (`oq-pbb-estimate-copy`).

**The unidentified remainder** (`clm-blue-book-unknowns-explainable`).

- *The Air Force position.* Special Report No. 14 found it highly improbable that the reports showed technology beyond
  present knowledge (`ana-atic-1955-special-report-14`). The closure release said no report showed a threat, technology
  beyond present knowledge or extraterrestrial origin (`ana-usaf-1969-blue-book-termination`). Condon's conclusions
  argue the same way (`ana-condon-1969-conclusions`).
- *Against it.* Hynek in 1966 on "possible" becoming "probable" and on Blue Book's size
  (`ana-hynek-1966-12-sep-possible-probable`, unverified); McDonald in 1969 on the Colorado report
  (`ana-mcdonald-1969-science-in-default`); Sparks's count of about 2,200 unknowns
  (`ana-sparks-2026-bluebook-unknowns-count`, unverified).

**Blue Book as a front** (`clm-blue-book-a-front`). The Bolender summary says reports that could affect national security
went under JANAP 146 or AFM 55-11 and were not part of the Blue Book system. Fawcett and Greenwood read this as showing
that the reports that mattered bypassed Blue Book (`ana-fawcett-greenwood-1984-bolender-bypass`). Hynek in 1977 called
Blue Book a foul-up rather than a cover-up (`ana-hynek-1977-foul-up-not-cover-up`). Whether the Bolender paper is a memo
or a staff summary sheet is `cf-bolender-form`. Moon Dust and Blue Fly, which some writers tie to this claim and to
`top-crash-retrievals`, have no documents in the archive yet (topic gap).

**The Robertson panel, the Colorado study and withholding.** These three claims are set out in full on
`top-cover-up-claims`: the 1966 version of the panel report is `cf-robertson-1966-version`; the Low memo and the
dismissals are the core of `clm-condon-study-predetermined`; Keyhoe's charges (`ana-keyhoe-1953-hands-off`,
`ana-keyhoe-1955-silence-group`) and the Condon and Air Force answers are on `clm-air-force-withholding-ufo-facts`.

## Conflicts and open questions

Conflicts that this hub relies on (all open unless marked):

| ID | On | What differs |
|---|---|---|
| `cf-estimate-existence` | `clm-project-sign-estimate-of-the-situation` | whether the 1948 estimate existed as described |
| `cf-bolender-form` | `clm-blue-book-a-front` | memo or staff summary sheet |
| `cf-robertson-1966-version` | `clm-robertson-panel-set-ufo-policy` | which version of the panel report was public in 1966 |
| `cf-bb69-bluebook-start` | `evt-usaf-blue-book-termination-1969-12-17` | March 1952 (NARA) or 1953 (fact sheet) |
| `cf-bb69-case-count` | `evt-usaf-blue-book-termination-1969-12-17` | 12,618 or over 13,000 cases |
| `cf-bb69-condon-release` | `evt-usaf-blue-book-termination-1969-12-17` | resolved by primary sources: January 1969 |
| `cf-sr14-unknown-share` | `evt-usaf-special-report-14-release-1955-10-25` | 3% (early 1955) or 19.7% (through 1952) |
| `cf-sr14-who-prepared` | `evt-usaf-special-report-14-release-1955-10-25` | who prepared the study |
| `cf-sr14-release-intent` | `evt-usaf-special-report-14-release-1955-10-25` | whether release was intended |
| `cf-obrien-unidentified-percent` | `evt-obrien-committee-1966` | 67% (one transcription) or 6 percent |
| `cf-obrien-lebailly-count` | `evt-obrien-committee-1966` | 9,267 or 9,265 |
| `cf-obrien-report-month` | `evt-obrien-committee-1966` | March 1966 (report) or February (Swords) |
| `cf-obrien-porter-name` | `evt-obrien-committee-1966` | a member's name as NICAP gives it |

Open questions on the topic: `oq-pbb-grudge-rename-date`, `oq-pbb-programme-start-year`, `oq-pbb-public-relations-first`,
`oq-pbb-maxwell-microfilm` and `oq-pbb-end-date`; on the estimate claim, `oq-pbb-estimate-copy`. The collection's twelve
`oq-bb-*` questions (one per year where the listing and the count differ) stay with the collection.

## Timeline

The topic timeline has 22 dated entries, from Arnold's report (24 June 1947), the Twining memo and the Sign directive,
through the estimate (September 1948), the Sign and Grudge reports (1949), Ruppelt's reorganization (October 1951), the
order for Blue Book (March 1952), the Samford press conference, the Robertson panel, AFR 200-2 and Special Report No. 14,
Quintanilla's arrival (August 1963), the O'Brien report and the House hearing (1966), AFR 80-17, the 1968 symposium,
the Colorado report and Academy review (January 1969), the Bolender summary and the closure (December 1969), to the
transfer to the National Archives (1975) and the opening of the files (1976). Query it with
`select * from topic_timeline where topic_id = 'top-project-blue-book'`.

## Sources: the mix

Source mix for the topic's 63 member documents, sorted by who produced them:

| | Official | The programme's staff and consultant | Press | UFO-research and proponent | Skeptic | Academic | Total |
|---|---|---|---|---|---|---|---|
| Members | 29 | 10 | 0 | 15 | 5 | 4 | 63 |
| Of which read | 19 | 5 | 0 | 8 | 4 | 1 | 37 |

- **Official** (Air Force, CIA, Congress, the National Archives, the FBI, and the O'Brien, Colorado and Academy reviews).
  The fact sheet, the closure release, the Bolender summary, the Grudge reports, Special Report No. 14, the Durant report,
  the O'Brien report, both congressional records, the Condon Report, the Academy review, the NARA pages and the case
  listings were read. The Twining memo, the Sign directive and report, AFR 200-2, AFR 80-17, the NARA blog and fact sheet
  95-03 were seen only in summary and are located; JANAP 146 is not located; the FBI's Blue Book file is not read.
- **The programme's staff and consultant.** Ruppelt (both editions) and Quintanilla (in part) were read; Hynek's books of
  1972 and 1977 in part. Hynek's 1953 paper, 1966 articles, Sleeper letter and AAAS paper are not read here.
- **Press.** No press item is a member of the hub itself. Period press sits in the member events and claims (for example
  the *New York Times* of 18 December 1969 on `cf-bb69-case-count`, and the *Washington Star* and *Look* on
  `clm-condon-study-predetermined`).
- **UFO research and proponent.** NICAP's *The UFO Evidence*, Keyhoe (1950, 1955), Swords on the Colorado project,
  Sparks's catalogue (pages checked), *Clear Intent* (pages checked), Hall and Connors and Rodeghier were read. Swords on
  the estimate, Tulien, Randle's post and NICAP's list of heads are located only. Dolan, Swords and Powell, and Clark are
  not located.
- **Skeptic.** Menzel (1953, and with Boyd 1963) and Klass (1974 and 1983, pages checked) were read; Peebles is a pointer
  only. Sheaffer's writing on Blue Book is not in the archive.
- **Academic.** Only the AIAA appraisal was read. Jacobs (1975), Dorsch (2019) and Eghigian (2024) are not read.

The sides are uneven. The official record is read most fully; the programme's critics are well represented through
NICAP, Keyhoe, McDonald and Hynek; skeptic and academic histories of the programme are thin. Most of the documents added
with this hub (the 1947-1954 directives and rules, Swords's estimate paper, Hynek's 1953-1969 writings) are located but
not yet read page by page, so what rests on them is unverified.

## Not in the archive yet

The topic's `gaps` list is the work queue: `select kind, label, note from topic_gaps where topic_id = 'top-project-blue-book'`.
Gaps that need a library, a purchase or a login:

- Swords, Powell and others, *UFOs and Government* (2012).
- Clark's *UFO Encyclopedia* entries.
- Peebles (1994), Eghigian (2024) and Dorsch (2019).
- Hynek's 1966 *Science* letter.

Gaps that are free to close:

- Jacobs (1975), which has an open copy, read for the Air Force chapters.
- The introduction to Sparks's catalogue and its reasons for about 2,200 unknowns.
- Sign's February 1949 report, AFR 200-2 (all editions) and the JANAP 146 texts.
- Hynek's 1972 chapters on Blue Book and the Sleeper letter, and Quintanilla's book in full.
- NICAP's *UFO Investigator* on Blue Book, Ruppelt's private papers, and a copy of or reference to the 1948 estimate.
- The history of the unsanitized Maxwell microfilm.
- Moon Dust and Blue Fly documents.
- The 1947 wave as an event, and notable cases year by year written up as events.

Related hubs are `top-cover-up-claims` (secrecy claims, four of which are shared), `top-crash-retrievals` (Kecksburg,
Moon Dust), `top-roswell` (no Roswell entry in the 1947 listing) and `top-mj-12` (a different Twining memo).
