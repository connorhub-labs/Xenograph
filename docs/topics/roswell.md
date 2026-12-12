# Roswell: topic hub

The record is `top-roswell` (`data/topics/roswell.yaml`). Where this page and the records differ, the records win.
The hub lists what the archive holds on Roswell as UFO literature uses the name, and what it does not have yet. The
1947 event itself is compiled in `evt-roswell-1947`; its write-up is [docs/events/roswell-1947.md](../events/roswell-1947.md)
and its full account is [roswell-1947-narrative.md](../events/roswell-1947-narrative.md). The 1994-1995 official reports
have their own write-up, [af1994-gao1995-roswell-reports.md](../events/af1994-gao1995-roswell-reports.md).

<!-- xenograph:counts top-roswell -->
| Kind | Count | Breakdown |
|---|---|---|
| Events | 10 | 5 encounters, 5 proceedings, 2 stubs |
| Claims | 11 | 3 testimony_claim, 3 identification, 2 allegation, 2 other, 1 theory |
| Documents | 96 | 42 verified, 16 located, 14 verified_ocr, 13 secondary_only, 11 known_unlocated |
| People | 59 |  |
| Collections | 2 |  |
| Analyses | 41 |  |
| Gaps (not in the archive yet) | 17 | 9 document, 2 analysis, 2 source_hunt, 2 other, 1 event, 1 claim |
| Timeline entries | 38 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## What the topic covers

The 1947 record is short. A rancher brought debris from a ranch near Corona to the sheriff in Roswell. On 8 July the
base announced a recovered "flying disc", and the same day Eighth Air Force in Fort Worth identified the material as a
weather balloon with a radar target (`doc-rdr-1947-07-08-raaf-captures`, `doc-fbi-1947-07-08-dallas-teletype`,
`ana-raaf-1947-07-08-flying-disc-release`, `ana-ramey-newton-1947-07-08-rawin-target`). Almost everything else on this
page was written from 1978 onward. The hub records each layer as a claim, with its first appearance, its versions and
the arguments on each side:

| Claim | Kind | First found | Record |
|---|---|---|---|
| A non-earthly object crashed and was recovered by the military | theory | Stringfield, MUFON UFO Journal, Aug 1978 ("Major J.M.") | `clm-roswell-crashed-saucer-recovery` |
| The balloon shown in Ramey's office was a cover | allegation | Marcel to Bob Pratt, 8 Dec 1979 | `clm-roswell-balloon-cover-story` |
| The debris had properties unlike any balloon material | testimony claim | Marcel to Pratt, 8 Dec 1979 | `clm-roswell-debris-unusual-properties` |
| Bodies were recovered with the object | testimony claim | Barnett, second-hand, in Berlitz and Moore, Oct 1980 | `clm-roswell-alien-bodies` |
| A second crash with bodies on the Plains of San Agustin | testimony claim | Barnett, in Berlitz and Moore, Oct 1980 | `clm-roswell-plains-san-agustin` |
| The debris came from a Project Mogul balloon train (Flight 4) | identification | Pflock's FUFOR report or the Air Force report, both 1994 (order open) | `clm-roswell-mogul-flight-4` |
| Film of an autopsy on a Roswell body | other | Santilli's London screening, 5 May 1995 | `clm-alien-autopsy-film` |
| Roswell technology was passed to U.S. industry (Corso) | allegation | Corso and Birnes, June 1997 | `clm-roswell-reverse-engineering-corso` |
| The body accounts came from 1950s dummy drops and accidents | identification | Air Force, *Case Closed*, 24 Jun 1997 | `clm-roswell-dummies-and-accidents` |
| The paper in Ramey's hand mentions victims of a wreck | other | Johnson and Regehr, 1998 | `clm-ramey-memo-reading` |
| The bodies were people used in a secret project | identification | Redfern, 2005 | `clm-roswell-human-test-subjects` |

"First found" means the earliest appearance the archive has found, not the earliest there is. Several first
appearances rest on documents the archive has not read (see the source mix below).

## The layers, in order

**The 1947 record.** The base release survives in wire and newspaper copy, along with the *Roswell Daily Record*'s
interview with Mac Brazel (`doc-rdr-1947-07-09-harassed-rancher`), the Fort Worth photographs of Gen. Roger Ramey and
Maj. Jesse Marcel with the balloon and radar-target debris (`doc-uta-1947-07-08-star-telegram-photos`, located, not
read), the FBI teletype relaying Eighth Air Force, and the 509th's monthly history (`doc-509th-1947-07-history`). The
event record holds the reports, the 15 source conflicts (`cf-rw-*`) and the timeline.

**The revival, 1978-1980.** Stanton Friedman got the Marcel lead in early 1978. When and from whom is disputed
(`cf-rw-friedman-contact`), and the hub's February 1978 date rests only on secondary summaries. Leonard Stringfield
printed the account in August 1978 with the officer named only as "Major J.M."
(`doc-stringfield-1978-08-muj-retrievals-pt2`, secondary_only). Whether that article is the same item as the
Stringfield "status report" already in the archive is left open (`doc-stringfield-1978-status-report`,
`oq-rwc-stringfield-talk`). Marcel told Bob Pratt on 8 December 1979 that the debris was not from Earth
(`doc-pratt-1979-12-08-marcel-interview`, `ana-marcel-1979-not-from-earth`). The *National Enquirer* article from that
interview is dated 26 or 28 February 1980 depending on the source (`cf-rw-enquirer-date`). In October 1980 Charles
Berlitz and William L. Moore's *The Roswell Incident* (`doc-berlitz-moore-1980-roswell-incident`,
`ana-berlitz-moore-1980-crash-coverup`) joined the ranch debris to a second-hand story, credited to the late Grady
"Barney" Barnett, of an object and small bodies on the Plains of San Agustin. The book has not been read; its content
here comes from secondary summaries.

**The investigators' decade, 1989-1994.** NBC's *Unsolved Mysteries* segment of 20 September 1989
(`doc-unsolved-mysteries-1989-09-20-roswell`) brought the story to television and new witnesses forward: mortician Glenn
Dennis, Gerald Anderson, Frank Kaufmann and later Jim Ragsdale (versions on `clm-roswell-alien-bodies`). Two research
teams built rival versions:
- Kevin Randle and Donald Schmitt (`doc-randle-schmitt-1991-ufo-crash-at-roswell`, `doc-randle-schmitt-1994-truth-about`,
  `ana-randle-schmitt-1994-impact-site`) put the object at an impact site north of Roswell around 4 July. They traced the
  San Agustin story to one uncorroborated source and left it out.
- Friedman and Don Berliner (`doc-friedman-berliner-1992-crash-at-corona`, `ana-friedman-berliner-1992-two-crashes`) argued
  for two crashes, debris near Corona and an object with bodies at San Agustin.

The publisher of the 1994 Randle and Schmitt book is given as M. Evans by booksellers and as Avon by one Air Force
document (a note on the document record). Thomas Carey's IUR articles went looking for the archaeologists said to have
been at San Agustin and named Curry Holden as his candidate (`doc-carey-1993-iur-archaeologists`,
`doc-carey-1994-01-iur-archaeologists`). Walter Haut, the 1947 press officer, signed his first affidavit on 14 May 1993
(`doc-haut-1993-05-14-affidavit`, `ana-haut-1993-craft-from-space`). Showtime's film *Roswell*, based on the 1991
book, aired on 31 July 1994 (`doc-showtime-1994-07-31-roswell-film`; review `doc-variety-1994-roswell-review`). Its
producer Paul Davids wrote about it in IUR (`doc-davids-1994-iur-roswell-movie`, not read).

**The balloon as a cover, and the debris switch.** In January 1991 Jaime Shandera printed an interview with Gen. Thomas
DuBose, Ramey's chief of staff in 1947 (`doc-shandera-1991-01-muj-dubose`, `ana-dubose-1991-balloon-cover`). DuBose said
the material in Ramey's office had not been switched, and that the balloon explanation was a cover to get the press off
their backs. Randle and Schmitt replied in March 1991 that the photographed material was a balloon, so the ranch debris
must have been switched (`doc-randle-schmitt-1991-03-muj-letter`, `ana-randle-schmitt-1991-03-switch`, disagrees).
DuBose's affidavit that September calls the balloon story a cover story and says the office material was a balloon
(`doc-dubose-1991-09-affidavit`). Its date is 9 or 16 September 1991 depending on the transcription
(`cf-rwc-dubose-affidavit-date`). The claim's main conflict, `cf-rwc-ramey-office-debris`, keeps three accounts of what
lay on Ramey's floor side by side:
- switched for balloon debris: Randle and Schmitt 1991; COMETA in 1999, reading the affidavit
  (`ana-cometa-1999-roswell-disinformation`)
- not switched, but the explanation was a cover: DuBose to Shandera
- a balloon and radar target, nothing else: Irving Newton, the weather officer who identified it in 1947 and restated
  this in 1994 (`ana-ramey-newton-1947-07-08-rawin-target`, `ana-newton-1994-rawin-target-restated`)

Nothing is picked. The archive keeps the claim to a switch apart from what DuBose himself said.

**Official answers, 1994-1997 and 2024.** Rep. Steven Schiff asked the GAO to search for records. The Air Force
released Col. Richard Weaver's report on 8 September 1994 (`evt-usaf-roswell-report-release-1994-09-08`,
`doc-usaf-1994-07-weaver-report`, `ana-usaf-1994-mogul-flight-4`). It concluded the debris most likely came from a
Project Mogul balloon train. Mark Rodeghier and Mark Chesney of CUFOS answered in IUR that autumn
(`doc-rodeghier-chesney-1994-09-iur-absence`, `ana-rodeghier-chesney-1994-absence-of-evidence`, disagrees). They called
the Mogul hypothesis weak and internally inconsistent, faulted the reliance on a few chosen witnesses, and noted the
report came out while the GAO inquiry was still open. The GAO reported on 28 July 1995 that the base's outgoing messages
for the period had been destroyed with no recorded authority (`evt-gao-roswell-report-release-1995-07-28`,
`ana-gao-1995-records-search`). Schiff read this as messages destroyed without proper authority
(`ana-schiff-1995-destroyed-messages`), and Philip Klass wrote that Schiff's release overstated the missing records
(`doc-si-1995-11-klass-gao-roswell`, a status note). On 24 June 1997 the Air Force attributed the body accounts to dummy
drops of the 1950s and two later accidents (`evt-usaf-case-closed-briefing-1997-06-24`, `doc-usaf-1997-case-closed`,
`ana-usaf-1997-dummies-and-accidents`). The two accidents are stub events (`evt-walker-afb-kc97-crash-1956-06-26`,
`evt-holloman-balloon-mishap-1959-05-21`). In February 2024 AARO restated the Air Force findings
(`doc-aaro-2024-historical-record-vol1`, `ana-aaro-2024-roswell-review`), and Randle wrote that AARO repeated the Mogul and accident explanations without new
investigation (`ana-randle-2024-aaro-rejected`). Exon's 1991 caveat (below) and these answers are all attributed in the claims'
`status_notes`; the archive adds no verdict.

**The arguments over Mogul.** On `clm-roswell-mogul-flight-4`:
- For: the Air Force, Charles B. Moore's trajectory for Flight 4 (`ana-moore-1995-flight-4-trajectory`, reported by
  David Thomas in `doc-thomas-1995-skeptical-inquirer-mogul`), Moore's chapter in Saler, Ziegler and Moore
  (`ana-saler-ziegler-moore-1997-belief-narrative`, secondary_only), Tim Printy (`ana-printy-2008-flight-4-defended`)
  and AARO.
- Against: Rodeghier and Chesney, Berliner (`ana-berliner-1996-af-historian-off-base`), Robert Durant
  (`ana-durant-1998-debris-testimony`) and Randle (`ana-randle-2007-no-flight-4`).

Whether and when Flight 4 flew is the event conflict `cf-rw-flight-4`. Karl Pflock's 1994 report for the Fund for UFO
Research also read the ranch debris as Mogul, while keeping a separate crash
(`doc-pflock-1994-roswell-in-perspective`, known only through the Air Force report). Which came first in print, Pflock,
Robert Todd or the Air Force, is open (`oq-rwc-mogul-first`). IUR printed both sides in 1994-1995: Pflock and Randle in
19:6, the Moore-Todd-Randle exchange and Robert Galganski's quantitative critique in 20:2
(`doc-pflock-1994-11-iur-air-force-and-us`, `doc-randle-1994-11-iur-mogul-flights`, `doc-iur-1995-mogul-exchange`,
`doc-galganski-1995-iur-mogul-quantitative`). The 20:2 exchange and Galganski have been read: Moore there names an early
June neoprene cluster flight (`ana-moore-1995-neoprene-cluster`), Galganski finds one train too little material (`ana-galganski-1995-debris-quantity`), and
Rodeghier and Randle reply (`ana-rodeghier-randle-1995-reply-moore`). The two 19:6 articles have not been read.

**The dummies.** On `clm-roswell-dummies-and-accidents`, Friedman (`ana-friedman-1997-dummies-too-late`) and Pflock
(`ana-pflock-1997-dummies-stretch`) argued that drops beginning in the 1950s could not account for 1947 memories. Bernard
Gildenberg and Thomas defended the report and its time gap (`ana-gildenberg-thomas-1998-time-gap`).

**The autopsy film.** Ray Santilli screened footage in London on 5 May 1995. He said a military cameraman had shot it
at an autopsy on a Roswell body (`doc-santilli-1995-alien-autopsy-footage`, `ana-santilli-1995-autopsy-film`). Fox
broadcast it on 28 August 1995 (`doc-fox-1995-08-28-alien-autopsy-fact-or-fiction`). The date the filmed autopsy was
said to have happened varies (`cf-rw-autopsy-date`). In April 2006 Santilli and Gary Shoefield said the footage was a
staged "restoration", with a body made by sculptor John Humphreys
(`doc-gross-2006-04-alien-autopsy-admission`, `ana-santilli-2006-restoration`). COMETA's 1999 report treated the film
as part of a disinformation pattern (`ana-cometa-1999-roswell-disinformation`). Every version traces to Santilli
(`traces_to: single_person`).

## Testimony that changed, and witnesses set aside

Several accounts changed over time, or were set aside by the researchers who had first used them. Each item is
attributed:

- **Gerald Anderson** said he had seen the San Agustin object as a boy of five. Randle reported in IUR in 1994 that a
  phone bill Anderson offered had been altered (`doc-randle-1994-iur-anderson`, `ana-randle-1994-anderson-phone-bill`).
  Friedman and Berliner had used Anderson's account.
- **Frank Kaufmann's** impact-site account underlay Randle and Schmitt's 1994 version. After his death, Randle and
  Rodeghier set it aside (`doc-iur-2002-kaufmann-reconsidered`, `ana-randle-rodeghier-2002-kaufmann-withdrawn`).
- **Glenn Dennis's nurse.** Dennis gave researchers a name for the nurse who he said told him of small bodies. His 1991
  affidavit names no one. Randle's 2011 summary reports that searches of the base yearbook and phone directory (Randle),
  Morning Reports and Cadet Nurse Corps records (Victor Golubic) and *Stars and Stripes* (Berliner) found no such person
  (`doc-randle-blog-2011-01-10-dennis-revisited`, `ana-randle-2011-dennis-nurse-not-found`; conflict
  `cf-rw-dennis-nurse`). The name is kept only as Dennis's wording; there is no person record for the nurse.
- **Jim Ragsdale's** details of the object, the weather and the site shifted between 1993 and 1996. Randle (2015) puts
  this down to Max Littell's influence (`doc-randle-2015-04-22-ragsdale`; conflict `cf-rw-ragsdale-site`).
- **Gen. Arthur Exon** was interviewed by Randle on 19 May 1990 and by Schmitt in June 1990. Randle reports that Exon's
  letter of 24 November 1991 said the books gave a stronger impression of first-hand knowledge than he had
  (`doc-randle-blog-2022-03-28-exon`, a status note on `clm-roswell-crashed-saucer-recovery`). Randle maintains that the
  quotes are accurate. What the tape says is open (`oq-rwc-exon-tapes`).
- **Frank Joyce,** the radio announcer who spoke to Brazel in 1947, declined to talk to Moore in 1982 and was
  interviewed by Randle and Schmitt in 1989-1992. In 1998 he told Carey and Schmitt that Brazel had spoken of dead
  "little people" (`doc-carey-schmitt-1999-iur-brazel-reconsidered`, secondary_only). The authors present this as fuller
  recall; the event's narrative-drift table records the change. Whether recordings of the earlier interviews survive is
  `oq-rwc-joyce-tapes`.
- **Walter Haut.** His 1993 affidavit says he never saw the object. His sealed affidavit of 26 December 2002, published in
  2007, says he saw an egg-shaped object and bodies in a hangar. Schmitt drafted it (`doc-haut-2002-sealed-affidavit`; conflict
  `cf-rw-haut-saw`).
- **Randle and Schmitt's partnership** ended in 1995 after published disputes over Schmitt's stated background. The
  archive has this only through Klass's newsletter and secondary pointers, so it records no detail; it is a gap.
  Schmitt is a living person, and only what was published will be recorded, attributed.

## Physical-evidence strands

- **The paper in Ramey's hand** (`clm-ramey-memo-reading`). J. Bond Johnson, who took the 1947 photographs, and Ron
  Regehr published a reading of the enlarged memo in 1998 (`ana-johnson-regehr-1998-memo-reading`). David Rudiak reads
  "victims of the wreck" (`ana-rudiak-2015-victims-of-the-wreck`). Houran and Randle (2002) found that readers' versions
  tracked suggestion (`ana-houran-randle-2002-memo-suggestion`). Randle concluded in 2022 that the memo is not legible
  enough to read (`ana-randle-2022-memo-not-legible`, `doc-randle-2022-08-22-jse-grounded-theory`). The readings
  conflict (`cf-rw-memo-text`), and which scans each reader used is open (`oq-rwc-memo-scans`).
- **Debris properties** (`clm-roswell-debris-unusual-properties`). Brazel in 1947 described rubber strips, tinfoil,
  tough paper, sticks and tape (`doc-rdr-1947-07-09-harassed-rancher`, `ana-brazel-1947-not-weather-balloon`). Marcel in
  1979 described members that would not burn and markings like hieroglyphics. Marcel Jr. (1991) and Brazel's daughter
  (1993) gave their own descriptions, and Durant (1998) set the testimony against a balloon train. Against these stand
  Newton's account of a rawin target with printed tape and the Air Force report. How the description of the markings
  changed is in the event's drift table.
- **The Art Bell metal.** Anonymous letters to Art Bell in 1996 sent samples said to come from the crash
  (`doc-artbell-1996-roswell-letters`, `ana-arts-parts-1996-roswell-metal`). In July 2024 Oak Ridge and AARO reported that
  the one sample they analysed was of terrestrial origin (`doc-aaro-2024-07-ornl-specimen-supplement`,
  `ana-ornl-aaro-2024-specimen-terrestrial`).
- **The 2015 slides** of a small body were identified the same month from a museum placard
  (`doc-colavito-2015-05-11-roswell-slides`).
- **The 2002 dig.** In autumn 2002 the University of New Mexico's Office of Contract Archeology dug at the debris field
  for the Sci Fi Channel, with Carey and Schmitt as advisers. This is a stub event (`evt-roswell-dig-2002`). Neither
  William Doleman's summary (`doc-doleman-2003-03-roswell-dig`) nor Durant's 2004 IUR review of the book on the dig
  (`doc-durant-2002-iur-digging-up-roswell`) has been read, so the archive says nothing about what was found.

## Terrestrial secret-project versions, and Corso

`clm-roswell-human-test-subjects` holds two versions. Each traces to a single book resting on unnamed sources:
- Nick Redfern (2005): a balloon test with disabled human subjects, among them Japanese prisoners
  (`doc-redfern-2005-body-snatchers`).
- Annie Jacobsen (2011): a Soviet-built object with altered child-sized occupants, from one anonymous source
  (`doc-jacobsen-2011-area-51`).

Dwayne Day criticized Jacobsen's sourcing in *The Space Review* (`doc-day-2011-05-31-space-review-roswell`,
`ana-day-2011-jacobsen-roswell`), as did Robert Norris and Jeffrey Richelson (`doc-norris-richelson-2011-hnn-jacobsen`,
a status note). IUR printed Durant's review of Redfern's and Greg Bishop's books and Redfern's reply with Durant's answer
(`doc-durant-iur-doty-body-snatchers`, `doc-redfern-iur-body-snatchers-exchange`). Neither has been read
(`oq-rwc-redfern-response`). Neither version has a proponent analysis yet, because neither book has been read.

Philip Corso's *The Day After Roswell* (1997, with William Birnes; `doc-corso-birnes-1997-day-after-roswell`) says
Roswell material was passed to U.S. industry (`clm-roswell-reverse-engineering-corso`, `traces_to: single_book`). Senator
Strom Thurmond wrote its foreword. *Government Executive* reported on 4 June 1997 that he had thought the book was a
memoir and regretted the foreword (`doc-jacobson-1997-06-04-govexec-thurmond`). Whether the foreword was dropped from
later printings is `oq-rwc-thurmond-foreword`. Pflock's 2001 criticism is a secondary_only status note. The claim is
linked to the Area 51 hub's `clm-area-51-alien-technology`.

## Roswell in culture

The International UFO Museum and Research Center opened in Roswell with Haut, Dennis and Littell among its founders. Its
opening date is given as September 1991 or autumn 1992 (a topic gap note, because the topic schema has no conflicts
field). An AP piece of 30 June 1997 describes the town before the 50th anniversary (`doc-ap-1997-06-30-mendoza-roswell`).
*Government Executive* relayed a Time/CNN poll on 17 June 1997 (`doc-govexec-1997-06-17-time-cnn-poll`): 65 per cent of
those asked believed a UFO had crashed at Roswell, and 80 per cent thought the government hid knowledge of
extraterrestrial life. The Time original was not seen. The 2026 PURSUE release of defence files brought a Roswell
affidavit back into the press (`col-pursue`, `doc-ibtimes-2026-10-28-roswell-affidavit`).

## Sources: the mix

Source mix for the topic's 96 documents, sorted by who produced the copy the archive holds (official / press /
UFO-research and proponent / skeptic / academic):

| Official | Press and broadcast | UFO-research and proponent | Skeptic | Academic | Total |
|---|---|---|---|---|---|
| 12 | 14 | 55 | 13 | 2 | 96 |

- **Official** covers the 1947 Army and FBI papers, the Air Force reports of 1994 and 1997, the GAO report and Schiff's
  release, AARO and its Oak Ridge supplement, the 2023 House hearing, the PURSUE catalogue, NARA's MJ-12 page and the
  FBI Vault's MJ-12 file.
- **UFO-research and proponent** covers the witnesses' affidavits and interviews (Marcel, Haut, DuBose), the proponents'
  books, the MUFON UFO Journal and IUR articles, Randle's blog, Patrick Gross's pages and COMETA. COMETA was a private
  French group of retired officials, not a government body. The category says who produced a source, not what it
  concluded. CUFOS's answer to the Air Force and Randle's own withdrawals of witnesses (Anderson, Kaufmann, Dennis's
  nurse) both sit here.
- **Skeptic** covers Klass's SUN and *Skeptical Inquirer* items, Thomas, Gildenberg, Printy, Nickell, Colavito, Day,
  Norris and Richelson, and the 1997-2001 books by Klass, Korff and Pflock.
- **Academic** covers Saler, Ziegler and Moore (1997) and the UNM dig summary.

**Where the record is thin.** When this hub was compiled, only 16 of its 55 UFO-research and proponent documents had been
read (verified or verified_ocr); that count does not include the book pages read separately in release v0.80.0. Of the
1980-1992 books that built the claim, Berlitz and Moore is known only through secondary summaries, and Randle and
Schmitt (1991) and Friedman and Berliner were read only on selected pages, which this hub's versions do not yet draw on.
Most of the 1991-2002 MUFON UFO Journal material is also known only second-hand. Most
of the IUR run is located but unread; only IUR 19:5 (1994), the 1994 Anderson article and the 2002 Kaufmann piece were
read. On the skeptic side, the articles were read (Klass, Thomas, Gildenberg, Printy, Day), but none of the four books
of 1997-2001 has been, so Klass's and Korff's arguments have no analysis yet, and Pflock's is a secondary_only status
note. The academic side is the thinnest: Saler, Ziegler and Moore is recorded from secondary summaries only, and the UNM
dig summary is unread. Corso, Redfern, Jacobsen, Marcel Jr. (2008) and *The Ultimate Cold
Case* (2020) are also unread, and *Witness to Roswell* (2007) was read only on selected pages. Every one of these is queued as a topic gap.

## Not in the archive yet

The topic's `gaps` list is the work queue: `select kind, label, note from topic_gaps where topic_id = 'top-roswell'`.
The main items:
- the unread books on both sides
- the IUR Roswell run of 1989-2008 and the MUFON UFO Journal items of 1980-1999
- the Fund for UFO Research reports
- the 1995 Randle-Schmitt split in primary statements
- the 2002 dig's findings
- the museum's history and the 1997 festival
- the Time/CNN poll in the original
- Willingham's Del Rio story (not a Roswell claim unless a source ties it in)
- Bill Brazel Jr.'s account
- Exon's 1990 interviews as an analysis of their own

The claim-level open questions are `oq-rwc-*` on the claim records; the event's are `oq-rw-*` on `evt-roswell-1947`.
Related hubs: `top-alien-technology`, `top-area-51`, `top-crash-retrievals`, `top-mj-12` and `top-project-blue-book`
(the Air Force programme; its 1947 case listing has no Roswell entry).
