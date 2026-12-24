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
| `precheck` (matrix) | contents: read | For each branch of its group: `main` + that branch, generated-block conflicts through `resolve_generated.py`, `tidy`, `validate.py --changed-since main`. |
| `combine` | contents: read | Merges every clean branch onto `main` in order of their last commit, runs `tidy` (its changes are one commit), writes the release notes, then **one** full `validate.py` and **one** `check_site.py`. Only if that fails does it split the set (`relcore.bisect`) to find the branches that break it. Uploads `release.bundle` and the report. |
| `push` | contents: write | Checks the bundle with git (descends from the planned `main`, no protected path changed, `main` has not moved) and pushes it, not forced. If `main` moved, nothing is pushed and the run starts again from the new `main`. |
| `after` | actions: write | Dispatches `validate.yml`, `pages.yml` and `release.yml` on the new `main` (a push made with `GITHUB_TOKEN` starts no workflow on its own), and a new auto-release run if branches are still waiting. |

The checks always run with `main`'s checker code: a branch that changes `.github/`, `validate/`, `build/`, `site/` or
`tools/` is never merged automatically, and before any check runs `release.py` confirms those folders match `main`.
A branch that changes `VERSION`, `README.md` or `RELEASE_NOTES.md` is set aside too: the release writes those.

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
python .github/release/release.py combine --repo CLONE --plan plan.json [--prechecks pre0.json] --out-dir out
```

Run the scripts from a checkout of `main`, against a different clone: `combine` resets and cleans the clone.

## One releaser at a time

`AUTO_RELEASE` is the single owner switch. While it is `on`, the workflow releases and any standby release script
must not; while it is off, only the standby may. A standby reads it with `gh variable get AUTO_RELEASE` and treats an
error as `on` (`relcore.standby_may_release`). Beneath that, every release is a fast-forward push onto the exact
`main` it was built on, so two releasers racing cannot both land: the second push is refused and that release is
rebuilt on the new `main`.

## Tests

`python -m unittest discover -s .github/release/tests` (selection, cadence, bisect, interlock); `validate.yml` runs
them on every push.
