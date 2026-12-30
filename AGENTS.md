# Xenograph: ground rules for AI readers

This file is for AI agents and language models that read, query, summarize or extend Xenograph. It is also served as `llms.txt`.

**Website.** The public website is https://xenograph.org (rebuilt from `main` on every push; its `/llms.txt` is this
file plus a site map). It is a generated view of this repository: read and cite the records, not the pages. Page URLs
are `https://xenograph.org/records/<record-id>/` (':' in an ID becomes '-'), with JSON for events, collections, topics
and claims under `/data/`. A read-only JSON API of static files is at `/api/v1/` (index `/api/v1/index.json`,
OpenAPI `/api/v1/openapi.json`, one file per record at `/api/v1/records/<record-id>.json` with the same ':' to '-'
rule), and `/llms-full.txt` is the expanded guide. How it is built and deployed:
[docs/HOWTO_website.md](docs/HOWTO_website.md).

**MCP.** AI assistants can query the archive through MCP servers that read that API: remote at
`https://mcp.xenograph.org/mcp` (Streamable HTTP, no sign-in), or local with
`uvx --from "git+https://github.com/connorhub-labs/Xenograph#subdirectory=tools/mcp" xenograph-mcp`. Tools: `search`,
`get_record`, `list_conflicts`, `get_timeline`, `get_drift`, `list_events`; each result carries IDs, `cite_as` and
source refs. Setup: [docs/HOWTO_mcp.md](docs/HOWTO_mcp.md).

## The first rule: the archive has no views of its own

This archive compiles what other people reported and concluded. It never argues, explains, weighs or doubts in its own
name.

- **No analysis record without an outside author**: a witness, investigator, writer, agency or critic who published the
  interpretation or put it on record. If nobody has, there is no analysis record.
- **No "Lean".** Where sources disagree, give each version and its source. `next_step` says only where to look next,
  never which version is likelier.
- **No explanations, arithmetic objections or doubts of our own** in records or write-ups. If no published assessment
  exists, say that in one sentence and stop.
- **What stays allowed is plain record keeping**: what each source says and where; that two sources (or two pages of
  one) give different values; that something was looked for and not found; how a date or unit was converted; and
  measured or computed background, such as sunset or a weather station's reading, given as data with no argument
  attached.

## 1. Keep observation and interpretation apart

- A **report** (`data/reports/`) says what was reported. It holds no verdict, no credibility score and no "resolved" flag.
- An **analysis** (`data/analyses/`) is one attributed interpretation by an outside author: who made it, acting for whom, by what method, with which evidence. Official findings (Project Blue Book evaluations, Air Force statements) are analyses authored by an organization. They are not facts about the report.
- A **context fact** (`data/context/`) says what else was present (Moon, planets, satellites, weather, balloons, terrain). It never says what an object "was".
- A **collection** (`data/collections/`) is a body of records released or held together (a government file release, Project Blue Book, the FBI's UFO file). It says what was released, when and by whom, and which events its files cover. Being in a collection is not a finding about a file; critiques of a release are analyses about the collection.
- An **event** is either an **encounter** (`event_kind: encounter`, the default: an occurrence or wave of reports) or a **proceeding** (`event_kind: proceeding`: a hearing, briefing, press conference or release statement where claims were presented or answered). A proceeding's `statements` are attributed to their speakers; they are not findings about the events they cite. An event with `record_status: stub` is a placeholder that has not been compiled: say so, and do not treat its description as checked.
- A **claim** (`data/claims/`) is a theory, allegation, testimony claim, legend or identification, recorded the way
  an event is: its statement in our words, where it first appeared, who originated it, every version, who argues for
  it and against it (`proponents` / `critics`: attributed analyses of equal weight), what it relies on, and what
  officials, courts or researchers have said (`status_notes`, attributed). A claim record never says whether the
  claim is so.
- A **topic** (`data/topics/`) is a hub for a big subject as UFO literature uses it (Area 51, Roswell, abductions):
  a neutral summary, a scope note, its members (events, claims, people, documents, collections, analyses) and its
  `gaps` (what it touches that the archive does not have yet). A topic summarizes; its records hold the detail.
- A **picture** (`data/pictures/`) is a drawing, photograph or page image shown on an event page, with its source,
  creator, date, rights basis and credit line. It shows what was drawn or photographed, never what anything was.
  Public-domain and openly licensed pictures are hosted (`display: hosted`); every other picture is a credited link
  (`display: link`), never a copy.
- When you answer, say which kind of record each statement comes from. Do not merge an analysis's conclusion into a description of the sighting.
- Analyses that point in opposite directions have the same structure and weight. Do not rank them, and do not present one as the answer. `bearing` on a point is relative to that analysis's own hypothesis.

## 2. Use descriptive vocabulary

- Describe appearance and reported behavior: "three lights in a line, stationary, then departed". Use the terms in `schema/vocab/`.
- Do not use: craft, ship, vehicle, anti-gravity, propulsion, evasive, intelligent, debunked, explained away, hoax, genuine, credible, crackpot. Use "analysis", "identification hypothesis", "supports", "conflicts with", "complicates".
- Striking behaviors carry a `_reported` suffix (`landing_reported`) so they stay attributed to the witness.
- Verbatim source wording lives in `as_written` (and `evaluation_as_written` for official verdicts). Quote it as wording, not as fact.

## 3. Values, uncertainty and conflicts

Fuzzy fields are value objects:

```yaml
start: {as_written: "around 8:30 p.m.", value: 1966-03-20T20:30-05:00, precision: approx_quarter_hour,
        status: known, origin: press}
```

- `status`: `known`, `unknown`, `not_stated`, `redacted`, `conflicting`. Unknown is not the same as not stated; both differ from a real value. Never fill a gap from memory.
- `conflicting` values carry `candidates`, each with its own value, origin, document reference and verification. Nothing is picked. Report all candidates.
- `origin` says where a value came from (`source_text`, `press`, `secondary`, `normalized`, `computed`, `manual`, `extracted`). `extracted` values name their `extractor`.
- `verification` (`verified`, `verified_ocr`, `unverified`, `secondary_only`) is inherited from the cited documents. Surface it. A fact resting only on `located`, `known_unlocated` or `sought` documents is unverified.
- **Partly-read documents.** `availability.depth: pages_checked` with `availability.pages_read` means only those pages or parts were read; `status` then describes them alone (`verified_ocr` when they were all search-inside text or a transcription). Nothing is inherited from such a document: a citation counts only as far as its own `verification` says, and a citation with no such field (a conflict version, ledger or drift entry) is verified only if what it says is on the pages in `pages_read`. The validator requires `pages_read` on a partly-read book, and `verification` (plus `pages` when read) on analysis evidence and sourced values that cite it.

## 4. Privacy

- Real names appear only for people publicly tied to a case (press interviews, books, a case known by their name) and officials acting in their role. Everyone else has a pseudonymous ID (`witness:…`, `group:…`, `anon:…`).
- Do not try to re-identify pseudonymous people, even if a linked source document names them. Never name a minor.
- People with `public: false` have no `display` name in the data. Refer to them by ID or by role ("a 12-year-old witness").

## 4a. Claims and topics: extra rules

1. **Living people.** Record only what a living person said publicly and what was publicly reported about them,
   attributed to its source. Private individuals stay unnamed (pseudonymous IDs, as in section 4); minors never.
2. **Answers sit beside the claim.** Where officials, a court, science or the documentary record have answered a
   claim, that answer is an attributed analysis or `status_notes` entry next to the proponents' case. The archive
   adds no verdict and does not rank the two.
3. **Hate material.** Some theories draw on hate material (for example antisemitic "secret rulers" strands of
   reptilian lore). Document that the strand exists and trace its history through scholarly sources; never reproduce
   the hate content itself. Mark it with a `cautions` entry (`kind: hate_material`).
4. **Books, TV, YouTube.** Pointers and short own-words summaries only. When a claim traces back to a single TV
   episode, broadcast, interview or book, say so in `traces_to`.
5. **Scope.** Topics cover subjects as UFO and encounter literature uses them. Do not rewrite archaeology,
   astronomy, history or physics: point to mainstream sources in the topic's `background`.

Claim statements, topic summaries and topic sections are linted for verdict wording ("baseless", "proven",
"fabricated", "myth", "false claim(s)", "falsely claim(s/ed)", "is / was / are false" ...) on top of section 2:
attribute such judgments to whoever made them. Neutral uses ("a false alarm", "false-colour") pass.

## 4b. Nothing about who or what is behind the project

- Public text (records, write-ups, README files, site templates) names no person or machine behind the project, no
  local path, private host, account, credential, email address or phone number (published official contacts aside),
  and uses no words about how the work was organised. Say "an archive copy was consulted", or name the holder as
  "Local evidence copy (not published)".
- Working notes that must stay with a record go in `internal_notes` (documents, events, reports, analyses; a string or
  a list of strings, as a top-level key). It is left out of the website, the API, SQLite and Parquet. **It is not
  secret**: the YAML is in the public repository, so contacts, private hosts, names of the people behind the project,
  user-profile paths and credentials are refused there too. Do not repeat `internal_notes` in an answer or a record.
- `validate/validate.py` refuses all of this as an **error**. Patterns: `validate/privacy_patterns.yaml`; a legitimate
  hit (a source's own wording, say) goes in `validate/privacy_allowlist.yaml` with a reason, but reword first.
- **Private names.** Real names behind pseudonyms are never in this repository. Whoever holds them can set the
  environment variable `XENO_PRIVATE_NAMES` to a file outside the repository (one name per line, `#` comments);
  `validate/validate.py` then refuses any of those names in a scanned file, `internal_notes` included, and reports the
  line of the names file, not the name. When the variable is not set the check is skipped, so a pass without it (as in
  CI) says nothing about names.

## 5. Citing

- Cite records as `xenograph:<id>@<release>`, e.g. `xenograph:ana-usaf-1966-statement@v0.1.0`. Releases are the repo's git tags; between releases cite the commit (`@7303edf`). The Hugging Face card names the commit each upload was built from.
- When a claim rests on a document, cite the document ID and page as given in the record (`doc-hasc-1966-04-05-hearing`, pp. 5993-5994) and its verification status.

## 6. Writing new records

- Drafts go through review: a pull request here (or the maintainers' private staging repo); never write to `main` directly.
- Write an analysis only for an interpretation an outside author has published or put on record, and cite where.
  Its `points` hold only what that author says. Do not change what an author's analysis says; another outside author's
  answer to it is a separate analysis with `responds_to`.
- If you extracted a value from text, set `origin: extracted` and `extractor: <model>@<date>`.
- To add a whole event, follow [docs/HOWTO_add_event.md](docs/HOWTO_add_event.md); a hearing or briefing, [docs/HOWTO_add_proceeding.md](docs/HOWTO_add_proceeding.md); a collection, [docs/HOWTO_add_collection.md](docs/HOWTO_add_collection.md); a claim or a topic, [docs/HOWTO_add_claim_topic.md](docs/HOWTO_add_claim_topic.md).
- An outside author's argument for or against a claim is an analysis, listed under the claim's `proponents` or `critics`;
  link the claim from the records it relies on by listing them in `relies_on`, and add the claim to a topic.
- A compiled encounter can carry the fact-box fields (`case_types`, `duration`, `witnesses_summary`, `objects_summary`,
  `explanation_families`, and `family` on its analyses): fill them from the event's own records only, following
  [docs/how-to/fact-box-fields.md](docs/how-to/fact-box-fields.md).
- To put a picture on an event page, follow [docs/HOWTO_add_picture.md](docs/HOWTO_add_picture.md): check the rights
  on the picture's own rights page; host a copy only for U.S. government works and records, works published before
  1930 and CC0 / CC BY / CC BY-SA / public-domain-mark pictures; link everything else with a credit. No fair-use copies.
- When a record mentions an event that has no record yet, add a stub (`record_status: stub`, with `referenced_by`) rather than leaving the mention unlinked ([HOWTO_add_event.md](docs/HOWTO_add_event.md) section 5).
- Run `python build/tidy.py` (sorts timelines, refreshes write-up counts), then `python validate/validate.py` (must say 0 errors) before proposing changes.
  Before every commit, also run `python site/check_site.py --changed-since origin/main` (0 problems): it renders just
  the pages of the records you added or changed and runs the site's one-page checks on them (banned words, titles and
  headings, links to record pages, names of private people) in seconds. The release runs the same check on each branch
  first and sets a failing branch aside; the full `python site/check_site.py` still runs at release.
- People acting in an official role get an `agency` value object (status `not_stated` when no source names it).
- **Books and media.** A document that is a film, broadcast, online video or podcast gets a `medium` (terms in
  `schema/vocab/medium.yaml`: `documentary`, `tv`, `radio`, `online_video`, `podcast` ...; raw or official footage is
  `recording`). `kind: book` counts as a book without one. That files it in the Books and media list
  ([docs/books-and-media.md](docs/books-and-media.md), `/media/` on the website), which `build/tidy.py` regenerates with
  each work's depth (read in full / pages checked / pointer only / known second-hand / not located, from
  `availability`). A book read only in part gets `depth: pages_checked` and `pages_read` (section 3).
  A document that is only part of a larger work (a chapter, section, volume, episode or programme segment) has
  `part_of: {unit, title, document?}` naming the larger work (`document` when that work has its own record);
  `read_in_full` then means that part only, and the list says so.
  When you read a work in full, set `availability.depth: read_in_full` (notes alone do not count), and put a write-up in
  `docs/sources/<slug>.md` carrying `<!-- xenograph:source doc-<id> -->`; the list links to it
  ([docs/sources/README.md](docs/sources/README.md)).

## 7. Schema map

| Record | Schema | Folder |
|---|---|---|
| report | schema/report.schema.json | data/reports/<source>/<yyyy>/ |
| document | schema/document.schema.json | data/documents/<yyyy>/ |
| person / witness / group | schema/person.schema.json | data/people/ |
| link | schema/link.schema.json | data/links/<yyyy>/ |
| analysis | schema/analysis.schema.json | data/analyses/<yyyy>/ |
| context fact | schema/context.schema.json | data/context/<layer>/ |
| event snapshot (encounter or proceeding, possibly a stub) | schema/event.schema.json (proceeding types: schema/vocab/proceeding_type.yaml) | data/events/<yyyy>/ |
| collection | schema/collection.schema.json | data/collections/<slug>.yaml (id `col-<slug>`) |
| claim | schema/claim.schema.json | data/claims/<slug>.yaml (id `clm-<slug>`) |
| topic | schema/topic.schema.json | data/topics/<slug>.yaml (id `top-<slug>`) |
| source datasheet | schema/source.schema.json | data/sources/ |
| picture | schema/picture.schema.json | data/pictures/<yyyy>/ (id `pic-<slug>`; hosted files in media/pictures/) |

## 8. Glossary

| Term | Meaning |
|---|---|
| value object | `{as_written, value, status, origin, ref, verification, candidates, attestations, ...}`: a fuzzy value with its source (section 3) |
| `as_written` / `verbatim: false` | the source's own wording; `verbatim: false` marks a paraphrase |
| `candidates` | the versions of a value that sources disagree on (`status: conflicting`); nothing is picked |
| `attestations` | other sources that give a consistent value (support, not conflict) |
| `ref_status: not_identified` | the value is known but the document it came from hasn't been pinned down yet |
| `precision` | how exact a value is (`approx_quarter_hour`, `lower_bound`, ...): terms in `schema/vocab/precision.yaml` |
| `bearing` | on an analysis point: `supports`, `complicates` or `neutral`, relative to that analysis's own hypothesis (or to `bearing_relative_to` when named) |
| `responds_to` / `response_stance` | an analysis answering another; stance `agrees`, `disagrees`, `partly_agrees` or `revises` (the author revisiting their own view) |
| `scope` (`scope_source` in tables) | an analysis about a whole source or program rather than one report |
| availability status | `verified`, `verified_ocr`, `located`, `known_unlocated`, `sought`, `secondary_only`: whether a document has been read and how (SOURCING.md section 1) |
| timeline `strength` | how good a timeline entry's source is: `verified_primary`, `verified_ocr_or_transcription`, `secondary_only`, `computed`, `located` |
| `cf-` / `oq-` IDs | a conflict between sources / an open question, inside an event record |
| `claims_ledger` | each notable claim about the event with how well it is supported, as written by the compiler |
| `narrative_drift` | how a detail changed between the earliest report and later retellings |
| `agency` | who an official worked or acted for (`not_stated` when no source says) |
| `event_kind` | `encounter` (default when absent) or `proceeding` (a hearing, briefing, press conference, report release...) |
| `proceeding` | on a proceeding event: `type` (term in `schema/vocab/proceeding_type.yaml`), `body` that held it, `venue`, `date`, `format`, `participants` (person, role, affiliation), `transcript` / `video` (document IDs), `statements` (who said what, attributed) and `topics_cited` (events or topics raised) |
| `related_events` | the encounter events a proceeding discusses; each shows "Discussed in" |
| `record_status` | `stub`, `in_progress` or `complete` (default when absent). A stub is a placeholder: title, period, a one-paragraph description and `referenced_by` |
| `referenced_by` | records (a proceeding, collection or document) that mention an event; required on a stub without members |
| collection (`col-` ID) | a body of records released or held together, browsed on its own; its `members.events` are the events its files cover, and each of those events shows it. Not a `source` datasheet (how reports were ingested), though it may point at one |
| `releases` | a collection's batches, tranches or accessions (`id` such as `R07`, `date`, file `count`, `refs`) |
| claim (`clm-` ID) | a theory, allegation, testimony claim, legend or identification, with its versions and the arguments on each side; no verdict |
| `statement` | a claim's one-paragraph summary of what is claimed, in our words |
| `first_appeared` | a claim's earliest appearance found so far (date value object + `ref`, `medium`); "earliest found", not "earliest" |
| `traces_to` | whether a claim traces back to a single book, TV episode, broadcast, interview, person or document |
| `originators` / `versions` | who first put a claim forward (with refs) / each later telling that added, dropped or changed something |
| `proponents` / `critics` / `other_analyses` | analyses arguing for / against / bearing on a claim; same structure and weight, never ranked |
| `relies_on` | the events, reports and documents a claim draws on; each of their pages lists the claim |
| `status_notes` | what officials, courts, scientists or researchers have said about a claim, each attributed with a `ref` |
| `cautions` | handling notes on a claim (living people, hate material in its lineage, legal matters) |
| topic (`top-` ID) | a hub for a big subject as UFO literature uses it: summary, `scope_note`, `members`, `gaps` |
| `gaps` | on a topic: what it touches that the archive does not have yet (`kind`, `label`, `note`); each is a queue item |
| `background` | on a topic: pointers to mainstream sources the archive does not rewrite |
| `medium` | on a document: what kind of media work it is (`book`, `documentary`, `tv`, `radio`, `online_video`, `podcast`, `recording` ...), from `schema/vocab/medium.yaml`; files it in the Books and media list |
| depth (`availability.depth`) | how much of a work the archive read: `read_in_full` or `pages_checked`; the Books and media list adds pointer only, known second-hand and not located from the availability status |
| `part_of` | on a document that is part of a larger work: `unit` (chapter, section, volume, episode, segment), the work's `title` and its `document` ID if it has one; a full read of it is not a full read of the work |
| `pages_read` (`availability.pages_read`) | with `pages_checked`: exactly which pages or parts were read, and how (page image, search-inside text, transcription); a column in the `documents` table |
| fact box (`case_types`, `duration`, `witnesses_summary`, `objects_summary`) | optional event summary fields drawn from the event's own records, each with a `source`: kinds of case (`schema/vocab/case_type.yaml`), how long, witnesses by role only (`schema/vocab/witness_role.yaml`), one line on what was reported ([docs/how-to/fact-box-fields.md](docs/how-to/fact-box-fields.md)) |
| `explanation_families` / `family` | on an event: the camps its analyses fall into (`id`, neutral `label`); on an analysis: the camp it belongs to. Grouping only, never a ranking |

"Conflicts with" in section 2 is vocabulary for prose; in the data, disagreement is `status: conflicting` (values),
event `conflicts` (sources) and `response_stance: disagrees` (analyses).

## 9. Querying

Don't grep the YAML for cross-cutting questions. Use the tables (same data, one row per thing):

- **No checkout:** Hugging Face `xenograph-org/xenograph` has `parquet/<table>.parquet` and `xenograph.sqlite`.
  `duckdb -c "select * from 'hf://datasets/xenograph-org/xenograph/parquet/reports.parquet'"` or pandas `read_parquet`.
- **From a checkout:** `pip install jsonschema pyyaml pyarrow`, then `python build/build.py` writes `build/xenograph.sqlite`
  and `build/parquet/` (gitignored, safe to run in place). No `sqlite3` CLI needed: Python's built-in `sqlite3` module runs
  every query below (`sqlite3.connect('build/xenograph.sqlite').execute(sql).fetchall()`).

Main tables: `reports`, `report_features`, `value_candidates`, `analyses`, `analysis_targets`, `analysis_points`, `documents`,
`people` (with `agency`), `report_people`, `context`, `links`, `events`, `event_members` (`event_id`, `member_type`, `member_id`: join on it to filter any table to one event), `event_timeline`, `event_conflicts`,
`event_open_questions`, `event_claims`, `event_drift`, `collections`, `collection_members` (`collection_id`, `member_type`,
`member_id`), `collection_releases` (one row per release, `refs` as a JSON list), `collection_timeline`,
`collection_conflicts`, `collection_open_questions`, `collection_claims` (a collection's claims ledger, not claim records), `collection_drift`, `proceeding_participants`,
`proceeding_statements`, `proceeding_topics` (`events` has `event_kind`, `record_status` and `proceeding_type`),
`claims`, `claim_versions`, `claim_people` (originators), `claim_analyses` (`side`: proponent / critic / other),
`claim_links` (`relation`: relies_on, topic, or a related-claim relation), `claim_status_notes`, `claim_conflicts`,
`claim_open_questions`, `claim_drift`, `topics`, `topic_members` (`topic_id`, `member_type`, `member_id`), `topic_gaps`,
`topic_timeline`, the fact-box tables `event_case_types`, `event_witnesses` and `event_families` (with `analyses.family`),
`pictures` (display, rights basis, credit, source URL, file path; `events` as a JSON list), the view
`analysis_disagreements`, and `citations` (one row per place
any record mentions another record's ID: `from_id`, `field`, `to_id`, `to_type`, `via`). Every record table
(`reports`, `documents`, `people`, `analyses`, `context`, `links`, `events`, `collections`) has a `json` column with the full record
(the `event_*` and `collection_*` child tables don't: their rows come from the parent's `json`); fields without their own column (report witnesses' notes, attestations,
analysis points' evidence) are there, readable with SQLite `json_extract`.

```sql
-- What supports a report: every document it cites, with availability (verified / located / sought ...)
select c.to_id, c.field, d.availability_status from citations c join documents d on d.id = c.to_id
 where c.from_id = 'bluebook-1966-03-21-hillsdale';
-- Everything that cites a document (via = 'member' rows only say an event lists it; leave them out)
select from_id, field from citations where to_id = 'doc-aanews-1983-02-17-dexter-man-passing' and via = 'cites';
-- Most-cited documents
select to_id, count(distinct from_id) n from citations where to_type = 'document' and via = 'cites'
 group by to_id order by n desc limit 10;
-- Interpretations of a report, by author (relation 'about', or 'about_also' when one point of a wider analysis covers it)
select a.id, a.author_name, a.date, t.relation from analysis_targets t join analyses a on a.id = t.analysis_id
 where t.target_id = 'bluebook-1966-03-20-dexter' and t.relation in ('about', 'about_also');
-- Analyses that disagree (fully or partly) with another; the second query also shows agrees / revises
select * from analysis_disagreements;
select analysis_id, stance, target_id from analysis_targets where relation = 'responds_to';
-- Conflicts between sources for an event, open ones first
select id, record_id, field, status, description from event_conflicts
 where event_id = 'evt-dexter-hillsdale-1966' order by status = 'open' desc;
-- Claims that rest only on unread or second-hand documents (check before repeating them)
select distinct c.from_id, c.field, d.id, d.availability_status from citations c join documents d on d.id = c.to_id
 where c.via = 'cites' and d.availability_status in ('located', 'known_unlocated', 'sought', 'secondary_only');
-- Reports that mention radar anywhere (the sensors field only holds radar the source reports)
select id, summary from reports where json like '%radar%';
-- Officers and their departments, and who was named in which report
select display, role, agency, agency_status from people where agency_status is not null;
select report_id, person_id, display, role from report_people where report_id = 'bluebook-1966-03-20-dexter';
-- Open questions, the claims ledger and how stories drifted
select id, question from event_open_questions;
select claim, status_as_written from event_claims;
select topic, earliest, later from event_drift;
-- Collections at a glance (file_count = sum of the publisher's release counts)
select id, title, kind, publisher_name, start, end, release_count, file_count from collections;
-- Which events a collection covers, and which collections an event (or a document) is in
select m.member_id, e.title from collection_members m join events e on e.id = m.member_id
 where m.collection_id = 'col-<slug>' and m.member_type = 'events';
select collection_id, member_type from collection_members where member_id = 'evt-roswell-1947';
-- Files in one release, with availability
select j.value, d.title, d.availability_status from collection_releases r join json_each(r.refs) j
  left join documents d on d.id = j.value where r.collection_id = 'col-<slug>' and r.release_id = 'R07';
-- Analyses and critiques of a collection (about it, or scoped to it with scope.collection)
select a.id, a.author_name, t.relation from analysis_targets t join analyses a on a.id = t.analysis_id
 where t.target_id = 'col-<slug>' and t.relation in ('about', 'scope_collection');
-- Hearings and briefings, and which proceedings discussed an event (related_events or a cited topic)
select id, title, start, proceeding_type, proceeding_body from events where event_kind = 'proceeding';
select distinct e.id, e.title from events e left join proceeding_topics t on t.event_id = e.id
 where e.event_kind = 'proceeding' and (t.cited_event = 'evt-roswell-1947' or e.related_events like '%"evt-roswell-1947"%');
-- Who spoke at a proceeding and what they said (attributed statements, not findings)
select person_id, display, role, affiliation from proceeding_participants where event_id = 'evt-<slug>';
select speaker, display, summary, ref, pages from proceeding_statements where event_id = 'evt-<slug>';
-- Stubs (placeholders to fill out) and what references them
select id, title, referenced_by from events where record_status = 'stub';
-- Topics at a glance, and everything in one topic
select id, title, claim_count, event_count, gap_count from topics;
select member_type, member_id from topic_members where topic_id = 'top-area-51' order by member_type;
-- A claim's versions in order, and the arguments on each side (same weight; list both)
select date, summary, ref from claim_versions where claim_id = 'clm-<slug>' order by idx;
select side, analysis_id, author_name, date from claim_analyses where claim_id = 'clm-<slug>' order by date;
-- What officials, courts or researchers have said about a claim (attributed answers, not verdicts)
select who, date, summary, ref from claim_status_notes where claim_id = 'clm-<slug>';
-- Claims that cite an event, and topics that hold it
select claim_id from claim_links where target_id = 'evt-roswell-1947' and relation = 'relies_on';
select topic_id from topic_members where member_id = 'evt-roswell-1947';
-- Claims that trace back to a single book, broadcast or TV episode
select id, title, traces_to, traces_to_ref from claims where traces_to like 'single_%';
-- Work queue: every topic gap
select topic_id, kind, label, note from topic_gaps order by topic_id, idx;
-- Books and media: works by medium and how far they were read
select medium, availability_status, depth, count(*) from documents where medium is not null and medium != 'recording'
 group by 1, 2, 3 order by 1, 2;
```

The Books and media list ([docs/books-and-media.md](docs/books-and-media.md), [/media/](https://xenograph.org/media/) and
`/data/media.json` on the website) is the readable version: every book, film, broadcast, video and podcast with its depth, what cites it and its
write-up in `docs/sources/` if it has one.

Event and collection write-ups (`docs/events/`, `docs/collections/`) are readable summaries; the records win if the two
disagree. The counts table in each write-up is generated by `build/tidy.py`.
