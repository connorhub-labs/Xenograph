# Xenograph — Primary-source playbook

Every claim in Xenograph should trace to a **primary source**: the document closest to the event (a police log, a case file, a same-day newspaper, a hearing transcript, the author's own book). Secondary accounts (encyclopedias, websites, podcasts, later books retelling the story) are leads for finding primary sources. They are never the final reference for a fact.

Finding primary sources is part of the project, not a prerequisite. A missing source is recorded as missing, with what's known about where it might be.

---

## 1. Availability status (every document record)

```yaml
availability:
  status: verified        # see table
  checked_by: <handle or model+version>
  checked_on: 2026-12-04
  access: open            # open | free_account | library | paywalled | archive_visit | unknown
  locations:              # every known copy, best first
    - {holder: govinfo.gov, url: ..., form: scan+text, pages: "5993-5994"}
  leads: []               # secondary sources that cite it (title, url, what they say about it)
  notes: ""
```

| Status | Meaning | Can a fact rest on it? |
|---|---|---|
| `verified` | We have read the primary document (scan or reliable transcription) and the cited passage says what we claim | Yes |
| `verified_ocr` | Read via machine OCR of a scan, or a third-party transcription or re-typeset reprint that hasn't been checked line by line against a legible image of the original; meaning is clear but exact wording isn't checked | Yes for the substance; check the image before quoting |
| `located` | We know exactly where it is (catalog entry, archive box, paywalled URL) but haven't read it | No. Fact stays `unverified` |
| `known_unlocated` | Secondary sources show it exists; no copy found yet | No |
| `sought` | We suspect it exists (e.g. "the sheriff would have logged this") | No |
| `secondary_only` | The only available account is secondary; flagged as such | Only as `origin: secondary` |

Every claim and field value inherits a `verification` value from the documents it cites: `verified`, `unverified` or `secondary_only`. AI agents and the query layer must surface this.

**Read in part.** A work read only in part is marked `depth: pages_checked` with `pages_read` saying which pages and how. Its status covers only those pages, nothing is inherited from the document as a whole, and each citation carries its own `verification` and `pages` (AGENTS.md section 3).

---

## 2. Hunt procedure (per claim)

1. **Find the claim's earliest attestation.** Follow the citation chain backward from whatever secondary source you have. Wikipedia footnotes, book endnotes and casebook site source lists are the usual starting point.
2. **Identify the document type.** This decides where to look (section 3).
3. **Search the holders for that type**, in the order given. Record every copy found, including inaccessible ones.
4. **Read the passage.** Check the claim against the document's actual wording. Note page/column/line.
5. **Record conflicts.** If the primary source differs from the secondary retelling, the primary wins for the fact, and the retelling's version is kept as a candidate with `origin: secondary` (or as a compiler analysis, if it's an interpretation).
6. **Record the result**, including failures, in the document's `availability` block. A failed hunt with a list of places checked is still useful work.
7. **Open a "source wanted" issue** for anything `located` or `known_unlocated` that needs someone with access (a library card, an archive visit, a paywall subscription).

---

## 3. Where to look, by document type

### US government

| Type | Look in (order) |
|---|---|
| Congressional hearings, reports | govinfo.gov (CHRG collection) → HathiTrust → Internet Archive → ProQuest Congressional (library) |
| Project Blue Book / Sign / Grudge files | NARA catalog (catalog.archives.gov, Record Group 341; microfilm T1206) → Fold3 (free account for some NARA content) → The Black Vault → Internet Archive mirrors |
| FOIA releases (CIA, FBI, NSA, DIA, AARO) | Agency reading rooms (CIA CREST, FBI Vault) → The Black Vault → MuckRock |
| Presidential / congressional papers | Presidential library digital collections (e.g. Ford Library) → NARA |
| Military unit histories, base records | NARA → AFHRA (Air Force Historical Research Agency) → DTIC |
| Scientific reports (Condon, etc.) | DTIC (apps.dtic.mil) → NTIS → HathiTrust |

### Local government / police

| Type | Look in |
|---|---|
| Sheriff / police logs, complaint reports | County archives → local historical society → university special collections (often deposited with a sheriff's or editor's papers) → FOIA/public-records request to the agency → reproductions in contemporary press |
| Civil defense records | County archives → state archives |

### Newspapers and magazines

| Type | Look in (order) |
|---|---|
| Local papers | Public-library digital archives (e.g. Ann Arbor District Library "Old News") → state digital newspaper programs → Chronicling America (pre-1964) → Google News Archive → newspapers.com / NewspaperArchive (paywalled) |
| National papers | TimesMachine (NYT), ProQuest Historical Newspapers (library) |
| Magazines (LIFE, Newsweek) | Google Books (LIFE is fully online) → Internet Archive → library databases |
| Wire stories | Search several local papers for the same date and wording; the earliest full-text copy wins |

### Books, papers, personal accounts

| Type | Look in |
|---|---|
| Books | Internet Archive Open Library (borrowable scans) → Google Books (search inside for page numbers) → HathiTrust → WorldCat (which libraries hold it) |
| Personal papers (Hynek, McDonald, etc.) | ArchiveGrid / WorldCat finding aids → university special collections (e.g. Hynek papers; McDonald papers at Univ. of Arizona) |
| Investigator files (NICAP, APRO, CUFOS) | CUFOS archives → NICAP site scans → researchers' digitization projects |

### Broadcast and oral history

| Type | Look in |
|---|---|
| TV / radio | Vanderbilt TV News Archive (post-1968) → network archives → Internet Archive → YouTube uploads (lead only, unless provenance is clear) |
| Oral histories | Sign Oral History Project, library oral-history collections |

---

## 4. Rules

- **Never cite a secondary source as if it were primary.** If the only account is secondary, say so with `origin: secondary`.
- **Never fill a gap from memory, by AI or by person.** `TBD` stays `TBD` until a document is read.
- **Transcriptions count only with a scan alongside**, or from a trusted transcriber (govinfo, a library). OCR errors get corrected against the scan for any quoted wording.
- **Bracketed insertions, ellipses and "[sic]" in reproductions are flagged.** Compare against the original before trusting a reproduction.
- **Copyright:** link to the copy; store only page references and short quotes. Scans themselves stay with their holders unless public domain.
- **Log the hunt.** Places checked with nothing found get recorded, so nobody repeats the same dead ends.

---

## 5. Output of a hunt

For each case, a **source register**: one row per document, with status, access, best location and next step. It lives in the case's documents folder and is regenerated into a table for the query layer.
