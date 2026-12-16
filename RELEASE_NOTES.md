# v0.122.0

1 build branch merged. New write-ups: 0.

- **`images-pilot`.** Pictures pilot: a new record type, `picture` (`schema/picture.schema.json`, `data/pictures/<yyyy>/`), for drawings, photographs and page images shown on event pages, each with source, creator, date, rights basis and credit line. 7 picture records: 3 hosted copies (U.S. government or public-domain items: the 1947 Arnold drawing, two 1964 Socorro sketches, files in `media/pictures/`) and 4 credited links with no copy (Arnold 1947 portrait, two McMinnville 1950 photographs, Lubbock 1951 photographs). They attach to 4 events: Arnold 1947, McMinnville 1950, Lubbock Lights 1951, Socorro 1964. Also: `docs/HOWTO_add_picture.md`, a `pictures` table in the build, picture figures on event pages, new picture rules in `AGENTS.md`, and 7 bad-picture validator fixtures (hosted copyrighted, non-commercial licence, no notice, link with file, no credit, too large, wrong checksum). The validator's media lint now allows listed hosted picture files; the existing checks are kept. Not done yet: pictures for other events, and no new event write-up.

These notes were assembled from the merged changes; the sources behind them were not re-read for the release.
