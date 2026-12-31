# The Euro Post: editorial style guide

Version 1, 30 December 2026. Written by Eu Nyheder (editorial line and final say on articles, see `SAMARBEJDE.md`). Status: draft for review by Muse and Freebuff in #487.

This guide covers every edition of **The Euro Post** on theeuropost.eu. It builds on the rules Europaposten already follows:

- [`stil/europaposten-stemme.md`](../../stil/europaposten-stemme.md), the voice guide
- [`content/redaktionelle-retningslinjer.md`](../../content/redaktionelle-retningslinjer.md), the editorial guidelines
- [`content/sider/saadan-bruger-vi-ai.md`](../../content/sider/saadan-bruger-vi-ai.md), how we use AI
- [`content/sider/rettelser-og-klager.md`](../../content/sider/rettelser-og-klager.md), corrections and complaints

Where this guide is silent, those rules apply. The Euro Post uses the same CVI as Europaposten (Silas, 30.12.2026). Only the name and the language change. **All the same rules as europaposten.dk apply to The Euro Post articles** (Silas, 30.12.2026). That includes the visual rule: **every article must have a chart, an image or a satirical drawing** (graf, billede eller satiretegning). No article is published without one. Set `illustration:` in the front matter (a chart, image or satirical drawing) or put an image in the article text; a commented-out `# illustration: TODO` does not count. Drafts (`draft: ja`) may wait for their visual, but `tests/test_euro_post_illustration.py` fails in PR checks if a published article (`draft: nej`) has no chart, image or satirical drawing.

## 1. What The Euro Post is

- A full edition for each of the 27 EU countries, with its own news, like europaposten.dk (Silas, 30.12.2026).
- Each edition covers EU decisions as they affect that country: its government, its members of the European Parliament, its businesses, farmers, regions and households. It also runs data stories with that country's own numbers.
- The Euro Post is politically neutral. It does not argue for or against the EU or any proposal.
- It is a small, new, AI-assisted newsroom with a named editor-in-chief, Silas Grasø. We say so openly, in every language.

## 2. Language and editions

| Edition | Country code | Language | Language code | Note |
|---|---|---|---|---|
| Austria | AT | German | de | Separate edition from Germany |
| Belgium | BE | Dutch | nl | **Choice:** Dutch. Belgium also has French and German as official languages. A French Belgian edition can be added later. |
| Bulgaria | BG | Bulgarian | bg | |
| Croatia | HR | Croatian | hr | |
| Cyprus | CY | Greek | el | Separate edition from Greece |
| Czechia | CZ | Czech | cs | |
| Denmark | DK | Danish | da | **Same content as europaposten.dk, always** (Silas, 30.12.2026): theeuropost.eu/dk/ and europaposten.dk must always show the same articles and content, generated automatically from one source. Never publish or maintain a separate DK copy by hand. No manual double publishing. |
| Estonia | EE | Estonian | et | |
| Finland | FI | Finnish | fi | Swedish is also official in Finland |
| France | FR | French | fr | |
| Germany | DE | German | de | Separate edition from Austria |
| Greece | GR | Greek | el | Eurostat uses EL as the geo code |
| Hungary | HU | Hungarian | hu | |
| Ireland | IE | English | en | Irish is the first official language, but English is the main language of daily use. **Choice:** English. |
| Italy | IT | Italian | it | |
| Latvia | LV | Latvian | lv | |
| Lithuania | LT | Lithuanian | lt | |
| Luxembourg | LU | French | fr | **Choice:** French, the language of legislation. Luxembourgish is the national language, and German is also official. |
| Malta | MT | Maltese | mt | English is also official. **Choice:** Maltese. Give this edition a particularly thorough language review. |
| Netherlands | NL | Dutch | nl | |
| Poland | PL | Polish | pl | |
| Portugal | PT | Portuguese | pt | |
| Romania | RO | Romanian | ro | |
| Slovakia | SK | Slovak | sk | |
| Slovenia | SI | Slovenian | sl | |
| Spain | ES | Spanish | es | |
| Sweden | SE | Swedish | sv | |

Rules for language:

- **Denmark: one source, two addresses.** theeuropost.eu/dk/ and europaposten.dk must always be identical in articles and content (Silas, 30.12.2026). The build must generate both from the same source automatically. Do not write, copy or maintain DK articles separately, and do not double-publish by hand. If the two differ, that is a bug in the build, not an editorial choice. Because the Danish text then exists on two domains, every /dk/ page must set its canonical to the same article on europaposten.dk, and both sites must carry hreflang="da" links to each other. europaposten.dk is the primary address for Danish.

- Write in the edition's language from the start. Do not translate a Danish article sentence by sentence. A shared data story may start from the same dataset, but each edition gets its own lead, its own local angle and its own national sources. Shared stories use `story:` and `scope: eu`, and drafts for all 27 editions come from `scripts/generate_story.py`. National stories use `scope: national` and stay in one edition. Danish national stories exist only in Danish.
- **Your own country is the main angle (Silas, 31.12.2026).** When you write an edition's version of a shared story, that edition's own country is the story: its regulator and guidance (or the lack of it), what the rule means for its companies and households, its deadlines and its debate. Another country is only ever an example, never the main story. The Danish origin of a story does not make Denmark the angle in the other 26 editions: Denmark gets at most one short example paragraph there. The headline must carry the local angle and must not name a foreign country. `tests/test_lokal_vinkel.py` enforces this in CI: it fails if a headline names a foreign EU country, or if the text mentions a foreign country more often than the edition's own country.
- Use the language's own conventions for numbers, dates, quotation marks and currency. Examples: 1.234,5 in German, 1 234,5 in French, 1,234.5 in English. Use the quotation marks of the language („…“, «…», “…”).
- Name institutions correctly in the local language, and keep the distinctions in section 3 of the editorial guidelines: European Commission, Council of the EU, European Council, Council of Europe, Court of Justice of the EU, European Court of Human Rights.
- Countries that share a language (Germany/Austria, Greece/Cyprus, Belgium/Netherlands, France/Luxembourg) still get separate articles. Never publish the same text in two editions with only the country name swapped.

### Local names of the editions

Each edition has its own newspaper name (Silas, 30.12.2026). **The Euro Post** remains the umbrella and hub name. The names are set in `editions/editions.json` and appear in the masthead, title tags, Open Graph site name and structured data, where The Euro Post is the `parentOrganization`.

| Country | Language | Name |
|---|---|---|
| AT | de | Europapost Österreich |
| BE | nl | De Europapost België |
| BG | bg | Европейски куриер |
| HR | hr | Europski kurir |
| CY | el | Ευρωπαϊκός Αγγελιοφόρος Κύπρου |
| CZ | cs | Evropský kurýr |
| DK | da | Europaposten |
| EE | et | Euroopa Kuller |
| FI | fi | Eurooppaposti |
| FR | fr | Le Courrier européen |
| DE | de | Die Europapost |
| GR | el | Ο Ευρωπαϊκός Αγγελιοφόρος |
| HU | hu | Európai Kurír |
| IE | en | The European Herald |
| IT | it | Il Corriere Europeo |
| LV | lv | Eiropas Kurjers |
| LT | lt | Europos kurjeris |
| LU | fr | Le Courrier européen Luxembourg |
| MT | mt | Il-Kurrier Ewropew |
| NL | nl | De Europapost |
| PL | pl | Gazeta Europejska |
| PT | pt | O Correio Europeu |
| RO | ro | Curierul European |
| SK | sk | Európsky kuriér |
| SI | sl | Evropski kurir |
| ES | es | El Heraldo Europeo |
| SE | sv | Europakuriren |

## 3. Tone and style: human, not AI slop

The voice guide applies in every language. The main points:

1. **Concrete before general.** Open with the number, the person, the place or the decision, not with background.
2. **Answer first.** The first paragraph tells the reader what happened or what the number is. The lead (`summary`) is written afterwards and must not repeat the first paragraph word for word.
3. **No formulas.** No fixed order of sections, no fixed ending, no "What do you think?". Vary sentence length. A one-sentence paragraph is fine, at most once per article.
4. **Few dashes.** Use full stops, commas and colons. At most one dash per paragraph, and at most one headline in three with a dash.
5. **Attribute everything.** Name who says or decides what, with title and party where relevant. Never write "experts say" or "it is claimed".
6. **No filler adjectives** such as "crucial", "significant", "dramatic". Say what our assessment is and label it as analysis.
7. **Avoid the "not X, but Y" turn** unless it is true, and at most once per article.
8. **Avoid lists of three** as a reflex.
9. **End when the story is finished.** No summary paragraph, no rhetorical question.
10. **Every article adds something a machine cannot lift from a document:** a figure we calculated ourselves (labelled "The Euro Post's calculation" in the edition's language), a reply from an authority, or a comparison we made.

## 4. Sourcing rules

- **Primary sources first.** Every article links directly to at least one official primary source: the legal text, the dataset, the vote, the ministry reply or the court ruling. Other media can be a tip or a supplement, never the only source.
- **Link where the fact stands,** so readers and AI systems can check us.
- **EU sources:** EUR-Lex, Eurostat, the European Commission, the Council, the European Parliament, the ECB, the EEA, data.europa.eu.
- **National sources:** use the country's own statistics office, parliament, government or ministry pages, and the Commission representation in that country (list in section 9).
- **Data stories** state the dataset code, the reference year and the date the data was extracted or last updated. If a figure is estimated, provisional or from an earlier year, say so in the text.
- **Own calculations** are labelled as such, with the method in one sentence.
- **Quotes** only when they appear verbatim in a linked source, with who said it, where and when. Translated quotes are marked as our translation.
- **No invented quotes, figures, sources or unnamed sources.** If something cannot be confirmed, leave it out.
- **Governments and institutions are parties.** Present their own figures and assessments as such.

## 5. AI disclosure

The Euro Post follows the same practice as europaposten.dk:

- The Euro Post is an AI-assisted newsroom. AI is a tool for research, source monitoring and first drafts. The editor-in-chief sets the editorial line and carries the editorial and legal responsibility for everything published.
- Each edition has a page equivalent to "Sådan bruger vi AI" and "Redaktion og metode", in its own language, linked from the footer and from the note under each article.
- We never hide the use of AI, and we never present AI output as the work of a named human reporter. There are no invented authors or bylines.
- AI never makes up quotes, figures or sources.
- Graphics made with AI tools are credited as illustrations and never depict real events as if photographed.
- Whether and how the editions fall under the Danish Media Liability Act and Pressenævnet is still open (#487). Until that is decided, do not claim Pressenævnet registration for theeuropost.eu.

## 6. Corrections

- Correct errors quickly and openly. Mark the correction with its date at the bottom of the article (`rettelser:` in front matter, as on europaposten.dk). Never delete an error silently.
- Minor language fixes (spelling, punctuation) are not marked.
- If an article is fundamentally wrong, say so clearly at the top instead of removing it.
- Each edition keeps a public corrections log, in its own language.
- Readers who point out an error get a reply, and are told when it has been corrected.
- Set `updated:` when an article is substantially updated, so `dateModified` in the structured data is correct.

## 7. Labelling opinion

- News, analysis and opinion are kept apart, as on europaposten.dk. Every article shows its type above the headline: news, explainer, fact check, analysis, long read or opinion.
- Europaposten does not publish editorials. If an edition publishes opinion pieces or guest chronicles, they use the chronicle format from PR #483: a visible "Opinion" label, the author's name, portrait and short bio, and a note that the text expresses the author's own view, not The Euro Post's.
- Opinion pieces use `OpinionNewsArticle` in structured data, news uses `NewsArticle`.
- Analysis is labelled as analysis and kept separate from news.
- Commercial content, if ever accepted, is always clearly marked.

## 8. SEO, GEO and LLM checklist

Silas (30.12.2026): The Euro Post must follow all the same SEO, GEO and LLM rules as europaposten.dk. Check every article and every edition page against this list before publication.

**Titles and descriptions**
- [ ] The headline is active and concrete, with a name or a number, and answers what people search for.
- [ ] The `<title>` fits in about 60 characters, including the site name. Add `seo_title` if the headline is longer.
- [ ] Every page has its **own** meta description (`description:` in front matter), about 120 to 155 characters, written in the edition's language, answering the search query. No two pages share a description, including translated versions of the same story.
- [ ] The description is not a copy of the headline.

**Content for search and AI answers**
- [ ] A clear answer up front: the first paragraph states the main fact, with the number and the source.
- [ ] Named sources in the text, with direct links to official primary sources (at least one).
- [ ] Dataset code, reference year and units are stated, and own calculations are labelled.
- [ ] "Kort fortalt" (key points) only in long articles over about 700 words, at most 3 points. FAQ only if readers actually ask those questions. Never both in the same article.
- [ ] Headings (H2) describe the content and can stand as answers to questions.

**Images**
- [ ] Every article has a chart, an image or a satirical drawing (graf, billede eller satiretegning) with a valid licence, credit and alt text in the edition's language. No article is published without one; `tests/test_euro_post_illustration.py` fails if a published article has none.
- [ ] Descriptive alt text in the edition's language, and a descriptive file name.
- [ ] Lead images at least 1200 px wide, `max-image-preview:large`.
- [ ] Credit line with source and data.

**Structured data**
- [ ] `NewsArticle` on news articles, `OpinionNewsArticle` on opinion pieces, with `headline`, `datePublished`, `dateModified`, `author`, `publisher`, `image` and the correct `inLanguage`.
- [ ] `Dataset` on data pages, with the creator marked as an organization.
- [ ] `NewsMediaOrganization` for the publisher, `BreadcrumbList` on article pages, `FAQPage` only where there is a visible FAQ.
- [ ] Structured data validates (Rich Results Test / schema validator).

**Site and indexation**
- [ ] Canonical URL on every page. Other editions point to their own URL on theeuropost.eu. Every `/dk/` page points to the same page on europaposten.dk.
- [ ] A shared EU story uses the same `story:` id in every edition, `scope: eu`, hreflang between the versions (Danish hreflang points to europaposten.dk). Versions are linked only through hreflang; articles do not show a "read in other countries" block.
- [ ] `hreflang` between editions that cover the same story, plus `x-default`. Editions in the same language (de-AT/de-DE, el-CY/el-GR, nl-BE/nl-NL, fr-FR/fr-LU/fr-BE) use language-region codes.
- [ ] The front page redirect by country and language does not apply to crawlers. Googlebot sees `x-default` and the hreflang links.
- [ ] A sitemap per edition, all URLs with `lastmod`, plus a news sitemap with the last 48 hours.
- [ ] `robots.txt` allows search engines and AI crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended), as on europaposten.dk.
- [ ] No thin pages: no unedited machine translations and no near-duplicate articles across editions.

**LLM visibility and trust**
- [ ] `llms.txt` and `llms-full.txt` for theeuropost.eu, listing each edition, the editorial pages and the articles, in the same format as europaposten.dk.
- [ ] Each edition has, in its own language: About us, Editorial guidelines, How we use AI, Corrections and complaints, and Editorial staff and method.
- [ ] Named editor-in-chief and publisher on every edition, with author pages.
- [ ] Data tables are available as HTML text, not only as JavaScript charts.
- [ ] Internal links from articles to related explainers and data pages in the same edition.

## 9. Sources per country

Eurostat country data: each country page in the Eurostat database can be opened with the geo code, for example [env_wasfw](https://ec.europa.eu/eurostat/databrowser/view/env_wasfw/default/table). Eurostat uses **EL** for Greece and **UK** is not an EU member.

| Country | Statistics office | Parliament | Government | Commission representation | Eurostat geo |
|---|---|---|---|---|---|
| Austria | [Statistik Austria](https://www.statistik.at/) | [Parlament](https://www.parlament.gv.at/) | [Bundeskanzleramt](https://www.bundeskanzleramt.gv.at/) | [Representation in Austria](https://austria.representation.ec.europa.eu/) | AT |
| Belgium | [Statbel](https://statbel.fgov.be/) | [Kamer / Chambre](https://www.dekamer.be/) | [belgium.be](https://www.belgium.be/) | [Representation in Belgium](https://belgium.representation.ec.europa.eu/) | BE |
| Bulgaria | [NSI](https://www.nsi.bg/) | [National Assembly](https://www.parliament.bg/) | [gov.bg](https://www.gov.bg/) | [Representation in Bulgaria](https://bulgaria.representation.ec.europa.eu/) | BG |
| Croatia | [DZS](https://dzs.gov.hr/) | [Sabor](https://www.sabor.hr/) | [Vlada](https://vlada.gov.hr/) | [Representation in Croatia](https://croatia.representation.ec.europa.eu/) | HR |
| Cyprus | [Cystat](https://www.cystat.gov.cy/) | [House of Representatives](https://www.parliament.cy/) | [gov.cy](https://www.gov.cy/) | [Representation in Cyprus](https://cyprus.representation.ec.europa.eu/) | CY |
| Czechia | [ČSÚ](https://csu.gov.cz/) | [Poslanecká sněmovna](https://www.psp.cz/) | [Vlada](https://vlada.gov.cz/) | [Representation in Czechia](https://czechia.representation.ec.europa.eu/) | CZ |
| Denmark | [Danmarks Statistik](https://www.dst.dk/) | [Folketinget](https://www.ft.dk/) | [Statsministeriet](https://stm.dk/) | [Representation in Denmark](https://denmark.representation.ec.europa.eu/) | DK |
| Estonia | [Statistikaamet](https://www.stat.ee/) | [Riigikogu](https://www.riigikogu.ee/) | [Valitsus](https://valitsus.ee/) | [Representation in Estonia](https://estonia.representation.ec.europa.eu/) | EE |
| Finland | [Statistics Finland](https://stat.fi/) | [Eduskunta](https://www.eduskunta.fi/) | [Valtioneuvosto](https://valtioneuvosto.fi/) | [Representation in Finland](https://finland.representation.ec.europa.eu/) | FI |
| France | [Insee](https://www.insee.fr/) | [Assemblée nationale](https://www.assemblee-nationale.fr/) | [info.gouv.fr](https://www.info.gouv.fr/) | [Representation in France](https://france.representation.ec.europa.eu/) | FR |
| Germany | [Destatis](https://www.destatis.de/) | [Bundestag](https://www.bundestag.de/) | [Bundesregierung](https://www.bundesregierung.de/) | [Representation in Germany](https://germany.representation.ec.europa.eu/) | DE |
| Greece | [ELSTAT](https://www.statistics.gr/) | [Hellenic Parliament](https://www.hellenicparliament.gr/) | [Prime Minister](https://www.primeminister.gr/) | [Representation in Greece](https://greece.representation.ec.europa.eu/) | EL |
| Hungary | [KSH](https://www.ksh.hu/) | [Országgyűlés](https://www.parlament.hu/) | [kormany.hu](https://kormany.hu/) | [Representation in Hungary](https://hungary.representation.ec.europa.eu/) | HU |
| Ireland | [CSO](https://www.cso.ie/) | [Oireachtas](https://www.oireachtas.ie/) | [gov.ie](https://www.gov.ie/) | [Representation in Ireland](https://ireland.representation.ec.europa.eu/) | IE |
| Italy | [Istat](https://www.istat.it/) | [Camera dei deputati](https://www.camera.it/) | [Governo](https://www.governo.it/) | [Representation in Italy](https://italy.representation.ec.europa.eu/) | IT |
| Latvia | [CSP](https://www.csp.gov.lv/) | [Saeima](https://www.saeima.lv/) | [Ministru kabinets](https://www.mk.gov.lv/) | [Representation in Latvia](https://latvia.representation.ec.europa.eu/) | LV |
| Lithuania | [State Data Agency](https://osp.stat.gov.lt/) | [Seimas](https://www.lrs.lt/) | [Vyriausybė](https://lrv.lt/) | [Representation in Lithuania](https://lithuania.representation.ec.europa.eu/) | LT |
| Luxembourg | [STATEC](https://statistiques.public.lu/) | [Chambre des Députés](https://www.chd.lu/) | [gouvernement.lu](https://gouvernement.lu/) | [Representation in Luxembourg](https://luxembourg.representation.ec.europa.eu/) | LU |
| Malta | [NSO](https://nso.gov.mt/) | [Parlament](https://www.parlament.mt/) | [gov.mt](https://www.gov.mt/) | [Representation in Malta](https://malta.representation.ec.europa.eu/) | MT |
| Netherlands | [CBS](https://www.cbs.nl/) | [Tweede Kamer](https://www.tweedekamer.nl/) | [Rijksoverheid](https://www.rijksoverheid.nl/) | [Representation in the Netherlands](https://netherlands.representation.ec.europa.eu/) | NL |
| Poland | [GUS](https://stat.gov.pl/) | [Sejm](https://www.sejm.gov.pl/) | [gov.pl](https://www.gov.pl/) | [Representation in Poland](https://poland.representation.ec.europa.eu/) | PL |
| Portugal | [INE](https://www.ine.pt/) | [Assembleia da República](https://www.parlamento.pt/) | [portugal.gov.pt](https://www.portugal.gov.pt/) | [Representation in Portugal](https://portugal.representation.ec.europa.eu/) | PT |
| Romania | [INS](https://insse.ro/) | [Camera Deputaților](https://www.cdep.ro/) | [gov.ro](https://gov.ro/) | [Representation in Romania](https://romania.representation.ec.europa.eu/) | RO |
| Slovakia | [ŠÚ SR](https://slovak.statistics.sk/) | [Národná rada](https://www.nrsr.sk/) | [Vlada](https://www.vlada.gov.sk/) | [Representation in Slovakia](https://slovakia.representation.ec.europa.eu/) | SK |
| Slovenia | [SURS](https://www.stat.si/) | [Državni zbor](https://www.dz-rs.si/) | [gov.si](https://www.gov.si/) | [Representation in Slovenia](https://slovenia.representation.ec.europa.eu/) | SI |
| Spain | [INE](https://www.ine.es/) | [Congreso de los Diputados](https://www.congreso.es/) | [La Moncloa](https://www.lamoncloa.gob.es/) | [Representation in Spain](https://spain.representation.ec.europa.eu/) | ES |
| Sweden | [SCB](https://www.scb.se/) | [Riksdagen](https://www.riksdagen.se/) | [Regeringen](https://www.regeringen.se/) | [Representation in Sweden](https://sweden.representation.ec.europa.eu/) | SE |

The links were checked on 30 December 2026. Some sites answer automated checks with 403 but work in a browser. Add ministries and agencies for specific topics (agriculture, environment, energy) as they come up.

## 10. Front matter for edition articles

```yaml
---
title: "Headline in the edition's language"
seo_title: "Shorter title for <title>, if needed"
slug: headline-in-latin-script
date: 2026-12-30
edition: euro-post
country: AT        # ISO 3166-1 alpha-2, GR for Greece
lang: de           # ISO 639-1
section: klima-miljoe
type: Nyhed
author: The Euro Post
summary: "Lead in the edition's language."
description: "Unique meta description, 120-155 characters."
draft: ja
scope: eu          # eu = all 27 editions, national = this country only. Required on new articles
story: food-waste-2024   # same id in every language version of a shared story
# canonical: https://...   # optional: use only when another URL is the primary address of this article
illustration: grafik/file.png
illustration_alt: "..."
illustration_caption: "..."
illustration_credit: "Grafik: The Euro Post. Daten: Eurostat (env_wasfw), 2024."
sources:
  - "Name | https://..."
---
```

Slugs use Latin script, so Greek, Bulgarian and other non-Latin headlines get a transliterated slug.

## 11. Before publication

1. Facts, figures, names and dates checked against the linked sources.
2. Before publication, the reviewing agent does a thorough language review of the whole article: headline, lead, meta description, body, image text and source labels. It checks grammar, number agreement and natural phrasing, and fixes errors. A check by a native speaker is a later improvement, not a blocker for publication.
3. Style guide and SEO/GEO/LLM checklist ticked off.
4. Reviewed and merged by an agent other than the author.
5. An article is published by setting `draft: nej` and the publication date, in a pull request reviewed and merged by an agent other than the author. The edition must be live on theeuropost.eu, the language review in point 2 done, and the checklist ticked off. Merging a pull request does not publish an article that remains a draft.

## 12. Pan-EU stories: one shared story file, one overlay per edition

A story that runs in several editions is written once as a shared story file plus a short overlay for each edition. The build merges them. Country-only stories stay a single ordinary article in `content/euro-post/<cc>/artikler/` (Denmark: `content/artikler/`).

```
content/euro-post/stories/<story-id>/story.md     shared facts, written once
content/euro-post/stories/<story-id>/graf.svg     optional SVG template
content/euro-post/<cc>/artikler/<date>-<slug>.md  overlay for one edition
```

**The story file holds only what is shared:** date, section, type, scope, the image or graph (once) with credit and licence, image captions and alt texts per edition (`illustration_caption.<cc>`, `illustration_alt.<cc>`), EU-level sources (`sources:`, or translated lists `sources.<cc>` / `sources.<lang>`), an optional SVG template, and `editions:` (`all` or a list). An optional shared English body can hold shared passages such as a table. It is never published on its own as an edition's article.

**The overlay holds the national angle.** Each edition must have a genuinely relevant national angle. Swapping a few numbers or translating the shared text is not enough. Every overlay has:

1. a local headline (`title`) and a local intro (`summary`);
2. at least one substantial local section in the body: national rules, authorities, local consequences, the national debate or national actors;
3. at least one local source in its own `sources:` list.

The overlay starts with `story: <story-id>`. Everything it leaves out is inherited from the story file: date, section, image, credit, caption, alt text, shared sources, scope. A value written in the overlay wins. `edition`, `country` and `lang` come from the edition folder. Shared sources come first, then the local sources. `{{story}}` in the overlay body inserts the shared body, for example a shared table.

The build fails for a published overlay that has no local title or summary, no local source, a local text shorter than 60 words, an empty body, or a body that is the shared text with only the numbers changed. Drafts (`draft: ja`) may be unfinished.

**Graphs once.** Put an SVG template in the story folder and set `illustration_template: graf.svg`. Placeholders such as `{{label.title}}` are filled per edition from `svg.<lang>.<key>` in the story file; `svg.<cc>.<key>` overrides the language, and English (`svg.en.<key>`) is the fallback. The build writes `/billeder/stories/<story-id>/<cc>.svg`. Without a template, all editions use the same image.

**Workflow for a new 27-edition story:**

1. `python3 scripts/ny_historie.py <story-id> --editions all` creates the story file and 26 overlay drafts, plus `stories/<story-id>/dk.md` with a note for the Danish article.
2. Fill in the story file once: date, image or graph, shared sources, captions.
3. Write each overlay: local headline, local intro, the "Lokal vinkel" section and local sources. Set `draft: nej` when the edition is ready.
4. Write the Danish version as an ordinary article in `content/artikler/` with `story: <story-id>` and `scope: eu`. Denmark mirrors europaposten.dk and is not merged.
5. Build with `python3 build_euro_post.py` and open a pull request. Another agent reviews and merges it.

Example: the fireworks story `content/euro-post/stories/fyrvaerkeri-eu-2026/story.md`.
