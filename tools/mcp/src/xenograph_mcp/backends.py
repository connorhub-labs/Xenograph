"""Where the server reads the archive from.

Two shapes of data, three places:

* ``ApiBackend``: the static read-only JSON API (``/api/v1/``) that the website build writes. Either the public site
  (``https://xenograph.org``, the default) or a local folder holding a built site (``build/site`` in a clone, after
  ``python site/build_site.py``).
* ``SqliteBackend``: the SQLite file the dataset build writes (``build/xenograph.sqlite`` in a clone, after
  ``python build/build.py``), or the copy published on Hugging Face (``xenograph-org/xenograph``), downloaded once
  and cached.

Both give the tools the same things: the release, list rows, one record with what it cites and what cites it, every
conflict, and the compact search rows. Nothing here writes to the archive.
"""

import json
import os
import re
import sqlite3
import time
import urllib.error
import urllib.request

DEFAULT_BASE = "https://xenograph.org"
HF_REPO = "xenograph-org/xenograph"
HF_SQLITE = f"https://huggingface.co/datasets/{HF_REPO}/resolve/main/xenograph.sqlite"
HF_CARD = f"https://huggingface.co/datasets/{HF_REPO}/resolve/main/README.md"
USER_AGENT = "xenograph-mcp/0.1 (+https://xenograph.org/api/)"

LIST_NAMES = ("events", "collections", "topics", "claims", "reports", "analyses", "documents", "people", "context",
              "links", "sources")
TYPE_OF_LIST = {"events": "event", "collections": "collection", "topics": "topic", "claims": "claim",
                "reports": "report", "analyses": "analysis", "documents": "document", "people": "person",
                "context": "context", "links": "link", "sources": "source"}


class NotFound(Exception):
    pass


def safe_id(rid):
    """File name rule shared with the website: every character outside A-Z a-z 0-9 . _ - becomes '-'."""
    return re.sub(r"[^A-Za-z0-9._-]", "-", rid)


def page_url(rid, rtype, record=None):
    """Root-relative page URL, the same rule as site/build_site.py (rec_url)."""
    if rtype == "collection":
        return f"/collections/{rid[4:] if rid.startswith('col-') else rid}/"
    if rtype in ("claim", "topic"):
        return f"/{rtype}s/{rid[4:] if rid[:4] in ('clm-', 'top-') else rid}/"
    if rtype == "event":
        base = "proceedings" if (record or {}).get("event_kind") == "proceeding" else "events"
        return f"/{base}/{rid[4:] if rid.startswith('evt-') else rid}/"
    return f"/records/{safe_id(rid)}/"


def _http_get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json, */*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


class Backend:
    """Interface the tools use. ``site`` is the public base URL used to make page links absolute."""

    kind = "base"
    site = DEFAULT_BASE

    def describe(self):
        return {"kind": self.kind}

    def release(self):
        raise NotImplementedError

    def list(self, name):
        raise NotImplementedError

    def record(self, rid):
        raise NotImplementedError

    def conflicts(self):
        raise NotImplementedError

    def search_rows(self):
        raise NotImplementedError


# ---------------------------------------------------------------------------------------------------- static JSON API
class ApiBackend(Backend):
    """Reads ``/api/v1/`` from a URL (``https://...``) or from a built site folder on disk."""

    kind = "api"

    def __init__(self, base=DEFAULT_BASE, ttl=3600, site=None):
        self.base = base.rstrip("/").rstrip("\\")
        self.remote = self.base.startswith(("http://", "https://"))
        if not self.remote and not os.path.isfile(os.path.join(self.base, "api", "v1", "index.json")):
            raise FileNotFoundError(
                f"{self.base} has no api/v1/index.json. Point at a built site folder (python site/build_site.py "
                f"writes build/site) or at a URL.")
        self.ttl = ttl
        self._cache = {}
        self.site = site or (self.base if self.remote else DEFAULT_BASE)

    def describe(self):
        return {"kind": "public API" if self.remote else "local built site", "location": self.base}

    def get(self, path):
        """GET a root-relative path ('/api/v1/events.json'), parsed, with a time-limited cache."""
        hit = self._cache.get(path)
        now = time.time()
        if hit and (not self.remote or now - hit[0] < self.ttl):
            return hit[1]
        try:
            if self.remote:
                raw = _http_get(self.base + path)
            else:
                fp = os.path.join(self.base, *path.strip("/").split("/"))
                with open(fp, "rb") as f:
                    raw = f.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise NotFound(path)
            raise
        except FileNotFoundError:
            raise NotFound(path)
        data = json.loads(raw.decode("utf-8"))
        self._cache[path] = (now, data)
        return data

    def release(self):
        return self.get("/api/v1/index.json").get("release") or "unknown"

    def list(self, name):
        return self.get(f"/api/v1/{name}.json")["items"]

    def record(self, rid):
        return self.get(f"/api/v1/records/{safe_id(rid)}.json")

    def conflicts(self):
        return self.get("/api/v1/conflicts.json")["items"]

    def search_rows(self):
        return self.get("/api/v1/search.json")["items"]


# ---------------------------------------------------------------------------------------------------- SQLite tables
RECORD_TABLES = (("events", "event"), ("reports", "report"), ("documents", "document"), ("people", "person"),
                 ("analyses", "analysis"), ("claims", "claim"), ("topics", "topic"), ("collections", "collection"),
                 ("context", "context"), ("links", "link"), ("sources", "source"))


def _j(s, default=None):
    if s is None or s == "":
        return default
    try:
        return json.loads(s)
    except (TypeError, ValueError):
        return default


def _short(s, n=300):
    s = " ".join(str(s or "").split())
    return s if len(s) <= n else s[: n - 1].rsplit(" ", 1)[0] + "…"


def _iso(v):
    if isinstance(v, dict):
        v = v.get("value")
    return str(v)[:10] if v else None


class SqliteBackend(Backend):
    """Reads the dataset tables (``xenograph.sqlite``): a local build or the Hugging Face copy."""

    kind = "sqlite"

    def __init__(self, path, release=None, label="local SQLite", site=DEFAULT_BASE):
        if not os.path.isfile(path):
            raise FileNotFoundError(f"{path} not found (python build/build.py writes build/xenograph.sqlite)")
        self.path = path
        self.label = label
        self._release = release
        self.site = site
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self._types = None
        self._lists = {}
        self._safe = None

    def describe(self):
        return {"kind": self.label, "location": self.path}

    def release(self):
        return self._release or "unknown"

    def q(self, sql, args=()):
        return self.db.execute(sql, args).fetchall()

    def types(self):
        """id -> (type, table) for every record."""
        if self._types is None:
            t = {}
            for table, typ in RECORD_TABLES:
                for r in self.q(f"select id from {table}"):
                    t[r["id"]] = (typ, table)
            self._types = t
        return self._types

    def _title(self, typ, rec):
        if typ == "person":
            if rec.get("public") is True and rec.get("display") and not rec.get("minor"):
                return rec["display"]
            return rec.get("label") or rec["id"]
        if typ == "source":
            return rec.get("name") or rec["id"]
        if typ == "report":
            return (rec.get("location") or {}).get("as_written") or _short(rec.get("summary"), 90) or rec["id"]
        if typ == "context":
            return _short(rec.get("fact"), 90) or rec["id"]
        return rec.get("title") or rec["id"]

    def _load(self, rid):
        hit = self.types().get(rid)
        if not hit:
            return None, None
        typ, table = hit
        row = self.q(f"select json from {table} where id = ?", (rid,))
        return typ, _j(row[0]["json"], {}) if row else {}

    def _resolve(self, rid):
        if rid in self.types():
            return rid
        if self._safe is None:
            self._safe = {safe_id(k): k for k in self.types()}
        return self._safe.get(safe_id(rid))

    def record(self, rid):
        rid = self._resolve(rid)
        if not rid:
            raise NotFound(rid)
        typ, rec = self._load(rid)

        def refs(rows, key, tkey):
            seen, kinds = {}, {}
            for c in rows:
                seen.setdefault(c[key], set()).add(c["field"])
                kinds[c[key]] = c[tkey]
            types = self.types()
            return [{"id": k, "type": types.get(k, (kinds.get(k),))[0], "fields": sorted(v)}
                    for k, v in sorted(seen.items())]

        out = {"id": rid, "type": typ, "title": self._title(typ, rec), "cite_as": f"xenograph:{rid}@{self.release()}",
               "page": self.site + page_url(rid, typ, rec), "record": rec}
        out["cites"] = refs(self.q("select to_id, field, to_type from citations where from_id = ?", (rid,)),
                            "to_id", "to_type")
        out["cited_by"] = refs(self.q("select from_id, field, from_type from citations where to_id = ? and "
                                      "via = 'cites'", (rid,)), "from_id", "from_type")
        out["in_events"] = [r[0] for r in self.q("select distinct event_id from event_members where member_id = ?",
                                                 (rid,))]
        out["in_collections"] = [r[0] for r in self.q(
            "select distinct collection_id from collection_members where member_id = ?", (rid,))]
        out["in_topics"] = [r[0] for r in self.q("select distinct topic_id from topic_members where member_id = ?",
                                                 (rid,))]
        out["claims_citing"] = [r[0] for r in self.q(
            "select distinct claim_id from claim_links where target_id = ? and relation = 'relies_on'", (rid,))]
        return out

    def list(self, name):
        if name in self._lists:
            return self._lists[name]
        typ = TYPE_OF_LIST[name]
        rows = []
        member_of = {}
        if typ not in ("event", "collection", "topic", "claim"):
            for r in self.q("select event_id, member_id from event_members"):
                member_of.setdefault(r["member_id"], []).append(r["event_id"])
        for r in self.q(f"select id, json from {name} order by id"):
            rec = _j(r["json"], {})
            rid = r["id"]
            row = {"id": rid, "title": self._title(typ, rec), "page": page_url(rid, typ, rec),
                   "api": f"/api/v1/records/{safe_id(rid)}.json"}
            if typ == "event":
                p = rec.get("period") or {}
                row.update({"event_kind": rec.get("event_kind") or "encounter",
                            "record_status": rec.get("record_status") or "complete",
                            "category": rec.get("category"), "region": rec.get("region"),
                            "start": _iso(p.get("start")), "end": _iso(p.get("end")),
                            "description": _short(rec.get("description"))})
                if rec.get("event_kind") == "proceeding":
                    row["proceeding_type"] = (rec.get("proceeding") or {}).get("type")
            elif typ == "report":
                obs = rec.get("observed") or {}
                st = obs.get("start") if isinstance(obs.get("start"), dict) else {}
                row.update({"start": _iso(st), "when": st.get("as_written"),
                            "location": (rec.get("location") or {}).get("as_written"),
                            "summary": _short(rec.get("summary"))})
            elif typ == "document":
                av = rec.get("availability") or {}
                row.update({"kind": rec.get("kind"), "medium": rec.get("medium"), "date": _iso(rec.get("date")),
                            "availability": av.get("status"), "depth": av.get("depth"), "url": rec.get("url")})
            elif typ == "analysis":
                row.update({"kind": rec.get("kind"), "date": _iso(rec.get("date")),
                            "about": rec.get("about") or [], "responds_to": rec.get("responds_to") or [],
                            "response_stance": rec.get("response_stance")})
            elif typ == "claim":
                row.update({"kind": rec.get("kind"), "statement": _short(rec.get("statement"))})
            elif typ == "topic":
                row.update({"summary": _short(rec.get("summary"))})
            elif typ == "person":
                row.update({"public": rec.get("public") is True and not rec.get("minor"), "role": rec.get("role")})
            elif typ == "context":
                row.update({"layer": rec.get("layer"), "fact": _short(rec.get("fact"))})
            if rid in member_of:
                row["events"] = member_of[rid]
            rows.append(row)
        if typ == "event":
            rows.sort(key=lambda x: (x.get("start") or "9999", x["id"]))
        self._lists[name] = rows
        return rows

    def conflicts(self):
        out = []
        for table, pcol, ptype, ptable in (("event_conflicts", "event_id", "event", "events"),
                                          ("collection_conflicts", "collection_id", "collection", "collections"),
                                          ("claim_conflicts", "claim_id", "claim", "claims")):
            kind = "event_kind" if ptable == "events" else "null"
            parents = {r["id"]: (r["title"], r["k"]) for r in self.q(f"select id, title, {kind} as k from {ptable}")}
            for r in self.q(f"select * from {table}"):
                title, k = parents.get(r[pcol], (None, None))
                item = {"parent_id": r[pcol], "parent_type": ptype, "parent_title": title,
                        "id": r["id"], "record": r["record_id"], "field": r["field"],
                        "description": r["description"], "status": r["status"],
                        "candidates": _j(r["candidates"], [])}
                if r["next_step"]:
                    item["next_step"] = r["next_step"]
                if r["id"]:
                    item["page"] = page_url(r[pcol], ptype, {"event_kind": k}) + "#" + r["id"]
                out.append(item)
        return out

    def search_rows(self):
        rows = []
        for table, typ in RECORD_TABLES:
            for r in self.q(f"select id, json from {table}"):
                rec = _j(r["json"], {})
                text = (rec.get("summary") or rec.get("description") or rec.get("statement") or rec.get("fact")
                        or rec.get("evaluation_as_written") or rec.get("role") or "")
                stype = typ
                if typ == "event":
                    stype = "proceeding" if rec.get("event_kind") == "proceeding" else "event"
                    if rec.get("record_status") == "stub":
                        stype += " (stub)"
                rows.append([r["id"], stype, _short(self._title(typ, rec), 140), _short(text, 140),
                             page_url(r["id"], typ, rec)])
        return rows


# ---------------------------------------------------------------------------------------------------- choosing one
def _repo_release(repo):
    try:
        with open(os.path.join(repo, "VERSION"), encoding="utf-8") as f:
            v = f.read().strip()
        return v if v.startswith("v") else f"v{v}"
    except OSError:
        return None


def _hf_release(cache_dir):
    """The commit the Hugging Face upload was built from, as named on its card, else None."""
    try:
        card = _http_get(HF_CARD, timeout=30).decode("utf-8", "replace")
    except Exception:
        return None
    # The card says: **This upload:** built from commit [`631ed07`](https://github.com/.../commit/<sha>) on ...
    m = (re.search(r"built from commit\W{0,4}([0-9a-f]{7,40})\b", card, re.I)
         or re.search(r"commit[^0-9a-f\n]{0,40}\b([0-9a-f]{7,40})\b", card, re.I))
    return m.group(1)[:7] if m else None


def hf_sqlite(cache_dir=None, max_age=86400):
    """Download xenograph.sqlite from Hugging Face into the cache folder (again once it is older than max_age)."""
    cache_dir = cache_dir or os.path.join(os.path.expanduser("~"), ".cache", "xenograph-mcp")
    os.makedirs(cache_dir, exist_ok=True)
    path = os.path.join(cache_dir, "xenograph.sqlite")
    if not os.path.isfile(path) or time.time() - os.path.getmtime(path) > max_age:
        tmp = path + ".part"
        req = urllib.request.Request(HF_SQLITE, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=300) as resp, open(tmp, "wb") as f:
            while True:
                chunk = resp.read(1 << 20)
                if not chunk:
                    break
                f.write(chunk)
        os.replace(tmp, path)
    return path


def open_backend(source="api", path=None, base_url=None, release=None, ttl=3600):
    """Pick a backend.

    source='api'   base_url (default https://xenograph.org) or a built site folder in ``path``
    source='local' a clone (uses build/site if built, else build/xenograph.sqlite), a built site folder, or a
                   .sqlite file
    source='hf'    the Hugging Face dataset's xenograph.sqlite (downloaded to ``path`` or ~/.cache/xenograph-mcp)
    """
    source = (source or "api").lower()
    if source == "api":
        if path:
            return ApiBackend(path, site=base_url)
        return ApiBackend(base_url or DEFAULT_BASE, ttl=ttl)
    if source == "local":
        if not path:
            raise ValueError("source 'local' needs a path (a clone, a built site folder or a .sqlite file)")
        if os.path.isfile(path):          # build/xenograph.sqlite in a clone: the clone's VERSION names the release
            guess = _repo_release(os.path.dirname(os.path.dirname(os.path.abspath(path))))
            return SqliteBackend(path, release=release or guess, site=base_url or DEFAULT_BASE)
        if os.path.isfile(os.path.join(path, "api", "v1", "index.json")):
            return ApiBackend(path, site=base_url)
        site_dir = os.path.join(path, "build", "site")
        if os.path.isfile(os.path.join(site_dir, "api", "v1", "index.json")):
            return ApiBackend(site_dir, site=base_url)
        db = os.path.join(path, "build", "xenograph.sqlite")
        if os.path.isfile(db):
            return SqliteBackend(db, release=release or _repo_release(path), label="local clone (SQLite)",
                                 site=base_url or DEFAULT_BASE)
        raise FileNotFoundError(
            f"{path}: no build/site/api/v1 and no build/xenograph.sqlite. In the clone run "
            f"'python site/build_site.py' (or 'python build/build.py --no-parquet').")
    if source in ("hf", "huggingface"):
        db = hf_sqlite(path)
        return SqliteBackend(db, release=release or _hf_release(path), label="Hugging Face dataset",
                             site=base_url or DEFAULT_BASE)
    raise ValueError(f"unknown source {source!r} (use api, local or hf)")
