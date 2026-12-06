# Xenograph — Design

An open archive of UFO/UAP records, with the links between them and analyses of them, built so that people and AI can search and analyze the record without conclusions built into the data.

Scope v1: UFO/UAP reports. Ghosts, cryptids and other categories come later on the same model.

---


> **Status (Dec 2026):** built: schema, vocab, validator (incl. neutrality, privacy and tidiness checks), `build/build.py`
> (SQLite + Parquet), `build/tidy.py`, publishing to Hugging Face, and one worked event. Not built yet: the Datasette
> instance, the MCP server (`mcp/`), the linker and the Zenodo snapshots. Sections below describe the full plan.

## 1. Principles

1. **Observation is separate from interpretation.** A report records what was reported. Anything that interprets it (identifications, scores, corroboration, data-quality notes) is a separate, attributed **Analysis**.
2. **Descriptive vocabulary only.** Fields describe appearance and reported behavior ("three lights, stationary, then rapid departure"). They never use inferred physics or intent ("anti-gravity", "craft", "evasive", "debunked", "explained").
3. **No verdicts in core records.** Reports have no credibility, strangeness or "resolved" fields. Any rating is an Analysis with an author, method and date.
4. **Everything has provenance.** Every value says where it came from and whether it is as-written, normalized or machine-extracted.
5. **Unknown is not the same as not stated.** Both are explicit and both differ from a real value.
6. **Pointers, not copies.** We store normalized facts, our own short summaries and links back to the source, not the source's full text or media, unless its license allows more.
7. **Witness privacy by default.** Witnesses get stable pseudonymous IDs. Names are kept only for people publicly tied to their case (press, books, testimony, a case known by their name) and officials acting in their role. The names stay in the linked source documents either way. See 4.9.
8. **The repo is the source of truth.** Every database, export, API and index is generated from it and can be rebuilt from scratch.
9. **Symmetry.** Analyses that point in opposite directions get the same structure and the same visibility. Nothing ranks them.

---

## 2. Architecture

```
            ┌─────────────────────────── GitHub repo (source of truth) ───────────────────────────┐
 sources →  │ ingest/ (scrapers + mappers) → data/ (records, links, analyses, context) ← PR review │
            │ schema/ (JSON Schema + vocabulary)  validate/ (CI)                                    │
            └──────────────────────────────────────────┬───────────────────────────────────────────┘
                                                       │ CI build on merge
                         ┌─────────────────────────────┼──────────────────────────────┐
                         ▼                             ▼                              ▼
              build/xenograph.sqlite         Parquet exports                 Zenodo snapshot
                         │                             │                       (tagged releases)
                         ▼                             ▼
          Datasette + MCP server on Pi      Hugging Face dataset
          (query UI, AI tools)              (bulk / ML access)
```

- **GitHub** holds the schema, code and all reviewed data. Pull requests are the review trail.
- **CI** validates every PR against the schema and the neutrality lint (section 10), then builds the outputs on merge.
- **Hugging Face** hosts the Parquet exports and the dataset card.
- **The archive copy** serves Datasette for interactive queries and, later, the MCP server.
- **Zenodo** stores citable, DOI-stamped snapshots of tagged releases (optional).

---

## 3. Repo layout

```
xenograph/
├── README.md
├── DESIGN.md                ← this file
├── AGENTS.md                ← ground rules + schema guide for AI agents (also served as llms.txt)
├── CONTRIBUTING.md          ← how to add records, links, analyses; neutrality checklist
├── LICENSE                  ← code: Apache-2.0
├── DATA_LICENSE             ← our own data contributions: CC BY 4.0 (source licenses retained per record)
├── schema/
│   ├── report.schema.json
│   ├── source.schema.json
│   ├── link.schema.json
│   ├── analysis.schema.json
│   ├── context.schema.json
│   ├── collection.schema.json
│   └── vocab/
│       ├── shape.yaml
│       ├── light.yaml
│       ├── motion.yaml
│       ├── sound.yaml
│       ├── link_types.yaml
│       └── mappings/        ← source term → vocab term (e.g. nuforc_shape.yaml)   (planned, not built)
├── data/
│   ├── sources/             ← one file per source, including its datasheet
│   ├── reports/<source>/<yyyy>/<id>.yaml
│   ├── links/<yyyy>/<id>.yaml
│   ├── analyses/<yyyy>/<id>.yaml
│   ├── collections/<slug>.yaml ← releases, archives, databases (sec. 4.12)
│   └── context/<layer>/...  ← launches, astronomy, airports, weather (sec. 8)
├── ingest/   (planned, not built)
│   ├── common/              ← geocoding, time parsing, hashing, writers
│   └── <source>/            ← fetch.py, map.py, README (terms, quirks)
├── linker/                  ← candidate-link generation   (planned, not built)
├── context/                 ← context-layer builders
├── build/                   ← SQLite + Parquet builders (outputs are gitignored)
├── validate/                ← schema validation + neutrality lint
├── mcp/                     ← MCP server   (planned, not built)
└── .github/workflows/       ← validate on every push; release.yml tags a release when VERSION changes
                               (Hugging Face publishing runs on the archive host, not in GitHub Actions)
```

Records are sharded by source and year so that no folder grows to hundreds of thousands of files.

---

## 4. Data model

### 4.1 IDs

- Reports: `<source>-<source_native_id>` when the source has stable IDs (e.g. `nuforc-171234`). Otherwise `<source>-<yyyymmdd>-<content_hash8>`.
- Links, analyses, context facts: `lnk-`, `ana-`, `ctx-` prefix plus a descriptive slug (`ana-hynek-1966-marsh-gas`, `lnk-se-michigan-march-1966-wave`). The original plan was ULIDs; slugs proved easier to read and cite. IDs never change once published.
- IDs never change. Corrections create new versions of the file. They are never renumbered.

### 4.2 The value-object convention

Any field that can be fuzzy or derived uses this shape:

```yaml
field:
  as_written: "around 9pm"        # verbatim from source (short; omit if license forbids)
  value: 2014-08-12T21:00-07:00   # normalized
  precision: approx_hour          # from a per-field precision vocabulary
  status: known                   # known | unknown | not_stated | redacted
  origin: source_field            # source_field | normalized | extracted | manual
  extractor: null                 # e.g. "claude-opus-5-5@2026-12" when origin=extracted
```

Simple, reliably structured fields (e.g. `witness_count` from a numeric source column) can be plain values. They still take a `status`.

### 4.3 Source

```yaml
id: nuforc
name: National UFO Reporting Center
url: https://nuforc.org
license: "terms: see ingest/nuforc/README.md"
storage_mode: pointer            # pointer | summary | full  (what we're allowed to keep)
collection:
  method: public web/phone submissions
  vetting: staff review; obvious hoaxes and known objects filtered before posting
  coverage_time: 1974–present (some older retrospective reports)
  coverage_geo: predominantly US
known_biases:
  - reporting volume spikes after media coverage and on July 4 / New Year
  - post-2019 surge in Starlink-train reports
ingested_at: 2026-12-10
ingest_version: 0.1.0
```

`known_biases` and `collection` form the **datasheet**. They describe the source factually. Sources are never ranked or tiered by trustworthiness.

### 4.4 Report

```yaml
id: nuforc-171234
source: nuforc
source_url: https://nuforc.org/sighting/?id=171234
category: aerial              # aerial | surface | water | ... (v1: mostly aerial)
observed:
  start: {value: 2014-08-12T21:00-07:00, as_written: "around 9pm", precision: approx_hour, status: known, origin: normalized}
  duration: {value: PT5M, as_written: "5 minutes", precision: approx, status: known, origin: normalized}
location:
  as_written: "Lancaster, CA"
  lat: 34.69
  lon: -118.15
  precision: city             # exact | site | city | county | region | country
  status: known
  origin: normalized
  geocoder: geonames@2026-11
witnesses:
  count: {value: 2, status: known}
  kind: civilian              # civilian | pilot | military | law_enforcement | astronomer | other | not_stated
features:                     # all terms from schema/vocab; each item notes origin
  shape: [{term: triangle, source_term: "Triangle", origin: source_field}]
  lights: [{count: 3, color: white, origin: extracted, extractor: "..."}]
  motion: [{term: stationary}, {term: rapid_departure}]
  sound: [{term: none_reported}]
sensors: []                   # photo | video | radar | other, with links (no media stored)
summary: >                    # OUR wording, 1–3 sentences, descriptive only
  Two witnesses reported three white lights in a triangular arrangement that
  remained stationary for about five minutes before departing rapidly.
privacy: {names_removed: true}
record_meta:
  created: 2026-12-10
  ingest_version: 0.1.0
  content_hash: 9f2c…
```

### 4.5 Link

Links connect records. Grouping several reports as "the same occurrence" is itself a judgment, so it is a link with evidence. It is never a hard merge.

```yaml
id: lnk-01JF…
type: possible_same_occurrence    # see vocab/link_types.yaml
members: [nuforc-171234, mufon-88412]
basis:
  - {kind: time_overlap, detail: "start times 6 min apart"}
  - {kind: distance, detail: "4.1 mi"}
  - {kind: description_similarity, detail: "cosine 0.82 on summaries"}
method: linker/spatiotemporal@0.2
confidence: 0.7                   # method's own output, documented in linker/README
author: machine                   # machine | <github handle>
reviewed_by: []                   # handles who approved in PR
created: 2026-12-12
```

Initial link types: `possible_same_occurrence`, `same_witness`, `same_location`, `follow_up_report`, `cites`, `mentioned_in_document`, `part_of_wave`. New types are added by PR to the vocabulary.

### 4.6 Analysis

An analysis holds **points**. Each point is a claim that points at evidence. There is no verdict field.

What an analysis attaches to:

- `about: [<record ids>]`: one or more reports
- `responds_to: [<analysis ids>]`: another analysis it answers, which builds point/counterpoint threads (e.g. a critique of an official verdict, or an author's own later reassessment)
- `scope: {source: <id>}` or `scope: {collection: <id>}`: a whole source or program (e.g. a review of Project Blue Book itself). It shows as context on every record in that scope without being copied onto each.

Other fields: `acting_for` (when the author wrote on behalf of an organization), `evidence_docs` (document records), and `evaluation_as_written` (an official verdict kept verbatim, never mapped to vocabulary).

```yaml
id: ana-01JF…
about: [nuforc-171234]
kind: identification_hypothesis   # identification_hypothesis | corroboration | context_review
                                  # | data_quality | witness_account_review | reassessment
                                  # | program_review | other
title: Possible aircraft from Edwards AFB flight test range
author: {type: person, handle: "someone"}     # or {type: model, name: ..., version: ...}
                                              # or {type: organization, name: AARO, ref: ...}
method: >
  Compared report location and time with public range activity records.
points:
  - claim: Location is 22 mi from the R-2508 restricted airspace complex.
    evidence: [{ref: ctx-01JF…}]
  - claim: Witnesses reported no sound.
    evidence: [{ref: nuforc-171234, field: features.sound}]
    bearing: complicates           # optional: supports | complicates | neutral, relative to THIS analysis's own hypothesis
limitations: >
  No flight records for that specific night were found.
created: 2026-12-14
```

`bearing` is relative to the analysis's own hypothesis, so an analysis records what weakens its own case. That is the structural guard against one-sided write-ups.

Official findings (AARO case resolutions, Blue Book evaluations) are imported as Analyses with `author.type: organization`. They are not treated as facts about the report.

### 4.7 Context fact

```yaml
id: ctx-01JF…
layer: launches
about: [nuforc-171234]
fact: Falcon 9 launch from Vandenberg SFB, 20:41 PDT
offset: {time: -PT19M, distance_mi: 121}
data_source: {name: GCAT (J. McDowell), url: ..., license: CC-BY}
generated_by: context/launches@0.1
```

Context facts state what else was happening at that time and place. They never say "this explains" anything. That is for Analyses.

### 4.8 Document

Citable material that is not itself a report: case files, investigation reports, memos, hearing transcripts, books, articles.

Every document carries an `availability` block (`verified` / `verified_ocr` / `located` / `known_unlocated` / `sought` / `secondary_only`) as defined in **SOURCING.md**. Every claim inherits a `verification` value from the documents it cites. Finding primary sources is part of the project: each case keeps a source register, and anything not yet verified becomes a "source wanted" issue.

```yaml
id: doc-hasc-1966-04-05-hearing
title: "Unidentified Flying Objects: Hearing by the Committee on Armed Services (No. 55)"
author: {type: organization, name: U.S. House Committee on Armed Services}
date: 1966-04-05
holder: GPO
url: https://www.govinfo.gov/...
published_in: null        # e.g. a statement printed inside a hearing record
license: public_domain
```

Evidence can point at `{ref: <doc id>, pages: "12-13"}`.

### 4.9 People

```yaml
id: person:frank-mannor   # or witness:bb-4f2a for pseudonymized people
display: Frank Mannor     # omitted when public: false
role: null                # e.g. "Hillsdale County civil defense director"
public: true
basis: "Gave press interviews in 1966; publicly identified with the case."   # or official_role
```

- `public: false` people get a stable pseudonymous ID, so `same_witness` links still work.
- Groups (e.g. "80+ students") get a `group:` ID with a count.
- Flipping `public` requires a PR stating the basis.

### 4.10 Layered source files

Official case files mix several voices. Ingesters split them:

| Voice | Becomes |
|---|---|
| Witness statement | the **Report** |
| Investigating officer's findings | an **Analysis** authored by that officer / unit |
| Final evaluation | an **Analysis** authored by the program, with `evaluation_as_written` |

Every field records the document and page it came from. Values from contemporary press (not the source file) use `origin: press`.

### 4.11 Document-sourced reports and conflicts

- A report can come from a document rather than a database (a police log, a newspaper article): `source: document`, `source_ref: {document: doc-…, pages: …}`.
- When documents disagree on a value, the field takes `status: conflicting` and lists `candidates`, each with its own value, precision, origin and reference. Nothing is picked.
- Editorial insertions by later compilers (e.g. bracketed "[presumably on radar]") are stripped from report fields and filed as an analysis authored by that compiler.

### 4.12 Collections, events and sources

Three record types group other records, each for a different question:

| Record | Groups records by | Answers |
|---|---|---|
| **Event** (`evt-`, `data/events/`) | one encounter or wave | what was reported, by whom, and how the accounts disagree |
| **Collection** (`col-`, `data/collections/`) | who released or holds them together (a file release in several tranches, Project Blue Book, a published volume, an agency's file) | what was released, when, in which batches, which events its files cover, and what analyses say about the release |
| **Source** (`data/sources/`) | how reports were ingested | the datasheet: collection method, vetting, coverage, known biases |

- Events stay encounter-centred. A collection lists the events its files cover in `members.events`; the website shows the link both ways. A file can sit in a collection and in several events.
- A collection has `releases` (batches with a date, a file count and the documents in them), `coverage`, free-form `stats`, and the same `timeline`, `conflicts`, `open_questions`, `claims_ledger` and `narrative_drift` blocks as an event (shared definitions in `schema/common.schema.json`).
- Membership is not a finding: a collection holds no verdict about its files. Critiques of a release (what was withheld, how files were selected, official statements about it) are analyses with `about: [col-…]` or `scope: {collection: col-…}`, answered with `responds_to` like any other.
- A collection may point at the source datasheet its reports came through (`source`), but the two stay separate records.

### 4.13 Encounters, proceedings and stubs

Events come in two kinds (`event_kind`):

- **encounter** (the default): an occurrence or wave of reports. What was reported, by whom, and how the accounts disagree.
- **proceeding**: an official or public occasion where claims are presented or answered (a congressional hearing, a closed or official briefing, a press conference, a report release with a statement, a court proceeding, a public meeting; `schema/vocab/proceeding_type.yaml`). Its `proceeding` block records the body that held it, the participants and their roles, transcript and video documents, `statements` (who said what) and `topics_cited` (the events or topics raised); `related_events` lists the encounters it discusses.

Statements are attributed claims, like reports: a witness telling a committee about an encounter is not a finding about that encounter, and an official's answer is not one either. Interpretations of what was said are analyses. Encounters show "Discussed in" for every proceeding that cites them; category pages list encounters only, and proceedings have their own listing. A proceeding can be a member of a collection (a release announced at a press conference).

`record_status: stub` marks a placeholder for an event that another record mentions but nobody has compiled yet. A stub needs a title, period (any precision, or not stated), a one-paragraph description, a category (encounters) and `referenced_by`; it is shown with a badge and never presented as checked. Promoting it means compiling it like any event and dropping the status.

---

## 5. Vocabulary

- Lives in `schema/vocab/*.yaml`. Each term has an ID, a one-line definition, examples, and `not_to_be_confused_with`.
- Terms describe **appearance and reported behavior only**. Forbidden as terms: craft, ship, vehicle, anti-gravity, propulsion, evasive, intelligent, debunked, explained, hoax, genuine, credible.
- `vocab/mappings/<source>_<field>.yaml` maps each source's terms onto ours (e.g. NUFORC "Cigar" → `elongated_cylinder`). Unmapped terms fail CI, so new terms always get a deliberate decision.
- The vocabulary grows from the data by PR. It is not designed exhaustively up front.

Starter terms:

- **shape:** point_light, sphere, disc, elongated_cylinder, triangle, rectangle, diamond, chevron, cross, egg, teardrop, cluster, irregular, changing, not_stated
- **motion:** stationary, slow_steady, fast_steady, rapid_departure, rapid_acceleration_reported, abrupt_direction_change_reported, hovering, descending, ascending, erratic, formation, splitting, merging
- **light:** count, color, steady / flashing / pulsing / rotating, brightness_change
- **sound:** none_reported, hum, roar, whine, other

The `_reported` suffix keeps striking behaviors clearly attributed to the witness.

---

## 6. Sources

| Phase | Source | Notes |
|---|---|---|
| 1 | Project Blue Book (NARA) | US government records, public domain. Start from the NARA sighting index (date, location, evaluation) plus digitized case files. Split files by voice (4.10). Import evaluations as organization Analyses. |
| 3 | NICAP | Private civilian group. Published case listing PDF + per-case pages on nicap.org; check site terms. |
| 3 | GEIPAN (France) | Government open data; A/B/C/D classifications imported as organization Analyses. |
| 3 | Magonia catalog (via richgel999/ufo_data) | Apache-2.0; historical, fuzzy dates. Check sub-dataset licenses. |
| — | NUFORC | Site blocks automated access (Cloudflare challenge). Only with permission. |
| — | MUFON | Database closed to the public. Only with permission. |
| 4+ | AARO case resolutions, UK MoD files, CEFAE, others from the UAP-KG source list | One at a time, each with a datasheet. |

Each source gets `ingest/<source>/README.md` documenting its terms, quirks and field mapping.

---

## 7. Ingestion pipeline

```
fetch → raw cache → map → normalize → privacy scrub → validate → write YAML → PR
```

- **fetch:** polite (rate-limited, identifies itself, respects robots.txt). Raw responses go to a local cache outside git, unless the license allows committing them.
- **map:** source fields → schema fields; source terms → vocab via mappings.
- **normalize:** time (timezone from location, keep `as_written`), geocoding (GeoNames, recording precision), units.
- **extract (optional):** an LLM pulls features out of free-text narratives. Each extracted field is marked `origin: extracted` with the extractor version. Extraction never overwrites a `source_field` value.
- **privacy scrub:** name detection; replace with `[witness]`.
- **validate:** JSON Schema + vocabulary + neutrality lint.
- **write:** deterministic YAML, sorted keys. A re-run with unchanged input produces zero diff, keyed on `content_hash`.

Large ingests land as a single PR per source per batch, with a summary of counts and unmapped terms.

---

## 8. Context layers

Each layer is a builder in `context/` that attaches facts to reports within a time/distance window.

| Layer | Data | Window (default) |
|---|---|---|
| launches | GCAT (Jonathan McDowell) | ±2 h, visible-range radius |
| satellites / Starlink | CelesTrak historical elements + Skyfield pass computation | ±15 min |
| astronomy | Skyfield: Venus, Jupiter, Moon, bright stars (alt/az at report time) | at time |
| meteors | IMO shower calendar; fireball databases (AMS, NASA CNEOS) | ±1 h |
| aviation | OurAirports; FAA special-use airspace / military ranges | distance |
| weather | NOAA ISD / Open-Meteo historical (cloud cover, wind, visibility) | nearest hour |
| balloons | NOAA radiosonde launch sites + schedule | ±2 h |

This is the highest-value part for AI analysis. Build it after the first source works end to end.

---

## 9. AI access

- **AGENTS.md / llms.txt** at the repo root and on the Hugging Face card: principles, schema summary, vocabulary definitions, how to cite (`xenograph:<id>@<release>`), and the instruction to keep observation and interpretation separate in any output.
- **Parquet tables:** `reports`, `report_features` (long format), `links`, `link_members`, `analyses`, `analysis_points`, `context`, `sources`.
- **MCP server tools (Phase 5):** `search_reports(text, bbox, time_range, features)`, `get_record(id)`, `linked(id)`, `context_for(id)`, `analyses_for(id)`, `source_datasheet(id)`, `submit_analysis_draft(...)`. The last one opens a PR and never writes directly.
- Embeddings for semantic search are a **generated** artifact, never stored as truth.

---

## 10. Governance and neutrality

- All changes go through a PR. Machine-generated PRs (ingests, linker suggestions) are labeled as such.
- **Neutrality lint (CI):** flags forbidden terms in summaries and vocab; flags verdict-like fields; requires an `author` and `method` on every analysis.
- **CONTRIBUTING.md neutrality checklist:** Is the summary descriptive only? Is every claim in an analysis tied to evidence? Did the analysis record what complicates its own hypothesis?
- Disagreement is handled by adding another Analysis, never by editing someone else's.
- Takedown/privacy requests: a documented process to remove personal details on request.

---

## 11. Build phases

| Phase | Deliverable | Done when |
|---|---|---|
| **0. Foundation** | Repo skeleton, JSON Schemas (incl. documents, people), starter vocabulary, validator + neutrality lint, CI, AGENTS.md, CONTRIBUTING.md, and the Dexter–Hillsdale 1966 worked example as hand-written records | CI passes on examples and fails on deliberately bad ones |
| **1. First source** | Project Blue Book ingester: index first, then case files split by voice; people registry; source datasheet | Full ingest is reproducible with zero diff on re-run |
| **2. Outputs** | SQLite + Parquet builders; Datasette in the archive copy; Hugging Face publish workflow | Push to main → updated dataset on HF and Pi within one CI run |
| **3. Second source + linking** | Second source; `linker/` spatiotemporal + text-similarity candidates as reviewable PRs | Cross-source `possible_same_occurrence` links appear with evidence |
| **4. Context layers** | Launches, astronomy, satellites first; then meteors, aviation, weather | Every report has its context computed |
| **5. Analyses + MCP** | Organization analyses imported (Blue Book, AARO); MCP server in the archive copy; analysis-draft PR flow | A Claude session can query and draft an analysis end to end |
| **6. Expand** | More sources; then new categories (ghosts, cryptids) on the same model | — |

---

## 12. Open questions

- GitHub: repo `connorhub-labs/Xenograph` (drafts go through the private `a private staging repository`). Hugging Face: `xenograph-org/xenograph`.
- Blue Book route: which digitized copy of the case files to point at (NARA catalog vs. other mirrors).
- Geocoder choice: offline GeoNames (reproducible) vs an API (more accurate).
- Whether `as_written` snippets are allowed per source, or pointer-only.
