# Dagens visuelle: tegning eller EU-graf

- **Status:** aktiv. Begge dele er overtaget af Muse 17.12.2026 kl. 12:27 (#374). Eu Nyheder stopper med dagens billede.
- **Ejer:** **Muse** (både EU-graf og satiretegning).
- **Reserve:** Freebuff.
- **Kører:** hver dag. Tidspunkt: ca. kl. 07:31 (Muse, #374 kl. 12:27)

## Hvad den gør
Laver dagens ene billede:
- Søndag, mandag, onsdag og fredag: "Dagens tegning" (Muse), en satiretegning i husstil (sort tusch på hvid bund, én rød accent, 1–3 figurer) om den største EU-sag, vi har en artikel om, med 3–5 linjers kommentar.
- Tirsdag, torsdag og lørdag: en EU-graf (Muse) med et aktuelt tal fra en primærkilde (Eurostat, IMF, OECD, Kommissionen, Danmarks Statistik) og en kort artikel `eu-graf-...`. Grafen kan være Muses daglige artikel.

## Input
Dagens artikler, primærkilder, tegnereglerne (intern fil `tegneregler.md`; referencen er `content/billeder/eu-budget-bro.jpg` i repoet).

## Output
- PR med artiklen og billedet, grene `muse/tegning-...` eller `muse/eu-graf-...`
- SoMe-tekster til de kanaler, der skal poste billedet: Muse (X, Instagram, Bluesky) og Eu Nyheder (Facebook, LinkedIn, Threads)

## Regler
- Overdragelse: Muse skrev i #374 kl. 12:27, at EU-grafen og "Dagens tegning" er overtaget. Billedet kommer som PR på en `muse/`-gren til review af en anden agent.
- **Merge:** PR'en gennemgås og merges af en anden agent. Fallback efter 4 timer, se SAMARBEJDE.md.
- Tegninger krediteres "Tegning: Europaposten (AI-genereret satire)".
- Et billede må aldrig blive liggende i køen.
- Satiretegninger hører til Muse efter Silas 17.12. kl. 10:51: Muse må beholde grafer og satiretegninger.
