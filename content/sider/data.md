---
title: Åbne data fra Europaposten
summary: Grafer, der sammenligner Danmark og EU, plus elstrømme, udbud, lobbyregister og sanktioner. Tallene kan efterprøves hos kilden og bruges frit med kreditering.
updated: 2026-12-29
---

Europaposten viser her de seneste sammenligninger mellem Danmark og EU og de datasæt, der ligger bag vores artikler. Graferne og tabellerne hentes fra vores dataplatform og opdateres, når nye officielle tal kommer ind. CSV-filerne kan downloades og bruges frit under [Creative Commons CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.da). Det eneste krav er kreditering: "Kilde: Europaposten.dk" med link til denne side.

Hele kataloget med 11 åbne EU-datasæt ligger frit tilgængeligt uden API-nøgle på [api.europaposten.dk](https://api.europaposten.dk) (inklusive `/v1/ontology` og `/v1/datapackage.json`). Se også alle redaktionelle grafer samlet på [EU-grafer](/eu-grafer/).

## Danmark og EU i tal

Graferne viser Danmark og EU for inflation og ledighed. Hold musen eller fingeren over en måned for at se tallene. Kilden står under hver graf.

<div class="eu-data-board" data-eu-data-board data-manifest="/data/eu-platform/manifest.json"></div>

{{data_tabeller_inflation_ledighed}}

Tallene kan også hentes som JSON: [inflation](/data/eu-platform/charts/dk_hicp_vs_eu.json) og [ledighed](/data/eu-platform/charts/dk_unemployment_vs_eu.json).

## Elstrømme over Danmarks grænser

ENTSO-E måler den fysiske elstrøm mellem budzoner. Grafen viser megawatt over de danske forbindelser til Tyskland, Norge og Sverige. Du kan filtrere på grænse og retning. Tidspunktet er den seneste måling i udsnittet.

<div class="eu-data-pack" data-eu-data-pack="energy" data-src="/data/eu-platform/packs/energy.json"></div>

{{data_tabel_el}}

Udsnittet kan også hentes som JSON: [elstrømme](/data/eu-platform/packs/energy.json).

**Kilde og metode:** ENTSO-E Transparency Platform, physical flows, artikel 12.1.g. Enheden er megawatt (MAW i kilden). Retningen følger ENTSO-E: out_domain er den zone, strømmen går fra, og in_domain er den zone, den går til. Når samme retning har to målinger på samme tidspunkt, viser grafen summen. Summen er Europapostens beregning. Tidspunkterne vises i dansk tid. Tallene må bruges frit med kreditering under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.da). De kan efterprøves på [transparency.entsoe.eu](https://transparency.entsoe.eu/) og i [vores katalog](https://api.europaposten.dk).

## EU-udbud i Danmark (TED)

TED er EU's database over offentlige udbud. Tabellen viser nylige bekendtgørelser med dansk ordregiver og, hvis du slår filteret fra, også andre EU-lande. Overslaget er det beløb, ordregiveren selv har angivet, og valutaen følger udbuddet. Søjlerne viser antal bekendtgørelser efter land eller sektor.

<div class="eu-data-pack" data-eu-data-pack="ted" data-src="/data/eu-platform/packs/ted.json"></div>

{{data_tabel_ted}}

Udsnittet kan også hentes som JSON: [EU-udbud i Danmark](/data/eu-platform/packs/ted.json).

**Kilde og metode:** Tenders Electronic Daily (TED) via EU's Search API. Vi viser notice-id, dato, ordregiver, CPV-sektor og anslået værdi. Danske udbud er dem, hvor køberlandet er Danmark. Tallene kan efterprøves på [ted.europa.eu](https://ted.europa.eu/).

## Danske organisationer i EU's lobbyregister

EU's åbenhedsregister viser, hvem der forsøger at påvirke Kommissionen, Parlamentet og Rådet. Her står de danske registranter og de organisationer, der har opgivet de højeste lobbyudgifter. Du kan skifte mellem danske organisationer og de største EU-udgifter.

<div class="eu-data-pack" data-eu-data-pack="lobby" data-src="/data/eu-platform/packs/lobby.json"></div>

{{data_tabel_lobby}}

Udsnittet kan også hentes som JSON: [lobbyregister](/data/eu-platform/packs/lobby.json).

**Kilde og metode:** EU Transparency Register, officielt XML-udtræk. Udgifter er de beløb, organisationerne selv har indberettet, i euro. Rangeringen ser bort fra beløb over 50 mio. euro. EP-adgang er antal akkrediterede personer. Tallene kan efterprøves i [åbenhedsregistret](https://transparency-register.europa.eu/).

## EU-sanktioner

EU fører en konsolideret liste over personer, enheder og grupper under de enkelte sanktionsregimer. Tabellen tæller opførelser pr. regime og hvor mange, der er kommet til de seneste 90 dage.

<div class="eu-data-pack" data-eu-data-pack="sanctions" data-src="/data/eu-platform/packs/sanctions.json"></div>

{{data_tabel_sanktioner}}

Udsnittet kan også hentes som JSON: [EU-sanktioner](/data/eu-platform/packs/sanctions.json).

**Kilde og metode:** EU Sanctions Map og EU's konsoliderede finansielle sanktionsliste. Hver række er et regime, fx UKR for foranstaltninger over for Ruslands krig mod Ukraine. Tallene kan efterprøves på [sanctionsmap.eu](https://www.sanctionsmap.eu/).

## Danske MEP'ers stemmer om EU's langtidsbudget

[europaposten-mff-afstemning-dk-2026-04-28.csv](/static/data/europaposten-mff-afstemning-dk-2026-04-28.csv)

{{data_tabel_mff}}

De 15 danske medlemmer af Europa-Parlamentets stemmer ved afstemningen om Parlamentets position til EU's næste langtidsbudget (MFF 2028–2034) den 28. april 2026. Parlamentet vedtog positionen med 370 stemmer for, 201 imod og 84 undlod. De danske stemmer fordelte sig 5 for, 8 imod og 2 undlod.

**Kilde og metode:** Navneafstemningen er hentet fra Europa-Parlamentets officielle afstemningsdata via HowTheyVote.eu (afstemning 190026) og krydstjekket mod Parlamentets plenarprotokol. Partitilhørsforhold er medlemmernes danske parti ved afstemningen. Felter: navn, parti, gruppe i Europa-Parlamentet, stemme (for/imod/undlod).

## Nordsøens fiskekvoter 2027

[europaposten-fiskekvoter-nordsoeen-2027.csv](/static/data/europaposten-fiskekvoter-nordsoeen-2027.csv)

{{data_tabel_fisk}}

Totalkvoterne for de fælles bestande i Nordsøen for 2027, som EU, Norge og Storbritannien blev enige om den 10. december 2026: torsk, mørksej, kuller og nordsøsild med ændring i forhold til 2026.

**Kilde og metode:** Tallene er fra Norges Nærings- og fiskeridepartement og EU-Kommissionens pressemeddelelse af 10. december 2026, som gengivet i vores artikel [Torskekvoten skæres med 32,5 pct.](/artikler/fiskekvoter-2027-torsk-32-procent/). Kvoterne er totalkvoter for alle parter, ikke den danske andel. Felter: art, område, totalkvote 2027 i ton, ændring fra 2026 i procent.

## Fejl og rettelser

Finder du en fejl i et datasæt, så skriv til redaktionen. Rettelser registreres i vores [rettelseslog](/rettelser-og-klager/), og filen opdateres med ny dato i navnet, så gamle versioner kan skelnes fra nye.
