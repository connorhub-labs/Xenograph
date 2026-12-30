# How to add a claim or a topic

Readers often arrive through the big subjects (Area 51, Roswell, alien technology, ancient aliens, abductions,
MJ-12) rather than through a single sighting. Two record types serve them:

- A **claim** (`data/claims/<slug>.yaml`, id `clm-<slug>`) records a theory, allegation, testimony claim, legend or
  identification the way an event is recorded: every version, where it first appeared, who originated it, who
  argues for it and who against it, what it relies on and what officials or researchers have answered. No verdict.
- A **topic** (`data/topics/<slug>.yaml`, id `top-<slug>`) is a hub: a neutral summary, a scope note, the records
  that belong to the subject and the gaps the archive has not filled yet.

Read [AGENTS.md](../AGENTS.md) first, especially section 4a (living people, answers beside the claim, hate
material, books and TV, scope). Documents, people and analyses are written exactly as for an event
([HOWTO_add_event.md](HOWTO_add_event.md)).

**The first rule: the archive has no views of its own.** It compiles what other people reported and concluded, and never
argues, explains, weighs or doubts in its own name. Every argument for or against a claim comes from an outside author;
no analysis record without one. No "Lean" on a conflict, and no explanations, arithmetic objections or doubts of our own
in statements, summaries or write-ups. If no published assessment of a claim exists, say that in one sentence and stop;
a side nobody has argued stays empty.

## 1. A claim

Start from [docs/templates/claims/example-township-lights.yaml](templates/claims/example-township-lights.yaml) and
the two analyses next to it ([for](templates/analyses/2026/ana-example-2026-claim-case.yaml),
[against](templates/analyses/2026/ana-example-2026-claim-critique.yaml)). The file name is the id without `clm-`.

Required: `id`, `record_type: claim`, `title` (short, neutral, ours), `statement`, `kind`, `first_appeared`,
`record_meta`.

| Field | What goes in it |
|---|---|
| `statement` | One paragraph in our words: what is claimed and by whom, never whether it is so. Linted for verdict wording ("baseless", "proven", "fabricated", "myth", "false claim", "falsely claimed", "is false" ...; "a false alarm" passes) on top of the usual banned words. |
| `kind` | `theory` (an explanatory scheme), `allegation` (someone did or hid something), `testimony_claim` (a first-person account), `legend` (passed on, no fixed first-hand source), `identification` (reports were caused by something specific), `other`. |
| `first_appeared` | `date` (a plain date or a value object with its own `ref`), `ref` (the record), `pages`, `medium` (book, tv, press, court_record ...), `note`. It is the earliest appearance *found*: say so if earlier ones may exist. |
| `traces_to` | When every telling goes back to one book, TV episode, broadcast, interview, person or document, say which (`kind` + `ref`). `several_sources` or `unknown` otherwise. |
| `originators` | Person ids with the `refs` that show them putting the claim forward, and their `role`. |
| `versions` | One entry per telling that adds, drops or changes something, in date order: `date`, `summary`, `by`, `ref`, `pages`, `refs`, `verification`, `notes`. |
| `proponents` / `critics` / `other_analyses` | Analysis ids. Each analysis is a normal `ana-` record by an outside author, with `about: [clm-...]`; another author's published answer uses `responds_to` + `response_stance`. Both sides have the same structure and weight; the site labels each card with its side and lists them by date, never ranked. An analysis appears on one side only. |
| `relies_on` | Events, reports, documents, context facts or collections the claim draws on. Each of their pages shows "Claims citing this". |
| `related_claims` | `ref` + `relation` (`part_of`, `has_part`, `builds_on`, `built_on_by`, `variant_of`, `competes_with`, `related`). |
| `topics` | The topics it belongs to; each must also list the claim in `members.claims` (validation warns otherwise). |
| `status_notes` | What official bodies, courts, scientists or researchers have said: `who`, `person`, `date`, `summary`, `ref` (required), `pages`, `analysis`. An official answer is attributed like anything else. |
| `cautions` | `living_people`, `hate_material`, `legal`, `minors`, `medical`: a short handling note. For hate material: say the strand exists and cite scholarly sources on its history; never reproduce it. |
| `conflicts`, `open_questions` | Same shapes as in an event (`cf-` and `oq-` ids). |
| `narrative_drift` | How a detail changed between the earliest telling found and later ones (`topic`, `earliest`, `later`, `refs`, `note`), same shape as an event's; shown as "How the story changed in the telling" and in the `claim_drift` table. |

Every value object with `status: known` in a claim needs a `ref` (or `ref_status: not_identified`).

Living people: only what they said publicly and what was publicly reported, attributed. Court cases: public court
records and press only. Books, TV and YouTube: pointers (`document` records with `availability`) and short
own-words summaries.

## 2. A topic

Start from [docs/templates/topics/example-secret-tests.yaml](templates/topics/example-secret-tests.yaml). The file
name is the id without `top-`.

Required: `id`, `record_type: topic`, `title`, `summary`, `scope_note`, `members`, `record_meta`.

- `summary`: one or two neutral paragraphs (same lint as a claim statement).
- `scope_note`: what the topic covers (the subject as UFO literature uses it) and what it only points to.
- `sections`: short neutral sections for the hub page (`heading`, `text`, `refs`, at least one ref each).
- `background`: pointers to mainstream sources (`label` + `ref` or `url`, `note`): an agency history, a science
  explainer. Do not rewrite archaeology, astronomy or history.
- `members`: `events`, `claims`, `people`, `documents`, `collections`, `analyses`. Link existing records rather than
  duplicating them. Each member's page shows "In topics".
- `gaps`: what the topic touches that the archive does not have (`kind`: event, claim, document, person,
  collection, analysis, source_hunt, topic, other; `label` (unique), `note`, `refs`). These become queue items:
  `select * from topic_gaps`.
- `timeline` (same shape as an event's; tidy sorts it), `open_questions`, `related_topics`, `write_up`.

A topic write-up (`docs/topics/<slug>.md`) is optional; it takes a counts block like an event's:

```
<!-- xenograph:counts top-<slug> -->
<!-- /xenograph:counts -->
```

## 3. Check

```
python build/tidy.py          # sorts topic timelines, writes counts blocks
python validate/validate.py   # must end "0 errors"; read the claim/topic warnings
python site/check_site.py --changed-since origin/main   # seconds: one-page checks on the pages you changed
python site/check_site.py     # topic and claim pages, their JSON, links both ways with events
```

Validation checks ids and file names, that `proponents` / `critics` are analyses, `relies_on` points at events,
reports, documents, context facts or collections, `originators` are people, `members` have the right types, every
known value object has a ref, and the claim-wording lint. It warns when a claim is in no topic, or a claim and a
topic name each other only one way.
