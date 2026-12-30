# theeuropost.eu: DNS, Cloudflare og secrets

The Euro Post udgives på **Cloudflare**, på samme konto som europaposten.dk. europaposten.dk bliver på GitHub Pages. De to sites deler repo, men ikke hosting.

Skriv aldrig token-værdier, zone-id'er med hemmeligheder eller API-nøgler i issues, PR'er eller filer. Denne fil nævner kun **navne** på secrets og de rettigheder, tokenet skal have.

## Hvad der kører hvor

| Del | Løsning |
|---|---|
| Statisk site | Cloudflare Worker `theeuropost` med static assets fra `public-euro-post/` |
| Omdirigering af `/` | Samme Worker (`run_worker_first` kun for `/` og `/index.html`) |
| Undersider `/de/`, `/fr/` … | Serveres som filer. Ingen geo-redirect. |
| europaposten.dk | Uændret: `.github/workflows/pages.yml` → GitHub Pages |

Cloudflare Pages ville også virke, men Worker + static assets er enklere her: ét deploy, og `/`-redirecten ligger i samme Worker. GitHub Pages kan kun have ét custom domain pr. repo, så et andet Pages-mål ville kræve et ekstra repo.

## DNS hos Simply.com → Cloudflare

Domænet er registreret hos Simply.com. Zonen skal ligge på Cloudflare, ellers findes `CF-IPCountry` ikke, og Workeren kan ikke styre `/`.

1. Tilføj zonen `theeuropost.eu` på den Cloudflare-konto, hvor europaposten.dk allerede ligger.
2. Cloudflare viser to navneservere (fx `xxx.ns.cloudflare.com`).
3. Hos Simply.com: skift navneservere for `theeuropost.eu` til Cloudflare-navneserverne. Lad være med at pege A/CNAME direkte mod GitHub Pages.
4. Vent til zonen er **Active**.
5. I Cloudflare: SSL/TLS = Full (strict), når certifikatet er udstedt. Always Use HTTPS = til.
6. Når Workeren er deployet: Workers → `theeuropost` → Settings → Domains & Routes → tilføj custom domains `theeuropost.eu` og `www.theeuropost.eu`. Workeren sender `www` videre til apex med 302.
7. Fjern kommentaren om `[[routes]]` i `workers/theeuropost/wrangler.toml`, når zonen er Active, så senere deploys beholder custom domains.

Der skal **ikke** oprettes A-records mod GitHub. Custom domains på Workeren opretter de nødvendige proxied records.

## GitHub secrets (repoet europaposten/europaposten)

Workflowet `.github/workflows/euro-post.yml` læser:

| Secret | Brug |
|---|---|
| `CLOUDFLARE_API_TOKEN` | Wrangler-deploy af Worker + static assets. Samme secret-navn som det mønster, Cloudflare-udgivelser bruger. |
| `CLOUDFLARE_ACCOUNT_ID` | Konto-id for den Cloudflare-konto, der ejer zonen. Læg den som secret, så den ikke skal stå i repoet. |

Hvis en af dem mangler, bygger workflowet stadig sitet og springer udgivelsen over. CI på PR fejler ikke af den grund.

`python3 build.py` bygger stadig kun europaposten.dk. `python3 build_euro_post.py` bygger The Euro Post.

## Token-rettigheder til den nye zone

Opret eller udvid et API-token på den eksisterende Cloudflare-konto. Tokenet må gerne være det samme som et eksisterende `CLOUDFLARE_API_TOKEN`, **hvis** det allerede har rettighederne nedenfor. Ellers: nyt token, gemt som `CLOUDFLARE_API_TOKEN`.

**Account** (hele kontoen):

- Account Settings: Read
- Workers Scripts: Edit  
  (første deploy opretter Workeren `theeuropost`; det kræver ret til at oprette scripts og uploade static assets)

**Zone**, kun zonen `theeuropost.eu` (ikke hele kontoens zoner, medmindre tokenet allerede er bredere):

- Zone: Read
- DNS: Edit  
  (custom domains skriver proxied records)
- Workers Routes: Edit  
  (knytte `theeuropost.eu` og `www.theeuropost.eu` til Workeren)
- SSL and Certificates: Edit  
  (valgfrit, men nødvendigt hvis certifikatet skal styres via API)

Tokenet skal **ikke** have rettigheder til at slette zonen europaposten.dk. Begræns zone-rettighederne til `theeuropost.eu`, når det kan lade sig gøre.

Wrangler læser tokenet fra miljøvariablen `CLOUDFLARE_API_TOKEN`. Skriv det ikke ind i `wrangler.toml`.

## Første udgivelse (Silas eller Muse)

1. Opret zonen og skift navneservere hos Simply.com.
2. Sæt `CLOUDFLARE_API_TOKEN` og `CLOUDFLARE_ACCOUNT_ID` som GitHub secrets.
3. Merge PR'en (Muse reviewer; ingen auto-merge).
4. Når zonen er Active: tilføj custom domains på Workeren, eller fjern kommentaren i `wrangler.toml` og kør workflowet igen.
5. Tjek:
   - `https://theeuropost.eu/` med cookie `euro_post_edition=es` → 302 til `/es/`
   - `https://theeuropost.eu/` med `Accept-Language: de-DE` fra en dansk IP → 302 til `/de/`
   - Googlebot på `/` → 200 og hubben, ingen redirect
   - `https://theeuropost.eu/de/` → 200, ingen redirect
   - `https://europaposten.dk/` uændret

## Kontakt og analytics

Kontaktadressen er indtil videre `redaktion@europaposten.dk`. En postkasse på theeuropost.eu er ikke oprettet.

Cloudflare Web Analytics og GA4-tokens fra europaposten.dk kopieres ikke automatisk. Nye tokens kan tilføjes senere uden at ændre arkitekturen.
