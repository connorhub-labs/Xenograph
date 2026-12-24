# How to add a proceeding (a hearing, briefing or press conference)

A **proceeding** is an event of a second kind: an official or public occasion where UAP claims are presented or
answered, such as a congressional hearing, a closed briefing, a press conference, an official briefing or an agency
releasing a report with a statement. Encounter events stay about what was reported; a proceeding records **who took
part, what each speaker said, and which events they cited**. Statements are attributed to their speakers. They are not
findings about the events they mention.

It is an ordinary event record (`data/events/<yyyy>/<slug>.yaml`, id `evt-<slug>`) with `event_kind: proceeding`, so
everything in [HOWTO_add_event.md](HOWTO_add_event.md) applies: documents first, people, then the event, then tidy and
validate. The website lists proceedings under **Hearings & briefings** (`/proceedings/`), not on the category pages.

## 1. Records

| Record | Notes |
|---|---|
| documents | the transcript, the video (a `film` or `web_page` document: a pointer, never the file), prepared statements, press coverage |
| people | every participant: officials and publicly tied people by name with an `agency`; anyone else pseudonymous |
| the proceeding | `event_kind: proceeding` and a `proceeding` block (below) |
| stubs | one per cited event that has no record yet (section 3) |

Start from [docs/templates/events/2026/example-hearing.yaml](templates/events/2026/example-hearing.yaml) and the
transcript document next to it ([doc-example-2026-04-02-hearing-transcript.yaml](templates/documents/2026/doc-example-2026-04-02-hearing-transcript.yaml)).

The `proceeding` block:

- `type`: a term from [schema/vocab/proceeding_type.yaml](../schema/vocab/proceeding_type.yaml)
  (`congressional_hearing`, `closed_briefing`, `press_conference`, `official_briefing`, `report_release`,
  `court_proceeding`, `public_meeting`, `parliamentary_debate`, `other`).
- `body` (the organisation that held it, as the sources name it), `venue`, `date`, `duration`,
  `format` (`in_person`, `broadcast`, `written`, `mixed`).
- `participants`: `{ref: <person id>, role: witness|member|chair|spokesperson|panelist|questioner|other, affiliation}`.
- `transcript`, `video`: document IDs.
- `statements`: `{by: <person id>, summary, ref: <doc id>, pages}`. `summary` is our wording, descriptive only;
  put exact words in `as_written` (short).
- `topics_cited`: `{event: <evt id>}` or `{text: ...}`, with `by` and `ref`/`pages` where known.

Also give the event `related_events` (the encounter events it discusses). Every event in `related_events` or
`topics_cited` shows "Discussed in" with a link back to the proceeding.

Interpretations of what was said (a fact-check of a witness's claim, an agency's response to the hearing) are
analyses about the proceeding, answered with `responds_to`, as everywhere else. A proceeding that belongs to a
collection (a press conference announcing a release) goes in that collection's `members.events`.

## 2. Write-ups

As for any event: `docs/events/<slug>.md` with a counts block (`<!-- xenograph:counts evt-<slug> -->`; for
proceedings it also counts participants, statements and topics cited) and, if wanted, `<slug>-narrative.md`.

## 3. Cited events without a record

Add a stub for each (see [HOWTO_add_event.md section 5](HOWTO_add_event.md#5-stubs)): `record_status: stub`,
`referenced_by: [evt-<this proceeding>]`, title, period, category and a one-paragraph description.

## 4. Check

```
python build/tidy.py
python validate/validate.py   # checks the proceeding type, participant / statement / topic IDs, stubs
python site/check_site.py --changed-since origin/main   # seconds: one-page checks on the pages you changed
python site/check_site.py     # the proceeding page, and the "Discussed in" link on every event it cites
```
