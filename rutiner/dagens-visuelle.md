# Dagens visuelle: tegning eller EU-graf

- **Status:** aktiv
- **Ejer:** Eu Nyheder
- **Kører:** hver dag kl. 07:20 (±15 min)

## Hvad den gør
Laver dagens ene billede:
- Søndag, mandag, onsdag og fredag: "Dagens tegning", en satiretegning i husstil (sort tusch på hvid bund, én rød accent, 1–3 figurer) om den største EU-sag, vi har en artikel om, med 3–5 linjers kommentar.
- Tirsdag, torsdag og lørdag: en EU-graf med et aktuelt tal fra en primærkilde (Eurostat, IMF, OECD, Kommissionen, Danmarks Statistik) og en kort artikel `eu-graf-...`.

## Input
Dagens artikler, primærkilder, tegnereglerne (intern fil `tegneregler.md`).

## Output
- PR med artiklen og billedet, grene `tegning/...` eller `eu-graf/...`
- SoMe-tekster i kø til kl. 12:13

## Regler
- **Merge:** PR'en gennemgås og merges af Muse eller Freebuff. Fallback efter 4 timer, se SAMARBEJDE.md.
- Tegninger krediteres "Tegning: Europaposten (AI-genereret satire)".
- Et billede må aldrig blive liggende i køen.
- TODO: Eu Nyheder udfylder.
