# Worked example: the Great Falls, Montana film (Mariana), August 1950

> **Narrative:** the full account in event order, with how the stories shifted, is in [montana-film-1950-narrative.md](montana-film-1950-narrative.md).

In August 1950 Nick Mariana, general manager of the Great Falls baseball club, and his 19-year-old secretary saw two bright objects from the city ball park. He filmed them in colour on a 16 mm camera. The film shows two round white images crossing the sky and passing behind a water tower.

The Air Force's view of the film changed over time:

- October 1950: too dark to analyse.
- December 1950: sun reflections from two F-94 fighters that landed at the nearby air base at 11:30 and 11:33.
- 1952: "Possibly Aircraft" on the record card, and "Unknown" in a letter to Hearst's lawyers.
- 1956 and 1959: the F-94s again.

Other readings:

- **Ruppelt (1956):** an unknown.
- **The Navy's photo lab (1953):** measured high speeds at an assumed range.
- **The Robertson panel (1953):** suspected plane reflections.
- **Baker of Douglas (1956):** no clear-cut answer; the airplane explanation strained.
- **Hartmann (Condon Report, 1968):** the airplane explanation tenable, but the objects best regarded as unidentified.

The date is open. It is 15 August in the 1950 report, 5 August in a December 1950 message, and "the 5th or 15th" in Mariana's own 1953 statement. Craig found the team was playing in Idaho on 15 August. If 15 August is wrong, the F-94 landings lose their relevance.

Mariana said from 1952 on that the Air Force cut the best frames. The file denies it, and every count of the film's length differs. The event exercises:

- **a contemporary record against later memory:** the October 1950 report and Mariana's January 1953 statement differ on duration, speed, hovering and the first sighting (`ana-xenograph-2026-montana-sources`, drift table below);
- **an official verdict that moved:** "too dark", then sun reflection, then "Unknown", then the F-94s again, all from the same Air Force file;
- **a date that decides an explanation:** the F-94 and anti-balloon arguments both need 15 August (`cf-mtfilm-date`);
- **a disputed artifact:** frames said to be missing, with five different footage counts (`cf-mtfilm-frames`, `cf-mtfilm-length`).

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/1950/montana-film-1950.yaml`, `evt-montana-film-1950`). Where the two disagree, the records win. The event was a stub created from the 2026 PURSUE release (`doc-pursue-dow-uap-d098`) and referenced by the Robertson panel (`evt-robertson-panel-1953-01`), the 1968 House symposium (`evt-house-ufo-symposium-1968-07-29`) and the Condon Report release (`evt-condon-report-release-1969-01`). It keeps its ID and those references. No duplicate stub was found.

<!-- xenograph:counts evt-montana-film-1950 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 1 | 0 Project Blue Book, 1 from other documents |
| Documents | 36 | 15 verified_ocr, 15 verified, 5 located, 1 known_unlocated |
| People | 41 | 37 named (public role or publicly tied to the case), 1 groups, 3 pseudonymous individuals |
| Analyses | 28 | 24 different authors |
| Links | 0 |  |
| Context facts | 1 | astronomy 1 |
| Conflicts | 17 | 17 open |
| Open questions | 9 |  |
| Timeline entries | 47 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is the sighting and the film, and the Air Force papers about them from 1950 to 1959 (Project Blue Book file, 114 pages). Also in scope:

- the Navy Photographic Interpretation Center's 1953 report (PURSUE, `doc-pursue-dow-uap-d098`);
- the Robertson panel's view (Durant report);
- the Douglas study by Robert Baker (1955-56) and his 1968 paper;
- the Condon Report (Craig and Hartmann);
- NICAP, Randle, Leming, Greenwood, Hall and Connors, and Gross;
- local retellings from 2013 to 2026.

Not read:

- any newspaper page image (the Great Falls Leader and Tribune, the Berkshire Eagle and AP items are known from transcriptions or clipping lists);
- the 1951 Cosmopolitan article;
- Klass's book;
- the 1956 documentary;
- the film itself.

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-1950-08-great-falls-mariana-film` | 5 or 15 Aug 1950, 11:25-11:30 MST (`cf-mtfilm-date`) | city ball park (Legion Park), Great Falls | two bright discs or round lights. **1950:** heading south at about 10,000 ft and 200 mph, about 20 s, lost behind the water tower. **1953:** motionless by the smelter stack, tilting, an arc at over 400 mph, hovering 2-3 minutes, about 3 1/2 minutes. Filmed in 16 mm Kodachrome | `doc-osi-1950-10-06-brynildsen-great-falls-report`, `doc-atw-1953-01-09-mariana-interrogation` |

One report covers both witnesses: they watched together, and the secretary's account comes to us only through the 1950 and 1953 papers and a 1967 interview. The 1953 report mentions other witnesses by hearsay; none were found.

## 3. People

Mariana is named (`person:nick-mariana`): the case has been known by his name since 1950. His secretary was a private person aged 19 at the time. She is named in one Air Force file copy and in later books and web pages, but she is not named here (`witness:great-falls-1950-08-secretary`).

The officials appear in their roles, each with an `agency`:

- **1950:** `person:john-brynildsen` (15th District OSI) and `person:james-f-x-oconnell` (5th District OSI);
- **AMC and ATIC:** `person:harold-watson`, `person:frank-l-dunn`, `person:george-gregory`, `person:john-g-eriksen` and `person:robert-friend`;
- **HQ USAF:** `person:william-a-adams` and `person:dewey-fournet`;
- **Project Blue Book:** `person:edward-ruppelt`;
- **1701st Air Transport Wing:** `person:peter-marquez` and `person:raymond-l-kolman`;
- **Navy:** `person:l-w-keith`, `person:r-s-neasham` and `person:harry-woo`;
- **Malmstrom AFB:** `person:donald-m-hamilton` (1955) and `person:troy-hallsell` (2026).

Others:

- **The Leader's letter writer:** `person:c-t-sullivan`.
- **Douglas:** `person:a-m-rochlen` and `person:robert-baker`.

Some people stay unnamed:

- Great Falls residents whom Craig interviewed in 1967 (`group:great-falls-1950-early-film-viewers`). Greenwood names them, but they spoke only privately.
- Leming's informant (`anon:great-falls-leming-informant`).
- The secretary's husband, quoted in 2008 (`anon:great-falls-secretary-spouse`).

## 4. Documents and how they were read

- **The Blue Book file** (`doc-bb-1950-08-15-great-falls-mariana-file`, Black Vault copy of the NARA microfilm, 114 pages):
  - The text layer is unusable, so a Sonnet reader read every page from page images.
  - The compiler rechecked these pages on the image: the record card (p001), the OSI report (p019-p024), the January 1953 interview (p072-p074), the December 1950 message (p106), the May 1952 Hearst letter (p107) and the Leader letter (p082).
  - Mariana's name is redacted throughout.
  - Separate records cover the OSI report (`doc-osi-1950-10-06-brynildsen-great-falls-report`, also in PURSUE file D105), the 1953 interview (`doc-atw-1953-01-09-mariana-interrogation`) and the Douglas report (`doc-douglas-1956-baker-montana-film-analysis`).
- **The Navy report** (`doc-pursue-dow-uap-d098`): read on page images, because the text layer is garbled. Now `verified`, dated 4 May 1953.
- **PURSUE D105** (`doc-pursue-dow-uap-d105`): its Great Falls pages were read. They duplicate the OSI report and hold the November 1952 request to the Navy.
- **The Condon Report:** Case 47 was read in the project1947 transcription, which has the conclusion that the NCAS copy lacks. Craig's Section III chapter 1 was read in the NCAS text.
- **Ruppelt (1956, ch. 16):** Project Gutenberg text.
- **Durant report:** the CIA PDF.
- **Baker 1968:** the rr0 transcription.
- **NICAP 1964 (p. 88):** the Black Vault reproduction.
- **Randle, Leming, Greenwood, Hall and Connors, and the 1957 Chop letter:** read only as reprints on Patrick Gross's site.
- **Press:**
  - The Leader item and two AP items were read only in Gross's and the History Museum's transcriptions.
  - The Tribune clippings of October 1950 and April 1956 are known only from the museum's list.
  - The three Dayton Daily News clippings (October 1950) were read on the Blue Book page image.

## 5. Analyses

The analyses are listed in date order. They are not ranked.

| Analysis | Author, date | View | Responds to (stance) |
|---|---|---|---|
| `ana-osi-1950-10-06-witness-background` | Brynildsen (OSI), Oct 1950 | Mariana reliable; secretary "fairly reliable"; F-94 landings recorded | |
| `ana-amc-1950-10-film-too-dark` | AMC Intelligence (Watson), Oct 1950 | film too dark to analyse; matter closed | |
| `ana-amc-1950-12-19-f94-sun-reflection` | Air Force message, 19 Dec 1950 | most probably sun reflection on the two F-94s | |
| `ana-atic-1952-01-02-record-card` | Project record card, 1952 | "Possibly Aircraft" | Dec 1950 (agrees) |
| `ana-atic-1952-05-16-dunn-unknown` | Dunn (ATIC), May 1952 | probable cause "Unknown" | Dec 1950 (disagrees) |
| `ana-usaf-1952-1956-frames-not-removed` | Air Force file, 1952-56 | film damaged on arrival; nothing removed | |
| `ana-1701atw-1953-01-09-witness-assessment` | Marquez (1701st ATW), Jan 1953 | Mariana polite, consistent, sincere | |
| `ana-robertson-panel-1953-great-falls` | Robertson panel, Jan 1953 | probably plane reflections | NPIC (disagrees) |
| `ana-npic-1953-montana-film-measurements` | Navy PIC, May 1953 | high speeds if five miles away; not identifiable as known objects | |
| `ana-douglas-1956-baker-no-clear-conclusion` | Baker (Douglas), Mar 1956 | no clear-cut conclusion; airplane reflections strained | |
| `ana-atic-1956-05-04-watson-reply-douglas` | Watson (ATIC), May 1956 | agrees with the report's conclusion paragraph; frame claim without foundation | Douglas (partly agrees) |
| `ana-ruppelt-1956-montana-unknown` | Ruppelt, 1956 | an unknown | Dec 1950, panel (disagrees) |
| `ana-usaf-1956-06-01-f94-no-reason-to-alter` | Eriksen (ATIC), Jun 1956 | F-94s; Douglas photos as corroboration | Dec 1950 (agrees), Douglas (partly agrees), Ruppelt (disagrees) |
| `ana-usaf-1959-02-12-friend-two-f94` | Friend (Blue Book), Feb 1959 | analysed as two F-94s | 1956 (agrees) |
| `ana-nicap-1964-montana-film` | NICAP, 1964 | Air Force explanation strained; footage missing | 1956 (disagrees) |
| `ana-craig-1968-date-and-recollections` | Craig (Condon project), 1968 | date open to question; recollections diverge | Dec 1950 (disagrees) |
| `ana-hartmann-1968-case47-unidentified` | Hartmann (Condon Report), 1968 | planes tenable but regard as unidentified | Douglas (partly agrees), 1956 (disagrees) |
| `ana-baker-1968-jas-no-natural-phenomenon` | Baker, 1968 | no natural phenomenon fits | Douglas (revises), 1956 (disagrees) |
| `ana-baker-1968-symposium` | Baker, House symposium, Jul 1968 | the Great Falls and Tremonton films resist explanation | |
| `ana-klass-1974-f94-reflections` | Klass, 1973-74 (`secondary_only`) | F-94s; airliner photo comparison | Ruppelt (disagrees) |
| `ana-randle-1980-unidentified` | Randle, 1980 | unidentified | 1956 (disagrees) |
| `ana-leming-1986-relocation-offer` | Leming, 1986 | second-hand story of an Air Force offer to Mariana | |
| `ana-greenwood-2000-film-cut-twice` | Greenwood, Sep 2000 | the film was cut after 1950 and again later | Air Force frames position (disagrees) |
| `ana-gross-2001-montana-dossier` | Gross, 2001 | 5 August; four analyses against planes | Klass (disagrees), Craig (partly agrees) |
| `ana-mitchell-2023-secretary-pressure-report` | Mitchell, 2023 | 2008 report that the secretary was pressed to back him | |
| `ana-hallsell-2026-looks-like-jets` | Hallsell (Malmstrom), 2026 | looks like jets to a modern viewer | |
| `ana-xenograph-2026-montana-sources` | Xenograph, Dec 2026 | what the record can and cannot settle | |

## 6. Conflicts

All are open.

- `cf-mtfilm-date`: 15 August / 5 August / "5th or 15th".
- `cf-mtfilm-first-press-date`: Leader item dated 15 August (museum) or about 6 August (Gross); Craig found no mention before 12 September.
- `cf-mtfilm-showing-date`: Tribune Round Table item 11 September or 11 November 1950.
- `cf-mtfilm-handover-date`: AP says the film was taken by 12 September; the OSI papers say 4-6 October.
- `cf-mtfilm-duration`: 20 s / 8 s / 7 s / 15 s / 3 1/2 minutes / 50 s.
- `cf-mtfilm-speed`: 200 mph / "not too fast" / over 400 mph / 19-740 mph by range / 189-1,374 mph at five miles.
- `cf-mtfilm-position`: 3/4 mile and 10,000 ft at 35 deg / 2-2.5 miles and 5,000-10,000 ft at 30 deg / 5,000 ft / 15 deg in the first frames.
- `cf-mtfilm-direction`: south to the west / north to south-east / from the NNW stack in an arc to the south-west / 171 deg on the film.
- `cf-mtfilm-motion`: steady and spinning / motionless, tilting, hovering / steady on the film.
- `cf-mtfilm-object-count`: two / one (the secretary in 1967).
- `cf-mtfilm-jets`:
  - jets east of him just after filming;
  - jets elsewhere a minute or two later;
  - two planes landing behind him;
  - none recalled.
- `cf-mtfilm-frames`:
  - nothing removed (Air Force);
  - 15-20 frames;
  - about 35%;
  - the first 30-35 frames;
  - a quarter or fifth.
- `cf-mtfilm-length`: about 15 ft / 8 ft / 315 or about 280 frames / about 7 ft / 243 frames.
- `cf-mtfilm-lens`: F 1.9 wide-angle telephoto / 3 in. Wollensak Raptar f/4.
- `cf-mtfilm-panel-day`: Wednesday 14 January (Durant) / Friday (Ruppelt).
- `cf-mtfilm-sound`: none or whoosh / perhaps a whistle / a swoosh.
- `cf-mtfilm-residence`: Mariana moved to Portland soon after November 1952 (Leming) / interviewed at Great Falls in January 1953, phoned in 1955.

## 7. Source register

### Verified

- **Contemporary records:**
  - the Blue Book file and its OSI report, 1953 interview and Douglas report;
  - the Navy report (D098);
  - PURSUE D105;
  - the Durant report.
- **Books and reports:**
  - Ruppelt (1956);
  - the Condon Report (Case 47 and Sect. III ch. 1);
  - the 1968 House symposium.
- **Web pages:**
  - Gross's dossier;
  - Film Threat (2013);
  - the History Museum (2022);
  - Distinctly Montana (2023);
  - KRTV (2026).

### Read in transcription (verified_ocr)

- the Leader item;
- AP of 12 September and 12 October 1950;
- the Tribune showing item;
- Baker (1968);
- NICAP (1964);
- Randle (1980);
- Leming (1986);
- Greenwood (2000);
- Hall and Connors (2000);
- Chop's 1957 letter.

### Located, not read

- the AP item of 6 October 1950;
- Tribune items of 5, 6 and 11 October 1950 and 24 April 1956;
- the 1956 documentary.

### Known, not located

- the Cosmopolitan article (January 1951);
- the 2008 Tribune article.

## 8. Timeline

The full dated timeline (47 entries, with sources and strengths) is in the event record. Key points:

| When | What |
|---|---|
| 5 or 15 Aug 1950, 11:25-11:30 MST | sighting and filming (`cf-mtfilm-date`) |
| 15 Aug 1950, 11:30 and 11:33 MST | two F-94s land at Great Falls AFB; the team is at Twin Falls, Idaho (Craig) |
| 13 Sep 1950 | the Leader offers the film to Air Materiel Command ("several days ago") |
| 4-6 Oct 1950 | OSI takes about 15 ft of film and reports |
| 10-12 Oct 1950 | AMC: too dark; matter closed |
| 19 Dec 1950 | message: most probably sun reflections on the F-94s |
| 16 May 1952 | ATIC to Hearst's lawyers: "Unknown" |
| Oct-Nov 1952 | the Air Force borrows the film again; the dispute over missing frames begins |
| 9 Jan 1953 | Mariana's re-interview: "5th or 15th", hovering, 3 1/2 minutes |
| 14 Jan 1953 | the Robertson panel sees the film |
| 4 May 1953 | the Navy PIC report |
| 24 Mar 1956 | the Douglas report (Baker) |
| 1956 | the Greene-Rouse documentary; Ruppelt's book |
| May-Jun 1956 | ATIC restates the F-94s |
| 1967-68 | Craig's visit; Baker's paper; the Condon Report |
| 1986 | Leming's relocation-offer story |
| Sep 2000 | Greenwood counts 243 frames in the National Archives print |
| Aug-Sep 2026 | PURSUE publishes the Navy report and the 1952 file |

## 9. Claims ledger and drift

| Claim | Status as written |
|---|---|
| Two F-94s landed at 11:30 and 11:33 MST on 15 Aug 1950 | in the 1950 OSI report from base records |
| The objects were sun reflections from the F-94s | Air Force position 1950-59; contested; undercut if the date was not 15 August |
| The Air Force removed frames | Mariana from 1952; denied in the file; counts disagree |
| The objects hovered 2-3 minutes over the tower | Mariana, 1953 only; the film shows steady motion |
| Mariana was offered a job and money to drop it | second-hand, unnamed source (1986) |
| Mariana pressed his secretary to back him | her husband in 2008, via a 2023 retelling |

| Topic | Earliest | Later |
|---|---|---|
| Duration | about 20 s; 7 s for the secretary (1950) | 3 1/2 minutes with hovering (1953); about 50 s (Baker 1956) |
| Speed | about 200 mph; "not too fast" (1950) | over 400 mph (1953) |
| First sighting | two discs heading south, to the west (1950) | motionless by the NNW smelter stack, tilting, then an arc (1953 on) |
| Missing frames | no complaint in 1950 | 15-20 (1952); about 35% (1953); first 35 with a notch (1955-56); a quarter (1967); cut twice (2000) |
| The jets | seen east of him just after filming (1950) | elsewhere a minute or two later (1956); none recalled (1967) |
| The secretary | saw them about 7 s; confirmed his account (1950, 1953) | one object (1967); pressed to back him (2008, via 2023) |
| Date | 15 August (Oct 1950) | 5 August (Dec 1950); 5th or 15th (1953, 1956); open (1968); 5 August (2001) |
| Air Force conclusion | too dark; closed (Oct 1950) | F-94 reflections (Dec 1950); possibly planes, "Unknown" (1952); F-94s (1956, 1959) |
| Mariana's work | ball-club manager and radio sports commentator (1950) | owner of a Missoula radio station (1956 summary; Baker 1968) |

## 10. What this example adds to the design

- A single film case with the official verdict recorded five times, in five analyses by the same service, so the moves are visible as `responds_to` stances rather than a single "evaluation".
- A sky context record computed for both candidate dates (`ctx-astro-1950-08-great-falls-sun`, script `context/sky_greatfalls1950.py`), because the date is in dispute.
- The witness's own later statement (1953) recorded beside the first report rather than merged into it, with the differences as conflicts and drift rows.

## Newspaper leads (not read)

- Great Falls Leader, 5-16 August 1950: the "baseballs come home to roost" item and the baseball schedule.
- Great Falls Tribune: 6-16 August, 11 and 12 September, 5, 6 and 11 October, 6-7 November 1950; 12 January 1951; 24 April 1956; 2008 (the secretary's husband).
- Berkshire Eagle / AP: 6 August, 12 September, 6 and 12 October 1950.
- Dayton Daily News, October 1950 (clippings are in the Blue Book file).
- Cosmopolitan, January 1951 (Considine).
