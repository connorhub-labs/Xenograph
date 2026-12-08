# Worked example: Vandenberg Air Force Base "red square", 14 October 2003

> **Narrative:** the full account in event order, with how the stories shifted, is in [vandenberg-2003-narrative.md](vandenberg-2003-narrative.md).

At 08:45 on 14 October 2003 the 30th Security Forces Squadron's blotter at Vandenberg Air Force Base logged a relayed call: three Boeing employees at Launch Facility 21 had seen "a red square object hovering in the air". A patrol went out and found nothing, and range radar showed nothing. Nothing more was said in public for almost twenty years. On 26 July 2023 Ryan Graves described the case to a House subcommittee from a source who had approached his organization. That source, the former security forces sergeant Jeffrey Nuccetelli, came on shift after the morning response. He has spoken publicly since November 2023, released two blotter pages through the Weaponized podcast in April 2025 and testified under oath in September 2025. His accounts add a second report that night at Space Launch Complex 4 and a third later that month on the flight line. This event exercises:

- a **single contemporary record** (an internal blotter page released 21 years later by a podcast) against a body of later recollection, all of it traced to **one person who says he did not see the object**;
- an account that **reached Congress at second hand** and was then described in the press as first-hand;
- a **detail that moved between incidents**: the "about 45 seconds" first given for the morning object is later given for the night object;
- **sought records** (witness statements, a night blotter page, an AARO case file) that the main source says were destroyed or lost.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/2003/vandenberg-2003.yaml`, `evt-vandenberg-2003`). Where the two disagree, the records win. Times are Pacific Daylight Time (UTC-7). The event was a stub referenced by the 2023 and 2025 hearings (`evt-house-oversight-uap-hearing-2023`, `evt-hearing-2025-09-09`); it keeps its ID and those references. Nuccetelli's own 2005 sighting and the 2005 patrol report belong to `evt-vandenberg-2005` (compiled separately).

<!-- xenograph:counts evt-vandenberg-2003 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 3 | 0 Project Blue Book, 3 from other documents |
| Documents | 31 | 20 verified, 5 sought, 2 known_unlocated, 2 verified_ocr, 1 located, 1 secondary_only |
| People | 18 | 13 named (public role or publicly tied to the case), 4 groups, 1 pseudonymous individuals |
| Analyses | 4 | 3 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 11 | 10 open, 1 resolved_by_primary |
| Open questions | 8 |  |
| Timeline entries | 21 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The red-square report of the morning of 14 October 2003 and the two later reports that Nuccetelli groups with it: the night object at SLC-4 (14-15 October) and the light on the flight line later in October. The 2023 and 2025 hearings, the podcasts, the press and the online discussion are included as the record of how the case became public. Explanations appear only as attributed analyses.

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-2003-10-14-vandenberg-lf21-red-square` | 08:45, 14 Oct 2003 (blotter; "2004" in some podcast notes, `cf-vafb03-year`); duration **conflicting**: 45 s / several minutes / 10+ min | LF 21, north Vandenberg (witnesses also at LF 10) | Three Boeing employees report a red square object hovering above LF 21; patrol finds nothing; no radar sightings. Later: glowing, silent, about 100 yards or a football field across; arrives from the ocean and darts off (Graves) or drifts slowly east over the hills (Nuccetelli) | `doc-30sfs-2003-10-14-security-forces-blotter` (pp. 2-3), `doc-house-2023-07-26-uap-hearing` (p. 24) |
| `rpt-2003-10-14-vandenberg-slc4-night-object` | post sunset 14 Oct, or around midnight, or 12-1 a.m. 15 Oct (**conflicting**) | SLC-4 entry control point, south base (or over the coastline) | Posted guards radio a light over the ocean moving erratically toward them; its light goes out and a very large dark, silent object hovers about 45 s, then shoots away up the coast. Outline triangular, rectangular, square or an orb depending on the telling | `doc-gpo-2025-chrg-119hhrg61718` (p. 7), `doc-weaponized-2025-04-01-episode-71` |
| `rpt-2003-10-vandenberg-flightline-light` | about a week later, or between 14 and 31 Oct (**conflicting**) | Vandenberg flight line (closed) | A two-person patrol reports a whitish-blue light over the ocean coming down like a plane; emergency response; it drops behind trees, hovers or lands, and vanishes | `doc-gpo-2025-chrg-119hhrg61718` (pp. 7, 37), `doc-weaponized-2025-04-01-episode-71` |

## 3. People

- `person:jeffrey-nuccetelli`: security forces sergeant at Vandenberg 1999-2006 (30 SFS); came on shift after the morning response, responded to the night report, kept copies of the paperwork; the source of the case. Says he did not see any of the 2003 objects.
- `person:ryan-graves`: executive director of Americans for Safe Aerospace; relayed the case at the 2023 hearing and interviewed Nuccetelli on Merged.
- `person:chaz-king`: former security forces member who says he was on duty at the post that night; speaks on camera in National Geographic's episode and The Age of Disclosure (read only through a transcript and a newspaper summary).
- Members of Congress who raised the case: `person:anna-paulina-luna` (2023, 2025), `person:alexandria-ocasio-cortez` (2023), `person:andy-biggs`, `person:lauren-boebert`, `person:scott-perry`, `person:eric-burlison` (2025).
- Journalists and commentators: `person:jeremy-corbell` and `person:george-knapp` (Weaponized), `person:mick-west` (Metabunk), `person:seth-shostak` (quoted in the LA Times).
- Pseudonymous: `group:vandenberg-2003-10-14-boeing-contractors` (3), `witness:vandenberg-2003-10-14-range-control-sergeant` (576th Flight Test Squadron), `group:vandenberg-2003-10-14-30sfs-responders`, `group:vandenberg-2003-10-15-slc4-post` (5, about 6, or "more than a dozen"), `group:vandenberg-2003-10-flightline-patrol` (2). Every name on the released blotter is redacted. First names of private airmen heard in podcast captions are not recorded.

## 4. Documents and how they were read

- **The blotter** (`doc-30sfs-2003-10-14-security-forces-blotter`) was read on the page images of the PDF released by Weaponized on 1 April 2025. Only pages 2 and 3 of the 14-15 October blotter were released; they stop at 14:10 on 14 October. The copy is redacted. It comes from Nuccetelli's personal file, and no Air Force, AARO or FBI statement confirming or disputing it was found.
- **Hearing transcripts** (`doc-house-2023-07-26-uap-hearing`, `doc-gpo-2025-chrg-119hhrg61718`) and Nuccetelli's **written statement** (`doc-nuccetelli-2025-09-09-statement`) were read in full text; page numbers are the printed pages.
- **Podcasts**: Merged EP0119 (`doc-merged-2023-11-07-ep119-nuccetelli`) and Weaponized #71 (`doc-weaponized-2025-04-01-episode-71`) were read in full from YouTube's automatic captions (`verified_ocr`); the videos were not watched. Timestamps in the records are caption times.
- **Television and film**: National Geographic's "The UFO Whistleblower" (`doc-natgeo-2025-ufo-whistleblower`) is known only from a third-party transcript (`doc-anomalyarchives-nuccetelli-file`), so it is `secondary_only`. The Age of Disclosure (`doc-ageofdisclosure-2025-film`) was not watched (`located`); its content comes from the Santa Barbara Independent (`doc-sbindy-2025-12-28-age-of-disclosure`).
- **Press** read in full (web text): Noozhawk, KEYT, KSBY (26-27 Jul 2023), the San Luis Obispo Tribune (already in the archive, read on the page images), Santa Barbara Independent (1 Aug 2023, 28 Dec 2025), Los Angeles Times (via Yahoo and Stars and Stripes), The Independent (via AOL), OutKick and NationalWorld (Nov 2023), DefenseScoop (Sep 2025).
- **Sought or not located**: the contractors' AF Form 1168 statements (`doc-30sfs-2003-10-af1168-statements`), the night and late-October blotter entries (`doc-30sfs-2003-10-blotter-night-and-later-entries`), AARO's case records (`doc-aaro-vandenberg-2003-case-records`), range and radar records (`doc-vafb-2003-10-14-range-radar-records`), local papers of October 2003 (`doc-local-press-2003-10-vandenberg`), Nuccetelli's FOIA reply (`doc-usaf-foia-reply-nuccetelli-police-records`) and the Daily Mail story OutKick credits (`doc-dailymail-2023-11-vandenberg-nuccetelli`).
- No Newspapers.com pages were downloaded for this event, and no contemporary article has been found.

**Source mix** (official / press / UFO-research and proponent / skeptic / academic). Official: one internal blotter (a private copy released by a podcast) and the 2023 and 2025 hearing record; Air Force and AARO case records are missing. Press: 2023-2025 coverage; no article of 2003 found. UFO-research and proponent: Nuccetelli's own accounts, Graves and the podcasts; no investigator's or UFO group's report from the time is among the sources. Skeptic: thin, a Metabunk thread. Academic: none beyond astronomers quoted in the Los Angeles Times.

## 5. Analyses

| Analysis | Author, year | Reading | Responds to |
|---|---|---|---|
| `ana-metabunk-2023-vandenberg-too-little-information` | Metabunk participants, 2023 | A 20-year-old, apparently single-witness account with no data; size cannot be judged; too little to analyse | |
| `ana-metabunk-2023-vandenberg-flares-or-reflection` | Metabunk participants, 2023 | Perhaps a reflection in a window, reddish flares through mist, or a square-looking cloud; untested | |
| `ana-latimes-2023-astronomers-alien-origin-unlikely` | LA Times, quoting Shostak and Margot, 2023 | An alien origin for something like the red square is very unlikely; a strange appearance is not evidence | |
| `ana-nuccetelli-2023-2025-not-a-us-test` | Nuccetelli, 2023-2025 | Not a U.S. test (too dangerous over an active base, nothing on radar); origin unknown. He also says he does not know that it was not a test | |

None of these responds to another. The two Metabunk analyses were written before the source was named and before the blotter was released.

## 6. Context

No context facts are computed yet. The blotter's entry before the sighting (08:15) records the road as "Dry and Clear". Sun position, cloud, launch and range activity for 14-15 October are open (`oq-vafb03-sky`, `oq-vafb03-range`).

## 7. Conflicts

| ID | About | Status |
|---|---|---|
| `cf-vafb03-year` | 14 Oct 2003 (blotter, testimony) vs "the 2003 timeframe" vs 2004 (podcast notes, archive title) | resolved by primary |
| `cf-vafb03-duration` | about 45 s (Graves 2023) vs several minutes vs 10+ minutes (Nuccetelli 2025) vs none in the blotter | open |
| `cf-vafb03-motion` | from the ocean, darting off over the mountains vs already there, drifting slowly east over the hills | open |
| `cf-vafb03-shape` | red square vs red cube vs flattened square, not a cube | open |
| `cf-vafb03-witness-count` | three Boeing employees (blotter) vs "a large group" (Graves) | open |
| `cf-vafb03-firsthand` | "one of the witnesses" / "a firsthand account" vs "it's all secondhand" | open |
| `cf-vafb03-night-shape` | triangular vs rectangular vs square vs matte-black rectangle or square vs an orb vs no outline | open |
| `cf-vafb03-night-time` | post sunset vs around midnight vs 12-1 a.m. | open |
| `cf-vafb03-night-place` | over the SLC-4 entry control point vs over the coastline, watched from a control building | open |
| `cf-vafb03-night-witnesses` | five vs about six vs more than a dozen | open |
| `cf-vafb03-flightline` | about a week later vs some time before 31 Oct; landed or hovered | open |

## 8. Source register

### Verified (read on the image or in clean text)

`doc-30sfs-2003-10-14-security-forces-blotter`, `doc-house-2023-07-26-uap-hearing`, `doc-gpo-2025-chrg-119hhrg61718`, `doc-nuccetelli-2025-09-09-statement`, `doc-graves-2023-07-26-written-testimony` (no Vandenberg content), `doc-noozhawk-2023-07-26-odd-flying-object`, `doc-keyt-2023-07-27-ufo-hearings-vandenberg`, `doc-ksby-2023-07-27-large-red-object`, `doc-slotribune-2023-07-30-red-ufo`, `doc-metabunk-2023-07-27-vandenberg-red-square-thread`, `doc-sbindy-2023-08-01-big-red-ufo`, `doc-latimes-2023-08-04-ufos-day-in-congress`, `doc-independent-2023-11-10-breaks-silence`, `doc-outkick-2023-11-10-football-field-ufo`, `doc-nationalworld-2023-11-14-red-square`, `doc-thatufopodcast-2023-12-06-nuccetelli` (notes and opening only), `doc-defensescoop-2025-09-09-whistleblowers`, `doc-sbindy-2025-12-28-age-of-disclosure`, `doc-anomalyarchives-vandenberg-ufo-2004`, `doc-anomalyarchives-nuccetelli-file`.

### Automatic captions (verified_ocr)

`doc-merged-2023-11-07-ep119-nuccetelli`, `doc-weaponized-2025-04-01-episode-71`.

### Quoted elsewhere (secondary_only)

`doc-natgeo-2025-ufo-whistleblower`.

### Located or sought, not read

`doc-ageofdisclosure-2025-film` (located), `doc-dailymail-2023-11-vandenberg-nuccetelli` and `doc-usaf-foia-reply-nuccetelli-police-records` (known_unlocated), `doc-30sfs-2003-10-af1168-statements`, `doc-30sfs-2003-10-blotter-night-and-later-entries`, `doc-aaro-vandenberg-2003-case-records`, `doc-vafb-2003-10-14-range-radar-records`, `doc-local-press-2003-10-vandenberg` (sought).

## 9. Timeline (PDT)

| When | What | Sources |
|---|---|---|
| 1999 | Nuccetelli assigned to Vandenberg (to 2006) | Merged; Weaponized |
| 14 Oct 2003, 08:45 | Blotter entry 13: relayed report of a red square over LF 21; three Boeing witnesses; patrol dispatched | blotter |
| 14 Oct, morning | Nothing found; no radar sightings; statements taken; OSI and wing command post notified | blotter |
| 14 Oct, afternoon | Nuccetelli comes on shift, is told the story, copies the paperwork | Merged; Weaponized |
| 14-15 Oct, night | SLC-4 posts radio a light coming at them; a large dark object hovers about 45 s; Nuccetelli responds | testimony 2025; Merged; Weaponized; King (transcript) |
| late Oct 2003 | Flight-line light; emergency response; reporting airman debriefed | testimony 2025; Weaponized |
| 2011 or 2012 | Flood destroys most of Nuccetelli's copies; blotter and one statement survive | Merged |
| summer 2023 | Nuccetelli contacts Graves; ASA briefs congressional staff; AARO contacted | Merged; Weaponized |
| 26 Jul 2023 | Graves describes the case at the House hearing | 2023 transcript |
| 26 Jul-4 Aug 2023 | Local and national press; Metabunk thread | Noozhawk, KEYT, KSBY, Tribune, Indy, LA Times |
| 7 Nov 2023 | Merged EP0119: Nuccetelli named, says his account is second-hand | Merged |
| 10-14 Nov 2023 | The Independent, OutKick, NationalWorld | press |
| 6 Dec 2023 | That UFO Podcast (event placed in 2004) | Tapesearch |
| early 2025 | National Geographic episode with Chaz King | transcript only |
| Mar 2025 | The Age of Disclosure premieres at SXSW | Weaponized |
| 1 Apr 2025 | Weaponized #71; blotter pages released | Weaponized; blotter |
| 9 Sep 2025 | Nuccetelli testifies: five incidents 2003-2005; AARO found no records | 2025 transcript; written statement |
| 28 Dec 2025 | Santa Barbara Independent on the film | Indy |

The full timeline, with record IDs and source strengths, is in the event record.

## 10. Claims ledger and drift

The claims ledger and the drift table are in the event record (`claims_ledger`, `narrative_drift`). In short:

| Topic | Earliest | Later |
|---|---|---|
| Gap to first public account | Blotter, 14 Oct 2003 (internal) | Graves at the hearing, 26 Jul 2023: 19 years 9 months later; source named 7 Nov 2023; blotter released 1 Apr 2025 |
| Date | 14 Oct 03, 0845 (blotter) | "the 2003 timeframe" (Graves); 2004 (podcast notes) |
| Duration | none given | 45 s, then several minutes, then 10+ minutes; 45 s moves to the night object |
| Departure | gone when the patrol arrived | darted over the mountains; drifted slowly east over the hills |
| Shape | red square object | red cube (Ocasio-Cortez); flattened square, not a cube; "cubes" (Weaponized title) |
| Contractors | three | "a large group" |
| Source | "one of the witnesses" (Graves) | "firsthand account" (LA Times); "sent to respond" (OutKick); "all secondhand" (Nuccetelli) |
| Night object | objects approaching guards (Graves) | square / orb; matte-black rectangle or square; triangular (oral) vs rectangular (written); "more than a dozen" witnesses |
| Graves's wording | "aggressive behaviors" (transcript) | "impressive behaviors" (Noozhawk quotation) |

## 11. What this example adds to the design

- A **late-surfacing case** whose only contemporary record arrives through a podcast, from a private copy: the record keeps the copy's provenance (`availability.notes`) separate from what the page says.
- A **relayed account** where the relayer is not the source either: `witnesses.people` gives Nuccetelli the role `investigator` (morning) and `responding_officer` (night), not `witness`, and `cf-vafb03-firsthand` keeps the press's "firsthand" beside his own "secondhand".
- **Automatic captions** used as text: recorded as `verified_ocr` with caption timestamps, and private first names heard in them left out.
