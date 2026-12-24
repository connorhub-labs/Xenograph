"""Unit tests for the release selection, cadence, bisect and interlock logic.
Run: python -m unittest discover -s .github/release/tests -v"""
import os
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import relcore as rc  # noqa: E402

NOW = datetime(2026, 12, 23, 22, 0, tzinfo=timezone.utc)


def br(name, mins_ago=60, files=("data/events/2026/x.yaml",), **kw):
    return rc.Branch(name=name, tip=name + "-tip", tip_time=NOW - timedelta(minutes=mins_ago), files=list(files), **kw)


class Settings(unittest.TestCase):
    def test_defaults_are_off(self):
        s = rc.settings_from_env({})
        self.assertFalse(s.enabled)
        self.assertEqual((s.min_branches, s.max_wait_h, s.slots, s.max_branches), (4, 2.0, (7, 19), 40))

    def test_parse(self):
        s = rc.settings_from_env({"AUTO_RELEASE": " ON ", "RELEASE_HOLD": "a, build/b\n# note\nc # why\n",
                                  "RELEASE_SLOTS": "19 7, x", "RELEASE_SINCE": "2026-12-22",
                                  "RELEASE_MIN_BRANCHES": "bad", "RELEASE_PRECHECK_JOBS": "99"})
        self.assertTrue(s.enabled)
        self.assertEqual(s.hold, frozenset({"a", "b", "c"}))
        self.assertEqual(s.slots, (7, 19))
        self.assertEqual(s.since, datetime(2026, 12, 22, tzinfo=timezone.utc))
        self.assertEqual(s.min_branches, 4)
        self.assertEqual(s.precheck_jobs, 20)

    def test_bad_since(self):
        with self.assertRaises(ValueError):
            rc.settings_from_env({"RELEASE_SINCE": "yesterday"})


class Mode(unittest.TestCase):
    on, off = rc.Settings(enabled=True), rc.Settings(enabled=False)
    M = "refs/heads/main"

    def test_switch_checked_first(self):
        self.assertEqual(rc.run_mode(self.off, "schedule", None, self.M), "off")
        self.assertEqual(rc.run_mode(self.off, "workflow_dispatch", "false", self.M), "off")
        self.assertEqual(rc.run_mode(self.on, "schedule", None, self.M), "live")
        self.assertEqual(rc.run_mode(self.on, "workflow_dispatch", "false", self.M), "live")

    def test_manual_dry_run_works_while_off(self):
        self.assertEqual(rc.run_mode(self.off, "workflow_dispatch", "true", self.M), "dry")
        self.assertEqual(rc.run_mode(self.on, "workflow_dispatch", True, self.M), "dry")

    def test_only_main(self):
        self.assertEqual(rc.run_mode(self.on, "schedule", None, "refs/heads/build/x"), "off")
        self.assertEqual(rc.run_mode(self.on, "workflow_dispatch", "true", "refs/heads/x"), "off")

    def test_other_events_never_release(self):
        self.assertEqual(rc.run_mode(self.on, "push", None, self.M), "off")


class Interlock(unittest.TestCase):
    def test_standby(self):
        self.assertTrue(rc.standby_may_release("off"))
        self.assertTrue(rc.standby_may_release(""))
        self.assertFalse(rc.standby_may_release("on"))
        self.assertFalse(rc.standby_may_release(" On\n"))
        self.assertFalse(rc.standby_may_release(None))     # could not read the switch: do nothing

    def test_never_both(self):
        for v in ("on", "off", "", "ON", None):
            s = rc.Settings(enabled=str(v).strip().lower() == "on")
            cloud = rc.run_mode(s, "schedule", None, "refs/heads/main") == "live"
            self.assertFalse(cloud and rc.standby_may_release(v), v)

    def test_push_decision(self):
        self.assertEqual(rc.push_decision("a", "a", True, [], 1)[0], "push")
        self.assertEqual(rc.push_decision("a", "b", True, [], 1)[0], "restart")
        self.assertEqual(rc.push_decision("a", "b", True, [], 3)[0], "refuse")
        self.assertEqual(rc.push_decision("a", "a", False, [], 1)[0], "refuse")
        self.assertEqual(rc.push_decision("a", "a", True, ["validate/x.py"], 1)[0], "refuse")


class Select(unittest.TestCase):
    def test_rules(self):
        s = rc.Settings(hold=frozenset({"held"}), since=NOW - timedelta(days=2), quiet_min=10)
        bs = [br("ok2", 30), br("ok1", 90), br("held"), br("old", 60 * 24 * 3), br("busy", 3),
              br("bad name!"), br("done", in_main=True), br("val", files=["validate/validate.py"]),
              br("wf", files=[".github/workflows/x.yml"]), br("site", files=["site/build_site.py"]),
              br("ver", files=["VERSION"]), br("inner", 120, contained_in=["outer"]), br("outer", 20),
              br("orphan", 120, contained_in=["gone"])]
        sel = rc.select(bs, s, NOW)
        self.assertEqual([b.name for b in sel.ready], ["orphan", "ok1", "ok2", "outer"])
        self.assertEqual(sel.merged, ["done"])
        skipped = dict(sel.skipped)
        self.assertEqual(skipped["held"], "held")
        self.assertIn("RELEASE_SINCE", skipped["old"])
        self.assertIn("settle", skipped["busy"])
        self.assertIn("name", skipped["bad name!"])
        self.assertEqual(skipped["inner"], "included in build/outer")
        aside = {n: c for n, c, _r in sel.aside}
        self.assertEqual(aside, {n: rc.ASIDE_PROTECTED for n in ("val", "wf", "site", "ver")})

    def test_limit_defers_newest(self):
        s = rc.Settings(max_branches=2, quiet_min=0)
        sel = rc.select([br("c", 10), br("a", 30), br("b", 20)], s, NOW)
        self.assertEqual([b.name for b in sel.ready], ["a", "b"])
        self.assertEqual([n for n, _ in sel.deferred], ["c"])

    def test_trailer(self):
        s = rc.Settings(require_ready_trailer=True, quiet_min=0)
        sel = rc.select([br("a", ready_trailer=True), br("b")], s, NOW)
        self.assertEqual([b.name for b in sel.ready], ["a"])

    def test_protected_hits(self):
        self.assertEqual(rc.protected_hits(["docs/x.md", "README.md", "build/tidy.py", "schema/vocab/a.yaml",
                                            "data/build/x.yaml"]), ["README.md", "build/tidy.py"])


class Cadence(unittest.TestCase):
    s = rc.Settings(min_branches=4, max_wait_h=2, slots=(7, 19), tz="UTC")

    def test_rules(self):
        self.assertEqual(rc.cadence([], self.s, NOW, None, force=True)[0], False)
        self.assertTrue(rc.cadence([br("a")], self.s, NOW, None, force=True)[0])
        self.assertTrue(rc.cadence([br(c) for c in "abcd"], self.s, NOW, None)[0])
        self.assertFalse(rc.cadence([br("a", 60)], self.s, NOW, None)[0])
        self.assertTrue(rc.cadence([br("a", 121)], self.s, NOW, None)[0])

    def test_slot(self):
        at = datetime(2026, 12, 23, 19, 10, tzinfo=timezone.utc)
        one = [rc.Branch("a", tip_time=at - timedelta(minutes=30))]
        self.assertTrue(rc.cadence(one, self.s, at, at - timedelta(hours=3))[0])
        self.assertFalse(rc.cadence(one, self.s, at, at - timedelta(minutes=5))[0])     # slot already released
        self.assertFalse(rc.cadence(one, self.s, at + timedelta(minutes=15), None)[0])  # past the window
        self.assertTrue(rc.cadence(one, self.s, at, None)[0])

    def test_slot_time_zone(self):
        try:
            rc.zone("America/New_York")
        except ValueError:
            self.skipTest("no time zone database here (pip install tzdata); GitHub's Ubuntu runners have one")
        s = rc.Settings(slots=(7,), tz="America/New_York")
        at = datetime(2026, 12, 23, 12, 5, tzinfo=timezone.utc)      # 07:05 in New York (UTC-5 in December)
        self.assertTrue(rc.cadence([rc.Branch("a", tip_time=at)], s, at, None)[0])


class Chunks(unittest.TestCase):
    def test_chunks(self):
        self.assertEqual(rc.chunks(range(7), 3), [[0, 1, 2], [3, 4], [5, 6]])
        self.assertEqual(rc.chunks([1], 8), [[1]])
        self.assertEqual(rc.chunks([], 8), [])
        for n in range(1, 50):
            for k in (1, 3, 8, 20):
                parts = rc.chunks(range(n), k)
                self.assertEqual(sum(parts, []), list(range(n)))
                self.assertLessEqual(len(parts), k)
                self.assertLessEqual(max(map(len, parts)) - min(map(len, parts)), 1)


class Bisect(unittest.TestCase):
    def check(self, items, bad, pair_bad=()):
        """bad: branches that fail on their own; pair_bad: (x, y) that fail only when both are in."""
        def test(lst):
            s = set(lst)
            return not (s & set(bad)) and not any(x in s and y in s for x, y in pair_bad)
        acc, rej, calls = rc.bisect(items, test)
        self.assertTrue(test(acc))
        self.assertEqual(sorted(acc + rej), sorted(items))
        self.assertEqual(acc, [i for i in items if i in acc])          # merge order kept
        self.assertTrue(not acc or tuple(acc) in calls)                 # the accepted set itself was tested
        for r in rej:                                                   # each rejected one fails on what came before
            before = [a for a in acc if items.index(a) < items.index(r)]
            self.assertFalse(test(before + [r]))
        return acc, rej, calls

    def test_all_good_is_one_test(self):
        items = list(range(30))
        acc, rej, calls = self.check(items, [])
        self.assertEqual((acc, rej, len(calls)), (items, [], 1))

    def test_one_bad(self):
        items = list(range(32))
        acc, rej, calls = self.check(items, [17])
        self.assertEqual(rej, [17])
        self.assertLessEqual(len(calls), 2 * 5 + 1)

    def test_several_bad(self):
        for bad in ([0], [39], [0, 39], [3, 4, 5], list(range(0, 40, 7))):
            _acc, rej, _ = self.check(list(range(40)), bad)
            self.assertEqual(rej, bad)

    def test_pair(self):
        acc, rej, _ = self.check(list(range(20)), [], pair_bad=[(4, 15)])
        self.assertEqual(rej, [15])                                     # the later one of the pair is dropped

    def test_all_bad(self):
        acc, rej, _ = self.check(list(range(5)), list(range(5)))
        self.assertEqual(acc, [])

    def test_exhaustive_small(self):
        import itertools
        items = list(range(6))
        for k in range(0, 4):
            for bad in itertools.combinations(items, k):
                self.check(items, list(bad))
        for pair in itertools.combinations(items, 2):
            self.check(items, [], pair_bad=[pair])


class Blame(unittest.TestCase):
    ORDER = ["a", "b", "c", "d"]

    def keys(self):
        return {
            "a": rc.branch_keys(["data/events/2001/a.yaml"], ["evt-alpha-1966"]),
            "b": rc.branch_keys(["data/documents/1952/gross.yaml"], ["doc-gross-1952-ufos-history-july-21-31"]),
            "c": rc.branch_keys(["docs/events/charlie-town-1957.md", "data/people/w.yaml"], ["witness:c-77"]),
            "d": rc.branch_keys(["data/events/2001/d.yaml"], ["evt-delta-1959"]),
        }

    def test_changed_file(self):
        # validate.py prints data records relative to data/; the branch diff is repo-relative
        r = rc.blame(["ERROR   events/2001/a.yaml: case_types/0: 'x' not in schema/vocab/case_type.yaml"],
                     self.keys(), self.ORDER)
        self.assertEqual((r["suspects"], r["clean"]), (["a"], True))

    def test_shared_record_named_in_text(self):
        # a branch changed a shared document; records it never touched fail and name the document
        lines = [f"ERROR   events/19{n}/x{n}.yaml: sources/0: doc-gross-1952-ufos-history-july-21-31 is pages_checked; "
                 "cite pages from pages_read" for n in range(45)]
        r = rc.blame(lines, self.keys(), self.ORDER)
        self.assertEqual((r["suspects"], r["clean"], r["unmapped"]), (["b"], True, []))

    def test_site_pages(self):
        k = self.keys()
        cases = {
            "FAIL events/alpha-1966/index.html: no <h1>": ["a"],                            # page slug of evt-
            "FAIL records/witness-c-77/index.html: heading is 'X'": ["c"],                  # file-safe id
            "FAIL events\\delta-1959\\index.html: broken link /records/doc-gross-1952-ufos-history-july-21-31/": ["b", "d"],
            "FAIL events/charlie-town-1957/narrative/index.html: banned word": ["c"],      # docs write-up stem
            "FAIL missing data/events/alpha-1966.json": ["a"],
        }
        for line, want in cases.items():
            self.assertEqual(rc.blame([line], k, self.ORDER)["suspects"], want, line)

    def test_not_clean(self):
        k = self.keys()
        r = rc.blame(["ERROR   events/2001/a.yaml: x", "FAIL search index holds 10 pages; 11 are marked"], k, self.ORDER)
        self.assertFalse(r["clean"])
        self.assertEqual(r["unmapped"], ["FAIL search index holds 10 pages; 11 are marked"])
        everyone = ["ERROR   events/2001/a.yaml: x", "ERROR   documents/1952/gross.yaml: y",
                    "ERROR   people/w.yaml: z", "ERROR   events/2001/d.yaml: w"]
        self.assertFalse(rc.blame(everyone, k, self.ORDER)["clean"])                   # all suspects: no gain
        self.assertFalse(rc.blame([], k, self.ORDER)["clean"])
        self.assertFalse(rc.blame(["validate.py: Traceback (most recent call last):"], k, self.ORDER)["clean"])

    def test_release_owned_files(self):
        r = rc.blame(["ERROR   RELEASE_NOTES.md: privacy: a private host name", "ERROR   VERSION: not a version"],
                     self.keys(), self.ORDER)
        self.assertEqual(len(r["owned"]), 2)
        self.assertFalse(r["clean"])

    def test_short_or_partial_ids_do_not_match(self):
        k = {"a": rc.branch_keys([], ["evt-ab"]), "b": rc.branch_keys([], ["doc-gross-1952"])}
        self.assertEqual(rc.blame(["ERROR   x.yaml: ab cites doc-gross-1952-ufos"], k, ["a", "b"])["suspects"], [])


class Rounds(unittest.TestCase):
    """The bounded parallel search: at most two rounds of at most `slots` tests after the full set failed."""

    def run_search(self, n, bad=(), pairs=(), suspects=(), slots=10):
        order = tuple(f"b{i:02d}" for i in range(n))

        def test(t):
            s = set(t)
            return not (any(order[i] in s for i in bad) or any(order[i] in s and order[j] in s for i, j in pairs))
        res = {order: test(order)}
        rounds = []
        while True:
            kind, v = rc.decide(order, res, len(rounds), slots, [order[i] for i in suspects])
            if kind == "final":
                break
            self.assertLessEqual(len(v), slots)
            for t in v:
                self.assertNotIn(t, res)                                    # nothing is tested twice
                self.assertEqual(t, rc.in_order(order, t))                  # merge order kept
            rounds.append(len(v))
            res.update({t: test(t) for t in v})
        self.assertLessEqual(len(rounds), 2)
        rel = tuple(v["release"])
        self.assertTrue(test(rel))
        self.assertTrue(not rel or rel in res)                              # the released set was tested as it is
        for name, k in v["rejected"].items():                               # evidence: k failed, k - name passed
            self.assertFalse(res[tuple(k)])
            self.assertTrue(res.get(tuple(x for x in k if x != name), not [x for x in k if x != name]))
        self.assertEqual(sorted(list(rel) + list(v["rejected"]) + v["deferred"]), list(order))
        return rounds, rel, sorted(v["rejected"]), v["deferred"]

    def test_all_pass_needs_no_round(self):
        self.assertEqual(self.run_search(40)[0], [])

    def test_one_bad_any_position_any_size(self):
        for n in range(1, 41):
            for j in {0, n // 3, n // 2, n - 1}:
                rounds, rel, rej, deferred = self.run_search(n, bad=[j])
                self.assertEqual((len(rel), rej, deferred), (n - 1, [f"b{j:02d}"], []), (n, j))

    def test_clean_blame_settles_in_one_round(self):
        rounds, rel, rej, _ = self.run_search(40, bad=[17], suspects=[17])
        self.assertEqual((len(rounds), len(rel), rej), (1, 39, ["b17"]))
        rounds, rel, rej, _ = self.run_search(40, bad=[17], suspects=[3, 17])      # an innocent suspect too
        self.assertEqual((len(rounds), len(rel), rej), (1, 39, ["b17"]))
        rounds, rel, rej, _ = self.run_search(40, bad=[5, 30], suspects=[5, 30])
        self.assertEqual((len(rounds), len(rel), rej), (1, 38, ["b05", "b30"]))

    def test_wrong_blame_falls_back_without_extra_round(self):
        rounds, rel, rej, _ = self.run_search(40, bad=[17], suspects=[3])
        self.assertEqual((len(rounds), len(rel), rej), (2, 39, ["b17"]))

    def test_pairs_and_two_bad(self):
        self.assertEqual(len(self.run_search(40, pairs=[(4, 20)])[1]), 39)
        self.assertIn("b05", self.run_search(40, bad=[5, 6])[2])             # b06 is proven or waits
        rounds, rel, rej, deferred = self.run_search(40, bad=[5, 30])           # bounded: good ones may wait
        self.assertIn("b05", rej)
        self.assertGreater(len(rel), 5)                 # more than the branches before the first bad one

    def test_bounded_with_few_slots(self):
        rounds, rel, _rej, deferred = self.run_search(40, bad=[17], slots=3)
        self.assertLessEqual(max(rounds), 3)
        self.assertTrue(rel and deferred)               # released what passed; the rest waits for the next run

    def test_random(self):
        import random
        rnd = random.Random(7)
        for _ in range(200):
            n = rnd.randint(2, 40)
            bad = rnd.sample(range(n), min(n, rnd.choice([1, 1, 2, 3])))
            self.run_search(n, bad=bad, suspects=rnd.choice([(), bad[:1], [rnd.randrange(n)]]),
                            slots=rnd.choice([2, 5, 10]))

    def test_first_round_shapes(self):
        order = tuple("abcdefghij")
        t = rc.first_round(order, {order: False}, ["c"], 10)
        self.assertEqual(t[0], tuple("abdefghij"))                          # the rest without the suspect first
        self.assertEqual(len(t), 10)
        self.assertEqual(rc.first_round(order, {order: False}, [], 4), [order[:2], order[:4], order[:6], order[:8]])
        self.assertEqual(rc.prefix_lengths(5, 10), [1, 2, 3, 4])
        self.assertEqual(rc.prefix_lengths(1, 10), [])


class FastPath(unittest.TestCase):
    """Round 1's fast-path test: with one blamed suspect, 'the rest without it' settles the release alone."""

    def test_one_suspect_has_a_fast_test(self):
        order = tuple(f"b{i:02d}" for i in range(40))
        res = {order: False}
        tests = rc.first_round(order, res, ["b17"], 10)
        i = rc.fast_test(order, res, tests, 10, ["b17"])
        self.assertEqual(tests[i], tuple(n for n in order if n != "b17"))
        # and when it passes, the final choice is exactly what the whole round would give with it passing
        res2 = {**res, tests[i]: True}
        kind, v = rc.decide(order, res2, 1, 10, ["b17"])
        self.assertEqual((kind, len(v["release"]), list(v["rejected"]), v["deferred"]), ("final", 39, ["b17"], []))

    def test_no_fast_test_without_clean_single_suspect(self):
        order = tuple(f"b{i:02d}" for i in range(40))
        res = {order: False}
        self.assertIsNone(rc.fast_test(order, res, rc.first_round(order, res, [], 10), 10, []))
        two = ["b05", "b30"]                            # the rest passing proves neither suspect: they would wait
        self.assertIsNone(rc.fast_test(order, res, rc.first_round(order, res, two, 10), 10, two))

    def test_fast_release_never_smaller_than_the_full_round(self):
        """Whatever the other tests show, the fast release (when its test passes) is as large as the release the
        whole round would choose, and the suspect it sets aside is proven bad."""
        import itertools
        order = tuple("abcdefg")
        res = {order: False}
        for s in order:
            tests = rc.first_round(order, res, [s], 10)
            i = rc.fast_test(order, res, tests, 10, [s])
            self.assertIsNotNone(i)
            others = [t for j, t in enumerate(tests) if j != i]
            for outcome in itertools.product([True, False], repeat=len(others)):
                full = {**res, tests[i]: True, **dict(zip(others, outcome))}
                kind, v = rc.decide(order, full, 1, 10, [s])
                self.assertEqual(kind, "final")
                self.assertEqual(len(v["release"]), len(order) - 1)


if __name__ == "__main__":
    unittest.main()
