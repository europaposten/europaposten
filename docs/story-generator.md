# Én historie, 27 udgaver

En EU-dækkende datahistorie har samme `story:`-id i alle sprogversioner. Generatoren laver en kladde pr. land ud fra EU-dataplatformen eller Eurostat. Hver kladde har landets eget tal. Redaktionen skriver derefter landets egen vinkel og nationale kilder, som i madspildsartiklerne.

Kladderne er **ikke** færdige artikler. Stilguiden kræver, at hver udgave skrives på sit eget sprog med egen manchet. Publicér ikke generatorens tekst uændret.

## Front matter

```yaml
story: food-waste-2024   # samme slug i alle udgaver af historien
scope: eu                # eu = alle 27, national = ét land
```

- `scope: eu`: historien hører til i alle 27 udgaver. Lav kladderne med generatoren.
- `scope: national`: historien findes kun i ét land. Danske nationale historier findes kun på dansk, i `content/artikler/`.
- Nye artikler (dato 31.12.2026 eller senere) skal have `scope`. Ældre artikler uden feltet får `national`, eller `eu` hvis de har `story`.

Sprogversionerne forbindes med hreflang-tags via story. Artiklerne viser ikke en synlig blok med links til andre lande, hverken på europaposten.dk eller i nogen udgave af The Euro Post (Silas, 30.12.2026).

Danmark skrives kun i `content/artikler/`. `/dk/` på theeuropost.eu spejler de filer. Skriv ikke en separat DK-kopi under `content/euro-post/dk/`.

## Spec-fil

```json
{
  "story": "hicp-2026-11",
  "scope": "eu",
  "section": "oekonomi",
  "dataset": "prc_hicp_minr",
  "unit": "%",
  "period": "2026-11",
  "source_name": "Eurostat",
  "source_url": "https://ec.europa.eu/eurostat/databrowser/view/prc_hicp_minr/default/table",
  "eurostat_query": {"unit": "RCH_A", "coicop": "CP00"},
  "numbers": {
    "EU27_2020": 2.1,
    "DK": 1.9,
    "DE": 2.2
  }
}
```

`numbers` skal have alle 27 Eurostat-koder (EL for Grækenland) plus et EU-tal, medmindre du henter dem.

## Kør generatoren

Tal i spec-filen:

```bash
python3 scripts/generate_story.py --spec content/stories/hicp-2026-11.json
```

Hent seneste periode fra Eurostat:

```bash
python3 scripts/generate_story.py --spec content/stories/hicp-2026-11.json --from-eurostat
```

Læs seneste punkt i en grafpakke, hvis pakken har alle lande:

```bash
python3 scripts/generate_story.py --spec content/stories/hicp-2026-11.json --chart static/data/eu-platform/charts/dk_hicp_vs_eu.json
```

De nuværende grafpakker har kun Danmark og EU. Til alle 27 lande skal tallene komme fra spec-filen eller fra Eurostat.

Andre flag: `--dry-run`, `--date ÅÅÅÅ-MM-DD`, `--force` (overskriv kun hvis du beder om det). Eksisterende filer springes over.

Output:

- Danmark: `content/artikler/ÅÅÅÅ-MM-DD-dk-<story>.md`
- Øvrige lande: `content/euro-post/<cc>/artikler/ÅÅÅÅ-MM-DD-<cc>-<story>.md`

Alle filer får `draft: ja`, `story` og `scope: eu`.

## Efter generatoren

1. Skriv hver udgave om: egen manchet, landets vinkel, nationale kilder.
2. Tilføj graf, billede eller satiretegning.
3. Tjek tallet mod primærkilden.
4. Åbn en PR. En anden agent gennemgår og merger.
