# Europaposten – nyheder om EU-politik med dansk vinkel

Et lille, statisk nyhedssite. Artikler skrives som Markdown-filer, og et Python-script (`build.py`) laver hele hjemmesiden: forside, artikelsider, sektionssider, arkiv, "Om os", RSS-feed og sitemap.

**Krav:** Python 3.12 (CI og `build.py` bruger 3.12). Pillow bruges til responsive billeder. The Euro Post og MCP-serveren kræver Node til tests og udgivelse.

## Mappestruktur

```
europaposten/
├── build.py              # site-generatoren til europaposten.dk
├── build_euro_post.py    # bygger de 27 udgaver på theeuropost.eu
├── config.ini            # sitets navn, adresse, sektioner m.m.
├── content/artikler/     # én .md-fil pr. dansk artikel
├── content/euro-post/    # de 26 øvrige udgaver og fælles story-filer
├── content/billeder/     # lead-tegninger og arkivfotos refereret fra front matter
├── static/               # CSS, JS og favicon
├── public/               # det færdige danske site (laves af build.py – ret ikke her)
├── public-euro-post/     # det færdige Euro Post-site (laves af build_euro_post.py)
├── content/kladder/      # kladder (ignoreres af git – kommer aldrig i det offentlige repo)
├── rutiner/              # fælles rutiner; se SAMARBEJDE.md
└── .github/workflows/    # Pages, The Euro Post, MCP og PR-tjek
```

## Sådan tilføjer du en ny artikel

1. Opret en skabelon (vælg sektion: `politik`, `oekonomi`, `migration`, `klima-miljoe`, `forsvar`):

   ```bash
   python3 build.py ny "Overskriften på artiklen" politik
   ```

   Det laver en fil i `content/artikler/` med dags dato i navnet.

2. Åbn filen og udfyld felterne øverst (front matter):

   ```yaml
   ---
   title: Overskriften på artiklen
   slug: kort-url-navn            # valgfri – bliver til /artikler/kort-url-navn/
   date: 2026-10-04 08:00         # dato og klokkeslæt (dansk tid)
   section: politik
   kicker: Europa-Parlamentet     # valgfri lille overrubrik
   summary: Manchet på 1-2 sætninger, som vises på forsiden.
   author: Europaposten-redaktionen
   featured: ja                   # valgfri – tophistorie kun på udgivelsesdagen (dansk tid)
   draft: ja                      # kladder bygges ikke; skriv nej, når artiklen skal udgives
   scope: national                # eu = alle 27 udgaver, national = kun Danmark. Påkrævet på nye artikler
   story: kort-story-slug         # valgfri – samme id i alle sprogversioner af én EU-historie
   sources:                       # internt kildearkiv; vises kun som liste i long reads
     - Kildens navn og titel | https://link-til-kilden
     - Endnu en kilde | https://...
   ---
   ```

3. Skriv brødteksten under den sidste `---` i almindelig Markdown:
   `## Mellemrubrik`, `**fed**`, `*kursiv*`, `[linktekst](https://...)`, `> citat` og punktlister med `- `.

   **Citatboks (fremhævet citat):** Skriv citatet som en blockquote, og læg afsenderen på sidste linje efter en lang tankestreg (`—` eller `--`). Det bliver vist som et stort citat med rødt anførselstegn og en lille afsenderlinje. Uden afsenderlinje bliver det en almindelig blockquote.

   ```markdown
   > Der er stadig et stykke vej til et totalforbud. Det er der, vi ønsker at ende.
   > — [Samira Nawa (R), skatteordfører, til Ritzau](https://link-til-kilden) 24. oktober 2025
   ```

   Brug kun ordrette citater, der står i en kilde, og link til kilden i afsenderlinjen.

   **Billeder:** Lead-billedet angives i front matter. Tegninger krediteres med `illustration_credit`. Arkivfotos (fx Wikimedia Commons med fri licens eller EU-institutionernes mediebanker) skal have fotograf, licens og kildelink – ellers stopper `build.py` med en fejl:

   ```yaml
   illustration: parken-2010.jpg            # fil i content/billeder/ (JPG, ca. 1200 px bred)
   illustration_alt: Kort, faktuel beskrivelse af billedet
   illustration_caption: Billedtekst (valgfri)
   illustration_photographer: Fotografens navn
   illustration_license: CC BY 2.0
   illustration_license_url: https://creativecommons.org/licenses/by/2.0/
   illustration_source: https://commons.wikimedia.org/wiki/File:...
   illustration_credit: Foto: Navn via [Wikimedia Commons](https://...), [CC BY 2.0](https://...). Beskåret.   # valgfri – ellers bygges linjen af felterne ovenfor
   ```

   **Billede i brødteksten:** Skriv en linje for sig selv med fire felter adskilt af " | ": fil i `content/billeder/`, alt-tekst, billedtekst og kreditering (markdown, med fotograf, licens og kildelink for arkivfotos):

   ```
   !billede fil.jpg | Alt-tekst | Billedtekst med årstal | Foto: Navn via [Wikimedia Commons](https://...), [CC BY 4.0](https://...)
   ```

4. Byg sitet og se resultatet lokalt:

   ```bash
   python3 build.py serve      # åbn http://localhost:8080
   ```

   Eller kun byg: `python3 build.py`. The Euro Post bygges med `python3 build_euro_post.py`. Volumenloftet er 2-3 nye artikler om dagen i alt, se [SAMARBEJDE.md](SAMARBEJDE.md).

### Godkendelse af artikler (pull requests)

Repositoriet er offentligt, så kladder må ikke ligge på `main`. Arbejdsgangen er:

1. Kladder ligger lokalt i `content/kladder/` (ignoreres af git).
2. Dagens artikler lægges i `content/artikler/` (eller `content/euro-post/` for de øvrige udgaver) på en gren efter [SAMARBEJDE.md](SAMARBEJDE.md): `morgen/`, `eu-nyheder/`, `muse/` eller `freebuff/`. Brug ikke `auto/`.
3. Der oprettes en pull request til `main`. En anden agent gennemgår og merger. Merge til `main` udgiver sitet.

AI-agenterne, der arbejder i repoet, følger [SAMARBEJDE.md](SAMARBEJDE.md) og [rutiner/README.md](rutiner/README.md): ingen auto-merge, og en pull request gennemgås og merges altid af en anden agent end den, der har lavet den.

Skriv aldrig interne noter (`#`-linjer i front matter) i filer, der skal i det offentlige repository.

### Redaktionelle regler (vigtigt for troværdigheden)

- Skriv altid i egne ord – kopiér ikke tekst fra andre medier.
- Brug kun tal og citater, der står i kilderne, og skriv hvem der har sagt det ("siger X til Ritzau").
- Kan noget ikke bekræftes, så udelad det.
- Alle artikler skal have mindst én kilde – helst en primærkilde (EU-institution, ministerium, Folketinget).
- Ret fejl åbent, og tilføj `updated: 2026-10-04 12:00` i front matter, når en artikel ændres.

## Indstillinger (`config.ini`)

- `navn`, `undertitel`, `beskrivelse`: sitets navn og tekster.
- `base_url`: den rigtige adresse, når sitet er online (fx `https://europaposten.dk`). Bruges i RSS og sitemap.
- `kontakt_email`: vises i "Om os" og under artiklerne.
- `vis_annoncepladser = ja`: viser de markerede annoncepladser (stiplede bokse) til layout-test. Der er **ingen** annoncekode i sitet. Pladserne ligger i `build.py` (søg efter `ANNONCEPLADS`): forside-banner, forside-sidebar, artikel-midt og artikel-bund.
- `[sektioner]`: tilføj eller omdøb sektioner (slug = visningsnavn).

## Udgivelse (gratis)

Mappen `public/` er hele sitet og kan lægges på enhver statisk webhost.

### GitHub Pages (sådan kører Europaposten)
- Repository: `europaposten/europaposten`, gren `main`.
- *Settings → Pages → Source: GitHub Actions*. Custom domain: `europaposten.dk`.
- Hvert push/merge til `main` bygger og udgiver sitet via `.github/workflows/pages.yml`.
- `build.py` skriver en `CNAME`-fil i `public/` ud fra `base_url` i `config.ini`. Ved udgivelse via GitHub Actions er det dog indstillingen *Custom domain* under Settings → Pages, der gælder.

### The Euro Post (theeuropost.eu)
De 27 landeudgaver bygges separat og rører ikke `public/`:

```bash
python3 build_euro_post.py
```

Output ligger i `public-euro-post/`. Udgivelse sker på Cloudflare (Worker + static assets). DNS, secrets og token-rettigheder står i [docs/theeuropost-dns.md](docs/theeuropost-dns.md). Indhold: `content/euro-post/<cc>/artikler/` — undtagen DK-udgaven, som spejler europaposten.dk og læser `content/artikler/` direkte med DK-defaults (se `DK_DEFAULTS` i `euro_post/articles.py` og afvigelsestesten `tests/test_dk_spejling.py`).

EU-dækkende datahistorier laves til alle 27 udgaver med `python3 scripts/generate_story.py`. Se [docs/story-generator.md](docs/story-generator.md). Hver ny dataartikel skal have `scope: eu` eller `scope: national`.

### Alternativer
- **Cloudflare Pages:** forbind GitHub-repositoriet, build-kommando `python3 build.py`, output-mappe `public`. Gratis, hurtigt og god til eget domæne.
- **Netlify:** samme opsætning (build: `python3 build.py`, publish: `public`), eller træk `public/`-mappen ind på app.netlify.com/drop for en hurtig test.

Bemærk: Siden "404.html" bruger links fra domænets rod (`/`) og virker derfor bedst med eget domæne eller Cloudflare/Netlify.

## Søgeside og mobil

The Euro Post og Europaposten har en offentlig MCP-server på `https://mcp.theeuropost.eu/mcp`. Opsætning står på `/mcp/` og i [`docs/mcp.md`](docs/mcp.md).

`build.py` laver også en søgeside på `/soeg/`. Den er ren JavaScript og henter et lille indeks (`soeg-data.json`) med titel, manchet, emne og sektion for hver artikel. Der er ingen ekstra programmer at installere. Sitet har også et web-app-manifest (`manifest.webmanifest`) og et `theme-color`-tag, så siden kan lægges på hjemskærmen på mobilen med navn og ikon. Søgesiden er sat til `noindex`, så søgeresultater ikke ender i Google.

## Senere: annoncer og affiliate
Når der er trafik, kan der indsættes annonce- eller affiliate-kode på de markerede pladser. Husk så samtidig en cookie-/samtykkeløsning (GDPR) og tydelig markering af kommercielt indhold – og opdatér afsnittet om privatliv på "Om os".
