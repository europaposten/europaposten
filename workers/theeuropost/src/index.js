/**
 * The Euro Post edge worker.
 * Only `/` may 302 to an edition. Subpages never redirect.
 * Cookie overrides geo. Crawlers see the English hub.
 */
const COOKIE = "euro_post_edition";

const EDITIONS = {
  at: { country: "AT", lang: "de" }, be: { country: "BE", lang: "nl" },
  bg: { country: "BG", lang: "bg" }, hr: { country: "HR", lang: "hr" },
  cy: { country: "CY", lang: "el" }, cz: { country: "CZ", lang: "cs" },
  dk: { country: "DK", lang: "da" }, ee: { country: "EE", lang: "et" },
  fi: { country: "FI", lang: "fi" }, fr: { country: "FR", lang: "fr" },
  de: { country: "DE", lang: "de" }, gr: { country: "GR", lang: "el" },
  hu: { country: "HU", lang: "hu" }, ie: { country: "IE", lang: "en" },
  it: { country: "IT", lang: "it" }, lv: { country: "LV", lang: "lv" },
  lt: { country: "LT", lang: "lt" }, lu: { country: "LU", lang: "fr" },
  mt: { country: "MT", lang: "mt" }, nl: { country: "NL", lang: "nl" },
  pl: { country: "PL", lang: "pl" }, pt: { country: "PT", lang: "pt" },
  ro: { country: "RO", lang: "ro" }, sk: { country: "SK", lang: "sk" },
  si: { country: "SI", lang: "sl" }, es: { country: "ES", lang: "es" },
  se: { country: "SE", lang: "sv" },
};

const COUNTRY_TO_CC = Object.fromEntries(
  Object.entries(EDITIONS).map(([cc, ed]) => [ed.country, cc])
);

const LANG_DEFAULT_CC = {
  de: "de", fr: "fr", nl: "nl", el: "gr", da: "dk", sv: "se", fi: "fi",
  es: "es", it: "it", pt: "pt", pl: "pl", ro: "ro", cs: "cz", sk: "sk",
  sl: "si", hu: "hu", bg: "bg", hr: "hr", et: "ee", lv: "lv", lt: "lt",
  mt: "mt", ga: "ie", lb: "lu",
};

const CRAWLER_RE = /(googlebot|google-inspectiontool|storebot-google|bingbot|bingpreview|slurp|duckduckbot|baiduspider|yandex|facebookexternalhit|twitterbot|linkedinbot|applebot|gptbot|chatgpt-user|oai-searchbot|claudebot|claude-searchbot|claude-user|perplexitybot|perplexity-user|google-extended|applebot-extended|bytespider|ccbot|anthropic|semrush|ahrefs|mj12bot|dotbot|petalbot|ia_archiver|archive.org_bot|rogerbot|screaming frog)/i;

function isCrawler(ua) {
  return Boolean(ua && CRAWLER_RE.test(ua));
}

function parseCookie(header) {
  if (!header) return null;
  for (const part of header.split(";")) {
    const [k, ...rest] = part.trim().split("=");
    if (k === COOKIE) {
      const cc = rest.join("=").trim().toLowerCase();
      return EDITIONS[cc] ? cc : null;
    }
  }
  return null;
}

function parseAcceptLanguage(header) {
  if (!header) return [];
  return header.split(",").map((raw) => {
    const piece = raw.trim();
    const [lang, ...params] = piece.split(";");
    let q = 1;
    for (const p of params) {
      const t = p.trim();
      if (t.startsWith("q=")) {
        const n = Number(t.slice(2));
        q = Number.isFinite(n) ? n : 0;
      }
    }
    return { q, lang: (lang || "").trim().toLowerCase() };
  }).filter((x) => x.lang).sort((a, b) => b.q - a.q).map((x) => x.lang);
}

function editionFromLanguage(tag, country) {
  const norm = tag.toLowerCase().replace("_", "-");
  const [primary, regionRaw] = norm.split("-");
  const region = (regionRaw || "").toUpperCase();
  if (region && COUNTRY_TO_CC[region]) {
    const cc = COUNTRY_TO_CC[region];
    const ed = EDITIONS[cc];
    if (ed.lang === primary || ((primary === "en" || primary === "ga") && cc === "ie")) return cc;
  }
  if (country && COUNTRY_TO_CC[country]) {
    const cc = COUNTRY_TO_CC[country];
    if (EDITIONS[cc].lang === primary) return cc;
  }
  if (primary === "en") return null;
  return LANG_DEFAULT_CC[primary] || null;
}

export function chooseEdition({ path, cookie, country, acceptLanguage, userAgent, query }) {
  const pathOnly = (path || "/").split("?")[0];
  if (pathOnly !== "/" && pathOnly !== "") {
    return { action: "pass", reason: "subpage" };
  }
  if (isCrawler(userAgent)) return { action: "hub", reason: "crawler" };
  if (query) {
    const params = new URLSearchParams(query.startsWith("?") ? query.slice(1) : query);
    const chosen = (params.get("edition") || "").toLowerCase();
    if (EDITIONS[chosen]) {
      return { action: "redirect", cc: chosen, location: `/${chosen}/`, setCookie: chosen, reason: "switcher" };
    }
  }
  const cookieCc = parseCookie(cookie);
  if (cookieCc) return { action: "redirect", cc: cookieCc, location: `/${cookieCc}/`, reason: "cookie" };
  const countryCode = (country || "").toUpperCase();
  if (COUNTRY_TO_CC[countryCode]) {
    const cc = COUNTRY_TO_CC[countryCode];
    return { action: "redirect", cc, location: `/${cc}/`, reason: "geo" };
  }
  for (const lang of parseAcceptLanguage(acceptLanguage)) {
    const cc = editionFromLanguage(lang, countryCode || null);
    if (cc) return { action: "redirect", cc, location: `/${cc}/`, reason: "language" };
  }
  return { action: "hub", reason: "fallback" };
}

function redirectResponse(decision, requestUrl) {
  const dest = new URL(decision.location, requestUrl);
  const headers = new Headers({
    Location: dest.toString(),
    "Cache-Control": "private, no-store",
    Vary: "Cookie, Accept-Language, CF-IPCountry",
  });
  if (decision.setCookie) {
    headers.append(
      "Set-Cookie",
      `${COOKIE}=${decision.setCookie}; Path=/; Max-Age=31536000; SameSite=Lax`
    );
  }
  return new Response(null, { status: 302, headers });
}

export function aliasTarget(pathname) {
  let path = pathname || "/";
  if (!path.endsWith("/") && !path.split("/").pop().includes(".")) path += "/";
  if (path === "/om/" || path === "/about/") return "/";
  const parts = path.split("/").filter(Boolean);
  if (parts.length === 2 && EDITIONS[parts[0]] && (parts[1] === "om" || parts[1] === "about")) {
    if (parts[0] === "dk") return "https://europaposten.dk/om-os/";
    return `/${parts[0]}/om-os/`;
  }
  return null;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    // Altid HTTPS: http-adresser sendes videre til https (ellers viser Safari "Ikke sikker").
    if (url.protocol === "http:" && (url.hostname === "theeuropost.eu" || url.hostname === "www.theeuropost.eu")) {
      url.protocol = "https:";
      if (url.hostname === "www.theeuropost.eu") url.hostname = "theeuropost.eu";
      return Response.redirect(url.toString(), 301);
    }
    if (url.hostname === "www.theeuropost.eu") {
      url.hostname = "theeuropost.eu";
      return Response.redirect(url.toString(), 302);
    }
    const alias = aliasTarget(url.pathname);
    if (alias) {
      return Response.redirect(new URL(alias, url).toString(), 301);
    }
    const decision = chooseEdition({
      path: url.pathname,
      cookie: request.headers.get("Cookie"),
      country: request.headers.get("CF-IPCountry") || request.cf?.country,
      acceptLanguage: request.headers.get("Accept-Language"),
      userAgent: request.headers.get("User-Agent"),
      query: url.search,
    });
    if (decision.action === "redirect") return redirectResponse(decision, url);
    return env.ASSETS.fetch(request);
  },
};
