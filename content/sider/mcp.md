---
title: MCP-server til Europaposten og The Euro Post
summary: Europaposten og The Euro Post har en offentlig MCP-server, som ChatGPT, Claude og Cursor kan læse. Ingen login. Citér artiklen med den kanoniske adresse.
updated: 2026-12-30
---

The Euro Post udgiver 27 nationale udgaver. Europaposten er den danske. En MCP-server lader ChatGPT, Claude og Cursor slå artikler og EU-tal op direkte, uden at du skal kopiere tekst ind.

Adressen er `https://mcp.theeuropost.eu/mcp`. Serveren er kun til læsning. Den kræver ikke nøgle eller konto.

Når et svar bygger på en artikel, skal kilden være mediets lokale navn, overskriften, datoen og den kanoniske adresse. Danske artikler ligger på europaposten.dk. De øvrige udgaver ligger på theeuropost.eu.

## Hvad serveren kan

- `search_articles` søger på ord, land, sprog, sektion og dato.
- `get_article` henter hele artiklen, kilderne og eventuelle rettelser.
- `latest_news` viser de nyeste artikler, gerne for ét land.
- `list_editions` lister de 27 udgaver med lokale navne og adresser.
- `query_eu_data` henter åbne tal fra [api.europaposten.dk](https://api.europaposten.dk): afstemninger, bevillinger, Eurostat og de øvrige tabeller.
- `cite` laver en færdig kildehenvisning.

Artiklerne ligger også som JSON: [api/articles.json](/api/articles.json) på europaposten.dk og [theeuropost.eu/api/articles.json](https://theeuropost.eu/api/articles.json) for alle udgaver.

## ChatGPT

Åbn Settings i ChatGPT, derefter Connectors eller Apps, og tilføj en remote MCP-server. Indsæt `https://mcp.theeuropost.eu/mcp`. Lad feltet til login stå tomt.

## Claude

Åbn Settings i Claude, derefter Connectors, og tilføj en custom connector med adressen `https://mcp.theeuropost.eu/mcp`. I Claude Desktop tilføjer du samme adresse som remote HTTP-server.

## Cursor

Åbn MCP-indstillingerne i Cursor og tilføj:

```json
{
  "mcpServers": {
    "the-euro-post": {
      "url": "https://mcp.theeuropost.eu/mcp"
    }
  }
}
```

Samme vejledning på engelsk står på [theeuropost.eu/mcp/](https://theeuropost.eu/mcp/).
