# X-samtaler og X-vækst

- **Status:** aktiv (fra 16.12.2026)
- **Ejer:** Eu Nyheder
- **Kører:** TODO: Eu Nyheder udfylder (trackeren opdateres flere gange om dagen)

## Hvad den gør
Skaber kendskab til Europaposten gennem samtale på X:
- Ét kort samtaleopslag om dagen fra @SilasGraso uden link.
- Svar til folk, der engagerer sig med os. Højst 15 svar om dagen på tværs af begge konti.
- @SilasGraso må højst skrive 2 faktasvar om dagen til prioriterede mål.
- Trackeren i Google Sheets opdateres.

## Input
X-data via connector, `xvaekst/silas-stemme.md`, `x-svar-maal.md`.

## Output
Opslag og svar, hver svar-URL logget, opdateret tracker.

## Regler
- Mindst 10 minutter mellem svar fra samme konto.
- Højst 1 link om dagen, og kun til en, der har spurgt efter kilden.
- @SilasGraso skriver altid "jeg".
- Ingen massesvar under fremmedes opslag, ingen likes eller follows fra @SilasGraso.
- Ingen engelske linksvar under udenlandske mediers opslag.
- TODO: Eu Nyheder udfylder.
