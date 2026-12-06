# Xenograph

An open archive of UFO/UAP records, the links between them, and analyses of them. It is built so that people and AI systems can search and analyze the record without conclusions built into the data.

- **Reports** record what was reported, with the source wording kept apart from normalized values.
- **Analyses** hold interpretations (identification hypotheses, official evaluations, reassessments, data-quality notes). Each one is attributed, has a method, and ties every claim to evidence.
- **Documents** are the case files, articles, letters and books the records cite. Each has an availability status (see [SOURCING.md](SOURCING.md)).
- **Context facts** record what else was in the sky or the weather at that time and place, with the method and inputs used to compute them. They do not explain anything.
- **Events** group the records about one encounter (an occurrence or wave of reports) or one **proceeding** (a hearing, briefing, press conference or release statement, with who spoke, what they said and which events they cited). Events mentioned elsewhere but not compiled yet are kept as **stubs**.
- **Collections** are bodies of records released or held together (a government file release, Project Blue Book, an agency's file), with their releases, the events their files cover and the analyses written about them.

Bulk tables (Parquet, one per record type) are published to Hugging Face at [xenograph-org/xenograph](https://huggingface.co/datasets/xenograph-org/xenograph), rebuilt by a publishing job on the archive host within about 15 minutes of each new commit to `main` (only when validation passes).

The design is in [DESIGN.md](DESIGN.md). Rules for AI readers are in [AGENTS.md](AGENTS.md) (also served as `llms.txt`).

## Layout

```
schema/                 JSON Schemas (one per record type) + schema/vocab/*.yaml controlled vocabulary
data/
  sources/              datasheets for each source
  events/<yyyy>/        event snapshots (encounters and proceedings; stubs too): members, timeline, conflicts, open questions
  collections/<slug>.yaml   bodies of records released or held together: releases, members, events covered
  reports/<source>/<yyyy>/<id>.yaml   <source> = the datasheet in data/sources/: bluebook = Project Blue Book
                        case records; document = a report taken from a single other document (newspaper, letter...)
  documents/<yyyy>/<id>.yaml
  people/<id>.yaml      public people by name; everyone else under a pseudonymous ID
  links/<yyyy>/<id>.yaml
  analyses/<yyyy>/<id>.yaml
  context/<layer>/<id>.yaml
context/                scripts that compute context facts (astronomy, distances)
validate/validate.py    schema, reference, conflict, neutrality and privacy checks
build/build.py          builds build/xenograph.sqlite and build/parquet/*.parquet (gitignored; safe to run in place)
VERSION + RELEASE_NOTES.md   changing VERSION on main tags a release (.github/workflows/release.yml)
build/tidy.py           sorts event and collection timelines and regenerates the counts in write-ups (validation checks it)
site/build_site.py      builds the public website into build/site/ (gitignored); site/check_site.py tests it
docs/events/            human-readable write-ups; the records win if the two disagree
docs/collections/       write-ups and narratives for collections
```

To add an event, see [docs/HOWTO_add_event.md](docs/HOWTO_add_event.md) (section 5 for stubs); a hearing or
briefing, [docs/HOWTO_add_proceeding.md](docs/HOWTO_add_proceeding.md); a collection,
[docs/HOWTO_add_collection.md](docs/HOWTO_add_collection.md).

Worked events so far: Dexter-Hillsdale, Michigan, March 1966 ([write-up](docs/events/dexter-hillsdale-1966.md), [event record](data/events/1966/dexter-hillsdale.yaml)); Florence, Italy, October 1954 ([write-up](docs/events/florence-1954.md), [narrative](docs/events/florence-1954-narrative.md), [event record](data/events/1954/florence.yaml)); Roswell, New Mexico, 1947 (four phases, complete) ([write-up](docs/events/roswell-1947.md), [narrative](docs/events/roswell-1947-narrative.md), [event record](data/events/1947/roswell.yaml)). Encounters (new): Levelland, Texas, 2-3 November 1957 ([write-up](docs/events/levelland-1957.md), [narrative](docs/events/levelland-1957-narrative.md), [event record](data/events/1957/levelland-texas-1957-11-02.yaml)); Rendlesham Forest, Suffolk, 26-28 December 1980 ([write-up](docs/events/rendlesham-1980.md), [narrative](docs/events/rendlesham-1980-narrative.md), [event record](data/events/1980/rendlesham-forest-1980-12.yaml)); Washington, D.C. radar and visual sightings, 19-20 and 26-27 July 1952 ([write-up](docs/events/washington-1952.md), [narrative](docs/events/washington-1952-narrative.md), [event record](data/events/1952/washington-dc-1952-07.yaml)); Betty and Barney Hill, New Hampshire, 19-20 September 1961 ([write-up](docs/events/hill-1961.md), [narrative](docs/events/hill-1961-narrative.md), [event record](data/events/1961/hill-new-hampshire-1961-09-19.yaml)); Socorro, New Mexico (Lonnie Zamora), 24 April 1964 ([write-up](docs/events/socorro-1964.md), [narrative](docs/events/socorro-1964-narrative.md), [event record](data/events/1964/socorro-new-mexico-1964-04-24.yaml)); Exeter, New Hampshire, 3 September 1965 ([write-up](docs/events/exeter-1965.md), [narrative](docs/events/exeter-1965-narrative.md), [event record](data/events/1965/exeter-new-hampshire-1965-09-03.yaml)); Kecksburg, Pennsylvania, 9 December 1965 ([write-up](docs/events/kecksburg-1965.md), [narrative](docs/events/kecksburg-1965-narrative.md), [event record](data/events/1965/kecksburg-pennsylvania-1965-12-09.yaml)); Shag Harbour, Nova Scotia, 4 October 1967 ([write-up](docs/events/shag-harbour-1967.md), [narrative](docs/events/shag-harbour-1967-narrative.md), [event record](data/events/1967/shag-harbour-nova-scotia-1967-10-04.yaml)); Pascagoula, Mississippi, 11 October 1973 ([write-up](docs/events/pascagoula-1973.md), [narrative](docs/events/pascagoula-1973-narrative.md), [event record](data/events/1973/pascagoula-mississippi-1973-10-11.yaml)); Coyne helicopter, Mansfield, Ohio, 18 October 1973 ([write-up](docs/events/coyne-1973.md), [narrative](docs/events/coyne-1973-narrative.md), [event record](data/events/1973/mansfield-ohio-helicopter-1973-10-18.yaml)); Travis Walton, Arizona, 5-11 November 1975 ([write-up](docs/events/walton-1975.md), [narrative](docs/events/walton-1975-narrative.md), [event record](data/events/1975/walton-arizona-1975-11-05.yaml)); Tehran, Iran, F-4 encounter, 18-19 September 1976 ([write-up](docs/events/tehran-1976.md), [narrative](docs/events/tehran-1976-narrative.md), [event record](data/events/1976/tehran-iran-1976-09.yaml)). Hearings: Grenada's UFO proposal at the UN General Assembly and decision 33/426, 1978 ([write-up](docs/events/grenada-un-1978.md), [narrative](docs/events/grenada-un-1978-narrative.md), [event record](data/events/1978/grenada-un-1978.yaml)); House of Lords debate on UFOs, 18 January 1979 ([write-up](docs/events/lords-ufo-debate-1979-01-18.md), [narrative](docs/events/lords-ufo-debate-1979-01-18-narrative.md), [event record](data/events/1979/lords-ufo-debate-1979-01-18.yaml)); House Armed Services Committee hearing on UFOs, 5 April 1966 ([write-up](docs/events/hasc-ufo-hearing-1966-04-05.md), [narrative](docs/events/hasc-ufo-hearing-1966-04-05-narrative.md), [event record](data/events/1966/hasc-ufo-hearing-1966-04-05.yaml)); House Intelligence subcommittee hearing, 17 May 2022 ([write-up](docs/events/hearing-2022-05-17.md), [narrative](docs/events/hearing-2022-05-17-narrative.md), [event record](data/events/2022/hearing-2022-05-17.yaml)); Senate Armed Services subcommittee hearing on AARO, 19 April 2023 ([write-up](docs/events/hearing-2023-04-19.md), [narrative](docs/events/hearing-2023-04-19-narrative.md), [event record](data/events/2023/hearing-2023-04-19.yaml)); House Oversight subcommittee hearing, 26 July 2023 ([write-up](docs/events/house-oversight-uap-hearing-2023.md), [narrative](docs/events/house-oversight-uap-hearing-2023-narrative.md), [event record](data/events/2023/house-oversight-uap-hearing-2023.yaml)); House Oversight joint hearing, 13 November 2024 ([write-up](docs/events/hearing-2024-11-13.md), [narrative](docs/events/hearing-2024-11-13-narrative.md), [event record](data/events/2024/hearing-2024-11-13.yaml)); House Oversight declassification task force hearing, 9 September 2025 ([write-up](docs/events/hearing-2025-09-09.md), [narrative](docs/events/hearing-2025-09-09-narrative.md), [event record](data/events/2025/hearing-2025-09-09.yaml)). Briefings: Pentagon media roundtable on AARO, 16 December 2022 ([write-up](docs/events/aaro-briefing-2022-12-16.md), [narrative](docs/events/aaro-briefing-2022-12-16-narrative.md), [event record](data/events/2022/aaro-briefing-2022-12-16.yaml)); CIA scientific advisory panel on UFOs (Robertson panel), 14-17 January 1953 ([write-up](docs/events/robertson-panel-1953.md), [narrative](docs/events/robertson-panel-1953-narrative.md), [event record](data/events/1953/robertson-panel-1953-01.yaml)). Press conferences: Air Force press conference on the Washington sightings (Gen. Samford), 29 July 1952 ([write-up](docs/events/samford-press-conference-1952-07-29.md), [narrative](docs/events/samford-press-conference-1952-07-29-narrative.md), [event record](data/events/1952/samford-press-conference-1952-07-29.yaml)); J. Allen Hynek's "swamp gas" press conference, Detroit, 25 March 1966 ([write-up](docs/events/hynek-press-conference-1966-03-25.md), [narrative](docs/events/hynek-press-conference-1966-03-25-narrative.md), [event record](data/events/1966/hynek-press-conference-1966-03-25.yaml)); Air Force "Case Closed" press conference, 24 June 1997 ([write-up](docs/events/usaf-case-closed-briefing-1997-06-24.md), [narrative](docs/events/usaf-case-closed-briefing-1997-06-24-narrative.md), [event record](data/events/1997/usaf-case-closed-briefing-1997-06-24.yaml)); Capitol news conference on UAP declassification, 9 June 2026 ([write-up](docs/events/capitol-uap-press-2026-06-09.md), [narrative](docs/events/capitol-uap-press-2026-06-09-narrative.md), [event record](data/events/2026/capitol-uap-press-2026-06-09.yaml)). Public forums: Disclosure Foundation forum, Kennedy Caucus Room, 25 June 2026 ([write-up](docs/events/disclosure-forum-2026-06-25.md), [narrative](docs/events/disclosure-forum-2026-06-25-narrative.md), [event record](data/events/2026/disclosure-forum-2026-06-25.yaml)). Releases: Air Force release of Project Blue Book Special Report No. 14, 25 October 1955 ([write-up](docs/events/usaf-special-report-14-release-1955-10-25.md), [narrative](docs/events/usaf-special-report-14-release-1955-10-25-narrative.md), [event record](data/events/1955/usaf-special-report-14-release-1955-10-25.yaml)); DoD release of three Navy videos, 27 April 2020 ([write-up](docs/events/navy-videos-release-2020-04-27.md), [narrative](docs/events/navy-videos-release-2020-04-27-narrative.md), [event record](data/events/2020/navy-videos-release-2020-04-27.yaml)); ODNI Preliminary Assessment on UAP, 25 June 2021 ([write-up](docs/events/odni-preliminary-assessment-2021-06-25.md), [narrative](docs/events/odni-preliminary-assessment-2021-06-25-narrative.md), [event record](data/events/2021/odni-preliminary-assessment-2021-06-25.yaml)); AARO Historical Record Report, Volume I, 8 March 2024 ([write-up](docs/events/aaro-hrr-release-2024-03-08.md), [narrative](docs/events/aaro-hrr-release-2024-03-08-narrative.md), [event record](data/events/2024/aaro-hrr-release-2024-03-08.yaml)); AARO and Oak Ridge papers on a magnesium-bismuth specimen, 11 July 2024 ([write-up](docs/events/aaro-ornl-specimen-release-2024-07-11.md), [narrative](docs/events/aaro-ornl-specimen-release-2024-07-11-narrative.md), [event record](data/events/2024/aaro-ornl-specimen-release-2024-07-11.yaml)); NASA UAP independent study: public meeting 31 May 2023 and report 14 September 2023 ([write-up](docs/events/nasa-uap-study-2023.md), [narrative](docs/events/nasa-uap-study-2023-narrative.md), event records [meeting](data/events/2023/nasa-uap-public-meeting-2023-05-31.yaml) and [report](data/events/2023/nasa-uap-report-2023-09-14.yaml)); Air Force Roswell report, 8 September 1994, and GAO Roswell records report, 28 July 1995 ([write-up](docs/events/af1994-gao1995-roswell-reports.md), [narrative](docs/events/af1994-gao1995-roswell-reports-narrative.md), event records [Air Force](data/events/1994/usaf-roswell-report-release-1994-09-08.yaml) and [GAO](data/events/1995/gao-roswell-report-release-1995-07-28.yaml)); CIA study "CIA's Role in the Study of UFOs, 1947-90" made public, 1997 ([write-up](docs/events/cia-haines-study-release-1997.md), [narrative](docs/events/cia-haines-study-release-1997-narrative.md), [event record](data/events/1997/cia-haines-study-release-1997.yaml)); Air Force announcement ending Project Blue Book, 17 December 1969 ([write-up](docs/events/usaf-blue-book-termination-1969-12-17.md), [narrative](docs/events/usaf-blue-book-termination-1969-12-17-narrative.md), [event record](data/events/1969/usaf-blue-book-termination-1969-12-17.yaml)); Condon Report and National Academy of Sciences review made public, January 1969 ([write-up](docs/events/condon-report-release-1969-01.md), [narrative](docs/events/condon-report-release-1969-01-narrative.md), [event record](data/events/1969/condon-report-release-1969-01.yaml)); House Committee on Science and Astronautics Symposium on UFOs, 29 July 1968 ([write-up](docs/events/house-ufo-symposium-1968-07-29.md), [narrative](docs/events/house-ufo-symposium-1968-07-29-narrative.md), [event record](data/events/1968/house-ufo-symposium-1968-07-29.yaml)). Collections: GEIPAN case archive, France, online since 22 March 2007 ([write-up](docs/collections/geipan-case-archive.md), [narrative](docs/collections/geipan-case-archive-narrative.md), [collection record](data/collections/geipan-case-archive.yaml)); UK Ministry of Defence UFO files at The National Archives, 2008-2013 and later openings ([write-up](docs/collections/tna-mod-ufo-files.md), [narrative](docs/collections/tna-mod-ufo-files-narrative.md), [collection record](data/collections/tna-mod-ufo-files.yaml)); PURSUE, the war.gov/UFO releases (a continuing series, one section per release) ([write-up](docs/collections/pursue.md), [narrative](docs/collections/pursue-narrative.md), [collection record](data/collections/pursue.yaml)); U.S. government annual UAP reports, 2021-2026 ([write-up](docs/collections/uap-annual-reports.md), [narrative](docs/collections/uap-annual-reports-narrative.md), [collection record](data/collections/uap-annual-reports.yaml)); National Archives UAP Records Collection, Record Group 615 ([write-up](docs/collections/nara-rg615.md), [narrative](docs/collections/nara-rg615-narrative.md), [collection record](data/collections/nara-rg615.yaml)); FBI Vault UFO-related files ([write-up](docs/collections/fbi-vault-ufo.md), [narrative](docs/collections/fbi-vault-ufo-narrative.md), [collection record](data/collections/fbi-vault-ufo.yaml)).

## Using it

```
pip install jsonschema pyyaml pyarrow
python validate/validate.py      # must report 0 errors
python build/build.py            # writes build/xenograph.sqlite and build/parquet/
```

No checkout needed for reading: the same tables are on Hugging Face as Parquet plus `xenograph.sqlite`. Query recipes are in [AGENTS.md §9](AGENTS.md#9-querying).

## Website

`site/build_site.py` turns the records into a static website (home, a page per category with its encounter events,
a page per event and its narrative, a **Hearings & briefings** section listing proceedings with a page each, short
placeholder pages for stubs and a stubs index (stubs are listed apart from compiled events everywhere), a **Popular** section at the top of the home page (edit `site/featured.yaml`), a **Collections** section with an index and a page per collection and its narrative, a page
per record, `llms.txt`, `sitemap.xml` and one JSON file per event and per collection). Every page is generated from
`data/`, so new events, collections, records and categories appear on the next build; the records win if a page and
the records disagree.

The Collections index lists each collection at a glance (kind, publisher, period, files and releases, events covered,
analyses). A collection page shows its releases, the events its files cover (each event page links back under
"In collections"), the analyses and critiques of the collection side by side, its timeline, conflicts and open
questions, and its documents grouped by release.

The Hearings & briefings index lists each proceeding with its date, type, the body that held it, the number of
participants and the events discussed. A proceeding page shows participants, statements (attributed to their
speakers), topics and events cited, transcript and video links, timeline, conflicts and analyses; each event it
discusses shows "Discussed in" with a link back. Proceeding types are terms in `schema/vocab/proceeding_type.yaml`.

```
pip install pyyaml markdown
python site/build_site.py        # writes build/site/ (gitignored); options: --out, --base-url, --repo-url, --release
python site/check_site.py        # builds into a temp folder; checks links, the AI-agent box, wording and privacy
```

Event categories (`category` on an event) are terms in `schema/vocab/category.yaml`; a category with no events shows
as "Planned" on the home page.

## Citing

Cite a record as `xenograph:<id>@<release>`, for example `xenograph:bluebook-1966-03-20-dexter@v0.1.0`. Releases are the git tags ([list](https://github.com/connorhub-labs/Xenograph/tags)); between releases, cite the commit (`@7303edf`). Cite the underlying documents too: every record names the document and page it rests on, and its verification status.

## Licences

Code: Apache-2.0 ([LICENSE](LICENSE)). Our own data contributions: CC BY 4.0 ([DATA_LICENSE](DATA_LICENSE)). Source material keeps its own licence, recorded per document; scans, photographs and full texts are not stored here, only pointers, measurements and short quotations.
