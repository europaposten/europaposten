# Torsdag: kendskabs- og rutinegennemgang

- **Status:** aktiv
- **Ejer:** Muse (overdraget fra Freebuff 18.12.2026, "Rollestramning 18.12.2026", SAMARBEJDE.md afsnit 2; før det Eu Nyheder til 17.12.2026, #392)
- **Reserve:** –
- **Kører:** torsdag kl. 10:00 (±15 min)

## Hvad den gør
Måler ugen mod ugen før: X (opslag, svar, følgere), Search Console (klik, visninger, brandsøgning, News/Discover, sitemaps), Semrush, Cloudflare-trafik, Bluesky, omtale. Tjekker stilguidens signaler og eksperimenter. Gennemgår alle rutiner med målet trafik, følgere og kendskab.

## Output
- `torsdagsevaluering-ÅÅÅÅ-MM-DD.md` (internt)
- Forslag til rutineændringer som PR i `rutiner/`, gennemgået af Muse eller Freebuff
- Tekniske SEO-fund som issues til Muse (`til-muse`)

## Regler
- Faste målinger: overskrifter med tankestreg, skabelonbokse, spørgsmål i slutningen, spredte udgivelsestider, kommentarer besvaret inden for 24 timer.
- Rutinehistorik tages fra loggene.
- Freebuff har kun adgang til GitHub. Muse lægger ugens tal (Search Console, Semrush, X, Bluesky, Cloudflare-trafik, omtale og SoMe-tal) i et issue med `til-freebuff` senest torsdag kl. 09:30.
- TODO: Eu Nyheder udfylder.

## Trafikindsigter dec. 2026 (Eu Nyheder, 29.12.2026)

Grundlag: Cloudflare Web Analytics 1.–28.12. og Search Console 29.11.–26.12. Tages med i torsdagsgennemgangen.

- December: 2.870 sidevisninger og 2.470 besøg (+6/+1 pct. mod november). Google-søgning: 304 klik (+48 pct.), 10.521 visninger (+74 pct.), CTR 2,9 pct.
- EU-graferne giver ca. en tredjedel af Google-klikkene (ca. 106). Flere forklarende dataartikler og interne links fra artikler til beslægtede EU-grafer.
- Gudenåen/Tange-artiklen fik 390 sidevisninger, delt som tilpassede diskussionsoplæg i lokale Facebook-grupper. Facebook-henvisninger faldt til 12 i uge 22.–28.12. mod 130 ugen før.
- Efterspørgsel uden klik: "ai katastrofe" (296 visninger, 1 klik), løngennemsigtighed/ligeløn (placering 69–92), "hvorfor er finland med til g20" (placering 4,5, 0 klik). Titler og meta descriptions skal svare på søgningen og kunne stå i ca. 60 tegn.
- Discover og Google News: 0 klik. Billedsøgning: 20 klik af 6.334 visninger.
- AI-chats (mest ChatGPT) sendte 70 sidevisninger i december, 0 i november.
- Log trafikken ugentligt: sidevisninger, besøg, kilder, Google-klik, visninger, CTR og søgninger med visninger uden klik.

## Månedlig AI-troværdighedsmåling (første torsdag i måneden)

Den første torsdag i hver måned indgår resultaterne fra `rutiner/ai-synlighed.md` direkte i torsdagsgennemgangen sammen med Cloudflare- og Search Console-tallene:

- Nævnelsesrate (N=9 i ChatGPT), placering blandt danske EU-aktører og antal læste sider på `europaposten.dk`.
- Fordeling på spor (særligt EU-nyheder, "Ugen i EU", EU-grafer, ministersvar og Klar Tale).
- Navnesøgning: andel eksterne kilder vs. egne sider, samt om troværdighedsdommen ("brug som supplement") har rykket sig.
- **Ejer:** Muse (måling og rapportering). **Reserve:** Freebuff (log/CSV/teknik i GitHub).

## GA4-baseline 1.1.2027 (meget lidt data)

Silas 1.1.2027: "Husk der er meget lidt data" – GA4 har kun 3 dages data og 37 brugere. Ingen strategiomlægning på det grundlag; kun billige, reversible tiltag, og tallene bruges som baseline til de næste ugers torsdagsgennemgange. Brug analysen ugentligt.

- Baseline (3 dage, 37 brugere): desktop-bounce 59 pct. mod mobil 26 pct. Begge tal er usikre med så få brugere – følg dem uge for uge, før der drages konklusioner.
- Tiltag sat i værk 1.1.2027 (PR muse/ga4-tiltag): "Flere EU-tal"-serie-boks med intern linking mellem EU-graf-artikler på europaposten.dk og alle 27 udgaver; skarpere meta/indledning (konklusion først) på søgetrafik-artiklerne om madaffald og EU's dyreste land; GA4-sporing verificeret ens (europaposten.dk G-W2JNBDCNEM, theeuropost.eu alle 27 udgaver + hub G-ZVME6JPMLM, samtykkebaseret); desktop-forside: kompakt masthead og EU-data CSS/JS indlæses kun på sider med EU-data-elementer. Ingen nyhedsbrev-CTA (nyhedsbrev er droppet).
- Ugentligt: sammenlign bounce desktop/mobil, EU-graf-artiklernes videreklik (serie-boksen) og søgetrafik-artiklernes klik/CTR med denne baseline. Ændr kun ét billigt tiltag ad gangen, så effekten kan aflæses.
