# Pictures and video: what the archive hosts and what it links

This page is the short rule for every picture, drawing, document scan and video on an event page. The record format
for pictures is in [HOWTO_add_picture.md](HOWTO_add_picture.md); videos use the same record type (`data/pictures/`,
schema `schema/picture.schema.json`) with `kind: video`. The search order for the events still to be covered is in
[../media/media-queue.md](../media/media-queue.md).

## 1. One rule for both: host only what may be copied, link the rest

A picture or video is **hosted** (`display: hosted`, a copy in the repository, shown on the event page) only when its
rights allow it. Everything else is a **credited link** (`display: link`): the page shows the title, maker, date, where
it lives and why it is not copied, and links to the holder. There are no fair-use copies. When in doubt, link and say why
in `rights.statement`.

| Rights | Hosted? |
|---|---|
| U.S. federal government work or record (Blue Book, NARA, FBI, military, NASA, a government film or footage) | hosted |
| Published before 1930 | hosted |
| Wikimedia Commons file page carries a public-domain or open-licence tag (PD-USGov, PD-old, PD-US-no notice, PD-US-not renewed, CC0, CC BY, CC BY-SA ...): `rights.basis: commons_tag` (editor decision of 17 December 2026) | hosted |
| Open licence on the holder's own licence page: CC0, CC BY, CC BY-SA, Public Domain Mark | hosted |
| Newspaper and wire photographs, television and news footage, most famous UFO photographs and films, book scans after 1929 with no Commons tag, NC or ND licences, "free to view" or embed-only video, unknown rights | link |

The Commons tag is enough: no separate check of first printing, notice or renewal. If the Commons page shows a
conflicting copyright holder or no free tag, link instead. Check the rights on the picture's own rights page every
time; never guess from memory or from a search result.

## 2. Pictures

Unchanged from [HOWTO_add_picture.md](HOWTO_add_picture.md): JPEG or PNG (WebP accepted), at most 1600 px on the long
side and about 300 KB (warning over 300 KB, error over 350 KB), files in `media/pictures/`, recorded size, dimensions
and sha256, alt text and caption in the archive's descriptive vocabulary.

## 3. Video

A video record is a picture record with `kind: video` and a running time.

**Hosted** only when **both** hold:

1. the rights allow a copy under section 1 (U.S. government footage, published before 1930, a Commons tag, an open
   licence); and
2. the clip is small enough: **MP4 (H.264) or WebM, at most 10 MB, at most 3 minutes (180 s), at most 1280 px on the
   long side**. Cut or re-encode an excerpt when the original is longer and say so in `file.derived_from` (the caption
   then says it is an excerpt and gives the full running time). Strip nothing that carries the credit; the credit line
   is shown under the clip.

Files live in `media/videos/` (`<slug>.mp4` or `.webm`; the only place the repository accepts video files; `.gitignore`
lets them through). Record `file.path`, `width`, `height`, `bytes`, `sha256` and `derived_from`. The site serves them with a
`<video controls>` player (no autoplay, preloads nothing) from `/assets/pictures/`.

**Otherwise a credited link** (`display: link`, no `file`): a copyrighted or unclear-rights video, or a free one that is
too long or too large. Typical holders are YouTube, the Internet Archive, a news archive (BBC, British Pathe, Pathe,
AP Archive, INA), a television network, or a government site (NARA catalogue, DVIDS, NASA, Defense Department UAP
pages, the Brazilian Arquivo Nacional). The record carries what a reader needs to find it again:

- `title` (our label) and `source.title` (the holder's title as shown);
- `creator` (the maker: film-maker, programme, agency, channel; a private person gets `ref` only) and `date`
  (`as_written` and a value when known);
- `source.url` (the page the video lives on), `source.holder` (YouTube channel, archive, broadcaster) and
  `source.retrieved`;
- `duration_seconds` and `format` (as the holder gives them: `YouTube`, `16 mm film`, `MP4`, `Betacam`);
- `credit` and `rights.statement` (why it is linked, not copied; `basis: copyrighted` or `unknown`);
- `page` for the minutes of interest ("from 12:40") when the video is long.

Embedding a player from another site is not hosting: link only. A video that was removed or is only mirrored on
unofficial channels is recorded as a link to the official holder when there is one; otherwise it is left out and listed
as a lead in the event's open questions.

**Describe, do not identify.** Alt text and caption say what is visible and audible ("a light moves left to right across
a dark sky; a voice counts") and never what it was. A narrated television or documentary clip is a broadcast: attribute
its claims to the programme in the caption, as a document record would.

## 4. Always

- Never a minor, a private person's face or an address; a private creator has a `ref` only.
- Vocabulary rules of AGENTS.md section 2 apply to titles, alt text and captions.
- Radar plots, maps, diagrams and page scans are pictures (`kind: map`, `diagram`, `document_page`), with the same rule.
- Large originals stay out of the repository whatever their rights; link the holder's copy as well in `source.url`.

## 5. What the validator checks for video

`python validate/validate.py`: `kind: video` needs `duration_seconds`; `duration_seconds` and `format` are refused on other
kinds; a hosted video rests on one of the allowed rights bases (section 1), lives under `media/videos/`, is MP4 or
WebM (checked from the file header), is at most 10 MB, 180 s and 1280 px, and has the recorded size and checksum; a
link-only video has no file; and a video file in `media/videos/` with no hosted record pointing at it is refused (video
files anywhere else are refused, as before). Bad examples: `validate/fixtures/bad/pictures/`.
