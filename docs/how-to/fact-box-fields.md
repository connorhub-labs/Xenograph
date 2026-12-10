# How to fill the event fact-box fields

Five optional fields on an event give readers a quick summary (the website's fact box) and let them browse by
kind of case: `case_types`, `duration`, `witnesses_summary`, `objects_summary` and `explanation_families`, with a
`family` on each analysis that falls into one of the event's explanation families. Schema:
[schema/event.schema.json](../../schema/event.schema.json) and
[schema/analysis.schema.json](../../schema/analysis.schema.json); vocabularies:
[schema/vocab/case_type.yaml](../../schema/vocab/case_type.yaml) and
[schema/vocab/witness_role.yaml](../../schema/vocab/witness_role.yaml).

They summarise what the event's own records already say. They are not a new source, not a finding and not a
ranking. Every field is optional: leave a field out rather than guess.

## Rules

1. **Only from the event's own records.** Every value comes from a report, document or analysis listed in the
   event's `members`, and the `source` you give must be one of them (the validator checks this). Do not add facts
   from memory, from other events or from the web.
2. **No inference beyond the records.** If no record gives a duration, leave `duration` out. Give a `count` only
   when a record gives a number (adding up the counts of several reports is fine; estimating is not).
3. **Where records disagree, use the earliest primary source** (an official file, a signed statement or a
   contemporary interview before a later retelling) and say in `note` what the others say. If the event already has
   a conflict (`cf-...`) for that value, name it.
4. **No private names.** Witnesses appear by role only (`police`, `pilot` ...), never by name, even when the
   person is public. Never name or describe a minor in a way that identifies them ("a boy, 12" is the most).
5. **Neutral wording.** `objects_summary` and witness notes get the same lint as report summaries: describe
   appearance and reported behaviour ("a white oblong object low over the water"), never what it "was" (no
   ship, vehicle, alien, explained ...). Family labels are short and neutral; never "hoax", "debunked", "genuine".
6. **Families group, they do not rank.** List the families in any order; do not mark one as the answer. A family
   says which camp an analysis is in, not whether the camp is right.

## The fields

### `case_types`

A list of terms from [case_type.yaml](../../schema/vocab/case_type.yaml), as many as apply:

| Term | Use when the records hold |
|---|---|
| `landing_trace` | an object reported on or near the ground, or marks, burns, depressions, debris or filaments tied to it |
| `close_encounter` | an object or figures reported at close range (within a few hundred metres), including occupants |
| `abduction_account` | a witness's account of being taken, examined or held by beings, at the time or later |
| `radar_visual` | radar returns reported at the time, alone or matched with a visual observation |
| `aircrew` | an observation by pilots or crew in the air |
| `photo_film` | photographs, film, video or sensor imagery said to show the phenomenon |
| `lights` | mainly lights, with no clear shape described |
| `multiple_witness_wave` | many independent witnesses, or a run of reports from several places over hours or days |
| `physiological_effects` | effects on witnesses' bodies (burns, sickness, paralysis, lost time) or on engines, lights, radios and instruments |
| `government_release` | official files, statements or reports about the event among its records (a Blue Book case file, FBI file, government report, official press statement) |
| `other` | none of these fits; say what in the description |

```yaml
case_types: [landing_trace, close_encounter, government_release]
```

### `duration`

How long the main observation lasted.

```yaml
duration:
  as_written: did not exceed 10 minutes        # the source's wording, short
  approx_minutes: 10                           # optional: only when the source gives a length (leave out for "a few seconds")
  source: doc-moody-1964-04-26-socorro-information   # a member report, document or analysis
  note: ...                                    # what other sources say, and which part of the event this covers
```

Look first at the reports' `observed.duration` value objects (with their candidates and refs); cite the document
that gives the value you use, or the report when the duration comes from its summary. Say in `note` what the
duration covers when the event has several parts (the first night, the radar tracks, one witness).

### `witnesses_summary`

One entry per role from [witness_role.yaml](../../schema/vocab/witness_role.yaml): `police`, `military` (on the
ground), `pilot` (the pilot in command), `aircrew` (other crew in the air), `civilian`, `scientist` (scientists
who were themselves witnesses), `official` (controllers, weather observers, civil officials in their role),
`unknown`. Each entry may have a `count` (only when the records give it), a short `note` and a `source`.

Report `witnesses.kind` maps over: `law_enforcement` to `police`, `astronomer` to `scientist`, the others by name.

```yaml
witnesses_summary:
  - {role: police, count: 1, note: The Socorro police officer who saw the object and figures., source: bluebook-1964-04-24-socorro}
```

### `objects_summary`

One short line (at most 240 characters) in our own words: shape, colour, behaviour, as the main report describes
it, with that report as `source`. A `note` can point to a second part of the event or to how later accounts
differ.

### `explanation_families` and `family`

List the camps the event's analyses fall into, each with an `id` (lower case, digits, `_`) and a short neutral
`label`; then put `family: <id>` on each analysis of the event that argues for one of them (or against all the
others, in the case of "not identified"). The validator refuses a `family` that no event listing the analysis
defines.

- Make a family for each identification that at least one analysis proposes, plus one for "not identified" when
  analyses argue that nothing proposed fits. A camp with one analysis is fine.
- An analysis that proposes nothing and argues against no camp (a records search, a legibility note, a polygraph
  report, a study of one photograph's provenance, a court order) gets no family. That is normal: on a typical event
  a third or more of the analyses have none.
- An analysis that names two possibilities goes with the one it puts first.
- An analysis about part of an event (one photograph, the radar returns, the body accounts) can have its own family
  when the camps differ for that part; say which part in the label ("Flares (the 22:00 lights)").
- If an analysis is a member of several events, its `family` must be defined on at least one of them; use the same
  id on each.

## Worked example: Socorro, 24 April 1964

From `evt-socorro-new-mexico-1964-04-24` and its members:

```yaml
case_types: [landing_trace, close_encounter, government_release]
duration:
  as_written: did not exceed 10 minutes
  source: doc-moody-1964-04-26-socorro-information
  note: From the Air Force officers' re-enactment at the site on 26 April 1964, the earliest dated primary source for
    the whole sequence. The Blue Book record card says less than 10 minutes; Zamora's own statement, in the FBI
    memorandum of 8 May, guesses possibly twenty seconds. The start time also differs between sources: about 5:45 p.m.
    in Zamora's signed statement and on the record card (the earliest), others from shortly after 5 p.m. to 6:50 p.m.
    (conflict cf-soc64-start-time).
witnesses_summary:
- role: police
  count: 1
  note: The Socorro police officer who saw the object and figures; no other witness to the object was located by Blue Book.
  source: bluebook-1964-04-24-socorro
- role: civilian
  count: 3
  note: A northbound motorist (told to a service-station manager) and two travellers from Dubuque named in their home
    paper; second-hand accounts.
  source: rpt-1964-04-24-socorro-us85-tourist
objects_summary:
  text: A whitish oval object on the ground with two small figures in white beside it; it rose with a roar on a blue
    and orange flame and left low and fast to the south-west.
  source: bluebook-1964-04-24-socorro
explanation_families:
- {id: not_identified, label: Object not identified}
- {id: visitors, label: Landing by beings from elsewhere}
- {id: prank, label: Prank by students or others}
- {id: tourism, label: Staged to draw tourists}
- {id: test_device, label: Test device or balloon}
```

and on the analyses, for example `family: prank` on `ana-colgate-1968-student-prank`, `family: test_device` on
`ana-thomas-2001-surveyor-helicopter`, `family: not_identified` on `ana-bluebook-final-socorro`. The records
disagree on the duration (and the start time), so the earliest primary source is used and the others are named in
the note.

## Events filled so far, and the batch rule for the rest

These 23 events have the fields: `evt-arnold-mount-rainier-1947-06`, `evt-cash-landrum-texas-1980-12-29`,
`evt-dexter-hillsdale-1966`, `evt-exeter-new-hampshire-1965-09-03`, `evt-florence-1954`,
`evt-hill-new-hampshire-1961-09-19`, `evt-kaikoura-new-zealand-1978-12`, `evt-kecksburg-pennsylvania-1965-12-09`,
`evt-levelland-texas-1957-11-02`, `evt-lubbock-lights-1951`, `evt-mansfield-ohio-helicopter-1973-10-18`,
`evt-mantell-kentucky-1948-01-07`, `evt-nimitz-tic-tac-2004-11-14`, `evt-pascagoula-mississippi-1973-10-11`,
`evt-phoenix-lights-1997`, `evt-rendlesham-forest-1980-12`, `evt-roswell-1947`,
`evt-shag-harbour-nova-scotia-1967-10-04`, `evt-socorro-new-mexico-1964-04-24`, `evt-tehran-iran-1976-09`,
`evt-valentich-bass-strait-1978-10-21`, `evt-walton-arizona-1975-11-05`, `evt-washington-dc-1952-07`.

The rest are filled in three batches:

1. List every compiled encounter event in `data/events/`: leave out `record_status: stub` and
   `event_kind: proceeding` (an event without `event_kind` is an encounter; `in_progress` events count).
2. Sort by `id`.
3. Drop the 23 events above.
4. Number the rest from 0. **Batch 1** takes the events where n % 3 == 0, **batch 2** n % 3 == 1, **batch 3**
   n % 3 == 2.

On the data at the time of writing that is 200 compiled encounters, 177 after the 23 are dropped, and 59 per batch
(the first three are `evt-admiralty-bay-antarctica-1961-03-16` in batch 1, `evt-afghanistan-airborne-triangle-2002`
in batch 2 and `evt-airship-wave-1896-1897` in batch 3). Compute the list on the same commit so the batches do not
overlap; events added later are filled when they are compiled.

```python
import glob, yaml
done = {...}   # the 23 ids above
evs = sorted(d["id"] for d in (yaml.safe_load(open(p, encoding="utf-8"))
                               for p in glob.glob("data/events/**/*.yaml", recursive=True))
             if d.get("record_status") != "stub" and d.get("event_kind", "encounter") == "encounter")
rest = [e for e in evs if e not in done]
mine = [e for n, e in enumerate(rest) if n % 3 == BATCH - 1]   # BATCH = 1, 2 or 3
```

Then run `python build/tidy.py` and `python validate/validate.py` (0 errors) as for any change.
