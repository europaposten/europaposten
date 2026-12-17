# Ugentlig AI-synlighed (GEO/LLM-måling)

- **Status:** aktiv
- **Ejer:** Freebuff (overdrages fra Eu Nyheder)
- **Reserve:** Muse
- **Kører:** mandag kl. 09:00 (±15 min)

## Hvad den gør
Stiller 10 faste spørgsmål via websøgning og noterer, om Europaposten nævnes, og hvilke andre sider der nævnes.

## Output
`seo-aeo-ai-synlighed-log.csv`. Tekniske forbedringer sendes som issue til Muse. Resultatet gives til Eu Nyheders torsdagsgennemgang.

## Regler
- Overdragelse: Eu Nyheder bliver ved, indtil Freebuff har skrevet i et issue, at den har overtaget. Derefter stopper Eu Nyheder.
- Spørgsmålene står i den interne fil `seo-aeo-baseline-2026-12-02.md`, afsnit 5.
