# Worked example: missile division near Byelokoroviche and Usovo, Ukraine, 4 October 1982

> **Narrative:** the full account in event order, with how the stories shifted, is in [ukraine-icbm-base-1982-narrative.md](ukraine-icbm-base-1982-narrative.md).

On an evening in early October 1982, officers, soldiers and their families around a Soviet Strategic Rocket Forces division near Byelokoroviche (Novye Belokorovichi) and Usovo, in the Zhytomyr region of Ukraine, reported lights in the sky. At the division command post, according to the communications duty officer's statement as later quoted, every display of the command-system board lit at once at 21:37; tests afterwards found the equipment normal. Col. Boris Sokolov, who ran the Ministry of Defense collection of such reports and joined the commission sent from Moscow, told George Knapp and Bryan Gresh in 1993 that launch codes had been enabled. Gresh's article dates the event to October 1983. ABC's Prime Time Live (1994) said the base lost control of its weapons for 15 seconds. In 2000 Sokolov and Yulii Platov, writing in the Russian Academy of Sciences' journal, traced the lights to illumination bombs over a range in Belarus and called the board fault a coincidence. Knapp's statements to Congress (2023, 2025) describe four hours, codes entered, missiles that could not be shut down and a Ministry conclusion that it was a message. The case exercises:

- an **official file known only through quotation**: about ten depositions and a duty officer's statement, quoted in English by Antonio Huneeus and in Russian by Mikhail Gershtein, never published in full;
- an **investigator who changed his reading**: Sokolov's 1993 interviews and his 2000 paper, filed as two analyses, the second `revises` the first;
- a **date that moves by a year and a day** between versions, partly inside one translated paper;
- a **board event that grows in retelling**: all lamps lit as in a check mode, then "launch preparation", then codes entered and missiles that could not be shut down.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/1982/ukraine-icbm-base.yaml`, `evt-ukraine-icbm-base`). Where the two disagree, the records win. Times are as the sources give them (Plaksin says Moscow time; the others give no zone). The event was a stub created from the 2023 hearing record and dated from Knapp's 2025 testimony; it keeps its ID and those two references (`evt-house-oversight-uap-hearing-2023`, `evt-hearing-2025-09-09`).

<!-- xenograph:counts evt-ukraine-icbm-base -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 2 | 0 Project Blue Book, 2 from other documents |
| Documents | 26 | 13 verified, 6 verified_ocr, 4 secondary_only, 2 known_unlocated, 1 located |
| People | 11 | 9 named (public role or publicly tied to the case), 2 groups, 0 pseudonymous individuals |
| Analyses | 10 | 10 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 12 | 12 open |
| Open questions | 7 |  |
| Timeline entries | 23 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is one evening (4 October 1982 in the depositions) and the commission that began work on 6 October. Everything after that is how the story was told: Sokolov to Knapp and Gresh (1993), ABC (1994), KLAS (1996), Sokolov and Platov (2000), Oberg (2000), Gershtein, REN-TV (2000), a witness's forum post (2009), Huneeus and the newspaper Zhizn (2010), Akulov (2013), Knapp before Congress (2023, 2025) and the press after Knapp's January 2026 release. The sources are thinner than the event's fame suggests: no primary document was read. The depositions and the duty officer's statement are known only through quotation, so every value from them is `secondary_only` or rests on a `verified` web article that quotes them.

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-1982-10-04-usovo-lights` | evening, 4 Oct 1982 (**conflicting**: 5 Oct 1982; 4 or 5 Oct 1983); 19:10-21:00 in the depositions, 18:30 per Plaksin, 18:00-22:00 or 4-8 p.m. elsewhere | roads and villages around Usovo and Byelokoroviche; the division signal centre at Novye Belokorovichi; "near Khmelnitskiy" in Platov-Sokolov | Golden twinkling lights in an ellipse that re-forms into a line; small balls separating; flashing and going out; for some a single large silent disc or oval hanging over a missile unit; dirigible-like flashing objects high in the north (Platov-Sokolov) | `doc-huneeus-2010-01-26-openminds-soviet-nukes` (depositions as quoted), `doc-abc-1994-10-06-primetime-kgb-ufo-files`, `doc-voiska-2009-09-16-matveyev-forum` |
| `rpt-1982-10-04-usovo-command-post-board` | 21:37 (statement); 21:30 (Plaksin); "during" the sighting; months later (a veteran) | division command post (unit 52035) | Every display of the command-system board lit at once as in a check mode; tests then normal. Later: launch-preparation lamps on both panels for 15 seconds; a fault header for tens of seconds; a "Launch" board; codes entered | `doc-huneeus-2010-01-26-openminds-soviet-nukes`, `doc-platov-sokolov-2000-vestnik-ran-history`, `doc-gershtein-po-tu-storonu-nlo` |

No new vocabulary. The board event is a report of category `other`: it is not a sky observation, and keeping it apart lets the sources' disagreement about whether it coincided with the lights stand on its own (`cf-ukr82-board-timing`).

## 3. People

Named in their roles: **Col. Boris Sokolov** (`person:boris-sokolov`), coordinator of the Ministry of Defense collection and a commission member; **Lt. Col. Vladimir Platunov** (`person:vladimir-platunov`, "Plantonev" in the ABC transcript), a missile engineer interviewed by ABC; **Col. Igor Chernovtsev** (`person:igor-chernovtsev`, "Chernovshev" in the transcript), a commission member on ABC; **Col. Aleksandr Plaksin** (`person:aleksandr-plaksin`), interviewed on REN-TV in 2000; **Maj. M. Kataman** (`person:m-kataman`), the communications officer whose statement describes the board (spellings in `cf-ukr82-kataman-name`).

Publicly tied by their own words in the press: **Vladimir Matveyev** (`person:vladimir-matveyev`), then a conscript radio operator, who wrote a signed forum post (2009) and was quoted by Zhizn (2010); **Yuri Zolotukhin** (`person:yuri-zolotukhin`), quoted by Zhizn.

Kept as groups: the nine other deponents (`group:usovo-1982-deponents`), whom Huneeus names but who are not otherwise publicly tied to the case, and the villagers ABC interviewed (`group:byelokoroviche-1982-residents`). A fellow conscript named in Matveyev's post is not recorded. Existing records reused: `person:george-knapp`, `person:james-oberg`.

## 4. Documents and how they were read

- **Read on the image:** Knapp's July 2023 statement (`doc-knapp-2023-07-26-statement`, p. 2; no date or place beyond Ukraine).
- **Read as text from the publisher:** the 2025 hearing transcript (`doc-gpo-2025-chrg-119hhrg61718`, govinfo HTML) and Knapp's 2025 written testimony (`doc-knapp-2025-09-09-statement`, PDF text layer); KLAS's own 1996 transcript (`doc-klas-1996-04-knapp-russia-ufo-reports`); Huneeus (`doc-huneeus-2010-01-26-openminds-soviet-nukes`), Hastings (`doc-hastings-2010-06-21-life-article-nukes`), Akulov in Russian (`doc-akulov-2013-anomaliya-nlo-nad-shakhtami`), Lear (`doc-lear-2023-10-01-podcastufo-knapp-sokolov`), Sticco (`doc-sticco-2026-02-09-asirp-knapp-files-old-news`) and the press items (Jerusalem Post, Fox News, LADbible, two IBTimes UK pieces).
- **Read through a third-party transcription or translation** (`verified_ocr`): Gresh's 1993 article (extracts in UFOBBS file 2777, `doc-gresh-1993-10-mufon-soviet-ufo-secrets`); the ABC broadcast (a partial fan transcript of a rebroadcast, `doc-abc-1994-10-06-primetime-kgb-ufo-files`); Platov and Sokolov's paper (Oberg's English translation, and the Ukraine passage in Russian as Gershtein quotes it, `doc-platov-sokolov-2000-vestnik-ran-history`); Oberg's column (web copy, `doc-oberg-2000-08-08-space-russian-ufo-research`); Zhizn (Hastings's translation and Akulov's Russian excerpts, `doc-zhizn-2010-06-16-nlo-vzlomali-kody`).
- **Known through quotation** (`secondary_only`): Gershtein's book (`doc-gershtein-po-tu-storonu-nlo`), REN-TV's programme (`doc-rentv-2000-10-15-voennaya-taina`), Matveyev's forum post (`doc-voiska-2009-09-16-matveyev-forum`) and Prokopenko's piece (`doc-prokopenko-2011-11-30-prisheltsy`), all through Akulov.
- **Not obtained:** the depositions themselves (`doc-mod-1982-10-usovo-depositions`, known_unlocated; Knapp says the House Task Force has copies); Knapp's 1994 MUFON paper (`doc-knapp-1994-mufon-what-russians-know`, known_unlocated); the 2026 Mystery Wire article on the files (`doc-klas-2026-russian-ufo-files-near-miss`, located, refused automated fetches).

Evidence copies are in the job's the archive copy (`a local archive copy`); records hold pointers only. The page text of the Russian sources was read in Russian.

## 5. Analyses

| Analysis | Author, year | Reading | Responds to |
|---|---|---|---|
| `ana-kataman-1982-power-impulse` | the duty communications officer, Oct 1982 (quoted) | All displays lit; tests normal; perhaps a powerful impulse on the power system | |
| `ana-sokolov-1993-1994-ufo-launch-panel` | Sokolov, 1993-94 (interviews) | A UFO near the base while the panel lit and launch codes were enabled; experts sent at once | |
| `ana-platov-sokolov-2000-illumination-bombs` | Platov and Sokolov, 2000 | Illumination bombs over a Belarusian range about 400 km north, seen by super-refraction; the fault coincided | revises Sokolov 1993-94; disagrees with the duty officer |
| `ana-oberg-2000-flares-and-indicator` | Oberg, 2000 | Flares and an indicator light | agrees with Platov-Sokolov; disagrees with Sokolov 1993-94 |
| `ana-gershtein-2000s-against-illumination-bombs` | Gershtein, after 2000 | Geometry (60 km needed at 400 km) and the drawings rule out the bombs | disagrees with Platov-Sokolov; agrees with Sokolov 1993-94 |
| `ana-huneeus-2010-usovo-depositions` | Huneeus, 2010 | Multi-witness sighting; flares cannot explain the board; the file has no conclusion | disagrees with Platov-Sokolov; agrees with the duty officer |
| `ana-hastings-2010-missiles-activated` | Hastings, 2010 | A disc activated missiles for 15 seconds, as at Minot | agrees with Sokolov 1993-94 |
| `ana-akulov-2013-coincident-fault` | Akulov, 2013 | The board was a command-system alarm panel with a check mode; a fault that coincided; bombs at about 290 km possible | partly agrees with Platov-Sokolov; disagrees with Gershtein and the duty officer |
| `ana-knapp-2023-2025-ufos-took-control` | Knapp, 2023-25 | UFOs took control of the launch system; the Ministry concluded it was a message | agrees with Sokolov 1993-94; disagrees with Platov-Sokolov |
| `ana-sticco-2026-knapp-russian-files` | Sticco, 2026 | The files are old news; Sokolov reversed himself | disagrees with Knapp; agrees with Platov-Sokolov |

Every analysis lists what complicates it. None is ranked.

## 6. Context

No context records. Context that would help, all open: the layout and bearing of the launch positions around Novye Belokorovichi, Lipniki and Usovo (Akulov's maps are a lead); the distance and bearing to the Ruzhany range and any other Belarusian range (`cf-ukr82-range-distance`); the horizon geometry for flares at 10 km seen from 290-400 km; sunset and twilight on 4 October 1982 (Matveyev says it was not yet fully dark before supper).

## 7. Conflicts

| ID | About | Status |
|---|---|---|
| `cf-ukr82-date` | 4 Oct 1982 (depositions, ABC) vs 5 Oct 1982 (Platov-Sokolov, Oberg) vs 5 Oct 1983 (the translation's first line) vs 4 Oct 1983 (Gresh; Prokopenko) | open |
| `cf-ukr82-duration` | four hours (Gresh, Platov-Sokolov, Knapp) vs "for hours" vs almost an hour vs 19:10-21:00 with 5-7 minute episodes | open |
| `cf-ukr82-place` | an ICBM base in Ukraine vs Byelokoroviche vs Usovo vs near Khmelnitskiy vs Novye Belokorovichi | open |
| `cf-ukr82-object` | light groups vs a smooth disc vs a 900-foot object vs dirigible-like flashes in the north vs an oval as big as a block vs objects that split and fused | open |
| `cf-ukr82-direction` | over the base vs due north vs from the western border vs north-west | open |
| `cf-ukr82-witness-count` | ten depositions vs about 50 vs about 1000 vs everyone ABC met | open |
| `cf-ukr82-board` | all lamps as in a check mode vs launch-preparation lamps vs a fault header vs a "Launch" board vs codes entered vs a "5" months later | open |
| `cf-ukr82-board-duration` | 15 s vs tens of seconds vs a moment vs until the UFO left | open |
| `cf-ukr82-board-timing` | 21:37 vs 21:30 vs "during" vs end of four hours vs three months later | open |
| `cf-ukr82-panel-speaker` | Chernovshev (ABC transcript) vs Sokolov (Huneeus, Gershtein) | open |
| `cf-ukr82-kataman-name` | Kataman vs Katzman vs Kacman | open |
| `cf-ukr82-range-distance` | 400 km north vs over 200 miles vs about 290 km north-west | open |

## 8. Source register

### Verified (read on the image or in clean text)

`doc-knapp-2023-07-26-statement`, `doc-knapp-2025-09-09-statement`, `doc-gpo-2025-chrg-119hhrg61718`, `doc-klas-1996-04-knapp-russia-ufo-reports`, `doc-huneeus-2010-01-26-openminds-soviet-nukes`, `doc-hastings-2010-06-21-life-article-nukes`, `doc-akulov-2013-anomaliya-nlo-nad-shakhtami`, `doc-lear-2023-10-01-podcastufo-knapp-sokolov`, `doc-jpost-2023-08-01-ufos-russian-icbms`, `doc-ladbible-2025-04-25-ww3-ufos-warheads`, `doc-foxnews-2025-09-09-knapp-1982-icbm`, `doc-ibtimes-2026-01-16-russia-chilling-ufo-files`, `doc-ibtimes-2026-03-07-ufos-ww3-1982-swarm`, `doc-sticco-2026-02-09-asirp-knapp-files-old-news`.

### Transcription or translation only (verified_ocr)

`doc-gresh-1993-10-mufon-soviet-ufo-secrets`, `doc-abc-1994-10-06-primetime-kgb-ufo-files`, `doc-platov-sokolov-2000-vestnik-ran-history`, `doc-oberg-2000-08-08-space-russian-ufo-research`, `doc-zhizn-2010-06-16-nlo-vzlomali-kody`.

### Quoted elsewhere (secondary_only)

`doc-gershtein-po-tu-storonu-nlo`, `doc-rentv-2000-10-15-voennaya-taina`, `doc-voiska-2009-09-16-matveyev-forum`, `doc-prokopenko-2011-11-30-prisheltsy`.

### Located or known, not read

`doc-mod-1982-10-usovo-depositions`, `doc-knapp-1994-mufon-what-russians-know` (known_unlocated); `doc-klas-2026-russian-ufo-files-near-miss` (located).

## 9. Timeline

The full timeline, with sources and their strength, is in the event record. In brief: 4 Oct 1982 from about 18:30-19:10 lights over the roads and villages, to about 21:00; 21:37 the board lights; 5 Oct (per Gershtein) the report reaches Sokolov; 6 Oct the commission starts; days later witnesses questioned and an order read out; March 1993 Knapp and Gresh meet Sokolov; October 1993 Gresh's article (dated 1983); 1994 Knapp's MUFON paper and ABC's broadcast; April 1996 KLAS; 2000 Platov-Sokolov, Oberg, REN-TV, then Gershtein; 2009 Matveyev's post; 2010 Huneeus, Zhizn, Hastings; 2011 Prokopenko; 2013 Akulov; 2023 and 2025 Knapp before Congress; January-March 2026 the release and its press.

## 10. Claims ledger and drift

See `claims_ledger` and `narrative_drift` in the event record and the narrative's comparison table. The largest drifts: the year (1983 in the earliest print, 1982 in the depositions); what lit up (all lamps as in a check mode in the duty officer's statement; launch codes enabled in 1993; missiles "fired up" that "could not shut it down" in 2025); how long (15 seconds in 1994, until the UFOs left in 1996 and 2025); and the official conclusion (none in the file as Huneeus describes it; illumination bombs and a coincidence in Sokolov's own paper; "a message" from the UFO in Knapp's 2025 testimony). Later press adds missiles aimed at New York (2026) and "CIA files" (2025).

## 11. What this example adds to the design

- A device event on the ground (the command-post board) recorded as a separate report of category `other`, so its timing relative to the sighting can be disputed on its own.
- One person's two readings years apart, the later one filed with `response_stance: revises`.
- A date conflict that runs partly inside a single translated paper, with the Russian quotation and the English translation kept as separate candidates.
- An official dossier recorded as `known_unlocated` with three holders named, none of whom has published it.
