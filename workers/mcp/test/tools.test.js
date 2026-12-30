import assert from "node:assert/strict";
import test from "node:test";
import { clearMemoryCache } from "../src/data.js";
import {
  citeArticle,
  getArticle,
  latestNews,
  listEditions,
  parseArticleRef,
  queryEuData,
  searchArticles,
} from "../src/tools.js";
import { SERVER_INSTRUCTIONS, createServer } from "../src/server.js";

const articles = [
  {
    title: "Deutschland lag 2023 bei 131 Kilo",
    summary: "Lebensmittelabfälle in Deutschland",
    lang: "de",
    country: "DE",
    cc: "de",
    edition: "Die Europapost",
    date: "2026-12-30T08:00:00+01:00",
    section: "klima-miljoe",
    section_name: "Klima",
    tags: ["klima-miljoe"],
    slug: "deutschland-lebensmittelverschwendung-131-kg",
    url: "https://theeuropost.eu/de/artikler/deutschland-lebensmittelverschwendung-131-kg/",
    canonical: "https://theeuropost.eu/de/artikler/deutschland-lebensmittelverschwendung-131-kg/",
    sources: [{ title: "Eurostat", url: "https://ec.europa.eu/eurostat" }],
  },
  {
    title: "Dansk artikel om madspild",
    summary: "Tal for Danmark",
    lang: "da",
    country: "DK",
    cc: "dk",
    edition: "Europaposten",
    date: "2026-12-29T09:00:00+01:00",
    section: "klima-miljoe",
    section_name: "Klima og miljø",
    tags: ["klima-miljoe"],
    slug: "dansk-madspild",
    url: "https://europaposten.dk/artikler/dansk-madspild/",
    canonical: "https://europaposten.dk/artikler/dansk-madspild/",
    sources: [{ title: "Eurostat", url: "https://ec.europa.eu/eurostat" }],
  },
];

function mockFetch(url) {
  const href = String(url);
  const json = (data) =>
    Promise.resolve(new Response(JSON.stringify(data), { status: 200, headers: { "Content-Type": "application/json" } }));
  if (href.endsWith("/api/articles.json") && href.includes("theeuropost.eu")) {
    return json({ articles });
  }
  if (href.endsWith("/de/articles.json")) return json({ articles: [articles[0]] });
  if (href.endsWith("/dk/articles.json")) return json({ articles: [articles[1]] });
  if (href.includes("/api/article/de/deutschland-lebensmittelverschwendung-131-kg.json")) {
    return json({
      ...articles[0],
      body: "131 Kilo Lebensmittelabfälle pro Kopf.",
      corrections: [{ date: "2026-12-30", note: "Zahl präzisiert." }],
    });
  }
  if (href.includes("/api/article/dansk-madspild.json") || href.includes("/api/article/dk/dansk-madspild.json")) {
    return json({ ...articles[1], body: "Dansk brødtekst.", corrections: [] });
  }
  if (href.endsWith("/api/editions.json")) {
    return json({ editions: Array.from({ length: 27 }, (_, i) => ({ cc: String(i) })) });
  }
  if (href.includes("/v1/health")) return json({ status: "ok" });
  if (href.includes("/v1/marts/eu_parliament_votes")) return json({ rows: [{ country: "DK" }] });
  if (href.includes("/v1/catalog")) return json({ tables: [{ name: "eu_macro_panel" }] });
  return Promise.resolve(new Response("missing", { status: 404 }));
}

test.beforeEach(() => clearMemoryCache());

test("search_articles filters by query and country", async () => {
  const result = await searchArticles({ query: "Lebensmittelabfälle", country: "de" }, {}, mockFetch);
  assert.equal(result.count, 1);
  assert.equal(result.articles[0].lang, "de");
});

test("latest_news returns newest first", async () => {
  const result = await latestNews({ limit: 1 }, {}, mockFetch);
  assert.equal(result.articles[0].cc, "de");
});

test("get_article returns markdown in the article language", async () => {
  const article = await getArticle(
    { url: "https://theeuropost.eu/de/artikler/deutschland-lebensmittelverschwendung-131-kg/" },
    {},
    mockFetch,
  );
  assert.match(article.markdown, /131 Kilo/);
  assert.match(article.markdown, /Canonical:/);
  assert.match(article.markdown, /Zahl präzisiert/);
});

test("cite uses local outlet name and canonical URL", async () => {
  const cited = await citeArticle({ slug: "dansk-madspild", country: "dk" }, {}, mockFetch);
  assert.equal(cited.outlet, "Europaposten");
  assert.equal(cited.canonical, "https://europaposten.dk/artikler/dansk-madspild/");
  assert.match(cited.citation, /Europaposten/);
});

test("list_editions falls back to the bundled 27 editions", async () => {
  const listed = await listEditions({}, async () => new Response("no", { status: 500 }));
  assert.equal(listed.editions.length, 27);
  assert.equal(listed.editions.find((ed) => ed.cc === "dk").name, "Europaposten");
});

test("query_eu_data proxies a parliament votes mart", async () => {
  const result = await queryEuData({ endpoint: "mart", mart: "eu_parliament_votes", country: "DK" }, {}, mockFetch);
  assert.equal(result.endpoint, "mart");
  assert.deepEqual(result.data.rows[0].country, "DK");
});

test("parseArticleRef reads Danish and Euro Post URLs", () => {
  assert.deepEqual(parseArticleRef({ url: "https://europaposten.dk/artikler/dansk-madspild/" }), {
    cc: "dk",
    slug: "dansk-madspild",
  });
  assert.deepEqual(
    parseArticleRef({ url: "https://theeuropost.eu/de/artikler/deutschland-lebensmittelverschwendung-131-kg/" }),
    { cc: "de", slug: "deutschland-lebensmittelverschwendung-131-kg" },
  );
});

test("server instructions tell models to cite canonical links", () => {
  assert.match(SERVER_INSTRUCTIONS, /canonical URL/);
  const server = createServer({}, mockFetch);
  assert.ok(server);
});
