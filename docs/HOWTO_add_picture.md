# How to add a picture to an event page

A **picture** record (`data/pictures/<yyyy>/pic-<slug>.yaml`, schema `schema/picture.schema.json`) puts a drawing,
photograph or page image on one or more event pages, with a caption, a credit line and the reason it may be shown.
`<yyyy>` is the year of the picture (the year of the event when the picture is undated).

Videos use the same record (`kind: video`, with `duration_seconds`); their rules and size limits are in
[media-rules.md](media-rules.md).

## 1. The rule: hosted copy or credited link

| Rights | `display` | What the page shows |
|---|---|---|
| U.S. federal government work (Blue Book, NARA, FBI, military) | `hosted` | the picture, from the archive's own copy |
| A public record in a released government file, already treated as public in the archive (a witness's sketch in a Blue Book case file) | `hosted` | the picture |
| Published before 1930 | `hosted` | the picture |
| Open licence where the licence page itself says so: CC0, CC BY, CC BY-SA, Public Domain Mark (Wikimedia Commons file pages, for example) | `hosted` | the picture |
| The picture's Wikimedia Commons file page itself carries a public-domain or open-licence tag (PD-US-no-notice, PD-US-not-renewed, PD-USGov, PD-old ..., CC0, CC BY, CC BY-SA), including tags that rest on no notice or no renewal (`rights.basis: commons_tag`) | `hosted` | the picture |
| Everything else: newspaper and wire photos, most famous UFO photos, book scans after 1929 with no Commons tag, NC or ND licences, unknown rights | `link` | a credited link to where the picture lives, never a copy |

**Commons rule (editor decision of 17 December 2026).** A picture may be hosted when its Wikimedia Commons file page
carries a public-domain or open-licence tag. The tag on the Commons file page is enough: no separate check of first
printing, notice or renewal is needed. Set `rights.basis: commons_tag`, put the exact tag as the page shows it in
`rights.commons_tag`, the Commons file page URL in `rights.rights_page` (it must be a
`https://commons.wikimedia.org/wiki/File:...` URL), and quote the tag in `rights.statement`. If the page lists a
conflicting copyright holder (in its metadata or description) or has no free tag, keep the picture as a credited `link`
and say why in `rights.statement`. The existing bases (government work, record, pre-1930, open licence) stay as they were.

No fair-use copies outside this rule. When in doubt, use `link` and say why in `rights.statement`; an editor can change it later.
Check every picture on its rights page (the Commons file page, the archive's catalogue entry): never guess.

## 2. The record

```yaml
id: pic-socorro-1964-zamora-sketch-insignia
record_type: picture
title: Lonnie Zamora's signed drawing of the "insignia" (Project Blue Book file)   # our label
kind: drawing                # photograph, drawing, document_page, film_frame, map, diagram, reconstruction, other
provenance: witness_sketch   # same terms as a document's media.provenance
events: [evt-socorro-new-mexico-1964-04-24]   # the event pages that show it
document: doc-bb-casefile-1964-04-24-socorro  # the document it is, or is part of (optional)
page: PDF page 123 of the microfilm copy ...
creator: {status: known, type: person, name: Lonnie Zamora, ref: person:lonnie-zamora}
date: {status: not_stated, note: Undated sheet in the case file.}   # a date or a value object
display: hosted              # or link
alt: '...'                   # what is visible, plainly, for a reader who cannot see it
caption: '...'               # what it is and where it comes from, in our words (shown under it)
credit: Lonnie Zamora, 1964. Project Blue Book case file, U.S. National Archives (...)
source: {url: <the page where it lives>, title, holder, file_url, retrieved}
rights:
  basis: public_domain       # public_domain, open_licence, commons_tag, copyrighted, unknown
  pd_reason: us_government_record   # for public_domain (see below)
  licence: CC BY-SA 4.0      # for open_licence, as the licence page gives it
  licence_url: https://creativecommons.org/licenses/by-sa/4.0/
  rights_page: <the page whose rights statement you checked>
  statement: In our words, why this basis applies and what the rights page says.
  checked_by: ...
  checked_on: '2026-12-15'
file:                        # hosted only
  path: media/pictures/socorro-1964-zamora-sketch-insignia.jpg
  width: 1200
  height: 949
  bytes: 245287
  sha256: <sha256 of the file>
  derived_from: What was done to the source file (page rendered, cropped, resized, greyscale).
record_meta: {created: '2026-12-15', created_by: ...}
```

For `basis: commons_tag` use `commons_tag: PD-US-no notice` (the tag as the page shows it) in place of `pd_reason` or
`licence`.

`pd_reason` values that allow a hosted copy: `us_federal_government_work`, `us_government_record`,
`published_before_1930`, `cc0`, `public_domain_mark`. The others (`no_copyright_notice`, `copyright_not_renewed`,
`other`) record what a source says, but the picture stays `link` until an editor decides.

Captions and alt text follow the archive's vocabulary rules (AGENTS.md section 2): describe what is drawn or
photographed ("a dark flat oval shape in the sky"), never what it was. A creator who is a private person gets
`ref` only, no `name`; never picture a minor.

## 3. The file (hosted pictures)

- JPEG (or PNG for line art), at most **1600 px** on the long side and about **300 KB** (the validator warns over
  300 KB and refuses over 350 KB). Greyscale is fine for microfilm. Crop to the picture when the rest of the page
  adds nothing, and say so in `caption` and `file.derived_from`.
- Files live in `media/pictures/` (the only place the repository accepts image files; `.gitignore` lets
  `media/pictures/*.jpg` and `*.png` through). The site copies them to `/assets/pictures/`.
- Record `width`, `height`, `bytes` and `sha256` of the committed file. Python:
  `hashlib.sha256(open(p, "rb").read()).hexdigest()`.
- *Planned:* the files may move to a Hugging Face dataset of the `xenograph-org` organisation; the records would then
  carry the dataset URL instead of a repository path. Until then they stay in the repository.

## 4. What the validator checks

`python validate/validate.py`: the schema (required alt, caption, credit, source URL, rights; `file` only on hosted
pictures); `events` are events, `document` a document, `creator.ref` a person (no `name` for a non-public person);
a hosted picture is `commons_tag` (Commons file page URL, a PD or open-licence tag quoted in `commons_tag` and in the
statement), `public_domain` with an allowed `pd_reason`, or `open_licence` with an allowed licence (CC0,
CC BY, CC BY-SA, Public Domain Mark; no NC or ND) and its Creative Commons URL; its file exists with the recorded
size, dimensions and checksum; and no image file sits in `media/pictures/` without a hosted record pointing at it
(any image anywhere else is refused, as before). Bad examples: `validate/fixtures/bad/pictures/`.

## 5. On the site and in the data

- Event page: a **Pictures** section (first, after the summary): hosted pictures as figures (lazy-loaded, with alt
  text, caption, credit, rights and a link to the source), then **Held elsewhere** with a credited link for each
  link-only picture. Every picture also has its own record page (`/records/pic-.../`).
- `/data/events/<slug>.json` carries the event's pictures (`pictures`, with `file_url` for hosted ones); SQLite and
  Parquet have a `pictures` table.
