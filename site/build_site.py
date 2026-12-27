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
# Every choice that is not markup or style (names, links, navigation, footer, home order, list sizes) is in
# site/site_config.yaml; templates read it as `site`.
with open(os.path.join(HERE, "site_config.yaml"), encoding="utf-8") as _f:
    CFG = yaml.safe_load(_f)
DEFAULT_BASE_URL = os.environ.get("XENOGRAPH_BASE_URL") or CFG["urls"]["base"]
DEFAULT_REPO_URL = CFG["urls"]["repository"]
HF_URL = CFG["urls"]["dataset"]
CC_BY = CFG["urls"]["data_license"]
FONTS = CFG["urls"]["fonts"]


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
SITE_NAME = CFG["name"]
OG_IMAGE = CFG["og_image"]["path"]     # drawn on every build by site/make_og_image.py
SEO.SITEMAP_CHUNK = CFG["limits"]["sitemap_urls"]
ROWS = CFG["limits"]["browse_rows"]
OGI = _load_module("xenograph_og_image", os.path.join(HERE, "make_og_image.py"))
# Countries and places for browsing and search filters (a navigation aid read from region/title; never data).
PL = _load_module("xenograph_places", os.path.join(HERE, "places.py"))
# Browse pages: years, countries and the Project Blue Book hub (mixed into Site; see site/browse.py).
BR = _load_module("xenograph_browse", os.path.join(HERE, "browse.py"))
# Narrative pages: opening notes to the end, Summary first, bracketed record citations as footnotes.
NR = _load_module("xenograph_narrative", os.path.join(HERE, "narrative.py"))
# Jinja2 setup (site/templating.py); the markup itself lives in site/templates/.
TPL = _load_module("xenograph_templating", os.path.join(HERE, "templating.py"))
Html = TPL.Html       # marks a string as HTML that is already safe (templates leave it unescaped)

# Top-level navigation: (label, path, path prefixes that count as being in the section).
# The Blue Book entry points at the Blue Book hub (/blue-book/, site/browse.py).
BLUEBOOK_COL = "col-project-blue-book"
NAV = [(n["label"], n["href"], tuple(n["current"])) for n in CFG["nav"]]
# Search result types (Pagefind filter "type"), in reader words, in the order the search page lists them.
SEARCH_TYPES = ["Full case", "Short entry", "Hearing or briefing", "Topic", "Claim", "File collection", "Book or media",
                "Document", "Person", "Witness report", "Explanation", "Context fact", "Link", "Source datasheet",
                "Full account", "Source write-up"]
HUB_TYPES = ("Full case", "Short entry", "Hearing or briefing", "Topic", "Claim", "File collection")
EVENT_SUBDIRS = ("decades", "countries")       # /events/<subdir>/ browse pages; no event slug may use these

# (The header logo is site/logo.svg, copied to /assets/logo.svg and shown with an <img>.)
FAVICON = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="14" '
           'fill="#0F6E6A"/><path d="M19 19 L45 45 M45 19 L19 45" stroke="#F4F5F2" stroke-width="5" '
           'stroke-linecap="round"/><circle cx="32" cy="32" r="6" fill="#0F6E6A" stroke="#F4F5F2" '
           'stroke-width="4"/></svg>\n')

MON = CFG["formats"]["months"]
# Record types in reader words (eyebrows, badges, search). Database words never reach the main view.
TYPE_LABEL = {"report": "Witness report", "document": "Document", "person": "Person", "link": "Link",
              "analysis": "Explanation", "context": "Context fact", "source": "Source datasheet", "event": "Case",
              "collection": "File collection", "claim": "Claim", "topic": "Topic", "picture": "Picture"}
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
               "analysis": "Explanations", "context": "Context facts", "source": "Source datasheets",
               "picture": "Pictures"}
# Picture rights in reader words (docs/HOWTO_add_picture.md). Hosted copies only for public domain and open licences.
PD_REASON_LABEL = {"us_federal_government_work": "Public domain (U.S. government work)",
                   "us_government_record": "Public domain (released U.S. government record)",
                   "published_before_1930": "Public domain (published before 1930)",
                   "cc0": "Public domain (CC0)", "public_domain_mark": "Public domain (marked)",
                   "no_copyright_notice": "Marked public domain at the source (no copyright notice); not checked here",
                   "copyright_not_renewed": "Marked public domain at the source (copyright not renewed); not checked here",
                   "other": "Marked public domain at the source; not checked here"}
PICTURE_URL = "/assets/pictures/"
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
SEP = f" {CFG['formats']['separator']} "                  # plain-text separator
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
    # the first sentence, not cut at an abbreviation ('a U.S. Air Force base', 'Lt. Col.'); a semicolon ends it too
    first = (split_sentences(s) or [""])[0]
    m = re.match(r"^(.+?;)(\s|$)", first)
    first = m.group(1) if m else first
    out = first if first and len(first) <= n else s
    if len(out) > n:
        return clip(out, n)
    if out != s and out.count('"') % 2:      # the sentence ended inside a quotation: close it
        out += '"'
    return out


# ---- plain sentences for the "In short" box of a case page (Site.event_glance)
# words before a full stop that do not end a sentence ('Lt. Walter Haut', 'U.S. Air Force', '8:30 p.m. on')
_ABBREV = {"mr", "mrs", "ms", "dr", "st", "mt", "ft", "lt", "col", "gen", "capt", "cpt", "maj", "sgt", "cpl", "pvt",
           "sr", "jr", "rev", "prof", "no", "nos", "vol", "pp", "p", "fig", "approx", "ca", "c", "vs", "etc", "e.g",
           "i.e", "a.m", "p.m", "u.s", "u.k", "u.n", "u.s.a", "u.s.s.r", "jan", "feb", "mar", "apr", "jun", "jul", "aug",
           "sep", "sept", "oct", "nov", "dec", "adm", "cmdr", "cdr", "gov", "sen", "rep", "hon", "lieut", "brig", "inc",
           "co", "corp", "ltd", "dept", "est", "al", "ave", "rd", "sq", "mi", "km", "ibid", "cf", "op", "id"}
# a closing quotation mark or bracket stays with its sentence (so quoted source wording keeps both marks)
_SENT_END = re.compile(r'(?:(?<=[.!?])|(?<=[.!?]["”’)\]]))\s+(?=["“‘(]?[A-Z0-9])')
# record codes and file names, which never belong in reader prose
REC_CODE = re.compile(r"`[^`]*`|\b(?:doc|rpt|ana|evt|ctx|lnk|col|clm|top|pic|cf|oq|src|bluebook)-[a-z0-9][a-z0-9._-]*\b|"
                      r"\b(?:person|witness|group|anon):[\w.-]+|\b[\w./-]+\.(?:md|ya?ml|json|pdf)\b", re.I)
# sentences about the archive's own sourcing rather than about the event ('The record rests on the Blue Book file',
# 'Sources are thin: ...', 'No press account was found.')
ARCHIVE_TALK = re.compile(r"\b(?:the|this) (?:record|archive|entry)\b(?! card)|\bthe archive\b|\brecords? of this\b|\bsources? (?:are|is|were|"
                          r"was) (?:thin|few|limited|sparse)|\b(?:no|neither|nor|none)\b[^.;]*\b(?:was|were|has been|have "
                          r"been|is|are) (?:yet )?(?:found|located|read|consulted|checked)\b|\bnot (?:yet )?(?:read|"
                          r"located|found|consulted|opened)\b|\b(?:rests|rest|relies|rely) (?:only |mainly |entirely )?on\b|"
                          r"\bphase \d", re.I)


def split_sentences(s):
    """Sentences of a paragraph, keeping abbreviations ('Lt.', 'U.S.', 'p.m.') and initials ('J. Allen Hynek')
    inside their sentence."""
    s = " ".join(str(s or "").split())
    if not s:
        return []
    parts = _SENT_END.split(s)
    out = []
    for p in parts:
        if out:
            prev = out[-1].rstrip('"”’)]')
            word = re.split(r"[\s(]", prev)[-1].rstrip(".").lower() if prev.endswith(".") else ""
            if word and (word in _ABBREV or re.fullmatch(r"[a-z]", word) or re.fullmatch(r"(?:[a-z]\.)+[a-z]", word)):
                out[-1] += " " + p
                continue
        out.append(p)
    return out


def plain_sentences(s, limit=420, skip_archive_talk=True):
    """Whole sentences of `s`, in order, up to about `limit` characters (always at least the first usable one):
    sentences holding record codes or file names, and sentences about the archive's own sourcing, are left out.
    Never cuts inside a sentence; '' when nothing usable is left."""
    out, n = [], 0
    for sent in split_sentences(s):
        if REC_CODE.search(sent) or (skip_archive_talk and ARCHIVE_TALK.search(sent)):
            continue
        if out and n + len(sent) + 1 > limit:
            break
        out.append(sent)
        n += len(sent) + 1
    return " ".join(out)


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
    return TPLR.macro("ui", "badge", text, kind)


def avail_badge(status):
    kind = "ok" if status in ("verified", "verified_ocr") else "warn" if status == "secondary_only" else "muted"
    return badge(AVAIL_LABEL.get(status, status or "status not given"), kind)


# Whitespace between two tags of these elements never shows: they are block boxes (or not rendered at all) everywhere
# on the site. Lists (ul, ol, li: .in-list is inline), dt / dd, inline elements and text are left alone.
_WS_SAFE = (r"html|head|body|meta|link|title|base|main|header|footer|section|article|nav|aside|details|summary|"
            r"h[1-6]|p|div|table|thead|tbody|tfoot|tr|form|fieldset|figure|figcaption|hr|br")
_WS_BETWEEN = re.compile(r"(<(?:/?)(?:" + _WS_SAFE + r")\b[^<>]*>)\s+(?=</?(?:" + _WS_SAFE + r")\b)", re.I)
_WS_KEEP = re.compile(r"(<(pre|textarea|script|style)\b.*?</\2\s*>)", re.I | re.S)


def trim_whitespace(doc):
    """Drop whitespace-only text between two block-level tags (_WS_SAFE); never inside pre, textarea, script or
    style, and never in running text (a space between inline elements or words is kept)."""
    parts = _WS_KEEP.split(doc)
    out = []
    for i in range(0, len(parts), 3):        # split() gives text, kept element, its tag name, text, ...
        out.append(_WS_BETWEEN.sub(r"\1", parts[i]))
        if i + 1 < len(parts):
            out.append(parts[i + 1])
    return "".join(out)


def jsonld_json(obj):
    """JSON for a <script type="application/ld+json"> block (base.html writes the tag)."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


# One shared Jinja environment (site/templating.py); Site.__init__ adds the Site itself as the global `site`.
TPLR = TPL.Renderer(filters={"clip": clip, "plural": plural, "human_date": human_date},
                    extra_globals={"SEP": SEP, "SITE_NAME": SITE_NAME, "site": CFG})
TPLR.env.globals["DOT"] = TPLR.render("partials/dot.html")   # the separator in markup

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
        self.pictures_for = defaultdict(list)    # event id -> [picture records], hosted first, then by id
        for pic in sorted(self.recs.get("picture") or [], key=lambda x: (x.get("display") != "hosted", x["id"])):
            for e in dict.fromkeys(pic.get("events") or []):
                self.pictures_for[e].append(pic)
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
        self.tpl = TPLR
        self.tpl.env.globals["py"] = self
        self.url_vars = {"repository": self.repo, "dataset": HF_URL, "data_license": CC_BY, "release": self.release,
                         "license": self.gh_blob(CFG["files"]["license"]), "agents": self.gh_blob(CFG["files"]["agents"])}
        self.tpl.env.filters["expand"] = lambda s: str(s).format(**self.url_vars)   # `py.rec_link(...)` etc. in templates; `site` is the settings file

    def render(self, template, **ctx):
        """Render site/templates/<template> to Html (safe to embed in another template or a page body)."""
        return self.tpl.render(template, **ctx)

    def macro(self, file, name, *args, **kwargs):
        """One macro from site/templates/macros/<file>.html, as Html."""
        return self.tpl.macro(file, name, *args, **kwargs)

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
        return self.macro("ui", "category_label", cat["id"], cat.get("label") or cat["id"],
                          cat["id"] in self.visible_cat_ids)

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
        if t in ("document", "analysis", "event", "collection", "claim", "topic", "picture"):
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
                return self.macro("ui", "rec_link", self.sub_anchor[rid], self.short_title(rid, n))
            return self.macro("ui", "rec_missing", self.short_title(rid, n))
        href = f"#{rid}" if anchor_on else self.rec_url(rid)
        return self.macro("ui", "rec_link", href, self.short_title(rid, n), self.by_id[rid][0] == "document")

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
        return TPLR.macro("ui", "verdict", str(lbl), cls, href)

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
        items = [(self.kind_path(k), self.case_kind_label(k))
                 for k in dict.fromkeys(ev.get("case_types") or []) if k in self.case_type_by_id]
        return self.macro("event", "kind_links", items, cls)

    def witnesses_html(self, ev):
        """'Police: 1 · Civilian: 3 · Military' from witnesses_summary (roles only, never names)."""
        items = []
        for w in ev.get("witnesses_summary") or []:
            if not isinstance(w, dict) or not w.get("role"):
                continue
            lbl = self.role_label.get(w["role"], humanize(w["role"]))
            n = w.get("count")
            items.append({"text": f"{lbl}: {n}" if isinstance(n, int) else lbl, "note": clip(w.get("note") or "", 300)})
        return self.macro("event", "witnesses", items)

    def official_statements(self, ev):
        """What officials said about an event: its official evaluations (verdict_of), one row per office and wording,
        in time order (undated ones last), each with its date when the record gives one and a link to its card, so
        the first statement never reads as the final one. [{date, who, what, href}]"""
        rows, seen = [], set()
        ana = [a for a in (ev.get("members") or {}).get("analyses") or [] if a in self.by_id]
        ana.sort(key=lambda a: (not _date_parts(self.by_id[a][1].get("date")), self.date_key(self.by_id[a][1].get("date")), a))
        for a in ana:
            st = self.official_statement(self.by_id[a][1])
            if not st:
                continue
            who, what, quoted = st
            if (who, what) in seen:
                continue
            seen.add((who, what))
            rows.append({"date": human_date(self.by_id[a][1].get("date")), "who": who, "what": what, "quoted": quoted,
                         "href": f"#{a}"})
        return rows

    def official_statement(self, a):
        """(speaker, statement, quoted) when an analysis is a statement made for an official body, else None:
        an official evaluation (verdict_of: the office's own wording, quoted); an official body's own analysis; or an
        analysis by a person acting for an official body (acting_for). Witness
        accounts by officials are not statements of the office. The statement is the evaluation wording when there
        is one, else the analysis title without its 'Who, year:' lead-in (the archive's summary, not a quotation)."""
        v = self.verdict_of(a)
        if v:
            who, _, what = v.partition(": ")
            return who, what, True
        if a.get("kind") in ("witness_account_review", "data_quality"):
            return None
        au = a.get("author") if isinstance(a.get("author"), dict) else {}
        af = a.get("acting_for") if isinstance(a.get("acting_for"), dict) else {}
        body = None
        if au.get("type") == "organization" and OFFICIAL_ORG.search(au.get("name") or ""):
            body = au["name"]
            who = verdict_label(body, "x").partition(": ")[0]
        else:
            # acting_for only: a person's recorded agency covers a whole career (a consultant's later books are not
            # the office's statements)
            if af.get("type") == "organization" and OFFICIAL_ORG.search(af.get("name") or ""):
                body = af["name"]
            if not body:
                return None
            name = self.glance_who(a)
            who = f"{name}, {verdict_label(body, 'x').partition(': ')[0]}" if name != "an author not named here" \
                else verdict_label(body, "x").partition(": ")[0]
        if a.get("evaluation_as_written"):
            ev_ = verdict_label("", a["evaluation_as_written"]).partition(": ")[2]
            return who, ev_, True
        t = " ".join(str(a.get("title") or "").split())
        head, sep, rest = t.partition(": ")
        if sep and len(head) <= 70 and rest:
            t = rest
        t = t[:1].upper() + t[1:]
        return (who, clip(t, 140), False) if t else None

    def official_verdicts_html(self, ev):
        """The 'What officials said' value of the facts box: every official statement with date and speaker, in
        time order. Long lists show the first four and the latest, with a count of the rest between."""
        rows = self.official_statements(ev)
        if not rows:
            return "", 0
        head, more, tail = rows, 0, []
        if len(rows) > 6:
            head, more, tail = rows[:4], len(rows) - 5, rows[-1:]
        return self.macro("event", "verdicts", head, more, tail), len(rows)

    # ---- the "In short" box at the top of a case page
    GLANCE_FIELD = {"start": "the date or time", "date": "the date or time", "time": "the time", "start time": "the time",
                    "end": "when it ended", "location": "the place", "motion": "how it moved",
                    "duration": "how long it lasted", "count": "how many objects there were",
                    "object_count": "how many objects there were", "objects": "how many objects there were",
                    "shape": "the shape", "size": "the size", "witnesses": "the witnesses",
                    "number of witnesses": "how many witnesses there were", "sensors": "what instruments recorded",
                    "altitude": "the height", "light": "the lights", "sound": "any sound", "distance": "the distance",
                    "speed": "the speed", "evaluation": "the official evaluation",
                    "identification": "what it was identified as", "assessment": "the assessment",
                    "display": "a name", "author": "who made a statement", "weather": "the weather",
                    "role": "a person's role", "people": "who was involved"}

    def glance_who(self, a):
        """Short attribution for an analysis: its author's name without the bracketed detail ('509th Bomb Group'),
        or a role word when the author is a pseudonymous person."""
        name = self.author_name(a)
        if REC_CODE.search(name) or name == "Author not stated":
            return "a witness" if re.match(r"^witness:", name) else "an author not named here"
        short = re.split(r" \(| / |; ", name)[0].strip()
        return clip(short, 70)

    def event_glance(self, ev):
        """Plain data for the 'In short' box: what happened (the record's description, in whole sentences, without
        record codes or remarks on the archive's sourcing), what was said about it (the explanation camps the record
        names with who holds each, or the dated explanations themselves) and what is still argued about (open source
        disagreements and claim records citing the case). A part with no data is None; nothing is invented, ranked
        or merged."""
        mem = ev.get("members") or {}
        happened = plain_sentences(ev.get("description"), 420) or None
        ana = [a for a in mem.get("analyses") or [] if a in self.by_id]
        ana.sort(key=lambda a: (not _date_parts(self.by_id[a][1].get("date")), self.date_key(self.by_id[a][1].get("date")), a))
        fams = self.family_labels(ev)
        said = []
        if fams:
            holders = defaultdict(list)
            for a in ana:
                f = self.by_id[a][1].get("family")
                if f in fams:
                    r = self.by_id[a][1]
                    y = (_date_parts(r.get("date")) or ("",))[0]
                    who = self.glance_who(r)
                    if not any(h["who"] == who and h["year"] == y for h in holders[f]):
                        holders[f].append({"who": who, "year": y, "href": f"#{a}"})
            for fid, lbl in fams.items():
                hs = holders.get(fid) or []
                if hs:
                    said.append({"text": lbl, "holders": hs[:4], "more": max(0, len(hs) - 4), "date": "", "who": "",
                                 "quoted": False, "href": "#analyses"})
        else:
            for a in ana:
                r = self.by_id[a][1]
                ev_as = r.get("evaluation_as_written") if self.verdict_of(r) else None
                title = " ".join(str(r.get("title") or "").split())
                head, sep, rest = title.partition(": ")
                if sep and rest and len(head) <= 70:      # 'Carpenter: the particles ...': the who is shown already
                    title = rest[:1].upper() + rest[1:]
                text = verdict_label("", ev_as).partition(": ")[2] if ev_as else \
                    plain_sentences(title, 200, skip_archive_talk=False)
                if not text:
                    continue
                said.append({"text": text, "holders": [], "more": 0, "date": human_date(r.get("date")),
                             "who": self.glance_who(r), "quoted": bool(ev_as), "href": f"#{a}"})
        said_more = 0
        if len(said) > 4 and not fams:
            said, said_more = said[:4], len(said) - 4
        # still argued about: open disagreements between sources, in the record's words where short and plain
        opens = [c for c in ev.get("conflicts") or [] if c.get("status") == "open"]
        points = []
        for c in opens:
            # a one-sentence description names the point ('When Brazel found the debris.'); the first sentence of a
            # longer one is usually one side of it ('The record card says 3 witnesses.'), so the field names it instead
            sents = split_sentences(c.get("description"))
            txt = sents[0] if len(sents) == 1 and len(sents[0]) <= 160 and not REC_CODE.search(sents[0]) else ""
            if not txt:
                fld = str(c.get("field") or "").split(".")[-1].strip().lower()
                txt = self.GLANCE_FIELD.get(fld, "")
                txt = txt[:1].upper() + txt[1:] + "." if txt else ""
            if txt and txt not in points:
                points.append(txt)
        claims = [{"href": self.rec_url(c), "title": self.title_of(c)}
                  for c in self.claims_citing.get(ev["id"], []) if c in self.by_id]
        argued = None
        if opens or claims:
            argued = {"n_open": len(opens), "points": points[:3],
                      "claims": claims[:3], "claims_more": max(0, len(claims) - 3)}
        if not (happened or said or argued):
            return None
        return {"happened": happened, "said": said, "said_more": said_more, "camps": bool(fams), "argued": argued}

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
            items.append({"url": self.rec_url(d), "title": clip(r.get("title") or "Document", 140), "meta": meta,
                          "href": u, "label": lbl})
        if not items:
            return ""
        return self.render("partials/event_key_docs.html", items=items)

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
        return self.macro("ui", "doc_badge_part", AVAIL_LABEL.get(st, st) + ", in part", no_model(part))

    @staticmethod
    def md_html(text):
        """Markdown to HTML with raw HTML escaped (record IDs still in <code>, links not yet rewritten)."""
        text = text.replace("&", "&amp;").replace("<", "&lt;")
        out = markdown.markdown(text, extensions=["tables", "sane_lists", "toc"], output_format="html")
        return out.replace("&amp;amp;", "&amp;").replace("&amp;lt;", "&lt;")

    def code_rid(self, code_inner):
        """The record ID inside a <code> element when it names a record (or a conflict / question) of this release."""
        rid = html.unescape(code_inner)
        return rid if rid in self.by_id or rid in self.sub_anchor else None

    def link_codes(self, out):
        """Backticked record IDs -> links to their records, by title."""
        def link_code(m):
            rid = self.code_rid(m.group(1))
            return self.rec_link(rid) if rid else m.group(0)
        return CODE_ID.sub(link_code, out)

    def md(self, text, md_relpath):
        """Render repository markdown: raw HTML escaped, backticked record IDs linked, relative links -> GitHub."""
        return self.fix_md_hrefs(self.link_codes(self.md_html(text)), md_relpath)

    NARR_STATS = Counter()     # record citations on narrative pages, before and after footnoting (checked per page)

    def fn_link(self, rid):
        """A record link in a narrative's source list: a document also gets its publication and date when its
        title does not already say them."""
        out = self.rec_link(rid)
        if self.by_id.get(rid, (None,))[0] == "document":
            r = self.by_id[rid][1]
            t = str(r.get("title") or "")
            bits = [x for x in (str(r.get("publication") or ""), human_date(r.get("date"))) if x and x not in t]
            if bits:
                out = Html(f'{out} <span class="fn-meta">({E(", ".join(bits))})</span>')
        return out

    def narrative_ctx(self, text, md_relpath):
        """Template data for a narrative page (site/narrative.py): the Summary first, then the story with its
        bracketed record citations as numbered footnotes, the list of those sources, the notes about the record
        (moved from the top to a small note at the end), and the contents (h2 headings). Every record citation of the
        Markdown is still on the page: inline, in a footnote or in the note (counted in NARR_STATS)."""
        summary_md, lead_md, body_md, note_md = NR.split_narrative(text)
        story_md = "\n\n".join(x for x in (summary_md, lead_md, body_md) if x)
        raw = self.md_html(story_md)
        story, notes, st = NR.footnote_html(raw, self.code_rid, self.rec_link, self.fn_link)
        if st["before"] != st["inline"] + st["in_notes"]:
            raise SystemExit(f"{md_relpath}: footnotes lost record citations ({st})")
        note_raw = self.md_html(note_md) if note_md else ""
        n_note = sum(1 for m in CODE_ID.finditer(note_raw) if self.code_rid(m.group(1)))
        self.NARR_STATS.update({"pages": 1, "before": st["before"] + n_note, "inline": st["inline"],
                                "in_notes": st["in_notes"], "footnotes": len(notes), "in_end_note": n_note})
        toc = [(m.group(1), re.sub(r"<[^>]+>", "", m.group(2)))
               for m in re.finditer(r'<h2 id="([^"]+)">(.*?)</h2>', story)]
        fix = lambda h: Html(self.fix_md_hrefs(h, md_relpath))
        return {"story": fix(story), "notes": [dict(n, html=fix(n["html"])) for n in notes],
                "note": fix(self.link_codes(note_raw)) if note_raw else "", "toc": toc if len(toc) >= 4 else []}

    def fix_md_hrefs(self, out, md_relpath):
        """Relative links of a Markdown file -> its GitHub page (site and external links stay)."""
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
        return self.render("partials/search_tags.html", info=info,
                           decade=self.decade(info["year"]) if info.get("year") else None)

    def search_form(self, cls, autofocus=False, ident="q", placeholder="Search cases, places, people"):
        return self.macro("ui", "search_form", cls, autofocus, ident, placeholder)

    # ------------------------------------------------------------------ page shell
    def ai_box(self, cite_id=None):
        """Formerly the dark 'For AI agents' sidebar panel. Those links now live in the footer ('For developers
        and AI agents') and on the Data and API pages (dev_box), and the citation in the 'Cite this page' panel,
        so sidebars get nothing from here. Kept so older call sites (and site_seo.py) still work."""
        return ""

    def dev_box(self):
        """The developer / AI-agent panel for the Data and API pages."""
        return self.render("partials/record_dev_box.html", agents_url=self.gh_blob("AGENTS.md"), repo_url=self.repo,
                           hf_url=HF_URL, release=self.release)

    def cite_panel(self, path, title, rid=None, yaml_path=None, json_path=None, extra=()):
        """The collapsed 'Cite this page · record details' panel at the foot of every page: a human citation, and
        for record pages the record ID, the machine citation, YAML / JSON / GitHub links and the record's
        provenance metadata (who or what made it, extractor, derived from). extra: (label, html) rows to add,
        such as the raw fields of a record page."""
        url = re.sub(r"^https?://", "", self.base) + path
        rows = [{"label": "How to cite this page", "cite": True}]
        rec = self.by_id.get(rid, (None, None))[1] if rid else None
        if rid and rec is None and isinstance(rid, str):
            rows.append({"label": "Record ID", "code": rid})
        if rec is not None:
            rows.append({"label": "Machine citation", "code": f"xenograph:{rid}@{self.release}"})
            rows.append({"label": "Record ID", "code": rid})
            yaml_path = yaml_path or rec.get("_path")
        links = []
        if yaml_path:
            links.append((self.gh_blob(yaml_path), "Record on GitHub"))
            links.append((self.gh_raw(yaml_path), "YAML"))
        if json_path:
            links.append((json_path, "JSON"))
        elif rec is not None:
            links.append((self.seo.api_url(rid), "JSON"))
        if links:
            rows.append({"label": "Data", "links": links})
        meta = (rec or {}).get("record_meta") or {}
        for k, lbl in (("created", "Record created"), ("updated", "Last revised"), ("created_by", "Made by"),
                       ("extractor", "Extracted by"), ("derived_from", "Derived from")):
            if meta.get(k):
                val = human_date(meta[k]) if k in ("created", "updated") else meta[k]
                rows.append({"label": lbl, "text": val})
        rows += [{"label": k, "html": Html(v)} for k, v in extra]
        return self.render("partials/cite_panel.html", rows=rows, title=title, release=self.release, url=url)

    def unique(self, seen, text, path):
        """Keep <title>s and meta descriptions unique: a repeat gets the page's own identifier added."""
        if text in seen and seen[text] != path:
            ident = path.strip("/").split("/")[-1] or "home"
            text = f"{text} ({ident})" if not text.endswith("…") else f"{text[:-1].rstrip()}… ({ident})"
            if text in seen and seen[text] != path:
                text = f"{text} [{path}]"
        seen.setdefault(text, path)
        return text

    def ld_json(self, path, ld, crumbs, description=None):
        """The page's JSON-LD (a JSON string): its own node(s) plus a BreadcrumbList, as one @graph.
        Left out because the page already says it: a node's "url" when it is the page's own address (the canonical
        link), "version" when "citation" names the release, a "description" that is the meta description, the YAML
        copy among "encoding" (the page's <link rel=alternate type=application/yaml>), and the last breadcrumb's
        "item" (the current page; schema.org and Google allow it to be omitted)."""
        nodes = [] if not ld else list(ld) if isinstance(ld, list) else [ld]
        nodes = [{k: v for k, v in n.items() if k != "@context"} for n in nodes]
        here = self.base + path
        for n in nodes:
            if n.get("url") == here and "@id" not in n:
                del n["url"]
            if "version" in n and str(n.get("citation", "")).endswith("@" + str(n["version"])):
                del n["version"]
            if description and isinstance(n.get("description"), str) and \
                    SEO.short(n["description"], 200) == description:
                del n["description"]
            if isinstance(n.get("encoding"), list):
                enc = [e for e in n["encoding"] if e.get("encodingFormat") != "application/yaml"]
                if enc:
                    n["encoding"] = enc[0] if len(enc) == 1 else enc
                else:
                    del n["encoding"]
        if crumbs:
            items = []
            for i, (t, h, *_k) in enumerate(crumbs, 1):
                item = {"@type": "ListItem", "position": i, "name": t}
                if h or i < len(crumbs):
                    item["item"] = self.base + (h or path)
                items.append(item)
            nodes.append({"@type": "BreadcrumbList", "itemListElement": items})
        if not nodes:
            return ""
        return jsonld_json({"@context": "https://schema.org", "@graph": nodes} if len(nodes) > 1
                           else dict({"@context": "https://schema.org"}, **nodes[0]))

    def page(self, path, title, desc, body, yaml_paths=(), ld=None, crumbs=None, sidebar=None, full_title=None,
             extra_alt=(), og_type="website", search=None, side_cls="", robots=None, cite=None,
             template=None, page_ctx=None):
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
        cite_html = self.cite_panel(path, title, **cite) if path != "/404.html" else ""
        url = self.base + path
        page_title = self.unique(self.titles, full_title or (title + SEP + SITE_NAME), path)
        description = self.unique(self.descs, SEO.short(desc, 200) or f"{title}. {SITE_NAME}.", path)
        if path not in ("/", "/404.html") and not crumbs:
            raise SystemExit(f"page {path} has no breadcrumbs")
        hub = bool(search) and search["type"] in HUB_TYPES
        if template is None:
            raise SystemExit(f"page {path} has no template")
        nav = [{"label": lbl, "href": h,
                "current": "page" if path == h else "true" if path.startswith(pre) else ""} for lbl, h, pre in NAV]
        # short titles only (never IDs); the current page's crumb is clipped and, on phones, hidden by the CSS;
        # a crumb (title, href, "cite") marks a document's title as source wording, as its heading is
        crumb_items = [{"text": clip(t, 40) if h else clip(str(t), 60) if k[:1] == ["cite"]
                        else clip(TITLE_MONTH.sub("", str(t)), 60), "href": h, "cite": k[:1] == ["cite"]}
                       for t, h, *k in (crumbs or [])]
        ctx = dict(
            site_name=SITE_NAME, page_title=page_title, title=title, description=description, url=url,
            og_type=og_type, og_image=self.base + OG_IMAGE, robots=robots, fonts_url=FONTS,
            verification_meta=SEO.verification_pairs(self.verify) if path == "/" else [],
            alternates=[("application/yaml", self.gh_raw(p), "Source record") for p in yaml_paths]
            + list(extra_alt),
            ld_json=self.ld_json(path, ld, crumbs, description), release=self.release, agents_url=self.gh_blob("AGENTS.md"),
            repo_url=self.repo, hf_url=HF_URL, cc_by_url=CC_BY, license_url=self.gh_blob("LICENSE"),
            nav=nav, hide_header_search=(path == "/search/"), sidebar=Html(sidebar) if sidebar else None, side_cls=side_cls,
            crumbs_html=self.macro("ui", "crumbs", crumb_items) if crumbs else "",
            body=Html(body),
            after_body=Html(cite_html + (self.search_tags(search) if search else "")),
            hub=hub, search=search)
        ctx.update(page_ctx or {})
        doc = self.tpl.render(template, **ctx)
        self.write(path, trim_whitespace(str(doc)) + "\n")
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

    def event_card(self, ev, note=""):
        s = self.event_stats(ev)
        cat = self.cat_by_id.get(ev.get("category"))
        meta = []
        if self.is_proceeding(ev):
            meta.append(self.proceeding_type_label(ev))
            if (ev.get("proceeding") or {}).get("body"):
                meta.append(ev["proceeding"]["body"])
        if ev.get("region"):
            meta.append(ev["region"])
        if cat and not self.is_proceeding(ev):
            meta.append(self.cat_label_html(cat))
        if self.is_stub(ev):
            refs = len(set(ev.get("referenced_by") or []) | set(self.discussed_in.get(ev["id"], [])))
            chips = [{"kind": "badge", "text": "Short entry, not yet researched"},
                     {"kind": "chip", "cls": "chip chip-quiet", "text": f'mentioned in {plural(refs, "record")}'}]
        elif self.is_proceeding(ev):
            pr = ev.get("proceeding") or {}
            chips = [{"kind": "chip", "cls": "chip", "text": plural(len(pr.get("participants") or []), "participant")},
                     {"kind": "chip", "cls": "chip", "text": f'{plural(len(self.events_discussed(ev)), "case")} discussed'},
                     {"kind": "chip", "cls": "chip", "text": plural(s["analyses"], "explanation")}]
        else:
            chips = [{"kind": "chip", "cls": "chip", "text": plural(s["reports"], "witness report")},
                     {"kind": "chip", "cls": "chip", "text": plural(s["analyses"], "explanation")}]
            if s["open"]:
                chips.append({"kind": "chip", "cls": "chip chip-amber", "text": plural(s["open"], "open disagreement")})
        title = TITLE_MONTH.sub("", ev.get("title") or ev["id"])
        return self.macro("cards", "event_card", {
            "href": self.rec_url(ev["id"]), "title": title, "when": self.ev_date(ev), "meta": meta,
            "desc": first_sentence(ev.get("description") or "", 400), "chips": chips,
            "note": note})

    def event_list(self, cards, cls="event-list"):
        """<ul> around already-built cards (event_card / collection_card output)."""
        return self.macro("cards", "event_list", list(cards), cls)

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
            note = (f.get("note") if isinstance(f, dict) else None) or ""
            popular.append(self.collection_card(r, note) if t == "collection" else self.event_card(r, note))
        # recently updated: compiled events, collections, topics and claims by record_meta.updated (or created)
        recent = [r for r in self.full_encounters + self.proceedings + self.collections + self.topics + self.claims
                  if not (r.get("record_type") == "event" and self.is_stub(r))]
        recent.sort(key=lambda r: (str((r.get("record_meta") or {}).get("updated") or (r.get("record_meta") or {}).get("created") or ""),
                                   r["id"]), reverse=True)
        rows = []
        for r in recent[:CFG["home"]["recent_count"]]:
            rid = r["id"]
            info = self.search_info(rid)
            when = self.ev_date(r) if r.get("record_type") == "event" else (info.get("date") or "")
            bits = [x for x in (when, ", ".join(self.ev_countries.get(rid, [])[:CFG["home"]["recent_countries"]]), info["type"]) if x]
            rows.append({"href": self.rec_url(rid), "title": self.short_title(rid), "meta": SEP.join(bits)})
        decades = self.decade_tiles(with_reports=True)
        cats = [{"id": c["id"], "label": c.get("label") or c["id"]} for c in self.visible_cats]
        topics = [{"href": self.rec_url(t["id"]), "title": t.get("title") or t["id"]} for t in self.topics]
        hero_p = CFG["home"]["hero"]["lead"].strip()
        # search suggestions: well-known cases that exist here (falls back to the featured list)
        sugg = []
        for s in CFG["home"]["suggestions"]:
            if s["event"] in self.by_id:
                sugg.append({"href": self.rec_url(s["event"]), "label": s["label"]})
        if len(sugg) < CFG["home"]["suggestions_min"]:
            for f in self.featured:
                fid = f.get("id") if isinstance(f, dict) else f
                if fid in self.by_id:
                    sugg.append({"href": self.rec_url(fid), "label": self.short_title(fid, 40)})
        n_reports = len(self.recs["report"])
        n_docs = len(self.recs["document"])
        bb = self.by_id.get(BLUEBOOK_COL, (None, None))[1]
        bb_href = "/blue-book/"
        bb_n = len((bb or {}).get("members", {}).get("reports") or []) if bb else 0
        bb_n = bb_n or sum(1 for r in self.recs["report"] if r.get("source") == "bluebook")
        stats = [("full cases", f"{n['event']:,}"), ("witness reports", f"{n_reports:,}"),
                 ("documents, each graded", f"{n_docs:,}"), ("attributed explanations", f"{n['analysis']:,}")]
        page_ctx = dict(hero_p=hero_p, sugg=sugg, stats=stats, bb_href=bb_href, bb_n=f"{bb_n:,}",
                        releases_text=plural(len(self.collections), "file release"), popular=popular,
                        decades=decades, cats=cats, kinds_block=self.kinds_block("kinds"), recent=rows, topics=topics)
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
        self.page("/", "The Xenograph", hero_p, "", yaml_paths=[], ld=ld, template="pages/home.html", page_ctx=page_ctx,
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
            out.append({"href": href, "name": d, "text": ", ".join(bits)})
        return self.macro("cards", "tile_items", out)

    def compact_list(self, evs):
        rows = [{"when": self.ev_date(e), "href": self.rec_url(e["id"]),
                 "title": TITLE_MONTH.sub("", e.get("title") or e["id"]), "stub": self.is_stub(e)} for e in evs]
        return self.macro("cards", "compact_list", rows)

    def case_cards(self, evs):
        """<ul> of event cards."""
        return self.event_list([self.event_card(e) for e in evs])

    def browse_page(self, path, eyebrow, title, lead, evs, crumbs, pre="", card_cap=None):
        full = [e for e in evs if not self.is_stub(e)]
        stubs = [e for e in evs if self.is_stub(e)]
        cards = self.compact_list(full) if card_cap and len(full) > card_cap else self.case_cards(full)
        page_ctx = dict(eyebrow=eyebrow, h1=title, lead=lead, pre=pre, n_full=len(full), cards=cards,
                        n_stubs=len(stubs), stub_table=self.stub_table(stubs) if stubs else "")
        self.page(path, title, lead, "", yaml_paths=[e["_path"] for e in full], crumbs=crumbs, sidebar=self.ai_box(),
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": title, "description": lead,
                      "url": self.base + path}, template="pages/hub_browse.html", page_ctx=page_ctx)

    def build_events_index(self):
        full, stubs = self.full_encounters, self.stub_encounters
        # by decade
        fd, sd = self.decades_map(full), self.decades_map(stubs)
        dec_sections = []
        for d in sorted(fd, key=lambda x: (x == "Date not given", x)):
            dec_sections.append({"d": d, "n": len(fd[d]), "list": self.compact_list(fd[d]), "more": d != "Date not given"})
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
        unplaced = [{"href": self.rec_url(e["id"]), "title": TITLE_MONTH.sub("", e.get("title") or e["id"])}
                    for e in full if not self.ev_countries[e["id"]]]
        # A-Z of compiled events
        az = defaultdict(list)
        for e in sorted(full, key=lambda e: TITLE_MONTH.sub("", e.get("title") or e["id"]).lower()):
            ch = (TITLE_MONTH.sub("", e.get("title") or e["id"])[:1] or "#").upper()
            az[ch if ch.isalpha() else "#"].append(e)
        cats = [{"href": f'/categories/{c["id"]}/', "name": c.get("label") or c["id"],
                 "text": plural(sum(1 for e in full if e.get("category") == c["id"]), "full case")}
                for c in self.visible_cats]
        lead = (f"{plural(len(full), 'full case')}, each built from every source found, and {plural(len(stubs), 'short entry')}: "
                f"cases other records mention that have not been researched yet. Browse by decade, by country or A to Z.")
        page_ctx = dict(lead=lead, has_kinds=bool(self.visible_kinds), n_stubs=len(stubs), decade_tiles=self.decade_tiles(),
                        dec_sections=dec_sections, kinds_block=self.kinds_block("kinds"), country_tiles=Html(c_items),
                        unplaced=unplaced, unplaced_n=plural(len(unplaced), "full case"), az_letters=sorted(az),
                        az=[{"k": k, "list": self.compact_list(v)} for k, v in sorted(az.items())], cats=cats,
                        stubs_text=plural(len(stubs), "short entry"))
        self.page("/events/", "Cases", lead, "", crumbs=[("Home", "/"), ("Cases", None)], sidebar=self.ai_box(),
                  template="pages/events.html", page_ctx=page_ctx,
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
                             pre=self.render("partials/hub_country_pre.html", href=f"/countries/{self.country_slug[c]}/", what=what))

    # ------------------------------------------------------------------ categories
    def build_categories(self):
        for c in self.categories:
            evs = [e for e in self.full_encounters if e.get("category") == c["id"]]
            stubs = [e for e in self.stub_encounters if e.get("category") == c["id"]]
            if not evs and not stubs:
                continue
            hidden = c["id"] not in self.visible_cat_ids
            label = c.get("label") or c["id"]
            desc = c.get("definition") or c.get("description") or ""
            cards = self.compact_list(evs) if len(evs) > self.CARD_CAP else self.case_cards(evs)
            page_ctx = dict(label=label, desc=desc, hidden=hidden, n_full=f"{len(evs):,}", has_full=bool(evs), cards=cards,
                            has_stubs=bool(stubs), stub_table=self.stub_table(stubs) if stubs else "")
            ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": label, "description": desc,
                  "url": f"{self.base}/categories/{c['id']}/"}
            self.page(f"/categories/{c['id']}/", label, desc, "", yaml_paths=[e["_path"] for e in evs + stubs], ld=ld,
                      template="pages/categories.html", page_ctx=page_ctx,
                      crumbs=[("Home", "/"), ("Cases", "/events/"), (label, None)],
                      sidebar=self.ai_box(), robots="noindex, follow" if hidden else None)

    # ------------------------------------------------------------------ kinds of case (event case_types)
    def kind_tile_data(self):
        """'Browse by kind of case' tiles: only kinds that have at least one case."""
        out = []
        for t in self.visible_kinds:
            evs = self.kind_events[t["id"]]
            nf = sum(1 for e in evs if not self.is_stub(e))
            ns = len(evs) - nf
            bits = [plural(nf, "full case")] + ([plural(ns, "short entry")] if ns else [])
            out.append({"href": self.kind_path(t["id"]), "name": t.get("label") or t["id"], "text": ", ".join(bits)})
        return out

    def kind_tiles(self):
        return self.macro("cards", "tile_items", self.kind_tile_data())

    def kinds_block(self, ident="kinds", h="h2"):
        tiles = self.kind_tile_data()
        if not tiles:
            return ""
        return self.render("partials/hub_kinds_block.html", ident=ident, h=h, tiles=tiles)

    def build_kinds(self):
        lead = ("Cases filed by what their records hold: an object on the ground, radar, pilots' sightings, photographs, "
                "effects on witnesses, official files. A case can be of several kinds. The kind says what was reported, "
                "never what was seen; cases are filed as they are researched, so the lists grow with each release.")
        rows = []
        for t in self.case_types:
            evs = self.kind_events.get(t["id"], [])
            rows.append({"href": self.kind_path(t["id"]) if evs else None, "name": t.get("label") or t["id"],
                         "definition": t.get("definition") or "",
                         "count": plural(len(evs), "case") if evs else "No cases filed yet"})
        self.page("/kinds/", "Kinds of case", lead, "", crumbs=[("Home", "/"), ("Cases", "/events/"), ("Kinds of case", None)],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Kinds of case",
                      "description": lead, "url": self.base + "/kinds/"},
                  template="pages/kinds.html", page_ctx=dict(lead=lead, rows=rows))
        for t in self.case_types:
            evs = sorted(self.kind_events.get(t["id"], []), key=lambda e: (self.period_key(e), e["id"]))
            if not evs:
                continue
            label = t.get("label") or t["id"]
            nf = sum(1 for e in evs if not self.is_stub(e))
            ex = [x for x in t.get("examples") or [] if x]
            lead = (f"{t.get('definition') or ''} {plural(nf, 'full case')}"
                    + (f" and {plural(len(evs) - nf, 'short entry')}" if len(evs) > nf else "") + ", in date order.")
            others = [{"href": self.kind_path(o["id"]), "label": o.get("label")}
                      for o in self.visible_kinds if o["id"] != t["id"]]
            pre = self.render("partials/hub_kind_pre.html", examples="; ".join(ex), others=others)
            self.browse_page(self.kind_path(t["id"]), "Kind of case", label, lead, evs,
                             [("Home", "/"), ("Cases", "/events/"), ("Kinds of case", "/kinds/"), (label, None)], pre=pre,
                             card_cap=self.CARD_CAP)

    # ------------------------------------------------------------------ government, about, data, search
    def build_government(self):
        lead = ("Where governments and legislatures presented or answered claims, and the bodies of files they released. "
                "Statements are attributed to their speakers; a release is a record of what was released, not a finding.")
        procs = [self.event_card(e) for e in self.proceedings if not self.is_stub(e)]
        pstubs = [e for e in self.proceedings if self.is_stub(e)]
        page_ctx = dict(lead=lead, n_collections=len(self.collections), n_proceedings=len(self.proceedings), procs=procs,
                        collections=[Html(self.collection_card(c)) for c in self.collections],
                        pstubs=self.compact_list(pstubs) if pstubs else "", n_pstubs=len(pstubs))
        self.page("/government/", "Government files", lead, "", crumbs=[("Home", "/"), ("Government files", None)],
                  template="pages/government.html", page_ctx=page_ctx,
                  sidebar=self.ai_box(), ld={"@context": "https://schema.org", "@type": "CollectionPage",
                                             "name": "Government", "description": lead, "url": self.base + "/government/"})

    def build_about(self):
        lead = ("How the archive is built: what each kind of record holds, how sources are graded, how disagreements are "
                "kept and how private people are protected.")
        self.page("/about/", "Method", lead, "", crumbs=[("Home", "/"), ("Method", None)], sidebar=self.ai_box(),
                  template="pages/about.html", page_ctx=dict(lead=lead),
                  ld={"@context": "https://schema.org", "@type": "AboutPage", "name": "Method", "description": lead,
                      "url": self.base + "/about/"})
        # "About the archive": what the repository itself says about the archive, its corrections and licences.
        # Linked from the footer (site_config.yaml) and the Method page, not the main menu; who runs it is not said.
        lead = "What the archive is, how its records are made and corrected, and the licences it uses."
        self.page("/about/archive/", "About the archive", lead, "", crumbs=[("Home", "/"), ("About the archive", None)],
                  sidebar=self.ai_box(), template="pages/about_archive.html", page_ctx=dict(lead=lead),
                  ld={"@context": "https://schema.org", "@type": "AboutPage", "name": "About the archive",
                      "description": lead, "url": self.base + "/about/archive/"})

    def build_data_page(self):
        lead = ("Everything on this site is generated from YAML records. Use the records, the JSON files or the tables; "
                "cite the record, not the page.")
        rows = [("/data/events/<slug>.json","One file per event (encounter, proceeding or stub) with its member records", "/data/events/" + self.slug(self.full_encounters[0]["id"]) + ".json" if self.full_encounters else None),
                ("/data/collections/<slug>.json", "One file per collection", "/data/collections/" + self.col_slug(self.collections[0]["id"]) + ".json" if self.collections else None),
                ("/data/topics/<slug>.json", "One file per topic", "/data/topics/" + self.pfx_slug(self.topics[0]["id"]) + ".json" if self.topics else None),
                ("/data/claims/<slug>.json", "One file per claim", "/data/claims/" + self.pfx_slug(self.claims[0]["id"]) + ".json" if self.claims else None),
                ("/data/media.json", "The Books and media list with each work's depth", "/data/media.json"),
                ("/data/ids.json", "Every record ID with its page, title and type (what the search box uses to jump to an ID)", "/data/ids.json"),
                ("/llms.txt", "Rules for AI readers and a site map", "/llms.txt"),
                ("/sitemap.xml", "Every page", "/sitemap.xml")]
        page_ctx = dict(lead=lead, rows=rows, n_records=len(self.by_id), repo_url=self.repo, hf_url=HF_URL)
        self.page("/data/", "Data and API", lead, "", crumbs=[("Home", "/"), ("Data & API", None)], sidebar=self.dev_box(),
                  template="pages/data.html", page_ctx=page_ctx,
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
        countries = sorted({c for v in self.ev_countries.values() for c in v})
        page_ctx = dict(types=SEARCH_TYPES, countries=countries, depths=[lbl for _k, lbl in XM.DEPTHS],
                        kinds=[t.get("label") for t in self.visible_kinds])
        self.page("/search/", "Search", lead, "", crumbs=[("Home", "/"), ("Search", None)],
                  template="pages/search.html", page_ctx=page_ctx,
                  ld={"@context": "https://schema.org", "@type": "SearchResultsPage", "name": "Search",
                      "url": self.base + "/search/"})
        self.write("/assets/search-words.json", json.dumps({"words": " ".join(self.search_words())},
                                                            ensure_ascii=False, separators=(",", ":")) + "\n")

    def search_words(self):
        """Words for the search page's 'Did you mean' (site/search.js): every word of four or more letters in the
        titles and places of compiled cases, short entries, topics, claims and collections, most frequent first.
        Small on purpose: a list of words, not an index."""
        cnt = Counter()
        texts = []
        for rid, (t, r) in self.by_id.items():
            if t == "event":
                texts += [r.get("title"), r.get("region")]
            elif t in ("topic", "claim", "collection"):
                texts.append(r.get("title"))
            elif t == "person" and r.get("public") is True and not r.get("minor"):
                texts.append(r.get("display"))
        for s in texts:
            for w in re.findall(r"[a-zà-ɏ][a-zà-ɏ'-]{3,}", str(s or "").lower()):
                w = w.strip("'-")
                if len(w) >= 4:
                    cnt[w] += 1
        return [w for w, _n in sorted(cnt.items(), key=lambda x: (-x[1], x[0]))]

    # ------------------------------------------------------------------ sections shared by events and collections
    @staticmethod
    def _ev_s(x):
        """Record text for a template: None becomes '' (a template would print 'None')."""
        return "" if x is None else str(x)

    def timeline_html(self, timeline):
        items = []
        for t in timeline or []:
            when = fmt_date(t.get("when")) if ISO_DATE.match(str(t.get("when") or "")) else t.get("when")
            srcs = []
            for src in t.get("sources") or []:
                st = src.get("strength")
                srcs.append({"ref": src.get("ref"), "text": src.get("text"), "label": STRENGTH_LABEL.get(st, st),
                             "kind": "ok" if str(st).startswith("verified") else
                             "plain" if st == "computed" else "warn" if st == "secondary_only" else "muted"})
            items.append({"when": self._ev_s(when), "what": self._ev_s(t.get("what")),
                          "recs": list(dict.fromkeys(t.get("records") or [])), "sources": srcs})
        return self.render("partials/event_timeline.html", items=items)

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
                who.append({"id": a, "name": name, "year": y})
            more = 0
            if len(who) > 6:
                more = len(who) - 6
                who = who[:6]
            cards.append({"label": lbl, "n": plural(len(hs), "explanation"), "who": who, "more": more})
        note = (f'{plural(loose, "other explanation")} below {"does" if loose == 1 else "do"} not argue for '
                f'one camp (records searches, studies of one document, witness statements and the like).' if loose else "")
        return self.render("partials/event_camps.html", cards=cards, note=note)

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

            def add_chip(lbl, cls, href=None):
                # the same relation can be recorded twice (two responds_to entries naming one author): show it once
                if lbl not in seen_lbl:
                    seen_lbl.add(lbl)
                    chips.append({"label": lbl, "cls": cls, "href": href})
            if sides and a in sides:
                lbl, cls = CLAIM_SIDE[sides[a]]
                add_chip(lbl, f"chip{cls}")
            if families and r.get("family") in families:
                lbl = "Camp: " + families[r["family"]]
                add_chip(lbl, "chip chip-camp")
            for tgt in r.get("responds_to") or []:
                st = (r.get("response_stance") or {}).get(tgt)
                who = self.author_name(self.by_id[tgt][1]) if tgt in self.by_id else "an explanation not in this release"
                href = f"#{tgt}" if tgt in member_set else (self.rec_url(tgt) if tgt in self.by_id else None)
                lbl = f"{STANCE_LABEL.get(st, 'Responds to')} {who}" if st != "revises" else f"Revises {who}"
                if href:
                    add_chip(lbl, f'chip chip-link{stance_cls.get(st, "")}', href)
                else:
                    add_chip(lbl, "chip")
            for src, st in answered_by.get(a, []):
                who = self.author_name(self.by_id[src][1])
                lbl = f"Response from {who} ({STANCE_BACK.get(st, 'no stance given')})"
                add_chip(lbl, "chip chip-link chip-quiet", f"#{src}")
            docs = set(r.get("evidence_docs") or [])
            for pt in r.get("points") or []:
                docs |= {e.get("ref") for e in pt.get("evidence") or [] if e.get("ref")}
            docs = {d for d in docs if self.doc_status(d)}
            unread = bool(docs) and all(self.doc_status(d) in UNREAD for d in docs)
            abouts = list(dict.fromkeys(r.get("about") or []))
            npts = len(r.get("points") or [])
            cards.append({
                "id": a, "when": human_date(r.get("date")) or "Date not given",
                "kind": self.kind_label.get(r.get("kind"), humanize(r.get("kind") or "")),
                "url": self.rec_url(a), "title": r.get("title") or "Explanation", "author": self.author_name(r),
                "verdict": self.verdict_badge(a) if self.verdict_of(r) else "",
                "eval_as": r.get("evaluation_as_written"), "chips": chips,
                "abouts": abouts[:4], "about_more": len(abouts) - 4 if len(abouts) > 4 else 0, "unread": unread,
                "claims": plural(npts, "claim"), "docs": plural(len(docs), "document")})
        return self.render("partials/event_analyses.html", cards=cards)

    def conflicts_html(self, conflicts):
        n_open = sum(1 for c in conflicts or [] if c.get("status") == "open")
        n_settled = len(conflicts or []) - n_open
        items = []
        for c in sorted(conflicts or [], key=lambda c: c.get("status") != "open"):
            is_open = c.get("status") == "open"
            cands = []
            for cand in c.get("candidates") or []:
                refs = [{"id": rf, "has_status": bool(self.doc_status(rf)),
                         "type_label": TYPE_LABEL.get(self.by_id.get(rf, ("",))[0], "record")}
                        for rf in cand.get("refs") or []]
                cands.append({"value": self._ev_s(cand.get("value")), "note": cand.get("note"), "refs": refs})
            items.append({"id": self._ev_s(c.get("id")), "is_open": is_open,
                          "title": first_sentence(c.get("description"), 140), "description": self._ev_s(c.get("description")),
                          "record": c.get("record"), "settled": "" if is_open else "Settled by a primary source.",
                          "cands": cands, "related": list(dict.fromkeys(c.get("related_analyses") or [])),
                          "next_step": c.get("next_step")})
        return self.render("partials/event_conflicts.html", items=items, n_open=n_open, n_settled=n_settled)

    def drift_html(self, drift):
        if not drift:
            return ""
        rows = [{"topic": self._ev_s(d.get("topic")), "earliest": self._ev_s(d.get("earliest")),
                 "later": self._ev_s(d.get("later"))} for d in drift]
        return self.render("partials/event_drift.html", rows=rows)

    def questions_html(self, questions):
        items = [{"id": self._ev_s(q.get("id")), "question": self._ev_s(q.get("question")),
                  "records": list(dict.fromkeys(q.get("records") or [])),
                  "next_sources": list(dict.fromkeys(q.get("next_sources") or []))} for q in questions or []]
        return self.render("partials/event_questions.html", items=items) if items else ""

    def doc_li(self, d, st):
        r = self.by_id[d][1]
        meta = SEP.join(x for x in [self._ev_s(r.get("publication") or ""), self._ev_s(human_date(r.get("date")))] if x)
        return self.macro("event", "doc_li", self.rec_url(d), r.get("title") or d, meta, self.doc_badge(d, st))

    def doc_sort_key(self, d):
        dt = self.by_id[d][1].get("date")
        return (str(dt if not isinstance(dt, dict) else dt.get("value")), d)

    def docs_by_status_html(self, docs):
        by_status = defaultdict(list)
        for d in docs:
            by_status[self.doc_status(d) or "not_given"].append(d)
        order = AVAIL_ORDER + sorted(set(by_status) - set(AVAIL_ORDER))
        groups = [{"badge": avail_badge(st), "n": len(by_status[st]), "label": AVAIL_LABEL.get(st, humanize(st)),
                   "definition": self.avail_def.get(st, ""),
                   "lis": [self.doc_li(d, st) for d in sorted(by_status[st], key=self.doc_sort_key)]}
                  for st in order if by_status.get(st)]
        return self.render("partials/event_docs.html", groups=groups)

    def in_collections_html(self, rid):
        cols = self.collection_of.get(rid, [])
        if not cols:
            return ""
        return self.macro("event", "in_line", "In collections", [(self.rec_url(c), self.title_of(c)) for c in cols])

    def claims_topics_html(self, rid):
        """'In topics' and 'Claims citing this' lines for any record page (events, collections, documents ...)."""
        out = ""
        tops = [t for t in self.topics_of.get(rid, []) if t != rid]
        if tops:
            out += self.macro("event", "in_line", "In topics", [(self.rec_url(t), self.title_of(t)) for t in tops])
        cls = [c for c in self.claims_citing.get(rid, []) if c != rid]
        if cls:
            out += self.macro("event", "in_line", "Claims citing this", [(self.rec_url(c), self.title_of(c)) for c in cls])
        return Html(out)

    # ------------------------------------------------------------------ proceedings and stubs
    def discussed_in_html(self, rid):
        procs = self.discussed_in.get(rid, [])
        if not procs:
            return ""
        return self.macro("event", "in_line", "Discussed in",
                          [(self.rec_url(x), TITLE_MONTH.sub("", self.title_of(x))) for x in procs])

    def person_link(self, pid):
        return self.rec_link(pid, title=True) if pid else self.macro("ui", "rec_missing", "speaker not stated")

    def proceeding_sections(self, ev):
        """Participants, statements, topics cited and the transcript / video, for a proceeding page."""
        pr = ev.get("proceeding") or {}
        out = []
        facts = []
        for k, lbl in (("body", "Held by"), ("venue", "Venue"), ("duration", "Duration")):
            if pr.get(k):
                facts.append({"lbl": lbl, "text": pr[k], "rid": None, "badge": False})
        if pr.get("date"):
            facts.append({"lbl": "Date", "text": self.date_text(pr["date"]), "rid": None, "badge": False})
        if pr.get("format"):
            facts.append({"lbl": "Format", "text": humanize(pr["format"]), "rid": None, "badge": False})
        for k, lbl in (("transcript", "Transcript"), ("video", "Video")):
            if pr.get(k):
                facts.append({"lbl": lbl, "text": "", "rid": pr[k], "badge": bool(self.doc_status(pr[k]))})
        rows = [{"ref": x.get("ref"), "role": humanize(x.get("role") or ""), "affiliation": x.get("affiliation") or "",
                 "note": x.get("note") or ""} for x in pr.get("participants") or []]
        out.append(("participants", "Participants", self.render("partials/event_participants.html", facts=facts, rows=rows)))
        sts = [{"by": x.get("by"), "summary": self._ev_s(x.get("summary")), "as_written": x.get("as_written"),
                "ref": x.get("ref"), "pages": x.get("pages"),
                "has_status": bool(self.doc_status(x["ref"])) if x.get("ref") else False}
               for x in pr.get("statements") or []]
        out.append(("statements", "Statements", self.render("partials/event_statements.html", items=sts)))
        tops = [{"event": x.get("event"), "text": x.get("text"),
                 "stub": bool(x.get("event") in self.by_id and self.is_stub(self.by_id[x["event"]][1])),
                 "by": x.get("by"), "ref": x.get("ref"), "pages": x.get("pages")} for x in pr.get("topics_cited") or []]
        rel = [e for e in ev.get("related_events") or [] if e in self.by_id]
        related = Html("".join(self.event_card(self.by_id[e][1]) for e in rel)) if rel else ""
        out.append(("topics", "Topics and events cited",
                    self.render("partials/event_topics.html", items=tops, related=related)))
        return out

    def build_stub(self, ev):
        """A short placeholder page: what the stub is, and every record that references it."""
        slug = self.slug(ev["id"])
        base = self.ev_base(ev)
        title = TITLE_MONTH.sub("", ev.get("title") or ev["id"])
        refs = list(dict.fromkeys(list(ev.get("referenced_by") or []) + self.discussed_in.get(ev["id"], [])))
        refs += [c["from_id"] for c in self.cites_in.get(ev["id"], [])
                 if c["via"] == "cites" and c["from_id"] not in refs and c["from_id"] in self.by_id]
        mem = [m for lst in (ev.get("members") or {}).values() for m in lst or [] if m in self.by_id]
        kind = self.proceeding_type_label(ev) if self.is_proceeding(ev) else "Event"
        cat = self.cat_by_id.get(ev.get("category"))
        facts = [("When", self.period_text(ev) or "Date not given"), ("Where", ev.get("region") or ""),
                 ("Kind", kind if self.is_proceeding(ev) else ((cat or {}).get("label") or "")),
                 ("Status", "Short entry, not yet researched"), ("Mentioned in", plural(len(refs), "record"))]
        crumbs = self.event_crumbs(ev, title)
        desc = ev.get("description") or title
        page_ctx = dict(
            eyebrow="Hearing or briefing, short entry" if self.is_proceeding(ev) else "Short entry", h1=title,
            facts=Html(self.facts_dl(facts)), in_collections=Html(self.in_collections_html(ev["id"])),
            discussed_in=Html(self.discussed_in_html(ev["id"])), claims_topics=Html(self.claims_topics_html(ev["id"])),
            stub_desc=ev.get("description") or "", n_refs=len(refs), grouped_refs=Html(self.grouped_links(refs)),
            n_mem=len(mem), grouped_members=Html(self.grouped_links(mem)) if mem else "",
            related=Html(self.related_html(ev)), prev_next=Html(self.prev_next_html(ev)))
        self.page(f"/{base}/{slug}/", f"{title} (short entry)", desc, "", yaml_paths=[ev["_path"]], crumbs=crumbs,
                  sidebar=None, extra_alt=[("application/json", f"/data/events/{slug}.json", "Event as JSON")],
                  search=self.search_info(ev["id"]), cite={"rid": ev["id"], "json_path": f"/data/events/{slug}.json"},
                  template="pages/stub.html", page_ctx=page_ctx,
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
        self.write(f"/data/events/{slug}.json", json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n")

    def stub_table(self, stubs):
        rows = []
        for ev in stubs:
            refs = len(set(ev.get("referenced_by") or []) | set(self.discussed_in.get(ev["id"], [])))
            cat = self.cat_by_id.get(ev.get("category"))
            rows.append({"when": self.period_text(ev), "href": self.rec_url(ev["id"]),
                         "title": TITLE_MONTH.sub("", ev.get("title") or ev["id"]),
                         "kind": (cat or {}).get("label") or "", "refs": refs})
        return self.render("partials/hub_stub_table.html", rows=rows)

    def build_stubs_index(self):
        stubs = self.stub_encounters
        intro = ("Short entries are cases that a hearing, a file collection or a document mentions but that have not been "
                 "researched yet. Each page lists what mentions it; nothing else about it has been checked.")
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Short entries", "description": intro, "url": f"{self.base}/stubs/"}
        self.page("/stubs/", "Short entries", intro, "", yaml_paths=[e["_path"] for e in stubs], ld=ld,
                  crumbs=[("Home", "/"), ("Cases", "/events/"), ("Short entries", None)], sidebar=self.ai_box(),
                  template="pages/stubs.html",
                  page_ctx=dict(n_stubs=f"{len(stubs):,}", intro=intro, stub_table=self.stub_table(stubs) if stubs else ""))

    def build_proceedings_index(self):
        rows = []
        for ev in self.proceedings:
            pr = ev.get("proceeding") or {}
            disc = [e for e in self.events_discussed(ev) if e in self.by_id]
            rows.append({"when": self.period_text(ev), "href": self.rec_url(ev["id"]),
                         "title": TITLE_MONTH.sub("", ev.get("title") or ev["id"]), "stub": self.is_stub(ev),
                         "type": self.proceeding_type_label(ev), "body": pr.get("body") or "",
                         "n_part": len(pr.get("participants") or []),
                         "disc": [{"href": self.rec_url(e), "title": TITLE_MONTH.sub("", self.title_of(e))} for e in disc]})
        lead = ("Official or public occasions where claims were presented or answered: legislative hearings, closed "
                "briefings, press conferences, official briefings and report releases. Each page lists who took part, "
                "what each speaker said and which events they cited.")
        self.page("/proceedings/", "Hearings and briefings", lead, "", yaml_paths=[e["_path"] for e in self.proceedings],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Hearings and briefings",
                      "description": lead, "url": f"{self.base}/proceedings/"},
                  crumbs=[("Home", "/"), ("Government files", "/government/"), ("Hearings & briefings", None)], sidebar=self.ai_box(),
                  template="pages/proceedings.html", page_ctx=dict(lead=lead, rows=rows))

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
                summary_html = Html(self.md(m.group(1).strip(), narr))
        eyebrow = "Hearing or briefing" if proc else "Full case"
        when, src_span = self.incident_dates(ev) if not proc else (self.period_text(ev), "")
        facts = [("When", self.macro("event", "when_fact", when, src_span))]
        if proc:
            facts.insert(0, ("Kind", self.proceeding_type_label(ev)))
            if (ev.get("proceeding") or {}).get("body"):
                facts.append(("Held by", ev["proceeding"]["body"]))
        if ev.get("region"):
            facts.append(("Where", ev["region"]))
        dur = ev.get("duration") if isinstance(ev.get("duration"), dict) else {}
        if dur.get("as_written"):
            facts.append(("Duration", dur["as_written"][:1].upper() + dur["as_written"][1:]))
        wit = self.witnesses_html(ev)
        if wit:
            facts.append(("Witnesses", wit))
        objs = ev.get("objects_summary") if isinstance(ev.get("objects_summary"), dict) else {}
        if objs.get("text"):
            facts.append(("Seen", objs["text"]))
        kinds = self.kind_links(ev, cls="chip chip-link chip-kind")
        if kinds and not proc:
            facts.append(("Kind of case", self.macro("event", "chips_in", kinds)))
        elif cat and not proc:
            facts.append(("Subject", self.cat_label_html(cat)))
        verdicts, n_ag = self.official_verdicts_html(ev)
        if verdicts:
            facts.append(("What officials said", verdicts))
        if s["open"]:
            facts.append(("Disputes", self.macro("event", "disputes", plural(s["open"], "open disagreement"))))
        key_docs = self.key_docs_html(ev)
        scan = None
        if not key_docs:
            scan = self.first_scan(ev)
        archive_line = SEP.join(plural(n_, w_) for n_, w_ in ((s["reports"], "witness report"), (s["analyses"], "explanation"),
                                                              (s["documents"], "document")) if n_ or not proc)

        sections = []
        sections += self.proceeding_sections(ev) if proc else []
        pics = self.pictures_html(ev["id"])
        if pics:
            sections.append(("pictures", "Pictures", pics))

        # explanations first: camps (when the event names explanation families), then the dated cards
        sections.append(("analyses", "Explanations",
                         self.macro("event", "sec_analyses", self.camps_html(ev),
                                    self.analyses_html(mem.get("analyses"), families=self.family_labels(ev)))))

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
            reps.append({"start": start, "url": self.rec_url(rid), "loc": loc or "Place not stated",
                         "summary": self._ev_s(r.get("summary")),
                         "verdicts": [self.verdict_html(v, "badge badge-verdict badge-sm") for v in self.report_verdicts(rid)]})
        if reps or not proc:
            sections.append(("reports", "Witness reports", self.macro("event", "sec_reports", reps)))
        sections.append(("timeline", "Timeline", self.timeline_html(ev.get("timeline"))))
        sections.append(("conflicts", "Where the sources disagree", self.conflicts_html(ev.get("conflicts"))))
        oqs = self.questions_html(ev.get("open_questions"))
        if oqs:
            sections.append(("questions", "Open questions", oqs))

        # sources
        docs = [d for d in mem.get("documents") or [] if d in self.by_id]
        sections.append(("sources", "Sources",
                         self.macro("event", "sec_sources",
                                    f'{plural(len(docs), "document")}, read or not, grouped by how far they have been checked.',
                                    self.docs_by_status_html(docs))))

        drift = self.drift_html(ev.get("narrative_drift"))
        if drift:
            sections.append(("drift", "How the story changed", drift))

        # other members
        other = []
        for grp, lbl in (("people", "People"), ("context", "Context facts"), ("links", "Links")):
            ids = [x for x in mem.get(grp) or [] if x in self.by_id]
            if ids:
                other.append({"label": lbl, "ids": ids})
        if other:
            sections.append(("other", "People and context", self.macro("event", "sec_other", other)))

        related = self.related_html(ev)
        if related:
            sections.append(("related", "Related", related))
        chip_lbl = {"pictures": "Pictures", "analyses": "Explanations", "reports": "Reports", "timeline": "Timeline",
                    "conflicts": "Where sources disagree", "questions": "Open questions", "sources": "Sources"}
        toc = [(k, chip_lbl.get(k, h)) for k, h, _c in sections if k not in ("other", "related", "drift")]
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
                  "sources": s["documents"], "other": f'{s["people"]} / {s["context"]} / {s["links"]}',
                  "pictures": len(self.pictures_for.get(ev["id"], []))}
        if proc:
            pr = ev.get("proceeding") or {}
            counts.update({"participants": len(pr.get("participants") or []),
                           "statements": len(pr.get("statements") or [])})
        in_short = self.event_glance(ev)
        head = ([("in-short", "In short", "")] if in_short else []) + [("summary", "Summary", "")] + \
            ([("key-documents", "Key documents", "")] if key_docs else [])
        side_toc = [{"k": k, "h": h, "n": counts.get(k)} for k, h, _ in head + sections]
        sidebar = self.render("partials/event_toc_side.html", items=side_toc, glance=SEP.join(glance))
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
        ctx = {"eyebrow": eyebrow, "ev_title": title, "facts": facts, "archive_line": archive_line, "key_docs": key_docs,
               "summary_html": summary_html, "ev_description": ev.get("description") or "",
               "btns": bool(narr or scan), "narrative_href": f"/{base}/{slug}/narrative/" if narr else None, "scan": scan,
               "in_collections": self.in_collections_html(ev["id"]), "discussed_in": self.discussed_in_html(ev["id"]),
               "claims_topics": self.claims_topics_html(ev["id"]), "toc": toc, "sections": sections,
               "prev_next": self.prev_next_html(ev), "in_short": in_short}
        self.page(f"/{base}/{slug}/", title, desc, "", yaml_paths=[ev["_path"]], ld=ld, crumbs=crumbs,
                  sidebar=sidebar, extra_alt=[("application/json", f"/data/events/{slug}.json", "Event as JSON")],
                  search=self.search_info(ev["id"]), side_cls=" has-toc",
                  cite={"rid": ev["id"], "json_path": f"/data/events/{slug}.json"},
                  template="pages/event.html", page_ctx=ctx)

        # narrative page
        if narr:
            with open(os.path.join(REPO, narr), encoding="utf-8") as fh:
                text = fh.read()
            text = re.sub(r"\A#\s+[^\n]*\n", "", text)    # the page supplies its own h1
            self.page(f"/{base}/{slug}/narrative/", f"{title}: narrative",
                      f"The chronology of {ev.get('title')} as the sources report it, every statement tied to a record.",
                      "", yaml_paths=[ev["_path"]], crumbs=crumbs[:-1] + [(title, f"/{base}/{slug}/"), ("Full account", None)],
                      cite={"rid": ev["id"], "extra": [("Account as Markdown", self.macro("ui", "text_link", self.gh_blob(narr), "On GitHub"))]},
                      sidebar=self.ai_box(ev["id"]), search=self.search_info(ev["id"], "narrative"),
                      extra_alt=[("text/markdown", self.gh_raw(narr), "Narrative (Markdown)")],
                      og_type="article", ld=self.article_ld(f"{title}: narrative", f"/{base}/{slug}/narrative/", narr,
                                                            about=f"{self.base}/{base}/{slug}/#event"),
                      template="pages/event_narrative.html",
                      page_ctx=dict(self.narrative_ctx(text, narr), ev_title=title, ev_base=base, ev_slug=slug))

        # machine-readable event
        members = {g: [clean(self.by_id[m][1]) for m in lst or [] if m in self.by_id] for g, lst in mem.items()}
        payload = {"cite_as": f"xenograph:{ev['id']}@{self.release}", "release": self.release,
                   "repository": self.repo, "record_path": ev["_path"], "rules": self.gh_blob("AGENTS.md"),
                   "note": "Generated from the YAML records; the records in the repository win if they differ. "
                           "Reports, analyses and context facts are different kinds of record: keep them apart.",
                   "event": clean(ev), "members": members}
        if self.collection_of.get(ev["id"]):
            payload["in_collections"] = list(self.collection_of[ev["id"]])
        if self.pictures_for.get(ev["id"]):
            payload["pictures"] = [dict(clean(p), **({"file_url": self.picture_src(p)} if self.picture_src(p) else {}))
                                   for p in self.pictures_for[ev["id"]]]
        self.write(f"/data/events/{slug}.json", json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n")

    # ---- pictures (data/pictures/): hosted figures and credited links
    @staticmethod
    def picture_src(p):
        """Root-relative URL of a hosted picture's copy (/assets/pictures/<file>), or None for a link-only picture."""
        f = (p.get("file") or {}).get("path")
        return PICTURE_URL + f.rsplit("/", 1)[-1] if p.get("display") == "hosted" and f else None

    @staticmethod
    def picture_rights(p):
        """(label, href or None): the rights basis in reader words, linking the licence when there is one."""
        rt = p.get("rights") or {}
        if rt.get("basis") == "open_licence":
            return f'Licence: {rt.get("licence")}', rt.get("licence_url")
        if rt.get("basis") == "commons_tag":
            return f'Public domain (Wikimedia Commons tag {rt.get("commons_tag")})', rt.get("rights_page")
        if rt.get("basis") == "public_domain":
            return PD_REASON_LABEL.get(rt.get("pd_reason"), "Public domain"), rt.get("rights_page")
        if rt.get("basis") == "copyrighted":
            return "In copyright: linked, not copied", None
        return "Rights not established: linked, not copied", None

    def picture_ctx(self, p):
        rl, rh = self.picture_rights(p)
        f = p.get("file") or {}
        return {"id": p["id"], "src": self.picture_src(p), "width": f.get("width"), "height": f.get("height"),
                "video": p.get("kind") == "video", "duration": p.get("duration_seconds"),
                "alt": p.get("alt") or "", "title": p.get("title") or p["id"], "caption": p.get("caption") or "",
                "credit": p.get("credit") or "", "rights": rl, "rights_href": rh,
                "source_href": (p.get("source") or {}).get("url"), "record_href": self.rec_url(p["id"])}

    def pictures_html(self, eid):
        pics = self.pictures_for.get(eid) or []
        if not pics:
            return ""
        figs = [self.picture_ctx(p) for p in pics if self.picture_src(p)]
        links = [self.picture_ctx(p) for p in pics if not self.picture_src(p)]
        return self.macro("event", "sec_pictures", figs, links)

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
        groups.append(("Same topic", order(same_topic), [(self.rec_url(t), self.title_of(t)) for t in topic_ids], ", "))
        y = self.ev_year.get(me)
        groups.append((f"Same year ({y})" if y else "Same year", order(self.by_year.get(y, [])) if y else [],
                       [(f"/events/decades/{self.decade(y)}/", f"All of the {self.decade(y)}")] if y else [], " "))
        pls = self.ev_places.get(me, [])
        local = [p for p in pls if p[1]] or pls
        same_place = []
        for p in local:
            same_place += self.by_place.get(p, [])
        place_lbl = ", ".join(p[1] or p[0] for p in local)
        groups.append((f"Same place ({place_lbl})" if place_lbl else "Same place", order(same_place),
                       [(f"/events/countries/{self.country_slug[c]}/", f"All in {c}")
                        for c in self.ev_countries.get(me, []) if c in self.country_slug], " "))
        people = [p for p in (ev.get("members") or {}).get("people") or [] if p in self.by_id]
        same_people = []
        for p in people:
            same_people += self.by_person.get(p, [])
        groups.append(("Same people", order(same_people), [], " "))
        out = []
        for lbl, ids, links, sep in groups:
            if not ids:
                continue
            items = [{"url": self.rec_url(i), "title": TITLE_MONTH.sub("", self.by_id[i][1].get("title") or i),
                      "stub": self.is_stub(self.by_id[i][1])} for i in ids[:8]]
            out.append({"label": lbl, "entries": items, "more_n": len(ids) - 8 if len(ids) > 8 else 0,
                        "links": links, "sep": sep})
        return self.render("partials/event_related.html", groups=out) if out else ""

    def prev_next_html(self, ev):
        prev, nxt = self.seq.get(ev["id"], (None, None))
        if not prev and not nxt:
            return ""
        grp = "stub" if self.is_stub(ev) else "hearing or briefing" if self.is_proceeding(ev) else "compiled event"

        def one(i):
            if not i:
                return None
            r = self.by_id[i][1]
            return {"url": self.rec_url(i), "title": TITLE_MONTH.sub("", r.get("title") or i), "period": self.period_text(r)}
        return self.render("partials/event_prev_next.html", grp=grp, prev=one(prev), nxt=one(nxt))

    # ------------------------------------------------------------------ collections
    @staticmethod
    def _t(x):
        """Text for a template: None becomes '' (as E() did), anything else its str."""
        return "" if x is None else str(x)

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
        blocks = []
        for r in col.get("releases") or []:
            refs = set(r.get("refs") or [])
            cov = [e for e in evs if refs & (set(self.by_id[e][1].get("referenced_by") or [])
                                             | set((self.by_id[e][1].get("members") or {}).get("documents") or []))]
            hl = [{"text": self._t(h.get("text")), "links": [self.rec_link(x) for x in h.get("refs") or []]}
                  for h in r.get("highlights") or []]
            coverage = [self.rec_link(x, title=True) for x in r.get("coverage") or []]
            conflicts = [self.rec_link(x, n=80) for x in r.get("conflicts") or []]
            if not (hl or cov or coverage or conflicts):
                continue
            blocks.append({"anchor": safe_id(str(r.get("id"))), "id": self._t(r.get("id")),
                           "date": self.date_text(r.get("date")), "files": r["count"] if r.get("count") is not None else None,
                           "highlights": hl, "cov_n": f"{len(cov):,}", "cov": [self.rec_link(e, n=60) for e in cov[:60]],
                           "cov_more": f"{len(cov) - 60:,}" if len(cov) > 60 else "", "coverage": coverage,
                           "conflicts": conflicts})
        nxt = None
        rs = col.get("release_status") or {}
        if rs:
            ne = rs.get("next_expected") or {}
            nxt = {"ongoing": rs.get("state") == "ongoing", "label": f"R{len(col.get('releases') or []) + 1:02d}",
                   "state": self._t(rs.get("state")), "as_of": self.date_text(rs.get("as_of")),
                   "basis": rs.get("basis") or "", "cadence": rs.get("cadence") or "", "watch": rs.get("watch") or "",
                   "expected": (self.date_text(ne) if ne.get("status") == "known" else "not announced") if ne else None,
                   "expected_note": ne.get("note") or ""}
        return self.render("partials/collection_release_details.html", blocks=blocks, nxt=nxt)

    def collection_card(self, col, note=""):
        s = self.collection_stats(col)
        p = col.get("period") or {}
        meta = [{"when": False, "text": COLLECTION_KIND.get(col.get("kind"), humanize(col.get("kind") or ""))},
                {"when": False, "text": self.publisher_name(col)}]
        if p.get("start"):
            meta.insert(0, {"when": True, "text": fmt_range(p.get("start"), p.get("end"))})
        # reader terms: how big the body of files is, which years, and what the archive holds from it
        chips = []
        if col["id"] == BLUEBOOK_COL:
            tot = self.bb_official()[0]["total"]
            chips.append({"cls": "chip", "text": f'{tot["reported"]:,} cases (Air Force count)'})
        elif s["files"] is not None:
            chips.append({"cls": "chip", "text": plural(s["files"], "file")
                          + (f' in {plural(s["releases"], "release")}' if s["releases"] > 1 else "")})
        cov = col.get("coverage") or {}
        yrs = year_span([cov.get("incidents_from"), cov.get("incidents_to")]) if cov.get("incidents_from") else ""
        if yrs:
            chips.append({"cls": "chip", "text": f"incidents {yrs}"})
        nrep = self.col_report_count(col["id"])
        if nrep:
            chips.append({"cls": "chip", "text": f'{plural(nrep, "witness report")} in the archive'})
        if s["events"]:
            chips.append({"cls": "chip", "text": f'{plural(s["events"], "case")} drawn from it'})
        if s["documents"]:
            chips.append({"cls": "chip chip-quiet", "text": f'{plural(s["documents"], "document")} recorded'})
        return self.macro("collection", "card", self.rec_url(col["id"]), col.get("title") or col["id"],
                          first_sentence(col.get("summary") or "", 300), meta, chips, note)

    def build_collections_index(self):
        cards = "".join(self.collection_card(c) for c in self.collections)
        lead = ("Bodies of records released or held together: government file releases, archives, databases and "
                "compilations. Each collection page lists its releases, the events its files cover, the analyses "
                "and critiques written about it, and where its sources disagree.")
        ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Collections", "description": lead,
              "url": f"{self.base}/collections/"}
        self.page("/collections/", "Collections", lead, "", yaml_paths=[c["_path"] for c in self.collections],
                  ld=ld, crumbs=[("Home", "/"), ("Government files", "/government/"), ("Collections", None)], sidebar=self.ai_box(),
                  template="pages/collections.html", page_ctx={"lead": lead, "cards": cards})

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
        bb_cov = None
        if col["id"] == BLUEBOOK_COL:
            # coverage computed from the records on every build (a sentence typed in the summary goes stale)
            _d, yrs = self.bb_official()
            n_cases = sum(self.bb_year_stats(y)["cases"] for y in yrs)
            bb_cov = {"n": f"{n_cases:,}", "text": self.bb_coverage_text()}
        cov = col.get("coverage") or {}
        col_facts = [("Kind", COLLECTION_KIND.get(col.get("kind"), humanize(col.get("kind") or ""))),
                     ("Released by", self.publisher_name(col)),
                     ("Dates", fmt_range(p.get("start"), p.get("end")) if p.get("start") else ""),
                     ("Incidents", fmt_range(cov.get("incidents_from"), cov.get("incidents_to"))
                      if cov.get("incidents_from") or cov.get("incidents_to") else ""),
                     ("Agencies", ", ".join(cov.get("agencies") or [])),
                     ("Places", ", ".join(cov.get("places") or [])),
                     ("In the archive", SEP.join(x for x in (
                         plural(s["files"], "file") + " (publisher's count)" if s["files"] is not None else "",
                         plural(s["releases"], "release") if s["releases"] else "", plural(s["documents"], "document"),
                         plural(s["events"], "case")) if x))]
        if col.get("source") in self.by_id:
            col_facts.append(("Source datasheet", self.rec_link(col["source"])))

        sections = []
        M = lambda name, *a: self.macro("collection", name, *a)
        # releases
        rels = col.get("releases") or []
        if rels:
            rows = [{"anchor": safe_id(str(r.get("id"))), "id": self._t(r.get("id")), "title": r.get("title") or "",
                     "url": r.get("url") or "", "date": self.date_text(r.get("date")), "count": self._t(r.get("count")),
                     "nrefs": len(r.get("refs") or []), "note": r.get("note") or ""} for r in rels]
            files = f' The publisher\'s counts add up to {s["files"]} files.' if s["files"] is not None else ""
            sections.append(("releases", "Releases", M("releases_body", len(rels), files, rows, self.release_details_html(col))))
        # events covered
        evs = [e for e in mem.get("events") or [] if e in self.by_id]
        enc = [e for e in evs if not self.is_proceeding(self.by_id[e][1])]
        procs = [e for e in evs if self.is_proceeding(self.by_id[e][1])]
        enc_sorted = sorted(enc, key=lambda e: (self.period_key(self.by_id[e][1]), e))
        if len(enc_sorted) > self.CARD_CAP:
            # many cases: one compact row each (every case stays linked; cards would make the page megabytes long)
            ev_cards, ev_compact = "", self.compact_list([self.by_id[e][1] for e in enc_sorted])
        else:
            ev_cards, ev_compact = "".join(self.event_card(self.by_id[e][1]) for e in enc_sorted), ""
        sections.append(("events", "Cases covered", M("events_body", plural(len(enc_sorted), "case"), ev_cards, ev_compact)))
        if procs:
            sections.append(("proceedings", "Hearings and briefings", M("proceedings_body", "".join(
                self.event_card(self.by_id[e][1]) for e in sorted(procs, key=lambda e: (self.period_key(self.by_id[e][1]), e))))))
        # per-case official evaluations (thousands for Blue Book) are tallied; views of the collection get cards
        col_ana = [a for a in self.col_analyses.get(col["id"]) or [] if a in self.by_id]
        case_evals = [a for a in col_ana if self.verdict_of(self.by_id[a][1])
                      and any(self.by_id.get(x, ("",))[0] == "report" for x in self.by_id[a][1].get("about") or [])]
        views = [a for a in col_ana if a not in set(case_evals)]
        tally = ""
        if case_evals:
            cnt = Counter(self.verdict_of(self.by_id[a][1]) for a in case_evals)
            trs = [{"verdict": self.verdict_html(v), "n": f"{n:,}"} for v, n in cnt.most_common(40)]
            tally = M("tally", f"{len(case_evals):,}", trs, f"{len(cnt) - 40:,}" if len(cnt) > 40 else "")
        sections.append(("analyses", "Explanations and critiques",
                         M("analyses_body", self.analyses_html(views) if views or not case_evals else "", tally)))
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
                groups.append({"head": self._t(r.get("id")), "title": r.get("title") or "", "n": f"{len(in_rel):,}", "lis": lis})
        rest = [d for d in docs if d not in placed]
        if rest:
            lis = self.capped_lis([self.doc_li(d, self.doc_status(d)) for d in sorted(rest, key=self.doc_sort_key)])
            groups.append({"head": "Not assigned to a release" if rels else "Documents", "title": "",
                           "n": f"{len(rest):,}", "lis": lis})
        all_docs = sorted(set(docs) | placed)
        counts = [{"badge": avail_badge(st), "n": n} for st, n in sorted(
            Counter(self.doc_status(d) or "not_given" for d in all_docs).items(),
            key=lambda kv: (AVAIL_ORDER + [kv[0]]).index(kv[0]))]
        sections.append(("documents", "Documents", M("documents_body", len(all_docs), counts, groups)))
        other = []
        for grp, lbl in (("reports", "Witness reports"), ("people", "People")):
            ids = [x for x in mem.get(grp) or [] if x in self.by_id]
            if grp == "reports" and len(ids) > self.LIST_CAP:
                # thousands of reports: one tile per year, opening that year's table (every report listed there)
                self.rep_index()
                yc = Counter(self.rep_by_id[x]["bb_year"] or self.rep_by_id[x]["y"] for x in ids if x in self.rep_by_id)
                bb = col["id"] == BLUEBOOK_COL
                other.append({"years": True, "label": lbl, "n": f"{len(ids):,}", "bb": bb,
                              "base": "blue-book" if bb else "years",
                              "tiles": [{"y": y, "n": plural(n, "report")} for y, n in sorted((k, v) for k, v in yc.items() if k)],
                              "nodate": plural(yc[None], "report") if yc.get(None) else ""})
                continue
            if ids:
                other.append({"years": False, "label": lbl, "n": f"{len(ids):,}",
                              "lis": self.capped_lis([self.macro("record", "link_li", self.rec_link(x)) for x in ids])})
        if other:
            sections.append(("other", "Witness reports and people", M("other_body", other)))

        sections = [{"id": k, "heading": h, "body": c} for k, h, c in sections]
        glance = [("Explanations", s["analyses"]), ("Open disagreements", s["open"]), ("Settled disagreements", s["settled"]),
                  ("Open questions", s["questions"]), ("Timeline entries", s["timeline"])]
        sidebar = self.macro("collection", "glance_box", glance)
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
        self.page(f"/collections/{slug}/", title, desc, "", yaml_paths=[col["_path"]], ld=ld, crumbs=crumbs,
                  sidebar=sidebar, search=self.search_info(col["id"]),
                  cite={"rid": col["id"], "json_path": f"/data/collections/{slug}.json"},
                  extra_alt=[("application/json", f"/data/collections/{slug}.json", "Collection as JSON")],
                  template="pages/collection.html",
                  page_ctx={"col_title": title, "facts": self.facts_dl([(lbl, v) for lbl, v in col_facts]),
                            "summary_html": summary_html, "summary_text": col.get("summary") or "", "bb_cov": bb_cov,
                            "narr": bool(narr), "slug": slug, "pub_url": col.get("url") or "",
                            "claims_topics": self.claims_topics_html(col["id"]), "sections": sections})

        if narr:
            with open(os.path.join(REPO, narr), encoding="utf-8") as fh:
                text = fh.read()
            text = re.sub(r"\A#\s+[^\n]*\n", "", text)    # the page supplies its own h1
            self.page(f"/collections/{slug}/narrative/", f"{title}: narrative",
                      f"The story of {title} as the sources report it, every statement tied to a record.",
                      "", yaml_paths=[col["_path"]],
                      crumbs=[("Home", "/"), ("Government files", "/government/"), ("Collections", "/collections/"), (title, f"/collections/{slug}/"),
                              ("Full account", None)], cite={"rid": col["id"]},
                      sidebar=self.ai_box(col["id"]), search=self.search_info(col["id"], "narrative"),
                      extra_alt=[("text/markdown", self.gh_raw(narr), "Narrative (Markdown)")],
                      og_type="article", ld=self.article_ld(f"{title}: narrative", f"/collections/{slug}/narrative/",
                                                            narr, about=f"{self.base}/collections/{slug}/"),
                      template="pages/collection_narrative.html",
                      page_ctx=dict(self.narrative_ctx(text, narr), col_title=title, slug=slug))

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
                   json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n")

    # ------------------------------------------------------------------ claims and topics
    def claim_card(self, cl):
        fa = cl.get("first_appeared") or {}
        meta = [{"when": False, "text": CLAIM_KIND.get(cl.get("kind"), humanize(cl.get("kind") or ""))}]
        if fa.get("date"):
            meta.insert(0, {"when": True, "text": f'first found {self.date_text(fa["date"])}'})
        chips = [{"cls": "chip", "text": f'{len(cl.get("versions") or [])} versions'},
                 {"cls": "chip", "text": f'{len(cl.get("proponents") or []) + len(cl.get("critics") or []) + len(cl.get("other_analyses") or [])} explanations'},
                 {"cls": "chip", "text": f'{len(cl.get("status_notes") or [])} official or research answers'}]
        return self.macro("claim", "card", "claim-card", self.rec_url(cl["id"]), cl.get("title") or cl["id"],
                          first_sentence(cl.get("statement") or "", 300), meta, chips)

    def topic_card(self, tp):
        mem = tp.get("members") or {}
        chips = [{"cls": "chip", "text": f'{len(mem.get(g) or [])} {lbl}'} for g, lbl in
                 (("claims", "claims"), ("events", "cases"), ("documents", "documents"))]
        chips.append({"cls": "chip chip-quiet", "text": f'{len(tp.get("gaps") or [])} gaps to fill'})
        return self.macro("claim", "card", "topic-card", self.rec_url(tp["id"]), tp.get("title") or tp["id"],
                          first_sentence(tp.get("summary") or "", 300), [{"when": False, "text": "Topic"}], chips)

    def ref_items(self, refs):
        items = []
        for rf in refs or []:
            st = self.doc_status(rf)
            items.append({"link": self.rec_link(rf, title=True),
                          "badge": self.doc_badge(rf) if st else badge(TYPE_LABEL.get(self.by_id.get(rf, ('',))[0], "record"), "plain")})
        return self.macro("claim", "ref_items", items)

    def src_line(self, ref, pages=None, extra=()):
        if not ref:
            return ""
        st = self.doc_status(ref)
        return self.macro("claim", "src_line", self.rec_link(ref, title=True), pages,
                          self.doc_badge(ref) if st else None, [self.rec_link(x) for x in extra], SEP.strip())

    def side_page(self, path, title, desc, body, rec, glance, crumbs, kind, template=None, page_ctx=None):
        sidebar = self.macro("collection", "glance_box", glance) + self.ai_box(rec["id"])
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
                  search=self.search_info(rec["id"]), cite={"rid": rec["id"], "json_path": f"/data/{kind}s/{slug}.json"},
                  template=template, page_ctx=page_ctx)

    def json_payload(self, kind, rec, members):
        slug = self.pfx_slug(rec["id"])
        payload = {"cite_as": f"xenograph:{rec['id']}@{self.release}", "release": self.release,
                   "repository": self.repo, "record_path": rec["_path"], "rules": self.gh_blob("AGENTS.md"),
                   "note": "Generated from the YAML records; the records in the repository win if they differ. A claim "
                           "or topic holds no verdict: official and research answers are attributed, like the claim.",
                   kind: clean(rec), "members": members}
        self.write(f"/data/{kind}s/{slug}.json", json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n")

    def build_topics_index(self):
        lead = ("Topics are the big subjects as UFO and encounter literature uses them: a hub for each, with the claims "
                "about it, the events and documents that belong to it, and what the archive does not have yet.")
        self.page("/topics/", "Topics", lead, "", yaml_paths=[t["_path"] for t in self.topics],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Topics", "description": lead,
                      "url": f"{self.base}/topics/"}, crumbs=[("Home", "/"), ("Topics", None)], sidebar=self.ai_box(),
                  template="pages/topics.html",
                  page_ctx={"lead": lead, "cards": "".join(self.topic_card(t) for t in self.topics)})

    def build_claims_index(self):
        lead = ("Theories, allegations, testimony claims, legends and identifications, recorded the way events are: "
                "every version, where it first appeared, who holds it and who disputes it. The archive gives no verdict.")
        rows = []
        for cl in self.claims:
            fa = cl.get("first_appeared") or {}
            rows.append({"when": self.date_text(fa.get("date")), "href": self.rec_url(cl["id"]),
                         "title": cl.get("title") or cl["id"],
                         "kind": self._t(CLAIM_KIND.get(cl.get("kind"), cl.get("kind"))),
                         "versions": len(cl.get("versions") or []),
                         "topics": [{"href": self.rec_url(t), "title": self.title_of(t)}
                                    for t in cl.get("topics") or [] if t in self.by_id]})
        self.page("/claims/", "Claims", lead, "", yaml_paths=[c["_path"] for c in self.claims],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Claims", "description": lead,
                      "url": f"{self.base}/claims/"}, crumbs=[("Home", "/"), ("Claims", None)], sidebar=self.ai_box(),
                  template="pages/claims.html", page_ctx={"lead": lead, "rows": rows})

    def build_claim(self, cl):
        slug = self.pfx_slug(cl["id"])
        title = cl.get("title") or cl["id"]
        fa = cl.get("first_appeared") or {}
        kind_text = self._t(CLAIM_KIND.get(cl.get("kind"), cl.get("kind")))
        fa_ctx = None
        if fa:
            fa_ctx = {"date": self.date_text(fa.get("date")), "medium": humanize(fa["medium"]) if fa.get("medium") else "",
                      "link": self.rec_link(fa.get("ref"), title=True), "pages": self._t(fa["pages"]) if fa.get("pages") else ""}
        tr = cl.get("traces_to") or {}
        tr_ctx = None
        if tr:
            tr_ctx = {"label": self._t(TRACES_LABEL.get(tr.get("kind"), tr.get("kind"))),
                      "link": self.rec_link(tr["ref"], title=True) if tr.get("ref") else ""}
        cautions = [{"kind": humanize(c.get("kind")), "note": self._t(c.get("note"))} for c in cl.get("cautions") or []]
        C = lambda name, *a: self.macro("claim", name, *a)
        sections = []
        orig = [{"person": self.person_link(o.get("ref")), "role": o.get("role") or "", "note": o.get("note") or "",
                 "refs": [self.rec_link(x) for x in o.get("refs") or []]} for o in cl.get("originators") or []]
        sections.append(("originators", "Who put it forward", C("originators_body", orig)))
        vers = [{"when": self.date_text(v.get("date")), "what": self._t(v.get("summary")),
                 "by": self.person_link(v["by"]) if v.get("by") else "", "notes": v.get("notes") or "",
                 "src": self.src_line(v.get("ref"), v.get("pages"), v.get("refs") or [])} for v in cl.get("versions") or []]
        sections.append(("versions", "How the claim changed", C("versions_body", vers)))
        sides = {}
        for key in ("proponents", "critics", "other_analyses"):
            for a in cl.get(key) or []:
                sides.setdefault(a, key)
        sections.append(("analyses", "Arguments for and against", C("analyses_body", self.analyses_html(list(sides), sides=sides))))
        sts = [{"who": self._t(x.get("who")), "person": self.person_link(x["person"]) if x.get("person") else "",
                "date": self.date_text(x["date"]) if x.get("date") else None, "summary": self._t(x.get("summary")),
                "src": self.src_line(x.get("ref"), x.get("pages")),
                "analysis": self.rec_link(x["analysis"], title=True) if x.get("analysis") else ""}
               for x in cl.get("status_notes") or []]
        sections.append(("answers", "What officials, courts and researchers have said", C("answers_body", sts)))
        rel = cl.get("relies_on") or []
        sections.append(("relies-on", "What the claim draws on", C("relies_body", self.ref_items(rel) if rel else "")))
        rc = cl.get("related_claims") or []
        if rc or cl.get("topics"):
            sections.append(("related", "Related claims and topics", C(
                "related_body",
                [{"relation": humanize(x.get("relation")), "link": self.rec_link(x.get("ref"), title=True),
                  "note": x.get("note") or ""} for x in rc],
                [self.rec_link(t, title=True) for t in cl.get("topics") or []])))
        if cl.get("conflicts"):
            sections.append(("conflicts", "Where the sources disagree", self.conflicts_html(cl.get("conflicts"))))
        drift = self.drift_html(cl.get("narrative_drift"))
        if drift:
            sections.append(("drift", "How the story changed in the telling", drift))
        oqs = self.questions_html(cl.get("open_questions"))
        if oqs:
            sections.append(("questions", "Open questions", oqs))
        sections = [{"id": k, "heading": h, "body": c} for k, h, c in sections]
        ctx = {"eyebrow": SEP.join(["Claim", CLAIM_KIND.get(cl.get("kind"), "")]), "claim_title": title,
               "statement": cl.get("statement") or "", "kind": kind_text, "fa": fa_ctx, "tr": tr_ctx,
               "aliases": "; ".join(cl["aliases"]) if cl.get("aliases") else "",
               "fa_note": fa.get("note") or "", "tr_note": tr.get("note") or "", "cautions": cautions,
               "claims_topics": self.claims_topics_html(cl["id"]), "sections": sections}
        glance = [("Kind", CLAIM_KIND.get(cl.get("kind"), "")), ("Versions", len(cl.get("versions") or [])),
                  ("Analyses for", len(cl.get("proponents") or [])), ("Analyses against", len(cl.get("critics") or [])),
                  ("Other analyses", len(cl.get("other_analyses") or [])),
                  ("Official / research answers", len(cl.get("status_notes") or [])), ("Draws on", len(rel)),
                  ("Open questions", len(cl.get("open_questions") or []))]
        crumbs = [("Home", "/"), ("Claims", "/claims/"), (title, None)]
        self.side_page(f"/claims/{slug}/", title, cl.get("statement") or title, "", cl, glance, crumbs, "claim",
                       template="pages/claim.html", page_ctx=ctx)
        self.json_payload("claim", cl, {
            "analyses": [clean(self.by_id[a][1]) for a in sides if a in self.by_id],
            "relies_on": [{"id": x, "type": self.by_id[x][0], "title": self.title_of(x), "page": f"{self.base}{self.rec_url(x)}"}
                          for x in rel if x in self.by_id]})

    def build_topic(self, tp):
        slug = self.pfx_slug(tp["id"])
        title = tp.get("title") or tp["id"]
        mem = tp.get("members") or {}
        C = lambda name, *a: self.macro("claim", name, *a)
        sections = []
        for i, sc in enumerate(tp.get("sections") or []):
            sections.append((f"s{i + 1}", self._t(sc.get("heading")),
                             C("topic_text_body", self._t(sc.get("text")), [self.rec_link(x) for x in sc.get("refs") or []])))
        cls = [c for c in mem.get("claims") or [] if c in self.by_id]
        sections.append(("claims", "Claims", C("topic_claims_body", "".join(self.claim_card(self.by_id[c][1]) for c in cls))))
        evs = [e for e in mem.get("events") or [] if e in self.by_id]
        if evs:
            sections.append(("events", "Events", C("topic_events_body", "".join(
                self.event_card(self.by_id[e][1]) for e in sorted(evs, key=lambda e: (self.period_key(self.by_id[e][1]), e))))))
        if tp.get("timeline"):
            sections.append(("timeline", "Timeline", self.timeline_html(tp.get("timeline"))))
        ana = [a for a in mem.get("analyses") or [] if a in self.by_id]
        if ana:
            sections.append(("analyses", "Explanations", C("topic_analyses_body", self.analyses_html(ana))))
        cols = [c for c in mem.get("collections") or [] if c in self.by_id]
        if cols:
            sections.append(("collections", "Collections",
                             C("topic_collections_body", "".join(self.collection_card(self.by_id[c][1]) for c in cols))))
        docs = [d for d in mem.get("documents") or [] if d in self.by_id]
        if docs:
            sections.append(("documents", "Documents", C("topic_documents_body", len(docs), self.docs_by_status_html(docs))))
        ppl = [p for p in mem.get("people") or [] if p in self.by_id]
        if ppl:
            sections.append(("people", "People", C("topic_people_body", [self.rec_link(p, title=True) for p in ppl])))
        bg = tp.get("background") or []
        if bg:
            sections.append(("background", "Background elsewhere", C("topic_background_body", [
                {"link": self.rec_link(b["ref"], title=True) if b.get("ref") else "",
                 "url": None if b.get("ref") else b["url"], "label": self._t(b.get("label")), "note": b.get("note") or ""}
                for b in bg])))
        gaps = tp.get("gaps") or []
        sections.append(("gaps", "Not in the archive yet", C("topic_gaps_body", [
            {"kind": humanize(g.get("kind")), "label": self._t(g.get("label")), "note": g.get("note") or "",
             "refs": [self.rec_link(x) for x in g.get("refs") or []]} for g in gaps])))
        oqs = self.questions_html(tp.get("open_questions"))
        if oqs:
            sections.append(("questions", "Open questions", oqs))
        rt = [t for t in tp.get("related_topics") or [] if t in self.by_id]
        if rt:
            sections.append(("related", "Related topics", C("topic_related_body", [self.rec_link(t, title=True) for t in rt])))
        sections = [{"id": k, "heading": h, "body": c} for k, h, c in sections]
        ctx = {"topic_title": title, "summary": tp.get("summary") or "", "scope_note": tp.get("scope_note") or "",
               "aliases": "; ".join(tp["aliases"]) if tp.get("aliases") else "",
               "claims_topics": self.claims_topics_html(tp["id"]), "sections": sections}
        glance = [(lbl, len(mem.get(g) or [])) for g, lbl in (("claims", "Claims"), ("events", "Events"),
                  ("documents", "Documents"), ("people", "People"), ("collections", "Collections"), ("analyses", "Analyses"))]
        glance += [("Gaps to fill", len(gaps)), ("Timeline entries", len(tp.get("timeline") or []))]
        crumbs = [("Home", "/"), ("Topics", "/topics/"), (title, None)]
        self.side_page(f"/topics/{slug}/", title, tp.get("summary") or title, "", tp, glance, crumbs, "topic",
                       template="pages/topic.html", page_ctx=ctx)
        self.json_payload("topic", tp, {
            "claims": [clean(self.by_id[c][1]) for c in cls],
            "events": [{"id": e, "title": self.by_id[e][1].get("title"), "page": f"{self.base}{self.rec_url(e)}"} for e in evs],
            "documents": [clean(self.by_id[d][1]) for d in docs],
            "people": [clean(self.by_id[p][1]) for p in ppl],
            "collections": [{"id": c, "title": self.by_id[c][1].get("title"), "page": f"{self.base}{self.rec_url(c)}"} for c in cols],
            "analyses": [clean(self.by_id[a][1]) for a in ana]})

    # ------------------------------------------------------------------ records
    # small questions the record templates ask (macros/record.html)
    @staticmethod
    def nz(x):
        """Text for a template: None gives an empty string (as E() did)."""
        return "" if x is None else str(x)

    @staticmethod
    def humanize(k):
        return humanize(k)

    @staticmethod
    def all_scalar(v):
        return all(not isinstance(x, (dict, list)) for x in v)

    def is_record_ref(self, s):
        return s in self.by_id or s in self.sub_anchor

    @staticmethod
    def is_verbatim_key(key):
        return key in VERBATIM_KEYS

    def is_document(self, rid):
        return rid in self.by_id and self.by_id[rid][0] == "document"

    @staticmethod
    def is_url(s):
        return bool(re.match(r"^https?://\S+$", s))

    def render_value(self, v, key=None, parent=None, self_id=None):
        return self.macro("record", "value", v, key, parent, self_id)

    # ------------------------------------------------------------------ record pages: summary blocks
    ACCESS_LABEL = {"open": "Free to read online", "free_account": "Free with an account", "library": "Through a library",
                    "paywalled": "Paywalled", "archive_visit": "Archive visit needed", "unknown": "Access not known"}
    CITED_GROUPS = (("event", "Cases"), ("report", "Witness reports"), ("analysis", "Explanations"),
                    ("claim", "Claims"), ("topic", "Topics"), ("collection", "File collections"),
                    ("document", "Other documents"), ("person", "People"), ("context", "Context facts"),
                    ("link", "Links"), ("source", "Source datasheets"))
    CITED_CAP = CFG["limits"]["cited_cap"]     # longest list of one kind printed on a record page (the rest are counted, not listed)
    CARD_CAP = CFG["limits"]["card_cap"]      # more cases than this on one page: compact rows instead of cards
    LIST_CAP = CFG["limits"]["list_cap"]     # longest plain list on a collection page; the rest are counted (page size stays sane)

    def capped_lis(self, lis, cap=None):
        """Join <li> items, keeping at most `cap` and saying how many more there are."""
        cap = cap or self.LIST_CAP
        return self.macro("record", "capped_lis", [Html(x) for x in lis[:cap]], len(lis) - cap if len(lis) > cap else 0)

    def facts_dl(self, facts):
        """A summary block: [(label, html)] as a definition list (empty values dropped)."""
        rows = [(k, v) for k, v in facts if v]
        return self.macro("record", "facts_dl", rows) if rows else ""

    def grouped_links(self, ids, cap=None, exclude=(), doc_label=None):
        """Record links grouped by kind (Cases, Witness reports, Explanations ...), each list capped.
        doc_label: heading for documents ('Other documents' on a document's own page, else 'Documents')."""
        cap = cap or self.CITED_CAP
        by = defaultdict(list)
        for x in dict.fromkeys(ids):
            if x in self.by_id and x not in exclude:
                by[self.by_id[x][0]].append(x)
        groups = []
        for t, lbl in self.CITED_GROUPS:
            if t == "document" and doc_label:
                lbl = doc_label
            lst = by.get(t)
            if not lst:
                continue
            if t == "report":
                lst.sort(key=lambda x: (self.date_key((self.by_id[x][1].get("observed") or {}).get("start")), x))
            items = [{"link": self.rec_link(x),
                      "verdicts": [self.verdict_html(v, "badge badge-verdict badge-sm")
                                   for v in (self.report_verdicts(x) if t == "report" else [])]} for x in lst[:cap]]
            groups.append({"label": lbl, "count": f"{len(lst):,}", "items": items,
                           "more": f"{len(lst) - cap:,}" if len(lst) > cap else ""})
        return self.render("partials/record_grouped_links.html", groups=groups) if groups else ""

    def provenance_html(self, did):
        """Where a document's original is held, where to read it (one button per online copy) and how the archive
        read it. The reader's 'case -> original scan' path."""
        r = self.by_id[did][1]
        av = r.get("availability") or {}
        held = []
        if r.get("holder"):
            held.append({"text": str(r["holder"]), "identifier": None, "note": None})
        archive_copy = False
        for loc in av.get("locations") or []:
            h = loc.get("holder") or ""
            if "not published" in h:
                archive_copy = True
                continue
            if not loc.get("url"):
                held.append({"text": h, "identifier": loc.get("identifier"), "note": loc.get("note")})
        items = r.get("items") or []
        btns = []
        for u, holder, form, pages in self.doc_links(did):
            sub = SEP.join(x for x in (form, f"{pages} pages" if pages and str(pages).isdigit() else pages) if x)
            btns.append({"url": u, "holder": holder or "the source", "sub": sub})
        st = av.get("status")
        # a single holder entry with no text, identifier or note is an empty row (dropped)
        empty_row = len(held) == 1 and not held[0]["text"] and not held[0].get("identifier") and not held[0].get("note")
        return self.render(
            "partials/record_provenance.html", btns=btns, held=held, show_held=bool(held) and not empty_row,
            pages=r.get("page_count") or r.get("pages") or "", items_text=plural(len(items), "item") if items else "",
            status_kind="ok" if st in ("verified", "verified_ocr") else "muted",
            status_label=AVAIL_LABEL.get(st, humanize(st or "not given")),
            read_in_full=av.get("depth") == "read_in_full",
            pages_read=no_model(av["pages_read"]) if av.get("pages_read") else None,
            access=self.ACCESS_LABEL.get(av["access"], humanize(av["access"])) if av.get("access") else "",
            archive_copy=archive_copy, notes=no_model(av["notes"]) if av.get("notes") else "")

    def record_summary(self, rid):
        """(facts, buttons, extra sections) for a record page, by type: the scannable block that opens the page.
        facts: [(label, html)]; buttons: [{href, text, rel}]; extra: HTML sections."""
        t, r = self.by_id[rid]
        facts, btns, extra = [], [], []
        events = self.member_of.get(rid, [])
        if events:
            facts.append(("Part of", self.macro("record", "part_of_list", [self.rec_link(e, n=70) for e in events[:CFG["limits"]["part_of"]]],
                                                max(0, len(events) - CFG["limits"]["part_of"]))))
        if t == "document":
            au = r.get("author")
            au = au.get("name") or (self.title_of(au["ref"]) if au.get("ref") in self.by_id else au.get("ref")) \
                if isinstance(au, dict) else au
            facts = [("Kind", humanize(r.get("kind") or "document")
                      + (f' ({humanize(r["medium"])})' if r.get("medium") else "")),
                     ("Author", au or ""), ("Date", human_date(r.get("date"))),
                     ("Published in", r.get("publication") or "")] + facts
            if r.get("part_of"):
                po = r["part_of"]
                facts.append(("Part of the work", self.macro(
                    "record", "part_of_work", humanize(po.get("unit") or "part"),
                    self.rec_link(po["document"]) if po.get("document") in self.by_id else "", self.nz(po.get("title")))))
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
                src = self.macro("record", "link_pages", self.rec_link(sr["document"]), sr.get("pages"))
            also = []
            for x in sr.get("also") or []:
                if x.get("ref") in self.by_id:
                    also.append(self.macro("record", "also_line", self.rec_link(x["ref"], n=80), x.get("item"), x.get("pages")))
            facts = [("When", self.report_when(r)),
                     ("Where", loc.get("as_written") or "" or self.macro("record", "muted", "Place not stated")),
                     ("Witnesses", SEP.join(x for x in ([plural(int(cnt_txt), "witness")] if cnt_txt.isdigit() else []) + kinds if x)
                      or self.macro("record", "muted", "Number and kind of witnesses not stated")),
                     ("What officials said", self.macro("record", "join", [self.verdict_html(v, href=self.rec_url(a))
                                                                        for a, v in verdicts], " "))] + facts
            facts.append(("Source", src))
            if also:
                facts.append(("Also in", self.macro("record", "join_br", also)))
            first = self.doc_links(sr.get("document")) if sr.get("document") else []
            if first and self.doc_status(sr["document"]) in ("verified", "verified_ocr"):
                btns.append({"href": first[0][0], "text": "Open the original document", "rel": True})
            dets = [d for d in r.get("details") or [] if isinstance(d, dict) and d.get("text")]
            if dets:
                extra.append(self.macro("record", "details_section", [
                    {"text": str(d["text"]),
                     "link": self.rec_link(d["ref"], n=60) if d.get("ref") in self.by_id else "",
                     "pages": str(d["pages"]) if d.get("pages") else ""} for d in dets]))
        elif t == "analysis":
            au = r.get("author") if isinstance(r.get("author"), dict) else {}
            facts = [("Who", self.author_name(r)),
                     ("Acting for", r["acting_for"] if isinstance(r.get("acting_for"), str) else
                      (r.get("acting_for") or {}).get("name", "") if r.get("acting_for") else ""),
                     ("Date", human_date(r.get("date")) or "Date not stated"),
                     ("Kind", self.kind_label.get(r.get("kind"), humanize(r.get("kind") or ""))),
                     ("About", self.macro("record", "join", [self.rec_link(x, n=80) for x in list(dict.fromkeys(r.get("about") or []))[:6]]))] + facts
            if r.get("evaluation_as_written"):
                facts.insert(0, ("Their words", self.macro("record", "q", r["evaluation_as_written"])))
            # an evaluation of one witness report: the report's page is the case page, linked first
            about_reps = [x for x in dict.fromkeys(r.get("about") or []) if self.by_id.get(x, ("",))[0] == "report"]
            if len(about_reps) == 1:
                lbl = "Open the case page" if self.is_bluebook_case(about_reps[0]) else "Open the witness report"
                btns.append({"href": self.rec_url(about_reps[0]),
                             "text": f"{lbl}: {self.short_title(about_reps[0], 70)}", "rel": False})
            if r.get("method"):
                facts.append(("Method", r["method"]))
            if r.get("limitations"):
                facts.append(("Limits", r["limitations"]))
            chips = []
            for tgt in dict.fromkeys(r.get("responds_to") or []):
                st = (r.get("response_stance") or {}).get(tgt)
                who = self.author_name(self.by_id[tgt][1]) if tgt in self.by_id else "an explanation not in this release"
                lbl = f"{STANCE_LABEL.get(st, 'Responds to')} {who}" if st != "revises" else f"Revises {who}"
                cls = {"agrees": " chip-agree", "disagrees": " chip-disagree", "partly_agrees": " chip-disagree"}.get(st, "")
                chip = (self.rec_url(tgt), cls, lbl) if tgt in self.by_id else (None, "", lbl)
                if chip not in chips:
                    chips.append(chip)
            if chips:
                facts.append(("Responds to", self.macro("record", "chips", chips)))
            pts = []
            for pt in r.get("points") or []:
                ev = []
                for e in pt.get("evidence") or []:
                    if e.get("ref"):
                        ev.append({"link": self.rec_link(e["ref"], n=80), "pages": e.get("pages")})
                bearing = pt.get("bearing")
                pts.append({"bearing": bearing,
                            "bearing_cls": "agree" if bearing == "supports" else "disagree" if bearing == "complicates" else "muted",
                            "bearing_label": {"supports": "Supports", "complicates": "Complicates",
                                              "neutral": "Neutral"}.get(bearing, ""),
                            "claim": self.nz(pt.get("claim")), "as_written": pt.get("as_written"),
                            "evidence": ev, "note": pt.get("note")})
            if pts:
                extra.append(self.macro("record", "points_section", f'What it argues ({plural(len(pts), "claim")})', pts))
            others = [a for x in r.get("about") or [] for a in self.analyses_about.get(x, []) if a != rid]
            if others:
                extra.append(self.macro("record", "other_explanations_section", [
                    {"link": self.rec_link(a), "author": self.author_name(self.by_id[a][1]),
                     "verdict": self.verdict_badge(a, small=True)}
                    for a in list(dict.fromkeys(others))[:self.CITED_CAP]]))
        elif t == "picture":
            cr = r.get("creator") or {}
            who = cr.get("name") if cr.get("type") == "organization" else \
                (self.rec_link(cr["ref"]) if cr.get("ref") in self.by_id else "")
            ctx = self.picture_ctx(r)
            facts = [("Kind", humanize(r.get("kind") or "picture")
                      + (f' ({humanize(r["provenance"])})' if r.get("provenance") else "")),
                     ("Made by", who or self.macro("record", "muted", "Not stated")),
                     ("Date", human_date(r.get("date")) or self.macro("record", "muted", "Not stated")),
                     ("Shown on", self.macro("record", "join", [self.rec_link(e, n=80) for e in r.get("events") or []
                                                                if e in self.by_id])),
                     ("From", self.macro("record", "link_pages", self.rec_link(r["document"]), r.get("page"))
                      if r.get("document") in self.by_id else (r.get("page") or "")),
                     ("Rights", self.macro("event", "rights_label", ctx["rights"], ctx["rights_href"])),
                     ("Why", (r.get("rights") or {}).get("statement") or ""),
                     ("Credit", ctx["credit"])] + facts
            if ctx["source_href"]:
                btns.append({"href": ctx["source_href"], "text": "Where the picture lives", "rel": True})
            if ctx["src"]:
                extra.append(self.macro("event", "figure", ctx, False))
        elif t == "person":
            ag = r.get("agency") if isinstance(r.get("agency"), dict) else {}
            facts = [("Role", r.get("role") or ""),
                     ("Worked for", ag.get("value") or "" if ag.get("status") == "known" else "")] + facts
        elif t == "context":
            site_ = (r.get("site") or {}).get("name")
            facts = [("Layer", humanize(r.get("layer") or "")), ("Place", site_ or ""),
                     ("Method", r.get("method") or "")] + facts
        if t in ("report",) and self.analyses_about.get(rid):
            extra.append(self.macro("record", "explanations_section", self.analyses_html(self.analyses_about[rid])))
        return facts, btns, extra

    def build_record(self, rid):
        t, r = self.by_id[rid]
        title = self.title_of(rid)
        lead = r.get("summary") or r.get("fact") or r.get("description") or r.get("caption") or ""
        notes = []
        if t == "picture":
            notes.append("A picture shows what was drawn or photographed. It does not say what anything in it was."
                         + ("" if self.picture_src(r) else " This one is in copyright or its rights are not settled, so"
                            " the archive links to it instead of keeping a copy."))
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
        facts, btns, extra = self.record_summary(rid)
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
        fields = {k: v for k, v in r.items() if k not in ("_path", "id", "record_type", "summary", "record_meta")}
        dl = "Other documents" if t == "document" else "Documents"
        cb = self.grouped_links(cited_ids, exclude=shown, doc_label=dl)
        co = self.grouped_links(cites_ids, exclude=shown | set(cited_ids), doc_label=dl)
        ctx = dict(
            type_word=self.type_word(rid), is_doc=(t == "document"), rec_title=title, rec_id=rid,
            verdict=verdict if verdict.strip() else "", facts=[(k, v) for k, v in facts if v], btns=btns,
            provenance=self.provenance_html(rid) if t == "document" else "",
            lead=self.nz(lead), notes=notes,
            in_collections=self.in_collections_html(rid),
            claims_topics=self.claims_topics_html(rid), extras=extra,
            cited_by={"heading": "Cited by" if t == "document" else "Mentioned in", "html": cb} if cb else None,
            cites={"heading": "Sources and records it cites" if t != "document" else "Records it points to",
                   "html": co} if co else None,
            fields=fields)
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
        self.page(self.rec_url(rid), title, lead or f"{TYPE_LABEL.get(t, t)}: {title}. The Xenograph archive.", "",
                  yaml_paths=[r["_path"]], ld=ld, search=self.search_info(rid),
                  crumbs=[("Home", "/"), ("Records", "/records/"), (crumb_mid, f"/records/#{t}"), (clip(title, 60), None) + (("cite",) if t == "document" else ())],
                  template="pages/record.html", page_ctx=ctx)

    def build_records_index(self):
        sections = []
        for t in ("report", "analysis", "document", "picture", "person", "context", "link", "source"):
            lst = self.recs.get(t) or []
            if not lst:
                continue
            sections.append({"type": t, "label": TYPE_PLURAL[t], "count": f"{len(lst):,}",
                             "links": [self.rec_link(r["id"]) for r in lst[:300]],
                             "more": len(lst) - 300 if len(lst) > 300 else 0})
        self.page("/records/", "Every record", "All Xenograph records by type, each with its citations.", "",
                  crumbs=[("Home", "/"), ("Data & API", "/data/"), ("Records", None)], sidebar=self.ai_box(),
                  template="pages/records.html", page_ctx={"total": f"{len(self.by_id):,}", "sections": sections})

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
        summary, listing = [], []
        for sec in sections:
            sr = [r for r in rows if r["section"] == sec["id"]]
            summary.append({"id": sec["id"], "label": sec["label"], "total": len(sr),
                            "counts": [sum(1 for r in sr if r["depth"] == k) for k, _l in XM.DEPTHS]})
            trs = []
            for r in sr:
                cited = [c for c in r["events"] + r["topics"] + r["claims"] + r["collections"] if c in self.by_id]
                trs.append({
                    "id": self.nz(r["id"]), "url": self.rec_url(r["id"]), "title": self.nz(r["title"]),
                    "under": "↳ " if r["under"] else "",
                    "part": self.nz(XM.part_note(r["part_of"])) if r["part_of"] else None,
                    "maker": self.nz(r["maker"]), "year": r["year"] or "n.d.", "medium_label": self.nz(r["medium_label"]),
                    "depth_label": r["depth_label"], "depth_kind": depth_kind.get(r["depth"], "muted"),
                    "cited": [{"href": self.rec_url(c), "text": TITLE_MONTH.sub("", self.title_of(c))} for c in cited],
                    "write_up": self.source_slug(r["write_up"]) if r["write_up"] else ""})
            listing.append({"id": sec["id"], "label": sec["label"], "count": len(sr), "rows": trs})
        lead = ("Every book, film, TV or radio broadcast, online video and podcast the archive has used, with how far "
                "each was read, watched or heard, and the events, topics and claims that cite it.")
        self.page("/media/", "Books and media", lead, "",
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Books and media",
                      "description": lead, "url": f"{self.base}/media/"},
                  crumbs=[("Home", "/"), ("Books & media", None)], sidebar=self.ai_box(),
                  extra_alt=[("application/json", "/data/media.json", "Books and media as JSON")],
                  template="pages/media.html",
                  page_ctx={"lead": lead, "recordings": recordings, "depth_labels": [lbl for _k, lbl in XM.DEPTHS],
                            "summary": summary, "sections": listing, "all_total": len(rows),
                            "all_counts": [sum(1 for r in rows if r["depth"] == k) for k, _l in XM.DEPTHS]})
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
        self.write("/data/media.json", json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "\n")

    def build_source_writeup(self, rel, rows):
        """A docs/sources/ write-up as a page under /media/sources/<file name>/."""
        with open(os.path.join(REPO, rel), encoding="utf-8") as fh:
            text = XM.SOURCE_MARK.sub("", fh.read())
        m = re.search(r"^#\s+(.+)$", text, re.M)
        title = m.group(1).strip() if m else rows[0]["title"]
        if m:
            text = text[:m.start()] + text[m.end():]
        works = [{"link": self.rec_link(r["id"], title=True), "depth_label": r["depth_label"],
                  "kind": "ok" if r["depth"] in ("read_in_full", "part_read_in_full", "pages_checked") else "muted"}
                 for r in rows]
        self.page(f"/media/sources/{self.source_slug(rel)}/", title, f"Write-up of {rows[0]['title']}.", "",
                  yaml_paths=[r["path"] for r in rows if r.get("path")], og_type="article",
                  ld=self.article_ld(title, f"/media/sources/{self.source_slug(rel)}/", rel,
                                     about=f"{self.base}{self.rec_url(rows[0]['id'])}"),
                  crumbs=[("Home", "/"), ("Books & media", "/media/"), (title, None)], sidebar=self.ai_box(rows[0]["id"]),
                  search=self.search_info(rows[0]["id"], "write-up"),
                  template="pages/source_writeup.html",
                  page_ctx={"heading": title, "works": works, "github_url": self.gh_blob(rel),
                            "text": Html(self.md(text, rel))})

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
        for fn in ("site.css", "search.js", "browse.js", "logo.svg"):   # logo.svg: the header logo, one shared file
            shutil.copyfile(os.path.join(HERE, fn), os.path.join(self.out, "assets", fn))
        # hosted pictures (public domain / open licence; the validator checks rights, size and checksum)
        for pic in self.recs.get("picture") or []:
            src = self.picture_src(pic)
            if src:
                os.makedirs(os.path.join(self.out, "assets", "pictures"), exist_ok=True)
                shutil.copyfile(os.path.join(REPO, *pic["file"]["path"].split("/")),
                                os.path.join(self.out, *src.strip("/").split("/")))
        domain = re.sub(r"^https?://", "", self.base).split("/")[0]
        OGI.draw(os.path.join(self.out, *OG_IMAGE.strip("/").split("/")), domain)

    def build_404(self):
        self.page("/404.html", "Page not found", "No page at this address.", "", template="pages/404.html",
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
        self.finish_search_index(self.start_search_index())

    def start_search_index(self):
        """Start Pagefind over the written pages (it runs on its own; check_site.py checks pages meanwhile).
        Returns the process for finish_search_index()."""
        try:
            import pagefind  # noqa: F401  (pip install "pagefind[extended]")
        except ImportError:
            raise SystemExit("Pagefind is not installed: pip install -r site/requirements.txt (or build with --no-search)")
        self.flush_writes()
        return subprocess.Popen([sys.executable, "-m", "pagefind", "--site", self.out, "--output-subdir", "pagefind",
                                 "--quiet"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                encoding="utf-8", errors="replace")

    @staticmethod
    def finish_search_index(proc):
        out, err = proc.communicate()
        if proc.returncode != 0:
            raise SystemExit(f"Pagefind failed:\n{out}\n{err}")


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
    ap.add_argument("--repo-url", default=DEFAULT_REPO_URL)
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
