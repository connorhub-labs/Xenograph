# Worked example: Magenta, Italy, 1933

> **Narrative:** the full account in source order, with how the story shifted, is in [magenta-1933-narrative.md](magenta-1933-narrative.md).

A story that an object of unknown origin came down in northern Italy in 1933 and was taken by Mussolini's government. The story is known only from anonymous papers that came to light in 1996 and from what was later written about them. It is compiled here because it tests parts of the design that sighting cases do not:

- there is no 1933 witness and no 1933 account of a sighting. The "primary" layer is a set of papers whose provenance is disputed, so it is recorded as a document of disputed origin, not as an official record;
- the place, which is now the case's name, does not appear in any 1933 page read. The record follows it through every later retelling;
- the story runs from Italian ufology (2000) through an American family story (2010) to a US whistleblower's interviews (2023). Each step added details, and each is attributed;
- a congressional hearing that cites the case (`evt-house-oversight-uap-hearing-2023`) links here. This record was promoted from that hearing's stub.

> **Records are authoritative.** This is the readable companion to the records in `data/` (event snapshot: `data/events/1933/magenta-1933.yaml`, `evt-magenta-1933`). Where the two disagree, the records win.

<!-- xenograph:counts evt-magenta-1933 -->
| Kind | Count | Breakdown |
|---|---|---|
| Reports | 1 | 0 Project Blue Book, 1 from other documents |
| Documents | 40 | 27 verified, 6 known_unlocated, 4 secondary_only, 2 located, 1 sought |
| People | 17 | 16 named (public role or publicly tied to the case), 0 groups, 1 pseudonymous individuals |
| Analyses | 16 | 15 different authors |
| Links | 0 |  |
| Context facts | 0 |  |
| Conflicts | 10 | 10 open |
| Open questions | 8 |  |
| Timeline entries | 29 |  |

_Generated from the records by `python build/tidy.py`; do not edit by hand._
<!-- /xenograph:counts -->

## 1. Scope

The event is the reported landing or crash of 13 June 1933 (other sources give other days; see `cf-mg33-date`). It covers the papers said to document it and every telling of the story through 2026. The 1936 Mestre/Venice letter from the same papers has its own stub, `evt-mestre-venice-1936`. The record draws on it only where the forensic test of that letter is cited as proof for 1933.

## 2. Report

| Report | When | Where | What | Main source |
|---|---|---|---|---|
| `rpt-1933-06-13-magenta` | **conflicting**: 13 Jun / 11 Jun / 11 Apr 1933 / "1933" | **conflicting**: not named / Lombardy / Milan / Vergiate / Magenta | A "presumed landing" of an unknown aeromobile (telegram forms). Later tellings describe a crash, a cylinder, a saucer or a bell, and two occupants | `doc-misterx-papers-rs33`; later accounts |

No witness is identified anywhere. The anonymous sender of the papers is `anon:magenta-1933-mister-x`.

## 3. People

The people named are those publicly tied to the story and the authors of analyses:

- the ufologists who published the papers: `person:roberto-pinotti`, `person:alfredo-lissoni`, `person:vladimiro-bibolotti`;
- the forensic consultant, `person:antonio-garavaglia`;
- the FSR editor, `person:gordon-creighton`;
- the critics: `person:giuseppe-stilo` and `person:massimiliano-grandi` (CISU), `person:pepijn-van-erp`, `person:kevin-randle`, `person:brian-dunning` and `person:douglas-dean-johnson`;
- the archivist Grandi consulted, `person:paola-carucci`;
- `person:william-p-brophy`, `person:david-grusch` and `person:guglielmo-giovanelli-marconi`;
- the Vatican archive official `person:marco-grilli`, who carries an `agency` value.

The workers hurt by lightning in 1933 are not named.

## 4. Documents and how they were read

- **Read on the image:**
  - the anonymous papers (`doc-misterx-papers-rs33`), from photocopies posted to the Internet Archive in 2023. The note, the cover letter, two telegram forms and the sketch sheet were read on page images; the rest through OCR;
  - the two 1933 lightning items (`doc-azione-1933-06-30-muratori-fulmine`, `doc-domenicacorriere-1933-07-09-fulmine`). Their dates come from the uploader's file name and a handwritten note, not from mastheads;
  - Garavaglia's ten-page report (`doc-garavaglia-2000-03-15-perizia`).
- **Read as text:**
  - La Repubblica 2000 (`doc-repubblica-2000-04-11-mussolini-ufo`, via the Wayback Machine);
  - Lissoni's FSR article (`doc-lissoni-2001-fsr-new-documents`, a web reproduction);
  - Stilo 2003 and Grandi 2004 (CISU English translations);
  - La Stampa and Il Fatto 2017; Pinotti 2020; Il Messaggero 2023; van Erp, Randle, Johnson and Skeptoid; CNS 2024; Oggi 2024;
  - the NewsNation article in the hearing record (`doc-newsnation-2023-06-11-grusch-interview`, p. 5 of the PDF).
- **Read through a Sonnet reader** (details that changed a record were rechecked): Nieuwe Revu, OggiScienza, Vice, La Prealpina 2024, UFO Feed 2026, and Metabunk page 1.
- **Known only second-hand** (`secondary_only`):
  - Brophy's 2003 letter and 2010 talk (via Johnson);
  - Grusch's Le Parisien interview (via van Erp's translation);
  - the NewsNation broadcast (via Skeptoid's transcript).
- **Not read** (`known_unlocated` / `located` / `sought`):
  - the Stefani dispatch;
  - Corriere della Sera, 15 Jun 1933; Cronaca Prealpina, 20 Jun 1933;
  - the Milan prefecture folders;
  - Telarico's 1999 article; UFO Notiziario nos. 10-11; the 2001 book;
  - the Tg3 broadcast.

## 5. Analyses

| Analysis | Author | Stance |
|---|---|---|
| `ana-pinotti-2000-gabinetto-rs33` | Pinotti | Landing in Lombardy; RS/33 under Marconi |
| `ana-garavaglia-2000-ink-test` | Garavaglia | The 1936 sheet can be considered original |
| `ana-creighton-2001-fsr` | Creighton | Agrees with Pinotti |
| `ana-stilo-2003-fascisti-su-marte` | Stilo | Disagrees (provenance, method) |
| `ana-grandi-2004-archivist` | Grandi | Disagrees (archival marks); notes forgery not shown |
| `ana-brophy-2010-nordic-crash` | Brophy | Nordic crash at Magenta; Pope told Roosevelt |
| `ana-pinotti-2020-ufo-files-mussolini` | Pinotti | Revises 2000: near Magenta, to the US in 1945 |
| `ana-vanerp-2023-mussolinis-ufo` | van Erp | Disagrees; traces details to Brophy |
| `ana-grusch-2023-magenta-recovery` | Grusch | Magenta 1933, partially intact |
| `ana-cun-2023-06-13-anniversary-note` | Pinotti and Bibolotti | Agrees with Grusch |
| `ana-randle-2023-italian-crash` | Randle | Disagrees |
| `ana-dunning-2023-mussolinis-aliens` | Dunning | Disagrees; traces the growth |
| `ana-giovanelli-marconi-2024-rs33` | Giovanelli Marconi | Agrees that RS/33 existed |
| `ana-vatican-archive-2024-no-document` | Grilli (Vatican archive) | No such document |
| `ana-ufofeed-2026-what-documents-establish` | UFO Feed | Neither forgery nor authenticity shown |
| `ana-xenograph-2026-magenta-place` | compilers | No 1933 source read names Magenta |

They are listed by date, not ranked.

## 6. Conflicts

`cf-mg33-date`, `cf-mg33-place`, `cf-mg33-landing-or-crash`, `cf-mg33-shape`, `cf-mg33-occupants`, `cf-mg33-us-transfer`, `cf-mg33-pope`, `cf-mg33-ddc-date`, `cf-mg33-rs33-head` and `cf-mg33-forensic-scope`, all open. Each has its candidates and a "Lean / Next" line in the event record.

## 7. Open questions

`oq-mg33-stefani`, `oq-mg33-prealpina`, `oq-mg33-asmi`, `oq-mg33-originals`, `oq-mg33-first-magenta`, `oq-mg33-telarico`, `oq-mg33-metabunk` and `oq-mg33-ddc-issue`.

## 8. Narrative drift (summary)

| Topic | Earliest | Later |
|---|---|---|
| Place | Not named (forms); Lombardy (2000); "not known where" (2001) | Milan (2003); Magenta (2010 onward); Vergiate (2017) |
| Date | 13 June 1933 | 11 June (2003); 11 April (2020); "the 1930s" (2023) |
| Shape | Not described | Cylinder (2017); saucer (2020); bell (2023-24) |
| Occupants | None mentioned | Nordic beings (2010); two bodies (2017); none recalled (Grusch, Nov 2023) |
| Vatican | The papers exclude "the Pontifical University" | Pius XI (2010); Pius XII (2023) |
| Lightning item | Five cyclists, 1933 | Five pedestrians, 1937, read as a cover story |
| Forensic test | One 1936 sheet | "The documents" authentic |
