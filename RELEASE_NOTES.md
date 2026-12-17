# v0.148.0

2 build branches merged. No new worked events (no new event write-ups, so no README entries).

- **`picture-commons`.** Adds a `commons_tag` rights basis for hosted pictures: the picture's Wikimedia Commons file page must carry a public-domain or open-licence tag, quoted exactly in the rights statement. Picture schema, validator, `docs/HOWTO_add_picture.md` and the site build are updated. Seven picture records were revised and three hosted JPEG files added (McMinnville 1950 photos 1 and 2, Lubbock 1951 Blue Book photos), plus one document record changed. Not done yet: pictures outside these seven records were not reviewed against the new basis.
- **`media-plan`.** Adds `docs/media-rules.md` (rules for hosted pictures and short videos) and `media/media-queue.md`, a queue of 566 events in 19 batches for picture and video work. The validator gains a `kind: video` check (duration, format, size, `media/videos/` path, MP4 or WebM header) with two bad-record fixtures; schema and the event template macro were adjusted. Not done yet: no video records exist, and the queue has not been worked.

Fold-in citation check: neither branch is a source fold-in and neither names new sources, so there was nothing to check beyond the one changed document record (`doc-trent-1950-05-11-photographs`), an existing record.

The validator diffs of both branches were read; they only add checks (one error message was reworded to also name `commons_tag`).
