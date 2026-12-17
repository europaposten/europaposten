/* Europaposten: enkel klientsidesøgning i soeg-data.json (ingen afhængigheder). */
(function () {
  "use strict";
  var form = document.getElementById("soeg-form");
  var input = document.getElementById("soeg-q");
  var status = document.getElementById("soeg-status");
  var liste = document.getElementById("soeg-resultater");
  if (!form || !input || !status || !liste) return;
  var dataUrl = form.getAttribute("data-index");
  var artikler = null;
  var fejl = false;
  var MAX = 50;

  function normaliser(s) {
    return (s || "").toLowerCase().replace(/\s+/g, " ").trim();
  }

  function soeg(ord) {
    var res = [];
    for (var i = 0; i < artikler.length; i++) {
      var a = artikler[i];
      var tekst = normaliser([a.t, a.k, a.s, a.n, a.y, (a.g || []).join(" ")].join(" "));
      var titel = normaliser(a.t);
      var alle = true, iTitel = true;
      for (var j = 0; j < ord.length; j++) {
        if (tekst.indexOf(ord[j]) === -1) { alle = false; break; }
        if (titel.indexOf(ord[j]) === -1) iTitel = false;
      }
      if (alle) res.push({ a: a, titel: iTitel, nr: i });
    }
    res.sort(function (x, y) {
      if (x.titel !== y.titel) return x.titel ? -1 : 1;
      return x.nr - y.nr;
    });
    return res.map(function (r) { return r.a; });
  }

  function el(tag, klasse, tekst) {
    var n = document.createElement(tag);
    if (klasse) n.className = klasse;
    if (tekst != null) n.textContent = tekst;
    return n;
  }

  function vis(ord) {
    while (liste.firstChild) liste.removeChild(liste.firstChild);
    if (fejl) {
      status.textContent = "Søgningen kunne ikke indlæses lige nu. Alle artikler ligger i arkivet.";
      return;
    }
    if (!ord.length) {
      status.textContent = "";
      return;
    }
    var fundet = soeg(ord);
    if (!fundet.length) {
      status.textContent = "Ingen artikler matcher \u00bb" + input.value.trim() + "\u00ab.";
      return;
    }
    status.textContent = fundet.length + (fundet.length === 1 ? " artikel matcher " : " artikler matcher ")
      + "\u00bb" + input.value.trim() + "\u00ab"
      + (fundet.length > MAX ? ". De f\u00f8rste " + MAX + " vises." : ".");
    fundet.slice(0, MAX).forEach(function (a) {
      var li = el("li", "soeg-punkt");
      li.appendChild(el("p", "kicker", a.n + " \u00b7 " + a.y));
      var link = el("a");
      link.href = "../" + a.u;
      link.appendChild(el("h3", null, a.t));
      li.appendChild(link);
      if (a.s) li.appendChild(el("p", "soeg-manchet", a.s));
      var meta = el("p", "meta", (a.k ? a.k + " \u00b7 " : "") + a.d);
      li.appendChild(meta);
      liste.appendChild(li);
    });
  }

  function koer() {
    if (artikler === null) return;
    var ord = normaliser(input.value).split(" ").filter(function (w) { return w.length > 0; });
    vis(ord);
    var url = window.location.pathname + (input.value.trim() ? "?q=" + encodeURIComponent(input.value.trim()) : "");
    if (window.history && history.replaceState) history.replaceState(null, "", url);
  }

  function start() {
    var m = /[?&]q=([^&]*)/.exec(window.location.search);
    if (m) {
      try { input.value = decodeURIComponent(m[1].replace(/\+/g, " ")); } catch (e) { input.value = m[1]; }
    }
    if (!artikler) {
      fetch(dataUrl).then(function (r) {
        if (!r.ok) throw new Error(r.status);
        return r.json();
      }).then(function (d) {
        artikler = d.artikler || [];
        koer();
      }).catch(function () {
        fejl = true;
        artikler = [];
        koer();
      });
    } else {
      koer();
    }
  }

  var timer = null;
  input.addEventListener("input", function () {
    clearTimeout(timer);
    timer = setTimeout(koer, 120);
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    clearTimeout(timer);
    koer();
  });
  start();
})();
