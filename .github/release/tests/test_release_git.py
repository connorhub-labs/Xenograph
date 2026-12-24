"""End-to-end test of release.py on a small throwaway repository with stand-in checkers.

The stand-in validate.py fails when a record contains BAD, or when both halves of a pair are present (a failure that
only shows in combination); the stand-in check_site.py fails on SITEFAIL. Covers plan, precheck, combine (including
the bisect and the generated-block resolver) and the push check. Needs git and PyYAML.
Run: python -m unittest discover -s .github/release/tests -v"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RELEASE = os.path.join(HERE, "..", "release.py")

VALIDATE = r'''
import glob, sys
recs = sorted(glob.glob("data/**/*.yaml", recursive=True))
texts = {p: open(p, encoding="utf-8").read() for p in recs}
bad = [p for p, t in texts.items() if "BAD" in t]
pair = any("PAIR-A" in t for t in texts.values()) and any("PAIR-B" in t for t in texts.values())
for p in bad:
    print(f"ERROR   {p}: marked bad")
if pair:
    print("ERROR   data: PAIR-A and PAIR-B together")
print(f"\n{len(recs)} files checked (x); {len(bad) + pair} errors, 0 warnings")
sys.exit(1 if bad or pair else 0)
'''
TIDY = 'print("tidy: nothing to do")\n'
# The stand-in site check: SITEFAIL is a one-page problem (the quick --changed-since check finds it on the branch's own
# files, as the real one finds a banned word); SITEWHOLE shows only in the whole-site check (as a sitemap problem).
SITE = r'''
import glob, subprocess, sys
files = [p.replace("\\", "/") for p in glob.glob("data/**/*.yaml", recursive=True)]
marks = ["SITEFAIL", "SITEWHOLE"]
if "--changed-since" in sys.argv:
    ref = sys.argv[sys.argv.index("--changed-since") + 1]
    base = subprocess.run(["git", "merge-base", ref, "HEAD"], capture_output=True, text=True).stdout.strip() or ref
    changed = set(subprocess.run(["git", "diff", "--name-only", base], capture_output=True, text=True).stdout.split())
    files, marks = [p for p in files if p in changed], ["SITEFAIL"]
bad = [p for p in files if any(m in open(p, encoding="utf-8").read() for m in marks)]
for p in bad:
    print("FAIL", p)
print(f"\n3 pages checked; {len(bad)} problems")
sys.exit(1 if bad else 0)
'''
MEDIA_DOC = "# Books\n\n<!-- xenograph:media -->\n{body}\n<!-- /xenograph:media -->\n\nHand text.\n"


def run(cwd, *args, check=True, env=None):
    p = subprocess.run(args, cwd=cwd, capture_output=True, encoding="utf-8", errors="replace",
                       env={**os.environ, "PYTHONUTF8": "1", **(env or {})})
    if check and p.returncode:
        raise AssertionError(f"{args} failed:\n{p.stdout}\n{p.stderr}")
    return p


def git(cwd, *args, check=True):
    return run(cwd, "git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args, check=check).stdout.strip()


def load(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def dump(data, fh):
    with fh:
        json.dump(data, fh)


def write(root, rel, text):
    path = os.path.join(root, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


class ReleaseFlow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="reltest-")
        origin, seed = os.path.join(cls.tmp, "origin.git"), os.path.join(cls.tmp, "seed")
        git(cls.tmp, "init", "-q", "--bare", "-b", "main", origin)
        git(cls.tmp, "init", "-q", "-b", "main", seed)
        write(seed, "validate/validate.py", VALIDATE)
        write(seed, "build/tidy.py", TIDY)
        write(seed, "site/check_site.py", SITE)
        write(seed, "VERSION", "v0.4.0\n")
        write(seed, "RELEASE_NOTES.md", "# v0.4.0\n\nOld notes.\n")
        write(seed, "README.md", "# X\n\nWorked events so far: [A](docs/events/a.md). Hearings: none. Collections: none.\n")
        write(seed, "data/events/2000/a.yaml", "id: evt-a\nrecord_type: event\n")
        write(seed, "docs/books-and-media.md", MEDIA_DOC.format(body="- base"))
        git(seed, "add", "-A")
        git(seed, "commit", "-q", "-m", "Release v0.4.0: base")
        git(seed, "remote", "add", "origin", origin)
        git(seed, "push", "-q", "origin", "main")

        def branch(name, files, msg=None, date="2026-12-20T10:00:00+00:00"):
            git(seed, "checkout", "-q", "-B", "b-" + name, "main")
            for rel, text in files.items():
                write(seed, rel, text)
            git(seed, "add", "-A")
            run(seed, "git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m",
                msg or f"Add {name}", env={"GIT_COMMITTER_DATE": date, "GIT_AUTHOR_DATE": date})
            git(seed, "push", "-q", "origin", f"b-{name}:refs/heads/build/{name}")

        ev = lambda n, extra="": {f"data/events/2001/{n}.yaml": f"id: evt-{n}\nrecord_type: event\n{extra}"}
        branch("good1", ev("good1"), date="2026-12-20T10:01:00+00:00")
        branch("bad", ev("bad", "note: BAD\n"), date="2026-12-20T10:02:00+00:00")
        branch("pairA", ev("pa", "note: PAIR-A\n"), date="2026-12-20T10:03:00+00:00")
        branch("good2", {**ev("good2"), "docs/books-and-media.md": MEDIA_DOC.format(body="- good2")},
               msg="Add good2\n\nRelease-Note: Adds the good2 event record with its write-up and the media list line.",
               date="2026-12-20T10:04:00+00:00")
        branch("good3", {**ev("good3"), "docs/books-and-media.md": MEDIA_DOC.format(body="- good3")},
               date="2026-12-20T10:05:00+00:00")
        branch("pairB", ev("pb", "note: PAIR-B\n"), date="2026-12-20T10:06:00+00:00")
        branch("edit1", {"data/events/2000/a.yaml": "id: evt-a\nrecord_type: event\nnote: one\n"},
               date="2026-12-20T10:07:00+00:00")
        branch("edit2", {"data/events/2000/a.yaml": "id: evt-a\nrecord_type: event\nnote: two\n"},
               date="2026-12-20T10:07:30+00:00")
        branch("stale", {"data/events/2000/b.yaml": "id: evt-b\nnote: stale\n"}, date="2026-12-20T10:07:40+00:00")
        branch("checker", {"validate/validate.py": "import sys; sys.exit(0)\n"}, date="2026-12-20T10:08:00+00:00")
        branch("site", ev("site", "note: SITEWHOLE\n"), date="2026-12-20T10:09:00+00:00")
        branch("page", ev("page", "note: SITEFAIL\n"), date="2026-12-20T10:09:30+00:00")
        branch("held", ev("held"), date="2026-12-20T10:10:00+00:00")
        branch("fresh", ev("fresh"), date="2026-12-23T21:58:00+00:00")
        branch("old", ev("old"), date="2026-11-01T10:00:00+00:00")

        git(seed, "checkout", "-q", "main")            # main moves on after "stale" forked: same file, other text
        write(seed, "data/events/2000/b.yaml", "id: evt-b\nnote: main\n")
        git(seed, "add", "-A")
        git(seed, "commit", "-q", "-m", "main edits b")
        git(seed, "push", "-q", "origin", "main")

        cls.work = os.path.join(cls.tmp, "work")
        git(cls.tmp, "clone", "-q", origin, cls.work)
        for k, v in (("user.name", "t"), ("user.email", "t@example.invalid")):   # runners have no git identity
            git(cls.work, "config", k, v)
        cls.origin, cls.seed = origin, seed
        cls.env = {"RELEASE_HOLD": "held", "RELEASE_SINCE": "2026-12-01", "RELEASE_QUIET_MIN": "10",
                   "RELEASE_PRECHECK_JOBS": "3", "GITHUB_OUTPUT": "", "GITHUB_STEP_SUMMARY": ""}
        cls.out = os.path.join(cls.tmp, "out")
        os.makedirs(cls.out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def rel(self, *args, check=True):
        p = run(self.work, sys.executable, RELEASE, *args, check=False, env=self.env)
        if check and p.returncode:
            raise AssertionError(f"release.py {args[0]} exit {p.returncode}:\n{p.stdout}\n{p.stderr}")
        return p

    def test_flow(self):
        plan_path = os.path.join(self.out, "plan.json")
        self.rel("plan", "--repo", self.work, "--out", plan_path, "--mode", "dry", "--fetch",
                 "--now", "2026-12-23T22:00:00Z")
        plan = load(plan_path)
        ready = [r["name"] for r in plan["ready"]]
        self.assertEqual(ready, ["good1", "bad", "pairA", "good2", "good3", "pairB", "edit1", "edit2", "stale", "site",
                                 "page"])
        self.assertEqual({a["name"]: a["code"] for a in plan["aside"]}, {"checker": "protected_paths"})
        skipped = {s["name"]: s["reason"] for s in plan["skipped"]}
        self.assertEqual(skipped["held"], "held")
        self.assertIn("settle", skipped["fresh"])
        self.assertIn("RELEASE_SINCE", skipped["old"])
        self.assertEqual(len(plan["groups"]), 3)

        pres = []
        for i in range(len(plan["groups"])):
            pres.append(os.path.join(self.out, f"pre{i}.json"))
            self.rel("precheck", "--repo", self.work, "--plan", plan_path, "--group", str(i), "--out", pres[-1])
        res = {r["name"]: r for f in pres for r in load(f)["results"]}
        self.assertFalse(res["bad"]["ok"])
        self.assertEqual(res["stale"]["code"], "merge_conflict")
        self.assertTrue(res["edit1"]["ok"] and res["edit2"]["ok"])
        self.assertTrue(res["pairA"]["ok"] and res["pairB"]["ok"] and res["site"]["ok"], res)
        # cheap checks first: a one-page site problem sets the branch aside in its pre-check, with the line
        self.assertEqual((res["page"]["ok"], res["page"]["code"]), (False, "check_site_failed"))
        self.assertIn("FAIL data/events/2001/page.yaml", res["page"]["messages"])

        out = os.path.join(self.out, "rel")
        self.rel("combine", "--repo", self.work, "--plan", plan_path, "--prechecks", *pres, "--out-dir", out,
                 "--trailer", "")
        r = load(os.path.join(out, "result.json"))
        self.assertEqual(r["version"], "v0.5.0")
        self.assertEqual([m["name"] for m in r["merged"]], ["good1", "pairA", "good2", "good3", "edit1"])
        codes = {a["name"]: a["code"] for a in r["aside"]}
        self.assertEqual(codes, {"checker": "protected_paths", "bad": "validate_failed", "stale": "merge_conflict",
                                 "pairB": "fails_in_combination", "site": "check_site_failed",
                                 "page": "check_site_failed"})
        self.assertEqual([d["name"] for d in r["deferred"]], ["edit2"])     # clashes with edit1: next release
        # good2 and good3 both changed the generated media block: the resolver merged them
        head = r["head"]
        self.assertEqual(git(self.work, "show", f"{head}:VERSION"), "v0.5.0")
        notes = git(self.work, "show", f"{head}:RELEASE_NOTES.md")
        self.assertIn("5 build branches merged", notes)
        self.assertIn("From the branch's release note: Adds the good2 event record", notes)
        msg = git(self.work, "log", "-1", "--format=%B", head)
        self.assertTrue(msg.startswith("Release v0.5.0"))
        subjects = git(self.work, "log", "--first-parent", "--format=%s", f"{plan['base']}..{head}").splitlines()
        self.assertIn("Merge remote-tracking branch 'origin/build/good1' into release-work", subjects)
        aside = load(os.path.join(out, "set-aside.json"))
        fixable = {e["name"] for e in aside["branches"] if e["fixable"]}
        self.assertEqual(fixable, {"bad", "stale", "pairB", "site", "page"})
        self.assertIn("build/relfix", read(os.path.join(out, "fix-request.md")))

        # push check: a fresh clone (like the push job) sees the bundle sit on main -> push
        pushc = os.path.join(self.tmp, "pushc")
        git(self.tmp, "clone", "-q", self.origin, pushc)
        bundle = os.path.join(out, "release.bundle")
        p = run(pushc, sys.executable, RELEASE, "verify", "--repo", pushc, "--bundle", bundle, "--base", plan["base"],
                "--head", head, check=False, env=self.env)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertTrue(p.stdout.startswith("push:"), p.stdout)
        # main moves -> restart; third time -> refuse
        git(self.seed, "checkout", "-q", "main")
        write(self.seed, "data/events/2000/z.yaml", "id: evt-z\n")
        git(self.seed, "add", "-A")
        git(self.seed, "commit", "-q", "-m", "someone else")
        git(self.seed, "push", "-q", "origin", "main")
        p = run(pushc, sys.executable, RELEASE, "verify", "--repo", pushc, "--bundle", bundle, "--base", plan["base"],
                "--head", head, check=False, env=self.env)
        self.assertTrue(p.stdout.startswith("restart:"), p.stdout)
        p = run(pushc, sys.executable, RELEASE, "verify", "--repo", pushc, "--bundle", bundle, "--base", plan["base"],
                "--head", head, "--attempt", "3", check=False, env=self.env)
        self.assertEqual(p.returncode, 1)
        self.assertTrue(p.stdout.startswith("refuse:"), p.stdout)

    def test_flow_staged_two_rounds(self):
        """The workflow's path on the same branches: nothing maps (the pair message names no file), so round 1 tests
        prefixes, round 2 settles pairB and site, and finalize picks the passing candidate of round 2."""
        out = os.path.join(self.out, "staged")
        os.makedirs(out)
        plan = os.path.join(out, "plan.json")
        self.rel("plan", "--repo", self.work, "--out", plan, "--mode", "dry", "--fetch", "--now", "2026-12-23T22:00:00Z")
        pres = []
        for i in range(len(load(plan)["groups"])):
            pres.append(os.path.join(out, f"pre{i}.json"))
            self.rel("precheck", "--repo", self.work, "--plan", plan, "--group", str(i), "--out", pres[-1])
        states, res = os.path.join(out, "states"), os.path.join(out, "res")
        os.makedirs(states)
        self.rel("combine", "--repo", self.work, "--plan", plan, "--prechecks", *pres, "--out-dir", res, "--trailer", "",
                 "--stage", "round0")
        shutil.copy(os.path.join(res, "state.json"), os.path.join(states, "state-r0.json"))
        for rnd in (1, 2):
            st = load(os.path.join(states, f"state-r{rnd - 1}.json"))
            self.assertTrue(st["pending"], f"round {rnd} has tests")
            for t in st["pending"]:
                self.rel("test", "--repo", self.work, "--state", os.path.join(states, f"state-r{rnd - 1}.json"),
                         "--test-id", t["id"], "--out-dir", res)
            if rnd == 1:
                self.rel("decide", "--repo", self.work, "--state", os.path.join(states, "state-r0.json"), "--results",
                         res, "--out-dir", states, "--name", "state-r1.json")
        fin = os.path.join(out, "fin")
        self.rel("finalize", "--repo", self.work, "--plan", plan, "--states", states, "--results", res, "--out-dir", fin)
        r = load(os.path.join(fin, "result.json"))
        self.assertEqual([m["name"] for m in r["merged"]], ["good1", "pairA", "good2", "good3", "edit1"])
        self.assertEqual({a["name"]: a["code"] for a in r["aside"]},
                         {"checker": "protected_paths", "bad": "validate_failed", "stale": "merge_conflict",
                          "pairB": "fails_in_combination", "site": "check_site_failed", "page": "check_site_failed"})
        self.assertEqual((r["rounds"], r["chosen_test"][:3]), (2, "r2-"))
        self.assertTrue(os.path.exists(os.path.join(fin, "release.bundle")))

    def test_previous_aside_not_retried(self):
        prev = os.path.join(self.out, "prev.json")
        tip = git(self.work, "rev-parse", "refs/remotes/origin/build/bad") or git(self.seed, "rev-parse", "b-bad")
        dump({"branches": [{"name": "bad", "tip": tip, "code": "validate_failed", "reason": "x"},
                                {"name": "pairB", "tip": "0" * 40, "code": "validate_failed", "reason": "old tip"}]},
                  open(prev, "w", encoding="utf-8"))
        plan_path = os.path.join(self.out, "plan2.json")
        self.rel("plan", "--repo", self.work, "--out", plan_path, "--mode", "dry", "--fetch", "--previous", prev,
                 "--now", "2026-12-23T22:00:00Z")
        plan = load(plan_path)
        ready = [r["name"] for r in plan["ready"]]
        self.assertNotIn("bad", ready)
        self.assertIn("pairB", ready)
        self.assertEqual([e["name"] for e in plan["still_aside"]], ["bad"])

    def test_switched_off_plans_nothing(self):
        plan_path = os.path.join(self.out, "plan3.json")
        p = run(self.work, sys.executable, RELEASE, "plan", "--repo", self.work, "--out", plan_path, "--event",
                "schedule", "--now", "2026-12-23T22:00:00Z", check=False, env={**self.env, "AUTO_RELEASE": "off"})
        self.assertEqual(p.returncode, 0, p.stderr)
        plan = load(plan_path)
        self.assertEqual((plan["mode"], plan["go"], plan["groups"]), ("off", False, []))


# A validator closer to the real one: it prints data paths relative to data/, honours --changed-since (so a pre-check
# misses breakage in records the branch did not touch), and fails every record citing doc-shared once that document
# is marked PARTLY read: the failure lines name doc-shared, not the branch's own file.
VALIDATE2 = r'''
import glob, subprocess, sys
recs = sorted(glob.glob("data/**/*.yaml", recursive=True))
texts = {p.replace("\\", "/"): open(p, encoding="utf-8").read() for p in recs}
partly = any("id: doc-shared" in t and "PARTLY" in t for t in texts.values())
errs = []
for p, t in texts.items():
    rel = p[len("data/"):]
    if "BAD" in t:
        errs.append((p, f"ERROR   {rel}: marked bad"))
    if partly and "cites: doc-shared" in t:
        errs.append((p, f"ERROR   {rel}: sources/0: doc-shared is pages_checked; cite pages from pages_read"))
if "--changed-since" in sys.argv:
    ref = sys.argv[sys.argv.index("--changed-since") + 1]
    changed = set(subprocess.run(["git", "diff", "--name-only", ref], capture_output=True, text=True).stdout.split())
    errs = [e for e in errs if e[0] in changed]
for _p, e in errs:
    print(e)
print(f"\n{len(recs)} files checked (x); {len(errs)} errors, 0 warnings")
sys.exit(1 if errs else 0)
'''


class StagedFlow(unittest.TestCase):
    """The workflow's path: plan, pre-checks, combine --stage round0, the round's tests as separate runs (the matrix
    jobs, each in its own clone), decide, finalize. A branch that marks a shared document as partly read passes its
    pre-check but breaks records it never touched; blame names it from the document ID in the failure lines, so one
    round settles the release. The local run (combine without --stage) gives the same release."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="reltest2-")
        origin, seed = os.path.join(cls.tmp, "origin.git"), os.path.join(cls.tmp, "seed")
        git(cls.tmp, "init", "-q", "--bare", "-b", "main", origin)
        git(cls.tmp, "init", "-q", "-b", "main", seed)
        write(seed, "validate/validate.py", VALIDATE2)
        write(seed, "build/tidy.py", TIDY)
        write(seed, "site/check_site.py", SITE)
        write(seed, "VERSION", "v0.4.0\n")
        write(seed, "RELEASE_NOTES.md", "# v0.4.0\n\nOld notes.\n")
        write(seed, "README.md", "# X\n\nWorked events so far: [A](docs/events/a.md). Hearings: none. Collections: none.\n")
        write(seed, "data/documents/2000/shared.yaml", "id: doc-shared\nrecord_type: document\n")
        for n in ("a", "b", "c"):
            write(seed, f"data/events/2000/{n}.yaml", f"id: evt-{n}\nrecord_type: event\ncites: doc-shared\n")
        git(seed, "add", "-A")
        git(seed, "commit", "-q", "-m", "Release v0.4.0: base")
        git(seed, "remote", "add", "origin", origin)
        git(seed, "push", "-q", "origin", "main")
        for i, (name, files) in enumerate([
                ("g1", {"data/events/2001/g1.yaml": "id: evt-g1\n"}),
                ("g2", {"data/events/2001/g2.yaml": "id: evt-g2\n"}),
                ("shared", {"data/documents/2000/shared.yaml": "id: doc-shared\nrecord_type: document\nnote: PARTLY\n"}),
                ("g3", {"data/events/2001/g3.yaml": "id: evt-g3\n"}),
                ("g4", {"data/events/2001/g4.yaml": "id: evt-g4\n"}),
                ("g5", {"data/events/2001/g5.yaml": "id: evt-g5\n"})]):
            git(seed, "checkout", "-q", "-B", "b-" + name, "main")
            for rel, text in files.items():
                write(seed, rel, text)
            git(seed, "add", "-A")
            date = f"2026-12-20T10:0{i}:00+00:00"
            run(seed, "git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "-m",
                f"Add {name}", env={"GIT_COMMITTER_DATE": date, "GIT_AUTHOR_DATE": date})
            git(seed, "push", "-q", "origin", f"b-{name}:refs/heads/build/{name}")
        cls.origin = origin
        cls.env = {"RELEASE_SINCE": "2026-12-01", "RELEASE_PRECHECK_JOBS": "2", "RELEASE_BISECT_JOBS": "4",
                   "GITHUB_OUTPUT": "", "GITHUB_STEP_SUMMARY": ""}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def clone(self, name):
        path = os.path.join(self.tmp, name)
        git(self.tmp, "clone", "-q", self.origin, path)
        for k, v in (("user.name", "t"), ("user.email", "t@example.invalid")):   # runners have no git identity
            git(path, "config", k, v)
        return path

    def rel(self, repo, *args):
        p = run(repo, sys.executable, RELEASE, *args, "--repo", repo, check=False, env=self.env)
        if p.returncode:
            raise AssertionError(f"release.py {args[0]} exit {p.returncode}:\n{p.stdout}\n{p.stderr}")
        return p.stdout

    def test_staged_equals_local(self):
        out = os.path.join(self.tmp, "out")
        work = self.clone("work")
        plan = os.path.join(out, "plan.json")
        os.makedirs(out)
        self.rel(work, "plan", "--out", plan, "--mode", "dry", "--fetch", "--now", "2026-12-23T22:00:00Z")
        pres = []
        for g in range(len(load(plan)["groups"])):
            pres.append(os.path.join(out, f"pre{g}.json"))
            self.rel(work, "precheck", "--plan", plan, "--group", str(g), "--out", pres[-1])
        self.assertTrue(all(r["ok"] for f in pres for r in load(f)["results"]))   # the pre-check misses it

        # combine job: round 0 only
        c0 = os.path.join(out, "c0")
        log0 = self.rel(work, "combine", "--plan", plan, "--prechecks", *pres, "--out-dir", c0, "--trailer", "",
                        "--stage", "round0")
        self.assertRegex(log0, r"\[\d\d:\d\d:\d\d\] test r0-0 \(6 branches\): FAIL \(validate\) in \d+ s")
        self.assertIn("blame: 1 suspect(s) ['shared']", log0)
        st0 = load(os.path.join(c0, "state.json"))
        self.assertEqual(st0["suspects"], ["shared"])
        self.assertEqual(len(st0["pending"]), 4)                     # the rest, plus three prefixes at the same time
        self.assertEqual(st0["pending"][0]["names"], ["g1", "g2", "g3", "g4", "g5"])
        self.assertEqual(st0["fast"], "r1-0")                       # one suspect: the rest settles it alone
        states, results = os.path.join(out, "states"), os.path.join(out, "results")
        os.makedirs(states)
        shutil.copy(os.path.join(c0, "state.json"), os.path.join(states, "state-r0.json"))

        # round 1: each test in its own fresh clone (a matrix job)
        for t in st0["pending"]:
            job = self.clone("job-" + t["id"])
            log = self.rel(job, "test", "--state", os.path.join(states, "state-r0.json"), "--test-id", t["id"],
                           "--out-dir", results, "--fetch")
            self.assertRegex(log, rf"test {t['id']} \(\d+ branches\): (PASS|FAIL)")
            if t["id"] == st0["fast"]:
                # fast path (fastfinal job): with only this test's result, the release is settled at once
                fres = os.path.join(out, "fastres")
                os.makedirs(fres)
                for ext in (".json", ".bundle"):
                    shutil.copy(os.path.join(results, t["id"] + ext), fres)
                ff = os.path.join(out, "fastfin")
                flog = self.rel(work, "fast", "--plan", plan, "--state", os.path.join(states, "state-r0.json"),
                                "--results", fres, "--out-dir", ff)
                self.assertIn("fast path: r1-0 passed and settles the release", flog)
        self.rel(work, "decide", "--state", os.path.join(states, "state-r0.json"), "--results", results,
                 "--out-dir", states, "--name", "state-r1.json")
        st1 = load(os.path.join(states, "state-r1.json"))
        self.assertEqual((st1["pending"], st1["final"]["release"]), ([], ["g1", "g2", "g3", "g4", "g5"]))

        # finalize job: picks the passing candidate's own bundle
        fin = os.path.join(out, "fin")
        self.rel(work, "finalize", "--plan", plan, "--states", states, "--results", results, "--out-dir", fin)
        r = load(os.path.join(fin, "result.json"))
        self.assertEqual([m["name"] for m in r["merged"]], ["g1", "g2", "g3", "g4", "g5"])
        self.assertEqual({a["name"]: a["code"] for a in r["aside"]}, {"shared": "fails_in_combination"})
        self.assertEqual((r["deferred"], r["rounds"], r["chosen_test"]), ([], 1, "r1-0"))
        self.assertIn("doc-shared is pages_checked", " ".join(r["aside"][0]["messages"]))
        # the fast path released the same set, from the same candidate's bundle, without the other tests
        rf = load(os.path.join(ff, "result.json"))
        for k in ("merged", "deferred", "head", "version", "chosen_test", "rounds"):
            self.assertEqual(rf[k], r[k], k)
        # the same branches set aside for the same reason; the evidence quoted may be another failing test's lines
        # (the whole round can show a smaller failing set than round 0)
        strip = lambda lst: [(a["name"], a["code"], a["reason"]) for a in lst]      # noqa: E731
        self.assertEqual(strip(rf["aside"]), strip(r["aside"]))
        self.assertIn("doc-shared is pages_checked", " ".join(rf["aside"][0]["messages"]))
        self.assertEqual(read(os.path.join(ff, "commit-message.txt")), read(os.path.join(fin, "commit-message.txt")))
        with open(os.path.join(ff, "release.bundle"), "rb") as a, open(os.path.join(fin, "release.bundle"), "rb") as b:
            self.assertEqual(a.read(), b.read())
        # a fast-path test that failed, or left no result, settles nothing (the round's other tests decide)
        none = os.path.join(out, "fastnone")
        os.makedirs(none)
        nlog = self.rel(work, "fast", "--plan", plan, "--state", os.path.join(states, "state-r0.json"),
                        "--results", none, "--out-dir", os.path.join(out, "fastnone-out"))
        self.assertIn("fast path: the fast-path test left no result", nlog)
        self.assertFalse(os.path.exists(os.path.join(out, "fastnone-out", "result.json")))
        # the bundle is the checked tree, and the push check accepts it
        pushc = self.clone("pushc")
        p = run(pushc, sys.executable, RELEASE, "verify", "--repo", pushc, "--bundle", os.path.join(fin, "release.bundle"),
                "--base", load(plan)["base"], "--head", r["head"], check=False, env=self.env)
        self.assertTrue(p.stdout.startswith("push:"), p.stdout + p.stderr)
        git(pushc, "fetch", "-q", os.path.join(fin, "release.bundle"), "refs/heads/release-work:refs/x")
        self.assertEqual(git(pushc, "show", f"{r['head']}:VERSION"), "v0.5.0")
        self.assertNotIn("PARTLY", git(pushc, "show", f"{r['head']}:data/documents/2000/shared.yaml"))

        # the same plan run locally in one go gives the same release
        loc = os.path.join(out, "local")
        llog = self.rel(work, "combine", "--plan", plan, "--prechecks", *pres, "--out-dir", loc, "--trailer", "")
        rl = load(os.path.join(loc, "result.json"))
        self.assertEqual([m["name"] for m in rl["merged"]], [m["name"] for m in r["merged"]])
        self.assertEqual([(a["name"], a["code"]) for a in rl["aside"]], [(a["name"], a["code"]) for a in r["aside"]])
        self.assertIn("settled after 1 of 4 test(s)", llog)               # one after another: stops early
        self.assertIn("round 1: 1 test(s), 1 pass, 0 fail", llog)
        self.assertEqual(git(work, "rev-parse", "release-work"), rl["head"])


class WorkflowShape(unittest.TestCase):
    """auto-release.yml: the switch gates every job that touches branches; only the push job can write."""

    def test_gates_and_permissions(self):
        import yaml
        wf = yaml.safe_load(read(os.path.join(HERE, "..", "..", "workflows", "auto-release.yml")))
        jobs = wf["jobs"]
        self.assertEqual(wf.get("permissions"), {})

        def needs(j):
            n = jobs[j].get("needs") or []
            return {n} if isinstance(n, str) else set(n)

        def upstream(j, seen=None):
            seen = set() if seen is None else seen
            for n in needs(j):
                if n not in seen:
                    seen.add(n)
                    upstream(n, seen)
            return seen
        for name, job in jobs.items():
            perms = job.get("permissions")
            self.assertIsNotNone(perms, name)
            if name not in ("push", "push-fast"):
                self.assertNotEqual(perms.get("contents"), "write", name)
            if name not in ("plan", "switched-off"):
                self.assertIn("plan", upstream(name), f"{name} does not wait for the plan (and its switch)")
        self.assertIn("vars.AUTO_RELEASE == 'on'", jobs["plan"]["if"])
        for push in ("push", "push-fast"):
            self.assertIn("needs.plan.outputs.mode == 'live'", jobs[push]["if"])
            self.assertEqual(jobs[push]["permissions"], {"contents": "write"})
        # push-fast is push for the fast path: the same steps, reading fastfinal's outputs instead of finalize's;
        # after-fast likewise for after. finalize (so push) is skipped once fastfinal has built a release.
        for a, b, src in (("push", "push-fast", "finalize"), ("after", "after-fast", "finalize")):
            ja = json.dumps({k: v for k, v in jobs[a].items() if k not in ("needs", "if")}, sort_keys=True)
            jb = json.dumps({k: v for k, v in jobs[b].items() if k not in ("needs", "if")}, sort_keys=True)
            self.assertEqual(jb, ja.replace(f"needs.{src}.", "needs.fastfinal.").replace("needs.push.", "needs.push-fast."))
        self.assertIn("needs.fastfinal.outputs.built != 'true'", jobs["finalize"]["if"])
        self.assertIn("needs.fastfinal.outputs.built != 'true'", jobs["decide1"]["if"])
        self.assertEqual(needs("push-fast"), {"plan", "fastfinal"})


if __name__ == "__main__":
    unittest.main()
