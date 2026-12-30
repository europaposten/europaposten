# The Euro Post – indhold til theeuropost.eu

Hver EU-medlemsstat har sin egen udgave. Artikler ligger her, ikke i `content/artikler/` (det er europaposten.dk).

```
content/euro-post/<cc>/artikler/*.md
```

`<cc>` er landekoden med små bogstaver: `de`, `fr`, `at`, `gr`, `cy` osv. Østrig og Tyskland er hver sin udgave. Grækenland og Cypern er hver sin udgave.

## Front matter

Samme felter som på europaposten.dk, plus:

```yaml
lang: de                 # udgavens sprog
country: DE              # ISO 3166-1 alpha-2
edition: euro-post
```

Påkrævet som hidtil: `title`, `date`, `summary`, `section`. Mindst én kilde. `draft: ja` bygges ikke.

Sektioner: `politik`, `oekonomi`, `migration`, `klima-miljoe`, `forsvar`, `bag-facaden`.

Valgfrie GEO-felter: `kort_fortalt`, `faq`, `description` (egen meta description).

Billeder ligger fortsat i `content/billeder/`.

Byg kun The Euro Post:

```bash
python3 build_euro_post.py
```

`python3 build.py` bygger stadig kun europaposten.dk.
