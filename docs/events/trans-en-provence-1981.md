# Worked example: Trans-en-Provence, Var, France, 8 January 1981

> **Narrative:** the full account in event order, with how the stories shifted, is in [trans-en-provence-1981-narrative.md](trans-en-provence-1981-narrative.md).

At about 17:00 on Thursday 8 January 1981 a man working on his terraced property near Trans-en-Provence (Var) reported a grey object, like two plates rim to rim, that came down with a slight whistle, stood on the ground for a moment (or hovered about a metre up, in the gendarmes' telex) and left at once. Where it had been he found a ring of marks. Gendarmes took his statement and samples the next day. GEPAN, the UFO study group of the French space agency CNES, came forty days later. Four soil laboratories and INRA's biochemist Michel Bounias then worked on the samples. GEPAN's Note Technique 16 (1983) concluded that "un évènement de grande ampleur" (an event of large scale) had occurred at the spot, but that the analyses could not confirm the witness's account. GEIPAN still classes the case D. Sceptics read the marks as tyre skids and the story as a prank. Like Socorro it is a physical-trace case, and it is the first event compiled from the GEIPAN archive. It exercises:

- a case file published by the agency itself, with names masked and the witness under a **pseudonym** ("Colini") that later public sources drop;
- a same-day **telex and statement from the same brigade that disagree** (on the ground or a metre above it; dust or none; 1 minute or "aussitôt");
- a laboratory chain (four soil laboratories and a plant biochemist) whose cautious figures **grow in retelling**: a 4-5 tonne mass that is not in the technical note, and heating of "300-600 degrees" that is one laboratory's range presented as the note's conclusion;
- ordinary readings (a car, a cement mixer, a motorcycle, a paint) that answer the official one and each other.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/1981/trans-en-provence-1981-01.yaml`, `evt-trans-en-provence-1981-01`). Where the two disagree, the records win. Times are Central European Time (UTC+1). The event was a stub referenced by the GEIPAN collection (`col-geipan-case-archive`) and by AP's 2007 story; it keeps its ID and those references.

<!-- xenograph:counts evt-trans-en-provence-1981-01 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 2 | 0 Project Blue Book, 2 from other documents |
| Documents | 39 | 18 verified, 9 secondary_only, 7 verified_ocr, 3 located, 2 known_unlocated |
| People | 16 | 13 named (public role or publicly tied to the case), 3 groups, 0 pseudonymous individuals |
| Analyses | 13 | 11 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 18 | 17 open, 1 resolved_by_primary |
| Open questions | 8 |  |
| Timeline entries | 37 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is the sighting of 8 January 1981, the gendarmerie's inquiry of 9 January to 4 February, and GEPAN's inquiry from 12 January 1981 to its technical note of 1 March 1983, with the laboratory work in between. Later readings (1984-2021) are members because they argue about this one sighting and these marks. No other witness was found, so there are two reports: the sighting and the ground trace as the gendarmes measured it.

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-1981-01-08-trans-en-provence` | about 17:00, 8 Jan 1981 (the day is resolved; the duration is **conflicting**: 1 min / 30-40 s / "aussitôt") | hillside property about 2 km east of the village (address withheld) | A slight whistle; a lead-grey object like two plates rim to rim, with a ridge, comes down near a pine; seen on the ground (or about 1 m up); rises at once and leaves fast north-east (east in the telex and NT16) | `doc-gendarmerie-1981-pv-28-trans-en-provence` (pp. 1, 4-6), `doc-gepan-1983-03-01-note-technique-16` |
| `rpt-1981-01-09-trans-en-provence-ground-trace` | about 11:30, 9 Jan 1981 | the beaten-earth strip of the flat plot behind the house | Two concentric circles 2.20 and 2.40 m with a 10 cm crown and two opposite striated parts about 0.80 m (PV); two arcs like tyre skids, 80 x 10 cm (telex); lighter arcs and a 1-cm crust on 17 Feb (GEPAN) | `doc-gendarmerie-1981-pv-28-trans-en-provence` (p. 4) |

New vocabulary: shape `lens` (two plates rim to rim) and sound `whistle`.

## 3. People

The witness is named as later public sources name him, Renato Nicolaï (`person:renato-nicolai`; also spelled Nicolai and Niccolaï). NT16 calls him "M. Colini", the GEIPAN copy of the gendarmerie file masks his name, and the GEIPAN case page does not name him. No address and no health details are recorded. His wife and the neighbouring couple she told are a pseudonymous group (`group:trans-en-provence-1981-wife-and-neighbours`), as are the January 1981 private investigators (`group:trans-en-provence-1981-private-investigators`). The gendarmes are a group in their role (`group:trans-en-provence-1981-gendarmes`), since their names are masked; their agency is the Draguignan brigade, as the telex gives it.

Named in their official roles: GEPAN's director Alain Esterle (`person:alain-esterle`), its investigator and later head Jean-Jacques Velasco (`person:jean-jacques-velasco`), INRA's Michel Bounias (`person:michel-bounias`), GEIPAN's Jacques Patenet (existing record) and the mayor quoted in 1997, Jean-Pierre Portheret (`person:jean-pierre-portheret`). Critics and authors: Michel Monnerie, Michel Figuet (SERPAN), David Rossoni, Éric Maillot and Éric Déguillaume (Observatoire zététique), Jean-Michel Abrassart and Robert Roussel. The neighbour quoted by Paris Match, and the private investigators Rossoni et al. name, are not named here.

## 4. Documents and how they were read

- **Read on the page image:** the gendarmerie file (`doc-gendarmerie-1981-pv-28-trans-en-provence`, image-only): the telex (p. 1), the bordereau with its typed "Vendredi 9 Janvier 1981 à 17 heures" and the handwritten "8.1.81" (p. 2), the procès-verbal (pp. 4-5) and the pasted copy of the statement (p. 6, low resolution); the photo plate (pp. 7-11) on a contact sheet. Also on the image: the ALAT letter (`doc-alat-1981-07-31-letter-cnes`); the Army staff letter with its typed "8 janvier 1980" (`doc-emat-1981-11-26-letter-cnes`); Bounias's letters of 15 January and 13 March 1981 (`doc-inra-1981-bounias-letters-gepan`); the title page of his 60-page report (`doc-inra-1981-bounias-medicago-report`); the conclusion page of NT16 (printed p. 65).
- **Read through the text layer (OCR)** (`verified_ocr`): NT16 chapters 1-8 (`doc-gepan-1983-03-01-note-technique-16`); the Météo letter, the SNEAP, LDP and Toulouse diffraction reports; the 1983/1985 GEPAN study days with Bounias's review (`doc-gepan-1985-06-journees-etudes`); RR0's transcription of Paris Match (`doc-parismatch-1997-02-13-velasco-sepra`).
- **Read as web text:** the GEIPAN case page (`doc-geipan-1981-01-00849-case-page`), Rossoni et al.'s chapter 13 with its notes (`doc-rossoni-2007-ovni-du-cnes-ch13-trans`), Abrassart's transcript, Haisch's page, both Wikipedias, NOUFORS (in part), UFOEvidence and Artlark; AP 2007 (existing record).
- **Known through quotation** (`secondary_only`): L'Autre Monde 59 (1982), Nice-Matin of 10-11 January 1981, Le Monde of 6 January 1983, TF1's Ciel, mon mardi ! (1989), Roussel 1994, Monnerie (1984, printed 1995), Figuet's SERPAN booklet (1995), Velasco 2004 and Hallet 2005.
- **Not obtained** (`known_unlocated` / `located`): Velasco's and Bounias's 1990 papers in the Journal of Scientific Exploration (guessed URLs 404); the Black Vault, Patrick Gross and RR0 dossier pages (collected, not read). The January 1981 local press was not reached (Gallica blocked); no newspapers.com search was made.

Evidence copies are on the archive host under `a local archive copy`; records hold pointers only.

## 5. Analyses

| Analysis | Author, year | Reading | Responds to |
|---|---|---|---|
| `ana-gepan-1983-nt16-trace-analysis` | GEPAN, 1983 | A large-scale event occurred; interpretations too vague to confirm the narration | |
| `ana-bounias-1981-1983-plant-biochemistry` | Bounias, 1981-83 | Pigment and metabolic damage graded with distance; not like gamma radiation; perhaps an electric-type field | |
| `ana-sneap-1981-soil-iron-heating` | SNEAP, 1981 | Iron oxide plated by friction; about 250-600 degrees | |
| `ana-ldp-1981-black-deposit-paint` | LDP Pau, 1981 | Little difference; zinc, phosphate, perhaps paint | |
| `ana-monnerie-1984-trans-prank-scenario` | Monnerie, 1984 | A joke on his wife that grew | disagrees with NT16 |
| `ana-figuet-1985-cement-mixer` | Figuet, 1985-95 | Tyre marks, perhaps a cement mixer | disagrees with NT16 |
| `ana-bounias-1985-two-year-series` | Bounias, 1985 | The two-year series shows natural variability; relations inverted at 40 days | revises his 1981-83 analysis |
| `ana-velasco-1997-trans-saucer` | Velasco, 1997 | Proves what could be called a flying saucer | partly agrees with NT16 |
| `ana-velasco-1994-2004-mass-and-nature` | Velasco, 1994-2004 (quoted) | 4-5 tonnes; then 250-1000 or 500-700 kg | revises his 1997 view; disagrees with NT16 |
| `ana-rossoni-maillot-deguillaume-2007-trans` | Rossoni, Maillot, Déguillaume, 2007 | GEPAN broke its method; tyre skids and a prank | disagrees with NT16, Bounias, Velasco; agrees with Monnerie; partly agrees with Figuet |
| `ana-patenet-2007-trans-several-hundred-kilos` | Patenet, 2007 | Something really happened; several hundred kilos | partly agrees with NT16 |
| `ana-abrassart-2011-trans-joke` | Abrassart, 2011 | Cars or trucks; a joke he was stuck with | agrees with Rossoni et al.; disagrees with NT16 |
| `ana-geipan-2021-trans-class-d` | GEIPAN, 2021 | Class D; origin not determined | agrees with NT16 |

Every analysis lists what complicates it. None is ranked.

## 6. Context

Lumières dans la nuit no. 207 (`doc-ldln-1981-207-trans-en-provence`, read on the scan on 7 Dec 2026, pp. 11-17) is the group's own report; its wording matches the 'XYZ' account NT16 quotes. It gives a mistral where the Météo letter gives a south-east wind (`cf-trans81-wind`), and its cover is a drawing after a site photograph (`cf-trans81-ldln-cover`). Lagarde's comments (pp. 16-17) list earlier sightings within about 12 km; the four he describes, with three more from the press of 1973-74, are compiled as `evt-draguignan-area-sightings-1972-1974`.

No context records yet. The Météo letter gives Le Luc at 17:00: 6.8 degrees, 30 % humidity, wind south-east 2 m/s, cloud 2/8, good visibility, no rain; heavy rain on 10-11 January and none afterwards until 17 February (NT16). The sources disagree on the light: "en plein jour" (NT16's conclusion) against "le soir tombant" (the XYZ account). A sunset computation and a sight-line check over the wall are open (`oq-trans81-sightline`).

## 7. Conflicts

| ID | About | Status |
|---|---|---|
| `cf-trans81-date` | 8 Jan 1981 (statement, telex, NT16) vs "Vendredi 9 Janvier" (bordereau, corrected by hand) vs "samedi" (Paris Match) vs "1980" (Army letter) | resolved by primary |
| `cf-trans81-duration` | 1 min (telex) vs 30-40 s (NT16) vs "aussitôt" (statement) | open |
| `cf-trans81-size` | 1.5 m high vs 3 m across vs 2.5 x 1.70-1.80 m vs 2-2.5 m high | open |
| `cf-trans81-distance` | 30 m vs 50 m vs 80 then 45 m vs 30-70 m vs 40 m | open |
| `cf-trans81-landing` | on the ground with dust vs 1 m up with no dust (same-day telex) vs 50 cm (Le Monde 1983) | open |
| `cf-trans81-sound` | slight whistle vs "sans bruit" (PV synthesis) vs wind-like noise and a thud | open |
| `cf-trans81-direction` | north-east vs east vs back between the two trees | open |
| `cf-trans81-underside` | four openings / two feet and two trapdoors vs four bucket-like pads vs three feet | open |
| `cf-trans81-trace-dimensions` | two circles 2.20/2.40 m vs two 80 x 10 cm arcs vs a 2 m circle vs a horseshoe vs disjoint arcs | open |
| `cf-trans81-sample-series` | which samples were taken and analysed, and the two-year series | open |
| `cf-trans81-interpretation` | NT16's cautious finding vs SNEAP's range vs LDP vs the 4-5 tonnes and 300-600 degrees of later digests | open |
| `cf-trans81-mixer-or-car` | cement mixer vs cars manoeuvring vs a motorcycle vs heavy-machinery paint | open |
| `cf-trans81-who-called` | a neighbouring woman (PV) vs he himself (English Wikipedia) | open |
| `cf-trans81-witness-description` | out-of-work foreman vs 52-year-old mason/technician vs 55-year-old farmer | open |
| `cf-trans81-gepan-timing` | telex stamped 9 Jan vs GEPAN told on 12 Jan; on site 17 Feb against a two-day aim | open |
| `cf-trans81-journees-date` | study days of June 1983 (cover) vs 1985 (paper headers) | open |

## 8. Source register

### Verified (read on the image or in clean text)

`doc-gendarmerie-1981-pv-28-trans-en-provence`, `doc-alat-1981-07-31-letter-cnes`, `doc-emat-1981-11-26-letter-cnes`, `doc-inra-1981-bounias-letters-gepan`, `doc-inra-1981-bounias-medicago-report` (title page), `doc-gepan-1981-trans-site-photos`, `doc-geipan-1981-01-00849-case-page`, `doc-rossoni-2007-ovni-du-cnes-ch13-trans`, `doc-abrassart-2011-04-21-365-days-trans`, `doc-haisch-ufoskeptic-trans-en-provence`, `doc-wikipedia-en-trans-en-provence-case`, `doc-wikipedia-fr-affaire-trans-en-provence`, `doc-noufors-trans-en-provence`, `doc-cashman-ufoevidence-nicolai-case111`, `doc-artlark-2022-01-08-trans-en-provence`, and the existing `doc-ap-2007-03-24-french-space-agency-ufo-files` and `doc-skeptical-inquirer-2009-rossoni-maillot-deguillaume`.

### OCR or transcription only (verified_ocr)

`doc-gepan-1983-03-01-note-technique-16`, `doc-meteo-1981-07-27-letter-cnes`, `doc-sneap-1981-trans-soil-analyses`, `doc-ldp-1981-10-23-spark-mass-spectrometry`, `doc-ups-1981-10-12-der-electron-diffraction`, `doc-gepan-1985-06-journees-etudes`, `doc-parismatch-1997-02-13-velasco-sepra`.

### Quoted elsewhere (secondary_only)

`doc-lautremonde-1982-04-59-trans`, `doc-nicematin-1981-01-trans-en-provence`, `doc-lemonde-1983-01-06-trans-en-provence`, `doc-tf1-1989-11-07-ciel-mon-mardi`, `doc-roussel-1994-ovni-verites-cachees`, `doc-monnerie-1995-trans-vous-vous-en-souvenez`, `doc-figuet-1995-serpan-affaire-trans`, `doc-velasco-2004-ovnis-evidence`, `doc-hallet-2005-arcanes-ufologie`.

### Located or sought, not read

`doc-bounias-1990-jse-biochemical-traumatology`, `doc-velasco-1990-jse-trans-traces` (known_unlocated); `doc-blackvault-trans-en-provence-1981`, `doc-patrickgross-transtrace01`, `doc-rr0-affaire-trans-en-provence` (located).

## 9. Timeline (CET)

The full timeline, with sources and their strength, is in the event record. In brief: 8 Jan ~16:30 an ALAT Alouette II passes at 200 m; ~17:00 the sighting; 9 Jan the neighbours, the 11:20 call, the gendarmes' visit, statement, samples and telex; 10-11 Jan rain; 12 Jan GEPAN told; 13 Jan private investigators and photographs; 14-15 Jan Bounias receives dried-out samples; 23 Jan control samples; 4-9 Feb the file closed; 17 Feb GEPAN on site; March-October 1981 laboratory results; July-November letters to ALAT, Météo and the Army; 1 March 1983 NT16; then Monnerie (1984), Figuet (1985), the study days (1985 or 1983), TF1 (1989), Roussel (1994), SERPAN (1995), Paris Match (1997), Velasco (2004), Rossoni et al. and Patenet (2007), Abrassart (2011), GEIPAN's page (2021).

## 10. Claims ledger and drift

See `claims_ledger` and `narrative_drift` in the event record and the narrative's comparison table. The largest drifts: a mass of 4-5 tonnes, absent from NT16 (which says mass could not be estimated), becomes "GEPAN's" or "Technical Note 16's" finding in English summaries and French Wikipedia; a single laboratory's 250-600 degree range becomes 300-600 degrees "found by GEPAN"; the telex's metre-high hover disappears in favour of a landing; the witness becomes a 55-year-old farmer who called the gendarmes himself; the two 80-cm arcs become a perfect 2-metre circle.

## 11. What this example adds to the design

- Vocabulary terms `lens` (shape) and `whistle` (sound).
- A witness under a pseudonym in the official report, named in the record because later public sources name him, with the pseudonym kept as an alias.
- A trace recorded as its own report, with the mark's dimensions as a conflicting `features.size` (the size of the mark, not the object).
- A document whose own date is conflicting (the study days, 1983 on the cover, 1985 in the papers), and a magazine whose issue date differs between a transcription and a book's footnote.
- Numbers traced back through retellings to show where they first appear (`cf-trans81-interpretation`, `oq-trans81-mass`).
