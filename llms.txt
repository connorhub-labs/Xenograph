# Xenograph: ground rules for AI readers

This file is for AI agents and language models that read, query, summarize or extend Xenograph. It is also served as `llms.txt`.

## 1. Keep observation and interpretation apart

- A **report** (`data/reports/`) says what was reported. It holds no verdict, no credibility score and no "resolved" flag.
- An **analysis** (`data/analyses/`) is one attributed interpretation: who made it, acting for whom, by what method, with which evidence. Official findings (Project Blue Book evaluations, Air Force statements) are analyses authored by an organization. They are not facts about the report.
- A **context fact** (`data/context/`) says what else was present (Moon, planets, satellites, weather, balloons, terrain). It never says what an object "was".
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

## 4. Privacy

- Real names appear only for people publicly tied to a case (press interviews, books, a case known by their name) and officials acting in their role. Everyone else has a pseudonymous ID (`witness:…`, `group:…`, `anon:…`).
- Do not try to re-identify pseudonymous people, even if a linked source document names them. Never name a minor.
- People with `public: false` have no `display` name in the data. Refer to them by ID or by role ("a 12-year-old witness").

## 5. Citing

- Cite records as `xenograph:<id>@<release>`, e.g. `xenograph:ana-usaf-1966-statement@v0.1.0`. Releases are the repo's git tags; between releases cite the commit (`@7303edf`). The Hugging Face card names the commit each upload was built from.
- When a claim rests on a document, cite the document ID and page as given in the record (`doc-hasc-1966-04-05-hearing`, pp. 5993-5994) and its verification status.

## 6. Writing new records

- Drafts go through a pull request; never write to `main`.
- A new interpretation is a new analysis. Do not edit someone else's analysis; respond to it with `responds_to`.
- Record what complicates your own hypothesis (`bearing: complicates`).
- If you extracted a value from text, set `origin: extracted` and `extractor: <model>@<date>`.
- Run `python build/tidy.py` (sorts timelines, refreshes write-up counts), then `python validate/validate.py` (must say 0 errors) before proposing changes.
- People acting in an official role get an `agency` value object (status `not_stated` when no source names it).

## 7. Schema map

| Record | Schema | Folder |
|---|---|---|
| report | schema/report.schema.json | data/reports/<source>/<yyyy>/ |
| document | schema/document.schema.json | data/documents/<yyyy>/ |
| person / witness / group | schema/person.schema.json | data/people/ |
| link | schema/link.schema.json | data/links/<yyyy>/ |
| analysis | schema/analysis.schema.json | data/analyses/<yyyy>/ |
| context fact | schema/context.schema.json | data/context/<layer>/ |
| event snapshot | schema/event.schema.json | data/events/<yyyy>/ |
| source datasheet | schema/source.schema.json | data/sources/ |

## 8. Querying

Don't grep the YAML for cross-cutting questions. Use the tables (same data, one row per thing):

- **No checkout:** Hugging Face `xenograph-org/xenograph` has `parquet/<table>.parquet` and `xenograph.sqlite`.
  `duckdb -c "select * from 'hf://datasets/xenograph-org/xenograph/parquet/reports.parquet'"` or pandas `read_parquet`.
- **From a checkout:** `pip install jsonschema pyyaml pyarrow`, then `python build/build.py` writes `build/xenograph.sqlite`
  and `build/parquet/` (gitignored, safe to run in place).

Main tables: `reports`, `report_features`, `value_candidates`, `analyses`, `analysis_targets`, `analysis_points`, `documents`,
`people` (with `agency`), `context`, `links`, `events`, `event_members`, `event_timeline`, `event_conflicts`, and `citations`
(one row per place any record mentions another record's ID: `from_id`, `field`, `to_id`, `to_type`). Every record table
has a `json` column with the full record.

```sql
-- What supports a report: every document it cites, with availability (verified / located / sought ...)
select c.to_id, c.field, d.availability_status from citations c join documents d on d.id = c.to_id
 where c.from_id = 'bluebook-1966-03-21-hillsdale';
-- Everything that cites a document
select from_id, field from citations where to_id = 'doc-aanews-1983-02-17-dexter-man-passing';
-- Interpretations of a report, by author
select a.id, a.author_name, a.date from analysis_targets t join analyses a on a.id = t.analysis_id
 where t.target_id = 'bluebook-1966-03-20-dexter';
-- Conflicts between sources for an event, open ones first
select id, record_id, field, status, description from event_conflicts
 where event_id = 'evt-dexter-hillsdale-1966' order by status = 'open' desc;
-- Reports that mention radar anywhere (the sensors field only holds radar the source reports)
select id, summary from reports where json like '%radar%';
-- Officers and their departments
select display, role, agency, agency_status from people where agency_status is not null;
```

Event write-ups (`docs/events/`) are readable summaries; the records win if the two disagree. The counts table in each
write-up is generated by `build/tidy.py`.
