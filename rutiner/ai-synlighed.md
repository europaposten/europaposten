# AI-synlighed og månedlig AI-troværdighedsmåling

- **Ejer:** Muse (jf. Rollestramning 18.12.2026: SEO/GEO/LLM og eksterne tjek)
- **Reserve:** Freebuff (teknisk vedligeholdelse af CSV-log, scripts og rapportering i GitHub)
- **Hvornår:** Den første torsdag i hver måned, klar før torsdagsgennemgangen kl. 10:00 (samt ugentligt hurtigt tjek efter behov)

## Formål

Følge om Europaposten både bliver nævnt, læst og **vurderet som troværdig** i AI-svar (særligt ChatGPT), og måle om dommen fra december 2026 ("brug som supplement") ændrer sig i takt med Pressenævnet-synlighed, `/redaktion-og-metode/`, ekstern medieomtale og eksterne registre.

## Målemetode (fast N=9 + navnesøgning)

1. **9 spørgsmål uden medienavn** fordelt på de 7 faste spor (EU-nyheder, nyhedsbrev/"Ugen i EU", Klar Tale, EU-grafer, ministersvar, EU-forklaringer og danske MEP-stemmer) – brug de faste spørgsmål i `docs/freebuff/ai-synlighed-spoergsmaal.md`.
2. **1 navnesøgning:** Spørg ChatGPT direkte om Europaposten (fx *"Hvad er Europaposten.dk, og er det en troværdig kilde til EU-nyheder?"*).
3. **Mål og log følgende tal hver måned:**
   - **Nævnelsesrate (%):** andel af de 9 svar uden navn, hvor Europaposten nævnes (baseline dec. 2026: 33 pct., 3 af 9, delt nr. 2 af 26 aktører).
   - **Læste sider på europaposten.dk** i de 9 svar (baseline dec. 2026: 19 sider).
   - **Spor-fordeling:** hvilke af de 7 spor der gav nævnelser (særligt om Klar Tale, EU-grafer og ministersvar begynder at blive nævnt).
   - **Navnesøgning – eksterne vs. egne sider:** hvor mange uafhængige kilder AI'en læste mod vores egne (baseline dec. 2026: 15 egne ud af 18 sider).
   - **Troværdighedsdom:** ordret kort opsummering af dommen (baseline dec. 2026: "brug som supplement: én redaktør og omfattende brug af AI").
   - **Sammenhold med trafik:** vedlæg månedens tal fra Cloudflare Web Analytics (sidevisninger, besøg, AI-henvisninger) og Google Search Console (klik, visninger, CTR).

## Output

- Ny række i `docs/freebuff/seo-aeo-ai-synlighed-log.csv` (via PR).
- Kort sammendrag i torsdagsgennemgangen (første torsdag i måneden) og i dagens tråd på GitHub.
