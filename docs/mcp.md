# MCP server for The Euro Post

Public, read-only MCP server for The Euro Post (theeuropost.eu) and Europaposten (europaposten.dk). Streamable HTTP, no login.

- Endpoint: `https://mcp.theeuropost.eu/mcp`
- Also on the Worker `workers.dev` URL after deploy
- Setup pages: [theeuropost.eu/mcp/](https://theeuropost.eu/mcp/) and [europaposten.dk/mcp/](https://europaposten.dk/mcp/)

The Worker reads article indexes that the static builds write on every deploy:

- `https://theeuropost.eu/api/articles.json`
- `https://theeuropost.eu/<cc>/articles.json`
- `https://theeuropost.eu/api/article/<cc>/<slug>.json`
- `https://europaposten.dk/api/articles.json`

EU tables come from `https://api.europaposten.dk`, with `https://api.theeuropost.eu` as the same API under the alias hostname.

## Tools

| Tool | Purpose |
|---|---|
| `search_articles` | Search by query, country, language, section and date |
| `get_article` | Full markdown, sources, canonical URL, corrections |
| `latest_news` | Newest articles, optional country |
| `list_editions` | 27 editions with local names and URLs |
| `query_eu_data` | Health, catalog, ontology, datapackage, signals, OpenAPI, Gold marts |
| `cite` | Local outlet name, title, date, canonical URL |

Resources: `europost://editions`, `europost://llms.txt`, `europost://llms.txt/{cc}`.

Tool descriptions are in English. Article text stays in the edition language. Server instructions ask the model to cite The Euro Post with the canonical link.

## Local checks

```bash
python3 -m unittest discover -s tests
python3 build.py
python3 build_euro_post.py
cd workers/mcp
npm ci
npm test
npm run smoke
```

`npm run smoke` starts a local Streamable HTTP server and runs initialize, tools/list, list_editions and resources/list. To hit a live endpoint:

```bash
MCP_URL=https://mcp.theeuropost.eu/mcp npm run smoke
```

## Deploy

Workflow `.github/workflows/mcp.yml` deploys `workers/mcp` on merge to `main` when `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` are set. Same secrets as `.github/workflows/euro-post.yml`.

`workers/mcp/wrangler.toml` sets account `eb7ea7896986c41d3abab3d6ecef364d` and custom domain `mcp.theeuropost.eu`. If the token cannot attach that hostname, Muse adds **mcp.theeuropost.eu** as a custom domain on Worker `the-euro-post-mcp` in Cloudflare. The workers.dev URL still serves `/mcp`.

Rate limit: 120 requests per IP per minute in each Cloudflare location. Article fetches are cached for five minutes.

## Official MCP Registry

File: `server.json` in the repo root.

GitHub namespace: `io.github.europaposten/euro-post`. Publishing needs a GitHub login for the `europaposten` organisation:

```bash
mcp-publisher login github
mcp-publisher publish
```

DNS namespace, if preferred: `eu.theeuropost/euro-post`. That needs a TXT record on `theeuropost.eu` as described by the registry. Do not put tokens in the repo.

The remote URL in `server.json` is `https://mcp.theeuropost.eu/mcp`. Publish after the custom domain answers.

## Smithery, mcp.so and PulseMCP

These directories list public remote servers. After the endpoint is live:

1. **Smithery** ([smithery.ai](https://smithery.ai)): submit a remote server with URL `https://mcp.theeuropost.eu/mcp`, name The Euro Post, no auth, homepage `https://theeuropost.eu/mcp/`.
2. **mcp.so**: submit the same URL, GitHub repo `https://github.com/europaposten/europaposten`, short description covering search, full articles, citations and EU data.
3. **PulseMCP** ([pulsemcp.com](https://www.pulsemcp.com)): submit the remote Streamable HTTP URL and the GitHub repo. Point docs to `docs/mcp.md`.

Use the same one-line description everywhere: public read-only news and EU data for The Euro Post and Europaposten.
