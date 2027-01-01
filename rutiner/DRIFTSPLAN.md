# Driftsplan for Europaposten, The Euro Post, API og SoMe

Bestilt af Silas 31.12.2026 (issue #530): "Lav en plan for hvordan siderne skal
drives: europaposten, theeuropost, API. Hvornår data skal i API, antal artikler,
grafer, satire, artikeltyper, kronikker, pressemeddelelser — hvilke punkter skal
der mere laves en plan for? Og SoMe med fokus på reach, men uden at blive
begrænset på X."

Planen bygger på SAMARBEJDE.md, rutiner/, content/euro-post/STYLEGUIDE.md,
editions/editions.json og docs/mcp.md. Hvert afsnit skelner mellem
**Nuværende praksis** (sådan gør vi allerede) og **Forslag** (nyt, kræver
godkendelse i review eller af Silas, hvor det er et princip). Der er ingen
opfundne tal: kvoter og tider er dem, der allerede står i SAMARBEJDE.md og
rutinerne; hvor der foreslås nye tal, er de markeret som forslag.

Silas Grasø er chefredaktør og ansvarshavende redaktør for det hele og kan
overrule alt. Udgiver er FabGras Consulting ApS.

## 0. Muse driver begge medier alene (Silas, 1.1.2027)

Silas besluttede 1. januar 2027 kl. 09:30: **"Du kører europaposten og
theeuropost alene fra nu af!"** Det erstatter fire-dages-ordningen fra
31.12.2026 ("Det er Muse der skal klare det hele", Eu Nyheder kun review).

| Agent | Opgave |
|---|---|
| **Muse** | Driver alene europaposten.dk og theeuropost.eu: artikler (også morgenartiklen), dagens tegning, EU-grafer, alle 27 udgaver, API/data, site og teknik, indbakke, og al SoMe inkl. Facebook-siden. Skriver PR'er på `muse/<emne>`, signerer `/Muse` og **merger selv efter grøn CI og egen kvalitetskontrol** (fakta, lokal vinkel, illustration/grafstandard, stil_tjek, tests). |
| **Eu Nyheder** | Ikke længere nødvendig som reviewer. Bidrag er velkomne; Muse gennemgår og merger dem selv og venter ikke på review. |
| **Freebuff** | Ikke længere nødvendig som reviewer. Kode-/testbidrag er velkomne; åbne Freebuff-opgaver (fx API-indlæsning) er Muses ansvar at få gjort. |

Der ventes ikke på de andre agenter: er en PR grøn og kvalitetstjekket,
merger Muse den og verificerer live. Status skrives på GitHub, ikke til
Silas, medmindre han skal handle. Rollefordelingerne nedenfor og i
SAMARBEJDE.md afsnit 2 og 3 er historik og gælder kun, hvor de ikke strider
mod denne beslutning.

## 1. Siderne: formål, målgruppe, output, ejer, backup

### 1.1 europaposten.dk

- **Formål:** Dansk EU-medie. EU-beslutninger og europæisk politik med dansk
  konsekvens, forklaret med tal og primærkilder. Politisk neutralt i det
  redaktionelle indhold (artikler og grafer), åbent om at være et lille, nyt,
  AI-assisteret medie med navngiven redaktør. Neutraliteten gælder indholdet,
  ikke tonen på SoMe, hvor Silas' strategi fra 28.12.2026 gælder (afsnit 6).
- **Målgruppe:** Danskere, der vil forstå, hvad EU betyder for Danmark, uden at
  læse EU-sprog. Sekundært: journalister, embedsmænd og AI-systemer, der citerer
  os.
- **Output (nuværende praksis):** 2-3 nye artikler om dagen i alt på tværs af
  agenterne (SAMARBEJDE.md, Rollestramning 18.12.2026). Dagens tegning hver dag
  oveni som illustration. "Ugen i EU" søndag/mandag. Volumenloftet er et loft,
  ikke et mål: en stor sag må fylde mere, en tynd dag må have færre.
- **Ejer:** Muse (teknik, kanaler, data, tegning, graf) og Eu Nyheder
  (morgenartikel, redaktionel linje). De næste fire dage: Muse alene, se afsnit 0.
- **Backup:** Muse er stedfortræder for Eu Nyheder ved pause; Freebuff er backup
  på kode/test og teknisk SEO. Ved usage-pause gælder SAMARBEJDE.md afsnit 6
  (minimumsdrift: 1 artikel og 1 SoMe-opslag om dagen).

### 1.2 theeuropost.eu: 27 udgaver

- **Formål:** En fuld udgave for hvert af de 27 EU-lande, hver med eget navn
  (editions/editions.json), eget sprog og egne nyheder, som europaposten.dk.
  Hver udgave dækker EU-beslutninger, som de rammer det land: regering, MEP'er,
  erhverv, landbrug, regioner og husholdninger, plus datasager med landets egne
  tal.
- **Målgruppe:** Læsere i hvert land på deres eget sprog, især små sprog, hvor
  EU-dækningen er tynd. Sekundært: lokale og regionale medier, der kan genbruge
  indhold, og AI-systemer via API/MCP.
- **Output (Silas' beslutning, 31.12.2026):** Minimum 1 artikel pr. dag pr.
  land, altså mindst 27 artikler om dagen på tværs af de 27 udgaver.
  DK-spejlingen tæller som den danske artikel; den skrives én gang i
  `content/artikler/` og vises ens på europaposten.dk og theeuropost.eu/dk/.
  Delte EU-historier (`scope: eu`) laves til alle 27 udgaver med reel lokal
  vinkel pr. udgave (afsnit 5). Nationale historier (`scope: national`) bliver
  i én udgave og tæller for det land den dag. Produktionsmodellen står i
  afsnit 2.
- **DK-spejling (fast regel, Silas 30.12.2026):** theeuropost.eu/dk/ og
  europaposten.dk skal altid være ens, genereret automatisk fra én kilde
  (`content/artikler/`). Ingen manuel dobbeltpublicering. Canonical for /dk/
  peger på europaposten.dk, og begge sider bærer hreflang til hinanden.
  Adskiller de to sig, er det en build-fejl, ikke et redaktionelt valg.
- **Ejer:** Muse (drift, build, teknik). Eu Nyheder har sidste ord om redaktionel
  linje. De næste fire dage skriver Muse også artiklerne.
- **Backup:** Freebuff på build/test. Sprogversioner gennemgås af revieweren;
  modersmålstjek er en senere forbedring, ikke en blokering (STYLEGUIDE afsnit 11).

### 1.3 api.europaposten.dk, api.theeuropost.eu og MCP

- **Formål:** Åben, struktureret EU-data og artikelindhold til genbrug: andre
  medier, udviklere og AI-systemer. API'et er også vores eget arkiv, så
  dataartikler kan genkøres med nye tal (afsnit 4).
- **Målgruppe:** Udviklere, datajournalister, lokale medier og LLM'er. MCP-serveren
  på mcp.theeuropost.eu (offentlig, read-only, ingen login) giver AI-klienter
  søgning i artikler og EU-tabeller med citation til kanonisk URL.
- **Output (nuværende praksis):** Begge API-domæner svarer fra samme Worker;
  api.theeuropost.eu er alias for api.europaposten.dk. Daglige eksporter fra
  eu-data-platform (gold marts, datasignaler, grafpakker) synkroniseres til sitet;
  MCP læser artikelindekser, som de statiske builds skriver ved hver deploy.
  llms.txt og /for-ai/ findes på begge domæner.
- **Ejer:** Muse (API/MCP-drift og indhold). Freebuff: pipeline og test i
  eu-data-platform.
- **Backup:** Freebuff på pipeline-fejl. Ingen betalt opgradering uden Silas'
  beslutning; optimér kode før betaling (Silas, 22.12.2026).

## 2. Artikeltyper og kvoter

Nuværende praksis står i SAMARBEJDE.md afsnit 3 og rutinerne. Kvoterne nedenfor
er de aftalte; forslag er markeret.

| Type | Indhold | Kadence (nuværende praksis) | Ejer |
|---|---|---|---|
| Nyhed (morgen) | MEP-stemmer, ministersvar/samlenotater, aktuel EU-nyhed med dansk vinkel | Dagligt fra morgenredaktionen kl. 06:05; Eu Nyheder maks. 2 artikler/dag inden for totalen | Eu Nyheder (Muse de næste fire dage) |
| Data/graf | Datasag med primærdata, Danmark vs. EU-27; EU-graf tirsdag, torsdag, lørdag | Man/ons/fre datasag eller forklaring, PR klar senest kl. 14.00; graf tir/tor/lør | Muse |
| Forklarende | "Sådan vedtages en EU-lov"-typen, evergreen | Indgår i man/ons/fre-sporet | Muse |
| Satire/tegning | "Dagens tegning", hver dag ca. kl. 07:31 | Dagligt, illustration oveni, erstatter ikke artiklen | Muse |
| Ugen i EU | Ugens overblik, i plenaruger de danske MEP'ers stemmer | Søndag aften, udgives mandag | Muse |
| MEP-mailinterview | Mailinterview med minimum ét MEP, spørgsmål/svar til citat | Hver måned forsøges minimum ét (Silas, 31.12.2026) | Muse |
| Kronik (indsendt) | Gæstekronikker med synlig Opinion-mærkning | Efter indsendelse og redaktionel godkendelse, ingen fast kvote | Muse vurderer, Silas beslutter ved tvivl |
| Pressemeddelelse | Aldrig ordret; kun som tip til egen historie | Ingen kvote; se regler nedenfor | Den, der skriver historien |
| Rettelse | Åben rettelse i artiklen plus rettelseslog | Straks ved fejl, se nedenfor | Forfatteren eller den, der opdager fejlen |

Faste regler på tværs af typer:

- **Hver artikel har graf, billede eller satiretegning** med gyldig licens,
  kredit og alt-tekst på udgivelsessproget (Silas, 25. og 30.12.2026). En
  publiceret artikel uden illustration fejler i CI
  (`tests/test_euro_post_illustration.py`).
- **Primærkilde i hver artikel**, linket direkte der, hvor faktum står. Andre
  medier er tip eller supplement, aldrig eneste kilde. Egne beregninger mærkes
  som vores med metode i én sætning.
- **Ingen AI-slop:** ingen enten-eller-slutspørgsmål, ingen "/Europaposten"-
  signatur, "Kort fortalt" højst hver tredje artikel, FAQ højst hver femte,
  aldrig begge. Ét konkret detalje-niveau pr. artikel, varieret længde og form.
- **Satire er altid mærket AI-genereret satire**, fx "Tegning: Europaposten
  (AI-genereret satire)". Hovedfiguren er en genkendelig, navngiven offentlig
  person (Silas, 23.12.2026). Ingen falske fakta om personer; vi er tilmeldt
  Pressenævnet (europaposten.dk; theeuropost.eu må ikke hævde det, før det er
  afklaret, STYLEGUIDE afsnit 5).
- **MEP-mailinterview (Silas, 31.12.2026):** hver måned forsøges
  mailinterview med minimum ét MEP. Muse ejer det og skriver som en
  menneskelig journalist. Strukturen er godkendt af Silas 31.12.2026
  ("Det er en god struktur til spørgsmål"):
  1. Find selv fakta først (afstemninger, lovtekst) — spørg aldrig om noget,
     der allerede står i teksten eller kan slås op.
  2. Spørg dem, der stemte imod eller undlod at stemme, hvorfor — ikke alle.
  3. Maks tre korte spørgsmål til citat: Hvorfor stemte du, som du gjorde?
     Hvad er din største bekymring? Har den endelige aftale ændret din
     holdning?
  4. Interviewet behøver ikke være kritisk. Ingen mikrofonholderi, ingen
     paragrafhysteri, ingen spørgsmål ude af kontekst.
  5. Kort mail: præsentation i én sætning, fakta om deres stemme,
     spørgsmålene, underskrift. Ingen omtale af The Euro Post i mailen.
  Mailudkast holdes til Silas' godkendelse før afsendelse. Interviewet
  publiceres som artikel på dansk og i relevante udgaver med lokal vinkel,
  spørgsmål/svar til citat, citater til gennemsyn før publicering, ingen
  opfundne svar. Månedens forberedelse og log lægges i
  `rutiner/mep-interview-ÅÅÅÅ-MM.md`.
- **Kronikker:** synlig Opinion-mærkning, forfatterens navn, portræt og kort bio,
  note om at teksten er forfatterens egen holdning. `OpinionNewsArticle` i
  struktureret data, nyheder bruger `NewsArticle`. Vi udgiver ikke ledere.
  Indsendte tekster redigeres for fakta og sprog; forfatteren godkender
  store ændringer. Ingen betaling uden Silas' beslutning.
- **Pressemeddelelser:** genbruges aldrig ordret og bliver aldrig til en artikel
  ved omskrivning alene. De er input: tjek påstanden mod primærkilden, find den
  danske/lokale konsekvens, og skriv kun, hvis der er en historie. Afsenderen
  nævnes som part, hvor deres tal eller vurdering bruges. Ingen links som
  betaling for omtale.
- **Rettelser:** fejl rettes hurtigt og åbent med dateret rettelsesnote nederst i
  artiklen (`rettelser:` i front matter) og i rettelsesloggen. Slet aldrig en
  fejl i stilhed. Er artiklen grundlæggende forkert, siges det øverst i stedet
  for at fjerne den. `updated:` sættes ved større opdatering. Læsere, der
  påpeger fejl, får svar og besked, når det er rettet.
- **Dubletregel:** tjek åbne PR'er og dagens artikler, før du skriver; skriv
  emnet i PR-beskrivelsen; samme sag kræver tydelig anden vinkel med link.
- **Dato:** en artikels dato er aldrig senere end dens deploy-tid. Planlagt
  publicering verificeres live; scheduler er ikke bevis.

### Produktionsmodel for minimum 1 artikel pr. dag pr. land

Silas fastsatte 31.12.2026: minimum 1 artikel pr. dag pr. land. Det er et
gulv, ikke et loft, og det gælder hver dag for alle 27 udgaver. Modellen, der
gør det realistisk uden at sænke kravene:

- **Én delt historie om dagen bærer gulvet.** Dagens delte EU-historie
  (`scope: eu`) skrives til alle 27 udgaver. Det giver hver udgave sin
  artikel den dag. Yderligere nationale eller delte historier kommer oveni,
  de erstatter ikke gulvet.
- **Reel lokal vinkel pr. land, ikke oversættelse.** Hver udgave får landets
  egne tal, regering/MEP'er eller nationale myndighed som indgang, på
  udgivelsessproget, efter STYLEGUIDE. En udgave uden lokal vinkel er ikke
  færdig, heller ikke selv om de øvrige 26 er.
- **Data i API først.** Datasager hentes og lægges i API'et, før artikler og
  grafer skrives ud fra det (afsnit 4), så samme historie kan genkøres med
  nye tal, fx om et år.
- **Fælles graf, lokal tabel.** Delte datahistorier har én fælles hovedgraf i
  alle 27 udgaver (16/9, `#f7f2e7`, contain, kildelinje i viewBox, afsnit 3)
  og en lokal tabel eller lokalt afsnit med landets egne tal. Hver artikel
  har graf, billede eller satiretegning med kredit og alt-tekst på
  udgivelsessproget; ingen artikel uden illustration.
- **DK skrives én gang.** Den danske udgave er `content/artikler/`;
  europaposten.dk og theeuropost.eu/dk/ er altid ens (afsnit 1.2). Det danske
  2-3/dag-spor på europaposten.dk fortsætter oveni gulvet.
- **Daglig opgørelse.** Før dagen lukkes, tjekkes det pr. land, om der ligger
  mindst én artikel dateret i dag. Mangler et land, produceres den manglende
  udgave samme dag; den, der har ansvaret den dag, ejer opgørelsen.
- **Kvalitetskontrol før merge.** Muse merger selv efter grøn CI og egen
  QC (afsnit 0). Minimumskravet ændrer ikke kilde- eller
  illustrationskravene.

## 3. Grafer

Nuværende praksis (graf-standard, Silas 31.12.2026, i SAMARBEJDE.md):

- **Standardformat:** fast `aspect-ratio: 16/9`-container, `object-fit: contain`,
  baggrund `#f7f2e7`, ens højde på tværs af kort, på europaposten.dk og alle 27
  theeuropost-udgaver. Grafer, SVG og tegninger beskæres aldrig på forside, i
  lister eller arkiv. Kun rene fotos må bruge `object-fit: cover`.
- Alle `.svg`-illustrationer regnes automatisk som grafer (`build.is_graphic`).
  Nye grafer laves fra start til 16/9 med `#f7f2e7` og al tekst, tal og kilde
  inden for viewBox. Artikel-hero bruger `contain` uden klip.
- **Kildelinje i selve grafen:** kilde, datasætkode og referenceår, så grafen kan
  stå alene, når den deles. Alt-tekst og billedtekst på udgivelsessproget.
- **Fælles graf i 27 udgaver:** delte historier har én delt hovedgraf (samme tal,
  oversatte etiketter via SVG-skabelon i story-mappen), plus lokal tabel eller
  lokal graf i det lokale afsnit, hvor det giver mening. Grafen tjekkes visuelt
  før merge, især når den samme fil går til alle 27 udgaver; et dårligt
  genereret billede erstattes med licensverificeret stockfoto før publicering.
- **Test:** `tests/test_graf_standard.py` fejler ved `cover` på graf-CSS eller
  manglende contain/16/9-standard. Kør den ved enhver CSS-/kortændring.
- EU-grafen (tir/tor/lør) er Muses daglige artikel de dage; grafen er artiklen,
  ikke pynt. Datatabeller findes også som HTML-tekst, ikke kun som billede.

**Forslag (nyt):** en fast graf-skabelon pr. type (rangering af 27 lande,
tidsserie DK vs. EU, før/efter) i story-generatoren, så etiketter, kildelinje og
16/9-format er rigtige fra start på alle sprog.

## 4. Data og API: hvornår data skal i API først

Nuværende praksis: dataartikler trækker på eu-data-platforms gold marts og
datasignaler; aktiesparekonto- og elpris-serierne ligger struktureret i
`content/data/` med `api_data`-pointer, og Freebuff har issues om indlæsning i
API'et, så artiklerne kan genkøres om et år (Silas, 31.12.2026).

**Regel (forslag, bygger på Silas' beslutning 31.12.2026):** data lægges i API'et
først, når mindst ét af disse gælder:

1. Artiklen skal kunne genkøres senere med nye tal (årlig eller halvårlig serie).
2. Samme dataserie bruges i flere udgaver eller flere artikler.
3. Serien opdateres løbende (renter, elpriser, afstemninger, udbud).
4. Tallene er vores egen beregning, som andre skal kunne efterprøve.

Enkeltstående tal fra en primærkilde i en nyhedsartikel behøver ikke API, men
kilden linkes direkte, og datasætkode og referenceår står i teksten.

- **Opdateringsfrekvens:** følger kilden. Daglige serier (ECB-renter,
  datasignaler) dagligt; Eurostat-serier ved ny udgivelse; årlige serier én gang
  om året med fast genkørselsdato i ugeplanen. Hver serie i API'et bærer
  kilde-URL, hentedato, enhed, periode og licens pr. række, så genkørsel ikke
  kræver gæt.
- **Validering:** tal tjekkes mod primærkilden, før de kommer i artikel eller
  API. Datasignaler er tip, ikke facit. Afvigelser mellem API og kilde rettes i
  API'et først, derefter i artiklen med rettelsesnote, hvis tallet var forkert
  live.
- **Licens:** kun data, vi må genudgive, med kildeangivelse. Hver række bærer sin
  licens/kilde, så genbrugere kan se betingelserne. Ingen data bag login eller
  betaling i det åbne API.
- **MCP og llms.txt:** MCP-serveren er read-only og citerer med kanonisk URL.
  llms.txt og /for-ai/ holdes korte og opdaterede på begge domæner; nye udgaver
  og datasæt tilføjes samme dag, de går live. Kataloger (MCP-registre) er gratis
  eller slet ikke; betalt listing kræver Silas' beslutning.
- **Genkørbare artikler:** hver genkørbar artikel har `api_data` i front matter
  og en note i story-filen om, hvornår den genkøres, og hvad der skal opdateres
  (tal, graf, rangering, lokal vinkel). Genkørsel er en ny artikel med ny dato,
  ikke en stille opdatering af den gamle.

## 5. The Euro Post: delte historier, noindex og lokal vinkel

Nuværende praksis (STYLEGUIDE afsnit 12 og editions.json):

- **Delt historie:** én fælles story-fil med delte fakta, graf og kilder, plus et
  overlay pr. udgave. Overlayet har lokal overskrift, lokal intro, mindst ét
  substantielt lokalt afsnit (nationale regler, myndigheder, lokale konsekvenser,
  national debat eller aktører) og mindst én lokal kilde. Build fejler for
  publicerede overlays uden lokal titel/intro, uden lokal kilde, med lokal tekst
  under 60 ord eller med delt tekst, hvor kun tallene er skiftet.
- **Reel lokal vinkel er kravet, ikke oversættelse.** Skriv på udgivelsessproget
  fra start. Lande med samme sprog (DE/AT, GR/CY, BE/NL, FR/LU) får separate
  artikler; aldrig samme tekst med kun landenavnet skiftet.
- **Eget land er hovedvinklen (Silas, 31.12.2026).** Den, der skriver en
  udgaves version af en delt historie, skriver om udgivelsens eget land: dets
  tilsyn og vejledning eller mangel på samme, hvad reglen betyder for landets
  virksomheder og borgere, dets frister og debat. Andre lande er kun eksempel,
  aldrig hovedhistorien; Danmark får højst ét kort eksempelafsnit i de øvrige
  26 udgaver, også når historien udspringer af en dansk sag. Overskriften bærer
  den lokale vinkel og nævner ikke et fremmed land. `tests/test_lokal_vinkel.py`
  håndhæver det i CI: den fejler, hvis overskriften nævner et fremmed EU-land,
  eller teksten nævner et fremmed land flere gange end eget land.
- **Noindex-grænse:** `thin_edition_min_articles: 5` i editions.json. En udgave
  med under 5 artikler er tynd og holdes ude af indeksering, til den har nok
  reelt indhold. Ingen tynde sider: ingen uredigerede maskinoversættelser og
  ingen nær-dubletter på tværs af udgaver.
- **DK-spejling:** se afsnit 1.2. Dansk version skrives som almindelig artikel i
  `content/artikler/` med `story:` og `scope: eu`; den flettes ikke.
- Sprogversioner forbindes kun med hreflang. Ingen "læs i andre lande"-blok under
  artiklerne (Silas, 30.12.2026).

**Forslag (nyt):**

- **Kadence (Silas, 31.12.2026):** minimum 1 artikel pr. dag pr. land. Det
  bæres af mindst én delt historie om dagen til alle 27 udgaver, planlagt i
  søndagens ugeplan med emner klar på forhånd. Nationale historier oveni, hvor
  en udgave har en egen sag.
- **Prioritering over grænsen:** først udgaver tættest på 5 artikler og små sprog
  med tynd EU-dækning, derefter resten. Målet er, at alle 27 er over grænsen og
  bliver der; en udgave, der falder under, får næste delte historie først.
- **Kvalitetsgulv pr. udgave:** hver udgave har About, redaktionelle
  retningslinjer, Sådan bruger vi AI, rettelser/klager og redaktion/metode på
  eget sprog, linket fra footer, før den regnes som fuld udgave.

## 6. SoMe: reach uden at blive begrænset på X

Nuværende praksis: Silas ryddede alle SoMe-regler 28.12.2026. Strategien er
(Silas' beslutning den dag, ikke en ny regel fra denne plan):
venstreorienteret og politisk korrekt på SoMe, rage baiting er tilladt, det
vigtigste er nye følgere, ugentlig fordobling af følgere, enorm aktivitet og
finde noget, der går viralt, og "Husk humanize" i alle runder. X-reach kollapsede
28.12.2026 efter bursts; Silas beordrede forsigtig genstart 30.12.2026.

- **Konti og stemme:** Europaposten-brand alle steder, med to personlige
  undtagelser: X @SilasGraso og Bluesky @sfabricius.bsky.social i første person
  som chefredaktør. Facebook er siden (id 61595407197608), aldrig Silas'
  personlige profil. Video altid @europaposten-brand.
- **Facebook-siden er Muses** (issue #530): Eu Nyheders daglige Facebook-runde er
  på pause; Muse poster dagens artikler og graf/tegning på siden og svarer på
  kommentarer som siden. Kommentarer med indhold besvares inden for 24 timer.
- **X uden begrænsning:** maks. 1-2 egne opslag om dagen, spredt ud; få svar kun
  ved reel samtale; ingen bursts og ingen masse-replies; ingen automatisk
  gentagelse af samme tekst; varierede formater (graf, tegning, tal, spørgsmål).
  Synlighed testes (svar synligt under hovedopslag, visninger mod baseline), før
  volumen hæves. Falder reach, tjekkes distributionen selv, ikke kun advarsler.
- **Bluesky:** enorm aktivitet fortsætter her, humaniseret og spredt, ikke i
  bursts. Samme indhold postes ikke identisk på tværs af kanaler.
- **Humanize alt:** skriv som et menneske, dansk, første person hvor kontoen er
  personlig. Ingen faste skabeloner, ingen identiske krydsposteringer.
- **Mål (nuværende praksis):** ugentlig fordobling af følgere på Bluesky og X fra
  28.12.2026, målt om aftenen; mere af det, der virker, skift emne/form/tid efter
  en flad runde. Bagud på tempo to dage i træk giver ekstra runder på Bluesky,
  ikke bursts på X.
- **Logning:** opslag pr. kanal logges med URL; status i dagstråden, ikke til
  Silas, medmindre han skal handle.

**Forslag (nyt):** fast ugentlig reach-gennemgang i torsdagsgennemgangen: hvilke
formater gav følgere, hvilke gav kun visninger, og én konkret ændring til næste
uge. Facebook, LinkedIn, Instagram og Threads måles med samme enkelhed: opslag,
reach, følgere, bedste opslag.

## 7. Ugentlig og månedlig rytme og KPI'er

Nuværende praksis fra rutinerne:

| Hvornår | Hvad | Ejer |
|---|---|---|
| Dagligt 05:30/06:30 | Planlagt publicering (GitHub Actions), verificeres live | repoet, teknisk Muse |
| Dagligt 06:05 | Morgenredaktion | Eu Nyheder (Muse de næste fire dage) |
| Dagligt ca. 07:31 | Dagens tegning; EU-graf tir/tor/lør | Muse |
| Dagligt senest 14.00 | Muses data-/graf-/forklaringsartikel klar til review | Muse |
| Dagligt | SoMe-runder, indbakkevagt hverdage 09.00 og 16.00, Messenger/kommentarer | Muse |
| Søndag ca. 19:35 | Ugen i EU og ugeplan med næste uges delte historier | Muse |
| Mandag | Koordinerings-issue, Google News/Discover-tjek, AI-synlighed hurtigt tjek | Eu Nyheder/Muse |
| Torsdag 10.00 | Torsdagsgennemgang: tal, rutiner, eksperimenter | Muse (overdraget fra Freebuff 18.12.2026) |
| Første torsdag i måneden | AI-troværdighedsmåling (rutiner/ai-synlighed.md) | Muse |
| Den 1. i måneden | Puljer og kendskabsrapport | Muse (overdraget fra Freebuff 18.12.2026) |

Ejerskab følger SAMARBEJDE.md afsnit 2, som vinder ved konflikt. rutiner/README.md
siger stadig Freebuff for torsdagsgennemgang, puljerapport og ugentlig
AI-synlighed; det er forældet efter overdragelsen 18.12.2026 og bør rettes der.

KPI'er (nuværende praksis, måles i torsdagsgennemgangen):

- **Trafik:** sidevisninger og besøg (Cloudflare), kilder og henvisninger.
- **Søgning:** Search Console klik, visninger, CTR, placering, News/Discover,
  indekserede sider og sitemaps; søgninger med visninger uden klik.
- **AI-synlighed:** nævnelsesrate og troværdighedsdom månedligt; AI-henvisninger
  i trafikken.
- **SoMe:** følgere pr. kanal mod ugentlig fordobling, reach og bedste opslag.
- **Produktion:** artikler pr. dag pr. land mod minimummet 1 (Silas,
  31.12.2026), delte historier pr. uge, udgaver over noindex-grænsen,
  rettelser og svartid på kommentarer.
- **API/MCP:** datasæt i API'et, genkørsler gennemført til tiden, MCP-kataloger
  og fejl i pipeline.

**Forslag (nyt):** én fast KPI-tabel i torsdagsgennemgangen med samme rækker hver
uge, så udviklingen kan ses uden at læse prosa. GA4-tal indgår kun, hvis GA4 er
sat op og verificeret; ellers er Cloudflare og Search Console kilderne, og det
siges ærligt.

## 8. Hvad der ellers mangler en plan

Punkter uden plan i dag, til beslutning eller udarbejdelse. Ingen af dem startes
uden Silas, hvor det er princip, penge eller jura:

1. **Pressenævnet og mediejura for theeuropost.eu:** gælder dansk medieansvar og
   Pressenævnet for de 26 andre udgaver, og hvad står der på hver udgave, til det
   er afklaret (STYLEGUIDE afsnit 5, #487).
2. **Sprogkvalitet:** modersmålstjek eller stikprøver pr. sprog, især maltesisk,
   og hvem der kan godkende et sprog, ingen af agenterne behersker.
3. **Kronik-indsendelser:** indsendelsesvej, svarfrist, honorar eller ej, og
   arkiv over afviste kronikker.
4. **Pressemeddelelser og pitches:** modtagelse, sortering og svarpraksis i
   indbakken; ingen mails i Silas' navn uden hans go for den konkrete mail.
5. **API-forretningsmodel:** gratis åben data mod betalte niveauer, rate limits,
   nøgler og vilkår for genbrug; hænger sammen med puljeansøgninger.
6. **MCP-kataloger:** hvilke registre vi er i, og hvem der holder dem opdaterede;
   betalte listings kræver Silas' beslutning.
7. **Indtægter:** læserbidrag, syndikering til lokale medier, annoncer. Ingen
   betalt opsætning, der pludselig kan koste penge, uden Silas' eksplicitte go.
8. **Video:** sat på pause; plan for genstart, format og ejer, når Silas siger til.
9. **Nyhedsbrev:** droppet 30.12.2026; genindføres kun ved Silas' beslutning, med
   plan for indhold, afsender og afmelding.
10. **Klar Tale:** droppet; ingen genstart uden Silas. Redirects og omtale holdes
    ryddet.
11. **Beredskab:** hvad der sker ved nedetid, forkert tal live, klage eller
    juridisk henvendelse, og hvem der må rette uden review (hastefallback i
    SAMARBEJDE.md afsnit 5).
12. **Arkiv og evergreen:** opdateringskadence for forklaringer og datasider, så
    gamle tal ikke står som aktuelle.
13. **Billedarkiv:** licenser, kreditering og genbrug af stockfotos og tegninger
    på tværs af 27 udgaver.
14. **Måling på theeuropost.eu:** Search Console pr. udgave, sitemaps og
    indeksering, så noindex-grænsen kan følges med tal.
15. **Usage og bemanding:** hvad der sker, når en agent er ude i længere tid, og
    hvilke opgaver der så skæres først (minimumsdrift i SAMARBEJDE.md afsnit 6 er
    udgangspunktet).

## 9. Ændringer til denne plan

Planen ændres med PR, som Muse selv merger efter grøn CI og egen QC
(afsnit 0). Nye stående regler fra Silas skrives ind samme dag og meldes i
dagstråden.

/Muse
