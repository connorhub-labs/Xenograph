# Worked example: the 'Go Fast' infrared video, Theodore Roosevelt strike group, January 2015

> **Narrative:** the full account in event order, with how the story shifted, is in [gofast-roosevelt-2015-narrative.md](gofast-roosevelt-2015-narrative.md).

A Navy F/A-18F's infrared targeting pod recorded a small white object that seemed to race low over the Atlantic. After two failed attempts, the weapons systems officer locked the pod onto it and the crew reacted out loud. The Navy dates the clip 21 January 2015. It falls in the USS Theodore Roosevelt strike group's pre-deployment exercise off the East Coast, the same work-ups that produced the Virginia Beach pilots' accounts (`evt-virginia-beach-2014`) and the Gimbal video (`evt-gimbal-2015-01-21`).

To The Stars Academy (TTSA) published the clip as "GO FAST" on 9 March 2018. It described high-speed flight very low over the water, with no wings, tail or exhaust plume. The same day, Mick West worked from the readouts on the display and put the object near 13,000 feet. He attributed its apparent speed to parallax: the jet's own motion against the distant sea. The Navy called the object an unidentified aerial phenomenon in 2019, and the Defense Department released the clip in April 2020 as unidentified. NASA's study team in 2023 and AARO in 2024-2025 did their own trigonometry on the same readouts. AARO put the object at about 13,000 feet, moving at 5-92 mph above a 69 mph wind, one metre or less across, with high confidence of no anomalous performance.

The retellings disagree on several points:

- Rear Adm. Tim Gallaudet testified in 2024 that the clip came attached to an "urgent safety of flight" e-mail about near mid-air collisions, and that the e-mail vanished the next day. He holds that the clip shows something unlike anything in the U.S. arsenal.
- Luis Elizondo's 2024 book rejects the parallax reading.
- Ryan Graves relays the aircrew as saying the object was one of four in line abreast, recorded minutes from Gimbal, and that AARO never interviewed them.

The date (2015 or 2016), the size (one metre to 18 feet), the speed and the number of objects all differ between sources. This example exercises:

- **one display, many calculations.** Five analyses take the same on-screen numbers and agree on the altitude but differ on speed and meaning. `ana-xenograph-2026-gofast-figures-compared` lines up their inputs (indicated versus true airspeed, 13 versus 22 seconds) and the internal differences in AARO's own document (`cf-gofast-aaro-figures`).
- **a report that holds appearance, not computation.** The report keeps the object "very low over the water" as TTSA saw it on the display. The 13,000-foot figure belongs to the analyses (`cf-gofast-altitude`).
- **testimony about a document nobody has.** The 2015 e-mail is a `sought` document. Gallaudet's account is its own report (`rpt-2015-01-fleet-forces-near-midair-email`).
- **links instead of duplicates.** A `part_of_wave` link (`lnk-roosevelt-workups-2014-2015`) joins the clip and the e-mail to the Virginia Beach reports. The Gimbal event and the 2020 release proceeding keep their own records, and both point here.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/2015/gofast-roosevelt-2015-01.yaml`, `evt-gofast-roosevelt-2015-01`). Where the two disagree, the records win. The event was promoted from a stub created from the November 2024 House hearing and other records; its ID and `referenced_by` are kept. Its status is `in_progress`: the video itself was not viewed, and Graves's 2023 written statement was not re-read here.

<!-- xenograph:counts evt-gofast-roosevelt-2015-01 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 2 | 0 Project Blue Book, 2 from other documents |
| Documents | 36 | 32 verified, 1 sought, 1 known_unlocated, 1 located, 1 verified_ocr |
| People | 12 | 11 named (public role or publicly tied to the case), 1 groups, 0 pseudonymous individuals |
| Analyses | 13 | 12 different authors |
| Links | 1 |  |
| Context facts | 0 |  |
| Conflicts | 8 | 8 open |
| Open questions | 7 |  |
| Timeline entries | 21 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

This event covers the recording (January 2015), the e-mail Gallaudet describes, and every later telling and analysis found up to 2026. It does not cover the Virginia Beach sightings of 2013-2015 (`evt-virginia-beach-2014`), the Gimbal video (`evt-gimbal-2015-01-21`, [its own write-up](gimbal-2015-01-21.md)) or the 2020 release as a proceeding (`evt-navy-videos-release-2020-04-27`). Those are linked, not copied.

## 2. Reports

| Report | What | Main sources |
|---|---|---|
| `rpt-2015-01-gofast-atflir-object` | The ATFLIR recording: a white oval object, apparently fast and low over the sea, locked on at the third try. Date conflicting (21 Jan 2015 / Jan 2015 / Jan 2016 / 2015). Object count conflicting (one on the clip; four per Graves 2024). | `doc-ttsa-2018-03-09-go-fast-footage`, `doc-vice-2018-03-13-declassified-footage`, `doc-aaro-2025-02-06-gofast-case`, `doc-liberationtimes-2024-11-20-broken-aaro` |
| `rpt-2015-01-fleet-forces-near-midair-email` | Gallaudet's account of the Fleet Forces "urgent safety of flight" e-mail: multiple near mid-airs, the video attached, the e-mail gone the next day | `doc-gallaudet-2024-11-13-written-statement`, `doc-gpo-2025-hearing-118-135` |

## 3. People

- `group:gofast-2015-aircrew`: the pilot and weapons systems officer (two people; not named in any source).
- Named in their public roles: `person:tim-gallaudet`, `person:ryan-graves`, `person:luis-elizondo`, `person:christopher-mellon`, `person:mick-west`, `person:jon-kosloski`, `person:joseph-gradisher`, `person:joshua-semeter` (new), `person:john-greenewald`, `person:andy-biggs`, `person:susan-gough`.

## 4. Documents and how they were read

Read here on 7 Dec 2026 and saved to the archive copy (`a local archive copy`, with `source list`):

- AARO's 26-page case resolution with Appendix A, read in full as text: `doc-aaro-2025-02-06-gofast-case`. Figures were not inspected.
- NASA's report, p. 28: `doc-nasa-2023-09-14-uap-ist-report`.
- The Senate subcommittee transcript, pp. 3 and 15: `doc-sasc-2024-11-19-subcommittee-transcript`.
- The House hearing record (govinfo HTML; Gallaudet's statement and the Biggs and Mace exchanges): `doc-gpo-2025-hearing-118-135`. Gallaudet's written testimony PDF: `doc-gallaudet-2024-11-13-written-statement`.
- The 2018 sources: TTSA's page (Wayback), Mellon's op-ed (Wayback), Military Times, VICE, Open Minds, and Metabunk's thread (pages 1 and 12).
- Later sources: USNI News (Wayback), the HISTORY page metadata, Liberation Times, The Daily Grail and PBS.

## 5. Analyses

Same structure and weight; none is ranked. `bearing` is relative to each analysis's own hypothesis.

| Analysis | Author, date | Gist | Responds to |
|---|---|---|---|
| `ana-ttsa-2018-gofast-low-fast` | TTSA, 9 Mar 2018 | fast and very low, no wings or plume, unidentified | |
| `ana-west-2018-gofast-parallax` | Mick West, 9-15 Mar 2018 | about 13,000 ft; parallax; bird, then balloon; about 6.6 ft; 28 to over 100 kt | TTSA (disagrees) |
| `ana-navy-2019-uap-designation` | Navy (Gradisher), Sep 2019 | the objects are UAP | |
| `ana-dod-2020-04-27-unidentified` | DoD, 27 Apr 2020 | remain unidentified | |
| `ana-west-2020-navy-videos-explained` | Mick West, 2020 | probably a balloon; speed is parallax | DoD (disagrees) |
| `ana-nasa-2023-gofast-slow` | NASA study team, 14 Sep 2023 | 13,000 ft, about 40 mph, colder than the ocean, most likely drifting | DoD (partly agrees) |
| `ana-elizondo-2024-gofast-not-parallax` | Luis Elizondo, 2024 (book, via Daily Grail) | egg-shaped, up to about 18 ft, no lift or exhaust visible; rejects parallax | West 2018, NASA (disagrees) |
| `ana-gallaudet-2024-gofast-unknown-technology` | Tim Gallaudet, 13 Nov 2024 | unlike anything in the arsenal; held in a program he was not read into | West 2020 (disagrees) |
| `ana-graves-2024-gofast-four-objects` | Ryan Graves, 20 Nov 2024 | speed was never the point; four objects; crew not interviewed | AARO (partly agrees) |
| `ana-aaro-2025-gofast-parallax` | AARO, 19 Nov 2024 to 6 Feb 2025 | 13,000 ft; 5-92 mph above the wind; under 1 m; parallax; not identified | DoD (partly agrees), NASA (agrees) |
| `ana-dailygrail-2025-gofast-above-wind` | The Daily Grail, 19 Feb 2025 | AARO's speeds exceed the wind, so not simply a drifting balloon | AARO, West 2018 (partly agree) |
| `ana-semeter-2025-gofast-wind-speed` | Joshua Semeter, 24 Apr 2025 | 30-40 mph, the wind's speed at that height | NASA (agrees) |
| `ana-xenograph-2026-gofast-figures-compared` | Xenograph (compiler), 2026 | where the figures differ and why; no position on the object | |

## 6. Context

There are no computed context facts. AARO's historical winds (60 kt from 265 degrees at 13,000 ft; 101 kt from 255 degrees at 25,000 ft) are held as part of its analysis. Next step: a reanalysis wind profile for 21 January 2015 off north-east Florida.

## 7. Conflicts

| ID | Field | Candidates |
|---|---|---|
| `cf-gofast-date` | observed.start | 21 Jan 2015 (Navy) / Jan 2015 (DoD, AARO card, Gallaudet) / Jan 2016 (AARO slide, Liberation Times) / 2015 (TTSA, Mellon) |
| `cf-gofast-first-public` | timeline | 9 Mar 2018 (TTSA and press) / 2017 (AARO) |
| `cf-gofast-release-route` | timeline | TTSA first to obtain / FOIA (as VICE put it) / unauthorized (DoD) / DOPSR review Aug 2017 / AATIP from Fleet Forces (Elizondo) |
| `cf-gofast-altitude` | features.altitude | very low over the water / about 13,000 ft |
| `cf-gofast-speed` | features.motion | high speed / 28 to over 100 kt / about 40 mph / 5-92 mph above the wind |
| `cf-gofast-size` | features.size | up to 18 ft / about 6.6 ft / 1 m or less |
| `cf-gofast-object-count` | features.object_count | one / four |
| `cf-gofast-aaro-figures` | AARO summary | 32 degrees and 41.3 m/s (card) / 27.0 degrees and 40 m/s (appendix) |

The release proceeding's `cf-navyvid-gofast-date` and `cf-navyvid-gofast-public` now point to the first two.

## 8. Source register

### Verified (read in clean text or on the page)
`doc-ttsa-2018-03-09-go-fast-footage`, `doc-wapo-2018-03-09-mellon-military-ufos`, `doc-militarytimes-2018-03-13-video-shows`, `doc-vice-2018-03-13-declassified-footage`, `doc-openminds-2018-03-21-third-dod-video`, `doc-metabunk-2018-03-09-go-fast-thread`, `doc-usni-2015-01-12-roosevelt-comptuex`, `doc-history-2019-05-13-uss-roosevelt-gofast-video` (page metadata only), `doc-liberationtimes-2024-11-20-broken-aaro`, `doc-dailygrail-2025-02-19-not-so-gofast`, `doc-aaro-2025-02-06-gofast-case`, `doc-nasa-2023-09-14-uap-ist-report`, `doc-sasc-2024-11-19-subcommittee-transcript`, `doc-gpo-2025-hearing-118-135`, `doc-gallaudet-2024-11-13-written-statement`, `doc-pbs-2025-04-24-math-ufo-videos`, `doc-dod-2020-04-27-navy-videos-statement`, `doc-graves-2023-07-26-written-testimony` (read by an earlier job).

### Verified by earlier compilations (not re-read here)
`doc-aaro-2024-11-19-sasc-slides`, `doc-kosloski-2024-11-19-sasc-statement`, `doc-cbs-2024-11-19-gofast-parallax`, `doc-navy-2022-09-07-foia-denial`, `doc-nyt-2019-05-26-wow-what-is-that`, `doc-metabunk-2020-04-27-explained`, `doc-metabunk-2023-09-19-go-fast-thread`, `doc-abc-2020-04-27-declassifies`, `doc-livescience-2020-04-28-declassified`, `doc-disclosurefoundation-2026-06-25-livestream` (machine transcript of the recording), `doc-house-2023-07-26-uap-hearing` (its govinfo text was rechecked here for Rep. Luna's question).

### OCR or transcription only
`doc-osd-2017-08-24-dopsr-email`.

### Quoted elsewhere
`doc-blackvault-2019-09-11-navy-video-dates` and `doc-blackvault-2019-09-10-navy-confirms-uap` (Navy statements via The Black Vault). Elizondo's book `doc-elizondo-2024-imminent` is `located` only, and its Go Fast passages are read through The Daily Grail.

### Located, known unlocated or sought
`doc-navair-2020-04-27-gofast-video` (file downloaded by an earlier job, not viewed), `doc-navy-2015-01-gofast-original-recording` (known unlocated; AARO says it is no longer available), `doc-usff-2015-01-urgent-safety-of-flight-email` (sought).

### Leads not yet made records
- HISTORY's *Unidentified* (2019): the GoFast segment itself.
- The full Metabunk thread (15 pages) and Mick West's Sitrec reconstruction.
- Sean Kirkpatrick's slides of 31 May 2023, which NASA's report cites for GoFast. The Rev transcript of that meeting does not name the video.
- Chris Cook's televised comments (mentioned on Metabunk).
- FOIA: U.S. Fleet Forces Command message traffic, January 2015.
- AARO's own posting of the case card on aaro.mil.
- No newspaper archive was searched for January 2015. Local Jacksonville and Norfolk papers covered the COMPTUEX, but nothing suggests they reported the video.

## 9. Timeline

See the event record (`timeline`, sorted by tidy). Key dates:

- 8 Jan 2015: the Roosevelt leaves Norfolk for COMPTUEX.
- 21 Jan 2015: the recording (Navy date).
- Jan 2015: the e-mail.
- 24 Aug 2017: the DOPSR e-mail lists GoFast.wmv.
- 9 Mar 2018: TTSA posts the clip; West's 13,000 ft reading.
- Sep 2019: the Navy calls the object UAP.
- 27 Apr 2020: DoD release.
- 14 Sep 2023: NASA's worked example.
- 13 and 19 Nov 2024: the Gallaudet and Kosloski hearings.
- 20 Nov 2024: Graves's four-object account.
- 6 Feb 2025: AARO's case resolution.

## 10. Claims ledger and drift

The claims ledger holds seven claims, from "flew fast just above the ocean" to "part of AATIP's work", each with what the sources say. The drift table follows eight topics: altitude, speed, date, place, number of objects, how it reached the public, size, and why it mattered.

## 11. What this example adds to the design

- An encounter known almost entirely through one 34-second clip, where the disagreement is about arithmetic on the clip's own numbers rather than about witnesses.
- A compiler `data_quality` analysis that compares calculations without taking a side.
- A `sought` document (the e-mail) carried as a record so that the testimony about it has somewhere to point.
