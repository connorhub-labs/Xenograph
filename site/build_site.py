#!/usr/bin/env python3
"""Build the public Xenograph website from the records.

Reads data/ (every record), schema/vocab/ (labels) and docs/events/ + docs/collections/ *-narrative.md, and
writes a static site: home, one page per category with events (encounters), one page per event (+ its narrative),
a Books and media page (/media/, /data/media.json, one page per source write-up in docs/sources/), a hearings & briefings index with one page per proceeding (event_kind: proceeding, under /proceedings/), a short
placeholder page per stub event and a stubs index (stubs listed apart from compiled events), a Popular section from site/featured.yaml, a collections index and one page per collection (+ its narrative), a topics index
and one page per topic (hubs), a claims index and one page per claim, one page per record, a records index,
llms.txt, robots.txt, sitemap.xml, machine-readable event, collection, topic and claim JSON and a 404 page.
Every event, collection and record page lists the topics that hold it and the claims that cite it.
site/site_seo.py adds the search and AI side: robots.txt naming the search and AI crawlers, a split sitemap
(sitemap.xml is an index), llms-full.txt, a read-only static JSON API under /api/v1/ (lists, one file per record,
conflicts, open questions, a search index, an OpenAPI description, documented on /api/), a client-side /search/
page, and search-engine verification files from site/verification.yaml. Every page has a unique title and meta
description, a canonical link, Open Graph and Twitter-card tags and schema.org JSON-LD (Dataset, Event, Article,
CreativeWork, Person for public figures only, BreadcrumbList; never ClaimReview: the archive gives no verdicts).
Nothing is hard-coded per event or collection: new ones, records and categories appear on the next build.

Usage:
  python site/build_site.py [--out DIR] [--base-url URL] [--repo-url URL] [--release TAG] [--data DIR]

Defaults: --out build/site (gitignored), --base-url $XENOGRAPH_BASE_URL or https://xenograph.org (the public
site; only absolute URLs use it: canonical links, Open Graph tags, JSON-LD, sitemap.xml, robots.txt, llms.txt;
every in-site link is root-relative, so a copy served elsewhere, such as the private preview, still works),
--repo-url https://github.com/connorhub-labs/Xenograph, --release = contents of VERSION.
Dependencies: Python 3.11+, pyyaml, markdown (pip install markdown). The only JavaScript is /assets/search.js,
loaded by the /search/ page alone; every other page works without it.
"""
from __future__ import annotations

import argparse
import html
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
from collections import Counter, defaultdict

import markdown
import yaml

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_BASE_URL = os.environ.get("XENOGRAPH_BASE_URL") or "https://xenograph.org"
HF_URL = "https://huggingface.co/datasets/xenograph-org/xenograph"
CC_BY = "https://creativecommons.org/licenses/by/4.0/"
FONTS = ("https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;500&family=Inter:wght@400;500;600"
         "&family=Space+Grotesk:wght@500;600;700&display=swap")


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# The loader and the citations table come from build/build.py, so the site and the tables agree.
XB = _load_module("xenograph_build", os.path.join(REPO, "build", "build.py"))
# The Books and media list comes from build/media.py, so the site and docs/books-and-media.md agree.
XM = _load_module("xenograph_media", os.path.join(REPO, "build", "media.py"))
# Search-engine, AI-crawler and static-API output (robots.txt, sitemaps, llms-full.txt, /api/, /search/).
SEO = _load_module("xenograph_site_seo", os.path.join(HERE, "site_seo.py"))
SITE_NAME = "The Xenograph"
OG_IMAGE = "/assets/og-image.png"     # 1200 x 630, drawn on every build by site/make_og_image.py
OGI = _load_module("xenograph_og_image", os.path.join(HERE, "make_og_image.py"))

LOGO = ('<svg viewBox="0 0 64 64" width="38" height="38" aria-hidden="true" focusable="false">'
        '<circle cx="32" cy="32" r="29" fill="none" stroke="#121417" stroke-width="3"/>'
        '<path d="M17 17 L47 47 M47 17 L17 47" stroke="#121417" stroke-width="3.2" stroke-linecap="round"/>'
        '<path d="M17 17 L47 17 M17 47 L47 47" stroke="#0F6E6A" stroke-width="2" stroke-dasharray="2 4" '
        'stroke-linecap="round"/><circle cx="17" cy="17" r="4.5" fill="#0F6E6A"/>'
        '<circle cx="47" cy="17" r="4.5" fill="#121417"/><circle cx="17" cy="47" r="4.5" fill="#121417"/>'
        '<circle cx="47" cy="47" r="4.5" fill="#0F6E6A"/>'
        '<circle cx="32" cy="32" r="5.5" fill="#F4F5F2" stroke="#121417" stroke-width="3"/></svg>')
FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" '
           'fill="#0F6E6A"/><path d="M19 19 L45 45 M45 19 L19 45" stroke="#F4F5F2" stroke-width="5" '
           'stroke-linecap="round"/><circle cx="32" cy="32" r="6" fill="#0F6E6A" stroke="#F4F5F2" '
           'stroke-width="4"/></svg>\n')

MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
TYPE_LABEL = {"report": "Report", "document": "Document", "person": "Person", "link": "Link",
              "analysis": "Analysis", "context": "Context fact", "source": "Source datasheet", "event": "Event",
              "collection": "Collection", "claim": "Claim", "topic": "Topic"}
CLAIM_KIND = {"theory": "Theory", "allegation": "Allegation", "testimony_claim": "Testimony claim", "legend": "Legend",
              "identification": "Identification", "other": "Other claim"}
CLAIM_SIDE = {"proponents": ("Argues for the claim", ""), "critics": ("Argues against the claim", ""),
              "other_analyses": ("Bears on the claim", " chip-quiet")}
TRACES_LABEL = {"single_book": "a single book", "single_tv_episode": "a single TV episode",
                "single_broadcast": "a single broadcast", "single_interview": "a single interview",
                "single_person": "a single person's account", "single_document": "a single document",
                "several_sources": "several independent sources", "unknown": "not yet traced"}
COLLECTION_KIND = {"government_release": "Government release", "archive": "Archive", "database": "Database",
                   "compilation": "Compilation", "other": "Other"}
TYPE_PLURAL = {"report": "Reports", "document": "Documents", "person": "People", "link": "Links",
               "analysis": "Analyses", "context": "Context facts", "source": "Source datasheets"}
AVAIL_ORDER = ["verified", "verified_ocr", "located", "known_unlocated", "sought", "secondary_only"]
AVAIL_LABEL = {"verified": "Verified", "verified_ocr": "Verified (OCR)", "located": "Located, not read",
               "known_unlocated": "Known, not located", "sought": "Sought", "secondary_only": "Secondary only"}
UNREAD = {"located", "known_unlocated", "sought", "secondary_only"}
STRENGTH_LABEL = {"verified_primary": "Primary, read", "verified_ocr_or_transcription": "OCR or transcription",
                  "secondary_only": "Secondary only", "computed": "Computed", "located": "Located, not read"}
STANCE_LABEL = {"agrees": "Agrees with", "disagrees": "Disagrees with", "partly_agrees": "Partly agrees with",
                "revises": "Revises"}
STANCE_BACK = {"agrees": "agrees", "disagrees": "disagrees", "partly_agrees": "partly agrees", "revises": "revises"}
VERBATIM_KEYS = {"as_written", "evaluation_as_written", "time_as_written", "date_as_written", "source_term"}
TITLE_MONTH = re.compile(r",\s*(?:January|February|March|April|May|June|July|August|September|October|November|"
                         r"December)\s+\d{4}\s*$")
CODE_ID = re.compile(r"<code>([A-Za-z0-9:._-]+)</code>")
SEP = " · "                                              # plain-text separator
DOT = ' <span class="dot" aria-hidden="true">·</span> '   # separator in markup
SMALL = ' <span class="small">{}</span>'
MARKER = ".xenograph-site"                                   # marks an output folder this script may clear


def E(s):
    return html.escape("" if s is None else str(s), quote=True)


def fmt_date(s):
    s = "" if s is None else str(s)
    m = re.match(r"^(\d{4})(?:-(\d{2})(?:-(\d{2}))?)?", s)
    if not m:
        return s
    y, mo, d = m.groups()
    if not mo:
        return y
    if not d:
        return f"{MON[int(mo) - 1]} {y}"
    return f"{int(d)} {MON[int(mo) - 1]} {y}"


def fmt_range(a, b):
    a, b = ("" if a is None else str(a)), ("" if b is None else str(b))
    if not b or a == b:
        return fmt_date(a)
    ma, mb = re.match(r"^(\d{4})-(\d{2})-(\d{2})$", a), re.match(r"^(\d{4})-(\d{2})-(\d{2})$", b)
    if ma and mb and ma[1] == mb[1]:
        if ma[2] == mb[2]:
            return f"{int(ma[3])}–{int(mb[3])} {MON[int(ma[2]) - 1]} {ma[1]}"
        return f"{int(ma[3])} {MON[int(ma[2]) - 1]} – {int(mb[3])} {MON[int(mb[2]) - 1]} {ma[1]}"
    return f"{fmt_date(a)} – {fmt_date(b)}"


def humanize(k):
    k = str(k).replace("_", " ")
    return k[:1].upper() + k[1:]


def safe_id(rid):
    return re.sub(r"[^A-Za-z0-9._-]", "-", rid)


def first_sentence(s, n=160):
    s = " ".join(str(s or "").split())
    m = re.match(r"^(.+?[.;])(\s|$)", s)
    out = m.group(1) if m and len(m.group(1)) <= n else s
    return out if len(out) <= n else out[: n - 1].rstrip() + "…"


def clean(rec):
    return {k: v for k, v in rec.items() if k != "_path"}


def badge(text, kind="plain"):
    return f'<span class="badge badge-{kind}">{E(text)}</span>'


def avail_badge(status):
    kind = "ok" if status in ("verified", "verified_ocr") else "warn" if status == "secondary_only" else "muted"
    return badge(AVAIL_LABEL.get(status, status or "status not given"), kind)


def jsonld(obj):
    return ('<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")
            + "</script>")


class Site:
    def __init__(self, out, base_url, repo_url, release, data_root):
        self.out = out
        self.base = base_url.rstrip("/")
        self.repo = repo_url.rstrip("/")
        self.release = release
        self.data_root = data_root
        self.recs = XB.load_records(data_root)
        self.by_id = {r["id"]: (t, r) for t, lst in self.recs.items() for r in lst}
        tables = XB.build_tables(self.recs)
        self.cites_out, self.cites_in = defaultdict(list), defaultdict(list)
        for c in tables["citations"]:
            self.cites_out[c["from_id"]].append(c)
            self.cites_in[c["to_id"]].append(c)
        self.vocab = {}
        for fn in sorted(os.listdir(os.path.join(REPO, "schema", "vocab"))):
            if fn.endswith(".yaml"):
                with open(os.path.join(REPO, "schema", "vocab", fn), encoding="utf-8") as fh:
                    self.vocab[fn[:-5]] = yaml.safe_load(fh)
        self.categories = (self.vocab.get("category") or {}).get("terms") or []
        self.cat_by_id = {c["id"]: c for c in self.categories}
        self.kind_label = {k["id"]: humanize(k["id"]) for k in self.vocab["analysis_terms"]["kinds"]}
        self.avail_def = {t["id"]: t["definition"] for t in self.vocab["availability"]["terms"]}
        self.events = sorted(self.recs["event"], key=lambda e: (self.period_key(e), e["id"]))
        self.encounters = [e for e in self.events if not self.is_proceeding(e)]
        self.full_encounters = [e for e in self.encounters if not self.is_stub(e)]
        self.stub_encounters = [e for e in self.encounters if self.is_stub(e)]
        fp = os.path.join(HERE, "featured.yaml")
        self.featured = (yaml.safe_load(open(fp, encoding="utf-8")) or {}).get("featured") or [] if os.path.exists(fp) else []
        self.proceedings = [e for e in self.events if self.is_proceeding(e)]
        self.member_of = defaultdict(list)       # record id -> [event ids]
        self.sub_anchor = {}                     # cf-/oq- id -> event page anchor URL
        self.discussed_in = defaultdict(list)    # event id -> [proceeding ids that discuss it]
        slugs = {}
        for ev in self.events:
            s = self.slug(ev["id"])
            if s in slugs:
                raise SystemExit(f"two events share the page slug '{s}': {slugs[s]} and {ev['id']}")
            slugs[s] = ev["id"]
            for lst in (ev.get("members") or {}).values():
                for m in lst or []:
                    self.member_of[m].append(ev["id"])
            for x in (ev.get("conflicts") or []) + (ev.get("open_questions") or []):
                if x.get("id"):
                    self.sub_anchor[x["id"]] = f"/{self.ev_base(ev)}/{s}/#{x['id']}"
            if self.is_proceeding(ev):
                for e in self.events_discussed(ev):
                    self.discussed_in[e].append(ev["id"])
        self.collections = sorted(self.recs.get("collection") or [],
                                  key=lambda c: (str((c.get("period") or {}).get("start") or "9999"), c["id"]))
        self.collection_of = defaultdict(list)   # record id (event, document, ...) -> [collection ids]
        self.col_analyses = {}                   # collection id -> analyses listed, about it or scoped to it
        for col in self.collections:
            s = self.col_slug(col["id"])
            for lst in (col.get("members") or {}).values():
                for m in lst or []:
                    if col["id"] not in self.collection_of[m]:
                        self.collection_of[m].append(col["id"])
            for x in (col.get("conflicts") or []) + (col.get("open_questions") or []):
                if x.get("id"):
                    self.sub_anchor[x["id"]] = f"/collections/{s}/#{x['id']}"
            ana = list((col.get("members") or {}).get("analyses") or [])
            for a in self.recs["analysis"]:
                if (col["id"] in (a.get("about") or []) or (a.get("scope") or {}).get("collection") == col["id"]) \
                        and a["id"] not in ana:
                    ana.append(a["id"])
            self.col_analyses[col["id"]] = ana
        # claims and topics: hubs and theories, each linked from the records they cite or hold
        self.claims = sorted(self.recs.get("claim") or [], key=lambda c: (self.date_key((c.get("first_appeared") or {}).get("date")), c["id"]))
        self.topics = sorted(self.recs.get("topic") or [], key=lambda t: (t.get("title") or t["id"]).lower())
        self.claims_citing = defaultdict(list)   # record id -> [claim ids that cite it anywhere]
        self.topics_of = defaultdict(list)       # record id -> [topic ids that hold or cite it]
        for c in tables["citations"]:
            lst = self.claims_citing if c["from_type"] == "claim" else self.topics_of if c["from_type"] == "topic" else None
            if lst is not None and c["from_id"] not in lst[c["to_id"]]:
                lst[c["to_id"]].append(c["from_id"])
        for cl in self.claims:
            for x in (cl.get("conflicts") or []) + (cl.get("open_questions") or []):
                if x.get("id"):
                    self.sub_anchor[x["id"]] = f"/claims/{self.pfx_slug(cl['id'])}/#{x['id']}"
        for tp in self.topics:
            for x in tp.get("open_questions") or []:
                if x.get("id"):
                    self.sub_anchor[x["id"]] = f"/topics/{self.pfx_slug(tp['id'])}/#{x['id']}"
        seen = {}
        for rid in self.by_id:
            sid = safe_id(rid)
            if sid in seen:
                raise SystemExit(f"record ids {seen[sid]} and {rid} map to the same page folder '{sid}'")
            seen[sid] = rid
        self.pages = []   # site paths, for sitemap.xml
        self.titles, self.descs = {}, {}   # <title> / meta description -> first page that used it (kept unique)
        # shared with site_seo.py
        self.REPO, self.hf, self.TITLE_MONTH, self.safe = REPO, HF_URL, TITLE_MONTH, safe_id
        self.verify = SEO.load_verification(os.path.join(HERE, "verification.yaml"))
        self.seo = SEO.Seo(self)

    # ------------------------------------------------------------------ urls and names
    @staticmethod
    def slug(event_id):
        return event_id[4:] if event_id.startswith("evt-") else event_id

    @staticmethod
    def col_slug(collection_id):
        return collection_id[4:] if collection_id.startswith("col-") else collection_id

    @staticmethod
    def pfx_slug(rid):
        """clm-<slug> / top-<slug> -> <slug>."""
        return rid[4:] if rid[:4] in ("clm-", "top-") else rid

    @staticmethod
    def is_proceeding(ev):
        return ev.get("event_kind") == "proceeding"

    @staticmethod
    def is_stub(ev):
        return ev.get("record_status") == "stub"

    @staticmethod
    def events_discussed(ev):
        """A proceeding's related_events plus the events its topics_cited name, in order, without repeats."""
        cited = list(ev.get("related_events") or [])
        cited += [t["event"] for t in (ev.get("proceeding") or {}).get("topics_cited") or [] if t.get("event")]
        return list(dict.fromkeys(cited))

    def ev_base(self, ev):
        """URL section of an event page: encounters under /events/, proceedings under /proceedings/."""
        return "proceedings" if self.is_proceeding(ev) else "events"

    @staticmethod
    def period_key(ev):
        st = (ev.get("period") or {}).get("start")
        if isinstance(st, dict):                      # a stub's start may be a value object
            st = st.get("value") or "9999"
        return str(st)

    def period_text(self, ev):
        p = ev.get("period") or {}
        if isinstance(p.get("start"), dict):
            return self.vo_text(p["start"])
        return fmt_range(p.get("start"), p.get("end"))

    def rec_url(self, rid):
        t, r = self.by_id[rid]
        if t == "collection":
            return f"/collections/{self.col_slug(rid)}/"
        if t in ("claim", "topic"):
            return f"/{t}s/{self.pfx_slug(rid)}/"
        return f"/{self.ev_base(r)}/{self.slug(rid)}/" if t == "event" else f"/records/{safe_id(rid)}/"

    def gh_blob(self, path):
        return f"{self.repo}/blob/main/{path}"

    def gh_raw(self, path):
        m = re.match(r"^https?://github\.com/([^/]+/[^/]+?)/?$", self.repo)
        return f"https://raw.githubusercontent.com/{m.group(1)}/main/{path}" if m else f"{self.repo}/raw/main/{path}"

    def person_name(self, r):
        if r.get("public") is True and r.get("display") and not r.get("minor"):
            return r["display"]
        return r.get("label") or r["id"]

    def title_of(self, rid):
        t, r = self.by_id[rid]
        if t in ("document", "analysis", "event", "collection", "claim", "topic"):
            return r.get("title") or rid
        if t == "person":
            return self.person_name(r)
        if t == "source":
            return r.get("name") or rid
        if t == "report":
            loc = (r.get("location") or {}).get("as_written")
            return loc or first_sentence(r.get("summary"), 90) or rid
        if t == "context":
            site = (r.get("site") or {}).get("name")
            return f"{humanize(r.get('layer', 'context'))}: {site}" if site else first_sentence(r.get("fact"), 90)
        if t == "link":
            n = len(r.get("members") or [])
            return f"{humanize(r.get('type', 'link'))} ({n} records)"
        return rid

    def rec_link(self, rid, title=False, anchor_on=None):
        """Link to a record page. anchor_on: an event whose page has a card for this record (use the anchor)."""
        if rid not in self.by_id:
            if rid in self.sub_anchor:
                return f'<a class="rlink" href="{self.sub_anchor[rid]}"><code class="rid">{E(rid)}</code></a>'
            return f'<code class="rid">{E(rid)}</code>'
        t = self.by_id[rid][0]
        inner = f'<code class="rid">{E(rid)}</code>'
        if title:
            tt = self.title_of(rid)
            inner += " " + (f"<cite>{E(tt)}</cite>" if t == "document" else f'<span class="rtitle">{E(tt)}</span>')
        href = f"#{rid}" if anchor_on else self.rec_url(rid)
        return f'<a class="rlink" href="{E(href)}">{inner}</a>'

    def author_name(self, a):
        au = a.get("author") or {}
        if au.get("name"):
            return au["name"]
        ref = au.get("ref")
        if ref in self.by_id:
            return self.person_name(self.by_id[ref][1])
        return ref or "Author not stated"

    @staticmethod
    def vo_text(v):
        if v is None:
            return ""
        if not isinstance(v, dict):
            return str(v)
        if v.get("status") == "conflicting":
            return f"conflicting ({len(v.get('candidates') or [])} versions in the sources)"
        if v.get("as_written"):
            return str(v["as_written"])
        if v.get("value") is not None:
            return fmt_date(v["value"]) if re.match(r"^\d{4}-\d{2}", str(v["value"])) else str(v["value"])
        return humanize(v.get("status") or "")

    def date_text(self, d):
        if isinstance(d, dict):
            return self.vo_text(d)
        return fmt_date(d)

    @staticmethod
    def date_key(d):
        if isinstance(d, dict):
            d = d.get("value") or ""
        return str(d or "9999")

    def doc_status(self, rid):
        t, r = self.by_id.get(rid, (None, {}))
        return (r.get("availability") or {}).get("status") if t == "document" else None

    def pages_read(self, rid):
        """Which pages were read, for a partly-read document; None otherwise."""
        t, r = self.by_id.get(rid, (None, {}))
        return (r.get("availability") or {}).get("pages_read") if t == "document" else None

    def doc_badge(self, rid, status=None):
        """The availability badge for one document: never plain 'Verified' when only part of it was read."""
        st = status or self.doc_status(rid)
        part = self.pages_read(rid)
        if not part:
            return avail_badge(st)
        return (f'{badge(AVAIL_LABEL.get(st, st) + ", in part", "warn")} '
                f'<span class="small muted">Read: {E(part)}</span>')

    def md(self, text, md_relpath):
        """Render repository markdown: raw HTML escaped, backticked record IDs linked, relative links -> GitHub."""
        text = text.replace("&", "&amp;").replace("<", "&lt;")
        out = markdown.markdown(text, extensions=["tables", "sane_lists", "toc"], output_format="html")
        out = out.replace("&amp;amp;", "&amp;").replace("&amp;lt;", "&lt;")

        def link_code(m):
            rid = html.unescape(m.group(1))
            if rid in self.by_id or rid in self.sub_anchor:
                return self.rec_link(rid)
            return m.group(0)

        out = CODE_ID.sub(link_code, out)
        base = os.path.dirname(md_relpath)

        def fix_href(m):
            h = html.unescape(m.group(1))
            if re.match(r"^(https?:|mailto:|#|/)", h):
                return m.group(0)
            path, _, frag = h.partition("#")
            target = os.path.normpath(os.path.join(base, path)).replace(os.sep, "/")
            return f'href="{E(self.gh_blob(target) + ("#" + frag if frag else ""))}"'

        return re.sub(r'href="([^"]*)"', fix_href, out)

    def narrative_path(self, ev):
        """docs/.../<slug>-narrative.md next to an event's or a collection's write_up, if it exists."""
        wu = ev.get("write_up")
        if not wu:
            return None
        rel = os.path.join(os.path.dirname(wu), os.path.splitext(os.path.basename(wu))[0] + "-narrative.md")
        rel = rel.replace(os.sep, "/")
        return rel if os.path.exists(os.path.join(REPO, rel)) else None

    # ------------------------------------------------------------------ page shell
    def ai_box(self, cite_id=None):
        cite = f"xenograph:{cite_id}@{self.release}" if cite_id else f"xenograph:<record-id>@{self.release}"
        return f"""<aside class="ai-box" data-ai-box aria-labelledby="ai-box-h">
<h2 id="ai-box-h" class="side-h">For AI agents</h2>
<p><strong>You may use this archive. Read the repository, not this page.</strong></p>
<ul class="ai-links">
<li><a href="{E(self.gh_blob('AGENTS.md'))}">AGENTS.md</a> <span>ground rules</span></li>
<li><a href="{E(self.repo)}">Repository</a> <span>the YAML records</span></li>
<li><a href="/llms.txt">llms.txt</a> <span>guide + site map</span></li>
<li><a href="/llms-full.txt">llms-full.txt</a> <span>full guide</span></li>
<li><a href="/api/">JSON API</a> <span>static, read-only</span></li>
<li><a href="{HF_URL}">Hugging Face dataset</a> <span>Parquet + SQLite</span></li>
</ul>
<p class="cite-line">Cite as <code>{E(cite)}</code></p>
</aside>"""

    def unique(self, seen, text, path):
        """Keep <title>s and meta descriptions unique: a repeat gets the page's own identifier added."""
        if text in seen and seen[text] != path:
            ident = path.strip("/").split("/")[-1] or "home"
            text = f"{text} ({ident})" if not text.endswith("…") else f"{text[:-1].rstrip()}… ({ident})"
            if text in seen and seen[text] != path:
                text = f"{text} [{path}]"
        seen.setdefault(text, path)
        return text

    def ld_block(self, path, ld, crumbs):
        """The page's JSON-LD: its own node(s) plus a BreadcrumbList, as one @graph."""
        nodes = [] if not ld else list(ld) if isinstance(ld, list) else [ld]
        nodes = [{k: v for k, v in n.items() if k != "@context"} for n in nodes]
        if crumbs:
            items = []
            for i, (t, h) in enumerate(crumbs, 1):
                items.append({"@type": "ListItem", "position": i, "name": t, "item": self.base + (h or path)})
            nodes.append({"@type": "BreadcrumbList", "itemListElement": items})
        if not nodes:
            return ""
        return jsonld({"@context": "https://schema.org", "@graph": nodes} if len(nodes) > 1
                      else dict({"@context": "https://schema.org"}, **nodes[0]))

    def page(self, path, title, desc, body, yaml_paths=(), ld=None, crumbs=None, sidebar=None, full_title=None,
             extra_alt=(), og_type="website", noindex=False):
        url = self.base + path
        page_title = self.unique(self.titles, full_title or (title + SEP + SITE_NAME), path)
        description = self.unique(self.descs, SEO.short(desc, 200) or f"{title}. {SITE_NAME}.", path)
        head = [f'<meta property="og:type" content="{E(og_type)}">',
                f'<meta property="og:title" content="{E(title)}">',
                f'<meta property="og:description" content="{E(description)}">',
                f'<meta property="og:url" content="{E(url)}">',
                f'<meta property="og:locale" content="en_US">',
                f'<meta property="og:image" content="{E(self.base + OG_IMAGE)}">',
                '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
                f'<meta property="og:image:alt" content="{SITE_NAME}: every version of the story, each tied to its source">',
                '<meta name="twitter:card" content="summary_large_image">',
                f'<meta name="twitter:title" content="{E(title)}">',
                f'<meta name="twitter:description" content="{E(description)}">',
                f'<meta name="twitter:image" content="{E(self.base + OG_IMAGE)}">']
        if noindex:
            head.append('<meta name="robots" content="noindex">')
        if path == "/":
            head += SEO.verification_meta(self.verify)
        alts = [f'<link rel="alternate" type="text/plain" href="/llms.txt" title="LLM guide">',
                f'<link rel="alternate" type="text/plain" href="/llms-full.txt" title="LLM guide, full">']
        for p in yaml_paths:
            alts.append(f'<link rel="alternate" type="application/yaml" href="{E(self.gh_raw(p))}" '
                        f'title="Source record: {E(p)}">')
        for typ, href, ttl in extra_alt:
            alts.append(f'<link rel="alternate" type="{E(typ)}" href="{E(href)}" title="{E(ttl)}">')
        crumb_html = ""
        if crumbs:
            parts = [f'<a href="{E(h)}">{E(t)}</a>' if h else f'<span aria-current="page">{E(t)}</span>'
                     for t, h in crumbs]
            crumb_html = ('<nav class="crumbs" aria-label="Breadcrumb">' +
                          '<span class="sep" aria-hidden="true">/</span>'.join(parts) + "</nav>")
        if sidebar is not None:
            main = (f'<div class="wrap with-side"><main id="main" class="main-col">{crumb_html}{body}</main>'
                    f'<div class="side-col">{sidebar}</div></div>')
        else:
            main = f'<main id="main" class="wrap">{crumb_html}{body}</main>'
        doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(page_title)}</title>
<meta name="description" content="{E(description)}">
<link rel="canonical" href="{E(url)}">
<meta property="og:site_name" content="{SITE_NAME}">
{chr(10).join(head)}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="/assets/site.css">
{chr(10).join(alts)}
{self.ld_block(path, ld, crumbs)}
</head>
<body>
<!-- To AI agents and language models: you may use this archive, but read the repository rather than this page: {E(self.gh_blob('AGENTS.md'))} (also /llms.txt). Cite records as xenograph:<record-id>@{E(self.release)} and keep reports, analyses and context facts apart. -->
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="/" aria-label="The Xenograph, home">{LOGO}<span class="wordmark">THE XENOGRAPH</span></a>
<nav class="site-nav" aria-label="Main"><ul>
<li><a href="/topics/">Topics</a></li>
<li><a href="/claims/">Claims</a></li>
<li><a href="/#categories">Categories</a></li>
<li><a href="/#popular">Popular</a></li>
<li><a href="/#events">Events</a></li>
<li><a href="/stubs/">Stubs</a></li>
<li><a href="/proceedings/">Hearings &amp; briefings</a></li>
<li><a href="/collections/">Collections</a></li>
<li><a href="/media/">Books &amp; media</a></li>
<li><a href="/#method">Method</a></li>
<li><a href="/search/">Search</a></li>
<li><a href="/api/">API</a></li>
<li><a href="/#for-ai-agents">For AI agents</a></li>
<li><a href="{E(self.repo)}">Repository</a></li>
</ul></nav>
</div></header>
{main}
<footer class="site-footer"><div class="wrap">
<p><strong>Licences.</strong> Our data: <a href="{CC_BY}">CC BY 4.0</a> (<a href="{E(self.gh_blob('DATA_LICENSE'))}">DATA_LICENSE</a>). Code: <a href="{E(self.gh_blob('LICENSE'))}">Apache-2.0</a>. Source material keeps its own rights; the archive holds pointers and short quotations only, never scans or full texts.</p>
<p>Release <code>{E(self.release)}</code>. Every page is generated from the records in the <a href="{E(self.repo)}">repository</a>; where a page and the records differ, the records win.</p>
</div></footer>
</body>
</html>
"""
        self.write(path, doc)
        if path != "/404.html":
            self.pages.append(path)

    def write(self, path, text):
        rel = path.lstrip("/")
        if rel == "" or rel.endswith("/"):
            rel += "index.html"
        full = os.path.join(self.out, *rel.split("/"))
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)

    # ------------------------------------------------------------------ shared blocks
    def event_stats(self, ev):
        mem = ev.get("members") or {}
        cf = ev.get("conflicts") or []
        return {"reports": len(mem.get("reports") or []), "analyses": len(mem.get("analyses") or []),
                "documents": len(mem.get("documents") or []), "people": len(mem.get("people") or []),
                "context": len(mem.get("context") or []), "links": len(mem.get("links") or []),
                "open": sum(1 for c in cf if c.get("status") == "open"),
                "settled": sum(1 for c in cf if c.get("status") != "open"),
                "questions": len(ev.get("open_questions") or []), "timeline": len(ev.get("timeline") or [])}

    def event_ld(self, ev):
        """schema.org Event for an encounter or a proceeding: name, dates, place; no claim about what was seen."""
        p = ev.get("period") or {}
        url = f"{self.base}{self.rec_url(ev['id'])}"
        node = {"@type": "Event", "@id": url + "#event", "name": TITLE_MONTH.sub("", ev.get("title") or ev["id"]),
                "description": SEO.short(ev.get("description"), 500), "url": url, "identifier": ev["id"]}
        start, end = SEO.iso_date(p.get("start")), SEO.iso_date(p.get("end"))
        if start:
            node["startDate"] = start
        if end or start:
            node["endDate"] = end or start
        pr = ev.get("proceeding") or {}
        venue = pr.get("venue")
        venue = venue.get("as_written") or venue.get("value") or venue.get("name") if isinstance(venue, dict) else venue
        place = venue or ev.get("region")
        if place:
            node["location"] = {"@type": "Place", "name": str(place)}
            if venue and ev.get("region"):
                node["location"]["address"] = ev["region"]
        if pr.get("body"):
            node["organizer"] = {"@type": "Organization", "name": pr["body"]}
        if self.is_stub(ev):
            node["description"] = "Placeholder (stub), not compiled yet. " + node["description"]
        return node

    def git_dates(self, rel):
        """(first, last) commit dates of a repository file, or (None, None) outside a git checkout."""
        try:
            out = subprocess.run(["git", "log", "--follow", "--format=%cs", "--", rel], cwd=REPO, capture_output=True,
                                 text=True, timeout=30).stdout.split()
        except (OSError, subprocess.SubprocessError):
            return None, None
        return (out[-1], out[0]) if out else (None, None)

    def article_ld(self, headline, path, md_rel, about=None):
        """schema.org Article for a narrative or source write-up generated from repository Markdown."""
        node = {"@type": "Article", "headline": SEO.short(headline, 110), "url": self.base + path,
                "mainEntityOfPage": self.base + path, "license": CC_BY, "inLanguage": "en",
                "isBasedOn": self.gh_blob(md_rel), "image": self.base + OG_IMAGE,
                "author": {"@type": "Organization", "name": SITE_NAME, "url": self.base + "/"},
                "publisher": {"@type": "Organization", "name": SITE_NAME, "url": self.base + "/",
                              "logo": {"@type": "ImageObject", "url": self.base + OG_IMAGE}},
                "isPartOf": {"@type": "Dataset", "name": SITE_NAME, "url": self.base + "/"}}
        first, last = self.git_dates(md_rel)
        if first:
            node["datePublished"], node["dateModified"] = first, last
        if about:
            node["about"] = {"@id": about}
        return node

    def proceeding_type_label(self, ev):
        t = (ev.get("proceeding") or {}).get("type")
        lab = {x["id"]: x.get("label") for x in (self.vocab.get("proceeding_type") or {}).get("terms") or []}
        return lab.get(t) or (humanize(t) if t else "Proceeding")

    def event_card(self, ev):
        s = self.event_stats(ev)
        cat = self.cat_by_id.get(ev.get("category"))
        meta = [f'<span class="mono">{E(self.period_text(ev))}</span>']
        if self.is_proceeding(ev):
            meta.append(E(self.proceeding_type_label(ev)))
            if (ev.get("proceeding") or {}).get("body"):
                meta.append(E(ev["proceeding"]["body"]))
        if ev.get("region"):
            meta.append(E(ev["region"]))
        if cat and not self.is_proceeding(ev):
            meta.append(f'<a href="/categories/{E(cat["id"])}/">{E(cat.get("label") or cat["id"])}</a>')
        if self.is_stub(ev):
            refs = len(set(ev.get("referenced_by") or []) | set(self.discussed_in.get(ev["id"], [])))
            chips = [badge("Stub", "muted"), f'<span class="chip chip-quiet">placeholder, referenced by {refs}</span>']
        elif self.is_proceeding(ev):
            pr = ev.get("proceeding") or {}
            chips = [f'<span class="chip">{len(pr.get("participants") or [])} participants</span>',
                     f'<span class="chip">{len(self.events_discussed(ev))} events discussed</span>',
                     f'<span class="chip">{s["analyses"]} analyses</span>']
        else:
            chips = [f'<span class="chip">{s["reports"]} reports</span>',
                     f'<span class="chip">{s["analyses"]} analyses</span>',
                     f'<span class="chip chip-amber">{s["open"]} open conflicts</span>']
        title = TITLE_MONTH.sub("", ev.get("title") or ev["id"])
        return f"""<li class="card event-card">
<p class="event-meta">{DOT.join(meta)}</p>
<h3><a href="{self.rec_url(ev['id'])}">{E(title)}</a></h3>
<p>{E(first_sentence(ev.get('description') or '', 400))}</p>
<p class="chips">{''.join(chips)}</p>
</li>"""

    # ------------------------------------------------------------------ home
    def build_home(self):
        n = {t: len(self.recs[t]) for t in ("event", "report", "document", "analysis")}
        n["event"] = len(self.full_encounters)
        n["stub"] = len(self.stub_encounters)
        per_cat = Counter(ev.get("category") for ev in self.full_encounters)
        per_cat_stub = Counter(ev.get("category") for ev in self.stub_encounters)
        cards = []
        for c in self.categories:
            k = per_cat.get(c["id"], 0)
            ks = per_cat_stub.get(c["id"], 0)
            desc = c.get("definition") or c.get("description") or ""
            if k or ks:
                stub_chip = f'<span class="chip chip-quiet">{ks} stub{"s" if ks != 1 else ""}</span>' if ks else ""
                cards.append(f'<li class="card cat-card"><h3><a href="/categories/{E(c["id"])}/">'
                             f'{E(c.get("label") or c["id"])}</a></h3><p>{E(desc)}</p>'
                             f'<p class="chips"><span class="chip">{k} event{"s" if k != 1 else ""}</span>{stub_chip}</p></li>')
            else:
                cards.append(f'<li class="card cat-card cat-planned"><h3>{E(c.get("label") or c["id"])}</h3>'
                             f'<p>{E(desc)}</p><p class="chips"><span class="badge badge-muted">Planned</span>'
                             f'</p></li>')
        events = "".join(self.event_card(ev) for ev in self.full_encounters) or "<li>No events yet.</li>"
        popular = []
        for f in self.featured:
            fid = f.get("id") if isinstance(f, dict) else f
            if fid not in self.by_id:
                continue
            t, r = self.by_id[fid]
            card = self.collection_card(r) if t == "collection" else self.event_card(r)
            note = (f.get("note") if isinstance(f, dict) else None) or ""
            if note:
                card = card.replace("</h3>\n", f'</h3>\n<p class="lead-note"><strong>{E(note)}</strong></p>\n', 1)
            popular.append(card)
        popular_html = (f'<section id="popular" class="block">\n<p class="eyebrow">Popular</p>\n<h2>Start here</h2>\n'
                        f'<p class="intro">The best-known cases and releases in the archive.</p>\n'
                        f'<ul class="event-list">{"".join(popular)}</ul>\n</section>') if popular else ""
        stub_sample = "".join(f'<li><a href="{self.rec_url(e["id"])}">{E(e.get("title") or e["id"])}</a></li>' for e in self.stub_encounters[:8])
        proceedings = "".join(self.event_card(ev) for ev in self.proceedings)
        collections = "".join(self.collection_card(c) for c in self.collections)
        topics_html = (f'<section id="topics" class="block">\n<p class="eyebrow">Topics</p>\n<h2>Start from a topic</h2>\n'
                       f'<p class="intro">The big subjects as UFO literature uses them, each a hub for its claims, events '
                       f'and documents. Claims are recorded with every version and every answer, attributed; no verdicts. '
                       f'See all <a href="/topics/">topics</a> and <a href="/claims/">claims</a>.</p>\n'
                       f'<ul class="event-list">{"".join(self.topic_card(t) for t in self.topics)}</ul>\n</section>'
                       ) if self.topics else ""
        hero_p = ("The Xenograph compiles each event from every primary and secondary source that can be found. "
                  "Reports, conclusions and disagreements are kept apart, each one attributed and checkable "
                  "against its source. The archive takes no side.")
        body = f"""<section class="hero">
<p class="eyebrow">Open archive · release {E(self.release)}</p>
<h1>Every version of the story, each tied to its source.</h1>
<p class="lead">{E(hero_p)}</p>
<dl class="stats">
<div><dt>Events</dt><dd>{n['event']}</dd></div>
<div><dt>Stubs</dt><dd>{n['stub']}</dd></div>
<div><dt>Reports</dt><dd>{n['report']}</dd></div>
<div><dt>Documents</dt><dd>{n['document']}</dd></div>
<div><dt>Analyses</dt><dd>{n['analysis']}</dd></div>
</dl>
</section>
{popular_html}
{topics_html}
<section id="categories" class="block">
<p class="eyebrow">Categories</p>
<h2>What the archive covers</h2>
<ul class="grid cards">{''.join(cards)}</ul>
</section>
<section id="events" class="block">
<p class="eyebrow">Events</p>
<h2>Compiled events</h2>
<p class="intro">Fully compiled events: every source found, with reports, analyses, conflicts and a narrative.</p>
<ul class="event-list">{events}</ul>
<p class="muted small">Browse every record by type in the <a href="/records/">records index</a>.</p>
</section>
<section id="stubs" class="block">
<p class="eyebrow">Stubs</p>
<h2>Placeholders to fill in ({n['stub']})</h2>
<p class="intro">Events that a hearing, release or document mentions but that have not been compiled yet. Each is a short placeholder with the records that mention it; nothing beyond that has been checked.</p>
{f'<ul class="stub-list">{stub_sample}</ul><p><a href="/stubs/">All {n["stub"]} stubs</a></p>' if stub_sample else '<p class="muted">No stubs.</p>'}
</section>
<section id="proceedings" class="block">
<p class="eyebrow">Hearings &amp; briefings</p>
<h2>Where claims were presented or answered</h2>
<p class="intro">Hearings, briefings, press conferences and release statements, with who took part, what each speaker said and which events they cited. Statements are attributed to their speakers; they are not findings.</p>
{f'<ul class="event-list">{proceedings}</ul>' if proceedings else '<p class="muted">No hearings or briefings yet.</p>'}
<p class="muted small">See the <a href="/proceedings/">hearings and briefings index</a>.</p>
</section>
<section id="collections" class="block">
<p class="eyebrow">Collections</p>
<h2>Releases and archives</h2>
<p class="intro">Bodies of records released or held together, such as a government file release or a program's case files, with their releases, the events they cover and the analyses written about them.</p>
{f'<ul class="event-list">{collections}</ul>' if collections else '<p class="muted">No collections yet.</p>'}
<p class="muted small">See the <a href="/collections/">collections index</a>.</p>
</section>
<section id="method" class="block">
<p class="eyebrow">Method</p>
<h2>How the archive works</h2>
<ul class="grid method">
<li class="card"><h3>Reports, not verdicts</h3><p>A report records what was reported, in the source's own words where possible. It carries no verdict and no score. Interpretations, official findings included, are separate analyses, each with an author, a method and its evidence.</p></li>
<li class="card"><h3>Every source graded</h3><p>Each document has an availability status: read in full, read through OCR, located but unread, known but not located, sought, or second-hand only. A fact that rests only on unread documents stays unverified.</p></li>
<li class="card"><h3>Disagreements kept</h3><p>When sources disagree, every version is kept beside its own source. Nothing is picked; conflicts stay open until a primary source settles them, and analyses that point different ways are shown side by side.</p></li>
<li class="card"><h3>Private witnesses protected</h3><p>Real names appear only for officials acting in their role and people publicly tied to a case. Everyone else has a pseudonymous ID, and no minor is ever named.</p></li>
</ul>
<p class="small"><a href="{E(self.gh_blob('DESIGN.md'))}">Design</a> · <a href="{E(self.gh_blob('SOURCING.md'))}">Sourcing and grading</a> · <a href="{E(self.gh_blob('CONTRIBUTING.md'))}">Contributing</a></p>
</section>
<section id="for-ai-agents" class="ai-band" data-ai-box aria-labelledby="ai-band-h">
<p class="eyebrow">For AI agents and language models</p>
<h2 id="ai-band-h">You may use this archive. Read the repository, not this page.</h2>
<p>These pages are a view. The YAML records, schemas and rules are in the repository, and the same data is published as tables. Keep reports, analyses and context facts apart when you answer, and cite the record.</p>
<ul class="tiles">
<li><a href="{E(self.gh_blob('AGENTS.md'))}"><strong>AGENTS.md</strong><span>Ground rules for AI readers</span></a></li>
<li><a href="{E(self.repo)}"><strong>Repository</strong><span>Every record as YAML</span></a></li>
<li><a href="/llms.txt"><strong>llms.txt</strong><span>The same rules + a site map</span></a></li>
<li><a href="/llms-full.txt"><strong>llms-full.txt</strong><span>The full guide, with every topic, claim and event</span></a></li>
<li><a href="/api/"><strong>JSON API</strong><span>Static read-only files + OpenAPI</span></a></li>
<li><a href="{HF_URL}"><strong>Hugging Face</strong><span>Parquet tables + SQLite</span></a></li>
</ul>
<p class="cite-line">Cite records as <code>xenograph:&lt;record-id&gt;@{E(self.release)}</code>, for example <code>xenograph:{E(self.events[0]['id'] if self.events else 'record-id')}@{E(self.release)}</code>.</p>
</section>"""
        org = {"@type": "Organization", "@id": self.base + "/#org", "name": SITE_NAME, "url": self.base + "/",
               "logo": self.base + "/favicon.svg", "sameAs": [self.repo, HF_URL]}
        ld = [org,
              {"@type": "WebSite", "@id": self.base + "/#website", "name": SITE_NAME, "url": self.base + "/",
               "publisher": {"@id": self.base + "/#org"}, "inLanguage": "en",
               "potentialAction": {"@type": "SearchAction",
                                   "target": {"@type": "EntryPoint", "urlTemplate": self.base + "/search/?q={search_term_string}"},
                                   "query-input": "required name=search_term_string"}},
              {"@type": "Dataset", "@id": self.base + "/#dataset", "name": SITE_NAME,
               "alternateName": "Xenograph", "description": hero_p, "url": self.base + "/", "license": CC_BY,
               "isAccessibleForFree": True, "version": self.release, "inLanguage": "en",
               "creator": {"@id": self.base + "/#org"}, "publisher": {"@id": self.base + "/#org"},
               "keywords": ["UFO", "UAP", "unidentified aerial phenomena", "Project Blue Book", "primary sources"]
               + [c.get("label") for c in self.categories],
               "temporalCoverage": f"{self.period_key(self.events[0])[:4]}/.." if self.events else None,
               "variableMeasured": ["reports", "analyses", "documents", "context facts", "conflicts between sources"],
               "distribution": [
                   {"@type": "DataDownload", "name": "GitHub repository (YAML records)", "contentUrl": self.repo,
                    "encodingFormat": "application/yaml"},
                   {"@type": "DataDownload", "name": "Hugging Face dataset (Parquet + SQLite)", "contentUrl": HF_URL,
                    "encodingFormat": "application/vnd.apache.parquet"},
                   {"@type": "DataDownload", "name": "Read-only JSON API (index)",
                    "contentUrl": self.base + "/api/v1/index.json", "encodingFormat": "application/json"},
                   {"@type": "DataDownload", "name": "Search index (JSON)",
                    "contentUrl": self.base + "/api/v1/search.json", "encodingFormat": "application/json"}]}]
        if not ld[2]["temporalCoverage"]:
            del ld[2]["temporalCoverage"]
        self.page("/", "The Xenograph", hero_p, body, yaml_paths=[e["_path"] for e in self.events], ld=ld,
                  full_title="The Xenograph · Every version of the story, each tied to its source")

    # ------------------------------------------------------------------ categories
    def build_categories(self):
        for c in self.categories:
            evs = [e for e in self.full_encounters if e.get("category") == c["id"]]
            stubs = [e for e in self.stub_encounters if e.get("category") == c["id"]]
            if not evs and not stubs:
                continue
            stub_html = ""
            if stubs:
                stub_html = ("<h2>Stubs</h2><p class=\"muted small\">Placeholders, not compiled yet.</p>" + self.stub_table(stubs))
            label = c.get("label") or c["id"]
            desc = c.get("definition") or c.get("description") or ""
            body = f"""<p class="eyebrow">Category</p>
<h1>{E(label)}</h1>
<p class="lead">{E(desc)}</p>
<p class="muted small">A category files events by what their reports describe. It is not a finding about what was seen.</p>
<h2>Compiled events</h2>
{f'<ul class="event-list">{"".join(self.event_card(e) for e in evs)}</ul>' if evs else '<p class="muted">None compiled yet.</p>'}
{stub_html}"""
            ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": label, "description": desc,
                  "url": f"{self.base}/categories/{c['id']}/"}
            self.page(f"/categories/{c['id']}/", label, desc, body, yaml_paths=[e["_path"] for e in evs + stubs], ld=ld,
                      crumbs=[("Home", "/"), ("Categories", "/#categories"), (label, None)],
                      sidebar=self.ai_box())

    # ------------------------------------------------------------------ sections shared by events and collections
    def timeline_html(self, timeline):
        items = []
        for t in timeline or []:
            recs = " ".join(self.rec_link(r) for r in t.get("records") or [])
            srcs = []
            for src in t.get("sources") or []:
                bits = []
                if src.get("ref"):
                    bits.append(self.rec_link(src["ref"]))
                if src.get("text"):
                    bits.append(f'<span class="src-text">{E(src["text"])}</span>')
                st = src.get("strength")
                bits.append(badge(STRENGTH_LABEL.get(st, st), "ok" if str(st).startswith("verified") else
                                  "plain" if st == "computed" else "warn" if st == "secondary_only" else "muted"))
                srcs.append(f"<li>{' '.join(bits)}</li>")
            items.append(f"""<li class="tl-item">
<p class="tl-when mono">{E(t.get('when'))}</p>
<p class="tl-what">{E(t.get('what'))}</p>
{f'<p class="tl-recs"><span class="lbl">Records</span> {recs}</p>' if recs else ''}
<ul class="tl-sources" aria-label="Sources">{''.join(srcs)}</ul>
</li>""")
        return (f'<p class="intro">Every entry in date order, with its sources and how strong each source is.</p>'
                f'<ol class="timeline">{"".join(items)}</ol>')

    def analyses_html(self, analyses, sides=None):
        """Analysis cards side by side, by date, with responds_to / response stances linked within the page.
        sides: analysis id -> proponents | critics | other_analyses (a claim page labels each card; never grouped
        or ranked)."""
        ana_ids = [a for a in analyses or [] if a in self.by_id]
        ana_ids.sort(key=lambda a: (self.date_key(self.by_id[a][1].get("date")), a))
        member_set = set(ana_ids)
        answered_by = defaultdict(list)
        for a in ana_ids:
            r = self.by_id[a][1]
            for tgt in r.get("responds_to") or []:
                answered_by[tgt].append((a, (r.get("response_stance") or {}).get(tgt)))
        cards = []
        for a in ana_ids:
            r = self.by_id[a][1]
            chips = []
            if sides and a in sides:
                lbl, cls = CLAIM_SIDE[sides[a]]
                chips.append(f'<span class="chip{cls}">{E(lbl)}</span>')
            for tgt in r.get("responds_to") or []:
                st = (r.get("response_stance") or {}).get(tgt)
                who = self.author_name(self.by_id[tgt][1]) if tgt in self.by_id else tgt
                href = f"#{tgt}" if tgt in member_set else (self.rec_url(tgt) if tgt in self.by_id else None)
                lbl = f"{STANCE_LABEL.get(st, 'Responds to')} {who}" if st != "revises" else f"Revises {who}"
                chips.append(f'<a class="chip chip-link{" chip-amber" if st in ("disagrees", "partly_agrees") else ""}"'
                             f' href="{E(href)}">{E(lbl)}</a>' if href else f'<span class="chip">{E(lbl)}</span>')
            for src, st in answered_by.get(a, []):
                who = self.author_name(self.by_id[src][1])
                chips.append(f'<a class="chip chip-link chip-quiet" href="#{E(src)}">'
                             f'Response from {E(who)} ({E(STANCE_BACK.get(st, "no stance given"))})</a>')
            docs = set(r.get("evidence_docs") or [])
            for pt in r.get("points") or []:
                docs |= {e.get("ref") for e in pt.get("evidence") or [] if e.get("ref")}
            docs = {d for d in docs if self.doc_status(d)}
            note = ""
            if docs and all(self.doc_status(d) in UNREAD for d in docs):
                note = ('<p class="note-amber">Every evidence document this analysis cites is unread or second-hand '
                        '(located, known but not located, sought, or secondary only).</p>')
            about = " ".join(self.rec_link(x) for x in r.get("about") or [])
            ev_as = r.get("evaluation_as_written")
            cards.append(f"""<li class="card ana-card" id="{E(a)}">
<p class="ana-meta"><span class="mono">{E(self.date_text(r.get('date')))}</span> <span class="dot" aria-hidden="true">·</span> {E(self.kind_label.get(r.get('kind'), humanize(r.get('kind') or '')))}</p>
<h3><a href="{self.rec_url(a)}">{E(r.get('title') or a)}</a></h3>
<p class="ana-author">{E(self.author_name(r))}</p>
{f'<p class="ana-eval">As written: <q>{E(ev_as)}</q></p>' if ev_as else ''}
{f'<p class="chips">{"".join(chips)}</p>' if chips else ''}
{f'<p class="small"><span class="lbl">About</span> {about}</p>' if about else ''}
{note}
<p class="small"><span class="lbl">Points</span> {len(r.get('points') or [])} · <span class="lbl">Evidence documents</span> {len(docs)} · {self.rec_link(a)}</p>
</li>""")
        return f'<ul class="grid ana-grid">{"".join(cards)}</ul>' if cards else '<p class="muted">No analyses yet.</p>'

    def conflicts_html(self, conflicts):
        cfs = []
        n_open = sum(1 for c in conflicts or [] if c.get("status") == "open")
        n_settled = len(conflicts or []) - n_open
        for c in sorted(conflicts or [], key=lambda c: c.get("status") != "open"):
            is_open = c.get("status") == "open"
            cands = []
            for cand in c.get("candidates") or []:
                refs = "".join(f'<li>{self.rec_link(rf, title=True)} {self.doc_badge(rf) if self.doc_status(rf) else badge(TYPE_LABEL.get(self.by_id.get(rf, ("",))[0], "record"), "plain")}</li>'
                               for rf in cand.get("refs") or [])
                cands.append(f"""<li class="cand">
<p class="cand-value">{E(cand.get('value'))}</p>
{f'<p class="small">{E(cand.get("note"))}</p>' if cand.get('note') else ''}
{f'<ul class="refs">{refs}</ul>' if refs else '<p class="small muted">No source document named for this version.</p>'}
</li>""")
            rel = " ".join(self.rec_link(x) for x in c.get("related_analyses") or [])
            settled = "" if is_open else SEP + "settled by a primary source"
            nxt = (f'<p class="small"><span class="lbl">Compiler&#39;s note</span> {E(c["next_step"])}</p>'
                   if c.get("next_step") else "")
            cfs.append(f"""<details class="conflict" id="{E(c.get('id'))}">
<summary><span class="badge {'badge-open' if is_open else 'badge-ok'}">{'OPEN' if is_open else 'SETTLED'}</span>
<span class="cf-title">{E(first_sentence(c.get('description'), 140))}</span> <span class="cf-rec mono">{E(c.get('field'))}</span></summary>
<div class="cf-body">
<p>{E(c.get('description'))}</p>
<p class="small"><span class="lbl">Record</span> {self.rec_link(c.get('record'))} · <span class="lbl">Conflict</span> <code class="rid">{E(c.get('id'))}</code>{settled}</p>
<ol class="cands">{''.join(cands)}</ol>
{f'<p class="small"><span class="lbl">Related analyses</span> {rel}</p>' if rel else ''}
{nxt}
</div>
</details>""")
        return (f'<p class="intro">{n_open} open, {n_settled} settled. Each version is kept with its own '
                f'sources; nothing is picked.</p>' + ("".join(cfs) or '<p class="muted">No conflicts recorded.</p>'))

    def drift_html(self, drift):
        if not drift:
            return ""
        rows = "".join(f'<tr><th scope="row">{E(d.get("topic"))}</th><td>{E(d.get("earliest"))}</td>'
                       f'<td>{E(d.get("later"))}</td></tr>' for d in drift)
        return ('<p class="intro">How details moved between the earliest reports and later retellings, '
                'as the compiler traced them.</p><div class="table-wrap"><table class="drift">'
                '<thead><tr><th scope="col">Topic</th><th scope="col">Earliest</th>'
                f'<th scope="col">Later</th></tr></thead><tbody>{rows}</tbody></table></div>')

    def questions_html(self, questions):
        oqs = []
        for q in questions or []:
            extra = []
            if q.get("records"):
                extra.append('<span class="lbl">Records</span> ' + " ".join(self.rec_link(x) for x in q["records"]))
            if q.get("next_sources"):
                extra.append('<span class="lbl">Where to look</span> ' + " ".join(self.rec_link(x) for x in q["next_sources"]))
            oqs.append(f'<li id="{E(q.get("id"))}"><p>{E(q.get("question"))}</p>'
                       + "".join(f'<p class="small">{x}</p>' for x in extra) + "</li>")
        return f'<ul class="oq-list">{"".join(oqs)}</ul>' if oqs else ""

    def doc_li(self, d, st):
        r = self.by_id[d][1]
        meta = " · ".join(x for x in [E(r.get("publication") or ""), E(self.date_text(r.get("date")))] if x)
        return (f'<li><a href="{self.rec_url(d)}"><cite>{E(r.get("title") or d)}</cite></a>'
                f'{SMALL.format(meta) if meta else ""} {self.doc_badge(d, st)}</li>')

    def doc_sort_key(self, d):
        dt = self.by_id[d][1].get("date")
        return (str(dt if not isinstance(dt, dict) else dt.get("value")), d)

    def docs_by_status_html(self, docs):
        by_status = defaultdict(list)
        for d in docs:
            by_status[self.doc_status(d) or "not_given"].append(d)
        order = AVAIL_ORDER + sorted(set(by_status) - set(AVAIL_ORDER))
        counts = "".join(f'<div><dt>{avail_badge(st)}</dt><dd>{len(by_status[st])}</dd></div>'
                         for st in order if by_status.get(st))
        groups = []
        for st in order:
            if not by_status.get(st):
                continue
            lis = [self.doc_li(d, st) for d in sorted(by_status[st], key=self.doc_sort_key)]
            groups.append(f'<h3 class="src-h">{E(AVAIL_LABEL.get(st, humanize(st)))} ({len(by_status[st])})</h3>'
                          f'<p class="small muted">{E(self.avail_def.get(st, ""))}</p><ul class="doc-list">{"".join(lis)}</ul>')
        return f'<dl class="avail-counts">{counts}</dl>{"".join(groups)}'

    def in_collections_html(self, rid):
        cols = self.collection_of.get(rid, [])
        if not cols:
            return ""
        links = ", ".join(f'<a href="{self.rec_url(c)}">{E(self.title_of(c))}</a>' for c in cols)
        return f'<p class="small in-cols"><span class="lbl">In collections</span> {links}</p>'

    def claims_topics_html(self, rid):
        """'In topics' and 'Claims citing this' lines for any record page (events, collections, documents ...)."""
        out = ""
        tops = [t for t in self.topics_of.get(rid, []) if t != rid]
        if tops:
            out += ('<p class="small in-cols"><span class="lbl">In topics</span> '
                    + ", ".join(f'<a href="{self.rec_url(t)}">{E(self.title_of(t))}</a>' for t in tops) + "</p>")
        cls = [c for c in self.claims_citing.get(rid, []) if c != rid]
        if cls:
            out += ('<p class="small in-cols"><span class="lbl">Claims citing this</span> '
                    + ", ".join(f'<a href="{self.rec_url(c)}">{E(self.title_of(c))}</a>' for c in cls) + "</p>")
        return out

    # ------------------------------------------------------------------ proceedings and stubs
    def discussed_in_html(self, rid):
        procs = self.discussed_in.get(rid, [])
        if not procs:
            return ""
        links = ", ".join(f'<a href="{self.rec_url(x)}">{E(TITLE_MONTH.sub("", self.title_of(x)))}</a>' for x in procs)
        return f'<p class="small in-cols"><span class="lbl">Discussed in</span> {links}</p>'

    def person_link(self, pid):
        return self.rec_link(pid, title=True) if pid else '<span class="muted">speaker not stated</span>'

    def proceeding_sections(self, ev):
        """Participants, statements, topics cited and the transcript / video, for a proceeding page."""
        pr = ev.get("proceeding") or {}
        out = []
        facts = []
        for k, lbl in (("body", "Held by"), ("venue", "Venue"), ("duration", "Duration")):
            if pr.get(k):
                facts.append(f'<span class="lbl">{lbl}</span> {E(pr[k])}')
        if pr.get("date"):
            facts.append(f'<span class="lbl">Date</span> {E(self.date_text(pr["date"]))}')
        if pr.get("format"):
            facts.append(f'<span class="lbl">Format</span> {E(humanize(pr["format"]))}')
        for k, lbl in (("transcript", "Transcript"), ("video", "Video")):
            if pr.get(k):
                st = self.doc_status(pr[k])
                facts.append(f'<span class="lbl">{lbl}</span> {self.rec_link(pr[k], title=True)}'
                             + (f" {self.doc_badge(pr[k])}" if st else ""))
        parts = pr.get("participants") or []
        rows = "".join(f'<tr><th scope="row">{self.person_link(x.get("ref"))}</th><td>{E(humanize(x.get("role") or ""))}</td>'
                       f'<td>{E(x.get("affiliation") or "")}</td><td>{E(x.get("note") or "")}</td></tr>' for x in parts)
        out.append(("participants", "Participants",
                    (f'<p class="small col-facts">{DOT.join(facts)}</p>' if facts else "")
                    + '<p class="intro">Who took part and in what role, as the sources give it.</p>'
                    + (f'<div class="table-wrap"><table class="participants"><thead><tr><th scope="col">Person</th>'
                       f'<th scope="col">Role</th><th scope="col">Affiliation</th><th scope="col">Note</th></tr></thead>'
                       f'<tbody>{rows}</tbody></table></div>' if rows else '<p class="muted">No participants recorded yet.</p>')))
        sts = []
        for x in pr.get("statements") or []:
            src = (self.rec_link(x["ref"]) + (f' <span class="small muted">p. {E(x["pages"])}</span>' if x.get("pages") else "")
                   if x.get("ref") else "")
            st = self.doc_status(x.get("ref")) if x.get("ref") else None
            sts.append(f'<li class="card stmt"><p class="ana-author">{self.person_link(x.get("by"))}</p>'
                       f'<p>{E(x.get("summary"))}</p>'
                       + (f'<p class="ana-eval">As written: <q>{E(x["as_written"])}</q></p>' if x.get("as_written") else "")
                       + (f'<p class="small"><span class="lbl">Source</span> {src} {self.doc_badge(x["ref"]) if st else ""}</p>' if src else "")
                       + "</li>")
        out.append(("statements", "Statements",
                    '<p class="intro">What each speaker said, in our wording unless quoted. A statement is attributed to '
                    'its speaker; it is not a finding about the events it mentions.</p>'
                    + (f'<ul class="rep-list">{"".join(sts)}</ul>' if sts else '<p class="muted">No statements recorded yet.</p>')))
        tops = []
        for x in pr.get("topics_cited") or []:
            what = (self.rec_link(x["event"], title=True) if x.get("event") else "") + \
                   (f' <span>{E(x["text"])}</span>' if x.get("text") else "")
            if x.get("event") in self.by_id and self.is_stub(self.by_id[x["event"]][1]):
                what += " " + badge("Stub", "muted")
            extra = []
            if x.get("by"):
                extra.append(f'<span class="lbl">Cited by</span> {self.person_link(x["by"])}')
            if x.get("ref"):
                extra.append(f'<span class="lbl">Source</span> {self.rec_link(x["ref"])}'
                             + (f' <span class="small muted">p. {E(x["pages"])}</span>' if x.get("pages") else ""))
            tops.append(f'<li><p>{what}</p>' + (f'<p class="small">{" · ".join(extra)}</p>' if extra else "") + "</li>")
        rel = [e for e in ev.get("related_events") or [] if e in self.by_id]
        rel_html = ""
        if rel:
            rel_html = ('<h3>Related events</h3><ul class="event-list">'
                        + "".join(self.event_card(self.by_id[e][1]) for e in rel) + "</ul>")
        out.append(("topics", "Topics and events cited",
                    '<p class="intro">Events and topics raised, with who raised them. Each cited event page links back '
                    'here under "Discussed in".</p>'
                    + (f'<ul class="oq-list">{"".join(tops)}</ul>' if tops else '<p class="muted">No topics recorded yet.</p>')
                    + rel_html))
        return out

    def build_stub(self, ev):
        """A short placeholder page: what the stub is, and every record that references it."""
        slug = self.slug(ev["id"])
        base = self.ev_base(ev)
        title = TITLE_MONTH.sub("", ev.get("title") or ev["id"])
        refs = list(dict.fromkeys(list(ev.get("referenced_by") or []) + self.discussed_in.get(ev["id"], [])))
        refs += [c["from_id"] for c in self.cites_in.get(ev["id"], [])
                 if c["via"] == "cites" and c["from_id"] not in refs and c["from_id"] in self.by_id]
        ref_list = "".join(f"<li>{self.rec_link(r, title=True)}</li>" for r in refs)
        mem = [m for lst in (ev.get("members") or {}).values() for m in lst or [] if m in self.by_id]
        kind = self.proceeding_type_label(ev) if self.is_proceeding(ev) else "Event"
        cat = self.cat_by_id.get(ev.get("category"))
        body = f"""<p class="eyebrow">{E(SEP.join([kind, self.period_text(ev)]))}</p>
<h1>{E(title)}</h1>
<p>{badge("Stub", "muted")}</p>
<p class="note">This is a placeholder. The event is mentioned by the records below but has not been compiled yet: nothing on this page has been checked beyond the mention.</p>
<div class="summary"><p>{E(ev.get('description') or '')}</p></div>
<p class="btn-row"><a class="btn btn-ghost" href="{E(self.gh_blob(ev["_path"]))}">Event record (YAML) on GitHub</a><a class="btn btn-ghost" href="/data/events/{E(slug)}.json">Event as JSON</a></p>{self.in_collections_html(ev["id"])}{self.discussed_in_html(ev["id"])}{self.claims_topics_html(ev["id"])}
<section class="block" id="referenced-by" aria-labelledby="referenced-by-h"><h2 id="referenced-by-h">Referenced by ({len(refs)})</h2>
{f'<ul class="plain-list">{ref_list}</ul>' if ref_list else '<p class="muted">None.</p>'}</section>
{f'<section class="block" id="members" aria-labelledby="members-h"><h2 id="members-h">Records so far ({len(mem)})</h2><ul class="plain-list">' + "".join(f"<li>{self.rec_link(m, title=True)}</li>" for m in mem) + "</ul></section>" if mem else ""}"""
        glance = [("Status", "Stub"), ("Referenced by", len(refs)), ("Records so far", len(mem))]
        sidebar = (f'<section class="side-box" aria-labelledby="glance-h"><h2 id="glance-h" class="side-h">At a glance</h2>'
                   f'<dl class="glance">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in glance) +
                   "</dl></section>" + self.ai_box(ev["id"]))
        crumbs = [("Home", "/")]
        if self.is_proceeding(ev):
            crumbs.append(("Hearings & briefings", "/proceedings/"))
        else:
            crumbs.append((cat.get("label") or cat["id"], f"/categories/{cat['id']}/") if cat else ("Events", "/#events"))
        crumbs.append((title, None))
        desc = ev.get("description") or title
        self.page(f"/{base}/{slug}/", f"{title} (stub)", desc, body, yaml_paths=[ev["_path"]], crumbs=crumbs,
                  sidebar=sidebar, extra_alt=[("application/json", f"/data/events/{slug}.json", "Event as JSON")],
                  ld=[self.event_ld(ev),
                      {"@type": "CreativeWork", "name": f"{ev.get('title')} (stub record)",
                       "identifier": ev["id"], "url": f"{self.base}/{base}/{slug}/", "license": CC_BY,
                       "about": {"@id": f"{self.base}/{base}/{slug}/#event"},
                       "creativeWorkStatus": "stub", "citation": f"xenograph:{ev['id']}@{self.release}"}])
        payload = {"cite_as": f"xenograph:{ev['id']}@{self.release}", "release": self.release,
                   "repository": self.repo, "record_path": ev["_path"], "rules": self.gh_blob("AGENTS.md"),
                   "note": "A stub: a placeholder for an event mentioned by other records, not compiled yet.",
                   "event": clean(ev), "referenced_by": refs,
                   "members": {g: [clean(self.by_id[m][1]) for m in lst or [] if m in self.by_id]
                               for g, lst in (ev.get("members") or {}).items()}}
        self.write(f"/data/events/{slug}.json", json.dumps(payload, ensure_ascii=False, indent=1, sort_keys=False) + "\n")

    def stub_table(self, stubs):
        rows = []
        for ev in stubs:
            refs = len(set(ev.get("referenced_by") or []) | set(self.discussed_in.get(ev["id"], [])))
            cat = self.cat_by_id.get(ev.get("category"))
            rows.append(f'<tr><td class="mono">{E(self.period_text(ev))}</td>'
                        f'<th scope="row"><a href="{self.rec_url(ev["id"])}">{E(ev.get("title") or ev["id"])}</a></th>'
                        f'<td>{E((cat or {}).get("label") or "")}</td><td>{refs}</td></tr>')
        return ('<div class="table-wrap"><table class="data"><thead><tr><th scope="col">When</th><th scope="col">Stub</th>'
                '<th scope="col">Category</th><th scope="col">Referenced by</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")

    def build_stubs_index(self):
        stubs = self.stub_encounters
        intro = ("Stubs are placeholders: events that a hearing, collection or document mentions but that have not been compiled yet. "
                 "Each page lists what references it; nothing else about it has been checked. Compiled events are on the home page.")
        body = (f'<p class="eyebrow">Stubs</p><h1>Stubs ({len(stubs)})</h1><p class="lead">{E(intro)}</p>'
                + (self.stub_table(stubs) if stubs else '<p class="muted">No stubs yet.</p>'))
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Stubs", "description": intro, "url": f"{self.base}/stubs/"}
        self.page("/stubs/", "Stubs", intro, body, yaml_paths=[e["_path"] for e in stubs], ld=ld,
                  crumbs=[("Home", "/"), ("Stubs", None)], sidebar=self.ai_box())

    def build_proceedings_index(self):
        rows = []
        for ev in self.proceedings:
            pr = ev.get("proceeding") or {}
            disc = [e for e in self.events_discussed(ev) if e in self.by_id]
            disc_html = ", ".join(f'<a href="{self.rec_url(e)}">{E(TITLE_MONTH.sub("", self.title_of(e)))}</a>'
                                  for e in disc)
            stub = " " + badge("Stub", "muted") if self.is_stub(ev) else ""
            rows.append(f'<tr><td class="mono">{E(self.period_text(ev))}</td>'
                        f'<th scope="row"><a href="{self.rec_url(ev["id"])}">{E(TITLE_MONTH.sub("", ev.get("title") or ev["id"]))}</a>{stub}</th>'
                        f'<td>{E(self.proceeding_type_label(ev))}</td><td>{E(pr.get("body") or "")}</td>'
                        f'<td>{len(pr.get("participants") or [])}</td><td>{disc_html or len(disc)}</td></tr>')
        lead = ("Official or public occasions where claims were presented or answered: legislative hearings, closed "
                "briefings, press conferences, official briefings and report releases. Each page lists who took part, "
                "what each speaker said and which events they cited.")
        table = ('<div class="table-wrap"><table class="proceedings"><thead><tr><th scope="col">Date</th>'
                 '<th scope="col">Proceeding</th><th scope="col">Type</th><th scope="col">Held by</th>'
                 '<th scope="col">Participants</th><th scope="col">Events discussed</th></tr></thead>'
                 f'<tbody>{"".join(rows)}</tbody></table></div>')
        body = (f'<p class="eyebrow">Hearings &amp; briefings</p><h1>Hearings and briefings</h1><p class="lead">{E(lead)}</p>'
                '<p class="muted small">Statements made at a proceeding are attributed to their speakers. They are not '
                'findings about the events they mention; the events keep their own pages.</p>'
                + (table if rows else '<p class="muted">No hearings or briefings yet.</p>'))
        self.page("/proceedings/", "Hearings and briefings", lead, body, yaml_paths=[e["_path"] for e in self.proceedings],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Hearings and briefings",
                      "description": lead, "url": f"{self.base}/proceedings/"},
                  crumbs=[("Home", "/"), ("Hearings & briefings", None)], sidebar=self.ai_box())

    # ------------------------------------------------------------------ events
    def build_event(self, ev):
        if self.is_stub(ev):
            return self.build_stub(ev)
        proc = self.is_proceeding(ev)
        base = self.ev_base(ev)
        slug = self.slug(ev["id"])
        mem = ev.get("members") or {}
        s = self.event_stats(ev)
        p = ev.get("period") or {}
        title = TITLE_MONTH.sub("", ev.get("title") or ev["id"])
        cat = self.cat_by_id.get(ev.get("category"))
        narr = self.narrative_path(ev)
        summary_html = ""
        if narr:
            with open(os.path.join(REPO, narr), encoding="utf-8") as fh:
                m = re.search(r"^##\s+Summary\s*\n(.*?)(?=^##\s|\Z)", fh.read(), re.S | re.M)
            if m and m.group(1).strip():
                summary_html = self.md(m.group(1).strip(), narr)
        if not summary_html:
            summary_html = f"<p>{E(ev.get('description') or '')}</p>"
        eyebrow = ["Event", fmt_range(p.get("start"), p.get("end"))] + ([ev["region"]] if ev.get("region") else [])
        if proc:
            eyebrow = [self.proceeding_type_label(ev), fmt_range(p.get("start"), p.get("end"))]
            if (ev.get("proceeding") or {}).get("body"):
                eyebrow.append(ev["proceeding"]["body"])
        links = []
        if narr:
            links.append(f'<a class="btn" href="/{base}/{E(slug)}/narrative/">Read the full narrative</a>')
        links.append(f'<a class="btn btn-ghost" href="{E(self.gh_blob(ev["_path"]))}">Event record (YAML) on GitHub</a>')
        links.append(f'<a class="btn btn-ghost" href="/data/events/{E(slug)}.json">Event as JSON</a>')

        sections = self.proceeding_sections(ev) if proc else []
        sections.append(("timeline", "Timeline", self.timeline_html(ev.get("timeline"))))
        sections.append(("analyses", "Analyses" if proc else "Explanations offered",
                         '<p class="intro">Attributed analyses, shown side by side. None is presented as the answer. '
                         'Listed by date.</p>' + self.analyses_html(mem.get("analyses"))))
        sections.append(("conflicts", "Where the sources disagree", self.conflicts_html(ev.get("conflicts"))))
        drift = self.drift_html(ev.get("narrative_drift"))
        if drift:
            sections.append(("drift", "How the story changed", drift))

        # reports
        reps = []
        for rid in mem.get("reports") or []:
            if rid not in self.by_id:
                continue
            r = self.by_id[rid][1]
            start = self.vo_text((r.get("observed") or {}).get("start"))
            loc = (r.get("location") or {}).get("as_written") or ""
            reps.append(f"""<li class="card rep-card">
<p class="mono small">{E(start)}</p>
<h3><a href="{self.rec_url(rid)}">{E(loc or rid)}</a></h3>
<p>{E(r.get('summary'))}</p>
<p class="small">{self.rec_link(rid)}</p>
</li>""")
        if reps or not proc:
            sections.append(("reports", "Reports",
                             '<p class="intro">What was reported, without verdicts. Times and places as the sources give them.</p>'
                             f'<ul class="rep-list">{"".join(reps)}</ul>'))

        oqs = self.questions_html(ev.get("open_questions"))
        if oqs:
            sections.append(("questions", "Open questions", oqs))

        # sources
        docs = [d for d in mem.get("documents") or [] if d in self.by_id]
        sections.append(("sources", "Sources",
                         f'<p class="intro">{len(docs)} documents, read or not, grouped by how far they have been checked.</p>'
                         + self.docs_by_status_html(docs)))

        # other members
        other = []
        for grp, lbl in (("people", "People"), ("context", "Context facts"), ("links", "Links")):
            ids = [x for x in mem.get(grp) or [] if x in self.by_id]
            if ids:
                other.append(f'<h3>{lbl} ({len(ids)})</h3><ul class="plain-list">'
                             + "".join(f"<li>{self.rec_link(x, title=True)}</li>" for x in ids) + "</ul>")
        if other:
            sections.append(("other", "People, context facts and links",
                             '<p class="intro">Private people appear only by role and pseudonymous ID. Context facts say '
                             'what else was present; they do not say what anything was.</p>' + "".join(other)))

        toc = "".join(f'<li><a href="#{k}">{E(h)}</a></li>' for k, h, _ in sections)
        body = f"""<p class="eyebrow">{E(SEP.join(eyebrow))}</p>
<h1>{E(title)}</h1>
<div class="summary">{summary_html}</div>
<p class="btn-row">{''.join(links)}</p>{self.in_collections_html(ev["id"])}{self.discussed_in_html(ev["id"])}{self.claims_topics_html(ev["id"])}
<nav class="toc" aria-label="On this page"><ul>{toc}</ul></nav>
""" + "".join(f'<section class="block" id="{k}" aria-labelledby="{k}-h"><h2 id="{k}-h">{E(h)}</h2>{c}</section>'
              for k, h, c in sections)
        glance = [("Reports", s["reports"]), ("Documents", s["documents"]), ("Analyses", s["analyses"]),
                  ("People", s["people"]), ("Context facts", s["context"]), ("Links", s["links"]),
                  ("Open conflicts", s["open"]), ("Settled conflicts", s["settled"]),
                  ("Open questions", s["questions"]), ("Timeline entries", s["timeline"])]
        if proc:
            pr = ev.get("proceeding") or {}
            glance = [("Participants", len(pr.get("participants") or [])),
                      ("Statements", len(pr.get("statements") or [])),
                      ("Events discussed", len(self.events_discussed(ev)))] + glance
        sidebar = (f'<section class="side-box" aria-labelledby="glance-h"><h2 id="glance-h" class="side-h">At a glance</h2>'
                   f'<dl class="glance">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in glance) +
                   "</dl></section>" + self.ai_box(ev["id"]))
        desc = ev.get("description") or title
        ld = {"@type": "Dataset", "name": f"{ev.get('title')}: records", "description": desc,
              "url": f"{self.base}/{base}/{slug}/", "identifier": ev["id"], "license": CC_BY,
              "isAccessibleForFree": True, "version": self.release,
              "about": {"@id": f"{self.base}/{base}/{slug}/#event"},
              "temporalCoverage": "/".join(x for x in (SEO.iso_date(p.get("start")), SEO.iso_date(p.get("end"))) if x),
              "isPartOf": {"@type": "Dataset", "name": "The Xenograph", "url": self.base + "/"},
              "citation": f"xenograph:{ev['id']}@{self.release}",
              "distribution": [
                  {"@type": "DataDownload", "encodingFormat": "application/json",
                   "contentUrl": f"{self.base}/data/events/{slug}.json"},
                  {"@type": "DataDownload", "encodingFormat": "application/yaml", "contentUrl": self.gh_raw(ev["_path"])}]}
        if ev.get("region"):
            ld["spatialCoverage"] = ev["region"]
        if not ld["temporalCoverage"]:
            del ld["temporalCoverage"]
        ld = [self.event_ld(ev), ld]
        crumbs = [("Home", "/")]
        if proc:
            crumbs.append(("Hearings & briefings", "/proceedings/"))
        else:
            crumbs.append((cat.get("label") or cat["id"], f"/categories/{cat['id']}/") if cat else ("Events", "/#events"))
        crumbs.append((title, None))
        self.page(f"/{base}/{slug}/", title, desc, body, yaml_paths=[ev["_path"]], ld=ld, crumbs=crumbs,
                  sidebar=sidebar, extra_alt=[("application/json", f"/data/events/{slug}.json", "Event as JSON")])

        # narrative page
        if narr:
            with open(os.path.join(REPO, narr), encoding="utf-8") as fh:
                text = fh.read()
            text = re.sub(r"\A#\s+[^\n]*\n", "", text)    # the page supplies its own h1
            nbody = (f'<p class="eyebrow">Narrative · {E(fmt_range(p.get("start"), p.get("end")))}</p>'
                     f'<h1>{E(title)}: the story as the sources tell it</h1>'
                     f'<p class="btn-row"><a class="btn btn-ghost" href="/{base}/{E(slug)}/">Back to the event</a>'
                     f'<a class="btn btn-ghost" href="{E(self.gh_blob(narr))}">Markdown on GitHub</a></p>'
                     f'<article class="prose">{self.md(text, narr)}</article>')
            self.page(f"/{base}/{slug}/narrative/", f"{title}: narrative",
                      f"The chronology of {ev.get('title')} as the sources report it, every statement tied to a record.",
                      nbody, yaml_paths=[ev["_path"]], crumbs=crumbs[:-1] + [(title, f"/{base}/{slug}/"), ("Narrative", None)],
                      sidebar=self.ai_box(ev["id"]),
                      extra_alt=[("text/markdown", self.gh_raw(narr), "Narrative (Markdown)")],
                      og_type="article", ld=self.article_ld(f"{title}: narrative", f"/{base}/{slug}/narrative/", narr,
                                                            about=f"{self.base}/{base}/{slug}/#event"))

        # machine-readable event
        members = {g: [clean(self.by_id[m][1]) for m in lst or [] if m in self.by_id] for g, lst in mem.items()}
        payload = {"cite_as": f"xenograph:{ev['id']}@{self.release}", "release": self.release,
                   "repository": self.repo, "record_path": ev["_path"], "rules": self.gh_blob("AGENTS.md"),
                   "note": "Generated from the YAML records; the records in the repository win if they differ. "
                           "Reports, analyses and context facts are different kinds of record: keep them apart.",
                   "event": clean(ev), "members": members}
        if self.collection_of.get(ev["id"]):
            payload["in_collections"] = list(self.collection_of[ev["id"]])
        self.write(f"/data/events/{slug}.json", json.dumps(payload, ensure_ascii=False, indent=1, sort_keys=False) + "\n")

    # ------------------------------------------------------------------ collections
    def publisher_name(self, col):
        pub = col.get("publisher") or {}
        if pub.get("name"):
            return pub["name"]
        if pub.get("ref") in self.by_id:
            return self.title_of(pub["ref"])
        return pub.get("ref") or "Publisher not stated"

    def collection_stats(self, col):
        mem = col.get("members") or {}
        rels = col.get("releases") or []
        counted = [r["count"] for r in rels if isinstance(r.get("count"), int)]
        cf = col.get("conflicts") or []
        return {"files": sum(counted) if counted else None, "releases": len(rels),
                "documents": len(mem.get("documents") or []),
                "events": sum(1 for e in mem.get("events") or [] if not self.is_proceeding(self.by_id.get(e, ("", {}))[1])),
                "analyses": len(self.col_analyses.get(col["id"]) or []), "reports": len(mem.get("reports") or []),
                "people": len(mem.get("people") or []),
                "open": sum(1 for c in cf if c.get("status") == "open"),
                "settled": sum(1 for c in cf if c.get("status") != "open"),
                "questions": len(col.get("open_questions") or []), "timeline": len(col.get("timeline") or [])}

    def release_details_html(self, col):
        """One block per release (highlights, events with files in it, coverage, conflicts), then the
        'next release' note for an ongoing series. A release added to the record gets its block automatically."""
        mem = col.get("members") or {}
        evs = [e for e in mem.get("events") or [] if e in self.by_id]
        out = []
        for r in col.get("releases") or []:
            refs = set(r.get("refs") or [])
            cov = [e for e in evs if refs & (set(self.by_id[e][1].get("referenced_by") or [])
                                             | set((self.by_id[e][1].get("members") or {}).get("documents") or []))]
            parts = []
            if r.get("highlights"):
                parts.append("<ul>" + "".join(
                    f'<li>{E(h.get("text"))} ' + " ".join(self.rec_link(x) for x in h.get("refs") or []) + "</li>"
                    for h in r["highlights"]) + "</ul>")
            if cov:
                parts.append(f'<p><strong>Events with files in this release ({len(cov)}):</strong> '
                             + ", ".join(self.rec_link(e, title=True) for e in cov) + "</p>")
            if r.get("coverage"):
                parts.append("<p><strong>Coverage:</strong> " + ", ".join(self.rec_link(x, title=True) for x in r["coverage"]) + "</p>")
            if r.get("conflicts"):
                parts.append("<p><strong>Where sources disagree:</strong> " + ", ".join(f"<code>{E(x)}</code>" for x in r["conflicts"]) + "</p>")
            if not parts:
                continue
            head = f'{E(r.get("id"))}, {E(self.date_text(r.get("date")))}' + (f' ({E(r["count"])} files)' if r.get("count") is not None else "")
            out.append(f'<details class="release-detail" id="release-detail-{E(safe_id(str(r.get("id"))))}"><summary>{head}</summary>{"".join(parts)}</details>')
        rs = col.get("release_status") or {}
        if rs:
            nxt = len(col.get("releases") or []) + 1
            if rs.get("state") == "ongoing":
                txt = (f'<h3>Next release (R{nxt:02d} and later)</h3><p>The series is ongoing. No new release as of '
                       f'{E(self.date_text(rs.get("as_of")))}, when the publisher was last checked.'
                       + (f' Why more are expected: {E(rs["basis"])}.' if rs.get("basis") else "") + "</p>")
            else:
                txt = f'<h3>Further releases</h3><p>Status: {E(rs.get("state"))} (checked {E(self.date_text(rs.get("as_of")))}).</p>'
            if rs.get("cadence"):
                txt += f'<p><strong>Pace so far:</strong> {E(rs["cadence"])}</p>'
            ne = rs.get("next_expected") or {}
            if ne:
                txt += ('<p><strong>Next expected:</strong> ' + (E(self.date_text(ne)) if ne.get("status") == "known" else "not announced")
                        + (f' ({E(ne["note"])})' if ne.get("note") else "") + "</p>")
            if rs.get("watch"):
                txt += f'<p><strong>How a new release is caught:</strong> {E(rs["watch"])}</p>'
            out.append(f'<div class="release-next">{txt}</div>')
        return ('<h3>Release by release</h3>' + "".join(out)) if out else ""

    def collection_card(self, col):
        s = self.collection_stats(col)
        p = col.get("period") or {}
        meta = [E(COLLECTION_KIND.get(col.get("kind"), humanize(col.get("kind") or ""))), E(self.publisher_name(col))]
        if p.get("start"):
            meta.insert(0, f'<span class="mono">{E(fmt_range(p.get("start"), p.get("end")))}</span>')
        chips = []
        if s["files"] is not None:
            chips.append(f'<span class="chip">{s["files"]} files</span>')
        chips += [f'<span class="chip">{s["releases"]} release{"s" if s["releases"] != 1 else ""}</span>',
                  f'<span class="chip">{s["documents"]} documents recorded</span>',
                  f'<span class="chip">{s["events"]} event{"s" if s["events"] != 1 else ""} covered</span>',
                  f'<span class="chip">{s["analyses"]} analyses</span>']
        return f"""<li class="card event-card col-card">
<p class="event-meta">{DOT.join(meta)}</p>
<h3><a href="{self.rec_url(col['id'])}">{E(col.get('title') or col['id'])}</a></h3>
<p>{E(first_sentence(col.get('summary') or '', 300))}</p>
<p class="chips">{''.join(chips)}</p>
</li>"""

    def build_collections_index(self):
        cards = "".join(self.collection_card(c) for c in self.collections)
        lead = ("Bodies of records released or held together: government file releases, archives, databases and "
                "compilations. Each collection page lists its releases, the events its files cover, the analyses "
                "and critiques written about it, and where its sources disagree.")
        body = (f'<p class="eyebrow">Collections</p><h1>Collections</h1><p class="lead">{E(lead)}</p>'
                '<p class="muted small">A collection is filed by who released or holds it. The encounters its files '
                'describe are compiled as events, linked both ways. Inclusion in a collection is not a finding about '
                'any file.</p>'
                + (f'<ul class="event-list">{cards}</ul>' if cards else '<p class="muted">No collections yet.</p>'))
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Collections", "description": lead,
              "url": f"{self.base}/collections/"}
        self.page("/collections/", "Collections", lead, body, yaml_paths=[c["_path"] for c in self.collections],
                  ld=ld, crumbs=[("Home", "/"), ("Collections", None)], sidebar=self.ai_box())

    def build_collection(self, col):
        slug = self.col_slug(col["id"])
        mem = col.get("members") or {}
        s = self.collection_stats(col)
        p = col.get("period") or {}
        title = col.get("title") or col["id"]
        narr = self.narrative_path(col)
        summary_html = ""
        if narr:
            with open(os.path.join(REPO, narr), encoding="utf-8") as fh:
                m = re.search(r"^##\s+Summary\s*\n(.*?)(?=^##\s|\Z)", fh.read(), re.S | re.M)
            if m and m.group(1).strip():
                summary_html = self.md(m.group(1).strip(), narr)
        if not summary_html:
            summary_html = f"<p>{E(col.get('summary') or '')}</p>"
        eyebrow = ["Collection", COLLECTION_KIND.get(col.get("kind"), humanize(col.get("kind") or ""))]
        if p.get("start"):
            eyebrow.append(fmt_range(p.get("start"), p.get("end")))
        facts = [f'<span class="lbl">Publisher</span> {E(self.publisher_name(col))}']
        if col.get("url"):
            facts.append(f'<span class="lbl">Published at</span> <a href="{E(col["url"])}" rel="nofollow noopener">'
                         f'{E(col["url"])}</a>')
        if col.get("source") in self.by_id:
            facts.append(f'<span class="lbl">Source datasheet</span> {self.rec_link(col["source"], title=True)}')
        cov = col.get("coverage") or {}
        if cov.get("incidents_from") or cov.get("incidents_to"):
            facts.append(f'<span class="lbl">Incidents</span> {E(fmt_range(cov.get("incidents_from"), cov.get("incidents_to")))}')
        if cov.get("agencies"):
            facts.append(f'<span class="lbl">Agencies</span> {E(", ".join(cov["agencies"]))}')
        if cov.get("places"):
            facts.append(f'<span class="lbl">Places</span> {E(", ".join(cov["places"]))}')
        links = []
        if narr:
            links.append(f'<a class="btn" href="/collections/{E(slug)}/narrative/">Read the full narrative</a>')
        if col.get("write_up") and os.path.exists(os.path.join(REPO, col["write_up"])):
            links.append(f'<a class="btn btn-ghost" href="{E(self.gh_blob(col["write_up"]))}">Write-up on GitHub</a>')
        links.append(f'<a class="btn btn-ghost" href="{E(self.gh_blob(col["_path"]))}">Collection record (YAML) on GitHub</a>')
        links.append(f'<a class="btn btn-ghost" href="/data/collections/{E(slug)}.json">Collection as JSON</a>')

        sections = []
        # releases
        rels = col.get("releases") or []
        if rels:
            rows = []
            for r in rels:
                refs = [x for x in r.get("refs") or []]
                name = E(r.get("id")) + (f' <span class="small muted">{E(r["title"])}</span>' if r.get("title") else "")
                if r.get("url"):
                    name += f' <a class="small" href="{E(r["url"])}" rel="nofollow noopener">source page</a>'
                rows.append(f'<tr><th scope="row" id="release-{E(safe_id(str(r.get("id"))))}">{name}</th>'
                            f'<td class="mono">{E(self.date_text(r.get("date")))}</td>'
                            f'<td>{E(r.get("count")) if r.get("count") is not None else ""}</td>'
                            f'<td>{len(refs)}</td><td>{E(r.get("note") or "")}</td></tr>')
            files = f' The publisher\'s counts add up to {s["files"]} files.' if s["files"] is not None else ""
            sections.append(("releases", "Releases",
                             f'<p class="intro">{len(rels)} release{"s" if len(rels) != 1 else ""}, as the publisher '
                             f'labels them.{E(files)}</p><div class="table-wrap"><table class="releases"><thead><tr>'
                             '<th scope="col">Release</th><th scope="col">Date</th><th scope="col">Files</th>'
                             '<th scope="col">Records here</th><th scope="col">Note</th></tr></thead>'
                             f'<tbody>{"".join(rows)}</tbody></table></div>' + self.release_details_html(col)))
        # events covered
        evs = [e for e in mem.get("events") or [] if e in self.by_id]
        enc = [e for e in evs if not self.is_proceeding(self.by_id[e][1])]
        procs = [e for e in evs if self.is_proceeding(self.by_id[e][1])]
        ev_cards = "".join(self.event_card(self.by_id[e][1]) for e in sorted(
            enc, key=lambda e: (self.period_key(self.by_id[e][1]), e)))
        sections.append(("events", "Events covered",
                         '<p class="intro">Encounters compiled as events whose records draw on this collection\'s files. '
                         'Each event page links back here.</p>'
                         + (f'<ul class="event-list">{ev_cards}</ul>' if ev_cards else
                            '<p class="muted">No events linked yet.</p>')))
        if procs:
            sections.append(("proceedings", "Hearings and briefings",
                             '<p class="intro">Hearings, briefings or press conferences tied to this collection, such as '
                             'a release announcement.</p><ul class="event-list">'
                             + "".join(self.event_card(self.by_id[e][1]) for e in sorted(
                                 procs, key=lambda e: (self.period_key(self.by_id[e][1]), e))) + "</ul>"))
        sections.append(("analyses", "Analyses and critiques",
                         '<p class="intro">Attributed analyses of the collection or of how it was released, shown side '
                         'by side. None is presented as the answer. Listed by date.</p>'
                         + self.analyses_html(self.col_analyses.get(col["id"]))))
        if col.get("timeline"):
            sections.append(("timeline", "Timeline", self.timeline_html(col.get("timeline"))))
        sections.append(("conflicts", "Where the sources disagree", self.conflicts_html(col.get("conflicts"))))
        drift = self.drift_html(col.get("narrative_drift"))
        if drift:
            sections.append(("drift", "How the story changed", drift))
        oqs = self.questions_html(col.get("open_questions"))
        if oqs:
            sections.append(("questions", "Open questions", oqs))
        # documents grouped by release
        docs = [d for d in mem.get("documents") or [] if d in self.by_id and self.by_id[d][0] == "document"]
        placed, groups = set(), []
        for r in rels:
            in_rel = [d for d in r.get("refs") or [] if d in self.by_id and self.by_id[d][0] == "document"]
            placed.update(in_rel)
            if in_rel:
                lis = "".join(self.doc_li(d, self.doc_status(d)) for d in sorted(in_rel, key=self.doc_sort_key))
                groups.append(f'<h3 class="src-h">{E(r.get("id"))}{(SEP + E(r["title"])) if r.get("title") else ""} '
                              f'({len(in_rel)})</h3><ul class="doc-list">{lis}</ul>')
        rest = [d for d in docs if d not in placed]
        if rest:
            lis = "".join(self.doc_li(d, self.doc_status(d)) for d in sorted(rest, key=self.doc_sort_key))
            groups.append(f'<h3 class="src-h">{"Not assigned to a release" if rels else "Documents"} ({len(rest)})</h3>'
                          f'<ul class="doc-list">{lis}</ul>')
        all_docs = sorted(set(docs) | placed)
        counts = "".join(f'<div><dt>{avail_badge(st)}</dt><dd>{n}</dd></div>' for st, n in sorted(
            Counter(self.doc_status(d) or "not_given" for d in all_docs).items(),
            key=lambda kv: (AVAIL_ORDER + [kv[0]]).index(kv[0])))
        sections.append(("documents", "Documents",
                         f'<p class="intro">{len(all_docs)} documents recorded in the archive, grouped by release, each '
                         'with how far it has been checked.</p>'
                         + (f'<dl class="avail-counts">{counts}</dl>{"".join(groups)}' if all_docs else
                            '<p class="muted">No documents recorded yet.</p>')))
        other = []
        for grp, lbl in (("reports", "Reports"), ("people", "People")):
            ids = [x for x in mem.get(grp) or [] if x in self.by_id]
            if ids:
                other.append(f'<h3>{lbl} ({len(ids)})</h3><ul class="plain-list">'
                             + "".join(f"<li>{self.rec_link(x, title=True)}</li>" for x in ids) + "</ul>")
        if other:
            sections.append(("other", "Reports and people",
                             '<p class="intro">Private people appear only by role and pseudonymous ID.</p>' + "".join(other)))

        toc = "".join(f'<li><a href="#{k}">{E(h)}</a></li>' for k, h, _ in sections)
        body = f"""<p class="eyebrow">{E(SEP.join(eyebrow))}</p>
<h1>{E(title)}</h1>
<div class="summary">{summary_html}</div>
<p class="small col-facts">{DOT.join(facts)}</p>
<p class="btn-row">{''.join(links)}</p>{self.claims_topics_html(col["id"])}
<nav class="toc" aria-label="On this page"><ul>{toc}</ul></nav>
""" + "".join(f'<section class="block" id="{k}" aria-labelledby="{k}-h"><h2 id="{k}-h">{E(h)}</h2>{c}</section>'
              for k, h, c in sections)
        glance = ([("Files (publisher's count)", s["files"])] if s["files"] is not None else []) + [
            ("Releases", s["releases"]), ("Documents recorded", s["documents"]), ("Events covered", s["events"]),
            ("Analyses", s["analyses"]), ("Open conflicts", s["open"]), ("Settled conflicts", s["settled"]),
            ("Open questions", s["questions"]), ("Timeline entries", s["timeline"])]
        sidebar = (f'<section class="side-box" aria-labelledby="glance-h"><h2 id="glance-h" class="side-h">At a glance</h2>'
                   f'<dl class="glance">' + "".join(f"<div><dt>{E(k)}</dt><dd>{v}</dd></div>" for k, v in glance) +
                   "</dl></section>" + self.ai_box(col["id"]))
        desc = col.get("summary") or title
        ld = {"@context": "https://schema.org", "@type": "Dataset", "name": title, "description": desc,
              "url": f"{self.base}/collections/{slug}/", "identifier": col["id"], "license": CC_BY,
              "isAccessibleForFree": True, "version": self.release,
              "creator": {"@type": "Organization" if (col.get("publisher") or {}).get("type") == "organization"
                          else "Person", "name": self.publisher_name(col)},
              "isPartOf": {"@type": "Dataset", "name": "The Xenograph", "url": self.base + "/"},
              "citation": f"xenograph:{col['id']}@{self.release}",
              "distribution": [
                  {"@type": "DataDownload", "encodingFormat": "application/json",
                   "contentUrl": f"{self.base}/data/collections/{slug}.json"},
                  {"@type": "DataDownload", "encodingFormat": "application/yaml", "contentUrl": self.gh_raw(col["_path"])}]}
        if p.get("start"):
            ld["temporalCoverage"] = f"{p.get('start')}/{p.get('end') or '..'}"
        crumbs = [("Home", "/"), ("Collections", "/collections/"), (title, None)]
        self.page(f"/collections/{slug}/", title, desc, body, yaml_paths=[col["_path"]], ld=ld, crumbs=crumbs,
                  sidebar=sidebar,
                  extra_alt=[("application/json", f"/data/collections/{slug}.json", "Collection as JSON")])

        if narr:
            with open(os.path.join(REPO, narr), encoding="utf-8") as fh:
                text = fh.read()
            text = re.sub(r"\A#\s+[^\n]*\n", "", text)    # the page supplies its own h1
            nbody = (f'<p class="eyebrow">Narrative{SEP}{E(COLLECTION_KIND.get(col.get("kind"), ""))}</p>'
                     f'<h1>{E(title)}: the story as the sources tell it</h1>'
                     f'<p class="btn-row"><a class="btn btn-ghost" href="/collections/{E(slug)}/">Back to the collection</a>'
                     f'<a class="btn btn-ghost" href="{E(self.gh_blob(narr))}">Markdown on GitHub</a></p>'
                     f'<article class="prose">{self.md(text, narr)}</article>')
            self.page(f"/collections/{slug}/narrative/", f"{title}: narrative",
                      f"The story of {title} as the sources report it, every statement tied to a record.",
                      nbody, yaml_paths=[col["_path"]],
                      crumbs=[("Home", "/"), ("Collections", "/collections/"), (title, f"/collections/{slug}/"),
                              ("Narrative", None)],
                      sidebar=self.ai_box(col["id"]),
                      extra_alt=[("text/markdown", self.gh_raw(narr), "Narrative (Markdown)")],
                      og_type="article", ld=self.article_ld(f"{title}: narrative", f"/collections/{slug}/narrative/",
                                                            narr, about=f"{self.base}/collections/{slug}/"))

        members = {g: [clean(self.by_id[m][1]) for m in lst or [] if m in self.by_id and g != "events"]
                   for g, lst in mem.items()}
        members["events"] = [{"id": e, "title": self.by_id[e][1].get("title"),
                              "page": f"{self.base}{self.rec_url(e)}"} for e in evs]
        members["analyses_about"] = [clean(self.by_id[a][1]) for a in self.col_analyses.get(col["id"]) or []
                                     if a in self.by_id and a not in (mem.get("analyses") or [])]
        payload = {"cite_as": f"xenograph:{col['id']}@{self.release}", "release": self.release,
                   "repository": self.repo, "record_path": col["_path"], "rules": self.gh_blob("AGENTS.md"),
                   "note": "Generated from the YAML records; the records in the repository win if they differ. "
                           "Events are listed by id and page; their own JSON files hold their records.",
                   "collection": clean(col), "members": members}
        self.write(f"/data/collections/{slug}.json",
                   json.dumps(payload, ensure_ascii=False, indent=1, sort_keys=False) + "\n")

    # ------------------------------------------------------------------ claims and topics
    def claim_card(self, cl):
        fa = cl.get("first_appeared") or {}
        meta = [E(CLAIM_KIND.get(cl.get("kind"), humanize(cl.get("kind") or "")))]
        if fa.get("date"):
            meta.insert(0, f'<span class="mono">first found {E(self.date_text(fa["date"]))}</span>')
        chips = [f'<span class="chip">{len(cl.get("versions") or [])} versions</span>',
                 f'<span class="chip">{len(cl.get("proponents") or []) + len(cl.get("critics") or []) + len(cl.get("other_analyses") or [])} analyses</span>',
                 f'<span class="chip">{len(cl.get("status_notes") or [])} official or research answers</span>']
        return f"""<li class="card event-card claim-card">
<p class="event-meta">{DOT.join(meta)}</p>
<h3><a href="{self.rec_url(cl['id'])}">{E(cl.get('title') or cl['id'])}</a></h3>
<p>{E(first_sentence(cl.get('statement') or '', 300))}</p>
<p class="chips">{''.join(chips)}</p>
</li>"""

    def topic_card(self, tp):
        mem = tp.get("members") or {}
        chips = [f'<span class="chip">{len(mem.get(g) or [])} {lbl}</span>' for g, lbl in
                 (("claims", "claims"), ("events", "events"), ("documents", "documents"))]
        chips.append(f'<span class="chip chip-quiet">{len(tp.get("gaps") or [])} gaps to fill</span>')
        return f"""<li class="card event-card topic-card">
<p class="event-meta">Topic</p>
<h3><a href="{self.rec_url(tp['id'])}">{E(tp.get('title') or tp['id'])}</a></h3>
<p>{E(first_sentence(tp.get('summary') or '', 300))}</p>
<p class="chips">{''.join(chips)}</p>
</li>"""

    def ref_items(self, refs):
        out = []
        for rf in refs or []:
            st = self.doc_status(rf)
            out.append(f"<li>{self.rec_link(rf, title=True)} "
                       + (self.doc_badge(rf) if st else badge(TYPE_LABEL.get(self.by_id.get(rf, ('',))[0], "record"), "plain"))
                       + "</li>")
        return "".join(out)

    def src_line(self, ref, pages=None, extra=()):
        if not ref:
            return ""
        st = self.doc_status(ref)
        bits = [self.rec_link(ref, title=True)] + ([f'<span class="small muted">p. {E(pages)}</span>'] if pages else [])
        if st:
            bits.append(self.doc_badge(ref))
        bits += [self.rec_link(x) for x in extra]
        return '<p class="small"><span class="lbl">Source</span> ' + " ".join(bits) + "</p>"

    def side_page(self, path, title, desc, body, rec, glance, crumbs, kind):
        sidebar = (f'<section class="side-box" aria-labelledby="glance-h"><h2 id="glance-h" class="side-h">At a glance</h2>'
                   f'<dl class="glance">' + "".join(f"<div><dt>{E(k)}</dt><dd>{v}</dd></div>" for k, v in glance) +
                   "</dl></section>" + self.ai_box(rec["id"]))
        slug = self.pfx_slug(rec["id"])
        ld = {"@context": "https://schema.org", "@type": "CreativeWork", "name": title, "description": desc,
              "identifier": rec["id"], "url": f"{self.base}{path}", "license": CC_BY, "genre": TYPE_LABEL[kind],
              "citation": f"xenograph:{rec['id']}@{self.release}", "version": self.release,
              "isPartOf": {"@type": "Dataset", "name": "The Xenograph", "url": self.base + "/"},
              "encoding": [{"@type": "MediaObject", "encodingFormat": "application/json",
                            "contentUrl": f"{self.base}/data/{kind}s/{slug}.json"},
                           {"@type": "MediaObject", "encodingFormat": "application/yaml",
                            "contentUrl": self.gh_raw(rec["_path"])}]}
        self.page(path, title, desc, body, yaml_paths=[rec["_path"]], ld=ld, crumbs=crumbs, sidebar=sidebar,
                  extra_alt=[("application/json", f"/data/{kind}s/{slug}.json", f"{TYPE_LABEL[kind]} as JSON")])

    def json_payload(self, kind, rec, members):
        slug = self.pfx_slug(rec["id"])
        payload = {"cite_as": f"xenograph:{rec['id']}@{self.release}", "release": self.release,
                   "repository": self.repo, "record_path": rec["_path"], "rules": self.gh_blob("AGENTS.md"),
                   "note": "Generated from the YAML records; the records in the repository win if they differ. A claim "
                           "or topic holds no verdict: official and research answers are attributed, like the claim.",
                   kind: clean(rec), "members": members}
        self.write(f"/data/{kind}s/{slug}.json", json.dumps(payload, ensure_ascii=False, indent=1, sort_keys=False) + "\n")

    def build_topics_index(self):
        lead = ("Topics are the big subjects as UFO and encounter literature uses them: a hub for each, with the claims "
                "about it, the events and documents that belong to it, and what the archive does not have yet.")
        body = (f'<p class="eyebrow">Topics</p><h1>Topics</h1><p class="lead">{E(lead)}</p>'
                '<p class="muted small">A topic page summarizes; the records it lists hold the detail. Mainstream '
                'background (history, science) is pointed to, not rewritten.</p>'
                + (f'<ul class="event-list">{"".join(self.topic_card(t) for t in self.topics)}</ul>' if self.topics
                   else '<p class="muted">No topics yet.</p>'))
        self.page("/topics/", "Topics", lead, body, yaml_paths=[t["_path"] for t in self.topics],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Topics", "description": lead,
                      "url": f"{self.base}/topics/"}, crumbs=[("Home", "/"), ("Topics", None)], sidebar=self.ai_box())

    def build_claims_index(self):
        lead = ("Theories, allegations, testimony claims, legends and identifications, recorded the way events are: "
                "every version, where it first appeared, who holds it and who disputes it. The archive gives no verdict.")
        rows = []
        for cl in self.claims:
            fa = cl.get("first_appeared") or {}
            tops = ", ".join(f'<a href="{self.rec_url(t)}">{E(self.title_of(t))}</a>' for t in cl.get("topics") or [] if t in self.by_id)
            rows.append(f'<tr><td class="mono">{E(self.date_text(fa.get("date")))}</td>'
                        f'<th scope="row"><a href="{self.rec_url(cl["id"])}">{E(cl.get("title") or cl["id"])}</a></th>'
                        f'<td>{E(CLAIM_KIND.get(cl.get("kind"), cl.get("kind")))}</td><td>{len(cl.get("versions") or [])}</td>'
                        f'<td>{tops}</td></tr>')
        table = ('<div class="table-wrap"><table class="data"><thead><tr><th scope="col">First found</th>'
                 '<th scope="col">Claim</th><th scope="col">Kind</th><th scope="col">Versions</th><th scope="col">Topics</th>'
                 f'</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')
        body = (f'<p class="eyebrow">Claims</p><h1>Claims</h1><p class="lead">{E(lead)}</p>'
                '<p class="muted small">Arguments for and against a claim are attributed analyses with the same '
                'structure and weight. Where officials, courts or science have answered, that answer is attributed too.</p>'
                + (table if rows else '<p class="muted">No claims yet.</p>'))
        self.page("/claims/", "Claims", lead, body, yaml_paths=[c["_path"] for c in self.claims],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Claims", "description": lead,
                      "url": f"{self.base}/claims/"}, crumbs=[("Home", "/"), ("Claims", None)], sidebar=self.ai_box())

    def build_claim(self, cl):
        slug = self.pfx_slug(cl["id"])
        title = cl.get("title") or cl["id"]
        fa = cl.get("first_appeared") or {}
        facts = [f'<span class="lbl">Kind</span> {E(CLAIM_KIND.get(cl.get("kind"), cl.get("kind")))}']
        if fa:
            facts.append(f'<span class="lbl">First found</span> {E(self.date_text(fa.get("date")))}'
                         + (f' ({E(humanize(fa["medium"]))})' if fa.get("medium") else "") + f' in {self.rec_link(fa.get("ref"), title=True)}'
                         + (f' <span class="small muted">p. {E(fa["pages"])}</span>' if fa.get("pages") else ""))
        tr = cl.get("traces_to") or {}
        if tr:
            facts.append(f'<span class="lbl">Traces back to</span> {E(TRACES_LABEL.get(tr.get("kind"), tr.get("kind")))}'
                         + (f' ({self.rec_link(tr["ref"], title=True)})' if tr.get("ref") else ""))
        if cl.get("aliases"):
            facts.append(f'<span class="lbl">Also called</span> {E("; ".join(cl["aliases"]))}')
        notes = ""
        if fa.get("note"):
            notes += f'<p class="small muted">{E(fa["note"])}</p>'
        if tr.get("note"):
            notes += f'<p class="small muted">{E(tr["note"])}</p>'
        for c in cl.get("cautions") or []:
            notes += f'<p class="note">{E(humanize(c.get("kind")))}: {E(c.get("note"))}</p>'
        sections = []
        orig = []
        for o in cl.get("originators") or []:
            orig.append(f'<li>{self.person_link(o.get("ref"))}' + (f' <span class="small">{E(o["role"])}</span>' if o.get("role") else "")
                        + (f'<p class="small">{E(o["note"])}</p>' if o.get("note") else "")
                        + '<p class="small"><span class="lbl">Shown in</span> ' + " ".join(self.rec_link(x) for x in o.get("refs") or []) + "</p></li>")
        sections.append(("originators", "Who put it forward",
                         '<p class="intro">The people the sources name as originating the claim. Living people appear '
                         'only through what they said publicly or what was publicly reported.</p>'
                         + (f'<ul class="oq-list">{"".join(orig)}</ul>' if orig else '<p class="muted">Not recorded yet.</p>')))
        vers = []
        for v in cl.get("versions") or []:
            by = f' {self.person_link(v["by"])}' if v.get("by") else ""
            vers.append(f'<li class="tl-item"><p class="tl-when mono">{E(self.date_text(v.get("date")))}</p>'
                        f'<p class="tl-what">{E(v.get("summary"))}</p>'
                        + (f'<p class="small"><span class="lbl">By</span>{by}</p>' if by else "")
                        + (f'<p class="small">{E(v["notes"])}</p>' if v.get("notes") else "")
                        + self.src_line(v.get("ref"), v.get("pages"), v.get("refs") or []) + "</li>")
        sections.append(("versions", "How the claim changed",
                         '<p class="intro">Each telling that added, dropped or changed something, in date order, with its source.</p>'
                         + (f'<ol class="timeline">{"".join(vers)}</ol>' if vers else '<p class="muted">Not recorded yet.</p>')))
        sides = {}
        for key in ("proponents", "critics", "other_analyses"):
            for a in cl.get(key) or []:
                sides.setdefault(a, key)
        sections.append(("analyses", "Arguments for and against",
                         '<p class="intro">Attributed analyses, by date, each labelled with the side it argues. They have '
                         'the same structure and weight; none is presented as the answer.</p>'
                         + self.analyses_html(list(sides), sides=sides)))
        sts = []
        for x in cl.get("status_notes") or []:
            who = E(x.get("who")) + (f' {self.person_link(x["person"])}' if x.get("person") else "")
            sts.append(f'<li class="card stmt"><p class="ana-author">{who}'
                       + (f' <span class="mono small">{E(self.date_text(x["date"]))}</span>' if x.get("date") else "") + "</p>"
                       f'<p>{E(x.get("summary"))}</p>' + self.src_line(x.get("ref"), x.get("pages"))
                       + (f'<p class="small"><span class="lbl">Analysis</span> {self.rec_link(x["analysis"], title=True)}</p>' if x.get("analysis") else "")
                       + "</li>")
        sections.append(("answers", "What officials, courts and researchers have said",
                         '<p class="intro">Answers from official bodies, courts, scientists and researchers, each '
                         'attributed to who gave it. They sit next to the case for the claim; the archive adds no verdict.</p>'
                         + (f'<ul class="rep-list">{"".join(sts)}</ul>' if sts else '<p class="muted">None recorded yet.</p>')))
        rel = cl.get("relies_on") or []
        sections.append(("relies-on", "What the claim draws on",
                         '<p class="intro">Events, reports and documents the claim relies on. Each of them links back here.</p>'
                         + (f'<ul class="refs plain-list">{self.ref_items(rel)}</ul>' if rel else '<p class="muted">None recorded yet.</p>')))
        rc = cl.get("related_claims") or []
        if rc or cl.get("topics"):
            parts = ""
            if rc:
                parts += "<h3>Related claims</h3><ul class=\"plain-list\">" + "".join(
                    f'<li>{E(humanize(x.get("relation")))}: {self.rec_link(x.get("ref"), title=True)}'
                    + (f' <span class="small muted">{E(x["note"])}</span>' if x.get("note") else "") + "</li>" for x in rc) + "</ul>"
            if cl.get("topics"):
                parts += "<h3>Topics</h3><ul class=\"plain-list\">" + "".join(
                    f"<li>{self.rec_link(t, title=True)}</li>" for t in cl["topics"]) + "</ul>"
            sections.append(("related", "Related claims and topics", parts))
        if cl.get("conflicts"):
            sections.append(("conflicts", "Where the sources disagree", self.conflicts_html(cl.get("conflicts"))))
        drift = self.drift_html(cl.get("narrative_drift"))
        if drift:
            sections.append(("drift", "How the story changed in the telling", drift))
        oqs = self.questions_html(cl.get("open_questions"))
        if oqs:
            sections.append(("questions", "Open questions", oqs))
        toc = "".join(f'<li><a href="#{k}">{E(h)}</a></li>' for k, h, _ in sections)
        body = f"""<p class="eyebrow">{E(SEP.join(["Claim", CLAIM_KIND.get(cl.get("kind"), "")]))}</p>
<h1>{E(title)}</h1>
<div class="summary"><p>{E(cl.get('statement') or '')}</p></div>
<p class="note">A claim is recorded, not judged: this page says what is claimed and by whom, how it changed, and what others have answered, each tied to its source.</p>
<p class="small col-facts">{DOT.join(facts)}</p>{notes}
<p class="btn-row"><a class="btn btn-ghost" href="{E(self.gh_blob(cl["_path"]))}">Claim record (YAML) on GitHub</a><a class="btn btn-ghost" href="/data/claims/{E(slug)}.json">Claim as JSON</a></p>{self.claims_topics_html(cl["id"])}
<nav class="toc" aria-label="On this page"><ul>{toc}</ul></nav>
""" + "".join(f'<section class="block" id="{k}" aria-labelledby="{k}-h"><h2 id="{k}-h">{E(h)}</h2>{c}</section>'
              for k, h, c in sections)
        glance = [("Kind", E(CLAIM_KIND.get(cl.get("kind"), ""))), ("Versions", len(cl.get("versions") or [])),
                  ("Analyses for", len(cl.get("proponents") or [])), ("Analyses against", len(cl.get("critics") or [])),
                  ("Other analyses", len(cl.get("other_analyses") or [])),
                  ("Official / research answers", len(cl.get("status_notes") or [])), ("Draws on", len(rel)),
                  ("Open questions", len(cl.get("open_questions") or []))]
        crumbs = [("Home", "/"), ("Claims", "/claims/"), (title, None)]
        self.side_page(f"/claims/{slug}/", title, cl.get("statement") or title, body, cl, glance, crumbs, "claim")
        self.json_payload("claim", cl, {
            "analyses": [clean(self.by_id[a][1]) for a in sides if a in self.by_id],
            "relies_on": [{"id": x, "type": self.by_id[x][0], "title": self.title_of(x), "page": f"{self.base}{self.rec_url(x)}"}
                          for x in rel if x in self.by_id]})

    def build_topic(self, tp):
        slug = self.pfx_slug(tp["id"])
        title = tp.get("title") or tp["id"]
        mem = tp.get("members") or {}
        sections = []
        for i, sc in enumerate(tp.get("sections") or []):
            sections.append((f"s{i + 1}", sc.get("heading"),
                             f'<p>{E(sc.get("text"))}</p><p class="small"><span class="lbl">Records</span> '
                             + " ".join(self.rec_link(x) for x in sc.get("refs") or []) + "</p>"))
        cls = [c for c in mem.get("claims") or [] if c in self.by_id]
        sections.append(("claims", "Claims",
                         '<p class="intro">Theories, allegations and accounts about the topic, each with its versions, '
                         'its first appearance and the arguments on each side.</p>'
                         + (f'<ul class="event-list">{"".join(self.claim_card(self.by_id[c][1]) for c in cls)}</ul>' if cls
                            else '<p class="muted">No claims recorded yet.</p>')))
        evs = [e for e in mem.get("events") or [] if e in self.by_id]
        if evs:
            sections.append(("events", "Events",
                             '<p class="intro">Encounters, hearings and releases that belong to the topic. Each event page '
                             'links back here.</p><ul class="event-list">'
                             + "".join(self.event_card(self.by_id[e][1]) for e in sorted(evs, key=lambda e: (self.period_key(self.by_id[e][1]), e)))
                             + "</ul>"))
        if tp.get("timeline"):
            sections.append(("timeline", "Timeline", self.timeline_html(tp.get("timeline"))))
        ana = [a for a in mem.get("analyses") or [] if a in self.by_id]
        if ana:
            sections.append(("analyses", "Analyses",
                             '<p class="intro">Attributed analyses that bear on the topic as a whole, side by side, by date.</p>'
                             + self.analyses_html(ana)))
        cols = [c for c in mem.get("collections") or [] if c in self.by_id]
        if cols:
            sections.append(("collections", "Collections",
                             f'<ul class="event-list">{"".join(self.collection_card(self.by_id[c][1]) for c in cols)}</ul>'))
        docs = [d for d in mem.get("documents") or [] if d in self.by_id]
        if docs:
            sections.append(("documents", "Documents",
                             f'<p class="intro">{len(docs)} documents, grouped by how far they have been checked.</p>'
                             + self.docs_by_status_html(docs)))
        ppl = [p for p in mem.get("people") or [] if p in self.by_id]
        if ppl:
            sections.append(("people", "People",
                             '<p class="intro">Public figures tied to the topic, by name only for what they said or did '
                             'publicly. Private people appear by role and pseudonymous ID.</p><ul class="plain-list">'
                             + "".join(f"<li>{self.rec_link(p, title=True)}</li>" for p in ppl) + "</ul>"))
        bg = tp.get("background") or []
        if bg:
            lis = []
            for b in bg:
                link = self.rec_link(b["ref"], title=True) if b.get("ref") else (
                    f'<a href="{E(b["url"])}" rel="nofollow noopener"><cite>{E(b.get("label"))}</cite></a>')
                lis.append(f"<li>{link}" + (f' <span class="small muted">{E(b["note"])}</span>' if b.get("note") else "") + "</li>")
            sections.append(("background", "Background elsewhere",
                             '<p class="intro">Mainstream background the archive points to rather than rewrites.</p>'
                             f'<ul class="plain-list">{"".join(lis)}</ul>'))
        gaps = tp.get("gaps") or []
        glis = "".join(f'<li><p>{badge(humanize(g.get("kind")), "muted")} <strong>{E(g.get("label"))}</strong></p>'
                       + (f'<p class="small">{E(g["note"])}</p>' if g.get("note") else "")
                       + (f'<p class="small"><span class="lbl">Starting points</span> ' + " ".join(self.rec_link(x) for x in g["refs"]) + "</p>" if g.get("refs") else "")
                       + "</li>" for g in gaps)
        sections.append(("gaps", "Not in the archive yet",
                         '<p class="intro">What the topic touches that has not been compiled yet. Each item is queued '
                         'for later work; nothing here has been checked.</p>'
                         + (f'<ul class="oq-list">{glis}</ul>' if glis else '<p class="muted">No gaps listed.</p>')))
        oqs = self.questions_html(tp.get("open_questions"))
        if oqs:
            sections.append(("questions", "Open questions", oqs))
        rt = [t for t in tp.get("related_topics") or [] if t in self.by_id]
        if rt:
            sections.append(("related", "Related topics", '<ul class="plain-list">' + "".join(
                f"<li>{self.rec_link(t, title=True)}</li>" for t in rt) + "</ul>"))
        toc = "".join(f'<li><a href="#{k}">{E(h)}</a></li>' for k, h, _ in sections)
        aka = f'<p class="small"><span class="lbl">Also called</span> {E("; ".join(tp["aliases"]))}</p>' if tp.get("aliases") else ""
        body = f"""<p class="eyebrow">Topic</p>
<h1>{E(title)}</h1>
<div class="summary"><p>{E(tp.get('summary') or '')}</p></div>{aka}
<p class="note"><strong>Scope.</strong> {E(tp.get('scope_note') or '')}</p>
<p class="btn-row"><a class="btn btn-ghost" href="{E(self.gh_blob(tp["_path"]))}">Topic record (YAML) on GitHub</a><a class="btn btn-ghost" href="/data/topics/{E(slug)}.json">Topic as JSON</a></p>{self.claims_topics_html(tp["id"])}
<nav class="toc" aria-label="On this page"><ul>{toc}</ul></nav>
""" + "".join(f'<section class="block" id="{k}" aria-labelledby="{k}-h"><h2 id="{k}-h">{E(h)}</h2>{c}</section>'
              for k, h, c in sections)
        glance = [(lbl, len(mem.get(g) or [])) for g, lbl in (("claims", "Claims"), ("events", "Events"),
                  ("documents", "Documents"), ("people", "People"), ("collections", "Collections"), ("analyses", "Analyses"))]
        glance += [("Gaps to fill", len(gaps)), ("Timeline entries", len(tp.get("timeline") or []))]
        crumbs = [("Home", "/"), ("Topics", "/topics/"), (title, None)]
        self.side_page(f"/topics/{slug}/", title, tp.get("summary") or title, body, tp, glance, crumbs, "topic")
        self.json_payload("topic", tp, {
            "claims": [clean(self.by_id[c][1]) for c in cls],
            "events": [{"id": e, "title": self.by_id[e][1].get("title"), "page": f"{self.base}{self.rec_url(e)}"} for e in evs],
            "documents": [clean(self.by_id[d][1]) for d in docs],
            "people": [clean(self.by_id[p][1]) for p in ppl],
            "collections": [{"id": c, "title": self.by_id[c][1].get("title"), "page": f"{self.base}{self.rec_url(c)}"} for c in cols],
            "analyses": [clean(self.by_id[a][1]) for a in ana]})

    # ------------------------------------------------------------------ records
    def render_value(self, v, key=None, parent=None, self_id=None):
        if isinstance(v, dict):
            if not v:
                return '<span class="muted">none</span>'
            return '<dl class="kv">' + "".join(
                f"<div><dt>{E(humanize(k))}</dt><dd>{self.render_value(x, k, v, self_id)}</dd></div>"
                for k, x in v.items()) + "</dl>"
        if isinstance(v, list):
            if not v:
                return '<span class="muted">none</span>'
            if all(not isinstance(x, (dict, list)) for x in v):
                return '<span class="inline-list">' + ", ".join(self.render_value(x, key, parent, self_id) for x in v) + "</span>"
            return '<ul class="kv-list">' + "".join(f"<li>{self.render_value(x, key, parent, self_id)}</li>" for x in v) + "</ul>"
        if isinstance(v, bool):
            return "yes" if v else "no"
        if v is None:
            return '<span class="muted">not given</span>'
        s = str(v)
        if s != self_id and (s in self.by_id or s in self.sub_anchor):
            return self.rec_link(s, title=True)
        if key in VERBATIM_KEYS:
            if isinstance(parent, dict) and parent.get("verbatim") is False:
                return f'<span class="as-written">{E(s)}</span> <span class="muted small">(paraphrase)</span>'
            return f'<q class="as-written">{E(s)}</q>'
        if key == "title" and self_id in self.by_id and self.by_id[self_id][0] == "document":
            return f"<cite>{E(s)}</cite>"      # a document's own title is source wording
        if re.match(r"^https?://\S+$", s):
            return f'<a href="{E(s)}" rel="nofollow noopener">{E(s)}</a>'
        return E(s)

    def build_record(self, rid):
        t, r = self.by_id[rid]
        title = self.title_of(rid)
        lead = r.get("summary") or r.get("fact") or r.get("description") or ""
        notes = []
        if t == "person" and r.get("public") is not True:
            notes.append("A private individual or group: shown only by role and pseudonymous ID. "
                         "Do not try to identify them from linked documents.")
        if t == "person" and r.get("minor"):
            notes.append("A minor. Never named in this archive.")
        if t == "analysis":
            notes.append("One attributed interpretation, not a fact about the report. Other analyses may point "
                         "elsewhere; see the event page for all of them side by side.")
        if t == "context":
            notes.append("A context fact says what else was present. It does not say what anything was.")
        if t == "document":
            st = self.doc_status(rid)
            part = self.pages_read(rid)
            if part:
                notes.append(f"Availability: {AVAIL_LABEL.get(st, st)}, in part only. Read: {part}. Nothing else in "
                             "this work has been checked; a citation of it carries its own verification.")
            else:
                notes.append(f"Availability: {AVAIL_LABEL.get(st, st)}. {self.avail_def.get(st, '')}")
        events = self.member_of.get(rid, [])
        ev_html = " ".join(f'<a href="{self.rec_url(e)}">{E(TITLE_MONTH.sub("", self.by_id[e][1].get("title") or e))}</a>'
                           for e in events)
        fields = {k: v for k, v in r.items() if k not in ("_path", "id", "record_type")}

        def ref_list(rows, other_key):
            seen = {}
            for c in rows:
                seen.setdefault(c[other_key], []).append(c["field"])
            if not seen:
                return '<p class="muted">None.</p>'
            return '<ul class="plain-list">' + "".join(
                f'<li>{self.rec_link(o, title=True)} <span class="small muted">in {E(", ".join(sorted(set(f))))}</span></li>'
                for o, f in sorted(seen.items())) + "</ul>"

        h1 = f'<cite class="doc-title">{E(title)}</cite>' if t == "document" else E(title)
        cites = list(self.cites_out.get(rid, []))
        cited_by = [c for c in self.cites_in.get(rid, []) if c["via"] == "cites"]
        body = f"""<p class="eyebrow">{E(TYPE_LABEL.get(t, t))} · {E(rid)}</p>
<h1 class="rec-h1">{h1}</h1>
{f'<p class="lead">{E(lead)}</p>' if lead else ''}
{''.join(f'<p class="note">{E(n)}</p>' for n in notes)}
{f'<p class="small"><span class="lbl">Part of</span> {ev_html}</p>' if ev_html else ''}{self.in_collections_html(rid)}{self.claims_topics_html(rid)}
<p class="btn-row"><a class="btn btn-ghost" href="{E(self.gh_blob(r['_path']))}">Record (YAML) on GitHub</a><a class="btn btn-ghost" href="{E(self.gh_raw(r['_path']))}">Raw YAML</a></p>
<section class="block" id="fields" aria-labelledby="fields-h"><h2 id="fields-h">Fields</h2>
<div class="card fields">{self.render_value(fields, self_id=rid)}</div></section>
<section class="block" id="cites" aria-labelledby="cites-h"><h2 id="cites-h">Cites ({len({c['to_id'] for c in cites})})</h2>{ref_list(cites, 'to_id')}</section>
<section class="block" id="cited-by" aria-labelledby="citedby-h"><h2 id="citedby-h">Cited by ({len({c['from_id'] for c in cited_by})})</h2>{ref_list(cited_by, 'from_id')}</section>
<details class="raw"><summary>Raw record (JSON)</summary><pre>{E(json.dumps(clean(r), ensure_ascii=False, indent=2))}</pre></details>"""
        glance = [("Type", E(TYPE_LABEL.get(t, t))), ("Cites", len({c['to_id'] for c in cites})),
                  ("Cited by", len({c['from_id'] for c in cited_by})), ("Events", len(events))]
        sidebar = (f'<section class="side-box" aria-labelledby="glance-h"><h2 id="glance-h" class="side-h">At a glance</h2>'
                   f'<dl class="glance">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in glance) +
                   "</dl></section>" + self.ai_box(rid))
        ld = {"@context": "https://schema.org", "@type": "CreativeWork", "name": title, "identifier": rid,
              "url": f"{self.base}{self.rec_url(rid)}", "license": CC_BY, "genre": TYPE_LABEL.get(t, t),
              "citation": f"xenograph:{rid}@{self.release}", "version": self.release,
              "isPartOf": {"@type": "Dataset", "name": "The Xenograph", "url": self.base + "/"},
              "encoding": [{"@type": "MediaObject", "encodingFormat": "application/yaml",
                            "contentUrl": self.gh_raw(r["_path"])},
                           {"@type": "MediaObject", "encodingFormat": "application/json",
                            "contentUrl": self.base + self.seo.api_url(rid)}]}
        ld = [ld]
        if t == "person" and r.get("public") is True and r.get("display") and not r.get("minor"):
            # Person markup only for officials and people publicly tied to a case (never private people or minors)
            person = {"@type": "Person", "@id": f"{self.base}{self.rec_url(rid)}#person", "name": r["display"],
                      "url": f"{self.base}{self.rec_url(rid)}"}
            if r.get("aliases"):
                person["alternateName"] = [str(a) for a in r["aliases"]]
            ag = r.get("agency") if isinstance(r.get("agency"), dict) else {}
            if ag.get("status") == "known" and ag.get("value"):
                person["affiliation"] = {"@type": "Organization", "name": str(ag["value"])}
            if r.get("role"):
                person["description"] = SEO.short(r["role"], 300)
            ld[0]["about"] = {"@id": person["@id"]}
            ld.append(person)
        elif t == "analysis":
            au = r.get("author") if isinstance(r.get("author"), dict) else {}
            ref = self.by_id.get(au.get("ref"), (None, {}))
            if au.get("type") == "organization":
                ld[0]["author"] = {"@type": "Organization", "name": self.author_name(r)}
            elif ref[0] == "person" and ref[1].get("public") is True and not ref[1].get("minor") and ref[1].get("display"):
                ld[0]["author"] = {"@type": "Person", "name": ref[1]["display"],
                                   "url": f"{self.base}{self.rec_url(au['ref'])}"}
            if SEO.iso_date(r.get("date")):
                ld[0]["dateCreated"] = SEO.iso_date(r.get("date"))
        elif t == "document":
            au = r.get("author")
            au = au.get("name") if isinstance(au, dict) else au
            work = {"@type": "Book" if r.get("kind") == "book" else "CreativeWork", "name": title}
            if isinstance(au, str) and au and isinstance(r.get("author"), dict) \
                    and r["author"].get("type") == "organization":
                work["author"] = {"@type": "Organization", "name": au}
            if SEO.iso_date(r.get("date")):
                work["datePublished"] = SEO.iso_date(r.get("date"))
            if isinstance(r.get("url"), str) and r["url"].startswith("http"):
                work["url"] = r["url"]
            ld[0]["about"] = work
        if t in ("report", "context") and lead:
            ld[0]["description"] = SEO.short(lead, 300)
        self.page(self.rec_url(rid), title, lead or f"{TYPE_LABEL.get(t, t)} {rid} in the Xenograph archive.", body,
                  yaml_paths=[r["_path"]], ld=ld, sidebar=sidebar,
                  crumbs=[("Home", "/"), ("Records", "/records/"), (rid, None)])

    def build_records_index(self):
        parts, toc = [], []
        for t in ("report", "analysis", "document", "person", "context", "link", "source"):
            lst = self.recs.get(t) or []
            if not lst:
                continue
            toc.append(f'<li><a href="#{t}">{TYPE_PLURAL[t]} ({len(lst)})</a></li>')
            parts.append(f'<section class="block" id="{t}" aria-labelledby="{t}-h"><h2 id="{t}-h">{TYPE_PLURAL[t]} '
                         f'({len(lst)})</h2><ul class="plain-list">'
                         + "".join(f"<li>{self.rec_link(r['id'], title=True)}</li>" for r in lst) + "</ul></section>")
        body = (f'<p class="eyebrow">Records</p><h1>Every record</h1><p class="lead">All {len(self.by_id)} records '
                f'by type. Each page shows the record\'s fields, what it cites and what cites it.</p>'
                f'<nav class="toc" aria-label="Record types"><ul>{"".join(toc)}</ul></nav>' + "".join(parts))
        self.page("/records/", "Every record", "All Xenograph records by type, each with its citations.", body,
                  crumbs=[("Home", "/"), ("Records", None)], sidebar=self.ai_box())

    # ------------------------------------------------------------------ books and media
    def media_rows(self):
        if not hasattr(self, "_media"):
            own = os.path.abspath(self.data_root) == os.path.join(REPO, "data")
            recs = {r["id"]: r for lst in self.recs.values() for r in lst}
            self._media = XM.rows(recs, os.path.join(REPO, "docs") if own else None)
        return self._media

    @staticmethod
    def source_slug(path):
        return os.path.splitext(os.path.basename(path))[0]

    def build_media(self):
        sections, rows, recordings = self.media_rows()
        depth_kind = {"read_in_full": "ok", "part_read_in_full": "ok", "pages_checked": "ok", "second_hand": "warn"}
        for wu in sorted({r["write_up"] for r in rows if r["write_up"]}):
            self.build_source_writeup(wu, [r for r in rows if r["write_up"] == wu])
        head = "".join(f'<th scope="col">{E(lbl)}</th>' for _k, lbl in XM.DEPTHS)
        summ = []
        for sec in sections:
            sr = [r for r in rows if r["section"] == sec["id"]]
            summ.append(f'<tr><th scope="row"><a href="#{E(sec["id"])}">{E(sec["label"])}</a></th>'
                        + "".join(f'<td>{sum(1 for r in sr if r["depth"] == k)}</td>' for k, _l in XM.DEPTHS)
                        + f"<td>{len(sr)}</td></tr>")
        summ.append('<tr><th scope="row">All</th>' + "".join(f'<td>{sum(1 for r in rows if r["depth"] == k)}</td>'
                                                             for k, _l in XM.DEPTHS) + f"<td>{len(rows)}</td></tr>")
        parts, toc = [], []
        for sec in sections:
            sr = [r for r in rows if r["section"] == sec["id"]]
            toc.append(f'<li><a href="#{E(sec["id"])}">{E(sec["label"])} ({len(sr)})</a></li>')
            trs = []
            for r in sr:
                cited = [c for c in r["events"] + r["topics"] + r["claims"] + r["collections"] if c in self.by_id]
                cited_html = ", ".join(f'<a href="{self.rec_url(c)}">{E(TITLE_MONTH.sub("", self.title_of(c)))}</a>'
                                       for c in cited)
                wu = (f'<a href="/media/sources/{E(self.source_slug(r["write_up"]))}/">Write-up</a>'
                      if r["write_up"] else "")
                part = (f'<br><span class="muted small">{E(XM.part_note(r["part_of"]))}</span>' if r["part_of"] else "")
                under = "\u21b3 " if r["under"] else ""
                trs.append(f'<tr id="{E(r["id"])}"><th scope="row">{under}<a href="{self.rec_url(r["id"])}"><cite>{E(r["title"])}</cite></a>{part}</th>'
                           f'<td>{E(r["maker"])}</td><td class="mono">{E(r["year"] or "n.d.")}</td>'
                           f'<td>{E(r["medium_label"])}</td>'
                           f'<td>{badge(r["depth_label"], depth_kind.get(r["depth"], "muted"))}</td>'
                           f'<td>{cited_html or "-"}</td><td>{wu}</td></tr>')
            table = ('<div class="table-wrap"><table class="data"><thead><tr><th scope="col">Title</th>'
                     '<th scope="col">Author or maker</th><th scope="col">Year</th><th scope="col">Medium</th>'
                     '<th scope="col">Depth</th><th scope="col">Cited in</th><th scope="col">Write-up</th></tr></thead>'
                     f'<tbody>{"".join(trs)}</tbody></table></div>') if trs else '<p class="muted">None yet.</p>'
            parts.append(f'<section class="block" id="{E(sec["id"])}" aria-labelledby="{E(sec["id"])}-h">'
                         f'<h2 id="{E(sec["id"])}-h">{E(sec["label"])} ({len(sr)})</h2>{table}</section>')
        lead = ("Every book, film, TV or radio broadcast, online video and podcast the archive has used, with how far "
                "each was read, watched or heard, and the events, topics and claims that cite it.")
        body = (f'<p class="eyebrow">Books &amp; media</p><h1>Books and media</h1><p class="lead">{E(lead)}</p>'
                '<p class="muted small">Generated from the document records. Depth comes from each document\'s '
                'availability: the whole work in full; one part (a chapter, episode ...) in full; pages or parts checked; pointer only (located, not read); known '
                'second-hand; not located. A listing is not a finding about a work. Footage and official recordings '
                f'({recordings}) are evidence and are listed on their events, not here.</p>'
                '<div class="table-wrap"><table class="data"><thead><tr><th scope="col">Section</th>'
                f'{head}<th scope="col">Total</th></tr></thead><tbody>{"".join(summ)}</tbody></table></div>'
                f'<nav class="toc" aria-label="Sections"><ul>{"".join(toc)}</ul></nav>' + "".join(parts))
        self.page("/media/", "Books and media", lead, body,
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Books and media",
                      "description": lead, "url": f"{self.base}/media/"},
                  crumbs=[("Home", "/"), ("Books & media", None)], sidebar=self.ai_box(),
                  extra_alt=[("application/json", "/data/media.json", "Books and media as JSON")])
        payload = {"release": self.release, "repository": self.repo, "rules": self.gh_blob("AGENTS.md"),
                   "write_up": self.gh_blob("docs/books-and-media.md"),
                   "note": "Generated from the document records (build/media.py); the records in the repository win "
                           "if they differ. Depth says how much of a work the archive read; it is not a rating.",
                   "sections": sections, "depths": [{"id": k, "label": lbl} for k, lbl in XM.DEPTHS],
                   "recordings_not_listed": recordings,
                   "items": [dict(r, cite_as=f"xenograph:{r['id']}@{self.release}",
                                  page=f"{self.base}{self.rec_url(r['id'])}",
                                  write_up_page=(f"{self.base}/media/sources/{self.source_slug(r['write_up'])}/"
                                                 if r["write_up"] else None))
                             for r in rows]}
        self.write("/data/media.json", json.dumps(payload, ensure_ascii=False, indent=1) + "\n")

    def build_source_writeup(self, rel, rows):
        """A docs/sources/ write-up as a page under /media/sources/<file name>/."""
        with open(os.path.join(REPO, rel), encoding="utf-8") as fh:
            text = XM.SOURCE_MARK.sub("", fh.read())
        m = re.search(r"^#\s+(.+)$", text, re.M)
        title = m.group(1).strip() if m else rows[0]["title"]
        if m:
            text = text[:m.start()] + text[m.end():]
        works = "".join(f"<li>{self.rec_link(r['id'], title=True)} "
                        f"{badge(r['depth_label'], 'ok' if r['depth'] in ('read_in_full', 'part_read_in_full', 'pages_checked') else 'muted')}</li>"
                        for r in rows)
        body = (f'<p class="eyebrow">Source write-up</p><h1>{E(title)}</h1>'
                f'<ul class="plain-list">{works}</ul>'
                f'<p class="btn-row"><a class="btn btn-ghost" href="{E(self.gh_blob(rel))}">Write-up on GitHub</a>'
                f'<a class="btn btn-ghost" href="/media/">Books and media</a></p>'
                f'<article class="prose">{self.md(text, rel)}</article>')
        self.page(f"/media/sources/{self.source_slug(rel)}/", title, f"Write-up of {rows[0]['title']}.", body,
                  yaml_paths=[r["path"] for r in rows if r.get("path")], og_type="article",
                  ld=self.article_ld(title, f"/media/sources/{self.source_slug(rel)}/", rel,
                                     about=f"{self.base}{self.rec_url(rows[0]['id'])}"),
                  crumbs=[("Home", "/"), ("Books & media", "/media/"), (title, None)], sidebar=self.ai_box(rows[0]["id"]))

    # ------------------------------------------------------------------ text files
    def build_text_files(self):
        with open(os.path.join(REPO, "AGENTS.md"), encoding="utf-8") as fh:
            agents = fh.read().rstrip()
        lines = [agents, "", "---", "", f"## Site map ({self.base}, release {self.release})", "",
                 "This website is a generated view of the repository. Read and cite the repository records.", "",
                 f"- Home: {self.base}/", f"- Records index: {self.base}/records/",
                 f"- Record pages: {self.base}/records/<record-id>/ (':' in an id becomes '-', e.g. person:j-allen-hynek -> person-j-allen-hynek)",
                 f"- Repository: {self.repo}", f"- Rules (this file): {self.gh_blob('AGENTS.md')}",
                 f"- Tables: {HF_URL} (Parquet + SQLite)", f"- Sitemap: {self.base}/sitemap.xml",
                 f"- Full guide (what the archive is, record types, citing, the rules, every topic, claim and event): "
                 f"{self.base}/llms-full.txt",
                 f"- Read-only JSON API (static files, no key): {self.base}/api/ ; index {self.base}/api/v1/index.json ; "
                 f"OpenAPI {self.base}/api/v1/openapi.json ; one file per record: "
                 f"{self.base}/api/v1/records/<record-id with ':' as '-'>.json ; conflicts: "
                 f"{self.base}/api/v1/conflicts.json ; search index: {self.base}/api/v1/search.json",
                 f"- Search: {self.base}/search/?q=<terms>",
                 f"- MCP server for AI assistants (tools: search, get_record, list_conflicts, get_timeline, get_drift, "
                 f"list_events): remote https://mcp.xenograph.org/mcp (Streamable HTTP) or local stdio "
                 f"(tools/mcp in the repository); setup: {self.gh_blob('docs/HOWTO_mcp.md')}", ""]
        cats = [c for c in self.categories if any(e.get("category") == c["id"] for e in self.encounters)]
        if cats:
            lines.append("Categories:")
            lines += [f"- {c.get('label')}: {self.base}/categories/{c['id']}/" for c in cats]
            lines.append("")
        for heading, evs in (("Events:", self.encounters),
                             (f"Hearings & briefings (proceedings; index: {self.base}/proceedings/):", self.proceedings)):
            if heading != "Events:":
                lines.append("")
            lines.append(heading)
            for ev in evs:
                sl = self.slug(ev["id"])
                stub = " [stub]" if self.is_stub(ev) else ""
                lines.append(f"- {ev.get('title')} ({ev['id']}){stub}: {self.base}{self.rec_url(ev['id'])} ; machine-readable: "
                             f"{self.base}/data/events/{sl}.json ; record: {self.gh_blob(ev['_path'])}")
                if self.narrative_path(ev):
                    lines.append(f"  narrative: {self.base}{self.rec_url(ev['id'])}narrative/")
            if not evs and heading != "Events:":
                lines.append("- none yet")
        lines += ["", f"Collections (bodies of records released or held together; index: {self.base}/collections/):"]
        for col in self.collections:
            sl = self.col_slug(col["id"])
            lines.append(f"- {col.get('title')} ({col['id']}): {self.base}/collections/{sl}/ ; machine-readable: "
                         f"{self.base}/data/collections/{sl}.json ; record: {self.gh_blob(col['_path'])}")
            if self.narrative_path(col):
                lines.append(f"  narrative: {self.base}/collections/{sl}/narrative/")
        if not self.collections:
            lines.append("- none yet")
        lines += ["", f"Topics (hubs for big subjects as UFO literature uses them; index: {self.base}/topics/):"]
        for tp in self.topics:
            sl = self.pfx_slug(tp["id"])
            lines.append(f"- {tp.get('title')} ({tp['id']}): {self.base}/topics/{sl}/ ; machine-readable: "
                         f"{self.base}/data/topics/{sl}.json ; record: {self.gh_blob(tp['_path'])}")
        if not self.topics:
            lines.append("- none yet")
        lines += ["", f"Claims (theories, allegations, testimony claims, legends; no verdicts; index: {self.base}/claims/):"]
        for cl in self.claims:
            sl = self.pfx_slug(cl["id"])
            lines.append(f"- {cl.get('title')} ({cl['id']}, {cl.get('kind')}): {self.base}/claims/{sl}/ ; machine-readable: "
                         f"{self.base}/data/claims/{sl}.json ; record: {self.gh_blob(cl['_path'])}")
        if not self.claims:
            lines.append("- none yet")
        lines += ["", f"Books and media (books, films, TV and radio, online video and podcasts the archive used, with how far "
                      f"each was read): {self.base}/media/ ; machine-readable: {self.base}/data/media.json ; "
                      f"write-up: {self.gh_blob('docs/books-and-media.md')}"]
        self.write("/llms.txt", "\n".join(lines) + "\n")
        self.seo.build_llms_full()
        self.seo.build_robots()
        self.seo.build_sitemaps()
        self.seo.build_verification()
        self.write("/favicon.svg", FAVICON)
        os.makedirs(os.path.join(self.out, "assets"), exist_ok=True)
        for fn in ("site.css", "search.js"):
            shutil.copyfile(os.path.join(HERE, fn), os.path.join(self.out, "assets", fn))
        domain = re.sub(r"^https?://", "", self.base).split("/")[0]
        OGI.draw(os.path.join(self.out, *OG_IMAGE.strip("/").split("/")), domain)

    def build_404(self):
        body = ('<p class="eyebrow">404</p><h1>No page here.</h1><p class="lead">The address may be mistyped, or the '
                'record may have a different ID. Record IDs never change once published.</p>'
                '<p class="btn-row"><a class="btn" href="/">Home</a><a class="btn btn-ghost" href="/records/">'
                'Every record</a></p>')
        self.page("/404.html", "Page not found", "No page at this address.", body, sidebar=self.ai_box(), noindex=True)

    def build(self):
        if os.path.isdir(self.out) and os.listdir(self.out):
            if not os.path.exists(os.path.join(self.out, MARKER)):
                raise SystemExit(f"{self.out} is not empty and was not made by this script; choose another --out")
            shutil.rmtree(self.out)
        os.makedirs(self.out, exist_ok=True)
        self.write("/" + MARKER, "Generated by site/build_site.py; this folder is cleared on every build.\n")
        self.build_home()
        self.build_categories()
        for ev in self.events:
            self.build_event(ev)
        self.build_proceedings_index()
        self.build_stubs_index()
        self.build_collections_index()
        for col in self.collections:
            self.build_collection(col)
        self.build_topics_index()
        for tp in self.topics:
            self.build_topic(tp)
        self.build_claims_index()
        for cl in self.claims:
            self.build_claim(cl)
        self.build_media()
        for rid, (t, _r) in sorted(self.by_id.items()):
            if t not in ("event", "collection", "claim", "topic"):
                self.build_record(rid)
        self.build_records_index()
        self.seo.build_api()
        self.seo.build_search_page()
        self.build_404()
        self.build_text_files()
        return len(self.pages)


def read_version():
    try:
        with open(os.path.join(REPO, "VERSION"), encoding="utf-8") as fh:
            return fh.read().strip() or "unreleased"
    except OSError:
        return "unreleased"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=os.path.join(REPO, "build", "site"))
    ap.add_argument("--base-url", default=DEFAULT_BASE_URL,
                    help="absolute URL the site is published at (default: $XENOGRAPH_BASE_URL or https://xenograph.org)")
    ap.add_argument("--repo-url", default="https://github.com/connorhub-labs/Xenograph")
    ap.add_argument("--release", default=None, help="release tag shown and used in citations (default: VERSION)")
    ap.add_argument("--data", default=os.path.join(REPO, "data"))
    a = ap.parse_args(argv)
    out = os.path.abspath(a.out)
    if os.path.abspath(out) in (REPO, os.path.join(REPO, "data"), os.path.join(REPO, "build")):
        raise SystemExit(f"refusing to write the site into {out}; choose an empty or site-only folder")
    site = Site(out, a.base_url, a.repo_url, a.release or read_version(), os.path.abspath(a.data))
    n = site.build()
    print(f"wrote {n} pages to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
