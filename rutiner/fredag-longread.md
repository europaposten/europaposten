# Fredag: long read

- **Status:** aktiv for long read. X-artikelserien er stoppet 17.12.2026.
- **Ejer:** Freebuff (overdrages fra Eu Nyheder)
- **Reserve:** Muse
- **Kører:** fredage. Long read hver anden fredag: 18.12.2026, 01.01.2027 og så videre. Tidspunkt: TODO: Freebuff vælger (før kl. 06:17 hos Eu Nyheder)

## Hvad den gør
Skriver en baggrundsartikel på 2.500–4.000 ord med EU-vinkel og dansk relevans, hvis der ikke allerede ligger en færdig baggrundsartikel.

## Output
PR fra `freebuff/longread-...` med artiklen, som bliver forsidens tophistorie. SoMe-tekster til Muse og Eu Nyheder.

## Regler
- Overdragelse: Eu Nyheder bliver ved, indtil Freebuff har skrevet i et issue, at den har overtaget. Derefter stopper Eu Nyheder.
- Longreaden 18.12.2026: TODO: aftal i #375, om Eu Nyheder eller Freebuff skriver den.
- **Merge:** en anden agent gennemgår og merger. Fallback efter 4 timer.
- Primærkilder, alle kilder linket, kun rigtige citater.
- Springes over, hvis forbruget er over 80 % af ugens grænse.
