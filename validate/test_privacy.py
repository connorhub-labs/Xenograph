#!/usr/bin/env python3
"""Tests for the privacy guard: patterns, allowlist, private names, and internal_notes staying out of exports.

    python validate/test_privacy.py

Sample strings are assembled from pieces so this file holds no private detail itself.
"""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, os.pardir, "build"))
import build  # noqa: E402
import privacy  # noqa: E402

J = "".join
SAMPLES = {
    "maintainer-name": J(["Chr", "is approved it"]),
    "maintainer-surname": J(["the maintainer, Con", "nor"]),
    "maintainer-reference": J(["read by the main", "tainer"]),
    "maintainer-device": J(["the main", "tainer's phone"]),
    "database-account": J(["through our Newspapers", ".com subscription"]),
    "private-host": J(["files on Connor", "Central"]),
    "machine": J(["copied to the P", "i"]),
    "user-path": J(["C:", "\\Users\\someone\\x.pdf"]),
    "local-path": J(["xenograph-", "evidence/x.pdf"]),
    "workflow": J(["see the main ", "chat"]),
    "vault-slot": J(["vault ", "slot 3"]),
    "email": J(["someone", "@", "example.com"]),
    "phone": J(["call 555-", "010-4477"]),
}
CLEAN = ["Chris Styles and Graham Simms", "Dell Rd, Dexter", "https://github.com/connorhub-labs/Xenograph",
         "Claude Desktop", "a raspberry red light", "https://example.org/home/page", "ISBN 978-0-385-12345-6"]


class Privacy(unittest.TestCase):
    def check(self, text, record=False, env=None):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(os.environ, env or {}):
            if not env:
                os.environ.pop(privacy.NAMES_ENV, None)
            path = os.path.join(tmp, "x.yaml")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(text)
            return privacy.Checker().file(path, record)

    def test_every_pattern_has_a_sample_that_it_catches(self):
        c = privacy.Checker()
        self.assertEqual(sorted(SAMPLES), sorted(p[0] for p in c.patterns))
        for pid, text in SAMPLES.items():
            self.assertTrue(any(f"pattern {pid})" in m for m in self.check(text)), pid)

    def test_ordinary_wording_passes(self):
        for text in CLEAN:
            self.assertEqual(self.check(text), [], text)

    def test_internal_notes_takes_paths_but_not_contacts(self):
        ok = f"title: x\ninternal_notes: {SAMPLES['local-path']}\nrecord_meta: {{}}\n"
        self.assertEqual(self.check(ok, record=True), [])
        listed = f"title: x\ninternal_notes:\n- {SAMPLES['local-path']}\n\n- {SAMPLES['workflow']}\nrecord_meta: {{}}\n"
        self.assertEqual(self.check(listed, record=True), [])
        bad = f"title: x\ninternal_notes: |\n  {SAMPLES['email']}\nrecord_meta: {{}}\n"
        self.assertEqual(len(self.check(bad, record=True)), 1)
        after = f"internal_notes: fine\nsummary: {SAMPLES['local-path']}\n"
        self.assertEqual(len(self.check(after, record=True)), 1)

    def test_private_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            names = os.path.join(tmp, "names.txt")
            with open(names, "w", encoding="utf-8") as fh:
                fh.write("# comment\nZebulon Quarrie\n")
            env = {privacy.NAMES_ENV: names}
            for record in (False, True):
                found = self.check("internal_notes: seen by zebulon\n  quarrie.\n", record=record, env=env)
                self.assertEqual(len(found), 1)
                self.assertIn("line 2", found[0])
                self.assertNotIn("quarrie", found[0].lower())
            self.assertEqual(self.check("Zebulon Quarries Ltd", env=env), [])
        self.assertEqual(self.check("Zebulon Quarrie"), [])   # variable not set: skipped

    def test_unreadable_names_file_is_reported(self):
        with mock.patch.dict(os.environ, {privacy.NAMES_ENV: os.path.join(HERE, os.pardir, os.pardir, "no-such")}):
            self.assertTrue(privacy.Checker().problems)

    def test_internal_notes_is_not_exported(self):
        mark = "SENTINEL-internal-note-7f3a"
        with tempfile.TemporaryDirectory() as tmp:
            for folder, rid in (("documents", "doc-x"), ("events", "evt-x"), ("reports", "x"), ("analyses", "ana-x")):
                os.makedirs(os.path.join(tmp, folder))
                with open(os.path.join(tmp, folder, rid + ".yaml"), "w", encoding="utf-8") as fh:
                    fh.write(f"id: {rid}\ninternal_notes: {mark}\n")
            recs = build.load_records(tmp)
            tables = build.build_tables(recs)
        self.assertEqual(sum(len(v) for v in recs.values()), 4)
        self.assertNotIn(mark, json.dumps([recs, tables]))
        self.assertNotIn("internal_notes", json.dumps([recs, tables]))


if __name__ == "__main__":
    unittest.main()
