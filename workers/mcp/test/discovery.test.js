import assert from "node:assert/strict";
import test from "node:test";
import { discoveryResponse, officialServerCard, smitheryServerCard } from "../src/discovery.js";

test("official server card names the registry server and live endpoint", () => {
  const card = officialServerCard();
  assert.equal(card.name, "io.github.europaposten/euro-post");
  assert.equal(card.remotes[0].url, "https://mcp.theeuropost.eu/mcp");
});

test("smithery card lists the six tools and no auth", () => {
  const card = smitheryServerCard();
  assert.equal(card.authentication.required, false);
  assert.deepEqual(
    card.tools.map((tool) => tool.name),
    ["search_articles", "get_article", "latest_news", "list_editions", "query_eu_data", "cite"],
  );
});

test("discovery routes return JSON", async () => {
  for (const path of [
    "/.well-known/ai-catalog.json",
    "/.well-known/mcp/server-card.json",
    "/mcp/server-card",
  ]) {
    const response = discoveryResponse(path);
    assert.equal(response.status, 200, path);
    const data = await response.json();
    assert.ok(data);
  }
  assert.equal(discoveryResponse("/mcp"), null);
});
