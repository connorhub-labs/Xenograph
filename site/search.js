/* The Xenograph: search box, search page, mobile menu and table-of-contents highlight.
   Search runs in the browser on the static Pagefind index (/pagefind/), built with the site; no server.
   A full record ID typed in any search box still goes straight to the record (/data/ids.json), silently: results
   never show record IDs. Each result reads: type in words, title, date and place, a snippet that is not the title,
   and the official verdict badge where the record is an official evaluation (Pagefind meta set by build_site.py:
   type, date, place, verdict, snippet, year, source). */
(function () {
  "use strict";
  var doc = document;
  doc.documentElement.classList.add("js");

  var HUB = { "Full case": 1, "Short entry": 1, "Topic": 1, "Claim": 1, "File collection": 1, "Hearing or briefing": 1 };
  var ID_LIKE =/^[a-z]+[-:][a-z0-9:._-]*$/i;
  var pfPromise = null, idsPromise = null;

  function pagefind() {
    if (!pfPromise) {
      pfPromise = import("/pagefind/pagefind.js").then(function (pf) {
        return pf.options({ excerptLength: 26, ranking: { pageLength: 0.35, termSaturation: 1.6 } }).then(function () { pf.init(); return pf; });
      }).catch(function (e) { pfPromise = null; throw e; });   /* a failed load is retried on the next search */
    }
    return pfPromise;
  }
  function ids() {
    if (!idsPromise) {
      idsPromise = fetch("/data/ids.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (d) { return d.ids || {}; }).catch(function () { idsPromise = null; return {}; });
    }
    return idsPromise;
  }
  /* "Did you mean": a small list of the words in case, topic, claim and collection titles and places
     (/assets/search-words.json, most frequent first, written by build_site.py), loaded only when a search runs.
     A query word that is not in the list (nor the start of a word in it) is matched against it by edit distance.
     A word no page holds is searched as that spelling straight away (smartSearch); otherwise the spelling is offered. */
  var wordsPromise = null;
  function words() {
    if (!wordsPromise) {
      wordsPromise = fetch("/assets/search-words.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); })
        .then(function (d) {
          var list = (d.words || "").split(" "), set = {};
          list.forEach(function (w) { set[w] = 1; });
          return { list: list, set: set };
        }).catch(function () { wordsPromise = null; return { list: [], set: {} }; });
    }
    return wordsPromise;
  }
  /* optimal string alignment distance, giving up above max */
  function editDistance(a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    var prev2 = null, prev = [], cur, i, j;
    for (j = 0; j <= b.length; j++) prev[j] = j;
    for (i = 1; i <= a.length; i++) {
      cur = [i]; var best = i;
      for (j = 1; j <= b.length; j++) {
        var cost = a[i - 1] === b[j - 1] ? 0 : 1;
        var v = Math.min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost);
        if (prev2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, prev2[j - 2] + 1);
        cur[j] = v; if (v < best) best = v;
      }
      if (best > max) return max + 1;
      prev2 = prev; prev = cur;
    }
    return prev[b.length];
  }
  /* {text, parts: [{i, from, to}]} for a query with words that look misspelled (i: the word's place in it), or null */
  function suggestion(q) {
    var raw = norm(q).split(/\s+/).filter(Boolean);
    if (!raw.length || ID_LIKE.test(norm(q)) && /\d/.test(q)) return Promise.resolve(null);
    return words().then(function (W) {
      if (!W.list.length) return null;
      var parts = [];
      raw.forEach(function (orig, n) {
        var w = orig.toLowerCase().replace(/[^a-z\u00c0-\u024f'-]/g, "");
        if (w.length < 4 || W.set[w]) return;
        for (var k = 0; k < W.list.length; k++) { if (W.list[k].indexOf(w) === 0) return; }   /* 'saucer' of 'saucers' */
        var max = w.length >= 7 ? 2 : 1, best = null, bestD = max + 1;
        for (var i = 0; i < W.list.length && bestD > 0; i++) {
          var c = W.list[i];
          if (Math.abs(c.length - w.length) > max) continue;
          var d = editDistance(w, c, max);
          if (d < bestD) { bestD = d; best = c; }       /* the list is most frequent first: ties keep the commoner */
        }
        /* keep the reader's capital: Roswell */
        if (best) parts.push({ i: n, from: w, to: /^[A-Z]/.test(orig) ? best.charAt(0).toUpperCase() + best.slice(1) : best });
      });
      return parts.length ? { text: swapWords(q, parts), parts: parts } : null;
    });
  }
  function swapWords(q, parts) {
    var t = norm(q).split(/\s+/);
    parts.forEach(function (p) { t[p.i] = p.to; });
    return t.join(" ");
  }
  function fold(s) { return (s || "").normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase(); }
  /* does any page really hold this word? Pagefind falls back to shorter words ('rosewell' finds 'rose'), so a result
     alone says nothing: look for the word in the text of the best matches (a page that holds it ranks above those) */
  function inArchive(pf, w) {
    return pf.search(w).then(function (res) {
      return Promise.all(res.results.slice(0, 12).map(function (x) { return x.data(); }));
    }).then(function (data) {
      var f = fold(w);
      return data.some(function (d) { return fold((d.meta && d.meta.title) + " " + d.content).indexOf(f) >= 0; });
    }).catch(function () { return true; });
  }
  /* the search both boxes run: {res, used, dym}. Words that are in no page are read as their nearest known spelling
     (used: the query searched instead); a word that is in the archive is kept, with the other spelling offered (dym). */
  function smartSearch(pf, q, opts, exact) {
    var first = pf.search(q || null, opts || {});
    if (!q) return first.then(function (res) { return { res: res }; });
    return Promise.all([first, suggestion(q)]).then(function (x) {
      var res = x[0], s = x[1];
      if (!s || exact) return { res: res, dym: s && !exact ? s.text : null };
      return Promise.all(s.parts.map(function (p) { return inArchive(pf, p.from); })).then(function (found) {
        var absent = s.parts.filter(function (p, i) { return !found[i]; });
        if (!absent.length) return { res: res, dym: s.text };
        var used = swapWords(q, absent);
        return pf.search(used, opts || {}).then(function (r2) { return r2.results.length ? { res: r2, used: used } : { res: res, dym: s.text }; });
      });
    });
  }
  function dymNode(s, cls) {
    var p = el(cls === "li" ? "li" : "p", cls === "li" ? "pop-note dym" : "dym");
    p.appendChild(doc.createTextNode("Did you mean "));
    var a = el("a", null, s); a.href = "/search/?q=" + encodeURIComponent(s);
    p.appendChild(a); p.appendChild(doc.createTextNode("?"));
    return p;
  }
  /* "Showing results for Roswell": says plainly that the search was read as another spelling, with a way back */
  function usedNode(q, used, tag) {
    var p = el(tag, (tag === "li" ? "pop-note " : "") + "dym");
    p.appendChild(doc.createTextNode("Showing results for "));
    p.appendChild(el("strong", null, used));
    p.appendChild(doc.createTextNode(". "));
    var a = el("a", null, "Search for \u201c" + q + "\u201d instead"); a.href = "/search/?q=" + encodeURIComponent(q) + "&exact=1";
    p.appendChild(a);
    return p;
  }
  /* among the first results, whole cases, topics, claims and collections come before their parts (rank kept otherwise) */
  function hubsFirst(data, within) {
    var head = data.slice(0, within), tail = data.slice(within);
    head = head.map(function (d, i) { return [HUB[d.meta.type] ? 0 : 1, i, d]; })
      .sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }).map(function (x) { return x[2]; });
    return head.concat(tail);
  }
  function norm(q) { return (q || "").trim(); }
  /* exact id, also with ':' written as '-' (record page folders) and any case */
  function exactId(map, q) {
    q = norm(q);
    if (!q || !ID_LIKE.test(q)) return null;
    if (map[q]) return q;
    var lq = q.toLowerCase();
    for (var k in map) { if (k.toLowerCase() === lq || k.replace(/:/g, "-").toLowerCase() === lq) return k; }
    return null;
  }
  function prefixIds(map, q, n) {
    q = norm(q).toLowerCase();
    var out = [];
    if (q.length < 3 || !ID_LIKE.test(q)) return out;
    for (var k in map) {
      if (k.toLowerCase().indexOf(q) === 0) { out.push(k); if (out.length >= n) break; }
    }
    return out;
  }
  function el(tag, cls, text) {
    var e = doc.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function debounce(fn, ms) {
    var t; return function () { var a = arguments, s = this; clearTimeout(t); t = setTimeout(function () { fn.apply(s, a); }, ms); };
  }
  function plain(h) { var d = doc.createElement("div"); d.innerHTML = h || ""; return (d.textContent || "").replace(/\s+/g, " ").trim(); }
  function squash(s) { return (s || "").toLowerCase().replace(/[^a-z0-9]+/g, ""); }
  /* the snippet under a result: the matched excerpt unless it only repeats the title, else the page's summary */
  function snippetHtml(d) {
    var ex = d.excerpt || "", title = (d.meta && d.meta.title) || "";
    var t = squash(title), e = squash(plain(ex));
    var hasMark = ex.indexOf("<mark>") >= 0;
    var startsWithTitle = !e || (t && (e.indexOf(t) === 0 || t.indexOf(e) === 0));
    if (hasMark && !startsWithTitle) return ex;
    var sn = d.meta && d.meta.snippet;
    if (sn && squash(sn) !== t) { var x = el("span"); x.textContent = sn; return x.innerHTML; }
    return hasMark && e.length > t.length + 30 ? ex : "";
  }
  function resultItem(href, type, title, sub, excerptHtml, verdict) {
    var li = el("li", "result");
    var a = el("a", "result-link"); a.href = href;
    var top = el("span", "result-top");
    top.appendChild(el("span", "result-type", type || "Page"));
    if (verdict) top.appendChild(el("span", "badge badge-verdict badge-sm", verdict));
    a.appendChild(top);
    a.appendChild(el("span", "result-title", title));
    if (sub) a.appendChild(el("span", "result-sub", sub));
    if (excerptHtml) { var p = el("span", "result-excerpt"); p.innerHTML = excerptHtml; a.appendChild(p); }
    li.appendChild(a);
    return li;
  }
  function fromData(d) {
    return resultItem(d.url, d.meta.type, d.meta.title, subLine(d.meta), snippetHtml(d), d.meta.verdict);
  }
  function subLine(m) {
    var bits = [];
    if (m.date) bits.push(m.date); else if (m.year) bits.push(m.year);
    if (m.place && m.place !== m.title) bits.push(m.place);
    if (m.source) bits.push(m.source);
    return bits.join(" · ");
  }
  /* an ID typed by hand: one silent "go to" row (title and type only, never the ID itself) */
  function idItem(map, k, label) { return resultItem(map[k][0], label || map[k][2], map[k][1], "", ""); }

  /* ---------------------------------------------------------------- header and home search boxes */
  function setupBox(form) {
    var input = form.querySelector("[data-search-input]");
    if (!input) return;
    /* the results pop-up is made here (pages carry no empty box for it) */
    var pop = form.querySelector("[data-search-pop]");
    if (!pop) {
      pop = doc.createElement("div"); pop.className = "search-pop"; pop.setAttribute("data-search-pop", ""); pop.hidden = true;
      form.appendChild(pop);
    }
    var popId = input.id + "-pop";
    pop.id = popId;
    input.setAttribute("aria-controls", popId);
    input.setAttribute("aria-expanded", "false");
    input.setAttribute("aria-autocomplete", "list");
    var seq = 0;
    function close() { pop.hidden = true; input.setAttribute("aria-expanded", "false"); }
    function open() { pop.hidden = false; input.setAttribute("aria-expanded", "true"); }
    var run = debounce(function () {
      var q = norm(input.value), my = ++seq;
      if (q.length < 2) { close(); pop.textContent = ""; return; }
      Promise.all([ids(), pagefind().catch(function () { return null; })]).then(function (r) {
        var map = r[0], pf = r[1];
        var hit = exactId(map, q), pre = prefixIds(map, q, 5);
        var p = pf ? smartSearch(pf, q, null, !!hit || pre.length > 0).catch(function () { return {}; }) : Promise.resolve({});
        return p.then(function (found) {
          var res = found.res, dym = found.dym, used = found.used;
          var top = res ? Promise.all(res.results.slice(0, 14).map(function (x) { return x.data(); })) : Promise.resolve([]);
          return top.then(function (data) {
            if (my !== seq) return;
            /* among the best matches, hub pages (events, topics, claims...) come first, then the rest in rank order */
            data = hubsFirst(data, 14).slice(0, 6);
            pop.textContent = "";
            var ul = el("ul", "pop-list");
            ul.setAttribute("aria-label", "Search suggestions");
            if (used) ul.appendChild(usedNode(q, used, "li"));
            else if (dym) ul.appendChild(dymNode(dym, "li"));
            if (hit) ul.appendChild(idItem(map, hit, "Go to"));
            pre.forEach(function (k) { if (k !== hit) ul.appendChild(idItem(map, k)); });
            data.forEach(function (d) { ul.appendChild(fromData(d)); });
            if (!pf) ul.appendChild(el("li", "pop-note", "The search index is not available on this copy of the site."));
            else if (!data.length && !hit && !pre.length) ul.appendChild(el("li", "pop-note", "No matches."));
            pop.appendChild(ul);
            var all = el("a", "pop-all", res ? "All " + res.results.length + " results for “" + (used || q) + "”" : "Search page");
            all.href = "/search/?q=" + encodeURIComponent(q);
            pop.appendChild(all);
            open();
          });
        });
      });
    }, 140);
    input.addEventListener("input", run);
    input.addEventListener("focus", function () { pagefind().catch(function () {}); if (pop.childNodes.length && norm(input.value).length >= 2) open(); });
    form.addEventListener("keydown", function (e) {
      var links = Array.prototype.slice.call(pop.querySelectorAll("a"));
      var i = links.indexOf(doc.activeElement);
      if (e.key === "Escape") { close(); input.focus(); }
      else if (e.key === "ArrowDown" && !pop.hidden && links.length) { e.preventDefault(); (links[i + 1] || links[0]).focus(); }
      else if (e.key === "ArrowUp" && !pop.hidden && links.length) { e.preventDefault(); if (i <= 0) input.focus(); else links[i - 1].focus(); }
    });
    doc.addEventListener("click", function (e) { if (!form.contains(e.target)) close(); });
    form.addEventListener("submit", function (e) {
      var q = norm(input.value);
      e.preventDefault();
      ids().then(function (map) {
        var hit = exactId(map, q);
        location.href = hit ? map[hit][0] : "/search/?q=" + encodeURIComponent(q);
      });
    });
  }

  /* ---------------------------------------------------------------- search page */
  function setupPage() {
    var results = doc.querySelector("[data-search-results]");
    if (!results) return;
    var status = doc.querySelector("[data-search-status]");
    var more = doc.querySelector("[data-search-more]");
    var filters = doc.querySelector("[data-search-filters]");
    var input = doc.getElementById("page-q");
    var pageForm = input.form;
    var params = new URLSearchParams(location.search);
    input.value = params.get("q") || "";
    var fold = filters.querySelector("details");
    var filterN = filters.querySelector("[data-filter-n]");
    if (fold && window.matchMedia && matchMedia("(min-width: 961px)").matches) fold.open = true;
    params.getAll("type").forEach(function (t) {
      var c = filters.querySelector('input[name="type"][value="' + CSS.escape(t) + '"]'); if (c) c.checked = true;
    });
    ["from", "to", "country", "kind", "source", "sort"].forEach(function (k) { if (params.get(k) && filters.elements[k]) filters.elements[k].value = params.get(k); });
    if (params.get("event")) { var r = filters.querySelector('input[name="event"][value="' + CSS.escape(params.get("event")) + '"]'); if (r) r.checked = true; }

    var state = { list: [], shown: 0, seq: 0, exact: params.get("exact") === "1" };   /* exact: search the words as typed */
    function readFilters() {
      var f = {}, types = [];
      filters.querySelectorAll('input[name="type"]:checked').forEach(function (c) { types.push(c.value); });
      if (types.length) f.type = { any: types };
      var country = filters.elements.country.value, source = filters.elements.source.value;
      var ev = (filters.querySelector('input[name="event"]:checked') || {}).value;
      var kind = filters.elements.kind ? filters.elements.kind.value : "";
      if (country) f.country = country;
      if (kind) f.kind = kind;
      if (source) f.source = source;
      if (ev) f.event = ev;
      var from = parseInt(filters.elements.from.value, 10), to = parseInt(filters.elements.to.value, 10);
      if (from || to) {
        from = from || 1000; to = to || 2100;
        if (from > to) { var t = from; from = to; to = t; }
        var decs = [];
        for (var d = Math.floor(from / 10) * 10; d <= to; d += 10) decs.push(d + "s");
        f.decade = { any: decs };
      }
      return { filters: f, types: types, from: from, to: to, country: country, kind: kind, source: source, event: ev };
    }
    function syncUrl(q, r) {
      var p = new URLSearchParams();
      if (q) p.set("q", q);
      if (q && state.exact) p.set("exact", "1");
      r.types.forEach(function (t) { p.append("type", t); });
      if (filters.elements.from.value) p.set("from", filters.elements.from.value);
      if (filters.elements.to.value) p.set("to", filters.elements.to.value);
      if (r.country) p.set("country", r.country);
      if (r.kind) p.set("kind", r.kind);
      if (r.event) p.set("event", r.event);
      if (r.source) p.set("source", r.source);
      if (filters.elements.sort.value) p.set("sort", filters.elements.sort.value);
      history.replaceState(null, "", "/search/" + (p.toString() ? "?" + p.toString() : ""));
    }
    function countLabels(counts) {
      filters.querySelectorAll('input[name="type"]').forEach(function (c) {
        var n = counts && counts.type ? counts.type[c.value] || 0 : null;
        var s = c.parentNode.querySelector(".n");
        if (!s) { s = el("span", "n"); c.parentNode.appendChild(s); }
        s.textContent = n == null ? "" : " (" + n + ")";
      });
    }
    function showMore() {
      var my = state.seq, r = readFilters(), batch = [], need = 20, first = state.shown === 0;
      var take = function () {
        if (my !== state.seq) return;
        var slice = state.list.slice(state.shown, state.shown + 30);
        state.shown += slice.length;
        Promise.all(slice.map(function (x) { return x.data(); })).then(function (data) {
          if (my !== state.seq) return;
          data.forEach(function (d) {
            var y = parseInt(d.meta.year, 10);
            if ((r.from || r.to) && !(y >= r.from && y <= r.to)) return;
            batch.push(d);
          });
          if (batch.length < need && state.shown < state.list.length) return take();
          if (first && !filters.elements.sort.value) batch = hubsFirst(batch, 10);
          batch.forEach(function (d) { results.appendChild(fromData(d)); });
          more.hidden = state.shown >= state.list.length;
          if (!results.children.length) {
            status.textContent = (r.from || r.to) ? "Nothing found in that year range. Widen the years or clear the filters." :
              "Nothing found.";
          }
        });
      };
      take();
    }
    var dymBox = doc.querySelector("[data-search-dym]");
    var run = debounce(function () {
      var q = norm(input.value), r = readFilters(), my = ++state.seq;
      syncUrl(q, r);
      results.textContent = ""; more.hidden = true;
      if (dymBox) { dymBox.textContent = ""; dymBox.hidden = true; }
      var nf = Object.keys(r.filters).length;
      var hasFilter = nf > 0;
      if (filterN) filterN.textContent = nf ? "(" + nf + " on)" : "";
      if (!q && !hasFilter) { status.textContent = "Type a case, a place, a year or a name, or choose a filter."; countLabels(null); return; }
      status.textContent = "Searching…";
      Promise.all([ids(), pagefind()]).then(function (x) {
        var map = x[0], pf = x[1];
        var hit = exactId(map, q);
        var opts = { filters: r.filters };
        var sort = filters.elements.sort.value;
        if (sort) opts.sort = { year: sort };
        return smartSearch(pf, q, opts, state.exact || !!hit).then(function (found) {
          if (my !== state.seq) return;
          var res = found.res;
          state.list = res.results; state.shown = 0;
          countLabels(res.filters);
          var n = res.results.length;
          if (dymBox && (found.used || found.dym)) {
            dymBox.appendChild(found.used ? usedNode(q, found.used, "p") : dymNode(found.dym)); dymBox.hidden = false;
          }
          if (hit) results.appendChild(idItem(map, hit, "Go to"));
          prefixIds(map, q, 5).forEach(function (k) { if (k !== hit) results.appendChild(idItem(map, k)); });
          if (!n) {
            status.textContent = "";
            status.appendChild(doc.createTextNode("Nothing found" + (q ? " for “" + q + "”" : "") +
              (hasFilter ? " with these filters. Clear a filter, " : ". Try another spelling or fewer words, ") + "or "));
            var b = el("a", null, "browse the cases"); b.href = "/events/";
            status.appendChild(b); status.appendChild(doc.createTextNode("."));
            more.hidden = true;
            return;
          }
          status.textContent = n + " result" + (n === 1 ? "" : "s") + (q ? " for “" + (found.used || q) + "”" : "") +
            ((r.from || r.to) ? " (year range applied as results load)" : "");
          showMore();
        });
      }).catch(function () {
        status.textContent = "The search index could not be loaded. Browse the cases or every record instead.";
      });
    }, 120);
    input.addEventListener("input", function () { state.exact = false; run(); });
    filters.addEventListener("input", run);
    filters.addEventListener("change", run);
    filters.addEventListener("reset", function () { setTimeout(run, 0); });
    more.addEventListener("click", showMore);
    pageForm.addEventListener("submit", function (e) {
      e.preventDefault();
      ids().then(function (map) { var hit = exactId(map, input.value); if (hit) location.href = map[hit][0]; else run(); });
    });
    var q0 = norm(input.value);
    ids().then(function (map) {
      var hit = exactId(map, q0);
      if (hit && params.get("go") !== "0" && !params.getAll("type").length) { location.replace(map[hit][0]); return; }
      run();
    });
  }

  /* ---------------------------------------------------------------- mobile menu */
  function setupMenu() {
    var btn = doc.querySelector(".nav-toggle"), nav = doc.getElementById("site-nav");
    if (!btn || !nav) return;
    btn.hidden = false;
    btn.addEventListener("click", function () {
      var openNow = btn.getAttribute("aria-expanded") !== "true";
      btn.setAttribute("aria-expanded", String(openNow));
      nav.classList.toggle("open", openNow);
    });
    doc.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && nav.classList.contains("open")) { nav.classList.remove("open"); btn.setAttribute("aria-expanded", "false"); btn.focus(); }
    });
  }

  /* ---------------------------------------------------------------- table of contents: mark the section in view */
  function setupToc() {
    var toc = doc.querySelector("[data-toc]");
    if (!toc || !("IntersectionObserver" in window)) return;
    var links = {};
    toc.querySelectorAll('a[href^="#"]').forEach(function (a) { links[a.getAttribute("href").slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting && links[en.target.id]) {
          for (var k in links) links[k].removeAttribute("aria-current");
          links[en.target.id].setAttribute("aria-current", "location");
        }
      });
    }, { rootMargin: "0px 0px -70% 0px" });
    Object.keys(links).forEach(function (id) { var s = doc.getElementById(id); if (s) io.observe(s); });
  }

  /* ---------------------------------------------------------------- 404: search the words in the address */
  function setupNotFound() {
    var box = doc.querySelector("[data-notfound]");
    if (!box) return;
    var list = box.querySelector("[data-nf-results]"), status = box.querySelector("[data-nf-status]");
    var path = decodeURIComponent(location.pathname || "").replace(/\/(index\.html)?$/, "");
    var seg = path.split("/").filter(Boolean);
    var last = seg[seg.length - 1] || "";
    ids().then(function (map) {
      /* a known record ID or page slug at the wrong address: go there */
      var k = exactId(map, last) || exactId(map, "evt-" + last) || exactId(map, "col-" + last) ||
              exactId(map, "clm-" + last) || exactId(map, "top-" + last);
      if (k && map[k][0] !== location.pathname) { location.replace(map[k][0]); return; }
      var q = last.replace(/^(evt|col|clm|top|doc|ana|ctx|lnk|rpt|records?)[-:]/i, "").replace(/\.html?$/i, "")
        .replace(/[-_:.]+/g, " ").replace(/\s+/g, " ").trim();
      var input = doc.getElementById("nf-q"); if (input) input.value = q;
      if (!q) { status.textContent = "Search the archive, or start from the home page."; return; }
      pagefind().then(function (pf) {
        return pf.search(q).then(function (res) {
          if (!res.results.length) {
            /* fall back to the longest word alone */
            var w = q.split(" ").sort(function (a, b) { return b.length - a.length; })[0];
            return w && w !== q ? pf.search(w) : res;
          }
          return res;
        }).then(function (res) {
          return Promise.all(res.results.slice(0, 8).map(function (x) { return x.data(); })).then(function (data) {
            status.textContent = data.length ? "Pages that match “" + q + "”:" : "Nothing matches “" + q + "”.";
            data.forEach(function (d) { list.appendChild(fromData(d)); });
          });
        });
      }).catch(function () { status.textContent = "Search is not available on this copy of the site."; });
    });
  }

  function start() {
    doc.querySelectorAll("form.search-form").forEach(function (f) {
      /* results as you type: the browser's own suggestions and spell check would cover them */
      var i = f.querySelector("[data-search-input]");
      if (i) { i.setAttribute("autocomplete", "off"); i.setAttribute("spellcheck", "false"); }
      if (f.id !== "page-form") setupBoxIfNotPage(f);
    });
    setupPage(); setupNotFound(); setupMenu(); setupToc();
  }
  function setupBoxIfNotPage(f) {
    if (f.classList.contains("search-page")) {
      var pop = f.querySelector("[data-search-pop]"); if (pop) pop.remove();
      return;
    }
    setupBox(f);
  }
  if (doc.readyState === "loading") doc.addEventListener("DOMContentLoaded", start); else start();
})();
