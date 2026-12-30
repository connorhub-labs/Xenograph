# How to add a collection

A **collection** is a body of records released or held together: a government file release (for example a release
published in several tranches), a program's case files such as Project Blue Book, a single published volume, an
agency's file on a subject. It gets its own page so people and agents can browse the release at a glance: its
releases, the events its files cover, the analyses and critiques written about it, and where sources disagree about it.

Events stay encounter-centred. A collection does not replace them: list the events its files cover in
`members.events`, and each of those event pages shows "In collections". A collection is also not a `source` datasheet
(`data/sources/`, which says how reports were ingested); if its reports came in through one, point at it with `source`.

Read [AGENTS.md](../AGENTS.md) and [HOWTO_add_event.md](HOWTO_add_event.md) first: documents, people and analyses are
written exactly as for an event.

**The first rule: the archive has no views of its own.** It compiles what other people reported and concluded, and never
argues, explains, weighs or doubts in its own name. No analysis record without an outside author, no "Lean" on a
conflict, and no explanations, arithmetic objections or doubts of our own about a release or its counts. If no published
assessment of the release exists, say that in one sentence and stop. Where two counts differ, give both and their
sources.

## 1. Records

| Record | Folder | ID pattern |
|---|---|---|
| documents (each file, read or not) | `data/documents/<yyyy>/` | `doc-<publisher>-<yyyy>-<mm>-<dd>-<slug>` |
| analyses about the collection (outside authors' reviews and critiques, official statements about the release) | `data/analyses/<yyyy>/` | `ana-<author>-<yyyy>-<slug>` |
| the collection itself | `data/collections/<slug>.yaml` | `col-<slug>` (the file name is the id without `col-`) |

**Start from the template** [docs/templates/collections/example-release.yaml](templates/collections/example-release.yaml)
and the analysis next to it ([ana-example-2026-release-review.yaml](templates/analyses/2026/ana-example-2026-release-review.yaml)).
Required: `id`, `record_type: collection`, `title` (the publisher's own name, as written), `kind`
(`government_release`, `archive`, `database`, `compilation`, `other`), `publisher` (same shape as a document's author)
and `record_meta`.

The rest is optional and fills in as the work goes:

- `period` (when it was released or held, not when the incidents happened), `url`, `summary`, `write_up`.
- `releases`: one entry per batch, tranche or accession: `id` (the publisher's label, e.g. `R07`; unique),
  `date`, `count` (files, as the publisher gives it), `url`, `note`, and `refs` (the document IDs in that release;
  the website groups the documents by release from these). Each release can also carry `highlights` (`text` + `refs`:
  what the files hold, with no opinion), `coverage` (articles and statements about that release) and `conflicts` (the
  collection's `cf-` IDs that concern it). Every release gets its own section in the write-up and on the site.
- `release_status`, for a publisher that keeps releasing (PURSUE, annual reports): `state` (`ongoing` | `ended` |
  `unknown`), `as_of` (when the publisher was last checked), `basis` (why more are expected, attributed), `refs`,
  `cadence`, `next_expected` (an announced date, or `status: not_stated` with a note) and `watch` (how a new release
  is noticed). An ongoing collection expects more: tidy writes a "Next release" section, and validate warns when
  `as_of` is more than 31 days old. When a new release appears: add its entry (id, date, count, refs, highlights,
  coverage), record its files as documents, stub its dated incidents, move `period.end`, set `as_of`, run tidy.
- `members`: `documents`, `events`, `analyses`, `people`, `reports`.
- `coverage` (`incidents_from`, `incidents_to`, `places`, `agencies`) and `stats` (free-form counts; say where each
  comes from in a `note`).
- `timeline`, `conflicts` (`cf-` IDs), `open_questions` (`oq-` IDs), `claims_ledger`, `narrative_drift`: the same
  shapes as in an event.

An analysis about the collection uses `about: [col-<slug>]` (or `scope: {collection: col-<slug>}` for a review of
the whole program); an outside author's published answer to it is a separate analysis with
`responds_to` / `response_stance`. Never change what an author's analysis says.

## 2. Write-ups

- `docs/collections/<slug>.md`: the readable companion. Put the counts markers where the summary table goes:
  ```
  <!-- xenograph:counts col-<slug> -->
  <!-- /xenograph:counts -->
  ```
  and, for a collection with releases, the per-release sections (tidy writes one section per release plus the
  "Next release" section from `release_status`):
  ```
  <!-- xenograph:releases col-<slug> -->
  <!-- /xenograph:releases -->
  ```
- `docs/collections/<slug>-narrative.md`: the story of the release as the sources tell it (who released what, when,
  how it was received), a `## Summary` section at the top (the website shows it on the collection page), every
  statement attributed to a record ID in backticks.

## 3. Check

```
python build/tidy.py          # sorts the timeline, fills missing timeline starts, writes the counts table
python validate/validate.py   # must end "0 errors"
python site/check_site.py --changed-since origin/main   # seconds: one-page checks on the pages you changed
python site/check_site.py     # the collection page, its JSON and the links to and from its events
```

Validation warns (it does not fail) when a member document is not in the members of any event the collection lists:
that is normal for files no event covers yet. Records that belong to a collection but to no event do not get the
"not a member of any event" warning.
