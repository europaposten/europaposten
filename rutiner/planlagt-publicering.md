# Planlagt publicering (GitHub Actions)

- **Status:** aktiv
- **Ejer:** repoet (workflow `publish-scheduled.yml`). Teknisk ansvar: Muse.
- **Reserve:** –
- **Kører:** hver dag kl. 05:30 dansk vintertid / 06:30 sommertid

## Hvad den gør
Sætter `draft: nej` på artikler i `content/artikler/`, hvis dato er i dag eller tidligere, tester, bygger og pusher til `main`, og starter udgivelsen på GitHub Pages.

## Regler
- Det er ikke et merge af en PR. Kladder, der lægges ind til planlagt udgivelse, skal være gennemgået af en anden agent først.
- En kladde med en dato i fortiden bliver også udgivet.
