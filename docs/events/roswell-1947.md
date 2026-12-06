# Worked example: Roswell, New Mexico, 1947

> **Narrative:** the account in event order is in [roswell-1947-narrative.md](roswell-1947-narrative.md).

The best-known UFO case in the world, built in four phases, each a release:

1. **July 1947** (this release): the contemporary record, newspapers, wire stories, Army and FBI documents. *Done.*
2. **The revival, 1978-1990s**: Jesse Marcel's 1978 interview, the books, witness affidavits, and the accounts of bodies, each attributed and dated by its first appearance. *Planned.*
3. **The official reviews**: the 1994 and 1995 Air Force reports (Project Mogul), the 1995 GAO search, the 1997 Air Force report on the body accounts, AARO 2024. *Planned.*
4. **Later claims**: readings of the paper in Ramey's hand, the 1995 "autopsy" film and its makers' 2006 statement, the 2002 Haut affidavit, the 2026 releases. *Planned.*

> **Records are authoritative.** This is the readable companion to `data/events/1947/roswell.yaml` (`evt-roswell-1947`); where they disagree, the records win. Times: MST (UTC-7) in New Mexico, CST in Fort Worth; neither kept summer time in 1947.

<!-- xenograph:counts evt-roswell-1947 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 3 | 0 Project Blue Book, 3 from other documents |
| Documents | 19 | 13 verified, 4 verified_ocr, 2 located |
| People | 13 | 10 named (public role or publicly tied to the case), 2 groups, 1 pseudonymous individuals |
| Analyses | 6 | 6 different authors |
| Links | 0 |  |
| Context facts | 2 | astronomy 1, weather 1 |
| Conflicts | 6 | 5 open, 1 resolved_by_primary |
| Open questions | 4 |  |
| Timeline entries | 16 |  |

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
