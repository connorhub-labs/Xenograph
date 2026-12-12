# Worked example: Navy vessels and drone reports off Southern California, July 2019

> **Narrative:** the full account in event order, with how the stories shifted, is in [socal-navy-swarms-2019-narrative.md](socal-navy-swarms-2019-narrative.md).

Between 14 and 30 July 2019, at least nine U.S. Navy vessels training in the Southern California operating area (SOCAL OPAREA), off San Clemente, San Nicolas and Santa Catalina Islands, logged unidentified "UAVs", "UAS" or "drones" at night. The logs describe lights: red, white and green, often flashing. Some were seen near or over the destroyers, up to eleven at once around the cruiser Bunker Hill, and some kept pace with the vessel's course and speed. Deck logs and briefing slides released under the Freedom of Information Act record SNOOPIE photo teams, AIS transponders switched off, an investigation that reached the Chief of Naval Operations, counter-drone drills and a DRAKE jammer team. In 2021 the filmmaker Jeremy Corbell released two items: a night-vision clip of green triangles captioned "USS Russell", and thermal and radar footage from USS Omaha of a round object that disappears at the sea surface. The Pentagon confirmed that Navy personnel took them. Interpretations range from foreign or local drones to optical effects and transmedium objects. The event exercises:

- **Zulu versus local time**: the slides are dated in Zulu, the logs in zone T (UTC-7). Several retellings moved the first nights from 14-15 to 15-16 July (`cf-socal19-night-dates`) and turned 22:11 into 9:11 PM (`cf-socal19-phm-overhead-time`);
- **primary records read as images reprinted by a news site**: deck-log excerpts, full log sheets and ten Navy briefing slides, as The War Zone printed them;
- **an authentication that is not an identification**: DoD confirmed *who* recorded the 2021 leaks, not *what* they show;
- **one clip, three framings**: Corbell's "pyramids", Bray's 2022 testimony that the triangles are drones seen through goggles, and Mick West's bokeh. The clip shown in Congress is filed separately, and whether it is the same footage is open.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/2019/southern-california-navy-swarms-2019-07.yaml`, `evt-southern-california-navy-swarms-2019-07`). Where the two disagree, the records win. Times are Pacific daylight time (UTC-7) unless marked Z. The event was a stub referenced by the 2024 and 2026 proceedings (`evt-hearing-2024-11-13`, `evt-disclosure-forum-2026-06-25`) and a Disclosure Foundation video; it keeps its ID and those references.

<!-- xenograph:counts evt-southern-california-navy-swarms-2019-07 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 20 | 0 Project Blue Book, 20 from other documents |
| Documents | 57 | 47 verified, 4 known_unlocated, 2 secondary_only, 2 sought, 1 verified_ocr, 1 located |
| People | 27 | 15 named (public role or publicly tied to the case), 10 groups, 2 pseudonymous individuals |
| Analyses | 16 | 13 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 12 | 10 open, 2 resolved_by_primary |
| Open questions | 8 |  |
| Timeline entries | 37 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is the night sightings logged by Navy vessels in the SOCAL OPAREA on 14, 15 and 16 July 2019 (local). The War Zone and the Navy's own slides add 20, 23, 24-25 and 30 July. Also in scope: the Navy's investigation (17-25 July), the FOIA releases of 2020-2022, the 2021 leaks of the Russell and Omaha material and the DoD statements on them, the CNO's April 2021 remarks, and the interpretations offered from 2021 to 2025. Two earlier 2019 incidents that The War Zone describes from the same release (Harpers Ferry on 30 March and Zumwalt on 24 April) are mentioned but not compiled. Scott Bray's 2022 night-vision triangles are the separate record `evt-navy-night-vision-triangles-2019`; this event links to it through the Russell report and an open question.

## 2. Reports

| Report | When (PDT) | Where | What | Main source |
|---|---|---|---|---|
| `rpt-2019-07-14-ralph-johnson-uas` | 14 Jul 19:38-20:31 | inset 34 33 N 122 34 W | three UAS on radar; lights from up to 10 more; "safe and professional" | `doc-navy-2019-07-15-ralph-johnson-uas-slide` |
| `rpt-2019-07-14-bunker-hill-uas` | 14 Jul 21:15 - 15 Jul 03:40 | 15 nm W of San Nicolas Island | 11 UAS, some hovering; quadcopter-style; SPY tracks 1400-21,000 ft | `doc-navy-2019-07-15-bunker-hill-uas-slide` |
| `rpt-2019-07-14-kidd-uavs` | 14 Jul 21:56 | SW of San Clemente Island | SNOOPIE team for two UAVs; River City 1 | `doc-navy-2019-07-kidd-deck-log` |
| `rpt-2019-07-14-rafael-peralta-white-light` | 14 Jul 22:07-23:31 | 32 29.9 N 119 24.4 W | Kidd's and John Finn's reports; white light hovering over the flight deck; visibility < 1 nm | `doc-navy-2019-07-rafael-peralta-deck-log` |
| `rpt-2019-07-14-john-finn-red-light` | 14 Jul 22:31-23:33 | same formation | AIS secured; red flashing light port to starboard; possible UAVs at 1000 ft | `doc-navy-2019-07-14-john-finn-deck-log` |
| `rpt-2019-07-14-paul-hamilton-bass-strait` | 14 Jul 22:11 - 15 Jul 02:00 | 32 56 N 119 50 W | UAVs around the destroyer near MV Bass Strait, up to six at once | `doc-navy-2019-07-15-paul-hamilton-bass-strait-slide` |
| `rpt-2019-07-15-rafael-peralta-uavs` | 15 Jul 20:38-21:52 | between San Clemente Island and San Diego | UAV overhead; two, then four UAVs; Carnival Imagination sees 5-6 | `doc-navy-2019-07-rafael-peralta-deck-log` |
| `rpt-2019-07-15-kidd-uavs` | 15 Jul ~21:00-21:37 | same area | multiple UAVs around the destroyer; Mark 87 stations manned | `doc-navy-2019-07-kidd-deck-log` |
| `rpt-2019-07-15-russell-drones` | 15 Jul 21:15-23:51 | 32 43 N, 119 or 117 35 W | nine sightings at 700-1000 ft, moving across and fore-and-aft | `doc-navy-2019-07-russell-deck-log` |
| `rpt-2019-07-15-omaha-sphere` | 15 Jul ~23:00 (**conflicting**: PST, EST, on-screen clock) | "warning area off of San Diego" | round object on the thermal screen descends and disappears at the surface; up to 14 radar contacts | `doc-corbell-2021-04-08-navy-filmed-pyramid-ufos` |
| `rpt-2019-07-16-paul-hamilton-uas-swarm` | 16 Jul 19:56-22:39 | ~80 nm SW of San Clemente Island | "UAS swarm at 5NM"; one splashes; one overhead at 2000 ft; all off at 60 kt | `doc-navy-2019-07-17-paul-hamilton-uas-slide` |
| `rpt-2019-07-16-russell-three-uas` | 16 Jul 21:11-22:15 | 62 nm SW of San Nicolas Island | three UAS with white, red and green flashing lights; one 700 ft over the fantail; night-scope triangle | `doc-navy-2019-07-17-russell-uas-slide` |
| `rpt-2019-07-russell-night-vision-triangles` | July 2019 (**conflicting**: 15 July, 16 July, unknown) | "warning area off of San Diego" | the leaked night-vision clip of green triangles | `doc-corbell-2021-04-08-navy-filmed-pyramid-ufos` |
| `rpt-2019-07-20-paul-hamilton-quadcopters` | 20 Jul 19:20-20:20 | 32 36 N 118 25 W | three UAS, two hovering over an unknown vessel | `doc-navy-2019-07-21-paul-hamilton-uas-slide` |
| `rpt-2019-07-23-russell-drone` | 23 Jul | not stated | a drone at about 400 ft (text only) | `doc-twz-2021-12-17-went-on-for-weeks` |
| `rpt-2019-07-24-gabrielle-giffords-uavs` | 24 Jul 21:30 - 25 Jul 00:45 | 10 nm S of San Clemente Island | four small UAVs orbit and shadow the vessel during MQ-8 flights | `doc-navy-2019-07-25-gabrielle-giffords-uav-slide` |
| `rpt-2019-07-25-kidd-uav` | 25 Jul 01:23-01:58 | not stated | SNOOPIE team for a UAV | `doc-navy-2019-07-kidd-deck-log` |
| `rpt-2019-07-30-russell-uas` | 30 Jul ~01:00-04:10 (**conflicting** start) | near Santa Catalina Island | RF detected; "triangle looking formation"; five drones; DRAKE called away | `doc-navy-2019-07-30-russell-uas-slide` |
| `rpt-2019-07-30-kidd-uavs` | 30 Jul 02:16-03:27 | near Russell | SNOOPIE team for UAVs | `doc-navy-2019-07-kidd-deck-log` |
| `rpt-2019-07-30-paul-hamilton-uas` | 30 Jul ~02:30-05:30 | 32 54 N 119 29 W | four UAS as close as 200 yd; a searchlight-like beam on the bow and bridge; three quadcopters | `doc-navy-2019-07-31-paul-hamilton-oprep` |

New vocabulary: motion `water_entry_reported` (an object going down into water and not coming back into view, kept in the witness's or writer's words).

## 3. People

Navy personnel are grouped by vessel, in their role (`group:socal-2019-kidd-crew`, `group:socal-2019-rafael-peralta-crew`, `group:socal-2019-john-finn-crew`, `group:socal-2019-russell-crew`, `group:socal-2019-paul-hamilton-crew`, `group:socal-2019-bunker-hill-crew`, `group:socal-2019-ralph-johnson-crew`, `group:socal-2019-gabrielle-giffords-crew`, `group:socal-2019-omaha-crew`). Their names are redacted in the logs, and no sailor spoke publicly by name. The cruise liner's bridge crew is `group:socal-2019-carnival-imagination-crew`. The Paul Hamilton crew member whose message Beaty showed is `anon:socal-2019-paul-hamilton-crew-member`; Beaty's retired chief warrant officer source is `anon:socal-2019-beaty-cwo-source`.

Named in their roles: Adm. Michael Gilday, Chief of Naval Operations (`person:michael-gilday`); Pentagon spokesperson Susan Gough (`person:susan-gough`); Deputy Director of Naval Intelligence Scott Bray (`person:scott-bray`); Gen. Glen VanHerck, NORAD and NORTHCOM commander (`person:glen-vanherck`); Rear Adm. (ret.) Tim Gallaudet (`person:tim-gallaudet`). Publicly tied to the case through their own work: Dave Beaty (`person:dave-beaty`), Adam Kehoe and Marc Cecotti (`person:adam-kehoe`, `person:marc-cecotti`), Tyler Rogoway (`person:tyler-rogoway`), Jeremy Corbell (`person:jeremy-corbell`), George Knapp (`person:george-knapp`), John Greenewald (`person:john-greenewald`), Mick West (`person:mick-west`), Brian Dunning (`person:brian-dunning`) and Jazz Shaw (`person:jazz-shaw`).

## 4. Documents and how they were read

- **Read on the image (Navy records as reprinted by The War Zone, saved locally):** the deck-log excerpts for Kidd, Rafael Peralta and Russell (`doc-navy-2019-07-kidd-deck-log`, `doc-navy-2019-07-rafael-peralta-deck-log`, `doc-navy-2019-07-russell-deck-log`); the full log sheets of John Finn (14 July 2100-0000), Paul Hamilton (16 July 1800-2100) and Russell (30 July 0000-0300); and ten briefing slides. The slides are Paul Hamilton's 15, 17, 21 and 30 July (`doc-navy-2019-07-15-paul-hamilton-bass-strait-slide`, `doc-navy-2019-07-17-paul-hamilton-uas-slide`, `doc-navy-2019-07-21-paul-hamilton-uas-slide`, `doc-navy-2019-07-30-paul-hamilton-uas-slide`), Bunker Hill's and Ralph Johnson's 15 July, Russell's 17 and 30 July, and Gabrielle Giffords' 25 July. The images also include the Russell 30 July narrative and the Paul Hamilton draft statement. All of these are `verified`, with notes saying they are excerpts.
- **Read as a transcription:** Paul Hamilton's OPREP-3 report of 30-31 July (`doc-navy-2019-07-31-paul-hamilton-oprep`, `verified_ocr`).
- **Read as web text:** the War Zone series (2021-2022), NBC News, The Debrief (three pieces), Corbell's page, Mystery Wire (two), The Black Vault (three, including Beaty's own account), The Log, Skeptoid, three Metabunk threads (page 1 of each), 60 Minutes (2025) and The War Zone on VanHerck. The 2022 and 2024 hearing records already in the archive were checked against their saved captions.
- **Known only by description:** the Navy, Coast Guard, NCIS and FBI emails (`doc-navy-2019-07-uas-investigation-emails`, `secondary_only`; the images are saved but were not read line by line); Beaty's June 2020 tweet (`secondary_only`).
- **Not obtained:** the five Navy videos (`located`); Corbell's Omaha video (`known_unlocated`); the six-page classified brief and the May 2020 ONI briefing (`known_unlocated`); Omaha's July 2019 logs (`sought`, reported missing); the Silvarecord blog post; Southern California newspaper coverage (`doc-socal-2019-regional-press-sought`). No Newspapers.com pages were supplied for this event, and none were used.

Local evidence copies are kept (not published); records hold pointers only.

## 5. Analyses

| Analysis | Author, year | Reading | Responds to |
|---|---|---|---|
| `ana-navy-2019-07-15-bass-strait-surveillance` | Paul Hamilton / DESRON 23, 2019 | MV Bass Strait likely using UAVs for surveillance | |
| `ana-navy-2019-07-21-local-fisherman-quadcopters` | Paul Hamilton CO, 2019 | a local fisherman's quadcopters | |
| `ana-kehoe-cecotti-2021-03-unidentified-drones` | Kehoe and Cecotti, 2021 | unidentified drones with more endurance than commercial ones | |
| `ana-west-2021-03-kidd-lights-caution` | Mick West, 2021 | drones plausible; planes or Venus not ruled out; airliners over Russell | |
| `ana-gilday-2021-04-05-not-identified` | Gilday (U.S. Navy), 2021 | not identified; no sign of extraterrestrial origin | |
| `ana-corbell-2021-pyramids-and-transmedium-sphere` | Corbell, 2021 | pyramid-shaped objects; a transmedium sphere (unverified) | |
| `ana-west-2021-04-pyramids-bokeh` | Mick West, 2021 | stars and a plane through a triangular aperture | disagrees with Corbell |
| `ana-dod-2021-04-gough-taken-by-navy-personnel` | Gough (DoD), 2021 | taken by Navy personnel; in UAPTF examinations | |
| `ana-rogoway-2021-04-adversary-drones-balloons` | Rogoway, 2021 | adversary drones and balloons; bokeh; a balloon at Omaha | |
| `ana-shaw-2021-04-19-not-just-drones` | Jazz Shaw, 2021 | drones and balloons premature | disagrees with Rogoway |
| `ana-dunning-2021-04-27-insufficient-evidence` | Dunning, 2021 | high-end drones or ordinary lights; too little data | partly agrees with Kehoe and Cecotti; agrees with West |
| `ana-west-2021-05-omaha-balloon-or-flare` | Mick West, 2021 | a balloon, then a flare or glare below the horizon | disagrees with Corbell |
| `ana-beaty-2022-02-unsolved` | Beaty, 2022 | unsolved; logs say lights and drones, not pyramids or spheres | partly agrees with Corbell; agrees with Kehoe and Cecotti |
| `ana-bray-2022-triangles-drones` | Bray (ONI), 2022 (existing) | the triangles are UAS seen through goggles and an SLR | |
| `ana-kehoe-cecotti-2022-06-drones-documented` | Kehoe and Cecotti, 2022 | drones beyond doubt; operators unknown | revises their 2021 view; partly agrees with Gilday |
| `ana-gallaudet-2024-11-13-omaha-trans-medium` | Gallaudet, 2024 | a UAP seen from the bridge entering the sea | |

Each analysis records what complicates it, and none is ranked above another. Bray's analysis is filed under the triangles event; it is listed here because The War Zone reads it as covering this footage.

## 6. Context

No context records yet. The logs note visibility under 1 nm and fog on the night of 14 July, while Bunker Hill's slide gives unrestricted visibility west of San Nicolas Island. Weather appears on four slides (60-67 F, wind north-west 5-20 kt). No one has yet computed the sky (Venus, Moon, satellites) or reconstructed air traffic for the nights (`oq-socal19-sky-weather`); Mick West's airliner reading of Russell on 15 July is known only through Skeptoid.

## 7. Conflicts

| ID | About | Status |
|---|---|---|
| `cf-socal19-night-dates` | 14-15 July (logs) vs 15-16 July (slides' Zulu dates; War Zone Dec 2021) | resolved by primary |
| `cf-socal19-phm-overhead-time` | 0511Z = 22:11 PDT (slide) vs 9:11 PM (War Zone) | resolved by primary |
| `cf-socal19-omaha-time` | 11 pm PST vs 11 PM EST vs a clock of 10:53-10:59 vs "within the last decade" | open |
| `cf-socal19-omaha-observers` | filmed on the CIC thermal screen vs bridge watchstanders saw it enter the water | open |
| `cf-socal19-pyramid-date` | July 2019 vs 15 July vs 16 July (slide still) vs unknown | open |
| `cf-socal19-pyramid-video-length` | 17 s vs 42 s | open |
| `cf-socal19-shape` | lights and drones vs quadcopters vs pyramids and a sphere vs Tic Tacs vs optical artifact | open |
| `cf-socal19-object-count` | up to 6 vs 11 vs 10 more vs 14 vs 100 vs dozens | open |
| `cf-socal19-russell-30jul-start` | 00:57 (slide) vs 01:58 (log) | open |
| `cf-socal19-russell-drake` | "not employed" vs "called away SNOOPIE team and DRAKE" vs stood down to save battery | open |
| `cf-socal19-omaha-records` | missing vs never created vs not archived | open |
| `cf-socal19-bray-second-swarm` | "off a different coast" vs "off the East Coast this year" | open |

## 8. Source register

### Verified (read on the image or in clean text)

Navy records: `doc-navy-2019-07-kidd-deck-log`, `doc-navy-2019-07-rafael-peralta-deck-log`, `doc-navy-2019-07-14-john-finn-deck-log`, `doc-navy-2019-07-russell-deck-log`, `doc-navy-2019-07-16-paul-hamilton-deck-log`, `doc-navy-2019-07-17-paul-hamilton-uas-slide`, `doc-navy-2019-07-15-paul-hamilton-bass-strait-slide`, `doc-navy-2019-07-15-bunker-hill-uas-slide`, `doc-navy-2019-07-15-ralph-johnson-uas-slide`, `doc-navy-2019-07-17-russell-uas-slide`, `doc-navy-2019-07-21-paul-hamilton-uas-slide`, `doc-navy-2019-07-25-gabrielle-giffords-uav-slide`, `doc-navy-2019-07-30-russell-uas-slide`, `doc-navy-2019-07-30-paul-hamilton-uas-slide`.

Press and analyses: `doc-twz-2021-03-23-destroyers-swarmed`, `doc-twz-2021-04-05-gilday-unidentified`, `doc-twz-2021-04-15-rogoway-adversary-drones`, `doc-twz-2021-12-17-went-on-for-weeks`, `doc-twz-2022-01-14-drake`, `doc-twz-2022-02-10-paul-hamilton-timeline`, `doc-twz-2022-05-21-drones-not-ufos`, `doc-twz-2022-06-10-swarms-demystified`, `doc-twz-2022-06-15-navy-releases-videos`, `doc-twz-2022-10-14-bridge-illuminated`, `doc-nbc-2021-03-24-mystery-drones`, `doc-debrief-2021-04-10-pentagon-confirms-images`, `doc-debrief-2021-04-19-drones-and-balloons`, `doc-debrief-2021-05-14-omaha-video-authentic`, `doc-corbell-2021-04-08-navy-filmed-pyramid-ufos`, `doc-mysterywire-2021-05-30-omaha-radar`, `doc-mysterywire-2021-07-07-omaha-lights`, `doc-blackvault-2022-01-27-uas-swarm-photograph`, `doc-blackvault-2022-02-03-omaha-deck-logs`, `doc-blackvault-2022-02-11-beaty-mystery-drones`, `doc-thelog-2021-05-10-ships-logs-released`, `doc-metabunk-2021-03-kidd-drones-thread`, `doc-metabunk-2021-04-pyramids-bokeh`, `doc-metabunk-2021-05-omaha-sphere-thread`, `doc-skeptoid-2021-04-27-uss-kidd-incident`, `doc-cbs-2025-03-16-drone-swarms-60-minutes`, `doc-twz-2022-07-22-vanherck-no-aliens`; existing hearing records `doc-hpsci-2022-05-17-uap-hearing-transcript` and `doc-gpo-2025-hearing-118-135`, and `doc-telegraph-2022-05-18-400-sightings` (verified in its own record, but read in a delegated pass and not rechecked here).

### Transcription only (verified_ocr)

`doc-navy-2019-07-31-paul-hamilton-oprep`.

### Quoted elsewhere (secondary_only)

`doc-navy-2019-07-uas-investigation-emails`, `doc-beaty-2020-06-08-kidd-tweet`.

### Located or sought, not read

`doc-navy-2022-06-socal-uas-videos`, `doc-dvids-2022-05-17-navy-2019-west-coast` (located); `doc-corbell-2021-05-14-omaha-sphere-video`, `doc-navy-2019-uas-classified-brief`, `doc-oni-2020-05-01-uap-briefing`, `doc-silvarecord-2020-06-uss-kidd` (known_unlocated); `doc-navy-2019-07-omaha-deck-log`, `doc-socal-2019-regional-press-sought` (sought).

## 9. Timeline (PDT)

The full timeline, with sources and their strength, is in the event record. In brief:

- **14 July:** Ralph Johnson's radar contacts (19:38); Bunker Hill's eleven UAS (from 21:15); Kidd's two UAVs (21:56); Rafael Peralta, John Finn and Paul Hamilton through midnight, including the white light over the flight deck (23:23).
- **15 July:** Rafael Peralta, Kidd and Russell between San Clemente Island and San Diego (20:38-23:51), with the Carnival Imagination radio call (21:23); Omaha's thermal and radar footage (about 23:00).
- **16 July:** Paul Hamilton's "UAS swarm" (19:56-22:39); Russell's three UAS (21:11-22:15).
- **17-25 July:** the investigation emails; Paul Hamilton's quadcopters (20 July); Russell's counter-UAS drills and a drone at about 400 ft (20 and 23 July); Gabrielle Giffords' four UAVs (24-25 July); Kidd (25 July).
- **30 July:** Russell, Kidd and Paul Hamilton between 01:00 and 05:30.
- **After 2019:** Beaty's tweet (June 2020); The War Zone's articles, Gilday's remarks, Corbell's releases, the Gough statements and the first analyses (March-May 2021); later FOIA releases (December 2021 to June 2022); Bray's testimony (May 2022); the PACFLT reports (October 2022); Gallaudet (November 2024); 60 Minutes (March 2025).

## 10. Claims ledger and drift

See `claims_ledger` and `narrative_drift` in the event record and the narrative's comparison table. The largest drifts are these:

- the logs' "UAVs", "drones" and lights become "pyramid shaped" objects and a "transmedium" sphere in 2021, and then drones seen through goggles in 2022;
- counts grow from two, five to six, and eleven per vessel to "as many as 100" around nine vessels;
- the first nights move from 14-15 July to 15-16 July as writers follow the slides' Zulu dates;
- Gilday's "not identified" (2021) becomes "drones, not UFOs" (2022) and then "identified as drones at the time" with a suspected Hong Kong-flagged freighter (2025);
- the Omaha object, which a caption described as moving toward the water and disappearing, becomes in 2024 testimony an object that bridge watchstanders saw entering the sea.

## 11. What this example adds to the design

- Vocabulary term `water_entry_reported` (motion).
- Primary records known only as images in a news article, filed as documents in their own right (`verified`, with notes saying they are excerpts) rather than through the article.
- Zulu-dated slides beside local-zone deck logs, with the conversion in each report's `observed` note and two date and time conflicts resolved by the logs.
- An official statement filed as an analysis whose claim is provenance, not identification (`ana-dod-2021-04-gough-taken-by-navy-personnel`).

## Newspaper pages added (December 2026)

Read on the page images.

- `doc-herald-2021-04-19-pandemic-fuels-interest-in-ufos` and `doc-nationalpost-2021-04-15-ufos-investigated-by-pentagon`: April 2021 coverage of the July 2019 events.
