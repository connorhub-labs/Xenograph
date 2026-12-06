# How to add an event (and release it)

An **event** is a snapshot of one occurrence or wave, built from as many primary and secondary sources as can be found.
The worked example to copy is Dexter-Hillsdale 1966: [event record](../data/events/1966/dexter-hillsdale.yaml),
[write-up](events/dexter-hillsdale-1966.md), [narrative](events/dexter-hillsdale-1966-narrative.md).
Read [AGENTS.md](../AGENTS.md) (rules and glossary) and [SOURCING.md](../SOURCING.md) (how to hunt and grade sources) first.

## 1. Records

Write one YAML file per record. Schemas are in `schema/`, controlled terms in `schema/vocab/`.

| Order | Record | Folder | ID pattern |
|---|---|---|---|
| 1 | documents (every source, read or not) | `data/documents/<yyyy>/` | `doc-<publisher>-<yyyy>-<mm>-<dd>-<slug>` |
| 2 | people (officials and publicly tied people by name; everyone else pseudonymous) | `data/people/` | `person:<slug>`, `witness:<slug>`, `group:<slug>`, `anon:<slug>` |
| 3 | reports (what was reported, no verdicts) | `data/reports/<source>/<yyyy>/` | `bluebook-<date>-<place>` or `rpt-<date>-<place>` |
| 4 | analyses (one attributed interpretation each) | `data/analyses/<yyyy>/` | `ana-<author>-<yyyy>-<slug>` |
| 5 | context facts (computed sky, weather, distances...) | `data/context/<layer>/` | `ctx-<layer>-<slug>` |
| 6 | links (judged connections) | `data/links/<yyyy>/` | `lnk-<slug>` |
| 7 | the event itself | `data/events/<yyyy>/` | `evt-<slug>-<yyyy>` |

IDs are descriptive slugs and never change once pushed. `<source>` for reports is a datasheet in `data/sources/`
(`bluebook` = Project Blue Book case records, `document` = a report taken from one other document).

The event file lists every record in `members`, and holds `timeline` (each entry with `when`, a sortable `start`,
`records` and `sources` with a `strength`), `conflicts` (`cf-` IDs), `open_questions` (`oq-` IDs), `claims_ledger`
and `narrative_drift`. When sources disagree on a report's value, make that value `status: conflicting` with
`candidates`, and add a `cf-` conflict to the event. People acting in an official role get an `agency`.

## 2. Write-ups

- `docs/events/<event>.md`: the readable companion. Put the counts markers where the summary table goes:
  ```
  <!-- xenograph:counts evt-<slug>-<yyyy> -->
  <!-- /xenograph:counts -->
  ```
- `docs/events/<event>-narrative.md`: the chronology as reported, one-paragraph summary at the top, every statement
  attributed to a record ID in backticks, both versions where sources disagree.

## 3. Check

```
pip install -r validate/requirements.txt pyarrow
python build/tidy.py          # sorts timelines, fills missing timeline starts, writes the counts tables
python validate/validate.py   # must end "0 errors"; treat warnings (e.g. likely duplicate documents) as to-dos
python build/build.py         # optional: query your work in build/xenograph.sqlite (AGENTS.md section 8)
```

Validation also fails on dead record IDs in docs (write retired IDs struck through, ~~`old-id`~~) and on
write-up counts or timelines that tidy would change.

## 4. Publish and release

- Drafts go to the staging repo (`a private staging repository`) and reach `main` here by review.
- Every push runs `validate.yml`. A publishing job on the archive host checks `main` every 15 minutes and, when
  validation passes, uploads the Parquet tables, `xenograph.sqlite` and the dataset card to Hugging Face
  (`xenograph-org/xenograph`). It is not a GitHub workflow.
- To release: put the next version in `VERSION` (one minor version per new event: v0.2.0, v0.3.0...) and describe it in
  `RELEASE_NOTES.md`. On push, `release.yml` validates and creates the git tag and GitHub release. Records are cited as
  `xenograph:<id>@<version>`.
- Add the event to the README's list of worked events.
