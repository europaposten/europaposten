/* The Euro Post: klientsidesøgning pr. udgave i soeg-data.json (ingen afhængigheder). */
(function () {
  "use strict";
  var f = document.getElementById("soeg-form");
  if (!f) return;
  var q = document.getElementById("soeg-q"), st = document.getElementById("soeg-status"), out = document.getElementById("soeg-resultater"), idx = null, fejl = false;
  var MAX = 50;
  function norm(s) { return (s || "").toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\s+/g, " ").trim(); }
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }
  function run() {
    while (out.firstChild) out.removeChild(out.firstChild);
    var ord = norm(q.value).split(" ").filter(Boolean);
    if (fejl) { st.textContent = f.dataset.noResults; return; }
    if (!idx || !ord.length) { st.textContent = ""; return; }
    var hits = idx.filter(function (a) {
      var tekst = norm([a.t, a.s, a.e, a.y].join(" "));
      return ord.every(function (o) { return tekst.indexOf(o) > -1; });
    });
    st.textContent = hits.length ? hits.length + " " + f.dataset.results : f.dataset.noResults;
    hits.slice(0, MAX).forEach(function (a) {
      var art = el("article", "teaser teaser-list");
      var link = el("a", "teaser-link");
      link.href = a.u;
      if (a.i) { var img = el("img", "teaser-img"); img.src = a.i; img.alt = ""; img.loading = "lazy"; link.appendChild(img); }
      link.appendChild(el("p", "kicker" + (a.k ? " kicker-" + a.k : ""), [a.y, a.e].filter(Boolean).join(" · ")));
      link.appendChild(el("h3", "teaser-title", a.t));
      if (a.s) link.appendChild(el("p", "teaser-summary", a.s));
      if (a.d) link.appendChild(el("p", "meta", a.d));
      art.appendChild(link);
      out.appendChild(art);
    });
  }
  f.addEventListener("submit", function (e) { e.preventDefault(); history.replaceState(null, "", "?q=" + encodeURIComponent(q.value)); run(); });
  q.addEventListener("input", run);
  var p = new URLSearchParams(location.search).get("q");
  if (p) q.value = p;
  fetch(f.dataset.index).then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (d) { idx = d; run(); }).catch(function () { fejl = true; run(); });
})();
