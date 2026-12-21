# EU-datasignaler og grafpakker

Europaposten henter daglige eksporter fra `eu-data-platform` i Cloudflare R2 (`s3://eu-data-lake`, prefix `exports/europaposten/`). Grafpakkerne ligger under `charts/`. TED-udbud, EU's lobbyregister og EU-sanktioner hentes som gold-marts (`ted_dk_eu_tenders`, `ted_procurement_summary`, `eu_lobby_register_summary`, `eu_sanctions_summary`) og gemmes som kompakte pakker under `/data/eu-platform/packs/`.

## Til Eu Nyheder og Muse

Læs `docs/eu-data-signals/news_signals.md` før morgen- og datahistorier. Filen rummer dagens statistiske afvigelser: indikator, dansk tal, sammenligning med EU, afvigelse og kildelinje. Brug kun tal, der står i filen eller i den primære kilde, og tjek tallet mod Eurostat eller den nævnte kilde, før det kommer i en artikel.

Den committede fil er et snapshot. Når GitHub Pages bygger med R2-nøgler, henter `scripts/sync_eu_data.py` den nyeste `news_signals.md`. Kør scriptet lokalt, hvis miljøvariablerne `R2_ENDPOINT`, `R2_BUCKET`, `R2_ACCESS_KEY_ID` og `R2_SECRET_ACCESS_KEY` er sat.

## Grafer i artikler

JSON-pakkerne ligger på sitet under `/data/eu-platform/`. Indsæt grafen i en artikel eller på en side med denne linje:

```html
<div class="eu-data-chart" data-src="/data/eu-platform/charts/dk_hicp_vs_eu.json"></div>
```

Ledighedsgrafen hedder `/data/eu-platform/charts/dk_unemployment_vs_eu.json`. Oversigten med alle aktuelle pakker ligger på [/data/](/data/), herunder EU-udbud, lobbyregister og sanktioner.

Hver graf viser Danmark og EU, kilden (Eurostat, ECB, Danmarks Statistik, EEA, OECD eller Europa-Parlamentet) og tidspunktet for seneste opdatering.
