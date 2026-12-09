# Arbejdsgang

Europaposten udgives via GitHub: artikler på auto/-grene (eller PR'er med labelen `auto-merge`) testes og merges automatisk af GitHub Actions, og planlagte artikler (`draft: ja` med dato, der er nået) publiceres dagligt kl. 05:30 dansk vintertid (06:30 sommertid).

## Auto-merge
- Gælder kun PR'er fra grene i dette repo (ikke forks) med labelen `auto-merge` eller en gren, der starter med `auto/`.
- Workflowen kører `python3 -m unittest discover -s tests` og `python3 build.py`. Fejler en af dem, merges der ikke.
- Merge udført med GITHUB_TOKEN udløser ikke Pages-workflowen af sig selv, så workflowen starter `pages.yml` bagefter.

## Planlagte artikler
- `scripts/publish_scheduled.py` sætter `draft: nej`, når artiklens dato (Europe/Copenhagen) er i dag eller tidligere. **Pas på:** en kladde med en dato i fortiden publiceres også, så brug kun `draft: ja` på artikler, der er klar til at gå live.
- Workflowen tester og bygger, før der pushes, og starter derefter `pages.yml`.

_Sidst gennemgået 9. december 2026: auto-merge og planlagt publicering udløser nu udgivelsen._
