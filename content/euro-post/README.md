# The Euro Post – indhold til theeuropost.eu

Hver EU-medlemsstat har sin egen udgave. Artikler ligger her, ikke i `content/artikler/` (det er europaposten.dk).

```
content/euro-post/<cc>/artikler/*.md
```

`<cc>` er landekoden med små bogstaver: `de`, `fr`, `at`, `gr`, `cy` osv. Østrig og Tyskland er hver sin udgave. Grækenland og Cypern er hver sin udgave.

## Front matter

Samme felter som på europaposten.dk, plus:

```yaml
lang: de                 # udgavens sprog
country: DE              # ISO 3166-1 alpha-2
edition: euro-post
```

Påkrævet som hidtil: `title`, `date`, `summary`, `section`. Mindst én kilde. `draft: ja` bygges ikke.

Nye artikler skal også have `scope: eu` eller `scope: national`. En EU-historie har samme `story:`-id i alle udgaver. Kladder til alle 27 lande laves med `python3 scripts/generate_story.py` (se `docs/story-generator.md`). Danmark skrives kun i `content/artikler/`.

Sektioner: `politik`, `oekonomi`, `migration`, `klima-miljoe`, `forsvar`, `bag-facaden`.

Valgfrie GEO-felter: `kort_fortalt`, `faq`, `description` (egen meta description).

Billeder ligger fortsat i `content/billeder/`.

Byg kun The Euro Post:

```bash
python3 build_euro_post.py
```

`python3 build.py` bygger stadig kun europaposten.dk.

## The first 27 articles and the style guide

Content for The Euro Post, Europaposten's editions for all 27 EU countries (issue #487). The first 27 country articles were published on 30 December 2026; files with draft status remain unpublished. The current `build.py` only reads `content/artikler/*.md`, so nothing in this folder is published on europaposten.dk.

## Structure

```
content/euro-post/
  STYLEGUIDE.md          Editorial style guide in English, including the SEO/GEO/LLM checklist and sources per country
  README.md              This file
  <cc>/                  ISO 3166-1 alpha-2 country code, lower case (gr for Greece, Eurostat uses EL)
    artikler/*.md        Articles in the edition's language, file name YYYY-MM-DD-<slug>.md
    grafik/*.png         Charts for that edition, 1200 px wide
```

## Front matter

Every article has `edition: euro-post`, `country` (upper case), `lang` (ISO 639-1), `date`, `slug`, `title`, `seo_title` (under 60 characters), `summary`, a unique `description` (meta description, 120 to 155 characters), `section`, `type`, `author`, `sources` and illustration fields. `seo_title` is used for the page title. The optional `canonical` field sets the canonical URL to another absolute https URL.

## Editions and languages

| cc | Country | lang | Note |
|---|---|---|---|
| at | Austria | de | Separate article from Germany |
| be | Belgium | nl | Dutch chosen |
| bg | Bulgaria | bg | 2023 data (no 2024 total) |
| cy | Cyprus | el | Separate article from Greece |
| cz | Czechia | cs | |
| de | Germany | de | 2023 data |
| dk | Denmark | da | Named Europaposten. Mirrors content/artikler/ from europaposten.dk |
| ee | Estonia | et | |
| es | Spain | es | |
| fi | Finland | fi | |
| fr | France | fr | |
| gr | Greece | el | |
| hr | Croatia | hr | |
| hu | Hungary | hu | |
| ie | Ireland | en | |
| it | Italy | it | |
| lt | Lithuania | lt | |
| lu | Luxembourg | fr | French chosen |
| lv | Latvia | lv | |
| mt | Malta | mt | Thorough language review before publication |
| nl | Netherlands | nl | |
| pl | Poland | pl | |
| pt | Portugal | pt | |
| ro | Romania | ro | 2023 data |
| se | Sweden | sv | |
| si | Slovenia | sl | |
| sk | Slovakia | sk | |


## Charts

Each edition has its charts in content/euro-post/<cc>/grafik/. An article uses one with illustration: grafik/file.png. The Euro Post build copies published charts to /<cc>/grafik/ on theeuropost.eu only. Other lead images can still come from content/billeder/.

## Local names

Each edition's local newspaper name is the name field in editions/editions.json. The Euro Post remains the name of the hub.

## Fælles historiefil (pan-EU-historier)

En historie i flere udgaver skrives som én fælles historiefil og et kort overlay pr. udgave:

```
content/euro-post/stories/<story-id>/story.md
content/euro-post/<cc>/artikler/<dato>-<slug>.md   # starter med story: <story-id>
```

Historiefilen har de fælles fakta, billedet eller grafen (én gang), fælles kilder og billedtekster pr. udgave. Overlayet har udgavens egen nationale vinkel: lokal rubrik, lokal indledning, mindst ét substantielt lokalt afsnit og lokale kilder. Resten arves ved bygning. En SVG-skabelon med `{{pladsholdere}}` og `svg.<lang>.<nøgle>` giver én graf med lokaliseret tekst pr. udgave. Bygningen fejler, hvis et udgivet overlay mangler lokal vinkel eller lokal kilde. Den fælles tekst udgives aldrig alene som en udgaves artikel.

Ny historie: `python3 scripts/ny_historie.py <story-id> --editions all`. Danmark skrives fortsat som almindelig artikel i `content/artikler/`. Se afsnit 12 i `STYLEGUIDE.md`.
