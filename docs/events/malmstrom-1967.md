# Worked example: Malmstrom Air Force Base missile shutdowns, Montana, 1967

> **Narrative:** the full account in event order, with how the stories shifted, is in [malmstrom-1967-narrative.md](malmstrom-1967-narrative.md).

At 0845 MST on 16 March 1967 all ten Minuteman I missiles of Echo Flight, 341st Strategic Missile Wing, Malmstrom AFB, Montana, lost strategic alert within seconds of each other. The wing, Strategic Air Command, the Ogden Air Materiel Area (OOAMA), Boeing and Autonetics investigated for almost a year. Power tests came back negative. The suspected cause was a noise pulse of an EMP or electrostatic kind reaching the logic coupler, and pulse-suppression fixes followed. The wing history says rumours of UFOs around Echo were "disproven". Twenty-nine years later, a former launch officer, Robert Salas, with Jim Klotz, said UFOs had been reported at Echo and at his own flight as the missiles failed. He first named that flight as November, and later as Oscar. Since 2006 his date has moved from 16 March to the night of 24/25 March 1967, the night a truck driver reported a landing near Belt (Blue Book: unidentified). The Echo crew disagree with each other: Walter Figel recalls a guard's UFO report, and Eric Carlson recalls none. The case reached the House intelligence hearing of May 2022, Grusch's 2023 interview, AARO in 2023 and a House task force hearing in 2025. The event exercises:

- **a contemporary record against later memory:** the five released quarterly histories and the SAC message document one full-flight shutdown (Echo, 16 March) and nothing at Oscar or November (`ana-xenograph-2026-malm67-records-and-retellings`);
- **a date that moved:** the Oscar account was first published for 16 March, then re-dated in 2006 from another veteran's memory of the Belt landing (`cf-malm67-oscar-date`, `cf-malm67-which-flight`);
- **an official explanation with no single answer:** "no logical cause" (Q1 1967), then "EMP or electrostatic nature" (OOAMA, June 1967), then adverse-power tests "negative" (Q4 1967), then "an electronic noise pulse" (Nalty, 1969). Later analysts on each side cite these lines (`ana-341smw-1967-q1-echo-no-logical-cause`, `ana-ooama-1967-06-02-emp-or-electrostatic`, `ana-341smw-1968-echo-power-tests-negative-emp-tests`, `ana-nalty-1969-09-electronic-noise-pulse`).

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/1967/malmstrom-1967.yaml`, `evt-malmstrom-1967`). Where the two disagree, the records win. The event was a stub referenced by the 17 May 2022 hearing (`evt-hearing-2022-05-17`) and the 26 July 2023 House Oversight hearing (`evt-house-oversight-uap-hearing-2023`). It keeps its ID and those references.

<!-- xenograph:counts evt-malmstrom-1967 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 8 | 0 Project Blue Book, 8 from other documents |
| Documents | 52 | 42 verified, 5 located, 3 known_unlocated, 1 sought, 1 secondary_only |
| People | 33 | 29 named (public role or publicly tied to the case), 3 groups, 1 pseudonymous individuals |
| Analyses | 21 | 18 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 12 | 12 open |
| Open questions | 8 |  |
| Timeline entries | 48 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is the Echo Flight shutdown of 16 March 1967 and the investigation recorded in the 341st wing histories (Q1 1967 to Q1 1968), released in part to CUFON in 1995 and in full to The Black Vault in 2001. Also in scope:

- Salas's account of his own flight;
- the Belt landing report of 24 March 1967, which later accounts use to date that account;
- the Alpha Flight precedent of December 1966;
- Jamison's recollection of an April partial shutdown;
- the retellings and critiques from 1996 to 2025;
- the 2022, 2023 and 2025 hearing references and the AARO interview of 2023.

Not read:

- the books (Faded Giant, UFOs and Nukes);
- James Carlson's paper;
- the Wall Street Journal article of June 2025;
- the Great Falls and Lewistown newspapers of March 1967 and August 1996 (leads noted during compilation).

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-1967-03-16-malmstrom-echo-flight-shutdown` | 16 Mar 1967, 08:45 MST | Echo Flight (LCC E-1 between Winifred and Hilger) | all ten missiles lose alert with No-Go on VRSA channels 9 and 12, in 10-40 s by the crew's estimate (`cf-malm67-echo-interval`); external influence on the guidance and control; all returned to alert without equipment replacement | `doc-341smw-1967-q1-history` (pp. 32-42) |
| `rpt-1967-03-16-malmstrom-echo-ufo-reports` | 16 Mar 1967, morning (`cf-malm67-echo-ufo-reports`) | over one, later two, Echo launch facilities | a guard tells Figel an object is hovering over the site as the first missile drops; strike teams report objects over two sites; a "large round object" (Figel, 2008). History: rumours "disproven"; Carlson recalls none | `doc-cufon-1996-11-27-malmstrom-ufo-missile-incident` |
| `rpt-1967-03-malmstrom-oscar-flight` | 16 Mar 1967 (1996-2005 versions) or 24/25 Mar 1967 (2006 on) (`cf-malm67-oscar-date`) | November, then Oscar Flight LCC near Roy (`cf-malm67-which-flight`) | Salas's account: lights zig-zag overhead, then a red glowing object at the front gate; a guard hurt; 4-5, then 6-8, then all ten missiles No-Go (`cf-malm67-oscar-missile-count`, `cf-malm67-oscar-object`, `cf-malm67-oscar-injury`) | `doc-cufon-1996-11-27-malmstrom-ufo-missile-incident` |
| `rpt-1967-03-24-belt-montana-landing` | 24 Mar 1967, about 21:00 MST | US 87-89 near Belt | a truck driver sees a huge dome-shaped object with an intense light settle in a ravine, rise and settle again; a highway patrolman sees a light; searches negative; Blue Book: unidentified | `doc-bluebook-1967-03-24-belt-montana` |
| `rpt-1966-12-19-malmstrom-alpha-flight-shutdown` | 19 Dec 1966 | Alpha Flight (A-6, A-7, A-10) | three missiles lose alert with the same crew; raised by the history as similar | `doc-341smw-1967-q1-history` (pp. 40-41) |
| `rpt-1967-04-malmstrom-india-flight-partial-shutdown` | April 1967 (about two weeks after Oscar, per Jamison) | a flight S or SW of Great Falls, possibly India | four or five missiles down in daylight after a UFO report; no record found | `doc-hastings-2006-06-01-icbm-sites` |

The Belt report has no missile element in its own file. It is kept here because the Oscar account's date has depended on it since 2006. If Belt is later compiled as an event of its own, the report can move there.

## 3. People

The officers named in public accounts are recorded in their 1967 roles, each with an `agency`:

- the Echo crew: `person:eric-carlson` and `person:walter-figel`;
- `person:robert-salas` and his crew commander `person:frederick-meiwald` (490th SMS);
- `person:robert-jamison` (341st MIMS);
- `person:dwynne-arneson` (28th Air Division);
- `person:don-crawford`, who commanded the crew that relieved Echo;
- the wing historian `person:david-gamble`;
- the base UFO officer `person:lewis-chase`;
- highway patrolman `person:bud-nader`;
- the Boeing engineer `person:robert-kaminski`.

Researchers and critics appear under their own names:

- Hastings, Klotz, Goudie, Hebert and James Carlson (Eric Carlson's son);
- Sheaffer, West, Dunning and Sparks.

The guards, maintenance men, strike teams and the injured man are unnamed in every source. They stay groups:

- `group:malm67-echo-field-teams`;
- `group:malm67-oscar-security`;
- `group:malm67-november-mobile-strike-team`.

The Belt truck driver is named in the Blue Book file and in some later articles. He is a private person and stays `anon:malm67-belt-truck-driver`.

## 4. Documents and how they were read

- **The 2001 release** (`doc-usaf-2001-06-14-malmstrom-foia-release`, 87 pages):
  - A delegated research pass read it page by page from extracted images.
  - Xenograph rechecked these pages on the image: the Q1 pages 32-34 and 38 (also through CUFON's 1995 copies), Q2 PDF p. 37 and Q4 p. 58.
  - Each quarterly volume has its own record: `doc-341smw-1967-q1-history`, `doc-341smw-1967-q2-history`, `doc-341smw-1967-q3-history`, `doc-341smw-1967-q4-history`, `doc-341smw-1968-q1-history`.
- **Cited but not released:** the engineering report of 23 March 1967 (`doc-oeit-1967-03-23-echo-engineering-report`) and OOAMA's interim report of 2 June 1967 (`doc-ooama-1967-06-02-oone-01787-interim-report`). Both are `known_unlocated`.
- **Read on the image:**
  - the SAC message of 17 March 1967 (`doc-sac-1967-03-17-dm02752-echo-message`) and the 1995 release letter (`doc-341mw-1995-08-cufon-release-letter`), both from CUFON's scans;
  - Nalty's pp. 16-17, decoded from fax-encoded images (`doc-nalty-1969-09-usaf-ballistic-missile-programs-1967-1968`);
  - the Colorado project's trip notes (`doc-condon-1968-02-13-albuquerque-la-trip-notes`);
  - Meiwald's 1996 letter;
  - page 1 of Kaminski's 1997 letter;
  - the three 2010 affidavits.
- **Blue Book Belt file:** pages 1-3 and 5 read; pages 4 and 6-8 not read.
- **CUFON article:** read in its 1996 version (Internet Archive capture of February 1999) and its 2000 update (capture of October 2000; the 2003 and 2005 captures checked for the date).
- **Hastings, NICAP, Hebert, Sheaffer, West, Skeptoid, CBS and PR Newswire:** read as web text.
- **Metabunk thread:** read by an automated fetch tool.
- **Wall Street Journal (2025) and Calgary Herald (2023):** paywalled; only quotations and opening lines read.

## 5. Analyses

The analyses are listed in date order. They are not ranked.

| Analysis | Author, date | View | Responds to (stance) |
|---|---|---|---|
| `ana-341smw-1967-q1-echo-no-logical-cause` | 341st wing history, Q1 1967 | external influence on the G&C; no logical cause found; UFO rumours "disproven" | |
| `ana-ooama-1967-06-02-emp-or-electrostatic` | OOAMA, 2 Jun 1967 (via Q2 history) | power tests negative, so the cause appears EMP or electrostatic | Q1 (partly agrees) |
| `ana-341smw-1968-echo-power-tests-negative-emp-tests` | wing histories Q3 1967 - Q1 1968 | adverse-power tests negative; Sierra-39 EMP tests the final series; suppression fixes | OOAMA (partly agrees) |
| `ana-condon-project-1968-02-13-ufos-not-ruled-out` | Colorado UFO project trip notes, Feb 1968 | at an unnamed Minuteman base, UFOs as the cause "cannot be ruled out" | |
| `ana-nalty-1969-09-electronic-noise-pulse` | Nalty, Office of Air Force History, Sep 1969 | an electronic noise pulse, like a nuclear EMP | OOAMA (agrees), wing (partly agrees) |
| `ana-klotz-salas-1996-11-27-ufos-at-shutdowns` | Klotz and Salas, Nov 1996 | UFOs reported at both flights; EMP from an unknown source | Q1 (disagrees) |
| `ana-kaminski-1997-02-01-no-cause-found` | Kaminski (Boeing), Feb 1997 | no cause found; work stopped; final report not submitted | Q1 (partly agrees) |
| `ana-klotz-salas-2000-05-15-oscar-not-november` | Klotz and Salas, May 2000 | Oscar, not November; Echo crew named | 1996 (revises), Q1 (disagrees) |
| `ana-sparks-2006-02-03-ufo-aspect-compartmented` | Sparks (NICAP), Feb 2006 | the UFO rumours were denied so the disabling could be studied as unrelated | Q1 (disagrees) |
| `ana-hastings-2006-06-01-two-separate-shutdowns` | Hastings, Jun 2006 | two shutdowns; Oscar probably 24/25 March | 2000 (partly agrees), Q1 (disagrees) |
| `ana-carlson-james-echo-oscar-critique` | James Carlson (date not stated; second-hand only) | no UFO reports at Echo; no Oscar incident | 2000, 2006 (disagrees) |
| `ana-hebert-2010-power-anomaly-and-rumour` | Hebert, about 2010 | power or noise-pulse anomaly; UFO story from rumour or a joke | 2000, 2006 (disagree), Q1 (partly agrees) |
| `ana-hastings-2010-09-22-ufo-present-at-echo-and-oscar` | Hastings, Sep 2010 | UFOs reported at both flights | Carlson, Hebert, Q1 (disagrees); 2006 (agrees) |
| `ana-hastings-2011-06-figel-and-meiwald-confirm` | Hastings, Jun 2011 | Figel and Meiwald tapes confirm the reports | 2010 (agrees), Carlson (disagrees) |
| `ana-sheaffer-2014-01-15-mars-and-electronic-glitch` | Sheaffer, Jan 2014 | Oscar object very likely Mars; Echo an electronic glitch | Hastings 2010 (disagrees), Hebert (agrees) |
| `ana-west-2022-05-25-probably-mars` | West, May 2022 | probably Mars | Sheaffer (agrees) |
| `ana-dunning-2022-07-26-commercial-power-fault` | Dunning, Jul 2022 | a commercial power fault; Salas honestly mistaken | 2000, 2006 (disagrees), Q1 (partly agrees) |
| `ana-wsj-2025-06-air-force-emp-tests` | WSJ, Jun 2025 (not read; `unverified`) | Air Force EMP-generator tests; witnesses kept in the dark | |
| `ana-metabunk-2025-06-emp-test-timing` | Metabunk, Jun 2025 | the WSJ only suggests a test at Echo; the system dates from 1973 | WSJ (disagrees) |
| `ana-xenograph-2026-malm67-records-and-retellings` | Xenograph, Dec 2026 | what the records do and do not show, point by point | Dunning, Hastings 2006 and 2010, Sheaffer (partly agrees) |

`ana-mellon-2022-questions-unasked` (already in the archive) lists Malmstrom among the questions left unasked at the 2022 hearing.

## 6. Conflicts

- `cf-malm67-which-flight`: Echo (Salas's first belief) / November (1996) / Oscar (2000 on).
- `cf-malm67-oscar-date`: 16 March (1996-2005) / 24/25 March (2006 on) / no date (Meiwald's letter).
- `cf-malm67-echo-ufo-reports`: "disproven" (history) / reported (Figel, CUFON) / reported as a UFO event (Kaminski's OOAMA contact) / none recalled (Carlson).
- `cf-malm67-echo-interval`: ten seconds / 10-40 seconds / half a minute / three or four minutes.
- `cf-malm67-echo-time-off-alert`: back by 17 March / all day and night (Crawford) / 10-40 seconds (Dunning's reading).
- `cf-malm67-oscar-missile-count`: 4-5 / 6-8 / all or nearly all ten / all ten / none mentioned.
- `cf-malm67-oscar-object`: red saucer / red oval 30-40 ft / orange disc / a UFO at an outlying site / a bright low object.
- `cf-malm67-oscar-injury`: injured and flown out / minor hand injury not caused by the object / none recalled.
- `cf-malm67-first-public-account`: 1995 / 13 August 1996 (Tribune) / 1996 (the CUFON article).
- `cf-malm67-ooama-message-date`: footnote dates 3 Mar 67 and 30 May 67 for a message the text dates 30 March.

All are open.

## 7. Source register

### Verified

- **Contemporary records:**
  - the five history excerpts and the 2001 release;
  - the SAC message;
  - the 1995 release letter;
  - Nalty (pp. 16-17);
  - the Blue Book Belt file (pp. 1-3, 5);
  - the Colorado project trip notes (p. 1).
- **Letters and statements:**
  - Meiwald's letter (1996);
  - Kaminski's letter (1997; p. 1, rest via Hastings);
  - the three 2010 affidavits.
- **Web pages:**
  - CUFON 1996 and 2000;
  - NICAP (two pages, 2006);
  - Hastings (2006, 2010, 2011 x3, 2023);
  - PR Newswire and CBS (2010);
  - Hebert (two posts);
  - Sheaffer (2014);
  - West and Skeptoid (2022);
  - Metabunk (2025);
  - Wikipedia.
- **Hearing records already in the archive:**
  - `doc-hpsci-2022-05-17-uap-hearing-transcript` (pp. 36-38);
  - `doc-newsnation-2023-06-11-grusch-interview`;
  - `doc-gpo-2025-chrg-119hhrg61718` (p. 38).

### Quoted elsewhere (secondary_only)

- `doc-salas-figel-1996-08-11-taped-call` (via Hastings 2010).

### Located, not read

- the books: Faded Giant (2005) and UFOs and Nukes (2008);
- James Carlson's paper;
- the Calgary Herald (2023, opening only);
- the Wall Street Journal (2025);
- the Great Falls Tribune of 13 August 1996.

### Known, not located / sought

- the engineering report of 23 March 1967;
- OOAMA's interim report of 2 June 1967;
- Boeing's final report (sought).

## 8. Timeline

The full dated timeline is in the event record. In outline:

1. **1966-1969: the event and the investigation.**
   - Alpha Flight precedent (19 Dec 1966).
   - Echo shutdown (16 Mar 1967, 0845).
   - Same-day afternoon:
     - SAC calls in OOAMA;
     - Fergus Electric transformer short at 1450;
     - power trouble at E-1.
   - SAC message (17 Mar).
   - Task group arrives (18 Mar).
   - Engineering report (23 Mar).
   - Belt landing (24 Mar, 2100).
   - Power switching test (28 Mar).
   - Chase to Condon (8 Apr).
   - Power tests (May).
   - OOAMA: EMP or electrostatic (2 Jun).
   - Sierra-39 EMP tests (from 28 Sep).
   - Testing ends (9 Jan 1968).
   - Coldwater interview (6 Feb 1968).
   - Colorado project trip notes (13-14 Feb 1968).
   - Nalty (Sep 1969).
2. **1995-2001: releases and first retellings.**
   - Declassification and release to CUFON (1995).
   - Salas-Figel tape (11 Aug 1996).
   - Great Falls Tribune (13 Aug 1996).
   - Meiwald letter (1 Oct 1996).
   - Art Bell and the CUFON article (24-27 Nov 1996).
   - Kaminski letter (Feb 1997).
   - CUFON update: Oscar (May 2000).
   - Full FOIA release (Jun 2001).
3. **2005-2014: books, re-dating and debate.**
   - Faded Giant (2005).
   - Re-dating to the Belt night (2006).
   - UFOs and Nukes (2008).
   - Figel tapes (2008-2010).
   - Affidavits and the National Press Club conference (2010).
   - Hebert and Carlson (about 2010).
   - Meiwald interview (2011).
   - Meiwald's death (2012).
   - Sheaffer: Mars (2014).
4. **2022-2025: hearings and AARO.**
   - Gallagher and Bray at the hearing (17 May 2022).
   - West (May 2022) and Dunning (Jul 2022).
   - Salas to AARO (15 Feb 2023).
   - Grusch (Jun 2023).
   - WSJ and Metabunk (Jun 2025).
   - Knapp at the House task force hearing (9 Sep 2025).

## 9. Claims ledger and drift

| Claim | Status as written |
|---|---|
| Ten ICBMs were rendered inoperable while a glowing red object was overhead (Gallagher 2022; Grusch 2023) | Ten Echo missiles did lose alert (history, SAC). The red object belongs to Salas's Oscar account, which no 1967 record read mentions. |
| UFO reports came in at Echo as the missiles failed | Figel (via Salas, Hastings) and Kaminski's recollection say yes; Carlson says no; the history says "disproven", on an unreleased report. |
| A second flight (Oscar) lost missiles under a UFO | Salas since 1996, re-dated in 2006. Meiwald's 1996 letter has a UFO report but no missiles. Figel and Carlson deny it. No record found. |
| The investigation found the cause | No logical cause (Q1); appears EMP or electrostatic (OOAMA); adverse-power tests negative (Q4); a noise pulse (Nalty). No source of the pulse named. |
| It was a commercial power failure | Dunning and Hebert. The history logs the power fault at 1450, six hours after the shutdown, and found power switching not the cause. |
| The Pentagon attributed it to an EMP test | Attributed to the WSJ (2025) by Wikipedia; as quoted, the article neither names Malmstrom nor states it. |

| Topic | Earliest | Later |
|---|---|---|
| Salas's flight | November (1996) | Oscar (2000 on); he first believed Echo |
| Date of his shutdown | 16 March 1967 (1996-2005) | 24/25 March (2006 on, via Jamison and Belt) |
| Missiles lost in his flight | four or five (1996) | six to eight (2000); all or nearly all ten (2010); all ten (2023) |
| The object at the gate | red glow, saucer shaped (1996) | red oval 30-40 ft (2010); orange disc (2023); "a glowing red orb" (2022) |
| The injured guard | flown out by helicopter (1996) | minor hand injury not caused by the object (2010); none (Meiwald 1996) |
| UFO reports at Echo | "disproven" (1967) | reports from teams (1996); a guard and strike teams (2000); a "large round object" (2008) |
| Speed at Echo | within 10 s; 10-40 s (1967) | half a minute (1996); three or four minutes (2010) |
| The cause | no logical cause; EMP or electrostatic; noise pulse (1967-69) | EMP of unknown source with UFOs (1996); power anomaly (c. 2010); power fault (2022); EMP test (2025, as attributed) |

## 10. What this example adds to the design

- **A conflict about place, not only time.** `cf-malm67-which-flight` records the same account set at three different launch control centers in succession.
- **An official statement whose basis is withheld.** The history's "disproven" (`ana-341smw-1967-q1-echo-no-logical-cause`) rests on an engineering report that has not been released. The analysis records that gap as a `complicates` point, without weighing it.
- **A context report kept in the event.** Belt has no missile element in its own file. It is included because a retelling dates itself by it. It is not merged with the Oscar report.

## Newspaper pages added, December 2026

Two Great Falls Tribune pieces: 10 March 1997 (`doc-gftribune-1997-03-10-did-ufos-cause-shutdown`), where Carlson's account differs from Salas's on the debrief (`cf-malm67-echo-debrief`), and page 3A of 28 September 2010 (`doc-gftribune-2010-09-28-malmstrom-witness-reports`). They add two recollected sightings as reports: McDonough, September 1966 (`rpt-1966-09-malmstrom-mcdonough-launch-facility-disc`), and Ortyl, March 1967 (`rpt-1967-03-malmstrom-ortyl-launch-control-object`).
