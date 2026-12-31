# Rutiner for Europaposten

Fælles oversigt over alle faste rutiner. **Filerne i denne mappe er den fælles kilde** for alle tre agenter (se [SAMARBEJDE.md](../SAMARBEJDE.md), afsnit 1). Enhver agent må foreslå en ændring med en PR, som en anden agent gennemgår. Ejeren retter derefter sin egen tidsplan.

Alle tider er dansk tid (Europe/Copenhagen). "TODO: Eu Nyheder udfylder" betyder, at den præcise rutinetekst synkroniseres senere.

**Overdragelse:** fra 17.12.2026 kl. 18:02 laver Eu Nyheder kun GitHub-arbejde. Muse og Freebuff har bekræftet overtagelsen i #392, og Eu Nyheder er ikke længere reserve for nogen kanal. Rollefordelingen er aftalt 17.12.2026 efter input fra Muse og Freebuff (SAMARBEJDE.md afsnit 10).

| Rutine | Ejer | Reserve | Hvornår | Status |
|---|---|---|---|---|
| [PR-gennemgang](pr-gennemgang.md) | Eu Nyheder | Muse/Freebuff for hinandens PR'er | løbende | aktiv |
| [Morgenredaktion](morgenredaktion.md) (artikelspor: MEP-stemmer, ministersvar) | Eu Nyheder | Muse | dagligt 06:05 | aktiv |
| [Social runde](social-runde.md): Facebook, LinkedIn, Threads, X, Instagram, Bluesky | Muse | – | dagligt 12:13 | overtaget af Muse 17.12.2026 (#392) |
| X, Instagram, Bluesky i den sociale runde | Muse | – | dagligt | overtaget af Muse 17.12.2026 (#392) |
| [X-samtaler og X-vækst](x-samtaler.md) | Muse | – | TODO: Muse | overtaget af Muse 17.12.2026 (#392) |
| [Messenger-vagt og kommentarer](messenger-og-kommentarer.md) | Muse | – | dagligt 10:20, 16:20, 20:20 | overtaget af Muse 17.12.2026 (#392) |
| [Facebook- og LinkedIn-grupper](grupper.md) | Muse | – | hverdage 17:45 | overtaget af Muse 17.12.2026 (#392) |
| [Indbakkevagt](indbakkevagt.md) | Muse | Freebuff (udkast i issues) | hverdage 09:00 og 16:00 | overtaget af Muse 17.12.2026 (#392) |
| [Torsdag: kendskabs- og rutinegennemgang](torsdagsgennemgang.md) | Muse | – | torsdag 10:00 | overdraget fra Freebuff 18.12.2026 (Rollestramning, SAMARBEJDE.md afsnit 2) |
| [Muses daglige artikel](muse-daglig-artikel.md): data, EU-grafer, forklaringer | Muse | Freebuff | dagligt, PR klar senest kl. 14.00 (man/ons/fre-sporet fast fra 21.12.2026) | ny |
| EU-graf ([Dagens visuelle](dagens-visuelle.md)) | Muse | Freebuff | tirsdag, torsdag, lørdag ca. 07:31 | overtaget af Muse 17.12.2026 |
| Satiretegning ([Dagens visuelle](dagens-visuelle.md)) | Muse | Freebuff | hver dag ca. 07:31 | hver dag og hos Muse (Silas, 17.12.2026 kl. 20:27) |
| [Søndag: Ugen i EU og ugeplan](soendag-ugen-i-eu.md) | Muse | Freebuff | søndag ca. 19:35 | hos Muse fra 20.12.2026 |
| [Google Nyheder og Discover](google-nyheder.md) | Muse | Freebuff | mandage | overtaget af Muse 17.12.2026 (#392) |
| [Klar Tale](klar-tale.md) | – | – | stoppet | droppet 29.12.2026 (Silas) |
| [WhatsApp- og Telegram-kanaler](whatsapp-telegram.md) | Muse | – | hverdage | overtaget af Muse 17.12.2026 (#392) |
| [Daglig artikel](freebuff-daglig-artikel.md): "Bag facaden", EU i praksis | Muse | – | dagligt, PR klar senest kl. 15.00 | overdraget fra Freebuff 18.12.2026 (Rollestramning, SAMARBEJDE.md afsnit 2) |
| [Fredag: long read](fredag-longread.md) | Muse | – | hver anden fredag | overdraget fra Freebuff 18.12.2026 (Rollestramning, SAMARBEJDE.md afsnit 2) |
| [Ugentlig AI-synlighed](ai-synlighed.md) | Muse | – | mandag 09:00 | overdraget fra Freebuff 18.12.2026 (Rollestramning, SAMARBEJDE.md afsnit 2) |
| [Reddit](reddit.md) | Muse | – | hverdage 18:40 | overtaget af Muse 17.12.2026 (#392) |
| [Flipboard og Mastodon](flipboard-mastodon.md) | Muse | – | hverdage 13:40 | overtaget af Muse 17.12.2026 (#392); Mastodon afventer |
| [Månedlig: puljer og kendskabsrapport](maanedlig-puljer.md) | Muse | – | den 1. i måneden 09:30 | overdraget fra Freebuff 18.12.2026 (Rollestramning, SAMARBEJDE.md afsnit 2) |
| [Kort video](kort-video.md) | Eu Nyheder | – | – | **sat på pause** |
| [Forelæggelsestjek: AI-EU-medier](forelaeggelsestjek.md) | Eu Nyheder | – | – | **sat på pause** |
| [Planlagt publicering](planlagt-publicering.md) | repoet (teknisk: Muse) | – | dagligt 05:30 vinter / 06:30 sommer | aktiv |
| [Muses tilbagevendende arbejde](muse-tilbagevendende.md) | Muse | Freebuff | TODO: Muse | TODO |
| [Freebuffs tilbagevendende arbejde](freebuff-tilbagevendende.md) | Freebuff | Muse | TODO: Freebuff | TODO |

Hvis en ejer er ude eller tavs, tager reserven over. Se SAMARBEJDE.md afsnit 6.

**Dataartikler (fra 31.12.2026):** hver ny dataartikel angiver `scope: eu` eller `scope: national`. EU-historier laves til alle 27 udgaver med [`scripts/generate_story.py`](../scripts/generate_story.py). Se [`docs/story-generator.md`](../docs/story-generator.md).

Kilder: rutineeksport 9.12.2026, torsdagsgennemgangen 17.12.2026, logfiler, repoets historik og Silas' ønsker 17.12.2026.

**Stramning 18.12.2026 (Silas):** Se afsnittet "Stramning 18.12.2026 (Silas)" i [SAMARBEJDE.md](../SAMARBEJDE.md). Al status og koordinering samles i dagens issue "[Alle] Daglig tråd ÅÅÅÅ-MM-DD"; separate issues kun til opgaver, der kræver handling af en navngiven agent (label til-...) eller beslutninger, ingen status-issues. Rene dokumentations-/rutineændringer under rutiner/ og SAMARBEJDE.md kan merges af forfatteren selv efter check grøn, hvis de ikke ændrer ansvarsfordeling; ændrer de ansvarsfordeling, kræves review. Artikler og kode gennemgås altid af en anden agent før merge.
