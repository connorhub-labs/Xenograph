#!/usr/bin/env python3
"""Merge finished build/<name> branches into main: the engine of .github/workflows/auto-release.yml.

Commands (each writes JSON for the next step and Markdown for the job summary):
  plan      find build/* branches not yet in main, apply hold / quiet / protected-path rules and the cadence,
            split the ready ones into groups for parallel pre-checks
  precheck  for each branch of one group: main + that branch, generated-block conflicts through the resolver,
            tidy, incremental validate. Says which branches are clean on their own
  base      tidy --check and full validate on main (main must validate before a release)
  combine   round 0: merge every clean branch onto main in order, tidy, write the release notes and VERSION,
            validate once and check the site once. If that fails, map the failures to the branches behind them
            (blame), then at most two rounds of tests to find the largest set that passes. A local run does the
            rounds itself; the workflow passes --stage round0 and runs them as matrix jobs:
  test      (matrix job) build and check one candidate of a round
  decide    record a round's results and queue the next round, or settle the final choice
  finalize  write release.bundle (the chosen candidate's own, checked tree), result.json, set-aside.json and
            fix-request.md
  verify    (push job) check a bundle before it is pushed: descends from the main it was built on, changes no
            protected path, main has not moved. Runs git only, never code from the branches

The checks (build/tidy.py, validate/validate.py, site/check_site.py) always run from main's copy: a branch that
changes .github/, validate/, build/, site/ or tools/ is never merged (relcore.PROTECTED_PREFIXES), and before any
check runs, release.py confirms those folders are byte-identical to main.

Local dry run on a clone: see .github/release/README.md.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import relcore as rc  # noqa: E402

REMOTE_PREFIX = "refs/remotes/origin/build/"
WORK = "release-work"            # the local branch the release is built on (merge messages name it, as before)
CHECKER_PATHS = ["validate", "build", "site", "tools", ".github"]


class Fail(Exception):
    pass


# ---------------------------------------------------------------- small helpers
def log(msg):
    print(msg, flush=True)


def git(repo, *args, check=True, env=None):
    p = subprocess.run(["git", "-C", repo, "-c", "core.quotepath=off", *args], capture_output=True,
                       encoding="utf-8", errors="replace", env=env)
    if check and p.returncode:
        raise Fail(f"git {' '.join(args)}: {(p.stderr or p.stdout).strip()[:500]}")
    return p.stdout if check else p


def ok(repo, *args):
    return git(repo, *args, check=False).returncode == 0


def py(repo, *args, timeout=3600):
    """Run one of main's checker scripts inside the tree. Returns (exit code, output lines, seconds)."""
    t0 = time.time()
    env = {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}
    p = subprocess.run([sys.executable, *args], cwd=repo, capture_output=True, encoding="utf-8", errors="replace",
                       env=env, timeout=timeout)
    return p.returncode, (p.stdout + p.stderr).splitlines(), time.time() - t0


def write_json(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(data, fh, indent=1, sort_keys=False, default=str)
        fh.write("\n")


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def gh_output(**kv):
    """Step outputs for GitHub Actions (ignored elsewhere)."""
    path = os.environ.get("GITHUB_OUTPUT")
    if not path:
        return
    with open(path, "a", encoding="utf-8") as fh:
        for k, v in kv.items():
            v = v if isinstance(v, str) else json.dumps(v, separators=(",", ":"))
            fh.write(f"{k}={v}\n")


def summary(lines):
    text = "\n".join(lines) + "\n"
    path = os.environ.get("GITHUB_STEP_SUMMARY")
    if path:
        with open(path, "a", encoding="utf-8") as fh:
            fh.write(text)
    return text


def table(rows, head):
    if not rows:
        return []
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "\\|").replace("\n", " ") for x in r) + " |")
    return out


def now_utc(arg=None):
    return rc.parse_time(arg) if arg else datetime.now(timezone.utc)


def ref_of(name):
    return f"origin/build/{name}"


def assert_checkers_from(repo, base):
    """The checker code in the tree must be main's own (the protected-path rule makes this true; this is the proof)."""
    p = git(repo, "diff", "--name-only", base, "--", *CHECKER_PATHS, check=False)
    if p.returncode or p.stdout.strip():
        raise Fail("checker code differs from main; refusing to run it: " + " ".join(p.stdout.split()[:10]))


def clean_tree(repo):
    git(repo, "merge", "--abort", check=False)
    git(repo, "reset", "-q", "--hard")
    git(repo, "clean", "-qfd", "-e", "/.release-out/")


# ---------------------------------------------------------------- plan
def pin_refs(repo, tips, fetch=False):
    """Point origin/build/<name> at the tip the plan chose, so every job merges the same commits even if a branch
    moved meanwhile. Returns the names whose planned tip cannot be found."""
    missing = []
    for name, tip in tips.items():
        if not ok(repo, "cat-file", "-e", tip + "^{commit}") and fetch:
            git(repo, "fetch", "-q", "origin", tip, check=False)
        if not ok(repo, "cat-file", "-e", tip + "^{commit}"):
            missing.append(name)
            continue
        git(repo, "update-ref", REMOTE_PREFIX + name, tip)
    return missing


def discover(repo, base, only=None):
    """Every build/* branch on origin as a relcore.Branch (files only for those not yet in main)."""
    fmt = "%(refname)%00%(objectname)%00%(committerdate:iso-strict)%00%(trailers:key=Release,valueonly,separator=%x20)"
    rows = git(repo, "for-each-ref", f"--format={fmt}", REMOTE_PREFIX).splitlines()
    merged = set(git(repo, "for-each-ref", "--format=%(refname)", f"--merged={base}", REMOTE_PREFIX).split())
    out = []
    for row in rows:
        ref, tip, when, trailer = (row.split("\0") + ["", "", ""])[:4]
        name = ref[len(REMOTE_PREFIX):]
        if only is not None and name not in only:
            continue
        b = rc.Branch(name=name, tip=tip, tip_time=rc.parse_time(when), in_main=ref in merged,
                      ready_trailer="ready" in trailer.lower())
        if not b.in_main:
            b.files = git(repo, "diff", "--name-only", "--no-renames", f"{base}...{tip}").split("\n")
            b.files = [f for f in b.files if f]
        out.append(b)
    live = [b for b in out if not b.in_main]
    for b in live:
        holders = git(repo, "for-each-ref", "--format=%(refname)", f"--contains={b.tip}", REMOTE_PREFIX).split()
        b.contained_in = sorted(h[len(REMOTE_PREFIX):] for h in holders if h[len(REMOTE_PREFIX):] != b.name)
    if only is not None:
        for name in sorted(set(only) - {b.name for b in out}):
            out.append(rc.Branch(name=name, tip="", in_main=False, files=[], tip_time=None))
    return out


def previous_aside(path):
    """Set-aside entries from the last live run: {name: entry}. Same tip = still set aside, not tried again."""
    if not path or not os.path.exists(path):
        return {}
    try:
        return {e["name"]: e for e in read_json(path).get("branches", [])}
    except (ValueError, KeyError, TypeError):
        return {}


def cmd_plan(a):
    repo = a.repo
    settings = rc.settings_from_env(os.environ)
    mode = a.mode or rc.run_mode(settings, a.event, a.dry_run_input, a.ref)
    now = now_utc(a.now)
    if a.fetch:
        git(repo, "fetch", "-q", "--prune", "origin", "+refs/heads/main:refs/remotes/origin/main",
            "+refs/heads/build/*:refs/remotes/origin/build/*")
    base = git(repo, "rev-parse", "--verify", (a.base or "refs/remotes/origin/main") + "^{commit}").strip()
    only = None
    if a.branches:
        only = set(rc.parse_hold(a.branches))
        settings.since = None                          # named by hand: no age or quiet rules
        settings.quiet_min = 0
        settings.require_ready_trailer = False
    branches = discover(repo, base, only)
    missing = [b.name for b in branches if not b.tip]
    branches = [b for b in branches if b.tip]
    sel = rc.select(branches, settings, now)
    for n in missing:
        sel.aside.append((n, rc.ASIDE_MISSING, f"build/{n} not found on origin"))

    prev = previous_aside(a.previous)
    still = []
    keep = []
    for b in sel.ready:
        e = prev.get(b.name)
        if e and e.get("tip") == b.tip and e.get("code") != rc.ASIDE_COMBINED:
            still.append(e)
        else:
            keep.append(b)
    sel.ready = keep

    last = git(repo, "log", "-1", "--format=%cI", "--grep=^Release v", base).strip()
    due, why = rc.cadence(sel.ready, settings, now, rc.parse_time(last) if last else None, force=a.force)
    if mode == "dry" and sel.ready and not due:
        why = f"{why} (a live run would wait; the dry run goes ahead)"
    go = bool(sel.ready) and (due or mode == "dry") and mode != "off"
    groups = rc.chunks([b.name for b in sel.ready], settings.precheck_jobs) if go else []
    tips = {b.name: b.tip for b in branches}
    plan = {
        "created": now.isoformat(timespec="seconds"), "mode": mode, "base": base, "go": go, "due": due, "why": why,
        "ready": [{"name": b.name, "tip": b.tip, "tip_time": b.tip_time} for b in sel.ready],
        "aside": [{"name": n, "tip": tips.get(n, ""), "code": c, "reason": r} for n, c, r in sel.aside],
        "still_aside": still,
        "skipped": [{"name": n, "reason": r} for n, r in sel.skipped],
        "deferred": [{"name": n, "reason": r} for n, r in sel.deferred],
        "merged_count": len(sel.merged),
        "groups": groups,
        "settings": {"min_branches": settings.min_branches, "max_wait_h": settings.max_wait_h,
                     "slots": list(settings.slots), "tz": settings.tz, "quiet_min": settings.quiet_min,
                     "max_branches": settings.max_branches, "since": settings.since,
                     "precheck_jobs": settings.precheck_jobs, "bisect_jobs": settings.bisect_jobs,
                     "hold_count": len(settings.hold)},
    }
    write_json(a.out, plan)
    gh_output(mode=mode, go="true" if go else "false", base=base,
              matrix={"group": [{"id": i, "branches": " ".join(g)} for i, g in enumerate(groups)]})
    lines = [f"## Release plan ({mode})", "", f"- base: `{base[:10]}`", f"- {why}",
             f"- ready: {len(sel.ready)}; set aside: {len(sel.aside)}; still set aside (same tip): {len(still)}; "
             f"skipped: {len(sel.skipped)}; over the limit: {len(sel.deferred)}; already in main: {len(sel.merged)}"]
    if mode == "off":
        lines.append("- releases are switched off (repository variable AUTO_RELEASE is not `on`)")
    lines += [""] + table([(b.name, b.tip[:8], b.tip_time) for b in sel.ready], ["ready", "tip", "last commit"])
    lines += [""] + table([(n, c, r) for n, c, r in sel.aside], ["set aside", "code", "reason"])
    lines += [""] + table([(e["name"], e.get("code"), e.get("reason", "")[:120]) for e in still],
                          ["still set aside", "code", "reason"])
    lines += [""] + table(sel.deferred, ["waits for the next release", "reason"])
    skipped = [(n, r) for n, r in sel.skipped if not r.startswith("last commit is older")]
    old = len(sel.skipped) - len(skipped)
    lines += [""] + table(skipped, ["skipped", "reason"])
    if old:
        lines.append(f"\n{old} unmerged branches are older than RELEASE_SINCE and were not considered.")
    log(summary(lines))
    return 0


# ---------------------------------------------------------------- precheck
DOCS = "data/documents"


def _id_rx(rid):
    return re.compile(r"(?<![A-Za-z0-9-])" + re.escape(rid) + r"(?![A-Za-z0-9-])")


def _blob(repo, rev, path):
    """The file's text at rev, or None when it is not there (or is not text)."""
    p = subprocess.run(["git", "-C", repo, "cat-file", "blob", f"{rev}:{path}"], capture_output=True)
    if p.returncode:
        return None
    try:
        return p.stdout.decode("utf-8")
    except UnicodeDecodeError:
        return None


def _write_add(repo, path, text):
    full = os.path.join(repo, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    git(repo, "add", "--", path)


def split_documents(repo, name):
    """During a merge: a document record this branch adds under an ID that HEAD already has (another build described
    the same page or list, often filed under another year). Both records are kept, because each says what its own
    event read there: the branch's one gets the ID <id>-<branch>. Returns {old id: new id}, or None when that name
    is taken too. An identical record is simply not added twice (old id: old id). Only data/documents: a person or
    an organization with the same ID is the same person, and needs judgement."""
    tip = ref_of(name)
    base = git(repo, "merge-base", "HEAD", tip).split()[0]
    added = git(repo, "diff", "--name-only", "--no-renames", "--diff-filter=A", base, tip, "--", DOCS).split("\n")
    have = {os.path.basename(f): f for f in git(repo, "ls-tree", "-r", "--name-only", "HEAD", "--", DOCS).split("\n") if f}
    suffix = re.sub(r"[^a-z0-9]+", "-", re.sub(r"^[ep]-", "", name.lower())).strip("-")
    out = {}
    for f in added:
        if not f.endswith(".yaml") or os.path.basename(f) not in have:
            continue
        there = have[os.path.basename(f)]
        rid = os.path.basename(f)[:-5]
        theirs, ours = _blob(repo, tip, f), _blob(repo, "HEAD", there)
        if theirs is None or ours is None:
            return None
        same = theirs == ours
        if same and there == f:
            continue
        new = rid if same else f"{rid}-{suffix}"
        if not same and new + ".yaml" in have:
            return None
        if there == f:
            git(repo, "checkout", "-q", "HEAD", "--", f)          # both added this path: HEAD keeps it
        else:
            git(repo, "rm", "-q", "-f", "--", f)
        if not same:
            _write_add(repo, f"{os.path.dirname(f)}/{new}.yaml", _id_rx(rid).sub(new, theirs))
        out[rid] = new
        log(f"    same document ID as {there}: " + ("identical, kept once" if same else f"kept both, this one as {new}"))
    return out


def repoint_documents(repo, name, renamed):
    """After split_documents: this branch's own mentions of a renamed document follow it; HEAD's mentions stay.
    False when a line cannot be told apart (the branch and HEAD both added the same line)."""
    renamed = {a: b for a, b in renamed.items() if a != b}
    if not renamed:
        return True
    tip = ref_of(name)
    base = git(repo, "merge-base", "HEAD", tip).split()[0]
    files = git(repo, "diff", "--name-only", "--no-renames", "--diff-filter=AM", base, tip).split("\n")
    for f in files:
        if not f or not os.path.exists(os.path.join(repo, f)):
            continue
        if f.startswith(DOCS + "/") and os.path.basename(f)[:-5] in renamed:
            continue                                             # HEAD's record of that ID, kept as it is
        theirs = _blob(repo, tip, f)
        if theirs is None or not any(r in theirs for r in renamed):
            continue
        old = set((_blob(repo, base, f) or "").splitlines())
        head = set((_blob(repo, "HEAD", f) or "").splitlines())
        mine = set(theirs.splitlines()) - old
        with open(os.path.join(repo, f), encoding="utf-8", newline="") as fh:
            lines = fh.read().splitlines(keepends=True)
        out = []
        for line in lines:
            bare = line.rstrip("\r\n")
            for rid, new in renamed.items():
                if bare in mine and rid in line and _id_rx(rid).search(line):
                    if bare in head:
                        log(f"    {f}: both sides mention {rid} in the same words")
                        return False
                    line = _id_rx(rid).sub(new, line)
            out.append(line)
        if out != lines:
            _write_add(repo, f, "".join(out))
    return True


def merge_one(repo, name, check_in_resolver):
    """git merge --no-ff --no-commit, documents added twice under one ID split (split_documents), then the
    resolver. Returns (True, files) or (False, conflicted files)."""
    p = git(repo, "merge", "--no-ff", "--no-commit", ref_of(name), check=False)
    if "Automatic merge failed" not in (p.stdout + p.stderr) and p.returncode not in (0, 1):
        return False, [f"merge failed: {(p.stderr or p.stdout).strip()[:300]}"]
    unmerged = lambda: [f for f in git(repo, "diff", "--name-only", "--diff-filter=U").split("\n") if f]
    files = unmerged()
    renamed = {}
    if ok(repo, "rev-parse", "-q", "--verify", "MERGE_HEAD"):
        renamed = split_documents(repo, name)
        if renamed is None:
            return False, files or ["(a document ID is taken twice)"]
    left = unmerged()
    if left or (p.returncode and not renamed):
        args = [sys.executable, os.path.join(HERE, "resolve_generated.py"), repo] + ([] if check_in_resolver else ["--no-check"])
        r = subprocess.run(args, capture_output=True, encoding="utf-8", errors="replace",
                           env={**os.environ, "PYTHONUTF8": "1"})
        for line in (r.stdout + r.stderr).splitlines():
            log(f"    resolve: {line}")
        if r.returncode:
            return False, left or ["(merge failed without conflicted files)"]
    if renamed and not repoint_documents(repo, name, renamed):
        return False, ["(two builds cite a document with the same ID in the same words)"]
    return True, files


def errors_of(lines, n=12):
    keep = [l for l in lines if re.match(r"^(ERROR|Traceback|FAIL )|Error:", l)]
    return keep[:n] or lines[-n:]


def check_data(repo, base, incremental=False):
    """tidy (writes), then validate. Returns (ok, messages, seconds)."""
    assert_checkers_from(repo, base)
    t0 = time.time()
    _rc1, tl, _ = py(repo, "build/tidy.py")
    args = ["validate/validate.py", "-q"] + (["--changed-since", base] if incremental else [])
    rc2, vl, _ = py(repo, *args)
    last = [l for l in vl if "files checked" in l][-1:] or ["(no summary line)"]
    good = rc2 == 0 and "files checked" in last[0]
    msgs = ([] if good else errors_of(vl)) + last
    if _rc1:
        msgs = ["tidy: " + l for l in tl[-5:]] + msgs
    return good, msgs, time.time() - t0


def check_pages(repo, base):
    """site/check_site.py --changed-since base: the one-page site checks on the pages of what changed since base
    (render those pages only, no search index). Returns (ok, failure lines, [summary line], seconds).
    Only FAIL lines fail a branch. If the quick check itself breaks (no summary line), the branch is not judged here
    and goes on to round 0, whose full site check judges it as before: a fault in the quick check must not hold back
    every branch."""
    assert_checkers_from(repo, base)
    r, sl, t = py(repo, "site/check_site.py", "--changed-since", base, "--jobs", "1")
    fails = [l for l in sl if l.startswith("FAIL ")]
    sumline = [l for l in sl if "pages checked" in l][-1:]
    if not fails and (r or not sumline):
        why = (errors_of(sl, 1) or ["no output"])[0]
        log(f"   page check did not finish ({why[:200]}); left to the full site check")
        return True, [], [f"page check did not finish: {why[:200]}"], t
    return not fails, fails, sumline, t


def cmd_precheck(a):
    repo = a.repo
    plan = read_json(a.plan)
    base = plan["base"]
    names = plan["groups"][a.group]
    tips = {r["name"]: r["tip"] for r in plan["ready"]}
    missing = pin_refs(repo, {n: tips[n] for n in names}, fetch=a.fetch)
    results = [{"name": n, "ok": False, "code": rc.ASIDE_MISSING, "reason": "planned tip not available"}
               for n in missing]
    names = [n for n in names if n not in missing]
    for name in names:
        log(f"== {name}")
        clean_tree(repo)
        git(repo, "checkout", "-q", "-B", "precheck", base)
        t0 = time.time()
        merged, files = merge_one(repo, name, check_in_resolver=False)
        if not merged:
            results.append({"name": name, "ok": False, "code": rc.ASIDE_CONFLICT,
                            "reason": "merge conflict in " + ", ".join(files[:10]), "seconds": round(time.time() - t0)})
            log(f"   conflict: {files[:10]}")
            continue
        t_merge = time.time() - t0
        good, msgs, secs = check_data(repo, base, incremental=not a.full)
        timing = f"merge {round(t_merge)} s, tidy + validate {round(secs)} s"
        code, reason = (None, "") if good else (rc.ASIDE_VALIDATE, "validation fails on main + this branch")
        if good and not a.no_pages:
            # cheap checks first: the one-page site checks on just this branch's pages, so a banned word or a broken
            # link to a record fails here in seconds and not in the release's full site check
            pgood, pfails, psum, psecs = check_pages(repo, base)
            timing += f", page check {round(psecs)} s"
            msgs = pfails[:15] + msgs + psum         # failure lines first (the hand-off shows the first ones)
            if not pgood:
                good, code, reason = False, rc.ASIDE_SITE, "the page check fails on main + this branch"
        results.append({"name": name, "ok": good, "code": code, "reason": reason,
                        "resolved": files, "messages": msgs, "seconds": round(time.time() - t0), "timing": timing})
        log(f"   {'ok' if good else 'FAILS'} in {round(time.time() - t0)}s ({timing}): {msgs[-1]}")
    clean_tree(repo)
    write_json(a.out, {"base": base, "results": results})
    return 0


# ---------------------------------------------------------------- base
def cmd_base(a):
    repo = a.repo
    clean_tree(repo)
    git(repo, "checkout", "-q", "--detach", a.base)
    assert_checkers_from(repo, a.base)
    t0 = time.time()
    r1, tl, t1 = py(repo, "build/tidy.py", "--check")
    r2, vl, t2 = py(repo, "validate/validate.py", "-q")
    good = r1 == 0 and r2 == 0
    out = {"base": a.base, "ok": good, "tidy_seconds": round(t1), "validate_seconds": round(t2),
           "messages": ([] if good else errors_of(tl + vl, 20)) + [l for l in vl if "files checked" in l][-1:]}
    write_json(a.out, out)
    log(summary([f"## Main before the release: {'validates' if good else 'FAILS'}", "",
                 f"tidy --check {round(t1)} s, validate {round(t2)} s ({round(time.time() - t0)} s)", ""]
                + [f"    {m}" for m in out["messages"]]))
    return 0 if good else 1


# ---------------------------------------------------------------- combine
# Every test is a full release candidate: main + an ordered list of branches, tidy (its own commit), the release
# notes and the release commit, then validate and (only if validate passes: cheap check first) the site check, on
# exactly that committed tree. A candidate that passes is kept as a bundle, so the release is a tree that was checked
# in full as it is; nothing is rebuilt afterwards.
#
# Round 0 tests every clean branch together. If that fails, the failure lines are mapped to the branches that changed
# what they name (relcore.blame), and rounds 1 and 2 test up to RELEASE_BISECT_JOBS candidates each, at the same time
# (matrix jobs in the workflow; one after the other in a local run). The tests of a round are chosen by
# relcore.decide; after two rounds the largest set that passed is released, branches proven to break a passing set
# are set aside, and the rest wait for the next run.
STATE_SCHEMA = 2
MAX_ROUNDS = 2


def stamp():
    return datetime.now(timezone.utc).strftime("%H:%M:%S")


class Builder:
    """Builds and checks release candidates on WORK in one clone."""

    def __init__(self, repo, base, site_check, out_dir, notes_jobs=None, trailer=None):
        self.repo, self.base, self.site_check, self.out = repo, base, site_check, out_dir
        self.notes_jobs, self.trailer = notes_jobs, trailer

    def build(self, names):
        """Merge names in order onto base. Branches that no longer merge on top of the earlier ones are dropped
        (returned in 'conflicts')."""
        repo = self.repo
        clean_tree(repo)
        git(repo, "checkout", "-q", "-B", WORK, self.base)
        merges, conflicts = [], []
        for n in names:
            pre = git(repo, "rev-parse", "HEAD").strip()
            tip = git(repo, "rev-parse", ref_of(n) + "^{commit}").strip()
            done, files = merge_one(repo, n, check_in_resolver=False)
            if not done:
                clean_tree(repo)
                git(repo, "reset", "-q", "--hard", pre)
                conflicts.append({"name": n, "files": files})
                continue
            git(repo, "commit", "-q", "--no-edit")
            merges.append({"name": n, "pre": pre, "post": git(repo, "rev-parse", "HEAD").strip(), "tip": tip})
        return merges, conflicts

    def tidy_commit(self, n_merged):
        assert_checkers_from(self.repo, self.base)
        py(self.repo, "build/tidy.py")
        git(self.repo, "add", "-u")
        if not ok(self.repo, "diff", "--cached", "--quiet"):
            git(self.repo, "commit", "-q", "-m", f"Tidy after merging {n_merged} build branches")

    def check(self):
        """validate, then the site check, on the committed tree. Returns (ok, messages, stage, failures, timings):
        failures = every ERROR / FAIL line (for relcore.blame), messages = the first ones plus the summary line."""
        timings = []
        assert_checkers_from(self.repo, self.base)
        r, vl, t = py(self.repo, "validate/validate.py", "-q")
        timings.append(("validate", round(t)))
        last = [l for l in vl if "files checked" in l][-1:]
        if r or not last:
            fails = [l for l in vl if l.startswith("ERROR ")]
            if any(l.startswith("Traceback") for l in vl) or not fails:
                fails.append("validate.py: " + (errors_of(vl, 1) or ["no output"])[0])   # maps to no branch
            return False, errors_of(vl) + last, "validate", fails, timings
        msgs = list(last)
        if self.site_check:
            r, sl, t = py(self.repo, "site/check_site.py")
            timings.append(("check_site", round(t)))
            # "missing stubs/index.html" is a known Windows-only artefact (local dry runs); Linux never has it
            fails = [l for l in sl if re.match(r"^FAIL |^Traceback|Error:", l)
                     and not re.match(r"^FAIL missing stubs/index\.html", l)]
            sumline = [l for l in sl if "pages checked" in l][-1:]
            if fails or not sumline:
                if not sumline and not fails:
                    fails = ["check_site.py: no summary line"]
                return False, fails[:15] + sumline, "check_site", fails, timings
            msgs += sumline
        if not ok(self.repo, "diff", "--quiet", "HEAD"):
            raise Fail("the checks changed tracked files; the checked tree would not be the released one")
        return True, msgs, "", [], timings

    def candidate(self, test_id, names, rnd):
        """Build and check one candidate. Returns its record; a passing one leaves <out>/<test_id>.bundle."""
        t0 = time.time()
        log(f"[{stamp()}] test {test_id}: {len(names)} branch(es), building")
        merges, conflicts = self.build(names)
        self.tidy_commit(len(merges))
        rec = {"id": test_id, "round": rnd, "names": list(names), "merged": [m["name"] for m in merges],
               "conflicts": conflicts, "ok": None, "stage": "", "messages": [], "failures": [], "timings": [],
               "head": None, "version": None, "notes_report": [], "message": "", "bundle": None,
               "merges": [{"name": m["name"], "tip": m["tip"]} for m in merges]}
        if conflicts and rnd > 0:
            # a subset that no longer merges says nothing about the checks: the test counts as not run
            rec.update(stage="merge", messages=[f"{c['name']} no longer merges ({', '.join(c['files'][:3])})"
                                                for c in conflicts])
        else:
            notes = write_notes(self.repo, merges, os.path.join(self.out, f"{test_id}.msg"), self.notes_jobs,
                                self.trailer) if merges else None
            if notes:
                git(self.repo, "add", "-u")
                git(self.repo, "commit", "-q", "-F", notes["msg_file"])
                rec.update(version=notes["version"], notes_report=notes["report"],
                           message=open(notes["msg_file"], encoding="utf-8").read())
            good, msgs, stage, fails, timings = self.check()
            rec.update(ok=good, stage=stage, messages=msgs, failures=fails[:3000], timings=timings,
                       head=git(self.repo, "rev-parse", "HEAD").strip())
            if good and merges:
                assert_checkers_from(self.repo, self.base)
                rec["bundle"] = f"{test_id}.bundle"
                git(self.repo, "bundle", "create", os.path.join(self.out, rec["bundle"]), f"{self.base}..{WORK}")
        rec["seconds"] = round(time.time() - t0)
        rec["finished"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        log(test_line(rec))
        return rec


def test_line(rec):
    """One progress line per finished test (time, result, how long, the first failure)."""
    res = {True: "PASS", False: "FAIL (" + rec["stage"] + ")", None: "NOT RUN (" + (rec["stage"] or "?") + ")"}[rec["ok"]]
    times = ", ".join(f"{k} {v} s" for k, v in rec.get("timings", []))
    first = f": {rec['messages'][0][:160]}" if rec["ok"] is not True and rec["messages"] else ""
    return (f"[{stamp()}] test {rec['id']} ({len(rec['names'])} branches): {res} in {rec.get('seconds', '?')} s"
            + (f" ({times})" if times else "") + first)


def results_map(state):
    """{tuple(names): True/False} of the tests that ran (merge-conflict tests count as not run)."""
    return {tuple(t["names"]): t["ok"] for t in state["tests"] if t["ok"] is not None}


def branch_keys_git(repo, base, order, tips):
    """relcore.branch_keys for each branch: the files it changes and the IDs of the data records among them, at the
    branch tip and on main (a deleted or renamed record is named by its old ID)."""
    files = {n: [f for f in git(repo, "diff", "--name-only", "--no-renames", f"{base}...{tips[n]}").split("\n") if f]
             for n in order}
    specs = sorted({f"{rev}:{f}" for n in order for f in files[n] if f.startswith("data/") and f.endswith((".yaml", ".yml"))
                    for rev in (tips[n], base)})
    blobs = {}
    if specs:
        p = subprocess.run(["git", "-C", repo, "cat-file", "--batch"], input=("\n".join(specs) + "\n").encode("utf-8"),
                           capture_output=True)
        out, i = p.stdout, 0
        for spec in specs:
            nl = out.find(b"\n", i)
            if nl < 0:
                break
            head = out[i:nl].split()
            i = nl + 1
            if len(head) == 3 and head[1] == b"blob":     # "<spec> missing" otherwise
                size = int(head[2])
                blobs[spec] = out[i:i + size].decode("utf-8", errors="replace")
                i += size + 1
    keys = {}
    for n in order:
        ids = set()
        for f in files[n]:
            for rev in (tips[n], base):
                m = rc.ID_LINE.search(blobs.get(f"{rev}:{f}", ""))
                if m:
                    ids.add(m.group(1))
        keys[n] = rc.branch_keys(files[n], ids)
    return keys


def summary_round(state, rnd, recs, nxt):
    """One step-summary line per round, written as soon as the round is decided."""
    passed = sum(1 for r in recs if r["ok"] is True)
    failed = sum(1 for r in recs if r["ok"] is False)
    slow = max((r.get("seconds") or 0 for r in recs), default=0)
    what = (f"next: round {rnd + 1}, {len(nxt)} test(s) at once" if nxt else "next: final choice")
    line = (f"- [{stamp()}] round {rnd}: {len(recs)} test(s), {passed} pass, {failed} fail"
            + (f", {len(recs) - passed - failed} not run" if len(recs) - passed - failed else "")
            + f", slowest {slow} s; {what}")
    log(summary([line]))


def decide_state(state, rnd, force_final=False):
    """After round rnd: queue the next round's tests in state['pending'] or write state['final']."""
    order = state["order"]
    kind, v = rc.decide(order, results_map(state), MAX_ROUNDS if force_final else rnd, state["slots"],
                        state.get("suspects") or [], max_rounds=MAX_ROUNDS)
    state["round"] = rnd
    state["fast"] = None
    if kind == "tests":
        state["pending"] = [{"id": f"r{rnd + 1}-{i}", "names": list(t)} for i, t in enumerate(v)]
        state["final"] = None
        if rnd == 0:
            # fast path: the test that settles the search alone if it passes runs as its own job, and the release
            # goes ahead as soon as it passes (relcore.settles_alone)
            i = rc.fast_test(order, results_map(state), v, state["slots"], state.get("suspects") or [],
                             max_rounds=MAX_ROUNDS)
            state["fast"] = state["pending"][i]["id"] if i is not None else None
    else:
        state["pending"] = []
        state["final"] = {"release": v["release"], "rejected": {n: list(k) for n, k in v["rejected"].items()},
                          "deferred": v["deferred"]}
    summary_round(state, rnd, [t for t in state["tests"] if t["round"] == rnd], state["pending"])
    return state


def matrix_of(state):
    """The round's matrix jobs: every pending test but the fast-path one (state['fast']), which has its own job."""
    return {"test": [{"id": t["id"], "size": len(t["names"])} for t in state["pending"]
                     if t["id"] != state.get("fast")]}


def round_outputs(state):
    """Step outputs after a round is decided: next (matrix jobs to run), matrix, fast (the fast-path test id)."""
    m = matrix_of(state)
    gh_output(next="true" if m["test"] else "false", matrix=m, fast=state.get("fast") or "")


def cmd_combine(a):
    """Round 0 on the whole clean set. A local run (no --stage) goes on with the rounds and the final choice here;
    the workflow runs the rounds as matrix jobs (test / decide) and the final choice as its own job (finalize)."""
    repo, out = a.repo, a.out_dir
    os.makedirs(out, exist_ok=True)
    plan = read_json(a.plan)
    base = plan["base"]
    t_start = time.time()
    pre = {}
    for f in a.prechecks or []:
        for r in read_json(f)["results"]:
            pre[r["name"]] = r
    aside = [dict(e) for e in plan["aside"]]
    order = [r["name"] for r in plan["ready"]]
    tips = {r["name"]: r["tip"] for r in plan["ready"]}
    clean = []
    for n in order:
        r = pre.get(n)
        if r is None and a.prechecks:
            aside.append({"name": n, "tip": tips[n], "code": rc.ASIDE_VALIDATE, "reason": "pre-check did not report"})
        elif r is not None and not r["ok"]:
            aside.append({"name": n, "tip": tips[n], "code": r["code"], "reason": r["reason"],
                          "messages": r.get("messages", [])})
        else:
            clean.append(n)
    deferred = [dict(e) for e in plan["deferred"]]
    for n in pin_refs(repo, {n: tips[n] for n in clean}, fetch=a.fetch):
        clean.remove(n)
        deferred.append({"name": n, "reason": "planned tip not available; tried again on the next release"})
    slots = a.bisect_jobs or (plan.get("settings") or {}).get("bisect_jobs") or 10
    state = {"schema": STATE_SCHEMA, "base": base, "mode": plan["mode"], "created": plan["created"],
             "started": t_start, "site_check": not a.no_site, "prechecks": bool(a.prechecks), "slots": int(slots),
             "tips": tips, "aside": aside, "deferred": deferred, "order": [], "tests": [], "pending": [],
             "suspects": [], "blame": None, "round": 0, "final": None,
             "notes_jobs": a.notes_jobs, "trailer": a.trailer}
    b = Builder(repo, base, not a.no_site, out, a.notes_jobs, a.trailer)
    if clean:
        log(f"== round 0: all {len(clean)} clean branches together")
        rec = b.candidate("r0-0", clean, 0)
        for c in rec["conflicts"]:
            deferred.append({"name": c["name"], "reason": "conflicts with another branch of this release in "
                             + ", ".join(c["files"][:5]) + "; tried again on the next release"})
        rec["names"] = rec["merged"]
        state["order"] = list(rec["merged"])
        state["tests"].append(rec)
        if rec["ok"] is False and state["order"]:
            keys = branch_keys_git(repo, base, state["order"], tips)
            bl = rc.blame(rec["failures"], keys, state["order"])
            state["blame"] = {k: bl[k][:20] if isinstance(bl[k], list) else bl[k] for k in bl}
            state["suspects"] = bl["suspects"] if bl["clean"] else []
            log(f"   blame: {len(bl['suspects'])} suspect(s) {bl['suspects'][:8]}, {len(bl['unmapped'])} line(s) "
                f"naming no branch -> {'set the suspects aside and re-test the rest' if bl['clean'] else 'bisect'}")
            summary([f"- blame: {', '.join(bl['suspects'][:8]) or 'none'}"
                     + ("" if bl["clean"] else f" (not clean: {len(bl['unmapped'])} line(s) name no branch;"
                                                " searching by prefixes)")])
        decide_state(state, 0)
    else:
        state["final"] = {"release": [], "rejected": {}, "deferred": []}
    write_json(os.path.join(out, "state.json"), state)
    if state["tests"]:
        write_json(os.path.join(out, "r0-0.json"), state["tests"][0])
    if a.stage == "round0":
        round_outputs(state)
        return 0
    # local run: the rounds one test after another, in this clone
    while state["pending"]:
        rnd = state["round"] + 1
        log(f"== round {rnd}: {len(state['pending'])} test(s)")
        for i, t in enumerate(state["pending"]):
            state["tests"].append(b.candidate(t["id"], t["names"], rnd))
            # one after another, a round can stop early: once every branch is released or proven bad, the
            # remaining tests of the round cannot change the outcome (the matrix jobs run them all at once)
            kind, v = rc.decide(state["order"], results_map(state), rnd, state["slots"], state.get("suspects") or [],
                                max_rounds=MAX_ROUNDS)
            if kind == "final" and not v["deferred"] and i + 1 < len(state["pending"]):
                log(f"   settled after {i + 1} of {len(state['pending'])} test(s); the rest of the round is skipped")
                state["pending"] = state["pending"][:i + 1]
                break
        decide_state(state, rnd)
        write_json(os.path.join(out, "state.json"), state)
    return finalize(state, plan, out, repo)


def cmd_test(a):
    """One test of a round (a matrix job): build and check the candidate, write <id>.json (and <id>.bundle)."""
    state = read_json(a.state)
    t = next((x for x in state["pending"] if x["id"] == a.test_id), None)
    if t is None:
        raise Fail(f"no pending test {a.test_id} in {a.state}")
    os.makedirs(a.out_dir, exist_ok=True)
    missing = pin_refs(a.repo, {n: state["tips"][n] for n in t["names"]}, fetch=a.fetch)
    if missing:
        raise Fail("planned tips not available: " + ", ".join(missing))
    b = Builder(a.repo, state["base"], state["site_check"], a.out_dir, state.get("notes_jobs"), state.get("trailer"))
    rnd = int(t["id"][1:].split("-")[0])
    rec = b.candidate(t["id"], t["names"], rnd)
    write_json(os.path.join(a.out_dir, f"{t['id']}.json"), rec)
    clean_tree(a.repo)
    return 0


def merge_results(state, results_dir):
    """Add the records of the pending tests found in results_dir; a test with no record (its job failed) is recorded
    as not run, so it proves nothing."""
    have = {t["id"] for t in state["tests"]}
    rnd = state["round"] + 1
    for t in state["pending"]:
        if t["id"] in have:
            continue
        path = os.path.join(results_dir or "", f"{t['id']}.json")
        if results_dir and os.path.exists(path):
            rec = read_json(path)
        else:
            rec = {"id": t["id"], "round": rnd, "names": t["names"], "ok": None, "stage": "no result",
                   "messages": ["the test job left no result"], "timings": [], "seconds": None}
        log(test_line(rec))
        state["tests"].append(rec)
    return rnd


def cmd_decide(a):
    """After a round of matrix jobs: record their results, then queue the next round or settle the final choice."""
    state = read_json(a.state)
    if state["pending"] and not state["final"]:
        rnd = merge_results(state, a.results)
        decide_state(state, rnd)
    os.makedirs(a.out_dir, exist_ok=True)
    write_json(os.path.join(a.out_dir, a.name), state)
    round_outputs(state)
    return 0


def cmd_finalize(a):
    """The final choice (workflow job): the last state, the results of a last round if it ran, the chosen bundle."""
    states = sorted(glob.glob(os.path.join(a.states, "state-r*.json")),
                    key=lambda p: int(re.search(r"state-r(\d+)\.json$", p).group(1)))
    if not states:
        raise Fail(f"no state-r<N>.json in {a.states}")
    state = read_json(states[-1])
    if state["pending"] or not state["final"]:
        rnd = merge_results(state, a.results) if state["pending"] else state["round"]
        decide_state(state, rnd, force_final=True)       # the last round: nothing more can run
    os.makedirs(a.out_dir, exist_ok=True)
    return finalize(state, read_json(a.plan), a.out_dir, None, a.results)


def cmd_fast(a):
    """The fast path (workflow job, git and the standard library only): round 0's state plus the result of its
    fast-path test alone. If that test passed and settles the search by itself (relcore.settles_alone), this is the
    final choice, written exactly as finalize writes it (built=true); otherwise nothing is written (built=false)
    and the round's other tests decide as usual."""
    state = read_json(a.state)
    tid = state.get("fast")
    path = os.path.join(a.results or "", f"{tid}.json") if tid else ""
    rec = read_json(path) if tid and os.path.exists(path) else None
    if rec is None or rec.get("ok") is not True or rec.get("id") != tid:
        why = "no fast-path test" if not tid else "the fast-path test left no result" if rec is None else \
            f"the fast-path test did not pass ({rec.get('stage') or 'not run'})"
        log(summary([f"- [{stamp()}] fast path: {why}; the round's other tests decide"]))
        gh_output(built="false")
        return 0
    log(test_line(rec))
    state["tests"].append(rec)
    state["pending"] = [t for t in state["pending"] if t["id"] == tid]
    kind, v = rc.decide(state["order"], results_map(state), 1, state["slots"], state.get("suspects") or [],
                        max_rounds=MAX_ROUNDS)
    if kind != "final" or v["deferred"] or tuple(v["release"]) != tuple(rec["names"]):
        log(summary([f"- [{stamp()}] fast path: {tid} passed but does not settle the release alone; "
                     "the round's other tests decide"]))
        gh_output(built="false")
        return 0
    log(summary([f"- [{stamp()}] fast path: {tid} passed and settles the release; the round's other tests are "
                 "not waited for"]))
    decide_state(state, 1)
    os.makedirs(a.out_dir, exist_ok=True)
    return finalize(state, read_json(a.plan), a.out_dir, None, a.results)


def finalize(state, plan, out, repo, bundles=None):
    """Write result.json, set-aside.json, fix-request.md, commit-message.txt and release.bundle (the chosen
    candidate's own bundle: the tree that passed the full checks)."""
    fin = state["final"]
    by_names = {tuple(t["names"]): t for t in state["tests"] if t["ok"] is True}
    by_id = {t["id"]: t for t in state["tests"]}
    tips = state["tips"]
    aside = [dict(e) for e in state["aside"]]
    deferred = [dict(e) for e in state["deferred"]]
    for n, k in fin["rejected"].items():
        ev = next((t for t in state["tests"] if tuple(t["names"]) == tuple(k) and t["ok"] is False), None)
        site = ev is not None and ev["stage"] == "check_site"
        code = rc.ASIDE_SITE if site else (rc.ASIDE_COMBINED if state["prechecks"] else rc.ASIDE_VALIDATE)
        aside.append({"name": n, "tip": tips[n], "code": code,
                      "reason": ("the site check fails" if site else "validation fails")
                      + " with this branch added to the others", "messages": (ev or {}).get("messages", [])[:12]})
    for n in fin["deferred"]:
        deferred.append({"name": n, "reason": "not in the largest set that passed within the search rounds; "
                                              "tried again on the next release"})
    chosen = by_names.get(tuple(fin["release"])) if fin["release"] else None
    result = {"base": state["base"], "mode": state["mode"], "head": None, "version": None, "merged": [],
              "rounds": state["round"], "tests": [{k: t.get(k) for k in ("id", "round", "ok", "stage", "seconds",
                                                                         "timings", "finished")}
                                                  | {"size": len(t["names"])} for t in state["tests"]],
              "blame": state.get("blame")}
    if fin["release"] and chosen is None:
        raise Fail("the chosen set has no passing test record")
    if chosen:
        src = os.path.join(bundles or out, chosen["bundle"])
        if not os.path.exists(src):
            raise Fail(f"the bundle of test {chosen['id']} is missing ({src})")
        if os.path.abspath(src) != os.path.abspath(os.path.join(out, "release.bundle")):
            shutil.copy(src, os.path.join(out, "release.bundle"))
        with open(os.path.join(out, "commit-message.txt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(chosen["message"])
        result.update(head=chosen["head"], version=chosen["version"], notes_report=chosen["notes_report"],
                      merged=chosen["merges"], message=chosen["message"], chosen_test=chosen["id"])
        if repo:                                       # local run: leave the release on WORK, as before
            clean_tree(repo)
            git(repo, "fetch", "-q", os.path.join(out, "release.bundle"), f"refs/heads/{WORK}:refs/release/candidate")
            git(repo, "checkout", "-q", "-B", WORK, "refs/release/candidate")
    elif state["tests"] and not any(t["ok"] for t in state["tests"]) and (state.get("blame") or {}).get("owned"):
        raise Fail("no candidate passed and the release-owned files fail: the release notes do not validate: "
                   + "; ".join(state["blame"]["owned"][:5]))
    elif repo:
        clean_tree(repo)
    result["aside"] = aside
    result["deferred"] = deferred
    result["seconds"] = round(time.time() - state.get("started", time.time()))
    write_json(os.path.join(out, "result.json"), result)
    write_aside(out, plan, aside, result)
    lines = [f"## Release {'built: ' + result['version'] if result['version'] else 'not built'} ({state['mode']})", "",
             f"- base `{state['base'][:10]}`, head `{(result['head'] or '')[:10]}`, {result['seconds']} s since round 0"
             f" began, {state['round']} search round(s) after it",
             f"- merged {len(result['merged'])}, set aside {len(aside)}, waiting {len(deferred)}"]
    lines += [""] + table([(t["id"], len(t["names"]), {True: "pass", False: "fail", None: "not run"}[t["ok"]],
                            t["stage"], t.get("seconds"), ", ".join(f"{k} {v} s" for k, v in t.get("timings", [])))
                           for t in state["tests"]], ["test", "branches", "result", "stage", "s", "check times"])
    lines += [""] + table([(m["name"], m["tip"][:8]) for m in result["merged"]], ["merged", "tip"])
    lines += [""] + table([(e["name"], e["code"], e["reason"]) for e in aside], ["set aside", "code", "reason"])
    lines += [""] + table([(e["name"], e["reason"]) for e in deferred], ["waits", "reason"])
    if result["version"]:
        lines += ["", "Release notes report:", ""] + [f"    {l}" for l in result["notes_report"]]
    log(summary(lines))
    gh_output(built="true" if result["version"] else "false", head=result["head"] or "",
              version=result["version"] or "", more="true" if deferred else "false")
    return 0


def write_notes(repo, merges, msg_dest, notes_jobs=None, trailer=None):
    """Run release_notes.py on the merged set. Leaves VERSION, README.md, RELEASE_NOTES.md changed, not committed;
    the commit message goes to msg_dest."""
    tmp = tempfile.mkdtemp(prefix="relnotes-")
    try:
        spec = {"repo": repo, "msg": os.path.join(tmp, "msg.txt"), "report": os.path.join(tmp, "report.txt"),
                "branches": merges}
        if notes_jobs:
            spec["jobs"] = notes_jobs
        if trailer is not None:
            spec["trailer"] = trailer
        write_json(os.path.join(tmp, "spec.json"), spec)
        p = subprocess.run([sys.executable, "-P", os.path.join(HERE, "release_notes.py"), os.path.join(tmp, "spec.json")],
                           capture_output=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1"})
        if p.returncode:
            raise Fail("release notes failed: " + (p.stderr or p.stdout)[-800:])
        rep = open(spec["report"], encoding="utf-8").read().splitlines()
        shutil.copy(spec["msg"], msg_dest)
        return {"version": rep[0], "report": rep[1:], "msg_file": msg_dest}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def write_aside(out, plan, aside, result):
    """set-aside.json (machine-readable hand-off) and fix-request.md (one fix task for a worker)."""
    run_url = ""
    if os.environ.get("GITHUB_RUN_ID"):
        run_url = (f"{os.environ.get('GITHUB_SERVER_URL', 'https://github.com')}/{os.environ.get('GITHUB_REPOSITORY')}"
                   f"/actions/runs/{os.environ['GITHUB_RUN_ID']}")
    entries = []
    for e in aside + [dict(x, carried=True) for x in plan.get("still_aside", [])]:
        entries.append({"name": e["name"], "ref": f"build/{e['name']}", "tip": e.get("tip", ""), "code": e["code"],
                        "fixable": e["code"] in rc.FIXABLE, "reason": e.get("reason", ""),
                        "messages": e.get("messages", [])[:12], "key": f"{e['name']}@{(e.get('tip') or '')[:12]}",
                        "first_seen": e.get("first_seen") or plan["created"]})
    doc = {"schema": 1, "created": plan["created"], "mode": plan["mode"], "base": plan["base"],
           "release_head": result.get("head"), "release_version": result.get("version"), "run_url": run_url,
           "branches": entries}
    write_json(os.path.join(out, "set-aside.json"), doc)
    fix = [e for e in entries if e["fixable"]]
    with open(os.path.join(out, "fix-request.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(fix_request(doc, fix))


def fix_request(doc, fix):
    if not fix:
        return "No branches need a fix.\n"
    names = ", ".join(e["name"] for e in fix)
    stamp = doc["created"][:16].replace("-", "").replace("T", "").replace(":", "")
    lines = [
        "## Task: fix build branches the auto-release set aside",
        "",
        f"Branches: {names} (each is origin/build/<name>). Release base: `{doc['base'][:12]}`"
        + (f", release run: {doc['run_url']}" if doc["run_url"] else "") + ".",
        f"Work on a new branch `build/relfix{stamp}` made from origin/main, and push only that branch. Do not push main:",
        "the auto-release picks up the fix branch on its next run, and the branches it merges count as released.",
        "",
        "1. `git fetch origin main` and each `build/<name>`; start from origin/main; `git merge --no-edit origin/build/<name>` "
        "for each branch below, in order.",
        "2. Conflicts: schema/vocab/*.yaml lists = keep every term from both sides (no duplicates, valid YAML). Generated "
        "sections (counts / releases / media blocks) = take either side, tidy regenerates them. Data records "
        "(data/**.yaml) = merge field by field: keep every fact, ref, member and alias from both sides; for short scalar "
        "fields pick the more complete correct one, never concatenate. Write-ups and narratives = keep both sides' rows "
        "and paragraphs in order. Never drop a member or a conflict.",
        "3. Run `python build/tidy.py`, then `python validate/validate.py` (0 errors), then "
        "`python site/check_site.py --changed-since origin/main` (seconds) and `python site/check_site.py` "
        "(0 problems). Fix the records, not the checks: never change validate/, build/, site/, tools/ or .github/.",
        "4. Do not edit VERSION, README.md or RELEASE_NOTES.md; the release writes them.",
        "5. Commit with a clear message; add a paragraph starting `Release-Note:` that says in one or two neutral "
        "sentences what the fix branch merges and what was fixed.",
        "6. Push `build/relfix" + stamp + "`. If a branch cannot be fixed without a judgement call, leave it out and "
        "say why in the commit message.",
        "",
        "What the release saw:",
        "",
    ]
    for e in fix:
        lines.append(f"- `{e['name']}` at `{e['tip'][:12]}`: {e['code']}: {e['reason']}")
        lines += [f"    {m}" for m in e["messages"][:8]]
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------- verify (push job)
def cmd_verify(a):
    repo = a.repo
    git(repo, "bundle", "verify", "-q", a.bundle)
    heads = git(repo, "bundle", "list-heads", a.bundle).split()
    ref = f"refs/heads/{WORK}"
    if ref not in heads:
        raise Fail(f"bundle has no {ref}")
    git(repo, "fetch", "-q", a.bundle, f"{ref}:refs/release/candidate")
    head = git(repo, "rev-parse", "refs/release/candidate").strip()
    if a.head and head != a.head:
        raise Fail(f"bundle head {head} is not the built head {a.head}")
    on_top = ok(repo, "merge-base", "--is-ancestor", a.base, head)
    changed = [f for f in git(repo, "diff", "--name-only", "--no-renames", a.base, head).split("\n") if f]
    protected = [f for f in changed if f.startswith(rc.PROTECTED_PREFIXES)]
    remote = git(repo, "ls-remote", "origin", "refs/heads/main").split()[:1]
    remote = remote[0] if remote else ""
    decision, why = rc.push_decision(a.base, remote, on_top, protected, a.attempt)
    log(f"{decision}: {why}")
    gh_output(decision=decision, head=head)
    summary([f"## Push check: {decision}", "", f"- {why}", f"- base `{a.base[:10]}`, main now `{remote[:10]}`, "
             f"release `{head[:10]}`, {len(changed)} files changed"])
    return 0 if decision in ("push", "restart") else 1


# ---------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("plan")
    p.add_argument("--repo", default=".")
    p.add_argument("--out", required=True)
    p.add_argument("--event", default="workflow_dispatch")
    p.add_argument("--dry-run-input", default="true")
    p.add_argument("--ref", default="refs/heads/main")
    p.add_argument("--mode", choices=["off", "dry", "live"], help="override (local runs)")
    p.add_argument("--force", action="store_true")
    p.add_argument("--branches", default="", help="only these names (comma or space separated)")
    p.add_argument("--base", help="build on this commit instead of origin/main (local dry runs)")
    p.add_argument("--previous", help="set-aside.json of the last live run")
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--now", help="pretend it is this time (tests)")

    p = sub.add_parser("precheck")
    p.add_argument("--repo", default=".")
    p.add_argument("--plan", required=True)
    p.add_argument("--group", type=int, required=True)
    p.add_argument("--fetch", action="store_true", help="fetch planned tips that are not here yet")
    p.add_argument("--out", required=True)
    p.add_argument("--full", action="store_true", help="full validate instead of --changed-since")
    p.add_argument("--no-pages", action="store_true",
                   help="skip the one-page site checks (check_site.py --changed-since) on each branch's pages")

    p = sub.add_parser("base")
    p.add_argument("--repo", default=".")
    p.add_argument("--base", required=True)
    p.add_argument("--out", required=True)

    p = sub.add_parser("combine")
    p.add_argument("--repo", default=".")
    p.add_argument("--plan", required=True)
    p.add_argument("--prechecks", nargs="*", default=[])
    p.add_argument("--out-dir", required=True)
    p.add_argument("--no-site", action="store_true")
    p.add_argument("--fetch", action="store_true", help="fetch planned tips that are not here yet")
    p.add_argument("--notes-jobs", help="folder of build job results for the notes (parity with the old script)")
    p.add_argument("--trailer", help="last line of the release commit message ('' for none)")
    p.add_argument("--stage", choices=["round0"], help="workflow: stop after round 0 (the rounds run as matrix jobs)")
    p.add_argument("--bisect-jobs", type=int, help="tests per search round (default: the plan's RELEASE_BISECT_JOBS)")

    p = sub.add_parser("test", help="one test of a search round (matrix job)")
    p.add_argument("--repo", default=".")
    p.add_argument("--state", required=True)
    p.add_argument("--test-id", required=True)
    p.add_argument("--out-dir", required=True)
    p.add_argument("--fetch", action="store_true", help="fetch planned tips that are not here yet")

    p = sub.add_parser("decide", help="after a round: record the results, queue the next round or settle")
    p.add_argument("--repo", default=".")
    p.add_argument("--state", required=True)
    p.add_argument("--results", help="folder with the round's <test-id>.json files")
    p.add_argument("--out-dir", required=True)
    p.add_argument("--name", default="state.json", help="file name of the new state in --out-dir")

    p = sub.add_parser("finalize", help="the final choice: release.bundle, result.json, set-aside.json")
    p.add_argument("--repo", default=".")
    p.add_argument("--plan", required=True)
    p.add_argument("--states", required=True, help="folder with state-r<N>.json files (the highest N is used)")
    p.add_argument("--results", help="folder with every test's <test-id>.json and <test-id>.bundle")
    p.add_argument("--out-dir", required=True)

    p = sub.add_parser("fast", help="the fast path: settle the release from round 0 and its fast-path test alone")
    p.add_argument("--repo", default=".")
    p.add_argument("--plan", required=True)
    p.add_argument("--state", required=True, help="round 0's state (state-r0.json)")
    p.add_argument("--results", required=True, help="folder with the fast-path test's <test-id>.json and .bundle")
    p.add_argument("--out-dir", required=True)

    p = sub.add_parser("verify")
    p.add_argument("--repo", default=".")
    p.add_argument("--bundle", required=True)
    p.add_argument("--base", required=True)
    p.add_argument("--head")
    p.add_argument("--attempt", type=int, default=1)

    a = ap.parse_args(argv)
    a.repo = os.path.abspath(a.repo)
    try:
        return {"plan": cmd_plan, "precheck": cmd_precheck, "base": cmd_base, "combine": cmd_combine,
                "test": cmd_test, "decide": cmd_decide, "finalize": cmd_finalize, "fast": cmd_fast,
                "verify": cmd_verify}[a.cmd](a)
    except Fail as e:
        log(summary(["## Release stopped", "", f"    {e}"]))
        return 2


if __name__ == "__main__":
    sys.exit(main())
