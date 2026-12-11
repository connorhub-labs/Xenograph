# Worked example: Rendlesham Forest, Suffolk, December 1980

> **Narrative:** the full account in event order, with how the stories shifted, is in [rendlesham-1980-narrative.md](rendlesham-1980-narrative.md).

Britain's best-known UFO case: over two nights after Christmas 1980, US Air Force security police and then the deputy base commander of the twin bases RAF Bentwaters and RAF Woodbridge followed lights in Rendlesham Forest, found marks in a clearing, took Geiger readings, and recorded star-like objects on tape. It exercises parts of the design the earlier events did not:

- a case whose official core (a memo, five witness statements, a police log, a tape, MoD minutes) is small and mostly readable, while its later retellings are large;
- a key document (Halt's memo) that dates both nights later than the other records (27 Dec for the first night, 29 Dec for Halt's night of 27-28 Dec), so every date carries a conflict;
- analyses that answer each other across forty years (MoD, a former Chief of the Defence Staff, an astronomy writer, the base commander, the deputy commander revising his own account);
- a published claim of a prank and its rebuttal, and a witness's later account set against his own statement from the time.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/1980/rendlesham-forest-1980-12.yaml`, `evt-rendlesham-forest-1980-12`). Where the two disagree, the records win. Times are UK local time, which in December equals UTC/GMT.

<!-- xenograph:counts evt-rendlesham-forest-1980-12 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 3 | 0 Project Blue Book, 3 from other documents |
| Documents | 95 | 67 verified, 23 verified_ocr, 4 secondary_only, 1 located |
| People | 30 | 29 named (public role or publicly tied to the case), 1 groups, 0 pseudonymous individuals |
| Analyses | 18 | 13 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 16 | 14 open, 2 resolved_by_primary |
| Open questions | 11 |  |
| Timeline entries | 71 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is the two nights: the east-gate patrol's sighting early on 26 December 1980 (Halt's memo: 27 December), the marks found that morning, and Halt's search on the night of 27-28 December (memo: 29 December). The evening of 26 December, when Halt rode with the patrol and, by Conrad's account, saw nothing, is in the timeline only. The handling of the memo (USAF, RAF, MoD, 1981-1985), its release (1983), the parliamentary questions (1983-2001) and the later claims (1996-2015) are included as documents and analyses. The Cosmos 749 rocket re-entry of 25 December and the 02:50 UT fireball are recorded only as parts of an analysis, not as reports of this event.

The stub `evt-rendlesham-forest-1980-12` came from the TNA MoD UFO files collection (`col-tna-mod-ufo-files`); its ID, its link to `doc-tna-defe-24-1948-1` and the BBC's 2009 article `doc-bbc-2009-08-17-minister-warned-over-uk-roswell` are kept.

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-1980-12-26-rendlesham-east-gate-lights` | **conflicting**: ~03:00 26 Dec (statements) / ~0300 27 Dec (memo); police called 04:11; search ended ~03:54 | East gate of RAF Woodbridge and the forest and fields east of it | Red, blue, white and yellow lights; three airmen go in on foot; a beacon followed for about 2 miles; Penniston sees an object from about 50 m; the memo summarises a metallic triangle | `doc-usaf-1980-12-penniston-statement`, `doc-usaf-1980-12-burroughs-statement`, `doc-usaf-1980-12-cabansag-statement`, `doc-usaf-1981-01-02-chandler-statement`, `doc-usaf-1981-01-02-buran-statement`, `doc-suffolk-police-1980-12-26-incident-log` |
| `rpt-1980-12-26-rendlesham-ground-marks` | **conflicting**: 10:30 26 Dec (police) / "the next day" (memo) / 27 Dec 13:30 (Conrad chronology) | Clearing about 2 miles east of the east gate, near the forest edge | Three marks: of no depth, possibly an animal (police); 1.5 in deep, 7 in across, in a triangle (memo); Geiger readings during Halt's search | `doc-suffolk-police-1980-12-26-incident-log`, `doc-usaf-1981-01-13-halt-memo-unexplained-lights`, `doc-ridpath-halt-tape-transcript` |
| `rpt-1980-12-28-rendlesham-halt-party-lights` | **conflicting**: 01:48-04:00 28 Dec (tape) / night of 29 Dec (memo) | From the marks east across two fields past a farmhouse | A flashing red (or yellow) light through the trees, "pieces" coming off, up to five lights; two star-like objects north and one south about 10 degrees up, the southern one beaming light down; RAF Watton saw nothing on radar | `doc-ridpath-halt-tape-transcript`, `doc-usaf-1981-01-13-halt-memo-unexplained-lights` |

Radiation readings sit as a `sensors` entry on the marks report (kind `other`, status conflicting). No radar sensor is recorded: the one radar-track claim (News of the World, 1983) is second-hand and is listed in the drift table and claims ledger instead, and the radar checks (Watton, Neatishead) are in the reports' details and in `ana-mod-1981-no-defence-significance`.

Two vocabulary terms were added for this event: shape `triangle` (Halt's memo) and `box` (Penniston's diagram; Conrad's "generally rectangular").

## 3. People

All named people are USAF airmen and officers, Suffolk police officers, MoD and RAF officials acting in their roles, or people publicly tied to the case (authors, a forester and former airmen who spoke to the press). First-night airmen: `person:james-penniston`, `person:john-burroughs`, `person:edward-cabansag`; radio and control: `person:j-d-chandler`, `person:fred-buran`; the desk airman who phoned the police, `person:a1c-armold`; police: `person:brian-cresswell`; second night: `person:charles-halt`, `person:bruce-englund`, `person:monroe-nevels`, `person:bobby-ball` and `group:rendlesham-1980-12-28-halt-party`; commanders: `person:ted-conrad`, `person:donald-moreland`, `person:mike-verrano`; MoD and RAF: `person:simon-weeden`, `person:derek-coumbe`, `person:jack-badcock`, `person:pam-titchmarsh`, `person:nick-pope`, `person:peter-bent` (USAF, FOIA release); later voices: `person:lord-hill-norton`, `person:ian-ridpath`, `person:david-clarke`, `person:kevin-conde`, `person:georgina-bruni`, `person:vince-thurkettle`, `person:larry-warren`, `person:richard-bertolino`. Names redacted in the police documents and the MoD files (s.40) are not restored; where Clarke or Ridpath name the author of a paper whose signature the TNA copy redacts (Coumbe, Badcock, Pope), the record says the attribution rests on them. Members of the public who wrote to the MoD are not named. Moreland signs as Squadron Leader in 1981-83, settling `cf-rf80-moreland-rank` for that period. Ministers and MPs in the 1983-85 correspondence (Heseltine, Stanley, Lord Trefgarne, Sir Patrick Wall, Merlyn Rees, David Alton) are named in the document records only.

## 4. Documents and how they were read

The collector's report was not taken on trust: it leans on Ridpath and Clarke. For this record:

- **The National Archives' digital copies (downloaded 6 Dec 2026, Discovery order 3759756; PDFs kept off the repository):** the MoD's Rendlesham file DEFE 24/1948/1 (190 images) was read through, every page by machine OCR and every cited page on the image; DEFE 24/1925/1 (345 images), DEFE 31/174/1 (347), DEFE 24/1924/1 (178) and DEFE 24/2030/1 (297) were read by machine OCR of every page and searched for the case, and the Rendlesham papers found in them (the 1985 Hill-Norton and Trefgarne papers, the note of their meeting, the 1985 tape letters, the 1986 Central TV minute, Clarke's 2001 request) were read on the image or, where marked `verified_ocr`, from the OCR. DEFE 24/1924/1 holds nothing on the case. Image numbers count from the first page of each file's part 01; Ridpath's page numbers for the same files run one higher. No 1985 parliamentary question on the case was found in these files (the PQ papers present are those of October 1983, with Hansard extracts of 1983-84), and the 1 May 1985 Hill-Norton letter and the 2001 Hill-Norton correspondence are not in them.
- **Read on the image here:** Halt's memo (also the MoD file copy, DEFE 24/1948/1 image 5); all five first-night statements with Penniston's two diagrams and Burroughs's drawing; police log pp.1-2 and the Chief Constable's 1983 letter; the MoD's 1981 papers (Moreland's covering letter, the Ops(GE)2b minutes of 26 Jan and 16 Feb, the radar inquiries and the Neatishead and Watton replies, the DI52 and DI55 minutes), the 1983 Ops(GE) minute and PQ background note, both DS8 letters to Ridpath (file copies), Trefgarne's letter of 19 June 1985, Hill-Norton's of 26 July 1985, the Trefgarne briefing (both pages) and its covering minute; Pope's 1994 minute; the News of the World front page (top only); Halt's 2010 affidavit; the notebook frame Ridpath reproduces.
- **Read from OCR, not checked line by line on the image** (`verified_ocr`): several 1982-85 MoD letters in DEFE 24/1948/1 (cited with their image numbers), the 1988 and 1999 police letters, the Bentwaters public affairs letter of 1984, and the opening pages of the 2001 Hill-Norton correspondence.
- **Read as web text:** the Hansard written answers 1983-2001, Ridpath's tape transcript and analysis pages, Clarke's paper, Conde's email (Ridpath's copy), the EADT 2003 article (a reproduction), the NZ Herald reprint of The Independent, the EADT Burroughs article, the BBC 2010 piece.
- **Quoted elsewhere only** (`secondary_only`): Conrad's 2010 statement (Clarke), Hill-Norton's letter of 1 May 1985 (press; Trefgarne's reply is in the MoD file), the BAA fireball newsletter and the 1996 Omni interview (Ridpath).
- **Located, not read:** the audio of Halt's tape.

## 5. Analyses

| Analysis | Author | Bearing in brief | Answers |
|---|---|---|---|
| `ana-halt-1981-unexplained-lights` | Halt (USAF) | "Unexplained Lights", no conclusion | |
| `ana-suffolk-police-1980-lighthouse-animal-marks` | Suffolk Constabulary | only the lighthouse visible; marks possibly an animal; beacon and lighthouse beams (1999) | |
| `ana-di52-1981-radiation-above-background` | MoD DI52 | no serious explanation; 0.1 mR significantly above background | |
| `ana-mod-1981-no-defence-significance` | MoD | nothing on radar; no defence significance; no interviews | |
| `ana-hill-norton-1985-not-perfunctory` | Lord Hill-Norton | either airspace intrusion or serious misperception | disagrees with the MoD |
| `ana-mod-1985-trefgarne-briefing` | MoD | no additional action; Halt's delay shows its weight | disagrees with Hill-Norton |
| `ana-thurkettle-1983-lighthouse-rabbits-axe-marks` | Vince Thurkettle | lighthouse; rabbit diggings; axe marks | |
| `ana-ridpath-1985-lighthouse-and-stars` | Ian Ridpath | lighthouse (5-s flash) and bright stars | disagrees with Halt 1981; agrees with Thurkettle |
| `ana-ridpath-2020-fireball-first-night` | Ian Ridpath | 02:50 UT fireball started the first night | disagrees with Halt 1981 |
| `ana-ridpath-radiation-background` | Ian Ridpath | readings were background | disagrees with DI52, Halt 1981 |
| `ana-conde-2001-patrol-car-prank` | Kevin Conde | a patrol-car light prank may have seeded it | |
| `ana-bruni-2003-prank-rejected` | Georgina Bruni | the prank does not fit place, weather or silence | disagrees with Conde |
| `ana-penniston-1996-touched-landed-object` | James Penniston | a landed object examined and touched; notes made at the time | |
| `ana-ridpath-2010-penniston-notebook-doubts` | Ian Ridpath | the notebook's date and time are wrong | disagrees with Penniston |
| `ana-burroughs-2015-radiation-injury` | John Burroughs | VA coverage confirms radiation harm | |
| `ana-halt-2010-affidavit-extraterrestrial` | Halt | extraterrestrial; disinformation | revises Halt 1981; disagrees with Ridpath |
| `ana-conrad-2010-unexplained-but-explainable` | Ted Conrad | unexplained but explainable; saw nothing; no conspiracy | disagrees with Halt 2010 |
| `ana-clarke-2011-unresolved-mod-cursory` | David Clarke | MoD inquiry cursory; legend outgrew the documents; unresolved | partly agrees with the MoD and with Ridpath |

Each records what complicates it. None is ranked.

## 6. Context

No computed context facts yet. The sky check Ridpath relies on (Sirius setting in the south-west at about 7 degrees at 04:00 on 28 Dec; Deneb and Vega low in the north) has not been recomputed here (`oq-rf80-sky`); nor has the fireball's track (`oq-rf80-fireball`).

## 7. Conflicts

| ID | On | In brief |
|---|---|---|
| `cf-rf80-first-night-date` | first-night report, start | 26 Dec (police, four statements) vs 27 Dec (memo, News of the World, MoD 1985 and 1994) vs the notebook's 27 Dec 12:20 |
| `cf-rf80-halt-night-date` | Halt's night, start | 27-28 Dec (affidavit, Conrad chronology) vs 29 Dec (memo, the MoD's 1981 radar inquiries, Trefgarne briefing) |
| `cf-rf80-first-time` | first-night report, start | ~03:00 lights vs 04:11 police call vs 02:50 UT fireball (proposed trigger) vs notebook 12:20 |
| `cf-rf80-north-object-count` | Halt's night, object count | two in the north (memo, tape) vs three (affidavit) |
| `cf-rf80-radiation` | marks report, sensors | memo 0.1 mR; tape "half of a millirem", "seven tenths"; DI52 "significantly higher"; background (Conrad via Nevels; Ridpath; the makers) |
| `cf-rf80-object-size` | first-night report, size | 2-3 m by 2 m (memo) vs 9 ft by 6 ft (MoD 1985) vs slightly larger than a jeep (Conrad) |
| `cf-rf80-object-shape` | first-night report, shape | metallic triangle (memo) vs lights and a beacon (Burroughs, Cabansag) vs small boxy diagram (Penniston) vs touched landed object (Penniston from 1996) |
| `cf-rf80-closest-approach` | first-night report, details | 50 m (statement, Chandler) vs never close (Conrad) vs touched (later) |
| `cf-rf80-marks-depth` | marks report, size | 1.5 in deep (memo) vs no depth (police) |
| `cf-rf80-police-visits` | marks report, details | 04:11 search and 10:30 visit (police) vs one afternoon visit (Conrad) vs 19:00 (chronology) |
| `cf-rf80-trefgarne-file` | Trefgarne briefing | **resolved**: DEFE 24/1925/1 images 114-115 (Ridpath's pp.115-116, counted one higher), not DEFE 24/1924/1 (Clarke) |
| `cf-rf80-notebook-date` | Penniston's later account | notebook 27 Dec 80 12:20 vs 26 Dec ~03:00 |
| `cf-rf80-conrad-interview-date` | Conrad | 27 Dec (chronology) vs 28 Dec (his narrative) |
| `cf-rf80-moreland-rank` | Moreland | **resolved for 1980-83**: Squadron Leader in his own letters; Clarke also says Wing Commander |
| `cf-rf80-mod-tapes` | MoD and the tapes | tapes handed to General Gabriel, asking for them suggested (1981) vs no knowledge of any tape (1985) |
| `cf-rf80-radar-recordings` | MoD radar checks | nothing "on any radar recordings" (MoD 1983) vs Watton's films faulty and Neatishead's recorder off (1981 replies) |

## 8. Source register

### Verified (read)

- The National Archives files: `doc-tna-defe-24-1948-1`.
- USAF: `doc-halt-2010-06-17-affidavit`, `doc-usaf-1980-12-burroughs-statement`, `doc-usaf-1980-12-cabansag-statement`, `doc-usaf-1980-12-penniston-statement`, `doc-usaf-1981-01-02-buran-statement`, `doc-usaf-1981-01-02-chandler-statement`, `doc-usaf-1981-01-13-halt-memo-unexplained-lights`, `doc-usaf-1983-06-14-foia-reply-halt-memo`.
- Police: `doc-suffolk-police-1980-12-26-incident-log`, `doc-suffolk-police-1983-11-23-chief-constable-letter`.
- MoD, RAF and ministers (with Hill-Norton's letters): `doc-hill-norton-1985-07-26-letter-trefgarne`, `doc-mod-1981-01-15-moreland-letter-halt-report`, `doc-mod-1981-01-26-ops-ge-letter-radar-stations`, `doc-mod-1981-01-26-ops-ge-minute-di55`, `doc-mod-1981-02-16-ops-ge-minute-ds8`, `doc-mod-1981-02-23-di52-minute`, `doc-mod-1981-02-26-coumbe-note`, `doc-mod-1981-02-raf-neatishead-letter-radar`, `doc-mod-1981-03-02-di55-minute-ops-ge`, `doc-mod-1982-10-20-moreland-letter-ds8a`, `doc-mod-1983-03-21-badcock-minute`, `doc-mod-1983-10-19-ds8-letter-ridpath`, `doc-mod-1983-10-21-pq-7607c-7609c-background-note`, `doc-mod-1983-12-07-ds8-letter-ridpath`, `doc-mod-1985-06-19-trefgarne-letter-hill-norton`, `doc-mod-1985-08-01-ps-us-of-s-af-minute-hill-norton`, `doc-mod-1985-08-23-sec-as2a-letter-tape`, `doc-mod-1985-09-26-sec-as2a-minute-trefgarne-brief`, `doc-mod-1985-10-ps-minister-ds-minute-hill-norton-meeting`, `doc-mod-1985-10-trefgarne-briefing`, `doc-mod-1986-05-14-sec-as2-minute-central-tv-interview`, `doc-mod-1994-01-25-pope-minute-central-tv`.
- Parliament: `doc-hansard-1983-10-24-hc-raf-woodbridge`, `doc-hansard-1984-03-13-hc-ufos`, `doc-hansard-1996-05-07-hc-rendlesham-classification`, `doc-hansard-1996-06-10-hc-rendlesham-papers`, `doc-hansard-1996-07-24-hc-rendlesham-assessment`, `doc-hansard-1997-10-14-hl-halt-memorandum`, `doc-hansard-1997-10-28-hl-bentwaters-nuclear`, `doc-hansard-2001-01-25-hl-rendlesham-special-branch`, `doc-hansard-2001-01-30-hl-rendlesham-bentwaters`, `doc-hansard-2001-04-30-hl-tree-felling`, `doc-hansard-2001-10-16-hl-rendlesham-usaf-material`.
- Press and later: `doc-bbc-2009-08-17-minister-warned-over-uk-roswell`, `doc-bbc-2010-08-11-truth-is-not-out-there`, `doc-clarke-rendlesham-forest-ufos`, `doc-conde-2001-04-05-email-easton`, `doc-eadt-2003-09-08-conde-claim-dismissed`, `doc-eadt-burroughs-medical-payout`, `doc-notw-1983-10-02-ufo-lands-in-suffolk`, `doc-nzherald-2009-08-ufo-reports-went-to-top`, `doc-tna-2009-08-highlights-guide`.
- Ridpath's pages: `doc-ridpath-1985-01-05-guardian-flashlight`, `doc-ridpath-fireball-page`, `doc-ridpath-halt-tape-transcript`, `doc-ridpath-landing-marks-page`, `doc-ridpath-lighthouse-page`, `doc-ridpath-other-lights-page`, `doc-ridpath-penniston-notebook`, `doc-ridpath-radar-page`, `doc-ridpath-radiation-page`, `doc-ridpath-rocket-reentry-page`, `doc-ridpath-trefgarne-page`.

### Transcription or OCR only (verified_ocr)

`doc-clarke-2001-02-07-letter-mod-rendlesham`, `doc-mod-1982-11-ds8-letter-moreland-line`, `doc-mod-1983-03-ds8-minute-ops-ge`, `doc-mod-1983-04-13-ds8-letter-woodbridge`, `doc-mod-1983-05-13-ds8a-letter-sraflo-release`, `doc-mod-1983-10-ds8a-minute-press-line`, `doc-mod-1983-11-17-ds8a-letter-moreland-dates`, `doc-mod-1983-11-heseltine-letter-merlyn-rees`, `doc-mod-1984-06-ds8-letter-uk-eyes-b-forgery`, `doc-mod-1985-05-15-sec-as2a-letter-tape-radar`, `doc-mod-1985-06-12-sec-as-minute-alton-reply`, `doc-mod-1985-06-trefgarne-letter-merlyn-rees`, `doc-mod-1985-08-09-sec-as-minute-ge3-di55-brief`, `doc-mod-1992-07-02-sec-as-letter-raf-bentwaters`, `doc-mod-2001-hill-norton-correspondence`, `doc-suffolk-police-1988-10-27-felixstowe-letter`, `doc-suffolk-police-1999-07-28-letter`, `doc-tna-defe-24-1924-1`, `doc-tna-defe-24-1925-1`, `doc-tna-defe-24-2030-1`, `doc-tna-defe-31-174-1`, `doc-usaf-1984-08-usafe-cnn-questions-signal`, `doc-usaf-1984-11-09-bentwaters-pa-letter`.

### Quoted elsewhere (secondary_only)

`doc-baa-1981-02-meteor-section-newsletter-4`, `doc-conrad-2010-01-15-statement`, `doc-hill-norton-1985-05-01-letter-heseltine`, `doc-omni-1996-penniston-interview`.

### Located, not read

`doc-usaf-1980-12-28-halt-tape` (audio).

Leads not recorded as documents (books and broadcasts not consulted): Butler, Street and Randles, Sky Crash (1984); Warren and Robbins, Left at East Gate (1997); Bruni, You Can't Tell the People (2000); Pope, Open Skies, Closed Minds (1996); Pope with Burroughs and Penniston, Encounter in Rendlesham Forest (2014; named in the EADT Burroughs article); BBC Breakfast Time (Oct 1983), BBC Inside Out (2003); the East Anglian Daily Times and Ipswich Evening Star for Dec 1980-Jan 1981 and Oct 1983 (`oq-rf80-press-1980`).

## 9. Timeline

The event record holds 68 dated entries from the Cosmos 749 re-entry on the evening of 25 December 1980 to the Burroughs disability report (c. 2015). The core, in UK time:

| When | What |
|---|---|
| 26 Dec, 02:50 UT +-5 min | Fireball logged by the BAA (via Ridpath) |
| 26 Dec, ~03:00 | Lights seen from the Woodbridge east gate; Penniston, Burroughs and Cabansag go in |
| 26 Dec, 03:54 | Buran ends the search (beacon) |
| 26 Dec, 04:11 | Bentwaters desk phones Suffolk police; search negative; only the lighthouse seen |
| 26 Dec, 10:30 | Marks reported; PC Cresswell: no depth, possibly an animal |
| 26 Dec, evening | Halt rides with the patrol; nothing seen (Conrad) |
| 28 Dec, 01:25-04:00 | Halt's party: readings, flashing light, star-like objects; Watton call 03:25 GMT |
| 2 Jan 1981 | Chandler and Buran sign statements |
| 13 Jan 1981 | Halt's memo (dates 27 and 29 Dec) |
| 15 Jan 1981 | Moreland forwards the memo to the MoD (DS8a) |
| 26 Jan - 2 Mar 1981 | MoD asks DI55 about the readings and two radar stations about "29 Dec"; Watton's films faulty, Neatishead's recorder off; DI52: readings high; no explanation |
| 2 Oct 1983 | News of the World: "UFO lands in Suffolk" |
| Oct 1983 | MoD press line and PQ answers: nothing of defence interest, nothing on radar |
| 26 Jul - 10 Oct 1985 | Hill-Norton's questions to Trefgarne, the MoD briefing (26 Sep) and their meeting (10 Oct) |

## 10. Claims ledger and drift

The ledger (eight claims) separates what the 1980-81 documents say from later additions: the landing, the metallic triangle, the dates, radiation, radar, beams over the weapons area, the lighthouse, and a cover-up. The drift table follows six topics from the statements and police log to the 1983 press and the 1996-2015 accounts. The narrative's table "What changed" sets them side by side.

## 11. What this example adds to the design

- Dates as conflicts on every report, because the best-known primary document is a day out against the others.
- Sensor readings (radiation) held as a conflicting value object with the tape, the memo, an MoD desk note and later statements as candidates.
- A witness's later account (`ana-penniston-1996-touched-landed-object`) and a commander's revision of his own memo (`ana-halt-2010-affidavit-extraterrestrial`, stance `revises`) recorded as analyses beside the statements from the time, not merged into the reports.
- New shape terms `triangle` and `box`.

## Newspaper pages added, December 2026

The Daily Telegraph of 11 October 1983 (`doc-dailytelegraph-1983-10-11-ufo-lighthouse`) reports a Forestry Commission forester's account that the light was the Orford Ness lighthouse.

Read on page images (Newspapers.com): the Guardian page of 5 January 1985 carrying Ridpath's article and Halt's memo
(already on file), the Manchester Evening News of 12 October 1983
(`doc-manchestereveningnews-1983-10-12-space-craft-landing-inquiry`) and a Reuters story in the Globe and Mail of
8 November 1984 (`doc-globeandmail-1984-11-08-reuters-book-ufo-coverup`). The Reuters story dates the tape of Halt's
party to 30 December, which differs from the dates in the memo and elsewhere on file. East Anglian papers were not
among the pages.
