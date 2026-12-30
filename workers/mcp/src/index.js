import { createMcpHandler } from "agents/mcp/server";
import { discoveryResponse } from "./discovery.js";
import { createServer } from "./server.js";

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Accept, MCP-Protocol-Version, Mcp-Session-Id, Last-Event-ID",
  "Access-Control-Expose-Headers": "Mcp-Session-Id, MCP-Protocol-Version",
};

const localHits = new Map();

function clientIp(request) {
  return request.headers.get("CF-Connecting-IP") || request.headers.get("X-Forwarded-For") || "local";
}

function hostAllowed(hostname) {
  const host = (hostname || "").toLowerCase();
  return (
    host === "mcp.theeuropost.eu" ||
    host === "localhost" ||
    host === "127.0.0.1" ||
    host.endsWith(".workers.dev")
  );
}

async function rateLimit(request, env) {
  const key = clientIp(request);
  if (env.MCP_RATE_LIMITER && typeof env.MCP_RATE_LIMITER.limit === "function") {
    const { success } = await env.MCP_RATE_LIMITER.limit({ key });
    return success;
  }
  const now = Date.now();
  const windowMs = 60_000;
  const hits = (localHits.get(key) || []).filter((t) => now - t < windowMs);
  if (hits.length >= 120) {
    localHits.set(key, hits);
    return false;
  }
  hits.push(now);
  localHits.set(key, hits);
  return true;
}

function withCors(response) {
  const headers = new Headers(response.headers);
  for (const [key, value] of Object.entries(CORS)) headers.set(key, value);
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

function landing() {
  const body = `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<title>The Euro Post MCP</title>
<h1>The Euro Post MCP</h1>
<p>Public read-only MCP server. Endpoint: <code>/mcp</code>.</p>
<p>Setup: <a href="https://theeuropost.eu/mcp/">theeuropost.eu/mcp/</a> and <a href="https://europaposten.dk/mcp/">europaposten.dk/mcp/</a>.</p>
</html>`;
  return new Response(body, {
    headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=300", ...CORS },
  });
}

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (!hostAllowed(url.hostname)) {
      return withCors(new Response("Forbidden host", { status: 403 }));
    }
    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: CORS });
    }
    if (!(await rateLimit(request, env))) {
      return withCors(new Response("Rate limit exceeded", { status: 429, headers: { "Retry-After": "60" } }));
    }
    if (url.pathname === "/" || url.pathname === "") {
      return landing();
    }
    const discovery = discoveryResponse(url.pathname);
    if (discovery) return discovery;
    if (url.pathname === "/health") {
      return withCors(
        new Response(JSON.stringify({ status: "ok", server: "the-euro-post-mcp" }), {
          headers: { "Content-Type": "application/json", "Cache-Control": "no-store" },
        }),
      );
    }

    const handler = createMcpHandler(() => createServer(env), {
      route: "/mcp",
      corsOptions: { origin: "*" },
      allowedHostnames: [url.hostname],
      allowedOriginHostnames: "*",
      responseMode: "json",
    });
    const response = await handler(request, env, ctx);
    const headers = new Headers(response.headers);
    if (request.method === "GET") headers.set("Cache-Control", "public, max-age=60");
    return withCors(new Response(response.body, { status: response.status, statusText: response.statusText, headers }));
  },
};
