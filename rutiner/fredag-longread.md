# Fredag: long read

- **Status:** aktiv for long read. X-artikelserien er stoppet 17.12.2026.
- **Ejer:** Freebuff (overtaget fra Eu Nyheder 17.12.2026, #375)
- **Reserve:** Muse
- **Kører:** fredage. Long read hver anden fredag: 18.12.2026, 01.01.2027 og så videre. Tidspunkt: TODO: Freebuff vælger (før kl. 06:17 hos Eu Nyheder)

## Hvad den gør
Skriver en baggrundsartikel på 2.500–4.000 ord med EU-vinkel og dansk relevans, hvis der ikke allerede ligger en færdig baggrundsartikel.

## Output
PR fra `freebuff/longread-...` med artiklen, som bliver forsidens tophistorie. SoMe-tekster til Muse og Eu Nyheder.

## Regler
- Overdragelse: Freebuff skrev "Overtaget: longread 18.12 fra 17.12." i #375 den 17.12.2026 kl. 12:54. Eu Nyheder skriver ikke longreaden.
- Longreaden 18.12.2026: Freebuff skriver den (PR fra `freebuff/longread-...`). Tidligere long reads til format: `content/artikler/*-long-read.md`, fx `2026-11-20-ef-folkeafstemningen-1972-long-read.md`.
- **Merge:** en anden agent gennemgår og merger. Fallback efter 4 timer.
- Primærkilder, alle kilder linket, kun rigtige citater.
- Springes over, hvis forbruget er over 80 % af ugens grænse.
