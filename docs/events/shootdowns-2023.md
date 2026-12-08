# Worked example: the Chinese balloon and the objects shot down over North America, January-February 2023

> **Narrative:** the full account in event order, with how the stories shifted, is in [shootdowns-2023-narrative.md](shootdowns-2023-narrative.md).

On 28 January 2023 NORAD began tracking a large balloon with a payload hanging beneath it as it entered U.S. airspace north of the Aleutian Islands. It crossed Alaska, northern Canada, Idaho and Montana, where people photographed it from the ground, and drifted east across the country at about 60,000-65,000 feet. On 4 February an F-22 shot it down about six miles off South Carolina, and the Navy recovered its debris from the sea floor. The Defense Department called it a PRC surveillance balloon. China's Foreign Ministry called it a civilian meteorological airship blown off course and described the shootdown as an overreaction. Over the next three days, 10 to 12 February, U.S. fighters shot down three much smaller objects: one off Alaska's north coast, one over central Yukon (a joint NORAD operation with Canada) and one over Lake Huron, where the first missile missed. Between the Yukon and Lake Huron shots there was a radar contact over Montana that fighters could not find. Nothing from the three objects was recovered. Officials' readings moved in four steps: not identified and nothing ruled out (12 Feb); no indication of aliens and carried by the wind (13 Feb); commercial or benign balloons as the "leading explanation" (14 Feb); and "most likely" balloons of private companies, hobbyists or research bodies (Biden, 16 Feb). A hobby club's pico balloon went silent over the Yukon on the day of the second shootdown. The episode exercises:

- **one event, five reports:** a balloon tracked for a week, three objects seen only briefly by fighter pilots, and a radar contact that may or may not be the last of them;
- **officials' readings as attributed analyses** that answer each other: U.S. and PRC accounts of the balloon, and the White House's step-by-step account of the three objects;
- **official numbers that differ between briefings:** the size of the payload, the depth of the water, the call signs, the authorisation date and the number of objects;
- **later records that reopen the file:** RCMP emails about shore debris, the RCAF's redacted report, CTV's 2024 image and the 2026 PURSUE video.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/2023/shootdowns-2023.yaml`, `evt-shootdowns-2023`). Where the two disagree, the records win. Times are U.S. Eastern Standard Time (UTC-5) unless marked. The event was a stub referenced by the House Oversight hearing of July 2023 (`evt-house-oversight-uap-hearing-2023`), the Senate AARO hearing of April 2023 (`evt-hearing-2023-04-19`), and two 2026 proceedings (`evt-capitol-uap-press-2026-06-09`, `evt-disclosure-forum-2026-06-25`). It keeps its ID and those references.

<!-- xenograph:counts evt-shootdowns-2023 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 5 | 0 Project Blue Book, 5 from other documents |
| Documents | 53 | 41 verified, 9 secondary_only, 2 sought, 1 located |
| People | 29 | 23 named (public role or publicly tied to the case), 6 groups, 0 pseudonymous individuals |
| Analyses | 14 | 11 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 14 | 14 open |
| Open questions | 7 |  |
| Timeline entries | 30 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core runs from 28 January 2023, when the balloon entered U.S. airspace, to 17 February 2023, when the last searches ended. Later official readings (the Pentagon's June 2023 statement on what the balloon collected), the 2023 hearings that cited the shootdowns, and records released in 2024 and 2026 are members because they speak to these five observations.

Two things are linked rather than repeated:
- The hearings are separate proceeding events. Their statements are cited here by document.
- The Lake Huron video in the 2026 PURSUE release keeps its own record (`evt-lake-huron-shootdown-2023-02-12`), which points here. The PURSUE collection (`col-pursue`) now lists this event as well.

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-2023-01-28-prc-balloon-alaska-to-south-carolina` | 28 Jan to 2:39 p.m., 4 Feb 2023 | Aleutians, Alaska, Canada, Idaho, Montana, then east to the Atlantic about 6 miles off South Carolina | A balloon up to 200 ft tall with a payload of solar panels; about 60,000-65,000 ft; changed course; shot down by an F-22 with one AIM-9X; debris recovered from about 47-60 ft of water. Payload size is **conflicting** (regional jet / jetliner / three school buses / multiple school buses) | `doc-senate-2023-02-09-approps-prc-balloon-hearing`, `doc-dod-2023-02-06-vanherck-briefing-recovery`, `doc-dodnews-2023-02-04-f22-shoots-down-balloon` |
| `rpt-2023-02-10-alaska-north-coast-object` | detected 9 Feb; shot down 1:45 p.m., 10 Feb | off Alaska's north coast, over U.S. territorial water (near Deadhorse, per NORTHCOM via NBC) | "about the size of a small car", about 40,000 ft, heading north-east; no sign it could manoeuvre; one AIM-9X from an F-22; not recovered (sea ice) | `doc-dod-2023-02-10-ryder-press-briefing` |
| `rpt-2023-02-11-yukon-object` | detected late 10 Feb over Alaska; shot down about 3:41 p.m., 11 Feb | central Yukon, about 100 miles from the border (**conflicting** with Milley's "Canadian Rockies") | "small, cylindrical", about 40,000 ft; tracked by F-22s, CF-18s and a CP-140; a U.S. F-22 fired; RCMP ended its search on 17 Feb | `doc-dnd-2023-02-11-anand-national-security-update`, `doc-dod-2023-02-11-ryder-statement-yukon` |
| `rpt-2023-02-11-montana-radar-contact` | about 4:45 p.m., 11 Feb | Canadian airspace about 70 miles north of the Montana border; into U.S. airspace at 18:00 | A radar track only; F-15s on station at 19:04 found nothing; VanHerck called it an anomaly; tied with differing confidence to Lake Huron | `doc-dod-2023-02-12-dalton-vanherck-briefing` |
| `rpt-2023-02-12-lake-huron-object` | shot down 2:42 p.m. ET, 12 Feb (first detection **conflicting**) | Lake Huron, about 15 nm east of the Upper Peninsula; probably fell in Canadian waters | Small and slow, about 20,000 ft; described in the press as octagonal with strings hanging from it; one F-16 from Madison fired and the first missile missed (Milley); no debris tied to it | `doc-dod-2023-02-12-statement-lake-huron`, `doc-dod-2023-02-12-dalton-vanherck-briefing` |

New vocabulary:
- shape `envelope_with_payload` (a gas envelope with a structure hanging beneath it);
- shape `octagonal`;
- motion `course_change_reported`.

## 3. People

No private witness is named. The people who saw or tracked the objects are kept as unnamed groups:
- NORAD and Air Force crews tracking the balloon (`group:shootdowns-2023-balloon-trackers`);
- people in Montana who saw and photographed it from the ground (`group:shootdowns-2023-montana-balloon-observers`);
- the aircrews over Alaska, the Yukon and Lake Huron (`group:shootdowns-2023-alaska-aircrew`, `-yukon-aircrew`, `-lake-huron-aircrew`);
- the radar crews and fighters of 11 Feb (`group:shootdowns-2023-montana-radar-crews`).

No source gives their numbers.

Officials named in their roles, each with an `agency`:
- President Joe Biden (`person:joe-biden`);
- Defense Secretary Lloyd Austin (`person:lloyd-austin`);
- Deputy Secretary Kathleen Hicks;
- Assistant Secretary Melissa Dalton (`person:melissa-dalton`);
- Gen. Glen VanHerck of NORAD/NORTHCOM;
- Brig. Gen. Pat Ryder;
- Gen. Mark Milley (`person:mark-milley`);
- Lt. Gen. Douglas Sims (`person:douglas-sims`);
- Press Secretary Karine Jean-Pierre (`person:karine-jean-pierre`);
- NSC spokesman John Kirby;
- Prime Minister Justin Trudeau (`person:justin-trudeau`);
- Defence Minister Anita Anand (`person:anita-anand`);
- NORAD's Maj. Olivier Gallant (`person:olivier-gallant`);
- the RCMP's Mark Flynn (`person:mark-flynn`).

The hobbyist Dan Bowen (`person:dan-bowen`) is named because NPR quoted him by name on the record.

The 2023 hearings bring in Sean Kirkpatrick, Senator Kirsten Gillibrand, Reps. Glenn Grothman and Virginia Foxx, Ryan Graves and David Grusch. Tim Burchett and Tim Gallaudet appear in the 2026 proceedings. All are existing records.

## 4. Documents and how they were read

Everything was read as text. No page image or video was read for this event.

- **Read as web text, official** (`verified`):
  - Defense Department transcripts and statements: the background briefings of 2 and 4 Feb (the second only via DOD News, see below), Ryder's briefings of 3 and 10 Feb, Austin's statement of 4 Feb, VanHerck's recovery briefing of 6 Feb, Ryder's Yukon statement of 11 Feb, the Lake Huron statement and the Dalton-VanHerck briefing of 12 Feb, and Hicks's remarks of 10 Feb.
  - DOD News on the shootdown (`doc-dodnews-2023-02-04-f22-shoots-down-balloon`).
  - The Senate Appropriations hearing of 9 Feb (`doc-senate-2023-02-09-approps-prc-balloon-hearing`).
  - The White House briefing of 13 Feb and Biden's remarks of 16 Feb.
  - Canada's DND statements of 4 and 11 Feb.
  - Three PRC Foreign Ministry texts (3, 4 and 5 Feb).
- **Read as web text, press and commentary** (`verified`):
  - NBC (4, 14 and 18 Feb), CBC (11 Feb), USNI News, VOA (two stories, 14 Feb), CBS (17 Feb and 29 Jun), Time, NPR, Flying and Military Times.
  - The War Zone (15 Feb 2023, twice; 15 Nov 2024).
- **Known through quotation** (`secondary_only`):
  - NORTHCOM's recovery update of 17 Feb (the page refused automated fetches; quoted by NBC and CBS).
  - Trudeau's post of 11 Feb (via CBC).
  - Austin's and Milley's Brussels remarks (via NBC and VOA).
  - The RCMP releases of 16 and 17 Feb, the RCAF report of 16 Feb and the RCMP email of 13 Mar 2023 (via The War Zone and NPR).
  - CTV's two 2024 stories.
- **Sought:**
  - The senior defense official's background briefing of 4 Feb. Its substance is known through DOD News.
  - The transcript of Ryder's briefing of 29 Jun 2023. Its substance is known through CBS and Military Times.
- **Located, not viewed:** the PURSUE PR071 infrared video (`doc-pursue-dow-uap-pr071`).

Evidence copies are in the archive copy under `a local archive copy`. The records hold pointers only.

## 5. Analyses

| Analysis | Author, date | Reading | Responds to |
|---|---|---|---|
| `ana-dod-2023-02-02-prc-surveillance-balloon` | DoD, 2-3 Feb 2023 | A PRC surveillance balloon; limited added value; earlier crossings | |
| `ana-prc-mfa-2023-02-03-civilian-meteorological-airship` | PRC MFA, 3-4 Feb | A civilian research airship blown off course by force majeure | disagrees with DoD 2 Feb |
| `ana-dod-2023-02-04-balloon-purposeful-surveillance` | DoD, 4-10 Feb | A purposeful surveillance mission, manoeuvred; the weather account rejected | disagrees with MFA 3 Feb |
| `ana-prc-mfa-2023-02-05-overreaction` | PRC MFA, 5 Feb | Force against a civilian airship was an overreaction | disagrees with DoD 4 Feb |
| `ana-dod-2023-06-29-balloon-did-not-collect` | Ryder, 29 Jun | Could collect; did not while over the U.S. | revises DoD 4 Feb |
| `ana-dod-2023-02-12-objects-not-identified` | VanHerck (and Dalton), 12 Feb | Not identified; small, slow, wind-borne; downed out of caution; nothing ruled out | |
| `ana-wh-2023-02-13-wind-driven-no-indication-aliens` | Kirby (and Jean-Pierre), 13 Feb | No indication of aliens; no sign of manoeuvring; carried by the winds; surveillance not ruled out | partly agrees with DoD 12 Feb |
| `ana-wh-2023-02-14-leading-explanation-commercial-benign` | Kirby, 14 Feb | Leading explanation: commercial or research balloons | revises WH 13 Feb |
| `ana-biden-2023-02-16-likely-private-research-balloons` | Biden, 16 Feb | Most likely private, recreational or research balloons; not China's programme | agrees with WH 14 Feb |
| `ana-bowen-2023-02-yukon-k9yo-pico-balloon` | Bowen, Feb 2023 | The Yukon object was pico balloon K9YO-15 ("98% certainty") | agrees with Biden 16 Feb |
| `ana-nibbb-2023-02-17-no-link-without-recovery` | The balloon club, 17 Feb | No link can be claimed without debris | disagrees with Bowen |
| `ana-rcaf-2023-02-16-weather-and-pico-balloons` | RCAF report, 16 Feb (secondary_only) | Lake Huron possibly an NWS weather balloon from Michigan; the Yukon object a pico balloon | |
| `ana-rcmp-2023-lake-huron-debris-no-security-concern` | RCMP, 2023-24 (secondary_only) | Shore debris, including a weather-equipment module, of no national-security concern; link uncertain | |
| `ana-twz-2023-02-15-aaro-sidelined` | The War Zone, 15 Feb | AARO absent from the response; the FBI led recovery | partly agrees with WH 13 Feb |

## 6. Conflicts

| ID | Field | Versions |
|---|---|---|
| `cf-sd23-authorisation` | balloon: authorisation | 1 Feb (Austin) / plan approved 3 Feb, options asked 31 Jan (Dalton) |
| `cf-sd23-payload-size` | balloon: payload size | regional jet / jetliner / three school buses / multiple school buses |
| `cf-sd23-balloon-depth` | balloon: water depth | 47 ft / about 50 ft / about 45 ft / 60 ft |
| `cf-sd23-callsigns` | balloon: call signs | Frank 01 and Luke 01 / FRANK01 and FRANK02 |
| `cf-sd23-earlier-balloons` | balloon: earlier crossings | a handful known / NORAD did not detect them / found later |
| `cf-sd23-balloon-collection` | balloon: collection | limited added value / of intelligence value / did not collect |
| `cf-sd23-yukon-identified` | Yukon: identified? | military knew what it was (Gallant via CBC) / not identified (VanHerck, Biden) |
| `cf-sd23-yukon-place` | Yukon: place | central Yukon / Canadian Rockies |
| `cf-sd23-yukon-search-status` | Yukon: search | ended 17 Feb / appeared ongoing |
| `cf-sd23-montana-link` | Montana: link | reasonably connected / likely, not confirmed / a radar anomaly |
| `cf-sd23-lake-huron-detection` | Lake Huron: detection | Sunday morning / overnight / 11 Feb over Montana |
| `cf-sd23-lake-huron-shots` | Lake Huron: missiles | one shot described / first missed |
| `cf-sd23-lake-huron-debris` | Lake Huron: debris | none found / shore debris, link uncertain |
| `cf-sd23-objects-count` | event: count | two after the balloon (Grothman) / three |

The House hearing's `cf-hh23-shootdowns` (two or three objects) now points here.

## 7. Open questions

- `oq-sd23-three-objects`: what the three objects were.
- `oq-sd23-shore-debris`: whether the Lake Huron shore debris came from the object shot down on 12 Feb.
- `oq-sd23-montana-link`: what the Montana radar contact was.
- `oq-sd23-imagery`: what the PURSUE video and CTV's "UAP 23" image show.
- `oq-sd23-fbi-balloon`: what the FBI laboratory found.
- `oq-sd23-octagon`: where the "octagonal" description began.
- `oq-sd23-parameters`: the policy parameters Biden announced.

## 8. Narrative drift

| Topic | Earliest | Later |
|---|---|---|
| Objects after the balloon | three (DoD, 10-12 Feb) | "two subsequent" (Grothman, July 2023) |
| Payload size | a regional jet (6 Feb) | jetliner (9 Feb), three school buses (12-13 Feb), multiple school buses (16 Feb) |
| What the three were | not identified, nothing ruled out | no aliens; leading explanation benign; most likely private or research balloons |
| Balloon collection | limited added value; able to monitor sites | did not collect over the U.S. (June) |
| Yukon place | central Yukon | Canadian Rockies |
| Balloon's landing place | off South Carolina | "off the coast of North Carolina" (Anand) |
| Lake Huron missiles | one AIM-9X described | the first missed |
