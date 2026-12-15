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
conflicts, open questions, a search index, an OpenAPI description, documented on /api/) and search-engine
verification files from site/verification.yaml. Every page has a unique title and meta
description, a canonical link, Open Graph and Twitter-card tags and schema.org JSON-LD (Dataset, Event, Article,
CreativeWork, Person for public figures only, BreadcrumbList; never ClaimReview: the archive gives no verdicts).
Nothing is hard-coded per event or collection: new ones, records and categories appear on the next build.

Usage:
  python site/build_site.py [--out DIR] [--base-url URL] [--repo-url URL] [--release TAG] [--data DIR]

Defaults: --out build/site (gitignored), --base-url $XENOGRAPH_BASE_URL or https://xenograph.org (the public
site; only absolute URLs use it: canonical links, Open Graph tags, JSON-LD, sitemap.xml, robots.txt, llms.txt;
every in-site link is root-relative, so a copy served elsewhere, such as the private preview, still works),
--repo-url https://github.com/connorhub-labs/Xenograph, --release = contents of VERSION.
Navigation: a header search box and top-level menu on every page, breadcrumbs everywhere but the home page, an
events hub (/events/: by decade, by country, A to Z; stubs apart) with a page per decade and per country, /government/
(hearings, briefings, file releases), /about/ (method), /data/ (data and API, with /data/ids.json) and /search/.
Category navigation lists only categories that hold a compiled event; the others' pages still build, unlinked,
noindex and out of the sitemap, until one of their events is compiled.

Search: after writing the pages the script runs Pagefind (pip package `pagefind`) over the output, writing a static
full-text index to /pagefind/; site/search.js drives the header box, the search page and its filters (type, decade
and year range, country, compiled event or stub, source depth). Pages are indexed only when page() is given a
search_info() dict, which sets their filters. --no-search skips the index.

Dependencies: Python 3.11+, pyyaml, markdown, pagefind (pip install -r site/requirements.txt). The pages work
without JavaScript; only search needs it.
"""
from __future__ import annotations

import argparse
import html
import importlib.util
import json
import os
import re
import shutil
import concurrent.futures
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
# Search-engine, AI-crawler and static-API output (robots.txt, sitemaps, llms-full.txt, /api/).
SEO = _load_module("xenograph_site_seo", os.path.join(HERE, "site_seo.py"))
SITE_NAME = "The Xenograph"
OG_IMAGE = "/assets/og-image.png"     # 1200 x 630, drawn on every build by site/make_og_image.py
OGI = _load_module("xenograph_og_image", os.path.join(HERE, "make_og_image.py"))
# Countries and places for browsing and search filters (a navigation aid read from region/title; never data).
PL = _load_module("xenograph_places", os.path.join(HERE, "places.py"))
# Browse pages: years, countries and the Project Blue Book hub (mixed into Site; see site/browse.py).
BR = _load_module("xenograph_browse", os.path.join(HERE, "browse.py"))

# Top-level navigation: (label, path, path prefixes that count as being in the section).
# The Blue Book entry points at the Blue Book hub (/blue-book/, site/browse.py).
BLUEBOOK_COL = "col-project-blue-book"
NAV = [("Cases", "/events/", ("/events/", "/stubs/", "/categories/", "/years/", "/countries/")),
       ("Blue Book", "/blue-book/", ("/blue-book/", "/collections/project-blue-book/")),
       ("Government files", "/government/", ("/government/", "/proceedings/", "/collections/")),
       ("Topics", "/topics/", ("/topics/", "/claims/")),
       ("Method", "/about/", ("/about/",))]
# Search result types (Pagefind filter "type"), in reader words, in the order the search page lists them.
SEARCH_TYPES = ["Full case", "Short entry", "Hearing or briefing", "Topic", "Claim", "File collection", "Book or media",
                "Document", "Person", "Witness report", "Explanation", "Context fact", "Link", "Source datasheet",
                "Full account", "Source write-up"]
HUB_TYPES = ("Full case", "Short entry", "Hearing or briefing", "Topic", "Claim", "File collection")
EVENT_SUBDIRS = ("decades", "countries")       # /events/<subdir>/ browse pages; no event slug may use these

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
# Record types in reader words (eyebrows, badges, search). Database words never reach the main view.
TYPE_LABEL = {"report": "Witness report", "document": "Document", "person": "Person", "link": "Link",
              "analysis": "Explanation", "context": "Context fact", "source": "Source datasheet", "event": "Case",
              "collection": "File collection", "claim": "Claim", "topic": "Topic"}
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
TYPE_PLURAL = {"report": "Witness reports", "document": "Documents", "person": "People", "link": "Links",
               "analysis": "Explanations", "context": "Context facts", "source": "Source datasheets"}
AVAIL_ORDER = ["verified", "verified_ocr", "located", "known_unlocated", "sought", "secondary_only"]
# ---- Wording table: archive terms -> the words readers see. Later site jobs extend these, never bypass them.
AVAIL_LABEL = {"verified": "Read in full", "verified_ocr": "Read from a scan (OCR)", "located": "Found, not read",
               "known_unlocated": "Known, not found", "sought": "Still sought", "secondary_only": "Known only second-hand"}
UNREAD = {"located", "known_unlocated", "sought", "secondary_only"}
STRENGTH_LABEL = {"verified_primary": "Read in full", "verified_ocr_or_transcription": "Read from a scan or transcript",
                  "secondary_only": "Second-hand", "computed": "Computed", "located": "Found, not read"}
WORDS = {"event": "full case", "events": "full cases", "stub": "short entry (not yet researched)",
         "stubs": "short entries (not yet researched)", "analysis": "explanation", "analyses": "explanations",
         "report": "witness report", "reports": "witness reports", "document": "document", "documents": "documents",
         "conflict": "disagreement between sources", "open_question": "open question", "proceeding": "hearing or briefing"}
PLURALS = {"analysis": "analyses", "person": "people", "entry": "entries", "witness report": "witness reports",
           "explanation": "explanations", "full case": "full cases", "short entry": "short entries",
           "disagreement": "disagreements", "release": "releases", "country": "countries", "category": "categories",
           "case": "cases", "claim": "claims", "version": "versions", "participant": "participants"}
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


ISO_DATE = re.compile(r"^(-?\d{4})(?:-(\d{2})(?:-(\d{2}))?)?(?:[T ].*)?$")


def _date_parts(v):
    """(year, month, day, approx) from an ISO-like string, a date or a value object; None when there is no usable
    machine value (raw source wording such as '6/25/52' is never shown in place of a date)."""
    approx = False
    if isinstance(v, dict):
        if v.get("status") == "conflicting":
            vals = [c.get("value") for c in v.get("candidates") or [] if c.get("value") is not None]
            ps = [p for p in (_date_parts(x) for x in vals) if p]
            if ps and all(p[:3] == ps[0][:3] for p in ps):
                return ps[0]
            return None
        approx = str(v.get("precision") or "") in ("approx", "range", "lower_bound", "upper_bound")
        v = v.get("value")
    if v is None:
        return None
    m = ISO_DATE.match(str(v).strip())
    if not m:
        return None
    y, mo, d = m.groups()
    if mo and not 1 <= int(mo) <= 12:
        return None
    return (y, int(mo) if mo else None, int(d) if d else None, approx)


def human_date(a, b=None, fallback=""):
    """THE date formatter: every date a reader sees goes through here. One format everywhere (24 Apr 1964,
    Apr 1964, 1964); a range collapses to one day when both ends agree (never '24 Apr 1964 - 24 Apr 1964') and
    shares month and year where it can (24-26 Apr 1964, 30 Apr - 2 May 1964, 1947-1949). a / b: ISO strings,
    dates or value objects. Anything without a machine value gives `fallback` (raw source wording stays out of
    list rows; record pages quote it separately as wording)."""
    pa = _date_parts(a)
    pb = _date_parts(b) if b not in (None, "") else None
    if not pa:
        return human_date(b, fallback=fallback) if pb else fallback

    def one(p, with_year=True):
        y, mo, d, _ap = p
        out = (f"{d} " if d else "") + (MON[mo - 1] if mo else "") + (" " if mo and with_year else "")
        return (out + y if with_year else out).strip()
    pre = "about " if pa[3] and not pb else ""
    if not pb or pb[:3] == pa[:3]:
        return pre + one(pa)
    if pa[0] == pb[0]:
        if pa[1] and pb[1] and pa[1] == pb[1] and pa[2] and pb[2]:
            return f"{pa[2]}–{pb[2]} {MON[pa[1] - 1]} {pa[0]}"
        if pa[1] and pa[1] == pb[1]:                      # one end known only to the month: 'Jul 1947'
            return f"{MON[pa[1] - 1]} {pa[0]}"
        if pa[1] and pb[1] and not (pa[2] and pb[2]):     # months only on at least one end: 'Jun – Jul 1947'
            return f"{MON[pa[1] - 1]} – {MON[pb[1] - 1]} {pa[0]}"
        if pa[1] and pb[1]:
            return f"{one(pa, False)} – {one(pb)}"
        return pa[0]
    if not pa[1] and not pb[1]:
        return f"{pa[0]}–{pb[0]}"
    return f"{one(pa)} – {one(pb)}"


def fmt_date(s):
    """A single date (kept for older call sites): human_date, falling back to the string itself when it is not a
    date at all (a year range such as '1947-1949' typed as text)."""
    out = human_date(s)
    return out if out or s is None else str(s)


def fmt_range(a, b):
    return human_date(a, b)


def plural(n, word, many=None):
    """'1 report', '2 reports', '1 analysis', '3 analyses': counts with the right noun form."""
    if n == 1:
        return f"1 {word}"
    if many is None:
        many = PLURALS.get(word) or (word[:-1] + "ies" if word.endswith("y") and word[-2:-1] not in "aeiou"
                                     else word + "es" if word.endswith(("s", "sh", "ch", "x")) else word + "s")
    return f"{n:,} {many}"


def year_span(dates):
    """'1947-2026' (or '1947') from any mix of date strings / value objects; '' when none has a year."""
    ys = sorted({int(p[0]) for p in (_date_parts(d) for d in dates) if p and p[0].lstrip("-").isdigit()})
    if not ys:
        return ""
    return str(ys[0]) if ys[0] == ys[-1] else f"{ys[0]}–{ys[-1]}"


# Which organisations count as official (badge 'Air Force: Unidentified'); research groups, newspapers and the
# archive's own compiler do not, however they word their conclusions.
OFFICIAL_ORG = re.compile(r"air force|blue book|army|navy|department|ministry|government|aaro|anomaly resolution|"
                          r"geipan|cnes|bureau|fbi|central intelligence|agency|police|sheriff|attorney general|"
                          r"defen[cs]e|aviation administration|air technical intelligence|command|congress|senate|"
                          r"parliament|national archives|\braf\b|nasa|war department|comar|force aérea|armada", re.I)
VERDICT_ORG = (("Air Force", "Air Force"), ("Blue Book", "Air Force"), ("GEIPAN", "GEIPAN"), ("AARO", "AARO"),
               ("Ministry of Defence", "MoD"), ("FBI", "FBI"), ("Navy", "Navy"))


def verdict_label(org, as_written):
    """Badge text for an official evaluation: 'Air Force: Unidentified' (organisation short name, then the
    evaluation in sentence case; the exact wording stays on the record as evaluation_as_written)."""
    who = next((short for key, short in VERDICT_ORG if key.lower() in (org or "").lower()), None) or \
        clip(re.split(r",| \(| / ", org or "Official")[0].strip(), 40)
    ev = " ".join(str(as_written or "").split())
    if ev and ev.upper() == ev:
        ev = ev.capitalize()
    else:
        ev = re.sub(r"\b([A-Z]{2,})\b", lambda m: m.group(1).lower(), ev)
        ev = ev[:1].upper() + ev[1:]
    return f"{who}: {clip(ev, 60)}"


def no_model(text):
    """Main-view wording without model names ('read on the page images by claude-opus-5-5' -> 'read on the page
    images'); the full wording stays in the record details panel."""
    return re.sub(r",?\s*(?:by|with)\s+(?:a model\s+)?(?:claude|gpt|gemini|llama)[\w.@-]*", "", str(text or ""))


def humanize(k):
    k = str(k).replace("_", " ")
    return k[:1].upper() + k[1:]


def safe_id(rid):
    return re.sub(r"[^A-Za-z0-9._-]", "-", rid)


def first_sentence(s, n=160):
    s = " ".join(str(s or "").split())
    m = re.match(r"^(.+?[.;])(\s|$)", s)
    out = m.group(1) if m and len(m.group(1)) <= n else s
    if len(out) > n:
        return clip(out, n)
    if out != s and out.count('"') % 2:      # the sentence ended inside a quotation: close it
        out += '"'
    return out


def clip(s, n):
    """Shorten to n characters at a word boundary (no sentence detection: 'J. Allen Hynek' stays whole)."""
    s = " ".join(str(s or "").split())
    if len(s) <= n:
        return s
    out = s[: n - 1].rsplit(" ", 1)[0].rstrip(",;: ") + "…"
    # a quotation cut in half is closed again, so quoted source wording still reads as a quotation
    if out.count('"') % 2:
        out += '"'
    if out.count("“") > out.count("”"):
        out += "”"
    return out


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


BR.bind(globals())


class Site(BR.BrowsePages):
    _writer = None   # thread pool for output files (see write)
    _pending = {}

    def __init__(self, out, base_url, repo_url, release, data_root):
        self._pending = {}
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
        # fact-box vocabularies: kinds of case (event case_types) and witness roles (event witnesses_summary)
        self.case_types = (self.vocab.get("case_type") or {}).get("terms") or []
        self.case_type_by_id = {t["id"]: t for t in self.case_types}
        self.role_label = {t["id"]: t.get("label") or humanize(t["id"])
                           for t in (self.vocab.get("witness_role") or {}).get("terms") or []}
        self.role_label["unknown"] = "Role not stated"
        self.events = sorted(self.recs["event"], key=lambda e: (self.period_key(e), e["id"]))
        self.encounters = [e for e in self.events if not self.is_proceeding(e)]
        self.full_encounters = [e for e in self.encounters if not self.is_stub(e)]
        self.stub_encounters = [e for e in self.encounters if self.is_stub(e)]
        fp = os.path.join(HERE, "featured.yaml")
        self.featured = (yaml.safe_load(open(fp, encoding="utf-8")) or {}).get("featured") or [] if os.path.exists(fp) else []
        self.proceedings = [e for e in self.events if self.is_proceeding(e)]
        self.member_of = defaultdict(list)       # record id -> [event ids]
        self.sub_anchor = {}                     # cf-/oq- id -> event page anchor URL
        self.sub_title = {}                      # cf-/oq- id -> what a link to it reads (never the ID)
        for lst in (self.recs.get("event") or [], self.recs.get("collection") or [], self.recs.get("claim") or [],
                    self.recs.get("topic") or []):
            for r in lst:
                for x in r.get("conflicts") or []:
                    if x.get("id"):
                        self.sub_title[x["id"]] = "Disagreement: " + first_sentence(x.get("description"), 80)
                for x in r.get("open_questions") or []:
                    if x.get("id"):
                        self.sub_title[x["id"]] = "Open question: " + first_sentence(x.get("question"), 80)
        # official evaluations (an organisation's analysis with evaluation_as_written): report id -> [analysis ids]
        self.evaluations = defaultdict(list)
        self.analyses_about = defaultdict(list)  # record id -> [analysis ids about it], by date
        for a in sorted(self.recs["analysis"], key=lambda a: (self.date_key(a.get("date")), a["id"])):
            for tgt in dict.fromkeys(a.get("about") or []):
                self.analyses_about[tgt].append(a["id"])
                if self.verdict_of(a):
                    self.evaluations[tgt].append(a["id"])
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
        for ev in self.encounters:
            if self.slug(ev["id"]) in EVENT_SUBDIRS:
                raise SystemExit(f"event {ev['id']} has a page slug reserved for the events browse pages")
        # navigation: categories shown only when they hold a compiled (non-stub) encounter; the rest still build
        # their pages but nothing links to them, until a compiled event arrives
        with_compiled = {e.get("category") for e in self.full_encounters}
        self.visible_cats = [c for c in self.categories if c["id"] in with_compiled]
        self.visible_cat_ids = {c["id"] for c in self.visible_cats}
        self.hidden_cats = [c for c in self.categories if c["id"] not in with_compiled]
        # kinds of case (case_types): event lists per term, full cases and short entries alike (stubs rarely carry
        # them); terms not in the vocabulary are skipped (the validator refuses them anyway)
        self.kind_events = defaultdict(list)
        for e in self.encounters:
            for k in dict.fromkeys(e.get("case_types") or []):
                if k in self.case_type_by_id:
                    self.kind_events[k].append(e)
        self.visible_kinds = [t for t in self.case_types if self.kind_events.get(t["id"])]
        # places, decades, people and topics per event: browse pages, related links and search filters
        self.ev_places = {e["id"]: PL.event_places(e) for e in self.events}
        self.ev_countries = {k: PL.countries(v) for k, v in self.ev_places.items()}
        self.country_slug = {}
        for e in self.encounters:
            for c in self.ev_countries[e["id"]]:
                self.country_slug.setdefault(c, PL.slugify(c))
        self.ev_year = {e["id"]: self.year_of_event(e) for e in self.events}
        self.by_year, self.by_place, self.by_person = defaultdict(list), defaultdict(list), defaultdict(list)
        for e in self.encounters:
            if self.ev_year[e["id"]]:
                self.by_year[self.ev_year[e["id"]]].append(e["id"])
            for pl in self.ev_places[e["id"]]:
                self.by_place[pl].append(e["id"])
            for p in (e.get("members") or {}).get("people") or []:
                self.by_person[p].append(e["id"])
        self.seq = {}                               # event id -> (previous id, next id) by date, within its group
        for grp in (self.full_encounters, self.stub_encounters, self.proceedings):
            for i, e in enumerate(grp):
                self.seq[e["id"]] = (grp[i - 1]["id"] if i else None, grp[i + 1]["id"] if i + 1 < len(grp) else None)
        self.noindex = set()                        # pages built but kept out of the sitemap (hidden categories)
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

    def year_of_event(self, ev):
        m = re.match(r"^(\d{4})", self.period_key(ev))
        return int(m.group(1)) if m and m.group(1) != "9999" else None

    @staticmethod
    def decade(y):
        return f"{y // 10 * 10}s" if y else None

    def cat_label_html(self, cat):
        """A category name, linked only when the category is shown in navigation."""
        lbl = E(cat.get("label") or cat["id"])
        return f'<a href="/categories/{E(cat["id"])}/">{lbl}</a>' if cat["id"] in self.visible_cat_ids else lbl

    def event_crumbs(self, ev, title):
        if self.is_proceeding(ev):
            return [("Home", "/"), ("Government files", "/government/"), ("Hearings & briefings", "/proceedings/"), (title, None)]
        c = [("Home", "/"), ("Cases", "/events/")]
        if self.is_stub(ev):
            c.append(("Short entries", "/stubs/"))
        elif self.ev_year.get(ev["id"]):
            d = self.decade(self.ev_year[ev["id"]])
            c.append((d, f"/events/decades/{d}/"))
        return c + [(title, None)]

    def period_text(self, ev):
        p = ev.get("period") or {}
        return human_date(p.get("start"), p.get("end") if not isinstance(p.get("start"), dict) else None,
                          fallback="Date not given")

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
            when = human_date((r.get("observed") or {}).get("start"))
            if loc:
                return f"{loc}, {when}" if when and when not in loc else loc
            return first_sentence(r.get("summary"), 90) or rid
        if t == "context":
            site = (r.get("site") or {}).get("name")
            return f"{humanize(r.get('layer', 'context'))}: {site}" if site else first_sentence(r.get("fact"), 90)
        if t == "link":
            n = len(r.get("members") or [])
            return f"{humanize(r.get('type', 'link'))} ({n} records)"
        return rid

    def short_title(self, rid, n=110):
        """A record's title for lists and links: no trailing ', Month YYYY', clipped at a word boundary."""
        if rid in self.by_id:
            if self.by_id[rid][0] == "person":    # a person's label is shown whole (private people: their label)
                return clip(str(self.title_of(rid)), n)
            return clip(TITLE_MONTH.sub("", str(self.title_of(rid))), n)
        return self.sub_title.get(rid) or "a record not in this release"

    def rec_link(self, rid, title=True, anchor_on=None, n=110):
        """Link to a record page, by title (record IDs never show in the main view; they live in the 'Cite this
        page' panel). Documents read as <cite>. anchor_on: link to the card for this record on the same page.
        `title` is kept for older call sites and ignored."""
        if rid not in self.by_id:
            if rid in self.sub_anchor:
                return f'<a class="rlink" href="{self.sub_anchor[rid]}"><span class="rtitle">{E(self.short_title(rid, n))}</span></a>'
            return f'<span class="muted">{E(self.short_title(rid, n))}</span>'
        t = self.by_id[rid][0]
        tt = self.short_title(rid, n)
        inner = f"<cite>{E(tt)}</cite>" if t == "document" else f'<span class="rtitle">{E(tt)}</span>'
        href = f"#{rid}" if anchor_on else self.rec_url(rid)
        return f'<a class="rlink" href="{E(href)}">{inner}</a>'

    def type_word(self, rid):
        """Reader-word type of a record ('Full case', 'Explanation', 'Witness report' ...)."""
        if rid not in self.by_id:
            return "Record"
        return self.search_info(rid)["type"]

    @staticmethod
    def verdict_of(a):
        """Badge text for an analysis that is an official evaluation (an organisation's analysis that carries
        evaluation_as_written, such as a Blue Book case-listing evaluation): 'Air Force: Unidentified'. None for
        every other analysis: researchers' and witnesses' interpretations get no badge."""
        au = a.get("author") if isinstance(a.get("author"), dict) else {}
        if not a.get("evaluation_as_written") or au.get("type") != "organization" \
                or not OFFICIAL_ORG.search(au.get("name") or ""):
            return None
        return verdict_label(au.get("name") or "", a["evaluation_as_written"])

    @staticmethod
    def verdict_html(lbl, cls="badge badge-verdict", href=None):
        """A verdict badge: 'Air Force: ' then the evaluation as the office worded it, marked as quoted wording
        (<q>, shown without quotation marks), so the official's words stay theirs."""
        who, _, what = str(lbl).partition(": ")
        inner = f'{E(who)}: <q class="vq">{E(what)}</q>' if what else E(lbl)
        if href:
            return f'<a class="{cls}" href="{E(href)}">{inner}</a>'
        return f'<span class="{cls}">{inner}</span>'

    def verdict_badge(self, aid, small=False):
        """The verdict badge of one official evaluation (empty string for other analyses)."""
        lbl = self.verdict_of(self.by_id[aid][1]) if aid in self.by_id else None
        return self.verdict_html(lbl, "badge badge-verdict" + (" badge-sm" if small else "")) if lbl else ""

    def report_verdicts(self, rid):
        """Badge texts of the official evaluations about a report, in date order, without repeats."""
        out = []
        for a in self.evaluations.get(rid, []):
            v = self.verdict_of(self.by_id[a][1])
            if v and v not in out:
                out.append(v)
        return out

    def incident_dates(self, ev):
        """An event's own dates for its header (the incident, not the span of its sources): the earliest and
        latest observation dates of its reports when they have any, else the period. Returns (text, sources span)
        where the second is 'sources 1947-2026' when the records run well past the incident (or '')."""
        p = ev.get("period") or {}
        obs = []
        for rid in (ev.get("members") or {}).get("reports") or []:
            if rid in self.by_id:
                st = (self.by_id[rid][1].get("observed") or {}).get("start")
                if _date_parts(st):
                    obs.append(_date_parts(st))
        if obs:
            obs.sort(key=lambda x: (x[0], x[1] or 0, x[2] or 0))
            lo, hi = obs[0], obs[-1]
            to_s = lambda q: "-".join([q[0]] + ([f"{q[1]:02d}"] if q[1] else []) + ([f"{q[2]:02d}"] if q[1] and q[2] else []))
            text = human_date(to_s(lo), to_s(hi))
        else:
            text = self.period_text(ev)
        span = year_span([p.get("start"), p.get("end")] if not isinstance(p.get("start"), dict) else [p.get("start")])
        first = (_date_parts(p.get("end")) or (None,))[0] if not isinstance(p.get("start"), dict) else None
        hi_year = (obs[-1][0] if obs else (_date_parts(p.get("start")) or (None,))[0])
        src = ""
        if first and hi_year and first.lstrip("-").isdigit() and hi_year.lstrip("-").isdigit() \
                and int(first) - int(hi_year) >= 2:
            src = f"sources {span}"
        return text or "Date not given", src

    @staticmethod
    def report_when(r):
        """A report's observation date (and clock time when the source gives one) in reader form."""
        st = (r.get("observed") or {}).get("start")
        d = human_date(st)
        if not d:
            return "Date not stated" if not (isinstance(st, dict) and st.get("status") == "conflicting") \
                else "Date differs between sources"
        v = str(st.get("value") or "") if isinstance(st, dict) else str(st or "")
        m = re.search(r"T(\d{2}):(\d{2})", v)
        if m and isinstance(st, dict) and st.get("precision") not in ("day", "month", "year", "part_of_day"):
            d += f", {'about ' if str(st.get('precision', '')).startswith('approx') else ''}{m.group(1)}:{m.group(2)}"
        return d

    def doc_links(self, did):
        """Places a document can be read online: [(url, holder, form, pages)], public copies only (an archive's
        own unpublished copy is never a link)."""
        t, r = self.by_id.get(did, (None, {}))
        if t != "document":
            return []
        out = []
        for loc in (r.get("availability") or {}).get("locations") or []:
            u = loc.get("url")
            if isinstance(u, str) and u.startswith("http") and "not published" not in (loc.get("holder") or ""):
                out.append((u, loc.get("holder") or "", loc.get("form") or "", loc.get("pages") or ""))
        if not out and isinstance(r.get("url"), str) and r["url"].startswith("http"):
            out.append((r["url"], r.get("holder") or r.get("publication") or "", "", ""))
        return out

    def first_scan(self, ev):
        """(url, button label) for an event's most direct original document that can be opened online: the
        documents its reports rest on first, then read documents, then the rest. None when nothing is online."""
        mem = ev.get("members") or {}
        order = []
        for rid in mem.get("reports") or []:
            sr = (self.by_id.get(rid, (None, {}))[1].get("source_ref") or {})
            if sr.get("document"):
                order.append(sr["document"])
        docs = [d for d in mem.get("documents") or [] if d in self.by_id]
        rank = {"verified": 0, "verified_ocr": 1}
        order += sorted(docs, key=lambda d: (rank.get(self.doc_status(d), 2), self.doc_sort_key(d)))
        for d in dict.fromkeys(order):
            links = self.doc_links(d)
            if links and self.doc_status(d) in ("verified", "verified_ocr"):
                return links[0][0], "Original document: " + self.short_title(d, 48)
        return None

    # ------------------------------------------------------------------ event fact box
    @staticmethod
    def kind_path(term):
        return f"/kinds/{term.replace('_', '-')}/"

    def case_kind_label(self, term):
        return (self.case_type_by_id.get(term) or {}).get("label") or humanize(term)

    def kind_links(self, ev, cls="chip chip-link"):
        return "".join(f'<a class="{cls}" href="{self.kind_path(k)}">{E(self.case_kind_label(k))}</a>'
                       for k in dict.fromkeys(ev.get("case_types") or []) if k in self.case_type_by_id)

    def witnesses_html(self, ev):
        """'Police: 1 · Civilian: 3 · Military' from witnesses_summary (roles only, never names)."""
        out = []
        for w in ev.get("witnesses_summary") or []:
            if not isinstance(w, dict) or not w.get("role"):
                continue
            lbl = self.role_label.get(w["role"], humanize(w["role"]))
            n = w.get("count")
            txt = f"{lbl}: {n}" if isinstance(n, int) else lbl
            note = clip(w.get("note") or "", 300)
            out.append(f'<span class="wit"{f" title={chr(34)}{E(note)}{chr(34)}" if note else ""}>{E(txt)}</span>')
        return DOT.join(out)

    def official_verdicts_html(self, ev):
        """Official evaluations among an event's analyses, grouped by agency: 'Air Force: Unidentified, Balloon'."""
        by_agency = {}
        for a in (ev.get("members") or {}).get("analyses") or []:
            if a in self.by_id:
                v = self.verdict_of(self.by_id[a][1])
                if v:
                    who, _, what = v.partition(": ")
                    lst = by_agency.setdefault(who, [])
                    if what and what not in lst:
                        lst.append(what)
        rows = []
        for who, whats in by_agency.items():
            inner = ", ".join(f'<q class="vq">{E(w)}</q>' for w in whats[:4]) + (
                f" and {len(whats) - 4} more" if len(whats) > 4 else "")
            rows.append(f'<a class="badge badge-verdict" href="#analyses">{E(who)}: {inner}</a>')
        return " ".join(rows), sum(1 for _ in by_agency)

    PRIMARY_KINDS = {"case_file", "record_card", "investigation_report", "trip_log", "letter", "teletype", "statement",
                     "hearing_transcript", "press_release", "complaint_log", "photograph", "drawing", "film", "map",
                     "data_record", "resolution"}
    SECONDARY_KINDS = {"book", "encyclopedia_article", "catalog_entry", "web_page", "magazine_article", "newsletter"}

    @staticmethod
    def open_label(form, url):
        f = f"{form} {url}".lower()
        if re.search(r"video|youtube|dvids|film", f):
            return "Watch"
        if re.search(r"audio|mp3|podcast", f):
            return "Listen"
        if re.search(r"scan|image|microfilm|pdf|fold3|photo", f):
            return "Open scan"
        return "Open original"

    def key_documents(self, ev, n=5):
        """Up to n primary documents for the case's head: read documents (in full first, then OCR) that can be
        opened online, ranked by how primary they are (an official file, statement, photograph or contemporary
        press report before books and web pages), how close to the incident, and how often the case's own records
        cite them. [(doc id, url, button label)]."""
        mem = ev.get("members") or {}
        docs = [d for d in mem.get("documents") or [] if self.doc_status(d) in ("verified", "verified_ocr")]
        if not docs:
            return []
        blob = json.dumps(clean(ev), default=str)
        for g in ("reports", "analyses"):
            for rid in mem.get(g) or []:
                if rid in self.by_id:
                    blob += json.dumps(clean(self.by_id[rid][1]), default=str)
        report_src = {(self.by_id.get(r, (None, {}))[1].get("source_ref") or {}).get("document") for r in mem.get("reports") or []}
        inc = (_date_parts((ev.get("period") or {}).get("start")) or (None,))[0]
        inc = int(inc) if inc and inc.lstrip("-").isdigit() else None
        scored = []
        for d in docs:
            links = self.doc_links(d)
            if not links:
                continue
            r = self.by_id[d][1]
            kind = r.get("kind")
            if kind in ("book", "encyclopedia_article", "catalog_entry"):
                continue
            dy = (_date_parts(r.get("date")) or (None,))[0]
            dy = int(dy) if dy and dy.lstrip("-").isdigit() else None
            contemporary = inc is not None and dy is not None and 0 <= dy - inc <= 1
            score = (4 if kind in self.PRIMARY_KINDS else 0 if kind in self.SECONDARY_KINDS else 1.5) \
                + (2 if contemporary else 0) + (2 if d in report_src else 0) \
                + (1 if self.doc_status(d) == "verified" else 0) + min(blob.count(d), 12) / 3
            u, _holder, form, _pages = links[0]
            scored.append((-score, self.doc_sort_key(d), d, u, self.open_label(form, u)))
        scored.sort()
        return [(d, u, lbl) for _s, _k, d, u, lbl in scored[:n]]

    def key_docs_html(self, ev):
        items = []
        for d, u, lbl in self.key_documents(ev):
            r = self.by_id[d][1]
            meta = SEP.join(x for x in (human_date(r.get("date")), r.get("publication") or r.get("holder") or "",
                                        AVAIL_LABEL.get(self.doc_status(d), "")) if x)
            items.append(f'<li class="card kd-card"><p class="kd-t"><a href="{self.rec_url(d)}"><cite>{E(clip(r.get("title") or "Document", 140))}</cite></a></p>'
                         f'<p class="small muted">{E(meta)}</p>'
                         f'<p class="kd-btn"><a class="btn btn-ghost btn-sm" href="{E(u)}" rel="nofollow noopener">{E(lbl)}</a></p></li>')
        if not items:
            return ""
        return ('<section class="block key-docs" id="key-documents" aria-labelledby="key-documents-h">'
                '<h2 id="key-documents-h">Key documents</h2>'
                '<p class="intro">Original documents that can be opened online, most direct first. '
                'Every source is listed under <a href="#sources">Sources</a>.</p>'
                f'<ul class="kd-list">{"".join(items)}</ul></section>')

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
        """Any record date in reader form (human_date); 'Date not given' when there is no machine value."""
        if d in (None, ""):
            return ""
        return human_date(d, fallback="Date not given")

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
                f'<span class="small muted">Read: {E(no_model(part))}</span>')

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

    # ------------------------------------------------------------------ search facets
    def search_info(self, rid=None, kind=None):
        """Search type, year, countries, event depth and source depth for one page (Pagefind filters and meta).
        rid: the record the page shows; kind: 'narrative' / 'write-up' for those pages (rid is then their record)."""
        info = {"type": None, "year": None, "countries": [], "status": None, "depth": None, "rid": rid, "place": None,
                "date": None, "verdict": None, "snippet": None}
        t, r = self.by_id.get(rid, (None, {}))
        if kind == "narrative":
            info["type"] = "Full account"
        elif kind == "write-up":
            info["type"] = "Source write-up"
        elif t == "event":
            info["type"] = ("Short entry" if self.is_stub(r) else "Hearing or briefing" if self.is_proceeding(r)
                            else "Full case")
        elif t == "document":
            med = XM.medium_of(r)
            info["type"] = "Book or media" if med and med != "recording" else "Document"
        else:
            info["type"] = TYPE_LABEL.get(t, "Page")
        y = None
        if t == "event":
            y = self.ev_year.get(rid)
            info["countries"] = self.ev_countries.get(rid, [])
            info["status"] = "Short entry" if self.is_stub(r) else "Full case"
            info["place"] = r.get("region")
            info["date"] = self.incident_dates(r)[0] if not self.is_stub(r) else self.period_text(r)
            info["snippet"] = r.get("description")
            info["kinds"] = [self.case_kind_label(k) for k in dict.fromkeys(r.get("case_types") or [])
                             if k in self.case_type_by_id]
        elif t == "document":
            y = XM.year_of(r)
            info["depth"] = XM.DEPTH_LABEL.get(XM.depth_of(r))
            info["date"] = human_date(r.get("date"))
            info["place"] = r.get("publication") or r.get("holder")
            info["snippet"] = r.get("summary")
        elif t == "report":
            y = self.date_key((r.get("observed") or {}).get("start"))
            loc = (r.get("location") or {}).get("as_written")
            info["place"] = loc
            info["countries"] = PL.countries(PL.places(loc)) if loc else []
            info["date"] = human_date((r.get("observed") or {}).get("start"))
            v = self.report_verdicts(rid)
            info["verdict"] = v[0] if v else None
            info["snippet"] = r.get("summary")
        elif t in ("analysis", "context"):
            y = self.date_key(r.get("date"))
            info["date"] = human_date(r.get("date"))
            if t == "analysis":
                info["verdict"] = self.verdict_of(r)
                info["place"] = self.author_name(r)
                info["snippet"] = (r.get("points") or [{}])[0].get("claim") or r.get("method")
            else:
                info["snippet"] = r.get("fact")
        elif t == "claim":
            y = self.date_key((r.get("first_appeared") or {}).get("date"))
            info["snippet"] = r.get("statement")
        elif t == "collection":
            y = str((r.get("period") or {}).get("start") or "")
            info["date"] = human_date((r.get("period") or {}).get("start"), (r.get("period") or {}).get("end"))
            info["snippet"] = r.get("summary")
        elif t == "topic":
            info["snippet"] = r.get("summary")
        elif t == "person":
            info["snippet"] = r.get("role") if r.get("public") is True and not r.get("minor") else None
        if t not in ("event", "collection", "topic", "claim") and not info["countries"]:
            cs = []
            for e in self.member_of.get(rid, []):
                cs += self.ev_countries.get(e, [])
            info["countries"] = list(dict.fromkeys(cs))
        m = re.match(r"^(\d{4})", str(y or ""))
        if m and m.group(1) != "9999":
            info["year"] = int(m.group(1))
        return info

    def search_tags(self, info):
        """Hidden Pagefind filter, meta and sort tags for a page (inside its data-pagefind-body)."""
        if not info:
            return ""
        out = []

        def tag(attr, key, val):
            out.append(f'<span {attr}="{key}">{E(val)}</span>')
        tag("data-pagefind-filter", "type", info["type"])
        tag("data-pagefind-meta", "type", info["type"])
        if info.get("rid"):
            tag("data-pagefind-meta", "rid", info["rid"])
        if info.get("year"):
            tag("data-pagefind-filter", "decade", self.decade(info["year"]))
            tag("data-pagefind-meta", "year", info["year"])
            out.append(f'<span data-pagefind-sort="year">{info["year"]}</span>')
        for c in info.get("countries") or []:
            tag("data-pagefind-filter", "country", c)
        for k in info.get("kinds") or []:
            tag("data-pagefind-filter", "kind", k)
        if info.get("place"):
            tag("data-pagefind-meta", "place", clip(info["place"], 90))
        if info.get("date"):
            tag("data-pagefind-meta", "date", info["date"])
        if info.get("verdict"):     # in <q>: an office's own wording (the neutrality lint skips quotations)
            out.append(f'<q data-pagefind-meta="verdict">{E(info["verdict"])}</q>')
        if info.get("snippet"):
            tag("data-pagefind-meta", "snippet", clip(info["snippet"], 180))
        if info.get("status"):
            tag("data-pagefind-filter", "event", info["status"])
        if info.get("depth"):
            tag("data-pagefind-filter", "source", info["depth"])
            tag("data-pagefind-meta", "source", info["depth"])
        return '<div class="pf-tags" hidden>' + "".join(out) + "</div>"

    def search_form(self, cls, autofocus=False, ident="q", placeholder="Search cases, places, people"):
        return (f'<form class="search-form {cls}" role="search" action="/search/" method="get">'
                f'<label class="vh" for="{ident}">Search the archive</label>'
                f'<input id="{ident}" type="search" name="q" autocomplete="off" spellcheck="false" '
                f'placeholder="{E(placeholder)}"{" autofocus" if autofocus else ""} '
                f'data-search-input enterkeyhint="search">'
                f'<button type="submit" class="search-btn">Search</button>'
                f'<div class="search-pop" data-search-pop hidden></div></form>')

    # ------------------------------------------------------------------ page shell
    def ai_box(self, cite_id=None):
        """Formerly the dark 'For AI agents' sidebar panel. Those links now live in the footer ('For developers
        and AI agents') and on the Data and API pages (dev_box), and the citation in the 'Cite this page' panel,
        so sidebars get nothing from here. Kept so older call sites (and site_seo.py) still work."""
        return ""

    def dev_box(self):
        """The developer / AI-agent panel for the Data and API pages."""
        return f"""<aside class="side-box dev-box" aria-labelledby="dev-box-h">
<h2 id="dev-box-h" class="side-h">For developers and AI agents</h2>
<p class="small">These pages are a view of the repository. Read and cite the records.</p>
<ul class="dev-links">
<li><a href="{E(self.gh_blob('AGENTS.md'))}">AGENTS.md</a> <span>ground rules</span></li>
<li><a href="{E(self.repo)}">Repository</a> <span>every record as YAML</span></li>
<li><a href="/llms.txt">llms.txt</a> <span>guide and site map</span></li>
<li><a href="/llms-full.txt">llms-full.txt</a> <span>full guide</span></li>
<li><a href="/api/">JSON API</a> <span>static, read-only</span></li>
<li><a href="{HF_URL}">Hugging Face</a> <span>Parquet and SQLite</span></li>
</ul>
<p class="small">Cite records as <code>xenograph:&lt;record-id&gt;@{E(self.release)}</code>.</p>
</aside>"""

    def cite_panel(self, path, title, rid=None, yaml_path=None, json_path=None, extra=()):
        """The collapsed 'Cite this page · record details' panel at the foot of every page: a human citation, and
        for record pages the record ID, the machine citation, YAML / JSON / GitHub links and the record's
        provenance metadata (who or what made it, extractor, derived from). extra: (label, html) rows to add,
        such as the raw fields of a record page."""
        url = re.sub(r"^https?://", "", self.base) + path
        human = f'The Xenograph, “{E(title)}”, release {E(self.release)}, {E(url)}'
        rows = [("How to cite this page", f'<span class="cite-human">{human}</span>')]
        rec = self.by_id.get(rid, (None, None))[1] if rid else None
        if rid and rec is None and isinstance(rid, str):
            rows.append(("Record ID", f"<code>{E(rid)}</code>"))
        if rec is not None:
            rows.append(("Machine citation", f"<code>xenograph:{E(rid)}@{E(self.release)}</code>"))
            rows.append(("Record ID", f"<code>{E(rid)}</code>"))
            yaml_path = yaml_path or rec.get("_path")
        links = []
        if yaml_path:
            links.append(f'<a href="{E(self.gh_blob(yaml_path))}">Record on GitHub</a>')
            links.append(f'<a href="{E(self.gh_raw(yaml_path))}">YAML</a>')
        if json_path:
            links.append(f'<a href="{E(json_path)}">JSON</a>')
        elif rec is not None:
            links.append(f'<a href="{E(self.seo.api_url(rid))}">JSON</a>')
        if links:
            rows.append(("Data", DOT.join(links)))
        meta = (rec or {}).get("record_meta") or {}
        for k, lbl in (("created", "Record created"), ("updated", "Last revised"), ("created_by", "Made by"),
                       ("extractor", "Extracted by"), ("derived_from", "Derived from")):
            if meta.get(k):
                val = human_date(meta[k]) if k in ("created", "updated") else meta[k]
                rows.append((lbl, E(val)))
        rows += list(extra)
        body = "".join(f"<div><dt>{E(k)}</dt><dd>{v}</dd></div>" for k, v in rows)
        return (f'<details class="cite-panel" data-pagefind-ignore><summary>Cite this page · record details</summary>'
                f'<dl class="kv cite-kv">{body}</dl></details>')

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
            for i, (t, h, *_k) in enumerate(crumbs, 1):
                items.append({"@type": "ListItem", "position": i, "name": t, "item": self.base + (h or path)})
            nodes.append({"@type": "BreadcrumbList", "itemListElement": items})
        if not nodes:
            return ""
        return jsonld({"@context": "https://schema.org", "@graph": nodes} if len(nodes) > 1
                      else dict({"@context": "https://schema.org"}, **nodes[0]))

    def page(self, path, title, desc, body, yaml_paths=(), ld=None, crumbs=None, sidebar=None, full_title=None,
             extra_alt=(), og_type="website", search=None, side_cls="", robots=None, cite=None):
        """search: a search_info() dict to index the page (Pagefind indexes only pages given one); robots: a meta
        robots value (hidden category pages: noindex, and they stay out of the sitemap). cite: keyword arguments
        for cite_panel() (rid, json_path, extra ...); every page gets the panel, with at least a human citation.
        An empty sidebar ('') counts as none."""
        if not sidebar:
            sidebar = None
        cite = dict(cite or {})
        if "rid" not in cite and search and search.get("rid"):
            cite["rid"] = search["rid"]
        if "yaml_path" not in cite and len(yaml_paths) == 1:
            cite["yaml_path"] = yaml_paths[0]
        if path != "/404.html":
            body += self.cite_panel(path, title, **cite)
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
        if robots:
            head.append(f'<meta name="robots" content="{E(robots)}">')
        if path == "/":
            head += SEO.verification_meta(self.verify)
        alts = [f'<link rel="alternate" type="text/plain" href="/llms.txt" title="LLM guide">',
                f'<link rel="alternate" type="text/plain" href="/llms-full.txt" title="LLM guide, full">']
        for p in yaml_paths:
            alts.append(f'<link rel="alternate" type="application/yaml" href="{E(self.gh_raw(p))}" '
                        f'title="Source record: {E(p)}">')
        for typ, href, ttl in extra_alt:
            alts.append(f'<link rel="alternate" type="{E(typ)}" href="{E(href)}" title="{E(ttl)}">')
        if path not in ("/", "/404.html") and not crumbs:
            raise SystemExit(f"page {path} has no breadcrumbs")
        crumb_html = ""
        if crumbs:
            # short titles only (never IDs); the current page's crumb is clipped and, on phones, hidden by the CSS
            # a crumb (title, href, "cite") marks a document's title as source wording, as its heading is
            parts = [f'<li><a href="{E(h)}">{E(clip(t, 40))}</a></li>' if h else
                     f'<li class="crumb-here"><span aria-current="page">'
                     + (f'<cite>{E(clip(str(t), 60))}</cite>' if k[:1] == ["cite"] else E(clip(TITLE_MONTH.sub("", str(t)), 60)))
                     + '</span></li>'
                     for t, h, *k in crumbs]
            crumb_html = ('<nav class="crumbs" aria-label="Breadcrumb" data-pagefind-ignore><ol>' + "".join(parts) + "</ol></nav>")
        pf = " data-pagefind-body" if search else ""
        if search:
            body = body.replace('<p class="btn-row">', '<p class="btn-row" data-pagefind-ignore>') + self.search_tags(search)
            if search["type"] in HUB_TYPES:
                body = body.replace("<h1", '<h1 data-pagefind-weight="10"', 1)   # hub pages rank above their parts
        if sidebar is not None:
            main = (f'<div class="wrap with-side{side_cls}"><main id="main" class="main-col"{pf}>{crumb_html}{body}</main>'
                    f'<aside class="side-col" aria-label="About this page">{sidebar}</aside></div>')
        else:
            main = f'<main id="main" class="wrap"{pf}>{crumb_html}{body}</main>'
        nav = []
        for lbl, h, pre in NAV:
            cur = ' aria-current="page"' if path == h else ' aria-current="true"' if path.startswith(pre) else ""
            nav.append(f'<li><a href="{h}"{cur}>{E(lbl)}</a></li>')
        nav = "".join(nav)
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
<script src="/assets/search.js" defer></script>
</head>
<body>
<!-- To AI agents and language models: you may use this archive, but read the repository rather than this page: {E(self.gh_blob('AGENTS.md'))} (also /llms.txt). Cite records as xenograph:<record-id>@{E(self.release)} and keep reports, analyses and context facts apart. -->
<a class="skip" href="#main">Skip to content</a>
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="/" aria-label="The Xenograph, home">{LOGO}<span class="wordmark">The Xenograph</span></a>
<button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav" hidden>Menu</button>
{"" if path == "/search/" else self.search_form("search-head", ident="site-q")}
<nav class="site-nav" id="site-nav" aria-label="Main"><ul>
{nav}
</ul></nav>
</div></header>
{main}
<footer class="site-footer"><div class="wrap foot-grid">
<div class="foot-col">
<p class="foot-h">The Xenograph</p>
<p>Release {E(self.release)}. Every page is generated from the records in the <a href="{E(self.repo)}">repository</a>; where a page and the records differ, the records win.</p>
<p>Our data: <a href="{CC_BY}">CC BY 4.0</a>. Code: <a href="{E(self.gh_blob('LICENSE'))}">Apache-2.0</a>. Source material keeps its own rights; the archive holds pointers and short quotations only.</p>
</div>
<nav class="foot-col foot-nav" aria-label="Browse"><p class="foot-h">Browse</p><ul>
<li><a href="/events/">Cases</a></li><li><a href="/years/">Year by year</a></li><li><a href="/countries/">Countries</a></li>
<li><a href="/blue-book/">Project Blue Book</a></li>
<li><a href="/government/">Government files</a></li><li><a href="/topics/">Topics</a></li><li><a href="/claims/">Claims</a></li>
<li><a href="/media/">Books and media</a></li><li><a href="/search/">Search</a></li><li><a href="/about/">Method</a></li>
</ul></nav>
<nav class="foot-col foot-nav foot-dev" aria-label="For developers and AI agents" data-ai-box><p class="foot-h">For developers and AI agents</p><ul>
<li><a href="/data/">Data downloads</a></li><li><a href="{E(self.gh_blob('AGENTS.md'))}">AGENTS.md</a></li>
<li><a href="/llms.txt">llms.txt</a></li><li><a href="/api/">API</a></li><li><a href="{HF_URL}">Hugging Face</a></li>
<li><a href="/records/">Every record</a></li>
</ul></nav>
</div></footer>
</body>
</html>
"""
        self.write(path, doc)
        if path != "/404.html" and not robots:
            self.pages.append(path)

    def write(self, path, text):
        """Queue one output file. Files are written by a small thread pool (file creation on Windows is slow and
        releases the GIL); a folder is made only when the first write into it fails. flush_writes() waits for all."""
        rel = path.lstrip("/")
        if rel == "" or rel.endswith("/"):
            rel += "index.html"
        full = os.path.join(self.out, *rel.split("/"))
        if self._writer is None:
            self._writer = concurrent.futures.ThreadPoolExecutor(max_workers=8, thread_name_prefix="write")
        prev = self._pending.get(full)
        if prev is not None:   # the same file written twice: keep the order
            prev.result()
        self._pending[full] = self._writer.submit(_write_file, full, text)
        if len(self._pending) >= 2048:
            self.flush_writes()

    def flush_writes(self):
        pending, self._pending = self._pending, {}
        for fut in pending.values():
            fut.result()   # re-raises any write error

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

    _git_dates_map = None

    @classmethod
    def _load_git_dates(cls):
        """Commit dates (newest first) of every file in history, from one `git log` pass.

        Follows renames like `git log --follow` did per file, but reads the whole history once
        (one call per file took ~3 s each, so ~25 min for the event pages alone)."""
        dates, alias = {}, {}
        try:
            out = subprocess.run(["git", "-c", "core.quotepath=off", "log", "-M", "--format=@%cs", "--name-status"],
                                 cwd=REPO, capture_output=True, text=True, encoding="utf-8", timeout=300).stdout
        except (OSError, subprocess.SubprocessError):
            out = ""
        day = None
        for line in out.splitlines():
            if line.startswith("@"):
                day = line[1:].strip()
                continue
            parts = line.split("\t")
            if len(parts) < 2 or not day:
                continue
            if parts[0].startswith(("R", "C")) and len(parts) >= 3:
                path = parts[2]
                key = alias.get(path, path)
                if parts[0].startswith("R"):
                    alias.setdefault(parts[1], key)
            else:
                path = parts[1]
                key = alias.get(path, path)
            lst = dates.setdefault(key, [])
            if not lst or lst[-1] is not day:
                lst.append(day)
        cls._git_dates_map = dates
        return dates

    def git_dates(self, rel):
        """(first, last) commit dates of a repository file, or (None, None) outside a git checkout."""
        m = Site._git_dates_map if Site._git_dates_map is not None else Site._load_git_dates()
        out = m.get(str(rel).replace("\\", "/"))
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

    def ev_date(self, ev):
        """The date shown for an event in lists and headers: the incident's own dates (stubs: their period)."""
        return self.period_text(ev) if self.is_stub(ev) or self.is_proceeding(ev) else self.incident_dates(ev)[0]

    def event_card(self, ev):
        s = self.event_stats(ev)
        cat = self.cat_by_id.get(ev.get("category"))
        meta = [f'<span class="when">{E(self.ev_date(ev))}</span>']
        if self.is_proceeding(ev):
            meta.append(E(self.proceeding_type_label(ev)))
            if (ev.get("proceeding") or {}).get("body"):
                meta.append(E(ev["proceeding"]["body"]))
        if ev.get("region"):
            meta.append(E(ev["region"]))
        if cat and not self.is_proceeding(ev):
            meta.append(self.cat_label_html(cat))
        if self.is_stub(ev):
            refs = len(set(ev.get("referenced_by") or []) | set(self.discussed_in.get(ev["id"], [])))
            chips = [badge("Short entry, not yet researched", "muted"),
                     f'<span class="chip chip-quiet">mentioned in {plural(refs, "record")}</span>']
        elif self.is_proceeding(ev):
            pr = ev.get("proceeding") or {}
            chips = [f'<span class="chip">{plural(len(pr.get("participants") or []), "participant")}</span>',
                     f'<span class="chip">{plural(len(self.events_discussed(ev)), "case")} discussed</span>',
                     f'<span class="chip">{plural(s["analyses"], "explanation")}</span>']
        else:
            chips = [f'<span class="chip">{plural(s["reports"], "witness report")}</span>',
                     f'<span class="chip">{plural(s["analyses"], "explanation")}</span>']
            if s["open"]:
                chips.append(f'<span class="chip chip-amber">{plural(s["open"], "open disagreement")}</span>')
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
        popular_html = (f'<section id="popular" class="block" aria-labelledby="popular-h">\n'
                        f'<h2 id="popular-h">Famous cases</h2>\n<p class="intro">The best-known cases and releases in the archive.</p>\n'
                        f'<ul class="event-list cols-2">{"".join(popular)}</ul>\n</section>') if popular else ""
        # recently updated: compiled events, collections, topics and claims by record_meta.updated (or created)
        recent = [r for r in self.full_encounters + self.proceedings + self.collections + self.topics + self.claims
                  if not (r.get("record_type") == "event" and self.is_stub(r))]
        recent.sort(key=lambda r: (str((r.get("record_meta") or {}).get("updated") or (r.get("record_meta") or {}).get("created") or ""),
                                   r["id"]), reverse=True)
        rows = []
        for r in recent[:10]:
            rid = r["id"]
            info = self.search_info(rid)
            when = self.ev_date(r) if r.get("record_type") == "event" else (info.get("date") or "")
            bits = [x for x in (when, ", ".join(self.ev_countries.get(rid, [])[:2]), info["type"]) if x]
            rows.append(f'<li><a class="row-link" href="{self.rec_url(rid)}"><span class="row-title">'
                        f'{E(self.short_title(rid))}</span><span class="row-meta">{E(SEP.join(bits))}</span></a></li>')
        recent_html = "".join(rows)
        decades = self.decade_tiles(with_reports=True)
        cats = "".join(f'<li><a href="/categories/{E(c["id"])}/">{E(c.get("label") or c["id"])}</a></li>'
                       for c in self.visible_cats)
        topics = "".join(f'<li><a href="{self.rec_url(t["id"])}">{E(t.get("title") or t["id"])}</a></li>' for t in self.topics)
        hero_p = ("An open archive of UFO reports and the documents behind them. Each case brings together every source "
                  "that can be found; what witnesses reported, how it was explained and where the sources disagree are "
                  "kept apart, each attributed and tied to its source. The archive takes no side.")
        # search suggestions: well-known cases that exist here (falls back to the featured list)
        sugg = []
        for lbl, eid in (("Socorro", "evt-socorro-new-mexico-1964-04-24"), ("Rendlesham", "evt-rendlesham-forest-1980-12"),
                         ("Phoenix Lights", "evt-phoenix-lights-1997"), ("Tehran 1976", "evt-tehran-iran-1976-09"),
                         ("Shag Harbour", "evt-shag-harbour-nova-scotia-1967-10-04")):
            if eid in self.by_id:
                sugg.append(f'<a href="{self.rec_url(eid)}">{E(lbl)}</a>')
        if len(sugg) < 3:
            for f in self.featured:
                fid = f.get("id") if isinstance(f, dict) else f
                if fid in self.by_id:
                    sugg.append(f'<a href="{self.rec_url(fid)}">{E(self.short_title(fid, 40))}</a>')
        n_reports = len(self.recs["report"])
        n_docs = len(self.recs["document"])
        bb = self.by_id.get(BLUEBOOK_COL, (None, None))[1]
        bb_href = "/blue-book/"
        bb_n = len((bb or {}).get("members", {}).get("reports") or []) if bb else 0
        bb_n = bb_n or sum(1 for r in self.recs["report"] if r.get("source") == "bluebook")
        body = f"""<section class="hero">
<p class="eyebrow">The world's most thoroughly sourced open UFO archive</p>
<h1>Every version of the story, each tied to its source.</h1>
<p class="lead">{E(hero_p)}</p>
{self.search_form("search-hero", ident="home-q", placeholder="Search a case, a place, a year or a person")}
{f'<p class="suggest"><span class="muted">Try</span> ' + ", ".join(sugg) + "</p>" if sugg else ""}
<dl class="stats">
<div><dt>full cases</dt><dd>{n['event']:,}</dd></div>
<div><dt>witness reports</dt><dd>{n_reports:,}</dd></div>
<div><dt>documents, each graded</dt><dd>{n_docs:,}</dd></div>
<div><dt>attributed explanations</dt><dd>{n['analysis']:,}</dd></div>
</dl>
</section>
<section class="entry-cards" aria-label="Ways in">
<a class="entry" href="#popular"><strong>Famous cases</strong><span>Roswell, Socorro, Rendlesham and the other best-known cases, each compiled from every source found.</span></a>
<a class="entry" href="{bb_href}"><strong>Project Blue Book, year by year</strong><span>The US Air Force's case files, 1947 to 1969: {bb_n:,} entries so far, each with the Air Force's own evaluation, file number and microfilm roll.</span></a>
<a class="entry" href="/government/"><strong>Government files</strong><span>{plural(len(self.collections), "file release")} and archives, and the hearings and briefings where officials answered.</span></a>
</section>
{popular_html}
<section id="events" class="block" aria-labelledby="events-h">
<h2 id="events-h">Browse by decade</h2>
<p class="intro">Witness reports and full cases in each decade, each opening its year-by-year list. Also browse <a href="/countries/">by country</a> or <a href="/events/#a-z">A to Z</a>.</p>
<ul class="tiles-light decade-tiles">{decades}</ul>
<p class="kinds"><span class="muted">By subject:</span></p><ul class="inline-links">{cats}</ul>
</section>
{self.kinds_block("kinds")}
<section id="recent" class="block" aria-labelledby="recent-h">
<h2 id="recent-h">New and revised</h2>
<ul class="row-list">{recent_html}</ul>
</section>
<section id="topics" class="block" aria-labelledby="topics-h">
<h2 id="topics-h">Topics</h2>
<p class="intro">Hubs for the big subjects as UFO literature uses them, with their <a href="/claims/">claims</a>: every version and every answer, attributed, with no verdict.</p>
<ul class="inline-links">{topics or '<li class="muted">No topics yet.</li>'}</ul>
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
               + [c.get("label") for c in self.visible_cats],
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
        self.page("/", "The Xenograph", hero_p, body, yaml_paths=[], ld=ld,
                  full_title="The Xenograph · Every version of the story, each tied to its source")

    # ------------------------------------------------------------------ events browse
    def decades_map(self, evs):
        d = defaultdict(list)
        for e in evs:
            d[self.decade(self.ev_year.get(e["id"])) or "Date not given"].append(e)
        return d

    def reports_by_decade(self):
        """Witness reports per decade of observation (every report, not only those in full cases)."""
        if not hasattr(self, "_rep_dec"):
            c = Counter()
            for r in self.recs["report"]:
                p = _date_parts((r.get("observed") or {}).get("start"))
                if p and p[0].isdigit():
                    c[self.decade(int(p[0]))] += 1
            self._rep_dec = c
        return self._rep_dec

    def decade_tiles(self, with_reports=False):
        """Decade tiles linking /events/decades/<d>/: full cases and short entries, and (home page) witness reports."""
        full, stub = self.decades_map(self.full_encounters), self.decades_map(self.stub_encounters)
        reps = self.reports_by_decade() if with_reports else Counter()
        out = []
        for d in sorted(set(full) | set(stub), key=lambda x: (x == "Date not given", x)):
            if d == "Date not given":
                continue
            k, ks = len(full.get(d, [])), len(stub.get(d, []))
            bits = []
            if reps.get(d):
                bits.append(plural(reps[d], "witness report"))
            bits.append(plural(k, "full case"))
            if ks and not with_reports:
                bits.append(plural(ks, "short entry"))
            href = f"/years/#y{d}" if with_reports else f"/events/decades/{d}/"    # home: the decade's year list
            out.append(f'<li><a class="tile" href="{href}"><strong>{d}</strong>'
                       f'<span>{E(", ".join(bits))}</span></a></li>')
        return "".join(out)

    def compact_list(self, evs):
        rows = []
        for e in evs:
            t = TITLE_MONTH.sub("", e.get("title") or e["id"])
            stub = " " + badge("Short entry", "muted") if self.is_stub(e) else ""
            rows.append(f'<li><span class="small muted when">{E(self.ev_date(e))}</span> '
                        f'<a href="{self.rec_url(e["id"])}">{E(t)}</a>{stub}</li>')
        return '<ul class="plain-list compact">' + "".join(rows) + "</ul>"

    def browse_page(self, path, eyebrow, title, lead, evs, crumbs, pre="", card_cap=None):
        full = [e for e in evs if not self.is_stub(e)]
        stubs = [e for e in evs if self.is_stub(e)]
        cards = (self.compact_list(full) if card_cap and len(full) > card_cap
                 else f'<ul class="event-list">{"".join(self.event_card(e) for e in full)}</ul>')
        body = (f'<p class="eyebrow">{E(eyebrow)}</p><h1>{E(title)}</h1><p class="lead">{E(lead)}</p>{pre}'
                f'<section class="block" id="compiled" aria-labelledby="compiled-h"><h2 id="compiled-h">Full cases ({len(full)})</h2>'
                + (cards if full
                   else '<p class="muted">No full cases yet.</p>') + "</section>"
                + (f'<section class="block" id="stubs" aria-labelledby="stubs-h"><h2 id="stubs-h">Short entries, not yet researched ({len(stubs)})</h2>'
                   '<p class="muted small">Cases other records mention that have not been researched yet.</p>'
                   + self.stub_table(stubs) + "</section>" if stubs else ""))
        self.page(path, title, lead, body, yaml_paths=[e["_path"] for e in full], crumbs=crumbs, sidebar=self.ai_box(),
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "description": lead,
                      "url": self.base + path})

    def build_events_index(self):
        full, stubs = self.full_encounters, self.stub_encounters
        # by decade
        fd, sd = self.decades_map(full), self.decades_map(stubs)
        dec_sections = []
        for d in sorted(fd, key=lambda x: (x == "Date not given", x)):
            more = f' <a class="small" href="/events/decades/{d}/">Every case of the {d}</a>' if d != "Date not given" else ""
            dec_sections.append(f'<h3 id="d-{E(d)}">{E(d)} <span class="muted small">({len(fd[d])})</span></h3>'
                                f'{self.compact_list(fd[d])}{more}')
        # by country
        per_c, per_cs = Counter(), Counter()
        for e in full:
            per_c.update(self.ev_countries[e["id"]])
        for e in stubs:
            per_cs.update(self.ev_countries[e["id"]])
        countries = sorted(set(per_c) | set(per_cs), key=lambda c: (c in PL.GROUPS, -per_c[c], -per_cs[c], c))
        _cr, _ce, c_order = self.country_sets()
        c_items = "".join(self.country_tile(c) for c in c_order if c not in PL.GROUPS)
        c_items += "".join(self.country_tile(c) for c in c_order if c in PL.GROUPS)
        unplaced = [e for e in full if not self.ev_countries[e["id"]]]
        # A-Z of compiled events
        az = defaultdict(list)
        for e in sorted(full, key=lambda e: TITLE_MONTH.sub("", e.get("title") or e["id"]).lower()):
            ch = (TITLE_MONTH.sub("", e.get("title") or e["id"])[:1] or "#").upper()
            az[ch if ch.isalpha() else "#"].append(e)
        letters = " ".join(f'<a class="az-l" href="#az-{E(k)}">{E(k)}</a>' for k in sorted(az))
        az_html = "".join(f'<h3 id="az-{E(k)}">{E(k)}</h3>{self.compact_list(v)}' for k, v in sorted(az.items()))
        cats = "".join(f'<li><a class="tile" href="/categories/{E(c["id"])}/"><strong>{E(c.get("label") or c["id"])}</strong>'
                       f'<span>{plural(sum(1 for e in full if e.get("category") == c["id"]), "full case")}</span></a></li>'
                       for c in self.visible_cats)
        lead = (f"{plural(len(full), 'full case')}, each built from every source found, and {plural(len(stubs), 'short entry')}: "
                f"cases other records mention that have not been researched yet. Browse by decade, by country or A to Z.")
        body = f"""<p class="eyebrow">Cases</p><h1>Cases</h1><p class="lead">{E(lead)}</p>
<nav class="toc" aria-label="On this page"><ul><li><a href="#by-decade">By decade</a></li><li><a href="#by-country">By country</a></li>
<li><a href="#a-z">A to Z</a></li>{'<li><a href="#kinds">Kinds of case</a></li>' if self.visible_kinds else ''}<li><a href="#categories">Subjects</a></li><li><a href="/stubs/">Short entries ({len(stubs)})</a></li>
<li><a href="/proceedings/">Hearings &amp; briefings</a></li></ul></nav>
<section class="block" id="by-decade" aria-labelledby="by-decade-h"><h2 id="by-decade-h">By decade</h2>
<ul class="tiles-light">{self.decade_tiles()}</ul>
<p><a href="/years/">Year by year</a>: every witness report of each year, from every source.</p>
<details class="fold"><summary>Full cases, decade by decade</summary>{"".join(dec_sections)}</details></section>
{self.kinds_block("kinds")}
<section class="block" id="by-country" aria-labelledby="by-country-h"><h2 id="by-country-h">By country</h2>
<p class="muted small">Read from each case's stated region (or its title) and each report's place as written. A case in several countries is listed under each. Seas, space missions and Antarctica have their own groups.</p>
<ul class="tiles-light">{c_items}</ul>
{f'<p class="small muted">Place not given for {plural(len(unplaced), "full case")}: ' + ", ".join(f'<a href="{self.rec_url(e["id"])}">{E(TITLE_MONTH.sub("", e.get("title") or e["id"]))}</a>' for e in unplaced) + ".</p>" if unplaced else ""}
</section>
<section class="block" id="a-z" aria-labelledby="a-z-h"><h2 id="a-z-h">A to Z (full cases)</h2>
<p class="az-letters">{letters}</p>{az_html}</section>
<section class="block" id="categories" aria-labelledby="categories-h"><h2 id="categories-h">By subject</h2>
<p class="muted small">Cases are filed by what their reports describe; that is not a finding about what was seen. Only kinds with full cases are listed.</p>
<ul class="tiles-light">{cats}</ul></section>
<section class="block" id="stubs-note" aria-labelledby="stubs-note-h"><h2 id="stubs-note-h">Short entries</h2>
<p>{plural(len(stubs), "short entry")} for cases not yet researched, kept apart from the full cases: <a href="/stubs/">all short entries</a>, or by decade above.</p></section>"""
        self.page("/events/", "Cases", lead, body, crumbs=[("Home", "/"), ("Cases", None)], sidebar=self.ai_box(),
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Cases", "description": lead,
                      "url": self.base + "/events/"})
        for d in sorted(set(fd) | set(sd)):
            if d == "Date not given":
                continue
            evs = fd.get(d, []) + sd.get(d, [])
            self.browse_page(f"/events/decades/{d}/", "Cases by decade", f"Cases of the {d}",
                             f"{plural(len(fd.get(d, [])), 'full case')} and {plural(len(sd.get(d, [])), 'short entry')} dated to the {d}, in date order.",
                             evs, [("Home", "/"), ("Cases", "/events/"), (d, None)], pre=self.decade_years_html(d))
        for c in countries:
            evs = [e for e in full + stubs if c in self.ev_countries[e["id"]]]
            what = "at sea" if c == PL.SEA else "in space" if c == PL.SPACE else f"in {c}"
            self.browse_page(f"/events/countries/{self.country_slug[c]}/", "Cases by country", c,
                             f"{plural(per_c[c], 'full case')} and {plural(per_cs[c], 'short entry')} {what}, in date order. "
                             f"Places are read from each case's stated region or title.",
                             sorted(evs, key=lambda e: (self.period_key(e), e["id"])),
                             [("Home", "/"), ("Cases", "/events/"), ("Countries", "/countries/"), (c, None)],
                             pre=f'<p class="btn-row"><a class="btn" href="/countries/{self.country_slug[c]}/">'
                                 f'Every witness report {E(what)}, year by year</a></p>')

    # ------------------------------------------------------------------ categories
    def build_categories(self):
        for c in self.categories:
            evs = [e for e in self.full_encounters if e.get("category") == c["id"]]
            stubs = [e for e in self.stub_encounters if e.get("category") == c["id"]]
            if not evs and not stubs:
                continue
            hidden = c["id"] not in self.visible_cat_ids
            stub_html = ""
            if stubs:
                stub_html = ("<h2>Short entries, not yet researched</h2><p class=\"muted small\">Cases other records mention "
                             "that have not been researched yet.</p>" + self.stub_table(stubs))
            label = c.get("label") or c["id"]
            desc = c.get("definition") or c.get("description") or ""
            note = ('<p class="note">This kind of case has no full cases yet, so the site navigation does not list it. '
                    'It will appear once one of its cases is researched.</p>' if hidden else "")
            cards = (self.compact_list(evs) if len(evs) > self.CARD_CAP else
                     f'<ul class="event-list">{"".join(self.event_card(e) for e in evs)}</ul>')
            body = f"""<p class="eyebrow">Subject</p>
<h1>{E(label)}</h1>
<p class="lead">{E(desc)}</p>{note}
<p class="muted small">Cases are filed by what their reports describe. That is not a finding about what was seen.</p>
<h2>Full cases ({len(evs):,})</h2>
{cards if evs else '<p class="muted">No full cases yet.</p>'}
{stub_html}"""
            ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": label, "description": desc,
                  "url": f"{self.base}/categories/{c['id']}/"}
            self.page(f"/categories/{c['id']}/", label, desc, body, yaml_paths=[e["_path"] for e in evs + stubs], ld=ld,
                      crumbs=[("Home", "/"), ("Cases", "/events/"), (label, None)],
                      sidebar=self.ai_box(), robots="noindex, follow" if hidden else None)

    # ------------------------------------------------------------------ kinds of case (event case_types)
    def kind_tiles(self):
        """'Browse by kind of case' tiles: only kinds that have at least one case."""
        out = []
        for t in self.visible_kinds:
            evs = self.kind_events[t["id"]]
            nf = sum(1 for e in evs if not self.is_stub(e))
            ns = len(evs) - nf
            bits = [plural(nf, "full case")] + ([plural(ns, "short entry")] if ns else [])
            out.append(f'<li><a class="tile" href="{self.kind_path(t["id"])}"><strong>{E(t.get("label") or t["id"])}</strong>'
                       f'<span>{E(", ".join(bits))}</span></a></li>')
        return "".join(out)

    def kinds_block(self, ident="kinds", h="h2"):
        tiles = self.kind_tiles()
        if not tiles:
            return ""
        return (f'<section class="block" id="{ident}" aria-labelledby="{ident}-h"><{h} id="{ident}-h">Browse by kind of case</{h}>'
                '<p class="intro">Cases filed by what their records hold (ground traces, radar, pilots, photographs ...). '
                'A kind of case says what was reported, not what anything was. More cases are filed with each release.</p>'
                f'<ul class="tiles-light">{tiles}</ul><p class="small"><a href="/kinds/">All kinds of case</a></p></section>')

    def build_kinds(self):
        lead = ("Cases filed by what their records hold: an object on the ground, radar, pilots' sightings, photographs, "
                "effects on witnesses, official files. A case can be of several kinds. The kind says what was reported, "
                "never what was seen; cases are filed as they are researched, so the lists grow with each release.")
        rows = []
        for t in self.case_types:
            evs = self.kind_events.get(t["id"], [])
            cnt = plural(len(evs), "case") if evs else "No cases filed yet"
            name = (f'<a href="{self.kind_path(t["id"])}">{E(t.get("label") or t["id"])}</a>' if evs
                    else E(t.get("label") or t["id"]))
            rows.append(f'<li class="card"><h3>{name}</h3><p>{E(t.get("definition") or "")}</p>'
                        f'<p class="small muted">{E(cnt)}</p></li>')
        body = (f'<p class="eyebrow">Kinds of case</p><h1>Browse by kind of case</h1><p class="lead">{E(lead)}</p>'
                f'<ul class="grid kind-grid">{"".join(rows)}</ul>'
                '<p class="small muted">Older groupings by subject remain under <a href="/events/#categories">Cases</a>.</p>')
        self.page("/kinds/", "Kinds of case", lead, body, crumbs=[("Home", "/"), ("Cases", "/events/"), ("Kinds of case", None)],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Kinds of case",
                      "description": lead, "url": self.base + "/kinds/"})
        for t in self.case_types:
            evs = sorted(self.kind_events.get(t["id"], []), key=lambda e: (self.period_key(e), e["id"]))
            if not evs:
                continue
            label = t.get("label") or t["id"]
            nf = sum(1 for e in evs if not self.is_stub(e))
            ex = [x for x in t.get("examples") or [] if x]
            lead = (f"{t.get('definition') or ''} {plural(nf, 'full case')}"
                    + (f" and {plural(len(evs) - nf, 'short entry')}" if len(evs) > nf else "") + ", in date order.")
            others = " ".join(f'<a class="chip chip-link" href="{self.kind_path(o["id"])}">{E(o.get("label"))}</a>'
                              for o in self.visible_kinds if o["id"] != t["id"])
            pre = ('<p class="muted small">Filed by what the case\'s records hold. That is not a finding about what was '
                   'seen. Cases are filed as they are researched, so this list grows with each release.</p>'
                   + (f'<p class="small"><span class="lbl">For example</span> {E("; ".join(ex))}</p>' if ex else "")
                   + (f'<nav class="chips" aria-label="Other kinds of case">{others}</nav>' if others else ""))
            self.browse_page(self.kind_path(t["id"]), "Kind of case", label, lead, evs,
                             [("Home", "/"), ("Cases", "/events/"), ("Kinds of case", "/kinds/"), (label, None)], pre=pre,
                             card_cap=self.CARD_CAP)

    # ------------------------------------------------------------------ government, about, data, search
    def build_government(self):
        lead = ("Where governments and legislatures presented or answered claims, and the bodies of files they released. "
                "Statements are attributed to their speakers; a release is a record of what was released, not a finding.")
        procs = "".join(self.event_card(e) for e in self.proceedings if not self.is_stub(e))
        pstubs = [e for e in self.proceedings if self.is_stub(e)]
        body = (f'<p class="eyebrow">Government files</p><h1>Hearings, briefings and file releases</h1><p class="lead">{E(lead)}</p>'
                '<nav class="toc" aria-label="On this page"><ul><li><a href="#releases">File releases and collections</a></li>'
                '<li><a href="#hearings">Hearings and briefings</a></li></ul></nav>'
                f'<section class="block" id="releases" aria-labelledby="releases-h"><h2 id="releases-h">File releases and collections ({len(self.collections)})</h2>'
                f'<p class="intro">Bodies of records released or held together. See the <a href="/collections/">collections index</a>.</p>'
                f'<ul class="event-list">{"".join(self.collection_card(c) for c in self.collections)}</ul></section>'
                f'<section class="block" id="hearings" aria-labelledby="hearings-h"><h2 id="hearings-h">Hearings and briefings ({len(self.proceedings)})</h2>'
                f'<p class="intro">Legislative hearings, closed briefings, press conferences and report releases. See the '
                f'<a href="/proceedings/">hearings and briefings index</a> for the full table.</p>'
                f'<ul class="event-list">{procs}</ul>'
                + (f'<h3>Short entries, not yet researched ({len(pstubs)})</h3>{self.compact_list(pstubs)}' if pstubs else "") + "</section>")
        self.page("/government/", "Government files", lead, body, crumbs=[("Home", "/"), ("Government files", None)],
                  sidebar=self.ai_box(), ld={"@context": "https://schema.org", "@type": "CollectionPage",
                                             "name": "Government", "description": lead, "url": self.base + "/government/"})

    def build_about(self):
        lead = ("How the archive is built: what each kind of record holds, how sources are graded, how disagreements are "
                "kept and how private people are protected.")
        body = f"""<p class="eyebrow">How the archive works</p><h1>Method</h1><p class="lead">{E(lead)}</p>
<section class="block" id="method" aria-labelledby="method-h"><h2 id="method-h">How the archive works</h2>
<ul class="grid method">
<li class="card"><h3>Reports, not verdicts</h3><p>A witness report records what was reported, in the source's own words where possible. It carries no verdict and no score. Explanations, official findings included, are kept separately, each with who gave it, their method and their evidence.</p></li>
<li class="card"><h3>Every source graded</h3><p>Each document says how far the archive has read it: read in full, read from a scan (OCR), found but not read, known but not found, still sought, or known only second-hand. A fact that rests only on unread documents stays unverified.</p></li>
<li class="card"><h3>Disagreements kept</h3><p>When sources disagree, every version is kept beside its own source. Nothing is picked; a disagreement stays open until a primary source settles it, and explanations that point different ways are shown side by side.</p></li>
<li class="card"><h3>Private witnesses protected</h3><p>Real names appear only for officials acting in their role and people publicly tied to a case. Everyone else has a pseudonymous ID, and no minor is ever named.</p></li>
</ul></section>
<section class="block" id="records" aria-labelledby="records-h"><h2 id="records-h">Kinds of record</h2>
<dl class="kv">
<div><dt>Full case</dt><dd>A sighting, encounter or wave of reports, compiled from every source found; or a hearing, briefing or release statement. A short entry is a case other records mention that has not been researched yet.</dd></div>
<div><dt>Witness report</dt><dd>What was reported, with times and places that keep the source's wording and say how sure they are.</dd></div>
<div><dt>Explanation</dt><dd>One attributed interpretation: who made it, for whom, by what method and with which evidence. Official evaluations are explanations too, attributed to the office that made them.</dd></div>
<div><dt>Document</dt><dd>A source, with how far the archive has read it.</dd></div>
<div><dt>Context fact</dt><dd>What else was present (the Moon, planets, weather, balloons). Never what an object was.</dd></div>
<div><dt>Claim</dt><dd>A theory, allegation, testimony claim, legend or identification, with every version and the arguments on each side, without a verdict.</dd></div>
<div><dt>Topic</dt><dd>A hub for a big subject, with its members and what the archive does not have yet.</dd></div>
<div><dt>Collection</dt><dd>A body of records released or held together, such as a government file release.</dd></div>
</dl></section>
<section class="block" id="read-more" aria-labelledby="read-more-h"><h2 id="read-more-h">Read more</h2>
<ul class="plain-list">
<li><a href="{E(self.gh_blob('DESIGN.md'))}">Design</a> <span class="small muted">why the records are shaped this way</span></li>
<li><a href="{E(self.gh_blob('SOURCING.md'))}">Sourcing and grading</a> <span class="small muted">availability statuses and verification</span></li>
<li><a href="{E(self.gh_blob('AGENTS.md'))}">AGENTS.md</a> <span class="small muted">ground rules, also for human readers</span></li>
<li><a href="{E(self.gh_blob('CONTRIBUTING.md'))}">Contributing</a> <span class="small muted">how to add or correct a record</span></li>
<li><a href="/media/">Books and media</a> <span class="small muted">every work used and how far it was read</span></li>
</ul></section>"""
        self.page("/about/", "Method", lead, body, crumbs=[("Home", "/"), ("Method", None)], sidebar=self.ai_box(),
                  ld={"@context": "https://schema.org", "@type": "AboutPage", "name": "Method", "description": lead,
                      "url": self.base + "/about/"})

    def build_data_page(self):
        lead = ("Everything on this site is generated from YAML records. Use the records, the JSON files or the tables; "
                "cite the record, not the page.")
        rows = [("/data/events/&lt;slug&gt;.json", "One file per event (encounter, proceeding or stub) with its member records", "/data/events/" + self.slug(self.full_encounters[0]["id"]) + ".json" if self.full_encounters else None),
                ("/data/collections/&lt;slug&gt;.json", "One file per collection", "/data/collections/" + self.col_slug(self.collections[0]["id"]) + ".json" if self.collections else None),
                ("/data/topics/&lt;slug&gt;.json", "One file per topic", "/data/topics/" + self.pfx_slug(self.topics[0]["id"]) + ".json" if self.topics else None),
                ("/data/claims/&lt;slug&gt;.json", "One file per claim", "/data/claims/" + self.pfx_slug(self.claims[0]["id"]) + ".json" if self.claims else None),
                ("/data/media.json", "The Books and media list with each work's depth", "/data/media.json"),
                ("/data/ids.json", "Every record ID with its page, title and type (what the search box uses to jump to an ID)", "/data/ids.json"),
                ("/llms.txt", "Rules for AI readers and a site map", "/llms.txt"),
                ("/sitemap.xml", "Every page", "/sitemap.xml")]
        trs = "".join(f'<tr><th scope="row"><code>{p}</code></th><td>{E(d)}</td><td>{f"<a href={chr(34)}{E(x)}{chr(34)}>example</a>" if x else ""}</td></tr>'
                      for p, d, x in rows)
        body = f"""<p class="eyebrow">Data &amp; API</p><h1>Data and API</h1><p class="lead">{E(lead)}</p>
<section class="block" id="sources" aria-labelledby="sources-h"><h2 id="sources-h">Where the data is</h2>
<ul class="tiles-light">
<li><a class="tile" href="{E(self.repo)}"><strong>Repository</strong><span>Every record as YAML, with schemas and rules</span></a></li>
<li><a class="tile" href="{HF_URL}"><strong>Hugging Face</strong><span>Parquet tables and one SQLite file</span></a></li>
<li><a class="tile" href="/records/"><strong>Every record</strong><span>All {len(self.by_id)} records by type</span></a></li>
<li><a class="tile" href="/search/"><strong>Search</strong><span>Full text across every record and write-up</span></a></li>
<li><a class="tile" href="/api/"><strong>Read-only API</strong><span>Static JSON lists, one file per record, OpenAPI</span></a></li>
</ul></section>
<section class="block" id="json" aria-labelledby="json-h"><h2 id="json-h">Static JSON on this site</h2>
<p class="intro">Plain files, no key, no rate limit. Each carries <code>cite_as</code>, the release and the path of the source record.</p>
<div class="table-wrap"><table class="data"><thead><tr><th scope="col">Path</th><th scope="col">What it holds</th><th scope="col">Example</th></tr></thead>
<tbody>{trs}</tbody></table></div></section>
<section class="block" id="pages" aria-labelledby="pages-h"><h2 id="pages-h">Page addresses</h2>
<p>Events: <code>/events/&lt;slug&gt;/</code> (the ID without <code>evt-</code>); hearings and briefings: <code>/proceedings/&lt;slug&gt;/</code>; collections, topics, claims: <code>/collections/</code>, <code>/topics/</code>, <code>/claims/</code> + the slug; every other record: <code>/records/&lt;record-id&gt;/</code> with ':' written as '-'. Addresses do not change once published.</p>
<p>Cite records as <code>xenograph:&lt;record-id&gt;@{E(self.release)}</code>.</p></section>"""
        self.page("/data/", "Data and API", lead, body, crumbs=[("Home", "/"), ("Data & API", None)], sidebar=self.dev_box(),
                  ld={"@context": "https://schema.org", "@type": "WebPage", "name": "Data and API", "description": lead,
                      "url": self.base + "/data/"})
        ids = {}
        for rid in sorted(self.by_id):
            t, r = self.by_id[rid]
            ids[rid] = [self.rec_url(rid), clip(TITLE_MONTH.sub("", str(self.title_of(rid))), 120),
                        self.search_info(rid)["type"]]
        self.write("/data/ids.json", json.dumps({"release": self.release, "fields": ["url", "title", "type"], "ids": ids},
                                                 ensure_ascii=False, separators=(",", ":")) + "\n")

    def build_search_page(self):
        lead = "Full-text search across every record, narrative and write-up, with filters."
        types = "".join(f'<label class="chk"><input type="checkbox" name="type" value="{E(t)}"> {E(t)}</label>' for t in SEARCH_TYPES)
        countries = sorted({c for v in self.ev_countries.values() for c in v})
        copts = "".join(f'<option value="{E(c)}">{E(c)}</option>' for c in countries)
        depths = "".join(f'<option value="{E(lbl)}">{E(lbl)}</option>' for _k, lbl in XM.DEPTHS)
        kopts = "".join(f'<option value="{E(t.get("label"))}">{E(t.get("label"))}</option>' for t in self.visible_kinds)
        body = f"""<p class="eyebrow">Search</p><h1>Search the archive</h1>
{self.search_form("search-page", autofocus=True, ident="page-q")}
<noscript><p class="note">Search runs in your browser and needs JavaScript. Without it, browse <a href="/events/">cases</a> or <a href="/records/">every record</a>.</p></noscript>
<div class="search-layout">
<section class="results" aria-labelledby="results-h">
<h2 id="results-h" class="vh">Results</h2>
<p class="result-count" data-search-status role="status" aria-live="polite"></p>
<ol class="result-list" data-search-results></ol>
<p><button type="button" class="btn btn-ghost" data-search-more hidden>More results</button></p>
</section>
<form class="filters" data-search-filters aria-label="Filters">
<details class="fold"><summary>Filters <span class="filter-n" data-filter-n></span></summary>
<fieldset><legend>Kind of record</legend><div class="chk-grid">{types}</div></fieldset>
<fieldset><legend>Year</legend><div class="yr"><label>From <input type="number" name="from" inputmode="numeric" min="1000" max="2100" placeholder="1600"></label>
<label>To <input type="number" name="to" inputmode="numeric" min="1000" max="2100" placeholder="2026"></label></div></fieldset>
<fieldset><legend>Place</legend><label class="vh" for="f-country">Country or region</label><select id="f-country" name="country"><option value="">Any country or region</option>{copts}</select></fieldset>
{f'<fieldset><legend>Kind of case</legend><label class="vh" for="f-kind">Kind of case</label><select id="f-kind" name="kind"><option value="">Any kind of case</option>{kopts}</select></fieldset>' if kopts else ''}
<fieldset><legend>Cases</legend><label class="chk"><input type="radio" name="event" value="" checked> Any</label>
<label class="chk"><input type="radio" name="event" value="Full case"> Full cases</label><label class="chk"><input type="radio" name="event" value="Short entry"> Short entries (not yet researched)</label></fieldset>
<fieldset><legend>How far a source was read</legend><label class="vh" for="f-source">How far a document was read</label><select id="f-source" name="source"><option value="">Any</option>{depths}</select></fieldset>
<fieldset><legend>Order</legend><label class="vh" for="f-sort">Order results</label><select id="f-sort" name="sort"><option value="">Best match</option><option value="asc">Oldest first</option><option value="desc">Newest first</option></select></fieldset>
<p><button type="reset" class="btn btn-ghost">Clear filters</button></p>
</details>
</form>
</div>"""
        self.page("/search/", "Search", lead, body, crumbs=[("Home", "/"), ("Search", None)],
                  ld={"@context": "https://schema.org", "@type": "SearchResultsPage", "name": "Search",
                      "url": self.base + "/search/"})

    # ------------------------------------------------------------------ sections shared by events and collections
    def timeline_html(self, timeline):
        items = []
        for t in timeline or []:
            recs = ", ".join(self.rec_link(r, n=70) for r in dict.fromkeys(t.get("records") or []))
            srcs = []
            for src in t.get("sources") or []:
                bits = []
                if src.get("ref"):
                    bits.append(self.rec_link(src["ref"], n=90))
                if src.get("text"):
                    bits.append(f'<span class="src-text">{E(src["text"])}</span>')
                st = src.get("strength")
                bits.append(badge(STRENGTH_LABEL.get(st, st), "ok" if str(st).startswith("verified") else
                                  "plain" if st == "computed" else "warn" if st == "secondary_only" else "muted"))
                srcs.append(f"<li>{' '.join(bits)}</li>")
            items.append(f"""<li class="tl-item">
<p class="tl-when">{E(fmt_date(t.get('when')) if ISO_DATE.match(str(t.get('when') or '')) else t.get('when'))}</p>
<p class="tl-what">{E(t.get('what'))}</p>
{f'<p class="tl-recs"><span class="lbl">See</span> {recs}</p>' if recs else ''}
<ul class="tl-sources" aria-label="Sources">{''.join(srcs)}</ul>
</li>""")
        return (f'<p class="intro">Every entry in date order, with its sources and how strong each source is.</p>'
                f'<ol class="timeline">{"".join(items)}</ol>')

    @staticmethod
    def family_labels(ev):
        return {f["id"]: f.get("label") or humanize(f["id"]) for f in ev.get("explanation_families") or []
                if isinstance(f, dict) and f.get("id")}

    def camps_html(self, ev):
        """The camps an event's explanations fall into (explanation_families), each with who holds it and when.
        Camps are listed in the record's order and never ranked; an empty string when the event names none."""
        fams = self.family_labels(ev)
        if not fams:
            return ""
        ana = [a for a in (ev.get("members") or {}).get("analyses") or [] if a in self.by_id]
        ana.sort(key=lambda a: (self.date_key(self.by_id[a][1].get("date")), a))
        holders = defaultdict(list)
        loose = 0
        for a in ana:
            f = self.by_id[a][1].get("family")
            if f in fams:
                holders[f].append(a)
            else:
                loose += 1
        cards = []
        for fid, lbl in fams.items():
            hs = holders.get(fid, [])
            seen, who = set(), []
            for a in hs:
                r = self.by_id[a][1]
                name = self.author_name(r)
                y = (_date_parts(r.get("date")) or ("",))[0]
                key = (name, y)
                if key in seen:
                    continue
                seen.add(key)
                who.append(f'<li><a href="#{E(a)}">{E(name)}</a>{f" <span class={chr(34)}muted{chr(34)}>{E(y)}</span>" if y else ""}</li>')
            more = ""
            if len(who) > 6:
                more = f'<li class="muted small">and {len(who) - 6} more</li>'
                who = who[:6]
            cards.append(f'<li class="camp"><p class="camp-l">{E(lbl)}</p>'
                         f'<p class="small muted camp-n">{plural(len(hs), "explanation")}</p>'
                         + (f'<ul class="camp-who">{"".join(who)}{more}</ul>' if who else
                            '<p class="small muted">No explanation for this camp is in the archive yet.</p>') + "</li>")
        note = (f'<p class="small muted">{plural(loose, "other explanation")} below {"does" if loose == 1 else "do"} not argue for '
                f'one camp (records searches, studies of one document, witness statements and the like).</p>' if loose else "")
        return ('<h3 class="camps-h">Camps</h3><p class="small muted">The explanations below, grouped by what they propose. '
                f'A camp is not a finding, and the camps are not ranked.</p><ul class="camps">{"".join(cards)}</ul>{note}'
                '<h3 class="camps-h">Every explanation, by date</h3>')

    def analyses_html(self, analyses, sides=None, families=None):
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
        stance_cls = {"agrees": " chip-agree", "disagrees": " chip-disagree", "partly_agrees": " chip-disagree",
                      "revises": " chip-quiet"}
        for a in ana_ids:
            r = self.by_id[a][1]
            chips, seen_lbl = [], set()

            def add_chip(lbl, html_):
                # the same relation can be recorded twice (two responds_to entries naming one author): show it once
                if lbl not in seen_lbl:
                    seen_lbl.add(lbl)
                    chips.append(html_)
            if sides and a in sides:
                lbl, cls = CLAIM_SIDE[sides[a]]
                add_chip(lbl, f'<span class="chip{cls}">{E(lbl)}</span>')
            if families and r.get("family") in families:
                lbl = "Camp: " + families[r["family"]]
                add_chip(lbl, f'<span class="chip chip-camp">{E(lbl)}</span>')
            for tgt in r.get("responds_to") or []:
                st = (r.get("response_stance") or {}).get(tgt)
                who = self.author_name(self.by_id[tgt][1]) if tgt in self.by_id else "an explanation not in this release"
                href = f"#{tgt}" if tgt in member_set else (self.rec_url(tgt) if tgt in self.by_id else None)
                lbl = f"{STANCE_LABEL.get(st, 'Responds to')} {who}" if st != "revises" else f"Revises {who}"
                add_chip(lbl, f'<a class="chip chip-link{stance_cls.get(st, "")}" href="{E(href)}">{E(lbl)}</a>'
                         if href else f'<span class="chip">{E(lbl)}</span>')
            for src, st in answered_by.get(a, []):
                who = self.author_name(self.by_id[src][1])
                lbl = f"Response from {who} ({STANCE_BACK.get(st, 'no stance given')})"
                add_chip(lbl, f'<a class="chip chip-link chip-quiet" href="#{E(src)}">{E(lbl)}</a>')
            docs = set(r.get("evidence_docs") or [])
            for pt in r.get("points") or []:
                docs |= {e.get("ref") for e in pt.get("evidence") or [] if e.get("ref")}
            docs = {d for d in docs if self.doc_status(d)}
            note = ""
            if docs and all(self.doc_status(d) in UNREAD for d in docs):
                note = ('<p class="note-amber">Every document this explanation cites is unread or second-hand '
                        '(found but not read, not found, still sought, or known only second-hand).</p>')
            abouts = list(dict.fromkeys(r.get("about") or []))
            about = ", ".join(self.rec_link(x, n=70) for x in abouts[:4]) + (
                f" and {len(abouts) - 4} more" if len(abouts) > 4 else "")
            ev_as = r.get("evaluation_as_written")
            when = human_date(r.get("date")) or "Date not given"
            npts = len(r.get("points") or [])
            cards.append(f"""<li class="card ana-card" id="{E(a)}">
<p class="ana-meta">{E(when)} <span class="dot" aria-hidden="true">·</span> {E(self.kind_label.get(r.get('kind'), humanize(r.get('kind') or '')))}</p>
<h3><a href="{self.rec_url(a)}">{E(r.get('title') or 'Explanation')}</a></h3>
<p class="ana-author">{E(self.author_name(r))}</p>
{f'<p>{self.verdict_badge(a)}</p>' if self.verdict_of(r) else ''}
{f'<p class="ana-eval">Their words: <q>{E(ev_as)}</q></p>' if ev_as else ''}
{f'<p class="chips">{"".join(chips)}</p>' if chips else ''}
{f'<p class="small"><span class="lbl">About</span> {about}</p>' if about else ''}
{note}
<p class="small muted">{plural(npts, "claim")} · {plural(len(docs), "document")} cited</p>
</li>""")
        return f'<ul class="grid ana-grid">{"".join(cards)}</ul>' if cards else '<p class="muted">No explanations yet.</p>'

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
            rel = ", ".join(self.rec_link(x, n=70) for x in dict.fromkeys(c.get("related_analyses") or []))
            settled = "" if is_open else "Settled by a primary source."
            nxt = (f'<p class="small"><span class="lbl">Next step</span> {E(c["next_step"])}</p>'
                   if c.get("next_step") else "")
            on = (f'<span class="lbl">In</span> {self.rec_link(c.get("record"), n=80)}' if c.get("record") else "")
            cfs.append(f"""<details class="conflict" id="{E(c.get('id'))}">
<summary><span class="badge {'badge-open' if is_open else 'badge-ok'}">{'Open' if is_open else 'Settled'}</span>
<span class="cf-title">{E(first_sentence(c.get('description'), 140))}</span></summary>
<div class="cf-body">
<p>{E(c.get('description'))}</p>
{f'<p class="small">{on}{(" · " if on and settled else "") + settled}</p>' if on or settled else ''}
<ol class="cands">{''.join(cands)}</ol>
{f'<p class="small"><span class="lbl">Related explanations</span> {rel}</p>' if rel else ''}
{nxt}
</div>
</details>""")
        return (f'<p class="intro">{n_open} open, {n_settled} settled. Each version is kept with its own '
                f'sources; nothing is picked.</p>' + ("".join(cfs) or '<p class="muted">No disagreements recorded.</p>'))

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
                extra.append('<span class="lbl">See</span> ' + ", ".join(self.rec_link(x, n=70) for x in dict.fromkeys(q["records"])))
            if q.get("next_sources"):
                extra.append('<span class="lbl">Where to look</span> ' + ", ".join(self.rec_link(x, n=70) for x in dict.fromkeys(q["next_sources"])))
            oqs.append(f'<li id="{E(q.get("id"))}"><p>{E(q.get("question"))}</p>'
                       + "".join(f'<p class="small">{x}</p>' for x in extra) + "</li>")
        return f'<ul class="oq-list">{"".join(oqs)}</ul>' if oqs else ""

    def doc_li(self, d, st):
        r = self.by_id[d][1]
        meta = " · ".join(x for x in [E(r.get("publication") or ""), E(human_date(r.get("date")))] if x)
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
                what += " " + badge("Short entry", "muted")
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
        facts = [("When", E(self.period_text(ev) or "Date not given")), ("Where", E(ev.get("region") or "")),
                 ("Kind", E(kind if self.is_proceeding(ev) else ((cat or {}).get("label") or ""))),
                 ("Status", "Short entry, not yet researched"), ("Mentioned in", plural(len(refs), "record"))]
        body = f"""<p class="eyebrow">{"Short entry" if not self.is_proceeding(ev) else "Hearing or briefing, short entry"}</p>
<h1>{E(title)}</h1>
<div class="summary-block">{self.facts_dl(facts)}{self.in_collections_html(ev["id"])}{self.discussed_in_html(ev["id"])}{self.claims_topics_html(ev["id"])}</div>
<p class="note">A short entry, not yet researched: a placeholder for a case the records below mention. Nothing on this page has been checked beyond the mention.</p>
<div class="summary"><p>{E(ev.get('description') or '')}</p></div>
<section class="block" id="referenced-by" aria-labelledby="referenced-by-h"><h2 id="referenced-by-h">Mentioned in ({len(refs)})</h2>
{self.grouped_links(refs) or '<p class="muted">None.</p>'}</section>
{f'<section class="block" id="members" aria-labelledby="members-h"><h2 id="members-h">Records so far ({len(mem)})</h2>' + self.grouped_links(mem) + "</section>" if mem else ""}"""
        sidebar = None
        crumbs = self.event_crumbs(ev, title)
        desc = ev.get("description") or title
        related = self.related_html(ev)
        if related:
            body += f'<section class="block" id="related" aria-labelledby="related-h" data-pagefind-ignore><h2 id="related-h">Related</h2>{related}</section>'
        body += self.prev_next_html(ev)
        self.page(f"/{base}/{slug}/", f"{title} (short entry)", desc, body, yaml_paths=[ev["_path"]], crumbs=crumbs,
                  sidebar=sidebar, extra_alt=[("application/json", f"/data/events/{slug}.json", "Event as JSON")],
                  search=self.search_info(ev["id"]), cite={"rid": ev["id"], "json_path": f"/data/events/{slug}.json"},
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
            rows.append(f'<tr><td class="when">{E(self.period_text(ev))}</td>'
                        f'<th scope="row"><a href="{self.rec_url(ev["id"])}">{E(TITLE_MONTH.sub("", ev.get("title") or ev["id"]))}</a></th>'
                        f'<td>{E((cat or {}).get("label") or "")}</td><td>{refs}</td></tr>')
        return ('<div class="table-wrap"><table class="data"><thead><tr><th scope="col">When</th><th scope="col">Case</th>'
                '<th scope="col">Kind</th><th scope="col">Mentioned in</th></tr></thead><tbody>' + "".join(rows) + "</tbody></table></div>")

    def build_stubs_index(self):
        stubs = self.stub_encounters
        intro = ("Short entries are cases that a hearing, a file collection or a document mentions but that have not been "
                 "researched yet. Each page lists what mentions it; nothing else about it has been checked.")
        body = (f'<p class="eyebrow">Cases</p><h1>Short entries, not yet researched ({len(stubs):,})</h1><p class="lead">{E(intro)}</p>'
                + (self.stub_table(stubs) if stubs else '<p class="muted">None yet.</p>'))
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Short entries", "description": intro, "url": f"{self.base}/stubs/"}
        self.page("/stubs/", "Short entries", intro, body, yaml_paths=[e["_path"] for e in stubs], ld=ld,
                  crumbs=[("Home", "/"), ("Cases", "/events/"), ("Short entries", None)], sidebar=self.ai_box())

    def build_proceedings_index(self):
        rows = []
        for ev in self.proceedings:
            pr = ev.get("proceeding") or {}
            disc = [e for e in self.events_discussed(ev) if e in self.by_id]
            disc_html = ", ".join(f'<a href="{self.rec_url(e)}">{E(TITLE_MONTH.sub("", self.title_of(e)))}</a>'
                                  for e in disc)
            stub = " " + badge("Short entry", "muted") if self.is_stub(ev) else ""
            rows.append(f'<tr><td class="when">{E(self.period_text(ev))}</td>'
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
                  crumbs=[("Home", "/"), ("Government files", "/government/"), ("Hearings & briefings", None)], sidebar=self.ai_box())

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
        eyebrow = "Hearing or briefing" if proc else "Full case"
        when, src_span = self.incident_dates(ev) if not proc else (self.period_text(ev), "")
        facts = [("When", E(when) + (f' <span class="muted small">({E(src_span)})</span>' if src_span else ""))]
        if proc:
            facts.insert(0, ("Kind", E(self.proceeding_type_label(ev))))
            if (ev.get("proceeding") or {}).get("body"):
                facts.append(("Held by", E(ev["proceeding"]["body"])))
        if ev.get("region"):
            facts.append(("Where", E(ev["region"])))
        dur = ev.get("duration") if isinstance(ev.get("duration"), dict) else {}
        if dur.get("as_written"):
            facts.append(("Duration", E(dur["as_written"][:1].upper() + dur["as_written"][1:])))
        wit = self.witnesses_html(ev)
        if wit:
            facts.append(("Witnesses", wit))
        objs = ev.get("objects_summary") if isinstance(ev.get("objects_summary"), dict) else {}
        if objs.get("text"):
            facts.append(("Seen", E(objs["text"])))
        kinds = self.kind_links(ev, cls="chip chip-link chip-kind")
        if kinds and not proc:
            facts.append(("Kind of case", f'<span class="chips chips-in">{kinds}</span>'))
        elif cat and not proc:
            facts.append(("Subject", self.cat_label_html(cat)))
        verdicts, n_ag = self.official_verdicts_html(ev)
        if verdicts:
            facts.append(("Official verdict" if n_ag == 1 and verdicts.count("<q") == 1 else "Official verdicts", verdicts))
        if s["open"]:
            facts.append(("Disputes", f'<a href="#conflicts">{plural(s["open"], "open disagreement")} between sources</a>'))
        links = []
        if narr:
            links.append(f'<a class="btn" href="/{base}/{E(slug)}/narrative/">Read the full narrative</a>')
        key_docs = self.key_docs_html(ev)
        if not key_docs:
            first_scan = self.first_scan(ev)
            if first_scan:
                links.append(f'<a class="btn btn-ghost" href="{E(first_scan[0])}" rel="nofollow noopener">{E(first_scan[1])}</a>')
        facts_html = ('<dl class="facts">' + "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts) + "</dl>")
        archive_line = (f'<p class="small muted in-archive">In the archive: '
                        f'{E(SEP.join(plural(n_, w_) for n_, w_ in ((s["reports"], "witness report"), (s["analyses"], "explanation"), (s["documents"], "document")) if n_ or not proc))}</p>')

        sections = []
        sections += self.proceeding_sections(ev) if proc else []

        # explanations first: camps (when the event names explanation families), then the dated cards
        sections.append(("analyses", "Explanations",
                         '<p class="intro">Each explanation is attributed to whoever gave it, shown side by side. None '
                         'is presented as the answer.</p>'
                         + self.camps_html(ev) + self.analyses_html(mem.get("analyses"), families=self.family_labels(ev))))

        # reports
        reps = []
        for rid in mem.get("reports") or []:
            if rid not in self.by_id:
                continue
            r = self.by_id[rid][1]
            start = self.report_when(r)
            if re.match(r"^\d{1,2} [A-Z][a-z]{2} \d{4}$", start):
                start += SEP + "time not stated"
            loc = (r.get("location") or {}).get("as_written") or ""
            vb = "".join(" " + self.verdict_html(v, "badge badge-verdict badge-sm") for v in self.report_verdicts(rid))
            reps.append(f"""<li class="card rep-card">
<p class="small muted">{E(start)}</p>
<h3><a href="{self.rec_url(rid)}">{E(loc or "Place not stated")}</a></h3>
<p>{E(r.get('summary'))}</p>{f'<p>{vb}</p>' if vb else ''}
</li>""")
        if reps or not proc:
            sections.append(("reports", "Witness reports",
                             '<p class="intro">What was reported, without verdicts. Times and places as the sources give them.</p>'
                             f'<ul class="rep-list">{"".join(reps)}</ul>'))
        sections.append(("timeline", "Timeline", self.timeline_html(ev.get("timeline"))))
        sections.append(("conflicts", "Where the sources disagree", self.conflicts_html(ev.get("conflicts"))))
        oqs = self.questions_html(ev.get("open_questions"))
        if oqs:
            sections.append(("questions", "Open questions", oqs))

        # sources
        docs = [d for d in mem.get("documents") or [] if d in self.by_id]
        sections.append(("sources", "Sources",
                         f'<p class="intro">{plural(len(docs), "document")}, read or not, grouped by how far they have been checked.</p>'
                         + self.docs_by_status_html(docs)))

        drift = self.drift_html(ev.get("narrative_drift"))
        if drift:
            sections.append(("drift", "How the story changed", drift))

        # other members
        other = []
        for grp, lbl in (("people", "People"), ("context", "Context facts"), ("links", "Links")):
            ids = [x for x in mem.get(grp) or [] if x in self.by_id]
            if ids:
                other.append(f'<h3>{lbl} ({len(ids)})</h3><ul class="plain-list">'
                             + "".join(f"<li>{self.rec_link(x, title=True)}</li>" for x in ids) + "</ul>")
        if other:
            sections.append(("other", "People and context",
                             '<p class="intro">Private people appear only by role and pseudonymous ID. Context facts say '
                             'what else was present; they do not say what anything was.</p>' + "".join(other)))

        related = self.related_html(ev)
        if related:
            sections.append(("related", "Related", related))
        chip_lbl = {"analyses": "Explanations", "reports": "Reports", "timeline": "Timeline",
                    "conflicts": "Where sources disagree", "questions": "Open questions", "sources": "Sources"}
        toc = "".join(f'<li><a href="#{k}">{E(chip_lbl.get(k, h))}</a></li>' for k, h, _c in sections
                      if k not in ("other", "related", "drift"))
        body = f"""<p class="eyebrow">{E(eyebrow)}</p>
<h1>{E(title)}</h1>
<div class="summary-block">{facts_html}{archive_line}</div>
{key_docs}
<section class="block" id="summary" aria-labelledby="summary-h"><h2 id="summary-h">Summary</h2>
<div class="summary">{summary_html}</div>
{f'<p class="btn-row">{"".join(links)}</p>' if links else ''}{self.in_collections_html(ev["id"])}{self.discussed_in_html(ev["id"])}{self.claims_topics_html(ev["id"])}</section>
<nav class="toc sec-nav" aria-label="Sections of this page" data-pagefind-ignore><ul>{toc}</ul></nav>
""" + "".join(f'<section class="block" id="{k}" aria-labelledby="{k}-h"{" data-pagefind-ignore" if k == "related" else ""}>'
              f'<h2 id="{k}-h">{E(h)}</h2>{c}</section>' for k, h, c in sections) + self.prev_next_html(ev)
        glance = [plural(s["people"], "person"), plural(s["context"], "context fact"), plural(s["links"], "link"),
                  plural(s["questions"], "open question"), plural(s["timeline"], "timeline entry")]
        if proc:
            pr = ev.get("proceeding") or {}
            glance = [plural(len(pr.get("participants") or []), "participant"),
                      plural(len(pr.get("statements") or []), "statement"),
                      plural(len(self.events_discussed(ev)), "case") + " discussed"] + glance
        # the sidebar is one sticky table of contents that also carries the at-a-glance counts
        counts = {"reports": s["reports"], "timeline": s["timeline"], "analyses": s["analyses"],
                  "conflicts": f'{s["open"]} open, {s["settled"]} settled', "questions": s["questions"],
                  "sources": s["documents"], "other": f'{s["people"]} / {s["context"]} / {s["links"]}'}
        if proc:
            pr = ev.get("proceeding") or {}
            counts.update({"participants": len(pr.get("participants") or []),
                           "statements": len(pr.get("statements") or [])})
        head = ([("key-documents", "Key documents", "")] if key_docs else []) + [("summary", "Summary", "")]
        side_toc = "".join(f'<li><a href="#{k}"><span>{E(h)}</span>'
                           f'{f"<span class={chr(34)}toc-n{chr(34)}>{counts[k]}</span>" if k in counts else ""}</a></li>'
                           for k, h, _ in head + sections)
        glance_txt = SEP.join(glance)
        sidebar = (f'<nav class="side-box toc-side" aria-label="On this page" data-toc><h2 class="side-h">On this page</h2>'
                   f'<ul>{side_toc}</ul><p class="small muted toc-glance">{E(glance_txt)}</p>'
                   f'<p class="small"><a href="#main">Back to top</a></p></nav>')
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
        crumbs = self.event_crumbs(ev, title)
        self.page(f"/{base}/{slug}/", title, desc, body, yaml_paths=[ev["_path"]], ld=ld, crumbs=crumbs,
                  sidebar=sidebar, extra_alt=[("application/json", f"/data/events/{slug}.json", "Event as JSON")],
                  search=self.search_info(ev["id"]), side_cls=" has-toc",
                  cite={"rid": ev["id"], "json_path": f"/data/events/{slug}.json"})

        # narrative page
        if narr:
            with open(os.path.join(REPO, narr), encoding="utf-8") as fh:
                text = fh.read()
            text = re.sub(r"\A#\s+[^\n]*\n", "", text)    # the page supplies its own h1
            nbody = (f'<p class="eyebrow">Full account</p>'
                     f'<h1>{E(title)}: the story as the sources tell it</h1>'
                     f'<p class="btn-row"><a class="btn btn-ghost" href="/{base}/{E(slug)}/">Back to the case</a></p>'
                     f'<article class="prose">{self.md(text, narr)}</article>')
            self.page(f"/{base}/{slug}/narrative/", f"{title}: narrative",
                      f"The chronology of {ev.get('title')} as the sources report it, every statement tied to a record.",
                      nbody, yaml_paths=[ev["_path"]], crumbs=crumbs[:-1] + [(title, f"/{base}/{slug}/"), ("Full account", None)],
                      cite={"rid": ev["id"], "extra": [("Account as Markdown", f'<a href="{E(self.gh_blob(narr))}">On GitHub</a>')]},
                      sidebar=self.ai_box(ev["id"]), search=self.search_info(ev["id"], "narrative"),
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

    def related_html(self, ev):
        """Other events in the same topics, the same year, the same place, and with the same people (compiled first)."""
        me = ev["id"]
        pool = {e["id"] for e in self.encounters} | {e["id"] for e in self.proceedings}

        def order(ids):
            ids = [i for i in dict.fromkeys(ids) if i != me and i in pool]
            return sorted(ids, key=lambda i: (self.is_stub(self.by_id[i][1]), self.period_key(self.by_id[i][1]), i))
        groups = []
        topic_ids = [t for t in self.topics_of.get(me, []) if self.by_id.get(t, ("",))[0] == "topic"]
        same_topic = []
        for t in topic_ids:
            same_topic += [x for x in (self.by_id[t][1].get("members") or {}).get("events") or []]
        groups.append(("Same topic", order(same_topic),
                       ", ".join(f'<a href="{self.rec_url(t)}">{E(self.title_of(t))}</a>' for t in topic_ids)))
        y = self.ev_year.get(me)
        groups.append((f"Same year ({y})" if y else "Same year", order(self.by_year.get(y, [])) if y else [],
                       f'<a href="/events/decades/{self.decade(y)}/">All of the {self.decade(y)}</a>' if y else ""))
        pls = self.ev_places.get(me, [])
        local = [p for p in pls if p[1]] or pls
        same_place = []
        for p in local:
            same_place += self.by_place.get(p, [])
        place_lbl = ", ".join(p[1] or p[0] for p in local)
        groups.append((f"Same place ({place_lbl})" if place_lbl else "Same place", order(same_place),
                       " ".join(f'<a href="/events/countries/{self.country_slug[c]}/">All in {E(c)}</a>'
                                for c in self.ev_countries.get(me, []) if c in self.country_slug)))
        people = [p for p in (ev.get("members") or {}).get("people") or [] if p in self.by_id]
        same_people = []
        for p in people:
            same_people += self.by_person.get(p, [])
        groups.append(("Same people", order(same_people), ""))
        out = []
        for lbl, ids, more in groups:
            if not ids:
                continue
            items = "".join(
                f'<li><a href="{self.rec_url(i)}">{E(TITLE_MONTH.sub("", self.by_id[i][1].get("title") or i))}</a>'
                f'{" " + badge("Short entry", "muted") if self.is_stub(self.by_id[i][1]) else ""}</li>' for i in ids[:8])
            extra = f'<li class="muted small">and {len(ids) - 8} more</li>' if len(ids) > 8 else ""
            out.append(f'<div class="rel-group"><h3>{E(lbl)}</h3><ul class="plain-list compact">{items}{extra}</ul>'
                       f'{f"<p class={chr(34)}small{chr(34)}>{more}</p>" if more else ""}</div>')
        return f'<div class="rel-grid">{"".join(out)}</div>' if out else ""

    def prev_next_html(self, ev):
        prev, nxt = self.seq.get(ev["id"], (None, None))
        if not prev and not nxt:
            return ""
        grp = "stub" if self.is_stub(ev) else "hearing or briefing" if self.is_proceeding(ev) else "compiled event"

        def one(i, rel, lbl):
            if not i:
                return "<span></span>"
            r = self.by_id[i][1]
            return (f'<a class="pn pn-{rel}" rel="{rel}" href="{self.rec_url(i)}"><span class="lbl">{lbl}</span>'
                    f'<span class="pn-t">{E(TITLE_MONTH.sub("", r.get("title") or i))}</span>'
                    f'<span class="mono small muted">{E(self.period_text(r))}</span></a>')
        return (f'<nav class="prev-next" aria-label="Previous and next {grp} by date" data-pagefind-ignore>'
                f'{one(prev, "prev", "Previous " + grp)}{one(nxt, "next", "Next " + grp)}</nav>')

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
                    f'<li>{E(h.get("text"))} ' + ", ".join(self.rec_link(x) for x in h.get("refs") or []) + "</li>"
                    for h in r["highlights"]) + "</ul>")
            if cov:
                parts.append(f'<p><strong>Cases with files in this release ({len(cov):,}):</strong> '
                             + ", ".join(self.rec_link(e, n=60) for e in cov[:60])
                             + (f" and {len(cov) - 60:,} more" if len(cov) > 60 else "") + "</p>")
            if r.get("coverage"):
                parts.append("<p><strong>Coverage:</strong> " + ", ".join(self.rec_link(x, title=True) for x in r["coverage"]) + "</p>")
            if r.get("conflicts"):
                parts.append("<p><strong>Where sources disagree:</strong> " + ", ".join(self.rec_link(x, n=80) for x in r["conflicts"]) + "</p>")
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
            meta.insert(0, f'<span class="when">{E(fmt_range(p.get("start"), p.get("end")))}</span>')
        # reader terms: how big the body of files is, which years, and what the archive holds from it
        chips = []
        if col["id"] == BLUEBOOK_COL:
            tot = self.bb_official()[0]["total"]
            chips.append(f'<span class="chip">{tot["reported"]:,} cases (Air Force count)</span>')
        elif s["files"] is not None:
            chips.append(f'<span class="chip">{plural(s["files"], "file")}'
                         + (f' in {plural(s["releases"], "release")}' if s["releases"] > 1 else "") + "</span>")
        cov = col.get("coverage") or {}
        yrs = year_span([cov.get("incidents_from"), cov.get("incidents_to")]) if cov.get("incidents_from") else ""
        if yrs:
            chips.append(f'<span class="chip">incidents {E(yrs)}</span>')
        nrep = self.col_report_count(col["id"])
        if nrep:
            chips.append(f'<span class="chip">{plural(nrep, "witness report")} in the archive</span>')
        if s["events"]:
            chips.append(f'<span class="chip">{plural(s["events"], "case")} drawn from it</span>')
        if s["documents"]:
            chips.append(f'<span class="chip chip-quiet">{plural(s["documents"], "document")} recorded</span>')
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
                  ld=ld, crumbs=[("Home", "/"), ("Government files", "/government/"), ("Collections", None)], sidebar=self.ai_box())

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
        if col["id"] == BLUEBOOK_COL:
            # coverage computed from the records on every build (a sentence typed in the summary goes stale)
            _d, yrs = self.bb_official()
            n_cases = sum(self.bb_year_stats(y)["cases"] for y in yrs)
            summary_html += (f'<p class="bb-cov">In the archive now: {n_cases:,} case entries, '
                             + E(self.bb_coverage_text()) + '. <a href="/blue-book/">Browse them year by year</a>.</p>')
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
            links.append(f'<a class="btn" href="/collections/{E(slug)}/narrative/">Read the full account</a>')
        if col.get("url"):
            links.append(f'<a class="btn btn-ghost" href="{E(col["url"])}" rel="nofollow noopener">Go to the publisher\'s release page</a>')
        col_facts = [("Kind", E(COLLECTION_KIND.get(col.get("kind"), humanize(col.get("kind") or "")))),
                     ("Released by", E(self.publisher_name(col))),
                     ("Dates", E(fmt_range(p.get("start"), p.get("end")) if p.get("start") else "")),
                     ("Incidents", E(fmt_range(cov.get("incidents_from"), cov.get("incidents_to")))
                      if cov.get("incidents_from") or cov.get("incidents_to") else ""),
                     ("Agencies", E(", ".join(cov.get("agencies") or []))),
                     ("Places", E(", ".join(cov.get("places") or []))),
                     ("In the archive", E(SEP.join(x for x in (
                         plural(s["files"], "file") + " (publisher's count)" if s["files"] is not None else "",
                         plural(s["releases"], "release") if s["releases"] else "", plural(s["documents"], "document"),
                         plural(s["events"], "case")) if x)))]
        if col.get("source") in self.by_id:
            col_facts.append(("Source datasheet", self.rec_link(col["source"])))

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
                            f'<td class="when">{E(self.date_text(r.get("date")))}</td>'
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
        enc_sorted = sorted(enc, key=lambda e: (self.period_key(self.by_id[e][1]), e))
        if len(enc_sorted) > self.CARD_CAP:
            # many cases: one compact row each (every case stays linked; cards would make the page megabytes long)
            ev_cards = self.compact_list([self.by_id[e][1] for e in enc_sorted])
        else:
            ev_cards = "".join(self.event_card(self.by_id[e][1]) for e in enc_sorted)
            ev_cards = f'<ul class="event-list">{ev_cards}</ul>' if ev_cards else ""
        sections.append(("events", "Cases covered",
                         f'<p class="intro">{plural(len(enc_sorted), "case")} whose records draw on this collection\'s files. '
                         'Each case page links back here.</p>'
                         + (ev_cards or '<p class="muted">No cases linked yet.</p>')))
        if procs:
            sections.append(("proceedings", "Hearings and briefings",
                             '<p class="intro">Hearings, briefings or press conferences tied to this collection, such as '
                             'a release announcement.</p><ul class="event-list">'
                             + "".join(self.event_card(self.by_id[e][1]) for e in sorted(
                                 procs, key=lambda e: (self.period_key(self.by_id[e][1]), e))) + "</ul>"))
        # per-case official evaluations (thousands for Blue Book) are tallied; views of the collection get cards
        col_ana = [a for a in self.col_analyses.get(col["id"]) or [] if a in self.by_id]
        case_evals = [a for a in col_ana if self.verdict_of(self.by_id[a][1])
                      and any(self.by_id.get(x, ("",))[0] == "report" for x in self.by_id[a][1].get("about") or [])]
        views = [a for a in col_ana if a not in set(case_evals)]
        tally = ""
        if case_evals:
            cnt = Counter(self.verdict_of(self.by_id[a][1]) for a in case_evals)
            trs = "".join(f'<tr><th scope="row">{self.verdict_html(v)}</th><td>{n:,}</td></tr>'
                          for v, n in cnt.most_common(40))
            more = f'<p class="small muted">and {len(cnt) - 40:,} other wordings.</p>' if len(cnt) > 40 else ""
            tally = (f'<h3>Official evaluations of single cases ({len(case_evals):,})</h3>'
                     '<p class="intro">How the cases were evaluated, by the evaluation as written (each one is on its '
                     'witness report\'s page, attributed to the office that made it).</p>'
                     f'<div class="table-wrap"><table class="data"><thead><tr><th scope="col">Evaluation</th>'
                     f'<th scope="col">Cases</th></tr></thead><tbody>{trs}</tbody></table></div>{more}')
        sections.append(("analyses", "Explanations and critiques",
                         '<p class="intro">Attributed views of the collection or of how it was released, shown side '
                         'by side. None is presented as the answer. Listed by date.</p>'
                         + (self.analyses_html(views) if views or not case_evals else "") + tally))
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
                lis = self.capped_lis([self.doc_li(d, self.doc_status(d)) for d in sorted(in_rel, key=self.doc_sort_key)])
                groups.append(f'<h3 class="src-h">{E(r.get("id"))}{(SEP + E(r["title"])) if r.get("title") else ""} '
                              f'({len(in_rel):,})</h3><ul class="doc-list">{lis}</ul>')
        rest = [d for d in docs if d not in placed]
        if rest:
            lis = self.capped_lis([self.doc_li(d, self.doc_status(d)) for d in sorted(rest, key=self.doc_sort_key)])
            groups.append(f'<h3 class="src-h">{"Not assigned to a release" if rels else "Documents"} ({len(rest):,})</h3>'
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
        for grp, lbl in (("reports", "Witness reports"), ("people", "People")):
            ids = [x for x in mem.get(grp) or [] if x in self.by_id]
            if grp == "reports" and len(ids) > self.LIST_CAP:
                # thousands of reports: one tile per year, opening that year's table (every report listed there)
                self.rep_index()
                yc = Counter(self.rep_by_id[x]["bb_year"] or self.rep_by_id[x]["y"] for x in ids if x in self.rep_by_id)
                bb = col["id"] == BLUEBOOK_COL
                tiles = "".join(f'<li><a class="tile tile-sm" href="/{"blue-book" if bb else "years"}/{y}/"><strong>{y}</strong>'
                                f'<span>{plural(n, "report")}</span></a></li>' for y, n in sorted((k, v) for k, v in yc.items() if k))
                if yc.get(None):
                    tiles += f'<li><span class="tile tile-sm"><strong>No date</strong><span>{plural(yc[None], "report")}</span></span></li>'
                other.append(f'<h3>{lbl} ({len(ids):,}), by year</h3><p class="intro">Each year opens a table of every '
                             f'report of that year{" in the Blue Book files" if bb else ""}.</p>'
                             f'<ul class="tiles-light tiles-years">{tiles}</ul>')
                continue
            if ids:
                other.append(f'<h3>{lbl} ({len(ids):,})</h3><ul class="plain-list">'
                             + self.capped_lis([f"<li>{self.rec_link(x)}</li>" for x in ids]) + "</ul>")
        if other:
            sections.append(("other", "Witness reports and people",
                             '<p class="intro">Private people appear only by role and pseudonymous ID.</p>' + "".join(other)))

        toc = "".join(f'<li><a href="#{k}">{E(h)}</a></li>' for k, h, _ in sections)
        body = f"""<p class="eyebrow">File collection</p>
<h1>{E(title)}</h1>
<div class="summary-block">{self.facts_dl([(lbl, v) for lbl, v in col_facts])}</div>
<div class="summary">{summary_html}</div>
{f'<p class="btn-row">{"".join(links)}</p>' if links else ''}{self.claims_topics_html(col["id"])}
<nav class="toc" aria-label="On this page"><ul>{toc}</ul></nav>
""" + "".join(f'<section class="block" id="{k}" aria-labelledby="{k}-h"><h2 id="{k}-h">{E(h)}</h2>{c}</section>'
              for k, h, c in sections)
        glance = [("Explanations", s["analyses"]), ("Open disagreements", s["open"]), ("Settled disagreements", s["settled"]),
                  ("Open questions", s["questions"]), ("Timeline entries", s["timeline"])]
        sidebar = (f'<section class="side-box" aria-labelledby="glance-h"><h2 id="glance-h" class="side-h">At a glance</h2>'
                   f'<dl class="glance">' + "".join(f"<div><dt>{E(k)}</dt><dd>{v}</dd></div>" for k, v in glance) +
                   "</dl></section>")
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
        crumbs = [("Home", "/"), ("Government files", "/government/"), ("Collections", "/collections/"), (title, None)]
        self.page(f"/collections/{slug}/", title, desc, body, yaml_paths=[col["_path"]], ld=ld, crumbs=crumbs,
                  sidebar=sidebar, search=self.search_info(col["id"]),
                  cite={"rid": col["id"], "json_path": f"/data/collections/{slug}.json"},
                  extra_alt=[("application/json", f"/data/collections/{slug}.json", "Collection as JSON")])

        if narr:
            with open(os.path.join(REPO, narr), encoding="utf-8") as fh:
                text = fh.read()
            text = re.sub(r"\A#\s+[^\n]*\n", "", text)    # the page supplies its own h1
            nbody = (f'<p class="eyebrow">Full account</p>'
                     f'<h1>{E(title)}: the story as the sources tell it</h1>'
                     f'<p class="btn-row"><a class="btn btn-ghost" href="/collections/{E(slug)}/">Back to the collection</a></p>'
                     f'<article class="prose">{self.md(text, narr)}</article>')
            self.page(f"/collections/{slug}/narrative/", f"{title}: narrative",
                      f"The story of {title} as the sources report it, every statement tied to a record.",
                      nbody, yaml_paths=[col["_path"]],
                      crumbs=[("Home", "/"), ("Government files", "/government/"), ("Collections", "/collections/"), (title, f"/collections/{slug}/"),
                              ("Full account", None)], cite={"rid": col["id"]},
                      sidebar=self.ai_box(col["id"]), search=self.search_info(col["id"], "narrative"),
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
            meta.insert(0, f'<span class="when">first found {E(self.date_text(fa["date"]))}</span>')
        chips = [f'<span class="chip">{len(cl.get("versions") or [])} versions</span>',
                 f'<span class="chip">{len(cl.get("proponents") or []) + len(cl.get("critics") or []) + len(cl.get("other_analyses") or [])} explanations</span>',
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
                 (("claims", "claims"), ("events", "cases"), ("documents", "documents"))]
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
        bits += ["· " + self.rec_link(x) for x in extra]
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
                  extra_alt=[("application/json", f"/data/{kind}s/{slug}.json", f"{TYPE_LABEL[kind]} as JSON")],
                  search=self.search_info(rec["id"]), cite={"rid": rec["id"], "json_path": f"/data/{kind}s/{slug}.json"})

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
            rows.append(f'<tr><td class="when">{E(self.date_text(fa.get("date")))}</td>'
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
                        + '<p class="small"><span class="lbl">Shown in</span> ' + ", ".join(self.rec_link(x) for x in o.get("refs") or []) + "</p></li>")
        sections.append(("originators", "Who put it forward",
                         '<p class="intro">The people the sources name as originating the claim. Living people appear '
                         'only through what they said publicly or what was publicly reported.</p>'
                         + (f'<ul class="oq-list">{"".join(orig)}</ul>' if orig else '<p class="muted">Not recorded yet.</p>')))
        vers = []
        for v in cl.get("versions") or []:
            by = f' {self.person_link(v["by"])}' if v.get("by") else ""
            vers.append(f'<li class="tl-item"><p class="tl-when">{E(self.date_text(v.get("date")))}</p>'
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
                         '<p class="intro">Attributed explanations, by date, each labelled with the side it argues. They have '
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
{self.claims_topics_html(cl["id"])}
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
                             + ", ".join(self.rec_link(x) for x in sc.get("refs") or []) + "</p>"))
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
            sections.append(("analyses", "Explanations",
                             '<p class="intro">Attributed explanations that bear on the topic as a whole, side by side, by date.</p>'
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
                       + (f'<p class="small"><span class="lbl">Starting points</span> ' + ", ".join(self.rec_link(x) for x in g["refs"]) + "</p>" if g.get("refs") else "")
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
{self.claims_topics_html(tp["id"])}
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

    # ------------------------------------------------------------------ record pages: summary blocks
    ACCESS_LABEL = {"open": "Free to read online", "free_account": "Free with an account", "library": "Through a library",
                    "paywalled": "Paywalled", "archive_visit": "Archive visit needed", "unknown": "Access not known"}
    CITED_GROUPS = (("event", "Cases"), ("report", "Witness reports"), ("analysis", "Explanations"),
                    ("claim", "Claims"), ("topic", "Topics"), ("collection", "File collections"),
                    ("document", "Other documents"), ("person", "People"), ("context", "Context facts"),
                    ("link", "Links"), ("source", "Source datasheets"))
    CITED_CAP = 40     # longest list of one kind printed on a record page (the rest are counted, not listed)
    CARD_CAP = 40      # more cases than this on one page: compact rows instead of cards
    LIST_CAP = 150     # longest plain list on a collection page; the rest are counted (page size stays sane)

    def capped_lis(self, lis, cap=None):
        """Join <li> items, keeping at most `cap` and saying how many more there are."""
        cap = cap or self.LIST_CAP
        more = (f'<li class="muted small">and {len(lis) - cap:,} more, not listed here: use '
                f'<a href="/search/">search</a> to find one.</li>' if len(lis) > cap else "")
        return "".join(lis[:cap]) + more

    def facts_dl(self, facts):
        """A summary block: [(label, html)] as a definition list (empty values dropped)."""
        rows = "".join(f"<div><dt>{E(k)}</dt><dd>{v}</dd></div>" for k, v in facts if v)
        return f'<dl class="facts">{rows}</dl>' if rows else ""

    def grouped_links(self, ids, cap=None, exclude=(), doc_label=None):
        """Record links grouped by kind (Cases, Witness reports, Explanations ...), each list capped.
        doc_label: heading for documents ('Other documents' on a document's own page, else 'Documents')."""
        cap = cap or self.CITED_CAP
        by = defaultdict(list)
        for x in dict.fromkeys(ids):
            if x in self.by_id and x not in exclude:
                by[self.by_id[x][0]].append(x)
        out = []
        for t, lbl in self.CITED_GROUPS:
            if t == "document" and doc_label:
                lbl = doc_label
            lst = by.get(t)
            if not lst:
                continue
            if t == "report":
                lst.sort(key=lambda x: (self.date_key((self.by_id[x][1].get("observed") or {}).get("start")), x))
            items = "".join(f"<li>{self.rec_link(x)}"
                            + "".join(" " + self.verdict_html(v, "badge badge-verdict badge-sm")
                                      for v in (self.report_verdicts(x) if t == "report" else []))
                            + "</li>" for x in lst[:cap])
            more = (f'<li class="muted small">and {len(lst) - cap:,} more</li>' if len(lst) > cap else "")
            out.append(f'<h3 class="grp-h">{E(lbl)} ({len(lst):,})</h3><ul class="plain-list">{items}{more}</ul>')
        return "".join(out)

    def provenance_html(self, did):
        """Where a document's original is held, where to read it (one button per online copy) and how the archive
        read it. The reader's 'case -> original scan' path."""
        r = self.by_id[did][1]
        av = r.get("availability") or {}
        held = []
        if r.get("holder"):
            held.append(E(r["holder"]))
        archive_copy = False
        for loc in av.get("locations") or []:
            h = loc.get("holder") or ""
            if "not published" in h:
                archive_copy = True
                continue
            if not loc.get("url"):
                held.append(E(h) + (f' <span class="ref-code">{E(loc["identifier"])}</span>' if loc.get("identifier") else "")
                            + (f' <span class="muted small">{E(loc["note"])}</span>' if loc.get("note") else ""))
        items = r.get("items") or []
        btns = []
        for u, holder, form, pages in self.doc_links(did):
            sub = SEP.join(x for x in (form, f"{pages} pages" if pages and str(pages).isdigit() else pages) if x)
            btns.append(f'<a class="read-btn" href="{E(u)}" rel="nofollow noopener"><strong>Read at {E(holder or "the source")}</strong>'
                        + (f'<span>{E(sub)}</span>' if sub else "") + "</a>")
        st = av.get("status")
        how = [f'<span class="badge badge-{"ok" if st in ("verified", "verified_ocr") else "muted"}">{E(AVAIL_LABEL.get(st, humanize(st or "not given")))}</span>']
        if av.get("depth") == "read_in_full":
            how.append("Read in full.")
        if av.get("pages_read"):
            how.append(f"Only part was read: {E(no_model(av['pages_read']))}")
        if av.get("access"):
            how.append(E(self.ACCESS_LABEL.get(av["access"], humanize(av["access"]))) + ".")
        if archive_copy:
            how.append("An archive copy was consulted.")
        rows = []
        if held:
            rows.append(("Original held by", "<br>".join(held)))
        if r.get("page_count") or r.get("pages"):
            rows.append(("Pages", E(r.get("page_count") or r.get("pages"))))
        if items:
            rows.append(("Items inside", E(plural(len(items), "item"))))
        rows.append(("How it was read", " ".join(how)))
        if av.get("notes"):
            rows.append(("Reading notes", E(no_model(av["notes"]))))
        out = '<section class="provenance" aria-labelledby="prov-h"><h2 id="prov-h" class="vh">Original and copies</h2>'
        if btns:
            out += f'<div class="read-row">{"".join(btns)}</div>'
        out += self.facts_dl(rows) + "</section>"
        return out

    def record_summary(self, rid):
        """(facts, extra sections) for a record page, by type: the scannable block that opens the page."""
        t, r = self.by_id[rid]
        facts, extra = [], []
        events = self.member_of.get(rid, [])
        if events:
            facts.append(("Part of", ", ".join(self.rec_link(e, n=70) for e in events[:6])
                          + (f" and {len(events) - 6} more" if len(events) > 6 else "")))
        if t == "document":
            au = r.get("author")
            au = au.get("name") or (self.title_of(au["ref"]) if au.get("ref") in self.by_id else au.get("ref")) \
                if isinstance(au, dict) else au
            facts = [("Kind", E(humanize(r.get("kind") or "document"))
                      + (f' ({E(humanize(r["medium"]))})' if r.get("medium") else "")),
                     ("Author", E(au) if au else ""), ("Date", E(human_date(r.get("date")))),
                     ("Published in", E(r.get("publication") or ""))] + facts
            if r.get("part_of"):
                po = r["part_of"]
                facts.append(("Part of the work", E(humanize(po.get("unit") or "part")) + " of "
                              + (self.rec_link(po["document"]) if po.get("document") in self.by_id else f"<cite>{E(po.get('title'))}</cite>")))
        elif t == "report":
            w = r.get("witnesses") or {}
            cnt = w.get("count")
            cnt_txt = human_date(None) or ""
            if isinstance(cnt, dict):
                cnt_txt = str(cnt.get("value")) if cnt.get("value") is not None else ""
            elif cnt is not None:
                cnt_txt = str(cnt)
            kinds = [humanize(k) for k in w.get("kind") or [] if k not in ("not_stated", "unknown")]
            loc = r.get("location") or {}
            verdicts = [(a, self.verdict_of(self.by_id[a][1])) for a in self.evaluations.get(rid, [])]
            sr = r.get("source_ref") or {}
            src = ""
            if sr.get("document") in self.by_id:
                src = self.rec_link(sr["document"]) + (f' <span class="muted small">{E(sr["pages"])}</span>' if sr.get("pages") else "")
            also = []
            for x in sr.get("also") or []:
                if x.get("ref") in self.by_id:
                    also.append(self.rec_link(x["ref"], n=80)
                                + (f' <span class="ref-code">{E(x["item"])}</span>' if x.get("item") else "")
                                + (f' <span class="muted small">{E(x["pages"])}</span>' if x.get("pages") else ""))
            facts = [("When", E(self.report_when(r))),
                     ("Where", E(loc.get("as_written") or "") or '<span class="muted">Place not stated</span>'),
                     ("Witnesses", E(SEP.join(x for x in ([plural(int(cnt_txt), "witness")] if cnt_txt.isdigit() else []) + kinds if x))
                      or '<span class="muted">Number and kind of witnesses not stated</span>'),
                     ("Official verdict", " ".join(self.verdict_html(v, href=self.rec_url(a))
                                                   for a, v in verdicts))] + facts
            facts.append(("Source", src))
            if also:
                facts.append(("Also in", "<br>".join(also)))
            first = self.doc_links(sr.get("document")) if sr.get("document") else []
            if first and self.doc_status(sr["document"]) in ("verified", "verified_ocr"):
                extra.append(f'<p class="btn-row"><a class="btn" href="{E(first[0][0])}" rel="nofollow noopener">Open the original document</a></p>')
            dets = [d for d in r.get("details") or [] if isinstance(d, dict) and d.get("text")]
            if dets:
                extra.append('<section class="block" id="details" aria-labelledby="details-h"><h2 id="details-h">Details in the sources</h2>'
                             '<ul class="plain-list">' + "".join(
                                 f'<li>{E(d["text"])}' + (f' <span class="muted small">{self.rec_link(d["ref"], n=60)}'
                                                          f'{(" " + E(d["pages"])) if d.get("pages") else ""}</span>' if d.get("ref") in self.by_id else "")
                                 + "</li>" for d in dets) + "</ul></section>")
        elif t == "analysis":
            au = r.get("author") if isinstance(r.get("author"), dict) else {}
            facts = [("Who", E(self.author_name(r))),
                     ("Acting for", E(r["acting_for"] if isinstance(r.get("acting_for"), str) else
                                      (r.get("acting_for") or {}).get("name", "")) if r.get("acting_for") else ""),
                     ("Date", E(human_date(r.get("date")) or "Date not stated")),
                     ("Kind", E(self.kind_label.get(r.get("kind"), humanize(r.get("kind") or "")))),
                     ("About", ", ".join(self.rec_link(x, n=80) for x in list(dict.fromkeys(r.get("about") or []))[:6]))] + facts
            if r.get("evaluation_as_written"):
                facts.insert(0, ("Their words", f'<q>{E(r["evaluation_as_written"])}</q>'))
            # an evaluation of one witness report: the report's page is the case page, linked first
            about_reps = [x for x in dict.fromkeys(r.get("about") or []) if self.by_id.get(x, ("",))[0] == "report"]
            if len(about_reps) == 1:
                lbl = "Open the case page" if self.is_bluebook_case(about_reps[0]) else "Open the witness report"
                extra.append(f'<p class="btn-row"><a class="btn" href="{self.rec_url(about_reps[0])}">{lbl}: '
                             f'{E(self.short_title(about_reps[0], 70))}</a></p>')
            if r.get("method"):
                facts.append(("Method", E(r["method"])))
            if r.get("limitations"):
                facts.append(("Limits", E(r["limitations"])))
            chips = []
            for tgt in dict.fromkeys(r.get("responds_to") or []):
                st = (r.get("response_stance") or {}).get(tgt)
                who = self.author_name(self.by_id[tgt][1]) if tgt in self.by_id else "an explanation not in this release"
                lbl = f"{STANCE_LABEL.get(st, 'Responds to')} {who}" if st != "revises" else f"Revises {who}"
                cls = {"agrees": " chip-agree", "disagrees": " chip-disagree", "partly_agrees": " chip-disagree"}.get(st, "")
                h = (f'<a class="chip chip-link{cls}" href="{self.rec_url(tgt)}">{E(lbl)}</a>' if tgt in self.by_id
                     else f'<span class="chip">{E(lbl)}</span>')
                if h not in chips:
                    chips.append(h)
            if chips:
                facts.append(("Responds to", f'<span class="chips">{"".join(chips)}</span>'))
            pts = []
            for pt in r.get("points") or []:
                ev = []
                for e in pt.get("evidence") or []:
                    if e.get("ref"):
                        ev.append(self.rec_link(e["ref"], n=80) + (f' <span class="muted small">{E(e["pages"])}</span>' if e.get("pages") else ""))
                bearing = pt.get("bearing")
                bb = (f'<span class="badge badge-{"agree" if bearing == "supports" else "disagree" if bearing == "complicates" else "muted"}">'
                      f'{E({"supports": "Supports", "complicates": "Complicates", "neutral": "Neutral"}.get(bearing, ""))}</span> ' if bearing else "")
                pts.append(f'<li><p>{bb}{E(pt.get("claim"))}</p>'
                           + (f'<p class="small">Their words: <q>{E(pt["as_written"])}</q></p>' if pt.get("as_written") else "")
                           + (f'<p class="small"><span class="lbl">Evidence</span> {"; ".join(ev)}</p>' if ev else "")
                           + (f'<p class="small muted">{E(pt["note"])}</p>' if pt.get("note") else "") + "</li>")
            if pts:
                extra.append(f'<section class="block" id="points" aria-labelledby="points-h"><h2 id="points-h">What it argues ({plural(len(pts), "claim")})</h2>'
                             '<p class="intro">"Supports" and "complicates" are relative to this explanation\'s own hypothesis.</p>'
                             f'<ul class="oq-list">{"".join(pts)}</ul></section>')
            others = [a for x in r.get("about") or [] for a in self.analyses_about.get(x, []) if a != rid]
            if others:
                extra.append('<section class="block" id="other-explanations" aria-labelledby="oe-h"><h2 id="oe-h">Other explanations of the same reports</h2>'
                             '<ul class="plain-list">' + "".join(
                                 f'<li>{self.rec_link(a)} <span class="muted small">{E(self.author_name(self.by_id[a][1]))}</span> '
                                 f'{self.verdict_badge(a, small=True)}</li>' for a in list(dict.fromkeys(others))[:self.CITED_CAP]) + "</ul></section>")
        elif t == "person":
            ag = r.get("agency") if isinstance(r.get("agency"), dict) else {}
            facts = [("Role", E(r.get("role") or "")),
                     ("Worked for", E(ag.get("value") or "") if ag.get("status") == "known" else "")] + facts
        elif t == "context":
            site_ = (r.get("site") or {}).get("name")
            facts = [("Layer", E(humanize(r.get("layer") or ""))), ("Place", E(site_ or "")),
                     ("Method", E(r.get("method") or ""))] + facts
        if t in ("report",) and self.analyses_about.get(rid):
            extra.append('<section class="block" id="explanations" aria-labelledby="expl-h"><h2 id="expl-h">Explanations offered</h2>'
                         '<p class="intro">Each is attributed to whoever gave it. None is presented as the answer.</p>'
                         + self.analyses_html(self.analyses_about[rid]) + "</section>")
        return facts, extra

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
            notes.append("One attributed explanation, not a fact about the report. Others may point elsewhere; the "
                         "case page shows them side by side.")
        if t == "context":
            notes.append("A context fact says what else was present. It does not say what anything was.")
        facts, extra = self.record_summary(rid)
        cites = list(self.cites_out.get(rid, []))
        cited_by = [c for c in self.cites_in.get(rid, []) if c["via"] == "cites"]
        cites_ids = [c["to_id"] for c in cites if c["to_id"] != rid]
        cited_ids = [c["from_id"] for c in cited_by if c["from_id"] != rid]
        # records already shown in the summary block or a section above are not listed again
        shown = set(self.member_of.get(rid, [])) if t != "document" else set()
        if t == "analysis":
            shown |= set(r.get("about") or [])
        if t == "report":
            sr = r.get("source_ref") or {}
            shown |= set(self.analyses_about.get(rid, [])) | {sr.get("document")} | {x.get("ref") for x in sr.get("also") or []}
        verdict = self.verdict_badge(rid) if t == "analysis" else ""
        btns = [x for x in extra if x.startswith('<p class="btn-row"')]
        extra = [x for x in extra if x not in btns]
        h1 = f'<cite class="doc-title">{E(title)}</cite>' if t == "document" else E(title)
        fields = {k: v for k, v in r.items() if k not in ("_path", "id", "record_type", "summary", "record_meta")}
        body = f"""<p class="eyebrow" data-pagefind-ignore>{E(self.type_word(rid))}</p>
<h1 class="rec-h1">{h1}</h1>
{f'<p class="verdict-line">{verdict}</p>' if verdict.strip() else ''}
<div class="summary-block">{self.facts_dl(facts)}{"".join(btns)}</div>
{self.provenance_html(rid) if t == "document" else ''}
{f'<p class="lead">{E(lead)}</p>' if lead else ''}
{''.join(f'<p class="note">{E(n)}</p>' for n in notes)}
{self.in_collections_html(rid)}{self.claims_topics_html(rid)}
{''.join(extra)}"""
        dl = "Other documents" if t == "document" else "Documents"
        cb = self.grouped_links(cited_ids, exclude=shown, doc_label=dl)
        if cb:
            body += (f'<section class="block" id="cited-by" aria-labelledby="citedby-h"><h2 id="citedby-h">'
                     f'{"Cited by" if t == "document" else "Mentioned in"}</h2>{cb}</section>')
        co = self.grouped_links(cites_ids, exclude=shown | set(cited_ids), doc_label=dl)
        if co:
            body += (f'<section class="block" id="cites" aria-labelledby="cites-h"><h2 id="cites-h">'
                     f'{"Sources and records it cites" if t != "document" else "Records it points to"}</h2>{co}</section>')
        body += (f'<details class="raw" id="fields" data-pagefind-ignore><summary>Every recorded field</summary>'
                 f'<div class="fields">{self.render_value(fields, self_id=rid)}</div></details>')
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
        crumb_mid = TYPE_PLURAL.get(t, t)
        self.page(self.rec_url(rid), title, lead or f"{TYPE_LABEL.get(t, t)}: {title}. The Xenograph archive.", body,
                  yaml_paths=[r["_path"]], ld=ld, search=self.search_info(rid),
                  crumbs=[("Home", "/"), ("Records", "/records/"), (crumb_mid, f"/records/#{t}"), (clip(title, 60), None) + (("cite",) if t == "document" else ())])

    def build_records_index(self):
        parts, toc = [], []
        for t in ("report", "analysis", "document", "person", "context", "link", "source"):
            lst = self.recs.get(t) or []
            if not lst:
                continue
            toc.append(f'<li><a href="#{t}">{TYPE_PLURAL[t]} ({len(lst):,})</a></li>')
            parts.append(f'<section class="block" id="{t}" aria-labelledby="{t}-h"><h2 id="{t}-h">{TYPE_PLURAL[t]} '
                         f'({len(lst):,})</h2><ul class="plain-list">'
                         + self.capped_lis([f"<li>{self.rec_link(r['id'])}</li>" for r in lst], cap=300)
                         + "</ul></section>")
        body = (f'<p class="eyebrow">Records</p><h1>Every record</h1><p class="lead">{len(self.by_id):,} records '
                f'by type (long lists show their first 300; every record is in the search, the sitemap and '
                f'<a href="/data/ids.json">the ID list</a>). Each page shows the record, what it cites and what cites it.</p>'
                f'<nav class="toc" aria-label="Record types"><ul>{"".join(toc)}</ul></nav>' + "".join(parts))
        self.page("/records/", "Every record", "All Xenograph records by type, each with its citations.", body,
                  crumbs=[("Home", "/"), ("Data & API", "/data/"), ("Records", None)], sidebar=self.ai_box())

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
                           f'<td>{E(r["maker"])}</td><td class="when">{E(r["year"] or "n.d.")}</td>'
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
                  crumbs=[("Home", "/"), ("Books & media", "/media/"), (title, None)], sidebar=self.ai_box(rows[0]["id"]),
                  search=self.search_info(rows[0]["id"], "write-up"))

    # ------------------------------------------------------------------ text files
    def build_text_files(self):
        with open(os.path.join(REPO, "AGENTS.md"), encoding="utf-8") as fh:
            agents = fh.read().rstrip()
        lines = [agents, "", "---", "", f"## Site map ({self.base}, release {self.release})", "",
                 "This website is a generated view of the repository. Read and cite the repository records.", "",
                 f"- Home: {self.base}/", f"- Search (full text, in the browser): {self.base}/search/?q=<words or a record id>",
                 f"- Events (by decade, by country, A to Z; stubs apart): {self.base}/events/ ; "
                 f"{self.base}/events/decades/<1960s>/ ; {self.base}/events/countries/<country>/",
                 f"- Government (hearings, briefings, file releases): {self.base}/government/",
                 f"- Method: {self.base}/about/", f"- Data and API (JSON files, record id index): {self.base}/data/ ; "
                 f"every record id with its page: {self.base}/data/ids.json",
                 f"- Records index: {self.base}/records/",
                 f"- Record pages: {self.base}/records/<record-id>/ (':' in an id becomes '-', e.g. person:j-allen-hynek -> person-j-allen-hynek)",
                 f"- Repository: {self.repo}", f"- Rules (this file): {self.gh_blob('AGENTS.md')}",
                 f"- Tables: {HF_URL} (Parquet + SQLite)", f"- Sitemap: {self.base}/sitemap.xml",
                 f"- Full guide (what the archive is, record types, citing, the rules, every topic, claim and event): "
                 f"{self.base}/llms-full.txt",
                 f"- Read-only JSON API (static files, no key): {self.base}/api/ ; index {self.base}/api/v1/index.json ; "
                 f"OpenAPI {self.base}/api/v1/openapi.json ; one file per record: "
                 f"{self.base}/api/v1/records/<record-id with ':' as '-'>.json ; conflicts: "
                 f"{self.base}/api/v1/conflicts.json ; search index: {self.base}/api/v1/search.json",
                 f"- MCP server for AI assistants (tools: search, get_record, list_conflicts, get_timeline, get_drift, "
                 f"list_events): remote https://mcp.xenograph.org/mcp (Streamable HTTP) or local stdio "
                 f"(tools/mcp in the repository); setup: {self.gh_blob('docs/HOWTO_mcp.md')}", ""]
        cats = self.visible_cats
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
        self.flush_writes()
        os.makedirs(os.path.join(self.out, "assets"), exist_ok=True)
        for fn in ("site.css", "search.js", "browse.js"):
            shutil.copyfile(os.path.join(HERE, fn), os.path.join(self.out, "assets", fn))
        domain = re.sub(r"^https?://", "", self.base).split("/")[0]
        OGI.draw(os.path.join(self.out, *OG_IMAGE.strip("/").split("/")), domain)

    def build_404(self):
        body = ('<p class="eyebrow">Page not found</p><h1>No page at this address.</h1>'
                '<p class="lead">The address may be mistyped or shortened. Addresses on this site never change once '
                'published. Here is what the archive holds for the words in the address:</p>'
                '<div class="nf-results" data-notfound><p class="result-count" data-nf-status role="status" aria-live="polite">'
                'Searching…</p><ol class="result-list" data-nf-results></ol></div>'
                + self.search_form("search-page nf-search", ident="nf-q", placeholder="Search cases, places, people")
                + '<p class="btn-row"><a class="btn btn-ghost" href="/">Home</a><a class="btn btn-ghost" href="/events/">'
                'All cases</a></p>')
        self.page("/404.html", "Page not found", "No page at this address.", body,
                  crumbs=[("Home", "/"), ("Page not found", None)], robots="noindex")

    def build(self, search=True):
        if os.path.isdir(self.out) and os.listdir(self.out):
            if not os.path.exists(os.path.join(self.out, MARKER)):
                raise SystemExit(f"{self.out} is not empty and was not made by this script; choose another --out")
            shutil.rmtree(self.out)
        os.makedirs(self.out, exist_ok=True)
        self.write("/" + MARKER, "Generated by site/build_site.py; this folder is cleared on every build.\n")
        self.build_home()
        self.build_events_index()
        self.build_years()
        self.build_countries()
        self.build_bluebook()
        self.build_government()
        self.build_about()
        self.build_data_page()
        self.build_search_page()
        self.build_categories()
        self.build_kinds()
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
                if self.is_bluebook_case(rid):
                    self.build_bluebook_case(rid)
                else:
                    self.build_record(rid)
        self.build_records_index()
        self.seo.build_api()
        self.build_404()
        self.build_text_files()
        self.flush_writes()
        if search:
            self.build_search_index()
        return len(self.pages)

    def build_search_index(self):
        """Run Pagefind over the built site: writes /pagefind/ (the static full-text index the search box uses)."""
        try:
            import pagefind  # noqa: F401  (pip install "pagefind[extended]")
        except ImportError:
            raise SystemExit("Pagefind is not installed: pip install -r site/requirements.txt (or build with --no-search)")
        res = subprocess.run([sys.executable, "-m", "pagefind", "--site", self.out, "--output-subdir", "pagefind",
                              "--quiet"], capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0:
            raise SystemExit(f"Pagefind failed:\n{res.stdout}\n{res.stderr}")


def _write_file(full, text):
    try:
        fh = open(full, "w", encoding="utf-8", newline="\n")
    except FileNotFoundError:
        os.makedirs(os.path.dirname(full), exist_ok=True)
        fh = open(full, "w", encoding="utf-8", newline="\n")
    with fh:
        fh.write(text)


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
    ap.add_argument("--no-search", action="store_true", help="skip the Pagefind search index (search box shows an error)")
    a = ap.parse_args(argv)
    out = os.path.abspath(a.out)
    if os.path.abspath(out) in (REPO, os.path.join(REPO, "data"), os.path.join(REPO, "build")):
        raise SystemExit(f"refusing to write the site into {out}; choose an empty or site-only folder")
    site = Site(out, a.base_url, a.repo_url, a.release or read_version(), os.path.abspath(a.data))
    n = site.build(search=not a.no_search)
    print(f"wrote {n} pages to {out}" + ("" if a.no_search else " (with the search index in /pagefind/)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
