/* Cookie-samtykke og Google Analytics 4 for theeuropost.eu.
   GA4 indlæses først, når den besøgende har trykket "Accepter statistik".
   Før det hentes intet fra Google, og der sættes ingen cookies.
   Valget gemmes i localStorage (euro-post-cookie-samtykke) og kan ændres via
   cookielinket i sidefoden. */
(function () {
  "use strict";
  var NOEGLE = "euro-post-cookie-samtykke";
  var script = document.currentScript;
  var MAALE_ID = script ? script.getAttribute("data-maale-id") : "";
  var banner = document.getElementById("cookie-banner");
  if (!banner || !MAALE_ID) return;

  var gaIndlaest = false;

  function laesValg() {
    try {
      var v = window.localStorage.getItem(NOEGLE);
      if (!v) return null;
      var o = JSON.parse(v);
      return o && (o.valg === "ja" || o.valg === "nej") ? o.valg : null;
    } catch (e) {
      return null;
    }
  }

  function gemValg(valg) {
    try {
      window.localStorage.setItem(NOEGLE, JSON.stringify({ valg: valg, tid: new Date().toISOString() }));
    } catch (e) { /* localStorage utilgængelig: valget gælder kun for denne sidevisning */ }
  }

  function gtag() { window.dataLayer.push(arguments); }

  function indlaesGA() {
    if (gaIndlaest) {
      gtag("consent", "update", { analytics_storage: "granted" });
      return;
    }
    gaIndlaest = true;
    window.dataLayer = window.dataLayer || [];
    // Google Consent Mode v2: alt afvist som udgangspunkt, kun statistik tillades.
    gtag("consent", "default", {
      ad_storage: "denied",
      ad_user_data: "denied",
      ad_personalization: "denied",
      analytics_storage: "denied"
    });
    gtag("consent", "update", { analytics_storage: "granted" });
    gtag("js", new Date());
    var params = {
      edition: script.getAttribute("data-edition") || "hub",
      edition_language: script.getAttribute("data-language") || document.documentElement.lang
    };
    gtag("set", params);
    gtag("config", MAALE_ID, {
      allow_google_signals: false,
      allow_ad_personalization_signals: false,
      send_page_view: false
    });
    // Én sidevisning pr. side, først efter samtykke.
    gtag("event", "page_view", {
      send_to: MAALE_ID,
      edition: params.edition,
      edition_language: params.edition_language,
      page_location: window.location.href,
      page_title: document.title
    });
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtag/js?id=" + encodeURIComponent(MAALE_ID);
    document.head.appendChild(s);
  }

  function sletGACookies() {
    var vaert = window.location.hostname;
    var dele = vaert.split(".");
    var domaener = ["", vaert, "." + vaert];
    if (dele.length > 2) {
      var rod = dele.slice(-2).join(".");
      domaener.push(rod, "." + rod);
    }
    var navne = document.cookie.split(";").map(function (c) { return c.split("=")[0].trim(); })
      .filter(function (n) { return n === "_ga" || n.indexOf("_ga_") === 0 || n === "_gid" || n.indexOf("_gat") === 0; });
    navne.forEach(function (n) {
      domaener.forEach(function (d) {
        document.cookie = n + "=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/" + (d ? "; domain=" + d : "");
      });
    });
  }

  function stopGA() {
    window["ga-disable-" + MAALE_ID] = true;
    if (gaIndlaest) gtag("consent", "update", { analytics_storage: "denied" });
    sletGACookies();
  }

  function visBanner(flytFokus) {
    banner.hidden = false;
    if (flytFokus) {
      var h = document.getElementById("cookie-banner-titel");
      if (h) h.focus();
    }
  }

  function skjulBanner() { banner.hidden = true; }

  function accepter() {
    gemValg("ja");
    window["ga-disable-" + MAALE_ID] = false;
    indlaesGA();
    skjulBanner();
  }

  function afvis() {
    gemValg("nej");
    stopGA();
    skjulBanner();
    // Var GA allerede indlæst i denne sidevisning, genindlæses siden, så scriptet ikke kører videre.
    if (gaIndlaest) window.location.reload();
  }

  banner.querySelector("[data-cookie-accepter]").addEventListener("click", accepter);
  banner.querySelector("[data-cookie-afvis]").addEventListener("click", afvis);

  Array.prototype.forEach.call(document.querySelectorAll("[data-cookie-indstillinger]"), function (el) {
    el.hidden = false;
    el.addEventListener("click", function (e) {
      e.preventDefault();
      visBanner(true);
    });
  });

  var valg = laesValg();
  if (valg === "ja") {
    indlaesGA();
  } else if (valg === null) {
    visBanner(false);
  }
})();
