# Auto-release

`.github/workflows/auto-release.yml` merges finished `build/<name>` branches into `main`, writes `VERSION`,
`RELEASE_NOTES.md` and the README's worked-events list, and pushes `main`. It ships **switched off**: nothing is
pushed unless the repository variable `AUTO_RELEASE` is `on`. A manual run with *dry run* ticked works while it is
off and pushes nothing.

## What a run does

| Job | Token | What it does |
|---|---|---|
| `plan` | contents: read, actions: read | Lists `build/*` branches not yet in `main`; applies the hold list, `RELEASE_SINCE`, the quiet period and the protected-path rule; drops a branch whose tip is inside another candidate; checks the cadence; splits the ready branches into groups. |
| `base` | contents: read | `tidy --check` and `validate.py` on `main`. No release if `main` itself fails. |
| `precheck` (matrix) | contents: read | For each branch of its group: `main` + that branch, generated-block conflicts through `resolve_generated.py`, `tidy`, `validate.py --changed-since main`, then `check_site.py --changed-since main`: the site's one-page checks (banned words, titles and headings, JSON-LD, links to record pages, private people's labels) on just the pages of what the branch changed, in seconds. A branch that fails either is set aside here with its lines, so round 0 starts clean. |
| `combine` | contents: read | Round 0: merges every clean branch onto `main` in order of their last commit, runs `tidy` (its changes are one commit), writes the release notes and the release commit, then **one** full `validate.py` and, only if that passes, **one** `check_site.py`. If that fails, maps the failure lines to branches (blame, below) and queues round 1. |
| `round1`, `round2` (matrix) | contents: read | One candidate per job, all at once (up to `RELEASE_BISECT_JOBS`, default 10): `main` + an ordered subset, tidy, notes, release commit, full validate, full site check. A passing candidate uploads its bundle. |
| `fast1`, `fastfinal` | contents: read | The fast path (below): round 1's "everything but the one suspect" test in a job of its own, and, if it passes, the final choice from it alone (git and the standard library only). |
| `decide1` | contents: read | Records round 1 and queues round 2, or settles the choice. git and the standard library only. Skipped when the fast path released. |
| `finalize` | contents: read | Takes the largest set that passed and uploads **that candidate's own bundle** (the tree that passed the full checks, nothing rebuilt), the report and the set-aside list. |
| `push`, `push-fast` | contents: write | (`push-fast` is the same job for a release the fast path settled; at most one of the two runs.) Checks the bundle with git (descends from the planned `main`, no protected path changed, `main` has not moved) and pushes it, not forced. If `main` moved, nothing is pushed and the run starts again from the new `main`. |
| `after` | actions: write | Dispatches `validate.yml`, `pages.yml` and `release.yml` on the new `main` (a push made with `GITHUB_TOKEN` starts no workflow on its own), and a new auto-release run if branches are still waiting. |

The checks always run with `main`'s checker code: a branch that changes `.github/`, `validate/`, `build/`, `site/` or
`tools/` is never merged automatically, and before any check runs `release.py` confirms those folders match `main`.
A branch that changes `VERSION`, `README.md` or `RELEASE_NOTES.md` is set aside too: the release writes those.

## When the combined set fails: blame, then at most two rounds

1. **Blame** (`relcore.blame`). Every `ERROR` / `FAIL` line is mapped to the branches that changed what it names:
   the file (validate prints data paths relative to `data/`), a record ID in the text (a branch that changes a
   shared record breaks records it never touched, and the validator names the shared record in each line), a page
   slug or file-safe ID (site pages), or a write-up's stem (`docs/**/<stem>.md`). It is *clean* when every line names
   a branch and at most 6 branches, fewer than all, are named.
2. **Round 1**, all at once: with clean blame, the rest without the suspects, the rest with all suspects but one,
   and the rest with one suspect; in the slots left (at least 3), prefixes of the merge order spread evenly, so a
   wrong blame costs no extra round.
3. **Round 2** (only if round 1 did not settle it), all at once: on top of the largest set that passed, the
   prefixes that pin the first bad branch, everything but one candidate branch (each), then shorter tails and pairs.
4. **Final choice** (`relcore.decide`): the largest set that passed is released as it was checked. A branch is set
   aside only with evidence (a set that passed, the same set plus that branch failed): `fails_in_combination` (or
   `validate_failed` without pre-checks) when validate failed, `check_site_failed` when the site check did. Every
   other branch waits for the next run (`more` starts it at once), so good branches never wait on a bad one longer
   than one run. A test whose subset no longer merges counts as not run.

**Fast path.** When blame names exactly one suspect, round 1's first test (everything but the suspect) settles the
release by itself if it passes: the full set failed, so no larger set can pass, and the suspect is proven bad
(`relcore.settles_alone`). That test runs in its own job (`fast1`), not in round 1's matrix. When it passes,
`fastfinal` makes the final choice from it alone, exactly as `finalize` would, and `push-fast` pushes it at once; the
other round-1 tests are not waited for (they finish unread, and `decide1`, `finalize` and `push` are skipped). When it
fails, `decide1` reads its result together with the other tests and the search goes on as above. A local `combine`
gets the same effect by stopping a round once it is settled.

Every line of the log is a test finishing (`[HH:MM:SS] test r1-3 (37 branches): FAIL (validate) in 95 s ...`), and
the run summary gets one line per round as soon as it is decided. With one bad branch among 40, the simulation in
`tests/test_relcore.py` always releases the other 39 within two rounds.

## Settings (repository variables)

See the header of `auto-release.yml`. The cadence rules are the ones the earlier release script used: release when
`RELEASE_MIN_BRANCHES` (4) branches are ready, or the oldest has waited `RELEASE_MAX_WAIT_H` (2) hours, or at a
`RELEASE_SLOTS` hour (07 and 19, in `RELEASE_TZ`) that has had no release yet.

**When is a branch finished?** Its last commit is at least `RELEASE_QUIET_MIN` minutes old and not older than
`RELEASE_SINCE`. With `RELEASE_REQUIRE_TRAILER=on`, its last commit message must also carry a `Release: ready` trailer
(set this once every worker writes one). Branches named in `RELEASE_HOLD` are never released.

## Set-aside branches: the hand-off

Every run uploads the artifact `release-report` with:

- `set-aside.json`: one entry per branch the release did not merge and someone has to look at:
  `name`, `ref`, `tip`, `code`, `fixable`, `reason`, `messages` (the first validator or site-check lines),
  `key` (`name@tip`), `first_seen`. Codes: `merge_conflict`, `validate_failed`, `fails_in_combination`,
  `check_site_failed` (fixable by a worker), `protected_paths`, `branch_missing` (need a maintainer).
- `fix-request.md`: one ready-to-run task covering every fixable branch. A worker runs it on a fresh clone, merges
  the branches into a new `build/relfix<stamp>` branch from `main`, fixes the records, runs the checks and pushes
  that branch only. The next release merges it; the original branches are then inside `main` and count as released.

A branch set aside at a given tip is not tried again until its tip changes (the `release-state` artifact of the last
live run carries the list). `fails_in_combination` is retried on the next run, on top of the new `main`.

Fetching the hand-off: `gh run download <run-id> -n release-report`, or the latest one:
`gh run list -w auto-release.yml -s success -L 1 --json databaseId -q '.[0].databaseId'`.
Process only keys you have not handled before.

## Running it locally (dry run)

Needs Python 3.12 with `validate/requirements.txt` and `site/requirements.txt`, and a scratch clone of the repository
with the `origin/build/*` refs. Nothing is pushed: the result is a commit on `release-work` and `release.bundle`.

```
python .github/release/release.py plan --repo CLONE --out plan.json --mode dry [--branches "a b c"] [--base SHA]
python .github/release/release.py precheck --repo CLONE --plan plan.json --group 0 --out pre0.json   # optional
python .github/release/release.py combine --repo CLONE --plan plan.json [--prechecks pre0.json] --out-dir out [--bisect-jobs N]
```

Run the scripts from a checkout of `main`, against a different clone: `combine` resets and cleans the clone. A local
`combine` runs the search rounds itself, one test after another, and stops a round as soon as it is settled. The
workflow's split (`combine --stage round0`, then `test --state S --test-id ID`, `decide`, `finalize`, and `fast` for
the fast path) can be run by hand the same way (`tests/test_release_git.py` does). `precheck --no-pages` skips the
one-page site check.

## One releaser at a time

`AUTO_RELEASE` is the single owner switch. While it is `on`, the workflow releases and any standby release script
must not; while it is off, only the standby may. A standby reads it with `gh variable get AUTO_RELEASE` and treats an
error as `on` (`relcore.standby_may_release`). Beneath that, every release is a fast-forward push onto the exact
`main` it was built on, so two releasers racing cannot both land: the second push is refused and that release is
rebuilt on the new `main`.

## Tests

`python -m unittest discover -s .github/release/tests` (selection, cadence, bisect, interlock); `validate.yml` runs
them on every push.
