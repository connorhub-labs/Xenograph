"""Each tool returns well-formed results with record IDs, cite_as strings and source refs, from both backends."""

import unittest

import _support as S
from xenograph_mcp.tools import TOOLS, ToolError, call_tool


class ToolChecks:
    """Mixed into one TestCase per backend (``backend`` set in setUpClass)."""

    backend = None

    def call(self, name, **args):
        res = call_tool(self.backend, name, args)
        S.check_envelope(self, res)
        return res

    # ------------------------------------------------------------------ search
    def test_search_finds_event_and_reports(self):
        res = self.call("search", query="mantell")
        self.assertGreater(res["total"], 0)
        ids = [r["id"] for r in res["results"]]
        self.assertIn(S.EVENT, ids)
        self.assertEqual(ids[0], S.EVENT, "hub records (events) lead when the words match equally")
        for r in res["results"]:
            S.check_row(self, r)
            self.assertIn("type", r)

    def test_search_filters(self):
        res = self.call("search", query="mantell", type="report", year_from=1948, year_to=1948)
        self.assertTrue(res["results"])
        for r in res["results"]:
            self.assertEqual(r["type"], "report")
            self.assertEqual(r["year"], 1948)
        self.assertEqual(self.call("search", query="mantell", year_from=1990)["total"], 0)
        res = self.call("search", query="", place="kentucky", category="uap")
        self.assertIn(S.EVENT, [r["id"] for r in res["results"]])
        res = self.call("search", query="tunguska", type="stub")
        self.assertEqual([r["id"] for r in res["results"]], [S.STUB])

    def test_search_needs_something(self):
        with self.assertRaises(ToolError):
            call_tool(self.backend, "search", {"query": "  "})
        with self.assertRaises(ToolError):
            call_tool(self.backend, "search", {"query": "x", "type": "spaceship"})

    # ------------------------------------------------------------------ get_record
    def test_get_record_event(self):
        res = self.call("get_record", id=S.EVENT)
        S.check_row(self, res)
        self.assertEqual(res["type"], "event")
        self.assertEqual(res["record"]["id"], S.EVENT)
        self.assertIn("kind_note", res)
        S.check_refs(self, res["source_refs"])
        self.assertTrue(res["source_refs"])
        self.assertTrue(all(r.startswith("doc-") for r in res["source_refs"]))
        for c in res["cites"]:
            self.assertRegex(c["id"], S.ID_RE)
            self.assertTrue(c["fields"])

    def test_get_record_fields_and_types(self):
        res = self.call("get_record", id=S.EVENT, fields=["description"])
        self.assertEqual(set(res["record"]), {"id", "record_type", "description"})
        for rid, typ in (("rpt-1948-01-07-mantell-radio-reports", "report"),
                         ("doc-bb-1948-01-07-godman-incident-33", "document"),
                         ("ana-ruppelt-1956-skyhook", "analysis"), ("person:j-allen-hynek", "person"),
                         ("clm-lazar-element-115", "claim"), ("top-area-51", "topic"),
                         ("col-fbi-vault-ufo", "collection")):
            res = self.call("get_record", id=rid)
            self.assertEqual(res["type"], typ, rid)
            self.assertEqual(res["id"], rid)
            S.check_row(self, res)
            S.check_refs(self, res["source_refs"])
        # the file-name form of an ID works too
        self.assertEqual(self.call("get_record", id="person-j-allen-hynek")["id"], "person:j-allen-hynek")

    def test_get_record_document_has_availability(self):
        rec = self.call("get_record", id="doc-bb-1948-01-07-godman-incident-33")["record"]
        self.assertIn("status", rec["availability"])

    def test_private_person_has_no_name(self):
        res = self.call("get_record", id=S.PRIVATE)
        self.assertNotIn("display", res["record"])
        self.assertIs(res["record"].get("public"), False)
        self.assertEqual(res["title"], res["record"]["label"])

    def test_stub_is_flagged(self):
        self.assertIn("stub_note", self.call("get_record", id=S.STUB))
        self.assertIn("stub_note", self.call("get_timeline", event_id=S.STUB))

    def test_get_record_unknown(self):
        with self.assertRaises(ToolError):
            call_tool(self.backend, "get_record", {"id": "evt-does-not-exist"})

    # ------------------------------------------------------------------ conflicts
    def test_list_conflicts_event(self):
        res = self.call("list_conflicts", event_id=S.EVENT)
        self.assertGreater(res["total"], 0)
        self.assertLessEqual(res["open"], res["total"])
        for c in res["conflicts"]:
            self.assertTrue(c["id"].startswith("cf-"))
            self.assertEqual(c["parent_id"], S.EVENT)
            self.assertRegex(c["cite_as"], S.CITE_RE)
            self.assertGreaterEqual(len(c["candidates"]), 1)
            S.check_refs(self, c["refs"])
            self.assertTrue(c["refs"], c["id"])
            self.assertTrue(c["url"].endswith("/events/mantell-kentucky-1948-01-07/#" + c["id"]), c["url"])

    def test_list_conflicts_all_and_status(self):
        everything = self.call("list_conflicts", limit=500)
        self.assertGreaterEqual(everything["total"], self.call("list_conflicts", event_id=S.EVENT)["total"])
        res = self.call("list_conflicts", status="open", limit=500)
        self.assertTrue(all(c["status"] == "open" for c in res["conflicts"]))
        self.assertEqual(res["total"], everything["open"])
        self.assertEqual(self.call("list_conflicts", limit=1)["count"], 1)

    # ------------------------------------------------------------------ timeline, drift
    def test_get_timeline(self):
        res = self.call("get_timeline", event_id=S.EVENT)
        self.assertEqual(res["event_id"], S.EVENT)
        self.assertRegex(res["cite_as"], S.CITE_RE)
        self.assertGreater(res["count"], 0)
        S.check_refs(self, res["refs"])
        self.assertTrue(res["refs"])
        for e in res["timeline"]:
            self.assertIn("what", e)
            for s in e["sources"]:          # a document ref, or text naming a script for computed entries
                self.assertTrue(s.get("ref") or s.get("text"), s)
                self.assertIn("strength", s)
        starts = [e["start"] for e in res["timeline"] if e.get("start")]
        self.assertTrue(starts)

    def test_get_drift(self):
        res = self.call("get_drift", event_id=S.EVENT)
        self.assertGreater(res["count"], 0)
        S.check_refs(self, res["refs"])
        for e in res["narrative_drift"]:
            self.assertIn("topic", e)
            self.assertIn("earliest", e)
            S.check_refs(self, e["refs"])

    def test_timeline_needs_an_event(self):
        with self.assertRaises(ToolError):
            call_tool(self.backend, "get_timeline", {"event_id": "doc-bb-1948-01-07-godman-incident-33"})
        with self.assertRaises(ToolError):
            call_tool(self.backend, "get_drift", {})

    # ------------------------------------------------------------------ list_events
    def test_list_events(self):
        res = self.call("list_events")
        self.assertEqual(res["total"], len(res["events"]))
        for e in res["events"]:
            S.check_row(self, e)
            self.assertTrue(e["id"].startswith("evt-"))
        ids = [e["id"] for e in self.call("list_events", year_from=1948, year_to=1948)["events"]]
        self.assertIn(S.EVENT, ids)
        self.assertNotIn(S.STUB, ids)
        self.assertEqual([e["id"] for e in self.call("list_events", status="stub")["events"]], [S.STUB])
        kinds = {e["event_kind"] for e in self.call("list_events", kind="proceeding")["events"]}
        self.assertEqual(kinds, {"proceeding"})
        self.assertIn(S.EVENT, [e["id"] for e in self.call("list_events", place="kentucky")["events"]])
        self.assertEqual(self.call("list_events", limit=1, offset=1)["count"], 1)

    def test_unknown_argument(self):
        with self.assertRaises(ToolError):
            call_tool(self.backend, "list_events", {"colour": "red"})


class ApiFixtureTests(ToolChecks, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.backend = S.api_backend()


class SqliteFixtureTests(ToolChecks, unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.backend = S.sqlite_backend()


class BackendsAgree(unittest.TestCase):
    """The static API and the SQLite tables give the same IDs and refs for the same records."""

    def test_same_answers(self):
        a, b = S.api_backend(), S.sqlite_backend()
        for name, args, key in (("get_timeline", {"event_id": S.EVENT}, "refs"),
                                ("get_drift", {"event_id": S.EVENT}, "refs"),
                                ("get_record", {"id": S.EVENT}, "source_refs")):
            self.assertEqual(call_tool(a, name, args)[key], call_tool(b, name, args)[key], name)
        ca = sorted(c["id"] for c in call_tool(a, "list_conflicts", {"limit": 500})["conflicts"])
        cb = sorted(c["id"] for c in call_tool(b, "list_conflicts", {"limit": 500})["conflicts"])
        self.assertEqual(ca, cb)
        ea = [e["id"] for e in call_tool(a, "list_events", {})["events"]]
        eb = [e["id"] for e in call_tool(b, "list_events", {})["events"]]
        self.assertEqual(sorted(ea), sorted(eb))


class FullBuildTests(unittest.TestCase):
    """Smoke test over a full local build, when this checkout has one (python site/build_site.py)."""

    def test_full_build(self):
        backends = S.full_build_backends()
        if not backends:
            self.skipTest("no local build (build/site or build/xenograph.sqlite)")
        for label, b in backends:
            with self.subTest(label):
                res = call_tool(b, "search", {"query": "mantell", "limit": 5})
                self.assertIn(S.EVENT, [r["id"] for r in res["results"]])
                self.assertGreater(call_tool(b, "get_timeline", {"event_id": S.EVENT})["count"], 10)
                self.assertGreater(call_tool(b, "list_conflicts", {})["total"], 100)
                self.assertGreater(call_tool(b, "list_events", {"status": "complete"})["total"], 20)


class Descriptions(unittest.TestCase):
    BANNED = ("craft", "ship", "vehicle", "propulsion", "evasive", "intelligent", "debunk", "hoax", "genuine",
              "credible", "anti-gravity", "explained away")

    def test_tools_say_no_verdicts(self):
        names = {t["name"] for t in TOOLS}
        self.assertEqual(names, {"search", "get_record", "list_conflicts", "get_timeline", "get_drift",
                                 "list_events"})
        for t in TOOLS:
            self.assertIn("no verdicts", t["description"], t["name"])
            self.assertIn("cite", t["description"], t["name"])
            low = t["description"].lower()
            for w in self.BANNED:
                self.assertNotIn(w, low, f"{t['name']}: {w}")


if __name__ == "__main__":
    unittest.main()
