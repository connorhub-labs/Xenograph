/* Client-side search for The Xenograph (/search/). Loads /api/v1/search.json once: one
   [id, type, title, text, page] row per record. Every term must match the ID, title or text;
   matches in the ID or title rank first. No tracking, no external requests. */
(function () {
  "use strict";
  var form = document.querySelector("[data-search-form]");
  if (!form) return;
  var input = form.querySelector("[data-search-input]");
  var typeSel = form.querySelector("[data-search-type]");
  var status = document.querySelector("[data-search-status]");
  var list = document.querySelector("[data-search-results]");
  var MAX = 100;
  var rows = null, loading = null;

  function norm(s) {
    return String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }

  function load() {
    if (loading) return loading;
    status.textContent = "Loading the index…";
    loading = fetch("/api/v1/search.json").then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).then(function (d) {
      rows = d.items.map(function (it) {
        return {id: it[0], type: it[1], title: it[2], text: it[3], page: it[4],
                head: norm(it[0] + " " + it[2]), body: norm(it[3])};
      });
      return rows;
    });
    return loading;
  }

  function search(q, type) {
    var terms = norm(q).split(/\s+/).filter(function (t) { return t.length > 0; });
    var out = [];
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      if (type && r.type.split(" ")[0] !== type) continue;
      var score = 0, ok = true;
      for (var j = 0; j < terms.length; j++) {
        var t = terms[j];
        if (r.head.indexOf(t) >= 0) score += 3;
        else if (r.body.indexOf(t) >= 0) score += 1;
        else { ok = false; break; }
      }
      if (ok) out.push([score, i]);
    }
    out.sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; });
    return out.map(function (x) { return rows[x[1]]; });
  }

  function render(q, type) {
    list.textContent = "";
    if (norm(q).trim().length < 2) {
      status.textContent = "Type at least two characters.";
      return;
    }
    var hits = search(q, type);
    status.textContent = hits.length === 0 ? "No records match." :
      hits.length + " record" + (hits.length === 1 ? "" : "s") + " match" + (hits.length === 1 ? "es" : "") +
      (hits.length > MAX ? "; showing the first " + MAX + "." : ".");
    hits.slice(0, MAX).forEach(function (r) {
      var li = document.createElement("li");
      var a = document.createElement("a");
      a.className = "rlink";
      a.href = r.page;
      var code = document.createElement("code");
      code.className = "rid";
      code.textContent = r.id;
      var title = document.createElement("span");
      title.className = "rtitle";
      title.textContent = " " + r.title;
      a.appendChild(code);
      a.appendChild(title);
      var kind = document.createElement("span");
      kind.className = "small muted";
      kind.textContent = " " + r.type;
      li.appendChild(a);
      li.appendChild(kind);
      if (r.text && r.text !== r.title) {
        var p = document.createElement("p");
        p.className = "small";
        p.textContent = r.text;
        li.appendChild(p);
      }
      list.appendChild(li);
    });
  }

  var timer = null;
  function run(push) {
    var q = input.value, type = typeSel.value;
    if (push) {
      var u = new URL(window.location.href);
      u.searchParams.set("q", q);
      if (type) u.searchParams.set("t", type); else u.searchParams.delete("t");
      window.history.replaceState(null, "", u.toString());
    }
    load().then(function () { render(q, type); }, function (e) {
      status.textContent = "Could not load the search index (" + e.message + ").";
    });
  }

  form.addEventListener("submit", function (ev) { ev.preventDefault(); run(true); });
  input.addEventListener("input", function () { clearTimeout(timer); timer = setTimeout(function () { run(true); }, 200); });
  typeSel.addEventListener("change", function () { run(true); });

  var params = new URLSearchParams(window.location.search);
  if (params.get("q")) input.value = params.get("q");
  if (params.get("t")) typeSel.value = params.get("t");
  if (input.value) run(false);
})();
