"""Search-engine, AI-crawler and static-API output for the Xenograph website.

Called by site/build_site.py (class Site) after the pages are built. Everything here is generated from the records:

  robots.txt          every crawler allowed, the named search and AI crawlers listed explicitly, sitemap linked
  sitemap.xml         a sitemap index; the URLs themselves are in sitemap-<section>[-<n>].xml (at most SITEMAP_CHUNK each)
  llms-full.txt       the expanded plain-text guide: what the archive is, record types, citing, the neutrality and
                      sourcing rules, the API, and every topic, claim, collection and event with its URLs
  /api/               a read-only JSON API made of static files (documented on /api/ and in /api/v1/openapi.json)
  /search/            a client-side search page over /api/v1/search.json
  verification files  Google Search Console and Bing Webmaster, from site/verification.yaml (empty = none written)

The API is versioned: paths under /api/v1/ and the fields they carry only grow. A change that renames or removes a
path or field goes to /api/v2/. See docs/HOWTO_website.md, section "Read-only API".
"""
from __future__ import annotations

import html
import json
import os
import re

import yaml

API_VERSION = "1"
API = "/api/v1"
SITEMAP_CHUNK = 5000

# Crawlers named explicitly in robots.txt (each allowed everywhere). Order: search engines, then AI systems.
CRAWLERS = [
    ("Googlebot", "Google Search"),
    ("Bingbot", "Microsoft Bing"),
    ("Google-Extended", "Google Gemini and Vertex AI"),
    ("Applebot-Extended", "Apple Intelligence"),
    ("GPTBot", "OpenAI model training"),
    ("OAI-SearchBot", "OpenAI ChatGPT search"),
    ("ChatGPT-User", "ChatGPT fetching a page for a user"),
    ("ClaudeBot", "Anthropic model training"),
    ("Claude-SearchBot", "Anthropic Claude search"),
    ("Claude-User", "Claude fetching a page for a user"),
    ("PerplexityBot", "Perplexity search"),
    ("CCBot", "Common Crawl"),
]

# API list endpoints: (file name, record type, what it lists)
LISTS = [
    ("events", "event", "Every event: encounters, proceedings (hearings, briefings, releases) and stubs."),
    ("collections", "collection", "Collections: bodies of records released or held together."),
    ("topics", "topic", "Topics: hubs for big subjects as UFO literature uses them."),
    ("claims", "claim", "Claims: theories, allegations, testimony claims, legends and identifications (no verdicts)."),
    ("reports", "report", "Reports: what was reported, without verdicts."),
    ("analyses", "analysis", "Analyses: attributed interpretations, official findings included."),
    ("documents", "document", "Documents: every source the archive cites, read or not, with its availability."),
    ("people", "person", "People: officials and public figures by name; private people by pseudonymous ID and role."),
    ("context", "context", "Context facts: what else was present (Moon, planets, weather, balloons)."),
    ("links", "link", "Links: groupings of records (same witness, same object ...)."),
    ("sources", "source", "Source datasheets: how reports were ingested."),
]

VERIFY_DEFAULTS = {"google_site_verification": "", "google_html_file": "", "bing_site_auth": ""}


def E(s):
    return html.escape("" if s is None else str(s), quote=True)


def short(s, n=160):
    """Whitespace-collapsed text cut at a word boundary to at most n characters."""
    s = " ".join(str(s or "").split())
    if len(s) <= n:
        return s
    cut = s[: n - 1]
    if " " in cut[n // 2:]:
        cut = cut[: cut.rfind(" ")]
    return cut.rstrip(" ,;:.") + "…"


def iso_date(v):
    """An ISO 8601 date (YYYY, YYYY-MM, YYYY-MM-DD or a full timestamp) from a value or value object, else None."""
    if isinstance(v, dict):
        v = v.get("value")
    if v is None:
        return None
    m = re.match(r"^\d{4}(?:-\d{2}(?:-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d{2}:?\d{2})?)?)?)?", str(v))
    return m.group(0).replace(" ", "T") if m else None


def load_verification(path):
    """site/verification.yaml -> dict with the three keys (missing file or keys = empty)."""
    out = dict(VERIFY_DEFAULTS)
    if os.path.exists(path):
        with open(path, encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
        for k in out:
            out[k] = str(data.get(k) or "").strip()
    return out


def verification_meta(cfg):
    """<meta> tags for the home page (empty tokens give none)."""
    tags = []
    if cfg.get("google_site_verification"):
        tags.append(f'<meta name="google-site-verification" content="{E(cfg["google_site_verification"])}">')
    if cfg.get("bing_site_auth"):
        tags.append(f'<meta name="msvalidate.01" content="{E(cfg["bing_site_auth"])}">')
    return tags


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n"


class Seo:
    def __init__(self, site):
        self.s = site

    # ------------------------------------------------------------------ helpers
    def abs(self, path):
        return self.s.base + path

    def api_url(self, rid):
        return f"{API}/records/{self.s.safe(rid)}.json"

    def data_url(self, rid):
        """The richer per-record JSON under /data/ (events, collections, topics, claims), or None."""
        t, r = self.s.by_id[rid]
        if t == "event":
            return f"/data/events/{self.s.slug(rid)}.json"
        if t == "collection":
            return f"/data/collections/{self.s.col_slug(rid)}.json"
        if t in ("topic", "claim"):
            return f"/data/{t}s/{self.s.pfx_slug(rid)}.json"
        return None

    def text_of(self, rid):
        t, r = self.s.by_id[rid]
        return (r.get("summary") or r.get("description") or r.get("statement") or r.get("fact")
                or r.get("evaluation_as_written") or r.get("role") or "")

    def search_type(self, rid):
        t, r = self.s.by_id[rid]
        if t == "event":
            kind = "proceeding" if self.s.is_proceeding(r) else "event"
            return f"{kind} (stub)" if self.s.is_stub(r) else kind
        return t

    def meta(self):
        s = self.s
        return {"api_version": API_VERSION, "release": s.release, "site": s.base, "repository": s.repo,
                "rules": s.gh_blob("AGENTS.md"), "licence": "CC BY 4.0 (data); source material keeps its own rights",
                "licence_url": "https://creativecommons.org/licenses/by/4.0/"}

    # ------------------------------------------------------------------ list rows
    def row(self, rid):
        s = self.s
        t, r = s.by_id[rid]
        row = {"id": rid, "title": s.title_of(rid), "page": s.rec_url(rid), "api": self.api_url(rid)}
        du = self.data_url(rid)
        if du:
            row["data"] = du
        if t == "event":
            p = r.get("period") or {}
            st = s.event_stats(r)
            row.update({"event_kind": r.get("event_kind") or "encounter", "record_status": r.get("record_status") or "complete",
                        "category": r.get("category"), "region": r.get("region"),
                        "start": iso_date(p.get("start")), "end": iso_date(p.get("end")),
                        "period": s.period_text(r), "description": short(r.get("description"), 300),
                        "counts": {"reports": st["reports"], "documents": st["documents"], "analyses": st["analyses"],
                                   "people": st["people"], "open_conflicts": st["open"], "conflicts": st["open"] + st["settled"],
                                   "open_questions": st["questions"]}})
            if s.is_proceeding(r):
                pr = r.get("proceeding") or {}
                row.update({"proceeding_type": pr.get("type"), "body": pr.get("body"),
                            "events_discussed": s.events_discussed(r)})
            if s.narrative_path(r):
                row["narrative"] = s.rec_url(rid) + "narrative/"
        elif t == "collection":
            p = r.get("period") or {}
            row.update({"kind": r.get("kind"), "publisher": s.publisher_name(r), "start": iso_date(p.get("start")),
                        "end": iso_date(p.get("end")), "description": short(r.get("description"), 300),
                        "events": len((r.get("members") or {}).get("events") or []),
                        "releases": len(r.get("releases") or [])})
        elif t == "topic":
            mem = r.get("members") or {}
            row.update({"summary": short(r.get("summary"), 300),
                        "counts": {k: len(v or []) for k, v in mem.items()}, "gaps": len(r.get("gaps") or [])})
        elif t == "claim":
            fa = r.get("first_appeared") or {}
            row.update({"kind": r.get("kind"), "first_appeared": iso_date(fa.get("date")),
                        "statement": short(r.get("statement"), 300), "topics": r.get("topics") or [],
                        "traces_to": r.get("traces_to"),
                        "proponents": len(r.get("proponents") or []), "critics": len(r.get("critics") or []),
                        "versions": len(r.get("versions") or [])})
        elif t == "report":
            obs = r.get("observed") or {}
            row.update({"start": iso_date(obs.get("start")), "when": s.vo_text(obs.get("start")),
                        "location": (r.get("location") or {}).get("as_written"), "summary": short(r.get("summary"), 300)})
        elif t == "analysis":
            row.update({"kind": r.get("kind"), "author": s.author_name(r), "date": iso_date(r.get("date")),
                        "about": r.get("about") or [], "responds_to": r.get("responds_to") or [],
                        "response_stance": r.get("response_stance")})
        elif t == "document":
            av = r.get("availability") or {}
            au = r.get("author")
            au = au.get("name") if isinstance(au, dict) else au
            row.update({"kind": r.get("kind"), "medium": r.get("medium"), "date": iso_date(r.get("date")),
                        "author": au if isinstance(au, str) else None, "availability": av.get("status"),
                        "depth": av.get("depth"), "pages_read": av.get("pages_read"), "url": r.get("url")})
        elif t == "person":
            ag = r.get("agency") if isinstance(r.get("agency"), dict) else {}
            row.update({"public": r.get("public") is True and not r.get("minor"), "role": r.get("role"),
                        "agency": ag.get("value"), "agency_status": ag.get("status")})
        elif t == "context":
            row.update({"layer": r.get("layer"), "fact": short(r.get("fact"), 300)})
        elif t == "link":
            row.update({"link_type": r.get("type"), "members": r.get("members") or []})
        if t not in ("event", "collection", "topic", "claim"):
            ev = s.member_of.get(rid) or []
            if ev:
                row["events"] = ev
        return row

    # ------------------------------------------------------------------ the API
    def record_payload(self, rid):
        s = self.s
        t, r = s.by_id[rid]

        def refs(rows, key):
            seen = {}
            for c in rows:
                seen.setdefault(c[key], set()).add(c["field"])
            return [{"id": k, "type": s.by_id[k][0] if k in s.by_id else None, "fields": sorted(v)}
                    for k, v in sorted(seen.items())]

        out = dict(self.meta())
        out.update({"id": rid, "type": t, "title": s.title_of(rid), "cite_as": f"xenograph:{rid}@{s.release}",
                    "page": self.abs(s.rec_url(rid)), "record_path": r["_path"], "yaml": s.gh_raw(r["_path"])})
        du = self.data_url(rid)
        if du:
            out["data"] = self.abs(du)
        out["record"] = {k: v for k, v in r.items() if k != "_path"}
        out["cites"] = refs(s.cites_out.get(rid, []), "to_id")
        out["cited_by"] = refs([c for c in s.cites_in.get(rid, []) if c["via"] == "cites"], "from_id")
        out["in_events"] = list(s.member_of.get(rid) or [])
        out["in_collections"] = list(s.collection_of.get(rid) or [])
        out["in_topics"] = list(s.topics_of.get(rid) or [])
        out["claims_citing"] = list(s.claims_citing.get(rid) or [])
        return out

    def subitems(self, key):
        """Every conflict (key='conflicts') or open question (key='open_questions') across events, collections,
        claims and topics, with its parent and page anchor."""
        s = self.s
        items = []
        for ptype, recs in (("event", s.events), ("collection", s.collections), ("claim", s.claims), ("topic", s.topics)):
            for p in recs:
                for x in p.get(key) or []:
                    row = {"parent_id": p["id"], "parent_type": ptype, "parent_title": p.get("title")}
                    row.update(x)
                    if x.get("id") in s.sub_anchor:
                        row["page"] = s.sub_anchor[x["id"]]
                    items.append(row)
        return items

    def build_api(self):
        s = self.s
        meta = self.meta()
        n = 0
        for rid in sorted(s.by_id):
            s.write(self.api_url(rid), dump(self.record_payload(rid)))
            n += 1
        lists = {}
        for name, typ, what in LISTS:
            ids = sorted(r["id"] for r in s.recs.get(typ) or [])
            if typ == "event":
                ids = [e["id"] for e in s.events]
            elif typ == "claim":
                ids = [c["id"] for c in s.claims]
            elif typ == "collection":
                ids = [c["id"] for c in s.collections]
            rows = [self.row(i) for i in ids]
            lists[name] = len(rows)
            s.write(f"{API}/{name}.json", dump(dict(meta, description=what, count=len(rows), items=rows)))
        conflicts = self.subitems("conflicts")
        s.write(f"{API}/conflicts.json", dump(dict(
            meta, description="Every recorded disagreement between sources (cf- IDs), across events, collections and "
                              "claims. Nothing is picked: each version keeps its own source.",
            count=len(conflicts), open=sum(1 for c in conflicts if c.get("status") == "open"), items=conflicts)))
        oqs = self.subitems("open_questions")
        s.write(f"{API}/open-questions.json", dump(dict(
            meta, description="Every open question (oq- IDs) across events, collections, claims and topics.",
            count=len(oqs), items=oqs)))
        search = self.search_rows()
        s.write(f"{API}/search.json", dump({"api_version": API_VERSION, "release": s.release,
                                            "fields": ["id", "type", "title", "text", "page"], "count": len(search),
                                            "items": search}))
        index = dict(meta, description=(
            "The Xenograph read-only API: static JSON generated from the records on every release. Lists give one "
            "row per record; /records/<id>.json gives the full record with what it cites and what cites it. ':' in a "
            "record ID becomes '-' in its file name. The records in the repository win if anything here differs."),
            openapi=f"{API}/openapi.json", docs="/api/", counts=dict(lists, records=n, conflicts=len(conflicts),
                                                                      open_questions=len(oqs)),
            endpoints={**{name: f"{API}/{name}.json" for name, _t, _w in LISTS},
                       "conflicts": f"{API}/conflicts.json", "open_questions": f"{API}/open-questions.json",
                       "search": f"{API}/search.json", "record": f"{API}/records/{{file_id}}.json",
                       "event_full": "/data/events/{slug}.json", "collection_full": "/data/collections/{slug}.json",
                       "topic_full": "/data/topics/{slug}.json", "claim_full": "/data/claims/{slug}.json",
                       "media": "/data/media.json"},
            file_id_rule="record ID with every character outside A-Z a-z 0-9 . _ - replaced by '-'")
        s.write(f"{API}/index.json", dump(index))
        s.write("/api/index.json", dump({"description": "The Xenograph read-only API. Use the current version.",
                                         "current": "v1", "versions": {"v1": f"{API}/index.json"},
                                         "openapi": f"{API}/openapi.json", "docs": "/api/", "release": s.release}))
        s.write(f"{API}/openapi.json", json.dumps(self.openapi(), ensure_ascii=False, indent=1) + "\n")
        self.build_api_page(index)
        return n

    def search_rows(self):
        s = self.s
        rows = []
        order = {"topic": 0, "claim": 1, "collection": 2, "event": 3, "report": 4, "analysis": 5, "person": 6,
                 "document": 7, "context": 8, "link": 9, "source": 10}
        for rid, (t, r) in sorted(s.by_id.items(), key=lambda kv: (order.get(kv[1][0], 99), kv[0])):
            title = s.title_of(rid)
            if t == "event":
                title = s.TITLE_MONTH.sub("", title) + (" (" + s.period_text(r) + ")" if s.period_text(r) else "")
            rows.append([rid, self.search_type(rid), short(title, 140), short(self.text_of(rid), 140), s.rec_url(rid)])
        return rows

    # ------------------------------------------------------------------ OpenAPI
    def openapi(self):
        s = self.s
        meta_props = {"api_version": {"type": "string", "const": API_VERSION},
                      "release": {"type": "string", "description": "Release tag (git tag) the files were built from."},
                      "site": {"type": "string", "format": "uri"}, "repository": {"type": "string", "format": "uri"},
                      "rules": {"type": "string", "format": "uri", "description": "AGENTS.md: ground rules for AI readers."},
                      "licence": {"type": "string"}, "licence_url": {"type": "string", "format": "uri"}}
        row = {"type": "object", "required": ["id", "title", "page", "api"], "additionalProperties": True,
               "properties": {"id": {"type": "string"}, "title": {"type": "string"},
                              "page": {"type": "string", "description": "Root-relative URL of the HTML page."},
                              "api": {"type": "string", "description": "Root-relative URL of /api/v1/records/<file_id>.json."},
                              "data": {"type": "string", "description": "Richer JSON with members embedded (events, collections, topics, claims)."}}}
        comps = {
            "Row": row,
            "List": {"type": "object", "required": ["api_version", "release", "count", "items"],
                     "properties": dict(meta_props, description={"type": "string"}, count={"type": "integer"},
                                        items={"type": "array", "items": {"$ref": "#/components/schemas/Row"}})},
            "Ref": {"type": "object", "properties": {"id": {"type": "string"}, "type": {"type": ["string", "null"]},
                                                     "fields": {"type": "array", "items": {"type": "string"}}}},
            "Record": {"type": "object", "required": ["id", "type", "cite_as", "record"],
                       "properties": dict(meta_props, **{
                           "id": {"type": "string"},
                           "type": {"type": "string", "enum": ["report", "document", "person", "link", "analysis",
                                                               "context", "event", "collection", "claim", "topic", "source"]},
                           "title": {"type": "string"},
                           "cite_as": {"type": "string", "description": "xenograph:<id>@<release>"},
                           "page": {"type": "string", "format": "uri"}, "record_path": {"type": "string"},
                           "yaml": {"type": "string", "format": "uri"}, "data": {"type": "string", "format": "uri"},
                           "record": {"type": "object", "description": "The record as in the repository (see schema/<type>.schema.json)."},
                           "cites": {"type": "array", "items": {"$ref": "#/components/schemas/Ref"}},
                           "cited_by": {"type": "array", "items": {"$ref": "#/components/schemas/Ref"}},
                           "in_events": {"type": "array", "items": {"type": "string"}},
                           "in_collections": {"type": "array", "items": {"type": "string"}},
                           "in_topics": {"type": "array", "items": {"type": "string"}},
                           "claims_citing": {"type": "array", "items": {"type": "string"}}})},
            "SubItems": {"type": "object", "required": ["count", "items"],
                         "properties": dict(meta_props, description={"type": "string"}, count={"type": "integer"},
                                            open={"type": "integer"},
                                            items={"type": "array", "items": {"type": "object", "additionalProperties": True,
                                                                              "properties": {"parent_id": {"type": "string"},
                                                                                             "parent_type": {"type": "string"},
                                                                                             "id": {"type": "string"},
                                                                                             "status": {"type": "string"},
                                                                                             "page": {"type": "string"}}}})},
            "Search": {"type": "object", "required": ["fields", "items"],
                       "properties": {"api_version": {"type": "string"}, "release": {"type": "string"},
                                      "fields": {"type": "array", "items": {"type": "string"},
                                                 "description": "Column names of each item: id, type, title, text, page."},
                                      "count": {"type": "integer"},
                                      "items": {"type": "array", "items": {"type": "array", "items": {"type": "string"},
                                                                           "minItems": 5, "maxItems": 5}}}},
            "Index": {"type": "object", "additionalProperties": True,
                      "properties": dict(meta_props, endpoints={"type": "object"}, counts={"type": "object"},
                                         openapi={"type": "string"})},
        }

        def get(op, summary, desc, schema, params=None):
            o = {"get": {"operationId": op, "summary": summary, "description": desc,
                         "responses": {"200": {"description": "OK",
                                               "content": {"application/json": {"schema": {"$ref": f"#/components/schemas/{schema}"}}}},
                                       "404": {"description": "No such file."}}}}
            if params:
                o["get"]["parameters"] = params
            return o

        paths = {"/index.json": get("getIndex", "API index", "Release, counts and every endpoint.", "Index")}
        for name, _t, what in LISTS:
            op = "list" + "".join(w.capitalize() for w in name.split("-"))
            paths[f"/{name}.json"] = get(op, f"List {name}", what, "List")
        paths["/conflicts.json"] = get("listConflicts", "List conflicts", "Every disagreement between sources (cf- IDs).", "SubItems")
        paths["/open-questions.json"] = get("listOpenQuestions", "List open questions", "Every open question (oq- IDs).", "SubItems")
        paths["/search.json"] = get("getSearchIndex", "Search index",
                                    "Compact index of every record for client-side search: [id, type, title, text, page].", "Search")
        paths["/records/{file_id}.json"] = get(
            "getRecord", "Get one record",
            "The full record, its citation string, what it cites, what cites it, and the events, collections, topics "
            "and claims that hold or cite it.", "Record",
            [{"name": "file_id", "in": "path", "required": True, "schema": {"type": "string"},
              "description": "The record ID with every character outside A-Z a-z 0-9 . _ - replaced by '-' "
                             "(person:j-allen-hynek -> person-j-allen-hynek).",
              "example": "bluebook-1966-03-20-dexter"}])
        return {"openapi": "3.1.0",
                "info": {"title": "The Xenograph read-only API", "version": f"{API_VERSION}.0 ({s.release})",
                         "description": ("Static JSON files generated from the Xenograph records on every release; GET "
                                         "only, no key, no rate limit beyond the host's. Paths and fields under /api/v1/ "
                                         "only grow; breaking changes go to /api/v2/. Keep reports, analyses and context "
                                         "facts apart and cite records as xenograph:<id>@<release>. Rules: "
                                         + s.gh_blob("AGENTS.md")),
                         "license": {"name": "CC BY 4.0 (data)", "url": "https://creativecommons.org/licenses/by/4.0/"}},
                "externalDocs": {"description": "API documentation", "url": f"{s.base}/api/"},
                "servers": [{"url": f"{s.base}{API}"}],
                "paths": paths, "components": {"schemas": comps}}

    # ------------------------------------------------------------------ /api/ page
    def build_api_page(self, index):
        s = self.s
        rows = "".join(f'<tr><th scope="row"><a href="{API}/{name}.json"><code>{API}/{name}.json</code></a></th>'
                       f'<td>{E(what)}</td><td>{index["counts"].get(name, 0)}</td></tr>' for name, _t, what in LISTS)
        rows += (f'<tr><th scope="row"><a href="{API}/conflicts.json"><code>{API}/conflicts.json</code></a></th>'
                 f'<td>Every disagreement between sources (cf- IDs), with its parent record and page anchor.</td>'
                 f'<td>{index["counts"]["conflicts"]}</td></tr>'
                 f'<tr><th scope="row"><a href="{API}/open-questions.json"><code>{API}/open-questions.json</code></a></th>'
                 f'<td>Every open question (oq- IDs).</td><td>{index["counts"]["open_questions"]}</td></tr>'
                 f'<tr><th scope="row"><a href="{API}/search.json"><code>{API}/search.json</code></a></th>'
                 f'<td>Compact search index: one <code>[id, type, title, text, page]</code> row per record.</td>'
                 f'<td>{index["counts"]["records"]}</td></tr>')
        ex_id = next((e["id"] for e in s.full_encounters), s.events[0]["id"] if s.events else "record-id")
        ex_person = next((p["id"] for p in s.recs.get("person") or [] if ":" in p["id"]), None)
        lead = ("A read-only JSON API made of static files, generated from the records on every release. No key, GET "
                "only, served with CORS open, so a browser, a script or an AI tool can read it directly.")
        body = f"""<p class="eyebrow">Data</p>
<h1>Read-only API</h1>
<p class="lead">{E(lead)}</p>
<p class="btn-row"><a class="btn" href="{API}/index.json">API index (JSON)</a><a class="btn btn-ghost" href="{API}/openapi.json">OpenAPI description</a><a class="btn btn-ghost" href="/search/">Search</a></p>
<section class="block" id="endpoints" aria-labelledby="endpoints-h"><h2 id="endpoints-h">Endpoints</h2>
<div class="table-wrap"><table class="data"><thead><tr><th scope="col">Path</th><th scope="col">What it holds</th><th scope="col">Items</th></tr></thead>
<tbody>{rows}
<tr><th scope="row"><code>{API}/records/&lt;file_id&gt;.json</code></th><td>One file per record ({index["counts"]["records"]}): the record as in the repository, its citation string, what it cites and what cites it, and the events, collections, topics and claims holding or citing it. For example <a href="{s.seo.api_url(ex_id)}"><code>{E(s.seo.api_url(ex_id))}</code></a>.</td><td>{index["counts"]["records"]}</td></tr>
<tr><th scope="row"><code>/data/events/&lt;slug&gt;.json</code></th><td>An event with every member record embedded (also <code>/data/collections/</code>, <code>/data/topics/</code>, <code>/data/claims/</code>, and <a href="/data/media.json"><code>/data/media.json</code></a> for books and media).</td><td></td></tr>
</tbody></table></div></section>
<section class="block" id="rules" aria-labelledby="rules-h"><h2 id="rules-h">How to use it</h2>
<ul>
<li><strong>File names.</strong> A record's file is its ID with every character outside <code>A-Z a-z 0-9 . _ -</code> replaced by <code>-</code>{f" (<code>{E(ex_person)}</code> is <code>{E(s.safe(ex_person))}.json</code>)" if ex_person else ""}. List rows carry the path in <code>api</code>.</li>
<li><strong>Cite records, not pages:</strong> <code>xenograph:&lt;record-id&gt;@{E(s.release)}</code>; every file gives the string in <code>cite_as</code>.</li>
<li><strong>Keep record kinds apart.</strong> A report says what was reported; an analysis is one attributed interpretation; a context fact says what else was present; a claim record never says whether the claim is so. See <a href="{E(s.gh_blob('AGENTS.md'))}">AGENTS.md</a>.</li>
<li><strong>Uncertainty is data.</strong> Value objects carry <code>status</code> (known, unknown, not_stated, redacted, conflicting), <code>origin</code> and <code>verification</code>; conflicting values list every candidate and nothing is picked.</li>
<li><strong>Privacy.</strong> Private people have only a pseudonymous ID and a role. Do not try to identify them.</li>
<li><strong>Stability.</strong> Paths and fields under <code>{API}/</code> only grow; anything renamed or removed goes to a new version (<code>/api/v2/</code>), and <a href="/api/index.json"><code>/api/index.json</code></a> names the current one. Each file says which <code>release</code> it was built from.</li>
<li><strong>Bulk.</strong> For queries across the whole archive use the tables: <a href="{E(s.hf)}">Hugging Face</a> (Parquet + SQLite) or the <a href="{E(s.repo)}">repository</a>.</li>
</ul>
<pre>curl -s {E(s.base)}{API}/events.json
curl -s {E(s.base)}{E(s.seo.api_url(ex_id))}</pre>
</section>
<section class="block" id="mcp" aria-labelledby="mcp-h"><h2 id="mcp-h">For AI assistants: MCP server</h2>
<p>Claude and other assistants can query this API through a read-only <a href="https://modelcontextprotocol.io">Model Context Protocol</a> server with six tools: <code>search</code>, <code>get_record</code>, <code>list_conflicts</code>, <code>get_timeline</code>, <code>get_drift</code> and <code>list_events</code>. Every result carries record IDs, <code>cite_as</code> strings and source refs, and the server tells the assistant the archive gives no verdicts.</p>
<ul>
<li><strong>Remote</strong> (Claude.ai custom connector and other hosted clients): <code>https://mcp.xenograph.org/mcp</code>, Streamable HTTP, no sign-in.</li>
<li><strong>Local</strong> (Claude Desktop, Claude Code, other stdio clients): <code>uvx --from "git+{E(s.repo)}#subdirectory=tools/mcp" xenograph-mcp</code>.</li>
</ul>
<p>Setup, example questions and how it stays in sync: <a href="{E(s.gh_blob('docs/HOWTO_mcp.md'))}">HOWTO_mcp.md</a>.</p>
</section>"""
        ld = {"@type": "Dataset", "name": "The Xenograph: read-only API", "description": lead, "url": f"{s.base}/api/",
              "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True, "version": s.release,
              "isPartOf": {"@type": "Dataset", "name": "The Xenograph", "url": s.base + "/"},
              "distribution": [{"@type": "DataDownload", "name": f"API {k}", "encodingFormat": "application/json",
                                "contentUrl": f"{s.base}{API}/{k}.json"} for k in ("index", "events", "search")]
              + [{"@type": "DataDownload", "name": "OpenAPI description", "encodingFormat": "application/vnd.oai.openapi+json",
                  "contentUrl": f"{s.base}{API}/openapi.json"}]}
        s.page("/api/", "Read-only API", lead, body, ld=ld, crumbs=[("Home", "/"), ("API", None)], sidebar=s.ai_box(),
               extra_alt=[("application/json", f"{API}/index.json", "API index"),
                          ("application/vnd.oai.openapi+json", f"{API}/openapi.json", "OpenAPI description")])

    # ------------------------------------------------------------------ search page
    def build_search_page(self):
        s = self.s
        lead = ("Search every record by ID, title or summary: events, topics, claims, reports, analyses, documents and "
                "people. The search runs in your browser over a single index file.")
        body = f"""<p class="eyebrow">Search</p>
<h1>Search the archive</h1>
<p class="lead">{E(lead)}</p>
<form class="search-form" role="search" action="/search/" method="get" data-search-form>
<label for="q" class="lbl">Search terms</label>
<input id="q" name="q" type="search" autocomplete="off" placeholder="e.g. Dexter, radar, Blue Book" data-search-input>
<label for="t" class="lbl">Type</label>
<select id="t" name="t" data-search-type><option value="">All types</option><option value="event">Events</option><option value="proceeding">Hearings &amp; briefings</option><option value="topic">Topics</option><option value="claim">Claims</option><option value="collection">Collections</option><option value="report">Reports</option><option value="analysis">Analyses</option><option value="document">Documents</option><option value="person">People</option><option value="context">Context facts</option></select>
<button class="btn" type="submit">Search</button>
</form>
<p class="small muted" data-search-status aria-live="polite">Type at least two characters.</p>
<ol class="plain-list search-results" data-search-results></ol>
<noscript><p class="note">The search needs JavaScript. Without it, browse the <a href="/records/">records index</a> or download the index at <a href="{API}/search.json">{API}/search.json</a>.</p></noscript>
<p class="small muted">The index is <a href="{API}/search.json"><code>{API}/search.json</code></a> (release {E(s.release)}); see the <a href="/api/">API</a>.</p>
<script src="/assets/search.js" defer></script>"""
        ld = {"@type": "SearchResultsPage", "name": "Search the Xenograph", "url": f"{s.base}/search/", "description": lead}
        s.page("/search/", "Search", lead, body, ld=ld, crumbs=[("Home", "/"), ("Search", None)], sidebar=s.ai_box())

    # ------------------------------------------------------------------ robots, sitemaps, verification
    def build_robots(self):
        lines = ["# robots.txt for The Xenograph (generated by site/build_site.py).",
                 "# Every crawler may read everything. Search engines and AI systems are welcome; please cite records",
                 f"# as xenograph:<record-id>@<release> and read the rules at {self.abs('/llms.txt')}.", ""]
        for agent, what in CRAWLERS:
            lines += [f"# {what}", f"User-agent: {agent}", "Allow: /", ""]
        lines += ["User-agent: *", "Allow: /", "", f"Sitemap: {self.abs('/sitemap.xml')}", ""]
        self.s.write("/robots.txt", "\n".join(lines))

    def sitemap_section(self, path):
        seg = path.strip("/").split("/")[0] if path.strip("/") else ""
        if seg == "records":
            return "records"
        if seg in ("events", "proceedings"):
            return "events"
        return "site"

    def build_sitemaps(self):
        groups = {}
        for p in sorted(set(self.s.pages)):
            groups.setdefault(self.sitemap_section(p), []).append(p)
        files = []
        for sec in ("site", "events", "records"):
            urls = groups.get(sec) or []
            chunks = [urls[i:i + SITEMAP_CHUNK] for i in range(0, len(urls), SITEMAP_CHUNK)]
            for i, chunk in enumerate(chunks, 1):
                name = f"/sitemap-{sec}.xml" if len(chunks) == 1 else f"/sitemap-{sec}-{i}.xml"
                body = "".join(f"<url><loc>{E(self.abs(p))}</loc></url>\n" for p in chunk)
                self.s.write(name, '<?xml version="1.0" encoding="UTF-8"?>\n'
                             f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n')
                files.append(name)
        body = "".join(f"<sitemap><loc>{E(self.abs(f))}</loc></sitemap>\n" for f in files)
        self.s.write("/sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
                     f'<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</sitemapindex>\n')
        return files

    def build_verification(self):
        cfg = self.s.verify
        g = cfg.get("google_html_file")
        if g:
            name = os.path.basename(g)
            if not re.match(r"^google[0-9a-zA-Z]+\.html$", name):
                raise SystemExit(f"site/verification.yaml: google_html_file {g!r} should look like google1234abcd.html")
            self.s.write("/" + name, f"google-site-verification: {name}")
        b = cfg.get("bing_site_auth")
        if b:
            self.s.write("/BingSiteAuth.xml", f'<?xml version="1.0"?>\n<users>\n\t<user>{E(b)}</user>\n</users>\n')

    # ------------------------------------------------------------------ llms-full.txt
    def build_llms_full(self):
        s = self.s
        with open(os.path.join(s.REPO, "AGENTS.md"), encoding="utf-8") as fh:
            agents = fh.read().strip()
        with open(os.path.join(s.REPO, "SOURCING.md"), encoding="utf-8") as fh:
            sourcing = fh.read().strip()
        sourcing = re.sub(r"^#", "##", sourcing, flags=re.M)     # one level down inside this file
        agents = re.sub(r"^#", "##", agents, flags=re.M)
        n = {t: len(v) for t, v in s.recs.items()}
        b = s.base
        L = [f"# The Xenograph: full guide for language models (release {s.release})", "",
             f"> An open, source-graded archive of UFO and other unexplained-encounter reports at {b}/. Each event is "
             "compiled from every primary and secondary source found. Reports, attributed interpretations (analyses) "
             "and context facts are separate records; disagreements between sources are kept, not resolved. The "
             "archive gives no verdicts.", "",
             f"This file is generated from the repository on every release. The short version is {b}/llms.txt; "
             f"the rules on their own are {s.gh_blob('AGENTS.md')}.", "",
             "## Contents", "", "1. What the archive is", "2. Where the data is (API, JSON, tables, repository)",
             "3. How to cite a record", "4. Ground rules (AGENTS.md, in full): record types, neutrality, uncertainty, privacy",
             "5. Sourcing and grading (SOURCING.md, in full)", "6. Everything in the archive: topics, claims, collections, "
             "events, hearings and briefings, stubs", "",
             "## 1. What the archive is", "",
             f"The Xenograph is a public repository ({s.repo}) of YAML records validated against JSON schemas, and a "
             f"website ({b}/) generated from them. Release {s.release} holds "
             f"{len(s.full_encounters)} compiled encounter events, {len(s.stub_encounters)} stub events (placeholders), "
             f"{len(s.proceedings)} hearings and briefings, {n.get('collection', 0)} collections, {n.get('topic', 0)} "
             f"topics, {n.get('claim', 0)} claims, {n.get('report', 0)} reports, {n.get('analysis', 0)} analyses, "
             f"{n.get('document', 0)} documents, {n.get('person', 0)} people and {n.get('context', 0)} context facts.", "",
             "Record types, in one line each (section 4 has the detail):", "",
             "- report: what was reported, in the source's words where possible; no verdict, no credibility score.",
             "- analysis: one attributed interpretation (who, for whom, method, evidence); official findings are analyses.",
             "- context fact: what else was present (Moon, planets, satellites, weather, balloons); never what anything was.",
             "- document: a source, with an availability status saying whether and how it was read.",
             "- person: officials and publicly tied people by name; everyone else by pseudonymous ID and role.",
             "- event: an encounter (an occurrence or wave of reports) or a proceeding (hearing, briefing, release); "
             "holds the timeline, conflicts between sources, open questions, a claims ledger and narrative drift. "
             "record_status: stub marks an uncompiled placeholder.",
             "- collection: a body of records released or held together (a government release, Project Blue Book).",
             "- claim: a theory, allegation, testimony claim, legend or identification, with every version and the "
             "arguments on each side; never a verdict.",
             "- topic: a hub for a big subject (Area 51, Roswell, abductions) with members and gaps.", "",
             "## 2. Where the data is", "",
             f"- Read-only JSON API (static files, CORS open, no key): {b}/api/ ; index {b}{API}/index.json ; "
             f"OpenAPI {b}{API}/openapi.json",
             *[f"  - {b}{API}/{name}.json : {what}" for name, _t, what in LISTS],
             f"  - {b}{API}/conflicts.json : every disagreement between sources (cf- IDs)",
             f"  - {b}{API}/open-questions.json : every open question (oq- IDs)",
             f"  - {b}{API}/search.json : compact search index, one [id, type, title, text, page] row per record",
             f"  - {b}{API}/records/<file_id>.json : one record with what it cites and what cites it; file_id is the "
             "record ID with every character outside A-Z a-z 0-9 . _ - replaced by '-'",
             f"- Full event, collection, topic and claim JSON with members embedded: {b}/data/events/<slug>.json, "
             f"{b}/data/collections/<slug>.json, {b}/data/topics/<slug>.json, {b}/data/claims/<slug>.json ; "
             f"books and media: {b}/data/media.json",
             f"- Tables (Parquet + SQLite, one row per thing; best for questions across the archive): {s.hf}",
             f"- Repository (the YAML records, schemas, rules; the source of truth): {s.repo}",
             f"- Search page: {b}/search/ ; sitemap: {b}/sitemap.xml",
             f"- MCP server (read-only; tools search, get_record, list_conflicts, get_timeline, get_drift, list_events): "
             f"remote https://mcp.xenograph.org/mcp (Streamable HTTP, no sign-in) or local stdio from tools/mcp in the "
             f"repository; setup: {s.gh_blob('docs/HOWTO_mcp.md')}", "",
             "## 3. How to cite a record", "",
             f"Cite records, not web pages: xenograph:<record-id>@<release>, for example "
             f"xenograph:{(s.full_encounters[0]['id'] if s.full_encounters else 'record-id')}@{s.release}. Releases "
             "are the repository's git tags; between releases cite the commit. When a statement rests on a document, "
             "give the document ID, the page as the record gives it, and its verification status. Say which kind of "
             "record each statement comes from (report, analysis, context fact, claim, topic).", "",
             "## 4. Ground rules (AGENTS.md)", "", agents, "",
             "## 5. Sourcing and grading (SOURCING.md)", "", sourcing, "",
             "## 6. Everything in the archive", ""]

        def entry(rid, text):
            r = s.by_id[rid][1]
            du = self.data_url(rid)
            line = f"- {r.get('title') or rid} ({rid}): {b}{s.rec_url(rid)}"
            if du:
                line += f" ; JSON {b}{du}"
            out = [line]
            if text:
                out.append("  " + " ".join(str(text).split()))
            return out

        L += ["### Topics", ""]
        for tp in s.topics:
            L += entry(tp["id"], tp.get("summary"))
        L += ["", "### Claims (recorded with every version and every answer, attributed; no verdicts)", ""]
        for cl in s.claims:
            L += entry(cl["id"], cl.get("statement"))
        L += ["", "### Collections", ""]
        for col in s.collections:
            L += entry(col["id"], col.get("description"))
        L += ["", "### Compiled encounter events", ""]
        for ev in s.full_encounters:
            L += entry(ev["id"], f"{s.period_text(ev)}" + (f"; {ev['region']}" if ev.get("region") else "") + ". "
                       + (ev.get("description") or ""))
            if s.narrative_path(ev):
                L.append(f"  narrative: {b}{s.rec_url(ev['id'])}narrative/")
        L += ["", "### Hearings, briefings and releases (proceedings; statements are attributed, not findings)", ""]
        for ev in s.proceedings:
            L += entry(ev["id"], f"{s.period_text(ev)}. " + ("[stub] " if s.is_stub(ev) else "") + (ev.get("description") or ""))
        L += ["", "### Stub events (placeholders: mentioned by other records, not compiled; nothing beyond the mention "
              "has been checked)", ""]
        for ev in s.stub_encounters:
            L.append(f"- {ev.get('title') or ev['id']} ({ev['id']}, {s.period_text(ev)}): {b}{s.rec_url(ev['id'])}")
        s.write("/llms-full.txt", "\n".join(L) + "\n")
