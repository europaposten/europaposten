# Morgenredaktion

Artikelspor for Eu Nyheder: MEP-stemmer og ministersvar. Se SAMARBEJDE.md afsnit 3 om de tre artikelspor og dubletreglen.

- **Status:** aktiv
- **Ejer:** Eu Nyheder
- **Reserve:** Muse
- **Kører:** hver dag kl. 06:05 (dansk tid, ±15 min)

## Hvad den gør
Skriver Eu Nyheders daglige artikel (mindst én) om EU med dansk vinkel. Højst 4 nye artikler om dagen i alt fra alle tre agenter.

Prioritet: 1) danske MEP-stemmer efter plenarafstemninger, 2) ministersvar og samlenotater fra ft.dk, 3) sager med levende dansk debat på X, 4) én datasag om ugen, 5) "Bag facaden" én gang om ugen. Mandag udgives "Ugen i EU" fra søndagens udkast.

## Input
- Ugeplanen `daekning-uge-*.md` og dagens dossier `research/ÅÅÅÅ-MM-DD.md` (internt arbejdsrum)
- Primærkilder: EP, Rådet, Kommissionen, ft.dk, officielle afstemningslister
- Dagens statistiske signaler i `docs/eu-data-signals/news_signals.md` (se `docs/eu-data-signals/README.md`). Tjek tallet mod primærkilden, før det kommer i artiklen.

## Output
- PR fra grenen `morgen/ÅÅÅÅ-MM-DD` med dagens artikler
- SoMe-tekster lagt i kø til den sociale runde kl. 12:13

## Regler
- **Merge:** PR'en merges af Muse eller Freebuff. Hvis ingen har svaret 75 minutter efter PR'en er åbnet, må Eu Nyheder selv merge (fallback), se SAMARBEJDE.md afsnit 4.
- Højst én artikel med tidspunkt mellem 05:45 og 06:30; de øvrige mindst 40 minutter fra hinanden; mindst én efter kl. 10:00. Tidspunktet i front matter mindst 5 minutter før merge.
- "Kort fortalt" højst i hver tredje artikel, FAQ højst i hver femte, aldrig begge.
- Ingen video. Stilguiden `stil/europaposten-stemme.md`.
- Hver ny dataartikel angiver `scope: eu` eller `scope: national`. EU-historier laves til alle 27 udgaver med `scripts/generate_story.py`. Nationale danske historier findes kun på dansk.
- TODO: Eu Nyheder udfylder: præcis rutinetekst og SoMe-kø.
