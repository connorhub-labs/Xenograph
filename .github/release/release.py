#!/usr/bin/env python3
"""Merge finished build/<name> branches into main: the engine of .github/workflows/auto-release.yml.

Commands (each writes JSON for the next step and Markdown for the job summary):
  plan      find build/* branches not yet in main, apply hold / quiet / protected-path rules and the cadence,
            split the ready ones into groups for parallel pre-checks
  precheck  for each branch of one group: main + that branch, generated-block conflicts through the resolver,
            tidy, incremental validate. Says which branches are clean on their own
  base      tidy --check and full validate on main (main must validate before a release)
  combine   merge every clean branch onto main in order, tidy, write the release notes and VERSION, validate once
            and check the site once; only if that fails, split the set to find the branches that break it.
            Writes release.bundle (main..release), result.json, set-aside.json and fix-request.md
  verify    (push job) check a bundle before it is pushed: descends from the main it was built on, changes no
            protected path, main has not moved. Runs git only, never code from the branches

The checks (build/tidy.py, validate/validate.py, site/check_site.py) always run from main's copy: a branch that
changes .github/, validate/, build/, site/ or tools/ is never merged (relcore.PROTECTED_PREFIXES), and before any
check runs, release.py confirms those folders are byte-identical to main.

Local dry run on a clone: see .github/release/README.md.
"""
from __future__ import annotations

import argparse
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
                     "precheck_jobs": settings.precheck_jobs, "hold_count": len(settings.hold)},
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
def merge_one(repo, name, check_in_resolver):
    """git merge --no-ff --no-commit, then the resolver. Returns (True, files) or (False, conflicted files)."""
    p = git(repo, "merge", "--no-ff", "--no-commit", ref_of(name), check=False)
    if "Automatic merge failed" not in (p.stdout + p.stderr) and p.returncode not in (0, 1):
        return False, [f"merge failed: {(p.stderr or p.stdout).strip()[:300]}"]
    files = [f for f in git(repo, "diff", "--name-only", "--diff-filter=U").split("\n") if f]
    if not files and p.returncode == 0:
        return True, []
    args = [sys.executable, os.path.join(HERE, "resolve_generated.py"), repo] + ([] if check_in_resolver else ["--no-check"])
    r = subprocess.run(args, capture_output=True, encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONUTF8": "1"})
    for line in (r.stdout + r.stderr).splitlines():
        log(f"    resolve: {line}")
    if r.returncode == 0:
        return True, files
    return False, files or ["(merge failed without conflicted files)"]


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
        good, msgs, secs = check_data(repo, base, incremental=not a.full)
        results.append({"name": name, "ok": good, "code": None if good else rc.ASIDE_VALIDATE,
                        "reason": "" if good else "validation fails on main + this branch",
                        "resolved": files, "messages": msgs, "seconds": round(time.time() - t0)})
        log(f"   {'ok' if good else 'FAILS'} in {round(time.time() - t0)}s: {msgs[-1]}")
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
class Builder:
    """Builds main + a list of branches on WORK, checks it, caches results by branch list."""

    def __init__(self, repo, base, site_check):
        self.repo, self.base, self.site_check = repo, base, site_check
        self.cache = {}          # tuple(names) -> dict(ok, head, merges, conflicts, messages)
        self.timings = []

    def build(self, names):
        """Merge names in order onto base. Branches that no longer merge on top of the earlier ones are dropped
        (returned in 'conflicts'). Then tidy; tidy's changes become their own commit."""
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

    def check(self, with_site):
        """validate (and the site check) on the current tree. Returns (ok, messages)."""
        assert_checkers_from(self.repo, self.base)
        r, vl, t = py(self.repo, "validate/validate.py", "-q")
        self.timings.append(("validate", round(t)))
        last = [l for l in vl if "files checked" in l][-1:]
        if r or not last:
            return False, errors_of(vl) + last, "validate"
        msgs = last
        if with_site and self.site_check:
            r, sl, t = py(self.repo, "site/check_site.py")
            self.timings.append(("check_site", round(t)))
            # "missing stubs/index.html" is a known Windows-only artefact (local dry runs); Linux never has it
            fails = [l for l in sl if re.match(r"^FAIL |^Traceback|Error:", l)
                     and not re.match(r"^FAIL missing stubs/index\.html", l)]
            sumline = [l for l in sl if "pages checked" in l][-1:]
            if fails or not sumline:
                return False, fails[:15] + sumline, "check_site"
            msgs += sumline
        return True, msgs, ""

    def test(self, names, with_site):
        key = (tuple(names), with_site)
        if key in self.cache:
            return self.cache[key]["ok"]
        merges, conflicts = self.build(names)
        self.tidy_commit(len(merges))
        good, msgs, stage = self.check(with_site)
        self.cache[key] = {"ok": good and not conflicts, "head": git(self.repo, "rev-parse", "HEAD").strip(),
                           "merges": merges, "conflicts": conflicts, "messages": msgs, "stage": stage}
        log(f"   test of {len(names)} branch(es): {'pass' if good else 'FAIL (' + stage + ')'}"
            + (f", {len(conflicts)} no longer merge" if conflicts else ""))
        return self.cache[key]["ok"]


def cmd_combine(a):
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
    b = Builder(repo, base, site_check=not a.no_site)
    result = {"base": base, "mode": plan["mode"], "head": None, "version": None, "merged": [], "timings": b.timings}

    final_names = []
    if clean:
        log(f"== combined test of {len(clean)} branches")
        # first: everything together, release notes included, one validate and one site check
        merges, conflicts = b.build(clean)
        for c in conflicts:
            deferred.append({"name": c["name"], "reason": "conflicts with another branch of this release in "
                             + ", ".join(c["files"][:5]) + "; tried again on the next release"})
        names_in = [m["name"] for m in merges]
        b.tidy_commit(len(merges))
        notes = write_notes(repo, merges, out, a)
        good, msgs, stage = b.check(with_site=True)
        if good:
            final_names, final_merges = names_in, merges
        else:
            log(f"   combined set fails ({stage}): {msgs[:3]}; finding the branches that break it")
            # were the notes the problem? test the merges alone
            if b.test(names_in, with_site=True):
                raise Fail("the release notes do not validate: " + "; ".join(msgs[:5]))
            for with_site in (False, True):
                acc, rej, calls = rc.bisect(names_in, lambda lst: b.test(lst, with_site))
                for n in rej:
                    # the message of the smallest failing test that added n
                    code = rc.ASIDE_SITE if with_site else (rc.ASIDE_COMBINED if a.prechecks else rc.ASIDE_VALIDATE)
                    aside.append({"name": n, "tip": tips[n], "code": code,
                                  "reason": ("the site check fails" if with_site else "validation fails")
                                  + " with this branch added to the others", "messages": failing_messages(b, n)})
                log(f"   bisect ({'site' if with_site else 'validate'}): {len(calls)} test(s), "
                    f"{len(rej)} branch(es) set aside")
                names_in = acc
                if not names_in:
                    break
            final_names = names_in
            if final_names:
                merges, conflicts = b.build(final_names)
                if conflicts:
                    raise Fail("a branch that merged in the tests no longer merges: " + str(conflicts))
                b.tidy_commit(len(merges))
                notes = write_notes(repo, merges, out, a)
                good, msgs, stage = b.check(with_site=True)
                if not good:
                    raise Fail(f"the final set fails ({stage}): " + "; ".join(msgs[:5]))
                final_merges = merges

    if final_names:
        git(repo, "add", "-u")
        git(repo, "commit", "-q", "-F", notes["msg_file"])
        head = git(repo, "rev-parse", "HEAD").strip()
        assert_checkers_from(repo, base)
        git(repo, "bundle", "create", os.path.join(out, "release.bundle"), f"{base}..{WORK}")
        result.update(head=head, version=notes["version"], notes_report=notes["report"],
                      merged=[{"name": m["name"], "tip": m["tip"]} for m in final_merges],
                      message=open(notes["msg_file"], encoding="utf-8").read())
    result["aside"] = aside
    result["deferred"] = deferred
    result["seconds"] = round(time.time() - t_start)
    write_json(os.path.join(out, "result.json"), result)
    write_aside(out, plan, aside, result)
    lines = [f"## Release {'built: ' + result['version'] if result['version'] else 'not built'} ({plan['mode']})", "",
             f"- base `{base[:10]}`, head `{(result['head'] or '')[:10]}`, {result['seconds']} s",
             f"- merged {len(result['merged'])}, set aside {len(aside)}, waiting {len(deferred)}",
             "- check times: " + ", ".join(f"{k} {v} s" for k, v in b.timings)]
    lines += [""] + table([(m["name"], m["tip"][:8]) for m in result["merged"]], ["merged", "tip"])
    lines += [""] + table([(e["name"], e["code"], e["reason"]) for e in aside], ["set aside", "code", "reason"])
    lines += [""] + table([(e["name"], e["reason"]) for e in deferred], ["waits", "reason"])
    if result["version"]:
        lines += ["", "Release notes report:", ""] + [f"    {l}" for l in result["notes_report"]]
    log(summary(lines))
    gh_output(built="true" if result["version"] else "false", head=result["head"] or "", version=result["version"] or "")
    return 0


def failing_messages(b, name):
    best = None
    for (names, _site), r in b.cache.items():
        if not r["ok"] and name in names and (best is None or len(names) < len(best[0])):
            best = (names, r)
    return best[1]["messages"][:12] if best else []


def write_notes(repo, merges, out, a):
    """Run release_notes.py on the merged set. Leaves VERSION, README.md, RELEASE_NOTES.md changed, not committed."""
    tmp = tempfile.mkdtemp(prefix="relnotes-")
    try:
        spec = {"repo": repo, "msg": os.path.join(tmp, "msg.txt"), "report": os.path.join(tmp, "report.txt"),
                "branches": merges}
        if a.notes_jobs:
            spec["jobs"] = a.notes_jobs
        if a.trailer is not None:
            spec["trailer"] = a.trailer
        write_json(os.path.join(tmp, "spec.json"), spec)
        p = subprocess.run([sys.executable, "-P", os.path.join(HERE, "release_notes.py"), os.path.join(tmp, "spec.json")],
                           capture_output=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONUTF8": "1"})
        if p.returncode:
            raise Fail("release notes failed: " + (p.stderr or p.stdout)[-800:])
        rep = open(spec["report"], encoding="utf-8").read().splitlines()
        shutil.copy(spec["msg"], os.path.join(out, "commit-message.txt"))
        return {"version": rep[0], "report": rep[1:], "msg_file": os.path.join(out, "commit-message.txt")}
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
        "3. Run `python build/tidy.py`, then `python validate/validate.py` (0 errors), then `python site/check_site.py` "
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
                "verify": cmd_verify}[a.cmd](a)
    except Fail as e:
        log(summary(["## Release stopped", "", f"    {e}"]))
        return 2


if __name__ == "__main__":
    sys.exit(main())
