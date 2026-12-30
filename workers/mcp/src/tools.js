import { editionList, resolveEdition } from "./editions.js";
import {
  fetchDataApi,
  loadArticle,
  loadCombinedIndex,
  loadEditionIndex,
  loadEditions,
} from "./data.js";

export const MARTS = [
  "eu_macro_panel",
  "eu_parliament_votes",
  "eu_energy_flows",
  "ted_dk_eu_tenders",
  "ted_procurement_summary",
  "eu_lobby_register_summary",
  "eu_sanctions_summary",
  "news_signals",
  "dim_country",
  "dim_organization",
  "bridge_org_signals",
];

const DATA_ENDPOINTS = new Set([
  "health",
  "catalog",
  "ontology",
  "datapackage",
  "signals",
  "mart",
  "openapi",
]);

function clampLimit(value, fallback, max) {
  const n = Number(value);
  if (!Number.isFinite(n) || n <= 0) return fallback;
  return Math.min(Math.floor(n), max);
}

function day(value) {
  if (!value) return "";
  return String(value).slice(0, 10);
}

function haystack(article) {
  return [
    article.title,
    article.summary,
    article.section,
    article.section_name,
    article.story,
    article.edition,
    article.slug,
    ...(article.tags || []),
  ]
    .filter(Boolean)
    .join(" ")
    .toLowerCase();
}

function matchesQuery(article, query) {
  if (!query) return true;
  const tokens = String(query)
    .toLowerCase()
    .split(/\s+/)
    .map((t) => t.trim())
    .filter(Boolean);
  const text = haystack(article);
  return tokens.every((token) => text.includes(token));
}

function inDateRange(article, dateFrom, dateTo) {
  const d = day(article.date);
  if (dateFrom && d < dateFrom) return false;
  if (dateTo && d > dateTo) return false;
  return true;
}

function filterArticles(articles, { query, country, lang, topic, section, date_from, date_to }) {
  const edition = resolveEdition(country);
  const topicValue = (topic || section || "").toLowerCase();
  return articles.filter((article) => {
    if (edition && article.cc !== edition.cc && article.country !== edition.country) return false;
    if (lang && String(article.lang).toLowerCase() !== String(lang).toLowerCase()) return false;
    if (topicValue) {
      const sectionHit = String(article.section || "").toLowerCase() === topicValue;
      const nameHit = String(article.section_name || "").toLowerCase() === topicValue;
      const tagHit = (article.tags || []).some((tag) => String(tag).toLowerCase() === topicValue);
      if (!sectionHit && !nameHit && !tagHit) return false;
    }
    if (!inDateRange(article, date_from, date_to)) return false;
    return matchesQuery(article, query);
  });
}

async function articlesFor(country, env, fetchImpl) {
  const edition = resolveEdition(country);
  if (edition) {
    const data = await loadEditionIndex(edition.cc, env, fetchImpl);
    return data.articles || [];
  }
  const data = await loadCombinedIndex(env, fetchImpl);
  return data.articles || [];
}

export function parseArticleRef({ url, slug, country }) {
  if (url) {
    let parsed;
    try {
      parsed = new URL(url);
    } catch {
      throw new Error("url must be an absolute https URL");
    }
    const host = parsed.hostname.replace(/^www\./, "");
    const parts = parsed.pathname.split("/").filter(Boolean);
    if (host === "europaposten.dk") {
      const slugPart = parts[0] === "kronik" || parts[0] === "artikler" ? parts[1] : parts[0];
      if (!slugPart) throw new Error("Could not read a slug from the URL");
      return { cc: "dk", slug: slugPart };
    }
    if (host === "theeuropost.eu") {
      if (parts.length >= 3 && parts[1] === "artikler") {
        return { cc: parts[0], slug: parts[2] };
      }
      throw new Error("URL must look like https://theeuropost.eu/<cc>/artikler/<slug>/");
    }
    throw new Error("URL must be on theeuropost.eu or europaposten.dk");
  }
  const edition = resolveEdition(country);
  if (!slug || !edition) {
    throw new Error("Provide url, or slug plus country");
  }
  return { cc: edition.cc, slug };
}

function articleMarkdown(article) {
  const lines = [
    `# ${article.title}`,
    "",
    `${article.edition} · ${day(article.date)}${article.updated ? ` · updated ${day(article.updated)}` : ""}`,
    `Canonical: ${article.canonical || article.url}`,
    "",
    article.summary || "",
    "",
    article.body || "",
  ];
  if (article.corrections && article.corrections.length) {
    lines.push("", "## Corrections", "");
    for (const item of article.corrections) {
      lines.push(`- ${item.date}: ${item.note}`);
    }
  }
  if (article.sources && article.sources.length) {
    lines.push("", "## Sources", "");
    for (const source of article.sources) {
      lines.push(`- ${source.title}: ${source.url}`);
    }
  }
  return lines.join("\n").trim() + "\n";
}

export function formatCitation(article) {
  const date = day(article.date);
  const outlet = article.edition || "The Euro Post";
  const url = article.canonical || article.url;
  return `${outlet}. "${article.title}." ${date}. ${url}`;
}

function slimCatalog(data) {
  if (!data || typeof data !== "object") return data;
  const tables = data.tables || data.gold || data.catalog || data;
  if (Array.isArray(tables)) {
    return {
      table_count: tables.length,
      tables: tables.map((row) => ({
        name: row.name || row.table || row.id,
        layer: row.layer || row.schema,
        rows: row.row_count || row.rows,
      })),
    };
  }
  if (tables && typeof tables === "object") {
    const names = Object.keys(tables);
    return { table_count: names.length, tables: names.slice(0, 80) };
  }
  return data;
}

function capPayload(data, maxChars = 80000) {
  const text = typeof data === "string" ? data : JSON.stringify(data);
  if (text.length <= maxChars) return data;
  return {
    truncated: true,
    note: "Response truncated. Narrow the query with country, limit or preview.",
    preview: text.slice(0, maxChars),
  };
}

export async function searchArticles(args, env, fetchImpl) {
  const limit = clampLimit(args.limit, 10, 50);
  const articles = await articlesFor(args.country, env, fetchImpl);
  const hits = filterArticles(articles, args).slice(0, limit);
  return { count: hits.length, articles: hits };
}

export async function latestNews(args, env, fetchImpl) {
  const limit = clampLimit(args.limit, 10, 50);
  const articles = await articlesFor(args.country, env, fetchImpl);
  const hits = [...articles].sort((a, b) => String(b.date).localeCompare(String(a.date))).slice(0, limit);
  return { count: hits.length, articles: hits };
}

export async function getArticle(args, env, fetchImpl) {
  const ref = parseArticleRef(args);
  const article = await loadArticle(ref.cc, ref.slug, env, fetchImpl);
  return {
    ...article,
    markdown: articleMarkdown(article),
    citation: formatCitation(article),
  };
}

export async function listEditions(env, fetchImpl) {
  const remote = await loadEditions(env, fetchImpl);
  if (remote && Array.isArray(remote.editions) && remote.editions.length === 27) return remote;
  return { site: "The Euro Post", editions: editionList(env.SITE_BASE || "https://theeuropost.eu") };
}

export async function citeArticle(args, env, fetchImpl) {
  const article = await getArticle(args, env, fetchImpl);
  return {
    citation: article.citation,
    outlet: article.edition,
    title: article.title,
    date: day(article.date),
    canonical: article.canonical || article.url,
    lang: article.lang,
    country: article.country,
  };
}

export async function queryEuData(args, env, fetchImpl) {
  const endpoint = String(args.endpoint || "catalog").toLowerCase();
  if (!DATA_ENDPOINTS.has(endpoint)) {
    throw new Error(`Unknown endpoint. Use one of: ${[...DATA_ENDPOINTS].join(", ")}`);
  }
  const params = new URLSearchParams();
  if (args.country) params.set("country", String(args.country).toUpperCase());
  if (args.format) params.set("format", args.format);
  if (args.limit != null) params.set("limit", String(clampLimit(args.limit, 50, 200)));
  if (args.offset != null) params.set("offset", String(Math.max(0, Number(args.offset) || 0)));
  if (args.preview) params.set("preview", "true");
  if (args.date_from) params.set("date_from", args.date_from);
  if (args.date_to) params.set("date_to", args.date_to);

  let path = "/v1/catalog";
  if (endpoint === "health") path = "/v1/health";
  if (endpoint === "ontology") path = "/v1/ontology";
  if (endpoint === "datapackage") path = "/v1/datapackage.json";
  if (endpoint === "signals") path = "/v1/signals/latest";
  if (endpoint === "openapi") path = "/openapi.json";
  if (endpoint === "mart") {
    const mart = String(args.mart || "");
    if (!MARTS.includes(mart)) {
      throw new Error(`Unknown mart. Use one of: ${MARTS.join(", ")}`);
    }
    if (!params.has("limit")) params.set("limit", "50");
    if (!params.has("format")) params.set("format", "json");
    path = `/v1/marts/${mart}`;
  }
  const qs = params.toString();
  const result = await fetchDataApi(qs ? `${path}?${qs}` : path, env, fetchImpl);
  let data = result.data;
  if (endpoint === "catalog") data = slimCatalog(data);
  return { source: result.url, endpoint, data: capPayload(data) };
}

export function textResult(payload) {
  const text = typeof payload === "string" ? payload : JSON.stringify(payload, null, 2);
  return { content: [{ type: "text", text }] };
}

export function errorResult(err) {
  return { content: [{ type: "text", text: err.message || String(err) }], isError: true };
}
