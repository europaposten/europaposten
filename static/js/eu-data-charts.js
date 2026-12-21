/* Europaposten: letvægts SVG-grafer til JSON-pakker fra /data/eu-platform/.
   Ingen eksterne biblioteker. Danske labels, hover/tap og kildelinje. */
(function () {
  "use strict";

  var GEO_NAVN = {
    DK: "Danmark",
    EU27_2020: "EU",
    EU: "EU",
    EA: "Euroområdet"
  };
  var GEO_FARVE = {
    DK: "#c8102e",
    EU27_2020: "#0b2a4a",
    EU: "#0b2a4a",
    EA: "#5f6368"
  };
  var MAANED = ["jan.", "feb.", "mar.", "apr.", "maj", "jun.", "jul.", "aug.", "sep.", "okt.", "nov.", "dec."];

  function geoNavn(kode) {
    return GEO_NAVN[kode] || kode;
  }

  function geoFarve(kode, i) {
    if (GEO_FARVE[kode]) return GEO_FARVE[kode];
    var ekstra = ["#1f6b3a", "#8a5a00", "#6b2a8a"];
    return ekstra[i % ekstra.length];
  }

  function danskTal(v) {
    if (v == null || v === "") return "ukendt";
    var n = Number(v);
    if (!isFinite(n)) return String(v);
    var tekst = (Math.round(n * 10) / 10).toFixed(1).replace(".", ",");
    return tekst.replace(/,0$/, "");
  }

  function danskPeriode(p) {
    var m = /^(\d{4})-(\d{2})$/.exec(p || "");
    if (m) return MAANED[parseInt(m[2], 10) - 1] + " " + m[1];
    return p || "";
  }

  function danskTid(iso) {
    if (!iso) return "";
    var d = new Date(iso);
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleString("da-DK", { dateStyle: "long", timeStyle: "short" });
  }

  function el(tag, klasse, tekst) {
    var n = document.createElement(tag);
    if (klasse) n.className = klasse;
    if (tekst != null) n.textContent = tekst;
    return n;
  }

  function svgEl(navn, attrs) {
    var n = document.createElementNS("http://www.w3.org/2000/svg", navn);
    Object.keys(attrs || {}).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    return n;
  }

  function perioder(series) {
    var set = {};
    Object.keys(series || {}).forEach(function (geo) {
      (series[geo] || []).forEach(function (p) { if (p && p.period) set[p.period] = true; });
    });
    return Object.keys(set).sort();
  }

  function vaerdi(punkter, periode) {
    for (var i = 0; i < (punkter || []).length; i++) {
      if (punkter[i].period === periode) return punkter[i].value;
    }
    return null;
  }

  function geosAf(series) {
    var geos = Object.keys(series || {});
    geos.sort(function (a, b) {
      if (a === "DK") return -1;
      if (b === "DK") return 1;
      return a.localeCompare(b);
    });
    return geos;
  }

  function readoutTekst(pack, periode) {
    var unit = pack.unit || "";
    var linjer = [danskPeriode(periode)];
    geosAf(pack.series).forEach(function (geo) {
      var v = vaerdi(pack.series[geo], periode);
      if (v != null) linjer.push(geoNavn(geo) + ": " + danskTal(v) + (unit ? " " + unit : ""));
    });
    return linjer.join(" · ");
  }

  function tegn(container, pack) {
    container._pack = pack;
    container.innerHTML = "";
    container.classList.add("eu-data-chart-ready");
    var title = pack.title || pack.chart_id || "Graf";
    var unit = pack.unit || "";
    var series = pack.series || {};
    var geos = geosAf(series);
    var xs = perioder(series);
    if (!xs.length || !geos.length) {
      container.appendChild(el("p", "eu-data-chart-fejl", "Grafen har ingen tal at vise."));
      return;
    }

    var head = el("div", "eu-data-chart-head");
    head.appendChild(el("h3", "eu-data-chart-title", title));
    if (unit) head.appendChild(el("p", "eu-data-chart-unit", unit));
    container.appendChild(head);

    var legend = el("ul", "eu-data-chart-legend");
    geos.forEach(function (geo, i) {
      var li = el("li");
      var swatch = el("span", "eu-data-chart-swatch");
      swatch.style.background = geoFarve(geo, i);
      li.appendChild(swatch);
      li.appendChild(document.createTextNode(geoNavn(geo)));
      legend.appendChild(li);
    });
    container.appendChild(legend);

    var readout = el("p", "eu-data-chart-readout", "Seneste tal: " + readoutTekst(pack, xs[xs.length - 1]));
    container.appendChild(readout);

    var wrap = el("div", "eu-data-chart-plot");
    container.appendChild(wrap);
    var bredde = Math.max(280, Math.round(wrap.clientWidth || container.clientWidth || 640));
    var hoejde = Math.max(220, Math.round(bredde * (bredde < 480 ? 0.72 : 0.46)));
    var svg = svgEl("svg", {
      viewBox: "0 0 " + bredde + " " + hoejde,
      role: "img",
      "aria-label": title
    });
    wrap.appendChild(svg);

    var pad = { l: bredde < 480 ? 36 : 44, r: bredde < 480 ? 18 : 22, t: 14, b: 42 };
    var w = bredde - pad.l - pad.r;
    var h = hoejde - pad.t - pad.b;
    var values = [];
    geos.forEach(function (geo) {
      (series[geo] || []).forEach(function (p) {
        if (p && p.value != null && isFinite(Number(p.value))) values.push(Number(p.value));
      });
    });
    var min = Math.min.apply(null, values);
    var max = Math.max.apply(null, values);
    if (min === max) { min -= 1; max += 1; }
    var span = max - min;
    min -= span * 0.08;
    max += span * 0.08;

    function xAt(i) { return pad.l + (xs.length === 1 ? w / 2 : (i / (xs.length - 1)) * w); }
    function yAt(v) { return pad.t + (1 - (v - min) / (max - min)) * h; }

    for (var g = 0; g < 4; g++) {
      var gy = pad.t + (g / 3) * h;
      var gv = max - (g / 3) * (max - min);
      svg.appendChild(svgEl("line", { x1: pad.l, y1: gy, x2: pad.l + w, y2: gy, class: "eu-data-chart-grid" }));
      var lab = svgEl("text", { x: pad.l - 6, y: gy + 4, class: "eu-data-chart-axis", "text-anchor": "end" });
      lab.textContent = danskTal(gv);
      svg.appendChild(lab);
    }

    var labelW = bredde < 480 ? 62 : 68;
    var gap = 16;
    function labelBox(i) {
      var tekst = danskPeriode(xs[i]);
      var w = Math.max(labelW, tekst.length * 7.1);
      if (i === 0) return [xAt(i), xAt(i) + w];
      if (i === xs.length - 1) return [xAt(i) - w, xAt(i)];
      return [xAt(i) - w / 2, xAt(i) + w / 2];
    }
    var ticks = [0];
    for (var ti = 1; ti < xs.length - 1; ti++) {
      if (labelBox(ti)[0] >= labelBox(ticks[ticks.length - 1])[1] + gap) ticks.push(ti);
    }
    while (ticks.length > 1 && labelBox(xs.length - 1)[0] < labelBox(ticks[ticks.length - 1])[1] + gap) {
      ticks.pop();
    }
    if (ticks[ticks.length - 1] !== xs.length - 1) ticks.push(xs.length - 1);
    ticks.forEach(function (i) {
      var sidste = i === xs.length - 1;
      var anchor = i === 0 ? "start" : sidste ? "end" : "middle";
      var tx = svgEl("text", { x: xAt(i), y: hoejde - 14, class: "eu-data-chart-axis", "text-anchor": anchor });
      tx.textContent = danskPeriode(xs[i]);
      svg.appendChild(tx);
    });

    geos.forEach(function (geo, gi) {
      var d = "";
      xs.forEach(function (periode, i) {
        var v = vaerdi(series[geo], periode);
        if (v == null || !isFinite(Number(v))) return;
        d += (d ? " L " : "M ") + xAt(i) + " " + yAt(Number(v));
      });
      if (d) {
        svg.appendChild(svgEl("path", {
          d: d, fill: "none", stroke: geoFarve(geo, gi), "stroke-width": bredde < 480 ? "2.2" : "2.4",
          "stroke-linejoin": "round", "stroke-linecap": "round"
        }));
      }
    });

    var hover = svgEl("line", { class: "eu-data-chart-hover", y1: pad.t, y2: pad.t + h, visibility: "hidden" });
    svg.appendChild(hover);
    var dots = geos.map(function (geo, gi) {
      var c = svgEl("circle", { r: 4, fill: geoFarve(geo, gi), visibility: "hidden" });
      svg.appendChild(c);
      return c;
    });

    function vis(i) {
      var periode = xs[i];
      hover.setAttribute("x1", xAt(i));
      hover.setAttribute("x2", xAt(i));
      hover.setAttribute("visibility", "visible");
      geos.forEach(function (geo, gi) {
        var v = vaerdi(series[geo], periode);
        dots[gi].setAttribute("visibility", v == null ? "hidden" : "visible");
        if (v != null) {
          dots[gi].setAttribute("cx", xAt(i));
          dots[gi].setAttribute("cy", yAt(Number(v)));
        }
      });
      readout.textContent = readoutTekst(pack, periode);
    }

    function indeksFraEvent(ev) {
      var rect = svg.getBoundingClientRect();
      var x = ((ev.clientX - rect.left) / rect.width) * bredde;
      var best = 0, bestDist = Infinity;
      xs.forEach(function (_, i) {
        var dist = Math.abs(xAt(i) - x);
        if (dist < bestDist) { bestDist = dist; best = i; }
      });
      return best;
    }

    svg.addEventListener("pointermove", function (ev) { vis(indeksFraEvent(ev)); });
    svg.addEventListener("pointerdown", function (ev) { vis(indeksFraEvent(ev)); });
    svg.addEventListener("pointerleave", function (ev) {
      if (ev.pointerType === "touch") return;
      hover.setAttribute("visibility", "hidden");
      dots.forEach(function (c) { c.setAttribute("visibility", "hidden"); });
      readout.textContent = "Seneste tal: " + readoutTekst(pack, xs[xs.length - 1]);
    });

    var kilde = pack.source_line || (pack.meta && pack.meta.source_line) || "";
    var foot = el("p", "eu-data-chart-source");
    foot.textContent = kilde ? "Kilde: " + kilde : "Kilde: officiel statistik.";
    container.appendChild(foot);
    var updated = pack.updated_at || (pack.meta && pack.meta.updated_at);
    if (updated) container.appendChild(el("p", "eu-data-chart-updated", "Opdateret " + danskTid(updated)));

    if (!container._euDataResize) {
      container._euDataResize = true;
      var timer = null;
      window.addEventListener("resize", function () {
        clearTimeout(timer);
        timer = setTimeout(function () {
          if (container._pack) tegn(container, container._pack);
        }, 120);
      });
    }
  }

  function visFejl(container, tekst) {
    container.innerHTML = "";
    container.appendChild(el("p", "eu-data-chart-fejl", tekst));
  }

  function hent(url) {
    return fetch(url, { credentials: "same-origin" }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    });
  }

  function renderNode(node) {
    var src = node.getAttribute("data-src");
    if (!src) return;
    node.setAttribute("aria-busy", "true");
    hent(src).then(function (pack) {
      tegn(node, pack);
      requestAnimationFrame(function () { tegn(node, pack); });
      node.removeAttribute("aria-busy");
    }).catch(function () {
      visFejl(node, "Grafen kunne ikke hentes lige nu.");
      node.removeAttribute("aria-busy");
    });
  }

  function renderBoard(board) {
    var manifestUrl = board.getAttribute("data-manifest") || "/data/eu-platform/manifest.json";
    hent(manifestUrl).then(function (manifest) {
      var filer = (manifest.files || []).filter(function (f) {
        return f.indexOf("charts/") === 0 && /\.json$/.test(f);
      });
      if (!filer.length) {
        visFejl(board, "Der er ingen grafpakker at vise endnu.");
        return;
      }
      board.innerHTML = "";
      filer.forEach(function (fil) {
        var node = el("div", "eu-data-chart");
        node.setAttribute("data-src", "/data/eu-platform/" + fil.replace(/^\/+/, ""));
        board.appendChild(node);
        renderNode(node);
      });
      if (manifest.synced_at) {
        board.appendChild(el("p", "eu-data-chart-updated", "Pakker hentet " + danskTid(manifest.synced_at)));
      }
    }).catch(function () {
      visFejl(board, "Grafpakkerne kunne ikke hentes lige nu.");
    });
  }

  function start() {
    document.querySelectorAll("[data-eu-data-board]").forEach(renderBoard);
    document.querySelectorAll(".eu-data-chart[data-src]").forEach(renderNode);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
