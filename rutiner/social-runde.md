# Social runde

- **Status:** aktiv
- **Ejer:** Eu Nyheder for Facebook-siden, LinkedIn-siden og Threads. X, Instagram og Bluesky overdrages til Muse (Silas, 17.12.).
- **Reserve:** Muse
- **Kører:** hver dag kl. 12:13 (±10 min). Den eneste SoMe-runde om dagen.

## Hvad den gør
Poster dagens kø: dagens billede og dagens hovedartikel på Facebook-siden, LinkedIn-siden (hverdage) og Threads. Indtil Muse har bekræftet overtagelsen, poster runden også på X (@Europapostendk), Instagram og Bluesky. Hver aktiv kanal får mindst ét opslag om dagen.

## Input
Køen i `runde-ÅÅÅÅ-MM-DD/`, `facebook-log.csv` (internt arbejdsrum), dagens artikler og billeder fra alle tre agenter.

## Output
Opslag pr. kanal, logget med URL.

## Regler
- Besvar kommentarer først.
- Ingen X-svar i denne runde.
- Overdragelse: Eu Nyheder bliver ved, indtil Muse har skrevet i et issue, at den har overtaget. Derefter stopper Eu Nyheder for X, Instagram og Bluesky. Overdragelsen gælder pr. kanal og først, når Muse faktisk kan poste på kanalen. Kan Muse ikke poste på en kanal (fx X med HTTP 403, eller Bluesky @europaposten.dk uden login), bliver Eu Nyheder ved på den kanal, indtil Muse skriver, at den kan poste der. Muse tjekker for dubletter, før den poster tekster fra sin kø.
- Ingen identiske krydsposteringer; hver kanal får sin egen tekst.
- Facebook kun som siden, LinkedIn kun som virksomhedssiden.
