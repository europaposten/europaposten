/* Europaposten: TED, lobbyregister og sanktioner fra /data/eu-platform/packs/.
   Ingen eksterne biblioteker. Danske labels, filtre og kildelinje. */
(function () {
  "use strict";

  var ENTITY_NAVN = { person: "Personer", entity: "Enheder", group: "Grupper" };

  function el(tag, klasse, tekst) {
    var n = document.createElement(tag);
    if (klasse) n.className = klasse;
    if (tekst != null) n.textContent = tekst;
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
    return d.toLocaleString("da-DK", { dateStyle: "long", timeStyle: "short" });
  }

  function beloeb(v, valuta) {
    if (v == null) return "ikke oplyst";
    return danskTal(v) + (valuta ? " " + valuta : "");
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
      if (kode && kode !== "DK") lande.push({ value: kode, label: kode });
    });
    var sektorer = [{ value: "", label: "Alle sektorer" }];
    var set = {};
    (pack.notices || []).forEach(function (n) {
      if (n.cpv_division && !set[n.cpv_division]) {
        set[n.cpv_division] = true;
        sektorer.push({ value: n.cpv_division, label: n.cpv_label || n.cpv_division });
      }
    });
    var filtre = filterRaekke([
      { name: "q", label: "Søg", placeholder: "Titel, ordregiver eller land" },
      { name: "geo", type: "select", label: "Land", options: lande },
      { name: "cpv", type: "select", label: "Sektor", options: sektorer }
    ]);
    container.appendChild(filtre);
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

    var visninger = [
      { value: "dk", label: "Danske organisationer" },
      { value: "top", label: "Største EU-udgifter" }
    ];
    var kategorier = [{ value: "", label: "Alle kategorier" }];
    (pack.categories || []).forEach(function (kategori) {
      kategorier.push({ value: kategori, label: kategori });
    });
    var filtre = filterRaekke([
      { name: "q", label: "Søg", placeholder: "Navn, by eller land" },
      { name: "vis", type: "select", label: "Vis", options: visninger },
      { name: "kat", type: "select", label: "Kategori", options: kategorier }
    ]);
    container.appendChild(filtre);
    var status = el("p", "eu-data-pack-status");
    container.appendChild(status);
    var tabelHost = el("div");
    container.appendChild(tabelHost);

    function tegn() {
      var q = (filtre.elements.q.value || "").toLowerCase();
      var vis = filtre.elements.vis.value;
      var kat = filtre.elements.kat.value;
      var kilde = vis === "top" ? (pack.top_eu || []) : (pack.danish || []);
      var rows = kilde.filter(function (org) {
        if (kat && org.category !== kat) return false;
        if (!q) return true;
        var hay = [org.name, org.acronym, org.city, org.country, org.country_code].join(" ").toLowerCase();
        return hay.indexOf(q) !== -1;
      });
      status.textContent = rows.length + " organisationer vises.";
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
    filtre.addEventListener("input", tegn);
    filtre.addEventListener("change", tegn);
    tegn();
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
      bars.innerHTML = "";
      var max = 0;
      rows.forEach(function (r) { if (r.listing_count > max) max = r.listing_count; });
      rows.slice(0, 8).forEach(function (r) {
        var row = el("div", "eu-data-pack-bar");
        row.appendChild(el("span", "eu-data-pack-bar-label", r.programme));
        var track = el("span", "eu-data-pack-bar-track");
        var fill = el("span", "eu-data-pack-bar-fill");
        fill.style.width = (max ? Math.max(4, Math.round((r.listing_count / max) * 100)) : 0) + "%";
        track.appendChild(fill);
        row.appendChild(track);
        row.appendChild(el("span", "eu-data-pack-bar-tal", danskTal(r.listing_count)));
        bars.appendChild(row);
      });
    }
    filtre.addEventListener("input", tegn);
    filtre.addEventListener("change", tegn);
    tegn();
    container.appendChild(kildeLinje(pack));
    var upd = opdateret(pack);
    if (upd) container.appendChild(upd);
  }

  var RENDER = { ted: renderTed, lobby: renderLobby, sanctions: renderSanctions };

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
