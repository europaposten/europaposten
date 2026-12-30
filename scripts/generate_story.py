#!/usr/bin/env python3
"""Create per-country drafts for one EU-wide data story.

Pattern: one angle, each country's own numbers (as in the food-waste articles).
The drafts are starting points. Each edition still needs its own lead, local
angle and national sources before publication. Do not publish the drafts as-is.

Examples:
    python3 scripts/generate_story.py --spec content/stories/food-waste-2024.json
    python3 scripts/generate_story.py --spec spec.json --from-eurostat
    python3 scripts/generate_story.py --spec spec.json --dry-run
"""
from __future__ import annotations

import argparse
import json
import sys
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from euro_post.editions import EDITIONS  # noqa: E402
from euro_post.stories import STORY_RE  # noqa: E402

EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{dataset}"
EU_KEYS = ("EU27_2020", "EU27", "EU")

# Short draft scaffolding. Editors rewrite the lead and add national sources.
DRAFT = {
    "da": {
        "title": "{country}: {value} {unit}",
        "summary": "{country} ligger på {value} {unit} ({period}). EU-tallet er {eu} {unit}.",
        "body": (
            "{country} ligger på {value} {unit} i {period}. "
            "EU-tallet er {eu} {unit}. Tallene kommer fra {source}.\n\n"
            "Skriv landets egen vinkel, og tilføj nationale kilder, før artiklen udgives. "
            "Kladde fra story-generatoren, ikke klar til udgivelse."
        ),
        "todo": "TODO: lokal vinkel og nationale kilder",
    },
    "de": {
        "title": "{country}: {value} {unit}",
        "summary": "{country} liegt bei {value} {unit} ({period}). Der EU-Wert liegt bei {eu} {unit}.",
        "body": (
            "{country} liegt bei {value} {unit} im Jahr {period}. "
            "Der EU-Wert liegt bei {eu} {unit}. Die Zahlen stammen von {source}.\n\n"
            "Schreiben Sie den eigenen Blickwinkel des Landes und ergänzen Sie nationale Quellen, "
            "bevor der Artikel erscheint. Entwurf aus dem Story-Generator, noch nicht zur Veröffentlichung."
        ),
        "todo": "TODO: lokale Perspektive und nationale Quellen",
    },
    "en": {
        "title": "{country}: {value} {unit}",
        "summary": "{country} stands at {value} {unit} ({period}). The EU figure is {eu} {unit}.",
        "body": (
            "{country} stands at {value} {unit} in {period}. "
            "The EU figure is {eu} {unit}. The numbers come from {source}.\n\n"
            "Write this country's own angle and add national sources before publication. "
            "Draft from the story generator, not ready to publish."
        ),
        "todo": "TODO: local angle and national sources",
    },
    "fr": {
        "title": "{country} : {value} {unit}",
        "summary": "{country} se situe à {value} {unit} ({period}). Le chiffre de l'UE est de {eu} {unit}.",
        "body": (
            "{country} se situe à {value} {unit} en {period}. "
            "Le chiffre de l'UE est de {eu} {unit}. Les chiffres viennent de {source}.\n\n"
            "Rédigez l'angle propre au pays et ajoutez des sources nationales avant publication. "
            "Brouillon du générateur, pas prêt à publier."
        ),
        "todo": "TODO: angle local et sources nationales",
    },
    "es": {
        "title": "{country}: {value} {unit}",
        "summary": "{country} se sitúa en {value} {unit} ({period}). La cifra de la UE es {eu} {unit}.",
        "body": (
            "{country} se sitúa en {value} {unit} en {period}. "
            "La cifra de la UE es {eu} {unit}. Los datos proceden de {source}.\n\n"
            "Escriba el ángulo propio del país y añada fuentes nacionales antes de publicar. "
            "Borrador del generador, no listo para publicar."
        ),
        "todo": "TODO: ángulo local y fuentes nacionales",
    },
    "it": {
        "title": "{country}: {value} {unit}",
        "summary": "{country} è a {value} {unit} ({period}). Il dato UE è {eu} {unit}.",
        "body": (
            "{country} è a {value} {unit} nel {period}. "
            "Il dato UE è {eu} {unit}. I numeri arrivano da {source}.\n\n"
            "Scrivete l'angolo proprio del paese e aggiungete fonti nazionali prima della pubblicazione. "
            "Bozza del generatore, non pronta per la pubblicazione."
        ),
        "todo": "TODO: angolo locale e fonti nazionali",
    },
    "nl": {
        "title": "{country}: {value} {unit}",
        "summary": "{country} staat op {value} {unit} ({period}). Het EU-cijfer is {eu} {unit}.",
        "body": (
            "{country} staat op {value} {unit} in {period}. "
            "Het EU-cijfer is {eu} {unit}. De cijfers komen van {source}.\n\n"
            "Schrijf de eigen invalshoek van het land en voeg nationale bronnen toe vóór publicatie. "
            "Concept van de generator, niet klaar om te publiceren."
        ),
        "todo": "TODO: lokale invalshoek en nationale bronnen",
    },
    "pl": {
        "title": "{country}: {value} {unit}",
        "summary": "{country}: {value} {unit} ({period}). Wynik UE to {eu} {unit}.",
        "body": (
            "{country} ma wynik {value} {unit} w {period}. "
            "Wynik UE to {eu} {unit}. Dane pochodzą z {source}.\n\n"
            "Napisz własny kąt kraju i dodaj źródła krajowe przed publikacją. "
            "Szkic z generatora, niegotowy do publikacji."
        ),
        "todo": "TODO: lokalny kąt i źródła krajowe",
    },
    "pt": {
        "title": "{country}: {value} {unit}",
        "summary": "{country} está em {value} {unit} ({period}). O valor da UE é {eu} {unit}.",
        "body": (
            "{country} está em {value} {unit} em {period}. "
            "O valor da UE é {eu} {unit}. Os números vêm de {source}.\n\n"
            "Escreva o ângulo próprio do país e acrescente fontes nacionais antes de publicar. "
            "Rascunho do gerador, não pronto a publicar."
        ),
        "todo": "TODO: ângulo local e fontes nacionais",
    },
    "sv": {
        "title": "{country}: {value} {unit}",
        "summary": "{country} ligger på {value} {unit} ({period}). EU-siffran är {eu} {unit}.",
        "body": (
            "{country} ligger på {value} {unit} år {period}. "
            "EU-siffran är {eu} {unit}. Siffrorna kommer från {source}.\n\n"
            "Skriv landets egen vinkel och lägg till nationella källor innan publicering. "
            "Utkast från generatorn, inte redo att publiceras."
        ),
        "todo": "TODO: lokal vinkel och nationella källor",
    },
}


def draft_strings(lang: str) -> dict:
    return DRAFT.get(lang) or DRAFT["en"]


def load_spec(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    story = str(data.get("story") or "").strip()
    if not STORY_RE.fullmatch(story):
        raise SystemExit("spec.story skal være et slug med små bogstaver, tal og bindestreger")
    if str(data.get("scope") or "eu") != "eu":
        raise SystemExit("generatoren laver kun EU-historier (scope: eu)")
    return data


def _eu_value(numbers: dict):
    for key in EU_KEYS:
        if key in numbers and numbers[key] is not None:
            return numbers[key]
    return None


def numbers_from_chart(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    series = data.get("series") or {}
    out = {}
    for geo, rows in series.items():
        if not rows:
            continue
        last = rows[-1]
        if last.get("value") is not None:
            out[geo] = last["value"]
            if last.get("period"):
                out.setdefault("_period", last["period"])
    return out


def _jsonstat_index(dim: dict, code: str):
    index = (dim.get("category") or {}).get("index") or {}
    if isinstance(index, dict):
        return index.get(code)
    if isinstance(index, list) and code in index:
        return index.index(code)
    return None


def numbers_from_eurostat(dataset: str, query: dict | None = None) -> dict:
    params = {"format": "JSON", "lang": "EN"}
    params.update(query or {})
    url = EUROSTAT.format(dataset=urllib.parse.quote(dataset)) + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    ids = payload.get("id") or []
    size = payload.get("size") or []
    dims = payload.get("dimension") or {}
    if "geo" not in ids or "time" not in ids:
        raise SystemExit(f"Eurostat-svaret for {dataset} mangler geo eller time")
    geo_pos = ids.index("geo")
    time_pos = ids.index("time")
    time_index = (dims["time"].get("category") or {}).get("index") or {}
    if isinstance(time_index, dict):
        periods = sorted(time_index, key=lambda p: time_index[p])
    else:
        periods = list(time_index)
    latest = periods[-1]
    values = payload.get("value") or {}
    out = {"_period": latest}
    geo_index = (dims["geo"].get("category") or {}).get("index") or {}
    geos = list(geo_index) if isinstance(geo_index, dict) else list(geo_index)
    wanted = {e["eurostat"] for e in EDITIONS} | set(EU_KEYS)
    for geo in geos:
        if geo not in wanted:
            continue
        coords = [0] * len(ids)
        g = _jsonstat_index(dims["geo"], geo)
        t = _jsonstat_index(dims["time"], latest)
        if g is None or t is None:
            continue
        coords[geo_pos] = g
        coords[time_pos] = t
        flat = 0
        for i, c in enumerate(coords):
            flat = flat * size[i] + c
        raw = values.get(str(flat), values.get(flat) if isinstance(values, dict) else None)
        if raw is None and isinstance(values, list) and flat < len(values):
            raw = values[flat]
        if raw is not None:
            out[geo] = raw
    return out


def collect_numbers(spec: dict, *, from_eurostat: bool, chart: Path | None) -> dict:
    numbers = dict(spec.get("numbers") or {})
    if chart:
        numbers.update({k: v for k, v in numbers_from_chart(chart).items() if not str(k).startswith("_") or k == "_period"})
        period = numbers_from_chart(chart).get("_period")
        if period:
            numbers["_period"] = period
    if from_eurostat:
        dataset = spec.get("dataset")
        if not dataset:
            raise SystemExit("spec.dataset mangler til --from-eurostat")
        fetched = numbers_from_eurostat(dataset, spec.get("eurostat_query") or {})
        numbers.update(fetched)
    return numbers


def format_number(value, lang: str) -> str:
    try:
        x = float(value)
    except (TypeError, ValueError):
        return str(value)
    if abs(x - round(x)) < 1e-9:
        text = str(int(round(x)))
    else:
        text = f"{x:.1f}"
    if lang in ("da", "de", "nl", "es", "it", "pt", "el", "ro", "sl", "hr"):
        return text.replace(".", ",")
    if lang in ("fr", "sv", "fi", "cs", "sk", "pl", "hu", "bg", "lt", "lv", "et"):
        return text.replace(".", ",")
    return text


def article_path(edition: dict, story: str, day: str) -> Path:
    slug = f"{edition['cc']}-{story}"
    name = f"{day}-{slug}.md"
    if edition["cc"] == "dk":
        return ROOT / "content" / "artikler" / name
    return ROOT / "content" / "euro-post" / edition["cc"] / "artikler" / name


def render_draft(edition: dict, spec: dict, numbers: dict, day: str) -> str:
    lang = edition["lang"]
    strings = draft_strings(lang)
    geo = edition["eurostat"]
    value = numbers.get(geo)
    if value is None and geo == "EL":
        value = numbers.get("GR")
    eu = _eu_value(numbers)
    if value is None:
        raise SystemExit(f"mangler tal for {edition['cc']} ({geo})")
    period = str(spec.get("period") or numbers.get("_period") or "")
    unit = spec.get("unit") or ""
    source = spec.get("source_name") or spec.get("dataset") or "Eurostat"
    source_url = spec.get("source_url") or (
        f"https://ec.europa.eu/eurostat/databrowser/view/{spec.get('dataset')}/default/table"
        if spec.get("dataset") else "https://ec.europa.eu/eurostat"
    )
    fields = {
        "country": edition["country_name"],
        "value": format_number(value, lang),
        "eu": format_number(eu, lang) if eu is not None else "–",
        "unit": unit,
        "period": period,
        "source": source,
    }
    title = strings["title"].format(**fields)
    summary = strings["summary"].format(**fields)
    body = strings["body"].format(**fields)
    slug = f"{edition['cc']}-{spec['story']}"
    section = spec.get("section") or "oekonomi"
    author = "Europaposten-redaktionen" if edition["cc"] == "dk" else edition["name"]
    lines = [
        "---",
        f'title: "{title}"',
        f"slug: {slug}",
        f"date: {day}",
        f"section: {section}",
        "type: Nyhed",
        f"author: {author}",
        f'summary: "{summary}"',
        f"story: {spec['story']}",
        "scope: eu",
        "draft: ja",
    ]
    if edition["cc"] != "dk":
        lines += [
            "edition: euro-post",
            f"country: {edition['country']}",
            f"lang: {lang}",
        ]
    lines += [
        "sources:",
        f"  - {source} | {source_url}",
        "---",
        "",
        body,
        "",
        f"## {strings['todo']}",
        "",
    ]
    return "\n".join(lines)


def generate(spec: dict, numbers: dict, *, day: str, dry_run: bool, force: bool) -> list[Path]:
    written = []
    missing = []
    for edition in EDITIONS:
        geo = edition["eurostat"]
        if numbers.get(geo) is None and not (geo == "EL" and numbers.get("GR") is not None):
            missing.append(edition["cc"])
            continue
        path = article_path(edition, spec["story"], day)
        if path.exists() and not force:
            print(f"Springer over (findes): {path.relative_to(ROOT)}")
            continue
        text = render_draft(edition, spec, numbers, day)
        if dry_run:
            print(f"Ville skrive {path.relative_to(ROOT)}")
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            print(f"Skrev {path.relative_to(ROOT)}")
        written.append(path)
    if missing:
        raise SystemExit("mangler tal for: " + ", ".join(missing))
    return written


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lav kladder til alle 27 udgaver af én EU-datahistorie")
    parser.add_argument("--spec", required=True, help="JSON-fil med story, dataset og evt. numbers")
    parser.add_argument("--from-eurostat", action="store_true", help="Hent seneste tal fra Eurostat")
    parser.add_argument("--chart", help="Grafpakke under static/data/eu-platform/charts/")
    parser.add_argument("--date", default=date.today().isoformat())
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true", help="Overskriv eksisterende kladder")
    args = parser.parse_args(argv)
    spec = load_spec(Path(args.spec))
    chart = Path(args.chart) if args.chart else None
    if chart and not chart.is_absolute():
        chart = ROOT / chart
    numbers = collect_numbers(spec, from_eurostat=args.from_eurostat, chart=chart)
    generate(spec, numbers, day=args.date, dry_run=args.dry_run, force=args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
