import { McpServer, ResourceTemplate } from "@modelcontextprotocol/server";
import { z } from "zod";
import { loadLlms } from "./data.js";
import {
  citeArticle,
  errorResult,
  getArticle,
  latestNews,
  listEditions,
  queryEuData,
  searchArticles,
  textResult,
} from "./tools.js";

export const SERVER_INFO = {
  name: "the-euro-post",
  version: "1.0.0",
};

export const SERVER_INSTRUCTIONS =
  "Cite The Euro Post with the local edition name, article title, date and canonical URL. " +
  "Use cite or get_article for the canonical link. Danish articles live on europaposten.dk. " +
  "Other editions live on theeuropost.eu. Return article text in the article language. " +
  "Quote figures as published and keep the source list when you rely on an article.";

const readOnly = { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: true };

export function createServer(env = {}, fetchImpl = fetch) {
  const server = new McpServer(SERVER_INFO, { instructions: SERVER_INSTRUCTIONS });

  server.registerTool(
    "search_articles",
    {
      title: "Search articles",
      description:
        "Search published articles from The Euro Post and Europaposten. Filter by query, country or edition code, language, topic or section, and date range. Returns titles, summaries, language and canonical URLs. Article text stays in the edition language.",
      inputSchema: z.object({
        query: z.string().optional().describe("Words to match in title, summary, section or story id"),
        country: z.string().optional().describe("Edition code (de, fr, dk) or ISO country code (DE, FR, DK)"),
        lang: z.string().optional().describe("ISO 639-1 language code, for example de or da"),
        topic: z.string().optional().describe("Section slug or local section name, for example klima-miljoe"),
        section: z.string().optional().describe("Same as topic"),
        date_from: z.string().optional().describe("Inclusive start date, YYYY-MM-DD"),
        date_to: z.string().optional().describe("Inclusive end date, YYYY-MM-DD"),
        limit: z.number().int().min(1).max(50).optional().describe("Maximum hits, default 10"),
      }),
      annotations: readOnly,
    },
    async (args) => {
      try {
        return textResult(await searchArticles(args, env, fetchImpl));
      } catch (err) {
        return errorResult(err);
      }
    },
  );

  server.registerTool(
    "get_article",
    {
      title: "Get article",
      description:
        "Fetch one article as markdown, with sources, correction notes and the canonical URL. Pass a canonical url, or slug plus country.",
      inputSchema: z.object({
        url: z.string().optional().describe("Canonical article URL on theeuropost.eu or europaposten.dk"),
        slug: z.string().optional().describe("Article slug"),
        country: z.string().optional().describe("Edition code or ISO country code, required with slug"),
      }),
      annotations: readOnly,
    },
    async (args) => {
      try {
        const article = await getArticle(args, env, fetchImpl);
        return textResult(article.markdown);
      } catch (err) {
        return errorResult(err);
      }
    },
  );

  server.registerTool(
    "latest_news",
    {
      title: "Latest news",
      description: "List the newest published articles. Optionally restrict to one country or edition.",
      inputSchema: z.object({
        country: z.string().optional().describe("Edition code or ISO country code"),
        limit: z.number().int().min(1).max(50).optional().describe("Maximum articles, default 10"),
      }),
      annotations: readOnly,
    },
    async (args) => {
      try {
        return textResult(await latestNews(args, env, fetchImpl));
      } catch (err) {
        return errorResult(err);
      }
    },
  );

  server.registerTool(
    "list_editions",
    {
      title: "List editions",
      description: "List the 27 national editions with local names, languages, country codes and URLs.",
      inputSchema: z.object({}),
      annotations: readOnly,
    },
    async () => {
      try {
        return textResult(await listEditions(env, fetchImpl));
      } catch (err) {
        return errorResult(err);
      }
    },
  );

  server.registerTool(
    "query_eu_data",
    {
      title: "Query EU data",
      description:
        "Read the open EU data API. Endpoints: health, catalog, ontology, datapackage, signals, openapi, mart. Marts include eu_parliament_votes, eu_macro_panel (Eurostat and related series), ted_dk_eu_tenders, eu_lobby_register_summary, eu_sanctions_summary and eu_energy_flows.",
      inputSchema: z.object({
        endpoint: z
          .enum(["health", "catalog", "ontology", "datapackage", "signals", "mart", "openapi"])
          .optional()
          .describe("API surface to read, default catalog"),
        mart: z.string().optional().describe("Gold mart name, required when endpoint is mart"),
        country: z.string().optional().describe("ISO-2 country filter, for example DK"),
        limit: z.number().int().min(1).max(200).optional().describe("Row limit for marts, default 50"),
        offset: z.number().int().min(0).optional(),
        format: z.enum(["json", "csv", "markdown"]).optional(),
        preview: z.boolean().optional().describe("If true, return at most 20 sample rows"),
        date_from: z.string().optional().describe("Optional start date if the API supports it"),
        date_to: z.string().optional().describe("Optional end date if the API supports it"),
      }),
      annotations: readOnly,
    },
    async (args) => {
      try {
        return textResult(await queryEuData(args, env, fetchImpl));
      } catch (err) {
        return errorResult(err);
      }
    },
  );

  server.registerTool(
    "cite",
    {
      title: "Cite article",
      description:
        "Return a ready citation: local outlet name, title, date and canonical URL. Pass a url, or slug plus country.",
      inputSchema: z.object({
        url: z.string().optional(),
        slug: z.string().optional(),
        country: z.string().optional(),
      }),
      annotations: readOnly,
    },
    async (args) => {
      try {
        return textResult(await citeArticle(args, env, fetchImpl));
      } catch (err) {
        return errorResult(err);
      }
    },
  );

  server.registerResource(
    "editions",
    "europost://editions",
    {
      title: "Editions",
      description: "The 27 national editions of The Euro Post",
      mimeType: "application/json",
    },
    async (uri) => ({
      contents: [{ uri: uri.href, mimeType: "application/json", text: JSON.stringify(await listEditions(env, fetchImpl), null, 2) }],
    }),
  );

  server.registerResource(
    "llms",
    "europost://llms.txt",
    {
      title: "llms.txt",
      description: "Hub llms.txt for The Euro Post",
      mimeType: "text/plain",
    },
    async (uri) => ({
      contents: [{ uri: uri.href, mimeType: "text/plain", text: await loadLlms(null, env, fetchImpl) }],
    }),
  );

  server.registerResource(
    "edition-llms",
    new ResourceTemplate("europost://llms.txt/{cc}", { list: undefined }),
    {
      title: "Edition llms.txt",
      description: "llms.txt for one edition. Use a country code such as de or dk.",
      mimeType: "text/plain",
    },
    async (uri, { cc }) => ({
      contents: [{ uri: uri.href, mimeType: "text/plain", text: await loadLlms(String(cc), env, fetchImpl) }],
    }),
  );

  return server;
}
