"""The Books and media section: books, films, broadcasts, videos and podcasts the archive has used, generated from
the document records. Shared by build/tidy.py (the block in docs/books-and-media.md) and site/build_site.py (/media/
and /data/media.json), so the two always agree.

Which documents: every document with a `medium` (schema/vocab/medium.yaml) whose term has a section, plus every
`kind: book` document without one (counted as `book`). Medium `recording` (footage, official recordings) is evidence,
not a media work, and is left out; it is only counted.

Depth, per document:
  read_in_full     verified / verified_ocr and availability.depth: read_in_full, on a whole work
  part_read_in_full  the same on a document with `part_of` (chapter, section, volume, episode, segment): that part
                   was read in full, not the whole work
  pages_checked    verified / verified_ocr otherwise: some pages, chapters or parts were read
  pointer_only     located: we know where it is, nothing read
  second_hand      secondary_only: known only from what other sources say about it
  not_located      known_unlocated / sought

Write-ups: a markdown file in docs/sources/ that carries the line
  <!-- xenograph:source doc-<id> -->
is that document's write-up (a full read or analysis); its row links to it. One file may name several documents.

Cited in: events that hold the document (members) or hold a record that cites it, then topics, claims and
collections that hold or cite it.

Parts: a row whose `part_of.document` is also listed is placed under that parent.
"""
from __future__ import annotations

import glob
import os
import re

import yaml

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPTHS = [("read_in_full", "Whole work in full"), ("part_read_in_full", "One part in full"),
          ("pages_checked", "Pages or parts checked"),
          ("pointer_only", "Pointer only"), ("second_hand", "Known second-hand"), ("not_located", "Not located")]
DEPTH_LABEL = dict(DEPTHS)
TEXT_RE = re.compile(r"transcript|transcription|captions|\btext\b", re.I)
WATCHED_RE = re.compile(r"(?<!not )\bwatched\b", re.I)
HEARD_RE = re.compile(r"(?<!not )\b(?:heard|listened)\b", re.I)
SOURCE_MARK = re.compile(r"<!--\s*xenograph:source\s+(doc-[a-z0-9][a-z0-9-]*)\s*-->")


def load_medium_vocab(repo=REPO):
    with open(os.path.join(repo, "schema", "vocab", "medium.yaml"), encoding="utf-8") as fh:
        v = yaml.safe_load(fh)
    return v.get("sections") or [], {t["id"]: t for t in v.get("terms") or []}


def find_writeups(docs_root):
    """{document id: repo-relative path of its write-up in docs/sources/}."""
    out = {}
    if not docs_root:
        return out
    for p in sorted(glob.glob(os.path.join(docs_root, "sources", "*.md"))):
        if os.path.basename(p).lower() == "readme.md":
            continue
        with open(p, encoding="utf-8") as fh:
            for m in SOURCE_MARK.finditer(fh.read()):
                out.setdefault(m.group(1), os.path.relpath(p, REPO).replace(os.sep, "/"))
    return out


def medium_of(doc):
    return doc.get("medium") or ("book" if doc.get("kind") == "book" else None)


def depth_of(doc):
    av = doc.get("availability") or {}
    st = av.get("status")
    if st in ("verified", "verified_ocr"):
        if av.get("depth") == "read_in_full":
            return "part_read_in_full" if doc.get("part_of") else "read_in_full"
        return "pages_checked"
    return {"located": "pointer_only", "secondary_only": "second_hand"}.get(st, "not_located")


def depth_label(doc, section):
    """The row's wording: by medium (read / watched / listened / transcript read) and, for a part, what it is part of."""
    depth = depth_of(doc)
    if depth not in ("read_in_full", "part_read_in_full"):
        return DEPTH_LABEL[depth]
    notes = str((doc.get("availability") or {}).get("notes") or "")
    if section == "books":
        verb = "read"
    elif doc.get("kind") == "transcription" or TEXT_RE.search(notes):
        verb = "transcript read"
    elif WATCHED_RE.search(notes):
        verb = "watched"
    elif HEARD_RE.search(notes):
        verb = "listened to"
    else:
        verb = "read, watched or heard"
    part = doc.get("part_of")
    if not part:
        return f"{verb} in full".capitalize()
    unit = part["unit"]
    whole = {"episode": "series", "segment": "programme", "volume": "set"}.get(unit) or (
        "dissertation" if "dissertation" in part["title"].lower() else "book" if section == "books" else "work")
    return f"{unit.capitalize()} {verb} in full (not the whole {whole})"


def part_note(part):
    """'Chapter of <parent work>', for the title cell."""
    return f"{part['unit'].capitalize()} of {part['title']}" if part else ""


def year_of(doc):
    d = doc.get("date")
    if isinstance(d, dict):
        d = d.get("value") or d.get("as_written")
    m = re.match(r"^(\d{4})", str(d or ""))
    return m.group(1) if m else ""


def person_name(p):
    if p.get("public") is True and p.get("display") and not p.get("minor"):
        return p["display"]
    return p.get("label") or p["id"]


def maker_of(doc, recs):
    a = doc.get("author") or {}
    if a.get("name"):
        return str(a["name"])
    if a.get("ref") in recs:
        return person_name(recs[a["ref"]])
    return a.get("ref") or "not stated"


def _strings(o):
    if isinstance(o, dict):
        for k, v in o.items():
            if k not in ("id", "_path"):
                yield from _strings(v)
    elif isinstance(o, list):
        for v in o:
            yield from _strings(v)
    elif isinstance(o, str):
        yield o


def cited_in(recs, wanted):
    """{document id: {"event": [...], "topic": [...], "claim": [...], "collection": [...]}} for the documents in `wanted`."""
    out = {d: {"event": [], "topic": [], "claim": [], "collection": []} for d in wanted}
    citers = {}   # record id -> media document ids it mentions anywhere
    for rid, r in recs.items():
        hits = {s for s in _strings(r) if s in out and s != rid}
        if hits:
            citers[rid] = hits
    for rid, r in sorted(recs.items()):
        t = r.get("record_type")
        if t not in ("event", "topic", "claim", "collection"):
            continue
        hits = set(citers.get(rid, ()))
        if t == "event":
            for lst in (r.get("members") or {}).values():
                for m in lst or []:
                    hits |= citers.get(m, set())
        for d in hits:
            out[d][t].append(rid)
    return out


def rows(recs, docs_root=None, repo=REPO):
    """recs: {id: record}. Returns (sections, rows, excluded_recordings): rows are dicts, sorted by section, year, title."""
    sections, terms = load_medium_vocab(repo)
    wu = find_writeups(docs_root)
    docs = [r for r in recs.values() if r.get("record_type") == "document"]
    picked, recordings = [], 0
    for d in docs:
        m = medium_of(d)
        if m is None:
            continue
        sec = (terms.get(m) or {}).get("section")
        if not sec:
            recordings += m == "recording"
            continue
        picked.append((d, m, sec))
    cites = cited_in(recs, {d["id"] for d, _m, _s in picked})
    order = {s["id"]: i for i, s in enumerate(sections)}
    out = []
    for d, m, sec in picked:
        out.append({"id": d["id"], "title": d.get("title") or d["id"], "maker": maker_of(d, recs), "year": year_of(d),
                    "medium": m, "medium_label": (terms.get(m) or {}).get("label") or m, "section": sec,
                    "depth": depth_of(d), "depth_label": depth_label(d, sec), "part_of": d.get("part_of"), "availability": (d.get("availability") or {}).get("status"),
                    "access": (d.get("availability") or {}).get("access"), "url": d.get("url"),
                    "events": cites[d["id"]]["event"], "topics": cites[d["id"]]["topic"],
                    "claims": cites[d["id"]]["claim"], "collections": cites[d["id"]]["collection"], "write_up": wu.get(d["id"]), "path": d.get("_path")})
    out.sort(key=lambda r: (order.get(r["section"], 99), r["year"] or "9999", r["title"].lower(), r["id"]))
    return sections, group_parts(out), recordings


def group_parts(rows_):
    """Move each part whose parent document is listed in the same section to just after that parent."""
    section = {r["id"]: r["section"] for r in rows_}
    kids = {}
    for r in rows_:
        parent = (r["part_of"] or {}).get("document")
        r["under"] = parent if parent and section.get(parent) == r["section"] else None
        if r["under"]:
            kids.setdefault(parent, []).append(r)
    out = []
    for r in rows_:
        if not r["under"]:
            out.append(r)
            out.extend(kids.get(r["id"], ()))
    return out


# ---------------------------------------------------------------- markdown (docs/books-and-media.md)
def _cell(s):
    return " ".join(str(s).split()).replace("|", "\\|")


def _rec_md(rid, recs, base="docs"):
    r = recs.get(rid) or {}
    title = re.sub(r",\s*\w+ \d{4}\s*$", "", str(r.get("title") or rid))
    wu = r.get("write_up")
    if wu and os.path.exists(os.path.join(REPO, wu)):
        return f"[{_cell(title)}]({os.path.relpath(os.path.join(REPO, wu), os.path.join(REPO, base)).replace(os.sep, '/')})"
    return f"{_cell(title)} (`{rid}`)"


def markdown_block(recs, docs_root):
    sections, rs, recordings = rows(recs, docs_root)
    lines = []
    # summary table: rows = sections, columns = depths
    head = "| Section | " + " | ".join(lbl for _k, lbl in DEPTHS) + " | Total |"
    lines += [head, "|---" * (len(DEPTHS) + 2) + "|"]
    for s in sections:
        sr = [r for r in rs if r["section"] == s["id"]]
        lines.append(f"| [{s['label']}](#{_anchor(s['label'])}) | " + " | ".join(
            str(sum(1 for r in sr if r["depth"] == k)) for k, _l in DEPTHS) + f" | {len(sr)} |")
    lines.append("| **All** | " + " | ".join(str(sum(1 for r in rs if r["depth"] == k)) for k, _l in DEPTHS)
                 + f" | **{len(rs)}** |")
    lines.append("")
    lines.append(f"Not listed: {recordings} footage and recording documents (medium `recording`: sensor video, "
                 "amateur film, official recordings of hearings). They are evidence, listed on their events.")
    lines.append("")
    for s in sections:
        sr = [r for r in rs if r["section"] == s["id"]]
        lines.append(f"## {s['label']}\n")
        if not sr:
            lines.append("None yet.\n")
            continue
        many = len({r["medium"] for r in sr}) > 1
        lines.append("| Title | Author or maker | Year | " + ("Medium | " if many else "") + "Depth | Cited in | Write-up |")
        lines.append("|---|---|---|" + ("---|" if many else "") + "---|---|---|")
        for r in sr:
            cited = [_rec_md(e, recs) for e in r["events"]] + [_rec_md(t, recs) for t in r["topics"]] + \
                    [_rec_md(c, recs) for c in r["claims"] + r["collections"]]
            wu = f"[write-up]({os.path.relpath(os.path.join(REPO, r['write_up']), os.path.join(REPO, 'docs')).replace(os.sep, '/')})" \
                if r["write_up"] else ""
            part = f"<br>{_cell(part_note(r['part_of']))}" if r["part_of"] else ""
            lines.append(f"| {'↳ ' if r['under'] else ''}*{_cell(r['title'])}* (`{r['id']}`){part} | {_cell(r['maker'])} | {r['year'] or 'n.d.'} | "
                         + (f"{r['medium_label']} | " if many else "")
                         + f"{r['depth_label']} | {'; '.join(cited) or '-'} | {wu} |")
        lines.append("")
    return "\n".join(lines) + "_Generated from the records by `python build/tidy.py`; do not edit by hand._\n"


def _anchor(label):
    """GitHub-style heading anchor."""
    a = re.sub(r"[^\w\- ]", "", label.lower()).strip().replace(" ", "-")
    return a
