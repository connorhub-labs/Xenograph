# Worked example: Varginha, Minas Gerais, Brazil, January 1996

> **Narrative:** the full account in event order, with how the stories shifted, is in [varginha-1996-narrative.md](varginha-1996-narrative.md).

On the afternoon of Saturday 20 January 1996 three young women in Varginha, a coffee town in southern Minas Gerais, said they saw a small crouching figure on a vacant lot. They described oily brown skin, large red eyes and three bumps on its head, and they ran. Within weeks two local ufologists, Ubirajara Rodrigues and Vitório Pacaccini, said unnamed military and civilian informants had told them more. In their account firemen netted one creature that morning and the Military Police caught another that night. One passed through two hospitals, and Army trucks from the Escola de Sargentos das Armas (EsSA) in Três Corações took it to Campinas. The Army, the fire brigade, the Military Police and the hospitals denied all of it. An EsSA internal inquiry (sindicância, May 1996) found that the soldiers named took part in no transport, and that the trucks went to a Varginha dealer for wheel alignment. A formal Army inquiry, IPM 18/97, was opened in 1997 over the ufologists' book. It found no crime and called the book fiction. It adopted the Varginha Military Police commander's proposal that the women had seen a local man with an intellectual disability. Military justice closed the inquiry in July 1997, and the Superior Tribunal Militar released it in January 2026. Later tellings added a crash on 13 January, a doctor's sighting of a living patient and a US role. In 2026 US Representatives raised the case with the FBI and the CIA, and the first investigator, Rodrigues, said he no longer believed in it.

The case exercises:

- an **official file released 29 years later** (two scanned volumes, read page by page from images), which holds the Army's whole paper trail: the May 1996 sindicância, gate logs, a purchase order and invoice, depositions, press clippings, the ufologists' website and book, and a photographic comparison;
- **minor witnesses** who were named and photographed by the press then and since, and are never named here;
- an identification hypothesis that **names a private, vulnerable person** (kept pseudonymous: `anon:varginha-1996-local-man`);
- **unnamed informants** behind every capture and transport claim, against named soldiers who each denied a part;
- a story that **grows for thirty years**: the number of creatures, an earlier crash, a policeman's death, the smell, the eyes, a hospital patient and a US transfer;
- a first investigator who **revises his own view** (`ana-rodrigues-2026-no-longer-believes`, stance `revises`).

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/1996/varginha-1996.yaml`, `evt-varginha-1996`). Where the two disagree, the records win. Times are Brasília summer time (UTC-2) unless stated. The event was a stub raised by the 9 June 2026 Capitol news conference (`evt-capitol-uap-press-2026-06-09`) and the 25 June 2026 forum (`evt-disclosure-forum-2026-06-25`); it keeps its ID and those references.

<!-- xenograph:counts evt-varginha-1996 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 6 | 0 Project Blue Book, 6 from other documents |
| Documents | 45 | 23 verified, 14 verified_ocr, 7 located, 1 known_unlocated |
| People | 41 | 35 named (public role or publicly tied to the case), 2 groups, 4 pseudonymous individuals |
| Analyses | 19 | 17 different authors |
| Links | 0 |  |
| Context facts | 1 | astronomy 1 |
| Conflicts | 14 | 14 open |
| Open questions | 7 |  |
| Timeline entries | 43 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is the young women's sighting of 20 January 1996, the capture and transport claims about 20-23 January, and the official answers. Those answers are the EsSA note of 8 May 1996, the sindicância of 10-21 May 1996, IPM 18/97 (January-April 1997) and its closure by military justice (June-July 1997). Earlier and later observations that the sources tie to the case are separate reports: a family's object on 13 January, a farm couple's object early on 20 January and an ultralight pilot's account of an object coming down on 13 January. The 2016-2026 retellings, the 2022 lawsuit, Fox's documentary, the January 2026 release and US hearings, Rep. Burlison's letters and Aldo Rebelo's statements are members because they argue about these events. Other sightings in the region in 1996 (a mechanic's roof and object in February; a creature near the zoo on 21 April; a truck driver's figure by the BR-265) appear only in documents' summaries and in the narrative; they are not separate reports.

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-1996-01-13-varginha-santana-family-object` | 13 Jan 1996 | over the Santana district | A family's unidentified object about 500 m up | `doc-em-1996-02-04-ufologos-de-todo-o-pais` |
| `rpt-1996-01-13-varginha-ultralight-pilot-object` | 13 Jan 1996 (first in the sources read in 2016) | near Varginha | A smoking cigar-shaped object comes down; soldiers at the site (Carlos de Sousa, 2016 and 2026) | `doc-ebc-2016-01-19-varginha-20-anos`, `doc-debrief-2026-01-30-varginha-capitol-hill` |
| `rpt-1996-01-20-varginha-farm-couple-object` | early hours of 20 Jan (01h30 in ufologists' accounts) | a farm by the Varginha-Três Corações road | Grey, submarine-shaped, minibus-sized object passes slowly about 5 m over a pasture, whitish smoke | `doc-istoe-1996-05-22-caso-et-varginha` (p. 124) |
| `rpt-1996-01-20-varginha-reported-captures` | about 10h30 and about 20h, 20 Jan (**conflicting**) | Jardim Andere | Ufologists say firemen netted a creature in the morning and police caught another at night; all agencies deny | `doc-em-1996-02-28-militar-confirma-captura`, `doc-essa-1997-ipm-18-97-varginha` |
| `rpt-1996-01-20-varginha-jardim-andere-creature` | afternoon of 20 Jan: 14h / 15h / 15h20 / 15h30 (**conflicting**) | a vacant lot, Jardim Andere (Santana in the first report) | Three young women see a small crouching figure with oily brown skin, red eyes and three bumps on its head; they run | `doc-em-1996-02-02-ufologo-ouve-depoimentos`, `doc-istoe-1996-05-22-caso-et-varginha` |
| `rpt-1996-01-22-varginha-reported-hospital-and-convoy` | 21-23 Jan (**conflicting** times) | Regional and Humanitas hospitals; EsSA; Campinas | Ufologists say a creature went through two hospitals and three EsSA trucks took it to Campinas; a neurosurgeon in 2026 says he saw a living patient | `doc-em-1996-05-08-operacao-secreta`, `doc-debrief-2026-01-30-varginha-capitol-hill` |

## 3. People

**Witnesses.** The adult witness, Kátia Andrade Xavier (`person:katia-andrade-xavier`), is named. She was named, photographed and interviewed from February 1996 and has spoken publicly under her name since. The two sisters were minors in 1996. They are `witness:varginha-1996-older-sister` and `witness:varginha-1996-younger-sister`, `minor: true`, never named, though nearly every source names them. Their mother is `anon:varginha-1996-sisters-mother`. The farm couple are a pseudonymous group, as are the enlisted soldiers the ufologists named (`group:essa-1996-enlisted-named-by-ufologists`). The local man the 1997 inquiry proposed the women had seen is `anon:varginha-1996-local-man`, referred to by role. His full name appears in 2026 press and is not used. No street or house number is recorded; the case file and the ufologists' chronology give several.

**Named in their roles.** These are:
- EsSA commanders Gen. Sérgio Pedro Coelho Lima and Gen. Marco Antônio Tilscher Saraiva;
- sindicante Col. René Jairo Fagundes and IPM encarregado Lt. Col. Lúcio Carlos Finholdt Pereira;
- the officers the ufologists named, who each denied a part: Lt. Col. Olímpio Vanderlei Santos, Maj. Edson Henrique Ramires and Lt. Márcio Luiz Passos Tibério;
- Army spokesman Col. Luiz Cesário da Silveira Leite;
- fire-brigade Capt. Pedro Alvarenga and Maj. José Francisco Maciel Dias Ferreira;
- Varginha PM commander Lt. Col. Maurício Antônio Santos;
- Regional hospital administrator Adílson Usier Leite;
- military prosecutor Antonio Antero dos Santos and judge Telma Queiroz (name per Migalhas).

Military policeman Marco Eli Chereze (died 15 February 1996) is named, as the press has named him since January 1997.

**Investigators and commentators.** Ubirajara Franco Rodrigues, Vitório Pacaccini and Maxs Portes, Claudeir Covo, Marco Antonio Petit, Edison Boaventura Jr., Cláudio Suenaga, Brian Dunning, James Fox, Italo Venturelli, Armando Fortunato, Carlos de Sousa and Aldo Rebelo. Already in the archive: Eric Burlison, Tim Burchett, Anna Paulina Luna, Leslie Kean, John E. Mack and Bob Pratt.

## 4. Documents and how they were read

- **Read on page images (read in a delegated pass; key pages rechecked)** (`verified_ocr`):
  - IPM 18/97, both volumes (`doc-essa-1997-ipm-18-97-varginha`): 208 + 157 scanned images, no text layer. They were rendered to images and read page by page in a Sonnet reading pass, whose notes are kept with the evidence. On the image I rechecked the IstoÉ cover story (vol. 1, fls. 050-054), the sindicância's finding (fl. 072) and the identification passage of the inquiry report (vol. 2, fl. 334).
  - Through this file: IstoÉ nº 1390 (`doc-istoe-1996-05-22-caso-et-varginha`) and the photocopy of the book (`doc-pacaccini-portes-1996-incidente-em-varginha`, poor, rotated, partly legible).
  - Also through this file: many 1996-1997 regional clippings (Sul de Minas, Correio do Sul, Folha do Sul, Gazeta de Varginha, Jornal dos Lagos, Jornal da Cidade, Notícias Populares, Planeta), cited by folio rather than as separate documents.
- **Read as text** (`verified`):
  - the prosecutor's request and the judge's decision (text layer);
  - the 2022 Santa Catarina sentence;
  - the Christian Science Monitor (July 1996);
  - EBC (2016), Skeptoid #853 (2022) and The Debrief (2026);
  - Estado de Minas, Migalhas, CartaCapital and IstoÉ (January 2026);
  - Burlison's letters and press release, and the CIA FOIA response;
  - SpaceMoney, and the New York Post via a repost.
- **Re-typeset 1996 text** (`verified_ocr`): eleven Estado de Minas reports of February-May 1996, read from the paper's January 2026 reprint (`doc-em-2026-01-08-primeiras-reportagens`), not from the 1996 page images.
- **Located, not read:**
  - the Wall Street Journal (28 June 1996, paywall);
  - the TV Alterosa report (video);
  - Moment of Contact and the Globo series (streaming);
  - IstoÉ's later 'história oficial' piece (404 and archive rate limit);
  - the Michels interview (video);
  - the FAB files in the Arquivo Nacional: three press-cutting dossiers on the 1996 case were identified in the fundo's listing (`doc-istoe-1996-varginha-cutting-arx-0443`, `doc-estadodeminas-1996-07-varginha-cutting-arx-0451`, `doc-magazine-1996-varginha-dossie-arx-0462`) and read on the page images, with no Air Force or Army annotation; a 1971 informant's report on an object over the same town is a fourth Varginha item (`doc-fab-1971-informe-018-comzae-2-varginha`); the files download without login.
- **Known only from mention:** the Metrópoles interview of 12 June 2026 (`known_unlocated`).

Local evidence copies are kept (not published); records hold pointers only.

**Source mix** (official / press / UFO-research and proponent / skeptic / academic). Official: the Army's inquiry file (IPM 18/97), the closing decisions and later US letters; the Air Force files were not searched. Press: Brazilian and foreign coverage of 1996 and 2016-2026, with the 1996 Estado de Minas reports read from a reprint. UFO-research and proponent: Rodrigues, Covo and the Pacaccini-Portes book (mostly through copies in the Army file), Petit and Fox; no UFO-group periodical was read directly, and the films were not watched. Skeptic: Dunning. Academic: thin, with only Suenaga's 1996 newspaper commentary on rumour.

## 5. Analyses

| Analysis | Author, year | Reading | Responds to |
|---|---|---|---|
| `ana-rodrigues-1996-two-creatures-captured` | Rodrigues, 1996 | Two creatures; one netted by firemen and handed to the Army | |
| `ana-coelho-lima-1996-05-nota-esclarecimento` | Gen. Coelho Lima (EsSA), May 1996 | The school had no relation with the events | disagrees with Rodrigues 1996 |
| `ana-fagundes-1996-sindicancia-essa` | Col. Fagundes (EsSA), May 1996 | Named soldiers in no transport; trucks to the dealer on 25-26 Jan | disagrees with Rodrigues 1996 |
| `ana-cesario-1996-army-spokesman` | Col. Cesário (Army), 1996 | No capture; the convoy took trucks for maintenance | disagrees with Rodrigues 1996 |
| `ana-usier-leite-1996-hospital-movement` | Usier Leite (Regional hospital), 1996 | A heart transplant and a body brought in; no non-human patient | disagrees with Rodrigues 1996 |
| `ana-suenaga-1996-rumour` | Suenaga, May 1996 | The story as a rumour in the sociological sense | |
| `ana-covo-1996-chronology` | Covo, Sept 1996 | Hour-by-hour: object, four creatures, captures, convoy to Unicamp | agrees with Rodrigues 1996; disagrees with the sindicância |
| `ana-pacaccini-portes-1996-incidente` | Pacaccini and Portes, 1996 | The book's capture-and-transport account | disagrees with Coelho Lima |
| `ana-mauricio-1997-local-man-hypothesis` | Lt. Col. Maurício (PM), Mar 1997 | The women may have seen a local man in rain and poor light | disagrees with the book |
| `ana-finholdt-pereira-1997-ipm-relatorio` | Lt. Col. Finholdt Pereira (IPM), Apr 1997 | The book is fiction; probably the local man; trucks on routine errands; no crime | disagrees with the book; agrees with Maurício and the sindicância |
| `ana-antero-dos-santos-1997-mpm-arquivamento` | Military prosecutor, Jun 1997 | Story untrue; no crime; close the file | agrees with the IPM report |
| `ana-queiroz-1997-cjm-arquivamento` | Military judge, Jul 1997 | Closed; sensationalist, no crime | agrees with the prosecutor |
| `ana-petit-2016-varginha-cover-up` | Petit, 2016/2026 | The women knew the man; the Army's account is concealment | disagrees with the IPM report |
| `ana-dunning-2022-skeptoid-varginha` | Dunning, 2022 | Ordinary events grew into one story; the creature was the local man | agrees with the IPM report; disagrees with Petit |
| `ana-rodrigues-2026-no-longer-believes` | Rodrigues, 2026 | No material basis; investigators shaped the witnesses | revises Rodrigues 1996 |
| `ana-pacaccini-2026-girls-knew-local-man` | Pacaccini, 2026 | The girls knew the man | disagrees with the IPM report |
| `ana-fortunato-2026-chereze-infection` | Fortunato (with Janini), 2026 | The policeman's infection may be of non-terrestrial origin | disagrees with Maurício |
| `ana-fox-2026-varginha` | Fox, 2022-2026 | An object came down; beings captured and taken to the US | disagrees with the IPM report and Dunning |
| `ana-rebelo-2026-varginha-files` | Rebelo, 2026 | A serious military investigation, partly classified | |

Every analysis lists what complicates it. None is ranked.

## 6. Context

`ctx-astro-1996-01-20-varginha-sun` (Skyfield, DE421) gives the Sun on 20 January 1996 at Varginha, as `context/sky_varginha1996.py` computes it:
- sunrise 06:35 and sunset 19:49 Brasília summer time; civil twilight ends 20:14;
- at 15:30 the Sun was about 58 degrees up in the west.

The computed Sun position does not record cloud cover. The accounts that put the sighting in darkness (the inquiry's "darkened setting" simulation, the prosecutor's "night of storm", Skeptoid's "evening") are listed as candidates in `cf-varginha96-sighting-time` and `cf-varginha96-weather`. The weather itself is not documented in any record read (`oq-varginha96-weather`, `cf-varginha96-weather`).

## 7. Conflicts

| ID | About | Status |
|---|---|---|
| `cf-varginha96-sighting-time` | 14h vs about 15h vs 15h30 vs about 15h20 vs "evening"/"night" | open |
| `cf-varginha96-sighting-place` | Santana district (first report) vs Jardim Andere | open |
| `cf-varginha96-weather` | a sunny Saturday vs rain and wind (storm dated the 19th) vs a hailstorm at 17h vs a rainstorm during the sighting | open |
| `cf-varginha96-sister-ages` | 17/14 vs 16/14 vs 17/15 vs swapped in 2026 | open |
| `cf-varginha96-creature-size` | about 3 ft vs about 1.60 m vs "short" | open |
| `cf-varginha96-creature-count` | one vs two vs three or four | open |
| `cf-varginha96-truck-dates` | 25 Jan only vs 24-25 vs 25-26; first pair back 15:15 or 15:41; "seen on a weekend" | open |
| `cf-varginha96-hospital-explanation` | heart transplant and a body vs a student who died in custody vs equipment, an exhumation and short-statured parents vs a creature | open |
| `cf-varginha96-knew-local-man` | the women knew him (2016-2026) vs not stated in 1996 | open |
| `cf-varginha96-chereze` | not on duty vs caught a creature (17h30 or 20h); left vs right armpit; 22 vs 23 | open |
| `cf-varginha96-money-offers` | R$40,000 / R$10,000 vs R$50,000 vs no offer vs R$30,000 | open |
| `cf-varginha96-pacaccini-visit` | April 1996 with "professor Petri" vs February 1996 with Rodrigues | open |
| `cf-varginha96-ipm-size` | 339/341/342 folhas, folios to 357 vs 357 pages vs about 600 vs two volumes of about 300 | open |
| `cf-varginha96-rebelo` | "confirmed" vs no secrets revealed vs a partly classified investigation | open |

## 8. Source register

### Read in text or on the page (verified)

`doc-mpm-1997-06-18-pedido-arquivamento-ipm-18-97`, `doc-cjm-1997-07-04-decisao-arquivamento-ipm-18-97`, `doc-csmonitor-1996-07-22-et-with-horns`, `doc-jfsc-2022-06-30-sentenca-5036515`, `doc-ebc-2016-01-19-varginha-20-anos`, `doc-skeptoid-2022-10-11-episode-853`, `doc-cia-2025-01-10-foia-f-2023-00442`, `doc-cartacapital-2026-01-06-stm-divulga`, `doc-istoe-2026-01-06-stm-divulga`, `doc-migalhas-2026-01-07-et-varginha-caso-judicial`, `doc-em-2026-01-08-primeiras-reportagens`, `doc-em-2026-01-08-versao-oficial`, `doc-em-2026-01-09-como-a-midia-tratou`, `doc-debrief-2026-01-30-varginha-capitol-hill`, `doc-burlison-2026-05-01-fbi-letter-varginha`, `doc-burlison-2026-07-07-cia-letter-varginha`, `doc-burlison-2026-07-08-press-release-varginha`, `doc-spacemoney-2026-06-14-rebelo-nega-segredos`, `doc-nypost-2026-10-03-rebelo-release-files`, and the existing `doc-cspan-2026-06-09-captions`.

### OCR, read in a delegated pass images or re-typeset text (verified_ocr)

`doc-essa-1997-ipm-18-97-varginha`, `doc-istoe-1996-05-22-caso-et-varginha`, `doc-pacaccini-portes-1996-incidente-em-varginha`, and the eleven Estado de Minas reports: `doc-em-1996-02-02-ufologo-ouve-depoimentos`, `doc-em-1996-02-04-ufologos-de-todo-o-pais`, `doc-em-1996-02-16-desenhos-mostram-aparicao`, `doc-em-1996-02-27-muitos-misterios`, `doc-em-1996-02-28-militar-confirma-captura`, `doc-em-1996-03-10-ets-invadem-as-ruas`, `doc-em-1996-03-26-sob-o-dominio-dos-ovnis`, `doc-em-1996-03-29-ufologos-americanos`, `doc-em-1996-05-08-operacao-secreta`, `doc-em-1996-05-11-exercito-nega`, `doc-em-1996-05-14-segredos-do-et`.

### Located or known, not read

`doc-wsj-1996-06-28-stinky-extraterrestrials`, `doc-tvalterosa-1996-02-01-first-tv-report`, `doc-arquivonacional-fab-ovni-varginha-files`, `doc-istoe-2021-12-05-historia-oficial`, `doc-fox-2022-moment-of-contact`, `doc-globo-2026-01-misterio-de-varginha`, `doc-michels-2026-06-11-rebelo-interview` (located); `doc-metropoles-2026-06-12-rebelo-varginha` (known_unlocated).

## 9. Timeline (Brasília time)

The full timeline, with sources and their strength, is in the event record. In brief:
- **January 1996.** 13 Jan, a family's object over Santana (and, in later accounts, an object coming down). 20 Jan: the farm couple's object in the early hours; the morning capture the ufologists describe, about 10h30; the women's sighting in mid-afternoon; Covo's hailstorm about 17h; the evening capture they describe, about 20h. 21-22 Jan: hospital rumours and the Humanitas convoy the ufologists describe. 23 Jan: the EsSA purchase order for truck alignment, and the convoy to Campinas they describe. 24-26 Jan: dealer runs.
- **February-September 1996.** 1-2 Feb, the first TV and newspaper reports and the fire brigade's denial. 15 Feb, Chereze dies. 28 Feb, Rodrigues's first capture claim. 4-8 May, names announced and the EsSA note. 10-21 May, the sindicância. 22 May, IstoÉ's cover story. 31 May, Suenaga. July, the Christian Science Monitor. September, Covo's chronology.
- **November 1996 - July 1997.** November 1996, the book printed. January 1997, the anniversary claims about Chereze. 29 Jan 1997, the IPM ordered. 11 Mar, the local-man proposal. 11 Apr, the IPM report. 18 Apr, the solução. 18 Jun, the prosecutor's request. 4 Jul, the file closed.
- **2010-2026.** 2010, the FAB files go to the Arquivo Nacional. 2016, EBC. 2022, the lawsuit, Moment of Contact and Skeptoid. January 2025, the CIA's Glomar response. January 2026, the STM release, the Globo series and the Capitol Hill meeting and press conference. May-July 2026, Burlison's letters. June and October 2026, Rebelo.

## 10. Claims ledger and drift

See `claims_ledger` and `narrative_drift` in the event record and the narrative's comparison table. The largest drifts:
- one creature becomes two, then three or four, then "one alive and one dead";
- a family's object on 13 January becomes a crash with debris and, in 2026, an object shot down;
- Campinas becomes the United States;
- the mother's "terrible odour" becomes an ammonia smell given off by the creature;
- red eyes become "glowing";
- a policeman's death from a post-operative infection, not linked to the case in the 1996 press read, becomes from January 1997 a death from contact with the creature;
- the first investigator moves from certainty (1996) to disbelief (2026).

## 11. What this example adds to the design

- An Army inquiry released as a scanned case file and read on the image in a delegated pass, with the key passages rechecked. A whole case file is one document cited by volume and folio, and regional clippings inside it are cited by folio rather than made separate records.
- An identification that names a vulnerable private person, recorded as a pseudonymous `anon:` record referred to by role.
- Minors named everywhere in the sources, kept as `witness:` records with `minor: true`.
- A first investigator's own reversal, recorded as a `revises` analysis.
- Two new stubs for events the sources mention: `evt-operacao-prato-1977` and `evt-brazil-official-ufo-night-1986`.
