#!/usr/bin/env python3
"""Finish a release merge when the only conflicts are in blocks that build/tidy.py generates.

Use, after `git merge --no-ff --no-commit <branch>` (conflicted or not):
    python resolve_generated.py <repo> [--no-check]
Exit 0: conflicts resolved, tidy run, validation passed, all staged. The caller commits.
    With --no-check, tidy and validate are not run here: the caller checks the combined result once
    (release.py merges many branches and validates them together).
Exit 2: needs judgement. The caller runs `git merge --abort` and sets the branch aside.
Exit 3: no merge in progress, or the tool itself failed. Treat like 2.

Generated blocks live inside hand-written files, so a whole side is never taken. In each conflicted .md the
generated blocks are made equal on all three sides, the rest is merged three ways, and any conflict left in the
hand-written text means exit 2. YAML and every other conflicted file also mean exit 2.
Start from a clean working tree: after a failed tidy or validate, unstaged changes are discarded.
"""
import os, re, subprocess, sys, tempfile

import yaml

BLOCK = re.compile(rb"(<!-- xenograph:(counts|releases|media)(?: ([a-z0-9-]+))? -->\r?\n)(.*?)(<!-- /xenograph:\2 -->)", re.S)


def git(repo, *args, check=True):
    p = subprocess.run(["git", "-C", repo, *args], capture_output=True)
    if check and p.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.decode(errors='replace').strip()}")
    return p


def stubs(repo):
    """IDs of stub events: tidy leaves their counts blocks alone, so those blocks are not generated."""
    out = set()
    for root, _dirs, files in os.walk(os.path.join(repo, "data", "events")):
        for f in files:
            if f.endswith(".yaml"):
                try:
                    with open(os.path.join(root, f), encoding="utf-8") as fh:
                        d = yaml.safe_load(fh)
                except yaml.YAMLError:
                    continue          # a conflicted record; the merge is set aside for it anyway
                if isinstance(d, dict) and d.get("record_status") == "stub":
                    out.add(str(d.get("id")))
    return out


def key(m):
    return (m.group(2), m.group(3))


def merge_text(repo, path, stages, skip):
    """The merged bytes, or None if the hand-written text conflicts."""
    base, ours, theirs = (git(repo, "cat-file", "blob", stages[n]).stdout if n in stages else b"" for n in (1, 2, 3))
    gen = lambda m: not (m.group(2) == b"counts" and (m.group(3) or b"").decode() in skip)
    bodies = {}
    for side in (theirs, ours):                     # ours wins; a block only theirs has keeps theirs
        bodies.update({key(m): m.group(4) for m in BLOCK.finditer(side) if gen(m)})
    if not bodies:
        return None
    level = lambda t: BLOCK.sub(lambda m: m.group(1) + bodies.get(key(m), m.group(4)) + m.group(5), t)
    with tempfile.TemporaryDirectory() as tmp:
        names = []
        for name, text in (("ours", ours), ("base", base), ("theirs", theirs)):
            names.append(os.path.join(tmp, name))
            with open(names[-1], "wb") as fh:
                fh.write(level(text))
        p = subprocess.run(["git", "merge-file", "-p", *names], capture_output=True)
    return p.stdout if p.returncode == 0 else None


def resolve(repo, check=True):
    if git(repo, "rev-parse", "-q", "--verify", "MERGE_HEAD", check=False).returncode:
        print("no merge in progress")
        return 3
    unmerged = {}
    for rec in git(repo, "ls-files", "-u", "-z").stdout.split(b"\0"):
        if rec:
            meta, path = rec.split(b"\t", 1)
            _mode, sha, stage = meta.decode().split()
            unmerged.setdefault(path.decode(), {})[int(stage)] = sha

    skip = stubs(repo)
    merged, hard = {}, []
    for path, stages in sorted(unmerged.items()):
        new = None
        if path.startswith("docs/") and path.endswith(".md") and 2 in stages and 3 in stages:
            new = merge_text(repo, path, stages, skip)
        if new is None:
            hard.append(path)
        else:
            merged[path] = new
    if hard:                                        # decide before writing anything
        print("needs judgement: " + ", ".join(hard))
        return 2

    for path, new in merged.items():
        with open(os.path.join(repo, path), "wb") as fh:
            fh.write(new)
        git(repo, "add", "--", path)
        print(f"resolved generated block(s): {path}")

    for script in (("build/tidy.py", "validate/validate.py") if check else ()):
        p =subprocess.run([sys.executable, script], cwd=repo, capture_output=True,
                           env={**os.environ, "PYTHONIOENCODING": "utf-8"})
        if p.returncode:
            lines = (p.stdout + p.stderr).decode("utf-8", errors="replace").splitlines()
            print(f"{script} failed (exit {p.returncode}):")
            print("\n".join([l for l in lines if "error" in l.lower() or "tidy" in l.lower()][-20:] or lines[-20:]))
            git(repo, "checkout", "--", ".")        # drop tidy's edits so `merge --abort` leaves a clean tree
            return 2
    git(repo, "add", "-u")
    print("ok: ready to commit")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(resolve(os.path.abspath(sys.argv[1]), check="--no-check" not in sys.argv[2:]))
    except Exception as e:                          # never let a crash look like success
        print(f"resolver failed: {e}")
        sys.exit(3)
