---
license: cc-by-4.0
language: [en]
pretty_name: Xenograph
tags: [ufo, uap, archives, provenance, historical-records]
size_categories: [n<1K]
configs:
  - config_name: reports
    data_files:
      - split: train
        path: parquet/reports.parquet
  - config_name: report_features
    data_files:
      - split: train
        path: parquet/report_features.parquet
  - config_name: value_candidates
    data_files:
      - split: train
        path: parquet/value_candidates.parquet
  - config_name: links
    data_files:
      - split: train
        path: parquet/links.parquet
  - config_name: link_members
    data_files:
      - split: train
        path: parquet/link_members.parquet
  - config_name: analyses
    data_files:
      - split: train
        path: parquet/analyses.parquet
  - config_name: analysis_targets
    data_files:
      - split: train
        path: parquet/analysis_targets.parquet
  - config_name: analysis_points
    data_files:
      - split: train
        path: parquet/analysis_points.parquet
  - config_name: context
    data_files:
      - split: train
        path: parquet/context.parquet
  - config_name: context_about
    data_files:
      - split: train
        path: parquet/context_about.parquet
  - config_name: sources
    data_files:
      - split: train
        path: parquet/sources.parquet
  - config_name: documents
    data_files:
      - split: train
        path: parquet/documents.parquet
  - config_name: document_items
    data_files:
      - split: train
        path: parquet/document_items.parquet
  - config_name: people
    data_files:
      - split: train
        path: parquet/people.parquet
  - config_name: events
    data_files:
      - split: train
        path: parquet/events.parquet
  - config_name: event_members
    data_files:
      - split: train
        path: parquet/event_members.parquet
  - config_name: event_timeline
    data_files:
      - split: train
        path: parquet/event_timeline.parquet
  - config_name: proceeding_participants
    data_files:
      - split: train
        path: parquet/proceeding_participants.parquet
  - config_name: proceeding_statements
    data_files:
      - split: train
        path: parquet/proceeding_statements.parquet
  - config_name: proceeding_topics
    data_files:
      - split: train
        path: parquet/proceeding_topics.parquet
  - config_name: collections
    data_files:
      - split: train
        path: parquet/collections.parquet
  - config_name: collection_members
    data_files:
      - split: train
        path: parquet/collection_members.parquet
  - config_name: collection_releases
    data_files:
      - split: train
        path: parquet/collection_releases.parquet
  - config_name: claims
    data_files:
      - split: train
        path: parquet/claims.parquet
  - config_name: claim_versions
    data_files:
      - split: train
        path: parquet/claim_versions.parquet
  - config_name: claim_analyses
    data_files:
      - split: train
        path: parquet/claim_analyses.parquet
  - config_name: topics
    data_files:
      - split: train
        path: parquet/topics.parquet
  - config_name: topic_members
    data_files:
      - split: train
        path: parquet/topic_members.parquet
  - config_name: topic_gaps
    data_files:
      - split: train
        path: parquet/topic_gaps.parquet
---

# Xenograph

Browse the same records at **[xenograph.org](https://xenograph.org)**, the public website built from the repository (one page per record, event, collection, topic and claim; `/llms.txt` for AI readers).

Generated from the source repository [connorhub-labs/Xenograph](https://github.com/connorhub-labs/Xenograph) by a publishing job that checks for new commits every 15 minutes; the repository is the source of truth and this card names the commit each upload was built from.

An open archive of UFO/UAP records, the links between them, and analyses of
them, built so that people and AI systems can search the record without
conclusions built into the data. This release (Phase 0) holds one worked event:
Dexter-Hillsdale, Michigan, March 1966.

## What is in it

| Table | One row per |
|---|---|
| `reports` | reported observation (what was reported; no verdicts) |
| `report_features` | shape / light / motion / sound term, size, altitude (long format) |
| `value_candidates` | candidate or attestation for a fuzzy value; `kind = candidates` means the sources conflict |
| `links`, `link_members` | judged connection between records (wave, possible same occurrence, same witness) |
| `analyses`, `analysis_targets`, `analysis_points` | attributed interpretation, what it is about or responds to (with `stance`), and each claim with its evidence and `bearing` |
| `context`, `context_about` | computed fact about the sky, weather, satellites, balloons, terrain or distances, with method and inputs |
| `documents`, `document_items` | cited source document with availability status; page-level items in case files |
| `sources` | source datasheet |
| `people` | public people by name; everyone else pseudonymous (no name column) |
| `events`, `event_members`, `event_timeline` | event snapshot: members, timeline, conflicts, open questions; `event_kind` (encounter / proceeding) and `record_status` (stub / in_progress / complete) |
| `event_case_types`, `event_witnesses`, `event_families` | the event fact box: kinds of case (`schema/vocab/case_type.yaml`), witnesses by role (never names), and the explanation families its analyses fall into (`analyses.family` names each analysis's family; grouping only, never ranked). `events` also has `case_types`, `duration_as_written`, `duration_minutes`, `objects_summary` and their source ids |
| `event_conflicts` | disagreement between sources recorded in an event, with candidates and status |
| `event_open_questions`, `event_claims`, `event_drift` | an event's open questions, claims ledger, and how details changed between first report and retellings |
| `collections`, `collection_members`, `collection_releases` | body of records released or held together (a file release, an archive, a database): its members (documents, the events its files cover, analyses about it) and each release with date, file count and records |
| `proceeding_participants`, `proceeding_statements`, `proceeding_topics` | for proceedings (`events.event_kind = 'proceeding'`: hearings, briefings, press conferences): who took part, what each speaker said (attributed, not findings), and which events or topics they cited |
| `collection_timeline`, `collection_conflicts`, `collection_open_questions`, `collection_claims`, `collection_drift` | a collection's timeline, source disagreements, open questions, claims ledger and narrative drift (same shapes as the event tables) |
| `claims`, `claim_versions`, `claim_people`, `claim_analyses`, `claim_links`, `claim_status_notes`, `claim_conflicts`, `claim_open_questions` | a theory, allegation, testimony claim, legend or identification: its statement, first appearance, each version, originators, the analyses for and against it (`side`, same weight), what it relies on, and attributed answers from officials or researchers; no verdict |
| `topics`, `topic_members`, `topic_gaps`, `topic_timeline` | a hub for a big subject (Area 51, Roswell ...): its members (events, claims, people, documents, collections, analyses), what it does not have yet, and its timeline |
| `report_people` | person or group named in a report, with role |
| `analysis_disagreements` (view, SQLite only) | analyses that disagree fully or partly with another analysis |
| `citations` | one place a record mentions another record's ID (`from_id`, `field`, `to_id`, `to_type`): what supports X, what cites X |

`citations.via = 'member'` marks rows that only come from an event's, a collection's or a topic's member list.
Every record table has a `json` column with the full record from the repository. `xenograph.sqlite` holds the same tables
in one SQLite file. Example queries: [AGENTS.md §9](https://github.com/connorhub-labs/Xenograph/blob/main/AGENTS.md#9-querying).

## How to use it responsibly

- **Observation is separate from interpretation.** Reports describe; analyses interpret. Official findings (e.g. Project Blue Book's "Other (MARSH GAS)") are analyses authored by an organization, kept verbatim in `evaluation_as_written`.
- **Analyses are not ranked.** Opposing analyses have the same structure. `bearing` is relative to each analysis's own hypothesis.
- **Unknown, not stated and conflicting are different.** Conflicting values keep every candidate with its source and verification.
- **Verification** (`verified`, `verified_ocr`, `unverified`, `secondary_only`) comes from the cited documents' availability. Surface it.
- **Privacy.** Do not attempt to re-identify pseudonymous witnesses. One record involves a child witness; she has a pseudonymous ID only.
- **Cite** as `xenograph:<id>@<release>`.

See `AGENTS.md` (also `llms.txt`) for the full rules.

## Provenance and licensing

- Generated from the Xenograph GitHub repository by `build/build.py`; the repository is the source of truth.
- Our contributions: CC BY 4.0. Source documents keep their own licences (recorded per document). No scans, photographs or full texts are included; records point to holders by URL or identifier, with short quotations only.
- Satellite pass times are derived values; raw Space-Track element sets are not included (Space-Track terms).

## Limitations

- Phase 0 is one hand-encoded event; it is a worked example of the model, not a sample of UFO reports.
- Several values rest on press accounts whose specific article is not yet identified (`ref_status: not_identified`).
- Weather context comes from a single station 57-104 mi from the sites; satellite predictions use element sets about a month away from the dates.
