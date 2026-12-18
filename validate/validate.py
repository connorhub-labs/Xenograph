#!/usr/bin/env python3
"""Xenograph validator.

Checks every record under data/ against its JSON Schema and runs the
cross-record checks that a schema cannot express:

  * schema validation (schema/*.schema.json, JSON Schema 2020-12)
  * record_type matches folder; file name matches id; ids unique
  * every referenced id exists (refs, members, about, responds_to, ...); event and collection
    members have the right record type
  * proceedings: proceeding type in schema/vocab/proceeding_type.yaml; participants, statements, topics
    and related_events point at the right record types. Stubs say what references them
  * collections: release ids unique; release coverage/conflict ids exist; an ongoing release_status
    checked within 31 days (warning); member documents that none of the collection's events
    lists are a warning
  * every value with status: conflicting carries >= 2 candidates
  * claims and topics: ids, file names, members and links point at the right record types; every known value
    object cites a ref; claim statements and topic summaries carry no verdict wording; claims that no topic
    lists, and claim/topic links that only go one way, are warnings
  * a read_in_full document that looks like part of a work has part_of; part_of.document is another document
  * vocabulary terms exist in schema/vocab/*.yaml (document `medium` in medium.yaml; a film without one is a warning)
  * event fact box (docs/how-to/fact-box-fields.md): case_types in case_type.yaml, witnesses_summary roles in
    witness_role.yaml (one entry per role), duration / objects_summary / witness sources are the event's own
    report, document or analysis members, family ids and labels unique; an analysis's `family` is defined on an
    event that lists it; objects_summary text and witness notes get the report-summary neutrality lint
  * verification claimed on a reference matches the cited document's availability
  * neutrality lint: banned words in our own text, verdict-like fields
  * privacy lint: no name fields on non-public people; minors never public
  * private details (validate/privacy.py, privacy_patterns.yaml): no people or machines behind the project, local
    paths, workflow words, emails or phone numbers in records or public text; no name from the XENO_PRIVATE_NAMES file
  * pictures (data/pictures/, docs/HOWTO_add_picture.md): events / document / creator point at the right record
    types; a hosted picture rests on public domain (an allowed reason) or an open licence (CC0, CC BY, CC BY-SA,
    public domain mark) with a licence URL, carries a credit line, and its file exists under media/pictures/ with
    the recorded size, dimensions (at most 1600 px) and sha256, under 350 KB; a link-only picture has no file
  * media lint: no images/PDFs/ephemeris/raw orbit element sets in the repo, except the files of hosted pictures
    under media/pictures/

Usage:
  python validate/validate.py                       # validate data/
  python validate/validate.py --data DIR            # validate another data root
  python validate/validate.py --data validate/fixtures/bad --expect-errors
        # succeeds only if EVERY fixture file produces at least one error
  python validate/validate.py --changed-since origin/main
        # incremental: schema, lint, privacy and the other per-record checks run only on the files that differ from
        # that git ref; every record is still parsed for the id index, reference checks run on all of them, and the
        # tidy check stays global. Cross-record warnings (orphans, duplicates, topic links) and errors that need a
        # changed record to break an unchanged one (e.g. a changed document availability) are only reported for the
        # changed files. Run without the flag for the full check.
  python validate/validate.py --files PATH [PATH ...]    # same, for an explicit list of files
  python validate/validate.py -j 1                       # single process (default: one worker per CPU, max 8)

Dependencies: Python 3.9+, jsonschema (>=4.18), pyyaml. Nothing else.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import datetime
from collections import defaultdict

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCHEMA_DIR = os.path.join(REPO, "schema")
VOCAB_DIR = os.path.join(SCHEMA_DIR, "vocab")

FOLDER_TYPES = {
    "reports": "report",
    "documents": "document",
    "people": "person",
    "links": "link",
    "analyses": "analysis",
    "context": "context",
    "events": "event",
    "collections": "collection",
    "claims": "claim",
    "topics": "topic",
    "sources": "source",
    "pictures": "picture",
}
# Record types whose file name is the id without its prefix (data/collections/<slug>.yaml for col-<slug>).
SLUG_FILES = {"collection": "col-", "claim": "clm-", "topic": "top-"}


# --------------------------------------------------------------------------- YAML
def _timestamps_off(cls):
    cls.yaml_implicit_resolvers = {
        k: [(tag, rx) for tag, rx in v if tag != "tag:yaml.org,2002:timestamp"]
        for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()
    }
    return cls


@_timestamps_off
class PyXenoLoader(yaml.SafeLoader):
    """SafeLoader that keeps dates and timestamps as strings (schemas expect ISO strings). Pure Python."""


# The same loader on top of libyaml (several times faster) when PyYAML was built with it. It parses to the same
# documents; a parse error is always re-reported through the Python loader so the message text does not change.
XenoLoader = _timestamps_off(type("XenoLoader", (yaml.CSafeLoader,), {"__doc__": PyXenoLoader.__doc__})) \
    if getattr(yaml, "__with_libyaml__", False) else PyXenoLoader


def load_yaml_text(text):
    if XenoLoader is PyXenoLoader:
        return yaml.load(text, Loader=PyXenoLoader)
    try:
        return yaml.load(text, Loader=XenoLoader)
    except yaml.YAMLError:
        return yaml.load(text, Loader=PyXenoLoader)   # raises the pure-Python loader's own error message


def load_yaml(path):
    with open(path, encoding="utf-8") as fh:
        return load_yaml_text(fh.read())


# --------------------------------------------------------------------------- lint config
# Banned in all of our own text (DESIGN 1.2, 5, 10).
BANNED_ALL = [
    r"\bdebunk\w*", r"\bhoax\w*", r"\bexplained away\b", r"\bcrackpot\w*", r"\bkooks?\b",
    r"\banti-?gravity\b", r"\bcraft\b", r"\bevasive\b", r"\bgenuine\b", r"\bcredible\b",
    r"\bnutcases?\b", r"\bcase closed\b", r"\bmystery solved\b",
]
# Additionally banned in report summaries and report detail text (descriptive only).
BANNED_REPORT_TEXT = [
    r"\bexplained\b", r"\bsolved\b", r"\bspaceships?\b", r"\bspacecraft\b", r"\bships?\b",
    r"\bvehicles?\b", r"\baliens?\b", r"\bextraterrestrial\w*\b", r"\bmisidentif\w*",
    r"\bintelligent\w*\b", r"\bpropulsion\b",
]
# Additionally banned in claim statements and topic summaries/sections: the archive describes a claim, it never
# grades it. An answer from officials or science goes in status_notes or an analysis, attributed.
BANNED_CLAIM_TEXT = [
    r"\bproven\b", r"\bdisproven\b", r"\bbaseless\b", r"\bunfounded\b", r"\bfraud\w*", r"\bfabricat\w*",
    r"\bliars?\b", r"\bfaked?\b", r"\bmyths?\b", r"\bconspiracy theorists?\b",
    # "false" only as a judgment: neutral uses ("a false alarm", "false-colour") are fine.
    r"\bfalse\s+claims?\b", r"\bfalsely\s+claim(s|ed)?\b", r"\b(is|was|are)\s+false(?![\w-])",
    r"\bnonsense\b", r"\bpseudo-?science\w*", r"\bcrank\w*", r"\bgullible\b", r"\bin fact\b",
]


def _compiled(patterns):
    """(each pattern compiled, one alternation of all of them): a string no pattern matches is rejected with one
    search; one that some pattern matches is then tried pattern by pattern, in order, as before."""
    return ([re.compile(p, re.I) for p in patterns],
            re.compile("|".join(f"(?:{p})" for p in patterns), re.I))


BANNED_ALL_RX, BANNED_ALL_ANY = _compiled(BANNED_ALL)
BANNED_REPORT_RX, BANNED_REPORT_ANY = _compiled(BANNED_REPORT_TEXT)
BANNED_CLAIM_RX, BANNED_CLAIM_ANY = _compiled(BANNED_CLAIM_TEXT)
# Forbidden as vocabulary term ids (DESIGN 5).
FORBIDDEN_TERMS = {"craft", "ship", "vehicle", "anti_gravity", "antigravity", "propulsion", "evasive",
                   "intelligent", "debunked", "explained", "hoax", "genuine", "credible"}
# Verdict-like keys that must never appear in records (DESIGN 1.3).
BANNED_KEYS = {"credibility", "strangeness", "resolved", "verdict", "explanation", "solved",
               "debunked", "hoax", "is_explained", "explained", "genuine", "credible_score"}
# Keys whose string values are source wording or identifiers, exempt from the neutrality lint.
LINT_EXEMPT_KEYS = {"as_written", "time_as_written", "evaluation_as_written", "source_term",
                    "date_as_written", "location_as_written", "identifier", "url", "aliases",
                    "id", "ref", "refs", "document", "members", "about", "responds_to",
                    "evidence_docs", "published_in", "records", "derived_from", "next_sources",
                    "made_by_ref", "about_also", "person", "attributed_to", "source",
                    "status_as_written", "earliest", "later", "write_up", "related_events", "referenced_by",
                    "by", "event", "transcript", "video", "proponents", "critics", "other_analyses", "relies_on",
                    "topics", "related_topics", "analysis", "internal_notes"}
# Name-like fields that must not appear on non-public people.
NAME_FIELDS = {"display", "name", "full_name", "first_name", "last_name", "surname", "given_name", "aliases"}
# Files that must never be in the repo.
MEDIA_EXT = {".jpg", ".jpeg", ".png", ".gif", ".tif", ".tiff", ".webp", ".bmp", ".pdf", ".bsp",
             ".tle", ".3le", ".mp4", ".mov", ".avi"}
TLE_LINE1 = re.compile(r"^1 \d{5}[A-Z ] \d{5}[A-Z ]{0,3} *\d{5}\.\d+ ", re.M)
TLE_LINE2 = re.compile(r"^2 \d{5} +\d{1,3}\.\d{4} +\d{1,3}\.\d{4} \d{7} ", re.M)

# Keys holding references to other record ids.
REF_KEYS_SCALAR = {"ref", "document", "published_in", "person", "made_by_ref", "attributed_to", "record", "collection",
                   "by", "event", "transcript", "video", "analysis"}
REF_KEYS_LIST = {"members", "about", "responds_to", "evidence_docs", "about_also", "records", "refs",
                 "next_sources", "related_analyses", "related_events", "referenced_by", "proponents", "critics",
                 "other_analyses", "relies_on", "topics", "related_topics"}
# Subtrees that hold free-form data, not references.
NO_WALK_KEYS = {"record_card", "values", "rows", "measurements", "offset", "stats"}

# Member groups (events and collections) -> the record type each must hold.
MEMBER_TYPES = {"reports": "report", "documents": "document", "people": "person", "links": "link",
                "analyses": "analysis", "context": "context", "events": "event", "claims": "claim",
                "collections": "collection"}
GROUPING_TYPES = ("event", "collection", "topic")   # records with a members block

WARN_QUOTE_WORDS = 15
READ_STATUSES = {"verified", "verified_ocr"}
UNREAD_STATUSES = {"located", "known_unlocated", "sought"}


# --------------------------------------------------------------------------- helpers
class Report:
    def __init__(self):
        self.errors = defaultdict(list)
        self.warnings = defaultdict(list)

    def err(self, path, msg):
        self.errors[path].append(msg)

    def warn(self, path, msg):
        self.warnings[path].append(msg)


def walk(node, path=()):
    """Yield (path, key, value) for every dict entry in a nested structure."""
    if isinstance(node, dict):
        for k, v in node.items():
            yield path, k, v
            if k in NO_WALK_KEYS:
                continue
            yield from walk(v, path + (k,))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, path + (i,))


# Source wording quoted inside our own prose ("The Roswell Report: Case Closed") is exempt, as on the website.
QUOTED = re.compile(r'"[^"\n]*"|\u201c[^\u201d\n]*\u201d')
ID_TOKEN = re.compile(r"\b(?:ana|doc|ctx|lnk|evt|col|clm|top|bluebook|person|witness|group|anon)[-:][a-z0-9:.-]+")


def strings_for_lint(node, key=None):
    """Yield (key, string) for strings in our own text (exempt keys skipped).
    Record ids quoted inside prose (e.g. ana-vivian-1966-research-craft) and text in double quotation
    marks (source wording) are removed first."""
    if isinstance(node, dict):
        for k, v in node.items():
            if k in LINT_EXEMPT_KEYS:
                continue
            yield from strings_for_lint(v, k)
    elif isinstance(node, list):
        for v in node:
            yield from strings_for_lint(v, key)
    elif isinstance(node, str):
        yield key, QUOTED.sub(" ", ID_TOKEN.sub(" ", node))


def walk_dicts(node, path=()):
    """Yield (path, dict) for every dict, list items included (walk() only yields dict entries)."""
    if isinstance(node, dict):
        yield path, node
        for k, v in node.items():
            if k not in NO_WALK_KEYS:
                yield from walk_dicts(v, path + (k,))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk_dicts(v, path + (i,))


def fmt_path(p):
    return "/".join(str(x) for x in p) or "(root)"


def load_vocab():
    v = {}
    for fn in os.listdir(VOCAB_DIR):
        if fn.endswith(".yaml"):
            v[fn[:-5]] = load_yaml(os.path.join(VOCAB_DIR, fn))
    ids = lambda lst: {t["id"] for t in (lst or [])}
    return {
        "shape": ids(v["shape"]["terms"]),
        "motion": ids(v["motion"]["terms"]),
        "sound": ids(v["sound"]["terms"]),
        "light_colors": ids(v["light"]["colors"]),
        "light_behaviors": ids(v["light"]["behaviors"]),
        "link_types": ids(v["link_types"]["terms"]),
        "analysis_kinds": ids(v["analysis_terms"]["kinds"]),
        "bearing": ids(v["analysis_terms"]["bearing"]),
        "precision": ids(v["precision"]["terms"]),
        "availability": ids(v["availability"]["terms"]),
        "category": ids(v["category"]["terms"]),
        "proceeding_type": ids(v["proceeding_type"]["terms"]),
        "medium": ids(v["medium"]["terms"]),
        "case_type": ids(v["case_type"]["terms"]),
        "witness_role": ids(v["witness_role"]["terms"]),
        "_raw": v,
    }


def build_validators():
    resources = []
    schemas = {}
    for fn in sorted(os.listdir(SCHEMA_DIR)):
        if fn.endswith(".schema.json"):
            with open(os.path.join(SCHEMA_DIR, fn), encoding="utf-8") as fh:
                s = json.load(fh)
            resources.append((s["$id"], Resource.from_contents(s)))
            schemas[fn[: -len(".schema.json")]] = s
    registry = Registry().with_resources(resources)
    out = {}
    for name, s in schemas.items():
        Draft202012Validator.check_schema(s)
        out[name] = Draft202012Validator(s, registry=registry)
    return out


def check_event_kinds(rep, rel, doc, records, vocab):
    """Proceedings (who spoke, what they cited) and stubs (placeholders that must say what references them)."""
    def want(path, rid, rtype):
        if isinstance(rid, str) and rid in records and records[rid][1] != rtype:
            rep.err(rel, f"{path}: '{rid}' is a {records[rid][1]}, not a {rtype}")

    pr = doc.get("proceeding") or {}
    if doc.get("event_kind") == "proceeding":
        if pr.get("type") is not None and pr["type"] not in vocab["proceeding_type"]:
            rep.err(rel, f"proceeding/type '{pr['type']}' not in schema/vocab/proceeding_type.yaml")
        if not pr and doc.get("record_status") != "stub":
            rep.warn(rel, "proceeding has no proceeding block (type, body, participants, statements ...)")
    for i, e in enumerate(doc.get("related_events") or []):
        want(f"related_events/{i}", e, "event")
        if e == doc.get("id"):
            rep.err(rel, "related_events names the event itself")
    for i, x in enumerate(pr.get("participants") or []):
        want(f"proceeding/participants/{i}/ref", x.get("ref"), "person")
    for i, x in enumerate(pr.get("statements") or []):
        want(f"proceeding/statements/{i}/by", x.get("by"), "person")
        want(f"proceeding/statements/{i}/ref", x.get("ref"), "document")
    for i, x in enumerate(pr.get("topics_cited") or []):
        want(f"proceeding/topics_cited/{i}/event", x.get("event"), "event")
        want(f"proceeding/topics_cited/{i}/by", x.get("by"), "person")
        want(f"proceeding/topics_cited/{i}/ref", x.get("ref"), "document")
    for k in ("transcript", "video"):
        want(f"proceeding/{k}", pr.get(k), "document")
    if doc.get("record_status") == "stub":
        has_members = any(lst for lst in (doc.get("members") or {}).values())
        if not has_members and not doc.get("referenced_by"):
            rep.err(rel, "stub event needs referenced_by (the proceeding, collection or document that mentions it) "
                         "or at least one member")


FACT_SOURCE_TYPES = {"report", "document", "analysis"}


def check_fact_box(rep, rel, doc, records, vocab):
    """Event fact-box fields (docs/how-to/fact-box-fields.md): vocabulary, family ids, and sources that are the
    event's own records. Every field is optional."""
    members = {x for lst in (doc.get("members") or {}).values() for x in lst or []}

    def own_source(path, rid):
        if not isinstance(rid, str) or rid not in records:
            return  # unknown ids are reported by the reference check
        if records[rid][1] not in FACT_SOURCE_TYPES:
            rep.err(rel, f"{path}: '{rid}' is a {records[rid][1]}, not a report, document or analysis")
        elif rid not in members:
            rep.err(rel, f"{path}: '{rid}' is not a member of this event (fact-box values come from the event's "
                         "own records)")

    for i, t in enumerate(doc.get("case_types") or []):
        if t not in vocab["case_type"]:
            rep.err(rel, f"case_types/{i}: '{t}' not in schema/vocab/case_type.yaml")
    roles = []
    for i, w in enumerate(doc.get("witnesses_summary") or []):
        r = w.get("role")
        if r not in vocab["witness_role"]:
            rep.err(rel, f"witnesses_summary/{i}/role: '{r}' not in schema/vocab/witness_role.yaml")
        roles.append(r)
        if "source" in w:
            own_source(f"witnesses_summary/{i}/source", w["source"])
    for r in sorted({r for r in roles if r and roles.count(r) > 1}):
        rep.err(rel, f"witnesses_summary: role '{r}' is listed more than once (one entry per role)")
    for key in ("duration", "objects_summary"):
        if isinstance(doc.get(key), dict):
            own_source(f"{key}/source", doc[key].get("source"))
    # descriptive text: the report-summary lint applies too (no 'ship', 'alien', 'explained' ...)
    texts = [("objects_summary/text", (doc.get("objects_summary") or {}).get("text") or "")]
    texts += [(f"witnesses_summary/{i}/note", w.get("note") or "")
              for i, w in enumerate(doc.get("witnesses_summary") or [])]
    for key, s in texts:
        for rx in BANNED_REPORT_TEXT:
            m = re.search(rx, s, re.I)
            if m:
                rep.err(rel, f"neutrality: '{m.group(0)}' not allowed in {key}: {s[:80]!r}")
    for field in ("id", "label"):
        vals = [f.get(field) for f in doc.get("explanation_families") or []]
        for x in sorted({x for x in vals if vals.count(x) > 1}):
            rep.err(rel, f"explanation_families: {field} '{x}' is used more than once")


CLAIM_LINK_TYPES = {"proponents": {"analysis"}, "critics": {"analysis"}, "other_analyses": {"analysis"},
                    "relies_on": {"event", "report", "document", "context", "collection"},
                    "topics": {"topic"}, "related_topics": {"topic"}}


def check_claim_topic(rep, rel, rtype, doc, records):
    """Claims and topics: links point at the right record types; every known value object cites a ref."""
    def want(path, rid, types):
        if isinstance(rid, str) and rid in records and records[rid][1] not in types:
            rep.err(rel, f"{path}: '{rid}' is a {records[rid][1]}, not a {' or '.join(sorted(types))}")

    for key, types in CLAIM_LINK_TYPES.items():
        for i, x in enumerate(doc.get(key) or []):
            want(f"{key}/{i}", x, types)
            if x == doc.get("id"):
                rep.err(rel, f"{key} names the record itself")
    for i, x in enumerate(doc.get("originators") or []):
        want(f"originators/{i}/ref", x.get("ref"), {"person"})
    for i, x in enumerate(doc.get("versions") or []):
        want(f"versions/{i}/by", x.get("by"), {"person"})
    for i, x in enumerate(doc.get("related_claims") or []):
        want(f"related_claims/{i}/ref", x.get("ref"), {"claim"})
        if x.get("ref") == doc.get("id"):
            rep.err(rel, "related_claims names the claim itself")
    for i, x in enumerate(doc.get("status_notes") or []):
        want(f"status_notes/{i}/person", x.get("person"), {"person"})
        want(f"status_notes/{i}/analysis", x.get("analysis"), {"analysis"})
    sides = {}
    for key in ("proponents", "critics", "other_analyses"):
        for x in doc.get(key) or []:
            if x in sides:
                rep.err(rel, f"{key}: '{x}' is also listed under {sides[x]}")
            sides.setdefault(x, key)
    # every known value object (a dict with a status) cites the record it comes from
    for path, k, v in walk(doc):
        if isinstance(v, dict) and v.get("status") == "known" and not v.get("ref") and not v.get("ref_status"):
            rep.err(rel, f"{fmt_path(path + (k,))}: value object needs a ref (or ref_status: not_identified)")
    if rtype == "topic":
        labels = [g.get("label") for g in doc.get("gaps") or []]
        for x in sorted({x for x in labels if labels.count(x) > 1}):
            rep.err(rel, f"gaps: label '{x}' is used more than once")


# --------------------------------------------------------------------------- main checks
# ---- pictures: hosted copies only for public-domain and openly licensed pictures (docs/HOWTO_add_picture.md)
PICTURE_DIR = "media/pictures"
PICTURE_MAX_PX = 1600
PICTURE_MAX_BYTES = 350_000       # "about 300 KB": over 300 KB is a warning, over 350 KB an error
PICTURE_WARN_BYTES = 300_000
# hosted videos (docs/media-rules.md): small clips only; everything longer or larger is a credited link
VIDEO_DIR = "media/videos"
VIDEO_MAX_PX = 1280
VIDEO_MAX_BYTES = 10_000_000
VIDEO_MAX_SECONDS = 180
# public-domain reasons a hosted copy may rest on; the others (no notice, not renewed, other) need a decision first
HOSTABLE_PD = {"us_federal_government_work", "us_government_record", "published_before_1930", "cc0",
               "public_domain_mark"}
# open licences that allow a hosted copy: CC0, CC BY, CC BY-SA (any version, ported or not) and the PD mark
OPEN_LICENCE = re.compile(r"^(CC0( 1\.0)?|CC BY(-SA)? \d\.\d( [A-Za-z-]+)?|Public Domain Mark( 1\.0)?|PDM( 1\.0)?)$")
OPEN_LICENCE_URL = re.compile(r"^https?://creativecommons\.org/(licenses/(by|by-sa)/\d\.\d(/[a-z-]+)?|"
                              r"publicdomain/(zero|mark)/1\.0)/?(deed\.[a-z-]+)?$")


# commons_tag basis (archive rule, 17 Dec 2026): hosting is allowed when the picture's Wikimedia Commons file page
# carries a public-domain or open-licence tag; the tag is quoted exactly. Tags: PD-*, CC0 / Cc-zero, CC BY, CC BY-SA.
COMMONS_FILE_PAGE = re.compile(r"^https://commons\.wikimedia\.org/wiki/File:\S+$")
COMMONS_TAG = re.compile(r"^(PD-[A-Za-z0-9._ -]+|Cc-zero|CC0( 1\.0)?|(Cc-by|CC BY)(-sa|-SA)?[- ]\d\.\d([- ][A-Za-z-]+)?)$",
                         re.IGNORECASE)
COMMONS_TAG_BAD = re.compile(r"(^|[- ])(nc|nd)([- ]|$)", re.IGNORECASE)


def image_size(path):
    """(width, height) of a JPEG, PNG or WebP file, read from its header (no imaging library); None if unreadable."""
    import struct
    with open(path, "rb") as fh:
        head = fh.read(32)
        if head[:8] == b"\x89PNG\r\n\x1a\n":
            return struct.unpack(">II", head[16:24])
        if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
            if head[12:16] == b"VP8X":
                return (1 + int.from_bytes(head[24:27], "little"), 1 + int.from_bytes(head[27:30], "little"))
            if head[12:16] == b"VP8L":
                b = int.from_bytes(head[21:25], "little")
                return ((b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1)
            if head[12:16] == b"VP8 ":
                w, h = struct.unpack("<HH", head[26:30])
                return (w & 0x3FFF, h & 0x3FFF)
            return None
        if head[:2] != b"\xff\xd8":
            return None
        fh.seek(2)
        while True:
            b = fh.read(1)
            while b and b != b"\xff":
                b = fh.read(1)
            while b == b"\xff":
                b = fh.read(1)
            if not b:
                return None
            marker = b[0]
            if marker in (0xD8, 0xD9, 0x01) or 0xD0 <= marker <= 0xD7:
                continue
            seg = fh.read(2)
            if len(seg) < 2:
                return None
            n = struct.unpack(">H", seg)[0]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                d = fh.read(5)
                h, w = struct.unpack(">HH", d[1:5])
                return (w, h)
            fh.seek(n - 2, 1)


def check_picture(rep, rel, doc, records, repo_root):
    """Cross-record and file checks for one picture record (the schema covers required fields and shapes)."""
    for i, e in enumerate(doc.get("events") or []):
        if e in records and records[e][1] != "event":
            rep.err(rel, f"events/{i}: '{e}' is a {records[e][1]}, not an event")
        elif e not in records:
            rep.err(rel, f"events/{i}: unknown id '{e}'")
    d = doc.get("document")
    if d in records and records[d][1] != "document":
        rep.err(rel, f"document: '{d}' is a {records[d][1]}, not a document")
    cr = doc.get("creator") or {}
    if cr.get("ref") in records:
        ptype, pdoc = records[cr["ref"]][1], records[cr["ref"]][2]
        if ptype != "person":
            rep.err(rel, f"creator/ref: '{cr['ref']}' is a {ptype}, not a person")
        elif pdoc.get("public") is not True and (cr.get("name") or "").strip():
            rep.err(rel, "privacy: creator/name given for a person who is not public (use the ref only)")
    rights = doc.get("rights") or {}
    basis = rights.get("basis")
    is_video = doc.get("kind") == "video"
    if is_video and not doc.get("duration_seconds"):
        rep.err(rel, "a video record needs duration_seconds (and format, when known)")
    if not is_video and (doc.get("duration_seconds") or doc.get("format")):
        rep.err(rel, "duration_seconds and format belong to kind: video only")
    if not str(doc.get("credit") or "").strip():
        rep.err(rel, "picture needs a credit line (credit)")
    if doc.get("display") != "hosted":
        if doc.get("file"):
            rep.err(rel, "a link-only picture must not have a file (display: link shows a credited link, no copy)")
        return
    # hosted: the rights must allow a copy
    if basis == "public_domain":
        if rights.get("pd_reason") not in HOSTABLE_PD:
            rep.err(rel, f"rights/pd_reason '{rights.get('pd_reason')}' does not allow a hosted copy (allowed: "
                         f"{', '.join(sorted(HOSTABLE_PD))}); use display: link until an editor decides")
    elif basis == "open_licence":
        lic = str(rights.get("licence") or "")
        if not OPEN_LICENCE.match(lic):
            rep.err(rel, f"rights/licence '{lic}' is not an open licence that allows a hosted copy "
                         "(CC0, CC BY, CC BY-SA, Public Domain Mark; no NC or ND)")
        if not OPEN_LICENCE_URL.match(str(rights.get("licence_url") or "")):
            rep.err(rel, f"rights/licence_url '{rights.get('licence_url')}' is not a Creative Commons licence or "
                         "public-domain page for an allowed licence")
    elif basis == "commons_tag":
        # archive rule (17 Dec 2026): the Commons file page itself carries a PD or open-licence tag
        if not COMMONS_FILE_PAGE.match(str(rights.get("rights_page") or "")):
            rep.err(rel, "rights/rights_page: a commons_tag picture names its Wikimedia Commons file page "
                         "(https://commons.wikimedia.org/wiki/File:...)")
        tag = str(rights.get("commons_tag") or "").strip()
        if not COMMONS_TAG.match(tag) or COMMONS_TAG_BAD.search(tag):
            rep.err(rel, f"rights/commons_tag '{tag}' is not a public-domain or open-licence tag "
                         "(PD-..., CC0 / Cc-zero, CC BY, CC BY-SA; no NC or ND)")
        elif tag.lower() not in str(rights.get("statement") or "").lower():
            rep.err(rel, "rights/statement: quote the exact Commons tag in the statement")
    else:
        rep.err(rel, f"rights/basis '{basis}': a hosted picture must be public_domain, open_licence or commons_tag")
    if not rights.get("rights_page") and basis == "open_licence":
        rep.err(rel, "rights/rights_page: name the page whose licence statement was checked")
    f = doc.get("file") or {}
    p = f.get("path")
    if not p:
        rep.err(rel, "a hosted picture needs a file (path, width, height, bytes, sha256)")
        return
    full = os.path.join(repo_root, *p.split("/"))
    if not os.path.isfile(full):
        rep.err(rel, f"file/path: {p} does not exist")
        return
    import hashlib
    with open(full, "rb") as fh:
        data = fh.read()
    if f.get("bytes") != len(data):
        rep.err(rel, f"file/bytes: recorded {f.get('bytes')}, the file has {len(data)}")
    if is_video:
        pass  # videos have their own limits below
    elif len(data) > PICTURE_MAX_BYTES:
        rep.err(rel, f"file: {p} is {len(data) // 1000} KB; hosted pictures stay under {PICTURE_MAX_BYTES // 1000} KB")
    elif len(data) > PICTURE_WARN_BYTES:
        rep.warn(rel, f"file: {p} is {len(data) // 1000} KB; aim for about {PICTURE_WARN_BYTES // 1000} KB or less")
    if f.get("sha256") != hashlib.sha256(data).hexdigest():
        rep.err(rel, f"file/sha256 does not match {p}")
    if is_video:
        if not p.startswith(VIDEO_DIR + "/"):
            rep.err(rel, f"file/path: a hosted video lives under {VIDEO_DIR}/")
        if len(data) > VIDEO_MAX_BYTES:
            rep.err(rel, f"file: {p} is {len(data) // 1000} KB; hosted videos stay under {VIDEO_MAX_BYTES // 1000} KB")
        if (doc.get("duration_seconds") or 0) > VIDEO_MAX_SECONDS:
            rep.err(rel, f"duration_seconds: hosted videos are at most {VIDEO_MAX_SECONDS} s; link longer ones")
        if max(f.get("width") or 0, f.get("height") or 0) > VIDEO_MAX_PX:
            rep.err(rel, f"file: hosted videos are at most {VIDEO_MAX_PX} px on the long side")
        mp4, webm = data[4:8] == b"ftyp", data[:4] == b"\x1a\x45\xdf\xa3"
        if not (mp4 or webm) or (p.endswith(".mp4") and not mp4) or (p.endswith(".webm") and not webm):
            rep.err(rel, f"file: {p} is not a readable MP4 or WebM file of that extension")
        return
    if p.startswith(VIDEO_DIR + "/"):
        rep.err(rel, f"file/path: {VIDEO_DIR}/ is for kind: video only")
    size = image_size(full)
    if size is None:
        rep.err(rel, f"file: {p} is not a readable JPEG, PNG or WebP image")
    else:
        if (f.get("width"), f.get("height")) != size:
            rep.err(rel, f"file: recorded {f.get('width')}x{f.get('height')}, the image is {size[0]}x{size[1]}")
        if max(size) > PICTURE_MAX_PX:
            rep.err(rel, f"file: {p} is {size[0]}x{size[1]}; hosted pictures are at most {PICTURE_MAX_PX} px on the long side")


def hosted_picture_files(records):
    """Repo-relative paths (with os.sep) of the files hosted picture records point at."""
    out = set()
    for _rel, rtype, doc in records.values():
        if rtype == "picture" and doc.get("display") == "hosted":
            p = (doc.get("file") or {}).get("path")
            if isinstance(p, str):
                out.add(os.path.normpath(p))
    return out


def collect_files(data_root):
    files = []
    for dirpath, _dirs, fnames in os.walk(data_root):
        for fn in sorted(fnames):
            if fn.endswith((".yaml", ".yml")):
                files.append(os.path.join(dirpath, fn))
    return sorted(files)


# Titles and page notes that mark a document as one part of a larger work (checked only against read_in_full).
PART_TITLE = re.compile(r"\bchapter\b|\bch\.\s*\d|\bepisode\b|\bsegment\b|\bpassage\b|^\d+\.\s", re.I)
PART_PAGES = re.compile(r"\s*(?:ch\.|chapter\b)", re.I)


def media_lint(rep, scan_root, allowed=frozenset()):
    """allowed: repo-relative paths of hosted picture files (under media/pictures/); every other media file is an error."""
    pic_dir = os.path.normpath(PICTURE_DIR)
    for dirpath, dirs, fnames in os.walk(scan_root):
        dirs[:] = [d for d in dirs if d not in {".git", ".venv", "venv", "__pycache__", "node_modules"}]
        rel_dir = os.path.relpath(dirpath, scan_root)
        if rel_dir == os.path.join("build", "parquet") or rel_dir.startswith(os.path.join("build", "parquet") + os.sep):
            continue  # gitignored build output
        for fn in fnames:
            ext = os.path.splitext(fn)[1].lower()
            p = os.path.relpath(os.path.join(dirpath, fn), scan_root)
            if os.path.dirname(p) == os.path.normpath(VIDEO_DIR) and ext in (".mp4", ".webm"):
                if os.path.normpath(p) not in allowed:
                    rep.err(p, "video file is not the file of any hosted video record (data/pictures/): "
                               "remove it or add the record")
                continue
            if os.path.dirname(p) == pic_dir and ext in (".jpg", ".png", ".webp"):
                if os.path.normpath(p) not in allowed:
                    rep.err(p, "picture file is not the file of any hosted picture record (data/pictures/): "
                               "remove it or add the record")
                continue
            if ext in MEDIA_EXT:
                rep.err(p, f"media/binary file type {ext} must not be committed (store a pointer instead)")


def file_checks(rtype, raw, doc, validators):
    """Messages for one parsed record that need nothing from the other records: raw TLE data, then the schema."""
    msgs = []
    if TLE_LINE1.search(raw) or TLE_LINE2.search(raw):
        msgs.append("looks like raw two-line orbital element data; never commit raw TLEs")
    if isinstance(doc, dict):
        for e in sorted(validators[rtype].iter_errors(doc), key=lambda e: list(e.absolute_path)):
            msgs.append(f"schema: {fmt_path(e.absolute_path)}: {e.message[:300]}")
    return msgs


# ---- worker processes: the per-record checks that need no other record (parse, TLE, schema, privacy) and the
# tidy check run beside the main pass. Same code, same messages; the main process merges them in file order.
_W = {}


def _worker_init():
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import privacy
    _W["validators"] = build_validators()
    _W["privacy"] = privacy.Checker()


def _scan_chunk(items):
    """items: [(path, rel, rtype)] -> ({rel: file_checks messages}, {abspath: privacy messages})."""
    pre, priv = {}, {}
    for path, rel, rtype in items:
        if rtype is not None:
            with open(path, encoding="utf-8") as fh:
                raw = fh.read()
            try:
                doc = load_yaml_text(raw)
            except yaml.YAMLError:
                doc = None
            else:
                msgs = file_checks(rtype, raw, doc, _W["validators"])
                if msgs:
                    pre[rel] = msgs
        priv[priv_key(path)] = _W["privacy"].file(path, True)   # [] = scanned, nothing found
    return pre, priv


def priv_key(path):
    return os.path.normcase(os.path.abspath(path))


def _tidy_job(data_root, docs_root):
    sys.path.insert(0, os.path.join(REPO, "build"))
    import tidy
    return tidy.run(check=True, data_root=data_root, docs_root=docs_root)


def validate(data_root, scan_media=True, only=None, only_public=None, jobs=1):
    """only: None checks every record (the default). A set of paths relative to data_root checks just those
    records in full, after parsing all records for the id index the cross-record checks need (incremental mode).
    only_public: with only, the repo-relative public text files (docs ...) that privacy scans; None = all.
    jobs: worker processes for the per-record checks and the tidy check (results are the same as with 1)."""
    rep = Report()
    vocab = load_vocab()
    validators = build_validators()
    act = (lambda rel: True) if only is None else (lambda rel: rel in only)

    files = collect_files(data_root)
    own = os.path.abspath(data_root) == os.path.join(REPO, "data")
    pool = futs = tidy_fut = None
    priv_pre = None
    if jobs > 1 and len(files) >= 400:
        from concurrent.futures import ProcessPoolExecutor
        pool = ProcessPoolExecutor(jobs, initializer=_worker_init)
        if scan_media:
            tidy_fut = pool.submit(_tidy_job, data_root, os.path.join(REPO, "docs") if own else None)
        items = []
        for path in files:
            rel = os.path.relpath(path, data_root)
            if act(rel):
                items.append((path, rel, FOLDER_TYPES.get(rel.split(os.sep)[0])))
        n = max(20, min(400, len(items) // (jobs * 8) or 1))
        futs = [pool.submit(_scan_chunk, items[i:i + n]) for i in range(0, len(items), n)]

    pre = {}         # rel -> messages from file_checks (TLE, schema); they lead the file's message list
    records = {}     # id -> (path, type, doc)
    by_path = {}
    for path in files:
        rel = os.path.relpath(path, data_root)
        top = rel.split(os.sep)[0]
        rtype = FOLDER_TYPES.get(top)
        if rtype is None:
            if act(rel):
                rep.err(rel, f"unknown data folder '{top}'")
            continue
        with open(path, encoding="utf-8") as fh:
            raw = fh.read()
        try:
            doc = load_yaml_text(raw)
        except yaml.YAMLError as e:
            rep.err(rel, f"YAML parse error: {e}")
            continue
        here = act(rel)
        if here and pool is None:
            msgs = file_checks(rtype, raw, doc, validators)
            if msgs:
                pre[rel] = msgs
        if not isinstance(doc, dict):
            if here:
                rep.err(rel, "record must be a mapping")
            continue
        by_path[rel] = (rtype, doc)

        rid = doc.get("id")
        if not isinstance(rid, str):
            continue
        if here and doc.get("record_type") != rtype:
            rep.err(rel, f"record_type '{doc.get('record_type')}' does not match folder '{top}' ({rtype})")
        if rid in records and (here or act(records[rid][0])):
            rep.err(rel, f"duplicate id '{rid}' (also in {records[rid][0]})")
        records[rid] = (rel, rtype, doc)

        # file name matches id
        base = os.path.splitext(os.path.basename(rel))[0]
        expected = rid.replace(":", ".")
        pfx = SLUG_FILES.get(rtype)
        if not here:
            continue
        if pfx and base != rid[len(pfx):]:
            rep.err(rel, f"file name '{base}' should be '{rid[len(pfx):]}' (the id without '{pfx}')")
        elif rtype != "event" and not pfx and base != expected:
            rep.err(rel, f"file name '{base}' should be '{expected}'")
        if rtype == "report":
            parts = rel.split(os.sep)
            if len(parts) >= 3 and parts[1] != doc.get("source"):
                rep.err(rel, f"report is under reports/{parts[1]}/ but source is '{doc.get('source')}'")

    if pool is not None:
        priv_pre = {}
        for f in futs:
            p, q = f.result()
            pre.update(p)
            priv_pre.update(q)
    for rel, msgs in pre.items():
        rep.errors[rel][0:0] = msgs

    ids = set(records)

    for rel, (rtype, doc) in by_path.items():
        # Reference checks run for every record, even in incremental mode: a changed or removed id breaks the
        # records that point at it, and those files are not in the changed set.
        full_check = act(rel)
        W = list(walk(doc)) if full_check else walk(doc)   # one walk of the record, shared by the checks below
        # ---------------------------------------------------------- references
        for path, k, v in W:
            if k in REF_KEYS_SCALAR and isinstance(v, str):
                if v not in ids:
                    rep.err(rel, f"{fmt_path(path + (k,))}: unknown id '{v}'")
            elif k in REF_KEYS_LIST and isinstance(v, list):
                for x in v:
                    if isinstance(x, str) and x not in ids:
                        rep.err(rel, f"{fmt_path(path + (k,))}: unknown id '{x}'")
            elif k == "source" and isinstance(v, str):
                # report.source -> source datasheet; people[].source and scope.source -> any record
                if v not in ids:
                    rep.err(rel, f"{fmt_path(path + (k,))}: unknown id '{v}'")
                elif path == () and rtype in ("report", "collection") and records[v][1] != "source":
                    rep.err(rel, f"source '{v}' is not a source datasheet")
            elif k == "author" and isinstance(v, dict) and isinstance(v.get("ref"), str):
                pass  # covered by 'ref'
        if rtype in GROUPING_TYPES:
            for group, lst in (doc.get("members") or {}).items():
                for x in lst or []:
                    if x not in ids:
                        rep.err(rel, f"members/{group}: unknown id '{x}'")
                    elif records[x][1] != MEMBER_TYPES[group]:
                        rep.err(rel, f"members/{group}: '{x}' is a {records[x][1]}, not a {MEMBER_TYPES[group]}")
        if rtype == "collection":
            rel_ids = [r.get("id") for r in doc.get("releases") or []]
            for x in sorted({x for x in rel_ids if rel_ids.count(x) > 1}):
                rep.err(rel, f"releases: id '{x}' is used more than once")
            cf_ids = {c.get("id") for c in doc.get("conflicts") or []}
            for r in doc.get("releases") or []:
                for x in r.get("coverage") or []:
                    if x not in ids:
                        rep.err(rel, f"releases/{r.get('id')}/coverage: unknown id '{x}'")
                for x in r.get("conflicts") or []:
                    if x not in cf_ids:
                        rep.err(rel, f"releases/{r.get('id')}/conflicts: '{x}' is not one of this collection's conflicts")
            rs = doc.get("release_status") or {}
            if rs.get("state") == "ongoing":
                try:
                    age = (datetime.date.today() - datetime.date.fromisoformat(str(rs.get("as_of"))[:10])).days
                except ValueError:
                    age = None
                if age is not None and age > 31:
                    rep.warn(rel, f"release_status: ongoing, last checked {rs.get('as_of')} ({age} days ago): check the "
                                  "publisher for new releases and update releases + release_status.as_of")
        if rtype in ("claim", "topic"):
            check_claim_topic(rep, rel, rtype, doc, records)
        if rtype == "analysis":
            col = (doc.get("scope") or {}).get("collection")
            if col in records and records[col][1] != "collection":
                rep.err(rel, f"scope/collection: '{col}' is a {records[col][1]}, not a collection")
        if not full_check:
            continue

        # ---------------------------------------------------------- conflicts carry candidates
        for path, k, v in W:
            if k == "status" and v == "conflicting":
                parent = doc
                for p in path:
                    parent = parent[p]
                cands = parent.get("candidates") if isinstance(parent, dict) else None
                if not isinstance(cands, list) or len(cands) < 2:
                    rep.err(rel, f"{fmt_path(path)}: status conflicting needs >= 2 candidates")

        # ---------------------------------------------------------- verification vs document availability
        for path, k, v in W:
            if isinstance(v, dict) and isinstance(v.get("ref"), str) and "verification" in v:
                target = records.get(v["ref"])
                if target and target[1] == "document":
                    st = target[2].get("availability", {}).get("status")
                    ver = v["verification"]
                    if ver in READ_STATUSES and st in UNREAD_STATUSES:
                        rep.err(rel, f"{fmt_path(path + (k,))}: verification '{ver}' but {v['ref']} is '{st}' (not read)")
                    if ver in READ_STATUSES and st == "secondary_only":
                        rep.err(rel, f"{fmt_path(path + (k,))}: verification '{ver}' but {v['ref']} is secondary_only")
                    if ver == "verified" and st == "verified_ocr":
                        rep.warn(rel, f"{fmt_path(path + (k,))}: 'verified' claimed on an OCR-only document {v['ref']}")

        # ---------------------------------------------------------- partly-read documents: nothing is inherited
        # A citation that has room for its own verification must set it, and a "read" one must say where in the work.
        for here, v in walk_dicts(doc):
            if not isinstance(v.get("ref"), str):
                continue
            target = records.get(v["ref"])
            if not target or target[1] != "document":
                continue
            av = target[2].get("availability") or {}
            if not av.get("pages_read"):
                continue
            if "strength" in v:
                if v["strength"] == "verified_primary" and av.get("status") == "verified_ocr":
                    rep.err(rel, f"{fmt_path(here)}: 'verified_primary' on {v['ref']}, which was not read on page images only")
                continue
            if rtype == "report" and here == ("location",):
                continue  # report location has no verification field; the page shows the document's partial read
            if "evidence" in here or "origin" in v or "pages" in v:
                ver = v.get("verification")
                if ver is None:
                    rep.err(rel, f"{fmt_path(here)}: {v['ref']} was read only in part: this citation needs its own "
                                 "verification (what was actually read for it)")
                elif ver in READ_STATUSES and not v.get("pages"):
                    rep.err(rel, f"{fmt_path(here)}: verification '{ver}' on the partly-read {v['ref']} needs pages")

        # ---------------------------------------------------------- vocabulary
        if rtype == "report":
            feats = doc.get("features") or {}
            for name, key in (("shape", "shape"), ("motion", "motion"), ("sound", "sound")):
                for i, item in enumerate(feats.get(name) or []):
                    t = item.get("term")
                    if t is not None and t not in vocab[key]:
                        rep.err(rel, f"features/{name}/{i}: term '{t}' not in schema/vocab/{key}.yaml")
            for i, item in enumerate(feats.get("light") or []):
                c, b = item.get("color"), item.get("behavior")
                if c is not None and c not in vocab["light_colors"]:
                    rep.err(rel, f"features/light/{i}: color '{c}' not in light.yaml colors")
                if b is not None and b not in vocab["light_behaviors"]:
                    rep.err(rel, f"features/light/{i}: behavior '{b}' not in light.yaml behaviors")
            if doc.get("source") == "document" and "source_ref" not in doc:
                rep.warn(rel, "document-sourced report has no source_ref (source document not yet identified)")
        if rtype == "event" and "category" in doc and doc["category"] not in vocab["category"]:
            rep.err(rel, f"event category '{doc['category']}' not in schema/vocab/category.yaml")
        if rtype == "event":
            check_event_kinds(rep, rel, doc, records, vocab)
            check_fact_box(rep, rel, doc, records, vocab)
        if rtype == "picture":
            check_picture(rep, rel, doc, records, REPO)
        if rtype == "document":
            if "medium" in doc and doc["medium"] not in vocab["medium"]:
                rep.err(rel, f"medium '{doc['medium']}' not in schema/vocab/medium.yaml")
            if doc.get("kind") == "film" and "medium" not in doc:
                rep.warn(rel, "film document has no medium (documentary, tv, online_video, recording ...): "
                              "set one so the Books and media section files it")
            dp = (doc.get("availability") or {}).get("depth")
            if dp and (doc.get("availability") or {}).get("status") not in ("verified", "verified_ocr"):
                rep.err(rel, f"availability/depth '{dp}' on a document that was not read (status is not verified / verified_ocr)")
            pr = (doc.get("availability") or {}).get("pages_read")
            if pr and dp != "pages_checked":
                rep.err(rel, "availability/pages_read needs depth: pages_checked")
            if dp == "pages_checked" and not pr and (doc.get("kind") == "book" or doc.get("medium") == "book"):
                rep.err(rel, "availability: a partly-read book (depth: pages_checked) must list pages_read")
            part = doc.get("part_of")
            if isinstance(part, dict) and part.get("document"):
                parent = records.get(part["document"])
                if part["document"] == doc.get("id") or (parent and parent[1] != "document"):
                    rep.err(rel, f"part_of/document: '{part['document']}' must be another document")
            if dp == "read_in_full" and not part and (PART_TITLE.search(str(doc.get("title") or ""))
                                                      or PART_PAGES.match(str(doc.get("pages") or ""))):
                rep.err(rel, "availability/depth read_in_full on what looks like a chapter, passage, episode or segment: "
                             "set part_of (unit, title) so it is not listed as the whole work")
        if rtype == "link" and doc.get("type") not in vocab["link_types"]:
            rep.err(rel, f"link type '{doc.get('type')}' not in link_types.yaml")
        if rtype == "analysis":
            if doc.get("kind") not in vocab["analysis_kinds"]:
                rep.err(rel, f"analysis kind '{doc.get('kind')}' not in analysis_terms.yaml")
            if not doc.get("author") or doc.get("method") in (None, ""):
                rep.err(rel, "analysis needs an author and a method (neutrality rule)")
            author = doc.get("author") or {}
            own = author.get("type") == "model" or str(author.get("name", "")).lower() == "xenograph"
            if own and not any(p.get("bearing") == "complicates" for p in doc.get("points") or []):
                # Third-party analyses are encoded as their authors wrote them; the guard binds our own.
                rep.err(rel, "Xenograph-authored analysis must record what complicates its hypothesis (bearing: complicates)")
        for path, k, v in W:
            if k == "precision" and isinstance(v, str) and "location" not in path and v not in vocab["precision"]:
                rep.err(rel, f"{fmt_path(path + (k,))}: precision '{v}' not in precision.yaml")

        # ---------------------------------------------------------- neutrality lint
        for path, k, v in W:
            if isinstance(k, str) and k.lower() in BANNED_KEYS:
                rep.err(rel, f"{fmt_path(path + (k,))}: verdict-like field '{k}' is not allowed")
        exempt_doc_title = dict(doc)
        if rtype in ("document", "collection"):     # titles as written by the author / publisher
            exempt_doc_title.pop("title", None)
        if rtype == "topic":                        # a pointer's label is the outside work's own title
            exempt_doc_title["background"] = [{k: v for k, v in b.items() if k != "label"}
                                              for b in doc.get("background") or [] if isinstance(b, dict)]
        for key, s in strings_for_lint(exempt_doc_title):
            if not BANNED_ALL_ANY.search(s):
                continue
            for rx in BANNED_ALL_RX:
                m = rx.search(s)
                if m:
                    rep.err(rel, f"neutrality: banned word '{m.group(0)}' in '{key}': {s[:80]!r}")
        if rtype in ("claim", "topic"):
            texts = [("statement", doc.get("statement") or ""), ("summary", doc.get("summary") or "")]
            texts += [(f"sections/{i}/text", x.get("text") or "") for i, x in enumerate(doc.get("sections") or [])]
            for key, s in texts:
                s = QUOTED.sub(" ", ID_TOKEN.sub(" ", s))
                for rx in BANNED_CLAIM_RX if BANNED_CLAIM_ANY.search(s) else ():
                    m = rx.search(s)
                    if m:
                        rep.err(rel, f"neutrality: verdict wording '{m.group(0)}' not allowed in {rtype} {key} "
                                     f"(attribute it in status_notes or an analysis instead): {s[:80]!r}")
        if rtype == "report":
            texts = [("summary", doc.get("summary") or "")]
            texts += [("details.text", d.get("text", "")) for d in doc.get("details") or []]
            for key, s in texts:
                for rx in BANNED_REPORT_RX if BANNED_REPORT_ANY.search(s) else ():
                    m = rx.search(s)
                    if m:
                        rep.err(rel, f"neutrality: '{m.group(0)}' not allowed in report {key}: {s[:80]!r}")
        for path, k, v in W:
            if k == "as_written" and isinstance(v, str) and len(v.split()) > WARN_QUOTE_WORDS:
                rep.warn(rel, f"{fmt_path(path + (k,))}: as_written is {len(v.split())} words (keep quotes under ~{WARN_QUOTE_WORDS})")

        # ---------------------------------------------------------- privacy lint
        if rtype == "person":
            if doc.get("public") is False:
                for f in NAME_FIELDS:
                    if f in doc:
                        rep.err(rel, f"privacy: non-public person has name field '{f}'")
            if doc.get("minor") is True and doc.get("public") is not False:
                rep.err(rel, "privacy: a minor must never be public")
            if doc.get("public") is True and not doc.get("basis"):
                rep.err(rel, "privacy: public person needs a stated basis")

    # response_stance keys must be analyses this one responds_to
    for rel, (rtype, doc) in by_path.items():
        if rtype == "analysis" and act(rel):
            extra = set(doc.get("response_stance") or {}) - set(doc.get("responds_to") or [])
            if extra:
                rep.err(rel, f"response_stance names analyses not in responds_to: {', '.join(sorted(extra))}")

    # explanation families: an analysis's family is defined on an event that lists the analysis as a member
    families_for = defaultdict(set)    # analysis id -> family ids defined on the events that list it
    for rel, (rtype, doc) in by_path.items():
        if rtype == "event":
            here = {f.get("id") for f in doc.get("explanation_families") or []}
            for a in (doc.get("members") or {}).get("analyses") or []:
                families_for[a].update(here)
    for rel, (rtype, doc) in by_path.items():
        if rtype == "analysis" and doc.get("family") is not None and act(rel):
            if doc["family"] not in families_for.get(doc.get("id"), set()):
                rep.err(rel, f"family '{doc['family']}' is not in the explanation_families of any event that lists "
                             f"{doc.get('id')} in members.analyses")

    # orphans: every record should belong to an event or a collection (nothing stands alone)
    in_group = set()
    topic_members = defaultdict(set)   # claim id -> topics that list it
    for rel, (rtype, doc) in by_path.items():
        if rtype in GROUPING_TYPES:
            for lst in (doc.get("members") or {}).values():
                in_group.update(lst or [])
        if rtype == "topic":
            for c in (doc.get("members") or {}).get("claims") or []:
                topic_members[c].add(doc.get("id"))
        if rtype == "claim":   # analyses for, against or about a claim belong to it
            for key in ("proponents", "critics", "other_analyses"):
                in_group.update(doc.get(key) or [])
    for rel, (rtype, doc) in sorted(by_path.items()):
        if not act(rel):
            continue
        # pictures name their events themselves (events, required); the event page gathers them
        if rtype not in ("event", "source", "collection", "claim", "topic", "picture") and doc.get("id") \
                and doc["id"] not in in_group:
            rep.warn(rel, f"{doc['id']} is not a member of any event; add it to the event's members")
    # claims and topics: a claim belongs to at least one topic, and the claim/topic link goes both ways
    for rel, (rtype, doc) in sorted(by_path.items()):
        if not act(rel):
            continue
        if rtype == "claim":
            listed_in, says = topic_members.get(doc.get("id"), set()), set(doc.get("topics") or [])
            if not listed_in and not says:
                rep.warn(rel, f"{doc.get('id')} is not in any topic (add it to a topic's members.claims and to its own topics)")
            for t in sorted(says - listed_in):
                if t in records:
                    rep.warn(rel, f"names topic {t}, but {t} does not list it in members.claims")
            for t in sorted(listed_in - says):
                rep.warn(rel, f"{t} lists it in members.claims, but its own topics field does not name {t}")
        if rtype == "topic" and not any(lst for lst in (doc.get("members") or {}).values()):
            rep.warn(rel, f"{doc.get('id')} has no members yet")

    # collections: member documents that none of the collection's own events lists (soft: a collection may
    # hold files that no event covers yet)
    for rel, (rtype, doc) in sorted(by_path.items()):
        if rtype != "collection" or not act(rel):
            continue
        mem = doc.get("members") or {}
        in_its_events = set()
        for e in mem.get("events") or []:
            if e in records and records[e][1] == "event":
                in_its_events.update((records[e][2].get("members") or {}).get("documents") or [])
        loose = [d for d in mem.get("documents") or [] if d not in in_its_events]
        if loose:
            rep.warn(rel, f"{len(loose)} member document(s) not in the members of any event this collection lists: "
                          f"{', '.join(loose[:8])}{' ...' if len(loose) > 8 else ''}")

    # likely duplicate documents: same title (letters and digits only), same publication, compatible dates
    seen_docs = {}
    for rel, (rtype, doc) in sorted(by_path.items()):
        if rtype != "document" or not doc.get("title"):
            continue
        key = (re.sub(r"[^a-z0-9]", "", str(doc["title"]).lower()), str(doc.get("publication") or ""))
        d = str(doc.get("date") if not isinstance(doc.get("date"), dict) else doc["date"].get("value") or "")
        # Only titles of 12+ characters can match (the shorter of the two must have 12), so shorter ones are
        # neither compared nor remembered; the order of the candidates is unchanged.
        same = [x for t, lst in seen_docs.items() if len(key[0]) >= 12 and (t in key[0] or key[0] in t)
                for x in lst]
        for orel, od, oid in same:
            if (not od or not d or od.startswith(d) or d.startswith(od)) and \
                    (key[1] == by_path[orel][1].get("publication", "") or not key[1] or not by_path[orel][1].get("publication")):
                if act(rel) or act(orel):
                    rep.warn(rel, f"looks like a duplicate of {oid} (same title, compatible date); merge them or make the titles distinct")
        if len(key[0]) >= 12:
            seen_docs.setdefault(key[0], []).append((rel, d, doc.get("id")))

    # people referenced from reports must exist and be person records
    for rel, (rtype, doc) in by_path.items():
        if rtype == "report" and act(rel):
            for i, p in enumerate((doc.get("witnesses") or {}).get("people") or []):
                r = p.get("ref")
                if r in records and records[r][1] != "person":
                    rep.err(rel, f"witnesses/people/{i}: '{r}' is not a person record")

    # vocabulary self-check
    raw = vocab["_raw"]
    for fname, content in raw.items():
        for section, terms in content.items():
            if isinstance(terms, list):
                for t in terms:
                    if isinstance(t, dict) and str(t.get("id", "")).lower() in FORBIDDEN_TERMS:
                        rep.err(f"schema/vocab/{fname}.yaml", f"forbidden vocabulary term '{t['id']}'")

    # ---------------------------------------------------------- private details (records; with the repo scan, docs too)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import privacy
    priv_only = None if only is None else {os.path.abspath(os.path.join(data_root, r)) for r in only}
    for f, msgs in privacy.run(data_root, repo_files=scan_media, only=priv_only, only_public=only_public,
                               precomputed=priv_pre).items():
        for m in msgs:
            rep.err(f, m)

    if scan_media:
        if own:
            allowed = hosted_picture_files(records)
        else:   # another data root (templates): the repo's media files belong to the repo's own picture records
            pic_root = os.path.join(REPO, "data", "pictures")
            allowed = hosted_picture_files({p: (p, "picture", load_yaml(p)) for p in collect_files(pic_root)}
                                           if os.path.isdir(pic_root) else {})
        media_lint(rep, REPO, allowed)
        # ---------------------------------------------------------- tidiness (timeline order, write-up counts, dead IDs)
        if tidy_fut is not None:
            tidy_res = tidy_fut.result()
        else:
            sys.path.insert(0, os.path.join(REPO, "build"))
            import tidy
            tidy_res = tidy.run(check=True, data_root=data_root, docs_root=os.path.join(REPO, "docs") if own else None)
        for f, msgs in tidy_res.items():
            for m in msgs:
                rep.err(f, f"tidy: {m}" + ("" if "don't exist" in m else " (run: python build/tidy.py)"))
    if pool is not None:
        pool.shutdown()

    return rep, records, by_path


def changed_files(ref):
    """Repo-relative '/' paths that differ from git `ref` (working tree vs ref) plus untracked files; deleted ones left out."""
    import subprocess

    def git(*a):
        r = subprocess.run(["git", "-c", "core.quotepath=off", *a], cwd=REPO, capture_output=True, text=True,
                           encoding="utf-8")
        if r.returncode:
            sys.exit(f"git {' '.join(a)} failed: {r.stderr.strip()}")
        return [x for x in r.stdout.split("\n") if x]

    return sorted(set(git("diff", "--name-only", "--diff-filter=d", ref, "--"))
                  | set(git("ls-files", "--others", "--exclude-standard")))


def split_paths(paths, data_root):
    """(set of data-record paths relative to data_root, set of other repo-relative '/' paths)."""
    only, other = set(), set()
    for p in paths:
        ap_ = os.path.abspath(p if os.path.isabs(p) else os.path.join(REPO, p))
        if not os.path.isfile(ap_):
            continue
        rel = os.path.relpath(ap_, data_root)
        if not rel.startswith("..") and ap_.endswith((".yaml", ".yml")):
            only.add(rel)
        else:
            other.add(os.path.relpath(ap_, REPO).replace(os.sep, "/"))
    return only, other


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=os.path.join(REPO, "data"), help="data root (default: data/)")
    ap.add_argument("--expect-errors", action="store_true",
                    help="succeed only if every file under --data produces at least one error (for bad fixtures)")
    ap.add_argument("-q", "--quiet", action="store_true", help="do not print warnings")
    ap.add_argument("--changed-since", metavar="REF",
                    help="incremental: check in full only the files that differ from git REF (committed, staged, "
                         "unstaged or untracked), e.g. origin/main; every record is still parsed for the id index")
    ap.add_argument("--files", nargs="+", metavar="PATH",
                    help="incremental: check in full only these files (paths relative to the repo or absolute)")
    ap.add_argument("-j", "--jobs", type=int, default=0, metavar="N",
                    help="worker processes for the per-record checks and the tidy check (default: one per CPU, at "
                         "most 8; 1 = single process). The output is the same either way")
    args = ap.parse_args()
    jobs = args.jobs if args.jobs > 0 else min(os.cpu_count() or 1, 8)

    data_root = os.path.abspath(args.data)
    only = only_public = None
    if args.changed_since or args.files:
        if args.expect_errors:
            ap.error("--expect-errors checks every fixture; it cannot be combined with --changed-since / --files")
        paths = args.files or changed_files(args.changed_since)
        only, only_public = split_paths(paths, data_root)
        print(f"incremental: {len(only)} data file(s) and {len(only_public)} other file(s) checked in full; "
              "all records parsed for the cross-reference index")
    rep, records, by_path = validate(data_root, scan_media=not args.expect_errors, only=only, only_public=only_public,
                                        jobs=jobs)

    n_err = sum(len(v) for v in rep.errors.values())
    n_warn = sum(len(v) for v in rep.warnings.values())

    for path in sorted(rep.errors):
        for m in rep.errors[path]:
            print(f"ERROR   {path}: {m}")
    if not args.quiet:
        for path in sorted(rep.warnings):
            for m in rep.warnings[path]:
                print(f"warning {path}: {m}")

    counts = defaultdict(int, {"collection": 0, "claim": 0, "topic": 0})   # listed even before the first one exists
    for _rel, (t, _d) in by_path.items():
        counts[t] += 1
    summary = ", ".join(f"{counts[t]} {t}" for t in sorted(counts))
    if only is None:
        print(f"\n{len(by_path)} files checked ({summary}); {n_err} errors, {n_warn} warnings")
    else:
        n_chk = sum(1 for p in by_path if p in only)
        print(f"\n{n_chk} of {len(by_path)} files checked in full ({summary} indexed); {n_err} errors, {n_warn} warnings")

    if args.expect_errors:
        clean = [p for p in by_path if p not in rep.errors]
        unparsed = [p for p in rep.errors if p not in by_path]
        if clean:
            for p in clean:
                print(f"FIXTURE PASSED UNEXPECTEDLY: {p}")
            return 1
        print(f"all {len(by_path) + len(unparsed)} bad fixtures were rejected, as expected")
        return 0
    return 1 if n_err else 0


if __name__ == "__main__":
    sys.exit(main())
