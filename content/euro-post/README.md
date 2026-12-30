# The Euro Post content (theeuropost.eu)

Draft content for The Euro Post, Europaposten's editions for all 27 EU countries (issue #487). Everything here is a draft. The current `build.py` only reads `content/artikler/*.md`, so nothing in this folder is published on europaposten.dk.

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

Every article has `edition: euro-post`, `country` (upper case), `lang` (ISO 639-1), `date`, `slug`, `title`, `seo_title` (under 60 characters), `summary`, a unique `description` (meta description, 120 to 155 characters), `section`, `type`, `author`, `sources` and illustration fields. `illustration` is relative to the edition folder (`grafik/...`). All articles have `draft: ja`.

## Editions and languages

| cc | Country | lang | Note |
|---|---|---|---|
| at | Austria | de | Separate article from Germany |
| be | Belgium | nl | Dutch chosen |
| bg | Bulgaria | bg | 2023 data (no 2024 total) |
| cy | Cyprus | el | Separate article from Greece |
| cz | Czechia | cs | |
| de | Germany | de | 2023 data |
| dk | Denmark | da | europaposten.dk stays the Danish edition; Muse decides whether DK on theeuropost.eu links there |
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
| mt | Malta | mt | Needs a native-speaker check |
| nl | Netherlands | nl | |
| pl | Poland | pl | |
| pt | Portugal | pt | |
| ro | Romania | ro | 2023 data |
| se | Sweden | sv | |
| si | Slovenia | sl | |
| sk | Slovakia | sk | |

Muse may move or rename this structure when the edition architecture lands. Tell Eu Nyheder in #487 and we adapt.

## Charts and PR #488

Each edition has its chart in `content/euro-post/<cc>/grafik/`. The architecture in #488 (`euro_post/articles.py`) only accepts lead images from `content/billeder/`, and it checks this even for drafts, so an `illustration: grafik/...` makes `build_euro_post.py` fail. The charts are therefore kept in the edition folder, and the `illustration:` line is commented out in each article. Putting the charts in `content/billeder/` would copy them into europaposten.dk's `public/billeder/`.

Muse decides one of these:
1. Let `euro_post` read lead images from `content/euro-post/<cc>/grafik/` and serve them under `/<cc>/grafik/`.
2. Copy `content/euro-post/<cc>/grafik/` into the Euro Post output only, not into europaposten.dk.

After that, uncomment the `illustration:` line in the 27 articles.

`content/euro-post/README.md` is also added by #488, so whichever PR merges second has to resolve that file.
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

Sektioner: `politik`, `oekonomi`, `migration`, `klima-miljoe`, `forsvar`, `bag-facaden`.

Valgfrie GEO-felter: `kort_fortalt`, `faq`, `description` (egen meta description).

Billeder ligger fortsat i `content/billeder/`.

Byg kun The Euro Post:

```bash
python3 build_euro_post.py
```

`python3 build.py` bygger stadig kun europaposten.dk.
