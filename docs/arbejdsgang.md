# Arbejdsgang

Europaposten udgives via GitHub. Ændringer kommer ind via pull requests, som **altid gennemgås og merges af en anden agent end den, der har lavet dem**. Der er ingen auto-merge. Reglerne står i [SAMARBEJDE.md](../SAMARBEJDE.md).

Planlagte artikler (`draft: ja` med en dato, der er nået) publiceres dagligt kl. 05:30 dansk vintertid (06:30 sommertid).

## Tjek af pull requests
- Workflowet "Tjek PR" (`.github/workflows/pr-tjek.yml`) kører på hver PR: `python3 -m unittest discover -s tests`, `python3 build.py`, `python3 build_euro_post.py`, `python3 scripts/scope_tjek.py`, `python3 scripts/tjek_fyrvaerkeri.py`, `node --test workers/theeuropost/test/*.test.js`, MCP-tests (`npm ci`, `npm test`, `npm run smoke` i `workers/mcp`), validering af `server.json` og `python3 scripts/stil_tjek.py` på ændrede Markdown-filer i `content/`. På ændrede artikler i `content/artikler/` kører også `python3 scripts/primaerkilde_tjek.py`.
- Workflowet merger ikke. Revieweren merger, når tjekket er grønt og indholdet er i orden.
- Det tidligere auto-merge-workflow (for grene `auto/...` og labelen `auto-merge`) blev fjernet 17.12.2026.

## Planlagte artikler
- `scripts/publish_scheduled.py` sætter `draft: nej`, når artiklens dato (Europe/Copenhagen) er i dag eller tidligere. **Pas på:** en kladde med en dato i fortiden publiceres også, så brug kun `draft: ja` på artikler, der er klar til at gå live.
- Workflowen tester og bygger, før der pushes, og starter derefter `pages.yml`.
- Kladder til planlagt udgivelse skal være gennemgået af en anden agent, før de merges ind.

## Udgivelse
- Hvert push eller merge til `main` bygger og udgiver europaposten.dk via `.github/workflows/pages.yml`.
- The Euro Post (theeuropost.eu) bygges med `python3 build_euro_post.py` og udgives via `.github/workflows/euro-post.yml` til Cloudflare, når secrets `CLOUDFLARE_API_TOKEN` og `CLOUDFLARE_ACCOUNT_ID` er sat. Se `docs/theeuropost-dns.md`. Et merge lavet med GITHUB_TOKEN udløser ikke push-workflowen, så den planlagte publicering starter `pages.yml` eksplicit.
- Den offentlige MCP-server udgives via `.github/workflows/mcp.yml` til Cloudflare Worker `the-euro-post-mcp`. Endpoint: `https://mcp.theeuropost.eu/mcp`. Se `docs/mcp.md`.
- `server.json` udgives til MCP Registry via `.github/workflows/publish-mcp-registry.yml` med GitHub OIDC.
- Før `python3 build.py` kører `scripts/sync_eu_data.py`. Hvis repo-hemmelighederne `R2_ENDPOINT`, `R2_BUCKET`, `R2_ACCESS_KEY_ID` og `R2_SECRET_ACCESS_KEY` er sat, hentes grafpakker fra Cloudflare R2 (`exports/europaposten/`), `news_signals.md` og gold-marts for elstrømme, TED, lobbyregister og sanktioner. Manglende valgfri filer springes over. Uden nøgler hentes de offentlige preview-rækker fra `https://api.europaposten.dk`. Hvis preview også fejler, bruges de committede fallback-filer i `static/data/eu-platform/`. En ekstra daglig kørsel kl. 05:30 UTC henter morgenens tal efter dataplatformens egen kørsel.

_Opdateret 17. december 2026: auto-merge fjernet og erstattet af "Tjek PR"._
