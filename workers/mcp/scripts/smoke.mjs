#!/usr/bin/env node
/**
 * MCP Inspector-style smoke test.
 * Starts a local Streamable HTTP server with the same tools, then calls
 * initialize, tools/list, tools/call and resources/list.
 *
 * Optional: MCP_URL=https://.../mcp node scripts/smoke.mjs
 */
import { createServer as createHttpServer } from "node:http";
import { createMcpHandler } from "@modelcontextprotocol/server";
import { createServer } from "../src/server.js";

const liveUrl = process.env.MCP_URL || "";

async function rpc(url, body, sessionHeaders = {}) {
  const response = await fetch(url, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      ...sessionHeaders,
    },
    body: JSON.stringify(body),
  });
  const text = await response.text();
  let payload = text;
  if (text.startsWith("event:") || text.includes("data:")) {
    const line = text.split("\n").find((row) => row.startsWith("data:"));
    payload = line ? line.slice(5).trim() : text;
  }
  let json;
  try {
    json = JSON.parse(payload);
  } catch {
    json = { raw: text, status: response.status };
  }
  return { status: response.status, json, headers: response.headers };
}

async function withLocalServer(fn) {
  const handler = createMcpHandler(() => createServer({}, fetch), { responseMode: "json" });
  const server = createHttpServer(async (req, res) => {
    const chunks = [];
    for await (const chunk of req) chunks.push(chunk);
    const body = Buffer.concat(chunks);
    const request = new Request(`http://127.0.0.1${req.url}`, {
      method: req.method,
      headers: req.headers,
      body: req.method === "GET" || req.method === "HEAD" ? undefined : body,
    });
    const response = await handler.fetch(request);
    res.writeHead(response.status, Object.fromEntries(response.headers.entries()));
    res.end(Buffer.from(await response.arrayBuffer()));
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const { port } = server.address();
  try {
    await fn(`http://127.0.0.1:${port}/mcp`);
  } finally {
    await new Promise((resolve) => server.close(resolve));
    if (handler.close) await handler.close();
  }
}

async function run(url) {
  const init = await rpc(url, {
    jsonrpc: "2.0",
    id: 1,
    method: "initialize",
    params: {
      protocolVersion: "2025-03-26",
      capabilities: {},
      clientInfo: { name: "euro-post-smoke", version: "1.0.0" },
    },
  });
  if (init.status >= 400) {
    throw new Error(`initialize failed: ${init.status} ${JSON.stringify(init.json)}`);
  }
  const tools = await rpc(url, { jsonrpc: "2.0", id: 2, method: "tools/list", params: {} });
  const names = (tools.json.result?.tools || []).map((tool) => tool.name).sort();
  const expected = ["cite", "get_article", "latest_news", "list_editions", "query_eu_data", "search_articles"];
  for (const name of expected) {
    if (!names.includes(name)) throw new Error(`missing tool ${name}; got ${names.join(", ")}`);
  }
  const listed = await rpc(url, {
    jsonrpc: "2.0",
    id: 3,
    method: "tools/call",
    params: { name: "list_editions", arguments: {} },
  });
  const text = listed.json.result?.content?.[0]?.text || "";
  if (!text.includes("Europaposten") && !text.includes("editions")) {
    throw new Error(`list_editions returned unexpected payload: ${text.slice(0, 200)}`);
  }
  const resources = await rpc(url, { jsonrpc: "2.0", id: 4, method: "resources/list", params: {} });
  const uris = (resources.json.result?.resources || []).map((item) => item.uri);
  if (!uris.includes("europost://editions") || !uris.includes("europost://llms.txt")) {
    throw new Error(`missing resources: ${uris.join(", ")}`);
  }
  console.log("smoke ok:", names.join(", "));
}

if (liveUrl) {
  await run(liveUrl);
} else {
  await withLocalServer(run);
}
