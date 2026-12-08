"""The MCP protocol layer: initialize, tools/list, tools/call, errors, and a real stdio round trip."""

import io
import json
import os
import subprocess
import sys
import unittest

import _support as S
from xenograph_mcp.server import INSTRUCTIONS, PROTOCOL_VERSIONS, Server


def rpc(mid, method, params=None):
    m = {"jsonrpc": "2.0", "id": mid, "method": method}
    if params is not None:
        m["params"] = params
    return m


class ProtocolTests(unittest.TestCase):
    def setUp(self):
        self.server = Server(S.api_backend, out=io.StringIO(), log=io.StringIO())

    def test_initialize(self):
        res = self.server.handle(rpc(1, "initialize", {"protocolVersion": "2025-03-26", "capabilities": {},
                                                        "clientInfo": {"name": "t", "version": "0"}}))
        r = res["result"]
        self.assertEqual(r["protocolVersion"], "2025-03-26")
        self.assertIn("tools", r["capabilities"])
        self.assertEqual(r["serverInfo"]["name"], "xenograph")
        self.assertIn("neutral", r["instructions"])
        self.assertIn("verdict", r["instructions"])
        self.assertIn("xenograph:<id>@<release>", r["instructions"])
        # an unknown version gets the newest one we speak
        r = self.server.handle(rpc(2, "initialize", {"protocolVersion": "1999-01-01"}))["result"]
        self.assertEqual(r["protocolVersion"], PROTOCOL_VERSIONS[0])

    def test_notifications_get_no_reply(self):
        self.assertIsNone(self.server.handle({"jsonrpc": "2.0", "method": "notifications/initialized"}))

    def test_tools_list(self):
        tools = self.server.handle(rpc(3, "tools/list"))["result"]["tools"]
        self.assertEqual(len(tools), 6)
        for t in tools:
            self.assertEqual(t["inputSchema"]["type"], "object")
            self.assertTrue(t["annotations"]["readOnlyHint"])
            self.assertNotIn("fn", t)
        json.dumps(tools)

    def test_tools_call(self):
        res = self.server.handle(rpc(4, "tools/call", {"name": "get_timeline",
                                                       "arguments": {"event_id": S.EVENT}}))["result"]
        self.assertFalse(res.get("isError"))
        data = json.loads(res["content"][0]["text"])
        self.assertEqual(data, res["structuredContent"])
        self.assertEqual(data["event_id"], S.EVENT)
        self.assertTrue(data["refs"])

    def test_tool_error_is_a_result(self):
        res = self.server.handle(rpc(5, "tools/call", {"name": "get_record", "arguments": {"id": "nope"}}))
        self.assertTrue(res["result"]["isError"])
        res = self.server.handle(rpc(6, "tools/call", {"name": "no_such_tool", "arguments": {}}))
        self.assertEqual(res["error"]["code"], -32602)

    def test_unknown_method_and_ping(self):
        self.assertEqual(self.server.handle(rpc(7, "sampling/whatever"))["error"]["code"], -32601)
        self.assertEqual(self.server.handle(rpc(8, "ping"))["result"], {})
        self.assertEqual(self.server.handle({"id": 9})["error"]["code"], -32600)

    def test_batch(self):
        res = self.server.handle([rpc(10, "ping"), {"jsonrpc": "2.0", "method": "notifications/initialized"}])
        self.assertEqual(len(res), 1)

    def test_instructions_cover_rules(self):
        for phrase in ("report", "analysis", "conflicting", "stub", "private", "cite_as"):
            self.assertIn(phrase, INSTRUCTIONS)


class StdioRoundTrip(unittest.TestCase):
    """Start the real console entry point as a subprocess and talk MCP to it over stdio."""

    def test_stdio(self):
        msgs = [rpc(1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                                      "clientInfo": {"name": "test", "version": "0"}}),
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                rpc(2, "tools/list"),
                rpc(3, "tools/call", {"name": "search", "arguments": {"query": "mantell", "limit": 2}}),
                rpc(4, "tools/call", {"name": "list_conflicts", "arguments": {"event_id": S.EVENT, "limit": 1}})]
        env = dict(os.environ, PYTHONPATH=S.SRC + os.pathsep + os.environ.get("PYTHONPATH", ""))
        proc = subprocess.run([sys.executable, "-m", "xenograph_mcp", "--source", "api", "--path", S.SITE],
                              input="\n".join(json.dumps(m) for m in msgs) + "\n", capture_output=True, text=True,
                              encoding="utf-8", env=env, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        out = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        self.assertEqual([m["id"] for m in out], [1, 2, 3, 4])
        self.assertEqual(out[0]["result"]["serverInfo"]["name"], "xenograph")
        self.assertEqual(len(out[1]["result"]["tools"]), 6)
        search = out[2]["result"]["structuredContent"]
        self.assertTrue(search["results"])
        for r in search["results"]:
            self.assertRegex(r["cite_as"], S.CITE_RE)
        conflict = out[3]["result"]["structuredContent"]["conflicts"][0]
        self.assertTrue(conflict["refs"])

    def test_cli_call(self):
        env = dict(os.environ, PYTHONPATH=S.SRC + os.pathsep + os.environ.get("PYTHONPATH", ""))
        proc = subprocess.run([sys.executable, "-m", "xenograph_mcp", "--source", "local", "--path", S.SITE,
                               "--call", "get_drift", json.dumps({"event_id": S.EVENT})],
                              capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout)["event_id"], S.EVENT)


class Packaging(unittest.TestCase):
    MCP = os.path.dirname(S.SRC)

    def test_entry_point(self):
        try:
            import tomllib
        except ImportError:                     # Python < 3.11
            self.skipTest("tomllib needs Python 3.11+")
        with open(os.path.join(self.MCP, "pyproject.toml"), "rb") as f:
            meta = tomllib.load(f)
        self.assertEqual(meta["project"]["name"], "xenograph-mcp")
        self.assertEqual(meta["project"]["dependencies"], [])
        target = meta["project"]["scripts"]["xenograph-mcp"]
        mod, func = target.split(":")
        import importlib
        self.assertTrue(callable(getattr(importlib.import_module(mod), func)))
        from xenograph_mcp import __version__
        self.assertEqual(meta["project"]["version"], __version__)

    def test_worker_definitions_in_sync(self):
        proc = subprocess.run([sys.executable, os.path.join(self.MCP, "sync_worker.py"), "--check"],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_worker_suite(self):
        import shutil
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed: run 'node --test test/' in tools/mcp/worker")
        proc = subprocess.run([node, "--test", "test/"], cwd=os.path.join(self.MCP, "worker"), capture_output=True,
                              text=True, timeout=120)
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)


if __name__ == "__main__":
    unittest.main()
