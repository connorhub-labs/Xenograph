# Deliberately bad fixtures

Every file here breaks at least one rule (schema, references, conflicts,
vocabulary, neutrality, privacy). CI runs:

    python validate/validate.py --data validate/fixtures/bad --expect-errors

which succeeds only if the validator rejects every one of them. The names and
wording in these files are invented test strings, not data.
