#!/usr/bin/env python3
"""Keep events, collections and their write-ups tidy. Safe to run any time; it only rewrites what is out of date.

  python build/tidy.py           fix: sort each event's and collection's timeline by date, fill a missing timeline
                                 `start` from its `when` text, and regenerate the counts block in every write-up
  python build/tidy.py --check   report what --fix would change, plus dead record IDs in docs (exit 1 if any)

Both modes also report private details in data/ and docs/ (local paths, machine names, the people behind the
project, workflow words: PRIVATE_RE). Those are never rewritten automatically.

validate/validate.py runs the same checks, so a commit that skips tidy fails validation.

Counts block: put these two lines in an event write-up (docs/events/*.md); tidy fills in between them.
  <!-- xenograph:counts evt-dexter-hillsdale-1966 -->
  <!-- /xenograph:counts -->
  A collection write-up can also hold <!-- xenograph:releases col-<slug> --> ... <!-- /xenograph:releases -->:
  one section per release plus a 'Next release' section, regenerated from the record.
A collection write-up (docs/collections/*.md) takes the same block with the collection's id (col-...), and a topic
write-up (docs/topics/*.md) with the topic's id (top-...). Topic timelines are sorted like event timelines.
Counts blocks naming a stub event (record_status: stub) are left as they are.

Books and media: docs/books-and-media.md holds <!-- xenograph:media --> ... <!-- /xenograph:media -->; tidy fills it
with every book, film, broadcast, video and podcast document, by section and depth (build/media.py).
"""
import argparse, glob, os, re, sys
from collections import Counter

import yaml

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GROUP_TYPES = ("event", "collection", "topic")   # records with a timeline, conflicts, open questions and a write-up
ID_TYPES = GROUP_TYPES + ("claim",)              # records whose cf- / oq- ids can be cited
MONTHS = {m: i for i, m in enumerate(["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"], 1)}
ID_RE = re.compile(r"`((?:doc|rpt|ana|ctx|lnk|evt|col|clm|top|src|bluebook|cf|oq)-[a-z0-9][a-z0-9.-]*[a-z0-9]|"
                   r"(?:person|witness|group|anon):[a-z0-9][a-z0-9.-]*[a-z0-9])`")
MEDIA_RE = re.compile(r"(<!-- xenograph:media -->\n)(.*?)(<!-- /xenograph:media -->)", re.S)
COUNTS_RE = re.compile(r"(<!-- xenograph:counts ((?:evt|col|top)-[a-z0-9-]+) -->\n)(.*?)(<!-- /xenograph:counts -->)", re.S)


def load_all(data_root):
    recs = {}
    for p in glob.glob(os.path.join(data_root, "**", "*.yaml"), recursive=True):
        try:
            d = yaml.safe_load(open(p, encoding="utf-8"))
        except yaml.YAMLError:
            continue
        if isinstance(d, dict) and isinstance(d.get("id"), str):
            recs[d["id"]] = (p, d)
    return recs


def all_ids(recs):
    """Record IDs plus the conflict / open-question IDs inside events and collections."""
    ids = set(recs)
    for _p, d in recs.values():
        if d.get("record_type") in ID_TYPES:
            ids |= {c.get("id") for c in d.get("conflicts") or [] if c.get("id")}
            ids |= {q.get("id") for q in d.get("open_questions") or [] if q.get("id")}
    return ids


# ---------------------------------------------------------------- timeline
def start_from_when(when, year):
    """'Mar 14, ~04:30' -> '1966-03-14'; 'May 1966' -> '1966-05'; 'Jul 29, 1968' -> '1968-07-29'."""
    w = str(when).lower()
    y = re.search(r"\b(1[89]\d\d|20\d\d)\b", w)
    y = int(y.group(1)) if y else year
    m = re.search(r"\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s*(\d{1,2})?\b", w)
    if not m:
        return str(y) if y else None
    mm = MONTHS[m.group(1)]
    if not m.group(2):
        return f"{y:04d}-{mm:02d}"
    t = re.search(r"\b([01]?\d|2[0-3]):([0-5]\d)\b", w[m.end():])
    return f"{y:04d}-{mm:02d}-{int(m.group(2)):02d}" + (f"T{int(t.group(1)):02d}:{t.group(2)}" if t else "")


def sort_key(start):
    s = str(start)
    return re.sub(r"[+-]\d\d:\d\d$|Z$", "", s)   # local times compare as written


def timeline_blocks(text):
    """Split an event or collection file into (before, [item blocks], after) around its top-level timeline list."""
    m = re.search(r"^timeline:[ \t]*\n", text, re.M)
    if not m:
        return None
    rest = text[m.end():]
    end = re.search(r"^\S", rest, re.M)
    body, after = (rest[:end.start()], rest[end.start():]) if end else (rest, "")
    items = re.split(r"(?m)^(?=  - )", body)
    if items and not items[0].strip():
        items = items[1:]
    return text[:m.end()], items, after


def tidy_timeline(path, doc):
    """Return (new_text, changes) for one event or collection file."""
    text = open(path, encoding="utf-8").read()
    parts = timeline_blocks(text)
    tl = doc.get("timeline") or []
    if not parts or len(parts[1]) != len(tl):
        return text, (["timeline layout not recognised; tidy it by hand"] if tl else [])
    before, items, after = parts
    start = (doc.get("period") or {}).get("start", "0")
    if isinstance(start, dict):                       # a stub's start may be a value object
        start = start.get("value") or "0"
    year = int(str(start)[:4]) if re.match(r"^\d{4}", str(start)) else None
    year = year or None
    changes, keyed = [], []
    for i, (blk, it) in enumerate(zip(items, tl)):
        st = it.get("start")
        if st is None:
            st = start_from_when(it.get("when"), year)
            if st is None:
                changes.append(f"timeline item {i} ('{it.get('when')}') has no start and none can be read from 'when'")
                st = "9999"
            else:
                blk = re.sub(r"(?m)^(  - when: .*\n)", lambda mm: mm.group(1) + f"    start: \"{st}\"\n", blk, count=1)
                changes.append(f"timeline item '{it.get('when')}' had no start (start {st})")
        if not blk.endswith("\n"):
            blk += "\n"
        keyed.append((sort_key(st), i, blk))
    ordered = sorted(keyed, key=lambda k: (k[0], k[1]))
    if [k[1] for k in ordered] != list(range(len(keyed))):
        changes.append("timeline was not in date order (sorted)")
    return before + "".join(k[2] for k in ordered) + after, changes


# ---------------------------------------------------------------- counts block
def counts_table(ev, recs):
    mem = ev.get("members") or {}
    get = lambda i: recs.get(i, (None, {}))[1]
    rows = []
    reps = mem.get("reports") or []
    bb = sum(1 for r in reps if str(r).startswith("bluebook-"))
    rows.append(("Reports", len(reps), f"{bb} Project Blue Book, {len(reps) - bb} from other documents"))
    docs = mem.get("documents") or []
    av = Counter((get(d).get("availability") or {}).get("status", "?") for d in docs)
    rows.append(("Documents", len(docs), ", ".join(f"{n} {s}" for s, n in av.most_common())))
    ppl = mem.get("people") or []
    pub = sum(1 for p in ppl if get(p).get("public"))
    grp = sum(1 for p in ppl if str(p).startswith("group:"))
    rows.append(("People", len(ppl), f"{pub} named (public role or publicly tied to the case), {grp} groups, "
                                     f"{len(ppl) - pub - grp} pseudonymous individuals"))
    ana = mem.get("analyses") or []
    rows.append(("Analyses", len(ana), f"{len({str((get(a).get('author') or {}).get('ref') or (get(a).get('author') or {}).get('name')) for a in ana})} different authors"))
    rows.append(("Links", len(mem.get("links") or []), ""))
    ctx = mem.get("context") or []
    lay = Counter(get(c).get("layer", "?") for c in ctx)
    rows.append(("Context facts", len(ctx), ", ".join(f"{s} {n}" for s, n in sorted(lay.items()))))
    cf = ev.get("conflicts") or []
    st = Counter(c.get("status", "?") for c in cf)
    rows.append(("Conflicts", len(cf), ", ".join(f"{n} {s}" for s, n in st.most_common())))
    rows.append(("Open questions", len(ev.get("open_questions") or []), ""))
    rows.append(("Timeline entries", len(ev.get("timeline") or []), ""))
    if ev.get("event_kind") == "proceeding":
        pr = ev.get("proceeding") or {}
        rows.append(("Participants", len(pr.get("participants") or []), ""))
        rows.append(("Statements", len(pr.get("statements") or []), ""))
        rows.append(("Topics cited", len(pr.get("topics_cited") or []),
                     f"{len(ev.get('related_events') or [])} related events"))
    out = ["| Kind | Count | Breakdown |", "|---|---|---|"]
    out += [f"| {k} | {n} | {b} |" for k, n, b in rows]
    return "\n".join(out) + "\n\n_Generated from the records by `python build/tidy.py`; do not edit by hand._\n"


def collection_counts_table(col, recs):
    mem = col.get("members") or {}
    get = lambda i: recs.get(i, (None, {}))[1]
    rows = []
    rels = col.get("releases") or []
    counted = [r["count"] for r in rels if isinstance(r.get("count"), int)]
    rows.append(("Releases", len(rels), f"{sum(counted)} files in the publisher's counts" if counted else ""))
    docs = mem.get("documents") or []
    av = Counter((get(d).get("availability") or {}).get("status", "?") for d in docs)
    rows.append(("Documents", len(docs), ", ".join(f"{n} {s}" for s, n in av.most_common())))
    evl = mem.get("events") or []
    stubs = sum(1 for e in evl if get(e).get("record_status") == "stub")
    rows.append(("Events", len(evl), f"{stubs} stubs, {len(evl) - stubs} compiled" if stubs else ""))
    ana = mem.get("analyses") or []
    rows.append(("Analyses", len(ana), f"{len({str((get(a).get('author') or {}).get('ref') or (get(a).get('author') or {}).get('name')) for a in ana})} different authors"))
    if mem.get("reports"):
        rows.append(("Reports", len(mem["reports"]), ""))
    if mem.get("people"):
        rows.append(("People", len(mem["people"]), ""))
    cf = col.get("conflicts") or []
    st = Counter(c.get("status", "?") for c in cf)
    rows.append(("Conflicts", len(cf), ", ".join(f"{n} {s}" for s, n in st.most_common())))
    rows.append(("Open questions", len(col.get("open_questions") or []), ""))
    rows.append(("Timeline entries", len(col.get("timeline") or []), ""))
    out = ["| Kind | Count | Breakdown |", "|---|---|---|"]
    out += [f"| {k} | {n} | {b} |" for k, n, b in rows]
    return "\n".join(out) + "\n\n_Generated from the records by `python build/tidy.py`; do not edit by hand._\n"


def topic_counts_table(top, recs):
    mem = top.get("members") or {}
    get = lambda i: recs.get(i, (None, {}))[1]
    rows = []
    evl = mem.get("events") or []
    stubs = sum(1 for e in evl if get(e).get("record_status") == "stub")
    procs = sum(1 for e in evl if get(e).get("event_kind") == "proceeding")
    rows.append(("Events", len(evl), f"{len(evl) - procs} encounters, {procs} proceedings" + (f", {stubs} stubs" if stubs else "")))
    cl = mem.get("claims") or []
    kinds = Counter(get(c).get("kind", "?") for c in cl)
    rows.append(("Claims", len(cl), ", ".join(f"{n} {k}" for k, n in kinds.most_common())))
    docs = mem.get("documents") or []
    av = Counter((get(d).get("availability") or {}).get("status", "?") for d in docs)
    rows.append(("Documents", len(docs), ", ".join(f"{n} {s}" for s, n in av.most_common())))
    rows.append(("People", len(mem.get("people") or []), ""))
    rows.append(("Collections", len(mem.get("collections") or []), ""))
    rows.append(("Analyses", len(mem.get("analyses") or []), ""))
    gaps = top.get("gaps") or []
    gk = Counter(g.get("kind", "?") for g in gaps)
    rows.append(("Gaps (not in the archive yet)", len(gaps), ", ".join(f"{n} {k}" for k, n in gk.most_common())))
    rows.append(("Timeline entries", len(top.get("timeline") or []), ""))
    out = ["| Kind | Count | Breakdown |", "|---|---|---|"]
    out += [f"| {k} | {n} | {b} |" for k, n, b in rows]
    return "\n".join(out) + "\n\n_Generated from the records by `python build/tidy.py`; do not edit by hand._\n"


RELEASES_RE = re.compile(r"(<!-- xenograph:releases (col-[a-z0-9-]+) -->\n)(.*?)(<!-- /xenograph:releases -->)", re.S)


def _dtext(d):
    if isinstance(d, dict):
        return str(d.get("value") or d.get("as_written") or d.get("status") or "")
    return str(d or "")


def releases_sections(col, recs):
    """One markdown section per release, then a 'Next release' section from release_status. New releases added
    to the record appear here on the next tidy."""
    get = lambda i: recs.get(i, (None, {}))[1]
    out = []
    evs = [e for e in (col.get("members") or {}).get("events") or [] if e in recs]
    for r in col.get("releases") or []:
        refs = list(r.get("refs") or [])
        head = f"### {r.get('id')}" + (f": {r['title']}" if r.get("title") and r["title"] != f"Release {str(r.get('id'))[1:]}" else "")
        head += f", {_dtext(r.get('date'))}" if r.get("date") else ""
        if r.get("count") is not None:
            head += f" ({r['count']} file{'' if r['count'] == 1 else 's'} in the publisher's count)"
        out.append(head + "\n")
        if r.get("note"):
            out.append(r["note"] + "\n")
        for h in r.get("highlights") or []:
            out.append(f"- {h['text']}" + (" (" + ", ".join(f"`{x}`" for x in h.get("refs") or []) + ")" if h.get("refs") else ""))
        if r.get("highlights"):
            out.append("")
        av = Counter((get(d).get("availability") or {}).get("status", "?") for d in refs)
        out.append(f"- **Records listed (files and documents about the release):** {len(refs)}" + (" (" + ", ".join(f"{n} {k}" for k, n in av.most_common()) + ")" if refs else ""))
        refset = set(refs)
        cov = [e for e in evs if refset & (set(get(e).get("referenced_by") or []) | set((get(e).get("members") or {}).get("documents") or []))]
        if cov:
            shown = ", ".join(f"`{e}`" for e in cov[:25])
            out.append(f"- **Events with files in this release ({len(cov)}):** {shown}" + (f" and {len(cov) - 25} more" if len(cov) > 25 else ""))
        if r.get("coverage"):
            out.append("- **Coverage:** " + ", ".join(f"`{x}`" for x in r["coverage"]))
        if r.get("conflicts"):
            out.append("- **Where sources disagree:** " + ", ".join(f"`{x}`" for x in r["conflicts"]))
        out.append("")
    rs = col.get("release_status")
    if rs:
        nxt = len(col.get("releases") or []) + 1
        if rs.get("state") == "ongoing":
            ids = [str(r.get("id", "")) for r in col.get("releases") or []]
            numeric = all(re.fullmatch(r"R\d{2}", i) for i in ids)
            out.append(f"### Next release (R{nxt:02d} and later)\n" if numeric else "### Next release\n")
            out.append(f"Not published as of {rs.get('as_of')}, when the publisher was last checked. The collection is treated as ongoing"
                       + (f": {rs['basis'].rstrip('.')}" if rs.get("basis") else "") + ".\n")
        else:
            out.append("### Further releases\n")
            out.append(f"Status: {rs.get('state')} (checked {rs.get('as_of')})" + (f". {rs['basis']}" if rs.get("basis") else "") + "\n")
        if rs.get("cadence"):
            out.append(f"- **Pace so far:** {rs['cadence']}")
        ne = rs.get("next_expected")
        if ne:
            out.append("- **Next expected:** " + (_dtext(ne) if ne.get("status") == "known" or not isinstance(ne, dict) else "not announced") + (f" ({ne['note']})" if isinstance(ne, dict) and ne.get("note") else ""))
        if rs.get("watch"):
            out.append(f"- **How a new release is caught:** {rs['watch']}")
        if rs.get("refs"):
            out.append("- **Sources:** " + ", ".join(f"`{x}`" for x in rs["refs"]))
        out.append("")
    return "\n".join(out) + "\n_Generated from the records by `python build/tidy.py`; do not edit by hand._\n"


def tidy_doc(md_path, recs, media_block=None):
    """media_block: a function returning the Books and media block (called only if the file has one)."""
    text = open(md_path, encoding="utf-8").read()
    changes = []

    def rep_media(m):
        if media_block is None:
            return m.group(0)
        new = media_block()
        if m.group(2) != new:
            changes.append("books and media block was out of date (regenerated)")
        return m.group(1) + new + m.group(3)

    def rep(m):
        eid = m.group(2)
        if eid not in recs:
            changes.append(f"counts block names unknown record {eid}")
            return m.group(0)
        rec = recs[eid][1]
        if rec.get("record_status") == "stub":       # stubs have no counts to keep up to date
            return m.group(0)
        new = (collection_counts_table(rec, recs) if eid.startswith("col-") else
               topic_counts_table(rec, recs) if eid.startswith("top-") else counts_table(rec, recs))
        if m.group(3) != new:
            changes.append(f"counts block for {eid} was out of date (regenerated)")
        return m.group(1) + new + m.group(4)

    def rep_rel(m):
        cid = m.group(2)
        if cid not in recs:
            changes.append(f"releases block names unknown record {cid}")
            return m.group(0)
        new = releases_sections(recs[cid][1], recs)
        if m.group(3) != new:
            changes.append(f"releases block for {cid} was out of date (regenerated)")
        return m.group(1) + new + m.group(4)

    return MEDIA_RE.sub(rep_media, RELEASES_RE.sub(rep_rel, COUNTS_RE.sub(rep, text))), changes


def dead_ids(md_path, ids):
    """Backticked record IDs in a write-up that no record has. Skipped: fenced code blocks (examples),
    retired IDs written struck through as ~~`old-id`~~, and file names (bluebook-10073.pdf)."""
    text = re.sub(r"(?ms)^```.*?^```", "", open(md_path, encoding="utf-8").read())
    text = re.sub(r"~~`[^`]+`~~", "", text)
    found = {m.group(1) for m in ID_RE.finditer(text)}
    found = {i for i in found if not re.search(r"\.(pdf|jpe?g|png|txt|md|yaml|json|csv)$", i)}
    return sorted(found - ids)


# ---------------------------------------------------------------- private details
# Public text (data/, docs/) never mentions local paths, the machines or people behind the project, or workflow words.
# Matched against each file with runs of whitespace collapsed, so a phrase wrapped over two lines is still found.
# Not matched on purpose: the public repository owner in GitHub URLs, "Claude Desktop", "Dell Rd", Dell the publisher.
PRIVATE_RE = [(kind, re.compile(rx)) for kind, rx in (
    ("local path", r"(?i)xenograph-evidence|%USERPROFILE%|\b[A-Z]:[\\/]+Users\b|/opt/research"),
    ("private host", r"(?i)\b[a-z0-9-]+\.connorhub\.com|connorcentral"),
    ("machine", r"\b[Tt]he Pi\b|\(Pi\)|Raspberry Pi|\b[Tt]he Dell\b(?! (?:Rd|Road|Books?|Publishing|paperback))"
                r"|\bDell (?:laptop|copy|copies|route|evidence|build)\b|\bdesktop (?:evidence|machine|store)\b"
                r"|\bon the desktop\b|\(desktop\)|\bcompiling machine\b|\bproject server\b|\bevidence (?:store|folder)\b"),
    ("person or account", r"\bChris(?:'s|’s)|\bChristopher Connor\b|\bCat Finder\b|(?i:maintainer(?:'s|s'|’s) "
                          r"(?:evidence|local|phone|account|copy)|newspapers\.com account|by the maintainer\b)"),
    ("workflow word", r"(?i)\bmain chat\b|\bmajordomo\b|\bjob(?:'s)? (?:notes|brief|result|inventory)\b|\bthis job\b"
                      r"|\bresearch helpers?\b|\bhelper[- ](?:read|reads|collected|notes|summar\w+)\b"
                      r"|\bthe helper\b|\bby a helper\b|\b(?:sonnet|opus|fetch) helpers?\b"
                      r"|\bphase[- ]1 (?:brief|helper|research|notes)\b|\bNP-(?:QUEUE|NOTES)\b"),
)]


def private_details(path):
    """['kind: ...context...'] for each private detail in one public file."""
    text = " ".join(open(path, encoding="utf-8").read().split()).replace("''", "'")
    return [f"private detail ({kind}), reword by hand: '{text[max(0, m.start() - 40):m.end() + 20]}'"
            for kind, rx in PRIVATE_RE for m in rx.finditer(text)]


# ---------------------------------------------------------------- driver
def run(check, data_root=os.path.join(REPO, "data"), docs_root=os.path.join(REPO, "docs")):
    """Returns {file: [messages]}. check=True: write nothing."""
    recs = load_all(data_root)
    ids = all_ids(recs)
    out = {}
    for rid, (p, d) in sorted(recs.items()):
        if d.get("record_type") not in GROUP_TYPES:
            continue
        new, ch = tidy_timeline(p, d)
        if ch:
            out[os.path.relpath(p, REPO)] = ch
            if not check and not any("by hand" in c or "none can be read" in c for c in ch):
                open(p, "w", encoding="utf-8").write(new)
    recs = load_all(data_root)   # counts after any timeline fix
    cache = {}

    def media_block():
        if "media" not in cache:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import media
            cache["media"] = media.markdown_block({k: v[1] for k, v in recs.items()}, docs_root)
        return cache["media"]

    for md in (sorted(glob.glob(os.path.join(docs_root, "**", "*.md"), recursive=True)) if docs_root else []):
        new, ch = tidy_doc(md, recs, media_block)
        rel = os.path.relpath(md, REPO)
        if ch:
            out.setdefault(rel, []).extend(ch)
            if not check:
                open(md, "w", encoding="utf-8").write(new)
        dead = dead_ids(md, ids)
        if dead:
            out.setdefault(rel, []).append("record IDs that don't exist: " + ", ".join(dead))
    public = glob.glob(os.path.join(data_root, "**", "*.yaml"), recursive=True)
    if docs_root:
        for ext in ("md", "yaml"):
            public += glob.glob(os.path.join(docs_root, "**", "*." + ext), recursive=True)
    for p in sorted(set(public)):
        found = private_details(p)
        if found:
            out.setdefault(os.path.relpath(p, REPO), []).extend(found)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="only report")
    a = ap.parse_args()
    res = run(a.check)
    for f, msgs in res.items():
        for m in msgs:
            print(f"{f}: {m}")
    left = {f: [m for m in ms if a.check or "don't exist" in m or "by hand" in m or "none can be read" in m
                or "unknown record" in m or "private detail" in m] for f, ms in res.items()}
    left = {f: m for f, m in left.items() if m}
    print("tidy: nothing to do" if not res else ("tidy: done" if not left else "tidy: needs attention"))
    return 1 if left else 0


if __name__ == "__main__":
    sys.exit(main())
