/**
 * The Euro Post edge worker.
 * Only `/` may 302 to an edition. Subpages never redirect.
 * Order: cookie, Accept-Language, IP country, hub.
 * Crawlers see the English hub.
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
  mt: "mt", ga: "ie", lb: "lu", en: "ie",
};

const SHARED_LANG_IP = {
  de: { AT: "at", LU: "lu" },
  el: { CY: "cy" },
  fr: { BE: "be", LU: "lu" },
  nl: { BE: "be" },
};

const CRAWLER_RE = /(googlebot|google-inspectiontool|storebot-google|bingbot|bingpreview|slurp|duckduckbot|baiduspider|yandex|facebookexternalhit|twitterbot|linkedinbot|applebot|gptbot|chatgpt-user|oai-searchbot|claudebot|claude-searchbot|claude-user|perplexitybot|perplexity-user|google-extended|applebot-extended|bytespider|ccbot|anthropic|semrush|ahrefs|mj12bot|dotbot|petalbot|ia_archiver|archive.org_bot|rogerbot|screaming frog)/i;

const CSP = "default-src 'self'; script-src 'self' 'unsafe-inline' https://www.googletagmanager.com https://www.google-analytics.com https://*.googletagmanager.com https://*.google-analytics.com https://static.cloudflareinsights.com; style-src 'self'; img-src 'self' data: https://www.google-analytics.com https://www.googletagmanager.com https://*.google-analytics.com https://*.googletagmanager.com; font-src 'self'; connect-src 'self' https://www.google-analytics.com https://*.google-analytics.com https://*.analytics.google.com https://www.googletagmanager.com https://*.googletagmanager.com https://cloudflareinsights.com https://*.cloudflareinsights.com; frame-ancestors 'self'; base-uri 'self'; form-action 'self'; object-src 'none'";

const HASHED_STATIC_RE = /^\/static\/.+\.[0-9a-f]{8,}\.(?:css|js)$/;
const HASHED_IMAGE_RE = /^\/billeder\/r\/[0-9a-f]{8,}\//;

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
  }).filter((x) => x.lang && x.lang !== "*").sort((a, b) => b.q - a.q).map((x) => x.lang);
}

function editionFromLanguage(tag, country) {
  const norm = tag.toLowerCase().replace("_", "-");
  const [primary, regionRaw] = norm.split("-");
  const region = (regionRaw || "").toUpperCase();
  const countryCode = (country || "").toUpperCase();
  if (primary === "sv" && region === "FI") return countryCode === "FI" ? "fi" : "se";
  if (region && COUNTRY_TO_CC[region]) {
    const cc = COUNTRY_TO_CC[region];
    const ed = EDITIONS[cc];
    if (ed.lang === primary || ((primary === "en" || primary === "ga") && cc === "ie")) return cc;
    const shared = SHARED_LANG_IP[primary] || {};
    if (shared[region]) return shared[region];
    if (primary === "de" && region === "LU") return "lu";
  }
  const shared = SHARED_LANG_IP[primary];
  if (shared && shared[countryCode]) return shared[countryCode];
  if (primary === "en") return "ie";
  return LANG_DEFAULT_CC[primary] || null;
}

function editionFromPath(pathname) {
  const parts = (pathname || "/").split("/").filter(Boolean);
  return parts[0] && EDITIONS[parts[0]] ? parts[0] : null;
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
    if (chosen === "hub") return { action: "hub", reason: "switcher-hub", clearCookie: true };
    if (EDITIONS[chosen]) {
      return { action: "redirect", cc: chosen, location: `/${chosen}/`, setCookie: chosen, reason: "switcher" };
    }
  }
  const cookieCc = parseCookie(cookie);
  if (cookieCc) return { action: "redirect", cc: cookieCc, location: `/${cookieCc}/`, reason: "cookie" };
  const countryCode = (country || "").toUpperCase();
  for (const lang of parseAcceptLanguage(acceptLanguage)) {
    const cc = editionFromLanguage(lang, countryCode || null);
    if (cc) return { action: "redirect", cc, location: `/${cc}/`, reason: "language" };
  }
  if (COUNTRY_TO_CC[countryCode]) {
    const cc = COUNTRY_TO_CC[countryCode];
    return { action: "redirect", cc, location: `/${cc}/`, reason: "geo" };
  }
  return { action: "hub", reason: "fallback" };
}

function cookieHeader(value, clear) {
  if (clear) return `${COOKIE}=; Path=/; Max-Age=0; SameSite=Lax; Secure`;
  return `${COOKIE}=${value}; Path=/; Max-Age=31536000; SameSite=Lax; Secure`;
}

function cacheControlFor(pathname, contentType) {
  if (HASHED_STATIC_RE.test(pathname) || HASHED_IMAGE_RE.test(pathname)) {
    return "public, max-age=31536000, immutable";
  }
  const ctype = (contentType || "").toLowerCase();
  if (ctype.includes("text/html") || pathname.endsWith("/") || pathname.endsWith(".html") || pathname === "/" || pathname === "") {
    return "public, max-age=60, must-revalidate";
  }
  return "public, max-age=0, must-revalidate";
}

export function applySiteHeaders(response, request, extra = {}) {
  const url = new URL(request.url);
  const headers = new Headers(response.headers);
  headers.set("Strict-Transport-Security", "max-age=31536000; includeSubDomains");
  headers.set("Content-Security-Policy", CSP);
  headers.set("X-Content-Type-Options", "nosniff");
  headers.set("Referrer-Policy", "strict-origin-when-cross-origin");
  headers.set("Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(), usb=()");
  headers.set("X-Frame-Options", "SAMEORIGIN");
  if (!headers.has("Cache-Control") || extra.forceCache) {
    headers.set("Cache-Control", extra.cacheControl || cacheControlFor(url.pathname, headers.get("Content-Type")));
  } else if (extra.cacheControl) {
    headers.set("Cache-Control", extra.cacheControl);
  } else {
    headers.set("Cache-Control", cacheControlFor(url.pathname, headers.get("Content-Type")));
  }
  if (extra.vary) headers.set("Vary", extra.vary);
  if (extra.setCookie) headers.append("Set-Cookie", cookieHeader(extra.setCookie, false));
  if (extra.clearCookie) headers.append("Set-Cookie", cookieHeader("", true));
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

function redirectResponse(decision, requestUrl) {
  const dest = new URL(decision.location, requestUrl);
  const headers = new Headers({
    Location: dest.toString(),
    "Cache-Control": "private, no-store",
    Vary: "Accept-Language, Cookie",
  });
  if (decision.setCookie) headers.append("Set-Cookie", cookieHeader(decision.setCookie, false));
  const bare = new Response(null, { status: 302, headers });
  return applySiteHeaders(bare, new Request(requestUrl), {
    cacheControl: "private, no-store",
    vary: "Accept-Language, Cookie",
  });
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
    if (url.protocol === "http:" && (url.hostname === "theeuropost.eu" || url.hostname === "www.theeuropost.eu")) {
      url.protocol = "https:";
      if (url.hostname === "www.theeuropost.eu") url.hostname = "theeuropost.eu";
      return applySiteHeaders(Response.redirect(url.toString(), 301), request);
    }
    if (url.hostname === "www.theeuropost.eu") {
      url.hostname = "theeuropost.eu";
      return applySiteHeaders(Response.redirect(url.toString(), 302), request);
    }
    const alias = aliasTarget(url.pathname);
    if (alias) {
      return applySiteHeaders(Response.redirect(new URL(alias, url).toString(), 301), request);
    }
    const ua = request.headers.get("User-Agent");
    const decision = chooseEdition({
      path: url.pathname,
      cookie: request.headers.get("Cookie"),
      country: request.headers.get("CF-IPCountry") || request.cf?.country,
      acceptLanguage: request.headers.get("Accept-Language"),
      userAgent: ua,
      query: url.search,
    });
    if (decision.action === "redirect") return redirectResponse(decision, url);
    const asset = await env.ASSETS.fetch(request);
    const extra = {};
    if (decision.clearCookie) extra.clearCookie = true;
    if (decision.action === "hub") extra.vary = "Accept-Language, Cookie";
    const visitCc = editionFromPath(url.pathname);
    if (visitCc && !isCrawler(ua) && parseCookie(request.headers.get("Cookie")) !== visitCc) {
      extra.setCookie = visitCc;
    }
    return applySiteHeaders(asset, request, extra);
  },
};
