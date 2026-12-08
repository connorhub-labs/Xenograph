"""Shared test helpers: fixture backends and the checks every tool result must pass.

Runs under pytest (``pytest tools/mcp/tests``) or the standard library
(``python -m unittest discover -s tools/mcp/tests``).
"""

import json
import os
import re
import sqlite3
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.abspath(os.path.join(HERE, "..", "src"))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
if SRC not in sys.path:
    sys.path.insert(0, SRC)

from xenograph_mcp.backends import ApiBackend, SqliteBackend  # noqa: E402

FIXTURES = os.path.join(HERE, "fixtures")
SITE = os.path.join(FIXTURES, "site")
EVENT = "evt-mantell-kentucky-1948-01-07"
STUB = "evt-tunguska-1908"
PRIVATE = "group:clarksville-1948-01-07-observers"
CITE_RE = re.compile(r"^xenograph:[^@\s]+@[^@\s]+$")
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9:._-]*$")

_sqlite_path = None


def api_backend():
    return ApiBackend(SITE)


def sqlite_backend():
    """A temporary SQLite file built from fixtures/sqlite_rows.json (same tables as build/build.py)."""
    global _sqlite_path
    with open(os.path.join(FIXTURES, "sqlite_rows.json"), encoding="utf-8") as f:
        spec = json.load(f)
    if _sqlite_path is None or not os.path.isfile(_sqlite_path):
        fd, path = tempfile.mkstemp(suffix=".sqlite", prefix="xg-mcp-test-")
        os.close(fd)
        db = sqlite3.connect(path)
        for table, t in spec["tables"].items():
            cols = t["columns"]
            db.execute(f"create table {table} ({', '.join(chr(34) + c + chr(34) for c in cols)})")
            db.executemany(f"insert into {table} values ({','.join('?' * len(cols))})", t["rows"])
        db.commit()
        db.close()
        _sqlite_path = path
    return SqliteBackend(_sqlite_path, release=spec["release"])


def full_build_backends():
    """Backends over a full local build in this checkout, when one exists (skipped otherwise)."""
    out = []
    site = os.environ.get("XENOGRAPH_TEST_SITE") or os.path.join(REPO, "build", "site")
    if os.path.isfile(os.path.join(site, "api", "v1", "index.json")):
        out.append(("full site build", ApiBackend(site)))
    db = os.environ.get("XENOGRAPH_TEST_SQLITE") or os.path.join(REPO, "build", "xenograph.sqlite")
    if os.path.isfile(db):
        out.append(("full SQLite build", SqliteBackend(db, release="test")))
    return out


def walk_ids(obj, key_names=("id", "event_id", "parent_id", "record")):
    """Yield every value under an ID-like key anywhere in a result."""
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in key_names and isinstance(v, str):
                yield v
            yield from walk_ids(v, key_names)
    elif isinstance(obj, list):
        for x in obj:
            yield from walk_ids(x, key_names)


def check_envelope(tc, res):
    """Every result: archive name, release, the neutrality notice, JSON-serialisable."""
    tc.assertEqual(res["archive"], "Xenograph")
    tc.assertTrue(res["release"])
    tc.assertIn("neutral", res["notice"])
    tc.assertIn("verdict", res["notice"])
    json.dumps(res)


def check_row(tc, row):
    """A result row that points at a record: a valid ID, a cite_as for that ID and an absolute URL."""
    tc.assertRegex(row["id"], ID_RE)
    tc.assertRegex(row["cite_as"], CITE_RE)
    tc.assertTrue(row["cite_as"].startswith(f"xenograph:{row['id']}@") or row.get("parent_id"))
    if row.get("url"):
        tc.assertTrue(row["url"].startswith("https://"), row["url"])


def check_refs(tc, refs):
    tc.assertIsInstance(refs, list)
    for r in refs:
        tc.assertIsInstance(r, str)
        tc.assertRegex(r, ID_RE)
