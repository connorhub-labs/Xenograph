/* Browse tables (year pages, Blue Book year pages): filters, sorting and paging over the list's JSON.
   The pages work without this script (static pages of 200 rows); with it, the filter bar appears and the table
   holds the whole list: filter by source, "Unidentified only", sort by a column, 200 rows a page. */
(function () {
  "use strict";
  var PER = 200;

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function verdictHtml(v, notcase) {
    if (!v) return notcase ? '<span class="badge badge-muted badge-sm">Not a case</span>' : "";
    var i = v.indexOf(": ");
    var inner = i < 0 ? esc(v) : esc(v.slice(0, i)) + ': <q class="vq">' + esc(v.slice(i + 2)) + "</q>";
    return '<span class="badge badge-verdict badge-sm">' + inner + "</span>";
  }

  /* L: column id -> heading, written as data-label so a narrow screen can draw each row as a card */
  function cell(col, r, F, L) {
    var lab = ' data-label="' + esc(L[col] || "") + '"';
    switch (col) {
      case "date": return '<td class="when">' + esc(r[F.date]) + "</td>";
      case "place": return '<th scope="row"><a href="' + esc(r[F.url]) + '">' + esc(r[F.place]) + "</a></th>";
      case "src": return "<td" + lab + ">" + esc(r[F.srcName]) + "</td>";
      case "verdict": return "<td" + lab + ">" + verdictHtml(r[F.verdict], r[F.notcase]) + "</td>";
      case "file": return '<td class="num"' + lab + ">" + esc(r[F.file]) + "</td>";
      case "roll": return '<td class="num"' + lab + ">" + esc(r[F.roll]) + "</td>";
      case "case": return "<td" + lab + ">" + (r[F.case_url] ? '<a href="' + esc(r[F.case_url]) + '">' + esc(r[F.case_title]) + "</a>" : "") + "</td>";
    }
    return "<td></td>";
  }

  function sortKey(col, r, F) {
    switch (col) {
      case "date": return r[F.sort];
      case "place": return String(r[F.place]).toLowerCase();
      case "src": return r[F.srcName];
      case "verdict": return r[F.verdict] ? String(r[F.verdict]).toLowerCase() : "~";
      case "file": return r[F.file] ? parseInt(r[F.file], 10) : Infinity;
      case "roll": return r[F.roll] === "" ? Infinity : Number(r[F.roll]);
      case "case": return r[F.case_title] || "~";
    }
    return "";
  }

  function makeSortable(table, onSort) {
    var ths = table.tHead.rows[0].cells;
    Array.prototype.forEach.call(ths, function (th) {
      var col = th.getAttribute("data-col");
      var b = document.createElement("button");
      b.type = "button";
      b.className = "sort-btn";
      b.textContent = th.textContent;
      th.textContent = "";
      th.appendChild(b);
      b.addEventListener("click", function () { onSort(col, th); });
    });
  }

  function markSorted(table, th, dir) {
    Array.prototype.forEach.call(table.tHead.rows[0].cells, function (x) { x.removeAttribute("aria-sort"); });
    th.setAttribute("aria-sort", dir > 0 ? "ascending" : "descending");
  }

  function init(bar, d) {
    var block = bar.parentElement;
    var table = block.querySelector("table.rep-table");
    if (!table) return;
    var tbody = table.tBodies[0];
    var cols = Array.prototype.map.call(table.tHead.rows[0].cells, function (th) { return th.getAttribute("data-col"); });
    var L = {};
    Array.prototype.forEach.call(table.tHead.rows[0].cells, function (th) { L[th.getAttribute("data-col")] = th.textContent.trim(); });
    var F = {};
    d.fields.forEach(function (f, i) { F[f] = i; });
    F.srcName = d.fields.length;
    var all = d.rows.map(function (r) { r = r.slice(); r.push(d.sources[r[F.src]]); return r; });
    var st = { src: "", unid: false, col: "date", dir: 1, page: Number(bar.getAttribute("data-page")) || 0 };
    var srcSel = bar.querySelector("[data-f-src]");
    var unid = bar.querySelector("[data-f-unid]");
    var count = bar.querySelector("[data-f-count]");
    var jsPager = block.querySelector("[data-js-pager]");
    Array.prototype.forEach.call(block.querySelectorAll("[data-static-pager], .rows-note"), function (n) { n.hidden = true; });
    bar.hidden = false;
    if (srcSel) srcSel.addEventListener("change", function () { st.src = srcSel.value; st.page = 0; render(); });
    if (unid) unid.addEventListener("change", function () { st.unid = unid.checked; st.page = 0; render(); });
    if (table.hasAttribute("data-sortable")) {
      makeSortable(table, function (col, th) {
        st.dir = st.col === col ? -st.dir : 1;
        st.col = col;
        st.page = 0;
        markSorted(table, th, st.dir);
        render();
      });
    }

    function render() {
      var rows = all.filter(function (r) {
        return (!st.src || r[F.srcName] === st.src) && (!st.unid || r[F.unid]);
      });
      if (st.col !== "date" || st.dir !== 1) {
        rows.sort(function (a, b) {
          var x = sortKey(st.col, a, F), y = sortKey(st.col, b, F);
          if (x < y) return -st.dir;
          if (x > y) return st.dir;
          return a[F.sort] < b[F.sort] ? -1 : a[F.sort] > b[F.sort] ? 1 : 0;
        });
      }
      var n = Math.max(1, Math.ceil(rows.length / PER));
      if (st.page >= n) st.page = n - 1;
      var part = rows.slice(st.page * PER, st.page * PER + PER);
      tbody.innerHTML = part.map(function (r) {
        return "<tr>" + cols.map(function (c) { return cell(c, r, F, L); }).join("") + "</tr>";
      }).join("") || '<tr><td colspan="' + cols.length + '" class="muted">No rows match.</td></tr>';
      count.textContent = rows.length === all.length
        ? all.length.toLocaleString("en") + " rows"
        : rows.length.toLocaleString("en") + " of " + all.length.toLocaleString("en") + " rows";
      if (jsPager) {
        if (n <= 1) { jsPager.hidden = true; jsPager.innerHTML = ""; return; }
        var h = "";
        if (st.page > 0) h += '<button type="button" class="pg pg-step" data-p="' + (st.page - 1) + '">Previous</button>';
        h += "<ol>";
        for (var k = 0; k < n; k++) {
          h += k === st.page ? '<li><span class="pg pg-cur" aria-current="page">' + (k + 1) + "</span></li>"
            : '<li><button type="button" class="pg" data-p="' + k + '">' + (k + 1) + "</button></li>";
        }
        h += "</ol>";
        if (st.page < n - 1) h += '<button type="button" class="pg pg-step" data-p="' + (st.page + 1) + '">Next</button>';
        jsPager.innerHTML = h;
        jsPager.hidden = false;
      }
    }
    if (jsPager) {
      jsPager.addEventListener("click", function (e) {
        var b = e.target.closest("[data-p]");
        if (!b) return;
        st.page = Number(b.getAttribute("data-p"));
        render();
        table.scrollIntoView({ block: "start" });
      });
    }
    render();
  }

  /* a sortable table with no JSON behind it (the unidentified pages): sort its rows in place */
  function sortStatic(table) {
    var st = { col: null, dir: 1 };
    Array.prototype.forEach.call(table.tBodies[0].rows, function (r, i) { r.setAttribute("data-i", i); });
    makeSortable(table, function (col, th) {
      st.dir = st.col === col ? -st.dir : 1;
      st.col = col;
      var idx = Array.prototype.indexOf.call(th.parentNode.cells, th);
      var rows = Array.prototype.slice.call(table.tBodies[0].rows);
      rows.sort(function (a, b) {
        var x = a.cells[idx].textContent.trim(), y = b.cells[idx].textContent.trim();
        if (col === "file" || col === "roll") { x = parseInt(x, 10) || Infinity; y = parseInt(y, 10) || Infinity; }
        else if (col === "date") { x = Number(a.getAttribute("data-i")); y = Number(b.getAttribute("data-i")); }
        return x < y ? -st.dir : x > y ? st.dir : 0;
      });
      rows.forEach(function (r) { table.tBodies[0].appendChild(r); });
      markSorted(table, th, st.dir);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    var bars = document.querySelectorAll("[data-browse]");
    var withJson = [];
    Array.prototype.forEach.call(bars, function (bar) {
      var t = bar.parentElement.querySelector("table.rep-table");
      if (t) withJson.push(t);
      fetch(bar.getAttribute("data-browse")).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      }).then(function (d) { init(bar, d); }).catch(function () { if (t && t.hasAttribute("data-sortable")) sortStatic(t); });
    });
    Array.prototype.forEach.call(document.querySelectorAll("table.rep-table[data-sortable]"), function (t) {
      if (withJson.indexOf(t) < 0) sortStatic(t);
    });
  });
})();
