# Worked example: Florence, October 1954

> **Narrative:** the full account in event order, with how the stories shifted, is in [florence-1954-narrative.md](florence-1954-narrative.md).

The best-known European "mass sighting" of the 1950s: on Wednesday 27 October 1954 a Fiorentina-Pistoiese match at Florence's Comunale stadium paused while the crowd looked up, and fine white filaments ("bambagia silicea", glass fluff) were collected around the city and analysed the same day by a university chemist. It is the second worked event, chosen because it exercises parts of the design the first did not:

- a case known mainly through retellings, where the contemporary record must be rebuilt from scattered reproductions;
- a physical sample, an analysis by a named scientist, and a later letter by him that gives a different element list;
- non-English sources in three languages (Italian, French, English), recorded in their own wording;
- three competing identification hypotheses (spider silk, radar chaff, something unknown) argued decades later, all with what complicates them;
- no Blue Book file and no nearby digitised weather record, so context layers mostly record what is missing.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/1954/florence.yaml`, `evt-florence-1954`). Where the two disagree, the records win. Times are CET (UTC+1); Italy kept no summer time in 1954.

<!-- xenograph:counts evt-florence-1954 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 8 | 0 Project Blue Book, 8 from other documents |
| Documents | 28 | 14 verified, 4 sought, 4 secondary_only, 3 located, 2 verified_ocr, 1 known_unlocated |
| People | 24 | 14 named (public role or publicly tied to the case), 8 groups, 2 pseudonymous individuals |
| Analyses | 11 | 11 different authors |
| Links | 1 |  |
| Context facts | 2 | astronomy 1, weather 1 |
| Conflicts | 8 | 7 open, 1 resolved_by_primary |
| Open questions | 8 |  |
| Timeline entries | 21 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is the afternoon of 27 October 1954 in and around Florence: the stadium, the city centre, Sesto Fiorentino, and the same afternoon's reports from Prato and Siena that the papers printed alongside. Two follow-up observations of falling filaments are included because the 1954 papers tie them to the same story: the Consuma pass (28 Oct) and the Arcetri observatory (29 Oct). The wider Italian wave of October-November 1954 is context, not membership.

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-1954-10-27-prato` | 14:57 (Carlino); "early afternoon" (Nazione) | Prato, Piazza San Marco and elsewhere | Two luminous spindle shapes join and head for Florence after an engine noise; hundreds report white discs and cigars | `doc-carlino-1954-10-28-sigari-e-dischi`, `doc-lanazione-1954-10-28-prato` |
| `rpt-1954-10-27-florence-centre` | 14:20-14:29, then from 14:30 | Via Tito Speri; roofs of Via Ricasoli | A student times three pairs (wing, drop, very fast); reporters see a still white round object, six fast white objects, falling flakes | `doc-lanazione-1954-10-28-filamenti-di-vetro` |
| `rpt-1954-10-27-sesto-fiorentino` | afternoon (not stated) | Sesto Fiorentino | A disc splits in three; shining "cobwebs" on trees and wires; a sample is fetched | same |
| `rpt-1954-10-27-siena` | after 14:00 (not stated) | Siena station | Eleven objects counted going south; fluff falls for two hours | same |
| `rpt-1954-10-27-florence-deamicis` | 15:00 | Viale De Amicis, near the stadium | Very white, flashing spindles and discs pass high, north to south | `doc-carlino-1954-10-28-sigari-e-dischi` |
| `rpt-1954-10-27-florence-stadium` | **conflicting**: ~15:00 / 16:00 / 15:27 | Comunale stadium, Campo di Marte | Crowd and players look up; play pauses (length disputed) | Carlino; Le Monde; La Nazione (caller); later accounts |
| `rpt-1954-10-28-consuma` | 28 Oct, morning | Consuma pass | Glassy filaments fall like snow | `doc-lanazione-1954-10-29-pioggia-di-vetro` |
| `rpt-1954-10-29-arcetri` | 29 Oct, ~14:00 | Arcetri observatory | An astronomer and five colleagues see only drifting flakes | `doc-lanazione-1954-10-30-arcetri` |

The eight reports are tied by `lnk-tuscany-1954-10-27-afternoon` (part of one wave, not one occurrence).

## 3. People

Named: officials in their role (chemist `person:giovanni-canneri` and assistant `person:danilo-cozzi`; astronomer `person:guglielmo-righini`), people publicly tied to the case by name in 1954 and later (`person:alfredo-jacopozzi`, journalist `person:giorgio-batini`), players and a fan who gave on-the-record interviews (`person:ardico-magnini`, `person:romolo-tuci`, `person:gigi-boni`), and the authors of analyses. Everyone else is a pseudonymous group or `anon:` record, including witnesses the 1954 papers named (the student's five companions, the Prato hotel owners and bricklayers, the Siena station staff, the Consuma hotel owner). A Prato item names a teenager; he is not recorded.

## 4. Documents and how they were read

The contemporary Italian pages survive online only as low-resolution reproductions on the Centro Ricerche Prato site (crprato.it), with transcriptions; La Nazione's 1954 issues are not digitised (the paper's archive is physical; the free regional digital library stops in 1912). What was read, and how:

- **Read on the image:** Canneri's signed analysis note (`doc-canneri-1954-10-27-analysis`); Il Resto del Carlino's Prato/Florence column (`doc-carlino-1954-10-28-sigari-e-dischi`); La Nazione of 29 and 30 Oct (headlines and parts of the body); Le Monde, Le Courrier de Saône-et-Loire and Nord Littoral clippings; the Sydney Morning Herald's British United Press story (`doc-smh-1954-10-30-thousands-see-saucers`, Newspapers.com).
- **Wire search:** no AP, UP or INS Florence story turned up on Newspapers.com in 12 page downloads (`oq-fl54-wire` lists the unread leads).
- **Headlines on the image, body from a transcription** (`verified_ocr`): La Nazione of 28 Oct (`doc-lanazione-1954-10-28-filamenti-di-vetro`, `doc-lanazione-1954-10-28-prato`).
- **Known through quotation only** (`secondary_only`): the 1980 catalogue `doc-tedeschi-1980-ufo-in-italia-vol2`; Canneri's 1955 letter `doc-canneri-1955-03-14-letter-vesco`.
- **Not yet read** (`located` / `sought`): l'Unità p.7 (`doc-unita-1954-10-28-p7`), La Stampa, Il Messaggero, Il Giornale del Mattino of 28 Oct; the Incom newsreel; the 2003 La Nazione retrospective.

Evidence copies (page images, transcriptions, station data) are kept on the archive host under `a local archive copy`; records hold pointers only.

## 5. Analyses

| Analysis | Author, year | Hypothesis | Responds to |
|---|---|---|---|
| `ana-canneri-1954-borosilicate` | Canneri, 1954 | Fibrous; mainly B, Si, Ca, Mg; "purely hypothetically" a borosilicate glass | |
| `ana-rome-scientists-1954-collective-illusion` | unnamed scientists (Le Monde), 1954 | Collective illusion | |
| `ana-experts-1954-spider-web` | unnamed experts (Courrier), 1954 | Wind-borne spider web | |
| `ana-lanazione-1954-aircraft-material` | La Nazione, 1954 | Material dropped by aircraft on exercise? | |
| `ana-righini-1954-fluff-not-discs` | Righini, 1954 | Only glassy fluff, no discs | |
| `ana-mcgaha-2014-ballooning-spiders` | McGaha, 2014 | Ballooning spider silk | agrees with the 1954 spider-web suggestion |
| `ana-pinotti-2014-unexplained` | Pinotti, 2014 | "An intelligent phenomenon, a technological phenomenon" | disagrees with McGaha |
| `ana-ball-2014-elements-not-spiders` | Ball, 2014 | Elements don't sound like spiders; data too thin to trust | partly agrees with McGaha |
| `ana-grassi-2014-chaff` | Grassi (CICAP), 2014 | Radar chaff from aircraft on exercise | disagrees with McGaha |
| `ana-sydney-academics-1954-comments` | Sydney academics (SMH), 1954 | Perhaps a meteor; trails strange if exhaust | |
| `ana-west-2021-spider-silk` | West, 2021 | Spider silk; chemistry thin and contaminable | agrees with McGaha; disagrees with Grassi and Pinotti |

Every analysis lists what complicates it. None is ranked.

## 6. Context

- **Sky** (`ctx-astro-1954-10-27-florence`, script `context/sky_florence1954.py`): broad daylight; the Sun in the SW, 25 degrees up at 14:20 and 16 degrees at 15:30 (sunset 17:13). The Moon was a 1%-lit crescent 10 degrees from the Sun (not visible). Venus was 27 degrees east of the Sun, about 19 degrees up in the south at 14:20. No source mentions Venus.
- **Weather** (`ctx-wx-1954-10-27-italy-stations`): no Florence record online. The nearest hourly stations (Genova, Rome Ciampino, Milan Linate, Ancona; 180-240 km away) disagree with each other (overcast at Genova, clear near Rome). No radiosonde ascent for 27-28 Oct 1954 at Milan or Rome. La Nazione's reporters describe a clear autumn sky; the Carlino says the Prato sky was cloudless.

## 7. Conflicts

| ID | About | Status |
|---|---|---|
| `cf-fl54-stadium-time` | ~15:00 (Carlino) vs 16:00 (Le Monde) vs 15:27 (1980) vs "just after half-time"; British United Press even gives 28 Oct | open |
| `cf-fl54-crowd` | 10,000 vs ~15,000 vs "hundreds" | open |
| `cf-fl54-stoppage` | "a few moments" vs half an hour (two papers) vs over 5 minutes vs not mentioned | open |
| `cf-fl54-stadium-objects` | white spindles/discs; two discs; several cigars and discs; feathers; spinning-ring objects; an egg | open |
| `cf-fl54-composition` | four elements (1954) vs six with aluminium and iron (1955) | open |
| `cf-fl54-match-type` | training match vs friendly | open |
| `cf-fl54-stadium-direction` | north to south vs to Fiesole and back | open |
| `cf-fl54-canneri-university` | Florence vs "Milan" (a French paper) | resolved by the signed note |

## 8. Source register

### Verified (read)

| Document | Read how |
|---|---|
| `doc-canneri-1954-10-27-analysis` | reproduced image, every line legible |
| `doc-carlino-1954-10-28-sigari-e-dischi` | clipping image |
| `doc-lanazione-1954-10-29-pioggia-di-vetro` | page image, headlines + one blurred column |
| `doc-lanazione-1954-10-30-arcetri` | page image, headlines + three columns |
| `doc-lemonde-1954-10-29-disques-volants` | clipping image |
| `doc-courrier-saone-loire-1954-10-30-escadrille` | clipping image |
| `doc-nordlittoral-1954-10-29-engins-celestes` | clipping image |
| `doc-smh-1954-10-30-thousands-see-saucers` | Newspapers.com page image (read in a delegated pass, rechecked) |
| `doc-bbc-2014-10-24-day-ufos-stopped-play` | web page |
| `doc-queryonline-2014-11-10-grassi-bambagia` | web page and comments |
| `doc-metabunk-2021-florence-thread` | web page |
| `doc-crprato-anno-1954`, `doc-crprato-ufo-27-ottobre-1954-analisi`, `doc-itwiki-avvistamento-ufo-firenze` | web pages |

### Transcription only (verified_ocr)

`doc-lanazione-1954-10-28-filamenti-di-vetro`, `doc-lanazione-1954-10-28-prato`.

### Quoted elsewhere (secondary_only)

`doc-tedeschi-1980-ufo-in-italia-vol2`, `doc-canneri-1955-03-14-letter-vesco`, `doc-sci-2019-canneri-profile`, `doc-goal-2022-02-25-trombetta`.

### Located or sought, not read

`doc-unita-1954-10-28-p7`, `doc-lastampa-1954-10-28-florence`, `doc-messaggero-1954-10-28-florence`, `doc-giornalemattino-1954-10-28-florence`, `doc-incom-1954-11-04-settimana-01166`, `doc-lanazione-2003-10-24-masieri`, `doc-ximeniano-1954-10-27-observations`, `doc-uss-lake-champlain-1954-10-deck-log`.

## 9. Timeline (CET)

The full timeline, with sources and their strength, is in the event record. In brief: 14:00-14:30 Prato; 14:20-14:29 the student's pairs; from 14:30 the reporters' roof; Sesto and Siena in the same hour; 14:57 Prato terrace; 15:00 viale De Amicis; the stadium at ~15:00 (Carlino), 16:00 (Le Monde) or 15:27 (1980); the same day, Canneri's note; 28 Oct morning, Consuma; 29 Oct 14:00, Arcetri.

## 10. Claims ledger and drift

See `claims_ledger` and `narrative_drift` in the event record, and the narrative's comparison table. The largest drifts: the stoppage grows from "a few moments" to half an hour and a referee's report; the stadium hour moves from about 15:00-16:00 to 15:27 and then to the city-centre 14:20; the objects become slow, hovering, spinning and reversing; "silver glitter" falling on the pitch appears in 2014; and the 1955 six-element list replaces the 1954 four-element one in some recent articles.

## 11. What this example adds to the design

- Vocabulary: shapes `wing_shaped` and `teardrop`, motion `splitting_reported`.
- Report-level `status: conflicting` for a crowd size (witness count) shared with the crowd's group record.
- A document whose headline was read on the image but whose body comes from a third-party transcription (`verified_ocr` with a note saying exactly that).
- Context records that mainly document absence (no local weather, no radiosonde).
