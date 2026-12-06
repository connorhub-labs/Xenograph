# Worked example: Roswell, New Mexico, 1947

> **Narrative:** the account in event order is in [roswell-1947-narrative.md](roswell-1947-narrative.md).

The best-known UFO case in the world, built in four phases, each a release:

1. **July 1947**: the contemporary record, newspapers, wire stories, Army and FBI documents. *Done (v0.3.0).*
2. **The revival, 1978-1990s**: Jesse Marcel's 1978 interview, the books, witness affidavits, and the accounts of bodies, each attributed and dated by its first appearance. *Done (v0.4.0, this release).*
3. **The official reviews**: the 1994 and 1995 Air Force reports (Project Mogul), the 1995 GAO search, the 1997 Air Force report on the body accounts, AARO 2024. *Planned.*
4. **Later claims**: readings of the paper in Ramey's hand, the 1995 "autopsy" film and its makers' 2006 statement, the 2002 Haut affidavit, the 2026 releases. *Planned.*

> **Records are authoritative.** This is the readable companion to `data/events/1947/roswell.yaml` (`evt-roswell-1947`); where they disagree, the records win. Times: MST (UTC-7) in New Mexico, CST in Fort Worth; neither kept summer time in 1947.

<!-- xenograph:counts evt-roswell-1947 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 11 | 0 Project Blue Book, 11 from other documents |
| Documents | 43 | 17 verified, 16 verified_ocr, 5 known_unlocated, 3 secondary_only, 2 located |
| People | 25 | 20 named (public role or publicly tied to the case), 2 groups, 3 pseudonymous individuals |
| Analyses | 13 | 12 different authors |
| Links | 0 |  |
| Context facts | 2 | astronomy 1, weather 1 |
| Conflicts | 10 | 9 open, 1 resolved_by_primary |
| Open questions | 6 |  |
| Timeline entries | 31 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Reports (phase 1)

| Report | When | Where | What |
|---|---|---|---|
| `rpt-1947-06-foster-ranch-debris` | **conflicting**: 14 June / "three weeks" before 8 July / "last week" | J. B. Foster ranch, ~30 mi SE of Corona | A field of debris: rubber strips, tinfoil, tough paper, sticks, tape printed with flowers, eyelets |
| `rpt-1947-07-02-roswell-wilmot` | 2 July, 21:50 MST | Roswell | A glowing oval object crosses SE to NW in 40-50 s |
| `rpt-1947-07-corona-blue-light` | "several days" before 8 July, ~3 a.m. | near the ranch | A strange blue light (one UP version only) |

## 2. The July 1947 interpretations

| Analysis | Who | Says | Responds to |
|---|---|---|---|
| `ana-raaf-1947-07-08-flying-disc-release` | Roswell Army Air Field (Haut, for Blanchard) | has a "flying disc" | |
| `ana-eighth-af-1947-07-08-fbi-weather-balloon` | Eighth Air Force, via the FBI | resembles a weather balloon with radar reflector; Wright Field "had not borne out this belief" | |
| `ana-ramey-newton-1947-07-08-rawin-target` | Ramey / Newton | weather balloon and radar ("ray wind") target | disagrees with the release |
| `ana-brazel-1947-not-weather-balloon` | Brazel | "not any weather observation balloon" | disagrees with Ramey/Newton |
| `ana-marcel-1947-not-army-or-navy` | Marcel (reported by UP) | "nothing to do with army or navy so far as I can tell" | |
| `ana-509th-history-1947-radar-balloon` | 509th monthly history | "turned out to be a radar tracking balloon" | revises the release |

## 3. Sources read (phase 1)

- **Read on the image:** the FBI Dallas teletype (`doc-fbi-1947-07-08-dallas-teletype`); the 509th history page (`doc-509th-1947-07-history`); Vandenberg's appointment pages (`doc-vandenberg-1947-07-appointments-diary`, typed diary via OCR); the Roswell Daily Record of 8 July (`doc-rdr-1947-07-08-raaf-captures`, only as a photo of the paper's modern re-typeset reprint, so `verified_ocr`); ten wire-service pages on Newspapers.com (AP and UP, 8-10 July).
- **Transcription only:** the Brazel interview, Roswell Daily Record 9 July (`doc-rdr-1947-07-09-harassed-rancher`); the FBI memo of 10 July.
- **Located, not examined:** the Fort Worth Star-Telegram negatives at UT Arlington (`doc-uta-1947-07-08-star-telegram-photos`); the ABC radio bulletin (`doc-abc-1947-07-08-radio-bulletin`).
- **Not found:** the original 8 July press release (it survives only as quoted); the Roswell Daily Record and Roswell Morning Dispatch on Newspapers.com; July 1947 magazine coverage; any 1947 newsreel.
- Evidence copies: `a local archive copy` on the archive host. Records hold pointers only.

## 4. Context

- **Sky** (`ctx-astro-1947-07-02-roswell`, `context/sky_roswell1947.py`): at the Wilmot sighting the Moon was full, 23 degrees up in the south-south-east; Jupiter in the south-south-west.
- **Weather** (`ctx-wx-1947-06-07-roswell`, `context/wx_roswell1947.py`): Roswell logged thunder on 8, 15 and 18 June and on 1 and 10 July, none on 2-4 July or 14 June; Albuquerque had storms on 1 and 5 July. Roswell is about 60 miles from the debris field.

## 5. Conflicts (phase 1)

| ID | About | Status |
|---|---|---|
| `cf-rw-find-date` | 14 June vs "three weeks" vs "last week" vs "some days before" | open |
| `cf-rw-debris-size` | three feet vs a table top / 12-ft balloon vs a 20-ft balloon vs 50-inch balloons | open |
| `cf-rw-shape` | hexagonal vs six-sided radar target vs shape unknown | open |
| `cf-rw-who-announced` | the intelligence office (Marcel) vs Haut vs Haut for Blanchard | open |
| `cf-rw-newton-hometown` | Medford vs Stetsonville, Wis. | open |
| `cf-rw-sheriff-name` | Wilcox vs Wilson | resolved |

## 6. What phase 1 adds to the design

- Shape term `hexagonal`.
- The validator now treats text in double quotation marks as source wording (as the website check already did), so official titles such as "The Roswell Report: Case Closed" can be cited.
- A phased event: the period, members and narrative grow with each release; IDs stay stable.

## 7. Phase 2: the revival, 1978-2003

Phase 2 records the accounts that surfaced after Jesse Marcel's 1978 phone calls. Each account is a report of what one person said, dated by the earliest statement found, with the later versions and the evidence that complicates it beside it. Nothing here is a 1947 source.

### 7.1 Accounts (reports)

| Report | First found | Who | What they said |
|---|---|---|---|
| `rpt-1979-marcel-debris-account` | 7 Apr 1978 (phone, Stringfield); taped 8 Dec 1979 | Jesse Marcel | Debris field ~3/4 mile long; balsa-like members that would not burn, hieroglyph-like markings; "came to earth but not from earth" |
| `rpt-1980-barnett-san-agustin` | Oct 1980 (book) | friends of the late Grady Barnett (second-hand) | Wreckage and bodies on the Plains of San Agustin |
| `rpt-1989-dennis-mortuary-nurse` | 5 Aug 1989 (to Friedman); affidavit 7 Aug 1991 | Glenn Dennis | Calls about small sealed caskets; wreckage at the base hospital; a nurse's account of three small bodies |
| `rpt-1991-marceljr-debris` | 20 Sep 1989 (TV); affidavit 6 Mar 1991 | Jesse Marcel Jr., as an adult | Foil, plastic-like pieces, I-beam fragments with purple-violet symbols |
| `rpt-1990-anderson-san-agustin` | 1990 | Gerald Anderson | A crashed object and bodies at San Agustin, seen at age five |
| `rpt-1990-kaufmann-recovery` | 1990 | Frank Kaufmann ("Steve MacKenzie") | Radar target lost 4 July 11:17 p.m.; recovery of an object and bodies |
| `rpt-1993-ragsdale-crash` | 26 Jan 1993 | Jim Ragsdale | Saw something come down around 4 July; site and weather differ 1993 vs 1995 |
| `rpt-1993-brazel-daughter-debris` | about 1993 | Brazel's daughter, as an adult | Small pieces of foil, rubber-like material, sticks, flowered tape; "just a bunch of garbage" |

### 7.2 Interpretations (analyses)

| Analysis | Who | Says | Responds to |
|---|---|---|---|
| `ana-marcel-1979-not-from-earth` | Marcel | not from earth | disagrees with Ramey/Newton |
| `ana-berlitz-moore-1980-crash-coverup` | Berlitz and Moore | a crash, covered by the balloon story | disagrees with Ramey/Newton |
| `ana-friedman-berliner-1992-two-crashes` | Friedman and Berliner | two sites: Corona debris, San Agustin object with bodies | agrees with Berlitz-Moore |
| `ana-haut-1993-craft-from-space` | Haut | material from "a craft from outer space" (never saw it) | disagrees with Ramey/Newton |
| `ana-randle-schmitt-1994-impact-site` | Randle and Schmitt | 4 July crash, impact site with bodies north of Roswell; San Agustin uncorroborated | partly agrees with Friedman-Berliner |
| `ana-randle-1994-anderson-phone-bill` | Randle | Anderson tampered with a phone bill | disagrees with Friedman-Berliner |
| `ana-randle-rodeghier-2002-kaufmann-withdrawn` | Randle and Rodeghier | Kaufmann's papers altered; withdrawn | revises Randle-Schmitt 1994 |

### 7.3 Sources (phase 2)

- **Transcriptions read** (Patrick Gross's site, `verified_ocr`): Stringfield 1989 (`doc-stringfield-1989-02-status-report-v`), the Pratt interview (`doc-pratt-1979-12-08-marcel-interview`), MUFON UFO Journal notes of 1980-81 (`doc-farish-1980-04-muj`, `doc-stacy-1981-09-muj`), the affidavits of Marcel Jr., Dennis, Haut and Brazel's daughter, Randle in IUR 1994 and Universe 1995, the Larry King transcript of 1 July 2003.
- **Read as published:** the 2002 IUR Kaufmann articles (PDF); the Air Force's 1997 report (`doc-usaf-1997-case-closed`, Project Gutenberg) for its nurse research; AP 30 June 1997; Randle's 2015 blog post on Ragsdale (the last two read in a delegated pass).
- **Not read by us:** the books (Berlitz-Moore 1980, Randle-Schmitt 1991, Friedman-Berliner 1992), recorded as `secondary_only` or `known_unlocated`; Randle-Schmitt 1994 (`secondary_only`: known in a delegated pass's reading and later summaries); Carey-Schmitt 2007, cited only for the nurse's name (it belongs mostly to part 4); the 1979 film "UFOs Are Real", the 1980 Enquirer article and Stringfield's 1978 report.
- Brazel's daughter is named in the sources; she appears in the 1947 record as a child, so this archive keeps her pseudonymous (`anon:brazel-daughter-adult`).

### 7.4 Conflicts added

| ID | About | Status |
|---|---|---|
| `cf-rw-find-date` | adds "right around the Fourth" (daughter) and 5 July (Randle-Schmitt 1994) | open |
| `cf-rw-friedman-contact` | January vs February 1978 | open |
| `cf-rw-dennis-nurse` | unnamed vs a name not in records vs a fictitious name | open |
| `cf-rw-ragsdale-site` | pipeline site in a storm (1993) vs Arabella turnoff in clear weather (1995) | open |
| `cf-rw-enquirer-date` | 26 vs 28 Feb 1980 | open |

### 7.5 Drift

The event's `narrative_drift` rows trace six topics from 1947 to the revival: what the debris was, when it came down, bodies, the number of sites, Haut's view, and Dennis's caskets. The narrative's "what changed" table sets them side by side.
