#!/usr/bin/env python3
"""Build Xenograph outputs from data/.

Writes (all gitignored):
  build/xenograph.sqlite
  build/parquet/<table>.parquet

Tables (DESIGN section 9, "AI access"):
  reports, report_features, value_candidates, links, link_members,
  analyses, analysis_targets, analysis_points, context, context_about,
  sources, documents, document_items, people, events, event_members,
  event_timeline, event_conflicts, event_open_questions, event_claims, event_drift,
  collections, collection_members, collection_releases, collection_timeline, collection_conflicts,
  collection_open_questions, collection_claims, collection_drift,
  proceeding_participants, proceeding_statements, proceeding_topics,
  claims, claim_versions, claim_people, claim_analyses, claim_links, claim_status_notes, claim_conflicts,
  claim_open_questions, claim_drift, topics, topic_members, topic_gaps, topic_timeline,
  event_case_types, event_witnesses, event_families, report_people, pictures, citations

`pictures` holds one row per picture shown on an event page (docs/HOWTO_add_picture.md): display (hosted or link),
the rights basis, public-domain reason or licence, credit line, source URL and, for hosted copies, the file path
(media/pictures/ in the repository). `events` is a JSON list of the events whose page shows it.

The event fact box (docs/how-to/fact-box-fields.md): `events` has case_types, duration and objects_summary
columns; `event_case_types`, `event_witnesses` (by role, never names) and `event_families` (explanation families)
hold one row each; `analyses.family` names the family an analysis belongs to (grouping, never a ranking).

`claims` holds one row per claim (statement, kind, first appearance); `claim_analyses.side` is proponent, critic or
other (never ranked); `claim_links` holds relies_on (events, reports, documents), related_claims and topics.
`topics` are hubs; `topic_members` lists their events, claims, people, documents, collections and analyses, and
`topic_gaps` what each topic touches that the archive does not have yet.

`events.event_kind` is encounter or proceeding (hearings, briefings, press conferences); `events.record_status`
is stub, in_progress or complete. The proceeding_* tables hold who took part, what each speaker said, and which
events or topics they cited.

`citations` has one row for every place a record mentions another record's ID
(from_id, field path, to_id, to_type): "what supports X" and "what cites X" are
one query; `via = 'member'` marks rows that only come from an event's or a collection's member list
(filter them out to count real citations). `author_name` is filled from the person record when only a ref is given.
`analysis_targets.stance` (agrees / disagrees / partly_agrees / revises) says how a `responds_to` analysis
relates to the one it answers; `analysis_disagreements` is a view of the disagreements.

Every table that holds a record also has a `json` column with the full record,
so nothing in the YAML is lost except
`internal_notes` (PRIVATE_FIELDS), which is never exported. Run `python validate/validate.py` first; the
builder assumes valid data.

Dependencies: pyyaml, pyarrow (Parquet). SQLite uses the standard library.
Usage: python build/build.py [--data DIR] [--out DIR] [--no-parquet]
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys

import yaml

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Record fields that never leave the repository YAML: the loader drops them, so no table, page or export holds them.
PRIVATE_FIELDS = ("internal_notes",)

FOLDER_TYPES = {"reports": "report", "documents": "document", "people": "person", "links": "link",
                "analyses": "analysis", "context": "context", "events": "event", "collections": "collection",
                "claims": "claim", "topics": "topic", "sources": "source",
                "pictures": "picture"}

# Columns for tables that may have no rows yet, so their SQLite / Parquet schema is stable.
EMPTY_COLUMNS = {
    "collections": ["id", "title", "kind", "publisher_type", "publisher_name", "url", "source", "start", "end",
                    "summary", "write_up", "release_count", "file_count", "incidents_from", "incidents_to",
                    "agencies", "places", "stats", "conflicts", "open_questions", "path", "json"],
    "collection_members": ["collection_id", "member_type", "member_id"],
    "collection_releases": ["collection_id", "idx", "release_id", "title", "date", "count", "url", "note", "refs"],
    "collection_timeline": ["collection_id", "idx", "when_as_written", "start", "what", "records", "sources"],
    "collection_conflicts": ["collection_id", "id", "record_id", "field", "status", "description", "next_step",
                             "candidates"],
    "collection_open_questions": ["collection_id", "id", "question", "records", "next_sources"],
    "collection_claims": ["collection_id", "idx", "claim", "status_as_written", "independent_sources", "refs", "note"],
    "collection_drift": ["collection_id", "idx", "topic", "earliest", "later", "refs", "note"],
    "proceeding_participants": ["event_id", "idx", "person_id", "display", "role", "affiliation", "note"],
    "proceeding_statements": ["event_id", "idx", "speaker", "display", "summary", "as_written", "ref", "pages"],
    "proceeding_topics": ["event_id", "idx", "cited_event", "text", "cited_by", "ref", "pages"],
    "claims": ["id", "title", "kind", "statement", "first_appeared", "first_appeared_status", "first_ref",
               "first_medium", "traces_to", "traces_to_ref", "topics", "proponent_count", "critic_count",
               "version_count", "open_questions", "path", "json"],
    "claim_versions": ["claim_id", "idx", "date", "date_status", "summary", "by", "display", "ref", "pages", "refs",
                       "verification", "notes"],
    "claim_people": ["claim_id", "person_id", "display", "role", "refs", "note"],
    "claim_analyses": ["claim_id", "analysis_id", "side", "author_name", "date"],
    "claim_links": ["claim_id", "relation", "target_id", "target_type", "note"],
    "claim_status_notes": ["claim_id", "idx", "who", "person_id", "date", "summary", "ref", "pages", "analysis_id",
                           "verification"],
    "claim_conflicts": ["claim_id", "id", "record_id", "field", "status", "description", "next_step", "candidates"],
    "claim_open_questions": ["claim_id", "id", "question", "records", "next_sources"],
    "claim_drift": ["claim_id", "idx", "topic", "earliest", "later", "refs", "note"],
    "topics": ["id", "title", "aliases", "summary", "scope_note", "member_count", "claim_count", "event_count",
               "gap_count", "related_topics", "write_up", "path", "json"],
    "topic_members": ["topic_id", "member_type", "member_id"],
    "topic_gaps": ["topic_id", "idx", "kind", "label", "note", "refs"],
    "topic_timeline": ["topic_id", "idx", "when_as_written", "start", "what", "records", "sources"],
    "event_case_types": ["event_id", "case_type"],
    "event_witnesses": ["event_id", "idx", "role", "count", "note", "source"],
    "event_families": ["event_id", "idx", "family_id", "label", "note"],
    "pictures": ["id", "title", "kind", "provenance", "events", "document", "page", "creator_type", "creator_ref",
                 "creator_name", "date", "display", "alt", "caption", "credit", "source_url", "source_holder",
                 "rights_basis", "pd_reason", "licence", "licence_url", "rights_page", "rights_checked_on",
                 "file_path", "width", "height", "bytes", "sha256", "path", "json"],
}


class XenoLoader(getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
    """Keep dates as ISO strings (same loader as validate/validate.py); libyaml-backed when available."""


XenoLoader.yaml_implicit_resolvers = {
    k: [(tag, rx) for tag, rx in v if tag != "tag:yaml.org,2002:timestamp"]
    for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def load_records(data_root):
    recs = {t: [] for t in FOLDER_TYPES.values()}
    for dirpath, _d, files in os.walk(data_root):
        for fn in sorted(files):
            if not fn.endswith((".yaml", ".yml")):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), data_root)
            t = FOLDER_TYPES.get(rel.split(os.sep)[0])
            if not t:
                continue
            with open(os.path.join(dirpath, fn), encoding="utf-8") as fh:
                doc = yaml.load(fh, Loader=XenoLoader)
            for k in PRIVATE_FIELDS:
                doc.pop(k, None)
            doc["_path"] = "data/" + rel.replace(os.sep, "/")
            recs[t].append(doc)
    for t in recs:
        recs[t].sort(key=lambda r: r.get("id", ""))
    return recs


def js(x):
    return None if x is None else json.dumps(x, ensure_ascii=False, sort_keys=True)


def sval(x):
    """Scalar or JSON text, so every column has one type."""
    if x is None:
        return None
    if isinstance(x, (dict, list)):
        return js(x)
    return str(x)


def vo(v):
    """Flatten a value object into (value, status, precision, as_written, origin)."""
    if not isinstance(v, dict):
        return (sval(v), "known" if v is not None else None, None, None, None)
    return (sval(v.get("value")), v.get("status"), v.get("precision"), v.get("as_written"), v.get("origin"))


PEOPLE = {}   # person id -> display name (public people only), filled in build_tables


def author_fields(a):
    a = a or {}
    return a.get("type"), a.get("ref"), a.get("name") or PEOPLE.get(a.get("ref"))


def full(doc):
    d = {k: v for k, v in doc.items() if k != "_path"}
    return js(d)


# --------------------------------------------------------------------------- table builders
def group_children(T, kind, r):
    """Timeline, conflicts, open questions, claims ledger and drift of an event or a collection
    -> <kind>_timeline, <kind>_conflicts, <kind>_open_questions, <kind>_claims, <kind>_drift."""
    key = kind + "_id"
    for i, t in enumerate(r.get("timeline") or []):
        T[f"{kind}_timeline"].append({key: r["id"], "idx": i, "when_as_written": t.get("when"),
                                      "start": t.get("start"), "what": t.get("what"),
                                      "records": js(t.get("records")), "sources": js(t.get("sources"))})
    for c in r.get("conflicts") or []:
        T[f"{kind}_conflicts"].append({key: r["id"], "id": c.get("id"), "record_id": c.get("record"),
                                       "field": c.get("field"), "status": c.get("status"),
                                       "description": c.get("description"), "next_step": c.get("next_step"),
                                       "candidates": js(c.get("candidates"))})
    for q in r.get("open_questions") or []:
        T[f"{kind}_open_questions"].append({key: r["id"], "id": q.get("id"), "question": q.get("question"),
                                            "records": js(q.get("records")), "next_sources": js(q.get("next_sources"))})
    for i, c in enumerate(r.get("claims_ledger") or []):
        T[f"{kind}_claims"].append({key: r["id"], "idx": i, "claim": c.get("claim"),
                                    "status_as_written": c.get("status_as_written"),
                                    "independent_sources": c.get("independent_sources"), "refs": js(c.get("refs")),
                                    "note": c.get("note")})
    for i, d in enumerate(r.get("narrative_drift") or []):
        T[f"{kind}_drift"].append({key: r["id"], "idx": i, "topic": d.get("topic"), "earliest": d.get("earliest"),
                                   "later": d.get("later"), "refs": js(d.get("refs")), "note": d.get("note")})


def dval(d):
    """(value, status) of a date that may be a plain ISO string or a value object."""
    if isinstance(d, dict):
        return sval(d.get("value")), d.get("status")
    return sval(d), ("known" if d else None)


def build_claims_topics(T, recs):
    """claims, claim_* and topics, topic_* tables."""
    ids_types = {r["id"]: t for t, lst in recs.items() for r in lst}
    ana_by_id = {r["id"]: r for r in recs["analysis"]}
    for r in recs["claim"]:
        fa = r.get("first_appeared") or {}
        fv, fs = dval(fa.get("date"))
        tr = r.get("traces_to") or {}
        T["claims"].append({"id": r["id"], "title": r.get("title"), "kind": r.get("kind"), "statement": r.get("statement"),
                            "first_appeared": fv, "first_appeared_status": fs, "first_ref": fa.get("ref"),
                            "first_medium": fa.get("medium"), "traces_to": tr.get("kind"), "traces_to_ref": tr.get("ref"),
                            "topics": js(r.get("topics")), "proponent_count": len(r.get("proponents") or []),
                            "critic_count": len(r.get("critics") or []), "version_count": len(r.get("versions") or []),
                            "open_questions": js(r.get("open_questions")), "path": r["_path"], "json": full(r)})
        for i, v in enumerate(r.get("versions") or []):
            dv, ds = dval(v.get("date"))
            T["claim_versions"].append({"claim_id": r["id"], "idx": i, "date": dv, "date_status": ds,
                                        "summary": v.get("summary"), "by": v.get("by"), "display": PEOPLE.get(v.get("by")),
                                        "ref": v.get("ref"), "pages": v.get("pages"), "refs": js(v.get("refs")),
                                        "verification": v.get("verification"), "notes": v.get("notes")})
        for o in r.get("originators") or []:
            T["claim_people"].append({"claim_id": r["id"], "person_id": o.get("ref"), "display": PEOPLE.get(o.get("ref")),
                                      "role": o.get("role"), "refs": js(o.get("refs")), "note": o.get("note")})
        for side, key in (("proponent", "proponents"), ("critic", "critics"), ("other", "other_analyses")):
            for a in r.get(key) or []:
                ar = ana_by_id.get(a) or {}
                T["claim_analyses"].append({"claim_id": r["id"], "analysis_id": a, "side": side,
                                            "author_name": author_fields(ar.get("author"))[2],
                                            "date": dval(ar.get("date"))[0]})
        for t in r.get("relies_on") or []:
            T["claim_links"].append({"claim_id": r["id"], "relation": "relies_on", "target_id": t,
                                     "target_type": ids_types.get(t), "note": None})
        for x in r.get("related_claims") or []:
            T["claim_links"].append({"claim_id": r["id"], "relation": x.get("relation"), "target_id": x.get("ref"),
                                     "target_type": "claim", "note": x.get("note")})
        for t in r.get("topics") or []:
            T["claim_links"].append({"claim_id": r["id"], "relation": "topic", "target_id": t, "target_type": "topic",
                                     "note": None})
        for i, x in enumerate(r.get("status_notes") or []):
            T["claim_status_notes"].append({"claim_id": r["id"], "idx": i, "who": x.get("who"), "person_id": x.get("person"),
                                            "date": dval(x.get("date"))[0], "summary": x.get("summary"),
                                            "ref": x.get("ref"), "pages": x.get("pages"),
                                            "analysis_id": x.get("analysis"), "verification": x.get("verification")})
        for c in r.get("conflicts") or []:
            T["claim_conflicts"].append({"claim_id": r["id"], "id": c.get("id"), "record_id": c.get("record"),
                                         "field": c.get("field"), "status": c.get("status"),
                                         "description": c.get("description"), "next_step": c.get("next_step"),
                                         "candidates": js(c.get("candidates"))})
        for q in r.get("open_questions") or []:
            T["claim_open_questions"].append({"claim_id": r["id"], "id": q.get("id"), "question": q.get("question"),
                                              "records": js(q.get("records")), "next_sources": js(q.get("next_sources"))})
        for i, d in enumerate(r.get("narrative_drift") or []):
            T["claim_drift"].append({"claim_id": r["id"], "idx": i, "topic": d.get("topic"), "earliest": d.get("earliest"),
                                     "later": d.get("later"), "refs": js(d.get("refs")), "note": d.get("note")})
    for r in recs["topic"]:
        mem = r.get("members") or {}
        T["topics"].append({"id": r["id"], "title": r.get("title"), "aliases": js(r.get("aliases")),
                            "summary": r.get("summary"), "scope_note": r.get("scope_note"),
                            "member_count": sum(len(v or []) for v in mem.values()),
                            "claim_count": len(mem.get("claims") or []), "event_count": len(mem.get("events") or []),
                            "gap_count": len(r.get("gaps") or []), "related_topics": js(r.get("related_topics")),
                            "write_up": r.get("write_up"), "path": r["_path"], "json": full(r)})
        for group, lst in mem.items():
            for m in lst or []:
                T["topic_members"].append({"topic_id": r["id"], "member_type": group, "member_id": m})
        for i, g in enumerate(r.get("gaps") or []):
            T["topic_gaps"].append({"topic_id": r["id"], "idx": i, "kind": g.get("kind"), "label": g.get("label"),
                                    "note": g.get("note"), "refs": js(g.get("refs"))})
        for i, t in enumerate(r.get("timeline") or []):
            T["topic_timeline"].append({"topic_id": r["id"], "idx": i, "when_as_written": t.get("when"),
                                        "start": t.get("start"), "what": t.get("what"),
                                        "records": js(t.get("records")), "sources": js(t.get("sources"))})


def build_tables(recs):
    T = {name: [] for name in ["reports", "report_features", "value_candidates", "links", "link_members",
                               "analyses", "analysis_targets", "analysis_points", "context", "context_about",
                               "sources", "documents", "document_items", "people", "events",
                               "event_members", "event_timeline", "event_conflicts", "event_open_questions",
                               "event_claims", "event_drift", "collections", "collection_members",
                               "collection_releases", "collection_timeline", "collection_conflicts",
                               "collection_open_questions", "collection_claims", "collection_drift",
                               "proceeding_participants", "proceeding_statements", "proceeding_topics",
                               "claims", "claim_versions", "claim_people", "claim_analyses", "claim_links",
                               "claim_status_notes", "claim_conflicts", "claim_open_questions", "claim_drift", "topics",
                               "topic_members", "topic_gaps", "topic_timeline",
                               "event_case_types", "event_witnesses", "event_families",
                               "report_people", "pictures", "citations"]}
    PEOPLE.clear()
    PEOPLE.update({r["id"]: r.get("display") for r in recs["person"] if r.get("public") and r.get("display")})

    def candidates(record_id, field, node):
        if isinstance(node, dict):
            for kind in ("candidates", "attestations"):
                for i, c in enumerate(node.get(kind) or []):
                    T["value_candidates"].append({
                        "record_id": record_id, "field": field, "kind": kind, "idx": i,
                        "value": sval(c.get("value")), "as_written": c.get("as_written"),
                        "time_as_written": c.get("time_as_written"), "precision": c.get("precision"),
                        "origin": c.get("origin"), "ref": c.get("ref"), "pages": c.get("pages"),
                        "verification": c.get("verification"), "note": c.get("note")})

    for r in recs["source"]:
        T["sources"].append({"id": r["id"], "name": r.get("name"), "url": r.get("url"),
                             "license": r.get("license"), "storage_mode": r.get("storage_mode"),
                             "datasheet_status": r.get("datasheet_status"), "path": r["_path"], "json": full(r)})

    for r in recs["report"]:
        obs = r.get("observed") or {}
        sv, ss, sp, sa, so = vo(obs.get("start"))
        dv, ds, dp, da, _ = vo(obs.get("duration"))
        loc = r.get("location") or {}
        wit = r.get("witnesses") or {}
        cv, cs, cp, ca, co = vo(wit.get("count"))
        src = r.get("source_ref") or {}
        T["reports"].append({
            "id": r["id"], "source": r.get("source"), "source_document": src.get("document"),
            "category": r.get("category"),
            "start_value": sv, "start_status": ss, "start_precision": sp, "start_as_written": sa, "start_origin": so,
            "duration_value": dv, "duration_status": ds,
            "location_as_written": loc.get("as_written"), "lat": loc.get("lat"), "lon": loc.get("lon"),
            "location_precision": loc.get("precision"), "location_uncertainty_mi": loc.get("uncertainty_mi"),
            "witness_count_value": cv, "witness_count_status": cs, "witness_count_precision": cp,
            "witness_kind": js(wit.get("kind")),
            "witness_people": js([p.get("ref") for p in wit.get("people") or []]),
            "sensors": js([s.get("kind") + ":" + s.get("status") for s in r.get("sensors") or []]),
            "summary": r.get("summary"), "minor_involved": bool((r.get("privacy") or {}).get("minor_involved")),
            "path": r["_path"], "json": full(r)})
        feats = r.get("features") or {}
        for fname in ("shape", "light", "motion", "sound"):
            for i, it in enumerate(feats.get(fname) or []):
                T["report_features"].append({
                    "report_id": r["id"], "feature": fname, "idx": i, "term": it.get("term"),
                    "status": it.get("status"), "color": it.get("color"), "behavior": it.get("behavior"),
                    "source_term": it.get("source_term"), "as_written": it.get("as_written"),
                    "detail": it.get("detail"), "origin": it.get("origin"), "ref": it.get("ref"),
                    "attributed_to": it.get("attributed_to"), "verification": it.get("verification")})
        for fname in ("size", "altitude", "object_count"):
            if fname in feats:
                v, s, p, a, o = vo(feats[fname])
                T["report_features"].append({
                    "report_id": r["id"], "feature": fname, "idx": 0, "term": None, "status": s, "color": None,
                    "behavior": None, "source_term": None, "as_written": a, "detail": v, "origin": o,
                    "ref": feats[fname].get("ref"), "attributed_to": None,
                    "verification": feats[fname].get("verification")})
        candidates(r["id"], "observed.start", obs.get("start"))
        candidates(r["id"], "observed.duration", obs.get("duration"))
        candidates(r["id"], "reported_at", r.get("reported_at"))
        candidates(r["id"], "location", loc)
        candidates(r["id"], "witnesses.count", wit.get("count"))
        candidates(r["id"], "witnesses.law_enforcement_count", wit.get("law_enforcement_count"))
        for s in r.get("sensors") or []:
            candidates(r["id"], "sensors." + s.get("kind", ""), s)

    for r in recs["link"]:
        T["links"].append({"id": r["id"], "type": r.get("type"), "person": r.get("person"),
                           "basis": js(r.get("basis")), "method": r.get("method"), "author": r.get("author"),
                           "confidence": r.get("confidence"), "created": r.get("created"),
                           "path": r["_path"], "json": full(r)})
        for i, m in enumerate(r.get("members") or []):
            T["link_members"].append({"link_id": r["id"], "idx": i, "member_id": m})

    for r in recs["analysis"]:
        at, ar, an = author_fields(r.get("author"))
        af = r.get("acting_for")
        acting = (af.get("name") or af.get("ref")) if isinstance(af, dict) and "type" in af else sval(af)
        method = r.get("method")
        T["analyses"].append({
            "id": r["id"], "kind": r.get("kind"), "title": r.get("title"),
            "author_type": at, "author_ref": ar, "author_name": an, "acting_for": acting,
            "extractor": r.get("extractor"), "date": sval(r.get("date") if not isinstance(r.get("date"), dict)
                                                          else r["date"].get("value")),
            "method": method if isinstance(method, str) else js(method),
            "evaluation_as_written": r.get("evaluation_as_written"),
            "verification": r.get("verification"), "points_status": r.get("points_status"),
            "scope_source": (r.get("scope") or {}).get("source"),
            "scope_collection": (r.get("scope") or {}).get("collection"), "limitations": r.get("limitations"),
            "family": r.get("family"),
            "path": r["_path"], "json": full(r)})
        stance = r.get("response_stance") or {}
        for rel in ("about", "responds_to"):
            for t in r.get(rel) or []:
                T["analysis_targets"].append({"analysis_id": r["id"], "relation": rel, "target_id": t,
                                              "stance": stance.get(t) if rel == "responds_to" else None})
        also = sorted({t for p in r.get("points") or [] for t in p.get("about_also") or []} - set(r.get("about") or []))
        for t in also:
            T["analysis_targets"].append({"analysis_id": r["id"], "relation": "about_also", "target_id": t, "stance": None})
        for k, v in (r.get("scope") or {}).items():
            T["analysis_targets"].append({"analysis_id": r["id"], "relation": "scope_" + k, "target_id": v, "stance": None})
        for i, p in enumerate(r.get("points") or []):
            T["analysis_points"].append({
                "analysis_id": r["id"], "idx": i, "claim": p.get("claim"), "as_written": p.get("as_written"),
                "bearing": p.get("bearing"), "bearing_relative_to": p.get("bearing_relative_to"),
                "verification": p.get("verification"), "evidence_status": p.get("evidence_status") or
                ("cited" if p.get("evidence") else None),
                "evidence": js(p.get("evidence")), "evidence_refs": js([e.get("ref") for e in p.get("evidence") or []]),
                "about_also": js(p.get("about_also")), "measurements": js(p.get("measurements")),
                "note": p.get("note") or p.get("evidence_note")})

    for r in recs["context"]:
        site = r.get("site") or {}
        tw = r.get("time_window") or {}
        gb = r.get("generated_by") or {}
        T["context"].append({
            "id": r["id"], "layer": r.get("layer"), "fact": r.get("fact"), "site_name": site.get("name"),
            "lat": site.get("lat"), "lon": site.get("lon"), "window_start": tw.get("start"), "window_end": tw.get("end"),
            "method": r.get("method"), "inputs": js(r.get("inputs")), "data_source": js(r.get("data_source")),
            "script": gb.get("script"), "script_status": gb.get("script_status"), "run_on": gb.get("run_on"),
            "values": js(r.get("values")), "rows": js(r.get("rows")), "limitations": r.get("limitations"),
            "path": r["_path"], "json": full(r)})
        for t in r.get("about") or []:
            T["context_about"].append({"context_id": r["id"], "record_id": t})

    for r in recs["document"]:
        av = r.get("availability") or {}
        at, ar, an = author_fields(r.get("author"))
        d = r.get("date")
        T["documents"].append({
            "id": r["id"], "title": r.get("title"), "kind": r.get("kind"),
            "medium": r.get("medium") or ("book" if r.get("kind") == "book" else None),
            "depth": av.get("depth"), "pages_read": av.get("pages_read"),
            "date": d.get("value") if isinstance(d, dict) else d,
            "date_status": d.get("status") if isinstance(d, dict) else ("known" if d else None),
            "author_type": at, "author_ref": ar, "author_name": an, "publication": r.get("publication"),
            "holder": r.get("holder"), "url": r.get("url"), "published_in": r.get("published_in"),
            "pages": r.get("pages"), "page_count": r.get("page_count"), "license": r.get("license"),
            "availability_status": av.get("status"), "access": av.get("access"),
            "checked_by": av.get("checked_by"), "checked_on": av.get("checked_on"),
            "locations": js(av.get("locations")), "next_step": av.get("next_step"),
            "media_provenance": (r.get("media") or {}).get("provenance"),
            "path": r["_path"], "json": full(r)})
        for i, it in enumerate(r.get("items") or []):
            T["document_items"].append({
                "document_id": r["id"], "idx": i, "page": it.get("page"), "copy_page": it.get("copy_page"),
                "kind": it.get("kind"), "description": it.get("description"), "made_by": it.get("made_by"),
                "made_by_ref": it.get("made_by_ref"), "provenance": it.get("provenance"),
                "item_document": it.get("document"), "status": it.get("status")})

    for r in recs.get("picture") or []:
        cr, src, rt, fi, d = (r.get("creator") or {}), (r.get("source") or {}), (r.get("rights") or {}),             (r.get("file") or {}), r.get("date")
        T["pictures"].append({
            "id": r["id"], "title": r.get("title"), "kind": r.get("kind"), "provenance": r.get("provenance"),
            "events": js(r.get("events")), "document": r.get("document"), "page": r.get("page"),
            "creator_type": cr.get("type"), "creator_ref": cr.get("ref"),
            "creator_name": cr.get("name") if (cr.get("type") == "organization" or cr.get("ref") in PEOPLE) else None,
            "date": d.get("value") if isinstance(d, dict) else d, "display": r.get("display"), "alt": r.get("alt"),
            "caption": r.get("caption"), "credit": r.get("credit"), "source_url": src.get("url"),
            "source_holder": src.get("holder"), "rights_basis": rt.get("basis"), "pd_reason": rt.get("pd_reason"),
            "licence": rt.get("licence"), "licence_url": rt.get("licence_url"), "rights_page": rt.get("rights_page"),
            "rights_checked_on": rt.get("checked_on"), "file_path": fi.get("path"), "width": fi.get("width"),
            "height": fi.get("height"), "bytes": fi.get("bytes"), "sha256": fi.get("sha256"),
            "path": r["_path"], "json": full(r)})

    for r in recs["person"]:
        T["people"].append({
            "id": r["id"], "kind": r["id"].split(":", 1)[0], "display": r.get("display") if r.get("public") else None,
            "label": r.get("label"), "role": r.get("role"),
            "agency": sval((r.get("agency") or {}).get("value")), "agency_status": (r.get("agency") or {}).get("status"),
            "public": bool(r.get("public")),
            "basis": r.get("basis"), "minor": bool(r.get("minor")), "count": sval((r.get("count") or {}).get("value")),
            "path": r["_path"], "json": full(r)})

    for r in recs["event"]:
        p = r.get("period") or {}
        st = p.get("start")
        pr = r.get("proceeding") or {}
        dur, obj = r.get("duration") or {}, r.get("objects_summary") or {}
        T["events"].append({"id": r["id"], "title": r.get("title"),
                            "event_kind": r.get("event_kind") or "encounter",
                            "record_status": r.get("record_status") or "complete",
                            "start": sval(st.get("value") if isinstance(st, dict) else st), "end": p.get("end"),
                            "region": r.get("region"), "write_up": r.get("write_up"),
                            "category": r.get("category"), "proceeding_type": pr.get("type"),
                            "proceeding_body": pr.get("body"), "related_events": js(r.get("related_events")),
                            "referenced_by": js(r.get("referenced_by")),
                            "conflicts": js(r.get("conflicts")), "open_questions": js(r.get("open_questions")),
                            "case_types": js(r.get("case_types")),
                            "duration_as_written": dur.get("as_written"), "duration_minutes": dur.get("approx_minutes"),
                            "duration_source": dur.get("source"), "objects_summary": obj.get("text"),
                            "objects_source": obj.get("source"),
                            "path": r["_path"], "json": full(r)})
        for t in r.get("case_types") or []:
            T["event_case_types"].append({"event_id": r["id"], "case_type": t})
        for i, w in enumerate(r.get("witnesses_summary") or []):
            T["event_witnesses"].append({"event_id": r["id"], "idx": i, "role": w.get("role"), "count": w.get("count"),
                                         "note": w.get("note"), "source": w.get("source")})
        for i, f in enumerate(r.get("explanation_families") or []):
            T["event_families"].append({"event_id": r["id"], "idx": i, "family_id": f.get("id"),
                                        "label": f.get("label"), "note": f.get("note")})
        for group, lst in (r.get("members") or {}).items():
            for m in lst or []:
                T["event_members"].append({"event_id": r["id"], "member_type": group, "member_id": m})
        group_children(T, "event", r)
        for i, x in enumerate(pr.get("participants") or []):
            T["proceeding_participants"].append({"event_id": r["id"], "idx": i, "person_id": x.get("ref"),
                                                 "display": PEOPLE.get(x.get("ref")), "role": x.get("role"),
                                                 "affiliation": x.get("affiliation"), "note": x.get("note")})
        for i, x in enumerate(pr.get("statements") or []):
            T["proceeding_statements"].append({"event_id": r["id"], "idx": i, "speaker": x.get("by"),
                                               "display": PEOPLE.get(x.get("by")), "summary": x.get("summary"),
                                               "as_written": x.get("as_written"), "ref": x.get("ref"),
                                               "pages": x.get("pages")})
        for i, x in enumerate(pr.get("topics_cited") or []):
            T["proceeding_topics"].append({"event_id": r["id"], "idx": i, "cited_event": x.get("event"),
                                           "text": x.get("text"), "cited_by": x.get("by"), "ref": x.get("ref"),
                                           "pages": x.get("pages")})

    for r in recs["collection"]:
        p = r.get("period") or {}
        pub = r.get("publisher") or {}
        cov = r.get("coverage") or {}
        rels = r.get("releases") or []
        counted = [x["count"] for x in rels if isinstance(x.get("count"), int)]
        T["collections"].append({"id": r["id"], "title": r.get("title"), "kind": r.get("kind"),
                                 "publisher_type": pub.get("type"),
                                 "publisher_name": pub.get("name") or PEOPLE.get(pub.get("ref")) or pub.get("ref"),
                                 "url": r.get("url"), "source": r.get("source"), "start": p.get("start"),
                                 "end": p.get("end"), "summary": r.get("summary"), "write_up": r.get("write_up"),
                                 "release_count": len(rels), "file_count": sum(counted) if counted else None,
                                 "incidents_from": cov.get("incidents_from"), "incidents_to": cov.get("incidents_to"),
                                 "agencies": js(cov.get("agencies")), "places": js(cov.get("places")),
                                 "stats": js(r.get("stats")), "conflicts": js(r.get("conflicts")),
                                 "open_questions": js(r.get("open_questions")), "path": r["_path"], "json": full(r)})
        for group, lst in (r.get("members") or {}).items():
            for m in lst or []:
                T["collection_members"].append({"collection_id": r["id"], "member_type": group, "member_id": m})
        for i, x in enumerate(rels):
            d = x.get("date")
            T["collection_releases"].append({"collection_id": r["id"], "idx": i, "release_id": x.get("id"),
                                             "title": x.get("title"), "date": sval(d.get("value") if isinstance(d, dict) else d),
                                             "count": x.get("count"), "url": x.get("url"), "note": x.get("note"),
                                             "refs": js(x.get("refs"))})
        group_children(T, "collection", r)

    build_claims_topics(T, recs)

    for r in recs["report"]:
        for p in (r.get("witnesses") or {}).get("people") or []:
            ref = p.get("ref")
            T["report_people"].append({"report_id": r["id"], "person_id": ref, "role": p.get("role"),
                                       "display": PEOPLE.get(ref), "json": js(p)})

    # citations: every string anywhere in a record that is another record's id
    ids = {r["id"]: t for t, lst in recs.items() for r in lst}
    for t, lst in recs.items():
        for r in lst:
            seen = set()
            def walk(o, path):
                if isinstance(o, dict):
                    for k, v in o.items():
                        if k not in ("id", "_path"):
                            walk(v, path + [str(k)])
                elif isinstance(o, list):
                    for v in o:
                        walk(v, path)
                elif isinstance(o, str) and o in ids and o != r["id"] and (".".join(path), o) not in seen:
                    seen.add((".".join(path), o))
                    f = ".".join(path)
                    T["citations"].append({"from_id": r["id"], "from_type": t, "field": f, "to_id": o, "to_type": ids[o],
                                           "via": "member" if t in ("event", "collection", "topic") and f.startswith("members")
                                           else "cites"})
            walk(r, [])
    return T


# --------------------------------------------------------------------------- writers
def columns_of(rows):
    cols = []
    for row in rows:
        for k in row:
            if k not in cols:
                cols.append(k)
    return cols


def sql_type(rows, col):
    """One type per column: BOOL, INTEGER, REAL or TEXT (anything mixed with text is TEXT)."""
    kinds = set()
    for row in rows:
        v = row.get(col)
        if v is None:
            continue
        kinds.add("BOOL" if isinstance(v, bool) else "INTEGER" if isinstance(v, int)
                  else "REAL" if isinstance(v, float) else "TEXT")
    if not kinds or "TEXT" in kinds:
        return "TEXT"
    if kinds == {"BOOL"}:
        return "BOOL"
    if "BOOL" in kinds:
        return "TEXT"
    return "REAL" if "REAL" in kinds else "INTEGER"


def coerce(v, t):
    if v is None:
        return None
    if t == "TEXT":
        return v if isinstance(v, str) else (js(v) if isinstance(v, (dict, list)) else str(v))
    if t == "REAL":
        return float(v)
    return v


def write_sqlite(T, path):
    if os.path.exists(path):
        os.remove(path)
    con = sqlite3.connect(path)
    for name, rows in T.items():
        cols = columns_of(rows) or EMPTY_COLUMNS.get(name) or ["id"]
        types = {c: sql_type(rows, c) for c in cols}
        coldefs = ", ".join(f'"{c}" {"INTEGER" if types[c] == "BOOL" else types[c]}' for c in cols)
        con.execute(f'CREATE TABLE "{name}" ({coldefs})')
        if rows:
            ph = ", ".join("?" for _ in cols)
            con.executemany(f'INSERT INTO "{name}" VALUES ({ph})',
                            [tuple(coerce(r.get(c), types[c]) for c in cols) for r in rows])
    for tbl, col in [("reports", "id"), ("report_features", "report_id"), ("link_members", "member_id"),
                     ("analysis_targets", "target_id"), ("analysis_points", "analysis_id"),
                     ("context_about", "record_id"), ("documents", "id"), ("people", "id"),
                     ("value_candidates", "record_id"), ("event_members", "member_id"),
                     ("citations", "from_id"), ("citations", "to_id"), ("event_conflicts", "event_id"),
                     ("collection_members", "member_id"), ("collection_conflicts", "collection_id"),
                     ("topic_members", "member_id"), ("claim_links", "target_id"), ("claim_analyses", "analysis_id")]:
        con.execute(f'CREATE INDEX "ix_{tbl}_{col}" ON "{tbl}" ("{col}")')
    con.execute("""CREATE VIEW analysis_disagreements AS
        SELECT t.analysis_id, a.author_name, t.stance, t.target_id AS responds_to, b.author_name AS target_author
          FROM analysis_targets t JOIN analyses a ON a.id = t.analysis_id LEFT JOIN analyses b ON b.id = t.target_id
         WHERE t.relation = 'responds_to' AND t.stance IN ('disagrees', 'partly_agrees')""")
    con.commit()
    con.close()


def write_parquet(T, outdir):
    import pyarrow as pa
    import pyarrow.parquet as pq
    os.makedirs(outdir, exist_ok=True)
    for name, rows in T.items():
        cols = columns_of(rows) or EMPTY_COLUMNS.get(name) or []
        types = {c: sql_type(rows, c) for c in cols}
        arrow = {"BOOL": pa.bool_(), "INTEGER": pa.int64(), "REAL": pa.float64(), "TEXT": pa.string()}
        schema = pa.schema([pa.field(c, arrow[types[c]]) for c in cols])
        data = {c: [coerce(r.get(c), types[c]) for r in rows] for c in cols}
        table = pa.table(data, schema=schema) if cols else pa.table({"id": pa.array([], pa.string())})
        pq.write_table(table, os.path.join(outdir, name + ".parquet"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=os.path.join(REPO, "data"))
    ap.add_argument("--out", default=os.path.join(REPO, "build"))
    ap.add_argument("--no-parquet", action="store_true")
    args = ap.parse_args()

    recs = load_records(args.data)
    T = build_tables(recs)
    os.makedirs(args.out, exist_ok=True)
    db = os.path.join(args.out, "xenograph.sqlite")
    write_sqlite(T, db)
    print(f"wrote {os.path.relpath(db, REPO)}")
    if not args.no_parquet:
        try:
            write_parquet(T, os.path.join(args.out, "parquet"))
        except ImportError:
            print("ERROR: pyarrow is not installed; Parquet not written (pip install pyarrow)", file=sys.stderr)
            return 1
        print(f"wrote {os.path.relpath(os.path.join(args.out, 'parquet'), REPO)}/*.parquet")
    for name, rows in T.items():
        print(f"  {name:25s} {len(rows):5d} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
