#!/usr/bin/env python3
"""Build the website into a temporary folder and check it.

Checks:
  * every internal link (href/src, including #fragments) resolves to a generated file / element id
  * every HTML page has the "For AI agents" box, the llms.txt alternate link, a meta description
    and the AI-agent comment at the top of <body>
  * every HTML page has a canonical link and an og:url on the base URL (--base-url), and the two agree; no
    in-page link (<a>, <img>, <form>...) points at the base URL, so a copy served elsewhere still works
  * llms.txt, robots.txt, sitemap.xml, favicon.svg, the stylesheet, the collections index and one JSON file
    per event and per collection exist; every sitemap URL maps to a generated page
  * every collection page links to the events it lists, and each of those event pages links back
  * the topics and claims indexes exist, with a page and a JSON file per topic and per claim; a topic page links
    to its events and claims and each of those links back ("In topics" / "Claims citing this"); a claim page links
    to the events it relies on and each links back; claim pages say claims are recorded, not judged
  * the Books and media page (/media/) and data/media.json exist and list the same documents; the page links to
    every listed document's page and to each source write-up page (/media/sources/<slug>/), which exists; the main
    nav links to /media/
  * the hearings & briefings index exists; every event a proceeding discusses links back to it ("Discussed in");
    category pages list encounters only; stub pages say they are placeholders
  * no banned word (AGENTS.md section 2) in the page text. Source wording is exempt, as in validate.py:
    <q>, <cite> (document titles), <code>/<pre> (record IDs, raw JSON), <title>, scripts, record IDs and
    text in quotation marks
  * privacy: no person with public: false (or any minor) shows a name: their page heading is their
    label, they have no name field in the data, and every link to them reads as their label

  * navigation: every page has the header search box and the main navigation (build_site.NAV), every page but the
    home page has breadcrumbs from Home to itself; the top-level pages exist; /events/ lists every compiled event
    A to Z (and no stub there) and links every shown category; every encounter is on its decade page and on the page
    of each country it is in; each compiled event page has the sticky table of contents (summary, reports, timeline,
    conflicts, drift when it has drift, sources) and previous / next links by date
  * search: the Pagefind index (/pagefind/), assets/search.js and data/ids.json exist; the index holds exactly the
    pages marked for indexing, each with a search type; event, report, document, person, topic, claim and collection
    pages are indexed; the search page has every type filter and the year, country, event-depth and source-depth
    filters; data/ids.json lists every record ID, each pointing at an existing page
  * hidden categories (no compiled events): no page links to them, their pages are noindex and they are not in
    sitemap.xml or llms.txt; shown categories are linked from the home page

Usage: python site/check_site.py [--keep DIR | --checked-build DIR] [--base-url URL]   (exit 1 on any failure)
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
import tempfile
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_site  # noqa: E402

BANNED = [r"\bcraft\b", r"\bships?\b", r"\bvehicles?\b", r"\banti-?gravity\b", r"\bpropulsion\b", r"\bevasive\b",
          r"\bintelligent\w*", r"\bdebunk\w*", r"\bexplained away\b", r"\bhoax\w*", r"\bgenuine\b", r"\bcredible\b",
          r"\bcrackpot\w*"]
SKIP_TAGS = {"script", "style", "title", "pre", "code", "q", "cite"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
ID_TOKEN = re.compile(r"\b(?:ana|doc|ctx|lnk|evt|col|clm|top|rpt|bluebook|cf|oq|person|witness|group|anon)[-:][a-z0-9:.-]+")
QUOTED = re.compile(r'"[^"\n]*"|“[^”]*”|‘[^’]*’|(?<![\w])\'[^\'\n]*?\'(?![\w])')
NAME_FIELDS = {"display", "name", "full_name", "first_name", "last_name", "surname", "given_name", "aliases"}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.ids, self.text = [], set(), []
        self.skip = 0
        self.stack = []
        self.ai_box = False
        self.llms_alt = False
        self.meta_desc = False
        self.canonical = None
        self.og_url = None
        self.first_in_body = None   # first thing seen after <body>: ("comment", text) or ("tag", name)
        self.in_body = False
        self.h1 = None
        self._h1 = None
        self.anchors = []           # (href, text)
        self._a = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "body":
            self.in_body = True
        elif self.in_body and self.first_in_body is None:
            self.first_in_body = ("tag", tag)
        if "id" in a:
            self.ids.add(a["id"])
        for k in ("href", "src"):
            if a.get(k) and not (tag == "link" and a.get("rel") in ("preconnect",)):
                self.links.append((tag, a[k]))
        if "data-ai-box" in a:
            self.ai_box = True
        if tag == "link" and a.get("rel") == "alternate" and a.get("href") == "/llms.txt" and a.get("type") == "text/plain":
            self.llms_alt = True
        if tag == "meta" and a.get("name") == "description" and a.get("content"):
            self.meta_desc = True
        if tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href")
        if tag == "meta" and a.get("property") == "og:url":
            self.og_url = a.get("content")
        if tag == "h1":
            self._h1 = []
        if tag == "a":
            self._a = (a.get("href"), [])
        if tag in VOID:
            return
        self.stack.append(tag)
        if tag in SKIP_TAGS:
            self.skip += 1

    def handle_endtag(self, tag):
        if tag == "h1" and self._h1 is not None:
            self.h1 = " ".join("".join(self._h1).split())
            self._h1 = None
        if tag == "a" and self._a:
            self.anchors.append((self._a[0], " ".join("".join(self._a[1]).split())))
            self._a = None
        if tag in VOID:
            return
        while self.stack:
            t = self.stack.pop()
            if t in SKIP_TAGS:
                self.skip -= 1
            if t == tag:
                break
        self.text.append(" ")

    def handle_comment(self, data):
        if self.in_body and self.first_in_body is None:
            self.first_in_body = ("comment", data)

    def handle_data(self, data):
        if self.in_body and self.first_in_body is None and data.strip():
            self.first_in_body = ("text", data)
        if self._h1 is not None:
            self._h1.append(data)
        if self._a is not None:
            self._a[1].append(data)
        if not self.skip:
            self.text.append(data)


def target_file(out, page_rel, href):
    """Map an internal href to (file path, fragment) or None for external links."""
    parts = urlsplit(href)
    if parts.scheme or parts.netloc or href.startswith("//") or href.startswith("mailto:"):
        return None
    path = unquote(parts.path)
    if not path:   # same-page fragment
        return os.path.join(out, page_rel), parts.fragment
    if not path.startswith("/"):
        path = "/" + os.path.normpath(os.path.join(os.path.dirname("/" + page_rel.replace(os.sep, "/")), path)).replace(os.sep, "/").lstrip("/")
    rel = path.lstrip("/")
    if rel == "" or rel.endswith("/"):
        rel += "index.html"
    elif "." not in os.path.basename(rel):
        rel += "/index.html"
    return os.path.join(out, *rel.split("/")), parts.fragment


def check(out, site):
    errors = []
    pages = {}
    raw = {}
    for dirpath, _d, files in os.walk(out):
        if os.path.relpath(dirpath, out).split(os.sep)[0] == "pagefind":
            continue                       # Pagefind's own UI files are not site pages
        for fn in files:
            if fn.endswith(".html"):
                full = os.path.join(dirpath, fn)
                p = Page()
                with open(full, encoding="utf-8") as fh:
                    raw[os.path.relpath(full, out)] = txt = fh.read()
                p.feed(txt)
                pages[os.path.relpath(full, out)] = p
    if not pages:
        return ["no HTML pages were generated"]

    for rel, p in sorted(pages.items()):
        if not p.ai_box:
            errors.append(f"{rel}: no 'For AI agents' box")
        if not p.llms_alt:
            errors.append(f"{rel}: no <link rel=alternate type=text/plain href=/llms.txt>")
        if not p.meta_desc:
            errors.append(f"{rel}: no meta description")
        if not (p.first_in_body and p.first_in_body[0] == "comment" and "AI agents" in p.first_in_body[1]):
            errors.append(f"{rel}: <body> does not start with the comment for AI agents")
        if not p.h1:
            errors.append(f"{rel}: no <h1>")
        if not (p.canonical or "").startswith(site.base + "/"):
            errors.append(f"{rel}: canonical link {p.canonical!r} is not on {site.base}")
        elif p.og_url != p.canonical:
            errors.append(f"{rel}: og:url {p.og_url!r} differs from the canonical link {p.canonical!r}")
        for tag, href in p.links:
            if tag != "link" and href.startswith(site.base):
                errors.append(f"{rel}: <{tag}> link hard-codes the base URL ({href}); use a root-relative link")
        for tag, href in p.links:
            t = target_file(out, rel, href)
            if t is None:
                continue
            f, frag = t
            if not os.path.exists(f):
                errors.append(f"{rel}: broken link {href}")
                continue
            if frag:
                trel = os.path.relpath(f, out)
                if trel in pages and frag not in pages[trel].ids:
                    errors.append(f"{rel}: link {href} points at a missing #{frag}")
        text = ID_TOKEN.sub(" ", html.unescape("".join(p.text)))
        text = re.sub(r"https?://\S+", " ", text)
        text = QUOTED.sub(" ", " ".join(text.split()))
        for rx in BANNED:
            m = re.search(rx, text, re.I)
            if m:
                i = m.start()
                errors.append(f"{rel}: banned word '{m.group(0)}': ...{text[max(0, i - 60):i + 40]}...")

    for f in ("llms.txt", "robots.txt", "sitemap.xml", "favicon.svg", "404.html", os.path.join("assets", "site.css")):
        if not os.path.exists(os.path.join(out, f)):
            errors.append(f"missing {f}")
    llms = open(os.path.join(out, "llms.txt"), encoding="utf-8").read() if os.path.exists(os.path.join(out, "llms.txt")) else ""
    if "ground rules for AI readers" not in llms:
        errors.append("llms.txt does not start from AGENTS.md")
    if "Sitemap:" not in open(os.path.join(out, "robots.txt"), encoding="utf-8").read():
        errors.append("robots.txt has no Sitemap line")
    for loc in re.findall(r"<loc>([^<]+)</loc>", open(os.path.join(out, "sitemap.xml"), encoding="utf-8").read()):
        path = html.unescape(loc)[len(site.base):]
        f, _ = target_file(out, "index.html", path)
        if not os.path.exists(f):
            errors.append(f"sitemap URL has no page: {loc}")

    home_html = open(os.path.join(out, "index.html"), encoding="utf-8").read()
    m = re.search(r'id="events".*?</section>', home_html, re.S)
    home_events = m.group(0) if m else ""
    if os.path.join("stubs", "index.html") not in pages:
        errors.append("missing stubs/index.html (the stubs index)")
    for ev in site.events:
        slug = site.slug(ev["id"])
        jf = os.path.join(out, "data", "events", slug + ".json")
        if not os.path.exists(jf):
            errors.append(f"missing data/events/{slug}.json")
        else:
            with open(jf, encoding="utf-8") as fh:
                d = json.load(fh)
            if d.get("event", {}).get("id") != ev["id"]:
                errors.append(f"data/events/{slug}.json does not hold {ev['id']}")
        page = os.path.join(site.ev_base(ev), slug, "index.html")
        if page not in pages:
            errors.append(f"missing {page}")
            continue
        if site.is_stub(ev) and f'href="{site.rec_url(ev["id"])}"' in home_events:
            errors.append(f"index.html: stub {ev['id']} is listed among the compiled events")
        if site.is_stub(ev) and "placeholder" not in "".join(pages[page].text):
            errors.append(f"{page}: stub page does not say it is a placeholder")
        # proceedings: every event they discuss links back ("Discussed in"), and they link to it
        if site.is_proceeding(ev):
            for e in site.events_discussed(ev):
                if e not in site.by_id:
                    continue
                erel = os.path.join(site.ev_base(site.by_id[e][1]), site.slug(e), "index.html")
                if erel in pages and site.rec_url(ev["id"]) not in {h for h, _ in pages[erel].anchors}:
                    errors.append(f"{erel}: no 'Discussed in' link back to {ev['id']}")
                if not site.is_stub(ev) and site.rec_url(e) not in {h for h, _ in pages[page].anchors}:
                    errors.append(f"{page}: no link to discussed event {e}")
    if not os.path.exists(os.path.join(out, "proceedings", "index.html")):
        errors.append("missing proceedings/index.html")
    # encounters only on category pages and in the home page's events list
    for ev in site.proceedings:
        for c in site.categories:
            crel = os.path.join("categories", c["id"], "index.html")
            if crel in pages and site.rec_url(ev["id"]) in {h for h, _ in pages[crel].anchors}:
                errors.append(f"{crel}: lists proceeding {ev['id']} (category pages list encounters only)")

    if not os.path.exists(os.path.join(out, "collections", "index.html")):
        errors.append("missing collections/index.html")
    for col in site.collections:
        slug = site.col_slug(col["id"])
        jf = os.path.join(out, "data", "collections", slug + ".json")
        if not os.path.exists(jf):
            errors.append(f"missing data/collections/{slug}.json")
        else:
            with open(jf, encoding="utf-8") as fh:
                d = json.load(fh)
            if d.get("collection", {}).get("id") != col["id"]:
                errors.append(f"data/collections/{slug}.json does not hold {col['id']}")
        rel = os.path.join("collections", slug, "index.html")
        if rel not in pages:
            errors.append(f"missing {rel}")
            continue
        # cross-links: the collection page links to every event it lists, and each event page links back
        for e in (col.get("members") or {}).get("events") or []:
            erel = os.path.join("events", site.slug(e), "index.html")
            if erel in pages and site.rec_url(col["id"]) not in {h for h, _ in pages[erel].anchors}:
                errors.append(f"{erel}: no link back to collection {col['id']}")
            if site.rec_url(e) not in {h for h, _ in pages[rel].anchors}:
                errors.append(f"{rel}: no link to event {e}")

    # topics and claims: index pages, one page + JSON each, and links both ways with the events they name
    for kind, recs in (("topic", site.topics), ("claim", site.claims)):
        if not os.path.exists(os.path.join(out, f"{kind}s", "index.html")):
            errors.append(f"missing {kind}s/index.html")
        for r in recs:
            slug = site.pfx_slug(r["id"])
            jf = os.path.join(out, "data", f"{kind}s", slug + ".json")
            if not os.path.exists(jf):
                errors.append(f"missing data/{kind}s/{slug}.json")
            else:
                with open(jf, encoding="utf-8") as fh:
                    if json.load(fh).get(kind, {}).get("id") != r["id"]:
                        errors.append(f"data/{kind}s/{slug}.json does not hold {r['id']}")
            rel = os.path.join(f"{kind}s", slug, "index.html")
            if rel not in pages:
                errors.append(f"missing {rel}")
                continue
            named = (r.get("members") or {}).get("events") or [] if kind == "topic" else \
                [x for x in r.get("relies_on") or [] if site.by_id.get(x, ("",))[0] == "event"]
            if kind == "topic":
                named = named + ((r.get("members") or {}).get("claims") or [])
            for e in named:
                if e not in site.by_id:
                    continue
                erel = site.rec_url(e).strip("/").replace("/", os.sep) + os.sep + "index.html"
                if erel in pages and site.rec_url(r["id"]) not in {h for h, _ in pages[erel].anchors}:
                    errors.append(f"{erel}: no link back to {kind} {r['id']}")
                if site.rec_url(e) not in {h for h, _ in pages[rel].anchors}:
                    errors.append(f"{rel}: no link to {e}")
            if kind == "claim" and "not judged" not in "".join(pages[rel].text):
                errors.append(f"{rel}: claim page does not say claims are recorded, not judged")

    # books and media: the index, its JSON, a link to every listed document's page and to every source write-up
    _sections, mrows, _rec = site.media_rows()
    mrel = os.path.join("media", "index.html")
    if mrel not in pages:
        errors.append("missing media/index.html (the Books and media page)")
    else:
        mlinks = {h for h, _ in pages[mrel].anchors}
        for r in mrows:
            if site.rec_url(r["id"]) not in mlinks:
                errors.append(f"{mrel}: no link to {r['id']}")
            if r["write_up"]:
                wurl = f"/media/sources/{site.source_slug(r['write_up'])}/"
                if wurl not in mlinks:
                    errors.append(f"{mrel}: no link to the write-up of {r['id']} ({wurl})")
                if os.path.join("media", "sources", site.source_slug(r["write_up"]), "index.html") not in pages:
                    errors.append(f"missing write-up page {wurl}")
    if '<a href="/media/">' not in home_html:
        errors.append("index.html: no nav link to /media/")
    jf = os.path.join(out, "data", "media.json")
    if not os.path.exists(jf):
        errors.append("missing data/media.json")
    else:
        with open(jf, encoding="utf-8") as fh:
            items = json.load(fh).get("items") or []
        if sorted(i["id"] for i in items) != sorted(r["id"] for r in mrows):
            errors.append("data/media.json does not list the same documents as /media/")

    errors += check_nav_search(out, site, pages, raw)

    # privacy
    private ={r["id"]: r for r in site.recs["person"] if r.get("public") is not True or r.get("minor")}
    for pid, r in private.items():
        bad = NAME_FIELDS & set(r)
        if bad:
            errors.append(f"{pid}: private person has name field(s) {sorted(bad)}")
        label = r.get("label") or pid
        rel = os.path.join("records", build_site.safe_id(pid), "index.html")
        if rel not in pages:
            errors.append(f"{pid}: no record page")
        elif pages[rel].h1 != " ".join(label.split()):
            errors.append(f"{rel}: heading is {pages[rel].h1!r}, expected the label {label!r}")
        href = site.rec_url(pid)
        for prel, p in pages.items():
            for h, txt in p.anchors:
                if h == href and txt not in (pid, f"{pid} {' '.join(label.split())}"):
                    errors.append(f"{prel}: link to {pid} reads {txt!r} (expected its ID / label)")
    return errors


SEARCH_FORM = re.compile(r'<form class="search-form[^"]*" role="search" action="/search/" method="get">.*?name="q"', re.S)
CRUMBS = re.compile(r'<nav class="crumbs" aria-label="Breadcrumb"[^>]*><ol>(.*?)</ol></nav>', re.S)
MAIN_NAV = re.compile(r'<nav class="site-nav" id="site-nav" aria-label="Main"><ul>(.*?)</ul></nav>', re.S)


def rel_of(url):
    rel = url.lstrip("/")
    return os.path.join(*((rel + "index.html") if rel.endswith("/") or not rel else rel).split("/"))


def check_nav_search(out, site, pages, raw):
    """Header search box, main navigation and breadcrumbs on every page; the search index and page; the events
    hub; event-page table of contents, related links and previous/next; hidden categories never linked."""
    errors = []
    nav_hrefs = [h for _l, h, _p in build_site.NAV]
    for rel, txt in sorted(raw.items()):
        if not SEARCH_FORM.search(txt):
            errors.append(f"{rel}: no search box (form role=search action=/search/ with input q)")
        m = MAIN_NAV.search(txt)
        if not m:
            errors.append(f"{rel}: no main navigation")
        elif re.findall(r'href="([^"]+)"', m.group(1)) != nav_hrefs:
            errors.append(f"{rel}: main navigation differs from build_site.NAV")
        if rel in ("index.html",):
            continue
        c = CRUMBS.search(txt)
        if not c:
            errors.append(f"{rel}: no breadcrumbs")
        elif not c.group(1).startswith('<li><a href="/">Home</a></li>') or 'aria-current="page"' not in c.group(1):
            errors.append(f"{rel}: breadcrumbs do not run from Home to the current page")
        if "data-pagefind-body" in txt and 'data-pagefind-filter="type"' not in txt:
            errors.append(f"{rel}: indexed for search but has no search type")
    # search: the Pagefind index, the client script, the search page and its filters, the record-id index
    for f in (os.path.join("pagefind", "pagefind.js"), os.path.join("pagefind", "pagefind-entry.json"),
              os.path.join("assets", "search.js"), os.path.join("data", "ids.json")):
        if not os.path.exists(os.path.join(out, f)):
            errors.append(f"missing {f} (search)")
    indexed = sum(1 for t in raw.values() if "data-pagefind-body" in t)
    ef = os.path.join(out, "pagefind", "pagefind-entry.json")
    if os.path.exists(ef):
        with open(ef, encoding="utf-8") as fh:
            n = sum(v.get("page_count", 0) for v in json.load(fh).get("languages", {}).values())
        if n != indexed:
            errors.append(f"search index holds {n} pages; {indexed} pages are marked for indexing")
    for need in ("event", "report", "document", "person", "topic", "claim", "collection"):
        lst = site.recs.get(need) or []
        if lst and not any(f'<span data-pagefind-meta="rid">{html.escape(r["id"])}</span>' in raw.get(rel_of(site.rec_url(r["id"])), "")
                           for r in lst[:5]):
            errors.append(f"no {need} page is indexed for search")
    srel = os.path.join("search", "index.html")
    if srel not in raw:
        errors.append("missing search/index.html")
    else:
        for nm in ('name="type"', 'name="from"', 'name="to"', 'name="country"', 'name="event"', 'name="source"',
                   "data-search-results"):
            if nm not in raw[srel]:
                errors.append(f"search/index.html: no {nm} filter or results list")
        for t in build_site.SEARCH_TYPES:
            if f'value="{html.escape(t)}"' not in raw[srel]:
                errors.append(f"search/index.html: no type filter for {t}")
    idf = os.path.join(out, "data", "ids.json")
    if os.path.exists(idf):
        with open(idf, encoding="utf-8") as fh:
            ids = json.load(fh).get("ids") or {}
        if set(ids) != set(site.by_id):
            errors.append(f"data/ids.json lists {len(ids)} ids; the archive has {len(site.by_id)}")
        for rid, v in list(ids.items()):
            if not os.path.exists(os.path.join(out, rel_of(v[0]))):
                errors.append(f"data/ids.json: {rid} points at a missing page {v[0]}")
    # top-level pages and the events hub
    for u in ("/events/", "/government/", "/about/", "/data/", "/search/", "/media/", "/topics/", "/claims/",
              "/collections/", "/proceedings/", "/stubs/"):
        if rel_of(u) not in pages:
            errors.append(f"missing top-level page {u}")
    ev_idx = pages.get(rel_of("/events/"))
    if ev_idx:
        links = {h for h, _ in ev_idx.anchors}
        m = re.search(r'id="a-z".*?</section>', raw[rel_of("/events/")], re.S)
        az = m.group(0) if m else ""
        for e in site.full_encounters:
            if f'href="{site.rec_url(e["id"])}"' not in az:
                errors.append(f"events/index.html: compiled event {e['id']} missing from A to Z")
        for e in site.stub_encounters:
            if f'href="{site.rec_url(e["id"])}"' in az:
                errors.append(f"events/index.html: stub {e['id']} listed among compiled events (A to Z)")
        for c in site.visible_cats:
            if f"/categories/{c['id']}/" not in links:
                errors.append(f"events/index.html: no link to shown category {c['id']}")
        for e in site.encounters:
            y = site.ev_year.get(e["id"])
            if y:
                d = rel_of(f"/events/decades/{site.decade(y)}/")
                if d not in pages or site.rec_url(e["id"]) not in {h for h, _ in pages[d].anchors}:
                    errors.append(f"{d}: does not list {e['id']}")
            for c in site.ev_countries.get(e["id"], []):
                cr = rel_of(f"/events/countries/{site.country_slug[c]}/")
                if cr not in pages or site.rec_url(e["id"]) not in {h for h, _ in pages[cr].anchors}:
                    errors.append(f"{cr}: does not list {e['id']}")
    # event pages: sticky table of contents, related links, previous / next by date
    for e in site.full_encounters:
        rel = rel_of(site.rec_url(e["id"]))
        txt = raw.get(rel, "")
        m = re.search(r'<nav class="side-box toc-side"[^>]*data-toc>(.*?)</nav>', txt, re.S)
        if not m:
            errors.append(f"{rel}: no sticky table of contents")
            continue
        for sec in ("summary", "reports", "timeline", "conflicts", "sources") + (("drift",) if e.get("narrative_drift") else ()):
            if f'href="#{sec}"' not in m.group(1):
                errors.append(f"{rel}: table of contents has no #{sec}")
        prev, nxt = site.seq.get(e["id"], (None, None))
        for x, r_ in ((prev, "prev"), (nxt, "next")):
            if x and f'rel="{r_}" href="{site.rec_url(x)}"' not in txt:
                errors.append(f"{rel}: no {r_} link to {x}")
    # hidden categories: built, but no page links to them, noindex, not in the sitemap or llms.txt
    hidden = {f"/categories/{c['id']}/" for c in site.hidden_cats}
    if hidden:
        for rel, p in pages.items():
            for h, _t in p.anchors:
                if h in hidden:
                    errors.append(f"{rel}: links to hidden category {h} (no compiled events)")
        smap = open(os.path.join(out, "sitemap.xml"), encoding="utf-8").read()
        llms = open(os.path.join(out, "llms.txt"), encoding="utf-8").read()
        for h in hidden:
            r = rel_of(h)
            if r in raw and 'name="robots" content="noindex' not in raw[r]:
                errors.append(f"{r}: hidden category page is not noindex")
            if site.base + h in smap:
                errors.append(f"sitemap.xml lists hidden category {h}")
            if site.base + h in llms:
                errors.append(f"llms.txt lists hidden category {h}")
    for c in site.visible_cats:
        if f'href="/categories/{c["id"]}/"' not in raw.get("index.html", ""):
            errors.append(f"index.html: no link to shown category {c['id']}")
    llms = open(os.path.join(out, "llms.txt"), encoding="utf-8").read()
    for u in ("/search/", "/events/", "/media/", "/data/"):
        if site.base + u not in llms:
            errors.append(f"llms.txt does not mention {u}")
    return errors


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keep", help="build into this folder instead of a temporary one (kept afterwards)")
    ap.add_argument("--data", default=os.path.join(build_site.REPO, "data"),
                    help="data root to build from (e.g. docs/templates, to check the site scales to other data)")
    ap.add_argument("--base-url", default=build_site.DEFAULT_BASE_URL,
                    help="absolute URL to build for (default: the site builder's, https://xenograph.org)")
    ap.add_argument("--checked-build", help="check a site already built into this folder by build_site.py (same data "
                                            "and base URL) instead of building one")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="xenograph-site-") as tmp:
        out = os.path.abspath(a.checked_build or a.keep or os.path.join(tmp, "site"))
        site = build_site.Site(out, a.base_url, "https://github.com/connorhub-labs/Xenograph",
                               build_site.read_version(), os.path.abspath(a.data))
        if a.checked_build:
            n = len([1 for _d, _s, fs in os.walk(out) for f in fs if f.endswith(".html")])
        else:
            n = site.build()
        errors = check(out, site)
    for e in errors:
        print("FAIL", e)
    print(f"\n{n} pages checked; {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
