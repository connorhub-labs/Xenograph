# How to add an event (and release it)

An **event** is a snapshot of one occurrence or wave, built from as many primary and secondary sources as can be found.
The worked example to copy is Dexter-Hillsdale 1966: [event record](../data/events/1966/dexter-hillsdale.yaml),
[write-up](events/dexter-hillsdale-1966.md), [narrative](events/dexter-hillsdale-1966-narrative.md).
Read [AGENTS.md](../AGENTS.md) (rules and glossary) and [SOURCING.md](../SOURCING.md) (how to hunt and grade sources) first.

**The first rule: the archive has no views of its own.** It compiles what other people reported and concluded, and never
argues, explains, weighs or doubts in its own name. No analysis record without an outside author (a witness,
investigator, writer, agency or critic). No "Lean" on a conflict. No explanations, arithmetic objections or doubts of our
own in write-ups. If no published assessment exists, say that in one sentence and stop. Plain record keeping stays: what
each source says and where, that sources differ, what was looked for and not found, and measured or computed background
given as data.

## 1. Records

Write one YAML file per record. Schemas are in `schema/`, controlled terms in `schema/vocab/`.

| Order | Record | Folder | ID pattern |
|---|---|---|---|
| 1 | documents (every source, read or not) | `data/documents/<yyyy>/` | `doc-<publisher>-<yyyy>-<mm>-<dd>-<slug>` |
| 2 | people (officials and publicly tied people by name; everyone else pseudonymous) | `data/people/` | `person:<slug>`, `witness:<slug>`, `group:<slug>`, `anon:<slug>` |
| 3 | reports (what was reported, no verdicts) | `data/reports/<source>/<yyyy>/` | `bluebook-<date>-<place>` or `rpt-<date>-<place>` |
| 4 | analyses (one outside author's interpretation each; none if nobody has published one) | `data/analyses/<yyyy>/` | `ana-<author>-<yyyy>-<slug>` |
| 5 | context facts (computed sky, weather, distances...) | `data/context/<layer>/` | `ctx-<layer>-<slug>` |
| 6 | links (judged connections) | `data/links/<yyyy>/` | `lnk-<slug>` |
| 7 | the event itself | `data/events/<yyyy>/` | `evt-<slug>-<yyyy>` |

**Start from the templates** in [docs/templates/](templates/): a minimal document, official, private-witness group,
report and event that pass validation together (CI checks they still do). Copy each into the matching `data/` folder and
replace every value. Required fields per record (from `schema/`):

| Record | Required |
|---|---|
| document | `id`, `record_type`, `title`, `kind`, `availability` (with `status`), `record_meta` |
| person | `id`, `record_type`, `public`, `basis`, `record_meta`; public people need `display`, private ones a `label` and no name; groups need `count` |
| report | `id`, `record_type`, `source`, `category`, `observed.start`, `location`, `witnesses`, `summary`, `privacy` (`names_removed`), `record_meta` |
| analysis | `id`, `record_type`, `kind`, `title`, `author`, `method`, `points`, `record_meta` |
| context | `id`, `record_type`, `layer`, `about`, `fact`, `method`, `inputs`, `generated_by`, `record_meta` |
| event | `id`, `record_type`, `title`, `period`, `members`, `timeline`, `conflicts`, `open_questions`, `record_meta` |

Every record must be listed in an event's `members` (validation warns about orphans).

IDs are descriptive slugs and never change once pushed. `<source>` for reports is a datasheet in `data/sources/`
(`bluebook` = Project Blue Book case records, `document` = a report taken from one other document).

The event file lists every record in `members`, and holds `timeline` (each entry with `when`, a sortable `start`,
`records` and `sources` with a `strength`), `conflicts` (`cf-` IDs), `open_questions` (`oq-` IDs), `claims_ledger`
and `narrative_drift`. Give it a `category` from `schema/vocab/category.yaml` (`uap`, `apparitions`, `cryptids`,
`other`) so the website files it. When sources disagree on a report's value, make that value `status: conflicting` with
`candidates`, and add a `cf-` conflict to the event. Its `next_step` says only where to look next, never which version is
likelier. People acting in an official role get an `agency`.
Once the records are in, fill the fact-box fields (`case_types`, `duration`, `witnesses_summary`, `objects_summary`,
`explanation_families`, and `family` on the analyses) from them, as in
[how-to/fact-box-fields.md](how-to/fact-box-fields.md).

## 2. Write-ups

- `docs/events/<event>.md`: the readable companion. Put the counts markers where the summary table goes:
  ```
  <!-- xenograph:counts evt-<slug>-<yyyy> -->
  <!-- /xenograph:counts -->
  ```
- `docs/events/<event>-narrative.md`: the chronology as reported, one-paragraph summary at the top, every statement
  attributed to a record ID in backticks, both versions where sources disagree.
- Both files give outside authors' assessments as theirs, by name, and add none. If no published assessment exists, one
  sentence says so and the section ends there.

## 3. Check

```
pip install -r validate/requirements.txt pyarrow
python build/tidy.py          # sorts timelines, fills missing timeline starts, writes the counts tables
python validate/validate.py   # must end "0 errors"; treat warnings (e.g. likely duplicate documents) as to-dos
python build/build.py         # optional: query your work in build/xenograph.sqlite (AGENTS.md section 9)
```

No `sqlite3` command needed: `python -c "import sqlite3; c = sqlite3.connect('build/xenograph.sqlite'); print(c.execute('select id, summary from reports').fetchall())"`.

Validation also fails on dead record IDs in docs (write retired IDs struck through, ~~`old-id`~~) and on
write-up counts or timelines that tidy would change.

It fails too on private details in records and public text: the people or machines behind the project, local paths,
words about how the work was organised, email addresses and phone numbers ([AGENTS.md](../AGENTS.md) section 4b). Put
working notes in the record's `internal_notes` (not exported, but still public in the repository). Check the guard
itself with `python validate/test_privacy.py`.

## 4. Publish and release

- Maintainers draft in a private staging repo; everyone else opens a pull request here. Either way, nothing reaches `main` unreviewed.
- Every push runs `validate.yml`. A scheduled publishing task checks `main` every 15 minutes and, when
  validation passes, uploads the Parquet tables, `xenograph.sqlite` and the dataset card to Hugging Face
  (`xenograph-org/xenograph`). It is not a GitHub workflow.
- To release: put the next version in `VERSION` (one minor version per new event: v0.2.0, v0.3.0...) and describe it in
  `RELEASE_NOTES.md`. On push, `release.yml` validates and creates the git tag and GitHub release. Records are cited as
  `xenograph:<id>@<version>`.
- Add the event to the README's list of worked events (stubs are not listed there).
- The website regenerates from the records: nothing to edit by hand. `python site/build_site.py` builds it
  (its event page, narrative page, record pages, `llms.txt` and sitemap entries appear automatically) and
  `python site/check_site.py` must pass.
- Before every commit run `python site/check_site.py --changed-since origin/main` (0 problems). It renders only the
  pages of the records you added or changed (the event page and its narrative, the record pages) and runs the
  one-page site checks on them in seconds: banned words outside quotes, titles, headings, JSON-LD, links to record
  pages and anchors, private people's labels. The release runs it on each branch before anything else and sets a
  failing branch aside with the line.

## 5. Stubs

When a proceeding, collection or document mentions an event that has no record yet, add a **stub** so the mention
links somewhere, and fill it out later. Start from [docs/templates/events/1967/example-stub.yaml](templates/events/1967/example-stub.yaml).

A stub needs only:

| Field | Notes |
|---|---|
| `id`, `record_type: event`, `title` | as for any event |
| `event_kind` | `encounter` or `proceeding` |
| `record_status: stub` | |
| `category` | encounters only |
| `period.start` | a date at whatever precision is known, or a value object (`{status: not_stated}` is allowed); `end` is optional |
| `description` | one paragraph: what the referencing record says, and that nothing else has been checked |
| `referenced_by` | the record IDs that mention it (required unless the stub already has members) |

`members` may be empty; `timeline`, `conflicts`, `open_questions` and a write-up are not needed, and tidy skips counts
blocks for stubs. The website lists stubs with a "Stub" badge and gives each a short placeholder page listing what
references it.

**To promote a stub**, compile it like any event (sections 1-4): add `members`, `timeline`, `conflicts` and
`open_questions`, give `period` an exact `start` and an `end`, then set `record_status: in_progress` while work
continues, or drop it (absent means complete). Keep the id and `referenced_by`. Validation then applies the full event
rules.
