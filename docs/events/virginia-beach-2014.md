# Worked example: Navy aircrew reports off Virginia Beach and the East Coast, 2013-2015

> **Narrative:** the full account in event order, with how the stories shifted, is in [virginia-beach-2014-narrative.md](virginia-beach-2014-narrative.md).

Super Hornet crews flying from Naval Air Station Oceana, Virginia, reported unidentified objects in the Navy's offshore training airspace, mostly in warning area W-72 east of Virginia Beach. Two bodies of evidence sit side by side and do not line up. The first is official: seven Navy hazard reports from June 2013 to April 2014, released under FOIA to the New York Times in May 2019 and published by The War Zone and The Black Vault in 2020. They describe a white drone- or missile-like object with a contrail passing a jet at about 200 ft, small white or silver objects at 12,000-19,000 ft, radar tracks hanging at 0.0 Mach that crews could not see, two fast objects crossing an infrared view at night, and a near mid-air with a "balloon like object"; every report puts the cause down to an unknown operator flying drones without coordination, and none found the operator. The second is testimony: in May 2019 the New York Times quoted VFA-11 pilots Ryan Graves and Danny Accoin, with three unnamed colleagues, on objects seen almost daily from summer 2014 to March 2015, after a radar upgrade, during work-ups for the carrier Theodore Roosevelt, from Virginia to Florida, on radar, infrared and sometimes by eye. Graves relays a squadron mate's near miss with an object like a dark cube inside a clear sphere. The Naval Safety Center told the Times it had no report from November 2014 to February 2015; a year later the Times tied the near miss to the June 2013 report (an article known here only as quoted by The Black Vault). Graves told Congress in 2023 that the object sat motionless at the W-72 entry point and came within 50 ft. The Navy has spoken of "unauthorized and/or unidentified aircraft" in its ranges, some perhaps drones; Tyler Rogoway (The War Zone) proposed reflector balloons and later adversary drones, Mick West a radar decoy, others sensor faults; Graves says the objects were physical, beyond known technology, most probably someone's observation programme. This example exercises:

- **official records and later testimony about the same airspace that do not overlap in time**: every released hazard report predates the period the pilots describe, and the records hold both without picking one;
- a **second-hand near miss** whose date, geometry and paperwork changed between tellings, with the candidate source documents named but not matched (`cf-vb-near-miss-date`, `cf-vb-near-miss-geometry`, `cf-vb-safety-report`);
- a **FOIA release that is itself a document about the press**: the Times's own request file, read to show what the paper had been told before and after it published;
- a **primary record corrected against a secondary reading** (`cf-vb-hazard-report-3-date`, resolved on the page image);
- **links instead of duplicates**: the Gimbal and Go Fast videos of January 2015 come from the same work-ups and keep their own records (`evt-gimbal-2015-01-21`, `evt-gofast-roosevelt-2015-01`, `evt-navy-videos-release-2020-04-27`).

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/2014/virginia-beach-2014.yaml`, `evt-virginia-beach-2014`). Where the two disagree, the records win. Times in the hazard reports are given as printed with their zone letters (R = UTC-5, Q = UTC-4). The event was promoted from a stub created from the July 2023 House hearing (`evt-house-oversight-uap-hearing-2023`); its ID and `referenced_by` are kept.

<!-- xenograph:counts evt-virginia-beach-2014 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 11 | 0 Project Blue Book, 11 from other documents |
| Documents | 33 | 19 verified, 12 located, 1 verified_ocr, 1 secondary_only |
| People | 11 | 8 named (public role or publicly tied to the case), 2 groups, 1 pseudonymous individuals |
| Analyses | 12 | 10 different authors |
| Links | 1 |  |
| Context facts | 0 |  |
| Conflicts | 8 | 7 open, 1 resolved_by_primary |
| Open questions | 8 |  |
| Timeline entries | 27 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is W-72 and the other warning areas off Virginia, North Carolina and (in the Times's telling) Florida, from the first released hazard report (27 June 2013) to the Roosevelt's deployment in March 2015. The 2019 Growler report in W-386 off Maryland (a red weather balloon) and the unserialed 2018 VFA-106 report in W-122 (a quadcopter-type drone) are described in the documents but not made reports here: they fall outside the period and area. The Gimbal (21 January 2015) and Go Fast videos, and the January 2015 "urgent safety of flight" email Rear Adm. Tim Gallaudet describes, belong to the same work-ups but have their own records (Gimbal compiled in December 2026, Go Fast still a stub); this event links them and lists their release documents as members without copying their analyses. Graves's later statements about commercial pilots, other veterans and other places are left to the 2023 hearing record.

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-2013-06-27-vfa11-w72-near-mid-air` | 12:20 (R), 27 Jun 2013 | W-72 TACTS South | VFA-11 F/A-18F at 17,000 ft: a white object "the size and shape of a drone or missile" with a contrail climbs past about 200 ft to the right; no radar return anywhere | `doc-nsc-2020-10-08-foia-2020-nsc-345` (pp. 27-30) |
| `rpt-2013-11-18-vfa143-w72-white-uas` | 12:55 (R), 18 Nov 2013; about 1 h | W-72 1A/1B | VFA-143 F/A-18E: radar track at 12,000 ft, Mach 0.1; a small white object with about a 5-ft wingspan, judged a UAS | same (pp. 13-17) |
| `rpt-2013-12-18-vfa143-w72-white-object` | 15:00 (R), 18 Dec 2013 | W-72 1A | VFA-143 F/A-18E: radar track at 12,000 ft, Mach 0.1; a small white object seen from 0.7 NM | same (pp. 18-21) |
| `rpt-2014-03-26-vfa106-w72-silver-object` | 16:30 (Q), 26 Mar 2014 | W-72 Air-2B | VFA-106 F/A-18E: suitcase-sized silver object at 19,000 ft, passed within 1,000 ft; on one radar only | same (pp. 36-39) |
| `rpt-2014-04-23-vfa11-w72-four-objects` | 22:51 (R), 23 Apr 2014, night | W-72 Air 2A/2B | VFA-11 F/A-18F: two radar tracks at 0.0 Mach (15,000 and 12,000 ft) confirmed on FLIR; two more cross the FLIR view fast, not on radar | same (pp. 22-26) |
| `rpt-2014-04-24-vfa11-w72-stationary-track` | 12:47 (R), 24 Apr 2014 | W-72 1C | Two VFA-11 F/A-18Fs: radar and CATM-9X track at 11,000 ft, 0.0 Mach; a pass 200 ft below; nothing seen | same (pp. 31-35) |
| `rpt-2014-04-27-vfa11-w72-balloon-like-object` | 27 Apr 2014 (no time) | W-72 | VFA-11 F/A-18F: "near mid-air with balloon like object"; risk rated critical | same (pp. 43-46) |
| `rpt-2014-vfa11-radar-infrared-detections` | start **conflicting** (summer 2014 / 2014 / mid-2014); end **conflicting** (March 2015 / a couple of years / 2019-2020) | off Virginia Beach (to Florida, per the NYT) | Graves, Accoin and three others: after a radar upgrade, unknown objects on radar, then infrared and sometimes by eye; stationary in high winds or fast; sea level to 30,000 ft | `doc-nyt-2019-05-26-wow-what-is-that`; Graves 2021, 2023 |
| `rpt-2014-accoin-radar-merge-no-visual` | not stated (2014-2015) | not stated | Accoin merges 1,000 ft below a radar contact and sees nothing | NYT 2019 |
| `rpt-2014-accoin-missile-infrared-lock` | not stated, days after the first | not stated | Accoin's training missile and infrared camera lock on an object he cannot see | NYT 2019 |
| `rpt-2014-w72-cube-in-sphere-near-miss` | **conflicting**: late 2014 / 27 Jun 2013 / undated | W-72 entry point, about 10 miles off Virginia Beach | A VFA-11 pilot (unnamed) nearly hits an object like a dark cube inside a clear sphere; Graves relays it; 5-15 ft (2023) | NYT 2019; Aerospace America 2019; Graves 2023 |

New vocabulary: shape term `cube_in_sphere` (a clear or translucent ball with a dark cube-like body inside, as described).

## 3. People

Named because they spoke on the record or acted in an official role: Ryan Graves (`person:ryan-graves`), Danny Accoin (`person:danny-accoin`, agency VFA-11 per the NYT), Navy spokesman Joseph Gradisher (`person:joseph-gradisher`), Rear Adm. Tim Gallaudet (`person:tim-gallaudet`), and the authors Leslie Kean (`person:leslie-kean`), John Greenewald (`person:john-greenewald`), Mick West (`person:mick-west`) and Joseph Trevithick (`person:joseph-trevithick`). Tyler Rogoway, Jan Tegler and Leon Golub are named as authors only.

Not named: the pilot in the near miss (`witness:virginia-beach-2014-near-miss-pilot`; no source names him or his wingman), the three VFA-11 pilots who spoke to the Times without their names (`group:virginia-beach-2014-vfa11-unnamed-pilots`), and the aircrews of the hazard reports, whose names the Navy withheld (`group:virginia-beach-2014-hazard-aircrews`).

## 4. Documents and how they were read

- **Read on the page image and the PDF text layer** (`verified_ocr`): the Naval Safety Center's FOIA release 2020-NSC-345 to The Black Vault (`doc-nsc-2020-10-08-foia-2020-nsc-345`, 46 pages): the cover letter of 8 October 2020, the Times's request, the Safety Center's letter to the Times of 29 May 2019 and the eight hazard reports. Every date, time, altitude and summary used was checked on the page images of pp. 18, 22, 27 and 43; the rest was read from the text layer. Page numbers are the PDF's.
- **Read as web text, whole:** the New York Times of 26 May 2019 (Wayback copy), The War Zone of 27 May, 20 June and 22 June 2019, 12 May 2020 and 15 April 2021 (the last skimmed in its long survey of drone types), the Metabunk thread's first page, The Black Vault of 9 October 2020, HISTORY's report of the Navy's April 2019 statement, Aerospace America of 31 October 2019, and the CBS 60 Minutes transcript of 16 May 2021.
- **Read as PDF:** Graves's written testimony (`doc-graves-2023-07-26-written-testimony`; p. 2 checked on the image) and the 26 July 2023 hearing transcript (`doc-house-2023-07-26-uap-hearing`, printed pages 10-11, 17-19, 22, 25, 39, 46-47); Gallaudet's statement of 13 November 2024 (`doc-gallaudet-2024-11-13-written-statement`, pp. 1-2).
- **Quoted elsewhere** (`secondary_only`): Leslie Kean's Facebook comment of 15 May 2020 (`doc-kean-2020-05-15-facebook-comment`), known from The Black Vault.
- **Located, not read:** the Times's follow-up of 14 May 2020 (`doc-nyt-2020-05-14-navy-reports-describe`; refused automated copies; content known from The Black Vault's quotation), Politico's first report of the April 2019 guidance (`doc-politico-2019-04-23-navy-guidelines`; the Navy statement read via HISTORY), and HISTORY's series *Unidentified* (`doc-history-2019-05-31-unidentified-series`; video, not watched).
- **Existing records reused:** the video release documents (`doc-navair-2020-04-27-gimbal-video`, `doc-navair-2020-04-27-gofast-video`, `doc-dod-2020-04-27-navy-videos-statement`, `doc-blackvault-2019-09-11-navy-video-dates`), The War Zone of 27 May 2019 (`doc-twz-2019-05-27-pilots-disclose`) and The Debrief's Graves interview (`doc-debrief-2021-06-24-graves-atlantic`).

No Newspapers.com pages were supplied for this event. Local evidence copies are kept (not published).

## 5. Analyses

| Analysis | Author, year | Reading | Responds to |
|---|---|---|---|
| `ana-navy-2013-2014-w72-hazard-cause-factors` | Navy squadrons and FACSFAC VACAPES, 2013-14 | Unknown operators flying drones or "unidentified aerial devices" in W-72 without coordination; none found | |
| `ana-navy-2019-unauthorized-intrusions-in-ranges` | U.S. Navy, 2019 | Unauthorized or unidentified intruders in the ranges; some perhaps commercial drones, others unknown; sightings up since 2014 | |
| `ana-golub-2019-ordinary-explanations` | Leon Golub, 2019 | An extraterrestrial cause is very unlikely; software, atmospheric effects, reflections or overload are possible | |
| `ana-rogoway-2019-radar-reflector-balloons` | Rogoway, 2019 | Some objects may be balloons with a radar reflector inside (a 1945 patent) | |
| `ana-west-2019-passive-radar-decoy` | West, 2019 | A tube-launched passive radar decoy could look like a cube in a sphere | partly agrees with Rogoway 2019 |
| `ana-aerospaceamerica-2019-no-hypothesis-fits` | Tegler (Aerospace America), 2019 | Malfunction, balloons, a secret U.S. programme and foreign drones each meet objections | disagrees with Rogoway 2019 |
| `ana-twz-2020-hazard-reports-gap` | Rogoway and Trevithick, 2020 | The released reports stop before the period the pilots describe; NOTAM unconfirmed | |
| `ana-greenewald-2020-nyt-claims-unsupported` | Greenewald, 2020 | The Times was told no records existed for the period; the near-miss date later moved to 2013 | |
| `ana-rogoway-2021-adversary-drones-balloons` | Rogoway, 2021 | Adversary drones and reflector balloons probing U.S. air defences | revises Rogoway 2019 |
| `ana-graves-2019-2023-unidentified-physical-objects` | Graves, 2019-2023 | Physical objects on several sensors, beyond known technology; most probably an observation programme | partly agrees with Rogoway 2021 |
| `ana-xenograph-2026-hazard-report-correspondence` | Xenograph, 2026 | Which released report, if any, matches each account; none matches cleanly | |
| `ana-graves-2021-gimbal-formation` (existing) | Graves, 2021 | A formation of objects near the Gimbal object | disagrees with West 2020 |

The video analyses (`ana-west-2020-navy-videos-explained`, `ana-nasa-2023-gofast-slow`, `ana-aaro-2025-gofast-parallax`, `ana-dod-2020-04-27-unidentified`) stay with the video release record. Every analysis lists what complicates it, as its author gives it or as noted by the compiler. None is ranked.

## 6. Context

No context facts were computed. Most reports are daytime radar and visual contacts at sea with printed coordinates; weather is given only where the reports give it (100+ kt winds at 18,000 ft on 26 March 2014; clear skies on 23-24 April 2014). A useful next layer would be upper-air winds over W-72 on the hazard-report dates (Wallops Island radiosonde) to compare the 0.0-Mach tracks with drift speeds.

## 7. Conflicts

| ID | About | Status |
|---|---|---|
| `cf-vb-near-miss-date` | late 2014 (NYT 2019; Aerospace America) vs 27 June 2013 (NYT 2020 via The Black Vault; Kean) vs undated (Graves 2023) | open |
| `cf-vb-near-miss-geometry` | flew between two jets 100 ft apart vs motionless at the entry point, within 50 ft vs (2013 report) a contrail-trailing object 200 ft to one side | open |
| `cf-vb-safety-report` | filed by the squadron vs filed by Graves vs no record for Nov 2014-Feb 2015 vs the 2013 report | open |
| `cf-vb-speed` | hypersonic vs up to Mach 1 vs Mach 1.1-1.2 and Mach 2 vs 0.0-0.1 Mach in the released reports | open |
| `cf-vb-period` | summer 2014-March 2015 vs a couple of years vs to 2019-2020 vs the released reports' 2013-2014 | open |
| `cf-vb-notam` | NOTAMs posted (unnamed source; Graves) vs none found (TWZ) and none issued (2013-14 reports) | open |
| `cf-vb-hazard-report-3-date` | 18 December 2013 (the report) vs 18 November 2013 (TWZ) | resolved by primary |
| `cf-vb-gimbal-date-place` | 20 January 2015 off Jacksonville (NYT) vs 21 January 2015 (Navy via The Black Vault; Aerospace America) | open; belongs to the Gimbal stub when compiled |

## 8. Source register

### Verified (read in clean text or on the image)

`doc-nyt-2019-05-26-wow-what-is-that`, `doc-twz-2019-05-27-pilots-disclose`, `doc-twz-2019-06-20-multiple-squadrons`, `doc-twz-2019-06-22-radar-reflectors`, `doc-metabunk-2019-06-22-cube-in-sphere`, `doc-history-2019-04-25-navy-guidelines`, `doc-aerospaceamerica-2019-10-31-damn-things`, `doc-twz-2020-05-12-hazard-reports`, `doc-blackvault-2020-10-09-nyt-unreported`, `doc-twz-2021-04-15-rogoway-adversary-drones`, `doc-cbs-2021-05-16-60-minutes-ufo-transcript`, `doc-graves-2023-07-26-written-testimony`, `doc-house-2023-07-26-uap-hearing`, `doc-gallaudet-2024-11-13-written-statement`, `doc-debrief-2021-06-24-graves-atlantic`.

### OCR or transcription only (verified_ocr)

`doc-nsc-2020-10-08-foia-2020-nsc-345` (text layer, with the key pages checked on the image).

### Quoted elsewhere (secondary_only)

`doc-kean-2020-05-15-facebook-comment`.

### Located, not read

`doc-nyt-2020-05-14-navy-reports-describe`, `doc-politico-2019-04-23-navy-guidelines`, `doc-history-2019-05-31-unidentified-series`.

### Leads not yet made records

- The Wallops Island radiosonde soundings for the hazard-report dates (context layer).
- FAA NOTAM archive for W-72 and the VACAPES area, 2014-2015 (`cf-vb-notam`).
- A FOIA to the Naval Safety Center for Aviation Safety Awareness Program (ASAP) entries and to Strike Fighter Wing Atlantic for squadron safety files, 2014-2015 (`oq-vb-late-2014-report`).
- The 2015 fleet reporting message Gradisher mentions (`oq-vb-2015-guidance`).
- The War Zone's other 2019 pieces in the series (for example its Middle East deployment follow-up, TWZ 28453) and Live Science's 2019 summary of Graves on *Unidentified*.
- Local newspapers (the Virginian-Pilot, the Daily Press) for May 2019 coverage at Oceana, and any 2014-2015 local notice about range closures: noted as newspaper leads.

## 9. Timeline (hazard-report times as printed)

The full timeline, with sources and strengths, is in the event record. In brief: 27 Jun 2013 the contrail object passes a VFA-11 jet; 18 Nov and 18 Dec 2013 VFA-143's small white objects; 26 Mar 2014 VFA-106's silver object; 23, 24 and 27 Apr 2014 VFA-11's four objects, stationary track and balloon-like near mid-air; summer 2014 the testimony period begins after the radar upgrade; late 2014 (disputed) the cube-in-sphere near miss; January 2015 the Gimbal and Go Fast recordings and the safety-of-flight email; March 2015 the Roosevelt deploys; 18 Apr-30 May 2019 the Times's FOIA request and the Safety Center's "no records" answer; 23-25 Apr 2019 the Navy's statement on new guidance; 26 May 2019 the Times article; June 2019 the reflector-balloon and decoy hypotheses; October 2019 Aerospace America; 27 Apr 2020 the videos' formal release; 12-14 May 2020 the hazard reports published and the date shift; 9 Oct 2020 The Black Vault's FOIA file; April 2021 the adversary-drone argument; 16 May 2021 60 Minutes; 26 Jul 2023 the House hearing; 13 Nov 2024 Gallaudet's testimony.

## 10. Claims ledger and drift

See `claims_ledger` and `narrative_drift` in the event record and the narrative's comparison table. The largest drifts: the near-miss object goes from flying between two jets (2019) to sitting motionless at the entry point (2023); its date goes from late 2014 to June 2013 in the same newspaper; the speeds go from "hypersonic" to Mach 1, then Mach 1.1-1.2 and Mach 2 in a single day of testimony; and the sightings' span grows from nine months to "a couple years" to "2019, 2020, and beyond".

## 11. What this example adds to the design

- Vocabulary term `cube_in_sphere` (shape).
- A FOIA case file recorded as one document with a page map, cited page by page from each report it supports, with `verified_ocr` kept even where a page was checked on the image (the note says which).
- A compiler analysis (`ana-xenograph-2026-hazard-report-correspondence`) that lays out candidate matches between official reports and testimony without asserting any.
- An event that links sibling stubs (Gimbal, Go Fast) and a proceeding (the 2020 video release) through members and timeline entries rather than copying their records.

## Newspaper pages added, December 2026

A Star Tribune reprint of the New York Times story of 26 May 2019 (`doc-startribune-2019-05-28-navy-pilots-report`) was read.

Further pages read in a second pass:

Read on the page images.

- `doc-startribune-2019-05-28-navy-pilots-unexplained-objects`: the New York Times story as reprinted in the Star Tribune.
