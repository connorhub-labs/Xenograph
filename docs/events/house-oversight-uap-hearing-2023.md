# Worked example: House Oversight subcommittee hearing on UAP, 26 July 2023

> **Narrative:** the hearing in order, who said what, and what followed, is in [house-oversight-uap-hearing-2023-narrative.md](house-oversight-uap-hearing-2023-narrative.md).

The first **proceeding** worked from the government-releases list: a congressional hearing at which a former intelligence officer, David Grusch, testified under oath that he had been told of a multi-decade program to retrieve and reverse-engineer non-human objects, alongside two former Navy aviators, Ryan Graves and David Fravor, who described what aircrews saw. The record holds who took part, what each speaker said (with printed page numbers), which encounter events they cited, the Defense Department's and AARO director's answers, and the follow-ups through January 2026.

> **Records are authoritative.** This is the readable companion to `data/events/2023/house-oversight-uap-hearing-2023.yaml` (`evt-house-oversight-uap-hearing-2023`, `event_kind: proceeding`); where they disagree, the records win. Statements are attributed to their speakers: they are what was said, not findings about the events. Page numbers are the printed hearing's (`doc-house-2023-07-26-uap-hearing`, Serial No. 118-53). Times are Eastern Daylight Time.

<!-- xenograph:counts evt-house-oversight-uap-hearing-2023 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 0 | 0 Project Blue Book, 0 from other documents |
| Documents | 38 | 33 verified, 3 verified_ocr, 2 located |
| People | 21 | 21 named (public role or publicly tied to the case), 0 groups, 0 pseudonymous individuals |
| Analyses | 4 | 3 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 13 | 7 open, 6 resolved_by_primary |
| Open questions | 6 |  |
| Timeline entries | 17 |  |
| Participants | 19 |  |
| Statements | 51 |  |
| Topics cited | 23 | 13 related events |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. The hearing at a glance

| | |
|---|---|
| Title | "Unidentified Anomalous Phenomena: Implications on National Security, Public Safety, and Government Transparency" |
| Held by | Subcommittee on National Security, the Border, and Foreign Affairs, House Committee on Oversight and Accountability |
| Date and place | Wednesday 26 July 2023, Room 2154, Rayburn House Office Building |
| Time | noticed for 10:00 a.m. (`doc-house-2023-07-19-hearing-notice`); convened 10:06 a.m., adjourned 12:22 p.m. (printed record; `cf-hh23-start-time`, `cf-hh23-end-time`) |
| Printed record | Serial No. 118-53, GPO package CHRG-118hhrg53022; the committee's transcript on congress.gov (meeting 116282) has the same text |
| Video | committee YouTube KQ7Dw-739VY and C-SPAN program 630344 (`doc-house-2023-07-26-uap-hearing-video`; the wrap-up release links the wrong video, `cf-hh23-video-link`) |
| Chair / ranking member | Glenn Grothman / Robert Garcia |
| Witnesses | Ryan Graves (Americans for Safe Aerospace), David Grusch (former intelligence officer), Cdr. David Fravor (U.S. Navy, ret.) |
| Record inserts | Jeremy Corbell's "The UAP Puzzle" (`doc-corbell-2023-07-26-uap-puzzle`), George Knapp's statement (`doc-knapp-2023-07-26-statement`), a 2010 DIA reference document from the AAWSAP program (`doc-pursue-dow-uap-d132`; also in the 2026 PURSUE release), NewsNation's June 2023 Grusch article (`doc-newsnation-2023-06-11-grusch-interview`) |

## 2. Participants

Every participant is named: members and witnesses acting in public roles. First names come from the committee roster (p. II) and members' own releases.

| Person | Role | Affiliation as recorded |
|---|---|---|
| Glenn Grothman (`person:glenn-grothman`) | chair | Chairman of the subcommittee (Wisconsin) |
| Robert Garcia (`person:robert-garcia`) | member | Ranking minority member of the subcommittee (California) |
| Ryan Graves (`person:ryan-graves`) | witness | Executive Director, Americans for Safe Aerospace |
| David Grusch (`person:david-grusch`) | witness | Former National Reconnaissance Office Representative, UAP Task Force, Department of Defense (hearing record); Former Senior Intelligence Officer, NGA (his disclosure form) |
| David Fravor (`person:david-fravor`) | witness | Commander, U.S. Navy (Ret.), former commanding officer |
| Tim Burchett (`person:tim-burchett`) | member | Member of the full Oversight committee, waived on to the subcommittee (Tennessee) |
| Anna Paulina Luna (`person:anna-paulina-luna`) | member | Member of the full Oversight committee, waived on to the subcommittee (Florida) |
| Jared Moskowitz (`person:jared-moskowitz`) | member | subcommittee member (Florida) |
| Virginia Foxx (`person:virginia-foxx`) | member | subcommittee member (North Carolina) |
| Maxwell Frost (`person:maxwell-frost`) | member | subcommittee member (Florida) |
| James Comer (`person:james-comer`) | member | full committee chairman, ex officio; yielded his time to Rep. Burchett |
| Matt Gaetz (`person:matt-gaetz`) | member | Member of the full Oversight committee, waived on to the subcommittee (Florida) |
| Alexandria Ocasio-Cortez (`person:alexandria-ocasio-cortez`) | member | Member of the full Oversight committee, waived on to the subcommittee (New York) |
| Andy Biggs (`person:andy-biggs`) | member | subcommittee member (Arizona) |
| Eric Burlison (`person:eric-burlison`) | member | Member of the full Oversight committee, waived on to the subcommittee (Missouri) |
| Nancy Mace (`person:nancy-mace`) | member | subcommittee member (South Carolina) |
| Nick Langworthy (`person:nick-langworthy`) | member | Member of the full Oversight committee, waived on to the subcommittee (New York) at p. 35; his questions start at p. 41 |
| Andy Ogles (`person:andy-ogles`) | member | Member of the full Oversight committee, waived on to the subcommittee (Tennessee) |
| Jamie Raskin (`person:jamie-raskin`) | member | full committee ranking member, ex officio |

Two officials who did not attend are in the record because they answered it: DoD spokesperson Susan Gough (`person:susan-gough`) and AARO director Sean Kirkpatrick (`person:sean-kirkpatrick`).

## 3. What was said

The record holds 51 attributed statements (`proceeding.statements`), each with its printed pages. In outline:

- **Opening (pp. 1-9).** Grothman framed the hearing around transparency, AARO's classified budget, NASA's study and the cost of the early-2023 shoot-downs; Burchett and Luna (waived on) spoke next, Luna saying members had been refused a classified briefing with Grusch before the hearing (p. 5); Garcia and Moskowitz spoke for the minority, Garcia noting that classified matters could not be discussed in open session.
- **Graves (pp. 10-11 and after).** UAP are routine but under-reported; since 2021 UAP video is classified Secret or above; his squadron's radar detections off Virginia Beach from 2014 and a near miss in warning area W-72 with "a dark gray or a black cube inside of a clear sphere" (p. 47). Later answers added the Vandenberg report of about 2003 (p. 24), objects at zero airspeed in category-four hurricane winds (pp. 17-19), and his estimate that about 5 percent of sightings are reported (p. 39).
- **Grusch (pp. 11-12 and after).** His service (USAF; NRO reservist on the UAP Task Force 2019-2021; NGA 2021-2023), his May 2022 filing with the Intelligence Community Inspector General, and his statement that he was told in his official duties of "a multi-decade UAP crash retrieval and reverse engineering program" to which he was denied access. Under questioning he said the government has UAP "based on interviewing over 40 witnesses over 4 years" (p. 19), that people had been harmed (p. 20) and colleagues injured (p. 36), that "biologics" came with some recoveries (p. 40), that the government has known since the 1930s (pp. 30-31), and that "I have actually never seen anything personally" (p. 39); asked whether he had seen the spacecraft, he said he could describe what he had seen firsthand only behind closed doors, and of the bodies, "That is something I have not witnessed myself" (p. 36). He said details were for closed session or the inspector general.
- **Fravor (pp. 12-15 and after).** The 14 November 2004 encounter off USS Nimitz as commanding officer of VFA-41: a white, wingless, Tic Tac-shaped object about 40 feet long over disturbed water that turned to meet his jet and vanished, then was reported at the CAP point; the radar jamming of the second jet (pp. 20-21, 38); and how the account reached the New York Times in 2017.
- **Members' questions (pp. 15-50).** Comer yielded his time to Burchett, who said he, Gaetz and Luna had been turned away at Eglin (p. 30); Ocasio-Cortez asked about contractors; Biggs raised the Phoenix Lights; Gaetz described an Eglin crew's encounter with an orb over the Gulf of Mexico and said he had seen a photograph of it (pp. 37-39); Mace asked about Roswell and a witness list; Langworthy confirmed Fravor's account; Ogles put yes-or-no questions on reconnaissance, threat and nuclear interest; Raskin asked each witness about his own encounters.

Use the `proceeding_statements` table for the full list (AGENTS.md section 9).

## 4. Events cited

Each encounter the speakers or the record inserts named is linked; where the archive had no record, a **stub** was created (`record_status: stub`, `referenced_by: evt-house-oversight-uap-hearing-2023`). Stubs are placeholders: their one-paragraph descriptions repeat what the hearing said and have not been checked further. Rows marked "compiled since" are no longer stubs.

| Topic | Raised by | Source, pages | Record status |
|---|---|---|---|
| Nimitz carrier group 'Tic Tac' encounter, 14 November 2004 (`evt-nimitz-tic-tac-2004-11-14`) | David Fravor | `doc-house-2023-07-26-uap-hearing`, pp. 12-16, 20-21, 25, 41-42 | compiled since |
| UAP reports by Navy aircrew off Virginia Beach and the East Coast, 2014-2015 (`evt-virginia-beach-2014`) | Ryan Graves | `doc-house-2023-07-26-uap-hearing`, pp. 10-11, 17, 19, 22, 38-39, 46-47 | compiled since |
| Red square object reported at Vandenberg Air Force Base, California, about 2003 (`evt-vandenberg-2003`) | Ryan Graves | `doc-house-2023-07-26-uap-hearing`, pp. 24, 32 | compiled since |
| Objects reported by an Eglin Air Force Base pilot over the Gulf of Mexico, 26 January 2023 (`evt-eglin-gulf-2023`) | Matt Gaetz | `doc-house-2023-07-26-uap-hearing`, pp. 3, 30, 37-39 | compiled |
| Phoenix Lights, Arizona, 1997 (`evt-phoenix-lights-1997`) | Andy Biggs | `doc-house-2023-07-26-uap-hearing`, p. 34 | compiled since |
| Roswell, New Mexico, 1947: the 'flying disc' recovery and its retellings (`evt-roswell-1947`) | Anna Paulina Luna | `doc-house-2023-07-26-uap-hearing`, p. 4 | complete |
| Roswell, New Mexico, 1947: the 'flying disc' recovery and its retellings (`evt-roswell-1947`) | Nancy Mace | `doc-house-2023-07-26-uap-hearing`, p. 39 | complete |
| Chinese balloon and high-altitude objects shot down over North America, early 2023 (`evt-shootdowns-2023`) | Glenn Grothman | `doc-house-2023-07-26-uap-hearing`, pp. 2, 27-28, 35, 39 | compiled since |
| Jimmy Carter's UFO report, Georgia, 1969 (`evt-carter-georgia-1969`) | Glenn Grothman | `doc-house-2023-07-26-uap-hearing`, p. 2 | compiled since |
| A "commercial aircraft" (in the FAA report, business jet LXJ359) with instrument failures under a light near Kessel, West Virginia, 21 April 2022 (`evt-west-virginia-airliner-2022`) | Ryan Graves | `doc-graves-2023-07-26-written-testimony` | compiled |
| 'Go Fast' video email, Theodore Roosevelt strike group exercise, January 2015 (`evt-gofast-roosevelt-2015-01`) | Ryan Graves | `doc-graves-2023-07-26-written-testimony` | compiled since |
| Malmstrom Air Force Base missile shutdowns, Montana, 1967 (`evt-malmstrom-1967`) | (record insert) | `doc-newsnation-2023-06-11-grusch-interview` | compiled since |
| Reported recovery of an object at Magenta, Italy, 1933 (`evt-magenta-1933`) | (record insert) | `doc-newsnation-2023-06-11-grusch-interview` | compiled since |
| Roswell, New Mexico, 1947: the 'flying disc' recovery and its retellings (`evt-roswell-1947`) | (record insert) | `doc-newsnation-2023-06-11-grusch-interview` | complete |
| Reported UFO incident at a Soviet ICBM base in Ukraine (date not given) (`evt-ukraine-icbm-base`) | (record insert) | `doc-knapp-2023-07-26-statement` | compiled (Dec 2026) |
| A multi-decade crash-retrieval and reverse-engineering program (Grusch's claim) | David Grusch | `doc-house-2023-07-26-uap-hearing`, pp. 12, 19, 25-26, 30-31, 36, 40 | text only |
| Gerald Ford's UFO claim in 1966, as Chairman Grothman described it | Glenn Grothman | `doc-house-2023-07-26-uap-hearing`, p. 2 | text only |
| Commercial pilots' reports north of Hawaii and over the North Atlantic | Ryan Graves | `doc-house-2023-07-26-uap-hearing`, pp. 11, 18 | text only |
| NASA's independent UAP study, the 2020 DoD video release, the 2021 ODNI report and the Galileo Project | Maxwell Frost | `doc-house-2023-07-26-uap-hearing`, pp. 28-29 | text only |
| The 1971 US-USSR agreement on measures to reduce the risk of nuclear war | David Grusch | `doc-house-2023-07-26-uap-hearing`, p. 45 | text only |
| 45 engagements between Russian warplanes and UFOs reported to Knapp by Col. Boris Sokolov | (record insert) | `doc-knapp-2023-07-26-statement` | text only |
| A 2022 drone video of a UAP in the Middle East | (record insert) | `doc-newsnation-2023-06-11-grusch-interview` | text only |
| The Navy's Range Fouler reports and AARO reporting | Ryan Graves | `doc-house-2023-07-26-uap-hearing`, pp. 21, 34 | text only |

Related stubs from the 2026 PURSUE release: the Lake Huron shoot-down of 12 February 2023 (`evt-lake-huron-shootdown-2023-02-12`, part of the February 2023 shoot-downs) and an Eglin aircrew observation of 13 February 2023 (`evt-eglin-afb-2023-02-13`), which may or may not be the encounter Gaetz described (`oq-hh23-eglin-pursue`). The Air Force's 2024 FOIA release dates Gaetz's encounter to 26 January 2023; the same release includes the intelligence report on the 13 February observation (`oq-eglin23-pursue-link`).

## 5. Responses and interpretations

Four analyses, each attributed:

| Analysis | Author | Gist | What complicates it |
|---|---|---|---|
| `ana-dod-2023-07-26-gough-no-verifiable-information` | Susan Gough for DoD | Investigators had found no verifiable information that programs to possess or reverse-engineer extraterrestrial materials existed | The same wording was given to Fox News on 6 June 2023 (`doc-fox-2023-06-06-pentagon-denies-retrieval`), so it does not answer the testimony itself; AP noted it did not cover objects not suspected of being extraterrestrial |
| `ana-dod-2023-07-gough-no-harm-information` | Susan Gough for DoD | DoD had no information that anyone had been harmed or killed for providing UAP information | Grusch gave no specifics in open session, citing an open reprisal investigation (p. 20) |
| `ana-kirkpatrick-2023-07-27-memo` | Sean Kirkpatrick (DoD said: personal capacity) | The hearing was insulting to AARO's staff; AARO had found no evidence of a reverse-engineering program; the central source had refused to talk to AARO | Grusch said he spoke with Kirkpatrick in April 2022 and took his information to the inspectors general and intelligence committees (pp. 19, 23) |
| `ana-impey-2023-07-27-hearing-review` | Chris Impey (University of Arizona), The Conversation | The testimony did not produce evidence that changes the understanding of UAP | If true, routine incursions would be a concern whatever their origin |

The DoD Inspector General's UAP evaluation (`doc-dodig-2024-01-24-uap-evaluation`) found no comprehensive DoD policy on UAP but did not address the retrieval claims; it is held as a document, not an analysis of the hearing.

## 6. Timeline

| When | What |
|---|---|
| May 25, 2022 | Grusch's attorneys file an urgent-concern disclosure and reprisal complaint with the Intelligence Community Inspector General. (`doc-grusch-icig-2022-05-25-urgent-concern`) |
| Jun 6, 2023 | DoD spokesperson Susan Gough tells Fox News that AARO has found no verifiable information to substantiate claims of retrieval or reverse-engineering programs. (`doc-fox-2023-06-06-pentagon-denies-retrieval`) |
| Jun 11, 2023 | NewsNation publishes its interview with Grusch (later entered into the hearing record). (`doc-newsnation-2023-06-11-grusch-interview`) |
| Jul 19, 2023 | Chairman Comer gives notice of the hearing for 26 July at 10:00 a.m.; the committee posts its hearing page. (`doc-house-2023-07-19-hearing-notice`, `doc-oversight-2023-07-19-hearing-page`) |
| Jul 21, 2023 | Committee staff memo on the hearing's purpose and witnesses. (`doc-house-2023-07-21-hearing-memo`) |
| Jul 22-24, 2023 | The three witnesses sign their Truth in Testimony forms (Fravor 22, Grusch 23, Graves 24 July). (`doc-house-2023-07-26-witness-bios-ttf`) |
| Jul 26, 2023, 10:06 a.m. | The subcommittee convenes in 2154 Rayburn; opening statements, then the three witnesses' oral statements and questions. (`doc-house-2023-07-26-uap-hearing`, `doc-house-2023-07-26-uap-hearing-video`) |
| Jul 26, 2023, 12:22 p.m. | The subcommittee adjourns. (`doc-house-2023-07-26-uap-hearing`) |
| Jul 26, 2023 | Same-day releases (majority wrap-up, Grothman, Garcia, Burchett); AP quotes DoD's Gough statement. (`doc-oversight-2023-07-26-hearing-wrap-up`, `doc-grothman-2023-07-26-opening-statement`, `doc-garcia-2023-07-26-opening-statement`, `doc-burchett-2023-07-26-statement-after-hearing`, `doc-ap-2023-07-26-whistleblower-hearing`) |
| Jul 27, 2023 | Kirkpatrick writes his memo; morning papers carry AP and New York Times stories; The Conversation publishes Impey's article. (`doc-twz-2023-07-28-kirkpatrick-memo`, `doc-startribune-2023-07-27-nyt-hearing`, `doc-torontostar-2023-07-27-hearing`, `doc-conversation-2023-07-27-impey`, `doc-npr-2023-07-27-biologics`) |
| Jul 28, 2023 | Kirkpatrick's memo circulates; DoD says it gives his personal opinions as a private citizen; Reps. Burchett, Gaetz, Luna and Moskowitz ask Speaker McCarthy for a select committee; Gaetz calls for the Eglin images to be subpoenaed. (`doc-twz-2023-07-28-kirkpatrick-memo`, `doc-ap-2023-07-29-kirkpatrick-insulting`, `doc-burchett-2023-07-28-letter-speaker`, `doc-kutv-2023-07-28-gaetz-subpoena`, `doc-pnj-2023-07-28-gaetz-eglin`, `doc-latimes-2023-07-28-eghigian`) |
| Jul 29-30, 2023 | AP reports the Kirkpatrick memo and a second Gough statement; further coverage (Guardian, Hawaii Tribune-Herald, Tampa Bay Times, San Luis Obispo Tribune). (`doc-ap-2023-07-29-kirkpatrick-insulting`, `doc-guardian-2023-07-29-hearing`, `doc-hawaiitrib-2023-07-29-impey`, `doc-slotribune-2023-07-30-red-ufo`, `doc-tbtimes-2023-07-29-luna`) |
| Aug 2, 2023 | The Conversation corrects the date of the hearing in Impey's article. (`doc-conversation-2023-07-27-impey`) |
| Aug 22, 2023 | Burchett launches a UAP caucus; six members write to Inspector General Monheim about the retrieval programs. (`doc-burchett-2023-08-22-uap-caucus-icig`) |
| Jan 12, 2024 | The Intelligence Community Inspector General gives members a closed briefing on Grusch's allegations. (`doc-cbs-2024-01-12-icig-briefing`) |
| Jan 25, 2024 | DoD Inspector General releases the unclassified summary of its UAP evaluation (DODIG-2023-109, dated 24 January). (`doc-dodig-2024-01-24-uap-evaluation`) |
| Jan 7, 2026 | DoD OIG releases under FOIA a PPD-19 reprisal investigation report (complainant redacted; not substantiated). (`doc-dodoig-2026-01-07-reprisal-foia`) |

## 7. Source register

Thirty-eight documents. Evidence copies (about 150 files, listed in `INDEX.tsv`: file, source URL, bytes, sha256, date retrieved) are in the archive copy at `a local archive copy`; the committee's YouTube video is in the archive copy under `a local archive copy`. Newspaper page images stay on A local copy (Newspapers.com) and are never committed.

| Document | Date | Availability |
|---|---|---|
| `doc-house-2023-07-26-uap-hearing`: Unidentified Anomalous Phenomena: Implications on National Security, Public Safety, and Government Transparency | 2023-07-26 | verified |
| `doc-house-2023-07-26-uap-hearing-video`: Video of the 26 July 2023 UAP hearing | 2023-07-26 | located |
| `doc-house-2023-07-19-hearing-notice`: Subcommittee Hearing Notice | 2023-07-19 | verified |
| `doc-house-2023-07-21-hearing-memo`: Memorandum: hearing on unidentified anomalous phenomena | 2023-07-21 | verified |
| `doc-graves-2023-07-26-written-testimony`: Ryan Graves / Americans for Safe Aerospace Written Testimony | 2023-07-26 | verified |
| `doc-grusch-2023-07-26-written-statement`: Opening Statement; Closing Statement (David Charles Grusch) | 2023-07-26 | verified |
| `doc-fravor-2023-07-26-written-statement`: David Fravor Statement for the House Oversight Committee | 2023-07-26 | verified |
| `doc-house-2023-07-26-witness-bios-ttf`: Witness biographies and Truth in Testimony disclosure forms | 2023-07-26 | verified |
| `doc-corbell-2023-07-26-uap-puzzle`: THE UAP PUZZLE: Anthropocentrism & Avoiding Strategic Surprise | 2023-07-26 | verified_ocr |
| `doc-knapp-2023-07-26-statement`: STATEMENT TO CONGRESS by George Knapp | 2023-07-26 | verified_ocr |
| `doc-pursue-dow-uap-d132`: DOW-UAP-D132, AAWSAP DIRD, Advanced Space Propulsion Based on Vacuum (Spacetime Metric) Engineering, March 2010 | 2010-03-29 | located |
| `doc-newsnation-2023-06-11-grusch-interview`: We are not alone: The UFO whistleblower speaks | 2023-06-11 | verified |
| `doc-oversight-2023-07-19-hearing-page`: Unidentified Anomalous Phenomena: Implications on National Security, Public Safety, and Government Transparency | 2023-07-19 | verified |
| `doc-oversight-2023-07-26-hearing-wrap-up`: Hearing Wrap Up: Lack of Transparency and Reporting Mechanisms Have Eroded Public Trust in Government's Handling of UAP Encounters | 2023-07-26 | verified |
| `doc-garcia-2023-07-26-opening-statement`: Ranking Member Garcia's Opening Statement at Subcommittee Hearing on Unidentified Anomalous Phenomena (UAP) | 2023-07-26 | verified |
| `doc-grothman-2023-07-26-opening-statement`: Grothman: Lack of Transparency on UAPs has Eroded Public Trust | 2023-07-26 | verified |
| `doc-burchett-2023-07-26-statement-after-hearing`: Congressman Burchett's statement after UAP hearing held by House Oversight Committee | 2023-07-26 | verified |
| `doc-grusch-icig-2022-05-25-urgent-concern`: DISCLOSURE OF URGENT CONCERN(S); COMPLAINT OF REPRISAL | 2022-05-25 | verified_ocr |
| `doc-ap-2023-07-26-whistleblower-hearing`: Whistleblower tells Congress the U.S. is concealing 'multi-decade' program that captures UFOs | 2023-07-26 | verified |
| `doc-ap-2023-07-29-kirkpatrick-insulting`: Congress' UFO hearing was so 'insulting' to the Pentagon official who leads investigations into mysterious objects that he posted on his personal LinkedIn page | 2023-07-29 | verified |
| `doc-twz-2023-07-28-kirkpatrick-memo`: Pentagon UFO Boss Fires Back At Whistleblower Allegations | 2023-07-28 | verified |
| `doc-fox-2023-06-06-pentagon-denies-retrieval`: Pentagon denies secret UFO retrieval program after whistleblower bombshell | 2023-06-06 | verified |
| `doc-startribune-2023-07-27-nyt-hearing`: Conspiracy theories abound at hearing on UFOs | 2023-07-27 | verified |
| `doc-torontostar-2023-07-27-hearing`: UFO hearing story (Toronto Star, 27 July 2023, p. A12) | 2023-07-27 | verified |
| `doc-slotribune-2023-07-30-red-ufo`: Red UFO hovered over Vandenberg Air Force Base, witness says | 2023-07-30 | verified |
| `doc-conversation-2023-07-27-impey`: Whistleblower calls for government transparency as Congress digs for the truth about UFOs | 2023-07-27 | verified |
| `doc-hawaiitrib-2023-07-29-impey`: Congress digs for the truth about UFOs | 2023-07-29 | verified |
| `doc-guardian-2023-07-29-hearing`: UFO hearing story (The Guardian, 29 July 2023, p. 25) | 2023-07-29 | verified |
| `doc-latimes-2023-07-28-eghigian`: Don't expect Congress to find consensus on UFOs or aliens | 2023-07-28 | verified |
| `doc-pnj-2023-07-28-gaetz-eglin`: Gaetz and the Eglin UAP report (Pensacola News Journal, 28 July 2023, p. A3) | 2023-07-28 | verified |
| `doc-tbtimes-2023-07-29-luna`: Rep. Luna and the UAP hearing (Tampa Bay Times, 29 July 2023, pp. 1A and 5A) | 2023-07-29 | verified |
| `doc-kutv-2023-07-28-gaetz-subpoena`: Gaetz calls for subpoena of images depicting potential UFO encounter off Gulf Coast | 2023-07-28 | verified |
| `doc-npr-2023-07-27-biologics`: U.S. recovered non-human 'biologics' from UFO crash sites, former intel official says | 2023-07-27 | verified |
| `doc-burchett-2023-07-28-letter-speaker`: Rep. Burchett joins colleagues in sending letter to Speaker McCarthy on UAPs | 2023-07-28 | verified |
| `doc-burchett-2023-08-22-uap-caucus-icig`: Rep. Burchett launches UAP caucus, leads letter to Intelligence Community Inspector General about UAP retrieval programs | 2023-08-22 | verified |
| `doc-cbs-2024-01-12-icig-briefing`: Lawmakers investigating UAPs, or UFOs, remain frustrated after closed-door briefing with government watchdog | 2024-01-12 | verified |
| `doc-dodig-2024-01-24-uap-evaluation`: Evaluation of the DoD's Actions Regarding Unidentified Anomalous Phenomena (DODIG-2023-109), unclassified summary | 2024-01-24 | verified |
| `doc-dodoig-2026-01-07-reprisal-foia`: DoD OIG FOIA release DODOIG-2025-000932 (PPD-19 reprisal investigation report, released in part) | 2026-01-07 | verified |

## 8. Conflicts

| ID | What | Status | Versions |
|---|---|---|---|
| `cf-hh23-start-time` | When the hearing began. | resolved_by_primary | 10:00 a.m. ET (scheduled); 10:06 a.m. (convened); "from 10 a.m." (livestream) |
| `cf-hh23-end-time` | When the hearing ended. | resolved_by_primary | 12:22 p.m. (adjourned); "to around 12:30 p.m."; 2 h 18 min (C-SPAN listing) |
| `cf-hh23-grusch-title` | How the hearing record and press describe Grusch's position. | open | Former National Reconnaissance Office Representative, UAP (Aerial/Anomalous) Phenomena Task Force, Department of Defense; Former Senior Intelligence Officer, National Geospatial-Intelligence Agency; on a "U.S. Air Force UAP Task Force from 2019 to 2021" |
| `cf-hh23-grusch-nga-dates` | Grusch's dates at NGA. | resolved_by_primary | "from 2021 to 2025, excuse me, 2023" (oral, self-corrected); 2021-2023; Nov 2021 - Apr 2023 |
| `cf-hh23-w72-distance` | The distances in Graves's W-72 account. | open | the object came within 50 feet of the lead aircraft; 5-15 feet in diameter; the two jets were "only 100 feet apart" as they crossed the entry point |
| `cf-hh23-graves-speed` | The top speed Graves gave for the objects. | open | up to Mach 1; Mach 1.1-1.2; up to Mach 2 |
| `cf-hh23-fravor-geometry` | Where the CAP point lay relative to the encounter. | open | the CAP point was roughly 40 miles south of USS Nimitz, and the object reappeared there "roughly 60 miles east"; the object was at the CAP point "roughly 60 miles away in less than a minute" |
| `cf-hh23-video-release` | Who released the 2004 targeting-pod video, and when. | open | released in 2017; released by the Department of Defense in 2017; released by DoD in 2020 |
| `cf-hh23-shootdowns` | How many objects were shot down after the Chinese balloon. | open | the balloon and two subsequent UAP shoot-downs; three UAP shot down over several days after the balloon |
| `cf-hh23-vandenberg-shape` | The shape of the object in the Vandenberg report. | open | a red square about 100 yards across; a red cube about a football field wide |
| `cf-hh23-hearing-date` | The date of the hearing as printed. | resolved_by_primary | 26 July 2023; "June 26, 2023" |
| `cf-hh23-burchett-state` | Which state Rep. Burchett represents. | resolved_by_primary | Tennessee; "Florida's Tim Burchett" |
| `cf-hh23-video-link` | Which video is the hearing. | resolved_by_primary | YouTube KQ7Dw-739VY (embedded on the hearing page); YouTube xP5L7dgRiB0 (linked from the wrap-up release; a 27 April 2023 health-care hearing) |

## 9. How details drifted

| Topic | Earliest | Later |
|---|---|---|
| The date of the hearing | 26 July 2023 (notice and printed record) | "June 26, 2023" in The Conversation's article as first published and in its 29 July print reprint; corrected online on 2 August |
| Grusch's position | NRO representative to the UAP Task Force (memo, record) / NGA senior intelligence officer (his own form) | on a "U.S. Air Force UAP Task Force" (San Luis Obispo Tribune, 30 July); "part of the Pentagon's UAP Task Force" (NPR); "retired U.S. Air Force Maj." (Pensacola News Journal, 28 July) |
| Who released the Nimitz video | DoD released the Navy videos in 2020 (Rep. Frost, p. 28) | "released in 2017" (Fravor's statement); "released by the Department of Defense in 2017" (Impey) |
| Rep. Burchett's state | Tennessee | "Florida's Tim Burchett" (Toronto Star) |

## 10. Claims ledger

| Claim | As the record stands |
|---|---|
| The U.S. government possesses UAP and runs a multi-decade crash-retrieval and reverse-engineering program. | Grusch's sworn testimony, based on interviewing over 40 witnesses over four years; he said he has not seen anything personally (pp. 19, 39). DoD said it had no verifiable information that such programs existed; Kirkpatrick said AARO had found no evidence. |
| Non-human biologics came with some recoveries. | Grusch's testimony, attributed to people with direct knowledge (p. 40); no document or image was presented. |
| People were harmed to conceal the program. | Grusch said yes (p. 20) and that colleagues were injured (p. 36); DoD said it had no information that anyone had been harmed or killed. |
| Navy aircrew off the East Coast encountered UAP routinely from 2014. | Graves's testimony and written statement; no squadron safety report or radar data has been read for this record. |
| Members were refused a classified briefing with Grusch before the hearing and were turned away at Eglin. | Said by Reps. Luna (p. 5) and Burchett (pp. 20-21, 30). For Eglin, a Pentagon statement says the members were briefed and only Gaetz had the access for part of it (`ana-dod-2023-07-21-eglin-visit-statement`); no executive-branch account of the Grusch briefing read. |

## 11. Open questions

- `oq-hh23-closed-session`: Did members get the classified session with Grusch that several asked for, and what came of the inspector general's January 2024 briefing?
- `oq-hh23-eglin-images`: Were the Eglin image and radar data Rep. Gaetz described given to the committee or released?
- `oq-hh23-eglin-pursue`: Is the Eglin encounter Rep. Gaetz described the same as the Eglin aircrew observation of 13 February 2023 catalogued in the 2026 PURSUE release? The 2024 FOIA release and AARO date Gaetz's encounter to 26 January 2023, and the FOIA set includes the 13 February report's IIR number; no source says whether the two are related.
- `oq-hh23-reprisal-report`: Is the DoD OIG reprisal report released in January 2026 about Grusch's complaint? The report redacts the complainant; The Black Vault infers it is Grusch, and its dates (27 May 2022) are close to his filing (25 May 2022), but no source read here confirms it.
- `oq-hh23-aaro-hrr`: How does AARO's Historical Record Report Vol. 1 (March 2024) answer the claims made at this hearing?
- `oq-hh23-witness-list`: Did Grusch give the committee the cooperative and hostile witness list he offered (p. 41), and did the committee receive written answers within the five legislative days (p. 50)?

## 12. What this proceeding adds to the design

- The first `event_kind: proceeding` built from a full printed record: 19 participants with roles, 51 statements with pages, 23 topics cited (15 citations of 13 distinct events, 8 text topics).
- Stubs created on the way (ten), or existing stubs reused (the Nimitz and Go Fast stubs from the November 2024 hearing), so every cited encounter has a page with "Discussed in" pointing back here.
- Responses kept as analyses about the proceeding, not about the events: DoD and AARO answered the testimony, they did not evaluate the 2004 or 2014 encounters.
- Press drift recorded as `narrative_drift` (the date printed as "June 26", Grusch's agency, who released the Nimitz video, Burchett's state).
