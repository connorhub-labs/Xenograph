# Worked example: the Ubatuba magnesium fragments, Brazil, 1957 (the "Brazil magnesium")

> **Narrative:** the full account in event order, with how the story shifted, is in [brazil-magnesium-fragments-1957-narrative.md](brazil-magnesium-fragments-1957-narrative.md).

On 14 September 1957 the society columnist Ibrahim Sued printed in *O Globo* (Rio de Janeiro) an unsigned letter from a reader. A few days earlier, at midday, the writer and some friends fishing near Ubatuba (São Paulo state) had seen a disc come towards the beach very fast, rise sharply and burst into burning pieces. They picked up small, very light fragments near the beach, and he enclosed some. Olavo Fontes, a Rio physician who represented the US group APRO, took three grey pieces. A Brazilian government laboratory found magnesium and "no other metallic element", which Fontes reported as absolutely pure magnesium, probably not made on Earth. For sixty years the remaining pieces went from laboratory to laboratory: a US national laboratory (1958), Dow (1961), the Air Force-funded Colorado project (1968), APRO's metallurgists (1969-70), MIT, Caltech, NASA and Sturrock's laboratories (1976-97), and two commercial isotope laboratories (2017-18). In 2024 Oak Ridge plotted a "Brazilian specimen" in the magnesium isotope figure of its report on AARO's metal specimen. The event exercises:

- a single **unsigned** primary account whose writer was never found, with a competing claim that the material dates from a **1933-34** bolide;
- a chain of **laboratory results that disagree** because they were made on different pieces, with different instruments and detection limits ("absolutely pure" in 1957; impurities at 0.01-0.1 % in 1958; strontium at 500 ppm in 1968);
- a **disputed number in an official file**: the 1968 magnesium-26 abundance (14.3 % in the laboratory report, "essentially the same as terrestrial (11.2 %)" in Craig's letter, 23.1 % in Sparks's recalculation);
- **opposed readings of the same metallography** (an unworked casting, "doubtful" as part of a fabricated object, for the Colorado project and Dow; directionally solidified castings, a technique they said was not studied in 1957, for APRO's consultants);
- ordinary identifications that answer the extraordinary one and each other (pyrotechnic magnesium; weld metal from a plane or satellite; a failed Soviet launch), and isotope results from 1976 to 2018 that found terrestrial ratios.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/1957/brazil-magnesium-fragments.yaml`, `evt-brazil-magnesium-fragments`). Where the two disagree, the records win. The event was a stub referenced by the AARO/ORNL release (`evt-aaro-ornl-specimen-release-2024-07-11`) and the 1968 House symposium (`evt-house-ufo-symposium-1968-07-29`); it keeps its ID and those references, and has moved from `data/events/undated/` to `data/events/1957/`. The Condon report release (`evt-condon-report-release-1969-01`) now links its Case 4 here. Local time in São Paulo state in 1957 was UTC-3.

<!-- xenograph:counts evt-brazil-magnesium-fragments -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 1 | 0 Project Blue Book, 1 from other documents |
| Documents | 41 | 23 verified, 14 verified_ocr, 3 secondary_only, 1 located |
| People | 32 | 31 named (public role or publicly tied to the case), 1 groups, 0 pseudonymous individuals |
| Analyses | 18 | 16 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 8 | 5 open, 3 resolved_by_primary |
| Open questions | 7 |  |
| Timeline entries | 41 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The core is the letter of September 1957 and what was done with the fragments it came with. There is one report: no other account of the observation exists. Everything after that is analysis of pieces of metal, so most of this event is documents and analyses. Later retellings (1960-2022) are members where they argue about these fragments. The ORNL 2024 synopsis is a member only because it plots a "Brazilian specimen"; its own analysis (`ana-ornl-2024-07-synopsis`) is about AARO's specimen and stays with `evt-aaro-ornl-specimen-release-2024-07-11`.

A second, older event is put forward as the material's possible source: Pierre Kaufmann's report of a bright object that crossed Ubatuba at night in 1933 or 1934 and exploded near Ilha Anchieta, with a hearsay story of a very light stone caught in a fishing net there. It is compiled as its own event, `evt-ubatuba-bolide-1933-34` ([write-up](ubatuba-bolide-1933-34.md)); the 1985 abstract placed the fall "at a nearby beach", the 2004 paper near the island (`cf-ubatuba-bolide-place` on that event).

## 2. Reports

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-1957-09-ubatuba-oglobo-letter` | "alguns dias atrás", midday, before 14 Sept 1957 (**conflicting** with 1933 or 1934: `cf-ubatuba-date`) | near Ubatuba, on a beach, fishing (beach not named) | A disc approaches the beach very fast, seems about to hit the water, rises rapidly and explodes in flames into thousands of pieces, very bright; most fall in the sea, small light pieces near the beach | `doc-oglobo-1957-09-14-sued-column` (p. 4; read in Sturrock's transcription) |

The witnesses are the group `group:ubatuba-1957-fishing-party` (the writer and "several friends"; no number). The letter is signed illegibly. Fontes and the journalist João Martins searched the beaches and found only a fisherman who remembered visitors from an inland town showing grey pieces (Lorenzen 1966; Scornaux 1976). Sued's appeal in 1985 brought no answer (Sturrock 2001). A new motion term, `explosion_reported`, was added to `schema/vocab/motion.yaml` for this report.

## 3. People

Named in public or professional roles: the columnist Ibrahim Sued (`person:ibrahim-sued`); Olavo T. Fontes (`person:olavo-fontes`, died 9 May 1968); the Brazilian chemists Luisa Maria A. Barbosa (`person:luisa-maria-barbosa`), Elson Teixeira (`person:elson-teixeira`) and the crystallographer Elysiario Tavora Filho (`person:elysiario-tavora-filho`); APRO's Coral and Jim Lorenzen (`person:coral-lorenzen`, `person:leslie-lorenzen`); Maj. Lawrence J. Tacker, USAF (`person:lawrence-tacker`); R. S. Busk of Dow (`person:r-s-busk`); Roy Craig (`person:roy-craig`), Maynard J. Pro of the IRS Alcohol and Tobacco Tax laboratory (`person:maynard-pro`), Frederic B. Jueneman (`person:frederic-jueneman`) and Edward Condon (`person:edward-condon`); James Harder and Robert Baker at the 1968 symposium; Walter W. Walker and Robert W. Johnson, APRO's metallurgists; Jacques Scornaux and Michel Bourron (*Lumières dans la Nuit*); Harold Lebelson and Robert Ogilvie (MIT); Peter Sturrock and Pierre Kaufmann; Michael Swords, Paul Hill, Brad Sparks, Robert Powell, Mark Rodeghier and Phyllis Budinger; Richard Hall (NICAP), to whom Fontes wrote in 1958.

The letter-writer and his friends are not named because no source names them.

## 4. Documents and how they were read

The key primary documents were read on page images: the Brazilian laboratory bulletin of 24 September 1957 (`doc-dnpm-1957-09-24-boletim-15001`), Busk's Dow letter of 15 December 1961 (`doc-dow-1961-12-15-busk-letter`), page 1 of Craig's letter of 5 March 1968 (`doc-craig-1968-03-05-letter-lorenzens`), the magnesium-26 page of the IRS laboratory report of 27 February 1968 (`doc-nolat-1968-02-27-ubatuba-naa`), the first and last pages of the Dow microprobe report of May 1968 (`doc-colorado-1968-05-ubatuba-microprobe`), the first page of the 1958 national laboratory report (`doc-natlab-1958-09-magnesium-sample-report`) and pp. 3 and 5 of Bourron's 1978 article. These copies come from NICAP's Ubatuba PDFs (some stamped by the American Philosophical Society Library, which holds Condon's papers). The other pages of those PDFs were read in a delegated pass and not all rechecked; each document's `availability.notes` says which.

The column itself was read in Peter Sturrock's Portuguese transcription (2001, Appendix 1). The clipping on the NICAP scan has no masthead or date. Fontes's report was read in full from a web transcription of the 1966 printing, and in part on the 1957 typescript. The APRO Bulletins (1957-70) were read in the Internet Archive's OCR text. The 1957-59 issues were searched and do not mention the case; the first APRO story is March 1960. Sturrock 2001 was read in full; Powell et al. 2022 from a full-text extraction. Read only through others' quotations: Sturrock's 1984 abstract (Kaufmann's statements), Sparks 2019 and Sued's 1985 column. Kaufmann and Sturrock 2004 was read in full from an archived copy of the journal PDF; its 1930s material is recorded on `evt-ubatuba-bolide-1933-34`, and its 1957 material (pp. 286-289) is not yet abstracted here (`oq-ubatuba-kaufmann-2004`). Not read at all: Lorenzen 1962, and pp. 11 onward of Walker and Johnson 1992.

## 5. Analyses

| Analysis | Author, date | Reading | Responds to |
|---|---|---|---|
| `ana-fontes-1957-ubatuba-magnesium` | Olavo Fontes, 1957 | Absolutely pure magnesium (two spectrograms), density 1.866; origin highly probably extraterrestrial. Notes that he can vouch only for the samples | |
| `ana-natlab-1958-magnesium-sample` | US national laboratory, Sept 1958 | Al, Fe, Si 0.01-0.1 %; chemically but not spectrographically pure; unworked casting; density about 1.7513; a puzzle only if the story holds | Fontes (partly agrees) |
| `ana-apro-1960-physical-evidence` | APRO, Mar 1960 | The object was made of 100 % magnesium; APRO rests its case | Fontes (agrees) |
| `ana-dow-1961-busk-high-purity` | R. S. Busk (Dow), Dec 1961 | A very good sample of high-purity magnesium; calcium rather high; many samples as clean | |
| `ana-harder-1968-ubatuba-magnesium` | James Harder, Jul 1968 | The one well-authenticated physical finding, of extraordinary purity; yet such magnesium is made on Earth | Fontes (partly agrees) |
| `ana-craig-1968-condon-case-4` | Roy Craig (Condon report), Oct 1968 | Less pure than Dow's sublimed magnesium; strontium added on purpose; not worked after solidifying; Mg-26 not significantly different; reveals nothing about origin | Fontes, APRO 1960 (disagrees) |
| `ana-condon-1969-section-ii-magnesium` | Edward Condon, Oct 1968 | Much less pure than regular commercial metal of 1957 | Craig (agrees) |
| `ana-apro-1969-condon-critique` | APRO, Jan 1969 | Colorado tested the wrong piece; Dow's alloys held far more strontium | Craig (disagrees) |
| `ana-walker-johnson-1970-directional-solidification` | Walker and Johnson, 1969-70 (pub. 1992) | Directionally solidified castings; samples vary; Condon missed that purity was claimed for Sample 1 | Craig (disagrees) |
| `ana-apro-1970-ubatuba-award` | APRO, Sept 1970 | May be read as coming from a more advanced civilization; a very strong indication, no absolute proof | Walker and Johnson (agrees) |
| `ana-bourron-1978-pyrotechnic-magnesium` | Michel Bourron, Apr 1978 | An accident with pyrotechnic magnesium from a Brazilian test; 500 ppm Sr is no anomaly | Fontes (disagrees), Craig (partly agrees) |
| `ana-ogilvie-1979-weld-material` | Robert Ogilvie (MIT), 1979-82 | Weld material from a plane or satellite; later, a failed Soviet launch (secondary only) | |
| `ana-kaufmann-1984-local-inquiries` | Pierre Kaufmann, 1984 | No 1957 event but a DC-3 crash; a bolide in 1933 or 1934 (secondary only) | |
| `ana-swords-1992-ubatuba-introduction` | Michael Swords, 1992 | No clear identification either way; sets the 1930s story aside | Kaufmann (disagrees) |
| `ana-hill-1995-magnesium-26` | Paul Hill, 1995 | Possibly pure magnesium-26 (density) | Craig (disagrees) |
| `ana-sturrock-2001-brazil-magnesium` | Peter Sturrock, 2001 | No evidence of extraterrestrial origin; not as pure as 1950s magnesium; isotopes on the fractionation line; origin a mystery | Fontes, Ogilvie (disagrees), Craig (partly agrees) |
| `ana-sparks-2019-nolat-weight` | Brad Sparks, 2019 | The 1968 Mg-26 figure used the wrong sample weight: 23.1 % (secondary only) | Craig (disagrees) |
| `ana-powell-2022-ubatuba-isotopes` | Powell, Swords, Rodeghier, Budinger, 2022 | Magnesium isotopes terrestrial; trace elements inconclusive; 99.88 % Mg with Sr unexplained for 1957 | Craig, Fontes (disagrees), Sparks (partly agrees), Sturrock (agrees) |

No analysis is ranked above another. Each records what complicates it.

## 6. Context

No context facts. The sky and weather are irrelevant without a date, and no date closer than "a few days" before 14 September is known.

## 7. Conflicts

| ID | Field | Candidates | Status |
|---|---|---|---|
| `cf-ubatuba-date` | when the event happened | a few days before 14 Sept 1957 (letter); early September (Fontes); 1933 or 1934 (Kaufmann) | open |
| `cf-ubatuba-mg26` | 1968 magnesium-26 | 14.3 % +/- 0.7 % (lab report); "essentially the same as terrestrial (11.2 %)" (Craig); "did not differ significantly" (Condon); 23.1 % (Sparks) | open |
| `cf-ubatuba-density` | density | 1.866, Sample 1 (Fontes); about 1.7513, Sample 2 (1958 lab) | open |
| `cf-ubatuba-purity` | purity | no other metal / absolutely pure / 100.00 % (1957-58); 0.01-0.1 % impurities (1958); ~0.01 % (Dow 1961); Sr 500 ppm etc. (1968); hundreds to thousands of ppm, 99.88 % (1997-2022) | open |
| `cf-ubatuba-1958-lab` | which laboratory in 1958 | an unnamed AEC laboratory (Lorenzen; Walker and Johnson); Oak Ridge (Sturrock 1984; Powell 2022) | open |
| `cf-ubatuba-first-analysis-date` | first Brazilian test | 24 Sept 1957 (bulletin); November 1957 (Powell) | resolved by the bulletin |
| `cf-ubatuba-naa-place` | where the 1968 test was done | Washington, D.C. (lab report, Craig); "flown to California" (Harder) | resolved by the lab report |
| `cf-ubatuba-condon-comparison` | 1968 comparison sample | triply sublimed Dow magnesium (Case 4, lab report); regular commercial metal (Section II) | resolved by the lab report |

## 8. Source register

### Verified (read on the image or in clean text)

`doc-dnpm-1957-09-24-boletim-15001`, `doc-fontes-1957-especial-report` (delegated reading), `doc-natlab-1958-09-magnesium-sample-report` (p. 1 rechecked), `doc-dow-1961-12-15-busk-letter`, `doc-nolat-1968-02-27-ubatuba-naa` (p. 2 rechecked), `doc-craig-1968-03-05-letter-lorenzens` (p. 1 rechecked), `doc-colorado-1968-05-ubatuba-microprobe`, `doc-craig-1970-03-23-letter-sullivan` (delegated reading), `doc-ldln-1976-10-158-scornaux-ubatuba` (delegated reading), `doc-ldln-1978-04-174-bourron-ubatuba`, `doc-walker-johnson-1992-jufos-ubatuba` (pp. 1-10 read in a delegated pass), `doc-barrow-2000-nicap-ubatuba`, `doc-sturrock-2001-jse-brazil-magnesium`, `doc-gross-2002-ubatuba-page`, `doc-kaufmann-sturrock-2004-jse-ubatuba-events`, `doc-shg-fontes-papers-inventory`, `doc-condon-1968-scientific-study-ufos`, `doc-hssa-1968-07-29-symposium`, `doc-ornl-2024-07-synopsis-metallic-specimen`.

### OCR or transcription only (verified_ocr)

`doc-oglobo-1957-09-14-sued-column` (Sturrock's transcription), `doc-fontes-1957-11-30-ubatuba-report`, `doc-fontes-1958-03-15-letter-hall`, the APRO Bulletins (`doc-apro-1960-03-bulletin-physical-evidence`, `doc-apro-1960-05-bulletin-physical-evidence-story`, `doc-apro-1968-05-bulletin-fontes-death`, `doc-apro-1969-01-bulletin-condon-critique`, `doc-apro-1970-07-bulletin-ubatuba-structure`, `doc-apro-1970-09-bulletin-award`), `doc-apro-1970-09-19-press-release`, `doc-lorenzen-1966-10-flying-saucers-startling-evidence`, `doc-walker-1980-encyclopedia-ubatuba`, `doc-swords-1992-jufos-ubatuba-introduction`, `doc-hill-1995-unconventional-flying-objects`, `doc-powell-2022-jse-ubatuba-isotopes`.

### Quoted elsewhere (secondary_only)

`doc-omni-1979-11-lebelson-ufo-update`, `doc-sturrock-1985-explorer-abstract`, `doc-oglobo-1985-08-21-sued-request`, `doc-sparks-2019-clark-encyclopedia-ubatuba`.

### Located or sought, not read

`doc-lorenzen-1962-great-flying-saucer-book`. Newspaper leads not yet in the records: UPI, 22 March 1960; *O Cruzeiro* and *Visão*, 1960; *Arizona Daily Star*, *Tucson Citizen*, *Phoenix Gazette* and *Arizona Daily Wildcat* after 19 September 1970; *Industrial Research*, June 1968.

## 9. Timeline (UTC-3 for 1957)

The full timeline (41 entries, 1957-2024) is in the event record. Its spine: the letter (a few days before 14 Sept 1957) and column (14 Sept); the Brazilian bulletin (24 Sept), Teixeira (24 Oct), the Army sample (4 Nov) and Fontes's report (30 Nov 1957); the national laboratory (Sept 1958); APRO's first story and its offer to the Air Force (March-May 1960); Dow (Dec 1961); the IRS laboratory (5-27 Feb 1968), Craig's letter (5 Mar), Dow's microprobe (20 May) and the Condon report (dated 31 Oct 1968); APRO's critique (1969) and award (19 Sept 1970); LDLN (1976, 1978); OMNI (1979); Caltech (1976), NASA JSC (1981); Kaufmann's statements (1984-85); the transfer to Sturrock (1987); JUFOS (1992); Sturrock's analyses (1997) and paper (2001); the commercial isotope tests (2017-18) and Powell et al. (2022); ORNL's figure (July 2024).

## 10. Claims ledger and drift

The ledger in the record holds six claims: that a disc exploded near Ubatuba in 1957; that the metal was 100 % pure; that it has an unusual magnesium-26 content; that it is a directionally solidified casting unknown in 1957; that its strontium shows deliberate alloying of a kind Dow had made; and that an Air Force laboratory burned a sample. The drift table has nine rows. The main shifts: "a few days ago" became "early September" and, in one account, 1933-34; "rose rapidly" became "a sharp turn upward"; pieces picked up near the beach became burning fragments quenched in shallow water; grey became "white metal"; "no other metallic element" became "100 %"; Washington became "California"; triply sublimed became "regular commercial"; 14.3 % became 11.2 % and then 23.1 %.

## 11. What this example adds to the design

- A physical-specimen case with a **single anonymous source**: the report is thin and the weight of the event sits in analyses, each tied to a particular piece and laboratory.
- **Different samples, one claim.** Conflicts such as purity and density are recorded as conflicts with their candidates, and the notes say which piece each laboratory had. Nothing is picked.
- An official file's **unpublished number** (the 1968 Mg-26 figure) disagrees with the official report's wording. The record keeps the laboratory value, the investigator's letter and the report side by side.
- A new motion term, `explosion_reported`.
