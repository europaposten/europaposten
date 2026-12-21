/* Europaposten: elstrømme, TED, lobbyregister og sanktioner fra /data/eu-platform/packs/.
   Ingen eksterne biblioteker. Danske labels, filtre, SVG-grafer og kildelinje. */
(function () {
  "use strict";

  var ENTITY_NAVN = { person: "Personer", entity: "Enheder", group: "Grupper" };
  var LAND_NAVN = {
    DK: "Danmark", DE: "Tyskland", NO: "Norge", SE: "Sverige", FR: "Frankrig",
    NL: "Holland", PL: "Polen", CZ: "Tjekkiet", SK: "Slovakiet", PT: "Portugal",
    ES: "Spanien", IT: "Italien", BE: "Belgien", AT: "Østrig", FI: "Finland",
    IE: "Irland", HU: "Ungarn", RO: "Rumænien", BG: "Bulgarien", HR: "Kroatien",
    SI: "Slovenien", LT: "Litauen", LV: "Letland", EE: "Estland", LU: "Luxembourg",
    EL: "Grækenland", GR: "Grækenland", CY: "Cypern", MT: "Malta", CH: "Schweiz"
  };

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

  function danskTal(v, decimaler) {
    if (v == null || v === "") return "ukendt";
    var n = Number(v);
    if (!isFinite(n)) return String(v);
    return n.toLocaleString("da-DK", {
      maximumFractionDigits: decimaler == null ? 0 : decimaler,
      minimumFractionDigits: 0
    });
  }

  function danskDato(iso) {
    if (!iso) return "";
    var m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso);
    if (!m) return iso;
    var maaneder = ["januar", "februar", "marts", "april", "maj", "juni", "juli", "august", "september", "oktober", "november", "december"];
    return parseInt(m[3], 10) + ". " + maaneder[parseInt(m[2], 10) - 1] + " " + m[1];
  }

  function danskTid(iso) {
    if (!iso) return "";
    var d = new Date(iso);
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleString("da-DK", { dateStyle: "long", timeStyle: "short", timeZone: "Europe/Copenhagen" });
  }

  function danskTidKort(iso) {
    if (!iso) return "";
    var d = new Date(iso);
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleString("da-DK", {
      day: "numeric", month: "numeric", hour: "2-digit", minute: "2-digit",
      timeZone: "Europe/Copenhagen"
    });
  }

  function beloeb(v, valuta) {
    if (v == null) return "ikke oplyst";
    return danskTal(v) + (valuta ? " " + valuta : "");
  }

  function landNavn(kode) {
    return LAND_NAVN[kode] || kode || "";
  }

  function hent(url) {
    return fetch(url, { credentials: "same-origin" }).then(function (r) {
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    });
  }

  function visFejl(container, tekst) {
    container.innerHTML = "";
    container.appendChild(el("p", "eu-data-pack-fejl", tekst));
  }

  function kildeLinje(pack) {
    var foot = el("p", "eu-data-pack-source");
    foot.textContent = pack.source_line ? "Kilde: " + pack.source_line : "Kilde: officiel EU-statistik.";
    return foot;
  }

  function opdateret(pack) {
    var wrap = document.createDocumentFragment();
    if (pack.meta && pack.meta.snapshot) {
      wrap.appendChild(el("p", "eu-data-pack-updated", "Committed snapshot, indtil næste synkronisering fra dataplatformen."));
    }
    if (pack.updated_at) {
      wrap.appendChild(el("p", "eu-data-pack-updated", "Opdateret " + danskTid(pack.updated_at)));
    }
    return wrap.childNodes.length ? wrap : null;
  }

  function kpiRaekke(items) {
    var wrap = el("div", "eu-data-pack-kpis");
    items.forEach(function (item) {
      var box = el("div", "eu-data-pack-kpi");
      box.appendChild(el("p", "eu-data-pack-kpi-tal", item.tal));
      box.appendChild(el("p", "eu-data-pack-kpi-label", item.label));
      wrap.appendChild(box);
    });
    return wrap;
  }

  function filterRaekke(felter) {
    var form = el("form", "eu-data-pack-filtre");
    form.setAttribute("action", "#");
    felter.forEach(function (felt) {
      var label = el("label", "eu-data-pack-filter");
      label.appendChild(el("span", null, felt.label));
      var input;
      if (felt.type === "select") {
        input = document.createElement("select");
        (felt.options || []).forEach(function (opt) {
          var o = document.createElement("option");
          o.value = opt.value;
          o.textContent = opt.label;
          input.appendChild(o);
        });
      } else {
        input = document.createElement("input");
        input.type = felt.type || "search";
        if (felt.placeholder) input.placeholder = felt.placeholder;
      }
      input.name = felt.name;
      input.setAttribute("aria-label", felt.label);
      label.appendChild(input);
      form.appendChild(label);
    });
    form.addEventListener("submit", function (ev) { ev.preventDefault(); });
    return form;
  }

  function tabel(kolonner, raekker) {
    var wrap = el("div", "table-wrap eu-data-pack-table");
    var table = document.createElement("table");
    var thead = document.createElement("thead");
    var hr = document.createElement("tr");
    kolonner.forEach(function (k) { hr.appendChild(el("th", null, k)); });
    thead.appendChild(hr);
    table.appendChild(thead);
    var tbody = document.createElement("tbody");
    if (!raekker.length) {
      var tom = document.createElement("tr");
      var td = el("td", null, "Ingen rækker matcher filteret.");
      td.colSpan = kolonner.length;
      tom.appendChild(td);
      tbody.appendChild(tom);
    } else {
      raekker.forEach(function (celler) {
        var tr = document.createElement("tr");
        celler.forEach(function (celle) {
          var td = document.createElement("td");
          if (celle && celle.nodeType) td.appendChild(celle);
          else td.textContent = celle == null ? "" : String(celle);
          tr.appendChild(td);
        });
        tbody.appendChild(tr);
      });
    }
    table.appendChild(tbody);
    wrap.appendChild(table);
    return wrap;
  }

  function linkEllerTekst(href, tekst) {
    if (!href) return tekst || "";
    var a = document.createElement("a");
    a.href = href;
    a.rel = "noopener";
    a.target = "_blank";
    a.textContent = tekst || href;
    return a;
  }

  function tedNoticeUrl(id) {
    if (!id) return "";
    return "https://ted.europa.eu/da/notice/-/detail/" + encodeURIComponent(id);
  }

  function soejler(host, items, enhed) {
    host.innerHTML = "";
    if (!items.length) return;
    var max = 0;
    items.forEach(function (item) { if (item.vaerdi > max) max = item.vaerdi; });
    items.forEach(function (item) {
      var row = el("div", "eu-data-pack-bar");
      row.appendChild(el("span", "eu-data-pack-bar-label", item.label));
      var track = el("span", "eu-data-pack-bar-track");
      var fill = el("span", "eu-data-pack-bar-fill");
      fill.style.width = (max ? Math.max(4, Math.round((item.vaerdi / max) * 100)) : 0) + "%";
      fill.title = item.label + ": " + danskTal(item.vaerdi, item.decimaler) + (enhed ? " " + enhed : "");
      track.appendChild(fill);
      row.appendChild(track);
      row.appendChild(el("span", "eu-data-pack-bar-tal", danskTal(item.vaerdi, item.decimaler)));
      host.appendChild(row);
    });
  }

  function linjegraf(host, series, readout) {
    host.innerHTML = "";
    var ids = Object.keys(series || {});
    var punkter = [];
    ids.forEach(function (id) {
      (series[id] || []).forEach(function (p) {
        if (p && p.period && p.value != null) punkter.push(p);
      });
    });
    if (!punkter.length) {
      host.appendChild(el("p", "eu-data-pack-note", "Grafen har ingen tal at vise."));
      return;
    }
    var tider = [];
    var set = {};
    ids.forEach(function (id) {
      (series[id] || []).forEach(function (p) {
        if (p && p.period && !set[p.period]) { set[p.period] = true; tider.push(p.period); }
      });
    });
    tider.sort();
    var wrap = el("div", "eu-data-pack-chart");
    host.appendChild(wrap);
    var bredde = Math.max(280, Math.round(host.clientWidth || 640));
    var hoejde = Math.max(220, Math.round(bredde * (bredde < 480 ? 0.7 : 0.42)));
    var svg = svgEl("svg", { viewBox: "0 0 " + bredde + " " + hoejde, role: "img", "aria-label": "Elstrømme i megawatt" });
    wrap.appendChild(svg);
    var pad = { l: bredde < 480 ? 40 : 48, r: 16, t: 12, b: 36 };
    var w = bredde - pad.l - pad.r;
    var h = hoejde - pad.t - pad.b;
    var values = punkter.map(function (p) { return Number(p.value); }).filter(isFinite);
    var min = Math.min.apply(null, values.concat([0]));
    var max = Math.max.apply(null, values);
    if (min === max) { min = Math.max(0, min - 1); max += 1; }
    var span = max - min;
    min = min >= 0 ? 0 : min - span * 0.05;
    max += span * 0.08;
    function xAt(i) { return pad.l + (tider.length === 1 ? w / 2 : (i / (tider.length - 1)) * w); }
    function yAt(v) { return pad.t + (1 - (v - min) / (max - min)) * h; }
    function vaerdi(id, periode) {
      var liste = series[id] || [];
      for (var i = 0; i < liste.length; i++) if (liste[i].period === periode) return liste[i];
      return null;
    }
    for (var g = 0; g < 4; g++) {
      var gy = pad.t + (g / 3) * h;
      var gv = max - (g / 3) * (max - min);
      svg.appendChild(svgEl("line", { x1: pad.l, y1: gy, x2: pad.l + w, y2: gy, class: "eu-data-chart-grid" }));
      var lab = svgEl("text", { x: pad.l - 6, y: gy + 4, class: "eu-data-chart-axis", "text-anchor": "end" });
      lab.textContent = danskTal(gv, 0);
      svg.appendChild(lab);
    }
    [0, tider.length - 1].forEach(function (i, idx) {
      if (i < 0) return;
      var tx = svgEl("text", {
        x: xAt(i), y: hoejde - 12, class: "eu-data-chart-axis",
        "text-anchor": idx === 0 ? "start" : "end"
      });
      tx.textContent = danskTidKort(tider[i]);
      svg.appendChild(tx);
    });
    var farver = ["#c8102e", "#0b2a4a", "#1f6b3a", "#8a5a00", "#6b2a8a", "#245b8a"];
    var legend = el("ul", "eu-data-chart-legend");
    ids.forEach(function (id, gi) {
      var d = "";
      tider.forEach(function (periode, i) {
        var p = vaerdi(id, periode);
        if (!p || p.value == null || !isFinite(Number(p.value))) return;
        d += (d ? " L " : "M ") + xAt(i) + " " + yAt(Number(p.value));
      });
      if (d) {
        svg.appendChild(svgEl("path", {
          d: d, fill: "none", stroke: farver[gi % farver.length], "stroke-width": "2.2",
          "stroke-linejoin": "round", "stroke-linecap": "round"
        }));
      }
      var li = document.createElement("li");
      var swatch = el("span", "eu-data-chart-swatch");
      swatch.style.background = farver[gi % farver.length];
      li.appendChild(swatch);
      li.appendChild(document.createTextNode(id));
      legend.appendChild(li);
    });
    wrap.parentNode.insertBefore(legend, wrap);
    var hover = svgEl("line", { class: "eu-data-chart-hover", y1: pad.t, y2: pad.t + h, visibility: "hidden" });
    svg.appendChild(hover);
    function vis(i) {
      hover.setAttribute("x1", xAt(i));
      hover.setAttribute("x2", xAt(i));
      hover.setAttribute("visibility", "visible");
      var linjer = [danskTid(tider[i])];
      ids.forEach(function (id) {
        var p = vaerdi(id, tider[i]);
        if (p) linjer.push(id + ": " + danskTal(p.value, 1) + " MW" + (p.n > 1 ? " (sum af " + p.n + " målinger)" : ""));
      });
      readout.textContent = linjer.join(" · ");
    }
    function peg(ev) {
      var rect = svg.getBoundingClientRect();
      var x = ((ev.clientX - rect.left) / rect.width) * bredde;
      var best = 0, bestDist = Infinity;
      tider.forEach(function (_, i) {
        var dist = Math.abs(xAt(i) - x);
        if (dist < bestDist) { bestDist = dist; best = i; }
      });
      vis(best);
    }
    svg.addEventListener("pointermove", peg);
    svg.addEventListener("pointerdown", peg);
    vis(tider.length - 1);
  }

  function renderEnergy(container, pack) {
    container.innerHTML = "";
    var k = pack.kpis || {};
    container.appendChild(kpiRaekke([
      { tal: k.latest_period ? danskTid(k.latest_period) : "ukendt", label: "seneste måling" },
      { tal: danskTal(k.peak_observation_mw, 1) + " MW", label: "højeste måling, " + (k.peak_observation_label || "i udsnittet") },
      { tal: danskTal(k.direction_count), label: "retninger i udsnittet" },
      { tal: danskTal(k.observation_count), label: "målinger i udsnittet" }
    ]));
    if (pack.meta && pack.meta.note) container.appendChild(el("p", "eu-data-pack-note", pack.meta.note));

    var graenser = [{ value: "", label: "Alle grænser" }];
    (pack.borders || []).forEach(function (kode) {
      graenser.push({ value: kode, label: landNavn(kode) || kode });
    });
    var retninger = [
      { value: "", label: "Begge retninger" },
      { value: "ind", label: "Til Danmark" },
      { value: "ud", label: "Fra Danmark" }
    ];
    var filtre = filterRaekke([
      { name: "border", type: "select", label: "Grænse", options: graenser },
      { name: "dir", type: "select", label: "Retning", options: retninger }
    ]);
    container.appendChild(filtre);
    var readout = el("p", "eu-data-chart-readout", "Hold musen eller fingeren over grafen for at se megawatt.");
    container.appendChild(readout);
    var grafHost = el("div");
    container.appendChild(grafHost);
    var status = el("p", "eu-data-pack-status");
    container.appendChild(status);
    var tabelHost = el("div");
    container.appendChild(tabelHost);

    function valgteRetninger() {
      var border = filtre.elements.border.value;
      var dir = filtre.elements.dir.value;
      return (pack.directions || []).filter(function (d) {
        if (border && d.border !== border) return false;
        if (dir === "ind" && d.to !== "DK") return false;
        if (dir === "ud" && d.from !== "DK") return false;
        return true;
      });
    }

    function tegn() {
      var valgte = valgteRetninger();
      var series = {};
      valgte.forEach(function (d) { series[d.label] = (pack.series || {})[d.id] || []; });
      linjegraf(grafHost, series, readout);
      var ids = {};
      valgte.forEach(function (d) { ids[d.id] = true; });
      var rows = (pack.latest || []).filter(function (row) { return ids[row.direction_id]; });
      status.textContent = rows.length + " målinger på seneste tidspunkt.";
      tabelHost.innerHTML = "";
      tabelHost.appendChild(tabel(
        ["Tidspunkt", "Retning", "Måling"],
        rows.map(function (row) {
          return [danskTid(row.period), row.label, danskTal(row.obs_value, 1) + " MW"];
        })
      ));
    }
    filtre.addEventListener("change", tegn);
    tegn();
    container.appendChild(kildeLinje(pack));
    var upd = opdateret(pack);
    if (upd) container.appendChild(upd);
  }

  function renderTed(container, pack) {
    container.innerHTML = "";
    var k = pack.kpis || {};
    container.appendChild(kpiRaekke([
      { tal: danskTal(k.danish_notice_count), label: "danske udbud i udsnittet" },
      { tal: danskTal(k.notice_count), label: "udbud i alt i udsnittet" },
      { tal: k.latest_publication_date ? danskDato(k.latest_publication_date) : "ukendt", label: "seneste offentliggørelse" },
      { tal: beloeb(k.largest_danish_value, k.largest_danish_currency), label: "største danske overslag" }
    ]));
    if (k.largest_danish_title) {
      container.appendChild(el("p", "eu-data-pack-note", "Største danske udbud i udsnittet: " + k.largest_danish_title + "."));
    }

    var lande = [{ value: "DK", label: "Kun Danmark" }, { value: "", label: "Danmark og EU" }];
    (pack.countries || []).forEach(function (kode) {
      if (kode && kode !== "DK") lande.push({ value: kode, label: landNavn(kode) || kode });
    });
    var sektorer = [{ value: "", label: "Alle sektorer" }];
    var set = {};
    (pack.notices || []).forEach(function (n) {
      if (n.cpv_division && !set[n.cpv_division]) {
        set[n.cpv_division] = true;
        sektorer.push({ value: n.cpv_division, label: n.cpv_label || n.cpv_division });
      }
    });
    (pack.sectors || []).forEach(function (s) {
      if (s.cpv_division && !set[s.cpv_division]) {
        set[s.cpv_division] = true;
        sektorer.push({ value: s.cpv_division, label: s.cpv_label || s.cpv_division });
      }
    });
    var filtre = filterRaekke([
      { name: "q", label: "Søg", placeholder: "Titel, ordregiver eller land" },
      { name: "geo", type: "select", label: "Land", options: lande },
      { name: "cpv", type: "select", label: "Sektor", options: sektorer }
    ]);
    container.appendChild(filtre);
    var bars = el("div", "eu-data-pack-bars");
    container.appendChild(el("h3", "eu-data-pack-undertitel", "Bekendtgørelser efter filter"));
    container.appendChild(bars);
    var status = el("p", "eu-data-pack-status");
    container.appendChild(status);
    var tabelHost = el("div");
    container.appendChild(tabelHost);

    function tegn() {
      var q = (filtre.elements.q.value || "").toLowerCase();
      var geo = filtre.elements.geo.value;
      var cpv = filtre.elements.cpv.value;
      var rows = (pack.notices || []).filter(function (n) {
        if (geo === "DK" && !n.is_danish) return false;
        if (geo && geo !== "DK" && n.geo_iso2 !== geo) return false;
        if (cpv && n.cpv_division !== cpv) return false;
        if (!q) return true;
        var hay = [n.title, n.buyer_name, n.geo_iso2, n.notice_id, n.cpv_label].join(" ").toLowerCase();
        return hay.indexOf(q) !== -1;
      });
      status.textContent = rows.length + " udbud vises.";
      var buckets = {};
      rows.forEach(function (n) {
        var key = geo === "DK" || (!geo && cpv) ? (n.cpv_label || n.cpv_division || "ukendt") : (landNavn(n.geo_iso2) || n.geo_iso2 || "ukendt");
        if (geo && geo !== "DK") key = n.cpv_label || n.cpv_division || "ukendt";
        buckets[key] = (buckets[key] || 0) + 1;
      });
      var items = Object.keys(buckets).map(function (label) {
        return { label: label, vaerdi: buckets[label] };
      }).sort(function (a, b) { return b.vaerdi - a.vaerdi; }).slice(0, 10);
      soejler(bars, items, "udbud");
      tabelHost.innerHTML = "";
      tabelHost.appendChild(tabel(
        ["Dato", "Ordregiver", "Udbud", "Sektor", "Overslag"],
        rows.map(function (n) {
          return [
            danskDato(n.publication_date),
            (n.buyer_name || "") + (n.geo_iso2 ? " (" + n.geo_iso2 + ")" : ""),
            linkEllerTekst(tedNoticeUrl(n.notice_id), n.title || n.notice_id),
            n.cpv_label || n.cpv_division || "",
            beloeb(n.estimated_value, n.currency)
          ];
        })
      ));
    }
    filtre.addEventListener("input", tegn);
    filtre.addEventListener("change", tegn);
    tegn();

    if ((pack.sectors || []).length) {
      container.appendChild(el("h3", "eu-data-pack-undertitel", "Danske udbud efter sektor"));
      var sektorBars = el("div", "eu-data-pack-bars");
      container.appendChild(sektorBars);
      soejler(sektorBars, pack.sectors.slice(0, 10).map(function (s) {
        return { label: s.cpv_label || s.cpv_division, vaerdi: s.notice_count || 0 };
      }), "udbud");
      container.appendChild(tabel(
        ["Sektor", "Antal", "Samlet overslag", "Seneste"],
        pack.sectors.map(function (s) {
          return [s.cpv_label || s.cpv_division, danskTal(s.notice_count), danskTal(s.estimated_value_sum), danskDato(s.latest_publication_date)];
        })
      ));
    }
    container.appendChild(kildeLinje(pack));
    var upd = opdateret(pack);
    if (upd) container.appendChild(upd);
  }

  function renderLobby(container, pack) {
    container.innerHTML = "";
    var k = pack.kpis || {};
    container.appendChild(kpiRaekke([
      { tal: danskTal(k.danish_organisation_count), label: "danske organisationer" },
      { tal: danskTal(k.organisation_count), label: "organisationer i registret" },
      { tal: beloeb(k.danish_spend_eur, "EUR"), label: "danske lobbyudgifter i udsnittet" },
      { tal: danskTal(k.danish_ep_accredited), label: "danske EP-akkrediteringer" }
    ]));
    container.appendChild(el("p", "eu-data-pack-note", "Rangeringen ser bort fra beløb over 50 mio. euro, som registret selv behandler som sandsynlige indberetningsfejl."));

    var toggle = el("div", "eu-data-pack-toggle");
    var knapDk = el("button", null, "Danske organisationer");
    var knapEu = el("button", null, "Største EU-udgifter");
    knapDk.type = "button";
    knapEu.type = "button";
    toggle.appendChild(knapDk);
    toggle.appendChild(knapEu);
    container.appendChild(toggle);

    var kategorier = [{ value: "", label: "Alle kategorier" }];
    (pack.categories || []).forEach(function (kategori) {
      kategorier.push({ value: kategori, label: kategori });
    });
    var filtre = filterRaekke([
      { name: "q", label: "Søg", placeholder: "Navn, by eller land" },
      { name: "vis", type: "select", label: "Vis", options: [
        { value: "dk", label: "Danske organisationer" },
        { value: "top", label: "Største EU-udgifter" }
      ] },
      { name: "kat", type: "select", label: "Kategori", options: kategorier }
    ]);
    container.appendChild(filtre);
    var bars = el("div", "eu-data-pack-bars");
    container.appendChild(el("h3", "eu-data-pack-undertitel", "Højeste lobbyudgifter i visningen"));
    container.appendChild(bars);
    var status = el("p", "eu-data-pack-status");
    container.appendChild(status);
    var tabelHost = el("div");
    container.appendChild(tabelHost);

    function saetVis(vis) {
      filtre.elements.vis.value = vis;
      knapDk.setAttribute("aria-pressed", vis === "dk" ? "true" : "false");
      knapEu.setAttribute("aria-pressed", vis === "top" ? "true" : "false");
      tegn();
    }

    function tegn() {
      var q = (filtre.elements.q.value || "").toLowerCase();
      var vis = filtre.elements.vis.value;
      var kat = filtre.elements.kat.value;
      knapDk.setAttribute("aria-pressed", vis === "dk" ? "true" : "false");
      knapEu.setAttribute("aria-pressed", vis === "top" ? "true" : "false");
      var kilde = vis === "top" ? (pack.top_eu || []) : (pack.danish || []);
      var rows = kilde.filter(function (org) {
        if (kat && org.category !== kat) return false;
        if (!q) return true;
        var hay = [org.name, org.acronym, org.city, org.country, org.country_code].join(" ").toLowerCase();
        return hay.indexOf(q) !== -1;
      });
      var loft = vis === "top" ? (pack.top_eu || []).length : (pack.danish || []).length;
      status.textContent = rows.length + " organisationer vises af " + loft + " i udsnittet.";
      soejler(bars, rows.filter(function (org) { return org.lobby_spend_eur != null && !org.spend_outlier; }).slice(0, 10).map(function (org) {
        return { label: org.acronym || org.name, vaerdi: Number(org.lobby_spend_eur) || 0 };
      }), "EUR");
      tabelHost.innerHTML = "";
      tabelHost.appendChild(tabel(
        ["Organisation", "Land", "Kategori", "Udgift", "EP-adgang"],
        rows.map(function (org) {
          var navn = org.name || "";
          if (org.acronym) navn += " (" + org.acronym + ")";
          return [
            linkEllerTekst(org.website, navn),
            (org.city ? org.city + ", " : "") + (org.country_code || org.country || ""),
            org.category || "",
            org.spend_outlier ? beloeb(org.lobby_spend_eur, "EUR") + " (uden for rang)" : beloeb(org.lobby_spend_eur, "EUR"),
            danskTal(org.ep_accredited_persons)
          ];
        })
      ));
    }
    knapDk.addEventListener("click", function () { saetVis("dk"); });
    knapEu.addEventListener("click", function () { saetVis("top"); });
    filtre.addEventListener("input", tegn);
    filtre.addEventListener("change", tegn);
    saetVis("dk");
    container.appendChild(kildeLinje(pack));
    var upd = opdateret(pack);
    if (upd) container.appendChild(upd);
  }

  function renderSanctions(container, pack) {
    container.innerHTML = "";
    var k = pack.kpis || {};
    container.appendChild(kpiRaekke([
      { tal: danskTal(k.regime_count), label: "sanktionsregimer" },
      { tal: danskTal(k.listing_count), label: "opførelser i alt" },
      { tal: danskTal(k.recent_additions_90d), label: "nye de seneste 90 dage" },
      { tal: k.latest_listed_on ? danskDato(k.latest_listed_on) : "ukendt", label: "seneste opførelse" }
    ]));

    var typer = [{ value: "", label: "Alle typer" }];
    (pack.entity_types || []).forEach(function (type) {
      typer.push({ value: type, label: ENTITY_NAVN[type] || type });
    });
    var filtre = filterRaekke([
      { name: "q", label: "Søg", placeholder: "Regime eller programkode" },
      { name: "type", type: "select", label: "Type", options: typer }
    ]);
    container.appendChild(filtre);
    var status = el("p", "eu-data-pack-status");
    container.appendChild(status);
    var tabelHost = el("div");
    container.appendChild(tabelHost);
    var bars = el("div", "eu-data-pack-bars");
    container.appendChild(bars);

    function tegn() {
      var q = (filtre.elements.q.value || "").toLowerCase();
      var type = filtre.elements.type.value;
      var rows = (pack.regimes || []).map(function (regime) {
        var count = type ? ((regime.entity_types || {})[type] || 0) : regime.listing_count;
        var recent = type ? ((regime.entity_recent_90d || {})[type] || 0) : regime.recent_additions_90d;
        return {
          programme: regime.programme,
          regime_title: regime.regime_title,
          listing_count: count,
          recent_additions_90d: recent,
          latest_listed_on: regime.latest_listed_on
        };
      }).filter(function (regime) {
        if (type && !regime.listing_count) return false;
        if (!q) return true;
        var hay = [regime.programme, regime.regime_title].join(" ").toLowerCase();
        return hay.indexOf(q) !== -1;
      });
      status.textContent = rows.length + " regimer vises.";
      tabelHost.innerHTML = "";
      tabelHost.appendChild(tabel(
        ["Regime", "Opførelser", "Nye 90 dage", "Seneste"],
        rows.map(function (r) {
          return [
            (r.regime_title || r.programme) + " (" + r.programme + ")",
            danskTal(r.listing_count),
            danskTal(r.recent_additions_90d),
            danskDato(r.latest_listed_on)
          ];
        })
      ));
      soejler(bars, rows.slice(0, 8).map(function (r) {
        return { label: r.programme, vaerdi: r.listing_count || 0 };
      }), "opførelser");
    }
    filtre.addEventListener("input", tegn);
    filtre.addEventListener("change", tegn);
    tegn();
    container.appendChild(kildeLinje(pack));
    var upd = opdateret(pack);
    if (upd) container.appendChild(upd);
  }

  var RENDER = { energy: renderEnergy, ted: renderTed, lobby: renderLobby, sanctions: renderSanctions };

  function renderPack(node) {
    var kind = node.getAttribute("data-eu-data-pack");
    var src = node.getAttribute("data-src");
    if (!kind || !src || !RENDER[kind]) return;
    node.setAttribute("aria-busy", "true");
    hent(src).then(function (pack) {
      RENDER[kind](node, pack);
      node.removeAttribute("aria-busy");
    }).catch(function () {
      visFejl(node, "Tallene kunne ikke hentes lige nu.");
      node.removeAttribute("aria-busy");
    });
  }

  function start() {
    document.querySelectorAll("[data-eu-data-pack][data-src]").forEach(renderPack);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
