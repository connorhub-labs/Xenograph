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

Usage: python site/check_site.py [--keep DIR] [--base-url URL]   (exit 1 on any failure)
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
    for dirpath, _d, files in os.walk(out):
        for fn in files:
            if fn.endswith(".html"):
                full = os.path.join(dirpath, fn)
                p = Page()
                with open(full, encoding="utf-8") as fh:
                    p.feed(fh.read())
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
    if "stubs/index.html" not in pages:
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


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--keep", help="build into this folder instead of a temporary one (kept afterwards)")
    ap.add_argument("--data", default=os.path.join(build_site.REPO, "data"),
                    help="data root to build from (e.g. docs/templates, to check the site scales to other data)")
    ap.add_argument("--base-url", default=build_site.DEFAULT_BASE_URL,
                    help="absolute URL to build for (default: the site builder's, https://xenograph.org)")
    a = ap.parse_args()
    with tempfile.TemporaryDirectory(prefix="xenograph-site-") as tmp:
        out = os.path.abspath(a.keep) if a.keep else os.path.join(tmp, "site")
        site = build_site.Site(out, a.base_url, "https://github.com/connorhub-labs/Xenograph",
                               build_site.read_version(), os.path.abspath(a.data))
        n = site.build()
        errors = check(out, site)
    for e in errors:
        print("FAIL", e)
    print(f"\n{n} pages checked; {len(errors)} problems")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
