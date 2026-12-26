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
TITLE_MONTH = SEP = PL = REPO = HERE = BLUEBOOK_COL = AVAIL_LABEL = None
_NAMES = ("E", "human_date", "plural", "badge", "clip", "first_sentence", "safe_id", "_date_parts", "TITLE_MONTH",
          "SEP", "ROWS", "PL", "REPO", "HERE", "BLUEBOOK_COL", "AVAIL_LABEL")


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
ROWS = None         # rows per page of a long table (site_config.yaml limits.browse_rows; bound by bind())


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
    COL_HEAD = {"date": "Date", "place": "Place", "src": "Source", "verdict": "What officials said",
                "file": "File no.", "roll": "Roll", "case": "Full case"}

    def table_html(self, rows, cols, year_heads=False, head=None, sortable=False, anchor_years=False):
        return self.macro("browse", "rep_table", rows, cols, dict(self.COL_HEAD, **(head or {})), year_heads, sortable,
                          anchor_years)

    @staticmethod
    def page_path(base, k):
        return base if k == 1 else f"{base}page-{k}/"

    def pager_html(self, base, n, cur):
        if n <= 1:
            return ""
        return self.macro("browse", "pager", base, n, cur)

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

    def paged_list(self, base, rows, cols, render, year_heads=False, json_path=None, sortable=False, filters=True,
                   head=None, intro="", anchor_years=False):
        """Write a long list of report rows as pages of ROWS: render(k, n, tbl) -> (title, desc, template, ctx, crumbs)
        for page k of n (tbl is the list block: filters, table, pager). Returns the page each year starts on
        ({year: k})."""
        n = max(1, -(-len(rows) // ROWS))
        starts = {}
        for i, row in enumerate(rows):
            starts.setdefault(row["y"], i // ROWS + 1)
        sources = sorted({r["src"] for r in rows})
        for k in range(1, n + 1):
            chunk = rows[(k - 1) * ROWS: k * ROWS]
            tbl = self.render("partials/browse_list.html",
                              fb={"json_path": json_path, "sources": sources, "page": k - 1} if json_path and filters else None,
                              note={"first": f"{(k - 1) * ROWS + 1:,}", "last": f"{(k - 1) * ROWS + len(chunk):,}",
                                    "total": f"{len(rows):,}"} if n > 1 else None,
                              intro=intro, rows=chunk, cols=cols, head=dict(self.COL_HEAD, **(head or {})),
                              year_heads=year_heads, sortable=sortable, anchor_years=anchor_years,
                              pg={"base": base, "n": n, "cur": k} if n > 1 else None, js_pager=bool(json_path))
            title, desc, template, ctx, crumbs = render(k, n, tbl)
            self.page(self.page_path(base, k), title, desc, "", crumbs=crumbs,
                      ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": title,
                          "description": desc, "url": self.base + self.page_path(base, k)},
                      template=template, page_ctx=dict(ctx, tbl=tbl, browse_js=bool(json_path)))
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
        return self.macro("browse", "year_tiles", list(years))

    def decade_years_html(self, d):
        """The year links at the top of a decade page (/events/decades/<d>/)."""
        _r, _e, ys = self.year_sets()
        start = int(d[:-1])
        mine = [y for y in ys if start <= y < start + 10]
        if not mine:
            return ""
        return self.render("partials/browse_decade_years.html", years=mine)

    def build_years(self):
        reps, evs, ys = self.year_sets()
        by_dec = defaultdict(list)
        for y in ys:
            by_dec[self.decade(y)].append(y)
        decades = [{"label": d, "years": v} for d, v in sorted(by_dec.items(), key=lambda kv: int(kv[0][:-1]))]
        lead = (f"{plural(len(ys), 'year')} with witness reports or cases, from {ys[0]} to {ys[-1]}. Each year page "
                "lists its full cases, its short entries and every report dated that year, from every source.")
        self.page("/years/", "Year by year", lead, "", crumbs=[("Home", "/"), ("Cases", "/events/"), ("Years", None)],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Year by year",
                      "description": lead, "url": self.base + "/years/"},
                  template="pages/years.html", page_ctx={"lead": lead, "decades": decades})
        for i, y in enumerate(ys):
            self.build_year(y, ys[i - 1] if i else None, ys[i + 1] if i + 1 < len(ys) else None)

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
        full_evs = [e for e in eyl if not self.is_stub(e)]
        stub_evs = [e for e in eyl if self.is_stub(e)]
        full = len(full_evs)
        stats = [(f"{len(rows):,}", "witness reports"), (f"{full:,}", "full cases"),
                 (f"{len(eyl) - full:,}", "short entries"), (f"{unid:,}", "officially unidentified")]
        lead = (f"{plural(len(rows), 'witness report')} dated {y}, from every source in the archive, and "
                f"{plural(full, 'full case')}. "
                + ("By source: " + ", ".join(f"{s} {n:,}" for s, n in src.most_common()) + "." if src else ""))
        crumbs = [("Home", "/"), ("Cases", "/events/"), ("Years", "/years/"), (str(y), None)]

        def render(k, n, tbl):
            title = f"Cases and reports of {y}" + (f" (page {k})" if k > 1 else "")
            cr = crumbs if k == 1 else crumbs[:-1] + [(str(y), base), (f"Page {k}", None)]
            ctx = {"y": y, "k": k, "n": n, "base": base, "lead": lead, "prev": prev, "nxt": nxt,
                   "stat_items": [{"label": b, "value": a, "small": None} for a, b in stats],
                   "blue_book": 1947 <= y <= 1969, "full": full_evs, "stubs": stub_evs,
                   "has_rows": bool(rows), "n_rows": f"{len(rows):,}"}
            return title, lead, "pages/year.html", ctx, cr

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

    def country_tile_ctx(self, c):
        reps, evs, _o = self.country_sets()
        full = sum(1 for e in evs.get(c, []) if not self.is_stub(e))
        bits = [plural(len(reps.get(c, [])), "report")] + ([plural(full, "full case")] if full else [])
        return {"name": c, "slug": self.country_slug[c], "summary": ", ".join(bits)}

    def country_tile(self, c):
        t = self.country_tile_ctx(c)
        return self.macro("browse", "country_tile", t["name"], t["slug"], t["summary"])

    def build_countries(self):
        reps, evs, order = self.country_sets()
        unplaced = sum(1 for r in self.rep_index() if not r["countries"])
        lead = (f"{plural(len([c for c in order if c not in PL.GROUPS]), 'country')} and the seas, space and Antarctica, "
                "each with its full cases, short entries and every witness report placed there.")
        self.page("/countries/", "Countries", lead, "", crumbs=[("Home", "/"), ("Cases", "/events/"), ("Countries", None)],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Countries",
                      "description": lead, "url": self.base + "/countries/"},
                  template="pages/countries.html",
                  page_ctx={"lead": lead, "unplaced": plural(unplaced, "report"),
                            "tiles": [self.country_tile_ctx(c) for c in order if c not in PL.GROUPS],
                            "groups": [self.country_tile_ctx(c) for c in order if c in PL.GROUPS]})
        for c in order:
            self.build_country(c)

    def build_country(self, c):
        reps, evs, _o = self.country_sets()
        rows = sorted(reps.get(c, []), key=lambda r: (r["y"] is None, r["sort"], r["place"].lower(), r["id"]))
        eyl = sorted(evs.get(c, []), key=lambda e: (self.period_key(e), e["id"]))
        slug = self.country_slug[c]
        base = f"/countries/{slug}/"
        what = "at sea" if c == PL.SEA else "in space" if c == PL.SPACE else f"in {c}"
        full_evs = [e for e in eyl if not self.is_stub(e)]
        stub_evs = [e for e in eyl if self.is_stub(e)]
        full = len(full_evs)
        yc = Counter(r["y"] for r in rows)
        lead = (f"{plural(full, 'full case')}, {plural(len(eyl) - full, 'short entry')} and "
                f"{plural(len(rows), 'witness report')} {what}"
                + (f", {min(y for y in yc if y)}–{max(y for y in yc if y)}" if any(yc) else "") + ".")
        n = max(1, -(-len(rows) // ROWS))
        starts = {}
        for i, row in enumerate(rows):
            starts.setdefault(row["y"], i // ROWS + 1)
        jump = ([{"href": f"{self.page_path(base, starts[y])}#y-{y}", "y": y, "n": f"{yc[y]:,}"}
                 for y in sorted(y for y in yc if y)] if len(yc) > 1 else [])
        eyebrow = "Cases by place" if c in PL.GROUPS else "Cases by country"
        crumbs = [("Home", "/"), ("Cases", "/events/"), ("Countries", "/countries/"), (c, None)]

        def render(k, n, tbl):
            title = (c if c in PL.GROUPS else f"Cases and reports in {c}") + (f" (page {k})" if k > 1 else "")
            cr = crumbs if k == 1 else crumbs[:-1] + [(c, base), (f"Page {k}", None)]
            ctx = {"c": c, "k": k, "n": n, "base": base, "lead": lead, "what": what, "eyebrow": eyebrow,
                   "full": full_evs, "stubs": stub_evs, "has_rows": bool(rows), "n_rows": f"{len(rows):,}", "jump": jump}
            return title, lead, "pages/country.html", ctx, cr

        # each page gets ids for the years that start on it, so the year links land on the right row
        self.paged_list(base, rows, ["date", "place", "src", "verdict"], render, year_heads=True, anchor_years=True)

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
            pending = s["cases"] * 2 < o["reported"]
            tiles.append({"y": y, "reported": f'{o["reported"]:,}', "unid": f'{o["unidentified"]:,}', "pending": pending,
                          "so_far": f'{s["cases"]:,}' if pending and s["cases"] else "",
                          "cases": f'{s["cases"]:,}', "pct": self.bb_pct(s["cases"], o["reported"]),
                          "current": y == cur})
        return self.macro("browse", "bb_grid", tiles)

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
        has_col = BLUEBOOK_COL in self.by_id
        ctx = {"lead": lead, "cov": cov, "stat_items": [{"label": b, "value": a, "small": None} for a, b in stats],
               "src_link": self.rec_link(src_doc) if src_doc in self.by_id else None,
               "over_years": self.year_range_text(self.bb_over_years()) if self.bb_over_years() else "",
               "how": how, "has_col": has_col, "col_url": self.rec_url(BLUEBOOK_COL) if has_col else "",
               "docs": [{"link": self.rec_link(x),
                         "badge": badge(AVAIL_LABEL.get(self.doc_status(x), "Status not given")
                                        + (", in part" if self.pages_read(x) else ""),
                                        "ok" if self.doc_status(x) in ("verified", "verified_ocr") else "muted")}
                        for x in docs],
               "full": [self.by_id[e][1] for e in full], "n_full": f"{len(full):,}"}
        self.page("/blue-book/", "Project Blue Book", lead, "",
                  crumbs=[("Home", "/"), ("Government files", "/government/"), ("Project Blue Book", None)],
                  ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Project Blue Book",
                      "description": lead, "url": self.base + "/blue-book/"},
                  template="pages/bluebook.html", page_ctx=ctx)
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
        stat_items = [{"label": "cases, Air Force count", "value": f"{o['reported']:,}", "small": None},
                      {"label": "case entries in the archive", "value": f"{s['cases']:,}",
                       "small": pct if s["cases"] else None},
                      {"label": "unidentified, Air Force count", "value": f"{o['unidentified']:,}", "small": None},
                      {"label": "full cases from this year", "value": f"{len(full):,}", "small": None}]
        note = []
        if o["reported"] and s["cases"] > o["reported"]:
            note.append(f"The Air Force's case listing has more entries for {y} than its yearly count, so the share "
                        "is above 100%: the two do not count the same thing.")
        if s["notcase"]:
            note.append(f"The listing also has {plural(s['notcase'], 'line')} of “additional reported sightings "
                        "(not cases)”; they are in the table, marked “Not a case”, and not in the counts.")
        if s["cases"]:
            note.append(f"{plural(s['unid'], 'case entry', 'case entries')} in the archive carry an evaluation typed "
                        f"“unidentified” (alone or beside another).")
        lead = (f"Project Blue Book's case entries for {y}, from the Air Force's own typed case listing: date, place, "
                f"the Air Force's evaluation as written, the Blue Book file number and the NARA microfilm roll.")
        crumbs = [("Home", "/"), ("Government files", "/government/"), ("Project Blue Book", "/blue-book/"), (str(y), None)]
        n_unid = sum(1 for r in rows if r["unid"])
        cols = ["date", "place", "verdict", "file", "roll", "case"]
        head = {"verdict": "What the Air Force said"}

        def render(k, n, tbl):
            title = f"Project Blue Book, {y}" + (f" (page {k})" if k > 1 else "")
            cr = crumbs if k == 1 else crumbs[:-1] + [(str(y), base), (f"Page {k}", None)]
            ctx = {"y": y, "k": k, "n": n, "base": base, "lead": lead, "prev": prev, "nxt": nxt,
                   "stat_items": stat_items, "note": note, "has_rows": bool(rows), "n_rows": f"{len(rows):,}",
                   "n_unid": f"{n_unid:,}" if n_unid else "", "all_sources": y in self.year_sets()[0],
                   "full": [self.by_id[e][1] for e in full], "n_full": f"{len(full):,}", "writeup": writeup}
            return title, lead, "pages/bluebook_year.html", ctx, cr

        self.paged_list(base, rows, cols, render, json_path=jpath if rows else None, sortable=True, head=head)
        unid = [r for r in rows if r["unid"]]
        if unid:
            self.page(f"{base}unidentified/", f"Project Blue Book, {y}: unidentified",
                      f"Blue Book case entries of {y} evaluated unidentified by the Air Force.", "",
                      crumbs=crumbs[:-1] + [(str(y), base), ("Unidentified", None)],
                      template="pages/bluebook_unid.html",
                      page_ctx={"y": y, "base": base, "prev": prev, "nxt": nxt,
                                "count_text": plural(len(unid), "case entry", "case entries"),
                                "official_unid": f"{o['unidentified']:,}",
                                "tbl": self.table_html(unid, cols, head=head, sortable=True)})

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
        M = lambda name, *a: self.macro("browse", name, *a)
        t, r = self.by_id[rid]
        self.bb_rows()
        row = self.rep_by_id[rid]
        title = self.title_of(rid)
        sr = r.get("source_ref") or {}
        y = row["bb_year"]
        # verdicts: the Air Force's evaluation(s), linked to their explanation pages
        verdicts = [(a, self.verdict_of(self.by_id[a][1])) for a in self.evaluations.get(rid, [])]
        vline = self.macro("record", "join", [self.verdict_html(v, href=self.rec_url(a)) for a, v in verdicts if v], " ")
        if not vline.strip() and row["notcase"]:
            vline = badge("Listed as an additional reported sighting, not a case: no Air Force evaluation", "muted")
        # observer column (a detail of the record)
        observer = ""
        for dt in r.get("details") or []:
            if isinstance(dt, dict) and str(dt.get("text") or "").startswith("Observer column"):
                observer = re.sub(r"^Observer column:\s*", "", dt["text"]).rstrip(".")
        facts = [("When", self.report_when(r)), ("Where", row["place"] if row["has_place"] else M("muted", "Place not given"))]
        if observer:
            facts.append(("Observer", observer[:1].upper() + observer[1:]))
        typed = [self.by_id[a][1].get("evaluation_as_written") for a, v in verdicts if v]
        facts.append(("Air Force evaluation", M("bb_typed", ["" if x is None else str(x) for x in typed],
                                                self.rec_url(verdicts[0][0])) if typed else M("muted", "None in the listing")))
        if row["case"]:
            facts.append(("Full case", self.rec_link(row["case"])))
        elif row["stub"]:
            facts.append(("Short entry", M("bb_stub", self.rec_link(row["stub"]))))
        # the source box: where the case is held, and where the index line is
        src = []
        if row["file"]:
            src.append(("Blue Book file", M("ref_code", row["file"])))
        if row["roll_doc"] in self.by_id:
            rt = self.title_of(row["roll_doc"])
            rng = re.search(r"files\s+([\d\s–-]+\d)", rt)
            src.append(("Microfilm", M("bb_microfilm", self.rec_url(row["roll_doc"]), row["roll"], rng.group(1) if rng else "")))
        btns = []
        doc = sr.get("document")
        if doc in self.by_id:
            src.append(("Case listing", M("link_note", self.rec_link(doc), sr["pages"] if sr.get("pages") else "")))
            links = self.doc_links(doc)
            if links:
                btns.append(M("read_btn", self.pdf_page_url(links[0][0], sr.get("pages")), "Open the listing page",
                              SEP.join(x for x in (links[0][1].split(" (")[0], sr.get("pages") or "") if x)))
        others = []
        for x in sr.get("also") or []:
            ref = x.get("ref")
            if ref not in self.by_id or ref == row["roll_doc"]:
                continue
            bits = SEP.join(str(b) for b in (x.get("item"), x.get("pages")) if b)
            if ref.startswith("doc-nara-1976-t1206"):
                src.append(("NARA's copy", M("link_note", self.rec_link(ref, n=70), bits)))
                links = self.doc_links(ref)
                if links:
                    btns.append(M("read_btn", self.pdf_page_url(links[0][0], x.get("pages")), "Open NARA's copy",
                                  SEP.join(b for b in ("with the file number", x.get("pages") or "") if b)))
            else:
                others.append(M("link_note", self.rec_link(ref, n=70), bits))
        if others:
            src.append(("Also on", self.macro("record", "join_br", others)))
        if row["roll_doc"] in self.by_id:
            links = self.doc_links(row["roll_doc"])
            if links:
                btns.append(M("read_btn", links[0][0], f"Browse microfilm roll {E(row['roll'])}",
                              links[0][1].split(" (")[0] + ((SEP + "file " + str(row["file"])) if row["file"] else "")))
        # what was seen
        index_only = "index only" in str(sr.get("note") or "").lower() or str(r.get("summary") or "").startswith("Index-only")
        dets = [str(dt["text"]) for dt in r.get("details") or [] if isinstance(dt, dict) and dt.get("text")
                and not str(dt.get("text")).startswith("Observer column")]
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
        # collapsed details: other explanations, mentions, every field
        others_ana = [a for a in self.analyses_about.get(rid, []) if a not in self.evaluations.get(rid, [])]
        cited_by = [c["from_id"] for c in self.cites_in.get(rid, []) if c["via"] == "cites" and c["from_id"] != rid]
        shown = {doc, row["roll_doc"], row["case"], row["stub"]} | {x.get("ref") for x in sr.get("also") or []} \
            | set(self.analyses_about.get(rid, []))
        fields = {k: v for k, v in r.items() if k not in ("_path", "id", "record_type", "summary", "record_meta")}
        page_ctx = dict(title=title, vline=vline, facts=self.facts_dl(facts),
                           btns=btns, src_facts=self.facts_dl(src), index_only=index_only,
                           summary=r.get("summary") or "", dets=dets, cav=cav,
                           in_collections=self.in_collections_html(rid), claims_topics=self.claims_topics_html(rid),
                           year_btn=y or None,
                           pv={"url": self.rec_url(pv), "title": self.short_title(pv, 60)} if pv else None,
                           nx={"url": self.rec_url(nx), "title": self.short_title(nx, 60)} if nx else None,
                           has_others=bool(others_ana), others_html=self.analyses_html(others_ana) if others_ana else "",
                           cited_html=self.grouped_links(cited_by, exclude=shown),
                           fields_html=self.render_value(fields, self_id=rid))
        lead = r.get("summary") or ""
        ld = [{"@context": "https://schema.org", "@type": "CreativeWork", "name": title, "identifier": rid,
               "url": f"{self.base}{self.rec_url(rid)}", "genre": "Witness report", "version": self.release,
               "citation": f"xenograph:{rid}@{self.release}", "description": lead[:300],
               "isPartOf": {"@type": "Dataset", "name": "The Xenograph", "url": self.base + "/"}}]
        crumbs = [("Home", "/"), ("Project Blue Book", "/blue-book/")] + ([(str(y), f"/blue-book/{y}/")] if y else []) \
            + [(clip(title, 60), None)]
        info = self.search_info(rid)
        self.page(self.rec_url(rid), title, lead or f"Project Blue Book case: {title}.", "", yaml_paths=[r["_path"]],
                  ld=ld, search=info, crumbs=crumbs, template="pages/bluebook_case.html", page_ctx=page_ctx)
