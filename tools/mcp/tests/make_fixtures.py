"""Regenerate the test fixtures from a local build (maintainers only; the tests use the committed fixtures).

    python site/build_site.py && python build/build.py --no-parquet     # in the repository root
    python tools/mcp/tests/make_fixtures.py

Writes tools/mcp/tests/fixtures/site/api/v1/ (a built-site subset: index, lists, conflicts, search and record files
for a handful of records) and fixtures/sqlite_rows.json (the same records' rows of the dataset tables; the tests load
them into a temporary SQLite file).
"""

import json
import os
import shutil
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
SITE = os.path.join(REPO, "build", "site", "api", "v1")
DB = os.path.join(REPO, "build", "xenograph.sqlite")
OUT = os.path.join(HERE, "fixtures")

IDS = [
    "evt-mantell-kentucky-1948-01-07",               # a compiled encounter: timeline, conflicts, drift
    "evt-tunguska-1908",                             # a stub
    "evt-samford-press-conference-1952-07-29",       # a proceeding
    "rpt-1948-01-07-mantell-radio-reports",          # a report
    "doc-bb-1948-01-07-godman-incident-33",          # a document
    "ana-ruppelt-1956-skyhook",                      # an analysis
    "person:j-allen-hynek",                          # a public person
    "group:clarksville-1948-01-07-observers",        # a private group (no name)
    "clm-lazar-element-115",                         # a claim
    "top-area-51",                                   # a topic
    "col-fbi-vault-ufo",                             # a collection
]
LISTS = ("events", "collections", "topics", "claims", "reports", "analyses", "documents", "people", "context",
         "links", "sources")


def safe(rid):
    import re
    return re.sub(r"[^A-Za-z0-9._-]", "-", rid)


def load(name):
    with open(os.path.join(SITE, name), encoding="utf-8") as f:
        return json.load(f)


def dump(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=None, separators=(",", ":"))
        f.write("\n")


def site_fixture():
    out = os.path.join(OUT, "site", "api", "v1")
    if os.path.isdir(out):
        shutil.rmtree(out)
    ids = set(IDS)
    index = load("index.json")
    for name in LISTS:
        d = load(f"{name}.json")
        d["items"] = [r for r in d["items"] if r["id"] in ids]
        d["count"] = len(d["items"])
        index["counts"][name] = d["count"]
        dump(os.path.join(out, f"{name}.json"), d)
    for name in ("conflicts", "open-questions"):
        d = load(f"{name}.json")
        d["items"] = [r for r in d["items"] if r["parent_id"] in ids]
        d["count"] = len(d["items"])
        dump(os.path.join(out, f"{name}.json"), d)
    d = load("search.json")
    d["items"] = [r for r in d["items"] if r[0] in ids]
    d["count"] = len(d["items"])
    dump(os.path.join(out, "search.json"), d)
    for rid in IDS:
        dump(os.path.join(out, "records", f"{safe(rid)}.json"), load(f"records/{safe(rid)}.json"))
    index["counts"]["records"] = len(IDS)
    dump(os.path.join(out, "index.json"), index)


def sqlite_fixture():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    ids = list(IDS)
    marks = ",".join("?" * len(ids))
    plan = {
        "events": "id", "reports": "id", "documents": "id", "people": "id", "analyses": "id", "claims": "id",
        "topics": "id", "collections": "id", "context": "id", "links": "id", "sources": "id",
        "event_members": "event_id", "collection_members": "collection_id", "topic_members": "topic_id",
        "event_conflicts": "event_id", "claim_conflicts": "claim_id", "collection_conflicts": "collection_id",
        "citations": "from_id", "claim_links": "claim_id",
    }
    tables = {}
    for table, col in plan.items():
        cols = [r[1] for r in c.execute(f"pragma table_info({table})")]
        rows = [list(r) for r in c.execute(f"select * from {table} where {col} in ({marks})", ids)]
        if table == "citations":    # also what cites our records
            rows += [list(r) for r in c.execute(
                f"select * from citations where to_id in ({marks}) and from_id not in ({marks})", ids + ids)]
        tables[table] = {"columns": cols, "rows": rows}
    dump(os.path.join(OUT, "sqlite_rows.json"), {"release": "v0.80.0", "tables": tables})


if __name__ == "__main__":
    site_fixture()
    sqlite_fixture()
    print("fixtures written to", OUT)
