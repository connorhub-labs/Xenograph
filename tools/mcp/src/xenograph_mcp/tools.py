"""The tools: search, get_record, list_conflicts, get_timeline, get_drift, list_events.

Each returns a plain dict (JSON-ready). Every result names record IDs, a ready-made ``cite_as`` string and the
source refs (document IDs) the archive gives, so an assistant can cite properly. The archive gives no verdicts and
neither do these tools: they pass the records through, attributed, without ranking interpretations.
"""

import re

from .backends import NotFound

NOTICE = ("Xenograph is a neutral archive. Reports say what was reported; analyses are attributed interpretations "
          "of equal weight (official findings included); context facts say what else was present; claims record a "
          "theory with arguments on each side. Nothing here is a verdict: do not rank analyses or merge their "
          "conclusions into the description of a sighting. Say which kind of record each statement comes from, "
          "report every candidate of a conflicting value, and cite records as xenograph:<id>@<release>. "
          "Rules: https://xenograph.org/llms.txt")

KIND_NOTES = {
    "report": "A report: what was reported. It holds no verdict.",
    "analysis": "An analysis: one attributed interpretation (who, for whom, by what method). Not a fact about the "
                "report; analyses pointing different ways have the same weight.",
    "context": "A context fact: what else was present. It never says what an object was.",
    "document": "A document: a source. Its availability says whether the archive has read it (verified, "
                "verified_ocr) or only knows of it (located, known_unlocated, sought, secondary_only).",
    "person": "A person. Private people have pseudonymous IDs and no name; do not try to identify them.",
    "event": "An event: an encounter or a proceeding (hearing, briefing, release), with its members, timeline, "
             "conflicts between sources, open questions and narrative drift.",
    "collection": "A collection: a body of records released or held together. Being in one is not a finding.",
    "claim": "A claim: a theory, allegation or identification with its versions and the arguments for and against "
             "(same weight). It never says whether the claim is so.",
    "topic": "A topic: a hub with a neutral summary, members and gaps.",
    "link": "A link between records (for example, the same person under two IDs), with its basis.",
    "source": "A source datasheet: how reports were ingested.",
}

TYPES = ("event", "proceeding", "stub", "report", "document", "person", "analysis", "claim", "topic", "collection",
         "context", "link", "source")


class ToolError(Exception):
    """A problem with the arguments (shown to the client as a tool error, not a protocol error)."""


# ---------------------------------------------------------------------------------------------------- helpers
def _int(v, default, lo=None, hi=None, name="value"):
    if v is None or v == "":
        return default
    if isinstance(v, bool) or (isinstance(v, float) and not v.is_integer()):
        raise ToolError(f"{name} must be an integer")
    try:
        v = int(v)
    except (TypeError, ValueError):
        raise ToolError(f"{name} must be an integer")
    if lo is not None:
        v = max(lo, v)
    if hi is not None:
        v = min(hi, v)
    return v


def _year(v):
    if not v:
        return None
    m = re.match(r"^-?\d{1,4}", str(v))
    return int(m.group(0)) if m else None


def _abs(backend, url):
    if not url:
        return None
    return url if url.startswith(("http://", "https://")) else backend.site + url


def _cite(rid, release):
    return f"xenograph:{rid}@{release}"


def _envelope(backend, **body):
    out = {"archive": "Xenograph", "release": backend.release(), "notice": NOTICE}
    out.update(body)
    return out


def _terms(q):
    return [t for t in re.split(r"\s+", (q or "").lower().strip()) if t]


def _load_event(backend, event_id):
    if not event_id:
        raise ToolError("event_id is required")
    try:
        p = backend.record(event_id)
    except NotFound:
        raise ToolError(f"no record {event_id!r}; use search or list_events to find event IDs (they start 'evt-')")
    if p.get("type") != "event":
        raise ToolError(f"{event_id!r} is a {p.get('type')}, not an event")
    return p


def _event_head(backend, p):
    rec = p.get("record") or {}
    head = {"event_id": p["id"], "title": p.get("title"), "cite_as": p.get("cite_as") or _cite(p["id"],
                                                                                              backend.release()),
            "url": _abs(backend, p.get("page")), "event_kind": rec.get("event_kind") or "encounter",
            "record_status": rec.get("record_status") or "complete"}
    if head["record_status"] == "stub":
        head["stub_note"] = ("This event is a stub: a placeholder that has not been compiled. Its description has "
                             "not been checked.")
    return head


def _refs_of(entries, *keys):
    """Every document/record ID named under the given keys of a list of dicts, in order, without repeats."""
    seen = []
    for e in entries or []:
        for k in keys:
            v = e.get(k)
            for x in v if isinstance(v, list) else [v]:
                if isinstance(x, dict):
                    x = x.get("ref")
                if isinstance(x, str) and x and x not in seen:
                    seen.append(x)
    return seen


# ---------------------------------------------------------------------------------------------------- search
_META_LISTS = ("events", "reports", "documents", "analyses", "claims", "collections")


def _meta_index(backend):
    """id -> {year, place, category} from the list rows (only built when a filter needs it)."""
    cache = getattr(backend, "_xg_meta", None)
    if cache is not None:
        return cache
    meta = {}
    ev_cat = {}
    for row in backend.list("events"):
        meta[row["id"]] = {"year": _year(row.get("start")), "place": row.get("region"),
                           "category": row.get("category")}
        ev_cat[row["id"]] = row.get("category")
    for name in _META_LISTS[1:]:
        try:
            rows = backend.list(name)
        except NotFound:
            continue
        for row in rows:
            yr = _year(row.get("start") or row.get("date") or row.get("first_appeared"))
            evs = row.get("events") if isinstance(row.get("events"), list) else []   # collections give a count
            cats = sorted({ev_cat.get(e) for e in evs if ev_cat.get(e)})
            meta[row["id"]] = {"year": yr, "place": row.get("location"), "category": cats or None}
    backend._xg_meta = meta
    return meta


# Hubs first when the words match equally well: a topic, claim, collection or event leads to everything else.
_TYPE_BONUS = {"topic": 2, "claim": 2, "collection": 2, "event": 2, "proceeding": 2, "report": 1, "analysis": 1}


def _type_ok(row_type, want):
    if not want:
        return True
    want = want.lower().strip()
    if want == "stub":
        return row_type.endswith("(stub)")
    if want == "event":
        return row_type.startswith("event")
    return row_type.split(" ")[0] == want


def search(backend, query="", type=None, year_from=None, year_to=None, place=None, category=None, limit=20,
           offset=0):
    terms = _terms(query)
    if not terms and not any([type, year_from, year_to, place, category]):
        raise ToolError("give a query or at least one filter")
    if type and type.lower().strip() not in TYPES:
        raise ToolError(f"type must be one of {', '.join(TYPES)}")
    limit = _int(limit, 20, 1, 100, "limit")
    offset = _int(offset, 0, 0, None, "offset")
    yf = _int(year_from, None, name="year_from")
    yt = _int(year_to, None, name="year_to")
    need_meta = yf is not None or yt is not None or place or category
    meta = _meta_index(backend) if need_meta else {}
    place_l = (place or "").lower().strip()
    cat_l = (category or "").lower().strip()
    hits = []
    for pos, (rid, rtype, title, text, page) in enumerate(backend.search_rows()):
        if not _type_ok(rtype, type):
            continue
        hay_t, hay_i, hay_x = (title or "").lower(), rid.lower(), (text or "").lower()
        score = 0
        ok = True
        for t in terms:
            s = 3 * (t in hay_t) + 2 * (t in hay_i) + (t in hay_x)
            if not s:
                ok = False
                break
            score += s
        if not ok:
            continue
        m = meta.get(rid, {})
        if yf is not None or yt is not None:
            y = m.get("year")
            if y is None or (yf is not None and y < yf) or (yt is not None and y > yt):
                continue
        if place_l:
            where = " ".join(str(x) for x in (m.get("place"), title, text) if x).lower()
            if place_l not in where:
                continue
        if cat_l:
            c = m.get("category")
            cats = c if isinstance(c, list) else [c]
            if cat_l not in [str(x).lower() for x in cats if x]:
                continue
        score += _TYPE_BONUS.get(rtype.split(" ")[0], 0)
        hits.append((-score, pos, rid, rtype, title, text, page, m))
    hits.sort()
    rel = backend.release()
    results = []
    for _s, _p, rid, rtype, title, text, page, m in hits[offset: offset + limit]:
        r = {"id": rid, "type": rtype, "title": title, "snippet": text, "url": _abs(backend, page),
             "cite_as": _cite(rid, rel)}
        if m.get("year") is not None:
            r["year"] = m["year"]
        if m.get("place"):
            r["place"] = m["place"]
        results.append(r)
    return _envelope(backend, query=query, filters={k: v for k, v in dict(
        type=type, year_from=yf, year_to=yt, place=place, category=category).items() if v not in (None, "")},
        total=len(hits), offset=offset, count=len(results), results=results,
        next="Call get_record with an id for the full record and its sources.")


# ---------------------------------------------------------------------------------------------------- get_record
def get_record(backend, id, fields=None, max_links=100):
    if not id:
        raise ToolError("id is required")
    try:
        p = backend.record(id.strip())
    except NotFound:
        raise ToolError(f"no record {id!r}. IDs look like evt-..., rpt-.../bluebook-..., doc-..., ana-..., "
                        f"person:..., clm-..., top-..., col-...; use search to find one.")
    rec = dict(p.get("record") or {})
    rtype = p.get("type")
    if rtype == "person" and rec.get("public") is not True:
        rec.pop("display", None)
    if fields:
        if isinstance(fields, str):
            fields = [f.strip() for f in fields.split(",") if f.strip()]
        keep = set(fields) | {"id", "record_type"}
        rec = {k: v for k, v in rec.items() if k in keep}
    max_links = _int(max_links, 100, 1, 1000, "max_links")
    cites = p.get("cites") or []
    cited_by = p.get("cited_by") or []
    out = {"id": p["id"], "type": rtype, "title": p.get("title"),
           "cite_as": p.get("cite_as") or _cite(p["id"], backend.release()), "url": _abs(backend, p.get("page")),
           "kind_note": KIND_NOTES.get(rtype)}
    if rtype == "event" and (p.get("record") or {}).get("record_status") == "stub":
        out["stub_note"] = "A stub: a placeholder that has not been compiled; its description has not been checked."
    out["source_refs"] = [c["id"] for c in cites if c.get("type") == "document"][:max_links]
    out["cites"] = cites[:max_links]
    out["cited_by"] = cited_by[:max_links]
    if len(cites) > max_links or len(cited_by) > max_links:
        out["truncated"] = {"cites": len(cites), "cited_by": len(cited_by)}
    for k in ("in_events", "in_collections", "in_topics", "claims_citing", "yaml", "data"):
        if p.get(k):
            out[k] = p[k]
    out["record"] = rec
    return _envelope(backend, **out)


# ---------------------------------------------------------------------------------------------------- conflicts
def list_conflicts(backend, event_id=None, status=None, query=None, limit=50, offset=0):
    limit = _int(limit, 50, 1, 500, "limit")
    offset = _int(offset, 0, 0, None, "offset")
    status = (status or "").strip().lower() or None
    items = backend.conflicts()
    if event_id:
        items = [c for c in items if c.get("parent_id") == event_id]
        if not items:
            try:
                backend.record(event_id)
            except NotFound:
                raise ToolError(f"no record {event_id!r}; use search or list_events to find IDs")
    if status:
        items = [c for c in items if (c.get("status") or "").lower() == status]
    terms = _terms(query)
    if terms:
        def hay(c):
            return " ".join(str(c.get(k) or "") for k in ("id", "field", "description", "parent_title")).lower()
        items = [c for c in items if all(t in hay(c) for t in terms)]
    rel = backend.release()
    out = []
    for c in items[offset: offset + limit]:
        cands = [{k: v for k, v in x.items()} for x in c.get("candidates") or []]
        row = {"id": c.get("id"), "parent_id": c.get("parent_id"), "parent_type": c.get("parent_type"),
               "parent_title": c.get("parent_title"), "record": c.get("record"), "field": c.get("field"),
               "status": c.get("status"), "description": c.get("description"), "candidates": cands,
               "refs": _refs_of(cands, "refs", "ref"), "cite_as": _cite(c.get("parent_id"), rel)}
        if c.get("next_step"):
            row["next_step"] = c["next_step"]
        if c.get("page"):
            row["url"] = _abs(backend, c["page"])
        out.append(row)
    return _envelope(backend, event_id=event_id, status=status, total=len(items),
                     open=sum(1 for c in items if c.get("status") == "open"), offset=offset, count=len(out),
                     conflicts=out,
                     how_to_read=("Each conflict lists every version the sources give (candidates), each with its "
                                  "own refs. Nothing is picked: report all candidates."))


# ---------------------------------------------------------------------------------------------------- timeline, drift
def get_timeline(backend, event_id):
    p = _load_event(backend, event_id)
    rec = p.get("record") or {}
    entries = []
    for e in rec.get("timeline") or []:
        row = {k: e.get(k) for k in ("when", "start", "end", "what") if e.get(k) is not None}
        row["records"] = e.get("records") or []
        row["sources"] = e.get("sources") or []
        entries.append(row)
    out = _event_head(backend, p)
    out.update(count=len(entries), timeline=entries, refs=_refs_of(entries, "sources"),
               how_to_read=("Each entry names the records it rests on and its sources, each with a strength "
                            "(verified_primary, verified_ocr_or_transcription, secondary_only, computed, located). "
                            "Surface the strength; a located source has not been read."))
    if not entries:
        out["note"] = "This event has no timeline yet."
    return _envelope(backend, **out)


def get_drift(backend, event_id):
    p = _load_event(backend, event_id)
    rec = p.get("record") or {}
    entries = []
    for e in rec.get("narrative_drift") or []:
        row = {k: e.get(k) for k in ("topic", "earliest", "later", "note") if e.get(k) is not None}
        row["refs"] = e.get("refs") or []
        entries.append(row)
    out = _event_head(backend, p)
    out.update(count=len(entries), narrative_drift=entries, refs=_refs_of(entries, "refs"),
               how_to_read=("How a detail changed between the earliest report and later retellings, as the "
                            "compiler traced it, with the documents where each version appears. It says where a "
                            "version first appears in print, not which version is right."))
    if not entries:
        out["note"] = "This event has no narrative drift entries yet."
    return _envelope(backend, **out)


# ---------------------------------------------------------------------------------------------------- list_events
def list_events(backend, kind=None, status=None, category=None, year_from=None, year_to=None, place=None,
                query=None, limit=50, offset=0):
    limit = _int(limit, 50, 1, 500, "limit")
    offset = _int(offset, 0, 0, None, "offset")
    yf = _int(year_from, None, name="year_from")
    yt = _int(year_to, None, name="year_to")
    kind = (kind or "").strip().lower() or None
    status = (status or "").strip().lower() or None
    cat = (category or "").strip().lower() or None
    place_l = (place or "").strip().lower()
    terms = _terms(query)
    rows = []
    for r in backend.list("events"):
        if kind and (r.get("event_kind") or "encounter") != kind:
            continue
        if status and (r.get("record_status") or "complete") != status:
            continue
        if cat and (r.get("category") or "").lower() != cat:
            continue
        y = _year(r.get("start"))
        if (yf is not None or yt is not None) and (y is None or (yf is not None and y < yf)
                                                   or (yt is not None and y > yt)):
            continue
        if place_l and place_l not in " ".join(str(r.get(k) or "") for k in ("region", "title")).lower():
            continue
        if terms:
            hay = " ".join(str(r.get(k) or "") for k in ("id", "title", "region", "description")).lower()
            if not all(t in hay for t in terms):
                continue
        rows.append(r)
    rel = backend.release()
    out = []
    for r in rows[offset: offset + limit]:
        row = {"id": r["id"], "title": r.get("title"), "event_kind": r.get("event_kind") or "encounter",
               "record_status": r.get("record_status") or "complete", "category": r.get("category"),
               "region": r.get("region"), "start": r.get("start"), "end": r.get("end"),
               "url": _abs(backend, r.get("page")), "cite_as": _cite(r["id"], rel)}
        for k in ("proceeding_type", "counts", "description"):
            if r.get(k):
                row[k] = r[k]
        out.append(row)
    return _envelope(backend, filters={k: v for k, v in dict(kind=kind, status=status, category=category,
                                                             year_from=yf, year_to=yt, place=place,
                                                             query=query).items() if v not in (None, "")},
                     total=len(rows), offset=offset, count=len(out), events=out,
                     note="Events with record_status 'stub' are placeholders whose descriptions have not been checked.")


# ---------------------------------------------------------------------------------------------------- tool table
_NEUTRAL = (" The archive is neutral and gives no verdicts: pass records on attributed, never rank analyses, and cite "
            "each record as xenograph:<id>@<release> (cite_as in the result).")

TOOLS = [
    {
        "name": "search",
        "title": "Search the Xenograph",
        "description": (
            "Full-text search over every Xenograph record (events, reports, documents, people, analyses, claims, "
            "topics, collections, context facts) by ID, title and summary. Every word must match. Optional filters: "
            "type, year range, place (region or location text) and category (event category: uap, apparitions, "
            "cryptids, other; reports and documents match through their events). Returns IDs, titles, snippets, "
            "page URLs and cite_as strings; follow up with get_record." + _NEUTRAL),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Words to find, e.g. 'Mantell Godman' or 'Lazar'."},
                "type": {"type": "string", "enum": list(TYPES),
                         "description": "Only this kind of record ('stub' = placeholder events)."},
                "year_from": {"type": "integer", "description": "Earliest year (event start, report date, "
                                                                "document or analysis date)."},
                "year_to": {"type": "integer", "description": "Latest year."},
                "place": {"type": "string", "description": "Text the region or location must contain, e.g. "
                                                           "'Kentucky'."},
                "category": {"type": "string", "description": "Event category: uap, apparitions, cryptids or other."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 100, "default": 20},
                "offset": {"type": "integer", "minimum": 0, "default": 0},
            },
            "additionalProperties": False,
        },
        "fn": search,
    },
    {
        "name": "get_record",
        "title": "Get one record",
        "description": (
            "Fetch one record by ID: an event (evt-...), report (rpt-..., bluebook-...), document (doc-...), person "
            "(person:..., witness:...), analysis (ana-...), claim (clm-...), topic (top-...), collection (col-...), "
            "context fact or link. Returns the record as stored, a note on what that kind of record is (a report is "
            "what was reported; an analysis is one attributed interpretation; a context fact never says what an "
            "object was), its source_refs (document IDs it cites), what it cites and what cites it, the events, "
            "collections, topics and claims that hold it, its page URL and cite_as. Value objects carry status "
            "(known, unknown, not_stated, redacted, conflicting), origin and verification: report them, and give "
            "every candidate of a conflicting value. Private people have pseudonymous IDs and no name: refer to them "
            "by ID or role." + _NEUTRAL),
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": "Record ID, e.g. evt-mantell-kentucky-1948-01-07 or "
                                                        "person:j-allen-hynek."},
                "fields": {"type": "array", "items": {"type": "string"},
                           "description": "Only these top-level fields of the record (to keep large events short), "
                                          "e.g. ['description', 'members']."},
                "max_links": {"type": "integer", "minimum": 1, "maximum": 1000, "default": 100,
                              "description": "Cap on cites / cited_by rows."},
            },
            "required": ["id"],
            "additionalProperties": False,
        },
        "fn": get_record,
    },
    {
        "name": "list_conflicts",
        "title": "List conflicts between sources",
        "description": (
            "List recorded disagreements between sources (cf- IDs): for one event (or collection or claim) by ID, or "
            "across the whole archive. Each gives the record and field in dispute and every candidate value with its "
            "own document refs. Nothing is picked; report all candidates. Filter by status (open or settled) or by "
            "words." + _NEUTRAL),
        "inputSchema": {
            "type": "object",
            "properties": {
                "event_id": {"type": "string", "description": "Event (or collection / claim) ID; omit for all."},
                "status": {"type": "string", "description": "open, or another status such as settled."},
                "query": {"type": "string", "description": "Words that must appear in the conflict's ID, field, "
                                                           "description or parent title."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 500, "default": 50},
                "offset": {"type": "integer", "minimum": 0, "default": 0},
            },
            "additionalProperties": False,
        },
        "fn": list_conflicts,
    },
    {
        "name": "get_timeline",
        "title": "Get an event's timeline",
        "description": (
            "The dated timeline of one event: each entry with when (as written), ISO start, what happened as the "
            "sources tell it, the records it rests on, and its sources with a strength (verified_primary, "
            "verified_ocr_or_transcription, secondary_only, computed, located)." + _NEUTRAL),
        "inputSchema": {
            "type": "object",
            "properties": {"event_id": {"type": "string", "description": "Event ID (evt-...)."}},
            "required": ["event_id"],
            "additionalProperties": False,
        },
        "fn": get_timeline,
    },
    {
        "name": "get_drift",
        "title": "Get an event's narrative drift",
        "description": (
            "How details of one event changed between the earliest report and later retellings (narrative drift): "
            "each topic with the earliest version, later versions and the documents where each first appears. It "
            "traces where a version entered print; it does not say which is right." + _NEUTRAL),
        "inputSchema": {
            "type": "object",
            "properties": {"event_id": {"type": "string", "description": "Event ID (evt-...)."}},
            "required": ["event_id"],
            "additionalProperties": False,
        },
        "fn": get_drift,
    },
    {
        "name": "list_events",
        "title": "List events",
        "description": (
            "List events (encounters, proceedings such as hearings and briefings, and stubs) in date order with "
            "filters: kind (encounter, proceeding), status (complete, in_progress, stub), category, year range, "
            "place and words. Returns IDs, titles, dates, regions, counts of reports / documents / analyses / "
            "conflicts, page URLs and cite_as. Stubs are placeholders whose descriptions have not been checked."
            + _NEUTRAL),
        "inputSchema": {
            "type": "object",
            "properties": {
                "kind": {"type": "string", "enum": ["encounter", "proceeding"]},
                "status": {"type": "string", "enum": ["complete", "in_progress", "stub"]},
                "category": {"type": "string", "description": "Event category: uap, apparitions, cryptids or other."},
                "year_from": {"type": "integer"},
                "year_to": {"type": "integer"},
                "place": {"type": "string", "description": "Text the region or title must contain."},
                "query": {"type": "string", "description": "Words that must appear in the ID, title, region or "
                                                           "description."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 500, "default": 50},
                "offset": {"type": "integer", "minimum": 0, "default": 0},
            },
            "additionalProperties": False,
        },
        "fn": list_events,
    },
]

TOOLS_BY_NAME = {t["name"]: t for t in TOOLS}


def call_tool(backend, name, arguments):
    t = TOOLS_BY_NAME.get(name)
    if not t:
        raise ToolError(f"unknown tool {name!r}")
    args = dict(arguments or {})
    allowed = set(t["inputSchema"]["properties"])
    extra = set(args) - allowed
    if extra:
        raise ToolError(f"unknown argument(s) for {name}: {', '.join(sorted(extra))}")
    for req in t["inputSchema"].get("required", []):
        if args.get(req) in (None, ""):
            raise ToolError(f"{req} is required")
    return t["fn"](backend, **args)
