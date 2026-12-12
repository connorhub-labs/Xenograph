# Lins, São Paulo: reports to the Air Force's SIOANI, August 1968 to March 1969

> **Narrative:** the full account in event order, with how the stories shifted, is in [lins-sioani-1968-1969-narrative.md](lins-sioani-1968-1969-narrative.md).

From late August 1968 to March 1969 the town of Lins, in inland São Paulo state, sent more case sheets to the Brazilian Air Force's UFO investigation system (SIOANI, run by the IV Zona Aérea in São Paulo) than any other place: fourteen of the dossiers ARX.0.0.13-37 in the Arquivo Nacional are from Lins. The wave opens with the best-known account. An attendant at the Clemente Ferreira sanatorium, outside the town, said that before dawn a silent woman came to the door, took water, touched her shoulder while saying one word, and walked to a luminous object that rose. The investigators' sheet dates this to 25 August; Flying Saucer Review and Vallée give 27 August. Next come a married couple's swaying disc over Vila Junqueira and, on 2 October, a municipal driver's account of beings beside his excavator who held him still with a flash. After them are a trader's family, a school balcony group, a sanatorium kitchen worker's lit globe and a night watchman's red ball, then in 1969 a farm where the lights failed as a light rose, an oval seen through binoculars, and an oval beside a substation. The Air Force sent Maj. Gilberto Zani de Mello; the Army's 4th Caçadores Battalion checked marks and ran night patrols; the investigators made a full file, with a psychiatric form, on the attendant. The English-language record is Flying Saucer Review (Nigel Rimes and Gordon Creighton, 1969) and Jacques Vallée's catalogue. The Brazilian press of the time is known here almost only second-hand, and no skeptical or technical review of any Lins case was found.

The event exercises:

- a single official case seen in **three official forms that disagree**: the observer sheet, the investigators' full file filled a month later, and the system's own bulletin summary (on the sound, the occupants and the footprints);
- an English-language field report (Rimes) that **gives a different date, word and object** from the Air Force papers, and a catalogue (Vallée) that copies it and then moves a second case by a week;
- traces that **grow in retelling**: footprints at the door (1968) become a heelless footmark (1969) and, in web pages of 2015 and later, a scorched depression two metres wide with soil samples sent to a laboratory;
- an excavator driver who was "held still" in 1968 and "abducted" in a 2005 book.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/1968/lins-sioani-1968-1969.yaml`, `evt-lins-sioani-1968-1969`). Where the two disagree, the records win. Times are local (Brasília time, UTC-3). The event was a stub referenced by the SIOANI topic (`top-sioani`) and the first SIOANI bulletin (`doc-fab-1969-sioani-boletim-1`); it keeps its ID and those references.

<!-- xenograph:counts evt-lins-sioani-1968-1969 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 22 | 0 Project Blue Book, 22 from other documents |
| Documents | 50 | 22 verified, 8 secondary_only, 7 verified_ocr, 7 located, 6 known_unlocated |
| People | 20 | 17 named (public role or publicly tied to the case), 1 groups, 2 pseudonymous individuals |
| Analyses | 8 | 8 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 11 | 11 open |
| Open questions | 7 |  |
| Timeline entries | 25 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

**Source mix.** Official: fourteen SIOANI case sheets, two full CIOANI case files, the Black Vault copy of the same 1968 sheets, both SIOANI bulletins and a reprint of the second, and a 2001 Air Force statistical summary known only by citation. Press: six items, of which only the cutting pasted into case file 006 was read; Diário da Noite, Jornal do Brasil, O Dia, Edição Nacional and an unnamed paper of 14 September 1968 are known through Flying Saucer Review or Schramm (2023). UFO research and proponents: four Flying Saucer Review pieces (Rimes, Creighton), two Vallée catalogue entries, Gross's catalogue page, Rosales, Official UFO (1976), Corvo (2005), Veja, Revista UFO (2010), two videos on Edison Boaventura Jr.'s channel and five web retellings. Skeptic: **none found**. Academic: Schramm (2016, 2023) and Almeida (2015). The press and skeptic sides are the thin ones.

## 1. Scope

The core is what was reported at Lins and on its farms from the sanatorium visit (25 or 27 August 1968) to the electrician's oval of 16 March 1969, and the Air Force and Army follow-up of September and October 1968. The members also include the bulletins that summarise these cases, the 1969 magazine articles and catalogue entries that carried them abroad, and the later retellings that changed them. Two neighbouring SIOANI cases are separate events: the Bauru watchman (`evt-bauru-watchman-1968-10-01`) and Ibiúna (`evt-ibiuna-sioani-1969`). The compilation sheet CI-064 to CI-067 mixes Lins with Bauru and Americana and is a member here because of its Lins part. Hospitals that Rimes sets beside Lins (Belo Horizonte, Botucatu, Mendoza) are stubs of their own (section 11).

## 2. Reports

Six reports are built from the case sheets, the full files and the press known through FSR. Sixteen more (`brazil-*-lins-arx-0280-*`) are the second SIOANI bulletin's summaries of the same cases, kept as separate reports because the bulletin is a second official source and sometimes differs from the sheet.

| Report | When | What | Main source |
|---|---|---|---|
| `rpt-1968-08-25-lins-sanatorium-visitor` | before dawn, 25 Aug 1968 (sheet) / Tue 27 Aug (FSR, Vallée) / "September 5" (Edição Nacional): **conflicting** | An attendant says a silent woman took water at the door, touched her shoulder saying one word, and walked to a luminous object that rose with a strong glow; footprints reported later | `doc-sioani-1968-08-25-lins-ci-006`, `doc-cioani-1968-09-26-caso-006-lins`, `doc-fsr-1969-01-rimes-another-hospital-visited` |
| `rpt-1968-08-27-lins-vila-junqueira-couple-disc` | 06:45, 28 Aug (sheet) / 27 Aug (press via FSR): **conflicting** | A married couple see a fast, swaying disc cross the sky with a roar | `doc-sioani-1968-08-28-lins-ci-005`, `doc-fsr-1969-07-rimes-clemente-ferreira-sanatorium-ufo` |
| `rpt-1968-10-02-lins-excavator-driver-occupants` | 06:20 or 06:30, 2 Oct (sheet, O Dia) / 9 Oct (Vallée, 1976) / 30 Oct (Veja): **conflicting** | A municipal driver says an object stood beside his machine with beings who took earth and aimed an instrument whose flash held him still; it left low to the north-west | `doc-sioani-1968-10-02-lins-ci-009`, `doc-fsr-1969-01-creighton-confrontation-at-lins` |
| `rpt-1968-10-06-lins-sanatorium-kitchen-worker-globe` | about midnight, 6 Oct 1968 | A sanatorium kitchen worker sees a yellow beam on a window, then a lit globe, silent, for about five minutes | `doc-sioani-1968-10-06-lins-ci-013`, `doc-cioani-1968-10-13-caso-013-lins` |
| `rpt-1968-10-07-lins-school-balcony-lights` | 20:00, 7 Oct 1968 | A teacher and about ten others watch a red light grow above a plant's lights while a second light circles it | `doc-sioani-1968-10-07-lins-ci-010` |
| `rpt-1969-02-04-lins-farm-lights-out` | 22:20, 4 Feb 1969 | On a farm a light over scrub goes out and on, approaches, and rises with a reddish glow as the farm's lights fail and two fuse switches burst | `doc-sioani-1969-02-04-lins-ci-025` |

The other sheets have no report of their own; the bulletin reports cover them: the trader's family, 3-12 October (`doc-sioani-1968-10-03-lins-ci-012`, `brazil-1968-10-03-lins-arx-0280-11`); the night watchman, 12 October (`doc-sioani-1968-10-12-lins-ci-011`, `brazil-1968-10-12-lins-arx-0280-10`); a radio and television technician's orange light (`doc-sioani-1968-lins-ci-019`, `brazil-1968-lins-arx-0280-17`); a municipal employee's drawing with a blank narrative (`doc-sioani-1968-lins-ci-021`, `brazil-1968-lins-arx-0280-19`); a cleaner's oval through binoculars, 26 January 1969 (`doc-sioani-1969-01-26-lins-ci-026`, `brazil-1969-01-26-lins-arx-0280-24`); an industrialist's disc, 14 March (`doc-sioani-1969-03-14-lins-ci-032`, `brazil-1969-03-14-lins-arx-0280-30`); an electrician's oval by a substation, 16 March (`doc-sioani-1969-03-16-lins-ci-031`, `brazil-1969-03-16-lins-arx-0280-29`); and the February-March compilation (`doc-sioani-1969-lins-bauru-americana-ci-064-067`, `brazil-1969-02-11-lins-arx-0280-63`, `brazil-1969-03-06-lins-arx-0280-61`). One bulletin entry has no date (`brazil-undated-lins-arx-0280-25`).

## 3. People

Three cases have witnesses whose names were printed in 1968-69 and in later books, so they are named in the people records: the sanatorium attendant Maria José Cintra (`person:maria-jose-cintra`), the excavator driver Doribio Pereira (`person:doribio-pereira`; "Toribio" on the sheet) and the Vila Junqueira couple Aurélio Gallo and Itália Pitarello Gallo (`person:aurelio-gallo`, `person:italia-pitarello-gallo`). The report records leave the names out. Everyone else who appears only on a sheet is described by role: the kitchen worker (`witness:lins-1968-sanatorium-kitchen-worker`), the porter (`witness:lins-1968-sanatorium-porter`) and the administrator and his wife (`group:lins-1968-sanatorium-administrator-couple`). Other sheet witnesses (the trader's family, the teacher and the balcony group, the watchman, the farm household, the industrialist, the electrician) have no people records. No minor is identified; the balcony group is described only as a group.

In their roles: Maj. Gilberto Zani de Mello of the IV Zona Aérea, who led the visits and filled in the forms (`person:gilberto-zani-de-melo`); the IV Zona Aérea commander José Vaz da Silva, who founded SIOANI (`person:jose-vaz-da-silva`); Col. Ney Villela Pires de Aguiar, commanding the Army's 4th Caçadores Battalion at Lins (`person:ney-villela-pires-de-aguiar`); the mayor, Rubens Furquim (`person:rubens-furquim`); and the physician Antônio Geris (`person:antonio-geris`). Aragão of the IV Zona Aérea, Brandani (co-reporter on case 006), a sergeant from Bauru, a lieutenant of the 4th Battalion and the CIOANI doctor are named in the sources only in part, or not legibly, and have no records. Researchers and writers: Nigel Rimes (`person:nigel-rimes`), Gordon Creighton, Jacques Vallée, Flávio Pereira (`person:flavio-pereira`), Patrick Gross, Edison Boaventura Jr., John Schuessler and João Francisco Schramm (`person:joao-francisco-schramm`).

## 4. Documents and how they were read

- **Read on the page image** (`verified`): the fourteen Lins case sheets in the Arquivo Nacional dossiers; the Black Vault's 58-page copy of the 1968 sheets (`doc-tbv-brazil-1968-envelope-06`); the full CIOANI files for case 006 (`doc-cioani-1968-09-26-caso-006-lins`, 13 pp.) and case 013 (`doc-cioani-1968-10-13-caso-013-lins`, 14 pp.), posted online from a Brazilian research group's scans; the press cutting pasted into file 006 (`doc-press-1968-discos-continuam-rondando-lins`, small print, partly uncertain); both SIOANI bulletins.
- **Read through the text layer** (`verified_ocr`): Rimes's "Another Hospital Visited" and Creighton's "Confrontation at Lins" (FSR 15/1), Rimes's "The Clemente Ferreira Sanatorium UFO" (FSR 15/4), the opening paragraph of FSR 15/2 (pages checked), Vallée's catalogue entries 918 and 920 in an online transcription, and the bulletin reprint `doc-arx-0280`.
- **Pages checked**: Schramm's 2023 thesis, printed pp. 250-251 and n. 93 (`doc-schramm-2023-estranhos-dominios`).
- **Known through quotation** (`secondary_only`): O Dia of 5 October 1968, the paper of 14 September 1968 and Edição Nacional of 20 September 1968 (all via FSR); the Air Force's 2001 statistical summary (via Schramm); Rosales, Official UFO (1976), Corvo (2005) and Veja (via Gross).
- **Not obtained** (`known_unlocated`): Diário da Noite of 16 September 1968 and Jornal do Brasil of 23 March 1969 (via Schramm); the two Enigmas e Mistérios videos; Agora São Paulo (2010); Solutudo (2022).
- **Located, read only through a summary** (`located`): Gross's catalogue page, the Revista UFO article (2010), the UFO Scans pages and four web retellings. Their details are recorded but not relied on.

An archive copy was consulted for the image-only files; records hold pointers only.

## 5. Analyses

| Analysis | Author, year | Reading | Responds to |
|---|---|---|---|
| `ana-cioani-1968-caso006-psychiatric-evaluation` | CIOANI form, signed by a doctor, 1968 | For the attendant: no hallucination or delusion recorded, but suggestibility and a tendency to invent ticked. For the kitchen worker: a hallucination could not be ruled out | |
| `ana-geris-1968-pereira-medical-normal` | Antônio Geris, 1968 (via O Dia and Creighton) | Examined the driver at the police chief's request and found him normal | |
| `ana-flavio-pereira-group-1968-lins-accepted` | Flávio Pereira's São Paulo group, 1968 (via Rimes) | Satisfied the Vila Junqueira couple were telling the truth; suggests magnesium deposits make Lins a place of activity | |
| `ana-rimes-1969-cintra-account` | Nigel Rimes, 1969 | Single, near-illiterate witness at an isolated site points to a plain account; records the porter's doubt and the doctor's finding of no marks | disagrees with the CIOANI form |
| `ana-sioani-1969-boletim2-final-considerations` | SIOANI central office, 1969 | Some cases accepted because nothing invalidates them; some likely deliberate inventions; names no case either way | |
| `ana-schramm-2016-sioani-descriptions-without-conclusions` | Schramm, 2016 | The system could only record what witnesses described; no case concluded | |
| `ana-almeida-2015-sioani-and-civil-groups` | Almeida, 2015 | Military and civilian publications both built on the single "case" | |
| `ana-schramm-2023-lins-wave` | Schramm, 2023 | Lins led the Air Force statistics; cannot confirm the press claim that SIOANI began because of Lins; the attendant was mocked | agrees with his 2016 view |

The event names two explanation families, as groupings only: `account_assessment` (judgements on the witnesses and their accounts: the psychiatric forms, Geris, Rimes, the Pereira group) and `not_identified` (the bulletins and the historians, who offer no identification). The analyses themselves do not yet carry a `family` tag. None is ranked. No analysis proposes an identification for any Lins object, and no skeptic analysis was found to record.

## 6. Context

No context records yet. The farm sheet (`doc-sioani-1969-02-04-lins-ci-025`) notes 11,000-volt lines, an electric sawmill and a transformer about 240 m away; the electrician's oval (`doc-sioani-1969-03-16-lins-ci-031`) stood beside a substation; the balcony group's light was above the lights of an industrial plant (`doc-sioani-1968-10-07-lins-ci-010`). None of this has been checked against power-company or weather records (`oq-lins-skeptic-review`). Rimes places Lins among several hospital and sanatorium sites where entities were reported in 1967-68 (`ana-rimes-1969-cintra-account`).

## 7. Conflicts

All eleven are open; none is resolved by a primary source.

| ID | About |
|---|---|
| `cf-lins-sanatorium-date` | 25 Aug, before dawn (sheet, file) vs Tuesday 27 Aug (Rimes, Creighton, Vallée 918) vs "September 5" (Edição Nacional via Rimes) |
| `cf-lins-sanatorium-word` | "Umbaura" / "imbaúra" (sheets, file) vs "Rempaua" (Rimes, Vallée) vs "Em'baúra" / "embaúra" (web retellings) |
| `cf-lins-sanatorium-object-sound` | dome on a disc with a soft motor sound (file) vs pear-shaped with wings and a whistle (Rimes, Vallée) vs pneumatic brakes on gravel (sheet, bulletin) |
| `cf-lins-sanatorium-traces` | footprints seen by officers and the director (sheet) vs about 44 cm, entry mark only, seen by the administrator couple and a lieutenant (files) vs no marks found by a doctor (Rimes) vs a heelless footmark (FSR 15/4) vs a burned depression and samples (web) vs none mentioned (bulletin) |
| `cf-lins-sanatorium-occupants` | one woman (sheet) vs a second occupant inside (file) vs a second person helping her in (Rimes) |
| `cf-lins-sanatorium-witness-role` | attendant (sheet) vs cleaner (file) vs receptionist and general servant (Rimes) vs nurse (blogs) |
| `cf-lins-excavator-date` | 2 Oct (sheet, O Dia, bulletin, Rosales, Corvo) vs 9 Oct (Vallée 920, Schuessler) vs 30 Oct (Veja) |
| `cf-lins-excavator-time` | 06:30 (handwritten sheet) vs 06:20 (typed sheet, O Dia, bulletin, Vallée) |
| `cf-lins-excavator-occupants` | three (bulletin) vs four (sheet, Schuessler) vs three plus one inside (Creighton, Vallée) vs five (Rosales) |
| `cf-lins-excavator-object` | Karmann-Ghia body, transparent top (sheet) vs golden cigar a foot off the ground (O Dia via Creighton) |
| `cf-lins-gallo-date-direction` | 28 Aug, west to east, swaying saucer with a roar (sheet) vs 27 Aug, north to south, chequered disc with spurs and a "rom-rom" sound (press via Rimes) |

## 8. Source register

### Verified (read on the image)

The Lins case sheets `doc-sioani-1968-08-25-lins-ci-006`, `doc-sioani-1968-08-28-lins-ci-005`, `doc-sioani-1968-10-02-lins-ci-009`, `doc-sioani-1968-10-03-lins-ci-012`, `doc-sioani-1968-10-06-lins-ci-013`, `doc-sioani-1968-10-07-lins-ci-010`, `doc-sioani-1968-10-12-lins-ci-011`, `doc-sioani-1968-lins-ci-019`, `doc-sioani-1968-lins-ci-021`, `doc-sioani-1969-01-26-lins-ci-026`, `doc-sioani-1969-02-04-lins-ci-025`, `doc-sioani-1969-03-14-lins-ci-032`, `doc-sioani-1969-03-16-lins-ci-031`, `doc-sioani-1969-lins-bauru-americana-ci-064-067`; `doc-tbv-brazil-1968-envelope-06`, `doc-cioani-1968-09-26-caso-006-lins`, `doc-cioani-1968-10-13-caso-013-lins`, `doc-press-1968-discos-continuam-rondando-lins`, `doc-fab-1969-sioani-boletim-1`, `doc-fab-1969-sioani-boletim-arx-0059`; pages checked: `doc-schramm-2016-fab-objetos-aereos`, `doc-schramm-2023-estranhos-dominios`.

### OCR or transcription (verified_ocr)

`doc-arx-0280`, `doc-fsr-1969-01-rimes-another-hospital-visited`, `doc-fsr-1969-01-creighton-confrontation-at-lins`, `doc-fsr-1969-07-rimes-clemente-ferreira-sanatorium-ufo`, `doc-fsr-1969-03-rimes-baleia-entities-seen-again` (one paragraph), `doc-vallee-1969-magonia-918`, `doc-vallee-1969-magonia-920`.

### Quoted elsewhere (secondary_only)

`doc-odia-1968-10-05-lins-excavator`, `doc-press-1968-09-14-lins-unspecified`, `doc-edicaonacional-1968-09-20-lins-gallo`, `doc-fab-2001-resumo-estatistico-ovnis`, `doc-rosales-humcat-1968`, `doc-official-ufo-1976-02-schuessler-lins`, `doc-corvo-2005-melhores-casos-ufologia-brasileira`, `doc-veja-30-anos-lins`.

### Located or sought, not read in full

Located: `doc-ufoscans-sioani-case-pages`, `doc-patrickgross-urecat-000083-lins`, `doc-revistaufo-2010-12-boaventura-aeronautica-pesquisou`, `doc-strangestrangestrange-lins-incident`, `doc-aordemdomisterio-2015-10-09-caso-lins`, `doc-vigilia-2024-07-30-caso-maria-cintra`, `doc-curiosidadesenigmaticas-caso-lins-1968`. Not found (known_unlocated): `doc-diariodanoite-1968-09-16-lins-meta-discos`, `doc-jb-1969-03-23-lins-dominada-aparicoes`, `doc-enigmasmisterios-2019-03-07-maria-cintra`, `doc-enigmasmisterios-2020-05-07-zani-radio-alvorada`, `doc-agorasp-2010-caso-lins`, `doc-solutudo-2022-01-21-13-ovnis-de-lins`.

No Project Blue Book record touches Lins, and no newspaper page on Lins is held in the archive's own press copies.

## 9. Timeline

The full timeline, with sources and their strength, is in the event record. In brief: 25 (or 27) August 1968, the sanatorium visitor; 27/28 August 06:45, the Vila Junqueira disc; September, Zani, Aragão and a Bauru sergeant visit and the 4th Battalion checks marks and patrols at night; 14, 16 and 20 September, press reports (unnamed paper, Diário da Noite, Edição Nacional); 26 September, the case-006 form and psychiatric form; 2 October 06:20, the excavator driver; 3-12 October, the trader's family; 5 October, O Dia; 6 October, the kitchen worker's globe; 7 October, the school balcony; 12 October, the watchman; 13 October, the case-013 form; late 1968, Rimes interviews the attendant at Guaiçara; January/February 1969, FSR 15/1; 26 January, the oval through binoculars; 4 February, the farm lights; 11 February to 6 March, the CI-064 to CI-067 cases; March, the first bulletin lists a Lins nucleus; 14 and 16 March, the industrialist's and the electrician's objects; 23 March, Jornal do Brasil; July/August, FSR 15/4; August, the second bulletin; then Vallée (1969), Official UFO (1976), the Air Force summary (2001), Corvo (2005), Revista UFO (2010), web retellings (2015-2024), the videos (2019, 2020) and Schramm (2023).

## 10. Claims ledger, drift and open questions

See `claims_ledger` and `narrative_drift` in the event record and the narrative's comparison table. The ledger holds five claims, each attributed: that SIOANI was created because of Lins (Jornal do Brasil 1969; Schramm cannot confirm it); that the authorities kept quiet about landings around Bauru and Lins (Rimes, FSR 15/2); that the visitor left a burned depression and samples went to São José dos Campos (web retellings only); that magnesium deposits made Lins a place of activity (the Pereira group, via Rimes); and that the driver was "abducted" (Corvo 2005). The largest drifts: "Umbaura" becomes "Rempaua"; 25 August becomes 27 August; a dome on a disc becomes a pear; footprints become a scorched depression; the driver's 2 October becomes 9 October and 30 October, and his four beings become five.

Seven open questions: `oq-lins-press-originals`, `oq-lins-case-009-file`, `oq-lins-samples`, `oq-lins-word-and-date`, `oq-lins-sioani-origin`, `oq-lins-skeptic-review`, `oq-lins-rimes-silence`.

## 11. Stubs opened from these sources

Rimes compares Lins with other hospital and sanatorium sites, and with an older Bauru case; each now has a stub: `evt-la-baleia-1967-09-14` (La Baleia hospital, Belo Horizonte), `evt-botucatu-rubiao-junior-1968-07-01` (a landing in front of the Botucatu hospital), `evt-el-sauce-mendoza-1968` (El Sauce hospital, Mendoza, Argentina) and `evt-bauru-higgins-1947-07-23` (Bauru, 1947).
