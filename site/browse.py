"""Browse pages for the website: every witness report by year and by country, and the Project Blue Book hub.

Mixed into build_site.Site (class Site(BrowsePages)); build_site calls bind() first so the helpers it defines
(E, human_date, plural ...) are shared, not copied. Pages written here:

  /years/                      every year that has a report or a case, by decade
  /years/<yyyy>/               full cases, short entries, then every report dated that year (200 rows a page:
                               /years/<yyyy>/page-2/ ...); /data/years/<yyyy>.json drives the source and
                               "Unidentified only" filters in site/browse.js
  /countries/                  every country (and the seas, space and Antarctica groups) with reports or cases
  /countries/<slug>/           full cases, short entries, then every report placed there, by year (paged)
  /blue-book/                  the Project Blue Book hub: the Air Force's yearly counts (site/bluebook_years.yaml)
                               beside the cases the archive holds for each year (computed from the records)
  /blue-book/<yyyy>/           one year: totals, a sortable table of every case entry (paged; /unidentified/ has
                               the unidentified ones), a CSV of the year, the year's write-up section
  /records/<bluebook-id>/      a Blue Book light report is drawn as a case page (build_bluebook_case)

Countries come from each report's place as written (places.report_places); a report whose place names none is left
out of the country pages (and, when it belongs to a full case with one stated country, filed under that country).
Nothing here changes a record.
"""
from __future__ import annotations

import csv
import io
import json
import os
import re
from collections import Counter, defaultdict

import yaml

# Bound from build_site by bind(): shared helpers and constants.
E = human_date = plural = badge = clip = first_sentence = safe_id = _date_parts = None
TITLE_MONTH = DOT = SEP = PL = REPO = HERE = BLUEBOOK_COL = AVAIL_LABEL = None
_NAMES = ("E", "human_date", "plural", "badge", "clip", "first_sentence", "safe_id", "_date_parts", "TITLE_MONTH",
          "DOT", "SEP", "PL", "REPO", "HERE", "BLUEBOOK_COL", "AVAIL_LABEL")


def bind(ns):
    globals().update({k: ns[k] for k in _NAMES})


# Short names of the bodies of files a report comes from (the year and country tables' "Source" column).
SOURCE_SHORT = {"col-project-blue-book": "Project Blue Book", "col-brazil-arquivo-nacional-ovni": "Brazil, national archive",
                "col-geipan-case-archive": "GEIPAN (France)", "col-tna-mod-ufo-files": "MoD files (UK)",
                "col-fbi-vault-ufo": "FBI Vault", "col-nara-rg615": "NARA RG 615", "col-pursue": "PURSUE (US)",
                "col-uap-annual-reports": "US UAP reports"}
OTHER_SOURCE = "Other sources"
PRESS_SOURCE = "Press"
UNID = re.compile(r"unidentifi(?!ed flying)", re.I)
ROLL_DOC = re.compile(r"^doc-nara-t1206-roll-(\d+)$")
FILE_NO = re.compile(r"\bfile\s+(\d+[a-z]?)\b", re.I)
PDF_PAGE = re.compile(r"PDF p(?:p)?\.\s*(\d+)")
ROWS = 200          # rows per page of a long table


class BrowsePages:
    # ------------------------------------------------------------------ the report index (one row per report)
    def rep_index(self):
        """Every witness report as one browse row (dict), sorted by date. Built once."""
        if hasattr(self, "_rep_rows"):
            return self._rep_rows
        rows = []
        for r in self.recs["report"]:
            rows.append(self.rep_row(r))
        rows.sort(key=lambda x: (x["sort"], x["place"].lower(), x["id"]))
        self._rep_rows = rows
        self.rep_by_id = {x["id"]: x for x in rows}
        self.rep_sources = sorted({x["src"] for x in rows}, key=lambda s: (s in (OTHER_SOURCE, PRESS_SOURCE), s))
        return rows

    def rep_source(self, r):
        """Short name of the body of files a report comes from: its collection, else its source document's."""
        cols = list(self.collection_of.get(r["id"], []))
        doc = (r.get("source_ref") or {}).get("document")
        if not cols and doc:
            cols = list(self.collection_of.get(doc, []))
        if r.get("source") == "bluebook":
            cols = [BLUEBOOK_COL]
        if cols:
            c = cols[0]
            return SOURCE_SHORT.get(c) or clip(self.title_of(c) if c in self.by_id else c, 40), c
        if doc in self.by_id and "newspaper" in str(self.by_id[doc][1].get("kind") or ""):
            return PRESS_SOURCE, None
        return OTHER_SOURCE, None

    def rep_row(self, r):
        rid = r["id"]
        st = (r.get("observed") or {}).get("start")
        p = _date_parts(st)
        y = int(p[0]) if p and p[0].lstrip("-").isdigit() else None
        sort = "-".join([p[0]] + [f"{p[1]:02d}" if p[1] else "00"] + [f"{p[2]:02d}" if p[2] else "00"]) if p else "9999"
        loc = (r.get("location") or {}).get("as_written") or ""
        verdicts = self.report_verdicts(rid)
        aids = self.evaluations.get(rid, [])
        sr = r.get("source_ref") or {}
        file_no, roll, roll_doc, off_by_one = "", "", None, False
        for x in sr.get("also") or []:
            ref = x.get("ref") or ""
            m = ROLL_DOC.match(ref)
            if m:
                roll, roll_doc = int(m.group(1)), ref
            if not file_no and (m or ref.startswith("doc-nara-1976-t1206")):
                fm = FILE_NO.search(str(x.get("item") or ""))
                if fm:
                    file_no = fm.group(1)
            if "off by one" in str(x.get("note") or ""):
                off_by_one = True
        cases = [e for e in self.member_of.get(rid, []) if e in self.by_id
                 and not self.is_stub(self.by_id[e][1]) and not self.is_proceeding(self.by_id[e][1])]
        stubs = [e for e in self.member_of.get(rid, []) if e in self.by_id and self.is_stub(self.by_id[e][1])]
        countries = PL.countries(PL.report_places(loc, r.get("source")))
        if not countries:
            # no country in the place as written: file it with its full case when that case names one country
            evc = {c for e in cases for c in self.ev_countries.get(e, [])}
            if len(evc) == 1:
                countries = sorted(evc)
        src, src_col = self.rep_source(r)
        bb_year = y
        if r.get("source") == "bluebook" and y is None:
            m = re.match(r"^bluebook-(\d{4})-", rid)
            bb_year = int(m.group(1)) if m else None
        return {"id": rid, "y": y, "sort": sort, "date": self.report_when(r).split(",")[0] if p else "Date not given",
                "place": loc or "Place not given", "has_place": bool(loc), "url": self.rec_url(rid),
                "src": src, "col": src_col, "verdict": verdicts[0] if verdicts else "", "verdict_aid": aids[0] if aids else None,
                "unid": bool(verdicts and any(UNID.search(v) for v in verdicts)),
                "notcase": r.get("source") == "bluebook" and "not cases" in str(sr.get("pages") or ""),
                "case": cases[0] if cases else None, "stub": stubs[0] if stubs else None,
                "file": file_no, "roll": roll, "roll_doc": roll_doc, "off_by_one": off_by_one,
                "countries": countries, "bluebook": r.get("source") == "bluebook", "bb_year": bb_year}

    def col_report_count(self, col_id):
        """How many witness reports in the archive come from a collection's files."""
        if not hasattr(self, "_col_reps"):
            self._col_reps = Counter(r["col"] for r in self.rep_index() if r["col"])
        return self._col_reps.get(col_id, 0)

    # ------------------------------------------------------------------ table pieces
    def verdict_cell(self, row):
        if row["verdict"]:
            return self.verdict_html(row["verdict"], "badge badge-verdict badge-sm")
        if row["notcase"]:
            return '<span class="badge badge-muted badge-sm">Not a case</span>'
        return ""

    def row_html(self, row, cols):
        cells = []
        for c in cols:
            if c == "date":
                cells.append(f'<td class="when">{E(row["date"])}</td>')
            elif c == "place":
                cells.append(f'<th scope="row"><a href="{E(row["url"])}">{E(clip(row["place"], 80))}</a></th>')
            elif c == "src":
                cells.append(f'<td>{E(row["src"])}</td>')
            elif c == "verdict":
                cells.append(f'<td>{self.verdict_cell(row)}</td>')
            elif c == "file":
                cells.append(f'<td class="num">{E(row["file"])}</td>')
            elif c == "roll":
                cells.append(f'<td class="num">{E(row["roll"])}</td>')
            elif c == "case":
                cells.append(f'<td>{self.case_cell(row)}</td>')
        return "<tr>" + "".join(cells) + "</tr>"

    def case_cell(self, row):
        if row["case"]:
            return f'<a href="{self.rec_url(row["case"])}">{E(self.short_title(row["case"], 40))}</a>'
        return ""

    COL_HEAD = {"date": "Date", "place": "Place", "src": "Source", "verdict": "Official verdict",
                "file": "File no.", "roll": "Roll", "case": "Full case"}

    def table_html(self, rows, cols, year_heads=False, head=None, sortable=False):
        head = dict(self.COL_HEAD, **(head or {}))
        ths = "".join(f'<th scope="col" data-col="{c}">{E(head[c])}</th>' for c in cols)
        body, cur = [], object()
        for row in rows:
            if year_heads and row["y"] != cur:
                cur = row["y"]
                lbl = str(cur) if cur else "Date not given"
                body.append(f'<tr class="yr-row"><th scope="rowgroup" colspan="{len(cols)}">{E(lbl)}</th></tr>')
            body.append(self.row_html(row, cols))
        return (f'<div class="table-wrap"><table class="data rep-table"{" data-sortable" if sortable else ""}>'
                f'<thead><tr>{ths}</tr></thead><tbody data-rows>{"".join(body)}</tbody></table></div>')

    @staticmethod
    def page_path(base, k):
        return base if k == 1 else f"{base}page-{k}/"

    def pager_html(self, base, n, cur):
        if n <= 1:
            return ""
        items = []
        for k in range(1, n + 1):
            if k == cur:
                items.append(f'<li><span class="pg pg-cur" aria-current="page">{k}</span></li>')
            else:
                items.append(f'<li><a class="pg" href="{self.page_path(base, k)}">{k}</a></li>')
        prev = f'<a class="pg pg-step" href="{self.page_path(base, cur - 1)}">Previous</a>' if cur > 1 else ""
        nxt = f'<a class="pg pg-step" href="{self.page_path(base, cur + 1)}">Next</a>' if cur < n else ""
        return (f'<nav class="pager" aria-label="Pages of this list" data-static-pager>{prev}<ol>{"".join(items)}</ol>'
                f'{nxt}</nav>')

    def rows_json(self, rows, extra=None):
        """Compact JSON for browse.js: the column values of every row of a list (one array per row)."""
        srcs = sorted({r["src"] for r in rows})
        out = {"sources": srcs, "fields": ["sort", "date", "place", "url", "src", "verdict", "unid", "case_url",
                                           "case_title", "file", "roll", "notcase", "year"],
               "rows": [[r["sort"], r["date"], clip(r["place"], 80), r["url"], srcs.index(r["src"]), r["verdict"],
                         1 if r["unid"] else 0, self.rec_url(r["case"]) if r["case"] else "",
                         self.short_title(r["case"], 40) if r["case"] else "", r["file"], r["roll"],
                         1 if r["notcase"] else 0, r["y"] or ""] for r in rows]}
        out.update(extra or {})
        return json.dumps(out, ensure_ascii=False, separators=(",", ":"))

    def filter_bar(self, json_path, sources, unid=True, total=0):
        """Filters for browse.js (hidden until the script runs; the static pages work without it)."""
        opts = "".join(f'<option value="{E(s)}">{E(s)}</option>' for s in sources)
        src = (f'<label class="fb-item"><span>Source</span><select data-f-src><option value="">All sources</option>'
               f'{opts}</select></label>' if len(sources) > 1 else "")
        un = ('<label class="fb-item fb-chk"><input type="checkbox" data-f-unid> <span>Unidentified only</span></label>'
              if unid else "")
        return (f'<div class="filter-bar" data-browse="{E(json_path)}" hidden>{src}{un}'
                f'<p class="fb-count small muted" data-f-count role="status" aria-live="polite"></p></div>')

    def paged_list(self, base, rows, cols, render, year_heads=False, json_path=None, sortable=False, filters=True,
                   head=None, intro=""):
        """Write a long list of report rows as pages of ROWS: render(k, n, table_html, pager) -> (title, desc, body,
        crumbs) for page k of n. Returns the page each year starts on ({year: k})."""
        n = max(1, -(-len(rows) // ROWS))
        starts = {}
        for i, row in enumerate(rows):
            starts.setdefault(row["y"], i // ROWS + 1)
        for k in range(1, n + 1):
            chunk = rows[(k - 1) * ROWS: k * ROWS]
            pager = self.pager_html(base, n, k)
            fb = self.filter_bar(json_path, sorted({r["src"] for r in rows}), total=len(rows)) if json_path and filters else ""
            fb = fb.replace('<div class="filter-bar" ', f'<div class="filter-bar" data-page="{k - 1}" ', 1)
            tbl = (fb + (f'<p class="small muted rows-note">Rows {(k - 1) * ROWS + 1:,}–{(k - 1) * ROWS + len(chunk):,} of '
                         f'{len(rows):,}.</p>' if n > 1 else "") + intro
                   + self.table_html(chunk, cols, year_heads=year_heads, head=head, sortable=sortable) + pager
                   + (f'<nav class="pager pager-js" aria-label="Pages of this list" data-js-pager hidden></nav>' if json_path else ""))
            title, desc, body, crumbs = render(k, n, tbl)
            if json_path:
                body += '<script src="/assets/browse.js" defer></script>'
            self.page(self.page_path(base, k), title, desc, body, crumbs=crumbs,
                      ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": title,
                          "description": desc, "url": self.base + self.page_path(base, k)})
        return starts

    # ------------------------------------------------------------------ years
    def year_sets(self):
        if hasattr(self, "_years"):
            return self._years
        reps = defaultdict(list)
        for row in self.rep_index():
            if row["y"] is not None:
                reps[row["y"]].append(row)
        evs = defaultdict(list)
        for e in self.encounters:
            if self.ev_year.get(e["id"]):
                evs[self.ev_year[e["id"]]].append(e)
        self._years = (reps, evs, sorted(set(reps) | set(evs)))
        return self._years

    def year_summary(self, y):
        reps, evs, _ys = self.year_sets()
        full = sum(1 for e in evs.get(y, []) if not self.is_stub(e))
        bits = [plural(len(reps.get(y, [])), "report")]
        if full:
            bits.append(plural(full, "full case"))
        return ", ".join(bits)

    def year_tiles(self, years):
        return "".join(f'<li><a class="tile tile-sm" href="/years/{y}/"><strong>{y}</strong>'
                       f'<span>{E(self.year_summary(y))}</span></a></li>' for y in years)

    def decade_years_html(self, d):
        """The year links at the top of a decade page (/events/decades/<d>/)."""
        _r, _e, ys = self.year_sets()
        start = int(d[:-1])
        mine = [y for y in ys if start <= y < start + 10]
        if not mine:
            return ""
        return (f'<section class="block" id="years" aria-labelledby="years-h"><h2 id="years-h">Year by year</h2>'
                f'<p class="intro">Every witness report of each year, from every source, with the full cases.</p>'
                f'<ul class="tiles-light tiles-years">{self.year_tiles(mine)}</ul></section>')

    def build_years(self):
        reps, evs, ys = self.year_sets()
        by_dec = defaultdict(list)
        for y in ys:
            by_dec[self.decade(y)].append(y)
        secs = "".join(f'<h2 id="y{E(d)}">{E(d)}</h2><ul class="tiles-light tiles-years">{self.year_tiles(v)}</ul>'
                       for d, v in sorted(by_dec.items(), key=lambda kv: int(kv[0][:-1])))
        lead = (f"{plural(len(ys), 'year')} with witness reports or cases, from {ys[0]} to {ys[-1]}. Each year page "
                "lists its full cases, its short entries and every report dated that year, from every source.")
        jump = " ".join(f'<a class="az-l az-w" href="#y{E(d)}">{E(d)}</a>' for d in sorted(by_dec, key=lambda x: int(x[:-1])))
        body = (f'<p class="eyebrow">Cases by year</p><h1>Year by year</h1><p class="lead">{E(lead)}</p>'
                f'<p class="az-letters">{jump}</p>{secs}')
        self.page("/years/", "Year by year", lead, body, crumbs=[("Home", "/"), ("Cases", "/events/"), ("Years", None)],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Year by year",
                      "description": lead, "url": self.base + "/years/"})
        for i, y in enumerate(ys):
            self.build_year(y, ys[i - 1] if i else None, ys[i + 1] if i + 1 < len(ys) else None)

    def full_and_stub_html(self, evs, what):
        full = [e for e in evs if not self.is_stub(e)]
        stubs = [e for e in evs if self.is_stub(e)]
        out = (f'<section class="block" id="compiled" aria-labelledby="compiled-h"><h2 id="compiled-h">Full cases '
               f'({len(full):,})</h2>')
        if full:
            out += (self.compact_list(full) if len(full) > self.CARD_CAP else
                    f'<ul class="event-list">{"".join(self.event_card(e) for e in full)}</ul>')
        else:
            out += f'<p class="muted">No full cases {E(what)} yet.</p>'
        out += "</section>"
        if stubs:
            out += (f'<section class="block" id="stubs" aria-labelledby="stubs-h"><h2 id="stubs-h">Short entries, not '
                    f'yet researched ({len(stubs):,})</h2><p class="muted small">Cases other records mention that have '
                    f'not been researched yet.</p>{self.stub_table(stubs)}</section>')
        return out

    def build_year(self, y, prev, nxt):
        reps, evs, _ys = self.year_sets()
        rows = reps.get(y, [])
        eyl = sorted(evs.get(y, []), key=lambda e: (self.period_key(e), e["id"]))
        base = f"/years/{y}/"
        jpath = f"/data/years/{y}.json"
        if rows:
            self.write(jpath, self.rows_json(rows, {"year": y}) + "\n")
        src = Counter(r["src"] for r in rows)
        unid = sum(1 for r in rows if r["unid"])
        full = sum(1 for e in eyl if not self.is_stub(e))
        stats = [(f"{len(rows):,}", "witness reports"), (f"{full:,}", "full cases"),
                 (f"{len(eyl) - full:,}", "short entries"), (f"{unid:,}", "officially unidentified")]
        lead = (f"{plural(len(rows), 'witness report')} dated {y}, from every source in the archive, and "
                f"{plural(full, 'full case')}. "
                + ("By source: " + ", ".join(f"{s} {n:,}" for s, n in src.most_common()) + "." if src else ""))
        pn = ('<nav class="prev-next" aria-label="Other years">'
              + (f'<a class="pn" href="/years/{prev}/"><span class="small muted">Previous year</span><span class="pn-t">{prev}</span></a>' if prev else "<span></span>")
              + (f'<a class="pn pn-next" href="/years/{nxt}/"><span class="small muted">Next year</span><span class="pn-t">{nxt}</span></a>' if nxt else "")
              + "</nav>")
        bb = (f'<p class="btn-row"><a class="btn btn-ghost" href="/blue-book/{y}/">Project Blue Book, {y}</a></p>'
              if 1947 <= y <= 1969 else "")
        dec = self.decade(y)
        crumbs = [("Home", "/"), ("Cases", "/events/"), ("Years", "/years/"), (str(y), None)]

        def render(k, n, tbl):
            title = f"Cases and reports of {y}" + (f" (page {k})" if k > 1 else "")
            head = (f'<p class="eyebrow">Cases by year</p><h1>{y}</h1>')
            if k == 1:
                body = (head + f'<p class="lead">{E(lead)}</p>'
                        + '<dl class="stats stats-sm">' + "".join(f"<div><dt>{E(b)}</dt><dd>{a}</dd></div>" for a, b in stats)
                        + "</dl>" + bb
                        + self.full_and_stub_html(eyl, f"from {y}")
                        + f'<section class="block" id="reports" aria-labelledby="reports-h"><h2 id="reports-h">'
                          f'Every witness report of {y} ({len(rows):,})</h2>'
                        + ('<p class="intro">Each row is one report as its source gives it. The verdict, where there '
                           'is one, is the official evaluation, attributed to the office that made it.</p>' + tbl
                           if rows else '<p class="muted">No witness reports dated this year yet.</p>')
                        + "</section>" + pn)
            else:
                body = (head + f'<p class="lead">Every witness report of {y}, page {k} of {n}. '
                        f'<a href="{base}">Back to {y}: full cases and short entries</a>.</p>' + tbl + pn)
            cr = crumbs if k == 1 else crumbs[:-1] + [(str(y), base), (f"Page {k}", None)]
            return title, lead, body, cr

        self.paged_list(base, rows, ["date", "place", "src", "verdict", "case"], render,
                        json_path=jpath if rows else None)

    # ------------------------------------------------------------------ countries
    def country_sets(self):
        if hasattr(self, "_ctry"):
            return self._ctry
        reps = defaultdict(list)
        for row in self.rep_index():
            for c in row["countries"]:
                reps[c].append(row)
        evs = defaultdict(list)
        for e in self.encounters:
            for c in self.ev_countries[e["id"]]:
                evs[c].append(e)
        for c in set(reps) | set(evs):
            self.country_slug.setdefault(c, PL.slugify(c))
        order = sorted(set(reps) | set(evs), key=lambda c: (c in PL.GROUPS, -len(reps.get(c, [])),
                                                            -len(evs.get(c, [])), c))
        self._ctry = (reps, evs, order)
        return self._ctry

    def country_tile(self, c):
        reps, evs, _o = self.country_sets()
        full = sum(1 for e in evs.get(c, []) if not self.is_stub(e))
        bits = [plural(len(reps.get(c, [])), "report")] + ([plural(full, "full case")] if full else [])
        return (f'<li><a class="tile" href="/countries/{self.country_slug[c]}/"><strong>{E(c)}</strong>'
                f'<span>{E(", ".join(bits))}</span></a></li>')

    def build_countries(self):
        reps, evs, order = self.country_sets()
        unplaced = sum(1 for r in self.rep_index() if not r["countries"])
        lead = (f"{plural(len([c for c in order if c not in PL.GROUPS]), 'country')} and the seas, space and Antarctica, "
                "each with its full cases, short entries and every witness report placed there.")
        tiles = "".join(self.country_tile(c) for c in order if c not in PL.GROUPS)
        groups = "".join(self.country_tile(c) for c in order if c in PL.GROUPS)
        body = (f'<p class="eyebrow">Cases by country</p><h1>Countries</h1><p class="lead">{E(lead)}</p>'
                f'<p class="muted small">Read from each report\'s place as its source wrote it (and from each case\'s '
                f'stated region). {plural(unplaced, "report")} name no place that can be placed in a country '
                f'(an airway, an orbit, a farm with no town) and are not on these pages; they are on the year pages.</p>'
                f'<ul class="tiles-light">{tiles}</ul>'
                + (f'<h2 id="groups">Seas, space and Antarctica</h2><ul class="tiles-light">{groups}</ul>' if groups else ""))
        self.page("/countries/", "Countries", lead, body, crumbs=[("Home", "/"), ("Cases", "/events/"), ("Countries", None)],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Countries",
                      "description": lead, "url": self.base + "/countries/"})
        for c in order:
            self.build_country(c)

    def build_country(self, c):
        reps, evs, _o = self.country_sets()
        rows = sorted(reps.get(c, []), key=lambda r: (r["y"] is None, r["sort"], r["place"].lower(), r["id"]))
        eyl = sorted(evs.get(c, []), key=lambda e: (self.period_key(e), e["id"]))
        slug = self.country_slug[c]
        base = f"/countries/{slug}/"
        what = "at sea" if c == PL.SEA else "in space" if c == PL.SPACE else f"in {c}"
        full = sum(1 for e in eyl if not self.is_stub(e))
        yc = Counter(r["y"] for r in rows)
        lead = (f"{plural(full, 'full case')}, {plural(len(eyl) - full, 'short entry')} and "
                f"{plural(len(rows), 'witness report')} {what}"
                + (f", {min(y for y in yc if y)}–{max(y for y in yc if y)}" if any(yc) else "") + ".")
        n = max(1, -(-len(rows) // ROWS))
        starts = {}
        for i, row in enumerate(rows):
            starts.setdefault(row["y"], i // ROWS + 1)
        jump = " ".join(f'<a class="az-l az-w" href="{self.page_path(base, starts[y])}#y-{y}">{y}'
                        f'<span class="az-n">{yc[y]:,}</span></a>' for y in sorted(y for y in yc if y))
        eyebrow = "Cases by place" if c in PL.GROUPS else "Cases by country"
        crumbs = [("Home", "/"), ("Cases", "/events/"), ("Countries", "/countries/"), (c, None)]

        def render(k, n, tbl):
            title = (c if c in PL.GROUPS else f"Cases and reports in {c}") + (f" (page {k})" if k > 1 else "")
            # each page gets ids for the years that start on it, so the year links land on the right row
            tbl = self.year_anchor(tbl)
            years = (f'<section class="block" id="reports" aria-labelledby="reports-h"><h2 id="reports-h">'
                     f'Witness reports by year ({len(rows):,})</h2>'
                     + (f'<p class="az-letters year-jump">{jump}</p>' if len(yc) > 1 else "") + tbl + "</section>"
                     if rows else "")
            if k == 1:
                body = (f'<p class="eyebrow">{eyebrow}</p><h1>{E(c)}</h1><p class="lead">{E(lead)}</p>'
                        + self.full_and_stub_html(eyl, what) + years)
            else:
                body = (f'<p class="eyebrow">{eyebrow}</p><h1>{E(c)}</h1><p class="lead">Witness reports {E(what)}, '
                        f'page {k} of {n}. <a href="{base}">Back to the full cases and short entries</a>.</p>' + years)
            cr = crumbs if k == 1 else crumbs[:-1] + [(c, base), (f"Page {k}", None)]
            return title, lead, body, cr

        self.paged_list(base, rows, ["date", "place", "src", "verdict"], render, year_heads=True)

    @staticmethod
    def year_anchor(tbl):
        seen = set()

        def sub(m):
            y = m.group(1)
            if y in seen or not y.isdigit():
                return m.group(0)
            seen.add(y)
            return m.group(0).replace('<tr class="yr-row">', f'<tr class="yr-row" id="y-{y}">', 1)
        return re.sub(r'<tr class="yr-row"><th scope="rowgroup" colspan="\d+">([^<]+)</th></tr>', sub, tbl)

    # ------------------------------------------------------------------ Project Blue Book
    def bb_official(self):
        if not hasattr(self, "_bbo"):
            with open(os.path.join(HERE, "bluebook_years.yaml"), encoding="utf-8") as fh:
                d = yaml.safe_load(fh)
            yrs = {int(k): v for k, v in d["years"].items()}
            tot = d["total"]
            if sum(v["reported"] for v in yrs.values()) != tot["reported"] or \
                    sum(v["unidentified"] for v in yrs.values()) != tot["unidentified"]:
                raise SystemExit("site/bluebook_years.yaml: the years do not add up to the total")
            self._bbo = (d, yrs)
        return self._bbo

    def bb_rows(self):
        """Blue Book light reports by year (the listing's year), each year sorted by date then place."""
        if not hasattr(self, "_bbrows"):
            by = defaultdict(list)
            for row in self.rep_index():
                if row["bluebook"] and row["bb_year"]:
                    by[row["bb_year"]].append(row)
            self._bbrows = by
            self.bb_seq = {}
            for y, lst in by.items():
                for i, row in enumerate(lst):
                    self.bb_seq[row["id"]] = (lst[i - 1]["id"] if i else None, lst[i + 1]["id"] if i + 1 < len(lst) else None)
        return self._bbrows

    def bb_year_stats(self, y):
        rows = self.bb_rows().get(y, [])
        cases = [r for r in rows if not r["notcase"]]
        return {"all": len(rows), "cases": len(cases), "notcase": len(rows) - len(cases),
                "unid": sum(1 for r in cases if r["unid"]), "full": len(self.bb_full_cases(y))}

    def bb_full_cases(self, y):
        """Full cases from a Blue Book year: the collection's compiled events of that year and those holding one of
        the year's light reports."""
        out = set()
        col = self.by_id.get(BLUEBOOK_COL, (None, {}))[1]
        for e in (col.get("members") or {}).get("events") or []:
            if e in self.by_id and not self.is_stub(self.by_id[e][1]) and not self.is_proceeding(self.by_id[e][1]) \
                    and self.ev_year.get(e) == y:
                out.add(e)
        for r in self.bb_rows().get(y, []):
            if r["case"]:
                out.add(r["case"])
        return sorted(out, key=lambda e: (self.period_key(self.by_id[e][1]), e))

    def bb_pct(self, cases, official):
        if not official:
            return ""
        pct = 100 * cases / official
        return "under 1%" if 0 < pct < 1 else f"{round(pct):,}%"

    def bb_over_years(self):
        """Years whose listing holds more case entries than the Air Force's yearly count."""
        _d, yrs = self.bb_official()
        return [y for y in sorted(yrs) if self.bb_year_stats(y)["cases"] > yrs[y]["reported"]]

    def bb_added(self):
        """(years added, years being added): a year counts as added once the archive holds at least half of the Air
        Force's count for it (a year with a few entries only, from full cases, is still being added)."""
        _d, yrs = self.bb_official()
        done = [y for y in sorted(yrs) if self.bb_year_stats(y)["cases"] * 2 >= yrs[y]["reported"]]
        return done, [y for y in sorted(yrs) if y not in done]

    def bb_coverage_text(self):
        done, pending = self.bb_added()
        few = [y for y in pending if self.bb_year_stats(y)["cases"]]
        return (("for " + self.year_range_text(done) if done else "for no year yet")
                + (f"; {self.year_range_text(pending)} {'is' if len(pending) == 1 else 'are'} being added" if pending else "")
                + (f" (a few entries for {self.year_range_text(few)} come from full cases)" if few else ""))

    def bb_grid(self, cur=None):
        _d, yrs = self.bb_official()
        tiles = []
        for y in sorted(yrs):
            o = yrs[y]
            s = self.bb_year_stats(y)
            if s["cases"] * 2 >= o["reported"]:
                have = f'<span class="bb-have">{s["cases"]:,} in the archive ({self.bb_pct(s["cases"], o["reported"])})</span>'
            else:
                have = '<span class="bb-have bb-pending">being added' + (f' ({s["cases"]:,} so far)' if s["cases"] else "") + "</span>"
            here = ' aria-current="page"' if y == cur else ""
            tiles.append(f'<li><a class="tile bb-tile" href="/blue-book/{y}/"{here}><strong>{y}</strong>'
                         f'<span>{o["reported"]:,} cases, {o["unidentified"]:,} unidentified</span>{have}</a></li>')
        return f'<ul class="tiles-light bb-grid">{"".join(tiles)}</ul>'

    def build_bluebook(self):
        d, yrs = self.bb_official()
        tot = d["total"]
        in_cases = sum(self.bb_year_stats(y)["cases"] for y in yrs)
        col = self.by_id.get(BLUEBOOK_COL, (None, {}))[1]
        full = [e for e in (col.get("members") or {}).get("events") or [] if e in self.by_id
                and not self.is_stub(self.by_id[e][1]) and not self.is_proceeding(self.by_id[e][1])]
        full = sorted(set(full) | {e for y in yrs for e in self.bb_full_cases(y)},
                      key=lambda e: (self.period_key(self.by_id[e][1]), e))
        src_doc = d.get("source")
        src_link = self.rec_link(src_doc) if src_doc in self.by_id else "the Air Force's fact sheet"
        lead = ("The US Air Force's UFO case files from Projects Sign, Grudge and Blue Book, 1947 to 1969: "
                f"{tot['reported']:,} cases by its own count, {tot['unidentified']:,} of them left unidentified, held by "
                "the National Archives on 94 rolls of microfilm T1206.")
        cov = (f"The archive holds {in_cases:,} of the case entries ({self.bb_pct(in_cases, tot['reported'])} of the "
               f"Air Force's count), from Blue Book's own typed case listing, " + self.bb_coverage_text() + ".")
        stats = [(f"{tot['reported']:,}", "cases, by the Air Force's count"),
                 (f"{tot['unidentified']:,}", "left unidentified (official)"),
                 (f"{in_cases:,}", "case entries in the archive"), (f"{len(full):,}", "full cases from the files")]
        how = ("Each case entry is a light record: the date, place and observer category from the listing, and pointers "
               "to the listing page, to NARA's copy of it (with the Blue Book file number written in the margin) and to "
               "the microfilm roll that holds the case file. The Air Force's evaluation is kept beside it as the Air "
               "Force's own words, not as a finding of the archive. The case files themselves have mostly not been "
               "opened; a case that deserves more becomes a full case, built from every source found.")
        docs = [x for x in ("doc-usaf-bb-case-listing-1947-1958", "doc-usaf-bb-case-listing-1959-1965",
                            "doc-nara-1976-t1206-roll-1-index", src_doc) if x in self.by_id]
        body = (f'<p class="eyebrow">Government files</p><h1>Project Blue Book</h1><p class="lead">{E(lead)}</p>'
                + '<dl class="stats">' + "".join(f"<div><dt>{E(b)}</dt><dd>{a}</dd></div>" for a, b in stats) + "</dl>"
                + f'<p class="bb-cov">{E(cov)}</p>'
                + f'<section class="block" id="years" aria-labelledby="years-h"><h2 id="years-h">Year by year</h2>'
                  f'<p class="intro">Each tile: the Air Force\'s count for the year and its unidentified cases ({src_link}), '
                  f'then how many of the year\'s case entries the archive holds.</p>{self.bb_grid()}'
                + (f'<p class="small muted">For {self.year_range_text(self.bb_over_years())} the case listing has more '
                   f'entries than the Air Force\'s yearly count, so a share above 100% means the two do not count the '
                   f'same thing; each year\'s notes say what is known.</p>' if self.bb_over_years() else "")
                + '</section>'
                + f'<section class="block" id="how" aria-labelledby="how-h"><h2 id="how-h">How the case files are held here</h2>'
                  f'<p>{E(how)}</p>'
                  + ('<ul class="plain-list">' + "".join(
                      f"<li>{self.rec_link(x)} {badge(AVAIL_LABEL.get(self.doc_status(x), 'Status not given') +(', in part' if self.pages_read(x) else ''), 'ok' if self.doc_status(x) in ('verified', 'verified_ocr') else 'muted')}</li>"
                      for x in docs) + "</ul>" if docs else "")
                + f'<p class="btn-row"><a class="btn btn-ghost" href="{self.rec_url(BLUEBOOK_COL)}">The collection: releases, documents, open questions</a></p>'
                  if BLUEBOOK_COL in self.by_id else "")
        body += "</section>" if BLUEBOOK_COL in self.by_id else ""
        if full:
            body += (f'<section class="block" id="full-cases" aria-labelledby="fc-h"><h2 id="fc-h">Full cases from the '
                     f'Blue Book files ({len(full):,})</h2>{self.compact_list([self.by_id[e][1] for e in full])}</section>')
        self.page("/blue-book/", "Project Blue Book", lead, body,
                  crumbs=[("Home", "/"), ("Government files", "/government/"), ("Project Blue Book", None)],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Project Blue Book",
                      "description": lead, "url": self.base + "/blue-book/"})
        sections = self.bb_writeup_sections()
        ys = sorted(yrs)
        for i, y in enumerate(ys):
            self.build_bluebook_year(y, ys[i - 1] if i else None, ys[i + 1] if i + 1 < len(ys) else None,
                                     sections.get(y))

    @staticmethod
    def year_range_text(ys):
        """'1947-1960' for a run of years, '1947-1952, 1955' otherwise."""
        out, run = [], []
        for y in ys:
            if run and y != run[-1] + 1:
                out.append(run)
                run = []
            run.append(y)
        if run:
            out.append(run)
        return ", ".join(str(r[0]) if len(r) == 1 else f"{r[0]}–{r[-1]}" for r in out)

    def bb_writeup_sections(self):
        """'## <year>' sections of the collection's write-up (docs/collections/project-blue-book.md), as HTML."""
        col = self.by_id.get(BLUEBOOK_COL, (None, {}))[1] or {}
        wu = col.get("write_up")
        if not wu or not os.path.exists(os.path.join(REPO, wu)):
            return {}
        with open(os.path.join(REPO, wu), encoding="utf-8") as fh:
            text = fh.read()
        out = {}
        for m in re.finditer(r"^##\s+(\d{4})\s*\n(.*?)(?=^##\s|\Z)", text, re.S | re.M):
            out[int(m.group(1))] = self.md(m.group(2).strip(), wu)
        return out

    def bb_csv(self, y, rows):
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(["date", "place_as_written", "air_force_evaluation", "listed_as", "blue_book_file", "t1206_roll",
                    "record_id", "page", "full_case"])
        for r in rows:
            w.writerow([r["sort"].replace("-00", ""), r["place"] if r["has_place"] else "",
                        (r["verdict"].split(": ", 1)[1] if ": " in r["verdict"] else r["verdict"]),
                        "not a case" if r["notcase"] else "case", r["file"], r["roll"], r["id"],
                        self.base + r["url"], self.base + self.rec_url(r["case"]) if r["case"] else ""])
        self.write(f"/blue-book/{y}/blue-book-{y}.csv", buf.getvalue())

    def build_bluebook_year(self, y, prev, nxt, writeup):
        _d, yrs = self.bb_official()
        o = yrs[y]
        rows = self.bb_rows().get(y, [])
        s = self.bb_year_stats(y)
        base = f"/blue-book/{y}/"
        jpath = f"/data/blue-book/{y}.json"
        if rows:
            self.write(jpath, self.rows_json(rows, {"year": y}) + "\n")
            self.bb_csv(y, rows)
        full = self.bb_full_cases(y)
        pct = self.bb_pct(s["cases"], o["reported"])
        stats = [(f"{o['reported']:,}", "cases, Air Force count"),
                 (f"{s['cases']:,}" + (f" <small>({pct})</small>" if s["cases"] else ""), "case entries in the archive"),
                 (f"{o['unidentified']:,}", "unidentified, Air Force count"),
                 (f"{len(full):,}", "full cases from this year")]
        note = []
        if s["notcase"]:
            note.append(f"The listing also has {plural(s['notcase'], 'line')} of “additional reported sightings "
                        "(not cases)”; they are in the table, marked “Not a case”, and not in the counts.")
        if s["cases"]:
            note.append(f"{plural(s['unid'], 'case entry', 'case entries')} in the archive carry an evaluation typed "
                        f"“unidentified” (alone or beside another).")
        lead = (f"Project Blue Book's case entries for {y}, from the Air Force's own typed case listing: date, place, "
                f"the Air Force's evaluation as written, the Blue Book file number and the NARA microfilm roll.")
        crumbs = [("Home", "/"), ("Government files", "/government/"), ("Project Blue Book", "/blue-book/"), (str(y), None)]
        pn = ('<nav class="prev-next" aria-label="Other years">'
              + (f'<a class="pn" href="/blue-book/{prev}/"><span class="small muted">Previous year</span><span class="pn-t">{prev}</span></a>' if prev else "<span></span>")
              + (f'<a class="pn pn-next" href="/blue-book/{nxt}/"><span class="small muted">Next year</span><span class="pn-t">{nxt}</span></a>' if nxt else "")
              + "</nav>")
        foot = (f'<section class="block" id="all-years" aria-labelledby="all-years-h"><h2 id="all-years-h">Every year</h2>'
                f'{self.bb_grid(cur=y)}</section>{pn}')
        wu = (f'<details class="fold bb-writeup" id="writeup"><summary>Notes on the {y} listing</summary>'
              f'<div class="prose">{writeup}</div></details>' if writeup else "")
        tools = []
        if rows:
            tools.append(f'<a class="btn btn-ghost" href="/blue-book/{y}/blue-book-{y}.csv" download>Download {y} as CSV</a>')
        n_unid = sum(1 for r in rows if r["unid"])
        if n_unid:
            tools.append(f'<a class="btn btn-ghost" href="/blue-book/{y}/unidentified/" data-unid-link>Unidentified only ({n_unid:,})</a>')
        tools.append(f'<a class="btn btn-ghost" href="/years/{y}/">Every report of {y}, all sources</a>' if y in self.year_sets()[0] else "")
        tools_html = f'<p class="btn-row">{"".join(t for t in tools if t)}</p>'
        cols = ["date", "place", "verdict", "file", "roll", "case"]
        head = {"verdict": "Air Force verdict"}

        def render(k, n, tbl):
            title = f"Project Blue Book, {y}" + (f" (page {k})" if k > 1 else "")
            top = (f'<p class="eyebrow">Project Blue Book</p><h1>Blue Book, {y}</h1>')
            if k == 1:
                body = (top + f'<p class="lead">{E(lead)}</p>'
                        + '<dl class="stats stats-sm">' + "".join(f"<div><dt>{E(b)}</dt><dd>{a}</dd></div>" for a, b in stats) + "</dl>"
                        + "".join(f'<p class="small muted">{E(x)}</p>' for x in note) + tools_html
                        + (f'<section class="block" id="cases" aria-labelledby="cases-h"><h2 id="cases-h">Case entries '
                           f'({len(rows):,})</h2><p class="intro">Tap a column heading to sort. A file number read from '
                           f'NARA\'s margin may be off by one entry; each case page says how its number was read.</p>{tbl}</section>'
                           if rows else '<section class="block" id="cases"><h2>Case entries</h2><p class="note">This year\'s '
                           'entries are being added. The year grid below shows which years are in.</p></section>')
                        + (f'<section class="block" id="full-cases" aria-labelledby="fc-h"><h2 id="fc-h">Full cases from '
                           f'{y} ({len(full):,})</h2>{self.compact_list([self.by_id[e][1] for e in full])}</section>' if full else "")
                        + wu + foot)
            else:
                body = (top + f'<p class="lead">Case entries for {y}, page {k} of {n}. <a href="{base}">Back to the '
                        f'{y} summary</a>.</p>' + tbl + foot)
            cr = crumbs if k == 1 else crumbs[:-1] + [(str(y), base), (f"Page {k}", None)]
            return title, lead, body, cr

        self.paged_list(base, rows, cols, render, json_path=jpath if rows else None, sortable=True, head=head)
        unid = [r for r in rows if r["unid"]]
        if unid:
            ubody = (f'<p class="eyebrow">Project Blue Book</p><h1>Blue Book, {y}: unidentified</h1>'
                     f'<p class="lead">The {plural(len(unid), "case entry", "case entries")} of {y} whose Air Force '
                     f'evaluation, as typed in the listing, reads “unidentified” (alone or beside another '
                     f'evaluation). The Air Force\'s count for the year is {o["unidentified"]:,}.</p>'
                     f'<p class="btn-row"><a class="btn btn-ghost" href="{base}">Every case entry of {y}</a></p>'
                     + self.table_html(unid, cols, head=head, sortable=True) + foot)
            self.page(f"{base}unidentified/", f"Project Blue Book, {y}: unidentified",
                      f"Blue Book case entries of {y} evaluated unidentified by the Air Force.", ubody + '<script src="/assets/browse.js" defer></script>',
                      crumbs=crumbs[:-1] + [(str(y), base), ("Unidentified", None)])

    # ------------------------------------------------------------------ a Blue Book case page
    def is_bluebook_case(self, rid):
        t, r = self.by_id.get(rid, (None, {}))
        return t == "report" and r.get("source") == "bluebook"

    @staticmethod
    def pdf_page_url(url, pages):
        m = PDF_PAGE.search(str(pages or ""))
        if m and url.lower().split("#")[0].endswith(".pdf"):
            return f"{url.split('#')[0]}#page={m.group(1)}"
        return url

    def build_bluebook_case(self, rid):
        """A Blue Book light report drawn as a case page at its own address (/records/<id>/)."""
        t, r = self.by_id[rid]
        self.bb_rows()
        row = self.rep_by_id[rid]
        title = self.title_of(rid)
        sr = r.get("source_ref") or {}
        y = row["bb_year"]
        # verdicts: the Air Force's evaluation(s), linked to their explanation pages
        verdicts = [(a, self.verdict_of(self.by_id[a][1])) for a in self.evaluations.get(rid, [])]
        vline = " ".join(self.verdict_html(v, href=self.rec_url(a)) for a, v in verdicts if v)
        if not vline and row["notcase"]:
            vline = badge("Listed as an additional reported sighting, not a case: no Air Force evaluation", "muted")
        # observer column (a detail of the record)
        observer = ""
        for dt in r.get("details") or []:
            if isinstance(dt, dict) and str(dt.get("text") or "").startswith("Observer column"):
                observer = re.sub(r"^Observer column:\s*", "", dt["text"]).rstrip(".")
        facts = [("When", E(self.report_when(r))), ("Where", E(row["place"]) if row["has_place"] else '<span class="muted">Place not given</span>')]
        if observer:
            facts.append(("Observer", E(observer[:1].upper() + observer[1:])))
        typed = [self.by_id[a][1].get("evaluation_as_written") for a, v in verdicts if v]
        facts.append(("Air Force evaluation", ("As typed in the listing: " + ", ".join(f"<q>{E(x)}</q>" for x in typed)
                                               + f' <a class="small" href="{self.rec_url(verdicts[0][0])}">about this evaluation</a>')
                      if typed else '<span class="muted">None in the listing</span>'))
        if row["case"]:
            facts.append(("Full case", self.rec_link(row["case"])))
        elif row["stub"]:
            facts.append(("Short entry", self.rec_link(row["stub"]) + ' <span class="muted small">not yet researched</span>'))
        # the source box: where the case is held, and where the index line is
        src = []
        if row["file"]:
            src.append(("Blue Book file", f'<span class="ref-code">{E(row["file"])}</span>'))
        if row["roll_doc"] in self.by_id:
            rt = self.title_of(row["roll_doc"])
            rng = re.search(r"files\s+([\d\s–-]+\d)", rt)
            src.append(("Microfilm", f'NARA T1206, <a href="{self.rec_url(row["roll_doc"])}">roll {E(row["roll"])}</a>'
                        + (f' <span class="muted small">(files {E(rng.group(1))})</span>' if rng else "")))
        btns = []
        doc = sr.get("document")
        if doc in self.by_id:
            src.append(("Case listing", self.rec_link(doc) + (f' <span class="muted small">{E(sr["pages"])}</span>' if sr.get("pages") else "")))
            links = self.doc_links(doc)
            if links:
                btns.append(f'<a class="read-btn" href="{E(self.pdf_page_url(links[0][0], sr.get("pages")))}" rel="nofollow noopener">'
                            f'<strong>Open the listing page</strong><span>{E(SEP.join(x for x in (links[0][1].split(" (")[0], sr.get("pages") or "") if x))}</span></a>')
        others = []
        for x in sr.get("also") or []:
            ref = x.get("ref")
            if ref not in self.by_id or ref == row["roll_doc"]:
                continue
            bits = SEP.join(str(b) for b in (x.get("item"), x.get("pages")) if b)
            if ref.startswith("doc-nara-1976-t1206"):
                src.append(("NARA's copy", self.rec_link(ref, n=70) + (f' <span class="muted small">{E(bits)}</span>' if bits else "")))
                links = self.doc_links(ref)
                if links:
                    btns.append(f'<a class="read-btn" href="{E(self.pdf_page_url(links[0][0], x.get("pages")))}" rel="nofollow noopener">'
                                f'<strong>Open NARA\'s copy</strong><span>{E(SEP.join(b for b in ("with the file number", x.get("pages") or "") if b))}</span></a>')
            else:
                others.append(self.rec_link(ref, n=70) + (f' <span class="muted small">{E(bits)}</span>' if bits else ""))
        if others:
            src.append(("Also on", "<br>".join(others)))
        if row["roll_doc"] in self.by_id:
            links = self.doc_links(row["roll_doc"])
            if links:
                btns.append(f'<a class="read-btn" href="{E(links[0][0])}" rel="nofollow noopener"><strong>Browse microfilm '
                            f'roll {E(row["roll"])}</strong><span>{E(links[0][1].split(" (")[0])}'
                            f'{(SEP + "file " + E(row["file"])) if row["file"] else ""}</span></a>')
        # what was seen
        index_only = "index only" in str(sr.get("note") or "").lower() or str(r.get("summary") or "").startswith("Index-only")
        if index_only:
            seen = ('<p>Not described yet: the listing gives only date, place and verdict; the case file has not been '
                    'opened.</p>')
        else:
            seen = f'<p>{E(r.get("summary") or "")}</p>'
        dets = [dt for dt in r.get("details") or [] if isinstance(dt, dict) and dt.get("text")
                and not str(dt.get("text")).startswith("Observer column")]
        if dets:
            seen += '<ul class="plain-list">' + "".join(f"<li>{E(dt['text'])}</li>" for dt in dets) + "</ul>"
        # caveats
        cav = []
        if row["off_by_one"]:
            cav.append("The file number was read from the margin of NARA's copy of the listing and may be off by one "
                       "entry; it has not been checked against the case file.")
        st = (r.get("observed") or {}).get("start")
        if isinstance(st, dict) and st.get("origin") == "extracted":
            cav.append("Date, place and evaluation were read from a scan of the typed listing (OCR); a misread letter or "
                       "digit is possible.")
        if isinstance(st, dict) and st.get("precision") in ("month", "year"):
            cav.append("The listing gives no day for this entry; it is dated to its heading's " + st["precision"] + ".")
        if row["notcase"]:
            cav.append("The listing puts this line under “additional reported sightings (not cases)”: Blue Book "
                       "recorded it without opening a case.")
        if r.get("privacy", {}).get("names_removed"):
            cav.append("A private observer's name in the listing is left out.")
        # previous / next case of the year
        pv, nx = self.bb_seq.get(rid, (None, None))
        pn = ('<nav class="prev-next" aria-label="Other cases of the year">'
              + (f'<a class="pn" href="{self.rec_url(pv)}"><span class="small muted">Previous case</span><span class="pn-t">{E(self.short_title(pv, 60))}</span></a>' if pv else "<span></span>")
              + (f'<a class="pn pn-next" href="{self.rec_url(nx)}"><span class="small muted">Next case</span><span class="pn-t">{E(self.short_title(nx, 60))}</span></a>' if nx else "")
              + "</nav>")
        # collapsed details: other explanations, mentions, every field
        more = []
        others_ana = [a for a in self.analyses_about.get(rid, []) if a not in self.evaluations.get(rid, [])]
        if others_ana:
            more.append('<h3>Other explanations</h3>' + self.analyses_html(others_ana))
        cited_by = [c["from_id"] for c in self.cites_in.get(rid, []) if c["via"] == "cites" and c["from_id"] != rid]
        shown = {doc, row["roll_doc"], row["case"], row["stub"]} | {x.get("ref") for x in sr.get("also") or []} \
            | set(self.analyses_about.get(rid, []))
        cb = self.grouped_links(cited_by, exclude=shown)
        if cb:
            more.append('<h3>Mentioned in</h3>' + cb)
        fields = {k: v for k, v in r.items() if k not in ("_path", "id", "record_type", "summary", "record_meta")}
        more.append(f'<h3>Every recorded field</h3><div class="fields">{self.render_value(fields, self_id=rid)}</div>')
        year_btn = (f'<a class="btn btn-ghost" href="/blue-book/{y}/">Every Blue Book case of {y}</a>' if y else "")
        body = (f'<p class="eyebrow" data-pagefind-ignore>Project Blue Book case</p><h1 class="rec-h1">{E(title)}</h1>'
                + (f'<p class="verdict-line">{vline}</p>' if vline else "")
                + f'<div class="summary-block">{self.facts_dl(facts)}</div>'
                + '<section class="provenance bb-source" aria-labelledby="bbsrc-h"><h2 id="bbsrc-h">Where the case is</h2>'
                + (f'<div class="read-row">{"".join(btns)}</div>' if btns else "") + self.facts_dl(src) + "</section>"
                + f'<section class="block" id="seen" aria-labelledby="seen-h"><h2 id="seen-h">What was seen</h2>{seen}</section>'
                + (f'<section class="block" id="caveats" aria-labelledby="cav-h"><h2 id="cav-h">Caveats</h2><ul class="plain-list">'
                   + "".join(f"<li>{E(c)}</li>" for c in cav) + "</ul></section>" if cav else "")
                + self.in_collections_html(rid) + self.claims_topics_html(rid)
                + (f'<p class="btn-row">{year_btn}</p>' if year_btn else "") + pn
                + f'<details class="raw" id="fields" data-pagefind-ignore><summary>More about this record</summary>{"".join(more)}</details>')
        lead = r.get("summary") or ""
        ld = [{"@context": "https://schema.org", "@type": "CreativeWork", "name": title, "identifier": rid,
               "url": f"{self.base}{self.rec_url(rid)}", "genre": "Witness report", "version": self.release,
               "citation": f"xenograph:{rid}@{self.release}", "description": lead[:300],
               "isPartOf": {"@type": "Dataset", "name": "The Xenograph", "url": self.base + "/"}}]
        crumbs = [("Home", "/"), ("Project Blue Book", "/blue-book/")] + ([(str(y), f"/blue-book/{y}/")] if y else []) \
            + [(clip(title, 60), None)]
        info = self.search_info(rid)
        self.page(self.rec_url(rid), title, lead or f"Project Blue Book case: {title}.", body, yaml_paths=[r["_path"]],
                  ld=ld, search=info, crumbs=crumbs)
