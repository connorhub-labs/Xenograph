# Worked example: Dexter–Hillsdale, Michigan, March 1966

> **Narrative:** the chronology as the sources tell it, including how the stories shifted, is in [dexter-hillsdale-1966-narrative.md](dexter-hillsdale-1966-narrative.md).

The case behind the "swamp gas" explanation. Chosen because it exercises nearly every part of the design:

- two reports a day apart, part of a wider wave
- a witness publicly tied to the case (keep name) and many who are not (pseudonymize)
- an official explanation, given in public, that was widely ridiculed
- the explainer later disowning it (an analysis responding to his own analysis)
- an Air Force statement read into a congressional hearing (official analysis + documents)
- program-level consequences (House hearing → Condon study)

Everything marked `TBD` must come from the Blue Book case file or a computed context layer. Nothing here is filled in from memory.

> **Records are authoritative.** This write-up is the human-readable companion to the records in `data/` (event snapshot: `data/events/1966/dexter-hillsdale.yaml`). Where the two disagree, the records win. The YAML snippets below are the original design sketches (their `TBD` markers are historical; the committed records are complete or say `not_stated`); the committed records refine them as follows:
>
> - One Blue Book case file (`doc-bb-casefile-1966-southern-michigan`, Project 10073) replaces the per-site placeholders ~~`doc-bb-casefile-1966-03-20-dexter`~~ / `-03-21-hillsdale`.
> - The two-member ~~`lnk-dexter-hillsdale-wave`~~ is superseded by `lnk-se-michigan-march-1966-wave` (§8).
> - `doc-lsj-1966-TBD` is `doc-lsj-1966-willow-run-aircraft`.
> - Analysis A cites the Ann Arbor News of 28 Mar for the marsh-gas point, since the July report (`ana-hynek-1966-07-report`) is a separate, later analysis.
> - Witness accounts not in the §8 table are also records: the Chelsea police sighting (`rpt-1966-03-chelsea-police`, trip log p.52) and the Hillsdale child witness (`rpt-1966-03-hillsdale-child-witness`, AP p.87; pseudonymous IDs only).
> - The Milan date conflict has two more candidates from the Ann Arbor News of 25 Mar (caption: 16 Mar; body: 17 Mar); see §8.
> - Lima Twp. duration is recorded as conflicting ("2.5–3 h" vs. a ~05:30 departure, about 1 h 40 min).
> - Milan → Fort Custer bearing 282° is WNW on a 16-point compass (§7.4 said W).
> - People named in the press but not shown to be publicly tied to the case (e.g. the person reported in the AA News of 21 Mar as reporting at 8:30 p.m.) have pseudonymous IDs.
> - Verification "located" on analysis I is recorded as the claim value `unverified`.

---

## 1. What gets built

<!-- xenograph:counts evt-dexter-hillsdale-1966 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 16 | 2 Project Blue Book, 14 from other documents |
| Documents | 106 | 71 verified, 10 verified_ocr, 8 known_unlocated, 6 located, 6 sought, 5 secondary_only |
| People | 36 | 24 named (public role or publicly tied to the case), 9 groups, 3 pseudonymous individuals |
| Analyses | 26 | 19 different authors |
| Links | 5 |  |
| Context facts | 31 | astronomy 7, aviation 1, balloons 1, geography 10, satellites 5, topography 2, weather 5 |
| Conflicts | 15 | 13 open, 2 resolved_by_primary |
| Open questions | 18 |  |
| Timeline entries | 41 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

(The original plan was 2 reports, 5 people, 6 documents, 2 links, 6 analyses and ~6 context facts.)

---

## 2. Reports

```yaml
id: bluebook-1966-03-20-dexter
source: bluebook
source_ref: {document: doc-bb-casefile-1966-southern-michigan, pages: TBD}   # one file covers both sites
category: surface                 # lights reported near the ground in a swamp
observed:
  start: {as_written: "around 8:30 p.m.", value: 1966-03-20T20:30-05:00, precision: approx_quarter_hour, status: known, origin: normalized}
  duration: {status: TBD}
location:
  as_written: "swamp near the Mannor farm, northwest of Dexter, Michigan"
  lat: TBD
  lon: TBD
  precision: site
witnesses:
  count: {status: TBD}            # Mannor family plus responding officers; exact count from case file
  people: [person:frank-mannor, person:ronald-mannor]
  kind: [civilian, law_enforcement]
features:
  light:
    - {color: red, origin: source_text}
    - {color: blue, origin: source_text}
    - {color: white, origin: source_text}
  motion:
    - {term: disappearing_reappearing_reported, detail: "reappeared in a different part of the swamp", origin: source_text}
  sound: {status: TBD}
summary: >
  A family reported colored lights (red, then blue and white) in a swamp near
  their farmhouse. The lights were reported to disappear and reappear elsewhere
  in the swamp. Local police responded.
```

```yaml
id: bluebook-1966-03-21-hillsdale
source: bluebook
source_ref: {document: doc-bb-casefile-1966-southern-michigan, pages: TBD}
category: surface
observed:
  start: {as_written: TBD, value: 1966-03-21, precision: day, status: known}
location:
  as_written: "near the arboretum, Hillsdale College, Hillsdale, Michigan"
  precision: site
witnesses:
  count: {as_written: "more than 80 students", value: 80, precision: lower_bound, status: known, origin: press}
  people: [group:hillsdale-1966-students, person:william-van-horn]
  kind: [civilian, official]
summary: >
  Students at a women's dormitory reported glowing lights near a swampy area
  by the campus arboretum. The county civil defense director came to
  investigate and also reported observing lights.
```

---

## 3. People (privacy model in action)

```yaml
- id: person:frank-mannor
  display: Frank Mannor
  public: true
  basis: "Gave press interviews in 1966; publicly identified with the case."
- id: person:ronald-mannor
  display: Ronald Mannor
  public: true
  basis: "Named in 1966 press coverage alongside his father."
- id: group:hillsdale-1966-students
  display: "Hillsdale College students (80+)"
  public: false                    # individuals pseudonymized; names stay only in source files
- id: person:william-van-horn
  display: William Van Horn
  role: Hillsdale County civil defense director
  public: true
  basis: official_role
- id: person:j-allen-hynek
  display: J. Allen Hynek
  role: Scientific consultant, Project Blue Book
  public: true
  basis: official_role
```

---

## 4. Documents

```yaml
- id: doc-bb-casefile-1966-southern-michigan
  title: Project Blue Book case file, Project 10073, "Southern Michigan" (covers Dexter and Hillsdale)
  holder: NARA (Project Blue Book records)
  url: TBD   # mirror: ufoscans.com 1966-03-8671584-SOUTHERNMICHIGAN.pdf; NARA item reference still needed
- id: doc-hynek-1966-dexter-hillsdale-report
  title: Report on the Dexter-Hillsdale, Michigan UFO Sightings of 20-21 March 1966
  author: person:j-allen-hynek
  pages: 19
- id: doc-usaf-1966-statement-dexter-hillsdale
  title: Air Force Statement Regarding the UFO Sightings at Dexter, Mich., on March 20, 1966, and Hillsdale, Mich., on March 21, 1966
  author: {type: organization, name: U.S. Air Force}
  published_in: doc-hasc-1966-04-05-hearing
- id: doc-hasc-1966-04-05-hearing
  title: "Unidentified Flying Objects: Hearing by the Committee on Armed Services, House of Representatives (No. 55)"
  date: 1966-04-05
  url: https://www.govinfo.gov/content/pkg/CHRG-89hhrg50066O/pdf/CHRG-89hhrg50066O.pdf
- id: doc-ford-1966-ufo-press-releases
  title: Ford Press Releases - UFO, 1966 (Ford Congressional Papers, Box D9)
  holder: Gerald R. Ford Presidential Library
  url: https://www.fordlibrarymuseum.gov/library/document/0054/4525586.pdf
- id: doc-hynek-1972-ufo-experience
  title: "The UFO Experience: A Scientific Inquiry"
  author: person:j-allen-hynek
  date: 1972
```

---

## 5. Links

```yaml
id: lnk-dexter-hillsdale-wave
type: part_of_wave
members: [bluebook-1966-03-20-dexter, bluebook-1966-03-21-hillsdale]   # + other March 1966 SE Michigan reports as ingested
basis:
  - {kind: time_gap, detail: "1 day"}
  - {kind: distance, detail: "~50–60 mi (computed once coordinates are set)"}
  - {kind: description_similarity, detail: "colored glowing lights near swampy ground"}
method: manual
author: xenograph-maintainer
```

Deliberately **not** `possible_same_occurrence`: different nights, different places. (Superseded in the records by `lnk-se-michigan-march-1966-wave`, §8.)

---

## 6. Analyses (the core of the example)

**A. Hynek, March 1966: the original explanation**

```yaml
id: ana-hynek-1966-marsh-gas
about: [bluebook-1966-03-20-dexter, bluebook-1966-03-21-hillsdale]
kind: identification_hypothesis
title: Marsh gas proposed for some of the lights
author: person:j-allen-hynek
acting_for: {type: organization, name: Project Blue Book}
method: Field visit and witness interviews, followed by a press conference on 25 Mar 1966.
evidence_docs: [doc-hynek-1966-03-25-press-statement]   # known_unlocated; see source register
# His written report (cover letter 30 Jul 1966) is a separate, later analysis:
# ana-hynek-1966-07-report, "most likely cause" with stated objections (verified_ocr).
points:
  - claim: Lights in both cases were reported near swampy, low-lying ground.
    evidence: [{ref: bluebook-1966-03-20-dexter, field: location}, {ref: bluebook-1966-03-21-hillsdale, field: location}]
  - claim: Decaying vegetation in marshes was offered as a possible source of the lights.
    evidence: [{ref: doc-hynek-1966-dexter-hillsdale-report, pages: TBD}]
limitations: >
  Reported by contemporaries as offered for only some of the sightings,
  not all of them. Exact wording to be taken from the report.
```

**B. USAF statement to Congress**

```yaml
id: ana-usaf-1966-statement
about: [bluebook-1966-03-20-dexter, bluebook-1966-03-21-hillsdale]
kind: identification_hypothesis
author: {type: organization, name: U.S. Air Force}
method: Investigation by Hynek, Selfridge AFB personnel and the Blue Book office (per the statement).
evidence_docs: [doc-usaf-1966-statement-dexter-hillsdale]
points:                            # verified against the hearing record (govinfo), pp. 5993–5994
  - claim: Most observers reported silent glowing lights near the ground (red, yellow, blue-green); only two described an object, from at least 500 yards away.
    evidence: [{ref: doc-usaf-1966-statement-dexter-hillsdale, pages: "5993"}]
  - claim: The glows appeared in swamps; attributed to marsh gas, possibly phosphine from decaying vegetation, citing Minnaert.
    evidence: [{ref: doc-usaf-1966-statement-dexter-hillsdale, pages: "5993-5994"}]
  - claim: Glows vanishing when approached with lights suggests they were visible only to dark-adapted eyes.
    evidence: [{ref: doc-usaf-1966-statement-dexter-hillsdale, pages: "5994"}]
  - claim: Young men played pranks with flares in Hillsdale; the students' reporting is described as sincere.
    evidence: [{ref: doc-usaf-1966-statement-dexter-hillsdale, pages: "5993"}]
  - claim: The released Milan photo (taken March 17) shows time-exposure trails of the crescent Moon and Venus.
    about_also: [rpt-1966-03-16or17-milan]
    evidence: [{ref: doc-usaf-1966-statement-dexter-hillsdale, pages: "5993"}]
  - claim: The statement does not mention radar.
    evidence: [{ref: doc-usaf-1966-statement-dexter-hillsdale, pages: "5993-5994"}]
# Note: Hynek's own testimony at this hearing (pp. 6006–6008) does not mention marsh gas;
# marsh gas comes up in Secretary Brown's answer (p. 6005).
```

**C. Blue Book final evaluation**

```yaml
id: ana-bluebook-final-southern-michigan
about: [bluebook-1966-03-20-dexter, bluebook-1966-03-21-hillsdale]   # one record card covers both
kind: identification_hypothesis
author: {type: organization, name: Project Blue Book}
evaluation_as_written: "Other (MARSH GAS)"
record_card: {project_no: 10073, date_as_written: "Mid March 66", location_as_written: "Southern Michigan", source: "Multiple civilians"}
evidence_docs: [doc-bb-casefile-1966-southern-michigan]
verification: verified_ocr        # read from OCR of the scan; confirm against the page image
```

**G. Selfridge AFB teletype: an internal Air Force assessment that conflicts with the final verdict**

```yaml
id: ana-selfridge-1966-03-23-teletype
about: [bluebook-1966-03-20-dexter]
kind: corroboration
author: {type: organization, name: Selfridge AFB}
date: 1966-03-23
method: Relayed Deputy McFadden's account (teletype AF IN 6714).
points:
  - claim: The teletype's analysis line reads "believe this to be a factual report of an unidentified flying object."
    evidence: [{ref: doc-bb-casefile-1966-southern-michigan, item: "AF IN 6714"}]
verification: verified_ocr
```

**H. Van Horn report: a point-by-point rebuttal of Hynek**

```yaml
id: ana-vanhorn-1966-05-rebuttal
responds_to: [ana-hynek-1966-marsh-gas]
about: [bluebook-1966-03-21-hillsdale]
kind: reassessment
author: person:william-van-horn
acting_for: {type: organization, name: Hillsdale County Civil Defense}
date: 1966-05                     # sent to Rep. Hutchinson May 12; publicly issued mid/late May (press dates differ)
evidence_docs: [doc-vanhorn-1966-report]
points:
  - claim: It was too windy that night for marsh gas.               # per contemporary press
  - claim: The flare prank happened two days later, not on March 21.  # per contemporary press
  - claim: The area was a park connected to the college, not a marsh. # per contemporary press
  - claim: Lab analysis of soil and water reported elevated radiation and boron.  # secondary transcription only (CUFON, 1986)
verification: secondary_only      # original report not yet located
```

**I. Rep. Vivian: experimental research aircraft**

```yaml
id: ana-vivian-1966-research-craft
about: [bluebook-1966-03-20-dexter]
kind: identification_hypothesis
author: {type: person, name: Rep. Weston Vivian}
points:
  - claim: The objects may have been research aircraft, e.g. vertical-lift designs.
    evidence: [{ref: doc-aanews-1966-vivian-research-craft}]
verification: located             # Ann Arbor News article located at AADL; not yet read in full
```

**D. Hynek, 1972: responding to his own 1966 analysis**

```yaml
id: ana-hynek-1972-reassessment
responds_to: [ana-hynek-1966-marsh-gas]
about: [bluebook-1966-03-20-dexter, bluebook-1966-03-21-hillsdale]
kind: reassessment
author: person:j-allen-hynek
evidence_docs: [doc-hynek-1972-ufo-experience]
points:
  - claim: Hynek later expressed regret over the swamp-gas explanation.
    evidence: [{ref: doc-hynek-1972-ufo-experience, pages: TBD}]
    bearing: complicates          # complicates the analysis it responds to
```

**E. Alternative hypothesis: aircraft**

```yaml
id: ana-press-1966-willow-run-aircraft
about: [bluebook-1966-03-20-dexter]
kind: identification_hypothesis
author: {type: organization, name: Lansing State Journal}
points:
  - claim: The paper reported that aircraft stationed at the University of Michigan's Willow Run research complex resembled the objects described.
    evidence: [{ref: doc-lsj-1966-willow-run-aircraft}]
  - claim: Willow Run is ~24 mi ESE of the Mannor farm (computed; farm location approximate).
    evidence: [{ref: ctx-geo-dexter-willowrun}]
limitations: Needs the original article and any record of flights that night.
```

**F. Program-level: applies to every Blue Book record**

```yaml
id: ana-sab-1966-bluebook-review
scope: {source: bluebook}         # not attached to individual reports
kind: program_review
author: {type: organization, name: USAF Scientific Advisory Board Ad Hoc Committee to Review Project Blue Book}
date: 1966-03
evidence_docs: [doc-hasc-1966-04-05-hearing]   # attached to the hearing record
points:
  # points filled from the report (p. 5995) on 6 Dec 2026: well organized but thinly staffed;
  # no verified case clearly outside known science; university teams recommended.
  # See the record itself and evt-hasc-ufo-hearing-1966-04-05.
```

Shows up as context on every Blue Book case without being copied 12,000 times.

---

## 7. Context facts (computed 4 Dec 2026)

Facts only. Nothing here says what anything "was"; analyses may cite these rows. Times EST (UTC−5). Site coordinates for the Mannor farm and Lima Twp. are approximate (±2 mi), which changes sky positions by well under 0.1°.

### 7.1 Astronomy (Skyfield + JPL DE421; rise times include standard refraction, altitudes don't)

| When / where | Moon | Venus | Other |
|---|---|---|---|
| **Mar 14, 03:50–06:15**, Lima Twp. (start of police sighting) | Up the whole time, low in the SE, 8° → 20° altitude; **46% lit** | Rises 04:42 ESE; 15° by 06:15 | Sunrise 06:50; Moon had risen 02:42 |
| **Mar 16, pre-dawn**, Milan | Rises 04:23 SE; 13° by 06:15; **27% lit** crescent | Rises 04:39 ESE; 15° by 06:15 | Sunrise 06:45 |
| **Mar 17, 04:25**, Milan (reported sighting time, secondary sources) | **Below the horizon** (rises 05:03) | **Below the horizon** (rises 04:38, 13 min later) | No bright planets up |
| **Mar 17, ~05:00–06:43**, Milan ("just before sunrise", AF statement) | Rises 05:03 ESE; 9–12° in SE by 06:15–06:33; **19–20% lit** crescent | Rises 04:38 ESE; 13–18° in ESE–SE | Sunrise 06:43 |
| **Mar 20, 20:30–22:30**, Dexter | **1% lit** (new moon): no moonlight | Not up | Jupiter bright, high WSW → W |
| **Mar 21, 21:00–00:30**, Hillsdale | **0% lit** (new moon) | Not up | Jupiter W → WNW, setting |

What this does and doesn't settle:

- **Milan photo:** a waning crescent Moon and Venus were both rising low in the ESE–SE before sunrise on **both** March 16 and March 17. The Air Force's Moon-and-Venus identification is astronomically possible on either date, so the date conflict stays open.
- **Milan visual sighting:** at the 4:25 a.m. time given in later accounts for March 17, neither the Moon nor Venus had risen (Venus came up 13 minutes later, the Moon 38 minutes later). If that time is right, what the deputies first reported can't have been those two bodies. The margin for Venus is small and the time comes from secondary sources, so this hinges on finding the original report time. It's a separate question from what the photo shows.
- **Dexter and Hillsdale:** both nights were moonless, with Jupiter the brightest object in the western sky.

### 7.2 Weather (NOAA Integrated Surface Database, hourly)

**Limitation:** Selfridge AFB is the only station in this area with digitized 1966 hourly data in NOAA's database. It is **60 mi from Dexter and 104 mi from Hillsdale**, so it shows the regional pattern, not conditions at either site.

| When (EST) | Selfridge observation |
|---|---|
| Mar 14, 03:00–06:00 | Calm; near 30 °F; mostly clear |
| Mar 16, 05:00–07:00 | E wind ~10 mph; ~28 °F; **clear** |
| Mar 17, 04:00–07:00 | Calm to ~2 mph; ~30–33 °F; **mostly cloudy** (≈9/10 cover) |
| **Mar 20, 19:00–22:00** (Dexter) | SE wind **~5 mph**; **31–32 °F**; mostly clear |
| **Mar 21, 21:00–00:00** (Hillsdale) | ESE wind **~6–11 mph**; **41–43 °F**; **overcast** |

What this does and doesn't settle:

- The two nights were different at Selfridge: near-freezing, light wind and clear skies on March 20; milder, breezier and overcast on March 21.
- **Van Horn's "too windy" claim** can't be confirmed or refuted from a station 104 mi away. A moderate breeze is present regionally that night. Closer records are needed (below).
- **Near-freezing at Dexter** matches one of Hynek's own stated objections to marsh gas, but again, the station is 60 mi away.

**Closer records to find:** original Weather Bureau surface observation forms for Willow Run, Detroit City Airport, Jackson and Toledo (NCEI's scanned-image archive), and the Hillsdale cooperative observer's daily record. Van Horn said he used Weather Bureau records; identifying which station would make his claim directly testable.

### 7.3 Satellites (Echo 1 and Echo 2)

Source: Space-Track.org historical orbit records (gp_history), fetched 5 Dec 2026; raw records kept in the archive copy only (Space-Track terms). Predictions with Skyfield's SGP4. Passes listed if the satellite rose above 10°.

**Data limitation:** Space-Track has **no records for either satellite between late February and mid-April 1966**. Every prediction below comes from a record about a month away, so each was run twice: forward from the last February record and backward from the first April record. Where the two agree, the pass is reasonably well constrained; where they disagree, it's unresolved.

| When / where | Echo 2 | Echo 1 | Agreement |
|---|---|---|---|
| Mar 14, 03:30–06:30, Lima Twp. | No pass | No pass | Both runs agree |
| Mar 16, 03:00–07:00, Milan | No pass | No pass | Both runs agree |
| Mar 17, 03:30–06:45, Milan | Possibly 06:37, low in the ENE (21°), at sunrise | No pass | **Runs disagree:** unresolved |
| **Mar 20, 19:30–23:30, Dexter** | **~20:37–20:41**, nearly overhead (77–81°), sunlit in a dark sky; again ~22:26–22:31, low in the WNW (19°), sunlit | **~20:29–20:31**, high in the NNE (72–75°), sunlit; ~22:30 high in the SW, but in Earth's shadow (not visible) | Both runs agree within ~2–4 min |
| **Mar 21, 20:30–01:00, Hillsdale** | ~21:50–21:53, W (31°), sunlit | **~20:59–21:01**, nearly overhead (86–88°), sunlit; later passes in Earth's shadow | Both runs agree within ~2–3 min |

What this does and doesn't settle:

- **No Echo passes** during the March 14 police sighting or the March 16 Milan pre-dawn window. Echo is ruled out for those, within the limits of month-old orbit records.
- **Dexter:** both Echo satellites crossed high overhead, sunlit against a dark sky, within roughly 10 minutes of the reported start (sheriff's complaint received 20:35). That's a coincidence in time worth recording. Whether it bears on what the Mannors and the police reported (lights described near the ground in a swamp) is a question for analyses, not this layer.
- **Hillsdale:** Echo 1 passed nearly overhead at about 21:00, around when the students' watch began, and Echo 2 crossed the western sky about 50 minutes later. Same caveat.
- **Milan, March 17:** unresolved, and any pass would have been at sunrise in a bright sky.

**To tighten this:** look for other 1966 orbit sources covering March (e.g. Smithsonian Astrophysical Observatory Baker-Nunn tracking reports, or contemporary visibility predictions published in local newspapers, which often listed Echo pass times).

### 7.4 Geography (great-circle distances)

| From → to | Distance | Bearing |
|---|---|---|
| Mannor farm → Hillsdale College | 47 mi | SW (229°) |
| Mannor farm → Willow Run Airport | 24 mi | ESE (115°) |
| Mannor farm → Selfridge AFB | 60 mi | ENE (74°) |
| Milan → Willow Run Airport | 13 mi | NE (37°) |
| Milan → Fort Custer radar (approx) | 82 mi | WNW (282°) |
| Selfridge AFB → western Lake Erie (off Monroe) | 54 mi | SSW (204°) |
| Lima Twp. → western Lake Erie (off Monroe) | 44 mi | SE (124°) |

Method: scripts in `context/` (astronomy: Skyfield with DE421; weather: ISD-Lite station 725377-14804; satellites: SGP4 from Space-Track gp_history, forward and backward; distances: haversine). All reproducible.

---

## 8. The wider wave: independent reports

Contemporary police logs and press describe at least five more report clusters from the same week. Most are not Blue Book records. They come from a police complaint log and newspapers, so each becomes a report whose `source` is a **document** rather than a database.

| Report ID | When / where | Who | Source documents | Notes for ingest |
|---|---|---|---|---|
| `rpt-1966-03-14-lima-twp` | Mar 14, from ~3:50 a.m. for 2.5–3 h; Lima Twp., Washtenaw Co. | Deputies Bushroe & Foster (car 19); calls from Monroe Co., Livingston Co., Ypsilanti, Dexter, Sylvania OH | Washtenaw Sheriff complaint log No. 00967; Ann Arbor News 14 Mar 1966 | Multi-agency. Four objects in a line at one point. |
| `rpt-1966-03-14-selfridge` | Mar 14, ~4:56 a.m.; Selfridge AFB / Lake Erie | Selfridge AFB personnel (via sheriff's call) | Same log; Ann Arbor News 14 Mar 1966 | **Conflicting accounts**, see below |
| `rpt-1966-03-16or17-milan` | Mar 16 3–7 a.m. **or** Mar 17 4:25 a.m.; Milan | Deputy David Fitzpatrick, Sgt. Nuel Schneider | Press; Hillsdale Daily News 25 Mar 1966 (photo) | **Date conflict**; photographs exist |
| `rpt-1966-03-21-hillsdale-police` | Mar 21; Hillsdale | Officers Harold Hess & Jerry Wise | Press | Reported radio interference; three squad cars could not see the light from the road |
| `rpt-1966-03-24-holland` | Mar 24, 6:15 p.m.; Holland area | Two civilians | Press | ~200 ft altitude, crossing a highway |
| `rpt-1966-03-scio-huron-river` | Undated (printed 25 Mar); Huron River Dr near W. Delhi Rd, Scio Twp | One civilian | Press (AA News 25 Mar p.1) | Disc with an iridescent glow and red end lights over the river, under 40 yards away, rippling the water; blower-like noise as it rose. Deputies took Hynek to the spot |
| `rpt-1966-03-24-independence-twp` | Mar 24, just before midnight, ~1 h; Independence Twp, Oakland Co. | Deputies Fred Olsen, John R. Davis + residents | Press (Pontiac Press 25 Mar, staff) | Red, blue and white lights that hovered, changed colour, faded and reappeared, drifting NW; the paper says Selfridge tracked it on radar (no Air Force source yet) |
| `rpt-1966-03-26-independence-twp` | Mar 26, night; Independence Twp | Two deputies, two state troopers, a resident | Press (Pontiac Press 28 Mar, staff) | Red and green lights turning white, blinking, hovering with slight movement |
| `rpt-1966-03-30-avon-twp` | Mar 30, night; Avon Twp | A couple | Press (Pontiac Press 31 Mar, staff) | Football-shaped object with flashing red, green, white lights; later a red light from the Selfridge direction until ~4 a.m. |
| `rpt-1966-03-18-ann-arbor-southwest` | Mar 18 (inferred), ~8:30 p.m.; SW of Ann Arbor | A woman and three children | Press (Detroit Free Press 3 Apr) | One green-red light glowing off and on, zig-zagging |
| `rpt-1966-03-18-monroe-photo` | Mar 18, ~10:30–11:30 p.m.; Woodland Beach, Monroe area | A family (photographer a minor) | Press (Detroit News 23 Mar) | Four soundless red-and-white shapes bobbing for an hour; a time exposure the News couldn't judge |
| `rpt-1966-ypsilanti-bag` | Mar 1966; Ypsilanti | — | Press | Reported object identified as a dry-cleaning bag carrying lit candles |

**Enrichments to the two core reports** (as press-origin values, alongside whatever the case file says):

- Dexter: 12 law-enforcement witnesses and ~60 total; officers McFadden, Fitzpatrick, Hunawill, Chief Taylor and N. G. Lee present; one officer reported the object passing over his car; the Mannors described a football-shaped object with a textured surface, and a departure sound "like a ricocheting bullet".
- Hillsdale: "87 coeds" (New York Times, 23 Mar 1966) vs. "more than 80"; about 9 p.m.; watched for over three hours; Van Horn used binoculars.

### How they tie in

```yaml
# 1. Wave link grows to cover the whole week
id: lnk-se-michigan-march-1966-wave
type: part_of_wave
members: [rpt-1966-03-14-lima-twp, rpt-1966-03-14-selfridge, rpt-1966-03-16or17-milan,
          bluebook-1966-03-20-dexter, bluebook-1966-03-21-hillsdale,
          rpt-1966-03-21-hillsdale-police, rpt-1966-03-24-holland, rpt-1966-ypsilanti-bag]
basis: [{kind: time_window, detail: "Mar 14–24, 1966"}, {kind: region, detail: "SE Michigan / NW Ohio"}]

# 2. Same occurrence, different observers
id: lnk-lima-selfridge
type: possible_same_occurrence
members: [rpt-1966-03-14-lima-twp, rpt-1966-03-14-selfridge]
basis: [{kind: time_overlap, detail: "Selfridge called during the Lima Twp. sighting"}]

id: lnk-hillsdale-students-police
type: possible_same_occurrence
members: [bluebook-1966-03-21-hillsdale, rpt-1966-03-21-hillsdale-police]

# 3. Same witness across reports (officials, so named)
id: lnk-fitzpatrick
type: same_witness
members: [rpt-1966-03-16or17-milan, bluebook-1966-03-20-dexter]
person: person:david-fitzpatrick
```

### The two conflicts, and how the schema holds them

**Milan date.** Traced to primary documents (hunt of 4 Dec 2026). March 17 appears in the Air Force statement to Congress and in the Ann Arbor News of March 28. March 16 appears in a March 25 letter to Maj. Quintanilla inside the Blue Book case file, which argues the photo shows Venus and the Moon. Both stay:

```yaml
observed:
  start:
    status: conflicting
    candidates:
      - {value: 1966-03-17, time_as_written: "just before sunrise", origin: source_text, ref: doc-usaf-1966-statement-dexter-hillsdale, pages: "5993", verification: verified}
      - {value: 1966-03-17, time_as_written: "early on the morning of", origin: press, ref: doc-aanews-1966-03-28-sightings-continue, verification: verified}
      - {value: 1966-03-16, origin: source_text, ref: doc-bb-letter-1966-03-25-mtvernon-quintanilla, verification: verified_ocr}
      - {value: 1966-03-17, time_as_written: "early in the morning", origin: source_text, ref: doc-bb-trip-log-1966-03, pages: "case file p.52", verification: verified}
      - {value: 1966-03-16, origin: press, ref: doc-dailynews-1966-03-27-spotters-insist, pages: "case file p.162 (UPI caption)", verification: verified}
      - {value: 1966-03-16, time_as_written: "left at 5:30 a.m., right 45 min later", origin: press, ref: doc-aanews-1966-03-25-saucer-pictures-intrigue-nation, note: caption, verification: verified}
      - {value: 1966-03-17, time_as_written: "early on the morning of March 17", origin: press, ref: doc-aanews-1966-03-25-saucer-pictures-intrigue-nation, note: article body, verification: verified}
      - {value: 1966-03-17T04:25-05:00, origin: secondary, ref_status: not_identified, verification: secondary_only}
```

The investigators' trip log also describes the photo: the crescent Moon "low on the eastern horizon and rising", with Venus "a little to the left and slightly higher than the moon". Computed for Milan (§14a), that fits 17 March (Venus ~10° left, 4–6° higher, Moon just rising) better than 16 March (Venus ~20° left and level with or below the Moon until ~5:45 a.m.). This is evidence about the photo, not proof of the date: the photo itself still has to be read from a clean copy.

**Selfridge radar.** The same-day Ann Arbor News says Selfridge observers *saw* the objects but could *not* pick them up on radar. A later compilation of the sheriff's log quotes the base as having "some objects over Lake Erie" and adds the bracketed words "[presumably on radar]". That bracket is a later compiler's interpretation, not the log. So:

- the report records `sensors: {radar: conflicting}` with both documents cited
- the "[presumably on radar]" reading becomes its own **analysis** authored by the compiler, not a fact in the report
- **open until the original log is read.** The same-day newspaper (verified) says no radar contact. If the log itself mentions radar, the conflict is real; if it doesn't, the radar claim was introduced by the compiler.

### Analyses this adds

- **Hynek on the Milan photos:** he attributed Fitzpatrick's photos to the Moon and Venus (identification hypothesis on `rpt-1966-03-16or17-milan`; checked against the astronomy context layer).
- **Ypsilanti:** the dry-cleaning-bag identification, a contemporary identification hypothesis. It belongs in the archive just as much as the unexplained cases.
- **Hynek's press conference, 25 March 1966:** now its own proceeding record, `evt-hynek-press-conference-1966-03-25` (Blue Book phone log: scheduled 1 p.m. at the Detroit Press Club, earlier planned for Selfridge; UPI: he read the statement to the Pentagon "as a courtesy"; the statement text is still not located).
- **House Armed Services hearing, 5 April 1966:** now its own proceeding record, `evt-hasc-ufo-hearing-1966-04-05` (full text read: Brown's statement, the O'Brien committee report, Hynek's call for a civilian panel, and Hynek in questioning calling the Michigan sightings "a localized phenomenon" in "the swamp area", p. 6071).
- **Hynek 1968:** told the House Science and Astronautics symposium (29 July 1968, p. 14) that his "swamp gas record" showed he wasn't a flying-saucer believer (another `responds_to` on the 1966 analysis; the symposium is its own record, `evt-house-ufo-symposium-1968-07-29`).

---

## 9. Source register (hunt 1, 4 Dec 2026)

Statuses follow SOURCING.md. `verified_ocr` = read via OCR of a scan; confirm wording against the page image before quoting.

### Verified (read)

| Document | Where | What it settled |
|---|---|---|
| Blue Book case file, Project 10073 "Southern Michigan" (~172 pp scan) | ufoscans.com mirror of NARA microfilm (`1966-03-8671584-SOUTHERNMICHIGAN.pdf`) | **verified_ocr.** Record card: "Other (MARSH GAS)". Dexter complaint received 8:35 p.m. 20 Mar. Contains Hynek report, Selfridge teletype, sheriff complaint, Milan-photo letter. Hillsdale photo identified as a blimp. Need the matching NARA catalog / T1206 roll reference. |
| Hynek, *Report on the Dexter-Hillsdale, Michigan UFO Sightings of 20-21 March 1966* | Inside the case file | **verified_ocr.** Cover letter dated **30 July 1966** (not March). Calls marsh gas "the most likely cause" but not certain; lists objections to his own theory. |
| Selfridge AFB teletype AF IN 6714, 23 Mar 1966 | Inside the case file | **verified_ocr.** Assessed McFadden's account as a factual UFO report (analysis G). |
| Letter, Mount Vernon NY to Maj. Quintanilla, 25 Mar 1966 | Inside the case file | **verified_ocr.** Dates the Milan photo to March 16 (Milan conflict). |
| Air Force statement on Dexter and Hillsdale, in HASC hearing No. 55, 5 Apr 1966 | govinfo.gov CHRG-89hhrg50066O, pp. 5993–5994 | **verified.** Marsh gas/phosphine, flare pranks, Milan photo 17 Mar = Moon + Venus, no radar mention. Hynek's own testimony there does not mention marsh gas. |
| Ann Arbor News, 14 Mar 1966, "Strange Flying Objects Sighted" | AADL Old News (OCR + scan) | **verified.** Selfridge observers saw objects, no radar contact; no government aircraft in the area. |
| Ann Arbor News, 28 Mar 1966, "Sightings of UFOs Continue" | AADL Old News | **verified.** Fitzpatrick photos taken early 17 Mar; Hynek's Moon/Venus view; Willow Run and Fort Custer radar saw nothing during later Milan sightings; Selfridge denied scrambling jets. |
| UPI, "Scores See Eerie UFO Make Landing" + Frank Mannor, "Eyewitness Watches It Whoof Off", 21 Mar 1966 | Oakland Tribune pp.1, 5 (Newspapers.com images 354633115, 354633131, paywalled) | **verified** (page images). First-day wire coverage: "at least 60 persons … Twelve witnesses were policemen" (the earliest 60); four lights in a quarter-circle over one on the ground; Selfridge: not on radar. Mannor's own account: outside **about 7:30 p.m.** (an hour before the 8:30 report), streak stopped over the treetops; to within ~500 yd; blue rear light, white front light, halos, car-length, "grayish yellow, like coral rock — pitted", fog underneath; lights out when his son spoke, then a "whoofing" sound. Chief Taylor watched from the Mannors' knoll over a 300-acre swamp. |
| UPI, "Air Force Dispatches UFO Prober / Dean, 87 Coeds Watch Eerie Object", filed 22 Mar, printed 23 Mar 1966 | Rockford Morning Star p.A5 (Newspapers.com image 1289336119, paywalled) | **verified** (page image). The assistant dean (= housemother) had the coeds take notes for four hours; lights dimmed when police cars came; shape outlined by **lightning** (supports the thunderstorm report); "dodged an airport beacon light". Dexter given as "more than **50** persons, including 12 policemen" (the wire used 40, 50 and 60). **Hynek already at Selfridge and at the Mannor farm by Tuesday 22 Mar** (new candidate for cf-hynek-arrival). |
| AP, "Flying Objects Sighted, Selfridge AFB Confirms", 14 Mar 1966 | Saginaw News p.11 (Newspapers.com image 1109181459, paywalled) | **verified** (page image). Same-day account of the Lima Twp. sighting: Bushroe and Foster, red-green object; second at ~4 a.m., four flew NW at ~5:30 (bears on cf-lima-duration); Selfridge saw them but **no radar contact** — yet the headline says "Selfridge AFB Confirms". |
| Frank Hand, "UFOs in Michigan Are Identified, But They're Top Secret", Lansing State Journal, 22 Mar 1966 | p.A-2 (Newspapers.com image 208342471, paywalled) | **verified** (page image). The Willow Run theory's source: an inference from a **1964** Grand Ledge case traced to a UM infra-red test plane with a whining generator; no 1966 flight named. Reprints the Severance drawing. |
| UPI Telephoto, "UFOs Are JOKEs", 21 Feb **1967** | Indianapolis News p.5 (Newspapers.com image 311737925, paywalled) | **verified** (page image). The Ypsilanti candle-and-dry-cleaning-bag "UFO", caught by EMU police, is from **February 1967**, not March 1966: a later retelling folded it into the wave. Logged as cf-ypsilanti-bag-date. |
| AP, "Two More 'Saucers' Are Seen / Flares Found Near College", 24 Mar 1966 | Herald-Press (St. Joseph) p.1 (Newspapers.com image 365053561, paywalled) | **verified** (page image). Wednesday-night (23 Mar, 9–9:30 p.m.) reports incl. the 12-year-old (not named): two objects, one football-shaped; "strong wind and snow flurries". Van Horn reports **flare remains near the college** (bears on cf-flare-prank-date). Likely the same AP story as the case-file clipping "3 UFOs Explained; Find Flares" (p.87). |
| UPI, "'Saucer' at Hillsdale: Flying Object Sightings Continue", 22 Mar 1966 | Kalamazoo Gazette p.32 (Newspapers.com image 1147199478, paywalled) | **verified** (page image). Earliest wire account of Hillsdale: 87 coeds + housemother; Van Horn watched by binoculars ~3 h from a 2nd-floor window, left ~1:30 a.m.; wavering orange/red/white lights hovering over the swamp 1,000–1,500 yd away; **thunderstorms** during the watch (conflicts with the Selfridge record); 3 squad cars couldn't see it from the road; the coeds said it kept stopping short of **the glow of a nearby airport beacon**; Van Horn saw three objects on Fri 18 Mar. |
| UPI, "Hillsdale Official Blasts Air Force Saucer Probe", 16 May 1966 | Detroit News p.3-A (Newspapers.com image 1382556769, paywalled) | **verified** (page image). Van Horn issues his 24-page report "today" (16 May): sighting by himself and **17** co-eds (vs 87 in March); radiation the day after and boron, tested by two teenage amateur chemists (minors, not named); wind tables + temperature charts against marsh gas; Hynek's probe 2 h 45 min, never visited the site; "convex surface between lights". Hynek still backs marsh gas. Carries the windmill photo, dated July 1965 (§14b). |
| AP, "Deputy's Photo Spurs New Flying Saucer Flurry", 25 Mar 1966 | Daily Oklahoman p.1 (Newspapers.com image 451537620, paywalled) | **verified** (page image). Clean wirephoto of a Milan photo (§14b); 5:30 a.m., Minox model B; Holland-area couple's sighting. |
| Ann Arbor News, 22 Mar 1966, "U.S. Asked To Probe 'Saucers'" | Newspapers.com image 1178932246 (not in AADL) | **verified** (page image). Vivian's inquiry; CD director Miller and State Police join; Mannor: red and green lights ~500 yd off; Det. Kerr's Geiger counter found nothing; Harvey combines reports from deputies who saw objects "last Wednesday night" (= pre-dawn 17 Mar, likely the root of the 16 March dates) and 14 Mar, and a rumored film = deputies' pictures sent to New York; **thunder, lightning and drenching rain** at the farm on the night of 21 Mar; Van Horn, binoculars 3 h, ~1,000 yd; AF calling in Hynek "today" (22 Mar). Caption calls Ronald Mannor a "teen-age son" (age to confirm). |
| Ann Arbor News, 17 Mar 1966, "Spotted Again By Police: 'Flying Saucers' Return" | Newspapers.com image 1178931560 (full Ann Arbor News run, publication 42177; not in the AADL selection) | **verified** (page image). **Same-day report of Milan:** "today at 4 a.m." deputies at an accident on US-12 near Dell Rd saw three objects (two in formation; green and white lights); Schneider and Fitzpatrick at Arkona and Carpenter Rds north of Milan saw one "like a child's top", yellow-green top, bright red bottom, hovering and bobbing, climbing away after 6:30 a.m. over US-23/I-94; Milan village police verified; Willow Run tower and Fort Custer radar saw nothing. **Settles 17 March** (cf-milan-date resolved). |
| Ann Arbor News, 25 Mar 1966, "Deputy Recounts 'Saucer' Filming" | AADL Old News (`aa_news_19660325-deputy_recounts`, scan only, open access) | **verified** (page scan). **Fitzpatrick's own account of Milan:** he and Sgt. Schneider were on US-12 ~3 mi east of Saline, waiting for a wrecker, when Milan police radioed "about 4:25 a.m. on March 17"; drove south to Arkona Rd ~½ mi west of US-23 (York Twp); one object hovering, two diving; about a dozen exposures, the first ~10 min at f/3.5, a ~12-min one at dawn; shape like a child's top, blue-green light on top, yellowish-white lights along it; last seen ~7:05 a.m. climbing over US-23/I-94; Saline and Milan police and two troopers from the Erie post also watched. **The primary source for 4:25 a.m. and 17 March.** |
| Ann Arbor News, 24 Mar 1966, "Pranksters Busy After UFO Talk" (Treml) | AADL Old News (scan + OCR) | **verified.** Hynek walked the Mannor swamp on the afternoon of 23 Mar; the deputies' time for the Mannor sighting is 8:30 p.m.; vandalism and crank calls at the farm; teenagers (minors, not named) planted a foil "saucer" in Northfield Twp on 23 Mar; Van Horn and helpers "tracked pranksters last night" (23 Mar) with flares near the college, and says what he saw on 21 Mar was not marsh gas; Schneider flying to New York for TV; 20+ taped statements. |
| Ann Arbor News, 23 Mar 1966, "Vivian Says 'Saucers' May Be Research Craft" | AADL Old News (OCR) | **verified.** Vivian names turbine helicopters, vertical-lift aircraft, flying platforms; no service admits testing. **Hynek interviewed about a dozen people, deputies included, on 22 Mar**, expected at Hillsdale 23 Mar. New report by a 12-year-old in Bridgewater Twp the night of 22 Mar (not named). |
| Ann Arbor News, 26 Mar 1966, "Findings On 'Saucers' Draw Sharp Reactions" (Treml) | AADL Old News (scan only) | **verified.** Press conference "yesterday afternoon", 60+ reporters, Detroit Press Club; Milan photos "early on the morning of March 17", 10- and 12-min exposures = Moon + Venus (paper notes other stars aren't streaked); youths "playing with flares" at Hillsdale. Harvey: Hynek called in four days earlier, and got a call from Washington Thursday night (24 Mar) to make a statement. Van Horn: binoculars for more than three hours, "no flares involved". Ferguson (Hillsdale College): "a whitewash". Four new reports that night incl. 40 Concordia College students at 8:30 p.m. |
| Ann Arbor News, 26 Mar 1966, "Congressional Probe of UFO Reports Asked" | AADL Old News (scan only) | **verified.** Ford proposes hearings with executive-branch officials and witnesses. |
| Ann Arbor News, 29 Mar 1966, "'Saucer' Sightings Persist Unabated" | AADL Old News (scan only) | **verified.** 50+ new reports overnight 28–29 Mar (16 in Washtenaw), incl. county and city officers watching a light from the County Jail for 75+ min from ~1:45 a.m.; Mannor rejects swamp gas (seen it in four southern states); Hunawill: on the Mannor night an object hovered over his car parked near the Mannors' road (1983 says Quigley-Brand); Harvey orders patrols not to chase reports. |
| Ann Arbor News, 4 Apr 1966, "'U' Professor Now Attributes UFO He Saw To Marsh Gas" | AADL Old News (scan + OCR) | **verified.** A UM research associate's crimson light near the VA Hospital (night of 25 Mar), now attributed by him to marsh gas. |
| Ann Arbor News, 6 Apr 1966, "Air Force May Expand Investigation Of UFOs" | AADL Old News (scan only) | **verified.** Brown to HASC (5 Apr): outside scientific group possible. Sheriff's spokesman: Hynek came with one corporal and one private; "three days" in the county (vs four, 13 Dec). Sheriff holds a 1960 press photo of the A.V. Roe saucer-shaped aircraft. |
| Ann Arbor News, 3 Jun 1966, "UFO Sightings Called 'Misinterpretations'" | AADL Old News (scan only) | **verified.** Col. Covell to Vivian: the swamp-gas evaluation "applied only to Hillsdale and Dexter"; lights only seemed intense to dark-adapted eyes (the Hillsdale women kept rooms dark); swamp gas = cold luminescence that goes out and reappears. |
| Ann Arbor News, 13 Dec 1966, "Hynek Calls News Session 'A Circus' (He's Right!)" (Treml) | AADL Old News (clipping scan) | **verified.** The 25 Mar conference an hour late and chaotic; Hynek with a single AF corporal; "a four-day visit". |
| Ann Arbor News, 23 Mar 1966, "'U' Scientists Suggest 'Saucer' Explanations" | Newspapers.com image 1178932372 (paywalled) | **verified** (page image). Bidelman: aurora reflecting off the Peach Mountain radio telescope; zoologist George W. Saunders: will-o'-the-wisps for Hillsdale (analysis `ana-saunders-1966-will-o-wisp`). |
| Ann Arbor News, 25 Mar 1966, p.1 (AP "'Saucers' Are Labeled Marsh Gas" + "Saucer Pictures Intrigue Nation") | Newspapers.com image 1178933002 | **verified** (page image). Hynek "cannot prove in a court of law"; photos 17 Mar near Milan (the photo caption says 16 Mar); a Scio Twp man's disc over the Huron River (`rpt-1966-03-scio-huron-river`); Detective Kerr on call; troopers' light between Ann Arbor and Jackson. |
| Ann Arbor News, 24 and 29 Mar 1966, editorials (+ 29 Mar letters) | Newspapers.com images 1178932711, 1178933690 | **verified** (page images). Context: national attention; a letter's crimson light on Fuller Rd near the VA Hospital (about 25 Mar), the same light as the 4 Apr "'U' Professor" story. |
| Ann Arbor News, 30 and 31 Mar 1966 (AP/UPI round-ups) | Newspapers.com images 1178933920, 1178934484 | **verified** (page images). Air Force denies suppressing reports (646 of 10,147 unexplained); Ford's probe request moves between committees; McNamara: no flying saucers. 31 Mar says Hynek's initial report put Hillsdale down to pranksters because flares were found (drift, §13). |
| Ann Arbor News, 4, 9, 18, 23 Apr 1966 (local follow-on reports) | Newspapers.com images 1178510735, 1178511695, 1178512744, 1178513548 | **verified** (page images). Superior Twp light (3 Apr), Frankfort report and more pranksters at the Mannor farm (9 Apr), Portage County chase (wire), Garden City group over Ann Arbor (23 Apr). Context only. |
| Ann Arbor News, 12–13 Apr 1966 (Hynek study call; Hazel Losh) | Newspapers.com images 1178512019, 1178512155 | **verified** (page images). Hynek wants a quiet scientific study, ~20 cases he can't explain; Losh: Arcturus, Vega, Venus (`ana-losh-1966-bright-stars`). |
| Ann Arbor News, 16 May 1966, AP "Report Backs Belief In UFOs" | Newspapers.com image 1178466860 | **verified** (page image, key lines rechecked). AP agrees with UPI: Van Horn and **17** girls watched; Hynek spent two hours and 45 minutes and "never stepped his foot into" the area; Cambria photo July 1965. |
| Ann Arbor News, 21 May 1966, Treml, "UFO Publication Editor Raps Official Reports" | Newspapers.com image 1178467954 | **verified** (page image). James Moseley (Saucer News) accepts Moon + Venus for the photos but disputes marsh gas for the Mannors (`ana-moseley-1966-05-critique`). |
| Ann Arbor News, 1–7 Apr 1966 (House committee plans, Ford's reply to critics, letters) | Newspapers.com images 1178510491, 1178510590, 1178510740, 1178511310 | **verified** (page images). Context: two House committees plan studies; Vivian fears a "circus"; readers' letters. Remaining "flying objects" hits Apr–May were syndicated cartoons, ads and TV listings. |
| CBS Reports, "UFO: Friend, Foe or Fantasy?", 10 May 1966 | Ann Arbor News TV listing (image 1178466156) | **located.** Network documentary; its treatment of Michigan not yet checked. |
| Detroit Free Press, 3 Apr 1966, Treloar & Serrin, "'This Thing Like a Ball of Fire'... Just Gas?" | Newspapers.com image 97787084 | **verified** (page image). Map of 12 Washtenaw sightings; quotes the sheriff's 14 Mar reports 3:50–5:30 a.m. (no radar mentioned); Hunawill and his wife watching four objects over the farm on the 20th; Mannor's "ball of fire"; Hynek "may have said something facetious"; Detroit Air Defense Sector: no unusual radar sightings; FAA flight plans for 1,142 aircraft one night. Gives "Robert" Bushroe. |
| Detroit Free Press, 26 Mar 1966, Hansen, "Those Saucers? Just Marsh Gas, Expert Finds" | Newspapers.com images 97737700, 97737797 | **verified** (front page image). Press Club conference; photo dated 17 Mar; **Hynek denies a Selfridge radar contact near Milford on 24 Mar** (`cf-independence-radar`); Van Horn says Hynek never went into the swamp. |
| Detroit News, 21 Mar 1966, p.6-A, "Washtenaw 'Spaceships'? Objects Elude Pursuers" | Newspapers.com image 1382620956 | **verified** (page image). Mannor first saw lights at **7:30 p.m.**; Taylor and Lee arrive shortly after 9; Deputy "BuFord" Bushroe's 11:15 p.m. five-mile chase (`cf-bushroe-first-name`). Front page not yet read. |
| Detroit News, 25 Mar 1966, p.1-A, "Radar Picks Up 'Something' as Sky Phantoms Return" | Newspapers.com image 1382624194 | **verified** (page image). Source of the radar story: Oakland County deputies say Selfridge officers told them they had "something on the radar" near Milford about midnight but wouldn't say if it was identified (`cf-independence-radar`). Washtenaw deputies and Hynek watched a light near Delhi 45 min after an 8:30 p.m. call on 24 Mar (probably the Scio Twp river report's night). |
| The Blade (Toledo), 25 Mar 1966, p.3 | Newspapers.com image 1208902561 | **verified** (page image). Adrian College astronomer Robert Victor: Milan photo = Moon + Venus (`ana-victor-1966-milan-photo`); the department photographer says Fitzpatrick told him he used the Moon as a reference point; Chicago Daily News: Hynek, before the conference, convinced there was "a light of some sort" in the swamp; Lucas County, Ohio deputies' midnight sighting 24 Mar (airport radar saw nothing). |
| The Monroe Evening News, 23 & 25 Mar 1966, p.1 | Newspapers.com images 1281309066, 1281309835 | **verified** (page images). Grand Beach family's 18 and 24 Mar sightings (`rpt-1966-03-18-monroe-photo`); AP: the Oakland sheriff's dispatcher quoted Selfridge as having the object on radar but unable to identify it. Flint Journal 21 Mar p.1 (image 1102744870) located, probably the UPI story; not read. |
| Detroit News, 14 & 23 Mar; Lansing State Journal, 26 Mar | Newspapers.com images 1383565863, 1382621894, 208559546 | **verified** (read in a delegated pass). AP 14 Mar: ~3:30–5:30 a.m., Howell patrolman put them at 10,000 ft+; 23 Mar staff: Monroe-area photo (`rpt-1966-03-18-monroe-photo`), Van Horn "some type of vehicle", ~20 ft; LSJ all wire. |
| Ann Arbor News, 21 Apr 1966, "Area UFO Followed By Trouble" | AADL Old News (OCR) | **verified.** Harassment of the Mannors; shotguns; shape now "pyramid-shaped" with red, blue, white lights (drift, §13). |
| Ann Arbor News, 17 Feb 1983, "Dexter Man's Passing Recalls UFO Sighting" (Treml) | AADL Old News (OCR) | **verified.** ~8:30 p.m.; brown "quilted" sphere-like object; Hunawill at Quigley-Brand; errors vs 1966: Hillsdale "70 miles", binoculars "more than an hour", press conference "March 26" (§13). |
| Ann Arbor News, 31 Mar 1966, "Saucer Theories Swamping Sheriff's Office"; 17 Feb 1967, "Flying Objects Reported" | AADL Old News (OCR) | **verified.** Context only: theories mailed in (flares on balloons, kites, a fraternity "spaceport"); a separate Feb 1967 flap at EMU with lighted balloons, the setting of the candle-bag photo. |
| The Michigan Daily, 22–30 Mar 1966 (6 items: Heffer 22 Mar; news briefs 23, 27, 30 Mar; Glebe 24 Mar; AP 26 Mar) | Bentley Historical Library, Michigan Daily Digital Archives (free, OCR) | **verified** (OCR). 22 Mar: students drove to the farm, one fiddled in the swamp; Harvey found no burnt or flattened grass and nothing on a Geiger counter; similar Dexter-area sightings "the previous Tuesday and Thursday" (15, 17 Mar); a report near the same spot over five years earlier; Hunawill: object ~1,000 ft above his car, joined by four others. 23 Mar: Vivian spoke with Harvey Monday night (21 Mar); AF said on 22 Mar it was calling in Hynek. 24 Mar: Prof. Bidelman's Peach Mountain radio-telescope reflection idea (`ana-bidelman-1966-radio-telescope`); Det. Capt. Rosenau's balloons-with-railroad-flares idea (`ana-rosenau-1966-balloon-flares`); Hynek HQ at Selfridge "yesterday" (23 Mar, vs UPI's 22 Mar). 26 Mar (AP): Hynek interviewed "almost a week"; study limited to the two mass sightings. 27 Mar: the Fuller Rd light of 25 Mar (Grenier). |
| The Pontiac Press, 14 Mar – 31 May 1966 | Oakland University, OUR@Oakland (free issue PDFs; text kept in the archive copy) | **verified_ocr** (text layer). Nearly all wire; staff stories on Oakland County sightings 25, 28, 31 Mar (`rpt-1966-03-24-independence-twp`, `-26-`, `rpt-1966-03-30-avon-twp`). 25 Mar: first claim in the wave of a Selfridge radar track (Independence Twp, 24 Mar); same page dates the Milan photo 16 Mar and gives Mannor as 46 (47 elsewhere). 26 Mar AP: Van Horn says no flares were involved; Mrs. Mannor says Hynek is "all wrong". 16 May AP: 17 girls. |
| Ford press releases and letters, Mar–Oct 1966 | Ford Library, Box D9 | **verified.** 28 Mar release calls swamp gas "flippant" and requests hearings; cites UPI report of 40 witnesses incl. 12 police. |

### Located (exact copy known, not yet read in full)

| Document | Where | Next step |
|---|---|---|
| Ann Arbor News, 21 Mar 1966, "Landing of 'Saucer' Reported" | AADL Old News; clipping also in the case file p.89 | **verified** (page image read). Wagner reported at 8:30 p.m.; landing at Quigley & Brand Rds; brown, "quilted", flat bottom, cone top; Severance drawing. Spelling variant **"Manner"** for Mannor (alias). |
| Blue Book trip reports, TSgt David N. Moody and A3C William Elmer, 23–25 Mar 1966 | Case file pp.52–55 | **verified** (p.52 page image; pp.53–55 OCR). Team reached Ypsilanti ~23:30 on 23 Mar. 24 Mar: UM infra-red lab at Willow Run no night missions for two months; Conductron no night activity 20–22 Mar (counter to the Willow Run idea, `ana-bb-investigators-1966-willow-run-check`); McFadden: ~8:30 p.m. to 12:05, light ~¾ mile off, "size of the back end of a truck"; Hynek had already interviewed him, missed a 12:40 meeting, met them at Chelsea 16:15; Chelsea officers' sighting was **Sunday night (20 Mar)**, judged an aircraft ("jet w/ afterburner?"); swamp glow "generally agreed" marsh gas; Milan photos "taken on 17 March 1966". Left 11:00 on 25 Mar. Hynek's own report: walked the deputies' path "Wednesday, 23 March" with Fitzpatrick and Airman Kelley. |
| Daily News, ~27 Mar 1966, "UFO Spotters Insist 'Saucer's' Not Gas" | Case file p.162 | **verified** (caption). UPI wirephoto of the Milan photo, captioned 16 Mar; photo unreadable in this copy. |
| AP, "3 UFOs Explained; Find Flares" (Hillsdale) | Case file p.87 | **verified.** Child witness's drawing (made by her mother); flare remains near Hillsdale College per Van Horn. |
| H. Res. 866 (Hutchinson), 24 May 1966, plus clipping on Van Horn's report | Ford Library digital collections | Retry fetch (failed); confirm report dates. |
| *Symposium on Unidentified Flying Objects*, House Science & Astronautics, 29 Jul 1968 | govinfo.gov CHRG-90hhrg97818 | **verified** (full text, 6 Dec 2026). Swamp-gas remark p. 14; Hynek spoke "as a private citizen" (p. 3). See `evt-house-ufo-symposium-1968-07-29`. |
| Hynek, *The UFO Experience* (Regnery, 1972) | Library holdings (WorldCat; Smithsonian, MSU) | Borrow or check Internet Archive lending; find the swamp-gas passage + page. |
| Hillsdale Daily News, 25 Mar 1966 (AP: Fitzpatrick photo) | Transcription on patrickgross.org | Find a scan (Hillsdale library / newspapers.com) to verify the transcription. |
| NARA catalog entry for Project 10073 case file | NARA Case Files series (NAID 595466 / sanitized 597821) | Get the catalog / roll reference so the citation points at NARA, not a mirror. |

### Known to exist, not yet located

| Document | Known from | Where to look next |
|---|---|---|
| Washtenaw Sheriff complaint log No. 00967 (14 Mar 1966) | FUFOR/NICAP reproductions with bracketed insertions | Check whether Blue Book has a separate 14 Mar file; Bentley Historical Library; AADL; public-records request to Washtenaw County Sheriff |
| Van Horn's 24-page report (May 1966) incl. lab results | Contemporary press; CUFON 1986 transcription | Hillsdale County Historical Society; Rep. Hutchinson's papers; CUFOS archives |
| Hynek's 25 Mar 1966 press-conference statement (text) | Press coverage | Hillsdale Daily News / Detroit papers of 26 Mar; Blue Book case file (check) |
| Lansing State Journal article on Willow Run aircraft | Michigan Today (secondary) | Lansing State Journal archive (newspapers.com) |
| New York Times, 23 Mar 1966, "87 Coeds Saw a Flying Object…" | Headline list on a casebook site | TimesMachine (paywalled) |

### What the hunt changed

- **Blue Book verdict filled in:** "Other (MARSH GAS)", one record card for both sites.
- **Hynek's report is from July 1966**, four months after the press conference. These are two separate documents and two separate analyses.
- **New analyses:** Selfridge's internal "factual report" assessment (G) and Van Horn's rebuttal (H), both pointing the other way from the final verdict.
- **Milan conflict traced to primary documents** on both sides.
- **The Willow Run aircraft idea** now has a primary-press route (Rep. Vivian, Ann Arbor News) instead of resting only on a secondary mention of the Lansing State Journal.

---

## 10. Further checks (5 Dec 2026)

### 10.1 Weather balloons (NOAA Integrated Global Radiosonde Archive)

- **Only Flint launched soundings that week.** Of the nearby upper-air stations (Flint, Detroit Metro, Toledo), only **Flint Bishop Airport** has soundings on file for March 13–23, 1966: two a day, at the standard 00Z and 12Z observation times, every day.
- **Release times aren't recorded** in the archive. Standard practice was to release about an hour before the nominal time, so roughly **06:00 and 18:00 EST**. Treat these as approximate.
- **Geography:** Flint is ~42 mi north of Dexter and ~60 mi north of Milan.
- **What lines up in time:**
  - The **morning launches on March 14, 16 and 17** fall at the end of the Lima Twp. sighting (03:50–05:30, which ended before the launch) and in the Milan "just before sunrise" window (~06:00–06:43).
  - The **evening launches** (~18:00) were about 2.5 hours before the Dexter and Hillsdale sightings. A typical sounding flight lasts well under that.
- **What this doesn't settle:** whether a Flint balloon could have been visible from Milan at dawn depends on its drift (upper winds, which are in the archive) and on whether it carried a light. Neither is checked yet.

### 10.2 The Hillsdale "blimp"

- **What we have:** the case file (verified_ocr) says Hynek identified a Hillsdale photo as a blimp.
- **Context:** Goodyear's blimps in 1966 were the *Mayflower* (wintering at Miami's Watson Island base) and the *Columbia* (Los Angeles), with home operations at Wingfoot Lake near Akron, Ohio (~180 mi from Hillsdale).
- **Open:** a blimp over southern Michigan in March would be unusual, but no day-by-day blimp log has been found. Also missing are which photo it was, when it was taken, and whether it was daytime.
- **Next sources:** the photo itself and its caption in the case file; Goodyear's *Wingfoot Clan* newsletter and the *Akron Beacon Journal* for March 1966.

### 10.3 Swamp or park (USGS historical topographic maps)

- **Located:** USGS 1:24,000 quadrangles bracketing 1966:
  - **Hillsdale, MI 1959** (covers Slayton Arboretum)
  - **Pinckney, MI 1965** (covers the area ~5 mi NW of Dexter village, where the Mannor farm was)
  - **Dexter, MI 1964**
- **Prepared:** georeferenced crops are in the archive copy at a local archive copy
- **Examined 5 Dec 2026 (map symbols read from the crops):**
  - **Hillsdale 1959, at the arboretum point (41.9354, -84.6278):** a small pond, wooded ground to the east, a dotted trail line, and **marsh symbols along a small stream** running north-east from the low ground just north of the point, below the college blocks on the higher ground. A wooded hollow with a marshy drainage: Van Horn's "park" and the AF's "swampy depression" can both describe it. The map does not settle whether the glow was marsh gas; it only shows wet ground was there.
  - **Pinckney 1965, Quigley & Brand Rds:** south and south-east of the corner, open fields, then a **band of mapped marsh along a creek running SW–NE with a branch**, then wooded patches. This matches the witness sketch in the case file (p.148, §14a): fence and corn field by the corner, woods, two creeks, then the spot. The "swamp" in the 1966 Dexter reports is real mapped marsh, about a quarter to half a mile from the corner (distance read off the crop; measure on the georeferenced sheet before quoting).
- **Next:** measure the sketch's circled spot onto the georeferenced Pinckney sheet, and read the Dexter 1964 sheet for the same ground (edition check).

### 10.4 Echo pass times in 1966 newspapers

- **Not yet found:** no printed Echo pass times for March 1966 turned up in the digitized Ann Arbor News or Michigan Daily. The predictions in 7.3 remain model-only.

---

## 11. Timeline (EST)

Each entry carries the strongest source we have. ✔ = verified primary, ◐ = verified via OCR or transcription, ○ = secondary only, ⚙ = computed.

| When | What | Source |
|---|---|---|
| Mar 14, 03:50 | Deputies Bushroe & Foster first see objects, Waters Rd. near Lima Center Rd. | ✔ Ann Arbor News 14 Mar |
| Mar 14, ~04:30–05:30 | Second object joins; two more within 45 min; four leave ~05:30. Calls from Livingston Co., Monroe Co., Ypsilanti, Sylvania OH, Dexter village | ✔ Ann Arbor News 14 Mar |
| Mar 14, ~04:56 | Sheriff's log quotes Selfridge: "objects over Lake Erie" (radar reading is a later compiler's insertion) | ○ FUFOR/NICAP reproduction |
| Mar 14 | Selfridge observers "able to see" the objects; no radar contact; no government aircraft in area | ✔ Ann Arbor News 14 Mar |
| Mar 14, ~06:00 | Flint weather balloon launch (approx.) | ⚙ IGRA (nominal 12Z) |
| Mar 17, ~04:00–07:05 | Milan: police radio call reaches Fitzpatrick & Schneider on US-12 ~04:25; they watch from Arkona Rd; ~a dozen time exposures; last seen ~07:05 | ✔ AA News 17 Mar (same day); ✔ Fitzpatrick, AA News 25 Mar; ✔ AF statement / AA News 26 & 28 Mar (17th); ◐ case-file letter (16th) |
| Mar 20, ~20:29–20:41 | Echo 1 and Echo 2 cross high overhead, sunlit | ⚙ SGP4, ±~4 min |
| Mar 20, ~20:30 | Mannor family sees lights in swamp | ○ press accounts |
| Mar 20, 20:35 | Sheriff's complaint received | ◐ Blue Book case file |
| Mar 20–21 | 40+ police officers join search of the swamp | ✔ (headline/snippet) AA News 21 Mar |
| Mar 21 | UPI: "at least 40 persons, including 12 policemen" saw an object land | ✔ quoted in Ford release 28 Mar |
| Mar 21, ~21:00 | Hillsdale students' watch begins; Echo 1 passes nearly overhead ~21:00 | ○ press / ⚙ SGP4 |
| Mar 21, 22:32 | Call to Hillsdale civil defense logged | ○ Van Horn report (1986 transcription) |
| Mar 23 | Selfridge teletype AF IN 6714 calls McFadden's account "a factual report of an unidentified flying object" | ◐ Blue Book case file |
| Mar 21–22 | Hynek called in (Harvey: "four days ago" on 25 Mar); on site 22 Mar, interviews ~a dozen people incl. deputies | ✔ AA News 23 Mar; ✔ UPI filed 22 Mar; ○ later sources say 23 or 24 |
| Mar 20, 23:30–23:45 | Chelsea police (Meyers, Sharpe): red, green and orange-yellow lights; judged an aircraft on 24 Mar | ✔ trip report p.52 |
| Mar 23, afternoon | Hynek walks the Mannor swamp (his report: with Fitzpatrick and Airman Kelley) | ✔ AA News 24 Mar; ◐ Hynek report |
| Mar 23–25 | Air Force team (Moody, Elmer) in the area: Willow Run checks, McFadden and Chelsea interviews, meets Hynek 24 Mar 16:15 | ◐ trip reports pp.52–55 |
| Mar 23, night | Teenagers plant a foil "saucer" in Northfield Twp; Van Horn tracks flare pranksters near Hillsdale College | ✔ AA News 24 Mar |
| Mar 25, afternoon | Hynek press conference, Detroit Press Club (an hour late, 60+ reporters): marsh gas; Milan photo = Moon + Venus | ✔ AA News 26 & 28 Mar, 13 Dec |
| Mar 25 | Ford release: national inquiry would be worthwhile | ✔ Ford Library |
| Mar 25 | Letter to Maj. Quintanilla dates Milan photo to March 16 | ◐ Blue Book case file |
| Mar 28 | Ford release + letter to Reps. Miller and Rivers: calls swamp gas "flippant," requests hearings | ✔ Ford Library |
| Apr 5 | House Armed Services Committee hearing; AF statement on Dexter/Hillsdale entered | ✔ govinfo (the archive.org OCR copy reads "April 6": OCR error) |
| May 1966 | Van Horn's 24-page rebuttal; Rep. Hutchinson's H.Res. 866 (May 24) | ○ press / located (Ford Library) |
| Jul 30 | Hynek's written report (cover letter date) | ◐ Blue Book case file |
| Oct 7 | Air Force selects University of Colorado (Condon) study | ✔ Ford Library |
| Jul 29, 1968 | House Science & Astronautics symposium; Hynek testifies as a private citizen | ✔ symposium record p. 14 |
| 1972 | Hynek, *The UFO Experience* | located |
| Mar 26 | Ford proposes congressional hearings (AA News) | ✔ AA News 26 Mar |
| Mar 28–29 | 50+ new reports overnight; officers watch a light from the County Jail 75+ min | ✔ AA News 29 Mar |
| Jun 3 | AF letter (Covell): swamp gas "applied only to Hillsdale and Dexter" | ✔ AA News 3 Jun |
| Feb 17, 1983 | Ann Arbor News retrospective on Frank Mannor's death | ✔ AADL |
| Mar 18, evening | Family SW of Ann Arbor sees a zig-zagging light; Monroe-area family photographs a blob | ✔ Detroit Free Press 3 Apr; ✔ Detroit News 23 Mar |
| Mar 20, ~23:15 | Deputy Bushroe chases lights five miles through Dexter (~1,500 ft, ~100 mph) | ✔ Detroit News 21 Mar |
| Mar 23 | UM's Bidelman (radio telescope) and Saunders (will-o'-the-wisps) quoted | ✔ AA News 23 Mar |
| Mar 24, ~23:45 | Oakland County deputies watch lights over Independence Twp ~1 h; Pontiac Press says Selfridge radar tracked it | ○ Pontiac Press 25 Mar (OCR) |
| Mar 25, morning | Hynek (Chicago Daily News): "a light of some sort" in the swamp; Robert Victor (Adrian College): Milan photo = Moon + Venus | ✔ Toledo Blade 25 Mar |
| Mar 25 | Hynek denies a Selfridge radar contact near Milford that night | ✔ Detroit Free Press 26 Mar |
| Mar 26–30 | More Oakland County reports (Independence Twp officers, Pontiac Twp, Avon Twp) | ○ Pontiac Press 28, 31 Mar (OCR) |
| Mar 31 | McNamara to Congress: no flying saucers; AA News round-up says Hynek blamed pranksters for Hillsdale | ✔ AA News 31 Mar |
| Apr 12–13 | Hynek calls for a scientific study; Hazel Losh suggests bright stars and Venus | ✔ AA News 12, 13 Apr |
| May 16 | AP and UPI on Van Horn's report: he and 17 girls watched | ✔ AA News 16 May; ✔ Detroit News 16 May |
| May 1966 | Moseley (Saucer News) in Detroit disputes marsh gas for the Mannors | ✔ AA News 21 May |

## 12. Claims ledger (selected)

Independence counts, not repetition. "Independent" means a separate first-hand or separately reported source.

| Claim | Status | Independent sources | Notes |
|---|---|---|---|
| Selfridge saw the March 14 objects but had no radar contact | **Supported** | 1 (AA News same day) | The "tracked on radar" version traces to a compiler's bracketed insertion |
| Selfridge tracked the objects on radar | **Contradicted** for 14 Mar by the same-day report; unresolved until the sheriff's log is read | 0 primary | See §8. A contemporary radar claim does exist, for a different sighting: the Pontiac Press says Selfridge tracked the Independence Twp lights of 24 Mar (no Air Force source found); whether later radar retellings drew on it is not known |
| "40 persons, including 12 policemen" saw the Dexter object | **Single source** | 1 (UPI 21 Mar) | Not the same as "40+ police searched" (AA News). Counted as one source however many papers reprinted it |
| 12 law-enforcement witnesses, ~60 total at Dexter | **Secondary only** | — | Wikipedia's figures; primary source not identified |
| 87 Hillsdale witnesses | **Conflicting** | NYT/UPI March (87) vs. AP and UPI 16 May on Van Horn's report (17) | "More than 80" elsewhere; 17 may be only the girls at his window (`cf-hillsdale-coed-count`) |
| Milan photo shows Moon + Venus | **Supported by the photo itself** | AF statement; AA News 25 Mar print measured against astronomy (⚙, §14b) | Geometry fits 17 Mar ~5:45 a.m., not 16 Mar; sources still disagree on the date |
| The Dexter lights were marsh gas | **Contested** | Hynek (Mar & Jul 1966), AF statement, Blue Book card vs. Selfridge teletype, Van Horn, Hynek's own 1972 retraction | Kept as competing analyses |
| Flare pranks at Hillsdale | **Disputed date** | AF statement (implies Mar 21) vs. Van Horn (Mar 23) | Van Horn's version is secondary only |
| Hillsdale site was a park, not a marsh | **Both partly supported** | Van Horn (○) vs. AF statement ("swampy depression"); 1959 topo shows woods, a pond and a marshy stream at the arboretum | §10.3 |
| Dexter object was in a swamp | **Supported for the setting** | Witness sketch (case file p.148) + 1965 topo marsh band SE of Quigley & Brand | §10.3, §14a |

## 13. Narrative drift record

| Topic | Earliest version found | Later versions | Note |
|---|---|---|---|
| Selfridge radar | "unable to pick them up on their radar" (AA News, 14 Mar 1966); AP the same day: Selfridge "confirmed sighting the objects, but … could not pick them up on radar", under the headline "Selfridge AFB Confirms" | "[presumably on radar]" inserted into the log text → "confirmed tracking UFOs over Lake Erie" | Interpretation became "fact" through retelling; the same-day AP headline already invited the misreading |
| Dexter numbers | "40+ police officers … joined … search" (AA News) and "at least 40 persons, including 12 policemen" saw it (UPI) | "More than 40 law officers … searching" (2014); "12 law enforcement … ~60 people" (Wikipedia) | Searchers and witnesses get conflated |
| What "swamp gas" covered | AF statement: both Dexter and Hillsdale; Hynek in later accounts: only some sightings | Popular memory: "Hynek said the Michigan UFOs were swamp gas"; some say Hillsdale only, some Dexter only | |
| Hynek's report date | Report cover letter: 30 Jul 1966 | Often treated as the same thing as the 25 Mar press statement | Two separate documents |
| Mannor's name | "Manner" (AA News 21 Mar 1966) | "Mannor" (most later sources); "Manor [sic]" (NICAP chronology) | Kept as aliases |
| McFadden's description | "red-green lights … movements which could not possibly be made by any aircraft" and "the size of a small house, kind of pushed down flat" (both already in 1966 AA News coverage) | Repeated in the 1983 retrospective | **Corrected 5 Dec 2026:** not drift. The "small house" detail is contemporary, not a 1983 addition |
| Milan photo date | AF trip log (case file p.52): photos "taken on 17 March 1966"; UPI caption (Daily News clipping, p.162): "Mar. 16 near Milan" | Both dates in later accounts; the AP story of 25 Mar says only "nine days ago" (15 or 16 Mar, depending on the day counted from) | The wire caption is the earliest 16 March source found; the log's description of the photo fits 17 March better (§14a) |
| Mannor object shape | "football-shaped" (UPI 21 Mar); "flat bottom, cone top" (AA News 21 Mar) | "pyramid-shaped" with red, blue, white lights (AA News 21 Apr 1966); brown "quilted" sphere-like (AA News 1983) | Same paper, three shapes over 17 years |
| Mannor sighting time | ~7:30 p.m. (Mannor via UPI); 8:30 p.m. (deputies, AA News 24 Mar) | ~8:30 p.m. (1983) | Complaint logged 20:35 fits the police time, not necessarily the family's first sighting |
| Hunawill's car on 20 Mar | one passed over his car (UPI 21 Mar); parked near the Mannors' road, object over it (AA News 29 Mar 1966) | at home with his wife, four objects over the farm, one later over the house (Detroit Free Press 3 Apr 1966); parked at Quigley-Brand (1983) | |
| 1983 retrospective | Van Horn's binoculars "more than three hours"; conference 25 Mar (1966) | "more than an hour"; Hillsdale "70 miles"; conference "March 26" | The original reporter's own retelling drifts |
| Hillsdale prank attribution | Flare pranksters tracked on the night of 23 Mar (AA News 24 Mar); Hynek 25 Mar: marsh gas possible | 31 Mar AA News: Hynek's initial report said to put the 21 Mar sightings down to pranksters because flares were found | Within a week the later prank was reported as the explanation of the sighting itself |
| Milan sighting time | "about 4:25 a.m. on March 17" = time of the Milan radio call (Fitzpatrick, AA News 25 Mar) | 4:25 repeated without its source; sometimes merged with the 5:30 photo time | Resolved to its primary source 5 Dec 2026 |
| Hearing date | "April 5, 1966" (govinfo) | "April 6" (archive.org OCR; some secondary accounts) | OCR misreading spreads |

## 14. Media provenance

| Item | What it is | Provenance flag |
|---|---|---|
| Fitzpatrick's Milan photographs | Time exposures (~10–12 min per AP), subminiature camera on a tripod | **Original**; date disputed (16 vs 17 Mar); identified by the AF/Hynek as Moon + Venus trails |
| Cpl. David Severance's drawing | Drawn from witnesses' descriptions | **Composite from testimony**, not observation |
| Washtenaw witnesses' group drawing | Composed by witnesses at sheriff's HQ (Hillsdale Daily News, 23 Mar) | **Composite from testimony** |
| LIFE magazine photo of the Mannor lights | Staged by LIFE | **Recreation**, often reposted as if real |
| Hillsdale photo | Identified by Hynek as a blimp | **Original**, identification unverified (§10.2) |
| Hynek press-conference footage; CBS "UFO: Friend, Foe or Fantasy?" (1966) | Contemporary film | **Original**; copyrighted, cite only |

### 14a. Pictures examined (5 Dec 2026)

Every page of the Blue Book case file (Project 10073, 172 pp, ufoscans.com mirror of the NARA microfilm) was looked at. Copies and page renders are kept in the archive copy under `a local archive copy` (`bluebook-10073.pdf`, `pages/`, contact sheets `sheet-all-1..4.jpg`). The file holds **no original photographs**; its pictures are drawings, sketch maps, plotting maps and press clippings.

| Case-file page | What it is | Who made it | What can be read | Status |
|---|---|---|---|---|
| p.147 (copy p.153) | Drawing of the Dexter object: a ribbed dome over a flat, banded base; "QUILTED TYPE SURFACE / BROWN COLOR"; "lights" at both ends; "LARGEST LIGHT BETWEEN lights" with arrows to the underside | Not signed; matches the Mannors' description in the AA News of 21 Mar ("brown", "quilted", flat bottom, lights at the edges) | Hand lettering; not the same drawing as Severance's | **Composite from testimony** (likely the witnesses' drawing; which one is open) |
| p.148 (copy p.154) | Hand-drawn site map: N. Territorial Rd, Quigley Rd and the Brand corner, "Patrol Car Parked", a fence, corn field, two woods, two creeks, a dashed walking route to a circled spot near "Hill" and "Woods thinned out", and a farm (name blacked out) | Margin note, partly legible: possibly "F. Mannor's drawing" | Puts the sighting south of the Quigley/Brand corner, past the creeks: the place to check against the 1965 Pinckney topo (§10.3) | **Witness sketch**; author reading uncertain |
| p.89 | Ann Arbor News, 21 Mar 1966, "Landing of 'Saucer'…" with "How 'It' Looks": an eye-shaped body ruled in a grid, a dome on top, a light at each end and a larger round light in the middle, and angled lines below | Drawing by Sheriff's Cpl. David Severance "from descriptions provided by a half-dozen" witnesses (caption) | Same article as the AADL copy; confirms the caption wording | **Composite from testimony**; doc status → verified |
| p.101 | Washington Star (William Hines), "Flying Object Reports Have an Unusually Good Week", reprinting the Severance drawing with "LIGHT" labels | Severance drawing, second use | Shows how far the drawing travelled within a week | Reprint |
| p.87 | "3 UFOs Explained; Find Flares" (AP, Hillsdale): drawing of a football-shaped object with three lights in the lower half and a dashed path of a moving point of light above it | A Hillsdale mother, drawn from what her 12-year-old daughter described (AP caption; names withheld here, child witness) | Caption: 20–25 ft across, 15 ft high; lights flashing red, white and green. Same article: Van Horn reports the remains of several flares near Hillsdale College | **Composite from testimony**; child witness: pseudonymous ID only, no name |
| p.162 | Daily News (Detroit area), "UFO Spotters Insist 'Saucer's' Not Gas", with the UPI wirephoto of Fitzpatrick's Milan photo | Fitzpatrick (photo), UPI caption | Caption dates the photo to **16 March near Milan** and calls it the rising crescent Moon and Venus. The halftone is too faded on the microfilm to read: two diagonal streaks can only be guessed at | **Original photo, unreadable in this copy**; a clean wire copy has since been found (§14b, Daily Oklahoman) |
| p.52 | Not a picture: the Air Force investigators' trip log | AF investigators | Says the photos were "taken on 17 March 1966" and describes the Moon/Venus layout (see conflicts above); also records the Chelsea police sighting (Clyde Meyers, Charles Sharpe: red, green and orange-yellow lights, 11:30–11:45 p.m., agreed to be an aircraft) and that the investigators "generally agreed" the swamp glow was marsh gas before Hynek's press conference | **verified** (read from the page image) |
| pp.125–137, 149 | Ann Arbor real-estate street maps (one marked "X" at Swisher/Stadium area), county road maps, Washtenaw County 1964 map | Air Force plotting material | The "X" on p.126 needs matching to a sighting | Context |

### 14b. Pictures found on the web (5 Dec 2026)

Copies kept in the archive copy under `evidence/dexter1966/web/`.

| Item | Where | What it shows | Status |
|---|---|---|---|
| **Fitzpatrick's two Milan photos, printed clearly** | Ann Arbor News, 25 Mar 1966, "'Saucer' Pictures Intrigue Nation" (AADL `aa_news_19660325-Saucer_Pictures_Intrigue_Nation.jpg`, scan 4322×5072) | Left: two short parallel streaks rising to the upper right above a row of ground lights, the upper-left streak thinner. Right: same place, brightening sky, one faint streak. Caption: taken **March 16**, left at 5:30 a.m., right 45 min later, ~15 mi SE of Ann Arbor. **The article body on the same page says "early on the morning of March 17"**, camera set up on Arkona Rd west of US-23, exposures 5:30–6:15 a.m. | **Primary press reproduction, readable.** The date conflict sits inside one page |
| **AP wirephoto of a Milan photo** ("Deputy Fitzpatrick's photo") | The Daily Oklahoman, 25 Mar 1966, p.1, "Deputy's Photo Spurs New Flying Saucer Flurry" (Newspapers.com image 451537620; paywalled, read 5 Dec 2026, no copy kept). Same AP story in the Salt Lake Tribune p.8, Toledo Blade p.3, Marion (Ind.) Leader-Tribune p.1 | Clean halftone: two separate streaks tilted up to the right over a dark sky, ground lights along the bottom, the lower-right streak shorter, brighter and thicker; the line joining them runs ~25° from horizontal (by eye). Story: photos taken at 5:30 a.m. just outside Milan with a Minox model B, two streaks "high above street lights of Carpenter Road leading into Milan", the light "brilliant", "yellow-white"; sighting "nine days ago". Also carries the Holland-area couple's sighting (`rpt-1966-03-24-holland`) | **Wire reproduction, readable**; the same frame as the AA News left photo, and consistent with the geometry below |
| UPI photo of the crowd at the Dexter site | Kalamazoo Gazette, 22 Mar 1966, p.32 | Night: onlookers by bare trees scanning the sky; no object | Context photo (press) |
| Fitzpatrick at the sheriff's office holding a print | AADL photo N037_0423_002 (Ann Arbor News negative, March 1966) | The print he holds is one of the time exposures | Context photo |
| "UFO over a windmill", captioned Hillsdale 1966 | Hillsdale Collegian, 2016 (`hillsdalelarge.jpg`, 260×329); also a Bettmann/Getty news photo listed with Van Horn's May 1966 report | Daytime: blue sky, sun low behind trees, a windmill, a small white blob upper right | **Provenance found (5 Dec 2026):** the UPI Telephoto of the same picture (Detroit News, 16 May 1966, p.3-A) says it shows an object over Hillsdale County in **July 1965**, taken by a county resident and released by Van Horn with his May report. So the "Hillsdale 1966" caption is doubtful (one contemporary caption against one later one; logged as open); whether it is the photo Hynek called a blimp is still open |

**Analysis of the left Milan photo (measured from the newspaper scan).** The ground lights are level, so the camera was level. The thinner streak (Venus) sits up and to the left of the brighter one (Moon), on a line ~28° above horizontal; both streaks are parallel, as stars and planets trail together in a time exposure.

| Measure | Photo | March 17, ~5:45 a.m. | March 16, 5:30–6:00 a.m. |
|---|---|---|---|
| Angle of the line from Moon to Venus | ~28° | 27–28° | −1° to +3° (Venus level or lower) |
| Altitudes (scaled from the separation) | Moon ~6°, Venus ~11.5° | Moon 5.5–6.2°, Venus 10.8–11.6° | Venus would have to be ~20° up; it was 8–13° |
| Trail length for a 10–12 min exposure | ~72 px | 55–66 px | 31–37 px |

All three agree with Moon + Venus on the morning of **March 17** at about 5:40–5:50 EST, and none fits March 16. This supports the Air Force identification and the March 17 date, from the photo itself. Limits: measured by eye on a printed halftone that is cropped (about half the Minox's ~40° field); it does not speak to what the officers saw by eye at 4:25 a.m., before either body had risen (§7.1).

**Still missing:** the original negatives or a first-generation print of Fitzpatrick's photos (the Ann Arbor News copy and the AP wirephoto in the Daily Oklahoman are now the best known); the Hillsdale photo Hynek called a blimp (not in this file); the LIFE recreation (copyrighted, cite only); the witnesses' group drawing as printed in the Hillsdale Daily News of 23 Mar (to tell whether it is the p.147 drawing).

---

## 15. What this example forces into the design

1. **`responds_to`** on analyses (D answers A).
2. **`scope`** on analyses: a record, another analysis, or a whole source (F).
3. **Documents as records** (`data/documents/`) with page anchors.
4. **People registry** with `public: true/false` and a stated basis; pseudonymized groups.
5. **`acting_for`**: Hynek wrote as Blue Book's consultant in 1966, as himself in 1972.
6. **`evaluation_as_written`**: Blue Book's verdict kept verbatim, never mapped to a vocabulary term.
7. **Category `surface`**: lights near the ground; not every UFO report is "aerial".
8. **Wave vs. same-occurrence**: link types have to keep these apart.
9. **`origin: press`**: some values (e.g. "more than 80 students") come from contemporary press, not the case file.
10. **Document-sourced reports**: reports whose source is a police log or newspaper, not a database (`source: document`, `source_ref: doc-…`).
11. **`status: conflicting` with candidates**: when sources disagree on a value, keep all versions with their references.
12. **Compiler insertions as analyses**: bracketed editorial additions in later compilations are stripped from report fields and filed as analyses by the compiler.
