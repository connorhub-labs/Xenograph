# PURSUE (war.gov/UFO), 2026

The Department of War's 2026 publication of UAP files from several agencies, in eight releases between 8 May and 20 November 2026. Record: `col-pursue`. Narrative: [pursue-narrative.md](pursue-narrative.md).

<!-- xenograph:counts col-pursue -->
| Kind | Count | Breakdown |
|---|---|---|
| Releases | 8 | 521 files in the publisher's counts |
| Documents | 553 | 518 located, 34 verified, 1 verified_ocr |
| Events | 133 |  |
| Analyses | 11 | 11 different authors |
| People | 14 |  |
| Conflicts | 3 | 3 open |
| Open questions | 4 |  |
| Timeline entries | 15 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. What it is

PURSUE (the Presidential Unsealing and Reporting System for UAP Encounters, per `doc-debrief-2026-05-08-pursue-launch`) is a website, war.gov/UFO, and a catalog of files from the Department of War, the FBI, NASA, the CIA, the State Department, the Department of Energy, local police and others. Each catalog entry gives a title, release date, agency, incident date and place, a short description written for the site, and a link (`doc-pursue-catalog-2026`). The archive holds one document record per entry (IDs beginning doc-pursue-, then the file's catalog code); every file is downloaded: the 338 PDFs (text-extracted) and 30 images in the archive copy, the 152 distinct video and audio files from DVIDS (153 catalog entries; two share one DVIDS file; about 18 GB) in the archive copy, each with size and SHA-256 in an index. The records point at both the site and the copies.

## 2. The releases

The collection's document members are the 521 files plus the catalog itself and 31 news and commentary articles about the release, so the counts table shows more documents than files.


| Release | Date | Catalog entries | Coverage counts |
|---|---|---|---|
| R01 | 8 May 2026 | 158 (116 PDF, 27 video, 14 image, 1 audio) | 162 (AP; TNW, 108 redacted); about 160 (DefenseScoop): `cf-pursue-r01-count` |
| R02 | 22 May | 64 (51 video, 7 audio, 6 PDF) | 64 (CBS) |
| R03 | 12 June | 72 | not yet checked against coverage |
| R04 | 10 July | 40 | 40 (EarthSky) |
| R05 | 7 August | 41 | 41 (EarthSky) |
| R06 | 18 September | 75 | 72 (EarthSky), 71 (ClearanceJobs): `cf-pursue-r06-count` |
| R07 | 23 October | 28 (all PDF) | 28; one outlet says 10 |
| R08 | 20 November | 43 (40 PDF, 3 video) | 43 (Fox 5 NY) |

By agency (catalog): Department of War 319, FBI 105, NASA 40, CIA 29, State 9, local law enforcement 8, Energy 5, others 6. The catalog marks 285 entries as redacted. The catalog itself has errors: incident dates that disagree with the year in the entry's own title, 84 entries with no place, misspellings (`ana-xenograph-2026-pursue-catalog-quality`, `oq-pursue-incident-dates`).

## 3. What the files cover

- **Roswell, 1947** (`evt-roswell-1947`): the FBI's 62-HQ-83894 file, whose copy of the 8 July 1947 Dallas teletype names the Eighth Air Force caller that the FBI Vault copy blacks out (`doc-fbi-1947-07-08-dallas-teletype`, `oq-rw-curtan`); the 2008 BAASS plan carrying Walter Haut's 2002 affidavit (`doc-baass-2008-12-02-project-management-plan`); a NASA copy of the 1999 COMETA report (`doc-cometa-1999-ufos-and-defense`).
- **1940s-1960s Air Force, FBI, CIA and State files:** 1957 air intelligence reports from many states and countries, Catalina Island reports 1949-1955, the Tremonton film (`evt-tremonton-film-1952-07-02`), the 'ghost rockets' review (`evt-sweden-ghost-rockets-1946`), Sandia Base (`evt-sandia-base-1948`), the Russell party's 1955 sighting near Baku (`evt-azerbaijan-russell-1955-10-04`), Bahia 1963 (`evt-bahia-brazil-1963-11`), the 1952 CIA briefings.
- **NASA:** Mercury, Gemini, Apollo, Skylab and STS-80 transcripts, audio and images, one stub per mission (e.g. `evt-apollo-17-1972`).
- **The AAWSAP/BAASS program, 2008-2011:** contracts, 37 DIRD research papers (public before through DIA FOIA, `ana-public-before-2026-pursue`), BAASS reports.
- **Military reports, 2016-2026:** mission reports, range-fouler debriefs and videos from Iraq, Syria, the Arabian Gulf and the Gulf of Oman (e.g. `evt-gulf-of-oman-2021-09-08`), the Aegean, the East China and Yellow Seas, the Lake Huron shoot-down (`evt-lake-huron-shootdown-2023-02-12`).
- **FBI and law-enforcement reports, 2021-2026:** the October 2023 western U.S. event (`evt-western-us-event-2023-10`), Colorado Springs (`evt-colorado-springs-2022-02`), northeastern U.S. orbs, a senior intelligence official's 2025 account (`evt-senior-usic-official-facility-2025`), Colorado law-enforcement reports.

Every encounter with a specific place and date has a stub event (131 in all), listed on the collection page. Entries placed only by a military command or region ("CENTCOM", "Middle East", "Western United States") stay as documents of the collection without a stub.

## 4. How it was received

| Who | Date | View | Record |
|---|---|---|---|
| Department of War | May 2026 | files screened for security, not analysed; many lack chain of custody | `ana-dow-2026-pursue-caveats` |
| Mick West | May-June | much is old; videos show dots and parallax | `ana-west-2026-pursue-old-and-weak` |
| Sean Kirkpatrick | May-June | releases without analysis feed speculation | `ana-kirkpatrick-2026-context` |
| Christopher Mellon | 14 May | evidence without analysis | `ana-mellon-2026-evidence-without-analysis` |
| The War Zone | 8 May | little context; some files public before | `ana-trevithick-2026-shrugging` |
| Several outlets | May-Sept | much was already public; some copies are fuller | `ana-public-before-2026-pursue` |
| John Greenewald | 11 May | files hard to search; republished as an archive | `ana-greenewald-2026-black-vault` |
| Luis Elizondo | 30 May | the files point to non-human origin | `ana-elizondo-2026-treasure-trove` |
| Ross Coulthart | 26 Oct | the release-7 triangle is a potential threat | `ana-coulthart-2026-triangle-threat` |
| Members of Congress | Feb-Nov | praise (Burlison, Luna), stonewalling claims (Burchett), the six DIA files, Massie's objection | `ana-congress-2026-pursue-reactions` |

The launch itself is recorded as a proceeding (`evt-pursue-launch-2026-05-08`): written statements, no press conference.

## 5. Where sources disagree

- `cf-pursue-r01-count`: 158 catalog entries against 162 files reported at launch.
- `cf-pursue-r06-count`: 75, 72 or 71 files.
- `cf-pursue-mandate`: a social media post (NPR) or an executive order (CBS).

## 6. Still open

- `oq-pursue-incident-dates`, `oq-pursue-new-vs-public`, `oq-pursue-dia-six-files`, `oq-pursue-luna-46`.
- Reading the files themselves: so far only the Roswell items are read; the rest are recorded from the catalog.

## 7. Stub events (131)

One per incident with a specific place and date, in date order; each needs compiling from its files.

- 'Ghost rockets' over Sweden and Scandinavia, from May 1946 (`evt-sweden-ghost-rockets-1946`)
- Sightings at Sandia Base, New Mexico, 1948-1950 (`evt-sandia-base-1948`)
- Catalina Island, California, 28 April 1949 (unresolved UAP report) (`evt-catalina-island-1949-04-28`)
- California, 17 June 1949 (unresolved UAP report) (`evt-california-1949-06-17`)
- Montana film, 1950 (`evt-montana-film-1950`)
- Catalina Island, California, 25 June 1952 (air intelligence report) (`evt-catalina-island-1952-06-25`)
- Tremonton, Utah film, 2 July 1952 (`evt-tremonton-film-1952-07-02`)
- Italy, 27 August 1952 (air intelligence report) (`evt-italy-1952-08-27`)
- Germany, 10 August 1953 (air intelligence report) (`evt-germany-1953-08-10`)
- Alaska, 6 October 1953 (air intelligence report) (`evt-alaska-1953-10-06`)
- Canada, 13 November 1953 (flying object report) (`evt-canada-1953-11-13`)
- Catalina Island, California, 16 November 1953 (unresolved UAP report) (`evt-catalina-island-1953-11-16`)
- Alaska, 1 December 1953 (air intelligence report) (`evt-alaska-1953-12-01`)
- California, 16 December 1953 (unresolved UAP report) (`evt-california-1953-12-16`)
- Morocco, 16 December 1953 (air intelligence report) (`evt-morocco-1953-12-16`)
- Sweden, 17 December 1953 (air intelligence report) (`evt-sweden-1953-12-17`)
- Hungary, 1955 (report) (`evt-hungary-1955`)
- California, 15 March 1955 (unresolved UAP report) (`evt-california-1955-03-15`)
- Catalina Island, California, 15 March 1955 (unresolved UAP report) (`evt-catalina-island-1955-03-15`)
- Senator Russell's party sighting near Baku, 4 October 1955 (`evt-azerbaijan-russell-1955-10-04`)
- Budapest, Hungary, 1956 (report) (`evt-budapest-1956`)
- California, 21 August 1956 (unresolved UAP report) (`evt-california-1956-08-21`)
- California, 22 August 1956 (unresolved UAP report) (`evt-california-1956-08-22`)
- Japan, 17 December 1956 (air intelligence report) (`evt-japan-1956-12-17`)
- Guam, 31 December 1956 (air intelligence report) (`evt-guam-1956-12-31`)
- Budapest, Hungary, 1957 (report) (`evt-budapest-1957`)
- Iran, 1957 (air intelligence report) (`evt-iran-1957`)
- Saudi Arabia, 18 January 1957 (air intelligence report) (`evt-saudi-arabia-1957-01-18`)
- Canada, 5 September 1957 (air intelligence report) (`evt-canada-1957-09-05`)
- Japan, 2 October 1957 (air intelligence report) (`evt-japan-1957-10-02`)
- Massachusetts, 12 October 1957 (air intelligence report) (`evt-massachusetts-1957-10-12`)
- Michigan, 13 October 1957 (air intelligence report) (`evt-michigan-1957-10-13`)
- Virginia, 13 October 1957 (air intelligence report) (`evt-virginia-1957-10-13`)
- Washington, 19 October 1957 (air intelligence report) (`evt-washington-1957-10-19`)
- Iran, 23 October 1957 (air intelligence report) (`evt-iran-1957-10-23`)
- Peru, 28 October 1957 (air intelligence report) (`evt-peru-1957-10-28`)
- New Mexico, 4 November 1957 (air intelligence report) (`evt-new-mexico-1957-11-04`)
- Nebraska, 5 November 1957 (air intelligence report) (`evt-nebraska-1957-11-05`)
- Virginia, 6 November 1957 (air intelligence report) (`evt-virginia-1957-11-06`)
- Peru, 8 November 1957 (air intelligence report) (`evt-peru-1957-11-08`)
- New Mexico, 13 November 1957 (air intelligence report) (`evt-new-mexico-1957-11-13`)
- California, 1 December 1957 (unresolved UAP report) (`evt-california-1957-12-01`)
- Mercury-Redstone 4, 1961 (`evt-mercury-redstone-4-1961`)
- Mercury-Atlas 7, 1962 (`evt-mercury-atlas-7-1962`)
- Mercury-Atlas 8, 1962 (`evt-mercury-atlas-8-1962`)
- Mercury-Atlas 9, 1963 (`evt-mercury-atlas-9-1963`)
- Bahia, Brazil incident, November 1963 (`evt-bahia-brazil-1963-11`)
- Unidentified aircraft near Puerto Rico, 19 November 1964 (`evt-puerto-rico-1964-11-19`)
- Gemini 4 crew observations, 1965 (`evt-gemini-4-1965`)
- Gemini 5 crew observations, 1965 (`evt-gemini-5-1965`)
- Gemini 7 crew observation, 1965 (`evt-gemini-7-1965`)
- Caribbean Sea, 1 February 1965 (flying object report) (`evt-caribbean-sea-1965-02-01`)
- California, 8 August 1965 (unresolved UAP report) (`evt-california-1965-08-08`)
- Gemini 9 crew observations, 1966 (`evt-gemini-9-1966`)
- California, 30 November 1966 (unresolved UAP report) (`evt-california-1966-11-30`)
- Ladakh, 1968 (report) (`evt-ladakh-1968`)
- Apollo 11 crew observations, 1969 (`evt-apollo-11-1969`)
- Apollo 12 crew observations and images, 1969 (`evt-apollo-12-1969`)
- Apollo 14 crew observations, 1971 (`evt-apollo-14-1971`)
- Apollo 16 crew observations, 1972 (`evt-apollo-16-1972`)
- Apollo 17 crew observations and images, 1972 (`evt-apollo-17-1972`)
- Skylab crew observations, 1973 (`evt-skylab-1973`)
- Sary Shagan test range report, December 1973 (`evt-sary-shagan-1973-12`)
- Papua New Guinea, 24 January 1985 (diplomatic cable) (`evt-papua-new-guinea-1985-01-24`)
- Kazakhstan, 27 January 1994 (diplomatic cable) (`evt-kazakhstan-1994-01-27`)
- STS-80 unidentified object images, 1996 (`evt-sts-80-1996`)
- Georgia, 2001 (diplomatic cable) (`evt-georgia-2001`)
- Airborne triangle, Afghanistan, 2002 (`evt-afghanistan-airborne-triangle-2002`)
- Mexico, 12 September 2003 (diplomatic cable) (`evt-mexico-2003-09-12`)
- Turkmenistan, 5 November 2004 (diplomatic cable) (`evt-turkmenistan-2004-11-05`)
- Harare, Zimbabwe, July 2008 (report) (`evt-harare-2008-07`)
- Pantex plant object, September 2015 (`evt-pantex-2015-09-01`)
- Syria, 18 November 2016 (mission report) (`evt-syria-2016-11-18`)
- AFSOC video, Kabul, July 2017 (`evt-kabul-2017-07`)
- Gulf of America, 2019 (unresolved UAP report) (`evt-gulf-of-america-2019`)
- Arabian Gulf, 14 May 2020 (range fouler report) (`evt-arabian-gulf-2020-05-14`)
- Arabian Gulf, 16 July 2020 (mission report) (`evt-arabian-gulf-2020-07-16`)
- Arabian Gulf, 8 August 2020 (mission report) (`evt-arabian-gulf-2020-08-08`)
- Arabian Sea, 24 August 2020 (range fouler report) (`evt-arabian-sea-2020-08-24`)
- Arabian Gulf, 27 August 2020 (mission report) (`evt-arabian-gulf-2020-08-27`)
- Gulf of Aden, 4 September 2020 (range fouler report) (`evt-gulf-of-aden-2020-09-04`)
- Strait of Hormuz, 16 September 2020 (mission report) (`evt-strait-of-hormuz-2020-09-16`)
- Strait of Hormuz, 1 October 2020 (mission report) (`evt-strait-of-hormuz-2020-10-01`)
- Arabian Sea, 15 October 2020 (range fouler report) (`evt-arabian-sea-2020-10-15`)
- Iran, 2 November 2020 (mission report) (`evt-iran-2020-11-02`)
- East China Sea observation, 9 June 2021 (`evt-east-china-sea-2021-06-09`)
- Gulf of Oman encounter, 8 September 2021 (`evt-gulf-of-oman-2021-09-08`)
- 'Triangle Orbs', northeastern United States, November 2021 (`evt-northeastern-triangle-orbs-2021-11`)
- Iraq, 2022 (unresolved UAP report) (`evt-iraq-2022`)
- Kazakhstan, 2022 (report) (`evt-kazakhstan-2022`)
- Colorado Springs object, February 2022 (`evt-colorado-springs-2022-02`)
- 'Red Orb Rotation', northeastern United States, March 2022 (`evt-northeastern-red-orb-2022-03`)
- Iraq, 6 May 2022 (mission report) (`evt-iraq-2022-05-06`)
- Iraq, 20 May 2022 (mission report) (`evt-iraq-2022-05-20`)
- Syria, 29 May 2022 (mission report) (`evt-syria-2022-05-29`)
- Syria, 31 July 2022 (mission report) (`evt-syria-2022-07-31`)
- Four objects in formation off Iran, 26 August 2022 (`evt-iran-formation-2022-08-26`)
- Iraq, 1 December 2022 (mission report) (`evt-iraq-2022-12-01`)
- Triangle reports, Colorado Springs, 2023 (`evt-colorado-springs-triangles-2023`)
- East China Sea, 2023 (unresolved UAP report) (`evt-east-china-sea-2023`)
- Gulf of Oman, 2023 (mission report) (`evt-gulf-of-oman-2023`)
- Japan, 2023 (unresolved UAP report) (`evt-japan-2023`)
- Object shot down over Lake Huron, 12 February 2023 (`evt-lake-huron-shootdown-2023-02-12`)
- Eglin AFB aircrew observation, 13 February 2023 (`evt-eglin-afb-2023-02-13`)
- Syria, 21 February 2023 (mission report) (`evt-syria-2023-02-21`)
- Iraq, 31 March 2023 (mission report) (`evt-iraq-2023-03-31`)
- Ellipsoid object reported to the FBI, September 2023 (`evt-fbi-september-2023-sighting`)
- Federal agents' sightings near a sensitive site, western United States, October 2023 (`evt-western-us-event-2023-10`)
- Law-enforcement reports, Colorado, October 2023 (`evt-colorado-lle-2023-10`)
- Aegean Sea, 27 October 2023 (mission report) (`evt-aegean-sea-2023-10-27`)
- Aegean Sea, 29 October 2023 (mission report) (`evt-aegean-sea-2023-10-29`)
- Arabian Gulf, 31 October 2023 (mission report) (`evt-arabian-gulf-2023-10-31`)
- Syria, 9 November 2023 (mission report) (`evt-syria-2023-11-09`)
- East China Sea, 2024 (unresolved UAP report) (`evt-east-china-sea-2024`)
- Greece, 2024 (unresolved UAP report) (`evt-greece-2024`)
- Gulf of Oman, 2024 (unresolved UAP report) (`evt-gulf-of-oman-2024`)
- South China Sea, 2024 (unresolved UAP report) (`evt-south-china-sea-2024`)
- Law-enforcement report, Colorado, January 2024 (`evt-colorado-lle-2024-01`)
- Mediterranean Sea, 25 January 2024 (mission report) (`evt-mediterranean-sea-2024-01-25`)
- USCG C-144 near Tyndall AFB, 24 April 2024 (`evt-tyndall-uscg-c144-2024-04-24`)
- Gulf of Aden, 14 July 2024 (mission report) (`evt-gulf-of-aden-2024-07-14`)
- Iraq, 20 September 2024 (mission report) (`evt-iraq-2024-09-20`)
- 'Orbs Over the Pond', northeastern United States, October 2024 (`evt-northeastern-orbs-2024-10`)
- Syria, 20 October 2024 (mission report) (`evt-syria-2024-10-20`)
- Orb reports, northeastern United States, November 2024 (`evt-northeastern-orbs-2024-11`)
- Report to the FBI, northeastern United States, December 2024 (`evt-northeastern-report-2024-12`)
- A senior intelligence official's sighting at a military facility, late 2025 (`evt-senior-usic-official-facility-2025`)
- Orb sighting, northeastern United States, 2025 (`evt-northeastern-orbs-2025`)
- Djibouti, 2025 (unresolved UAP report) (`evt-djibouti-2025`)
- East China Sea, 2025 (unresolved UAP report) (`evt-east-china-sea-2025`)
- Yellow Sea, 2025 (unresolved UAP report) (`evt-yellow-sea-2025`)
