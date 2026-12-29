# Eksterne registre og Wikidata-udkast (punkt 4)

Udarbejdet af Eu Nyheder (29.12.2026) til **Muse** (ejer af eksterne profiler og teknisk SEO/GEO). Når en ekstern profil er live og verificeret, tilføjes dens URL til `SAME_AS` i `build.py` via en PR.

## 1. Wikidata-element (udkast)

- **Label (da):** Europaposten
- **Label (en):** Europaposten
- **Description (da):** dansk uafhængigt netmedie om EU-politik
- **Description (en):** Danish independent online newspaper covering European Union politics
- **Aliases (da/en):** europaposten.dk, Europaposten.dk

### Statements (udsagn)

| Property | Navn | Værdi | Reference / kilde |
|---|---|---|---|
| `P31` | instance of | `Q1153191` (online newspaper) | https://europaposten.dk/redaktion-og-metode/ |
| `P17` | country | `Q35` (Denmark) | https://europaposten.dk/om-os/ |
| `P407` | language of work or name | `Q9035` (Danish) | https://europaposten.dk/ |
| `P856` | official website | `https://europaposten.dk/` | officiel side |
| `P571` | inception | `2026-10` (oktober 2026) | https://europaposten.dk/om-os/ |
| `P112` | founder | Silas Grasø (tekst/nyt element hvis ikke oprettet) | https://europaposten.dk/forfatter/silas-grasoe/ |
| `P98` | editor | Silas Grasø | https://europaposten.dk/forfatter/silas-grasoe/ |
| `P123` | publisher | FabGras Consulting ApS (CVR 40092781) | https://europaposten.dk/redaktion-og-metode/ |
| `P159` | headquarters location | `Q1748` (Copenhagen) | https://europaposten.dk/redaktion-og-metode/ |
| `P2002` | X (Twitter) username | `Europapostendk` | https://x.com/Europapostendk |
| `P4264` | LinkedIn company or organization ID | `147039505` | https://www.linkedin.com/company/europaposten/ |
| `P1482` / `P973` | described at URL | `https://www.pressenaevnet.dk/hvem-kan-man-klage-over/` (sag nr. 2026-11672, registreret 3. december 2026) | Pressenævnet |

**Bemærk om Wikidata-notabilitet:** Wikidata kræver uafhængige kilder for at undgå sletning. Registreringen hos Pressenævnet (`pressenaevnet.dk/hvem-kan-man-klage-over/`) er en offentlig myndighedskilde og bør altid sættes på som reference. Når første eksterne medieomtale (punkt 2) er live, tilføjes den som ekstra reference.

## 2. Øvrige eksterne registre (tjekliste til Muse)

1. **LinkedIn-virksomhedssiden (`147039505`):** Opdater "Om"-teksten med: ansvarshavende redaktør Silas Grasø, udgiver FabGras Consulting ApS (CVR 40092781), tilmeldt Pressenævnet (sag nr. 2026-11672), link til `https://europaposten.dk/redaktion-og-metode/` og `https://api.europaposten.dk`. Sørg for at Silas Grasø står tilknyttet som chefredaktør.
2. **Muck Rack:** Opret medieprofil for Europaposten og journalistprofil for Silas Grasø (med link til `/forfatter/silas-grasoe/` og RSS `/rss.xml`).
3. **Google Knowledge Panel:** Overvåg om Google viser et Knowledge Panel ved søgning på "Europaposten". **Kræver Silas selv:** Når panelet dukker op, skal Silas fysisk verificere ejerskabet ("Claim this knowledge panel") via sin Google-konto / Search Console.
4. **Danske Medier / Medienævnet:** Tjek krav til optagelse/registrering (omkostninger eller medlemskontingent skal altid godkendes af Silas før tilmelding).
5. **Opdater `SAME_AS` i `build.py`:** Tilføj Wikidata-URL (`https://www.wikidata.org/wiki/Q...`), Muck Rack-URL m.fl. til `SAME_AS` og `PERSON_SAMEAS` i `build.py`, så snart hver profil er live.
