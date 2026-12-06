# FBI Vault: UFO-related files

This is a collection (`col-fbi-vault-ufo`): the UFO-related files in the FBI's online FOIA library, the Vault, which launched in April 2011. Being in the collection is not a finding about a file. What the FBI and others concluded is recorded as attributed analyses. Narrative: [fbi-vault-ufo-narrative.md](fbi-vault-ufo-narrative.md).

<!-- xenograph:counts col-fbi-vault-ufo -->
| Kind | Count | Breakdown |
|---|---|---|
| Releases | 6 | 23 files in the publisher's counts |
| Documents | 47 | 27 located, 20 verified |
| Events | 3 | 2 stubs, 1 compiled |
| Analyses | 5 | 5 different authors |
| People | 8 |  |
| Conflicts | 3 | 3 open |
| Open questions | 2 |  |
| Timeline entries | 11 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. What is in it

| Vault entry | Contents | Records |
|---|---|---|
| UFO, parts 1-16 | Memos, letters and teletypes, 1940s-1970s, mostly file 62-HQ-83894 (years and file numbers in a delegated pass's scan of the text). Pages per part: 70, 80, 112, 78, 75, 130, 85, 67, 68, 57, 128, 143, 149, 142, 78, 170. That is 1,632 by pdfinfo; The Black Vault lists 1,616. | `doc-fbi-vault-ufo-part-01` ... `-16`; mirror page `doc-blackvault-2020-11-24-fbi-ufo-collection` |
| Guy Hottel, part 1 of 1 | Memo of 22 March 1950 (one page per the FBI; The Black Vault lists two) | `doc-fbi-1950-03-22-hottel-memo` |
| Roswell UFO | Dallas teletype, 8 July 1947 | `doc-fbi-1947-07-08-dallas-teletype` (also on the Roswell event) |
| Majestic 12 | 24 pages | `doc-fbi-vault-majestic-12` |
| Project Blue Book (UFO) | About 15 pages, 1969-1989 | `doc-fbi-vault-project-blue-book` |
| Animal Mutilation | Three releases: 131, 10 and 41 pages (the first mainly 1974-78, the third 2000-2005) | `doc-fbi-vault-animal-mutilation-release-1`, `-2`, `-3` |

The Vault's own pages refuse automated access. The files were taken from The Black Vault's mirrors and checked by page count, but not read page by page; they are image-only scans. FBI.gov's stories on the Vault launch (`doc-fbi-2011-04-01-vault-launch`), "The FBI and UFOs" (2010, `doc-fbi-2010-04-06-fbi-and-ufos`) and the 2021 podcast (`doc-fbi-2021-10-29-inside-the-fbi-ufos`) were read through a web fetch only. The 2013 Hottel story (`doc-fbi-2013-03-25-guy-hottel-memo-story`) is known through The Black Vault's reproduction and Live Science's quotes.

## 2. The Hottel memo

- **What it says.** Guy Hottel, head of the Washington Field Office, told Director Hoover that an Air Force investigator had reported three "flying saucers" recovered in New Mexico. They were about 50 feet across, each held three small bodies in metallic cloth, and they were said to have come down because of a high-powered government radar.
- **Source (2022).** The unredacted release to The Black Vault (FOIA 1555167-000) shows the information came from Special Investigator Karl Howe of the Metropolitan Police to FBI agent Robert H. Kurtzman (`doc-blackvault-2022-08-08-hottel-memo-unredacted`).
- **2011.** About ten days after the Vault's launch, headlines tied the memo to Roswell (`doc-cbs-2011-04-11-roswell-rumor-traffic`, `doc-theblaze-2011-04-10-vault-opens`). Benjamin Radford and Jesse Emspak traced it to the Aztec story told by Silas Newton and Leo GeBauer (`doc-livescience-2011-04-11-radford-hottel`, `doc-ibtimes-2011-04-11-emspak-hottel`).
- **2013.** The FBI called it an uninvestigated second- or third-hand claim, not proof of UFOs and unconnected to Roswell. It said the memo had been viewed nearly a million times (`doc-livescience-2013-03-27-gannon-most-wanted`).

## 3. Interpretations

| Who | View | Record |
|---|---|---|
| FBI (2013) | uninvestigated second- or third-hand claim; no Roswell link | `ana-fbi-2013-hottel-not-proof` |
| Benjamin Radford | echoes the Aztec story; informant probably Silas Newton | `ana-radford-2011-hottel-aztec` |
| Jesse Emspak | repeats a January 1950 Wyandotte Echo story | `ana-emspak-2011-hottel-wyandotte` |
| Jason Colavito | Howe passed on a garbled form of Newton's story | `ana-colavito-2022-howe-garbled` |
| MuckRock (2017) | the FBI file records OSI calling the Majestic 12 document fabricated | `ana-muckrock-2017-majestic-12-file` |

## 4. Conflicts

- `cf-fbivault-hottel-first-release`: the memo was first public in the late 1970s according to the FBI, in 1976 according to Universe Today, and in 1970 according to TheBlaze.
- `cf-fbivault-hottel-source`: Radford and Emspak trace the story to an Air Force investigator relaying Newton's tale. The unredacted memo names a police investigator, Karl Howe.
- `cf-fbivault-ufo-pages`: the 16 UFO parts total 1,632 pages by pdfinfo, or 1,616 according to The Black Vault.

All three are open.

## 5. Narrative drift

| Topic | Earliest | Later |
|---|---|---|
| The Hottel memo | an unverified report, filed and not investigated (1950 memo) | "proof" of Roswell or aliens (2011 headlines); an uninvestigated claim, no Roswell link (FBI, 2013) |

## 6. Open questions

- `oq-fbivault-pursue-mapping`: how do the Vault parts map to the 62-HQ-83894 sections and serials released in PURSUE (`col-pursue`), which carries the same file with fewer redactions?
- `oq-fbivault-part-dates`: what date range does the FBI give for each part?

## 7. Events covered

- Roswell, 1947 (`evt-roswell-1947`), full.
- Reported saucer crash near Aztec, New Mexico, 1948 (`evt-aztec-new-mexico-1948`), new stub.
- Animal mutilation reports, 1970s (`evt-animal-mutilations-1970s`), new stub.
