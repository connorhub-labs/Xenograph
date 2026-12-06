# Contributing to Xenograph

All changes go through a pull request. Run `python build/tidy.py`, then `python validate/validate.py`; CI runs the validator (which includes the tidy checks) and it must report zero errors. CI also checks that the deliberately broken examples in `validate/fixtures/bad/` are all rejected. For a whole new event, see [docs/HOWTO_add_event.md](docs/HOWTO_add_event.md) (stubs in section 5); for a hearing, briefing or press conference, [docs/HOWTO_add_proceeding.md](docs/HOWTO_add_proceeding.md); for a collection (a file release, archive or database), [docs/HOWTO_add_collection.md](docs/HOWTO_add_collection.md).

## Adding records

1. **Report**: `data/reports/<source>/<yyyy>/<id>.yaml`. Use value objects for anything fuzzy. Keep source wording in `as_written`; put normalized values in `value`. Mark paraphrased `as_written` with `verbatim: false`.
2. **Document**: `data/documents/<yyyy>/<id>.yaml`, with an `availability` block (statuses in SOURCING.md). Record every known copy, including ones you could not open, and every place you checked and found nothing.
3. **Person**: `data/people/<id>.yaml`. See the privacy rules below.
4. **Link**: `data/links/<yyyy>/<id>.yaml`. A link is a judgment; give its basis and method.
5. **Analysis**: `data/analyses/<yyyy>/<id>.yaml`. Needs an author, a method, and points that each cite evidence.
6. **Context fact**: `data/context/<layer>/<id>.yaml`. Needs the method, the inputs and the script that produced it.

Never commit scans, photographs, PDFs or raw orbit data (e.g. Space-Track element sets). Point to them with URL, retrieval date and sha256 where known. Keep quotations under about 15 words.

## Neutrality checklist

Answer each before opening the PR:

- [ ] Is every summary descriptive only (appearance and reported behavior), with no inferred physics, intent or verdict?
- [ ] Are vocabulary terms from `schema/vocab/`, and are striking behaviors marked `_reported`?
- [ ] Is every interpretation in an analysis rather than in a report?
- [ ] Does every analysis have an author, a method, and evidence for each point?
- [ ] Did the analysis record what complicates its own hypothesis (`bearing: complicates`)?
- [ ] Are official verdicts kept verbatim in `evaluation_as_written`, not mapped to a term?
- [ ] Where sources disagree, is the field `status: conflicting` with every candidate kept?
- [ ] Is "unknown" kept distinct from "not stated", and nothing filled from memory?
- [ ] Are words like debunked, hoax, explained away, craft, genuine, credible absent from our own text? (Document titles and `as_written` quotations are exempt.)
- [ ] Do you disagree with an existing analysis? Add a new one with `responds_to`; do not edit theirs.

## Privacy checklist

- [ ] Real names only for people publicly tied to the case or officials in their role, with `basis` stated.
- [ ] Everyone else (including all minors and their relatives) has a pseudonymous ID and no `display` name.
- [ ] Flipping `public` to true needs a PR that states the basis.
- [ ] Takedown or privacy requests: open an issue marked `privacy`; maintainers remove the personal details and note the removal without repeating them.
