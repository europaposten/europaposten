export const SERVER_NAME = "io.github.europaposten/euro-post";
export const SERVER_VERSION = "1.0.0";
export const MCP_URL = "https://mcp.theeuropost.eu/mcp";
export const CARD_URL = "https://mcp.theeuropost.eu/mcp/server-card";
export const DESCRIPTION = "Read-only news and EU data from The Euro Post and Europaposten.";

export const TOOLS = [
  {
    name: "search_articles",
    description: "Search published articles by query, country, language, section and date.",
    inputSchema: {
      type: "object",
      properties: {
        query: { type: "string" },
        country: { type: "string" },
        lang: { type: "string" },
        topic: { type: "string" },
        section: { type: "string" },
        date_from: { type: "string" },
        date_to: { type: "string" },
        limit: { type: "integer" },
      },
    },
  },
  {
    name: "get_article",
    description: "Fetch one article as markdown, with sources, corrections and canonical URL.",
    inputSchema: {
      type: "object",
      properties: {
        url: { type: "string" },
        slug: { type: "string" },
        country: { type: "string" },
      },
    },
  },
  {
    name: "latest_news",
    description: "List the newest published articles, optionally for one country.",
    inputSchema: {
      type: "object",
      properties: { country: { type: "string" }, limit: { type: "integer" } },
    },
  },
  {
    name: "list_editions",
    description: "List the 27 national editions with local names and URLs.",
    inputSchema: { type: "object", properties: {} },
  },
  {
    name: "query_eu_data",
    description: "Read the open EU data API: votes, grants, Eurostat series and related tables.",
    inputSchema: {
      type: "object",
      properties: {
        endpoint: { type: "string" },
        mart: { type: "string" },
        country: { type: "string" },
        limit: { type: "integer" },
      },
    },
  },
  {
    name: "cite",
    description: "Return a citation with local outlet name, title, date and canonical URL.",
    inputSchema: {
      type: "object",
      properties: {
        url: { type: "string" },
        slug: { type: "string" },
        country: { type: "string" },
      },
    },
  },
];

export function officialServerCard() {
  return {
    $schema: "https://static.modelcontextprotocol.io/schemas/v1/server-card.schema.json",
    name: SERVER_NAME,
    title: "The Euro Post",
    description: DESCRIPTION,
    version: SERVER_VERSION,
    websiteUrl: "https://theeuropost.eu/mcp/",
    repository: {
      url: "https://github.com/europaposten/europaposten",
      source: "github",
      id: "1407040004",
      subfolder: "workers/mcp",
    },
    remotes: [
      {
        type: "streamable-http",
        url: MCP_URL,
        supportedProtocolVersions: ["2026-07-28", "2025-11-25", "2025-06-18", "2025-03-26"],
      },
    ],
  };
}

export function smitheryServerCard() {
  return {
    serverInfo: { name: "The Euro Post", version: SERVER_VERSION },
    authentication: { required: false, schemes: [] },
    tools: TOOLS,
    resources: [
      { uri: "europost://editions", name: "editions", mimeType: "application/json" },
      { uri: "europost://llms.txt", name: "llms", mimeType: "text/plain" },
    ],
    prompts: [],
  };
}

export function aiCatalog() {
  return {
    specVersion: "1.0",
    host: {
      identifier: "https://mcp.theeuropost.eu",
      displayName: "The Euro Post",
      documentationUrl: "https://theeuropost.eu/mcp/",
    },
    entries: [
      {
        identifier: "urn:air:mcp.theeuropost.eu:mcp:euro-post",
        type: "application/mcp-server-card+json",
        url: CARD_URL,
        displayName: "The Euro Post",
        description: DESCRIPTION,
      },
    ],
  };
}

export function discoveryResponse(pathname) {
  const path = pathname.replace(/\/$/, "") || "/";
  if (path === "/.well-known/ai-catalog.json") {
    return jsonResponse(aiCatalog(), "application/ai-catalog+json");
  }
  if (path === "/.well-known/mcp/server-card.json") {
    return jsonResponse(smitheryServerCard(), "application/json");
  }
  if (path === "/mcp/server-card" || path === "/mcp/server-card.json" || path === "/server-card") {
    return jsonResponse(officialServerCard(), "application/mcp-server-card+json");
  }
  return null;
}

function jsonResponse(data, type) {
  return new Response(JSON.stringify(data, null, 2) + "\n", {
    headers: {
      "Content-Type": `${type}; charset=utf-8`,
      "Cache-Control": "public, max-age=300",
      "Access-Control-Allow-Origin": "*",
    },
  });
}
