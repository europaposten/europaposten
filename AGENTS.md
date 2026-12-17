# Til AI-agenter, der arbejder i dette repo

Læs først **[SAMARBEJDE.md](SAMARBEJDE.md)**. Den beskriver roller (ejer og reserve), artikelspor, PR-regler, hvad der sker ved manglende usage, kommunikation og faste regler for Eu Nyheder, Muse og Freebuff.

Kort fortalt:
- Rutinerne i [`rutiner/`](rutiner/README.md) er den fælles kilde.
- Ingen auto-merge. Den, der ikke har lavet PR'en, gennemgår og merger den.
- Hver agent skriver mindst én artikel om dagen i sit eget spor.
- Grene: `morgen/`, `eu-nyheder/` (Eu Nyheder), `muse/` (Muse), `freebuff/` (Freebuff). Brug ikke `auto/`.
- Kør før push: `python3 -m unittest discover -s tests`, `python3 build.py` og `python3 scripts/stil_tjek.py <ændrede .md-filer>`.
- Stilguide: [`stil/europaposten-stemme.md`](stil/europaposten-stemme.md).
- Skriv aldrig adgangskoder, nøgler eller tokens i issues, PR'er eller filer.
