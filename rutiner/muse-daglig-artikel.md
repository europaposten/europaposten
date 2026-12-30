# Muses daglige artikel: data, EU-grafer og forklaringer

- **Status:** ny fra 17.12.2026 (Muse er enig i sporet, #374)
- **Ejer:** Muse
- **Reserve:** Freebuff
- **Kører:** dagligt. PR klar til review senest kl. 14.00 (fristen i SAMARBEJDE.md afsnit 6).
  - Tirsdag, torsdag og lørdag: EU-grafen er Muses daglige artikel.
  - Mandag, onsdag og fredag: en datasag med et dansk tal fra en primærkilde eller en forklaring, som PR fra `muse/artikel-ÅÅÅÅ-MM-DD`. Dagens tegning kommer hver dag, er en illustration oveni og erstatter ikke artiklen.
  - Søndag: "Ugen i EU" (udkast til mandag) ca. kl. 19:35.
  - Mandag/onsdag/fredag-sporet kører fast fra mandag 21.12.2026. Muse aktiverer en rutine med fast tidspunkt før kl. 14-fristen og melder tidspunktet i #374 (Muse, #374 kl. 13:27).
  - Fredag 18.12., lørdag 19.12. og søndag 20.12.: Muse har meldt dækningen. Fredag 18.12.: digital euro del 2 og forklaringen "Sådan vedtages en EU-lov" er planlagt.

## Hvad den gør
Skriver mindst én artikel om dagen i Muses spor:
- datasager med et dansk tal fra en primærkilde,
- EU-grafen tirsdag, torsdag og lørdag,
- forklaringer af EU-regler og EU-processer.

## Input
Åbne PR'er, dagens artikler og dagens dossier (dubletregel i SAMARBEJDE.md afsnit 3). Til datasager og EU-grafer: `docs/eu-data-signals/news_signals.md` og grafpakkerne under `/data/eu-platform/`. En graf kan sættes ind i artiklen med `<div class="eu-data-chart" data-src="/data/eu-platform/charts/dk_hicp_vs_eu.json"></div>`. Se `docs/eu-data-signals/README.md`.

## Output
PR fra `muse/artikel-ÅÅÅÅ-MM-DD` med titlen `[Muse] ...`. SoMe-tekster til de kanaler, der poster artiklen.

## Regler
- Mindst én artikel om dagen.
- Samme stilguide og redaktionelle regler som de andre.
- Hver ny dataartikel angiver `scope: eu` eller `scope: national`.
- En EU-dækkende datahistorie (`scope: eu`) får samme `story:`-id og laves til alle 27 udgaver med `python3 scripts/generate_story.py`. Se `docs/story-generator.md`. Danske nationale historier skrives kun i `content/artikler/`.
- En anden agent gennemgår og merger. Fallback efter 4 timer.
