"""Stdio MCP server for the Xenograph (Model Context Protocol, JSON-RPC 2.0 over stdin/stdout).

Standard library only: newline-delimited JSON-RPC messages on stdin, responses on stdout, logs on stderr.

    xenograph-mcp                                  # public API at https://xenograph.org (default)
    xenograph-mcp --source local --path ~/Xenograph  # a clone (build/site or build/xenograph.sqlite)
    xenograph-mcp --source hf                      # the Hugging Face dataset's xenograph.sqlite
    xenograph-mcp --call search '{"query": "Mantell"}'   # one call, print the result, exit (for testing)

Environment variables XENOGRAPH_SOURCE, XENOGRAPH_PATH, XENOGRAPH_BASE_URL and XENOGRAPH_RELEASE do the same as the
options (options win).
"""

import argparse
import json
import os
import sys
import threading
import traceback

from . import __version__
from .backends import NotFound, open_backend
from .tools import TOOLS, ToolError, call_tool

PROTOCOL_VERSIONS = ("2025-06-18", "2025-03-26", "2024-11-05")

INSTRUCTIONS = (
    "Xenograph is an open, neutral archive of UFO/UAP and related reports. It keeps observation and interpretation "
    "apart: a report says what was reported; an analysis is one attributed interpretation (official findings "
    "included), and analyses pointing different ways have the same weight; a context fact says what else was "
    "present, never what an object was; a claim records a theory with arguments on both sides and no verdict. When "
    "you answer: say which kind of record each statement comes from; never rank analyses or present one as the "
    "answer; give every candidate of a conflicting value; surface verification (a document that is only located has "
    "not been read); treat stub events as unchecked placeholders; refer to private people only by ID or role and "
    "never try to identify them; use descriptive words (not craft, ship, hoax, debunked, credible, genuine). Cite "
    "records as xenograph:<id>@<release> using cite_as from each result, with document IDs and pages for facts that "
    "rest on documents. Start with search or list_events, then get_record, get_timeline, list_conflicts and "
    "get_drift. Full rules: https://xenograph.org/llms.txt")


def tool_list():
    return [{k: t[k] for k in ("name", "title", "description", "inputSchema")}
            | {"annotations": {"readOnlyHint": True, "destructiveHint": False, "idempotentHint": True,
                               "openWorldHint": False}}
            for t in TOOLS]


class Server:
    def __init__(self, backend_factory, out=None, log=None):
        self._factory = backend_factory
        self._backend = None
        self._lock = threading.Lock()
        self.out = out or sys.stdout
        self.log = log or sys.stderr

    @property
    def backend(self):
        with self._lock:
            if self._backend is None:
                self._backend = self._factory()
            return self._backend

    # ------------------------------------------------------------------ dispatch
    def handle(self, msg):
        """Handle one decoded JSON-RPC message (or a batch list). Returns the response (or None)."""
        if isinstance(msg, list):
            res = [r for r in (self.handle(m) for m in msg) if r is not None]
            return res or None
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0":
            return self._error(None, -32600, "Invalid Request")
        mid = msg.get("id")
        method = msg.get("method")
        if method is None:          # a response to something we never send
            return None
        is_note = "id" not in msg
        try:
            result = self.dispatch(method, msg.get("params") or {})
        except _RpcError as e:
            return None if is_note else self._error(mid, e.code, e.message)
        except Exception as e:  # noqa: BLE001
            traceback.print_exc(file=self.log)
            return None if is_note else self._error(mid, -32603, f"Internal error: {e}")
        if is_note:
            return None
        return {"jsonrpc": "2.0", "id": mid, "result": result}

    def dispatch(self, method, params):
        if method == "initialize":
            want = params.get("protocolVersion")
            version = want if want in PROTOCOL_VERSIONS else PROTOCOL_VERSIONS[0]
            return {"protocolVersion": version,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {"name": "xenograph", "title": "Xenograph archive (read-only)",
                                   "version": __version__, "websiteUrl": "https://xenograph.org"},
                    "instructions": INSTRUCTIONS}
        if method in ("notifications/initialized", "notifications/cancelled", "initialized"):
            return None
        if method == "ping":
            return {}
        if method == "tools/list":
            return {"tools": tool_list()}
        if method == "tools/call":
            return self.call(params.get("name"), params.get("arguments") or {})
        if method == "resources/list":
            return {"resources": []}
        if method == "resources/templates/list":
            return {"resourceTemplates": []}
        if method == "prompts/list":
            return {"prompts": []}
        raise _RpcError(-32601, f"Method not found: {method}")

    def call(self, name, arguments):
        if not isinstance(arguments, dict):
            raise _RpcError(-32602, "arguments must be an object")
        if name not in {t["name"] for t in TOOLS}:
            raise _RpcError(-32602, f"Unknown tool: {name}")
        try:
            data = call_tool(self.backend, name, arguments)
        except ToolError as e:
            return {"content": [{"type": "text", "text": f"Error: {e}"}], "isError": True}
        except NotFound as e:       # a list or index file missing: the source has no API (yet)
            return {"content": [{"type": "text", "text": (
                f"Error: the archive source has no {e} . If the website does not serve /api/v1/ yet, run the server "
                f"with --source local --path <clone> or --source hf.")}], "isError": True}
        except Exception as e:  # noqa: BLE001  (network trouble, missing build ...)
            traceback.print_exc(file=self.log)
            return {"content": [{"type": "text", "text": f"Error reading the archive: {e}"}], "isError": True}
        return {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}],
                "structuredContent": data}

    @staticmethod
    def _error(mid, code, message):
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}

    # ------------------------------------------------------------------ stdio loop
    def serve(self, stdin=None):
        stdin = stdin or sys.stdin
        for line in stdin:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except ValueError:
                self.send(self._error(None, -32700, "Parse error"))
                continue
            resp = self.handle(msg)
            if resp is not None:
                self.send(resp)

    def send(self, obj):
        self.out.write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")
        self.out.flush()


class _RpcError(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message


def parse_args(argv=None):
    ap = argparse.ArgumentParser(prog="xenograph-mcp", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--source", choices=["api", "local", "hf"], default=os.environ.get("XENOGRAPH_SOURCE", "api"),
                    help="where to read the archive (default: api = https://xenograph.org)")
    ap.add_argument("--path", default=os.environ.get("XENOGRAPH_PATH"),
                    help="local: a clone, built site folder or .sqlite file; hf: cache folder; api: a built site "
                         "folder instead of the URL")
    ap.add_argument("--base-url", default=os.environ.get("XENOGRAPH_BASE_URL"),
                    help="API base URL (default https://xenograph.org); also used for page links")
    ap.add_argument("--release", default=os.environ.get("XENOGRAPH_RELEASE"),
                    help="release or commit to put in cite_as when the source does not name one (SQLite sources)")
    ap.add_argument("--ttl", type=int, default=3600, help="seconds to keep fetched API files (default 3600)")
    ap.add_argument("--call", nargs=2, metavar=("TOOL", "JSON"), help="run one tool call, print the result, exit")
    ap.add_argument("--version", action="version", version=f"xenograph-mcp {__version__}")
    return ap.parse_args(argv)


def main(argv=None):
    a = parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
        sys.stdin.reconfigure(encoding="utf-8")

    def factory():
        return open_backend(a.source, path=a.path, base_url=a.base_url, release=a.release, ttl=a.ttl)

    server = Server(factory)
    if a.call:
        res = server.call(a.call[0], json.loads(a.call[1]))
        print(res["content"][0]["text"] if res.get("isError") else
              json.dumps(res["structuredContent"], ensure_ascii=False, indent=1))
        sys.exit(1 if res.get("isError") else 0)
    print(f"xenograph-mcp {__version__}: source={a.source} {a.path or a.base_url or ''}".rstrip(), file=sys.stderr)
    server.serve()


if __name__ == "__main__":
    main()
